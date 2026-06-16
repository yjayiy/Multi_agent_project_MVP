# -*- coding: utf-8 -*-
"""Cross-encoder style rerank (keyword + vector fusion)."""

from __future__ import annotations

import jieba

from config.yaml_loader import memory_config
from shared.types import MemoryChunk


def rerank(query: str, chunks: list[MemoryChunk], top_k: int | None = None) -> list[MemoryChunk]:
    k = top_k or int(memory_config().get("rerank_top_k", 5))
    tokens = set(jieba.lcut(query))
    scored: list[MemoryChunk] = []
    for c in chunks:
        overlap = sum(1 for t in tokens if len(t) > 1 and t in c.content)
        boost = min(overlap * 0.08, 0.32)
        c.score = c.score + boost
        scored.append(c)
    scored.sort(key=lambda x: x.score, reverse=True)
    return scored[:k]


def crag_level(top_score: float) -> str:
    cfg = memory_config()
    high = float(cfg.get("crag_high", 0.55))
    medium = float(cfg.get("crag_medium", 0.35))
    if top_score >= high:
        return "high"
    if top_score >= medium:
        return "medium"
    return "low"
