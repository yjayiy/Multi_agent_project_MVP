# -*- coding: utf-8 -*-
from __future__ import annotations

from memory_service.memory_fetch import memory_service
from shared.llm import generate_with_llm, load_prompt
from shared.types import AgentResult, SessionState
from tools.tool_gateway import invoke_tool

_ANSWER_KW = ["\u7ed9\u7b54\u6848", "\u76f4\u63a5\u8bf4", "\u544a\u8bc9\u6211"]


def run_socratic_agent(query: str, session: SessionState) -> AgentResult:
    session.socratic_step = min(session.socratic_step + 1, 5)
    mem = memory_service.memory_fetch(query, session, intent="socratic")
    ctx = mem.formatted_context or ""

    if session.socratic_step >= 5 and any(k in query for k in _ANSWER_KW):
        system = load_prompt("socratic_agent")
        answer = generate_with_llm(
            system,
            f"\u3010\u9898\u5e93\u53c2\u8003\u3011\n{ctx}\n\n"
            f"\u7528\u6237\u7b2c\u4e09\u6b21\u8981\u6c42\u7b54\u6848\uff0c\u7ed9\u51fa\u8981\u70b9\uff08\u975e\u5b8c\u6574\u6284\u9898\uff09\u3002\n"
            f"\u95ee\u9898\uff1a{query}",
            history=session.messages,
        )
        return AgentResult(agent_id="SocraticAgent", status="ok", answer=answer, memory_hit=mem.type)

    tool = invoke_tool(
        "SocraticAgent",
        "socratic_tutor",
        {"query": query, "step": session.socratic_step},
    )
    empty_ctx = "\uff08\u65e0\u540c\u7c7b\u9898\uff09"
    return AgentResult(
        agent_id="SocraticAgent",
        status="ok",
        answer=(
            f"\u2460 \u5f15\u5bfc\u7b2c{session.socratic_step}\u6b65\uff1a{tool.get('hint')}\n"
            f"\u2461 \u53c2\u8003\uff1a{ctx[:200] if ctx else empty_ctx}\n"
            "\u2462 \u7ee7\u7eed\u601d\u8003\u540e\u56de\u590d\uff0c\u6216\u7b2c\u4e09\u6b21\u660e\u786e\u8981\u6c42\u518d\u7ed9\u8981\u70b9\u3002"
        ),
        memory_hit=mem.type,
        citations=mem.citations,
    )
