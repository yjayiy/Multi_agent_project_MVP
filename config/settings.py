"""Central configuration loaded from .env (see .env.example)."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    demo_mode: bool = True
    transport: Literal["subgraph", "a2a_http"] = "subgraph"

    dashscope_api_key: str = ""
    llm_model: str = "qwen-plus"

    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_user: str = "kaoyan"
    mysql_password: str = "kaoyan123"
    mysql_database: str = "kaoyan_agent"

    redis_host: str = "127.0.0.1"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0

    milvus_uri: str = "http://127.0.0.1:19530"
    milvus_enabled: bool = False
    milvus_collection: str = "kaoyan_policy"
    embedding_model: str = "text-embedding-v3"
    embedding_dim: int = 1024
    milvus_top_k: int = 8
    hybrid_vector_weight: float = 0.7

    api_port: int = 8000
    memory_service_port: int = 5020
    policy_agent_port: int = 5010
    handoff_agent_port: int = 5011
    school_agent_port: int = 5012
    plan_agent_port: int = 5013
    socratic_agent_port: int = 5014
    emotion_agent_port: int = 5015
    mcp_gateway_port: int = 5030

    faq_bm25_threshold: float = 0.85
    faq_semantic_threshold: float = 0.90
    rag_min_score: float = 0.35
    crag_high: float = 0.55
    crag_medium: float = 0.35
    memory_index_version: str = "v_mem_mvp_001"
    milvus_top_k: int = 20
    rerank_top_k: int = 5
    hybrid_vector_weight: float = 0.7
    context_max_tokens: int = 4096
    faq_only: bool = False

    handoff_webhook_url: str = ""
    crm_mock: bool = True

    @property
    def mysql_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"
        )

    @property
    def use_llm(self) -> bool:
        return bool(self.dashscope_api_key) and not self.demo_mode


settings = Settings()
