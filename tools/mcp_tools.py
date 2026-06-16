# -*- coding: utf-8 -*-
"""All MCP tools for KaoyanAgent."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta

import httpx

from config.settings import settings
from shared.types import SessionState


def score_line_sql(university_keyword: str, exam_year: int | None = None) -> dict:
    from memory_service.memory_fetch import memory_service

    session = SessionState(user_id="tool", session_id="tool", exam_year=exam_year or 2025)
    session.slots["university_name"] = university_keyword
    result = memory_service._sql_lookup(f"{university_keyword}复试线", session)
    if result and result.memory_context:
        return {"ok": True, "content": result.memory_context[0].content, "citations": result.citations}
    return {"ok": False, "content": "", "citations": []}


def memory_search(query: str, session: SessionState, intent: str = "policy") -> dict:
    from memory_service.memory_fetch import memory_service

    r = memory_service.memory_fetch(query, session, intent=intent)
    return {
        "ok": True,
        "type": r.type,
        "crag_level": r.crag_level,
        "citations": r.citations,
        "context": [{"id": c.chunk_id, "text": c.content, "score": c.score} for c in r.memory_context],
        "formatted_context": r.formatted_context,
        "answer": r.answer,
    }


def handoff_human(session: SessionState, reason: str = "用户请求") -> dict:
    summary = _summarize(session.messages[-12:])
    ticket = create_ticket(session, reason, summary)
    ticket_id = ticket.get("ticket_id", "N/A")
    if settings.crm_mock or not settings.handoff_webhook_url:
        print(f"[HANDOFF MOCK] {json.dumps(ticket, ensure_ascii=False)}")
        return {"ok": True, "ticket_id": ticket_id, "summary": summary, "mode": "mock"}
    try:
        resp = httpx.post(settings.handoff_webhook_url, json=ticket, timeout=5.0)
        resp.raise_for_status()
        return {"ok": True, "ticket_id": ticket_id, "summary": summary, "mode": "webhook"}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "summary": summary, "ticket_id": ticket_id}


def create_ticket(session: SessionState, reason: str = "用户请求", summary: str = "") -> dict:
    ticket_id = f"TK-{uuid.uuid4().hex[:8].upper()}"
    return {
        "ticket_id": ticket_id,
        "user_id": session.user_id,
        "session_id": session.session_id,
        "reason": reason,
        "summary": summary or _summarize(session.messages[-6:]),
        "created_at": datetime.utcnow().isoformat() + "Z",
    }


def calc_score_diff(university_a: str, university_b: str, exam_year: int = 2025) -> dict:
    """规则引擎算分差 — 禁止 LLM 心算。"""
    a = score_line_sql(university_a, exam_year)
    b = score_line_sql(university_b, exam_year)
    if not a.get("ok") or not b.get("ok"):
        return {"ok": False, "error": "缺少分数线数据", "diff": None}
    import re

    ma = re.search(r"(\d{3,4})分", a["content"])
    mb = re.search(r"(\d{3,4})分", b["content"])
    if not ma or not mb:
        return {"ok": False, "error": "无法解析分数", "diff": None}
    sa, sb = int(ma.group(1)), int(mb.group(1))
    return {
        "ok": True,
        "university_a": university_a,
        "university_b": university_b,
        "score_a": sa,
        "score_b": sb,
        "diff": sa - sb,
        "content": f"{university_a}复试线{sa}分，{university_b}复试线{sb}分，分差{sa - sb}分（规则引擎计算）。",
    }


def school_graph_query(university_name: str, major: str = "计算机") -> dict:
    """一期 MySQL 替代 Neo4j 院校关系查询。"""
    sql = score_line_sql(university_name)
    return {
        "ok": True,
        "university": university_name,
        "major": major,
        "score_info": sql.get("content", ""),
        "related": [f"{university_name}{major}近三年复试线见 score_line_sql"],
    }


def plan_calendar_generate(exam_year: int = 2025, stage: str = "sprint", weeks: int = 4) -> dict:
    start = datetime.now()
    plan = []
    for w in range(weeks):
        plan.append(
            {
                "week": w + 1,
                "focus": ["政治刷题", "英语阅读", "数学强化", "专业课一轮"][w % 4],
                "start": (start + timedelta(weeks=w)).strftime("%Y-%m-%d"),
            }
        )
    return {"ok": True, "exam_year": exam_year, "stage": stage, "plan": plan}


def plan_calendar_adjust(plan: list[dict], feedback: str = "太难") -> dict:
    adjusted = []
    for item in plan:
        copy = dict(item)
        if feedback in ("太难", "太多", "压力"):
            copy["focus"] = f"减量·{copy.get('focus', '复习')}"
        adjusted.append(copy)
    return {"ok": True, "plan": adjusted, "note": "已根据反馈调整强度"}


def socratic_tutor(query: str, step: int = 1, subject: str = "数学") -> dict:
    hints = {
        1: f"先回忆{subject}中与此题相关的定义或公式，你能说出哪一个？",
        2: "试着把已知条件列出来，哪一步卡住了？",
        3: "如果换一个特殊值（如0或1）来试，能发现什么规律？",
        4: "综合前面几步，你能写出第一步推导吗？",
    }
    return {
        "ok": True,
        "step": step,
        "hint": hints.get(min(step, 4), hints[4]),
        "query": query,
    }


def _summarize(messages: list[dict[str, str]]) -> str:
    lines = []
    for m in messages[-6:]:
        lines.append(f"{m.get('role', 'user')}: {m.get('content', '')[:200]}")
    return "\n".join(lines) if lines else "（无历史会话）"
