# -*- coding: utf-8 -*-
from __future__ import annotations

from shared.types import AgentResult, SessionState
from tools.tool_gateway import invoke_tool


def run_handoff_agent(query: str, session: SessionState, reason: str = "用户请求") -> AgentResult:
    tool = invoke_tool(
        "HandoffAgent",
        "handoff_human",
        {
            "user_id": session.user_id,
            "session_id": session.session_id,
            "messages": session.messages,
            "reason": reason,
        },
    )
    if tool.get("ok"):
        answer = (
            "已为您转接人工班主任，请稍候。\n"
            f"工单号：{tool.get('ticket_id', 'N/A')}\n"
            "我们已同步最近6轮会话摘要，老师将尽快联系您。"
        )
    else:
        answer = "转人工请求已记录，请拨打机构客服热线或联系班主任。"
    return AgentResult(
        agent_id="HandoffAgent",
        status="handoff",
        answer=answer,
        memory_hit="none",
        handoff=True,
        handoff_summary=tool.get("summary", ""),
    )
