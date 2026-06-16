from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from shared.types import ChatRequest, PerceptionPayload, SessionState

TurnStatus = Literal["dispatch", "drop", "handled"]
MatchedBy = Literal[
    "crisis",
    "service",
    "handoff",
    "emotion",
    "socratic",
    "planning",
    "selection",
    "policy",
    "default",
    "binding",
]


@dataclass
class InboundEvent:
    user_id: str
    session_id: str
    channel: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)
    history: list[dict[str, str]] = field(default_factory=list)


@dataclass
class ResolvedRoute:
    agent_id: str
    session_key: str
    main_session_key: str
    target_agents: list[str]
    intent: str
    matched_by: MatchedBy
    is_service: bool = False


@dataclass
class AssembledContext:
    messages: list[dict[str, str]]
    system_additions: str
    token_estimate: int


@dataclass
class TurnContext:
    request: ChatRequest
    event: InboundEvent
    perception: PerceptionPayload
    route: ResolvedRoute
    session: SessionState
    context: AssembledContext
    stages: list[str] = field(default_factory=list)


@dataclass
class TurnOutcome:
    status: TurnStatus
    context: TurnContext | None = None
    drop_reason: str = ""
    stages: list[str] = field(default_factory=list)
