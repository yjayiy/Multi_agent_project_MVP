from __future__ import annotations

from datetime import datetime

from fastapi import FastAPI, HTTPException, WebSocket
from pydantic import BaseModel, Field

from channels.registry import bootstrap_channels, list_channels
from config.settings import settings
from gateway.async_runner import get_run_status, submit_agent_run, wait_agent_run
from gateway.channel_dispatch import dispatch_channel
from gateway.run_store import list_events
from gateway.ws_handler import gateway_ws_handler
from orchestrator.graph import run_orchestrator
from shared.types import ChatRequest

bootstrap_channels()

app = FastAPI(
    title="KaoyanAgent Gateway",
    description="OpenClaw-style Gateway: WS + async runId + Channel plugins",
    version="1.2.0",
)


class ChatBody(BaseModel):
    user_id: str = "demo_user"
    session_id: str = "demo_session"
    query: str
    metadata: dict = Field(default_factory=dict)


class ChatOut(BaseModel):
    answer: str
    citations: list[str]
    memory_hit: str
    agent_id: list[str]
    handoff: bool
    trace_id: str
    delegate_path: list[str]
    degraded: bool = False
    crag_level: str = "none"
    session_key: str = ""
    matched_by: str = ""
    turn_stages: list[str] = Field(default_factory=list)


class AgentRunBody(BaseModel):
    user_id: str = "demo_user"
    session_id: str = "demo_session"
    query: str
    metadata: dict = Field(default_factory=dict)


class ChannelWebhookBody(BaseModel):
    message: str = ""
    text: str = ""
    from_user: str = Field(default="webhook_user", alias="from")
    chat_id: str = ""
    session_id: str = ""
    metadata: dict = Field(default_factory=dict)
    async_run: bool = False

    model_config = {"populate_by_name": True}


class FeedbackBody(BaseModel):
    trace_id: str
    user_id: str = "demo_user"
    rating: int = Field(ge=1, le=5)
    comment: str = ""


def _to_request(body: ChatBody | AgentRunBody) -> ChatRequest:
    meta = body.metadata or {}
    meta.setdefault("channel", "api")
    return ChatRequest(
        user_id=body.user_id,
        session_id=body.session_id,
        query=body.query,
        exam_year=int(meta.get("exam_year", 2025)),
        persona=str(meta.get("persona", "fresh")),
        history=meta.get("history", []),
        metadata=meta,
    )


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "kaoyan-agent-gateway",
        "version": "1.2.0",
        "architecture": "openclaw-turn-kernel",
        "channels": list_channels(),
    }


@app.get("/ready")
def ready():
    checks = {"gateway": True, "demo_mode": settings.demo_mode, "use_llm": settings.use_llm}
    if not settings.demo_mode:
        try:
            import redis

            r = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                password=settings.redis_password or None,
                db=settings.redis_db,
                socket_connect_timeout=1,
            )
            r.ping()
            checks["redis"] = True
        except Exception:
            checks["redis"] = False
    all_ok = all(v is True for k, v in checks.items() if k in ("gateway", "redis"))
    return {"ready": all_ok, "checks": checks}


@app.websocket("/gateway/ws")
async def gateway_ws(ws: WebSocket):
    await gateway_ws_handler(ws)


@app.post("/api/v1/agent/chat", response_model=ChatOut)
def chat(body: ChatBody):
    if not body.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")
    resp = run_orchestrator(_to_request(body))
    return ChatOut(
        answer=resp.answer,
        citations=resp.citations,
        memory_hit=resp.memory_hit,
        agent_id=resp.agent_ids,
        handoff=resp.handoff,
        trace_id=resp.trace_id,
        delegate_path=resp.delegate_path,
        degraded=resp.degraded,
        crag_level=resp.crag_level,
        session_key=resp.session_key,
        matched_by=resp.matched_by,
        turn_stages=resp.turn_stages,
    )


@app.post("/api/v1/agent/run")
def agent_run(body: AgentRunBody):
    """OpenClaw-style agent RPC: immediate runId, background execution."""
    if not body.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")
    run_id = submit_agent_run(_to_request(body))
    return {"ok": True, "runId": run_id}


@app.get("/api/v1/agent/wait/{run_id}")
def agent_wait(run_id: str, timeout_sec: float = 120.0):
    return wait_agent_run(run_id, timeout_sec=timeout_sec)


@app.get("/api/v1/agent/runs/{run_id}")
def agent_run_status(run_id: str):
    st = get_run_status(run_id)
    if not st.get("ok"):
        raise HTTPException(status_code=404, detail="run not found")
    return st


@app.get("/api/v1/agent/runs/{run_id}/events")
def agent_run_events(run_id: str, after: int = 0):
    events = list_events(run_id, after=after)
    if not get_run_status(run_id).get("ok"):
        raise HTTPException(status_code=404, detail="run not found")
    return {
        "runId": run_id,
        "after": after,
        "events": [{"event": e.event, "payload": e.payload, "ts": e.ts} for e in events],
    }


@app.get("/api/v1/channels")
def channels_list():
    return {"channels": list_channels()}


@app.post("/api/v1/channel/{channel_name}/inbound")
def channel_inbound(channel_name: str, body: ChannelWebhookBody, async_run: bool = False):
    raw = {
        "message": body.message or body.text,
        "text": body.text or body.message,
        "from": body.from_user,
        "chat_id": body.chat_id or body.session_id,
        "session_id": body.session_id or body.chat_id,
        "metadata": body.metadata,
    }
    return dispatch_channel(channel_name, raw, async_run=async_run or body.async_run)


@app.post("/feedback")
def feedback(body: FeedbackBody):
    if body.rating < 1:
        raise HTTPException(status_code=400, detail="rating 无效")
    print(f"[FEEDBACK] trace={body.trace_id} rating={body.rating} comment={body.comment[:200]}")
    return {"ok": True, "trace_id": body.trace_id, "received_at": datetime.utcnow().isoformat() + "Z"}


@app.get("/")
def root():
    return {
        "message": "KaoyanAgent Gateway (OpenClaw WS + async runId + channels)",
        "docs": "/docs",
        "ready": "/ready",
        "ws": "/gateway/ws",
    }
