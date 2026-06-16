from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


MemoryHitType = Literal["faq", "rag", "reject", "sql", "none"]
AgentStatus = Literal["ok", "reject", "need_clarify", "handoff"]
CRAGLevel = Literal["high", "medium", "low", "none"]
StageType = Literal["selection", "planning", "sprint", "adjust"]


@dataclass
class MemoryChunk:
    chunk_id: str
    content: str
    score: float = 0.0
    source_url: str = ""
    doc_type: str = ""
    is_experience: bool = False


@dataclass
class MemoryResult:
    type: MemoryHitType
    memory_context: list[MemoryChunk] = field(default_factory=list)
    answer: str | None = None
    citations: list[str] = field(default_factory=list)
    degraded: bool = False
    crag_level: CRAGLevel = "none"
    reject_reason: str = ""
    formatted_context: str = ""


@dataclass
class AgentResult:
    agent_id: str
    status: AgentStatus
    answer: str
    memory_hit: MemoryHitType = "none"
    citations: list[str] = field(default_factory=list)
    handoff: bool = False
    handoff_summary: str = ""
    crag_level: CRAGLevel = "none"


@dataclass
class ChatRequest:
    user_id: str
    session_id: str
    query: str
    exam_year: int = 2025
    persona: str = "fresh"
    history: list[dict[str, str]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ChatResponse:
    answer: str
    citations: list[str]
    memory_hit: str
    agent_ids: list[str]
    handoff: bool
    trace_id: str
    delegate_path: list[str]
    degraded: bool = False
    crag_level: str = "none"
    ticket_id: str = ""
    session_key: str = ""
    matched_by: str = ""
    turn_stages: list[str] = field(default_factory=list)


@dataclass
class EnvState:
    stage: StageType = "sprint"
    calendar_node: str | None = None
    handoff_pending: bool = False
    degraded_mode: bool = False
    faq_only: bool = False


@dataclass
class SessionState:
    user_id: str
    session_id: str
    exam_year: int = 2025
    persona: str = "fresh"
    stage: str = "sprint"
    slots: dict[str, Any] = field(default_factory=dict)
    messages: list[dict[str, str]] = field(default_factory=list)
    wrong_count: int = 0
    negative_emotion_count: int = 0
    socratic_step: int = 0
    env_state: EnvState = field(default_factory=EnvState)


@dataclass
class PerceptionPayload:
    text: str
    attachments: list[dict[str, Any]] = field(default_factory=list)
    structured: dict[str, Any] = field(default_factory=dict)
    env_state: EnvState = field(default_factory=EnvState)
    tool_results: list[dict[str, Any]] = field(default_factory=list)
