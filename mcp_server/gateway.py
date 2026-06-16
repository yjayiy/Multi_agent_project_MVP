# -*- coding: utf-8 -*-
"""MCP Gateway — REST tool server (port 5030)."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from config.settings import settings
from mcp_server.tools_registry import TOOL_REGISTRY, invoke_tool

app = FastAPI(
    title="KaoyanAgent MCP Gateway",
    description="Expose score_line_sql / memory_search / handoff_human as MCP-style tools",
    version="0.2.0",
)


class ToolInvokeBody(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


@app.get("/health")
def health():
    return {"status": "ok", "service": "MCPGateway", "tools": list(TOOL_REGISTRY.keys())}


@app.get("/mcp/tools")
def list_tools():
    return {
        "protocol": "mcp-rest-v1",
        "tools": [
            {"name": name, **meta} for name, meta in TOOL_REGISTRY.items()
        ],
    }


@app.post("/mcp/tools/{tool_name}")
def call_tool(tool_name: str, arguments: dict[str, Any] | None = None):
    try:
        result = invoke_tool(tool_name, arguments or {})
        return {"ok": True, "tool": tool_name, "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/mcp/invoke")
def invoke(body: ToolInvokeBody):
    try:
        result = invoke_tool(body.name, body.arguments)
        return {"ok": True, "tool": body.name, "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.mcp_gateway_port)
