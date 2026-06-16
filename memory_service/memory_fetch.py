# -*- coding: utf-8 -*-
"""MemoryService — full memory_fetch pipeline per plan §3."""

from __future__ import annotations

import hashlib
import json

import jieba
from rank_bm25 import BM25Okapi

from config.settings import settings
from config.yaml_loader import memory_config
from memory_service.chunk_loader import load_chunks, load_faqs
from memory_service.memory_formatter import format_memory_context
from memory_service.memory_router import memory_router
from memory_service.query_rewrite import decompose_sub_queries, normalize_query, rewrite_for_retrieval
from memory_service.rerank import crag_level, rerank
from shared.embeddings import embed_text
from shared.types import MemoryChunk, MemoryResult, SessionState

REJECT_TEMPLATE = (
    "库内暂无足够权威信息回答该问题，请补充院校/专业/年份，"
    "或查看研招网/院校官网，也可输入「转人工」联系班主任。"
)


class MemoryService:
    def __init__(self) -> None:
        self._faqs = load_faqs()
        self._local: dict[str, list[dict]] = {}
        self._bm25 = BM25Okapi([jieba.lcut(f["q"]) for f in self._faqs]) if self._faqs else None
        self._redis = None
        self._mysql = None
        if not settings.demo_mode:
            self._try_redis()
            self._try_mysql()

    def _local_chunks(self, route: str) -> list[dict]:
        if route not in self._local:
            self._local[route] = load_chunks(route if route != "episodes" else "experience")
        return self._local[route]

    def _try_redis(self) -> None:
        try:
            import redis

            self._redis = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                password=settings.redis_password or None,
                db=settings.redis_db,
                decode_responses=True,
                socket_connect_timeout=2,
            )
            self._redis.ping()
        except Exception:
            self._redis = None

    def _try_mysql(self) -> None:
        try:
            import pymysql

            self._mysql = pymysql.connect(
                host=settings.mysql_host,
                port=settings.mysql_port,
                user=settings.mysql_user,
                password=settings.mysql_password,
                database=settings.mysql_database,
                charset="utf8mb4",
                connect_timeout=3,
            )
        except Exception:
            self._mysql = None

    def memory_fetch(
        self,
        query: str,
        session: SessionState,
        route_hint: str | None = None,
        intent: str = "policy",
    ) -> MemoryResult:
        cfg = memory_config()
        q_norm = normalize_query(query)
        faq_hit = self._faq_pipeline(q_norm)
        if faq_hit:
            return faq_hit

        if session.env_state.faq_only or cfg.get("faq_only"):
            return MemoryResult(type="reject", reject_reason="faq_only", crag_level="low")

        sub_queries = decompose_sub_queries(query)
        if len(sub_queries) > 1:
            return self._merge_sub_fetch(sub_queries, session, route_hint, intent)

        return self._single_fetch(query, session, route_hint, intent)

    def _single_fetch(
        self,
        query: str,
        session: SessionState,
        route_hint: str | None,
        intent: str,
    ) -> MemoryResult:
        route = route_hint or memory_router(query, session, intent)
        q2 = rewrite_for_retrieval(query, session)
        sql_blocks = self._sql_lookup(query, session)
        rag_chunks: list[MemoryChunk] = []

        if settings.milvus_enabled and not session.env_state.degraded_mode:
            try:
                rag_chunks = self._milvus_hybrid(route, q2, session)
            except Exception as exc:
                print(f"[RAG warn] Milvus failed: {exc}")
                session.env_state.degraded_mode = True

        if not rag_chunks:
            rag_chunks = self._keyword_rag(route, q2, session)

        if sql_blocks and sql_blocks.memory_context:
            merged_ctx = sql_blocks.memory_context + rag_chunks
        else:
            merged_ctx = rag_chunks

        reranked = rerank(q2, merged_ctx)
        episodes: list[MemoryChunk] = []
        if session.persona == "retaker":
            episodes = self._episode_search(q2, session)

        if not reranked:
            return MemoryResult(type="reject", reject_reason="no_chunks", crag_level="low")

        level = crag_level(reranked[0].score)
        if level == "low":
            return MemoryResult(type="reject", reject_reason="low_confidence", crag_level="low")

        formatted = format_memory_context(
            sql_blocks.memory_context if sql_blocks else [],
            reranked,
            episodes,
        )
        return MemoryResult(
            type="sql" if sql_blocks else "rag",
            memory_context=reranked,
            citations=[c.chunk_id for c in reranked],
            crag_level=level,  # type: ignore[arg-type]
            formatted_context=formatted,
            degraded=session.env_state.degraded_mode,
        )

    def _merge_sub_fetch(
        self,
        sub_queries: list[str],
        session: SessionState,
        route_hint: str | None,
        intent: str,
    ) -> MemoryResult:
        all_chunks: list[MemoryChunk] = []
        for sq in sub_queries:
            r = self._single_fetch(sq, session, route_hint or "school", intent)
            if r.memory_context:
                all_chunks.extend(r.memory_context)
        all_chunks.sort(key=lambda x: x.score, reverse=True)
        top = all_chunks[:5]
        if not top or crag_level(top[0].score) == "low":
            return MemoryResult(type="reject", crag_level="low")
        formatted = format_memory_context([], top)
        return MemoryResult(
            type="rag",
            memory_context=top,
            citations=[c.chunk_id for c in top],
            crag_level=crag_level(top[0].score),  # type: ignore[arg-type]
            formatted_context=formatted,
        )

    def _faq_pipeline(self, q_norm: str) -> MemoryResult | None:
        key = f"faq:exact:{hashlib.md5(q_norm.encode()).hexdigest()[:16]}"
        if self._redis:
            try:
                cached = self._redis.get(key)
                if cached:
                    data = json.loads(cached)
                    return MemoryResult(
                        type="faq",
                        answer=data["a"],
                        citations=[data["faq_id"]],
                        crag_level="high",
                    )
            except Exception:
                pass

        if self._mysql:
            try:
                with self._mysql.cursor() as cur:
                    cur.execute(
                        "SELECT faq_id, canonical_a, source_url FROM t_faq_hot "
                        "WHERE status='published' AND canonical_q LIKE %s LIMIT 1",
                        (f"%{q_norm[:24]}%",),
                    )
                    row = cur.fetchone()
                    if row:
                        faq_id, ans, src = row
                        self._cache_faq(key, faq_id, ans)
                        return MemoryResult(
                            type="faq",
                            answer=ans,
                            citations=[faq_id],
                            memory_context=[MemoryChunk(faq_id, ans, 1.0, src or "", "faq")],
                            crag_level="high",
                        )
            except Exception:
                pass

        if not self._bm25 or not self._faqs:
            return None
        tokens = jieba.lcut(q_norm)
        scores = self._bm25.get_scores(tokens)
        if len(scores) == 0:
            return None
        best_idx = int(max(range(len(scores)), key=lambda i: scores[i]))
        best = float(scores[best_idx]) / (float(max(scores)) + 1e-6)
        thresh = float(memory_config().get("faq_bm25_threshold", settings.faq_bm25_threshold))
        if best >= thresh:
            item = self._faqs[best_idx]
            self._cache_faq(key, item["faq_id"], item["a"])
            return MemoryResult(
                type="faq",
                answer=item["a"],
                citations=[item["faq_id"]],
                memory_context=[
                    MemoryChunk(item["faq_id"], item["a"], best, item.get("source_url", ""), "faq")
                ],
                crag_level="high",
            )
        return None

    def _cache_faq(self, key: str, faq_id: str, answer: str) -> None:
        if not self._redis:
            return
        try:
            self._redis.setex(key, 3600, json.dumps({"faq_id": faq_id, "a": answer}, ensure_ascii=False))
        except Exception:
            pass

    def _milvus_hybrid(self, route: str, query: str, session: SessionState) -> list[MemoryChunk]:
        from shared.milvus_store import vector_search

        cfg = memory_config()
        top_k = int(cfg.get("milvus_top_k", settings.milvus_top_k))
        vec = embed_text(query)
        uni = session.slots.get("university_name")
        raw = vector_search(route, vec, top_k=top_k, exam_year=session.exam_year, university=uni)
        vw = float(cfg.get("hybrid_dense_weight", settings.hybrid_vector_weight))
        chunks: list[MemoryChunk] = []
        tokens = set(jieba.lcut(query))
        for hit in raw:
            overlap = sum(1 for t in tokens if len(t) > 1 and t in hit["content"])
            sparse = min(overlap * 0.1, 0.3)
            score = hit["vector_score"] * vw + sparse
            chunks.append(
                MemoryChunk(
                    hit["chunk_id"],
                    hit["content"],
                    score,
                    hit.get("source_url", ""),
                    hit.get("doc_type", route),
                    is_experience=route == "experience",
                )
            )
        return chunks

    def _keyword_rag(self, route: str, query: str, session: SessionState) -> list[MemoryChunk]:
        hits: list[MemoryChunk] = []
        tokens = set(jieba.lcut(query))
        for item in self._local_chunks(route):
            score = 0.5 if item.get("exam_year") == session.exam_year else 0.2
            overlap = sum(1 for w in tokens if len(w) > 1 and w in item["content"])
            score += overlap * 0.1
            if overlap > 0:
                hits.append(
                    MemoryChunk(
                        item["chunk_id"],
                        item["content"],
                        score,
                        item.get("source_url", ""),
                        item.get("doc_type", route),
                        is_experience=item.get("doc_type") == "experience",
                    )
                )
        hits.sort(key=lambda x: x.score, reverse=True)
        return hits[: int(memory_config().get("milvus_top_k", 20))]

    def _episode_search(self, query: str, session: SessionState) -> list[MemoryChunk]:
        if not settings.milvus_enabled:
            return []
        try:
            from shared.milvus_store import vector_search

            raw = vector_search("episodes", embed_text(query), top_k=2, exam_year=session.exam_year)
            return [
                MemoryChunk(r["chunk_id"], r["content"], r["vector_score"], r.get("source_url", ""), "episode")
                for r in raw
            ]
        except Exception:
            return []

    def _sql_lookup(self, query: str, session: SessionState) -> MemoryResult | None:
        if not self._mysql:
            return None
        if not any(k in query for k in ["复试线", "分数线", "多少分"]):
            return None
        uni = session.slots.get("university_name") or self._extract_university(query)
        if not uni:
            return None
        try:
            with self._mysql.cursor() as cur:
                cur.execute(
                    "SELECT university_name, major_name, exam_year, degree_type, total_score, source_doc "
                    "FROM t_score_line WHERE university_name LIKE %s ORDER BY exam_year DESC LIMIT 1",
                    (f"%{uni}%",),
                )
                row = cur.fetchone()
                if not row:
                    return None
                uni_n, major, year, deg, score, src = row
                content = f"{uni_n}{major}{year}年{deg}复试总分线：{score}分（来源：{src}）"
                cid = f"sql_{uni_n}_{year}"
                return MemoryResult(
                    type="sql",
                    memory_context=[MemoryChunk(cid, content, 1.0, src or "", "sql")],
                    citations=[cid],
                    crag_level="high",
                )
        except Exception:
            return None

    @staticmethod
    def _extract_university(query: str) -> str | None:
        for key, name in [
            ("南京大学", "南京大学"),
            ("南大", "南京大学"),
            ("清华", "清华大学"),
            ("北大", "北京大学"),
            ("复旦", "复旦大学"),
            ("浙大", "浙江大学"),
        ]:
            if key in query:
                return name
        return None


memory_service = MemoryService()
