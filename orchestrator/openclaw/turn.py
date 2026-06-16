# -*- coding: utf-8 -*-
"""
Turn funnel (OpenClaw Turn kernel):
  ingest -> classify -> preflight -> resolveTurn -> resolveAgentRoute -> assemble
"""

from __future__ import annotations

from orchestrator.openclaw.context_engine import assemble
from orchestrator.openclaw.routing import resolve_agent_route
from orchestrator.openclaw.types import InboundEvent, TurnContext, TurnOutcome
from shared.perceive import perceive
from shared.session_store import load_session
from shared.types import ChatRequest, SessionState


def _ingest(req: ChatRequest) -> tuple[InboundEvent | None, str]:
    text = (req.query or "").strip()
    if not text:
        return None, "empty_query"
    if len(text) > 8000:
        return None, "query_too_long"
    meta = req.metadata or {}
    event = InboundEvent(
        user_id=req.user_id,
        session_id=req.session_id,
        channel=str(meta.get("channel", "api")),
        text=text,
        metadata=meta,
        history=list(req.history),
    )
    return event, ""


def _classify(event: InboundEvent) -> tuple[bool, str]:
    if event.metadata.get("noop"):
        return False, "noop_flag"
    if event.metadata.get("echo_only"):
        return False, "echo_only"
    return True, ""


def _preflight(event: InboundEvent, session: SessionState) -> tuple[bool, str]:
    if event.metadata.get("block_user"):
        return False, "user_blocked"
    if session.env_state.faq_only and not event.metadata.get("faq_ok"):
        pass  # allow; agents will constrain
    return True, ""


def _resolve_turn(req: ChatRequest, event: InboundEvent, session: SessionState):
    session.messages = list(event.history)
    session.messages.append({"role": "user", "content": event.text})
    perception = perceive(req, session)
    route = resolve_agent_route(event, session)
    context = assemble(session, event.text)
    return TurnContext(
        request=req,
        event=event,
        perception=perception,
        route=route,
        session=session,
        context=context,
    )


def run_turn(req: ChatRequest, session: SessionState | None = None) -> TurnOutcome:
    stages: list[str] = []

    stages.append("ingest")
    event, drop = _ingest(req)
    if event is None:
        return TurnOutcome(status="drop", drop_reason=drop, stages=stages)

    stages.append("classify")
    ok, reason = _classify(event)
    if not ok:
        return TurnOutcome(status="handled", drop_reason=reason, stages=stages)

    base = session or SessionState(
        user_id=req.user_id,
        session_id=req.session_id,
        exam_year=req.exam_year,
        persona=req.persona,
    )
    base = load_session(req.session_id, base)

    stages.append("preflight")
    ok, reason = _preflight(event, base)
    if not ok:
        return TurnOutcome(status="drop", drop_reason=reason, stages=stages)

    stages.append("resolveTurn")
    stages.append("resolveAgentRoute")
    ctx = _resolve_turn(req, event, base)
    ctx.stages = stages + ["contextEngine.assemble"]
    return TurnOutcome(status="dispatch", context=ctx, stages=ctx.stages)
