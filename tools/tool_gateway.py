# -*- coding: utf-8 -*-
"""MCP tools + ToolGateway whitelist."""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from typing import Any

import httpx

from config.settings import settings
from config.yaml_loader import agent_config
from shared.types import SessionState

AGENT_TOOL_WHITELIST: dict[str, list[str]] = {
    "PolicyAgent": ["memory_search", "score_line_sql"],
    "HandoffAgent": ["handoff_human", "create_ticket"],
    "SchoolAgent": ["memory_search", "score_line_sql", "calc_score_diff", "school_graph_query"],
    "PlanAgent": ["plan_calendar_generate", "plan_calendar_adjust", "memory_search"],
    "SocraticAgent": ["memory_search", "socratic_tutor"],
    "EmotionAgent": ["handoff_human"],
}


def invoke_tool(agent_id: str, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    allowed = AGENT_TOOL_WHITELIST.get(agent_id, [])
    if tool_name not in allowed:
        return {"ok": False, "error": f"Tool {tool_name} not allowed for {agent_id}"}
    from tools import mcp_tools

    fn = getattr(mcp_tools, tool_name, None)
    if not fn:
        return {"ok": False, "error": f"Unknown tool {tool_name}"}
    try:
        if tool_name == "memory_search":
            session = _session_from_args(arguments)
            return fn(str(arguments.get("query", "")), session)
        if tool_name in ("score_line_sql", "calc_score_diff", "school_graph_query"):
            return fn(**{k: v for k, v in arguments.items() if k != "agent_id"})
        if tool_name in ("handoff_human", "create_ticket"):
            session = _session_from_args(arguments)
            return fn(session, reason=str(arguments.get("reason", "\u7528\u6237\u8bf7\u6c42")))
        if tool_name in ("plan_calendar_generate", "plan_calendar_adjust", "socratic_tutor"):
            return fn(**arguments)
        return fn(**arguments)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def _session_from_args(args: dict[str, Any]) -> SessionState:
    s = SessionState(
        user_id=str(args.get("user_id", "tool")),
        session_id=str(args.get("session_id", "tool")),
        exam_year=int(args.get("exam_year", 2025)),
        persona=str(args.get("persona", "fresh")),
    )
    s.slots = dict(args.get("slots") or {})
    s.messages = list(args.get("messages") or [])
    return s


def agent_tools(agent_id: str) -> list[str]:
    cfg = agent_config(agent_id)
    return list(cfg.get("tools") or AGENT_TOOL_WHITELIST.get(agent_id, []))
