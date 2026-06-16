# -*- coding: utf-8 -*-
"""HandoffAgent A2A HTTP microservice (port 5011)."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from agents.handoff_agent import run_handoff_agent
from config.settings import settings
from shared.a2a import A2AMessage, session_from_payload

app = FastAPI(title="Kaoyan HandoffAgent A2A", version="0.2.0")


@app.get("/health")
def health():
    return {"status": "ok", "service": "HandoffAgent"}


@app.post("/a2a/invoke")
def a2a_invoke(msg: dict):
    try:
        message = A2AMessage.from_dict(msg)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid A2A message: {exc}") from exc

    if message.task != "handoff":
        raise HTTPException(status_code=400, detail=f"Unsupported task: {message.task}")

    payload = message.payload
    query = str(payload.get("query", "")).strip()
    reason = str(payload.get("reason", message.constraints.get("reason", "handoff")))
    session = session_from_payload(payload.get("session") or payload)
    result = run_handoff_agent(query, session, reason=reason)
    message.status = result.status
    message.result = {
        "agent_id": result.agent_id,
        "answer": result.answer,
        "memory_hit": result.memory_hit,
        "handoff": result.handoff,
        "handoff_summary": result.handoff_summary,
    }
    return message.to_dict()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.handoff_agent_port)
