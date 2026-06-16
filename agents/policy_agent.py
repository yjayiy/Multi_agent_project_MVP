# -*- coding: utf-8 -*-
from __future__ import annotations

from config.settings import ROOT
from config.yaml_loader import agent_enabled
from memory_service.memory_fetch import REJECT_TEMPLATE, memory_service
from shared.llm import generate_with_llm, load_prompt
from shared.types import AgentResult, SessionState
from tools.tool_gateway import invoke_tool


def run_policy_agent(query: str, session: SessionState) -> AgentResult:
    mem = memory_service.memory_fetch(query, session, intent="policy")

    if mem.type == "faq" and mem.answer:
        return AgentResult(
            agent_id="PolicyAgent",
            status="ok",
            answer=mem.answer,
            memory_hit="faq",
            citations=mem.citations,
            crag_level=mem.crag_level,
        )

    if mem.type == "reject" or mem.crag_level == "low":
        return AgentResult(
            agent_id="PolicyAgent",
            status="reject",
            answer=REJECT_TEMPLATE,
            memory_hit="reject",
            crag_level="low",
        )

    ctx = mem.formatted_context or _format_ctx(mem)
    system = load_prompt("policy_agent")
    user = (
        f"【检索记忆】\n{ctx}\n\n【用户问题】\n{query}\n\n"
        "请按三段式输出，并引用 [^chunk_id]。"
    )
    answer = generate_with_llm(system, user, history=session.messages)

    if any(k in query for k in ["复试线", "分数线"]):
        tool = invoke_tool(
            "PolicyAgent",
            "score_line_sql",
            {"university_keyword": session.slots.get("university_name", ""), "exam_year": session.exam_year},
        )
        if tool.get("ok") and tool["content"] not in answer:
            answer += f"\n\n② 依据：{tool['content']}"

    if mem.crag_level == "medium" and "仅供参考" not in answer:
        answer += "\n\n③ 注意：检索置信度中等，请以官网为准。"

    return AgentResult(
        agent_id="PolicyAgent",
        status="ok",
        answer=answer,
        memory_hit=mem.type,
        citations=mem.citations,
        crag_level=mem.crag_level,
    )


def _format_ctx(mem) -> str:
    return "\n".join(f"[^{c.chunk_id}] {c.content}" for c in mem.memory_context)
