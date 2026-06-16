# -*- coding: utf-8 -*-
"""Context Engine (legacy assemble): session transcript + skills snapshot."""

from __future__ import annotations

from config.settings import settings
from config.yaml_loader import memory_config
from orchestrator.openclaw.types import AssembledContext, TurnContext
from shared.types import SessionState


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 2)


def _skills_snapshot(session: SessionState) -> str:
    """Static persona / stage hints (OpenClaw Skills layer L2)."""
    parts = [
        f"persona={session.persona}",
        f"stage={session.stage}",
        f"exam_year={session.exam_year}",
    ]
    if session.slots:
        parts.append(f"slots={session.slots}")
    return "[skills] " + "; ".join(parts)


def assemble(session: SessionState, query: str, max_turns: int | None = None) -> AssembledContext:
    """
    Decide what the model sees this turn.
    Order: skills snapshot -> trimmed transcript -> current user message.
    """
    turns = max_turns or int(memory_config().get("session_max_turns", 16))
    window = session.messages[-(turns * 2) :]
    system_additions = _skills_snapshot(session)
    messages = [{"role": "system", "content": system_additions}]
    messages.extend(window)
    if not window or window[-1].get("content") != query:
        messages.append({"role": "user", "content": query})

    budget = settings.context_max_tokens
    total = sum(_estimate_tokens(m.get("content", "")) for m in messages)
    while total > budget and len(messages) > 2:
        messages.pop(1)
        total = sum(_estimate_tokens(m.get("content", "")) for m in messages)

    return AssembledContext(
        messages=messages,
        system_additions=system_additions,
        token_estimate=total,
    )


def apply_assembled_to_session(ctx: TurnContext) -> None:
    """Optional: expose assembled view on session for agents that read messages."""
    ctx.session.messages = [m for m in ctx.context.messages if m["role"] != "system"]
