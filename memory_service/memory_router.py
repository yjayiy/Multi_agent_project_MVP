# -*- coding: utf-8 -*-
"""Route query to Milvus collection by intent/stage."""

from __future__ import annotations

from shared.types import SessionState


def memory_router(query: str, session: SessionState, intent: str = "policy") -> str:
    q = query.lower()
    if intent in ("socratic", "question") or any(k in q for k in ["怎么做", "解题", "不会", "题目"]):
        return "questions"
    if intent == "selection" or any(k in q for k in ["择校", "冲", "稳", "保", "985", "211", "报录比"]):
        return "school"
    if any(k in q for k in ["调剂", "经验", "二战", "上岸经历"]):
        return "experience"
    if session.stage == "adjust":
        return "experience"
    if session.stage == "selection":
        return "school"
    return "policy"
