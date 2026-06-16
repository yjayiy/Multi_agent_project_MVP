# -*- coding: utf-8 -*-
"""Text embedding for Milvus RAG (DashScope or local fallback)."""

from __future__ import annotations

import hashlib
import math
from typing import Iterable

import jieba

from config.settings import settings


def embed_text(text: str) -> list[float]:
    if settings.dashscope_api_key:
        vec = _dashscope_embed(text)
        if vec:
            return vec
    return _local_embed(text, settings.embedding_dim)


def embed_batch(texts: Iterable[str]) -> list[list[float]]:
    items = list(texts)
    if not items:
        return []
    if settings.dashscope_api_key:
        vecs = _dashscope_embed_batch(items)
        if vecs and len(vecs) == len(items):
            return vecs
    return [_local_embed(t, settings.embedding_dim) for t in items]


def _dashscope_embed(text: str) -> list[float] | None:
    try:
        import dashscope
        from dashscope import TextEmbedding

        dashscope.api_key = settings.dashscope_api_key
        resp = TextEmbedding.call(
            model=settings.embedding_model,
            input=text,
            dimension=settings.embedding_dim,
        )
        if resp.status_code == 200:
            return list(resp.output["embeddings"][0]["embedding"])
    except Exception as exc:
        print(f"[EMBED warn] DashScope single embed failed: {exc}")
    return None


def _dashscope_embed_batch(texts: list[str]) -> list[list[float]] | None:
    try:
        import dashscope
        from dashscope import TextEmbedding

        dashscope.api_key = settings.dashscope_api_key
        resp = TextEmbedding.call(
            model=settings.embedding_model,
            input=texts,
            dimension=settings.embedding_dim,
        )
        if resp.status_code == 200:
            return [list(item["embedding"]) for item in resp.output["embeddings"]]
    except Exception as exc:
        print(f"[EMBED warn] DashScope batch embed failed: {exc}")
    return None


def _local_embed(text: str, dim: int) -> list[float]:
    """Deterministic bag-of-words hash embedding for offline Milvus dev."""
    vec = [0.0] * dim
    for tok in jieba.lcut(text):
        if len(tok.strip()) < 2:
            continue
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]
