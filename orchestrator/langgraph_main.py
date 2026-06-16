# -*- coding: utf-8 -*-
"""LangGraph Supervisor — OpenClaw Turn kernel integrated."""

from __future__ import annotations

import uuid
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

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


class OrchestratorState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    trace_id: str
    req: ChatRequest
    session: SessionState
    route: dict
    turn_stages: list[str]
    session_key: str
    matched_by: str
    turn_error: str
    agent_results: list[AgentResult]
    merged: AgentResult
    delegate_path: list[str]
    guardrail_result: str
    final_answer: str
    degraded: bool


AGENT_RUNNERS = {
    "PolicyAgent": run_policy_agent,
    "HandoffAgent": run_handoff_agent,
    "SchoolAgent": run_school_agent,
    "PlanAgent": run_plan_agent,
    "SocraticAgent": run_socratic_agent,
    "EmotionAgent": run_emotion_agent,
}


def _node_turn(state: OrchestratorState) -> OrchestratorState:
    req = state["req"]
    outcome = run_turn(req)
    path = list(outcome.stages)
    if outcome.status != "dispatch" or outcome.context is None:
        msg = {
            "drop": "\u8bf7\u6c42\u88ab\u62d2\u6536\u3002",
            "handled": "\u5df2\u5904\u7406\u3002",
        }.get(outcome.status, "\u65e0\u6cd5\u5904\u7406\u3002")
        return {
            "turn_error": msg,
            "turn_stages": outcome.stages,
            "delegate_path": path,
            "final_answer": msg,
            "agent_results": [],
            "merged": AgentResult(agent_id="none", status="reject", answer=msg),
        }
    ctx = outcome.context
    route = {
        "target_agents": ctx.route.target_agents,
        "intent": ctx.route.intent,
        "is_service": ctx.route.is_service,
    }
    return {
        "session": ctx.session,
        "route": route,
        "turn_stages": ctx.stages,
        "session_key": ctx.route.session_key,
        "matched_by": ctx.route.matched_by,
        "delegate_path": path,
        "turn_error": "",
    }


def _node_delegate(state: OrchestratorState) -> OrchestratorState:
    if state.get("turn_error"):
        return {}
    req = state["req"]
    session = state["session"]
    route = state["route"]
    trace_id = state["trace_id"]
    session_key = state.get("session_key", req.session_id)
    results: list[AgentResult] = []
    path = list(state["delegate_path"])
    path.append("session_lock")

    try:
        with session_run_lock(session_key):
            path.append("delegate")
            for agent_id in route.get("target_agents", ["PolicyAgent"]):
                path.append(f"delegate_{agent_id}")
                if settings.transport == "a2a_http":
                    reason = route.get("intent", "handoff")
                    results.append(
                        delegate_agent(trace_id, agent_id, req.query, session, reason=str(reason))
                    )
                else:
                    runner = AGENT_RUNNERS.get(agent_id)
                    if not runner:
                        continue
                    if agent_id == "HandoffAgent":
                        results.append(runner(req.query, session, reason=str(route.get("intent", "handoff"))))
                    else:
                        results.append(runner(req.query, session))
                path.append("merge_responses")
    except TimeoutError:
        busy = "\u5f53\u524d\u4f1a\u8bdd\u6b63\u5728\u5904\u7406\uff0c\u8bf7\u7a0d\u540e\u518d\u8bd5\u3002"
        return {
            "agent_results": [],
            "merged": AgentResult(agent_id="none", status="reject", answer=busy),
            "final_answer": busy,
            "delegate_path": path + ["session_busy"],
        }

    if not results:
        results.append(run_policy_agent(req.query, session))

    return {"agent_results": results, "delegate_path": path}


def _node_merge(state: OrchestratorState) -> OrchestratorState:
    if state.get("turn_error"):
        return {}
    merged = merge_responses(state["agent_results"])
    path = state["delegate_path"] + ["merge"]
    return {"merged": merged, "delegate_path": path}


def _node_guardrail(state: OrchestratorState) -> OrchestratorState:
    if state.get("turn_error"):
        return {}
    merged = state["merged"]
    ok, final = guardrail_with_rewrite(
        merged.answer,
        merged.citations,
        merged.memory_hit,
        "",
        merged.crag_level,
    )
    path = state["delegate_path"] + ["guardrail"]
    return {
        "final_answer": final,
        "guardrail_result": "pass" if ok else "block",
        "merged": merged,
        "delegate_path": path,
    }


def _node_respond(state: OrchestratorState) -> OrchestratorState:
    if state.get("turn_error"):
        path = state.get("delegate_path", []) + ["respond"]
        return {"delegate_path": path}
    session = state["session"]
    session.messages.append({"role": "assistant", "content": state["final_answer"]})
    save_session(session)
    path = state["delegate_path"] + ["respond"]
    return {"delegate_path": path}


def build_graph():
    g = StateGraph(OrchestratorState)
    g.add_node("turn", _node_turn)
    g.add_node("delegate", _node_delegate)
    g.add_node("merge_responses", _node_merge)
    g.add_node("guardrail", _node_guardrail)
    g.add_node("respond", _node_respond)

    g.add_edge(START, "turn")
    g.add_edge("turn", "delegate")
    g.add_edge("delegate", "merge_responses")
    g.add_edge("merge_responses", "guardrail")
    g.add_edge("guardrail", "respond")
    g.add_edge("respond", END)
    return g.compile()


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


def run_langgraph_orchestrator(req: ChatRequest) -> ChatResponse:
    trace_id = f"tr_{uuid.uuid4().hex[:12]}"
    init: OrchestratorState = {
        "trace_id": trace_id,
        "req": req,
        "delegate_path": [],
        "degraded": settings.demo_mode or not settings.use_llm,
    }
    out = get_graph().invoke(init)
    merged = out.get("merged") or AgentResult(agent_id="none", status="reject", answer=out.get("final_answer", ""))
    from orchestrator.graph import _audit

    _audit(trace_id, req, merged, out.get("delegate_path", []), out.get("guardrail_result", "pass"))
    return ChatResponse(
        answer=out.get("final_answer", merged.answer),
        citations=merged.citations,
        memory_hit=merged.memory_hit,
        agent_ids=[r.agent_id for r in out.get("agent_results", [])],
        handoff=merged.handoff,
        trace_id=trace_id,
        delegate_path=out.get("delegate_path", []),
        degraded=out.get("degraded", False),
        crag_level=merged.crag_level,
        session_key=out.get("session_key", ""),
        matched_by=out.get("matched_by", ""),
        turn_stages=out.get("turn_stages", []),
    )
