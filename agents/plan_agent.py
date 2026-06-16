# -*- coding: utf-8 -*-
from __future__ import annotations

from shared.llm import load_prompt
from shared.types import AgentResult, SessionState
from tools.tool_gateway import invoke_tool

_ADJUST_KW = ["\u592a\u96be", "\u8c03\u6574", "\u51cf\u91cf", "\u6539\u8ba1\u5212"]


def run_plan_agent(query: str, session: SessionState) -> AgentResult:
    load_prompt("plan_agent")
    if any(k in query for k in _ADJUST_KW):
        tool = invoke_tool(
            "PlanAgent",
            "plan_calendar_adjust",
            {"plan": session.slots.get("last_plan", []), "feedback": query},
        )
        session.slots["last_plan"] = tool.get("plan", [])
        return AgentResult(
            agent_id="PlanAgent",
            status="ok",
            answer=(
                f"\u5df2\u8c03\u6574\u590d\u4e60\u8ba1\u5212\uff1a\n{tool}\n\n"
                "\u2462 \u6ce8\u610f\uff1a\u53ef\u6839\u636e\u6bcf\u65e5\u6253\u5361\u53cd\u9988\u7ee7\u7eed\u5fae\u8c03\u6216\u8f6c\u4eba\u5de5\u3002"
            ),
            memory_hit="none",
        )

    tool = invoke_tool(
        "PlanAgent",
        "plan_calendar_generate",
        {"exam_year": session.exam_year, "stage": session.stage, "weeks": 4},
    )
    session.slots["last_plan"] = tool.get("plan", [])
    session.stage = "planning"
    return AgentResult(
        agent_id="PlanAgent",
        status="ok",
        answer=(
            f"\u2460 \u5df2\u751f\u6210\u672a\u67654\u5468\u590d\u4e60\u8ba1\u5212\uff08{session.exam_year}\u8003\u7814\uff09\u3002\n"
            f"\u2461 \u4f9d\u636e\uff1a\u5012\u6392\u65e5\u5386 + \u5f53\u524d\u9636\u6bb5 {session.stage}\u3002\n"
            f"\u2462 \u8ba1\u5212\u8be6\u60c5\uff1a{tool.get('plan')}\n"
            "\u82e5\u89c9\u5f97\u592a\u96be\uff0c\u8bf7\u56de\u590d\u300c\u592a\u96be\u300d\u81ea\u52a8\u51cf\u91cf\u3002"
        ),
        memory_hit="none",
    )
