# -*- coding: utf-8 -*-
"""Per sessionKey serial queue (OpenClaw transcript write lock)."""

from __future__ import annotations

import threading
import time
from contextlib import contextmanager

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BINDINGS_PATH = ROOT / "config" / "openclaw_bindings.yaml"

_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def _lock_timeout_sec() -> float:
    if BINDINGS_PATH.exists():
        with BINDINGS_PATH.open(encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        return float((cfg.get("session") or {}).get("lock_timeout_sec", 60))
    return 60.0


def _get_lock(session_key: str) -> threading.Lock:
    with _guard:
        if session_key not in _locks:
            _locks[session_key] = threading.Lock()
        return _locks[session_key]


@contextmanager
def session_run_lock(session_key: str, timeout_sec: float | None = None):
    timeout = timeout_sec if timeout_sec is not None else _lock_timeout_sec()
    lock = _get_lock(session_key)
    acquired = lock.acquire(timeout=timeout)
    if not acquired:
        raise TimeoutError(f"session busy: {session_key}")
    try:
        yield
    finally:
        lock.release()
