# -*- coding: utf-8 -*-
"""Redis-backed session store (16-turn window)."""

from __future__ import annotations

import json

from config.settings import settings
from config.yaml_loader import memory_config
from shared.types import EnvState, SessionState


def _redis_client():
    import redis

    return redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password or None,
        db=settings.redis_db,
        decode_responses=True,
        socket_connect_timeout=2,
    )


def max_turns() -> int:
    return int(memory_config().get("session_max_turns", 16))


def load_session(session_id: str, base: SessionState) -> SessionState:
    if settings.demo_mode:
        return base
    try:
        r = _redis_client()
        raw = r.get(f"kaoyan:session:{session_id}")
        if not raw:
            return base
        data = json.loads(raw)
        base.slots = data.get("slots") or base.slots
        base.messages = data.get("messages") or base.messages
        base.wrong_count = int(data.get("wrong_count", 0))
        base.negative_emotion_count = int(data.get("negative_emotion_count", 0))
        base.stage = data.get("stage", base.stage)
        base.persona = data.get("persona", base.persona)
        env = data.get("env_state") or {}
        base.env_state = EnvState(
            stage=env.get("stage", base.stage),
            calendar_node=env.get("calendar_node"),
            handoff_pending=bool(env.get("handoff_pending")),
            degraded_mode=bool(env.get("degraded_mode")),
            faq_only=bool(env.get("faq_only")),
        )
    except Exception:
        pass
    return base


def save_session(session: SessionState) -> None:
    if settings.demo_mode:
        return
    try:
        r = _redis_client()
        msgs = session.messages[-(max_turns() * 2) :]
        payload = {
            "slots": session.slots,
            "messages": msgs,
            "wrong_count": session.wrong_count,
            "negative_emotion_count": session.negative_emotion_count,
            "stage": session.stage,
            "persona": session.persona,
            "env_state": {
                "stage": session.env_state.stage,
                "calendar_node": session.env_state.calendar_node,
                "handoff_pending": session.env_state.handoff_pending,
                "degraded_mode": session.env_state.degraded_mode,
                "faq_only": session.env_state.faq_only,
            },
        }
        r.setex(f"kaoyan:session:{session.session_id}", 86400 * 7, json.dumps(payload, ensure_ascii=False))
    except Exception:
        pass
