# -*- coding: utf-8 -*-
"""Query rewrite and multi-turn slot backfill."""

from __future__ import annotations

import re

from shared.types import SessionState


ALIASES = {
    "南大": "南京大学",
    "清华": "清华大学",
    "北大": "北京大学",
    "复旦": "复旦大学",
    "浙大": "浙江大学",
}


def normalize_query(query: str) -> str:
    q = query.strip()
    for k, v in ALIASES.items():
        q = q.replace(k, v)
    return q


def rewrite_for_retrieval(query: str, session: SessionState) -> str:
    q = normalize_query(query)
    if re.search(r"^(它|其|那|这|刚才|上面)", q) and session.slots:
        parts = []
        if session.slots.get("university_name"):
            parts.append(str(session.slots["university_name"]))
        if session.slots.get("major"):
            parts.append(str(session.slots["major"]))
        if parts:
            q = " ".join(parts) + " " + q
    if session.exam_year and str(session.exam_year) not in q:
        q = f"{session.exam_year}年 {q}"
    return q


def decompose_sub_queries(query: str) -> list[str]:
    schools = []
    mapping = [
        ("清华", "清华大学"),
        ("北大", "北京大学"),
        ("复旦", "复旦大学"),
        ("交大", "上海交通大学"),
        ("南大", "南京大学"),
        ("浙大", "浙江大学"),
    ]
    for key, name in mapping:
        if key in query or name in query:
            schools.append(name)
    if len(schools) >= 2 and any(k in query for k in ["对比", "比较", "哪个"]):
        year = re.search(r"20\d{2}", query)
        yr = year.group(0) if year else "2025"
        subj = "计算机" if "计算机" in query else ""
        return [f"{yr}年 {s} {subj} 复试线".strip() for s in schools]
    return [query]
