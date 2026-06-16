# -*- coding: utf-8 -*-
"""Generic A2A server factory for domain agents."""

from __future__ import annotations

from typing import Callable

from fastapi import FastAPI, HTTPException

from shared.a2a import A2AMessage, session_from_payload
from shared.types import AgentResult


def build_agent_app(
    agent_id: str,
    task_name: str,
    runner: Callable,
    *,
    pass_reason: bool = False,
) -> FastAPI:
    app = FastAPI(title=f"Kaoyan {agent_id} A2A", version="1.0.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": agent_id}

    @app.post("/a2a/invoke")
    def a2a_invoke(msg: dict):
        try:
            message = A2AMessage.from_dict(msg)
        except KeyError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if message.task != task_name:
            raise HTTPException(status_code=400, detail=f"Unsupported task: {message.task}")
        payload = message.payload
        query = str(payload.get("query", "")).strip()
        session = session_from_payload(payload.get("session") or payload)
        if pass_reason:
            result: AgentResult = runner(query, session, reason=str(payload.get("reason", "handoff")))
        else:
            result = runner(query, session)
        message.status = result.status
        message.result = {
            "agent_id": result.agent_id,
            "answer": result.answer,
            "memory_hit": result.memory_hit,
            "citations": result.citations,
            "handoff": result.handoff,
            "handoff_summary": result.handoff_summary,
            "crag_level": result.crag_level,
        }
        return message.to_dict()

    return app
