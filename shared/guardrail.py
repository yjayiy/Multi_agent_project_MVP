# -*- coding: utf-8 -*-
"""GuardrailService - citation, block terms, number grounding."""

from __future__ import annotations

import re

from config.yaml_loader import guardrail_config
from shared.llm import generate_with_llm

DEFAULT_BLOCK = ["\u5305\u8fc7", "\u4fdd\u8bc1\u4e0a\u5cb8", "100%\u6295\u4e2d", "\u4ee3\u8003", "\u6cc4\u9898"]


def block_terms() -> list[str]:
    cfg = guardrail_config()
    return list(cfg.get("block_terms") or DEFAULT_BLOCK)


def check_guardrail(
    answer: str,
    citations: list[str],
    memory_hit: str,
    crag_level: str = "none",
    memory_context_text: str = "",
) -> tuple[bool, str]:
    for term in block_terms():
        if term in answer:
            return False, f"\u62b1\u6b49\uff0c\u6211\u65e0\u6cd5\u63d0\u4f9b\u6d89\u53ca\u300c{term}\u300d\u7684\u5185\u5bb9\u3002\u8bf7\u8054\u7cfb\u4eba\u5de5\u73ed\u4e3b\u4efb\u3002"

    require_citation = guardrail_config().get("require_citation_policy", True)
    if require_citation and memory_hit in ("rag", "sql") and not citations:
        return False, "\u68c0\u7d22\u7ed3\u679c\u4e0d\u8db3\uff0c\u8bf7\u67e5\u770b\u7814\u62db\u7f51\u6216\u8f6c\u4eba\u5de5\u3002"

    if memory_hit == "reject" or crag_level == "low":
        if re.search(r"\d{3,4}", answer):
            return False, "\u5e93\u5185\u6682\u65e0\u53ef\u9760\u6570\u636e\uff0c\u8bf7\u8865\u5145\u4fe1\u606f\u6216\u8f6c\u4eba\u5de5\u3002"

    if memory_context_text and memory_hit in ("rag", "sql"):
        nums_in_answer = set(re.findall(r"\d{3,4}", answer))
        nums_in_ctx = set(re.findall(r"\d{3,4}", memory_context_text))
        extra = nums_in_answer - nums_in_ctx
        if extra and memory_hit == "rag":
            return False, "\u56de\u7b54\u4e2d\u7684\u6570\u5b57\u672a\u5728\u68c0\u7d22\u8bb0\u5fc6\u4e2d\u627e\u5230\u4f9d\u636e\uff0c\u5df2\u62e6\u622a\u3002\u8bf7\u67e5\u770b\u5b98\u7f51\u6216\u8f6c\u4eba\u5de5\u3002"

    return True, answer


def guardrail_with_rewrite(
    answer: str,
    citations: list[str],
    memory_hit: str,
    memory_context_text: str,
    crag_level: str = "none",
) -> tuple[bool, str]:
    ok, final = check_guardrail(answer, citations, memory_hit, crag_level, memory_context_text)
    if ok:
        return True, final
    if memory_hit in ("rag", "sql") and citations:
        system = "\u4f60\u662f\u5b89\u5168\u5ba1\u6838\u52a9\u624b\u3002\u6839\u636e\u68c0\u7d22\u8bb0\u5fc6\u91cd\u5199\u56de\u7b54\uff0c\u4fdd\u7559 citation\uff0c\u5220\u9664\u65e0\u4f9d\u636e\u6570\u5b57\u3002"
        user = f"\u3010\u8bb0\u5fc6\u3011\n{memory_context_text[:2000]}\n\n\u3010\u5f85\u4fee\u6b63\u3011\n{answer}"
        rewritten = generate_with_llm(system, user)
        ok2, final2 = check_guardrail(rewritten, citations, memory_hit, crag_level, memory_context_text)
        if ok2:
            return True, final2
    return False, final
