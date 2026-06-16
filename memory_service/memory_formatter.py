# -*- coding: utf-8 -*-
"""Format memory_context for brain prompt injection."""

from __future__ import annotations

from config.yaml_loader import memory_config
from shared.types import MemoryChunk


def format_memory_context(
    sql_blocks: list[MemoryChunk],
    rag_blocks: list[MemoryChunk],
    episodes: list[MemoryChunk] | None = None,
) -> str:
    lines: list[str] = []
    if sql_blocks:
        lines.append("\u3010\u7ed3\u6784\u5316\u4e8b\u5b9e\u00b7SQL\u3011\uff08\u7f6e\u9876\uff0c\u4e0d\u53ef\u6539\u5199\u6570\u5b57\uff09")
        for c in sql_blocks:
            lines.append(f"- {c.content}\uff08source: {c.chunk_id}\uff09")
    if rag_blocks:
        lines.append("\u3010\u68c0\u7d22\u8bb0\u5fc6\u00b7\u5b98\u65b9/\u7b80\u7ae0\u3011")
        for c in rag_blocks:
            is_exp = c.is_experience or c.doc_type == "experience"
            tag = "\u7ecf\u9a8c" if is_exp else "\u5b98\u65b9"
            suffix = "\uff08\u4ec5\u4f9b\u53c2\u8003\uff0c\u975e\u5b98\u65b9\uff09" if is_exp else ""
            lines.append(f"[^{c.chunk_id}] ({tag}){suffix}\n{c.content}")
    if episodes:
        lines.append("\u3010\u5386\u53f2\u6848\u4f8b\u00b7\u60c5\u8282\u8bb0\u5fc6\u3011\uff08\u4ec5\u4f9b\u53c2\u8003\uff09")
        for c in episodes:
            lines.append(f"[^{c.chunk_id}] {c.content}")
    text = "\n\n".join(lines)
    max_chars = int(memory_config().get("context_max_tokens", 4096)) * 2
    return text[:max_chars]
