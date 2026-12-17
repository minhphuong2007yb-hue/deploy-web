"""
BG7 UI v1.2.2 — COOLMATE AI GROWTH ASSISTANT (Sidebar Redesign Edition).
Stored in isolated version directory G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py.

Scope & Governance Guarantees:
- Strictly upgrades ONLY the Sidebar navigation into a Premium SaaS Purple/Pastel-Pink Navigation Rail.
- Preserves 100% of main application layout, 6-block AI Response renderer, KPI cards, and 18 sample questions from v1.2.1.
- 0 modifications to BG7 v1.0 APPROVED (demo/chat_app.py, growth_assistant.py, data_query_tools.py).
- 0 modifications to BG7 UI v1.1 (demo_v1_1/*), BG7 UI v1.2 (demo_v1_2/*), or BG7 UI v1.2.1 (demo_v1_2_1/*).
- 0 modifications to 132/132 locked BG1-BG9 SHA-256 baselines.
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
    page_title="Coolmate AI Growth Assistant • Sidebar Redesign (BG7 UI v1.2.2)",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# Premium SaaS Analytics Design System (Light Purple / Pastel Pink / Crisp White)
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

    :root {
        --bg-app: #F9F8FC;
        --bg-card: #FFFFFF;
        --bg-subtle: #F5F3FA;
        --bg-rose-soft: #FDF4F8;
        --purple-700: #5B21B6;
        --purple-600: #6D28D9;
        --purple-500: #7C3AED;
        --purple-100: #EDE9FE;
        --purple-50: #F6F3FF;
        --pink-600: #BE185D;
        --pink-500: #DB2777;
        --pink-100: #FCE7F3;
        --border-light: #E7E2F3;
        --border-medium: #D5CCE8;
        --text-primary: #1E1B4B;
        --text-secondary: #334155;
        --text-muted: #64748B;
        --shadow-xs: 0 1px 3px rgba(30, 27, 75, 0.04);
        --shadow-sm: 0 2px 10px rgba(91, 33, 182, 0.045);
        --radius-lg: 14px;
        --radius-md: 11px;
        --radius-sm: 8px;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-app) !important;
        color: var(--text-secondary) !important;
        font-family: 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif !important;
        font-size: 14.5px !important;
        line-height: 1.56 !important;
        overflow-x: hidden !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
        height: 2.2rem !important;
    }

    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        padding-top: 2.0rem !important;
        padding-bottom: 5.5rem !important;
        max-width: 1220px !important;
        overflow-x: hidden !important;
    }

    h1, h2, h3, h4, h5, h6 {
        color: var(--text-primary) !important;
        font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        letter-spacing: -0.015em !important;
    }

    p, li {
        color: var(--text-secondary) !important;
        line-height: 1.58 !important;
    }

    code {
        background-color: var(--purple-50) !important;
        color: var(--purple-700) !important;
        border: 1px solid #E5DEFA !important;
        padding: 1px 5px !important;
        border-radius: 5px !important;
        font-size: 0.84em !important;
        font-weight: 600 !important;
    }

    /* ---------------- A. COMPACT EXECUTIVE HEADER ---------------- */
    .pro-header {
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-left: 4px solid var(--purple-600);
        border-radius: var(--radius-lg);
        padding: 12px 18px;
        box-shadow: var(--shadow-xs);
        margin-bottom: 10px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
    }
    .pro-header-left {
        display: flex;
        flex-direction: column;
        gap: 2px;
    }
    .pro-title-row {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .pro-header .pro-title,
    h1.pro-title {
        font-size: 1.26rem !important;
        font-weight: 800 !important;
        color: var(--text-primary) !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.25 !important;
    }
    .pro-project-code {
        display: inline-block;
        background: var(--purple-50);
        color: var(--purple-700);
        border: 1px solid #DDD6FE;
        border-radius: 6px;
        padding: 1px 8px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.02em;
    }
    .pro-subtitle {
        font-size: 0.81rem;
        color: var(--text-muted);
        margin: 0;
    }
    .pro-badges {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 6px;
    }
    .pro-badge {
        display: inline-flex;
        align-items: center;
        height: 24px;
        padding: 0 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
        background: var(--bg-subtle);
        color: var(--text-primary);
        border: 1px solid var(--border-light);
        white-space: nowrap;
    }
    .pro-badge-ro {
        background: var(--purple-50);
        color: var(--purple-700);
        border-color: #D8CEFA;
    }
    .pro-badge-val {
        background: var(--bg-rose-soft);
        color: var(--pink-600);
        border-color: #F9D0E3;
    }

    /* Compact Governance & Disclaimer Strip */
    .gov-strip {
        display: grid;
        grid-template-columns: 1.35fr 1fr;
        gap: 10px;
        margin-bottom: 12px;
    }
    .gov-item {
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 8px 13px;
        font-size: 0.78rem;
        line-height: 1.45;
        color: var(--text-secondary);
        box-shadow: var(--shadow-xs);
    }
    .gov-item-purple {
        border-left: 3px solid var(--purple-600);
    }
    .gov-item-pink {
        border-left: 3px solid var(--pink-500);
        background: #FFFAFC;
    }

    /* ---------------- B. PREMIUM SAAS SIDEBAR REDESIGN (v1.2.2) ---------------- */
    [data-testid="stSidebar"] {
        background:
            radial-gradient(120% 45% at 100% 0%, rgba(251, 207, 232, 0.28) 0%, rgba(251, 207, 232, 0) 60%),
            radial-gradient(95% 42% at 0% 100%, rgba(244, 114, 182, 0.18) 0%, rgba(244, 114, 182, 0) 56%),
            linear-gradient(174deg, #3B0764 0%, #4C1D95 45%, #5B21B6 78%, #6D28D9 100%) !important;
        border-right: 1px solid rgba(233, 213, 255, 0.30) !important;
        box-shadow: 4px 0 22px rgba(30, 27, 75, 0.10) !important;
    }
    [data-testid="stSidebar"][aria-expanded="true"] {
        min-width: 306px !important;
        max-width: 322px !important;
        width: 314px !important;
    }
    [data-testid="stSidebar"] .block-container,
    [data-testid="stSidebarUserContent"] {
        padding-top: 0.45rem !important;
        padding-bottom: 1.35rem !important;
        padding-left: 0.92rem !important;
        padding-right: 0.92rem !important;
    }

    /* Native Sidebar Collapse / Expand Toggle Buttons (Always Visible & Stable) */
    [data-testid="stSidebarHeader"] {
        padding: 0.55rem 0.85rem 0.15rem 0.85rem !important;
        min-height: 2.1rem !important;
    }
    [data-testid="stSidebarCollapseButton"] {
        opacity: 1 !important;
        visibility: visible !important;
    }
    [data-testid="stSidebarCollapseButton"] button {
        background: rgba(255, 255, 255, 0.14) !important;
        border: 1px solid rgba(251, 207, 232, 0.36) !important;
        border-radius: 8px !important;
        color: #FFFFFF !important;
        width: 30px !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 0 !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        transition: background-color 0.15s ease, border-color 0.15s ease !important;
    }
    [data-testid="stSidebarCollapseButton"] button:hover {
        background: rgba(255, 255, 255, 0.24) !important;
        border-color: #FBCFE8 !important;
    }
    [data-testid="stSidebarCollapseButton"] svg {
        fill: #FFFFFF !important;
        color: #FFFFFF !important;
    }
    button[data-testid="stExpandSidebarButton"],
    [data-testid="stExpandSidebarButton"] button,
    [data-testid="collapsedControl"] button {
        background: #FFFFFF !important;
        border: 1.5px solid #C4B5FD !important;
        border-radius: 8px !important;
        color: #4C1D95 !important;
        box-shadow: 0 2px 8px rgba(91, 33, 182, 0.14) !important;
    }
    button[data-testid="stExpandSidebarButton"] svg,
    [data-testid="stExpandSidebarButton"] svg,
    [data-testid="collapsedControl"] svg {
        fill: #4C1D95 !important;
        color: #4C1D95 !important;
    }

    /* 1. Brand Identity Area: COOLMATE AI */
    .sb-brand-box {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 10px 12px;
        margin-bottom: 9px;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 12px;
    }
    .sb-logo-mark {
        width: 38px;
        height: 38px;
        min-width: 38px;
        border-radius: 10px;
        background: linear-gradient(135deg, #FBCFE8 0%, #EDE9FE 100%);
        border: 1px solid rgba(255, 255, 255, 0.75);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 3px 10px rgba(17, 6, 41, 0.22);
    }
    .sb-brand-text {
        display: flex;
        flex-direction: column;
        gap: 1px;
        min-width: 0;
    }
    .sb-brand-name {
        font-size: 0.96rem !important;
        font-weight: 800 !important;
        letter-spacing: 0.045em !important;
        color: #FFFFFF !important;
        margin: 0 !important;
        line-height: 1.2 !important;
    }
    .sb-brand-sub {
        font-size: 0.72rem !important;
        font-weight: 500 !important;
        color: #F5D0FE !important;
        margin: 0 !important;
        line-height: 1.25 !important;
    }

    /* 2. Dedicated Read-Only Status Zone */
    .sb-readonly-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background: rgba(20, 7, 46, 0.34);
        border: 1px solid rgba(251, 207, 232, 0.32);
        border-radius: 10px;
        padding: 8px 11px;
        margin-bottom: 12px;
    }
    .sb-ro-left {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
    }
    .sb-ro-icon {
        width: 26px;
        height: 26px;
        min-width: 26px;
        border-radius: 7px;
        background: rgba(251, 207, 232, 0.16);
        border: 1px solid rgba(251, 207, 232, 0.32);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .sb-ro-title {
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        color: #FFFFFF !important;
        letter-spacing: 0.02em !important;
        margin: 0 !important;
        line-height: 1.2 !important;
    }
    .sb-ro-desc {
        font-size: 0.67rem !important;
        color: #E9D5FF !important;
        margin: 1px 0 0 0 !important;
        line-height: 1.2 !important;
    }
    .sb-ro-pill {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        background: rgba(251, 207, 232, 0.20);
        color: #FCE7F3 !important;
        border: 1px solid rgba(251, 207, 232, 0.48);
        border-radius: 999px;
        padding: 2px 8px;
        font-size: 0.64rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }
    .sb-ro-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #F9A8D4;
        display: inline-block;
    }

    /* 3. Standardized Section Headings (TỔNG QUAN / TRUY VẤN PHÂN TÍCH / CÔNG CỤ) */
    .sb-sec-heading {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.69rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.075em !important;
        color: #FBCFE8 !important;
        margin: 12px 2px 6px 2px !important;
        padding-bottom: 4px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    }
    .sb-sec-heading svg {
        width: 13px;
        height: 13px;
        min-width: 13px;
        stroke: #FBCFE8;
    }

    /* Main-Area Expanders (Keep Light Surface) */
    [data-testid="stMain"] [data-testid="stExpander"] {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-light) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        margin-bottom: 6px !important;
    }
    [data-testid="stMain"] [data-testid="stExpander"] summary {
        font-size: 0.83rem !important;
        font-weight: 700 !important;
        color: var(--text-primary) !important;
        padding: 0.45rem 0.7rem !important;
    }
    [data-testid="stMain"] [data-testid="stExpander"] summary:hover {
        background-color: var(--purple-50) !important;
        color: var(--purple-700) !important;
    }

    /* Sidebar Expanders (Uniform Frosted Purple Glass) */
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.07) !important;
        border: 1px solid rgba(233, 213, 255, 0.20) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        margin-bottom: 6px !important;
        transition: background-color 0.15s ease, border-color 0.15s ease !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"]:hover {
        border-color: rgba(251, 207, 232, 0.42) !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] details,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] {
        background: transparent !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] summary,
    [data-testid="stSidebar"] [data-testid="stExpander"] details > summary,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
        background: rgba(255, 255, 255, 0.08) !important;
        font-size: 0.81rem !important;
        font-weight: 600 !important;
        color: #FFFFFF !important;
        padding: 0.46rem 0.72rem !important;
        border-radius: 9px !important;
        transition: background-color 0.15s ease !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
        background: rgba(255, 255, 255, 0.15) !important;
        border-bottom: 1px solid rgba(251, 207, 232, 0.22) !important;
        border-radius: 9px 9px 0 0 !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span {
        color: #FFFFFF !important;
        font-size: 0.81rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
        fill: #FBCFE8 !important;
        color: #FBCFE8 !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {
        background: rgba(255, 255, 255, 0.10) !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpanderDetails"] {
        padding: 0.25rem 0.55rem 0.55rem 0.55rem !important;
    }

    /* ---------------- BUTTONS & MICRO-INTERACTIONS (ZERO LAYOUT JITTER) ---------------- */
    [data-testid="stButton"] button,
    [data-testid="stDownloadButton"] button,
    .stButton > button,
    .stDownloadButton > button {
        border-radius: 9px !important;
        font-weight: 600 !important;
        font-size: 0.81rem !important;
        padding: 0.42rem 0.75rem !important;
        transition: background-color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease, color 0.15s ease, padding-left 0.15s ease !important;
        text-align: left !important;
        justify-content: flex-start !important;
        line-height: 1.32 !important;
        min-height: 2.28rem !important;
        box-sizing: border-box !important;
    }

    /* Main-Area Default Secondary Button */
    [data-testid="stMain"] button[data-testid="stBaseButton-secondary"],
    [data-testid="stMain"] button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: var(--text-secondary) !important;
        border: 1px solid var(--border-light) !important;
        box-shadow: none !important;
    }
    [data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
    [data-testid="stMain"] button[kind="secondary"]:hover:not(:disabled) {
        background-color: var(--purple-50) !important;
        border-color: #B794F4 !important;
        color: var(--purple-700) !important;
        box-shadow: 0 2px 6px rgba(109, 40, 217, 0.08) !important;
    }

    /* Main-Area Primary Button */
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"],
    [data-testid="stMain"] button[kind="primary"] {
        background: linear-gradient(135deg, #5B21B6 0%, #6D28D9 72%, #9D174D 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #5B21B6 !important;
        box-shadow: 0 2px 8px rgba(91, 33, 182, 0.18) !important;
    }
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"] *,
    [data-testid="stMain"] button[kind="primary"] * {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
    [data-testid="stMain"] button[kind="primary"]:hover:not(:disabled) {
        background: linear-gradient(135deg, #4C1D95 0%, #5B21B6 72%, #831843 100%) !important;
        box-shadow: 0 3px 10px rgba(91, 33, 182, 0.24) !important;
    }

    /* Sidebar Unselected Navigation & Tool Items (Uniform Icon, Size, Margin, Gentle Hover) */
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]:not(:disabled),
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-secondary"]:not(:disabled),
    [data-testid="stSidebar"] button[kind="secondary"]:not(:disabled) {
        background: rgba(255, 255, 255, 0.09) !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(233, 213, 255, 0.20) !important;
        box-shadow: none !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]:not(:disabled) p,
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-secondary"]:not(:disabled) p {
        color: #F8FAFC !important;
        font-size: 0.80rem !important;
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]:not(:disabled) span,
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-secondary"]:not(:disabled) span {
        color: #FBCFE8 !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-secondary"]:hover:not(:disabled) {
        background: rgba(255, 255, 255, 0.17) !important;
        border-color: rgba(251, 207, 232, 0.55) !important;
        padding-left: 0.88rem !important;
        box-shadow: 0 2px 8px rgba(17, 6, 41, 0.18) !important;
    }

    /* Sidebar SELECTED Item: Bright Light Surface, Deep Purple Text & Pastel-Pink Status Indicator */
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"],
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"],
    [data-testid="stSidebar"] button[kind="primary"] {
        background: linear-gradient(90deg, #FFFFFF 0%, #FDF2F8 100%) !important;
        color: #4C1D95 !important;
        border: 1px solid #FFFFFF !important;
        border-left: 4px solid #F472B6 !important;
        box-shadow: 0 4px 14px rgba(17, 6, 41, 0.26) !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] p,
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] p {
        color: #4C1D95 !important;
        font-size: 0.80rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] span,
    [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] span {
        color: #DB2777 !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {
        background: #FFFFFF !important;
        padding-left: 0.84rem !important;
    }

    /* Sidebar Disabled Buttons */
    [data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:disabled,
    [data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:disabled {
        background: rgba(255, 255, 255, 0.04) !important;
        color: rgba(233, 213, 255, 0.42) !important;
        border: 1px dashed rgba(233, 213, 255, 0.18) !important;
        box-shadow: none !important;
        opacity: 0.80 !important;
        cursor: not-allowed !important;
    }
    [data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:disabled *,
    [data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:disabled * {
        color: rgba(233, 213, 255, 0.42) !important;
    }

    /* Main-Area Disabled Button */
    [data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:disabled,
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"]:disabled {
        background: #F4F4F7 !important;
        color: #94A3B8 !important;
        border: 1px dashed #CBD5E1 !important;
        box-shadow: none !important;
        opacity: 0.78 !important;
        cursor: not-allowed !important;
    }
    [data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:disabled *,
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"]:disabled * {
        color: #94A3B8 !important;
    }

    .sb-footer-note {
        margin-top: 10px;
        padding-top: 8px;
        border-top: 1px solid rgba(255, 255, 255, 0.12);
        font-size: 0.68rem !important;
        color: rgba(233, 213, 255, 0.76) !important;
        line-height: 1.4 !important;
    }

    /* ---------------- C. UNIFORM KPI CARDS ---------------- */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        align-items: stretch;
        gap: 12px;
        margin-bottom: 12px;
    }
    .kpi-card {
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 13px 15px;
        box-shadow: var(--shadow-xs);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 104px;
        position: relative;
        overflow: hidden;
    }
    .kpi-card::after {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2.5px;
        background: linear-gradient(90deg, #6D28D9 0%, #EC4899 100%);
        opacity: 0.85;
    }
    .kpi-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        margin-bottom: 6px;
    }
    .kpi-label {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.035em;
        color: var(--text-muted);
    }
    .kpi-tag {
        font-size: 0.66rem;
        font-weight: 700;
        padding: 1px 6px;
        border-radius: 4px;
        background: var(--purple-50);
        color: var(--purple-700);
        border: 1px solid #E2D9FA;
        white-space: nowrap;
    }
    .kpi-tag-rose {
        background: var(--bg-rose-soft);
        color: var(--pink-600);
        border-color: #F9D0E3;
    }
    .kpi-value {
        font-size: 1.22rem;
        font-weight: 800;
        color: var(--text-primary);
        line-height: 1.22;
        font-variant-numeric: tabular-nums;
        margin-bottom: 5px;
    }
    .kpi-meta {
        font-size: 0.74rem;
        color: var(--text-muted);
        line-height: 1.35;
    }

    /* ---------------- WELCOME CARD (EMPTY STATE) ---------------- */
    .welcome-card {
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-lg);
        padding: 18px 22px;
        box-shadow: var(--shadow-sm);
        margin-bottom: 14px;
    }
    .welcome-eyebrow {
        display: inline-block;
        background: var(--purple-50);
        color: var(--purple-700);
        border: 1px solid #DDD6FE;
        border-radius: 6px;
        padding: 2px 9px;
        font-size: 0.71rem;
        font-weight: 700;
        margin-bottom: 7px;
    }
    .welcome-title {
        font-size: 1.14rem;
        font-weight: 800;
        color: var(--text-primary);
        margin: 0 0 6px 0;
    }
    .welcome-desc {
        font-size: 0.86rem;
        color: var(--text-secondary);
        margin: 0 0 13px 0;
    }
    .cap-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        align-items: stretch;
        gap: 9px;
        margin-bottom: 12px;
    }
    .cap-card {
        background: #FCFBFF;
        border: 1px solid var(--border-light);
        border-radius: 10px;
        padding: 10px 12px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
    }
    .cap-title {
        font-size: 0.80rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 3px;
    }
    .cap-text {
        font-size: 0.75rem;
        color: var(--text-muted);
        line-height: 1.4;
    }
    .welcome-tip {
        background: var(--bg-rose-soft);
        border: 1px solid #F9D5E6;
        border-radius: 9px;
        padding: 8px 12px;
        font-size: 0.80rem;
        color: #581C87;
    }

    /* ---------------- D. AI RESPONSE: 6 STRUCTURED EXECUTIVE BLOCKS ---------------- */
    [data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding: 0.25rem 0 !important;
        margin-bottom: 0.35rem !important;
        box-shadow: none !important;
    }

    .user-query-box {
        background: linear-gradient(90deg, #F3EEFF 0%, #FDF2F7 100%);
        border: 1px solid #DDD3F5;
        border-radius: 12px 12px 4px 12px;
        padding: 10px 15px;
    }
    .user-query-meta {
        font-size: 0.70rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--purple-700);
        margin-bottom: 2px;
    }
    .user-query-text {
        font-size: 0.92rem;
        font-weight: 600;
        color: var(--text-primary);
    }

    .ai-response-shell {
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-lg);
        padding: 14px 18px;
        box-shadow: var(--shadow-sm);
        margin-bottom: 6px;
    }
    .ai-top-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding-bottom: 10px;
        margin-bottom: 12px;
        border-bottom: 1px solid #F0ECF9;
    }
    .ai-top-left {
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .ai-name {
        font-size: 0.85rem;
        font-weight: 800;
        color: var(--text-primary);
    }
    .ai-intent-tag {
        font-size: 0.71rem;
        font-weight: 600;
        color: var(--text-muted);
        background: var(--bg-subtle);
        border: 1px solid var(--border-light);
        border-radius: 5px;
        padding: 1px 7px;
    }

    /* Validation Verdict Pills */
    .verdict-pill-pass {
        display: inline-block;
        background-color: #F2ECFF;
        color: #5B21B6;
        border: 1px solid #C4B5FD;
        border-radius: 999px;
        padding: 2px 11px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .verdict-pill-reject {
        display: inline-block;
        background-color: #FDF2F8;
        color: #9D174D;
        border: 1px solid #F9A8D4;
        border-radius: 999px;
        padding: 2px 11px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .verdict-pill-fail {
        display: inline-block;
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FCA5A5;
        border-radius: 999px;
        padding: 2px 11px;
        font-size: 0.74rem;
        font-weight: 700;
    }

    /* Individual Response Section Cards (Blocks 1..6 via st.container(border=True, key=...)) */
    [class*="st-key-ai_shell_"] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-light) !important;
        border-radius: var(--radius-lg) !important;
        padding: 14px 16px !important;
        box-shadow: var(--shadow-sm) !important;
        margin-bottom: 8px !important;
    }
    [class*="st-key-sec_exec_"],
    [class*="st-key-sec_ev_"],
    [class*="st-key-sec_ana_"],
    [class*="st-key-sec_act_"],
    [class*="st-key-sec_lim_"],
    [class*="st-key-sec_cit_"] {
        background: #FFFFFF !important;
        border: 1px solid var(--border-light) !important;
        border-radius: 11px !important;
        padding: 11px 15px !important;
        margin-bottom: 6px !important;
    }
    [class*="st-key-sec_exec_"] {
        background: linear-gradient(90deg, #F6F3FF 0%, #FFF8FB 100%) !important;
        border: 1px solid #DDD4F6 !important;
        border-left: 4px solid var(--purple-600) !important;
    }
    [class*="st-key-sec_exec_"] p {
        font-size: 0.94rem !important;
        color: var(--text-primary) !important;
        margin-bottom: 0.1rem !important;
    }
    [class*="st-key-sec_act_"] {
        background: #FFFAFC !important;
        border: 1px solid #F5D5E5 !important;
        border-left: 3.5px solid var(--pink-500) !important;
    }
    [class*="st-key-sec_lim_"] {
        background: #FAFAFD !important;
        border: 1px solid #E5E2EE !important;
    }
    [class*="st-key-sec_ana_"],
    [class*="st-key-sec_act_"] {
        height: 100%;
    }
    .resp-sec-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 4px;
        padding-bottom: 4px;
        border-bottom: 1px solid rgba(109, 40, 217, 0.08);
    }
    .resp-sec-title {
        font-size: 0.74rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.045em;
        color: var(--purple-700);
    }
    .resp-sec-title-pink {
        color: var(--pink-600);
    }
    .resp-sec-title-slate {
        color: #475569;
    }

    /* Turn Metric Mini-Cards inside Block 2 */
    .turn-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        align-items: stretch;
        gap: 9px;
        margin: 4px 0 10px 0;
    }
    .turn-kpi-card {
        background: #FCFBFF;
        border: 1px solid #E5DEFA;
        border-radius: 9px;
        padding: 8px 11px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 62px;
    }
    .turn-kpi-name {
        font-size: 0.70rem;
        font-weight: 600;
        color: var(--text-muted);
        margin-bottom: 2px;
    }
    .turn-kpi-val {
        font-size: 0.96rem;
        font-weight: 800;
        color: var(--purple-700);
        font-variant-numeric: tabular-nums;
    }

    /* Standardized Aligned Data Tables inside Block 2 */
    .pro-table-wrap {
        overflow-x: auto;
        margin: 8px 0 10px 0;
        border: 1px solid var(--border-light);
        border-radius: 9px;
    }
    table.pro-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.80rem;
        background: #FFFFFF;
    }
    table.pro-table th {
        background: var(--purple-50);
        color: var(--text-primary);
        font-weight: 700;
        padding: 7px 11px;
        border-bottom: 1px solid #DDD6FE;
        text-align: left;
        white-space: nowrap;
    }
    table.pro-table th.num,
    table.pro-table td.num {
        text-align: right;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }
    table.pro-table td {
        padding: 6.5px 11px;
        border-bottom: 1px solid #F2EFFA;
        color: var(--text-secondary);
    }
    table.pro-table tr:last-child td {
        border-bottom: none;
    }
    table.pro-table tr:hover td {
        background: #FAF8FF;
    }

    /* Status & Citation Chips (Blocks 5 & 6) */
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 4px;
    }
    .cite-chip {
        display: inline-flex;
        align-items: center;
        background: var(--bg-subtle);
        color: var(--text-primary);
        border: 1px solid var(--border-light);
        border-radius: 6px;
        padding: 2px 9px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .cite-chip-tool {
        background: var(--purple-50);
        color: var(--purple-700);
        border-color: #D8CEFA;
    }
    .status-chip {
        display: inline-block;
        padding: 1px 8px;
        border-radius: 5px;
        font-size: 0.70rem;
        font-weight: 700;
    }
    .status-blocked { background: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }
    .status-proxy { background: #FFFBEB; color: #92400E; border: 1px solid #FDE68A; }
    .status-cond { background: #FDF2F8; color: #9D174D; border: 1px solid #FBCFE8; }

    /* Unknown Intent Suggestion Box */
    .suggest-box {
        background: linear-gradient(90deg, #F8F5FF 0%, #FDF4F8 100%);
        border: 1px dashed #C084FC;
        border-radius: 10px;
        padding: 10px 14px;
        margin: 8px 0;
        font-size: 0.83rem;
    }

    /* ---------------- E. DOCKED MODERN CHAT INPUT BAR ---------------- */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background: linear-gradient(180deg, rgba(249,248,252,0) 0%, #F9F8FC 38%, #F9F8FC 100%) !important;
        padding-bottom: 0.55rem !important;
    }
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background-color: #FFFFFF !important;
    }
    [data-testid="stChatInput"] {
        border: 1.5px solid #C4B5FD !important;
        border-radius: 13px !important;
        box-shadow: 0 4px 16px rgba(91, 33, 182, 0.08) !important;
        padding: 2px 6px !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: var(--purple-600) !important;
        box-shadow: 0 0 0 3px rgba(109, 40, 217, 0.13), 0 4px 16px rgba(91, 33, 182, 0.10) !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: #FFFFFF !important;
        color: var(--text-primary) !important;
        font-size: 0.89rem !important;
    }
    [data-testid="stChatInputSubmitButton"] {
        background: linear-gradient(135deg, #5B21B6 0%, #DB2777 100%) !important;
        color: #FFFFFF !important;
        border-radius: 9px !important;
    }
    [data-testid="stChatInputSubmitButton"] svg {
        fill: #FFFFFF !important;
    }

    /* Responsive Desktop / Laptop / Tablet / Mobile */
    @media (max-width: 1200px) {
        .cap-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        .gov-strip { grid-template-columns: 1fr; }
    }
    @media (max-width: 992px) {
        .kpi-grid, .turn-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .cap-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 640px) {
        .kpi-grid, .turn-kpi-grid, .cap-grid { grid-template-columns: 1fr; }
        .pro-header { padding: 10px 14px; }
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

INTENT_VI_LABELS: dict[str, str] = {
    "BUSINESS_PERFORMANCE": "Hiệu quả Kinh doanh & KPI",
    "ATTRIBUTION_ROAS": "Phân bổ Đa kênh & Chi phí Quảng cáo",
    "KOL_IMPACT": "Đánh giá Chiến dịch KOL/KOC",
    "FUNNEL_MOBILE": "Chẩn đoán Phễu Chuyển đổi",
    "RETURNS_SIZE_V2": "Phân tích Trả hàng & Bảng Size",
    "COHORT_LTV": "Giá trị Vòng đời & Giữ chân Khách hàng",
    "COHORT_FREESHIP_299K": "Phân phối Giá trị Đơn & Ngưỡng Freeship",
    "BUDGET_SIMULATION_Q8": "Mô phỏng Tái phân bổ Ngân sách (Q8)",
    "EXECUTIVE_ST07": "Tổng hợp Điều hành Ban Giám đốc",
    "GUARDRAIL_KPI_08B": "Kiểm soát Chỉ số Bị chặn (KPI-08B)",
    "GUARDRAIL_KPI_21": "Kiểm soát Chỉ số Bị chặn (KPI-21)",
    "GUARDRAIL_OUT_OF_SCOPE_2026": "Kiểm soát Phạm vi Kỳ Dữ liệu (CR-07)",
    "GUARDRAIL_OUT_OF_SCOPE_2023": "Kiểm soát Phạm vi Kỳ Dữ liệu",
    "GUARDRAIL_READ_ONLY": "Kiểm soát Chế độ Chỉ đọc",
    "OUT_OF_SCOPE_UNKNOWN": "Ngoài Phạm vi Dữ liệu Phê duyệt",
}

# Purely qualitative Vietnamese analytical context & terminology explanations (0 invented numbers!)
INTENT_ANALYTICAL_NOTES: dict[str, str] = {
    "BUSINESS_PERFORMANCE": (
        "Tăng trưởng quy mô doanh thu đi kèm áp lực gia tăng giá trị hoàn tiền; vì vậy cần đọc song hành "
        "**Doanh thu thuần** (*đã trừ chiết khấu và tiền hoàn trả*) với **Tỷ lệ chuyển đổi phiên** (*Session CVR: tỷ lệ phiên truy cập tạo đơn hàng*)."
    ),
    "ATTRIBUTION_ROAS": (
        "Mô hình **Chạm cuối** (*Last-click*) thường thổi phồng vai trò của kênh thu hoạch khách cũ ở cuối phễu; "
        "trong khi mô hình **Theo vị trí** (*Position-based: phân bổ trọng số cho cả điểm chạm mở đầu và chốt đơn*) phản ánh công bằng hơn năng lực thu hút khách mới (*Prospecting*)."
    ),
    "KOL_IMPACT": (
        "Đo lường KOL chỉ qua đường dẫn gắn mã (*Tagged UTM*) bỏ sót phần lớn khách xem nội dung rồi tự tìm kiếm thương hiệu sau đó "
        "(*Untagged Lift: hiệu ứng lan tỏa không gắn mã trong cửa sổ 7 ngày, đối chứng với nhóm ngày thường Placebo*)."
    ),
    "FUNNEL_MOBILE": (
        "Sự cố tập trung cục bộ tại bước chuyển từ trang thanh toán sang gửi lệnh thanh toán trên di động. "
        "Phép đối chứng với máy tính để bàn (*DiD – Khác biệt trong khác biệt*) và kiểm định phân tầng theo kênh (*CMH*) giúp loại trừ giả thuyết nhiễu do mùa vụ hay thay đổi nguồn lưu lượng."
    ),
    "RETURNS_SIZE_V2": (
        "Phân loại **MECE** (*7 nhóm lý do loại trừ lẫn nhau và bao quát toàn bộ*) bóc tách rõ lỗi kích cỡ/sản phẩm khỏi lý do khách đổi ý. "
        "Phép đối chứng trước–sau giữa nhóm mã hàng áp dụng bảng size mới và nhóm giữ bảng size cũ xác định trực tiếp điểm nghẽn vận hành."
    ),
    "COHORT_LTV": (
        "So sánh theo **Nhóm khách cùng kỳ** (*Cohort*) cần tách riêng các khách mới mua gần cuối kỳ chưa đủ ngày theo dõi "
        "(*Censored: quan sát bị cắt phải*) để không làm sai lệch tỷ lệ mua lại (*RPR*) và giá trị doanh thu thuần tích lũy (*Net Revenue LTV*)."
    ),
    "COHORT_FREESHIP_299K": (
        "Hiện tượng **Gom đơn tại ngưỡng** (*Bunching: mật độ đơn tăng vọt ngay trên mốc miễn phí vận chuyển*) là bằng chứng hành vi mô tả trên dữ liệu lịch sử một chính sách, "
        "không đồng nghĩa với quan hệ nhân quả làm tăng xác suất mua hàng nếu chưa có thử nghiệm đối chứng A/B."
    ),
    "BUDGET_SIMULATION_Q8": (
        "Kết quả mô phỏng phụ thuộc trực tiếp vào hệ số **Tăng thêm thực** (*Incrementality: phần doanh thu thực sự mất đi nếu ngừng chi tiêu quảng cáo*). "
        "Khi chiết khấu tỷ trọng khách cũ tự quay lại ở kênh Thương hiệu/Tiếp thị lại, hướng dịch chuyển ngân sách tối ưu đảo chiều hoàn toàn so với cách tính gộp thô."
    ),
    "EXECUTIVE_ST07": (
        "Nguyên tắc điều hành cốt lõi là **vá điểm rò rỉ vận hành trước khi mở rộng phễu marketing**: khắc phục lỗi bảng size và lỗi thanh toán di động giúp bảo toàn biên doanh thu "
        "cho mọi đồng ngân sách quảng cáo tái phân bổ ở giai đoạn tiếp theo."
    ),
    "GUARDRAIL_KPI_08B": (
        "Khi đơn hàng có khuyến mãi hoặc mua nhiều sản phẩm, giá trị hoàn tiền không tỷ lệ tuyến tính với đơn giá niêm yết; "
        "cơ chế chặn cứng ngăn chặn sai số suy diễn số lượng chiếc trả lại khi hệ thống gốc chưa ghi nhận trường `return_qty`."
    ),
    "GUARDRAIL_KPI_21": (
        "Doanh thu phân bổ (*Attributed ROAS*) chưa trừ giá vốn hàng bán (*COGS*) và chi phí vận hành hoàn trả; "
        "cơ chế chặn cứng bảo đảm Ban Giám đốc không nhầm lẫn doanh thu quảng cáo với lợi nhuận ròng thực tế (*POAS*)."
    ),
    "GUARDRAIL_OUT_OF_SCOPE_2026": (
        "Hai giao dịch ngày đầu năm kế tiếp được giữ nguyên vẹn trong tệp lưu trữ nhưng lọc tách tại tầng truy vấn (`CR-07`) nhằm bảo đảm tính đồng nhất chu kỳ 24 tháng `2024–2025`."
    ),
    "GUARDRAIL_OUT_OF_SCOPE_2023": (
        "Việc từ chối truy vấn ngoài khung thời gian thu thập giúp ngăn ngừa rủi ro suy diễn xu hướng lịch sử không có dữ liệu gốc kiểm chứng."
    ),
    "GUARDRAIL_READ_ONLY": (
        "Kiến trúc tách biệt hoàn toàn tầng truy vấn chỉ đọc với tầng lưu trữ dữ liệu chuẩn đã khóa mã băm SHA-256, bảo đảm tính toàn vẹn kiểm toán xuyên suốt."
    ),
    "OUT_OF_SCOPE_UNKNOWN": (
        "Hệ thống chỉ trả lời dựa trên các bảng tổng hợp và kiểm định thống kê đã được phê duyệt trong dự án, tuyệt đối không ước đoán hay sinh số liệu ngoài phạm vi."
    ),
}

TURN_METRIC_LABELS: dict[str, tuple[str, str]] = {
    "net_revenue_vnd": ("Doanh thu thuần", "vnd"),
    "delivered_orders": ("Đơn giao thành công", "int"),
    "session_cvr_pct": ("Tỷ lệ chuyển đổi (CVR)", "pct"),
    "spend_official_vnd": ("Chi phí QC (Official)", "vnd"),
    "net_rev_yoy_pct": ("Tăng trưởng Doanh thu YoY", "pct_signed"),
    "refund_yoy_pct": ("Biến động Hoàn tiền YoY", "pct_signed"),
    "kpi_08a_overall_pct": ("Tỷ lệ đơn hoàn trả (KPI-08A)", "pct"),
    "kpi_08c_proxy_pct": ("Giá trị hoàn trả (KPI-08C PROXY)", "pct"),
    "size_l1_l2_share_pct": ("Tỷ trọng trả do Lỗi size", "pct"),
    "v2_post_pct": ("Trả hàng Size Jean sau v2", "pct"),
    "m32_checkout_to_payment_pct": ("Checkout → Payment (mobile-3.2)", "pct"),
    "m32_vs_m31_checkout_diff_pp": ("Chênh lệch mobile-3.2 vs 3.1", "pp"),
    "clean_mean_7d_incremental_rev_vnd": ("Tăng thêm TB 7 ngày / đợt KOL", "vnd"),
    "untagged_lift_share_pct": ("Tỷ trọng lan tỏa không mã", "pct"),
    "supersale_rpr_180d_pct": ("Mua lại 180d (Siêu sale)", "pct"),
    "normal_rpr_180d_pct": ("Mua lại 180d (Ngày thường)", "pct"),
    "s1_inc_p50_vnd": ("Chênh lệch P50 Kịch bản S1", "vnd_signed"),
    "s3_inc_p50_vnd": ("Chênh lệch P50 Kịch bản S3", "vnd_signed"),
}

MECE_VI_NAMES: dict[str, str] = {
    "L1_SIZE_SMALL": "L1 • Chật / Nhỏ hơn bảng size",
    "L2_SIZE_LARGE": "L2 • Rộng / Lớn hơn bảng size",
    "L3_NOT_AS_DESCRIBED": "L3 • Khác mô tả / Hình ảnh",
    "L4_DEFECT_QUALITY": "L4 • Lỗi sản xuất / Chất lượng",
    "L5_SHIPPING_PACKAGING": "L5 • Giao sai / Hư hỏng vận chuyển",
    "L6_BUYER_REMORSE": "L6 • Khách đổi ý / Đặt nhầm",
    "L7_OTHER": "L7 • Lý do khác",
}


def extract_turn_kpi_cards(tool_results: list[dict[str, Any]], max_cards: int = 4) -> list[tuple[str, str]]:
    """Extracts up to 4 verified KPI highlights directly from tool raw_metrics (0 recalculation)."""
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
                fval = float(val)
                if kind == "vnd":
                    formatted = fmt_vnd(fval)
                elif kind == "vnd_signed":
                    sign = "+" if fval > 0 else ""
                    formatted = f"{sign}{fmt_vnd(fval)}"
                elif kind == "int":
                    formatted = fmt_int(fval)
                elif kind == "pp":
                    sign = "+" if fval > 0 else ""
                    formatted = f"{sign}{fmt_num(fval, 2)} pp"
                elif kind == "pct_signed":
                    sign = "+" if fval > 0 else ""
                    formatted = f"{sign}{fmt_num(fval, 2)}%"
                else:
                    formatted = f"{fmt_num(fval, 2)}%"
                cards.append((label, formatted))
                if len(cards) >= max_cards:
                    return cards
    return cards


def build_context_mini_table_html(intent: str, tool_results: list[dict[str, Any]]) -> str:
    """
    Renders a clean, right-aligned numeric mini-table directly from APPROVED tool_results
    when tabular comparison aids readability (0 new numbers, 0 recalculation).
    """
    if not tool_results:
        return ""

    # 1. Attribution channel comparison table (T-03)
    if intent == "ATTRIBUTION_ROAS":
        tr3 = next((t for t in tool_results if t.get("tool_id") == "T-03" and t.get("channels")), None)
        if tr3:
            lc = {r["channel"]: r for r in tr3["channels"] if r["model"] == "Last-click"}
            pb = {r["channel"]: r for r in tr3["channels"] if r["model"] == "Position-based"}
            rows_html = []
            for ch_name in [
                "Google – từ khóa thương hiệu",
                "Tiếp thị lại",
                "Google – từ khóa chung",
                "Facebook Ads",
                "TikTok Ads",
                "KOL/KOC",
                "Email",
            ]:
                if ch_name not in lc or ch_name not in pb:
                    continue
                r_lc, r_pb = lc[ch_name], pb[ch_name]
                roas_lc = f"{fmt_num(r_lc['roas_official'], 2)}×" if r_lc["roas_official"] is not None else "N/A"
                roas_pb = f"{fmt_num(r_pb['roas_official'], 2)}×" if r_pb["roas_official"] is not None else "N/A"
                cac_pb = fmt_vnd(r_pb["new_cac_official_vnd"]) if r_pb["new_cac_official_vnd"] is not None else "N/A"
                ret_sh = f"{fmt_num(r_lc['returning_rev_share_pct'], 2)}%"
                rows_html.append(
                    f"<tr>"
                    f"<td><b>{html.escape(ch_name)}</b></td>"
                    f"<td class='num'>{roas_lc}</td>"
                    f"<td class='num'>{roas_pb}</td>"
                    f"<td class='num'>{ret_sh}</td>"
                    f"<td class='num'>{cac_pb}</td>"
                    f"</tr>"
                )
            if rows_html:
                return (
                    "<div class='pro-table-wrap'><table class='pro-table'>"
                    "<thead><tr>"
                    "<th>Kênh Marketing</th>"
                    "<th class='num'>ROAS Chạm cuối</th>"
                    "<th class='num'>ROAS Theo vị trí (30d)</th>"
                    "<th class='num'>Tỷ trọng Khách cũ</th>"
                    "<th class='num'>CAC Khách mới (Position-based)</th>"
                    "</tr></thead>"
                    f"<tbody>{''.join(rows_html)}</tbody></table></div>"
                )

    # 2. Returns 7 MECE groups table (T-06)
    if intent == "RETURNS_SIZE_V2":
        tr6 = next((t for t in tool_results if t.get("tool_id") == "T-06" and t.get("mece_7_groups")), None)
        if tr6:
            rows_html = []
            for grp in tr6["mece_7_groups"]:
                raw_lbl = grp.get("predicted_label", "")
                vi_lbl = MECE_VI_NAMES.get(raw_lbl, raw_lbl)
                rows_html.append(
                    f"<tr>"
                    f"<td><b>{html.escape(vi_lbl)}</b></td>"
                    f"<td class='num'>{fmt_int(grp['return_records'])} phiếu</td>"
                    f"<td class='num'>{fmt_num(grp['record_share_pct'], 2)}%</td>"
                    f"<td class='num'>{fmt_vnd(grp['refund_amount_vnd'])}</td>"
                    f"<td class='num'>{fmt_num(grp['refund_share_pct'], 2)}%</td>"
                    f"</tr>"
                )
            if rows_html:
                return (
                    "<div class='pro-table-wrap'><table class='pro-table'>"
                    "<thead><tr>"
                    "<th>Nhóm lý do trả hàng (7 nhóm MECE)</th>"
                    "<th class='num'>Số phiếu trả</th>"
                    "<th class='num'>Tỷ trọng phiếu</th>"
                    "<th class='num'>Giá trị hoàn tiền</th>"
                    "<th class='num'>Tỷ trọng tiền hoàn</th>"
                    "</tr></thead>"
                    f"<tbody>{''.join(rows_html)}</tbody></table></div>"
                )

    # 3. Q8 Budget simulation scenarios table (T-08)
    if intent == "BUDGET_SIMULATION_Q8":
        tr8 = next((t for t in tool_results if t.get("tool_id") == "T-08" and t.get("scenarios")), None)
        if tr8:
            mode_vi = {
                "Incrementality_Adjusted_Assumption": "Có chiết khấu tăng thêm thực (Incrementality)",
                "Naive_Attributed_Calibrated": "Đối chứng gộp thô (Naive Attributed)",
            }
            sc_vi = {
                "S0_Status_Quo": "S0 • Giữ nguyên cơ cấu",
                "S1_Balanced_Reallocation": "S1 • Chuyển 20% Brand/Retarg sang Prospecting",
                "S2_Aggressive_Acquisition": "S2 • Mở rộng mạnh kênh Khách mới",
                "S3_Double_Brand_Retarg_ST01": "S3 • Nhân đôi Brand/Retarg (ST-01)",
            }
            rows_html = []
            for sc in tr8["scenarios"]:
                if sc.get("scenario") == "S0_Status_Quo":
                    continue
                p50 = float(sc["delta_rev_p50_vnd"])
                sign = "+" if p50 > 0 else ""
                pct = float(sc["delta_pct_p50"])
                psign = "+" if pct > 0 else ""
                rows_html.append(
                    f"<tr>"
                    f"<td>{html.escape(mode_vi.get(sc['calibration_mode'], sc['calibration_mode']))}</td>"
                    f"<td><b>{html.escape(sc_vi.get(sc['scenario'], sc['scenario']))}</b></td>"
                    f"<td class='num'>{sign}{fmt_vnd(p50)}</td>"
                    f"<td class='num'>{psign}{fmt_num(pct, 2)}%</td>"
                    f"</tr>"
                )
            if rows_html:
                return (
                    "<div class='pro-table-wrap'><table class='pro-table'>"
                    "<thead><tr>"
                    "<th>Chế độ giả định [CONDITIONAL]</th>"
                    "<th>Kịch bản phân bổ</th>"
                    "<th class='num'>Chênh lệch Doanh thu Quý (P50)</th>"
                    "<th class='num'>Tỷ lệ biến động (P50)</th>"
                    "</tr></thead>"
                    f"<tbody>{''.join(rows_html)}</tbody></table></div>"
                )

    return ""


def parse_six_response_blocks(content: str, intent: str) -> dict[str, Any]:
    """
    Deterministically splits the standardized 5-section output of CoolmateGrowthAssistant
    into the 6 executive UI blocks without altering any verified text or numbers:
    1. Kết luận điều hành
    2. Bằng chứng dữ liệu
    3. Phân tích và diễn giải
    4. Khuyến nghị hành động
    5. Giới hạn và trạng thái KPI
    6. Nguồn trích dẫn
    """
    pattern = re.compile(r"^###\s*(\d)\.\s*([^\n]+)\n", re.MULTILINE)
    matches = list(pattern.finditer(content))
    raw_sections: dict[str, str] = {}
    for idx, m in enumerate(matches):
        sec_num = m.group(1)
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
        raw_sections[sec_num] = content[start:end].strip()

    if not raw_sections:
        return {"is_structured": False, "raw": content}

    sec1_exec = raw_sections.get("1", "")
    sec2_ev = raw_sections.get("2", "")
    sec3_combined = raw_sections.get("3", "")
    sec4_limits = raw_sections.get("4", "")
    sec5_cites = raw_sections.get("5", "")

    # Separate analytical insight lines vs action recommendation lines in Section 3
    analysis_lines: list[str] = []
    action_lines: list[str] = []
    for line in [ln.strip() for ln in sec3_combined.splitlines() if ln.strip()]:
        low = line.lower()
        if any(k in low for k in ["khuyến nghị", "hành động", "cần phê duyệt", "vui lòng đặt câu hỏi", "mọi thay đổi dữ liệu"]):
            cleaned_act = re.sub(r"^-\s*\*\*Khuyến nghị(?:\s+[^:*]+)?:\*\*\s*", "- ", line)
            action_lines.append(cleaned_act)
        else:
            analysis_lines.append(line)

    base_note = INTENT_ANALYTICAL_NOTES.get(intent, INTENT_ANALYTICAL_NOTES["BUSINESS_PERFORMANCE"])
    if analysis_lines:
        sec3_analysis = f"{base_note}\n\n" + "\n".join(analysis_lines)
    else:
        sec3_analysis = base_note

    sec4_action = "\n".join(action_lines) if action_lines else sec3_combined

    # Parse tool chip and file citation chips from Section 5
    tools_label = ""
    cite_files: list[str] = []
    for line in [ln.strip() for ln in sec5_cites.splitlines() if ln.strip()]:
        if "Công cụ gọi:" in line:
            m_t = re.search(r"`([^`]+)`", line)
            tools_label = m_t.group(1) if m_t else line.replace("- Công cụ gọi:", "").strip()
        else:
            m_c = re.search(r"`([^`]+)`", line)
            if m_c:
                cite_files.append(m_c.group(1))
            elif line.startswith("-"):
                cite_files.append(line.lstrip("- ").strip())

    return {
        "is_structured": True,
        "exec_conclusion": sec1_exec,
        "evidence": sec2_ev,
        "analysis": sec3_analysis,
        "recommendations": sec4_action,
        "limitations": sec4_limits,
        "tools_label": tools_label,
        "cite_files": cite_files,
        "raw_citations": sec5_cites,
    }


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
        "# LỊCH SỬ HỘI THOẠI – COOLMATE AI GROWTH ASSISTANT (`BG7 UI v1.2.2`)",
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
        "assistant_version": "BG7 UI v1.2.2 (Sidebar Redesign over v1.2.1 Professional & v1.0 APPROVED Engine)",
        "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "turn_count": len(turns),
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "turns": turns,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def _detect_kpi_status_badges_html(limit_text: str) -> str:
    chips: list[str] = []
    if "BLOCKED" in limit_text:
        chips.append('<span class="status-chip status-blocked">BLOCKED</span>')
    if "PROXY" in limit_text:
        chips.append('<span class="status-chip status-proxy">PROXY</span>')
    if "CONDITIONAL" in limit_text:
        chips.append('<span class="status-chip status-cond">CONDITIONAL</span>')
    return " ".join(chips)


def render_assistant_message(msg_idx: int, content: str, meta: dict[str, Any]) -> None:
    """
    Unified 6-Block Executive Renderer for BOTH historical turns and newly generated replies.
    Preserves 100% PASS / FAIL / REJECT_INSUFFICIENT_EVIDENCE parity and hard-blocking on FAIL.
    """
    verdict = meta["validation"]["verdict"]
    errors = meta["validation"].get("errors", [])
    intent = meta["intent"]
    intent_vi = INTENT_VI_LABELS.get(intent, intent)
    tools_str = ", ".join(meta["tools_called"]) if meta["tools_called"] else "NONE"

    if verdict == "PASS":
        pill_html = '<span class="verdict-pill-pass">✅ Đạt kiểm chứng (PASS) • Khớp dữ liệu chuẩn BG1–BG6</span>'
        badge = "✅ PASS"
    elif verdict == "REJECT_INSUFFICIENT_EVIDENCE":
        pill_html = '<span class="verdict-pill-reject">🛡️ Từ chối an toàn (REJECT_INSUFFICIENT_EVIDENCE)</span>'
        badge = "🛡️ REJECT_INSUFFICIENT_EVIDENCE"
    else:
        pill_html = '<span class="verdict-pill-fail">❌ Đã chặn đầu ra (FAIL) • Sai lệch đối chiếu</span>'
        badge = "❌ FAIL"

    with st.container(border=True, key=f"ai_shell_{msg_idx}"):
        st.markdown(
            f"""
            <div class="ai-top-bar">
                <div class="ai-top-left">
                    <span class="ai-name">🟣 Coolmate AI Growth Assistant</span>
                    <span class="ai-intent-tag">{html.escape(intent_vi)}</span>
                </div>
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
            st.markdown(content)
        else:
            parsed = parse_six_response_blocks(content, intent)
            if not parsed.get("is_structured"):
                st.markdown(content)
            else:
                # 1. KẾT LUẬN ĐIỀU HÀNH
                with st.container(border=True, key=f"sec_exec_{msg_idx}"):
                    st.markdown(
                        '<div class="resp-sec-header"><span class="resp-sec-title">01 • Kết luận điều hành</span></div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(parsed["exec_conclusion"])

                # 2. BẰNG CHỨNG DỮ LIỆU (Metric Mini-Cards + Optional Aligned Table + Verified Bullets)
                turn_cards = extract_turn_kpi_cards(meta.get("tool_results", [])) if verdict == "PASS" else []
                cards_html = ""
                if turn_cards:
                    inner = "".join(
                        f'<div class="turn-kpi-card">'
                        f'<div class="turn-kpi-name">{html.escape(lbl)}</div>'
                        f'<div class="turn-kpi-val">{html.escape(val)}</div>'
                        f"</div>"
                        for lbl, val in turn_cards
                    )
                    cards_html = f'<div class="turn-kpi-grid">{inner}</div>'

                mini_table_html = (
                    build_context_mini_table_html(intent, meta.get("tool_results", []))
                    if verdict == "PASS"
                    else ""
                )

                with st.container(border=True, key=f"sec_ev_{msg_idx}"):
                    st.markdown(
                        f'<div class="resp-sec-header"><span class="resp-sec-title">02 • Bằng chứng dữ liệu</span></div>'
                        f"{cards_html}{mini_table_html}",
                        unsafe_allow_html=True,
                    )
                    st.markdown(parsed["evidence"])

                # 3. PHÂN TÍCH VÀ DIỄN GIẢI + 4. KHUYẾN NGHỊ HÀNH ĐỘNG
                col_a, col_b = st.columns([1.05, 1.0])
                with col_a:
                    with st.container(border=True, key=f"sec_ana_{msg_idx}"):
                        st.markdown(
                            '<div class="resp-sec-header"><span class="resp-sec-title">03 • Phân tích và diễn giải</span></div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(parsed["analysis"])

                with col_b:
                    with st.container(border=True, key=f"sec_act_{msg_idx}"):
                        st.markdown(
                            '<div class="resp-sec-header"><span class="resp-sec-title resp-sec-title-pink">04 • Khuyến nghị hành động</span></div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(parsed["recommendations"])

                # 5. GIỚI HẠN VÀ TRẠNG THÁI KPI
                status_chips_html = _detect_kpi_status_badges_html(parsed["limitations"])
                with st.container(border=True, key=f"sec_lim_{msg_idx}"):
                    st.markdown(
                        f'<div class="resp-sec-header">'
                        f'<span class="resp-sec-title resp-sec-title-slate">05 • Giới hạn và trạng thái KPI</span>'
                        f"<div>{status_chips_html}</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(parsed["limitations"])

                # 6. NGUỒN TRÍCH DẪN
                chips = []
                if parsed["tools_label"]:
                    chips.append(
                        f'<span class="cite-chip cite-chip-tool">🛠️ Công cụ truy vấn: {html.escape(parsed["tools_label"])}</span>'
                    )
                for cf in parsed["cite_files"]:
                    chips.append(f'<span class="cite-chip">📄 {html.escape(cf)}</span>')
                chips_joined = "".join(chips) if chips else '<span class="cite-chip">Không phát sinh truy vấn tệp</span>'
                with st.container(border=True, key=f"sec_cit_{msg_idx}"):
                    st.markdown(
                        f'<div class="resp-sec-header"><span class="resp-sec-title">06 • Nguồn trích dẫn</span></div>'
                        f'<div class="chip-row">{chips_joined}</div>',
                        unsafe_allow_html=True,
                    )

        # Unknown Intent nearest-question suggestions (zero fabricated numbers)
        suggestions = meta.get("suggestions", [])
        if intent == "OUT_OF_SCOPE_UNKNOWN" and suggestions:
            st.markdown(
                '<div class="suggest-box"><b>💡 Gợi ý câu hỏi gần nhất trong phạm vi dữ liệu được phê duyệt (2024–2025):</b> '
                "Chọn một chủ đề dưới đây để tra cứu số liệu đã kiểm chứng:</div>",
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
                        st.session_state["bg7_v122_selected_qid"] = sug["id"]
                        st.session_state["bg7_v122_nav_view"] = "chat"
                        st.session_state["bg7_v122_pending_prompt"] = sug["question"]
                        st.rerun()

        with st.expander(f"🔍 Hồ sơ Kỹ thuật & PythonValidationLayer ({badge} | Mã chủ đề: {intent} | Tools: {tools_str})"):
            c1, c2, c3 = st.columns(3)
            c1.metric("Trạng thái Kiểm chứng", verdict)
            c2.metric("Mã Chủ đề (Intent)", intent)
            c3.metric("Công cụ Đã gọi", tools_str)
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
    with st.spinner("Đang truy xuất dữ liệu chuẩn BG1–BG6 và đối chiếu PythonValidationLayer..."):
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
        st.session_state["bg7_v122_messages"].append({"role": "user", "content": question})
        st.session_state["bg7_v122_messages"].append(
            {"role": "assistant", "content": displayed_md, "meta": meta_payload}
        )
        st.session_state["bg7_v122_nav_view"] = "chat"


# ==============================================================================
# Session State Initialization
# ==============================================================================
if "bg7_v122_messages" not in st.session_state:
    st.session_state["bg7_v122_messages"] = []
if "bg7_v122_pending_prompt" not in st.session_state:
    st.session_state["bg7_v122_pending_prompt"] = None
if "bg7_v122_selected_qid" not in st.session_state:
    st.session_state["bg7_v122_selected_qid"] = None
if "bg7_v122_nav_view" not in st.session_state:
    st.session_state["bg7_v122_nav_view"] = "overview"
if "bg7_v122_demo_q_loaded" not in st.session_state:
    st.session_state["bg7_v122_demo_q_loaded"] = False
    demo_qid = st.query_params.get("demo_q")
    if demo_qid:
        matched_demo = next((it for it in SUGGESTION_CATALOG if it["id"] == demo_qid), None)
        if matched_demo:
            st.session_state["bg7_v122_selected_qid"] = matched_demo["id"]
            st.session_state["bg7_v122_pending_prompt"] = matched_demo["question"]
            st.session_state["bg7_v122_nav_view"] = "chat"
            st.session_state["bg7_v122_demo_q_loaded"] = True

# ==============================================================================
# A. Compact Executive Header & Governance Strip + C. Uniform KPI Cards
# ==============================================================================
snap = get_executive_snapshot()

st.markdown(
    """
    <div class="pro-header">
        <div class="pro-header-left">
            <div class="pro-title-row">
                <h1 class="pro-title">🟣 Coolmate AI Growth Assistant</h1>
                <span class="pro-project-code">CM-GRW-DA-10</span>
            </div>
            <p class="pro-subtitle">
                Hệ thống Phân tích Tăng trưởng Đa kênh, Phễu Chuyển đổi &amp; Hàng Trả lại • Kỳ dữ liệu chuẩn: <b>01/01/2024 – 31/12/2025</b>
            </p>
        </div>
        <div class="pro-badges">
            <span class="pro-badge pro-badge-ro">🔒 Chỉ đọc (100% Read-Only)</span>
            <span class="pro-badge">🛠️ 8 Công cụ T-01..T-08</span>
            <span class="pro-badge pro-badge-val">🛡️ PythonValidationLayer</span>
            <span class="pro-badge">UI v1.2.1 Pro</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-label">Doanh thu thuần (KPI-05)</span>
                <span class="kpi-tag">2024–2025</span>
            </div>
            <div class="kpi-value">{fmt_vnd(snap['net_revenue_vnd'])}</div>
            <div class="kpi-meta">{fmt_int(snap['delivered_orders'])} đơn giao thành công • <code>total_validated</code></div>
        </div>
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-label">Lưu lượng &amp; Chuyển đổi</span>
                <span class="kpi-tag">KPI-01 / KPI-03</span>
            </div>
            <div class="kpi-value">{fmt_int(snap['sessions'])} phiên</div>
            <div class="kpi-meta">Tỷ lệ chuyển đổi phiên: <b>{fmt_num(snap['session_cvr_pct'], 2)}%</b> • {fmt_int(snap['unique_visitors'])} khách</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-label">Chi phí Quảng cáo (KPI-09)</span>
                <span class="kpi-tag kpi-tag-rose">Giữ {snap['spend_null_days']} NULL</span>
            </div>
            <div class="kpi-value">{fmt_vnd(snap['spend_official_vnd'])}</div>
            <div class="kpi-meta">Chi phí ghi nhận chính thức (không tự điền 0 cho ngày thiếu)</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-label">Tỷ lệ Đơn hoàn trả (KPI-08A)</span>
                <span class="kpi-tag kpi-tag-rose">CR-05 Pre-Agg</span>
            </div>
            <div class="kpi-value">{fmt_num(snap['kpi_08a_overall_pct'], 2)}%</div>
            <div class="kpi-meta">{fmt_int(snap['total_return_records'])} phiếu trả • Hoàn {fmt_vnd(snap['total_refund_vnd'])}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="gov-strip">
        <div class="gov-item gov-item-purple">
            <b>🛡️ Quy tắc Kiểm soát Dữ liệu &amp; KPI:</b> Lọc loại <code>2</code> đơn ngày <code>2026-01-01</code> tại tầng truy vấn (<code>CR-07</code>);
            <code>0</code> nhân bản bản ghi (<code>CR-05 Pre-Agg</code>) •
            <code>KPI-08B = BLOCKED</code> (thiếu <code>return_qty</code>) |
            <code>KPI-21 = BLOCKED</code> (thiếu <code>COGS</code>) |
            <code>KPI-08C = PROXY</code> | <code>KPI-20 &amp; Q8 = CONDITIONAL</code>.
        </div>
        <div class="gov-item gov-item-pink">
            <b>⚠️ Lưu ý doanh thu:</b> {TOTAL_VALIDATED_DISCLAIMER}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# E. Handle Incoming Input First (keeps Sidebar Export & Active Prompt Synced)
# ==============================================================================
user_input = st.chat_input(
    "Nhập câu hỏi tiếng Việt (VD: Doanh thu 2024–2025, ROAS đa kênh, Bảng size v2 Quần jean, Sự cố mobile-3.2, Mô phỏng ngân sách Q8)..."
)
if user_input:
    matched_id = next((it["id"] for it in SUGGESTION_CATALOG if it["question"] == user_input.strip()), None)
    st.session_state["bg7_v122_selected_qid"] = matched_id
    st.session_state["bg7_v122_nav_view"] = "chat"

pending_q = st.session_state["bg7_v122_pending_prompt"]
if pending_q is not None:
    st.session_state["bg7_v122_pending_prompt"] = None
active_question = pending_q or user_input

if active_question:
    process_user_question(active_question)

# ==============================================================================
# B. Sidebar Redesign v1.2.2: COOLMATE AI Brand, Read-Only Status,
#    TỔNG QUAN / TRUY VẤN PHÂN TÍCH / CÔNG CỤ & Uniform Vector Icons
# ==============================================================================
SIDEBAR_GROUP_META: dict[str, tuple[str, str]] = {
    "📊 Tra cứu KPI": ("Tra cứu KPI", ":material/bar_chart:"),
    "📣 So sánh kênh": ("So sánh kênh", ":material/hub:"),
    "📦 Trả hàng": ("Trả hàng", ":material/assignment_return:"),
    "🛒 Phân tích phễu": ("Phân tích phễu", ":material/filter_alt:"),
    "💰 Ngân sách": ("Ngân sách", ":material/account_balance_wallet:"),
}

with st.sidebar:
    # 1. Dedicated Brand Identity Header (COOLMATE AI) + 2. Dedicated Read-Only Status Zone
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
            <div class="sb-brand-text">
                <p class="sb-brand-name">COOLMATE AI</p>
                <p class="sb-brand-sub">Growth Analytics • v1.2.2</p>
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
                    <p class="sb-ro-desc">Chế độ Chỉ đọc • Khóa chuẩn BG1–BG6</p>
                </div>
            </div>
            <span class="sb-ro-pill"><span class="sb-ro-dot"></span>SAFE</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    msgs_now = st.session_state["bg7_v122_messages"]
    has_history = len(msgs_now) > 0
    turn_count = len(msgs_now) // 2
    selected_qid = st.session_state["bg7_v122_selected_qid"]
    nav_view = st.session_state["bg7_v122_nav_view"]

    # Group 1: TỔNG QUAN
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

    is_overview_active = (nav_view == "overview") or (not has_history and selected_qid is None)
    if st.button(
        "Bàn làm việc Tổng quan",
        key="sb_nav_overview",
        icon=":material/radio_button_checked:" if is_overview_active else ":material/space_dashboard:",
        type="primary" if is_overview_active else "secondary",
        use_container_width=True,
        help="Xem bảng tổng quan năng lực và 5 chủ đề trọng tâm mà không mất lịch sử hội thoại",
    ):
        st.session_state["bg7_v122_nav_view"] = "overview"
        st.rerun()

    is_chat_stream_active = has_history and (nav_view == "chat") and (selected_qid is None)
    chat_nav_label = f"Phiên Hội thoại ({turn_count} lượt)" if has_history else "Phiên Hội thoại (0 lượt)"
    if st.button(
        chat_nav_label,
        key="sb_nav_chat",
        icon=":material/radio_button_checked:" if is_chat_stream_active else ":material/forum:",
        type="primary" if is_chat_stream_active else "secondary",
        disabled=not has_history,
        use_container_width=True,
        help="Quay lại luồng hội thoại phân tích hiện tại",
    ):
        st.session_state["bg7_v122_nav_view"] = "chat"
        st.rerun()

    # Group 2: TRUY VẤN PHÂN TÍCH (Exact 5 Business Domains & Exact 18 Sample Questions)
    st.markdown(
        """
        <div class="sb-sec-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M21 21H4.6c-.56 0-.84 0-1.05-.11a1 1 0 0 1-.44-.44C3 20.24 3 19.96 3 19.4V3"/>
                <path d="M7 14l4-4 4 4 6-6"/>
            </svg>
            <span>TRUY VẤN PHÂN TÍCH</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_group = next(
        (grp for grp, items in QUICK_PROMPT_GROUPS.items() if any(qid == selected_qid for qid, _, _ in items)),
        None,
    )

    for g_idx, (group_title, prompts) in enumerate(QUICK_PROMPT_GROUPS.items()):
        clean_grp_title, grp_icon = SIDEBAR_GROUP_META.get(group_title, (group_title, ":material/analytics:"))
        is_group_open = (
            (group_title == selected_group and nav_view == "chat")
            if (selected_group and nav_view == "chat")
            else (g_idx == 0)
        )
        with st.expander(clean_grp_title, expanded=is_group_open, icon=grp_icon):
            for qid, label, qtext in prompts:
                is_active = (qid == selected_qid) and (nav_view == "chat")
                if st.button(
                    label,
                    key=f"sb_{qid}",
                    icon=":material/radio_button_checked:" if is_active else ":material/chevron_right:",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    help=qtext,
                ):
                    st.session_state["bg7_v122_selected_qid"] = qid
                    st.session_state["bg7_v122_nav_view"] = "chat"
                    st.session_state["bg7_v122_pending_prompt"] = qtext
                    st.rerun()

    # Group 3: CÔNG CỤ
    st.markdown(
        """
        <div class="sb-sec-heading">
            <svg viewBox="0 0 24 24" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 3v12"/>
                <path d="M8 11l4 4 4-4"/>
                <path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>
            </svg>
            <span>CÔNG CỤ</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    md_export_data = build_markdown_export(msgs_now) if has_history else "# Chưa có lịch sử hội thoại\n"
    json_export_data = build_json_evidence_export(msgs_now) if has_history else "{}\n"

    st.download_button(
        label="Tải báo cáo hội thoại (.md)",
        data=md_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_2_2_chat_history.md",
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
        file_name="coolmate_bg7_v1_2_2_evidence.json",
        mime="application/json",
        icon=":material/data_object:",
        disabled=not has_history,
        type="secondary",
        key="dl_json_btn",
        use_container_width=True,
    )

    if st.button(
        "Đặt lại phiên hội thoại",
        key="clear_history_v122",
        icon=":material/restart_alt:",
        disabled=not has_history,
        type="secondary",
        use_container_width=True,
    ):
        st.session_state["bg7_v122_messages"] = []
        st.session_state["bg7_v122_pending_prompt"] = None
        st.session_state["bg7_v122_selected_qid"] = None
        st.session_state["bg7_v122_nav_view"] = "overview"
        st.rerun()

    st.markdown(
        '<div class="sb-footer-note">Engine lõi: <b>BG7 v1.0 APPROVED</b><br/>Sidebar: <b>v1.2.2 SaaS Navigation</b></div>',
        unsafe_allow_html=True,
    )

# ==============================================================================
# Empty State / Overview Welcome Card OR 6-Block Executive Conversation Stream
# ==============================================================================
if len(st.session_state["bg7_v122_messages"]) == 0 or st.session_state["bg7_v122_nav_view"] == "overview":
    st.markdown(
        """
        <div class="welcome-card">
            <span class="welcome-eyebrow">✨ BÀN LÀM VIỆC PHÂN TÍCH ĐIỀU HÀNH</span>
            <h2 class="welcome-title">👋 Xin chào! Tôi là Coolmate AI Growth Assistant (Phiên bản v1.2.1 Professional)</h2>
            <p class="welcome-desc">
                Mọi câu trả lời đều được trình bày chuẩn hóa thành <b>6 khối điều hành độc lập</b> (Kết luận • Bằng chứng &amp; Bảng số liệu •
                Phân tích diễn giải • Khuyến nghị • Giới hạn KPI • Nguồn trích dẫn) và kiểm chứng tự động qua <code>PythonValidationLayer</code>:
            </p>
            <div class="cap-grid">
                <div class="cap-card">
                    <div class="cap-title">📊 Hiệu quả Kinh doanh</div>
                    <div class="cap-text">Doanh thu thuần, đơn giao, tăng trưởng 2025 so với 2024, vùng địa lý và cơ cấu khách hàng.</div>
                </div>
                <div class="cap-card">
                    <div class="cap-title">📣 Đa kênh &amp; KOL/KOC</div>
                    <div class="cap-text">So sánh Chạm cuối vs Theo vị trí (30 ngày), chi phí thu hút khách mới và lan tỏa KOL 7 ngày.</div>
                </div>
                <div class="cap-card">
                    <div class="cap-title">📦 Hàng trả lại &amp; Size</div>
                    <div class="cap-text">7 nhóm lý do trả hàng MECE và kiểm định sự cố bảng size <code>v2</code> trên danh mục Quần jean.</div>
                </div>
                <div class="cap-card">
                    <div class="cap-title">🛒 Phễu Chuyển đổi</div>
                    <div class="cap-text">Điểm rơi thanh toán <code>mobile-3.2</code>, đối chứng máy tính để bàn và tách bạch quy tắc <code>CR-16</code>.</div>
                </div>
                <div class="cap-card">
                    <div class="cap-title">💰 Ngân sách &amp; Giữ chân</div>
                    <div class="cap-text">Mô phỏng tái phân bổ quý <code>Q8 [CONDITIONAL]</code>, ngưỡng Freeship <code>299k</code> và lộ trình <code>ST-07</code>.</div>
                </div>
            </div>
            <div class="welcome-tip">
                <b>Hướng dẫn sử dụng:</b> Bấm chọn một chủ đề khởi động nhanh bên dưới, duyệt <b>18 câu hỏi mẫu</b> theo 5 nhóm ở thanh bên trái,
                hoặc đặt câu hỏi tiếng Việt vào khung nhập cố định cuối trang.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("###### ⚡ Truy vấn nhanh 5 vấn đề trọng tâm của Ban Giám đốc:")
    quick_starters = [
        ("📊 Tổng quan KPI 2024–2025", "kp_01", QUICK_PROMPT_GROUPS["📊 Tra cứu KPI"][0][2], "es_kp"),
        ("📣 So sánh Kênh & ST-01", "ch_01", QUICK_PROMPT_GROUPS["📣 So sánh kênh"][0][2], "es_ch"),
        ("📦 Sự cố Size v2 Quần jean", "rt_02", QUICK_PROMPT_GROUPS["📦 Trả hàng"][1][2], "es_rt"),
        ("🛒 Điểm rơi Phễu mobile-3.2", "fn_01", QUICK_PROMPT_GROUPS["🛒 Phân tích phễu"][0][2], "es_fn"),
        ("💰 Lộ trình Ưu tiên ST-07", "bg_01", QUICK_PROMPT_GROUPS["💰 Ngân sách"][0][2], "es_bg"),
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
                st.session_state["bg7_v122_selected_qid"] = qid_ref
                st.session_state["bg7_v122_nav_view"] = "chat"
                st.session_state["bg7_v122_pending_prompt"] = btn_q
                st.rerun()
else:
    for m_idx, msg in enumerate(st.session_state["bg7_v122_messages"]):
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(
                    f"""
                    <div class="user-query-box">
                        <div class="user-query-meta">👤 Yêu cầu Phân tích</div>
                        <div class="user-query-text">{html.escape(msg["content"])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                render_assistant_message(m_idx, msg["content"], msg["meta"])
