"""
COOLMATE AI GROWTH ASSISTANT — Standalone UI v1.3 (Powered by BG7 Backend v1.2).
Fixes Query Routing, Branch Shadowing, Static Summary Fallback & Stale Response Bug.
Preserves 100% immutability of BG7 v1.0 APPROVED (G_AI_Agent/demo/chat_app.py, query_tools/*)
and earlier UI packages (demo_v1_1..demo_v1_2_2).
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

st.set_page_config(
    page_title="Coolmate AI Growth Assistant v1.3 • Dynamic Query Routing & Trace",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded",
)

from Unified_App.styles import inject_unified_css
from Unified_App.views.assistant_view import (
    QUICK_PROMPT_GROUPS,
    SIDEBAR_GROUP_META,
    SUGGESTION_CATALOG,
    build_json_evidence_export,
    build_markdown_export,
    process_user_question,
    render_g_assistant_page,
)

inject_unified_css()

if "uni_chat_messages" not in st.session_state:
    st.session_state["uni_chat_messages"] = []
if "uni_pending_prompt" not in st.session_state:
    st.session_state["uni_pending_prompt"] = None
if "uni_selected_qid" not in st.session_state:
    st.session_state["uni_selected_qid"] = None

user_chat_input = st.chat_input(
    "Nhập câu hỏi tiếng Việt (VD: So sánh doanh thu 2024 và 2025; Quý IV/2025 so sánh chuyển đổi Mobile và Desktop)..."
)
if user_chat_input:
    matched_id = next(
        (it["id"] for it in SUGGESTION_CATALOG if it["question"] == user_chat_input.strip()),
        None,
    )
    st.session_state["uni_selected_qid"] = matched_id

pending_q = st.session_state["uni_pending_prompt"]
if pending_q is not None:
    st.session_state["uni_pending_prompt"] = None

incoming_question = pending_q or user_chat_input
if incoming_question:
    process_user_question(incoming_question)

msgs_now = st.session_state["uni_chat_messages"]
has_history = len(msgs_now) > 0
turn_count = len(msgs_now) // 2
selected_qid = st.session_state["uni_selected_qid"]

with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand-box">
            <div class="sb-logo-mark">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#4C1D95" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M3 3v18h18"/>
                    <path d="M7 15l4-4 3 3 5-6"/>
                    <circle cx="19" cy="8" r="1.5" fill="#DB2777" stroke="#DB2777"/>
                </svg>
            </div>
            <div>
                <p class="sb-brand-name">COOLMATE AI v1.3</p>
                <p class="sb-brand-sub">Dynamic Query Engine v1.2</p>
            </div>
        </div>
        <div class="sb-readonly-card">
            <div class="sb-ro-left">
                <div class="sb-ro-icon">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#FBCFE8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="4" y="11" width="16" height="10" rx="2"/>
                        <path d="M8 11V7a4 4 0 0 1 8 0v4"/>
                    </svg>
                </div>
                <div>
                    <p class="sb-ro-title">READ-ONLY • LIVE TRACE</p>
                    <p class="sb-ro-desc">132/132 SHA-256 • BG1–BG9</p>
                </div>
            </div>
            <span class="sb-ro-pill"><span class="sb-ro-dot"></span>SAFE</span>
        </div>
        <div class="sb-sec-heading"><span>TRUY VẤN PHÂN TÍCH (18 MẪU)</span></div>
        """,
        unsafe_allow_html=True,
    )

    selected_group = next(
        (grp for grp, items in QUICK_PROMPT_GROUPS.items() if any(qid == selected_qid for qid, _, _ in items)),
        None,
    )
    for g_idx, (group_title, prompts) in enumerate(QUICK_PROMPT_GROUPS.items()):
        clean_grp_title, grp_icon = SIDEBAR_GROUP_META.get(group_title, (group_title, ":material/analytics:"))
        is_group_open = (group_title == selected_group) if selected_group else (g_idx == 0)
        with st.expander(clean_grp_title, expanded=is_group_open, icon=grp_icon):
            for qid, label, qtext in prompts:
                is_q_active = qid == selected_qid
                if st.button(
                    label,
                    key=f"sb13_{qid}",
                    icon=":material/radio_button_checked:" if is_q_active else ":material/chevron_right:",
                    type="primary" if is_q_active else "secondary",
                    use_container_width=True,
                    help=qtext,
                ):
                    st.session_state["uni_selected_qid"] = qid
                    st.session_state["uni_pending_prompt"] = qtext
                    st.rerun()

    st.markdown('<div class="sb-sec-heading"><span>CÔNG CỤ &amp; EXECUTION TRACE</span></div>', unsafe_allow_html=True)
    md_export_data = build_markdown_export(msgs_now) if has_history else "# Chưa có lịch sử hội thoại\n"
    json_export_data = build_json_evidence_export(msgs_now) if has_history else "{}\n"

    st.download_button(
        label=f"Tải báo cáo hội thoại ({turn_count} lượt .md)",
        data=md_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_3_chat_history.md",
        mime="text/markdown",
        icon=":material/description:",
        disabled=not has_history,
        type="secondary",
        key="dl13_md",
        use_container_width=True,
    )
    st.download_button(
        label="Tải Execution Trace (.json)",
        data=json_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_3_execution_trace.json",
        mime="application/json",
        icon=":material/data_object:",
        disabled=not has_history,
        type="secondary",
        key="dl13_json",
        use_container_width=True,
    )
    if st.button(
        "Đặt lại phiên hội thoại",
        key="reset13_btn",
        icon=":material/restart_alt:",
        disabled=not has_history,
        type="secondary",
        use_container_width=True,
    ):
        st.session_state["uni_chat_messages"] = []
        st.session_state["uni_pending_prompt"] = None
        st.session_state["uni_selected_qid"] = None
        st.rerun()

render_g_assistant_page()
