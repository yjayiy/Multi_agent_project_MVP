# -*- coding: utf-8 -*-
"""Perception layer - five input types per plan section 6.1."""

from __future__ import annotations

import re

from shared.types import ChatRequest, EnvState, PerceptionPayload, SessionState

PII_PATTERNS = [
    (re.compile(r"1[3-9]\d{9}"), "[\u624b\u673a\u53f7\u5df2\u63a9\u7801]"),
    (re.compile(r"\d{17}[\dXx]"), "[\u8eab\u4efd\u8bc1\u5df2\u63a9\u7801]"),
]

WRONG_WORDS = ["\u4e0d\u5bf9", "\u9519\u4e86", "\u4e0d\u662f\u8fd9\u6837", "\u6ca1\u7528"]


def mask_pii(text: str) -> str:
    out = text
    for pat, repl in PII_PATTERNS:
        out = pat.sub(repl, out)
    return out


def perceive(req: ChatRequest, session: SessionState) -> PerceptionPayload:
    meta = req.metadata or {}
    text = mask_pii(req.query.strip())
    env = session.env_state or EnvState()
    env.stage = session.stage  # type: ignore[assignment]
    env.faq_only = bool(meta.get("faq_only", env.faq_only))
    env.degraded_mode = bool(meta.get("degraded_mode", env.degraded_mode))
    if meta.get("calendar_node"):
        env.calendar_node = str(meta["calendar_node"])
    if any(w in req.query for w in WRONG_WORDS):
        session.wrong_count += 1
    structured = dict(meta.get("structured") or {})
    if structured.get("mock_score"):
        session.slots["mock_score"] = structured["mock_score"]
    session.persona = req.persona
    session.exam_year = req.exam_year
    attachments = list(meta.get("attachments") or [])
    tool_results = list(meta.get("tool_results") or [])
    session.env_state = env
    return PerceptionPayload(
        text=text,
        attachments=attachments,
        structured=structured,
        env_state=env,
        tool_results=tool_results,
    )
