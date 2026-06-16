# -*- coding: utf-8 -*-
from __future__ import annotations

import re

from config.settings import ROOT, settings

BLOCK_TERMS = ["包过", "保证上岸", "100%押中", "代考", "泄题"]
SERVICE_KEYWORDS = ["退费", "退课", "投诉", "退款", "发票", "合同"]
CRISIS_KEYWORDS = ["自杀", "不想活", "轻生"]


def load_policy_prompt() -> str:
    return load_prompt("policy_agent")


def load_prompt(name: str) -> str:
    path = ROOT / "prompts" / f"{name}.txt"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return f"你是 KaoyanAgent 的 {name}。"


def recent_chat_history(
    messages: list[dict[str, str]], max_turns: int = 5
) -> list[dict[str, str]]:
    """Return up to max_turns prior user/assistant pairs (excludes the latest user turn)."""
    prior = messages[:-1] if messages and messages[-1].get("role") == "user" else list(messages)
    return prior[-(max_turns * 2) :]


def generate_with_llm(
    system: str,
    user: str,
    history: list[dict[str, str]] | None = None,
    max_turns: int = 5,
) -> str:
    if not settings.use_llm:
        return _demo_compose(user, history=history, max_turns=max_turns)
    try:
        import dashscope
        from dashscope import Generation

        dashscope.api_key = settings.dashscope_api_key
        chat_messages: list[dict[str, str]] = [{"role": "system", "content": system}]
        for msg in recent_chat_history(history or [], max_turns=max_turns):
            role = msg.get("role", "user")
            if role in ("user", "assistant") and msg.get("content"):
                chat_messages.append({"role": role, "content": msg["content"]})
        chat_messages.append({"role": "user", "content": user})
        resp = Generation.call(
            model=settings.llm_model,
            messages=chat_messages,
            result_format="message",
            temperature=0.3,
        )
        if resp.status_code == 200:
            return resp.output.choices[0].message.content
        return f"[LLM 错误 {resp.status_code}] 请稍后重试或转人工。"
    except Exception as exc:
        return f"[LLM 异常] {exc}。已降级为模板回复。"


def _demo_compose(
    user: str,
    history: list[dict[str, str]] | None = None,
    max_turns: int = 5,
) -> str:
    prior = recent_chat_history(history or [], max_turns=max_turns)
    ctx = ""
    if prior:
        lines = [f"{m.get('role', 'user')}: {m.get('content', '')[:80]}" for m in prior]
        ctx = "\n【最近对话】\n" + "\n".join(lines) + "\n"
    return (
        "【演示模式/DEMO_MODE】\n"
        "① 已收到您的问题。\n"
        "② 依据：当前为本地演示，未调用通义百炼 API。请在 .env 设置 DASHSCOPE_API_KEY 并 DEMO_MODE=false。\n"
        f"{ctx}"
        f"③ 您的问题：{user[:200]}"
    )


def check_guardrail(answer: str, citations: list[str], memory_hit: str) -> tuple[bool, str]:
    from shared.guardrail import check_guardrail as _cg

    return _cg(answer, citations, memory_hit)
