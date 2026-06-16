from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from shared.types import ChatRequest


@dataclass
class ChannelInbound:
    channel: str
    user_id: str
    session_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)
    history: list[dict[str, str]] = field(default_factory=list)


class ChannelPlugin(ABC):
    name: str = "base"

    @abstractmethod
    def normalize(self, raw: dict[str, Any]) -> ChannelInbound | None:
        """Provider raw event -> internal inbound."""

    def to_chat_request(self, inbound: ChannelInbound) -> ChatRequest:
        meta = dict(inbound.metadata)
        meta["channel"] = self.name
        return ChatRequest(
            user_id=inbound.user_id,
            session_id=inbound.session_id,
            query=inbound.text,
            exam_year=int(meta.get("exam_year", 2025)),
            persona=str(meta.get("persona", "fresh")),
            history=inbound.history,
            metadata=meta,
        )
