# KaoyanAgent �� OpenClaw ��ܶ���

> ���ڡ�С��Ϻ��⡷�� MVP �Ŀ���ƽ�����˵����v1.2����

## �ܹ�ӳ��

| OpenClaw | KaoyanAgent MVP | ·�� |
|----------|-----------------|------|
| Gateway | FastAPI + WebSocket | `api/app.py`, `gateway/ws_handler.py` |
| agent RPC (async) | POST `/api/v1/agent/run` �� runId | `gateway/async_runner.py` |
| agent.wait | GET `/api/v1/agent/wait/{runId}` | `gateway/run_store.py` |
| lifecycle events | GET `.../runs/{id}/events` / WS push | `gateway/run_store.py` |
| Turn ©�� | Turn kernel | `orchestrator/openclaw/turn.py` |
| Routing | resolveAgentRoute | `orchestrator/openclaw/routing.py` |
| sessionKey | agent:channel:user:session | `config/openclaw_bindings.yaml` |
| Context Engine | legacy assemble | `orchestrator/openclaw/context_engine.py` |
| �Ựд�� | session_run_lock | `orchestrator/openclaw/session_lock.py` |
| Channel ��� | registerChannel | `channels/registry.py` |
| MCP ������ | MCP Gateway | `mcp_server/gateway.py` |

## Turn ����

```
Channel/API/WS ingest
  �� ingest �� classify �� preflight �� resolveTurn �� resolveAgentRoute
  �� contextEngine.assemble �� session_lock �� Agent �� guardrail �� respond
```

## WebSocket Э�飨�򻯣�

1. ��֡��`{"type":"connect","role":"operator"}`
2. ����ˣ�`{"type":"hello-ok","protocol":1}`
3. ����`{"type":"req","id":"1","method":"agent","params":{"query":"..."}}`
4. ��Ӧ��`{"type":"res","id":"1","ok":true,"result":{"runId":"run_..."}}`
5. �¼���`{"type":"event","event":"lifecycle","runId":"...","phase":"end",...}`

֧�� method��`health` �� `status` �� `agent` �� `agent.wait` �� `agent.events`

## HTTP �˵�

| ���� | ·�� | ˵�� |
|------|------|------|
| GET | `/health` | ��� |
| GET | `/ready` | ����̽�� |
| WS | `/gateway/ws` | ������ WebSocket |
| POST | `/api/v1/agent/chat` | ͬ���Ի������ݣ� |
| POST | `/api/v1/agent/run` | �첽���������� runId |
| GET | `/api/v1/agent/wait/{runId}` | �ȴ���� |
| GET | `/api/v1/agent/runs/{runId}` | ����״̬ |
| GET | `/api/v1/channels` | ��ע�� Channel |
| POST | `/api/v1/channel/{name}/inbound` | Channel ��վ |

## Channel ���

| name | ��; |
|------|------|
| `api` | REST/WS ��׼�ֶ� query/user_id/session_id |
| `webhook` | �ⲿ IM webhook��message/from/chat_id |

��չ��ʵ�� `ChannelPlugin`��`register_channel()` ע�ᡣ

## ��֤

```powershell
# �첽 runId
curl -X POST http://127.0.0.1:8000/api/v1/agent/run -H "Content-Type: application/json" -d "{\"query\":\"�����߶���\"}"
curl http://127.0.0.1:8000/api/v1/agent/wait/run_xxx

# Webhook channel
curl -X POST "http://127.0.0.1:8000/api/v1/channel/webhook/inbound" -H "Content-Type: application/json" -d "{\"message\":\"������ô��\",\"from\":\"u1\",\"chat_id\":\"s1\"}"
```

## �� OpenClaw �Դ��ڵĲ��

- WS �� token/TLS ǿ�ƣ�MVP ���ؿ�����
- �� dedupe / idempotency key
- Channel δ����ʵ Telegram/Discord SDK
