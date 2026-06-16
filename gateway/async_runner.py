# -*- coding: utf-8 -*-
"""Async agent execution (OpenClaw agent RPC -> runId + lifecycle events)."""

from __future__ import annotations

import threading

from gateway.run_store import create_run, emit, get_run, update_run
from shared.types import ChatRequest, ChatResponse


def _response_to_dict(resp: ChatResponse) -> dict:
    return {
        "answer": resp.answer,
        "citations": resp.citations,
        "memory_hit": resp.memory_hit,
        "agent_ids": resp.agent_ids,
        "handoff": resp.handoff,
        "trace_id": resp.trace_id,
        "delegate_path": resp.delegate_path,
        "degraded": resp.degraded,
        "crag_level": resp.crag_level,
        "session_key": resp.session_key,
        "matched_by": resp.matched_by,
        "turn_stages": resp.turn_stages,
    }


def submit_agent_run(req: ChatRequest) -> str:
    """Accept request, return runId immediately; work continues in background thread."""
    rec = create_run()
    rid = rec.run_id
    emit(rid, "lifecycle", phase="queued")
    update_run(rid, phase="queued")

    def _worker() -> None:
        from orchestrator.graph import run_orchestrator

        update_run(rid, phase="running")
        emit(rid, "lifecycle", phase="start")
        try:
            resp = run_orchestrator(req)
            update_run(
                rid,
                phase="completed",
                trace_id=resp.trace_id,
                session_key=resp.session_key,
                result=_response_to_dict(resp),
            )
            emit(rid, "assistant", text=resp.answer[:500])
            emit(rid, "lifecycle", phase="end", result=_response_to_dict(resp))
        except Exception as exc:
            update_run(rid, phase="failed", error=str(exc))
            emit(rid, "lifecycle", phase="error", error=str(exc))

    threading.Thread(target=_worker, name=f"agent-run-{rid}", daemon=True).start()
    return rid


def wait_agent_run(run_id: str, timeout_sec: float = 120.0) -> dict:
    from gateway.run_store import wait_run

    rec = wait_run(run_id, timeout_sec=timeout_sec)
    if not rec:
        return {"ok": False, "error": "run_not_found", "run_id": run_id}
    if rec.phase == "timeout":
        return {"ok": False, "error": "timeout", "run_id": run_id, "phase": rec.phase}
    if rec.phase == "failed":
        return {"ok": False, "error": rec.error or "failed", "run_id": run_id, "phase": rec.phase}
    return {
        "ok": True,
        "run_id": run_id,
        "phase": rec.phase,
        "trace_id": rec.trace_id,
        "session_key": rec.session_key,
        "result": rec.result,
        "events": [
            {"event": e.event, "payload": e.payload, "ts": e.ts} for e in rec.events
        ],
    }


def get_run_status(run_id: str) -> dict:
    rec = get_run(run_id)
    if not rec:
        return {"ok": False, "error": "run_not_found"}
    return {
        "ok": True,
        "run_id": run_id,
        "phase": rec.phase,
        "trace_id": rec.trace_id,
        "session_key": rec.session_key,
        "result": rec.result,
        "error": rec.error,
        "event_count": len(rec.events),
    }
