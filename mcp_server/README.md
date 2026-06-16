# MCP Gateway — KaoyanAgent tool server

REST MCP gateway on port **5030** (see `MCP_GATEWAY_PORT`).

## Start

```powershell
python -m mcp_server.gateway
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/mcp/tools` | List tools + JSON Schema |
| POST | `/mcp/tools/{name}` | Invoke tool |
| POST | `/mcp/invoke` | Invoke tool (body: name + arguments) |

## Tools

- `score_line_sql` — 院校复试线查询
- `memory_search` — FAQ + Milvus 向量 RAG
- `handoff_human` — 转人工

## Example

```powershell
curl http://127.0.0.1:5030/mcp/tools/memory_search -Method POST -ContentType "application/json" -Body '{"query":"2024年调剂时间","exam_year":2024}'
```
