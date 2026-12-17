"""
COOLMATE ANALYTICS AGENT — UNIFIED LOCALHOST APPLICATION (Port 8500).
Single-process Streamlit integration (zero iframes) combining:
  A. TỔNG QUAN (System Overview, Data & SHA-256 Verification Status, Quick Navigation)
  B. F – MARKETING DASHBOARD (3 Pages: Hiệu quả kênh, Phễu chuyển đổi, Trả hàng & Cohort)
  C. G – AI GROWTH ASSISTANT (6-Block Executive UI, 18 Sample Questions, 8 Read-Only Tools, .md/.json Export)

Strict Immutability:
- 0 edits to F_Dashboard/* (BG6 v1.0 APPROVED).
- 0 edits to G_AI_Agent/demo/*, query_tools/*, design_and_prompts/*, evaluation_suite/* (BG7 v1.0 APPROVED).
- 0 edits to G_AI_Agent/demo_v1_1/*, demo_v1_2/*, demo_v1_2_1/*, demo_v1_2_2/*.
- 0 edits to 132/132 locked BG1-BG9 SHA-256 baselines.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
DASH_DIR = ROOT_DIR / "F_Dashboard"
for p in (str(ROOT_DIR), str(DASH_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

st.set_page_config(
    page_title="COOLMATE ANALYTICS AGENT • Unified Workspace (Port 8500)",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded",
)

from F_Dashboard.data_loader import load_all_dashboard_data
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
from Unified_App.views.dashboard_views import (
    render_f1_attribution_page,
    render_f2_funnel_page,
    render_f3_returns_page,
)
from Unified_App.views.overview_view import render_overview_page

inject_unified_css()

VALID_PAGES = {
    "OVERVIEW",
    "F1_ATTRIBUTION",
    "F2_FUNNEL",
    "F3_RETURNS",
    "G_ASSISTANT",
}

# ==============================================================================
# Persistent Session State Initialization (Survives All Page Transitions)
# ==============================================================================
if "uni_active_page" not in st.session_state:
    qp_page = st.query_params.get("page", "OVERVIEW").upper()
    st.session_state["uni_active_page"] = qp_page if qp_page in VALID_PAGES else "OVERVIEW"
if "uni_chat_messages" not in st.session_state:
    st.session_state["uni_chat_messages"] = []
if "uni_pending_prompt" not in st.session_state:
    st.session_state["uni_pending_prompt"] = None
if "uni_selected_qid" not in st.session_state:
    st.session_state["uni_selected_qid"] = None
if "uni_demo_q_loaded" not in st.session_state:
    st.session_state["uni_demo_q_loaded"] = False
    demo_qid = st.query_params.get("demo_q")
    if demo_qid:
        matched_demo = next((it for it in SUGGESTION_CATALOG if it["id"] == demo_qid), None)
        if matched_demo:
            st.session_state["uni_active_page"] = "G_ASSISTANT"
            st.session_state["uni_selected_qid"] = matched_demo["id"]
            st.session_state["uni_pending_prompt"] = matched_demo["question"]
            st.session_state["uni_demo_q_loaded"] = True

active_page = st.session_state["uni_active_page"]

# ==============================================================================
# Handle Chat Input Before Sidebar Render When on AI Assistant Page
# ==============================================================================
user_chat_input = None
if active_page == "G_ASSISTANT":
    user_chat_input = st.chat_input(
        "Nhập câu hỏi tiếng Việt (VD: Doanh thu 2024–2025, ROAS đa kênh, Bảng size v2 Quần jean, Sự cố mobile-3.2, Mô phỏng ngân sách Q8)..."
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
    st.session_state["uni_active_page"] = "G_ASSISTANT"
    active_page = "G_ASSISTANT"

incoming_question = pending_q or user_chat_input
if incoming_question and active_page == "G_ASSISTANT":
    process_user_question(incoming_question)

# ==============================================================================
# Unified Purple / Pastel-Pink Sidebar Navigation
# ==============================================================================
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
                <p class="sb-brand-name">COOLMATE ANALYTICS AGENT</p>
                <p class="sb-brand-sub">Unified Workspace • Port 8500</p>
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
                    <p class="sb-ro-title">READ-ONLY MODE</p>
                    <p class="sb-ro-desc">132/132 SHA-256 • BG1–BG9</p>
                </div>
            </div>
            <span class="sb-ro-pill"><span class="sb-ro-dot"></span>SAFE</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. TỔNG QUAN
    st.markdown(
        """
        <div class="sb-sec-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="3" width="7" height="7" rx="1.5"/>
                <rect x="14" y="3" width="7" height="7" rx="1.5"/>
                <rect x="3" y="14" width="7" height="7" rx="1.5"/>
                <rect x="14" y="14" width="7" height="7" rx="1.5"/>
            </svg>
            <span>TỔNG QUAN</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    is_ov = active_page == "OVERVIEW"
    if st.button(
        "Bàn làm việc Hệ thống",
        key="nav_overview",
        icon=":material/radio_button_checked:" if is_ov else ":material/space_dashboard:",
        type="primary" if is_ov else "secondary",
        use_container_width=True,
    ):
        st.session_state["uni_active_page"] = "OVERVIEW"
        st.rerun()

    # 2. DASHBOARD F
    st.markdown(
        """
        <div class="sb-sec-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M3 3v18h18"/>
                <rect x="7" y="10" width="3" height="7" rx="0.8"/>
                <rect x="12" y="6" width="3" height="11" rx="0.8"/>
                <rect x="17" y="12" width="3" height="5" rx="0.8"/>
            </svg>
            <span>DASHBOARD F</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    f_pages = [
        ("F1_ATTRIBUTION", "1. Hiệu quả Kênh & KOL", ":material/hub:"),
        ("F2_FUNNEL", "2. Phễu Chuyển đổi & Thiết bị", ":material/filter_alt:"),
        ("F3_RETURNS", "3. Trả hàng, Size v2 & Cohort", ":material/assignment_return:"),
    ]
    for p_code, p_label, p_icon in f_pages:
        is_p = active_page == p_code
        if st.button(
            p_label,
            key=f"nav_{p_code.lower()}",
            icon=":material/radio_button_checked:" if is_p else p_icon,
            type="primary" if is_p else "secondary",
            use_container_width=True,
        ):
            st.session_state["uni_active_page"] = p_code
            st.rerun()

    # 3. AI ASSISTANT G
    st.markdown(
        """
        <div class="sb-sec-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
            </svg>
            <span>AI ASSISTANT G</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    is_ai = active_page == "G_ASSISTANT"
    ai_nav_lbl = f"Trợ lý Tăng trưởng AI ({turn_count} lượt)" if has_history else "Trợ lý Tăng trưởng AI"
    if st.button(
        ai_nav_lbl,
        key="nav_g_assistant",
        icon=":material/radio_button_checked:" if is_ai else ":material/smart_toy:",
        type="primary" if is_ai else "secondary",
        use_container_width=True,
    ):
        st.session_state["uni_active_page"] = "G_ASSISTANT"
        st.rerun()

    # Sample questions (18 prompts across 5 domains): expanded smoothly when on AI Assistant,
    # or accessible via 1 click from any page to jump directly into AI Assistant!
    selected_group = next(
        (grp for grp, items in QUICK_PROMPT_GROUPS.items() if any(qid == selected_qid for qid, _, _ in items)),
        None,
    )
    for g_idx, (group_title, prompts) in enumerate(QUICK_PROMPT_GROUPS.items()):
        clean_grp_title, grp_icon = SIDEBAR_GROUP_META.get(group_title, (group_title, ":material/analytics:"))
        is_group_open = (
            (group_title == selected_group)
            if (is_ai and selected_group)
            else (is_ai and g_idx == 0)
        )
        with st.expander(clean_grp_title, expanded=is_group_open, icon=grp_icon):
            for qid, label, qtext in prompts:
                is_q_active = is_ai and (qid == selected_qid)
                if st.button(
                    label,
                    key=f"sb_{qid}",
                    icon=":material/radio_button_checked:" if is_q_active else ":material/chevron_right:",
                    type="primary" if is_q_active else "secondary",
                    use_container_width=True,
                    help=qtext,
                ):
                    st.session_state["uni_active_page"] = "G_ASSISTANT"
                    st.session_state["uni_selected_qid"] = qid
                    st.session_state["uni_pending_prompt"] = qtext
                    st.rerun()

    # 4. CÔNG CỤ HỘI THOẠI (Export .md / .json & Reset)
    st.markdown(
        """
        <div class="sb-sec-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 3v12"/>
                <path d="M8 11l4 4 4-4"/>
                <path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>
            </svg>
            <span>XUẤT HỒ SƠ &amp; PHIÊN AI</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    md_export_data = build_markdown_export(msgs_now) if has_history else "# Chưa có lịch sử hội thoại\n"
    json_export_data = build_json_evidence_export(msgs_now) if has_history else "{}\n"

    st.download_button(
        label="Tải báo cáo hội thoại (.md)",
        data=md_export_data.encode("utf-8"),
        file_name="coolmate_unified_ai_chat_history.md",
        mime="text/markdown",
        icon=":material/description:",
        disabled=not has_history,
        type="secondary",
        key="dl_markdown_btn",
        use_container_width=True,
    )
    st.download_button(
        label="Tải bằng chứng kiểm chứng (.json)",
        data=json_export_data.encode("utf-8"),
        file_name="coolmate_unified_ai_evidence.json",
        mime="application/json",
        icon=":material/data_object:",
        disabled=not has_history,
        type="secondary",
        key="dl_json_btn",
        use_container_width=True,
    )
    if st.button(
        "Đặt lại phiên hội thoại AI",
        key="clear_history_uni",
        icon=":material/restart_alt:",
        disabled=not has_history,
        type="secondary",
        use_container_width=True,
    ):
        st.session_state["uni_chat_messages"] = []
        st.session_state["uni_pending_prompt"] = None
        st.session_state["uni_selected_qid"] = None
        for sk in [k for k in st.session_state.keys() if str(k).startswith("uni_open_formulas_")]:
            del st.session_state[sk]
        st.rerun()

    st.markdown(
        '<div class="sb-footer-note"><b>BG6 v1.0 + BG7 Engine APPROVED</b><br/>Unified Localhost • <code>http://localhost:8500</code></div>',
        unsafe_allow_html=True,
    )

# ==============================================================================
# Internal Single-App Page Router (Zero Iframes)
# ==============================================================================
dash_data = load_all_dashboard_data()

if active_page == "OVERVIEW":
    render_overview_page(dash_data, turn_count=turn_count)
elif active_page == "F1_ATTRIBUTION":
    render_f1_attribution_page(dash_data)
elif active_page == "F2_FUNNEL":
    render_f2_funnel_page(dash_data)
elif active_page == "F3_RETURNS":
    render_f3_returns_page(dash_data)
else:
    render_g_assistant_page()
