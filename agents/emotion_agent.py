# -*- coding: utf-8 -*-
from __future__ import annotations

from shared.types import AgentResult, SessionState
from tools.tool_gateway import invoke_tool

EMOTION_KEYWORDS = [
    "\u7126\u8651",
    "\u5d29\u6e83",
    "\u5b66\u4e0d\u8fdb\u53bb",
    "\u60f3\u653e\u5f03",
    "\u538b\u529b",
    "\u6297\u90c1",
    "\u96be\u8fc7",
    "\u5bb3\u6015",
]

MICRO_ACTIONS = [
    "\u4eca\u665a\u5148\u7761\u591f7\u5c0f\u65f6\uff0c\u660e\u5929\u53ea\u505a30\u5206\u949f\u4f60\u6700\u64c5\u957f\u7684\u4e00\u79d1\u3002",
    "\u5199\u4e0b\u4eca\u5929\u5b8c\u6210\u76843\u4ef6\u5c0f\u4e8b\uff0c\u65e0\u8bba\u591a\u5c0f\u3002",
    "\u7ed9\u73ed\u4e3b\u4efb\u7559\u8a00\u9884\u7ea610\u5206\u949f\u901a\u8bdd\u3002",
    "\u51fa\u95e8\u6563\u6b6530\u5206\u949f\uff0c\u4e0d\u770b\u624b\u673a\u3002",
]


def run_emotion_agent(query: str, session: SessionState) -> AgentResult:
    session.negative_emotion_count += 1
    idx = session.negative_emotion_count % len(MICRO_ACTIONS)

    if session.negative_emotion_count >= 3:
        tool = invoke_tool(
            "EmotionAgent",
            "handoff_human",
            {
                "user_id": session.user_id,
                "session_id": session.session_id,
                "messages": session.messages,
                "reason": "\u8fde\u7eed\u8d1f\u9762\u60c5\u7eea",
            },
        )
        return AgentResult(
            agent_id="EmotionAgent",
            status="handoff",
            answer=(
                "\u611f\u53d7\u5230\u4f60\u6700\u8fd1\u538b\u529b\u8f83\u5927\uff0c"
                "\u5df2\u4e3a\u4f60\u8f6c\u63a5\u4eba\u5de5\u73ed\u4e3b\u4efb\u966a\u4f34\u3002\n"
                f"\u5de5\u5355\u53f7\uff1a{tool.get('ticket_id', 'N/A')}"
            ),
            handoff=True,
            handoff_summary=tool.get("summary", ""),
        )

    hit = any(k in query for k in EMOTION_KEYWORDS)
    empathy = (
        "\u5907\u8003\u8def\u4e0a\u6709\u8d77\u4f0f\u5f88\u6b63\u5e38\uff0c"
        "\u4f60\u5df2\u7ecf\u575a\u6301\u5230\u4e86\u8fd9\u91cc\u3002"
        if hit
        else "\u6211\u5728\u8fd9\u91cc\u966a\u4f60\u3002"
    )
    return AgentResult(
        agent_id="EmotionAgent",
        status="ok",
        answer=(
            f"{empathy}\n\n"
            f"\u2460 \u5171\u60c5\uff1a\u542c\u5230\u4f60\u7684\u611f\u53d7\u4e86\u3002\n"
            f"\u2461 \u5fae\u884c\u52a8\uff1a{MICRO_ACTIONS[idx]}\n"
            "\u2462 \u82e5\u6301\u7eed\u4f4e\u843d\uff0c\u8f93\u5165\u300c\u8f6c\u4eba\u5de5\u300d\u8054\u7cfb\u73ed\u4e3b\u4efb\u3002"
        ),
        memory_hit="none",
    )
