# -*- coding: utf-8 -*-
"""Agent-to-Agent (A2A) HTTP message envelope and client."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import httpx

from config.settings import settings
from shared.types import SessionState


@dataclass
class A2AMessage:
    trace_id: str
    from_agent: str
    to_agent: str
    task: str
    payload: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)
    status: str = "ok"
    result: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "from": self.from_agent,
            "to": self.to_agent,
            "task": self.task,
            "payload": self.payload,
            "constraints": self.constraints,
            "status": self.status,
            "result": self.result,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "A2AMessage":
        return cls(
            trace_id=data["trace_id"],
            from_agent=data["from"],
            to_agent=data["to"],
            task=data["task"],
            payload=data.get("payload") or {},
            constraints=data.get("constraints") or {},
            status=data.get("status") or "ok",
            result=data.get("result") or {},
        )


AGENT_PORTS = {
    "MemoryService": settings.memory_service_port,
    "PolicyAgent": settings.policy_agent_port,
    "HandoffAgent": settings.handoff_agent_port,
    "SchoolAgent": settings.school_agent_port,
    "PlanAgent": settings.plan_agent_port,
    "SocraticAgent": settings.socratic_agent_port,
    "EmotionAgent": settings.emotion_agent_port,
}


def invoke_a2a(msg: A2AMessage, timeout: float = 30.0) -> A2AMessage:
    port = AGENT_PORTS.get(msg.to_agent)
    if not port:
        raise ValueError(f"Unknown A2A target: {msg.to_agent}")
    url = f"http://127.0.0.1:{port}/a2a/invoke"
    with httpx.Client(timeout=timeout) as client:
        resp = client.post(url, json=msg.to_dict())
        resp.raise_for_status()
        return A2AMessage.from_dict(resp.json())


def session_to_payload(session: SessionState) -> dict[str, Any]:
    return {
        "user_id": session.user_id,
        "session_id": session.session_id,
        "exam_year": session.exam_year,
        "persona": session.persona,
        "stage": session.stage,
        "slots": dict(session.slots),
        "messages": list(session.messages),
        "wrong_count": session.wrong_count,
        "negative_emotion_count": session.negative_emotion_count,
        "socratic_step": session.socratic_step,
    }


def session_from_payload(data: dict[str, Any]) -> SessionState:
    from shared.types import EnvState

    session = SessionState(
        user_id=data.get("user_id", "a2a"),
        session_id=data.get("session_id", "a2a"),
        exam_year=int(data.get("exam_year", 2025)),
        persona=str(data.get("persona", "fresh")),
        stage=str(data.get("stage", "sprint")),
    )
    session.slots = dict(data.get("slots") or {})
    session.messages = list(data.get("messages") or [])
    session.wrong_count = int(data.get("wrong_count", 0))
    session.negative_emotion_count = int(data.get("negative_emotion_count", 0))
    session.socratic_step = int(data.get("socratic_step", 0))
    session.env_state = EnvState()
    return session
