# -*- coding: utf-8 -*-
"""MemoryService A2A HTTP microservice (port 5020)."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from config.settings import settings
from memory_service.memory_fetch import memory_service
from shared.a2a import A2AMessage, session_from_payload
from shared.types import MemoryChunk

app = FastAPI(title="Kaoyan MemoryService A2A", version="0.2.0")


def memory_result_to_dict(result) -> dict:
    return {
        "type": result.type,
        "answer": result.answer,
        "citations": result.citations,
        "context": [
            {
                "chunk_id": c.chunk_id,
                "content": c.content,
                "score": c.score,
                "source_url": c.source_url,
                "doc_type": c.doc_type,
            }
            for c in result.memory_context
        ],
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "MemoryService",
        "milvus_enabled": settings.milvus_enabled,
        "index_version": settings.memory_index_version,
    }


@app.post("/a2a/invoke")
def a2a_invoke(msg: dict):
    try:
        message = A2AMessage.from_dict(msg)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid A2A message: {exc}") from exc

    if message.task not in ("memory_fetch", "memory_search"):
        raise HTTPException(status_code=400, detail=f"Unsupported task: {message.task}")

    payload = message.payload
    query = str(payload.get("query", "")).strip()
    if not query:
        raise HTTPException(status_code=400, detail="payload.query required")

    session = session_from_payload(payload.get("session") or payload)
    result = memory_service.memory_fetch(query, session)
    message.status = "ok" if result.type != "reject" else "reject"
    message.result = memory_result_to_dict(result)
    return message.to_dict()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.memory_service_port)
