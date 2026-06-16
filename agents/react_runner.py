# -*- coding: utf-8 -*-
"""Shared ReAct runner for domain agents."""

from __future__ import annotations

from config.yaml_loader import agent_config
from shared.llm import generate_with_llm
from shared.types import AgentResult, SessionState
from tools.tool_gateway import invoke_tool


def run_react_agent(
    agent_id: str,
    query: str,
    session: SessionState,
    system_prompt: str,
    memory_context: str,
    crag_level: str = "high",
) -> AgentResult:
    max_turns = int(agent_config(agent_id).get("max_react_turns", 3))
    empty = "\uff08\u7a7a\uff09"
    user = (
        f"\u3010\u68c0\u7d22\u8bb0\u5fc6\u3011\n{memory_context or empty}\n\n"
        f"\u3010\u7528\u6237\u95ee\u9898\u3011\n{query}\n\n"
        "\u8bf7\u6309\u4e09\u6bb5\u5f0f\u56de\u7b54\u3002"
        "\u82e5\u9700\u5de5\u5177\uff0c\u8f93\u51fa JSON\uff1a"
        '{"tool":"\u5de5\u5177\u540d","args":{...}}\uff0c\u5426\u5219\u76f4\u63a5\u56de\u7b54\u3002'
    )
    answer = generate_with_llm(system_prompt, user, history=session.messages)
    for _ in range(max_turns - 1):
        if '"tool"' not in answer and "tool" not in answer.lower():
            break
        tool_name, args = _parse_tool_call(answer)
        if not tool_name:
            break
        args["user_id"] = session.user_id
        args["session_id"] = session.session_id
        args["exam_year"] = session.exam_year
        args["slots"] = session.slots
        args["messages"] = session.messages
        result = invoke_tool(agent_id, tool_name, args)
        user = f"\u3010\u5de5\u5177\u56de\u6267\u3011\n{result}\n\n\u8bf7\u7ee7\u7eed\u56de\u7b54\u7528\u6237\u3002"
        answer = generate_with_llm(system_prompt, user, history=session.messages)

    disclaimer = "\u4ec5\u4f9b\u53c2\u8003"
    if crag_level == "medium" and disclaimer not in answer:
        answer += (
            "\n\n\u2462 \u6ce8\u610f\uff1a\u68c0\u7d22\u7f6e\u4fe1\u5ea6\u4e2d\u7b49\uff0c"
            "\u8bf7\u4ee5\u7814\u62db\u7f51/\u9662\u6821\u5b98\u7f51\u4e3a\u51c6\u3002"
        )

    return AgentResult(
        agent_id=agent_id,
        status="ok",
        answer=answer,
        memory_hit="rag",
        citations=[],
        crag_level=crag_level,  # type: ignore[arg-type]
    )


def _parse_tool_call(text: str) -> tuple[str, dict]:
    import json
    import re

    m = re.search(r"\{[^{}]*\"tool\"[^{}]*\}", text)
    if not m:
        return "", {}
    try:
        data = json.loads(m.group(0))
        return str(data.get("tool", "")), dict(data.get("args") or {})
    except Exception:
        return "", {}
