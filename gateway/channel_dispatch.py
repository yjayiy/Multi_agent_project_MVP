# -*- coding: utf-8 -*-
"""Channel inbound -> Turn -> async/sync agent dispatch."""

from __future__ import annotations

from typing import Any

from channels.registry import get_channel
from gateway.async_runner import submit_agent_run
from orchestrator.graph import run_orchestrator


def dispatch_channel(
    channel_name: str,
    raw: dict[str, Any],
    *,
    async_run: bool = False,
) -> dict[str, Any]:
    plugin = get_channel(channel_name)
    if not plugin:
        return {"ok": False, "error": f"unknown channel: {channel_name}"}
    inbound = plugin.normalize(raw)
    if inbound is None:
        return {"ok": False, "error": "admission drop", "reason": "empty_or_invalid"}
    req = plugin.to_chat_request(inbound)
    if async_run:
        run_id = submit_agent_run(req)
        return {"ok": True, "async": True, "runId": run_id, "channel": channel_name}
    resp = run_orchestrator(req)
    return {
        "ok": True,
        "async": False,
        "channel": channel_name,
        "answer": resp.answer,
        "trace_id": resp.trace_id,
        "session_key": resp.session_key,
        "agent_ids": resp.agent_ids,
        "turn_stages": resp.turn_stages,
    }
