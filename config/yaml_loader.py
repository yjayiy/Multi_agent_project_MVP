# -*- coding: utf-8 -*-
"""Load kaoyan_multi_agent.yaml and expose as dict."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from config.settings import ROOT

YAML_PATH = ROOT / "config" / "kaoyan_multi_agent.yaml"


@lru_cache(maxsize=1)
def load_multi_agent_config() -> dict[str, Any]:
    if not YAML_PATH.exists():
        return {}
    return yaml.safe_load(YAML_PATH.read_text(encoding="utf-8")) or {}


def agent_config(agent_id: str) -> dict[str, Any]:
    cfg = load_multi_agent_config()
    return (cfg.get("agents") or {}).get(agent_id) or {}


def agent_enabled(agent_id: str) -> bool:
    return bool(agent_config(agent_id).get("enabled", False))


def memory_config() -> dict[str, Any]:
    return load_multi_agent_config().get("memory_service") or {}


def guardrail_config() -> dict[str, Any]:
    return load_multi_agent_config().get("guardrail") or {}


def orchestrator_config() -> dict[str, Any]:
    return load_multi_agent_config().get("orchestrator") or {}


def a2a_config() -> dict[str, Any]:
    return load_multi_agent_config().get("a2a") or {}
