"""
BG7 UI v1.2.1 — COOLMATE AI GROWTH ASSISTANT (Professional SaaS Analytics Edition).
Stored in isolated version directory G_AI_Agent/demo_v1_2_1/chat_app_v1_2_1.py.

Governance & Immutability Guarantees:
- 0 modifications to BG7 v1.0 APPROVED (demo/chat_app.py, growth_assistant.py, data_query_tools.py).
- 0 modifications to BG7 UI v1.1 (demo_v1_1/*).
- 0 modifications to BG7 UI v1.2 (demo_v1_2/*).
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
    page_title="Coolmate AI Growth Assistant • Professional Edition (BG7 UI v1.2.1)",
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

    /* ---------------- B. REFINED SIDEBAR ---------------- */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F7F4FE 0%, #FDF6FA 55%, #F8F7FC 100%) !important;
        border-right: 1px solid var(--border-light) !important;
        min-width: 290px !important;
        max-width: 330px !important;
    }
    [data-testid="stSidebar"] .block-container {
        padding-top: 0.85rem !important;
        padding-bottom: 1.4rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
    }
    .sb-head {
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 10px 12px;
        margin-bottom: 10px;
        box-shadow: var(--shadow-xs);
    }
    .sb-edition-tag {
        display: inline-block;
        background: var(--purple-50);
        color: var(--purple-700);
        border: 1px solid #DDD6FE;
        border-radius: 5px;
        padding: 1px 7px;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        margin-bottom: 3px;
    }
    .sb-head-title {
        font-size: 0.92rem;
        font-weight: 800;
        color: var(--text-primary);
        margin: 0;
    }
    .sb-head-meta {
        font-size: 0.74rem;
        color: var(--text-muted);
        margin: 1px 0 0 0;
    }
    .sb-group-label {
        font-size: 0.71rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.055em;
        color: var(--purple-700);
        margin: 8px 0 5px 2px;
    }

    [data-testid="stExpander"] {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-light) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        margin-bottom: 6px !important;
    }
    [data-testid="stExpander"] summary {
        font-size: 0.83rem !important;
        font-weight: 700 !important;
        color: var(--text-primary) !important;
        padding: 0.45rem 0.7rem !important;
    }
    [data-testid="stExpander"] summary:hover {
        background-color: var(--purple-50) !important;
        color: var(--purple-700) !important;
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
        transition: background-color 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease, color 0.14s ease !important;
        text-align: left !important;
        justify-content: flex-start !important;
        line-height: 1.32 !important;
        min-height: 2.25rem !important;
    }

    /* Default Secondary Button */
    button[data-testid="stBaseButton-secondary"],
    button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: var(--text-secondary) !important;
        border: 1px solid var(--border-light) !important;
        box-shadow: none !important;
    }
    button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
    button[kind="secondary"]:hover:not(:disabled) {
        background-color: var(--purple-50) !important;
        border-color: #B794F4 !important;
        color: var(--purple-700) !important;
        box-shadow: 0 2px 6px rgba(109, 40, 217, 0.08) !important;
    }

    /* Refined Active / Primary Button (Tasteful SaaS Accent — Not Loud/Neon) */
    button[data-testid="stBaseButton-primary"],
    button[kind="primary"] {
        background: linear-gradient(135deg, #5B21B6 0%, #6D28D9 72%, #9D174D 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #5B21B6 !important;
        box-shadow: 0 2px 8px rgba(91, 33, 182, 0.18) !important;
    }
    button[data-testid="stBaseButton-primary"] *,
    button[kind="primary"] * {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
    button[kind="primary"]:hover:not(:disabled) {
        background: linear-gradient(135deg, #4C1D95 0%, #5B21B6 72%, #831843 100%) !important;
        box-shadow: 0 3px 10px rgba(91, 33, 182, 0.24) !important;
    }

    /* Sidebar Selected Prompt: Soft Tinted Pill (Refined, Not Overly Saturated) */
    [data-testid="stSidebar"] [data-testid="stExpander"] button[data-testid="stBaseButton-primary"],
    [data-testid="stSidebar"] [data-testid="stExpander"] button[kind="primary"] {
        background: linear-gradient(90deg, #F2ECFF 0%, #FCEBF3 100%) !important;
        color: #4C1D95 !important;
        border: 1.5px solid #7C3AED !important;
        border-left: 4px solid #6D28D9 !important;
        box-shadow: 0 1px 4px rgba(109, 40, 217, 0.08) !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] button[data-testid="stBaseButton-primary"] *,
    [data-testid="stSidebar"] [data-testid="stExpander"] button[kind="primary"] * {
        color: #4C1D95 !important;
        font-weight: 700 !important;
    }

    /* Disabled Button */
    button[data-testid="stBaseButton-secondary"]:disabled,
    button[data-testid="stBaseButton-primary"]:disabled,
    .stButton > button:disabled,
    .stDownloadButton > button:disabled {
        background: #F4F4F7 !important;
        color: #94A3B8 !important;
        border: 1px dashed #CBD5E1 !important;
        box-shadow: none !important;
        opacity: 0.78 !important;
        cursor: not-allowed !important;
    }
    button[data-testid="stBaseButton-secondary"]:disabled *,
    button[data-testid="stBaseButton-primary"]:disabled * {
        color: #94A3B8 !important;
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
        "# LỊCH SỬ HỘI THOẠI – COOLMATE AI GROWTH ASSISTANT (`BG7 UI v1.2.1 Professional Edition`)",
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
        "assistant_version": "BG7 UI v1.2.1 (Professional Edition over v1.0 APPROVED Engine)",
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
                        st.session_state["bg7_v121_selected_qid"] = sug["id"]
                        st.session_state["bg7_v121_pending_prompt"] = sug["question"]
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
        st.session_state["bg7_v121_messages"].append({"role": "user", "content": question})
        st.session_state["bg7_v121_messages"].append(
            {"role": "assistant", "content": displayed_md, "meta": meta_payload}
        )


# ==============================================================================
# Session State Initialization
# ==============================================================================
if "bg7_v121_messages" not in st.session_state:
    st.session_state["bg7_v121_messages"] = []
if "bg7_v121_pending_prompt" not in st.session_state:
    st.session_state["bg7_v121_pending_prompt"] = None
if "bg7_v121_selected_qid" not in st.session_state:
    st.session_state["bg7_v121_selected_qid"] = None
if "bg7_v121_demo_q_loaded" not in st.session_state:
    st.session_state["bg7_v121_demo_q_loaded"] = False
    demo_qid = st.query_params.get("demo_q")
    if demo_qid:
        matched_demo = next((it for it in SUGGESTION_CATALOG if it["id"] == demo_qid), None)
        if matched_demo:
            st.session_state["bg7_v121_selected_qid"] = matched_demo["id"]
            st.session_state["bg7_v121_pending_prompt"] = matched_demo["question"]
            st.session_state["bg7_v121_demo_q_loaded"] = True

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
    st.session_state["bg7_v121_selected_qid"] = matched_id

pending_q = st.session_state["bg7_v121_pending_prompt"]
if pending_q is not None:
    st.session_state["bg7_v121_pending_prompt"] = None
active_question = pending_q or user_input

if active_question:
    process_user_question(active_question)

# ==============================================================================
# B. Sidebar: Refined Proportions, 5 Business Domains (18 Prompts) & Export
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div class="sb-head">
            <span class="sb-edition-tag">PROFESSIONAL EDITION • v1.2.1</span>
            <p class="sb-head-title">Danh mục Truy vấn Chuẩn</p>
            <p class="sb-head-meta">18 câu hỏi kiểm chứng • 5 mảng nghiệp vụ</p>
        </div>
        <div class="sb-group-label">🧭 Nhóm Nghiệp vụ Phân tích</div>
        """,
        unsafe_allow_html=True,
    )

    selected_qid = st.session_state["bg7_v121_selected_qid"]
    selected_group = next(
        (grp for grp, items in QUICK_PROMPT_GROUPS.items() if any(qid == selected_qid for qid, _, _ in items)),
        None,
    )

    for g_idx, (group_title, prompts) in enumerate(QUICK_PROMPT_GROUPS.items()):
        is_group_open = (group_title == selected_group) if selected_group else (g_idx == 0)
        with st.expander(group_title, expanded=is_group_open):
            for qid, label, qtext in prompts:
                is_active = qid == selected_qid
                display_lbl = f"● {label}" if is_active else label
                if st.button(
                    display_lbl,
                    key=f"sb_{qid}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    help=qtext,
                ):
                    st.session_state["bg7_v121_selected_qid"] = qid
                    st.session_state["bg7_v121_pending_prompt"] = qtext
                    st.rerun()

    st.markdown('<div class="sb-group-label">📥 Xuất Hồ sơ &amp; Quản lý Phiên</div>', unsafe_allow_html=True)
    msgs_now = st.session_state["bg7_v121_messages"]
    has_history = len(msgs_now) > 0
    md_export_data = build_markdown_export(msgs_now) if has_history else "# Chưa có lịch sử hội thoại\n"
    json_export_data = build_json_evidence_export(msgs_now) if has_history else "{}\n"

    st.download_button(
        label="📄 Tải báo cáo hội thoại (.md)",
        data=md_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_2_1_chat_history.md",
        mime="text/markdown",
        disabled=not has_history,
        type="primary" if has_history else "secondary",
        key="dl_markdown_btn",
        use_container_width=True,
    )
    st.download_button(
        label="🧾 Tải bằng chứng kiểm chứng (.json)",
        data=json_export_data.encode("utf-8"),
        file_name="coolmate_bg7_v1_2_1_evidence.json",
        mime="application/json",
        disabled=not has_history,
        key="dl_json_btn",
        use_container_width=True,
    )

    if st.button(
        "🗑️ Đặt lại phiên hội thoại",
        key="clear_history_v121",
        disabled=not has_history,
        use_container_width=True,
    ):
        st.session_state["bg7_v121_messages"] = []
        st.session_state["bg7_v121_pending_prompt"] = None
        st.session_state["bg7_v121_selected_qid"] = None
        st.rerun()

    st.caption("Engine lõi: `BG7 v1.0 APPROVED` • Giao diện: `v1.2.1 Pro` *(Isolated)*")

# ==============================================================================
# Empty State Welcome Card OR 6-Block Executive Conversation Stream
# ==============================================================================
if len(st.session_state["bg7_v121_messages"]) == 0:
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
                st.session_state["bg7_v121_selected_qid"] = qid_ref
                st.session_state["bg7_v121_pending_prompt"] = btn_q
                st.rerun()
else:
    for m_idx, msg in enumerate(st.session_state["bg7_v121_messages"]):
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
