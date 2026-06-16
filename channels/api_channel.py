# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any

from channels.base import ChannelInbound, ChannelPlugin


class ApiChannel(ChannelPlugin):
    name = "api"

    def normalize(self, raw: dict[str, Any]) -> ChannelInbound | None:
        text = str(raw.get("query") or raw.get("text") or "").strip()
        if not text:
            return None
        return ChannelInbound(
            channel=self.name,
            user_id=str(raw.get("user_id", "demo_user")),
            session_id=str(raw.get("session_id", "demo_session")),
            text=text,
            metadata=dict(raw.get("metadata") or {}),
            history=list(raw.get("history") or []),
        )
