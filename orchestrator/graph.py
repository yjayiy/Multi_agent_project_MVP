from __future__ import annotations

import json
import uuid

from agents.emotion_agent import run_emotion_agent
from agents.handoff_agent import run_handoff_agent
from agents.plan_agent import run_plan_agent
from agents.policy_agent import run_policy_agent
from agents.school_agent import run_school_agent
from agents.socratic_agent import run_socratic_agent
from config.settings import settings
from orchestrator.a2a_transport import delegate_agent
from orchestrator.merge import merge_responses
from orchestrator.openclaw.session_lock import session_run_lock
from orchestrator.openclaw.turn import run_turn
from shared.guardrail import guardrail_with_rewrite
from shared.session_store import save_session
from shared.types import AgentResult, ChatRequest, ChatResponse, SessionState

AGENT_RUNNERS = {
    "PolicyAgent": lambda q, s, **kw: run_policy_agent(q, s),
    "HandoffAgent": lambda q, s, **kw: run_handoff_agent(q, s, reason=kw.get("reason", "handoff")),
    "SchoolAgent": lambda q, s, **kw: run_school_agent(q, s),
    "PlanAgent": lambda q, s, **kw: run_plan_agent(q, s),
    "SocraticAgent": lambda q, s, **kw: run_socratic_agent(q, s),
    "EmotionAgent": lambda q, s, **kw: run_emotion_agent(q, s),
}


def run_orchestrator(req: ChatRequest) -> ChatResponse:
    try:
        from orchestrator.langgraph_main import run_langgraph_orchestrator

        return run_langgraph_orchestrator(req)
    except Exception as exc:
        print(f"[Orchestrator] LangGraph fallback: {exc}")
        return _run_linear_orchestrator(req)


def _run_linear_orchestrator(req: ChatRequest) -> ChatResponse:
    trace_id = f"tr_{uuid.uuid4().hex[:12]}"
    turn = run_turn(req)
    if turn.status != "dispatch" or turn.context is None:
        msg = {
            "drop": "\u8bf7\u6c42\u88ab\u62d2\u6536\uff0c\u8bf7\u6362\u4e2a\u95ee\u6cd5\u3002",
            "handled": "\u5df2\u5904\u7406\uff0c\u65e0\u9700\u542f\u52a8\u4e00\u8f6e\u5bf9\u8bdd\u3002",
        }.get(turn.status, "\u65e0\u6cd5\u5904\u7406\u8be5\u8bf7\u6c42\u3002")
        return ChatResponse(
            answer=msg,
            citations=[],
            memory_hit="none",
            agent_ids=[],
            handoff=False,
            trace_id=trace_id,
            delegate_path=turn.stages,
            turn_stages=turn.stages,
            degraded=settings.demo_mode,
        )

    ctx = turn.context
    session = ctx.session
    route = ctx.route
    delegate_path: list[str] = list(ctx.stages) + ["session_lock"]
    agent_results: list[AgentResult] = []

    try:
        with session_run_lock(route.session_key):
            delegate_path.append("delegate")
            for agent_id in route.target_agents:
                delegate_path.append(f"delegate_{agent_id}")
                query = ctx.perception.text
                if settings.transport == "a2a_http":
                    agent_results.append(
                        delegate_agent(trace_id, agent_id, query, session, reason=route.intent)
                    )
                else:
                    runner = AGENT_RUNNERS.get(agent_id)
                    if runner:
                        if agent_id == "HandoffAgent":
                            agent_results.append(runner(query, session, reason=route.intent))
                        else:
                            agent_results.append(runner(query, session))
                delegate_path.append("merge_responses")
    except TimeoutError:
        return ChatResponse(
            answer="\u5f53\u524d\u4f1a\u8bdd\u6b63\u5728\u5904\u7406\u4e0a\u4e00\u8f6e\u8bf7\u6c42\uff0c\u8bf7\u7a0d\u540e\u518d\u8bd5\u3002",
            citations=[],
            memory_hit="none",
            agent_ids=[],
            handoff=False,
            trace_id=trace_id,
            delegate_path=delegate_path + ["session_busy"],
            session_key=route.session_key,
            matched_by=route.matched_by,
            turn_stages=turn.stages,
            degraded=settings.demo_mode,
        )

    if not agent_results:
        agent_results.append(run_policy_agent(ctx.perception.text, session))

    merged = merge_responses(agent_results)
    delegate_path.append("guardrail")
    ok, final_answer = guardrail_with_rewrite(
        merged.answer, merged.citations, merged.memory_hit, "", merged.crag_level
    )
    guardrail_result = "pass" if ok else "block"
    if not ok:
        merged.answer = final_answer

    delegate_path.append("respond")
    session.messages.append({"role": "assistant", "content": merged.answer})
    save_session(session)
    _audit(trace_id, req, merged, delegate_path, guardrail_result)

    return ChatResponse(
        answer=merged.answer,
        citations=merged.citations,
        memory_hit=merged.memory_hit,
        agent_ids=[r.agent_id for r in agent_results],
        handoff=merged.handoff,
        trace_id=trace_id,
        delegate_path=delegate_path,
        degraded=settings.demo_mode or not settings.use_llm,
        crag_level=merged.crag_level,
        session_key=route.session_key,
        matched_by=route.matched_by,
        turn_stages=turn.stages,
    )


def _audit(
    trace_id: str,
    req: ChatRequest,
    result: AgentResult,
    delegate_path: list[str],
    guardrail_result: str,
) -> None:
    if settings.demo_mode:
        return
    try:
        import pymysql

        conn = pymysql.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_database,
            charset="utf8mb4",
        )
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO t_audit_trace (trace_id, user_id, session_id, query, answer, "
                "memory_hit, agent_ids, delegate_path, chunk_ids, model, guardrail_result) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (
                    trace_id,
                    req.user_id,
                    req.session_id,
                    req.query,
                    result.answer[:4000],
                    result.memory_hit,
                    json.dumps([result.agent_id], ensure_ascii=False),
                    json.dumps(delegate_path, ensure_ascii=False),
                    json.dumps(result.citations, ensure_ascii=False),
                    settings.llm_model if settings.use_llm else "demo",
                    guardrail_result,
                ),
            )
        conn.commit()
        conn.close()
    except Exception as exc:
        print(f"[AUDIT skip] {exc}")
