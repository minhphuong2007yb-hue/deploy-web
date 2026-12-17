"""
Unified CSS Design System (Purple / Pastel Pink SaaS Dashboard) for COOLMATE ANALYTICS AGENT.
Covers Overview (A), 3 Marketing Dashboards (F), AI Growth Assistant 6-Block UI (G), and Unified Sidebar.
Zero dark mode, zero neon, zero horizontal overflow.
"""

from __future__ import annotations

import streamlit as st


def inject_unified_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

        :root {
            --bg-app: #F9F8FC;
            --bg-card: #FFFFFF;
            --bg-subtle: #F5F3FA;
            --bg-rose-soft: #FDF4F8;
            --purple-800: #4C1D95;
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
            --shadow-sm: 0 2px 10px rgba(91, 33, 182, 0.05);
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
            padding-top: 1.85rem !important;
            padding-bottom: 5.5rem !important;
            max-width: 1260px !important;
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

        /* ---------------- UNIFIED PURPLE / PASTEL-PINK SIDEBAR ---------------- */
        [data-testid="stSidebar"] {
            background:
                radial-gradient(120% 45% at 100% 0%, rgba(251, 207, 232, 0.28) 0%, rgba(251, 207, 232, 0) 60%),
                radial-gradient(95% 42% at 0% 100%, rgba(244, 114, 182, 0.18) 0%, rgba(244, 114, 182, 0) 56%),
                linear-gradient(174deg, #3B0764 0%, #4C1D95 45%, #5B21B6 78%, #6D28D9 100%) !important;
            border-right: 1px solid rgba(233, 213, 255, 0.30) !important;
            box-shadow: 4px 0 22px rgba(30, 27, 75, 0.10) !important;
        }
        [data-testid="stSidebar"][aria-expanded="true"] {
            min-width: 312px !important;
            max-width: 328px !important;
            width: 318px !important;
        }
        [data-testid="stSidebar"] .block-container,
        [data-testid="stSidebarUserContent"] {
            padding-top: 0.45rem !important;
            padding-bottom: 1.35rem !important;
            padding-left: 0.92rem !important;
            padding-right: 0.92rem !important;
        }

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

        .sb-brand-box {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px 11px;
            margin-bottom: 8px;
            background: rgba(255, 255, 255, 0.09);
            border: 1px solid rgba(255, 255, 255, 0.17);
            border-radius: 12px;
        }
        .sb-logo-mark {
            width: 38px;
            height: 38px;
            min-width: 38px;
            border-radius: 10px;
            background: linear-gradient(135deg, #FBCFE8 0%, #EDE9FE 100%);
            border: 1px solid rgba(255, 255, 255, 0.78);
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 3px 10px rgba(17, 6, 41, 0.22);
        }
        .sb-brand-name {
            font-size: 0.84rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.03em !important;
            color: #FFFFFF !important;
            margin: 0 !important;
            line-height: 1.2 !important;
        }
        .sb-brand-sub {
            font-size: 0.70rem !important;
            font-weight: 500 !important;
            color: #F5D0FE !important;
            margin: 2px 0 0 0 !important;
            line-height: 1.2 !important;
        }

        .sb-readonly-card {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            background: rgba(20, 7, 46, 0.34);
            border: 1px solid rgba(251, 207, 232, 0.32);
            border-radius: 10px;
            padding: 7px 10px;
            margin-bottom: 10px;
        }
        .sb-ro-left {
            display: flex;
            align-items: center;
            gap: 8px;
            min-width: 0;
        }
        .sb-ro-icon {
            width: 25px;
            height: 25px;
            min-width: 25px;
            border-radius: 7px;
            background: rgba(251, 207, 232, 0.16);
            border: 1px solid rgba(251, 207, 232, 0.32);
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .sb-ro-title {
            font-size: 0.70rem !important;
            font-weight: 700 !important;
            color: #FFFFFF !important;
            margin: 0 !important;
            line-height: 1.2 !important;
        }
        .sb-ro-desc {
            font-size: 0.65rem !important;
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
            font-size: 0.63rem !important;
            font-weight: 700 !important;
            white-space: nowrap;
        }
        .sb-ro-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #F9A8D4;
            display: inline-block;
        }

        .sb-sec-heading {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 0.68rem !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.07em !important;
            color: #FBCFE8 !important;
            margin: 11px 2px 5px 2px !important;
            padding-bottom: 4px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        }
        .sb-sec-heading svg {
            width: 13px;
            height: 13px;
            min-width: 13px;
            stroke: #FBCFE8;
        }

        /* Expanders (Main vs Sidebar) */
        [data-testid="stMain"] [data-testid="stExpander"] {
            background-color: var(--bg-card) !important;
            border: 1px solid var(--border-light) !important;
            border-radius: 10px !important;
            box-shadow: none !important;
            margin-bottom: 7px !important;
        }
        [data-testid="stMain"] [data-testid="stExpander"] summary {
            font-size: 0.84rem !important;
            font-weight: 700 !important;
            color: var(--text-primary) !important;
            padding: 0.48rem 0.75rem !important;
        }
        [data-testid="stMain"] [data-testid="stExpander"] summary:hover {
            background-color: var(--purple-50) !important;
            color: var(--purple-700) !important;
        }

        [data-testid="stSidebar"] [data-testid="stExpander"] {
            background: rgba(255, 255, 255, 0.07) !important;
            border: 1px solid rgba(233, 213, 255, 0.20) !important;
            border-radius: 10px !important;
            box-shadow: none !important;
            margin-bottom: 5px !important;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"] details,
        [data-testid="stSidebar"] [data-testid="stExpander"] details[open] {
            background: transparent !important;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"] summary,
        [data-testid="stSidebar"] [data-testid="stExpander"] details > summary,
        [data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
            background: rgba(255, 255, 255, 0.08) !important;
            font-size: 0.80rem !important;
            font-weight: 600 !important;
            color: #FFFFFF !important;
            padding: 0.44rem 0.70rem !important;
            border-radius: 9px !important;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
            background: rgba(255, 255, 255, 0.15) !important;
            border-bottom: 1px solid rgba(251, 207, 232, 0.22) !important;
            border-radius: 9px 9px 0 0 !important;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
        [data-testid="stSidebar"] [data-testid="stExpander"] summary span {
            color: #FFFFFF !important;
            font-size: 0.80rem !important;
            font-weight: 600 !important;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
            fill: #FBCFE8 !important;
            color: #FBCFE8 !important;
        }
        [data-testid="stSidebar"] [data-testid="stExpanderDetails"] {
            padding: 0.25rem 0.5rem 0.5rem 0.5rem !important;
        }

        /* ---------------- BUTTONS (MAIN & SIDEBAR) ---------------- */
        [data-testid="stButton"] button,
        [data-testid="stDownloadButton"] button,
        .stButton > button,
        .stDownloadButton > button {
            border-radius: 9px !important;
            font-weight: 600 !important;
            font-size: 0.80rem !important;
            padding: 0.40rem 0.72rem !important;
            transition: background-color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease, color 0.15s ease, padding-left 0.15s ease !important;
            text-align: left !important;
            justify-content: flex-start !important;
            line-height: 1.32 !important;
            min-height: 2.24rem !important;
            box-sizing: border-box !important;
        }

        [data-testid="stMain"] button[data-testid="stBaseButton-secondary"],
        [data-testid="stMain"] button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: var(--text-secondary) !important;
            border: 1px solid var(--border-light) !important;
        }
        [data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
        [data-testid="stMain"] button[kind="secondary"]:hover:not(:disabled) {
            background-color: var(--purple-50) !important;
            border-color: #B794F4 !important;
            color: var(--purple-700) !important;
            box-shadow: 0 2px 6px rgba(109, 40, 217, 0.08) !important;
        }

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

        /* Sidebar Unselected Items */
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
            font-size: 0.79rem !important;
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
            padding-left: 0.86rem !important;
        }

        /* Sidebar SELECTED Item: White-Pastel Pink Pill, Deep Purple Text, Left Indicator */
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
            font-size: 0.79rem !important;
            font-weight: 700 !important;
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] span,
        [data-testid="stSidebar"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] span {
            color: #DB2777 !important;
        }

        /* Disabled Buttons */
        [data-testid="stSidebar"] button:disabled {
            background: rgba(255, 255, 255, 0.04) !important;
            color: rgba(233, 213, 255, 0.42) !important;
            border: 1px dashed rgba(233, 213, 255, 0.18) !important;
            opacity: 0.80 !important;
        }
        [data-testid="stSidebar"] button:disabled * {
            color: rgba(233, 213, 255, 0.42) !important;
        }
        [data-testid="stMain"] button:disabled {
            background: #F4F4F7 !important;
            color: #94A3B8 !important;
            border: 1px dashed #CBD5E1 !important;
        }

        .sb-footer-note {
            margin-top: 9px;
            padding-top: 7px;
            border-top: 1px solid rgba(255, 255, 255, 0.12);
            font-size: 0.67rem !important;
            color: rgba(233, 213, 255, 0.78) !important;
            line-height: 1.38 !important;
        }

        /* ---------------- COMMON EXECUTIVE HEADER, KPI CARDS & TRUST FOOTER ---------------- */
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
        .pro-title-row {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 8px;
        }
        .pro-header .pro-title,
        h1.pro-title {
            font-size: 1.24rem !important;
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
        }
        .pro-subtitle {
            font-size: 0.81rem;
            color: var(--text-muted);
            margin: 2px 0 0 0;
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
        .gov-item-purple { border-left: 3px solid var(--purple-600); }
        .gov-item-pink { border-left: 3px solid var(--pink-500); background: #FFFAFC; }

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
            font-size: 1.20rem;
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

        /* Dashboard st.metric Purple/Pink Styling */
        [data-testid="stMetric"] {
            background-color: #FFFFFF !important;
            border: 1px solid var(--border-light) !important;
            border-left: 3.5px solid var(--purple-600) !important;
            border-radius: 10px !important;
            padding: 10px 13px !important;
            box-shadow: var(--shadow-xs) !important;
        }
        [data-testid="stMetricValue"] {
            color: var(--text-primary) !important;
            font-weight: 800 !important;
            font-size: 1.15rem !important;
            font-variant-numeric: tabular-nums !important;
        }
        [data-testid="stMetricDelta"],
        [data-testid="stMetricDelta"] * {
            color: var(--purple-700) !important;
            fill: var(--purple-700) !important;
        }

        /* Multiselect Pills & Slider Accents (Override locked config.toml green cleanly in CSS) */
        [data-baseweb="tag"] {
            background-color: var(--purple-100) !important;
            color: var(--purple-800) !important;
            border: 1px solid #C4B5FD !important;
            border-radius: 7px !important;
            font-weight: 600 !important;
        }
        [data-baseweb="tag"] span,
        [data-baseweb="tag"] svg {
            color: var(--purple-800) !important;
            fill: var(--purple-800) !important;
        }

        .filter-panel {
            background: #FFFFFF;
            border: 1px solid var(--border-light);
            border-radius: 12px;
            padding: 12px 16px 4px 16px;
            margin-bottom: 12px;
            box-shadow: var(--shadow-xs);
        }
        .trust-box {
            background: #FFFFFF;
            border: 1px solid var(--border-light);
            border-left: 4px solid var(--purple-600);
            border-radius: 12px;
            padding: 12px 16px;
            margin-top: 12px;
            margin-bottom: 8px;
            font-size: 0.81rem;
            box-shadow: var(--shadow-xs);
        }

        /* Overview Module Cards */
        .module-card {
            background: #FFFFFF;
            border: 1px solid var(--border-light);
            border-radius: 13px;
            padding: 15px 17px;
            box-shadow: var(--shadow-sm);
            height: 100%;
            margin-bottom: 8px;
        }
        .module-card-tag {
            display: inline-block;
            font-size: 0.69rem;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: 5px;
            background: var(--purple-50);
            color: var(--purple-700);
            border: 1px solid #DDD6FE;
            margin-bottom: 6px;
        }
        .module-card-tag-pink {
            background: var(--bg-rose-soft);
            color: var(--pink-600);
            border-color: #FBCFE8;
        }
        .module-card h4 {
            font-size: 0.98rem !important;
            font-weight: 800 !important;
            margin: 0 0 5px 0 !important;
        }
        .module-card p {
            font-size: 0.81rem !important;
            color: var(--text-muted) !important;
            margin: 0 !important;
        }

        /* ---------------- AI ASSISTANT 6-BLOCK CARDS & CHAT ---------------- */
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
            font-size: 1.12rem;
            font-weight: 800;
            color: var(--text-primary);
            margin: 0 0 6px 0;
        }
        .welcome-desc {
            font-size: 0.85rem;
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

        [data-testid="stChatMessage"] {
            background: transparent !important;
            border: none !important;
            padding: 0.25rem 0 !important;
            margin-bottom: 0.35rem !important;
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
        [class*="st-key-sec_act_"] {
            background: #FFFAFC !important;
            border: 1px solid #F5D5E5 !important;
            border-left: 3.5px solid var(--pink-500) !important;
        }
        [class*="st-key-sec_lim_"] {
            background: #FAFAFD !important;
            border: 1px solid #E5E2EE !important;
        }

        .ai-top-bar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            padding-bottom: 10px;
            margin-bottom: 10px;
            border-bottom: 1px solid #F0ECF9;
        }
        .ai-top-left { display: flex; align-items: center; gap: 8px; }
        .ai-name { font-size: 0.85rem; font-weight: 800; color: var(--text-primary); }
        .ai-intent-tag {
            font-size: 0.71rem; font-weight: 600; color: var(--text-muted);
            background: var(--bg-subtle); border: 1px solid var(--border-light);
            border-radius: 5px; padding: 1px 7px;
        }
        .verdict-pill-pass {
            display: inline-block; background-color: #F2ECFF; color: #5B21B6;
            border: 1px solid #C4B5FD; border-radius: 999px; padding: 2px 11px;
            font-size: 0.74rem; font-weight: 700;
        }
        .verdict-pill-reject {
            display: inline-block; background-color: #FDF2F8; color: #9D174D;
            border: 1px solid #F9A8D4; border-radius: 999px; padding: 2px 11px;
            font-size: 0.74rem; font-weight: 700;
        }
        .verdict-pill-fail {
            display: inline-block; background-color: #FEF2F2; color: #991B1B;
            border: 1px solid #FCA5A5; border-radius: 999px; padding: 2px 11px;
            font-size: 0.74rem; font-weight: 700;
        }
        .resp-sec-header {
            display: flex; align-items: center; justify-content: space-between;
            gap: 8px; margin-bottom: 4px; padding-bottom: 4px;
            border-bottom: 1px solid rgba(109, 40, 217, 0.08);
        }
        .resp-sec-title {
            font-size: 0.74rem; font-weight: 800; text-transform: uppercase;
            letter-spacing: 0.045em; color: var(--purple-700);
        }
        .resp-sec-title-pink { color: var(--pink-600); }
        .resp-sec-title-slate { color: #475569; }

        .turn-kpi-grid {
            display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
            align-items: stretch; gap: 9px; margin: 4px 0 10px 0;
        }
        .turn-kpi-card {
            background: #FCFBFF; border: 1px solid #E5DEFA; border-radius: 9px;
            padding: 8px 11px; display: flex; flex-direction: column;
            justify-content: space-between; min-height: 62px;
        }
        .turn-kpi-name { font-size: 0.70rem; font-weight: 600; color: var(--text-muted); }
        .turn-kpi-val { font-size: 0.96rem; font-weight: 800; color: var(--purple-700); font-variant-numeric: tabular-nums; }

        .pro-table-wrap {
            overflow-x: auto; margin: 8px 0 10px 0;
            border: 1px solid var(--border-light); border-radius: 9px;
        }
        table.pro-table { width: 100%; border-collapse: collapse; font-size: 0.80rem; background: #FFFFFF; }
        table.pro-table th {
            background: var(--purple-50); color: var(--text-primary); font-weight: 700;
            padding: 7px 11px; border-bottom: 1px solid #DDD6FE; text-align: left; white-space: nowrap;
        }
        table.pro-table th.num, table.pro-table td.num {
            text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap;
        }
        table.pro-table td { padding: 6.5px 11px; border-bottom: 1px solid #F2EFFA; color: var(--text-secondary); }
        table.pro-table tr:last-child td { border-bottom: none; }

        .chip-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
        .cite-chip {
            display: inline-flex; align-items: center; background: var(--bg-subtle);
            color: var(--text-primary); border: 1px solid var(--border-light);
            border-radius: 6px; padding: 2px 9px; font-size: 0.74rem; font-weight: 600;
        }
        .cite-chip-tool { background: var(--purple-50); color: var(--purple-700); border-color: #D8CEFA; }
        .status-chip { display: inline-block; padding: 1px 8px; border-radius: 5px; font-size: 0.70rem; font-weight: 700; }
        .status-blocked { background: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }
        .status-proxy { background: #FFFBEB; color: #92400E; border: 1px solid #FDE68A; }
        .status-cond { background: #FDF2F8; color: #9D174D; border: 1px solid #FBCFE8; }

        .suggest-box {
            background: linear-gradient(90deg, #F8F5FF 0%, #FDF4F8 100%);
            border: 1px dashed #C084FC; border-radius: 10px; padding: 10px 14px; margin: 8px 0; font-size: 0.83rem;
        }

        /* ---------------- CONTEXTUAL FORMULA EXPLANATION CHIPS & PANELS ---------------- */
        .formula-strip-box {
            background: linear-gradient(90deg, #FAF7FF 0%, #FFF7FB 100%);
            border: 1px solid #E2D6FA;
            border-radius: 11px;
            padding: 8px 12px 6px 12px;
            margin: 6px 0 8px 0;
        }
        .formula-strip-title {
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--purple-700);
            margin-bottom: 5px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 6px;
        }
        .formula-strip-hint {
            font-size: 0.70rem;
            font-weight: 500;
            text-transform: none;
            letter-spacing: 0;
            color: var(--text-muted);
        }
        [class*="st-key-fchip_"] button {
            border-radius: 999px !important;
            min-height: 1.86rem !important;
            padding: 0.22rem 0.68rem !important;
            font-size: 0.74rem !important;
            font-weight: 700 !important;
            justify-content: center !important;
            text-align: center !important;
        }
        [class*="st-key-fchip_"] button[data-testid="stBaseButton-primary"],
        [class*="st-key-fchip_"] button[kind="primary"] {
            background: linear-gradient(135deg, #5B21B6 0%, #7C3AED 58%, #DB2777 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid #5B21B6 !important;
            box-shadow: 0 2px 9px rgba(109, 40, 217, 0.24) !important;
        }
        [class*="st-key-fchip_"] button[data-testid="stBaseButton-primary"] *,
        [class*="st-key-fchip_"] button[kind="primary"] * {
            color: #FFFFFF !important;
        }
        [class*="st-key-fpanel_"] {
            background: #FFFFFF !important;
            border: 1.5px solid #D8B4FE !important;
            border-left: 4px solid #DB2777 !important;
            border-radius: 12px !important;
            padding: 11px 14px !important;
            margin: 6px 0 10px 0 !important;
            box-shadow: 0 4px 14px rgba(109, 40, 217, 0.08) !important;
        }
        .fpanel-head {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 6px;
            padding-bottom: 6px;
            margin-bottom: 6px;
            border-bottom: 1px solid #F3E8FF;
        }
        .fpanel-title {
            font-size: 0.88rem;
            font-weight: 800;
            color: var(--purple-800);
        }
        .fpanel-badges {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
        }
        .fpanel-badge {
            font-size: 0.67rem;
            font-weight: 700;
            padding: 1px 7px;
            border-radius: 999px;
            background: var(--purple-50);
            color: var(--purple-700);
            border: 1px solid #DDD6FE;
        }
        .fpanel-badge-pink {
            background: var(--bg-rose-soft);
            color: var(--pink-600);
            border-color: #FBCFE8;
        }
        [class*="st-key-fscroll_"] {
            max-height: 255px !important;
            overflow-y: auto !important;
            padding-right: 4px !important;
        }
        .fsec-label {
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            color: var(--purple-700);
            margin: 6px 0 2px 0;
        }
        .fsec-label-pink {
            color: var(--pink-600);
        }
        [class*="st-key-fclose_"] button {
            min-height: 1.78rem !important;
            padding: 0.18rem 0.62rem !important;
            font-size: 0.73rem !important;
            border-radius: 8px !important;
            justify-content: center !important;
            text-align: center !important;
        }

        /* Docked Chat Input */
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
        [data-testid="stChatInputSubmitButton"] svg { fill: #FFFFFF !important; }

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
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
