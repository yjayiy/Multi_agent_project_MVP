# -*- coding: utf-8 -*-
"""Merge multi-agent responses."""

from __future__ import annotations

from config.yaml_loader import orchestrator_config
from shared.types import AgentResult


def merge_responses(results: list[AgentResult]) -> AgentResult:
    if len(results) == 1:
        return results[0]

    strategy = orchestrator_config().get("merge_strategy", "section_by_intent")
    if strategy == "section_by_intent":
        parts = [f"\u3010{r.agent_id}\u3011\n{r.answer}" for r in results]
        answer = "\n\n".join(parts)
    else:
        answer = "\n".join(r.answer for r in results)

    return AgentResult(
        agent_id=",".join(r.agent_id for r in results),
        status="ok",
        answer=answer,
        memory_hit=results[0].memory_hit,
        citations=sum([r.citations for r in results], []),
        handoff=any(r.handoff for r in results),
        crag_level=results[0].crag_level,
    )
