# -*- coding: utf-8 -*-
from __future__ import annotations

from agents.react_runner import run_react_agent
from memory_service.memory_fetch import REJECT_TEMPLATE, memory_service
from shared.llm import load_prompt
from shared.types import AgentResult, SessionState


def run_school_agent(query: str, session: SessionState) -> AgentResult:
    mem = memory_service.memory_fetch(query, session, intent="selection")
    if mem.type == "reject" or mem.crag_level == "low":
        if not session.slots.get("mock_score"):
            return AgentResult(
                agent_id="SchoolAgent",
                status="need_clarify",
                answer=(
                    "\u8bf7\u8865\u5145\uff1a\u672c\u79d1\u9662\u6821\u3001\u76ee\u6807\u4e13\u4e1a\u3001"
                    "\u9884\u4f30\u5206\u6570\uff08\u6a21\u8003/\u521d\u8bd5\uff09\u3001\u5730\u57df\u504f\u597d\uff0c"
                    "\u4ee5\u4fbf\u7ed9\u51fa\u51b2/\u7a33/\u4fdd\u5efa\u8bae\u3002"
                ),
                memory_hit="reject",
            )
        return AgentResult(
            agent_id="SchoolAgent",
            status="reject",
            answer=REJECT_TEMPLATE,
            memory_hit="reject",
        )

    ctx = mem.formatted_context
    score = session.slots.get("mock_score")
    rule_hint = _chong_wen_bao(int(score)) if score else ""

    system = load_prompt("school_agent")
    result = run_react_agent("SchoolAgent", query, session, system, ctx + "\n" + rule_hint, mem.crag_level)
    result.memory_hit = mem.type
    result.citations = mem.citations
    result.answer += (
        "\n\n\u2462 \u6ce8\u610f\uff1a\u4ee5\u4e0a\u4e3a\u57fa\u4e8e\u516c\u5f00\u6570\u636e\u7684\u53c2\u8003\u5efa\u8bae\uff0c"
        "\u4e0d\u6784\u6210\u5f55\u53d6\u627f\u8bfa\u3002\u6bcf\u6863\u9662\u6821\u8bf7\u67e5\u770b [^citation] \u6765\u6e90\u3002"
    )
    return result


def _chong_wen_bao(score: int) -> str:
    if score >= 380:
        return (
            "\u3010\u89c4\u5219\u5f15\u64ce\u3011\u5206\u6570\u2265380\uff1a"
            "\u51b2\u5c42985\u9876\u5c16\u8ba1\u7b97\u673a\uff1b\u7a33\u5c42985/\u5f3a211\uff1b\u4fdd\u5c42211\u3002"
        )
    if score >= 340:
        return (
            "\u3010\u89c4\u5219\u5f15\u64ce\u3011\u5206\u6570340-379\uff1a"
            "\u51b2\u5c42985\uff1b\u7a33\u5c42211\uff1b\u4fdd\u5c42\u53cc\u975e\u5f3a\u6821\u3002"
        )
    return (
        "\u3010\u89c4\u5219\u5f15\u64ce\u3011\u5206\u6570<340\uff1a"
        "\u51b2\u5c42211\uff1b\u7a33\u5c42\u53cc\u975e\uff1b\u4fdd\u5c42\u672c\u6821\u6216\u8c03\u5242\u5907\u9009\u3002"
    )
