# -*- coding: utf-8 -*-
"""Milvus multi-collection long-term memory."""

from __future__ import annotations

import time
from typing import Any

from config.settings import settings

VECTOR_FIELD = "dense_vector"
COLLECTIONS = ("policy", "school", "questions", "experience", "episodes")


def collection_name(route: str) -> str:
    if route in COLLECTIONS:
        return f"kaoyan_{route}"
    return "kaoyan_policy"


def connect_milvus(alias: str = "default") -> None:
    from pymilvus import connections

    connections.connect(alias=alias, uri=settings.milvus_uri)


def ensure_collection(route: str = "policy", recreate: bool = False):
    from pymilvus import Collection, CollectionSchema, DataType, FieldSchema, utility

    name = collection_name(route)
    connect_milvus()
    if utility.has_collection(name):
        if recreate:
            utility.drop_collection(name)
        else:
            col = Collection(name)
            col.load()
            return col

    fields = [
        FieldSchema(name="chunk_id", dtype=DataType.VARCHAR, is_primary=True, max_length=64),
        FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=8192),
        FieldSchema(name="exam_year", dtype=DataType.INT32),
        FieldSchema(name="doc_type", dtype=DataType.VARCHAR, max_length=32),
        FieldSchema(name="source_url", dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name="university_name", dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name="index_version", dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name="expire_date", dtype=DataType.INT64),
        FieldSchema(name=VECTOR_FIELD, dtype=DataType.FLOAT_VECTOR, dim=settings.embedding_dim),
    ]
    schema = CollectionSchema(fields, description=f"Kaoyan {route} memory")
    col = Collection(name, schema)
    col.create_index(
        VECTOR_FIELD,
        {"metric_type": "COSINE", "index_type": "HNSW", "params": {"M": 16, "efConstruction": 200}},
    )
    col.load()
    return col


def upsert_chunks(route: str, chunks: list[dict], vectors: list[list[float]]) -> int:
    col = ensure_collection(route, recreate=False)
    ids, contents, years, doc_types, urls, unis, versions, expires, vecs = [], [], [], [], [], [], [], [], []
    version = settings.memory_index_version
    now = int(time.time())
    for item, vec in zip(chunks, vectors):
        ids.append(item["chunk_id"])
        contents.append(item["content"])
        years.append(int(item.get("exam_year", 2025)))
        doc_types.append(str(item.get("doc_type", route)))
        urls.append(str(item.get("source_url", "")))
        unis.append(str(item.get("university_name", "")))
        versions.append(version)
        expires.append(int(item.get("expire_date", now + 86400 * 365 * 3)))
        vecs.append(vec)
    col.insert([ids, contents, years, doc_types, urls, unis, versions, expires, vecs])
    col.flush()
    col.load()
    return len(ids)


def build_expr(exam_year: int | None, university: str | None = None) -> str:
    parts = [f'index_version == "{settings.memory_index_version}"', f"expire_date > {int(time.time())}"]
    if exam_year:
        parts.append(f"exam_year in [{exam_year}, {exam_year - 1}, {exam_year - 2}]")
    if university:
        parts.append(f'university_name like "%{university}%"')
    return " and ".join(parts)


def vector_search(
    route: str,
    query_vector: list[float],
    top_k: int = 20,
    exam_year: int | None = None,
    university: str | None = None,
) -> list[dict[str, Any]]:
    from pymilvus import Collection, utility

    connect_milvus()
    name = collection_name(route)
    if not utility.has_collection(name):
        return []
    col = Collection(name)
    col.load()
    expr = build_expr(exam_year, university)
    results = col.search(
        data=[query_vector],
        anns_field=VECTOR_FIELD,
        param={"metric_type": "COSINE", "params": {"ef": 64}},
        limit=top_k,
        expr=expr,
        output_fields=["chunk_id", "content", "exam_year", "doc_type", "source_url", "university_name"],
    )
    hits: list[dict[str, Any]] = []
    for group in results:
        for hit in group:
            sim = max(1.0 - float(hit.distance), 0.0)
            hits.append(
                {
                    "chunk_id": hit.entity.get("chunk_id"),
                    "content": hit.entity.get("content"),
                    "exam_year": hit.entity.get("exam_year"),
                    "doc_type": hit.entity.get("doc_type") or route,
                    "source_url": hit.entity.get("source_url") or "",
                    "university_name": hit.entity.get("university_name") or "",
                    "vector_score": sim,
                }
            )
    return hits
