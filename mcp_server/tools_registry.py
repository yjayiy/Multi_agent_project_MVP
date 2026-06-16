# -*- coding: utf-8 -*-
"""MCP tool registry - full tool set."""

from __future__ import annotations

from typing import Any

from shared.types import SessionState
from tools import mcp_tools

TOOL_REGISTRY: dict[str, dict[str, Any]] = {
    "score_line_sql": {
        "description": "\u67e5\u8be2\u9662\u6821\u590d\u8bd5\u5206\u6570\u7ebf",
        "inputSchema": {
            "type": "object",
            "required": ["university_keyword"],
            "properties": {
                "university_keyword": {"type": "string"},
                "exam_year": {"type": "integer"},
            },
        },
    },
    "memory_search": {
        "description": "\u68c0\u7d22\u77e5\u8bc6\u5e93\uff0c\u8c03\u7528 memory_fetch \u591a\u8def\u53ec\u56de",
        "inputSchema": {
            "type": "object",
            "required": ["query"],
            "properties": {"query": {"type": "string"}, "exam_year": {"type": "integer"}, "intent": {"type": "string"}},
        },
    },
    "handoff_human": {
        "description": "\u8f6c\u63a5\u4eba\u5de5\u73ed\u4e3b\u4efb",
        "inputSchema": {"type": "object"},
    },
    "create_ticket": {
        "description": "\u521b\u5efa CRM \u5de5\u5355",
        "inputSchema": {"type": "object"},
    },
    "calc_score_diff": {
        "description": "\u8ba1\u7b97\u4e24\u6240\u9662\u6821\u5206\u6570\u7ebf\u5dee\u503c",
        "inputSchema": {
            "type": "object",
            "required": ["university_a", "university_b"],
            "properties": {"university_a": {"type": "string"}, "university_b": {"type": "string"}, "exam_year": {"type": "integer"}},
        },
    },
    "school_graph_query": {
        "description": "\u9662\u6821-\u4e13\u4e1a\u56fe\u8c31\u67e5\u8be2\uff08MySQL\uff09",
        "inputSchema": {"type": "object", "properties": {"university_name": {"type": "string"}, "major": {"type": "string"}}},
    },
    "plan_calendar_generate": {
        "description": "\u751f\u6210\u590d\u4e60\u65e5\u5386",
        "inputSchema": {"type": "object"},
    },
    "plan_calendar_adjust": {
        "description": "\u8c03\u6574\u590d\u4e60\u65e5\u5386",
        "inputSchema": {"type": "object"},
    },
    "socratic_tutor": {
        "description": "\u82cf\u683c\u62c9\u5e95\u5f0f\u5f15\u5bfc\u89e3\u9898",
        "inputSchema": {"type": "object"},
    },
}


def invoke_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {name}")
    if name == "memory_search":
        session = SessionState(
            user_id=str(arguments.get("user_id", "mcp")),
            session_id=str(arguments.get("session_id", "mcp")),
            exam_year=int(arguments.get("exam_year", 2025)),
        )
        return mcp_tools.memory_search(str(arguments.get("query", "")), session, intent=str(arguments.get("intent", "policy")))
    fn = getattr(mcp_tools, name, None)
    if not fn:
        raise ValueError(f"Not implemented: {name}")
    if name in ("handoff_human",):
        session = SessionState(user_id="mcp", session_id="mcp")
        session.messages = list(arguments.get("messages") or [])
        return fn(session, reason=str(arguments.get("reason", "\u7528\u6237\u8bf7\u6c42")))
    if name == "create_ticket":
        session = SessionState(user_id="mcp", session_id="mcp")
        return fn(session, reason=str(arguments.get("reason", "")), summary=str(arguments.get("summary", "")))
    return fn(**{k: v for k, v in arguments.items() if k not in ("user_id", "session_id")})
