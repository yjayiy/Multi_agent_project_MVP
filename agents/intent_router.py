# -*- coding: utf-8 -*-
from __future__ import annotations

from config.yaml_loader import agent_enabled
from shared.llm import CRISIS_KEYWORDS, SERVICE_KEYWORDS
from shared.types import SessionState


def route_intent(query: str, session: SessionState) -> dict:
    q = query.strip()
    targets: list[str] = []

    if any(k in q for k in CRISIS_KEYWORDS):
        return {"target_agents": ["HandoffAgent"], "intent": "crisis", "is_service": True}

    if any(k in q for k in SERVICE_KEYWORDS):
        return {"target_agents": ["HandoffAgent"], "intent": "service", "is_service": True}

    if session.wrong_count >= 3:
        return {"target_agents": ["HandoffAgent"], "intent": "wrong_repeat", "is_service": False}

    if any(k in q for k in ["退费", "投诉", "班主任", "人工", "转人工"]):
        return {"target_agents": ["HandoffAgent"], "intent": "handoff", "is_service": True}

    _update_slots(q, session)

    if agent_enabled("EmotionAgent") and any(
        k in q for k in ["焦虑", "崩溃", "学不进去", "想放弃", "压力", "难过", "抑郁"]
    ):
        targets.append("EmotionAgent")
        session.stage = "sprint"
        return {"target_agents": targets, "intent": "emotion", "is_service": False}

    if agent_enabled("SocraticAgent") and any(
        k in q for k in ["怎么做", "解题", "不会", "题目", "这道题", "别给答案"]
    ):
        targets.append("SocraticAgent")
        return {"target_agents": targets, "intent": "socratic", "is_service": False}

    if agent_enabled("PlanAgent") and any(k in q for k in ["计划", "规划", "复习安排", "月计划", "周计划"]):
        targets.append("PlanAgent")
        session.stage = "planning"
        return {"target_agents": targets, "intent": "planning", "is_service": False}

    if agent_enabled("SchoolAgent") and any(
        k in q for k in ["择校", "冲", "稳", "保", "985", "211", "报录比", "能报哪", "模考"]
    ):
        targets.append("SchoolAgent")
        session.stage = "selection"
        return {"target_agents": targets, "intent": "selection", "is_service": False}

    targets.append("PolicyAgent")
    intent = "policy"
    if any(k in q for k in ["复试线", "分数线", "多少分"]):
        intent = "score"
    elif any(k in q for k in ["确认", "报名", "截止"]):
        intent = "calendar"
        session.stage = "sprint"

    return {"target_agents": targets, "intent": intent, "is_service": False}


def _update_slots(query: str, session: SessionState) -> None:
    import re

    if "南大" in query or "南京大学" in query:
        session.slots["university_name"] = "南京大学"
    if "清华" in query:
        session.slots["university_name"] = "清华大学"
    if "北大" in query:
        session.slots["university_name"] = "北京大学"
    if "复旦" in query:
        session.slots["university_name"] = "复旦大学"
    if "计算机" in query:
        session.slots["major"] = "计算机"
    m = re.search(r"模考\s*(\d{3})", query)
    if m:
        session.slots["mock_score"] = int(m.group(1))
    m2 = re.search(r"(\d{3})分", query)
    if m2 and "mock_score" not in session.slots:
        session.slots["mock_score"] = int(m2.group(1))
