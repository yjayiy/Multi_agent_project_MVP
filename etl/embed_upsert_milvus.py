# -*- coding: utf-8 -*-
"""Upsert all collections into Milvus."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.settings import settings
from memory_service.chunk_loader import FILE_MAP, load_chunks
from shared.embeddings import embed_batch
from shared.milvus_store import ensure_collection, upsert_chunks

ROUTES = ("policy", "school", "questions", "experience")


def main() -> None:
    if not settings.milvus_enabled:
        print("Set MILVUS_ENABLED=true in .env first.")
        return

    total = 0
    for route in ROUTES:
        chunks = load_chunks(route)
        if not chunks:
            print(f"Skip empty collection: {route}")
            continue
        print(f"Embedding {len(chunks)} chunks for kaoyan_{route}...")
        vectors = embed_batch(c["content"] for c in chunks)
        ensure_collection(route, recreate=True)
        count = upsert_chunks(route, chunks, vectors)
        total += count
        print(f"  -> {count} upserted")

    print(f"Done. Total {total} chunks (index_version={settings.memory_index_version}).")


if __name__ == "__main__":
    main()
