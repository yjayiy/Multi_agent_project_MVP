# -*- coding: utf-8 -*-
"""OpenClaw-style routing: bindings tier -> agentId + sessionKey."""

from __future__ import annotations

from pathlib import Path

import yaml

from agents.intent_router import route_intent
from orchestrator.openclaw.types import InboundEvent, ResolvedRoute
from shared.types import SessionState

ROOT = Path(__file__).resolve().parents[2]
BINDINGS_PATH = ROOT / "config" / "openclaw_bindings.yaml"


def _load_bindings() -> dict:
    if not BINDINGS_PATH.exists():
        return {}
    with BINDINGS_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def build_session_key(agent_id: str, user_id: str, session_id: str, channel: str = "api") -> str:
    """Canonical session line key (OpenClaw dmScope-style)."""
    return f"agent:{agent_id}:{channel}:{user_id}:{session_id}"


def resolve_agent_route(event: InboundEvent, session: SessionState) -> ResolvedRoute:
    """
    Map inbound event to agentId + sessionKey.
    Primary matcher: existing IntentRouter keywords; YAML bindings only refine default/policy routes.
    """
    route = route_intent(event.text, session)
    target_agents = list(route.get("target_agents", ["PolicyAgent"]))
    agent_id = target_agents[0]
    intent = str(route.get("intent", "policy"))
    matched_by: str = intent if intent in {
        "crisis", "service", "handoff", "emotion", "socratic", "planning", "selection",
        "policy", "score", "calendar", "wrong_repeat",
    } else "default"

    special_intents = {
        "crisis", "service", "handoff", "emotion", "socratic", "planning", "selection", "wrong_repeat",
    }

    cfg = _load_bindings()
    for binding in cfg.get("bindings", []):
        match = binding.get("match") or {}
        bid = binding.get("agent_id")
        if not bid:
            continue
        if match.get("intent") == intent:
            agent_id = bid
            target_agents = [bid]
            matched_by = "binding"
            break
        persona = match.get("persona")
        if persona and session.persona == persona and intent not in special_intents:
            agent_id = bid
            target_agents = [bid]
            matched_by = "binding"

    channel = event.channel or str(cfg.get("default_channel", "api"))
    session_key = build_session_key(agent_id, event.user_id, event.session_id, channel)
    main_key = build_session_key("main", event.user_id, event.session_id, channel)

    return ResolvedRoute(
        agent_id=agent_id,
        session_key=session_key,
        main_session_key=main_key,
        target_agents=target_agents,
        intent=intent,
        matched_by=matched_by,  # type: ignore[arg-type]
        is_service=bool(route.get("is_service", False)),
    )
