"""
BG7 UI v1.2 — COOLMATE AI GROWTH ASSISTANT (Modern SaaS Purple / Pastel Pink Dashboard UI).
Stored in isolated version directory G_AI_Agent/demo_v1_2/chat_app_v1_2.py.

Governance & Immutability Guarantees:
- 0 modifications to BG7 v1.0 APPROVED (demo/chat_app.py, growth_assistant.py, data_query_tools.py).
- 0 modifications to BG7 UI v1.1 (demo_v1_1/*).
- 0 modifications to 132/132 locked BG1-BG9 SHA-256 baselines (including .streamlit/config.toml).
- Preserves 100% of 8 Read-Only Data Query Tools (T-01..T-08), Query Planner, PythonValidationLayer,
  Guardrails, Evidence/Citations, 18 Quick Prompts across 5 domains, Markdown/JSON export, Reset,
  and Unknown Intent Top-3 Nearest Suggestions.
"""

from __future__ import annotations

import difflib
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from G_AI_Agent.query_tools.data_query_tools import (
    TOTAL_VALIDATED_DISCLAIMER,
    query_business_performance,
    query_returns_and_size_chart,
)
from G_AI_Agent.query_tools.growth_assistant import (
    CoolmateGrowthAssistant,
    fmt_int,
    fmt_num,
    fmt_vnd,
)

st.set_page_config(
    page_title="Coolmate AI Growth Assistant • SaaS Dashboard (BG7 UI v1.2)",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# Modern SaaS Purple / Pastel Pink Light Design System (Scoped CSS, Zero Dark Mode)
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

    :root {
        --bg-canvas: #FAF8FF;
        --bg-surface: #FFFFFF;
        --bg-lavender-soft: #F5F0FF;
        --bg-pink-pastel: #FDF2F8;
        --purple-primary: #6D28D9;
        --purple-vibrant: #7C3AED;
        --purple-hover: #5B21B6;
        --pink-accent: #DB2777;
        --pink-border: #FBCFE8;
        --border-subtle: #EAE4F8;
        --border-strong: #D8CCF2;
        --text-heading: #1E1B4B;
        --text-body: #334155;
        --text-muted: #64748B;
        --shadow-card: 0 4px 18px rgba(109, 40, 217, 0.055);
        --shadow-hover: 0 8px 24px rgba(109, 40, 217, 0.11);
        --radius-lg: 18px;
        --radius-md: 14px;
        --radius-sm: 10px;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-canvas) !important;
        color: var(--text-body) !important;
        font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif !important;
        overflow-x: hidden !important;
        max-width: 100% !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        padding-top: 1.1rem !important;
        padding-bottom: 2.2rem !important;
        max-width: 1240px !important;
        overflow-x: hidden !important;
    }

    h1, h2, h3, h4, h5, h6 {
        color: var(--text-heading) !important;
        font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        letter-spacing: -0.015em;
    }

    p, li, span, label, div {
        color: var(--text-body);
    }

    code {
        background-color: #F3E8FF !important;
        color: #5B21B6 !important;
        padding: 2px 6px !important;
        border-radius: 6px !important;
        font-size: 0.86em !important;
    }

    /* ---------------- Sidebar: Soft Purple-Pastel Pink Gradient ---------------- */
    [data-testid="stSidebar"] {
        background: linear-gradient(168deg, #F3E8FF 0%, #FDF2F8 54%, #F6F2FF 100%) !important;
        border-right: 1px solid #E5D9FA !important;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 1.6rem !important;
    }

    .sb-brand-card {
        background: rgba(255, 255, 255, 0.86);
        border: 1px solid #E9D5FF;
        border-radius: var(--radius-md);
        padding: 12px 14px;
        margin-bottom: 12px;
        box-shadow: 0 2px 10px rgba(109, 40, 217, 0.05);
    }
    .sb-brand-pill {
        display: inline-block;
        background: linear-gradient(90deg, #EDE9FE 0%, #FCE7F3 100%);
        color: #6D28D9;
        border: 1px solid #DDD6FE;
        border-radius: 999px;
        padding: 2px 10px;
        font-size: 0.73rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        margin-bottom: 5px;
    }
    .sb-brand-title {
        font-size: 0.98rem;
        font-weight: 800;
        color: var(--text-heading);
        margin: 0;
    }
    .sb-brand-sub {
        font-size: 0.78rem;
        color: var(--text-muted);
        margin: 2px 0 0 0;
    }

    .sb-section-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #6D28D9;
        margin: 10px 0 6px 2px;
    }

    /* Sidebar & Main Expanders */
    [data-testid="stExpander"] {
        background-color: rgba(255, 255, 255, 0.92) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 8px rgba(109, 40, 217, 0.035) !important;
        margin-bottom: 8px !important;
        overflow: hidden !important;
    }
    [data-testid="stExpander"] summary {
        font-weight: 700 !important;
        color: var(--text-heading) !important;
        padding: 0.55rem 0.8rem !important;
    }
    [data-testid="stExpander"] summary:hover {
        background-color: #FAF5FF !important;
        color: var(--purple-primary) !important;
    }

    /* ---------------- Buttons: Secondary, Primary (Active/Selected) & Disabled ---------------- */
    [data-testid="stButton"] button,
    [data-testid="stDownloadButton"] button,
    .stButton > button,
    .stDownloadButton > button {
        border-radius: 11px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        padding: 0.48rem 0.85rem !important;
        transition: all 0.16s ease-in-out !important;
        text-align: left !important;
        justify-content: flex-start !important;
        line-height: 1.35 !important;
        min-height: 2.45rem !important;
    }

    /* Secondary (default white/lavender button) */
    button[data-testid="stBaseButton-secondary"],
    button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: var(--text-heading) !important;
        border: 1px solid #E2D6F8 !important;
        box-shadow: 0 1px 4px rgba(109, 40, 217, 0.04) !important;
    }
    button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
    button[kind="secondary"]:hover:not(:disabled) {
        background: linear-gradient(90deg, #F8F5FF 0%, #FDF2F8 100%) !important;
        border-color: #A855F7 !important;
        color: #5B21B6 !important;
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.12) !important;
        transform: translateY(-1px);
    }

    /* Primary (Selected prompt / Primary CTA: Purple -> Pastel Rose accent) */
    button[data-testid="stBaseButton-primary"],
    button[kind="primary"] {
        background: linear-gradient(135deg, #6D28D9 0%, #8B5CF6 62%, #DB2777 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #6D28D9 !important;
        box-shadow: 0 4px 14px rgba(109, 40, 217, 0.24) !important;
    }
    button[data-testid="stBaseButton-primary"] *,
    button[kind="primary"] * {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
    button[kind="primary"]:hover:not(:disabled) {
        background: linear-gradient(135deg, #5B21B6 0%, #7C3AED 60%, #BE185D 100%) !important;
        box-shadow: 0 6px 18px rgba(109, 40, 217, 0.32) !important;
        transform: translateY(-1px);
    }

    /* Disabled buttons */
    button[data-testid="stBaseButton-secondary"]:disabled,
    button[data-testid="stBaseButton-primary"]:disabled,
    .stButton > button:disabled,
    .stDownloadButton > button:disabled {
        background: #F3F4F6 !important;
        color: #9CA3AF !important;
        border: 1px dashed #D1D5DB !important;
        box-shadow: none !important;
        opacity: 0.72 !important;
        cursor: not-allowed !important;
        transform: none !important;
    }
    button[data-testid="stBaseButton-secondary"]:disabled *,
    button[data-testid="stBaseButton-primary"]:disabled *,
    .stButton > button:disabled p,
    .stDownloadButton > button:disabled p {
        color: #9CA3AF !important;
    }

    /* ---------------- SaaS Header & Executive KPI Cards ---------------- */
    .saas-header-card {
        background: linear-gradient(120deg, #FFFFFF 0%, #FAF5FF 62%, #FDF2F8 100%);
        border: 1px solid var(--border-subtle);
        border-top: 4px solid var(--purple-primary);
        border-radius: var(--radius-lg);
        padding: 20px 24px 18px 24px;
        box-shadow: var(--shadow-card);
        margin-bottom: 14px;
    }
    .header-top-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin-bottom: 8px;
    }
    .header-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #F3E8FF;
        color: #6D28D9;
        border: 1px solid #DDD6FE;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.76rem;
        font-weight: 700;
    }
    .header-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
    }
    .badge-chip {
        display: inline-block;
        background: #FFFFFF;
        color: #4C1D95;
        border: 1px solid #E9D5FF;
        border-radius: 999px;
        padding: 3px 11px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-chip-pink {
        background: #FDF2F8;
        color: #9D174D;
        border: 1px solid #FBCFE8;
    }
    .header-title {
        font-size: 1.65rem;
        font-weight: 800;
        color: var(--text-heading);
        margin: 2px 0 4px 0;
        line-height: 1.25;
    }
    .header-subtitle {
        font-size: 0.92rem;
        color: var(--text-muted);
        margin: 0;
        line-height: 1.5;
    }

    /* Responsive 4-Card KPI Strip */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        margin-bottom: 14px;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        padding: 14px 16px;
        box-shadow: var(--shadow-card);
        position: relative;
        overflow: hidden;
    }
    .kpi-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #7C3AED 0%, #EC4899 100%);
    }
    .kpi-label {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        color: var(--text-muted);
        margin-bottom: 5px;
    }
    .kpi-value {
        font-size: 1.18rem;
        font-weight: 800;
        color: var(--text-heading);
        line-height: 1.25;
        margin-bottom: 4px;
        overflow-wrap: anywhere;
    }
    .kpi-sub {
        font-size: 0.77rem;
        color: #6B7280;
        line-height: 1.35;
    }

    /* Governance & Disclaimer Cards */
    .guardrail-box {
        background-color: #F6F3FF;
        border: 1px solid #E4DCFA;
        border-left: 4px solid var(--purple-primary);
        padding: 11px 16px;
        border-radius: 12px;
        margin-bottom: 10px;
        font-size: 0.87rem;
        line-height: 1.5;
    }
    .disclaimer-box {
        background-color: #FDF2F8;
        border: 1px solid #FBCFE8;
        border-left: 4px solid var(--pink-accent);
        padding: 9px 15px;
        border-radius: 12px;
        margin-bottom: 16px;
        font-size: 0.84rem;
        color: #4A044E;
        line-height: 1.45;
    }

    /* ---------------- Modern Welcome Card (Empty State) ---------------- */
    .welcome-card {
        background: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: 24px 26px;
        box-shadow: var(--shadow-card);
        margin-top: 4px;
        margin-bottom: 16px;
    }
    .welcome-tag {
        display: inline-block;
        background: linear-gradient(90deg, #F3E8FF 0%, #FCE7F3 100%);
        color: #6D28D9;
        border: 1px solid #E9D5FF;
        border-radius: 999px;
        padding: 4px 13px;
        font-size: 0.76rem;
        font-weight: 700;
        margin-bottom: 10px;
    }
    .welcome-title {
        font-size: 1.32rem;
        font-weight: 800;
        color: var(--text-heading);
        margin: 0 0 8px 0;
    }
    .welcome-lead {
        font-size: 0.93rem;
        color: var(--text-body);
        margin: 0 0 16px 0;
        line-height: 1.55;
    }
    .capability-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 14px;
    }
    .cap-tile {
        background: linear-gradient(180deg, #FAF8FF 0%, #FFFFFF 100%);
        border: 1px solid #EDE9FE;
        border-radius: 12px;
        padding: 12px 14px;
    }
    .cap-tile-title {
        font-size: 0.86rem;
        font-weight: 700;
        color: #4C1D95;
        margin-bottom: 4px;
    }
    .cap-tile-desc {
        font-size: 0.80rem;
        color: var(--text-muted);
        line-height: 1.42;
    }
    .welcome-guide {
        background: #FDF2F8;
        border: 1px solid #FBCFE8;
        border-radius: 11px;
        padding: 10px 14px;
        font-size: 0.85rem;
        color: #581C87;
    }

    /* ---------------- Chat Messages: User vs AI Cards ---------------- */
    [data-testid="stChatMessage"] {
        background: #FFFFFF !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 16px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        box-shadow: var(--shadow-card) !important;
    }

    .user-msg-card {
        background: linear-gradient(135deg, #F3E8FF 0%, #FCE7F3 100%);
        border: 1px solid #DDD6FE;
        border-radius: 16px 16px 6px 16px;
        padding: 13px 18px;
        margin-bottom: 4px;
        box-shadow: 0 2px 8px rgba(109, 40, 217, 0.05);
    }
    .user-msg-label {
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #6D28D9;
        margin-bottom: 4px;
    }
    .user-msg-text {
        font-size: 0.96rem;
        font-weight: 600;
        color: var(--text-heading);
        line-height: 1.48;
        overflow-wrap: anywhere;
    }

    .ai-header-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-left: 4px solid var(--purple-primary);
        border-radius: 14px;
        padding: 10px 15px;
        margin-bottom: 10px;
        box-shadow: 0 2px 10px rgba(109, 40, 217, 0.04);
    }
    .ai-role-tag {
        font-size: 0.83rem;
        font-weight: 800;
        color: var(--text-heading);
    }

    /* Validation Verdict Pills */
    .verdict-pill-pass {
        display: inline-block;
        background-color: #F3E8FF;
        color: #5B21B6;
        border: 1px solid #C4B5FD;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .verdict-pill-reject {
        display: inline-block;
        background-color: #FDF2F8;
        color: #9D174D;
        border: 1px solid #F9A8D4;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .verdict-pill-fail {
        display: inline-block;
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FCA5A5;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 700;
    }

    /* Turn Metric Highlight Mini-Cards */
    .turn-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
        gap: 10px;
        margin: 8px 0 12px 0;
    }
    .turn-kpi-card {
        background: #FFFFFF;
        border: 1px solid #E9D5FF;
        border-radius: 12px;
        padding: 10px 13px;
        box-shadow: 0 2px 8px rgba(109, 40, 217, 0.04);
    }
    .turn-kpi-name {
        font-size: 0.73rem;
        font-weight: 700;
        color: var(--text-muted);
        margin-bottom: 3px;
    }
    .turn-kpi-val {
        font-size: 1.02rem;
        font-weight: 800;
        color: #5B21B6;
        overflow-wrap: anywhere;
    }

    /* Unknown Intent Suggestion Box */
    .suggest-box {
        background: linear-gradient(90deg, #FAF5FF 0%, #FDF2F8 100%);
        border: 1px dashed #C084FC;
        border-radius: 12px;
        padding: 12px 15px;
        margin-top: 10px;
        margin-bottom: 10px;
        font-size: 0.87rem;
    }

    /* Markdown Tables & Content Readability */
    .stMarkdown table {
        width: 100% !important;
        border-collapse: collapse !important;
        background: #FFFFFF !important;
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 2px 8px rgba(109, 40, 217, 0.04) !important;
        margin: 10px 0 !important;
    }
    .stMarkdown th {
        background: #F5F0FF !important;
        color: var(--text-heading) !important;
        font-weight: 700 !important;
        padding: 9px 12px !important;
        border-bottom: 1px solid #DDD6FE !important;
    }
    .stMarkdown td {
        padding: 8px 12px !important;
        border-bottom: 1px solid #F1ECF9 !important;
        color: var(--text-body) !important;
    }

    /* Metric cards inside Evidence Expander */
    [data-testid="stMetric"] {
        background: #FAF8FF;
        border: 1px solid #E9D5FF;
        border-radius: 11px;
        padding: 8px 12px;
    }

    /* ---------------- Modern Chat Input Bar ---------------- */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background: linear-gradient(180deg, rgba(250,248,255,0) 0%, #FAF8FF 40%) !important;
    }
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background-color: #FFFFFF !important;
    }
    [data-testid="stChatInput"] {
        border: 1.5px solid #C4B5FD !important;
        border-radius: 16px !important;
        box-shadow: 0 6px 20px rgba(109, 40, 217, 0.09) !important;
        padding: 2px 6px !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: #7C3AED !important;
        box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.16), 0 6px 20px rgba(109, 40, 217, 0.11) !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: #FFFFFF !important;
        color: var(--text-heading) !important;
        font-size: 0.93rem !important;
    }
    [data-testid="stChatInputSubmitButton"] {
        background: linear-gradient(135deg, #6D28D9 0%, #DB2777 100%) !important;
        color: #FFFFFF !important;
        border-radius: 11px !important;
    }
    [data-testid="stChatInputSubmitButton"] svg {
        fill: #FFFFFF !important;
    }

    /* Responsive Breakpoints (Zero Horizontal Scroll) */
    @media (max-width: 1180px) {
        .capability-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    @media (max-width: 1024px) {
        .kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    @media (max-width: 640px) {
        .kpi-grid, .capability-grid {
            grid-template-columns: 1fr;
        }
        .saas-header-card, .welcome-card {
            padding: 16px;
        }
        .header-title {
            font-size: 1.32rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_assistant() -> CoolmateGrowthAssistant:
    return CoolmateGrowthAssistant()


@st.cache_resource
def get_executive_snapshot() -> dict[str, Any]:
    """Read-only canonical KPI snapshot from APPROVED T-02 & T-06 tools (0 invented numbers)."""
    t02 = query_business_performance()["raw_metrics"]
    t06 = query_returns_and_size_chart()["raw_metrics"]
    return {
        "net_revenue_vnd": t02["net_revenue_vnd"],
        "delivered_orders": t02["delivered_orders"],
        "sessions": t02["sessions"],
        "unique_visitors": t02["unique_visitors"],
        "session_cvr_pct": t02["session_cvr_pct"],
        "spend_official_vnd": t02["spend_official_vnd"],
        "spend_null_days": t02["spend_null_days"],
        "kpi_08a_overall_pct": t06["kpi_08a_overall_pct"],
        "total_return_records": t06["total_return_records"],
        "total_refund_vnd": t06["total_refund_vnd"],
    }


QUICK_PROMPT_GROUPS: dict[str, list[tuple[str, str, str]]] = {
    "📊 Tra cứu KPI": [
        (
            "kp_01",
            "Doanh thu thuần & đơn giao 2024–2025",
            "Tổng doanh thu thuần và số đơn giao thành công kỳ 2024–2025 là bao nhiêu?",
        ),
        (
            "kp_02",
            "Tăng trưởng 2025 so với 2024",
            "So sánh doanh thu thuần, phiên và Session CVR năm 2025 so với 2024.",
        ),
        (
            "kp_03",
            "Top khu vực & cơ cấu Khách mới/cũ",
            "Hai khu vực đóng góp doanh thu thuần lớn nhất là đâu?",
        ),
        (
            "kp_04",
            "Kiểm tra KPI bị chặn (KPI-21 POAS)",
            "Lợi nhuận quảng cáo (KPI-21 POAS) của Facebook Ads và Google Brand là bao nhiêu?",
        ),
    ],
    "📣 So sánh kênh": [
        (
            "ch_01",
            "Google Brand/Retarg & bẫy nhân đôi ST-01",
            "Có nên tăng gấp đôi ngân sách Google Brand và Tiếp thị lại theo phát biểu ST-01 không?",
        ),
        (
            "ch_02",
            "New Customer CAC kênh Prospecting",
            "Kênh Prospecting nào có New Customer CAC thấp nhất theo mô hình Position-based (30 ngày)?",
        ),
        (
            "ch_03",
            "Tác động lan tỏa KOL/KOC (KPI-20)",
            "Chiến dịch KOL/KOC có thật sự kém hiệu quả như nhận định ST-02 không?",
        ),
        (
            "ch_04",
            "Độ nhạy 33 ngày spend_vnd NULL & Email",
            "33 ngày thiếu spend_vnd ảnh hưởng thế nào đến tổng chi phí QC và ROAS?",
        ),
    ],
    "📦 Trả hàng": [
        (
            "rt_01",
            "7 nhóm lý do trả hàng MECE (ST-04)",
            "Trả hàng có chủ yếu do khách đổi ý như ST-04 không? Tỷ trọng các nhóm lý do ra sao?",
        ),
        (
            "rt_02",
            "Sự cố Bảng size v2 Quần jean",
            "Cập nhật bảng size v2 từ 15/03/2025 trên Quần jean mang lại kết quả gì?",
        ),
        (
            "rt_03",
            "Kiểm tra bẫy KPI-08B Unit Return Rate",
            "Tỷ lệ đơn vị sản phẩm bị trả lại (KPI-08B Unit Return Rate) là bao nhiêu? Có thể lấy refund_amount / unit_price để tính không?",
        ),
    ],
    "🛒 Phân tích phễu": [
        (
            "fn_01",
            "Chẩn đoán sụt giảm mobile-3.2",
            "Bản cập nhật mobile-3.2 giữa năm 2025 ảnh hưởng thế nào đến phễu thanh toán?",
        ),
        (
            "fn_02",
            "Đối chứng Desktop DiD & phân tầng CMH",
            "Có bằng chứng nào chứng minh sụt giảm mobile-3.2 không phải do mùa vụ hay cơ cấu kênh không?",
        ),
        (
            "fn_03",
            "Presence vs Strict Chronological (CR-16)",
            "Sự khác biệt giữa Presence Funnel và Strict Chronological Funnel toàn hệ thống là gì?",
        ),
    ],
    "💰 Ngân sách": [
        (
            "bg_01",
            "Tổng hợp ưu tiên Giám đốc (ST-07)",
            "Là Giám đốc, quý tới tôi nên sửa gì trước và phân bổ ngân sách marketing thế nào?",
        ),
        (
            "bg_02",
            "Mô phỏng tái phân bổ Q8 (S1 vs S3)",
            "Nếu chuyển 20% ngân sách Brand/Retargeting theo kịch bản S1, Coolmate có chắc chắn thu thêm +61,15 triệu VNĐ mỗi quý không?",
        ),
        (
            "bg_03",
            "Cohort Siêu sale & ngưỡng Freeship 299k",
            "So sánh RPR 180 ngày và Net Revenue LTV 180 ngày giữa khách mới Siêu sale và Ngày thường.",
        ),
        (
            "bg_04",
            "Kiểm tra lọc ngoài kỳ 01/01/2026 (CR-07)",
            "Cho biết doanh thu và số đơn ngày 01/01/2026 (DH0065164, DH0065165).",
        ),
    ],
}

SUGGESTION_CATALOG: list[dict[str, str]] = [
    {
        "id": qid,
        "group": grp,
        "label": label,
        "question": qtext,
        "keywords": f"{grp} {label} {qtext}".lower(),
    }
    for grp, items in QUICK_PROMPT_GROUPS.items()
    for qid, label, qtext in items
]

TURN_METRIC_LABELS: dict[str, tuple[str, str]] = {
    "net_revenue_vnd": ("Doanh thu thuần (total_validated)", "vnd"),
    "delivered_orders": ("Đơn giao thành công", "int"),
    "session_cvr_pct": ("Session CVR", "pct"),
    "spend_official_vnd": ("Chi phí QC (Official)", "vnd"),
    "kpi_08a_overall_pct": ("Tỷ lệ đơn hoàn trả (KPI-08A)", "pct"),
    "kpi_08c_proxy_pct": ("Giá trị hoàn trả (KPI-08C PROXY)", "pct"),
    "v2_post_pct": ("Trả hàng Size Jean sau v2", "pct"),
    "m32_checkout_to_payment_pct": ("Checkout → Payment (mobile-3.2)", "pct"),
    "m32_vs_m31_checkout_diff_pp": ("Chênh lệch mobile-3.2 vs 3.1", "pp"),
    "s1_p50_delta_rev_vnd": ("Chênh lệch P50 Kịch bản S1 [CONDITIONAL]", "vnd"),
    "kol_7d_lift_pct": ("Hiệu ứng lan tỏa KOL 7 ngày [CONDITIONAL]", "pct"),
}


def extract_turn_kpi_cards(tool_results: list[dict[str, Any]], max_cards: int = 4) -> list[tuple[str, str]]:
    """Extracts up to 4 verified KPI highlights directly from tool raw_metrics for SaaS card display."""
    cards: list[tuple[str, str]] = []
    seen: set[str] = set()
    for tr in tool_results:
        raw = tr.get("raw_metrics")
        if not isinstance(raw, dict):
            continue
        for key, (label, kind) in TURN_METRIC_LABELS.items():
            if key in raw and key not in seen and raw[key] is not None:
                val = raw[key]
                if not isinstance(val, (int, float)):
                    continue
                seen.add(key)
                if kind == "vnd":
                    formatted = fmt_vnd(float(val))
                elif kind == "int":
                    formatted = fmt_int(val)
                elif kind == "pp":
                    sign = "+" if float(val) > 0 else ""
                    formatted = f"{sign}{fmt_num(float(val), 2)} pp"
                else:
                    formatted = f"{fmt_num(float(val), 2)}%"
                cards.append((label, formatted))
                if len(cards) >= max_cards:
                    return cards
    return cards


def suggest_nearest_questions(user_query: str, top_k: int = 3) -> list[dict[str, str]]:
    """
    Deterministic nearest-question recommender for OUT_OF_SCOPE_UNKNOWN queries.
    Uses Vietnamese token overlap + SequenceMatcher without generating any numbers.
    """
    q_norm = user_query.lower().strip()
    q_tokens = {tok for tok in re.findall(r"\w+", q_norm) if len(tok) >= 2}

    domain_hints = {
        "giá": "kp_01",
        "lãi": "kp_04",
        "lợi nhuận": "kp_04",
        "quảng cáo": "ch_01",
        "facebook": "ch_02",
        "tiktok": "ch_02",
        "google": "ch_02",
        "influencer": "ch_03",
        "review": "ch_03",
        "đổi hàng": "rt_01",
        "hoàn": "rt_01",
        "áo": "rt_01",
        "quần": "rt_02",
        "size": "rt_02",
        "web": "fn_01",
        "app": "fn_01",
        "giỏ hàng": "fn_01",
        "thanh toán": "fn_01",
        "tiền": "bg_01",
        "chi phí": "bg_02",
        "kế hoạch": "bg_01",
        "chiến lược": "bg_01",
        "ship": "bg_03",
        "vận chuyển": "bg_03",
    }
    boosted_ids = {qid for kw, qid in domain_hints.items() if kw in q_norm}

    scored: list[tuple[float, int, dict[str, str]]] = []
    for idx, item in enumerate(SUGGESTION_CATALOG):
        cand_tokens = set(re.findall(r"\w+", item["keywords"]))
        overlap = len(q_tokens & cand_tokens) / max(1, len(q_tokens)) if q_tokens else 0.0
        seq_ratio = difflib.SequenceMatcher(None, q_norm, item["question"].lower()).ratio()
        boost = 0.35 if item["id"] in boosted_ids else 0.0
        score = overlap * 0.55 + seq_ratio * 0.45 + boost
        scored.append((score, -idx, item))

    scored.sort(reverse=True)
    top = [it for sc, _, it in scored[:top_k] if sc > 0.08]
    if len(top) < top_k:
        fallback_ids = ["bg_01", "kp_01", "rt_02"]
        existing = {x["id"] for x in top}
        for fid in fallback_ids:
            if fid not in existing and len(top) < top_k:
                top.append(next(x for x in SUGGESTION_CATALOG if x["id"] == fid))
    return top[:top_k]


def format_display_markdown_from_result(result: dict[str, Any]) -> str:
    """Hard-block unverified output whenever PythonValidationLayer verdict == FAIL."""
    verdict = result["validation"]["verdict"]
    if verdict == "FAIL":
        return (
            "### ❌ Chặn Đầu ra bởi `PythonValidationLayer` (`FAIL`)\n"
            f"- Phát hiện lỗi đối chiếu số liệu hoặc thiếu nhãn bắt buộc: "
            f"`{json.dumps(result['validation']['errors'], ensure_ascii=False)}`\n"
            "- Hệ thống từ chối hiển thị nội dung chưa đạt kiểm chứng."
        )
    return result["response"]


def build_markdown_export(messages: list[dict[str, Any]]) -> str:
    lines = [
        "# LỊCH SỬ HỘI THOẠI – COOLMATE AI GROWTH ASSISTANT (`BG7 UI v1.2`)",
        f"- **Thời điểm xuất:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`",
        f"- **Số lượt thông điệp:** `{len(messages)}`",
        f"- **Lưu ý bắt buộc:** {TOTAL_VALIDATED_DISCLAIMER}",
        "",
        "---",
        "",
    ]
    turn = 0
    for msg in messages:
        if msg["role"] == "user":
            turn += 1
            lines.append(f"## Lượt {turn} – Người dùng")
            lines.append(msg["content"])
            lines.append("")
        else:
            meta = msg.get("meta", {})
            verdict = meta.get("validation", {}).get("verdict", "N/A")
            intent = meta.get("intent", "N/A")
            tools = ", ".join(meta.get("tools_called", []))
            lines.append(f"### Trợ lý AI (`Verdict: {verdict}` | `Intent: {intent}` | `Tools: {tools}`)")
            lines.append(msg["content"])
            lines.append("")
            lines.append("---")
            lines.append("")
    return "\n".join(lines)


def build_json_evidence_export(messages: list[dict[str, Any]]) -> str:
    turns = []
    current_q = None
    for msg in messages:
        if msg["role"] == "user":
            current_q = msg["content"]
        elif msg["role"] == "assistant":
            meta = msg.get("meta", {})
            turns.append(
                {
                    "question": current_q,
                    "intent": meta.get("intent"),
                    "tools_called": meta.get("tools_called", []),
                    "validation": meta.get("validation", {}),
                    "suggestions": meta.get("suggestions", []),
                    "tool_results": [
                        {
                            "tool_id": tr.get("tool_id"),
                            "status": tr.get("status"),
                            "raw_metrics": tr.get("raw_metrics"),
                            "citations": tr.get("citations"),
                        }
                        for tr in meta.get("tool_results", [])
                    ],
                }
            )
            current_q = None
    payload = {
        "assistant_version": "BG7 UI v1.2 (Purple/Pink SaaS Redesign over v1.0 APPROVED Engine)",
        "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "turn_count": len(turns),
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "turns": turns,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def render_assistant_message(msg_idx: int, content: str, meta: dict[str, Any]) -> None:
    """
    Single unified renderer for BOTH historical messages and newly generated replies.
    Guarantees 100% consistent PASS / FAIL / REJECT_INSUFFICIENT_EVIDENCE UI & error display.
    """
    verdict = meta["validation"]["verdict"]
    errors = meta["validation"].get("errors", [])
    intent = meta["intent"]
    tools_str = ", ".join(meta["tools_called"]) if meta["tools_called"] else "NONE"

    if verdict == "PASS":
        pill_html = '<span class="verdict-pill-pass">✅ PASS • Đã đối chiếu khớp dữ liệu chuẩn BG1–BG6</span>'
        badge = "✅ PASS"
    elif verdict == "REJECT_INSUFFICIENT_EVIDENCE":
        pill_html = '<span class="verdict-pill-reject">🛡️ REJECT_INSUFFICIENT_EVIDENCE • Từ chối an toàn (ngoài phạm vi / thiếu bằng chứng)</span>'
        badge = "🛡️ REJECT_INSUFFICIENT_EVIDENCE"
    else:
        pill_html = '<span class="verdict-pill-fail">❌ FAIL • Đã chặn đầu ra do sai lệch kiểm chứng</span>'
        badge = "❌ FAIL"

    st.markdown(
        f"""
        <div class="ai-header-bar">
            <span class="ai-role-tag">🟣 Coolmate AI Growth Assistant</span>
            {pill_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if verdict == "FAIL" or errors:
        st.error(
            f"PythonValidationLayer chặn lỗi ({verdict}): "
            f"{'; '.join(errors) if errors else 'Không đạt đối chiếu số học.'}"
        )

    # Render contextual verified KPI cards when verdict == PASS
    if verdict == "PASS":
        turn_cards = extract_turn_kpi_cards(meta.get("tool_results", []))
        if turn_cards:
            cards_html = "".join(
                f'<div class="turn-kpi-card">'
                f'<div class="turn-kpi-name">{html.escape(lbl)}</div>'
                f'<div class="turn-kpi-val">{html.escape(val)}</div>'
                f"</div>"
                for lbl, val in turn_cards
            )
            st.markdown(f'<div class="turn-kpi-grid">{cards_html}</div>', unsafe_allow_html=True)

    st.markdown(content)

    # Unknown Intent nearest-question suggestions (zero fabricated numbers)
    suggestions = meta.get("suggestions", [])
    if intent == "OUT_OF_SCOPE_UNKNOWN" and suggestions:
        st.markdown(
            '<div class="suggest-box"><b>💡 Gợi ý câu hỏi gần nhất trong phạm vi dữ liệu được phê duyệt (2024–2025):</b><br/>'
            "Chọn một câu hỏi dưới đây để tra cứu số liệu đã kiểm chứng:</div>",
            unsafe_allow_html=True,
        )
        cols = st.columns(len(suggestions))
        for s_idx, sug in enumerate(suggestions):
            with cols[s_idx]:
                if st.button(
                    f"👉 {sug['label']}",
                    key=f"sug_btn_{msg_idx}_{s_idx}_{sug['id']}",
                    type="primary" if s_idx == 0 else "secondary",
                    use_container_width=True,
                    help=sug["question"],
                ):
                    st.session_state["bg7_v12_selected_qid"] = sug["id"]
                    st.session_state["bg7_v12_pending_prompt"] = sug["question"]
                    st.rerun()

    with st.expander(f"🔍 Truy vết Bằng chứng & Python Validation ({badge} | Intent: {intent} | Tools: {tools_str})"):
        c1, c2, c3 = st.columns(3)
        c1.metric("Validation Verdict", verdict)
        c2.metric("Intent", intent)
        c3.metric("Tools Called", tools_str)
        if errors:
            st.error(f"Chi tiết lỗi Validation: {errors}")
        st.json(
            [
                {
                    "tool_id": tr.get("tool_id"),
                    "status": tr.get("status"),
                    "raw_metrics": tr.get("raw_metrics"),
                    "citations": tr.get("citations"),
                }
                for tr in meta["tool_results"]
            ]
        )


def process_user_question(question: str) -> None:
    assistant = get_assistant()
    result = assistant.answer(question)
    displayed_md = format_display_markdown_from_result(result)
    suggestions = (
        suggest_nearest_questions(question, top_k=3)
        if result["intent"] == "OUT_OF_SCOPE_UNKNOWN"
        else []
    )
    meta_payload = {
        "intent": result["intent"],
        "tools_called": result["tools_called"],
        "validation": result["validation"],
        "tool_results": result["tool_results"],
        "suggestions": suggestions,
    }
    st.session_state["bg7_v12_messages"].append({"role": "user", "content": question})
    st.session_state["bg7_v12_messages"].append({"role": "assistant", "content": displayed_md, "meta": meta_payload})


# ==============================================================================
# Session State Initialization
# ==============================================================================
if "bg7_v12_messages" not in st.session_state:
    st.session_state["bg7_v12_messages"] = []
if "bg7_v12_pending_prompt" not in st.session_state:
    st.session_state["bg7_v12_pending_prompt"] = None
if "bg7_v12_selected_qid" not in st.session_state:
    st.session_state["bg7_v12_selected_qid"] = None
if "bg7_v12_demo_q_loaded" not in st.session_state:
    st.session_state["bg7_v12_demo_q_loaded"] = False
    demo_qid = st.query_params.get("demo_q")
    if demo_qid:
        matched_demo = next((it for it in SUGGESTION_CATALOG if it["id"] == demo_qid), None)
        if matched_demo:
            st.session_state["bg7_v12_selected_qid"] = matched_demo["id"]
            st.session_state["bg7_v12_pending_prompt"] = matched_demo["question"]
            st.session_state["bg7_v12_demo_q_loaded"] = True

# ==============================================================================
# Header, Live Verified KPI Cards & Mandatory Governance Banners
# ==============================================================================
snap = get_executive_snapshot()

st.markdown(
    """
    <div class="saas-header-card">
        <div class="header-top-row">
            <span class="header-eyebrow">🟣 COOLMATE ANALYTICS • CM-GRW-DA-10 • UI v1.2</span>
            <div class="header-badges">
                <span class="badge-chip">🔒 100% Read-Only</span>
                <span class="badge-chip">🛠️ 8 Data Query Tools (T-01..T-08)</span>
                <span class="badge-chip badge-chip-pink">🛡️ PythonValidationLayer</span>
            </div>
        </div>
        <div class="header-title">Coolmate AI Growth Assistant</div>
        <p class="header-subtitle">
            Trợ lý Phân tích Tăng trưởng Đa kênh, Phễu Chuyển đổi & Hàng Trả lại • Truy xuất trực tiếp từ Baseline
            <b>BG1–BG6 APPROVED</b> giai đoạn <b>01/01/2024 – 31/12/2025</b>.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Doanh thu thuần (2024–2025)</div>
            <div class="kpi-value">{fmt_vnd(snap['net_revenue_vnd'])}</div>
            <div class="kpi-sub">{fmt_int(snap['delivered_orders'])} đơn giao • <code>total_validated</code></div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Phiên truy cập &amp; CVR</div>
            <div class="kpi-value">{fmt_int(snap['sessions'])} phiên</div>
            <div class="kpi-sub">Session CVR: <b>{fmt_num(snap['session_cvr_pct'], 2)}%</b> • {fmt_int(snap['unique_visitors'])} visitors</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Chi phí Quảng cáo (Official)</div>
            <div class="kpi-value">{fmt_vnd(snap['spend_official_vnd'])}</div>
            <div class="kpi-sub">Bảo toàn <b>{snap['spend_null_days']}</b> ngày <code>spend_vnd NULL</code></div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Tỷ lệ Đơn hoàn trả (KPI-08A)</div>
            <div class="kpi-value">{fmt_num(snap['kpi_08a_overall_pct'], 2)}%</div>
            <div class="kpi-sub">{fmt_int(snap['total_return_records'])} phiếu • Hoàn {fmt_vnd(snap['total_refund_vnd'])}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="guardrail-box">
        <b>🛡️ Trạng thái Quản trị &amp; Guardrails Đang Kích hoạt:</b><br/>
        • <b>Phạm vi dữ liệu:</b> <code>01/01/2024 – 31/12/2025</code> (lọc loại <code>2</code> đơn ngày <code>2026-01-01</code> tại tầng truy vấn theo <code>CR-07</code>; tuân thủ <code>CR-05 Pre-Agg</code> <code>0</code> fan-out).<br/>
        • <b>Trạng thái KPI khóa cứng:</b> <code>KPI-08B = BLOCKED</code> (thiếu <code>return_qty</code>) | <code>KPI-21 = BLOCKED</code> (thiếu <code>COGS</code>) | <code>KPI-08C = PROXY</code> | <code>KPI-20 = CONDITIONAL</code> | <code>Q8 = CONDITIONAL</code> | Giữ nguyên <code>33</code> ngày <code>spend_vnd NULL</code>.
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="disclaimer-box"><b>⚠️ Lưu ý bắt buộc về doanh thu:</b> {TOTAL_VALIDATED_DISCLAIMER}</div>',
    unsafe_allow_html=True,
)

# ==============================================================================
# Process Incoming Input Before Sidebar Render (keeps Export synced on 1st turn)
# ==============================================================================
user_input = st.chat_input(
    "Nhập câu hỏi tiếng Việt về KPI, kênh marketing, trả hàng, phễu chuyển đổi hoặc mô phỏng ngân sách..."
)
if user_input:
    # Free-text input clears sidebar preset selection highlight unless matched
    matched_id = next((it["id"] for it in SUGGESTION_CATALOG if it["question"] == user_input.strip()), None)
    st.session_state["bg7_v12_selected_qid"] = matched_id

pending_q = st.session_state["bg7_v12_pending_prompt"]
if pending_q is not None:
    st.session_state["bg7_v12_pending_prompt"] = None
active_question = pending_q or user_input

if active_question:
    process_user_question(active_question)

# ==============================================================================
# Sidebar: Purple/Pastel-Pink Gradient, 5 Prompt Groups (18 Prompts) & Export
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand-card">
            <span class="sb-brand-pill">✨ PURPLE / PASTEL PINK UI v1.2</span>
            <p class="sb-brand-title">Coolmate Growth AI</p>
            <p class="sb-brand-sub">18 kịch bản kiểm chứng • 5 nhóm nghiệp vụ</p>
        </div>
        <div class="sb-section-label">🧭 Câu hỏi Mẫu Theo Nhóm</div>
        """,
        unsafe_allow_html=True,
    )

    selected_qid = st.session_state["bg7_v12_selected_qid"]
    # Expand the group containing the active selection (or group 0 by default)
    selected_group = next(
        (grp for grp, items in QUICK_PROMPT_GROUPS.items() if any(qid == selected_qid for qid, _, _ in items)),
        None,
    )

    for g_idx, (group_title, prompts) in enumerate(QUICK_PROMPT_GROUPS.items()):
        is_group_open = (group_title == selected_group) if selected_group else (g_idx == 0)
        with st.expander(group_title, expanded=is_group_open):
            for qid, label, qtext in prompts:
                is_active = qid == selected_qid
                display_lbl = f"✦ {label}" if is_active else label
                if st.button(
                    display_lbl,
                    key=f"sb_{qid}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    help=qtext,
                ):
                    st.session_state["bg7_v12_selected_qid"] = qid
                    st.session_state["bg7_v12_pending_prompt"] = qtext
                    st.rerun()

    st.markdown('<div class="sb-section-label">📥 Xuất Báo cáo &amp; Bằng chứng</div>', unsafe_allow_html=True)
    msgs_now = st.session_state["bg7_v12_messages"]
    has_history = len(msgs_now) > 0
    md_export_data = build_markdown_export(msgs_now) if has_history else "# Chưa có lịch sử hội thoại\n"
    json_export_data = build_json_evidence_export(msgs_now) if has_history else "{}\n"

    st.download_button(
        label="📄 Tải lịch sử hội thoại (.md)",
        data=md_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_2_chat_history.md",
        mime="text/markdown",
        disabled=not has_history,
        type="primary" if has_history else "secondary",
        key="dl_markdown_btn",
        use_container_width=True,
    )
    st.download_button(
        label="🧾 Tải bằng chứng JSON (.json)",
        data=json_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_2_evidence.json",
        mime="application/json",
        disabled=not has_history,
        key="dl_json_btn",
        use_container_width=True,
    )

    if st.button(
        "🗑️ Xóa lịch sử hội thoại",
        key="clear_history_v12",
        disabled=not has_history,
        use_container_width=True,
    ):
        st.session_state["bg7_v12_messages"] = []
        st.session_state["bg7_v12_pending_prompt"] = None
        st.session_state["bg7_v12_selected_qid"] = None
        st.rerun()

    st.divider()
    st.caption(
        "Engine lõi: `BG7 v1.0 APPROVED` • Giao diện: `BG7 UI v1.2` *(Isolated Purple/Pink SaaS)* • `100% Read-Only`"
    )

# ==============================================================================
# Empty State Welcome Card OR Unified Conversation History Render
# ==============================================================================
if len(st.session_state["bg7_v12_messages"]) == 0:
    st.markdown(
        """
        <div class="welcome-card">
            <span class="welcome-tag">✨ CHÀO MỪNG ĐẾN VỚI COOLMATE GROWTH WORKSPACE</span>
            <h3 class="welcome-title">👋 Xin chào! Tôi là Coolmate AI Growth Assistant (Giao diện SaaS v1.2)</h3>
            <p class="welcome-lead">
                Tôi hỗ trợ Ban Giám đốc và các đội Tăng trưởng, Sản phẩm, Vận hành tra cứu tức thời các kết quả phân tích đã kiểm toán
                của Coolmate giai đoạn <b>01/01/2024 – 31/12/2025</b> với cam kết <b>0 tự suy diễn số liệu</b>:
            </p>
            <div class="capability-grid">
                <div class="cap-tile">
                    <div class="cap-tile-title">📊 Tra cứu KPI Kinh doanh</div>
                    <div class="cap-tile-desc">Doanh thu thuần, đơn giao, tăng trưởng YoY 2025 vs 2024, cơ cấu khu vực &amp; khách mới/cũ.</div>
                </div>
                <div class="cap-tile">
                    <div class="cap-tile-title">📣 Đa kênh &amp; KOL/KOC</div>
                    <div class="cap-tile-desc">Last-click vs Position-based ROAS, New Customer CAC, độ nhạy 33 ngày NULL &amp; KOL 7 ngày.</div>
                </div>
                <div class="cap-tile">
                    <div class="cap-tile-title">📦 Phân tích Hàng trả lại</div>
                    <div class="cap-tile-desc">7 nhóm lý do MECE do AI phân loại và kiểm định DiD sự cố bảng size <code>v2</code> Quần jean.</div>
                </div>
                <div class="cap-tile">
                    <div class="cap-tile-title">🛒 Chẩn đoán Phễu 5 bước</div>
                    <div class="cap-tile-desc">Điểm rơi thanh toán <code>mobile-3.2</code>, đối chứng Desktop DiD/CMH &amp; Presence vs Strict.</div>
                </div>
                <div class="cap-tile">
                    <div class="cap-tile-title">💰 Mô phỏng Ngân sách</div>
                    <div class="cap-tile-desc">Kịch bản <code>Q8 [CONDITIONAL]</code>, hành vi gom đơn Freeship <code>299k</code> &amp; 5 ưu tiên <code>ST-07</code>.</div>
                </div>
            </div>
            <div class="welcome-guide">
                <b>💡 Hướng dẫn bắt đầu nhanh:</b> Chọn một thẻ chủ đề ngay bên dưới, chọn trong <b>18 câu hỏi mẫu</b> theo 5 nhóm ở thanh bên trái,
                hoặc nhập trực tiếp câu hỏi tiếng Việt vào thanh chat cuối màn hình.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("##### ⚡ Khám phá nhanh 5 chủ đề trọng tâm:")
    quick_starters = [
        ("📊 KPI 2024–2025", "kp_01", QUICK_PROMPT_GROUPS["📊 Tra cứu KPI"][0][2], "es_kp"),
        ("📣 Attribution ST-01", "ch_01", QUICK_PROMPT_GROUPS["📣 So sánh kênh"][0][2], "es_ch"),
        ("📦 Bảng size v2 Jean", "rt_02", QUICK_PROMPT_GROUPS["📦 Trả hàng"][1][2], "es_rt"),
        ("🛒 Sự cố mobile-3.2", "fn_01", QUICK_PROMPT_GROUPS["🛒 Phân tích phễu"][0][2], "es_fn"),
        ("💰 Ưu tiên Giám đốc ST-07", "bg_01", QUICK_PROMPT_GROUPS["💰 Ngân sách"][0][2], "es_bg"),
    ]
    es_cols = st.columns(5)
    for idx, (btn_lbl, qid_ref, btn_q, btn_key) in enumerate(quick_starters):
        with es_cols[idx]:
            if st.button(
                btn_lbl,
                key=btn_key,
                type="primary" if idx == 0 else "secondary",
                use_container_width=True,
                help=btn_q,
            ):
                st.session_state["bg7_v12_selected_qid"] = qid_ref
                st.session_state["bg7_v12_pending_prompt"] = btn_q
                st.rerun()
else:
    for m_idx, msg in enumerate(st.session_state["bg7_v12_messages"]):
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(
                    f"""
                    <div class="user-msg-card">
                        <div class="user-msg-label">👤 Câu hỏi Người dùng</div>
                        <div class="user-msg-text">{html.escape(msg["content"])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                render_assistant_message(m_idx, msg["content"], msg["meta"])
