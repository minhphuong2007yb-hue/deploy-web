import json
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
BG4_DIR = BASE_DIR / "D_Advanced_Analytics"
BG5_DIR = BASE_DIR / "E_Business_Diagnostics"
DASH_DIR = BASE_DIR / "F_Dashboard"


@st.cache_data(show_spinner=False)
def load_all_dashboard_data() -> dict:
    """
    Chỉ đọc dữ liệu đã được phê duyệt từ BG4 v1.0 APPROVED, BG5 v1.0 APPROVED
    và bảng tổng hợp freeship kỳ 2024–2025 (đã lọc 2 đơn 2026-01-01 ở tầng truy vấn).
    Tuyệt đối không sửa nguồn, không tạo số liệu giả và không JOIN gây fan-out.
    """
    data = {
        # BG4 JSON summaries
        "bg4_01": json.loads((BG4_DIR / "attribution" / "bg4_01_summary.json").read_text(encoding="utf-8")),
        "bg4_02": json.loads((BG4_DIR / "kol_koc" / "bg4_02_summary.json").read_text(encoding="utf-8")),
        "bg4_03": json.loads((BG4_DIR / "funnel" / "bg4_03_summary.json").read_text(encoding="utf-8")),
        "bg4_04": json.loads((BG4_DIR / "return_classification" / "bg4_04_summary.json").read_text(encoding="utf-8")),
        # BG4 CSV tables
        "attr_results": pd.read_csv(BG4_DIR / "attribution" / "BG4_attribution_results.csv"),
        "roas_30d": pd.read_csv(BG4_DIR / "attribution" / "BG4_channel_roas_cpa_30d.csv"),
        "kol_campaigns": pd.read_csv(BG4_DIR / "kol_koc" / "BG4_kol_koc_campaign_summary.csv"),
        "kol_lag": pd.read_csv(BG4_DIR / "kol_koc" / "BG4_kol_koc_lag_profile.csv"),
        "funnel_sv": pd.read_csv(BG4_DIR / "funnel" / "BG4_funnel_by_device_site_version.csv"),
        "returns_7grp": pd.read_csv(BG4_DIR / "return_classification" / "BG4_returns_7_group_summary.csv"),
        "ai_metrics": pd.read_csv(BG4_DIR / "return_classification" / "BG4_ai_classification_metrics.csv"),
        "size_did": pd.read_csv(BG4_DIR / "return_classification" / "BG4_size_chart_did.csv"),
        # BG5 CSV/JSON tables
        "bg5_diag": json.loads((BG5_DIR / "statistical_tests" / "bg5_diagnostics_summary.json").read_text(encoding="utf-8")),
        "q1_monthly": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q1_monthly_trend.csv"),
        "q1_yearly": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q1_yearly_summary.csv"),
        "q6_category": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q6_category_returns_proxy.csv"),
        "q8_scenarios": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q8_simulation_scenarios.csv"),
        "stat_tests": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_statistical_tests_summary.csv"),
        # Pre-aggregated 2024-2025 freeship histogram
        "freeship_bins": pd.read_csv(DASH_DIR / "returns_dashboard" / "freeship_bins_2024_2025.csv"),
    }
    return data


def fmt_vnd_billion(val: float) -> str:
    return f"{val / 1e9:,.2f} tỷ VNĐ"


def fmt_vnd_million(val: float) -> str:
    return f"{val / 1e6:,.2f} triệu VNĐ"


def fmt_vnd(val: float) -> str:
    return f"{val:,.0f} VNĐ"
