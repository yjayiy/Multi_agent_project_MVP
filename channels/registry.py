# -*- coding: utf-8 -*-
"""Channel plugin registry (OpenClaw registerChannel analogue)."""

from __future__ import annotations

from channels.api_channel import ApiChannel
from channels.base import ChannelPlugin
from channels.webhook_channel import WebhookChannel

_REGISTRY: dict[str, ChannelPlugin] = {}


def register_channel(plugin: ChannelPlugin) -> None:
    _REGISTRY[plugin.name] = plugin


def get_channel(name: str) -> ChannelPlugin | None:
    return _REGISTRY.get(name)


def list_channels() -> list[str]:
    return sorted(_REGISTRY.keys())


def bootstrap_channels() -> None:
    if _REGISTRY:
        return
    register_channel(ApiChannel())
    register_channel(WebhookChannel())


bootstrap_channels()
