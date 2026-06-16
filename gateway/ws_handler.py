# -*- coding: utf-8 -*-
"""WebSocket control plane (OpenClaw connect / req / res / event)."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect

from channels.registry import bootstrap_channels
from gateway.async_runner import get_run_status, submit_agent_run, wait_agent_run
from gateway.run_store import get_run, list_events

bootstrap_channels()

_connected = False
GATEWAY_PROTOCOL = 1


def _chat_request_from_params(params: dict[str, Any]):
    from shared.types import ChatRequest

    meta = dict(params.get("metadata") or {})
    if params.get("channel"):
        meta["channel"] = params["channel"]
    return ChatRequest(
        user_id=str(params.get("user_id", "demo_user")),
        session_id=str(params.get("session_id", "demo_session")),
        query=str(params.get("query", "")),
        exam_year=int(meta.get("exam_year", 2025)),
        persona=str(meta.get("persona", "fresh")),
        history=list(params.get("history") or []),
        metadata=meta,
    )


async def _send(ws: WebSocket, msg: dict[str, Any]) -> None:
    await ws.send_text(json.dumps(msg, ensure_ascii=False))


async def _handle_method(method: str, params: dict[str, Any]) -> dict[str, Any]:
    if method == "health":
        return {"status": "ok"}
    if method == "status":
        run_id = str(params.get("runId", ""))
        return get_run_status(run_id) if run_id else {"ok": False, "error": "runId required"}
    if method == "agent":
        req = _chat_request_from_params(params)
        if not req.query.strip():
            return {"ok": False, "error": "query required"}
        run_id = submit_agent_run(req)
        return {"ok": True, "runId": run_id}
    if method == "agent.wait":
        run_id = str(params.get("runId", ""))
        if not run_id:
            return {"ok": False, "error": "runId required"}
        timeout = float(params.get("timeoutSec", 120))
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: wait_agent_run(run_id, timeout))
    if method == "agent.events":
        run_id = str(params.get("runId", ""))
        after = int(params.get("after", 0))
        events = list_events(run_id, after=after)
        return {
            "ok": True,
            "runId": run_id,
            "events": [{"event": e.event, "payload": e.payload, "ts": e.ts} for e in events],
        }
    return {"ok": False, "error": f"unknown method: {method}"}


async def _stream_events(ws: WebSocket, run_id: str, after: int = 0) -> None:
    """Push new run events to WS client until lifecycle end."""
    cursor = after
    while True:
        rec = get_run(run_id)
        if not rec:
            break
        batch = rec.events[cursor:]
        for ev in batch:
            await _send(
                ws,
                {
                    "type": "event",
                    "event": ev.event,
                    "runId": run_id,
                    **ev.payload,
                },
            )
            cursor += 1
            if ev.event == "lifecycle" and ev.payload.get("phase") in ("end", "error"):
                return
        if rec.phase in ("completed", "failed", "timeout"):
            return
        await asyncio.sleep(0.3)


async def gateway_ws_handler(ws: WebSocket) -> None:
    await ws.accept()
    role: str | None = None
    try:
        raw = await ws.receive_text()
        msg = json.loads(raw)
        if msg.get("type") != "connect":
            await _send(ws, {"type": "error", "error": "first frame must be connect"})
            await ws.close()
            return
        role = str(msg.get("role", "operator"))
        await _send(ws, {"type": "hello-ok", "protocol": GATEWAY_PROTOCOL, "role": role})

        while True:
            raw = await ws.receive_text()
            frame = json.loads(raw)
            if frame.get("type") != "req":
                await _send(ws, {"type": "error", "error": "expected req frame"})
                continue
            req_id = frame.get("id", "")
            method = str(frame.get("method", ""))
            params = dict(frame.get("params") or {})
            result = await _handle_method(method, params)
            await _send(ws, {"type": "res", "id": req_id, "ok": bool(result.get("ok", True)), "result": result})

            if method == "agent" and result.get("runId"):
                asyncio.create_task(_stream_events(ws, result["runId"]))
    except WebSocketDisconnect:
        pass
    except json.JSONDecodeError:
        await _send(ws, {"type": "error", "error": "invalid json"})
        await ws.close()
