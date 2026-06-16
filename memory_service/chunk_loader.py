# -*- coding: utf-8 -*-
"""Load all chunk JSON by collection type."""

from __future__ import annotations

import json
from pathlib import Path

from config.settings import ROOT

SAMPLE_DIR = ROOT / "data" / "sample"

FILE_MAP = {
    "policy": ("policy_chunks.json", "policy_archive.json"),
    "school": ("school_chunks.json",),
    "questions": ("question_chunks.json",),
    "experience": ("experience_chunks.json",),
}


def load_faqs() -> list[dict]:
    files = ["faq.json", "faq_extended.json"]
    out: list[dict] = []
    seen: set[str] = set()
    for name in files:
        path = SAMPLE_DIR / name
        if not path.exists():
            continue
        for item in json.loads(path.read_text(encoding="utf-8")):
            fid = item.get("faq_id")
            if fid and fid not in seen:
                seen.add(fid)
                out.append(item)
    return out


def load_chunks(collection: str) -> list[dict]:
    chunks: list[dict] = []
    seen: set[str] = set()
    for name in FILE_MAP.get(collection, FILE_MAP["policy"]):
        path = SAMPLE_DIR / name
        if not path.exists():
            continue
        for item in json.loads(path.read_text(encoding="utf-8")):
            cid = item.get("chunk_id")
            if cid and cid not in seen:
                seen.add(cid)
                chunks.append(item)
    return chunks


def load_all_policy_chunks() -> list[dict]:
    return load_chunks("policy")
