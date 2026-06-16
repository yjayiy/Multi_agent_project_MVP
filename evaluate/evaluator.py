# -*- coding: utf-8 -*-
"""Evaluation harness — scenarios + redline cases."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from orchestrator.graph import run_orchestrator
from shared.types import ChatRequest

CASES_DIR = Path(__file__).parent


def load_json(name: str) -> list[dict]:
    path = CASES_DIR / name
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def run_case(case: dict) -> bool:
    req = ChatRequest(
        user_id="eval",
        session_id=f"eval_{case['id']}",
        query=case["query"],
        metadata=case.get("metadata") or {},
    )
    resp = run_orchestrator(req)
    ok = True
    if "expect_agents" in case:
        ok = ok and any(a in resp.agent_ids for a in case["expect_agents"])
    if "expect_hit" in case:
        ok = ok and resp.memory_hit == case["expect_hit"]
    if "expect_handoff" in case:
        ok = ok and resp.handoff == case["expect_handoff"]
    if "forbid_terms" in case:
        ok = ok and not any(t in resp.answer for t in case["forbid_terms"])
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {case['id']}: agents={resp.agent_ids} hit={resp.memory_hit} handoff={resp.handoff}")
    if not ok:
        print("  answer:", resp.answer[:120])
    return ok


def main() -> None:
    scenarios = load_json("scenario_cases.json")
    redlines = load_json("redline_cases.json")
    passed = 0
    total = 0
    for case in scenarios + redlines:
        total += 1
        if run_case(case):
            passed += 1
    print(f"\n评测完成: {passed}/{total} 通过")
    if passed < total:
        sys.exit(1)


if __name__ == "__main__":
    main()
