# -*- coding: utf-8 -*-
"""PolicyAgent A2A HTTP microservice (port 5010)."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from agents.policy_agent import run_policy_agent
from config.settings import settings
from shared.a2a import A2AMessage, session_from_payload

app = FastAPI(title="Kaoyan PolicyAgent A2A", version="0.2.0")


@app.get("/health")
def health():
    return {"status": "ok", "service": "PolicyAgent"}


@app.post("/a2a/invoke")
def a2a_invoke(msg: dict):
    try:
        message = A2AMessage.from_dict(msg)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid A2A message: {exc}") from exc

    if message.task != "policy_answer":
        raise HTTPException(status_code=400, detail=f"Unsupported task: {message.task}")

    payload = message.payload
    query = str(payload.get("query", "")).strip()
    if not query:
        raise HTTPException(status_code=400, detail="payload.query required")

    session = session_from_payload(payload.get("session") or payload)
    result = run_policy_agent(query, session)
    message.status = result.status
    message.result = {
        "agent_id": result.agent_id,
        "answer": result.answer,
        "memory_hit": result.memory_hit,
        "citations": result.citations,
        "handoff": result.handoff,
    }
    return message.to_dict()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.policy_agent_port)
