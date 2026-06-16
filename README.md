# KaoyanAgent Multi-Agent MVP

基于《智能考研 Agent 工业级落地方案 v8.0》的最小可运行代码。

> **编码说明**：本项目源文件统一为 **UTF-8**。MySQL 使用 `utf8mb4`。运行 `python scripts/ensure_utf8.py` 可批量检查/转换。

## 目录结构

```
agent_project_MVP/
├── config/              # 配置（含 openclaw_bindings.yaml）
├── orchestrator/
│   ├── openclaw/        # OpenClaw Turn / Route / Context / Lock
│   ├── graph.py         # 编排入口
│   └── langgraph_main.py
├── memory_service/      # MemoryService (L3)
├── agents/              # Domain Agent
├── mcp_server/          # MCP Gateway（工具插件面）
├── api/ + main.py       # Gateway FastAPI
├── docs/OPENCLAW_FRAMEWORK.md
└── README.md
```

> **OpenClaw 框架**：详见 `docs/OPENCLAW_FRAMEWORK.md`（Turn 漏斗 + sessionKey + Context assemble）。

## 端口一览

| 端口 | 服务 | 说明 |
|:---:|:---|:---|
| 8000 | Gateway FastAPI | `/docs` · `/gateway/ws` · `/api/v1/agent/run` |
| 8501 | Streamlit | `streamlit run ui/streamlit_chat.py` |
| 3306 | MySQL | kaoyan / kaoyan123 |
| 6379 | Redis | 无密码 |
| 19530 | Milvus | MILVUS_URI |
| 9001 | MinIO Console | minioadmin / minioadmin |

## 快速开始

```powershell
cd C:\Users\Redmi\Desktop\agent_project_MVP
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python main.py
```

## Docker

```powershell
docker login
docker compose up -d
python etl\sync_faq_to_mysql.py
```

## API Key

在 `.env` 中填写：

```ini
DASHSCOPE_API_KEY=sk-xxx
DEMO_MODE=false
```

获取地址：https://dashscope.console.aliyun.com/apiKey

## 测试

```powershell
python evaluate\evaluator.py
```

## UTF-8 维护

```powershell
python scripts\ensure_utf8.py
```

`.editorconfig` 已配置 `charset = utf-8`，建议在 Cursor/VSCode 右下角确认显示 **UTF-8**。
