# -*- coding: utf-8 -*-
"""A2A HTTP transport for all agents."""

from __future__ import annotations

from agents.emotion_agent import run_emotion_agent
from agents.handoff_agent import run_handoff_agent
from agents.plan_agent import run_plan_agent
from agents.policy_agent import run_policy_agent
from agents.school_agent import run_school_agent
from agents.socratic_agent import run_socratic_agent
from config.settings import settings
from shared.a2a import A2AMessage, invoke_a2a, session_to_payload
from shared.types import AgentResult, SessionState

LOCAL_RUNNERS = {
    "PolicyAgent": run_policy_agent,
    "HandoffAgent": run_handoff_agent,
    "SchoolAgent": run_school_agent,
    "PlanAgent": run_plan_agent,
    "SocraticAgent": run_socratic_agent,
    "EmotionAgent": run_emotion_agent,
}

TASK_MAP = {
    "PolicyAgent": "policy_answer",
    "HandoffAgent": "handoff",
    "SchoolAgent": "school_advise",
    "PlanAgent": "plan_generate",
    "SocraticAgent": "socratic_tutor",
    "EmotionAgent": "emotion_support",
}


def delegate_agent(
    trace_id: str,
    agent_id: str,
    query: str,
    session: SessionState,
    reason: str = "",
) -> AgentResult:
    if settings.transport != "a2a_http":
        runner = LOCAL_RUNNERS.get(agent_id)
        if not runner:
            return run_policy_agent(query, session)
        if agent_id == "HandoffAgent":
            return runner(query, session, reason=reason or "handoff")
        return runner(query, session)

    msg = A2AMessage(
        trace_id=trace_id,
        from_agent="Orchestrator",
        to_agent=agent_id,
        task=TASK_MAP.get(agent_id, "policy_answer"),
        payload={"query": query, "reason": reason, "session": session_to_payload(session)},
    )
    resp = invoke_a2a(msg)
    r = resp.result
    return AgentResult(
        agent_id=r.get("agent_id", agent_id),
        status=resp.status,
        answer=r.get("answer", ""),
        memory_hit=r.get("memory_hit", "none"),
        citations=r.get("citations", []),
        handoff=bool(r.get("handoff")),
        handoff_summary=r.get("handoff_summary", ""),
        crag_level=r.get("crag_level", "none"),
    )


def delegate_policy_agent(trace_id: str, query: str, session: SessionState) -> AgentResult:
    return delegate_agent(trace_id, "PolicyAgent", query, session)


def delegate_handoff_agent(
    trace_id: str, query: str, session: SessionState, reason: str
) -> AgentResult:
    return delegate_agent(trace_id, "HandoffAgent", query, session, reason=reason)
