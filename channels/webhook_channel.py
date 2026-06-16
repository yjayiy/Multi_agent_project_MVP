# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any

from channels.base import ChannelInbound, ChannelPlugin


class WebhookChannel(ChannelPlugin):
    name = "webhook"

    def normalize(self, raw: dict[str, Any]) -> ChannelInbound | None:
        text = str(raw.get("message") or raw.get("text") or "").strip()
        if not text:
            return None
        user = str(raw.get("from") or raw.get("user_id") or "webhook_user")
        session = str(raw.get("chat_id") or raw.get("session_id") or user)
        meta = dict(raw.get("metadata") or {})
        meta["provider"] = raw.get("provider", "webhook")
        return ChannelInbound(
            channel=self.name,
            user_id=user,
            session_id=session,
            text=text,
            metadata=meta,
            history=list(raw.get("history") or []),
        )
