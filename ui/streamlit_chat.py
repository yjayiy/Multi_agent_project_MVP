# -*- coding: utf-8 -*-
"""KaoyanAgent 满血版 Streamlit UI — 端口 8501。"""

from __future__ import annotations

import sys
import uuid
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from orchestrator.graph import run_orchestrator
from shared.types import ChatRequest

st.set_page_config(page_title="KaoyanAgent 满血版", page_icon="📚", layout="wide")
st.title("KaoyanAgent 满血版 · Multi-Agent 联调")

if "history" not in st.session_state:
    st.session_state.history = []
if "session_id" not in st.session_state:
    st.session_state.session_id = f"ui_{uuid.uuid4().hex[:12]}"

with st.sidebar:
    st.header("会话配置")
    exam_year = st.selectbox("目标年份", [2025, 2024, 2023], index=0)
    persona = st.selectbox("画像", ["fresh", "retaker", "working"], format_func=lambda x: {"fresh": "一战应届", "retaker": "二战", "working": "在职"}[x])
    faq_only = st.checkbox("FAQ-only 降级模式", value=False)
    st.caption(f"会话 ID: `{st.session_state.session_id}`")
    if st.button("清空对话"):
        st.session_state.history = []
        st.session_state.session_id = f"ui_{uuid.uuid4().hex[:12]}"
        st.rerun()
    st.markdown("**快捷测试**")
    for label, q in [
        ("政策FAQ", "研招网在哪里"),
        ("择校", "模考340想冲985计算机"),
        ("规划", "帮我制定复习计划"),
        ("苏格拉底", "这道数学题不会做"),
        ("情绪", "最近很焦虑"),
        ("转人工", "转人工"),
    ]:
        if st.button(label, key=f"btn_{label}"):
            st.session_state._quick = q
            st.rerun()

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("meta"):
            st.caption(msg["meta"])
        if msg.get("citations"):
            st.markdown("引用: " + ", ".join(f"`{c}`" for c in msg["citations"]))

query = st.session_state.pop("_quick", None) or st.chat_input("请输入考研相关问题…")
if query:
    req = ChatRequest(
        user_id="ui_user",
        session_id=st.session_state.session_id,
        query=query,
        exam_year=exam_year,
        persona=persona,
        history=[{"role": m["role"], "content": m["content"]} for m in st.session_state.history],
        metadata={"faq_only": faq_only, "exam_year": exam_year, "persona": persona},
    )
    resp = run_orchestrator(req)
    meta = (
        f"trace={resp.trace_id} | agents={resp.agent_ids} | hit={resp.memory_hit} | "
        f"crag={resp.crag_level} | handoff={resp.handoff} | path={resp.delegate_path[-3:]}"
    )
    st.session_state.history.append({"role": "user", "content": query})
    st.session_state.history.append(
        {
            "role": "assistant",
            "content": resp.answer,
            "meta": meta,
            "citations": resp.citations,
        }
    )
    st.rerun()
