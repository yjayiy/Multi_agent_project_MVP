from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Literal

RunPhase = Literal["queued", "running", "completed", "failed", "timeout"]


@dataclass
class RunEvent:
    event: str
    run_id: str
    payload: dict[str, Any] = field(default_factory=dict)
    ts: float = field(default_factory=time.time)


@dataclass
class AgentRunRecord:
    run_id: str
    trace_id: str
    session_key: str
    phase: RunPhase = "queued"
    result: dict[str, Any] | None = None
    error: str = ""
    events: list[RunEvent] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    finished_at: float | None = None

    def append_event(self, event: str, **payload: Any) -> RunEvent:
        ev = RunEvent(event=event, run_id=self.run_id, payload=payload)
        self.events.append(ev)
        return ev


_lock = threading.Lock()
_runs: dict[str, AgentRunRecord] = {}
_listeners: dict[str, list[threading.Event]] = {}


def new_run_id() -> str:
    return f"run_{uuid.uuid4().hex[:16]}"


def create_run(session_key: str = "", trace_id: str = "", run_id: str | None = None) -> AgentRunRecord:
    rid = run_id or new_run_id()
    rec = AgentRunRecord(
        run_id=rid,
        trace_id=trace_id or f"tr_{uuid.uuid4().hex[:12]}",
        session_key=session_key,
    )
    with _lock:
        _runs[rid] = rec
    return rec


def get_run(run_id: str) -> AgentRunRecord | None:
    with _lock:
        return _runs.get(run_id)


def update_run(run_id: str, **kwargs: Any) -> AgentRunRecord | None:
    with _lock:
        rec = _runs.get(run_id)
        if not rec:
            return None
        for k, v in kwargs.items():
            if hasattr(rec, k):
                setattr(rec, k, v)
        return rec


def emit(run_id: str, event: str, **payload: Any) -> None:
    with _lock:
        rec = _runs.get(run_id)
        if not rec:
            return
        rec.append_event(event, **payload)
        if event == "lifecycle" and payload.get("phase") in ("end", "error"):
            rec.finished_at = time.time()
        for ev in _listeners.get(run_id, []):
            ev.set()


def subscribe(run_id: str) -> threading.Event:
    ev = threading.Event()
    with _lock:
        _listeners.setdefault(run_id, []).append(ev)
    return ev


def wait_run(run_id: str, timeout_sec: float = 120.0) -> AgentRunRecord | None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        rec = get_run(run_id)
        if not rec:
            return None
        if rec.phase in ("completed", "failed", "timeout") or rec.finished_at:
            return rec
        ev = subscribe(run_id)
        ev.wait(timeout=min(2.0, deadline - time.time()))
    rec = get_run(run_id)
    if rec and rec.phase == "running":
        update_run(run_id, phase="timeout", error="wait timeout")
    return get_run(run_id)


def list_events(run_id: str, after: int = 0) -> list[RunEvent]:
    rec = get_run(run_id)
    if not rec:
        return []
    return rec.events[after:]
