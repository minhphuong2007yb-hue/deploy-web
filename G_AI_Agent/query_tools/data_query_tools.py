"""
BG7 Phase 2 — 8 Read-Only Data Query Tools (T-01..T-08) & Standardized Python Validation Layer.
Strictly complies with BG7_agent_architecture.md v1.1 (APPROVED), BG1/BG4/BG5/BG6 APPROVED,
CR-05 Pre-Aggregation Contract, and CR-07 (2024-2025 query-layer filter).
"""

from __future__ import annotations

import csv
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, Optional
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
BG1_DIR = BASE_DIR / "A_Planning"
BG4_DIR = BASE_DIR / "D_Advanced_Analytics"
BG5_DIR = BASE_DIR / "E_Business_Diagnostics"
BG6_DIR = BASE_DIR / "F_Dashboard"

TOTAL_VALIDATED_DISCLAIMER = (
    "orders.total_validated là giá trị tính theo công thức subtotal - discount + shipping_fee "
    "(đã xử lý 145 đơn 10x theo CR-06), chưa phải số tiền thực thu đã xác minh từ cổng thanh toán/COD."
)

ALLOWED_YEARS = {2024, 2025}


def safe_div(numerator: float, denominator: float) -> Optional[float]:
    if denominator is None or denominator == 0:
        return None
    return float(numerator) / float(denominator)


@lru_cache(maxsize=1)
def _load_approved_store() -> dict[str, Any]:
    """Read-only loader from APPROVED BG1, BG4, BG5, BG6 artifacts (0 writes, 0 raw CSV reads)."""
    kpi_dict: dict[str, dict[str, str]] = {}
    with open(BG1_DIR / "v1.1" / "BG1_KPI_dictionary_v1.1.csv", "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            kpi_dict[row["kpi_id"].strip().upper()] = row

    return {
        "kpi_dict": kpi_dict,
        "bg4_01": json.loads((BG4_DIR / "attribution" / "bg4_01_summary.json").read_text(encoding="utf-8")),
        "bg4_02": json.loads((BG4_DIR / "kol_koc" / "bg4_02_summary.json").read_text(encoding="utf-8")),
        "bg4_03": json.loads((BG4_DIR / "funnel" / "bg4_03_summary.json").read_text(encoding="utf-8")),
        "bg4_04": json.loads((BG4_DIR / "return_classification" / "bg4_04_summary.json").read_text(encoding="utf-8")),
        "attr_results": pd.read_csv(BG4_DIR / "attribution" / "BG4_attribution_results.csv"),
        "roas_30d": pd.read_csv(BG4_DIR / "attribution" / "BG4_channel_roas_cpa_30d.csv"),
        "kol_campaigns": pd.read_csv(BG4_DIR / "kol_koc" / "BG4_kol_koc_campaign_summary.csv"),
        "kol_lag": pd.read_csv(BG4_DIR / "kol_koc" / "BG4_kol_koc_lag_profile.csv"),
        "funnel_sv": pd.read_csv(BG4_DIR / "funnel" / "BG4_funnel_by_device_site_version.csv"),
        "returns_7grp": pd.read_csv(BG4_DIR / "return_classification" / "BG4_returns_7_group_summary.csv"),
        "ai_metrics": pd.read_csv(BG4_DIR / "return_classification" / "BG4_ai_classification_metrics.csv"),
        "size_did": pd.read_csv(BG4_DIR / "return_classification" / "BG4_size_chart_did.csv"),
        "bg5_diag": json.loads((BG5_DIR / "statistical_tests" / "bg5_diagnostics_summary.json").read_text(encoding="utf-8")),
        "q1_yearly": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q1_yearly_summary.csv"),
        "q1_monthly": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q1_monthly_trend.csv"),
        "q1_city": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q1_city_summary.csv"),
        "q6_category": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q6_category_returns_proxy.csv"),
        "q8_scenarios": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_q8_simulation_scenarios.csv"),
        "stat_tests": pd.read_csv(BG5_DIR / "statistical_tests" / "bg5_statistical_tests_summary.csv"),
        "freeship_bins": pd.read_csv(BG6_DIR / "returns_dashboard" / "freeship_bins_2024_2025.csv"),
    }


# ==============================================================================
# T-01: get_kpi_definition_and_status
# ==============================================================================
def get_kpi_definition_and_status(
    kpi_id: Optional[str] = None,
    keyword: Optional[str] = None,
) -> dict[str, Any]:
    store = _load_approved_store()
    kdict = store["kpi_dict"]
    k4_1 = store["bg4_01"]["kpis"]
    k4_2 = store["bg4_02"]
    k4_4 = store["bg4_04"]

    target_id = kpi_id.strip().upper() if kpi_id else None
    if not target_id and keyword:
        kw = keyword.lower().strip()
        for kid, row in kdict.items():
            hay = f"{kid} {row['ten_tieng_viet']} {row['ten_tieng_anh']}".lower()
            if kw in hay:
                target_id = kid
                break

    if not target_id or target_id not in kdict:
        return {
            "tool_id": "T-01",
            "status": "REJECT_INSUFFICIENT_EVIDENCE",
            "reason": f"Không tìm thấy KPI hợp lệ trong 23 KPI chuẩn BG1 (input: kpi_id={kpi_id}, keyword={keyword}).",
            "citations": ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"],
        }

    row = kdict[target_id]
    raw_st = row["trang_thai_tinh_toan"].upper()
    if "BLOCKED" in raw_st:
        norm_st = "BLOCKED"
    elif "PROXY" in raw_st:
        norm_st = "PROXY"
    elif "CONDITIONAL" in raw_st:
        norm_st = "CONDITIONAL"
    else:
        norm_st = "READY"

    value_map: dict[str, Any] = {
        "KPI-01": int(k4_1["KPI-01_sessions"]),
        "KPI-02": int(k4_1["KPI-02_unique_visitors"]),
        "KPI-03": float(k4_1["KPI-03_session_cvr_pct"]),
        "KPI-04": int(k4_1["KPI-04_delivered_orders"]),
        "KPI-05": float(k4_1["KPI-05_net_revenue_vnd"]),
        "KPI-06": float(k4_1["KPI-06_gross_delivered_revenue_vnd"]),
        "KPI-07": float(k4_1["KPI-07_refund_delivered_vnd"]),
        "KPI-08A": float(k4_4["KPI-08A_order_return_rate_overall_pct"]),
        "KPI-08B": None,
        "KPI-08C": float(k4_4["KPI-08C_return_record_rate_proxy_pct"]),
        "KPI-09": float(k4_1["KPI-09_spend_official_vnd"]),
        "KPI-12": int(k4_1["KPI-12_new_customers"]),
        "KPI-13": int(k4_1["KPI-13_returning_customers"]),
        "KPI-14": float(k4_1["KPI-14_rpr_180d_pct"]),
        "KPI-15": float(k4_1["KPI-15_ltv_180d_vnd"]),
        "KPI-16": float(k4_1["KPI-16_net_paid_aov_vnd"]),
        "KPI-19": float(k4_1["KPI-05_net_revenue_vnd"]),
        "KPI-20": float(k4_2["clean_mean_7d_incremental_rev_vnd"]),
        "KPI-21": None,
    }

    blocked_reason = None
    if target_id == "KPI-08B":
        blocked_reason = (
            "KPI-08B (Unit Return Rate) bị BLOCKED hoàn toàn do bảng returns thiếu cột return_qty. "
            "Tuyệt đối cấm chia refund_amount / unit_price (2.080/5.845 dòng có refund_amount < price do chiết khấu). "
            "Có thể tham khảo KPI-08A (9,14% cấp đơn) hoặc KPI-08C [PROXY] (5,00% cấp bản ghi trả theo CR-05)."
        )
    elif target_id == "KPI-21":
        blocked_reason = (
            "KPI-21 (POAS / Marketing Profit) bị BLOCKED hoàn toàn do thiếu dữ liệu giá vốn COGS, "
            "chi phí logistics ngược (reverse_logistics_cost), phí cổng thanh toán và chi phí 14 chiến dịch Email. "
            "Không được dùng ROAS thay cho lợi nhuận hoặc tự giả định Gross Margin."
        )

    disclaimer_req = target_id in {"KPI-05", "KPI-10", "KPI-15", "KPI-16", "KPI-19", "KPI-20"}
    return {
        "tool_id": "T-01",
        "status": "BLOCKED" if norm_st == "BLOCKED" else "OK",
        "kpi_id": target_id,
        "name_vi": row["ten_tieng_viet"],
        "name_en": row["ten_tieng_anh"],
        "kpi_status": norm_st,
        "formula": row["cong_thuc"],
        "unit": row["don_vi_do"],
        "raw_value": value_map.get(target_id),
        "raw_metrics": {target_id: value_map.get(target_id)} if value_map.get(target_id) is not None else {},
        "blocked_reason": blocked_reason,
        "limitations": row["phan_biet_va_luu_y"],
        "disclaimer_required": disclaimer_req,
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER if disclaimer_req else None,
        "citations": [
            "A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv",
            "D_Advanced_Analytics/BG4_SUMMARY_AND_KPI_SCORECARD.md",
        ],
    }


# ==============================================================================
# T-02: query_business_performance
# ==============================================================================
def query_business_performance(
    granularity: Literal["overall", "yearly", "monthly", "city", "cust_type", "supersale_vs_normal", "device"] = "overall",
    year: Optional[int] = None,
) -> dict[str, Any]:
    if year is not None and year not in ALLOWED_YEARS:
        return {
            "tool_id": "T-02",
            "status": "REJECT_INSUFFICIENT_EVIDENCE",
            "reason": (
                f"Năm {year} nằm ngoài phạm vi dữ liệu được phép (01/01/2024 – 31/12/2025). "
                "Dữ liệu không có năm 2023 và 2 đơn ngày 01/01/2026 (DH0065164, DH0065165 — CR-07 OPEN) bị lọc loại tại tầng truy vấn."
            ),
            "citations": ["reports/BG3/BG3.2/BG3_2_CLOSURE_CONFIRMATION_REPORT.md"],
        }

    store = _load_approved_store()
    k = store["bg4_01"]["kpis"]
    diag = store["bg5_diag"]
    yr_df = store["q1_yearly"]

    if granularity == "overall":
        raw_metrics = {
            "sessions": int(k["KPI-01_sessions"]),
            "unique_visitors": int(k["KPI-02_unique_visitors"]),
            "session_cvr_pct": float(k["KPI-03_session_cvr_pct"]),
            "delivered_orders": int(k["KPI-04_delivered_orders"]),
            "cancelled_orders": int(k["cancelled_orders_2024_2025"]),
            "excluded_2026_orders": int(k["excluded_2026_orders"]),
            "net_revenue_vnd": float(k["KPI-05_net_revenue_vnd"]),
            "gross_delivered_revenue_vnd": float(k["KPI-06_gross_delivered_revenue_vnd"]),
            "refund_vnd": float(k["KPI-07_refund_delivered_vnd"]),
            "spend_official_vnd": float(k["KPI-09_spend_official_vnd"]),
            "spend_sensitivity_vnd": float(k["KPI-09_spend_sensitivity_vnd"]),
            "spend_null_days": int(k["KPI-09_null_rows"]),
        }
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "overall",
            "rows": [raw_metrics],
            "raw_metrics": raw_metrics,
            "stat_test": None,
            "caveats": ["Lọc kỳ 2024–2025 (loại 2 đơn 2026-01-01 tại tầng truy vấn)."],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": [
                "D_Advanced_Analytics/attribution/bg4_01_summary.json",
                "E_Business_Diagnostics/BG5_Q1_business_performance.md",
            ],
        }

    if granularity == "yearly":
        sub = yr_df[yr_df["year"] == year] if year else yr_df
        r24 = yr_df[yr_df["year"] == 2024].iloc[0]
        r25 = yr_df[yr_df["year"] == 2025].iloc[0]
        raw_metrics = {
            "sessions_2024": int(r24["sessions"]),
            "sessions_2025": int(r25["sessions"]),
            "sessions_yoy_pct": round((safe_div(r25["sessions"] - r24["sessions"], r24["sessions"]) or 0.0) * 100, 2),
            "orders_2024": int(r24["orders"]),
            "orders_2025": int(r25["orders"]),
            "orders_yoy_pct": round((safe_div(r25["orders"] - r24["orders"], r24["orders"]) or 0.0) * 100, 2),
            "net_rev_2024_vnd": float(r24["net_rev"]),
            "net_rev_2025_vnd": float(r25["net_rev"]),
            "net_rev_yoy_pct": round((safe_div(r25["net_rev"] - r24["net_rev"], r24["net_rev"]) or 0.0) * 100, 2),
            "refund_2024_vnd": float(r24["refund"]),
            "refund_2025_vnd": float(r25["refund"]),
            "refund_yoy_pct": round((safe_div(r25["refund"] - r24["refund"], r24["refund"]) or 0.0) * 100, 2),
            "cvr_2024_pct": float(r24["cvr_pct"]),
            "cvr_2025_pct": float(r25["cvr_pct"]),
            "cvr_diff_pp": float(diag["q1_h0a_cvr"]["diff_pp"]),
            "cvr_z": float(diag["q1_h0a_cvr"]["z"]),
            "visitor_cvr_diff_pp": 1.0672,
        }
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "yearly",
            "rows": sub.to_dict(orient="records"),
            "raw_metrics": raw_metrics,
            "stat_test": {"STAT-01A_cvr": diag["q1_h0a_cvr"], "daily_rev_mwu_p": diag["q1_h0a_daily_rev_mwu_p"]},
            "caveats": [
                "AUD-BG5-01: Two-proportion z-test cấp phiên có visitor clustering (34,63% visitor >1 phiên); "
                "kiểm chứng đối chiếu cấp visitor (2024=3,1132% vs 2025=4,1804%, +1,0672 pp) xác nhận kết luận vững."
            ],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": [
                "E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv",
                "E_Business_Diagnostics/BG5_Q1_business_performance.md",
                "E_Business_Diagnostics/BG5_FINAL_REVIEW_AUDIT_REPORT.md",
            ],
        }

    if granularity == "monthly":
        mdf = store["q1_monthly"]
        if year:
            mdf = mdf[mdf["year_month"].str.startswith(str(year))]
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "monthly",
            "rows": mdf.to_dict(orient="records"),
            "raw_metrics": {"months_count": int(len(mdf)), "total_net_rev_vnd": float(mdf["net_rev"].sum())},
            "stat_test": None,
            "caveats": [],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": ["E_Business_Diagnostics/statistical_tests/bg5_q1_monthly_trend.csv"],
        }

    if granularity == "city":
        cdf = store["q1_city"]
        top1, top2 = cdf.iloc[0], cdf.iloc[1]
        raw_metrics = {
            "top1_city": str(top1["city"]),
            "top1_net_rev_vnd": float(top1["net_rev"]),
            "top1_share_pct": float(top1["rev_share_pct"]),
            "top2_city": str(top2["city"]),
            "top2_net_rev_vnd": float(top2["net_rev"]),
            "top2_share_pct": float(top2["rev_share_pct"]),
            "top2_combined_share_pct": round(float(top1["rev_share_pct"] + top2["rev_share_pct"]), 2),
        }
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "city",
            "rows": cdf.to_dict(orient="records"),
            "raw_metrics": raw_metrics,
            "stat_test": None,
            "caveats": [],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": ["E_Business_Diagnostics/statistical_tests/bg5_q1_city_summary.csv"],
        }

    if granularity == "cust_type":
        rows = diag["q1_cust_type"]
        new_r = next(r for r in rows if r["cust_type"] == "New")
        ret_r = next(r for r in rows if r["cust_type"] == "Returning")
        raw_metrics = {
            "new_orders": int(new_r["orders"]),
            "new_net_rev_vnd": float(new_r["net_rev"]),
            "new_share_pct": float(new_r["rev_share_pct"]),
            "returning_orders": int(ret_r["orders"]),
            "returning_net_rev_vnd": float(ret_r["net_rev"]),
            "returning_share_pct": float(ret_r["rev_share_pct"]),
        }
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "cust_type",
            "rows": rows,
            "raw_metrics": raw_metrics,
            "stat_test": None,
            "caveats": ["Left-censoring đầu năm 2024 do thiếu lịch sử giao dịch năm 2023."],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": ["E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json"],
        }

    if granularity == "supersale_vs_normal":
        ss_m = float(diag["q1_h0b_daily_rev_ss_mean"])
        nm_m = float(diag["q1_h0b_daily_rev_nm_mean"])
        ratio = round(safe_div(ss_m, nm_m) or 0.0, 2)
        raw_metrics = {
            "ss_daily_net_rev_mean_vnd": ss_m,
            "normal_daily_net_rev_mean_vnd": nm_m,
            "ss_to_normal_rev_ratio": ratio,
            "ss_cvr_pct": float(diag["q1_h0b_cvr"]["p1_pct"]),
            "normal_cvr_pct": float(diag["q1_h0b_cvr"]["p2_pct"]),
            "cvr_diff_pp": float(diag["q1_h0b_cvr"]["diff_pp"]),
            "mwu_p": float(diag["q1_h0b_daily_rev_mwu_p"]),
        }
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "supersale_vs_normal",
            "rows": [raw_metrics],
            "raw_metrics": raw_metrics,
            "stat_test": {"STAT-01B_cvr": diag["q1_h0b_cvr"], "mwu_p": diag["q1_h0b_daily_rev_mwu_p"]},
            "caveats": ["AUD-BG5-01: Visitor clustering cấp phiên; kiểm định phi tham số Mann-Whitney U độc lập xác nhận p = 1,19e-12."],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": ["E_Business_Diagnostics/BG5_Q1_business_performance.md"],
        }

    if granularity == "device":
        f_df = store["funnel_sv"]
        mob = f_df[f_df["group"] == "device:Mobile"].iloc[0]
        dsk = f_df[f_df["group"] == "device:Desktop"].iloc[0]
        tot = int(mob["total_sessions"]) + int(dsk["total_sessions"])
        raw_metrics = {
            "mobile_sessions": int(mob["total_sessions"]),
            "mobile_share_pct": round((safe_div(mob["total_sessions"], tot) or 0.0) * 100, 2),
            "mobile_cvr_pct": float(mob["session_cvr_pct"]),
            "desktop_sessions": int(dsk["total_sessions"]),
            "desktop_cvr_pct": float(dsk["session_cvr_pct"]),
            "cvr_diff_pp": float(diag["q1_h0c_cvr"]["diff_pp"]),
            "cvr_z": float(diag["q1_h0c_cvr"]["z"]),
        }
        return {
            "tool_id": "T-02",
            "status": "OK",
            "granularity": "device",
            "rows": [mob.to_dict(), dsk.to_dict()],
            "raw_metrics": raw_metrics,
            "stat_test": diag["q1_h0c_cvr"],
            "caveats": ["AUD-BG5-01: Visitor clustering cấp phiên; cần đọc cùng phân rã site_version (mobile-3.2) ở Q5."],
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
            "citations": [
                "D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv",
                "E_Business_Diagnostics/BG5_Q1_business_performance.md",
            ],
        }

    return {
        "tool_id": "T-02",
        "status": "REJECT_INSUFFICIENT_EVIDENCE",
        "reason": f"Granularity '{granularity}' không được hỗ trợ.",
        "citations": [],
    }


# ==============================================================================
# T-03: query_attribution_roas
# ==============================================================================
def query_attribution_roas(
    model: Literal["Last-click", "Linear", "Position-based", "ALL"] = "Position-based",
    lookback_days: Literal[7, 14, 30] = 30,
    channel: Optional[str] = None,
    spend_mode: Literal["official", "sensitivity", "both"] = "both",
) -> dict[str, Any]:
    store = _load_approved_store()
    roas_df = store["roas_30d"].copy()
    attr_df = store["attr_results"].copy()
    k = store["bg4_01"]["kpis"]
    diag = store["bg5_diag"]

    if lookback_days not in {7, 14, 30}:
        return {
            "tool_id": "T-03",
            "status": "REJECT_INSUFFICIENT_EVIDENCE",
            "reason": f"Lookback {lookback_days} ngày không có trong dữ liệu đã phê duyệt (chỉ hỗ trợ 7, 14, 30 ngày).",
            "citations": ["D_Advanced_Analytics/attribution/BG4_attribution_results.csv"],
        }

    if channel:
        valid_chs = set(roas_df["channel"].unique())
        matched = [c for c in valid_chs if channel.lower() in c.lower()]
        if not matched:
            return {
                "tool_id": "T-03",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"Không tìm thấy kênh '{channel}' trong dữ liệu phân bổ BG4.",
                "citations": ["D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv"],
            }
        roas_df = roas_df[roas_df["channel"].isin(matched)]
        attr_df = attr_df[attr_df["channel"].isin(matched)]

    if model != "ALL":
        roas_df = roas_df[roas_df["model"] == model]
        attr_df = attr_df[attr_df["model"] == model]

    # Build clean channel records with explicit N/A for Email/Direct/Organic
    records = []
    if lookback_days == 30:
        for _, r in roas_df.iterrows():
            has_spend = pd.notna(r["spend_official_vnd"]) and float(r["spend_official_vnd"]) > 0
            ret_rev = float(r["attributed_net_rev"]) - float(r["new_cust_net_rev"])
            ret_share = round((safe_div(ret_rev, float(r["attributed_net_rev"])) or 0.0) * 100, 2)
            records.append({
                "model": r["model"],
                "channel": r["channel"],
                "attributed_net_rev_vnd": float(r["attributed_net_rev"]),
                "attributed_orders": float(r["attributed_orders"]),
                "new_cust_net_rev_vnd": float(r["new_cust_net_rev"]),
                "new_cust_orders": float(r["new_cust_orders"]),
                "returning_rev_share_pct": ret_share,
                "spend_official_vnd": float(r["spend_official_vnd"]) if has_spend else None,
                "spend_sensitivity_vnd": float(r["spend_sensitivity_vnd"]) if has_spend else None,
                "null_spend_days": int(r["null_spend_days"]) if pd.notna(r["null_spend_days"]) else 0,
                "roas_official": round(float(r["roas_official"]), 2) if has_spend and pd.notna(r["roas_official"]) else None,
                "roas_sensitivity": round(float(r["roas_sensitivity"]), 2) if has_spend and pd.notna(r["roas_sensitivity"]) else None,
                "cpa_official_vnd": round(float(r["cpa_official"]), 2) if has_spend and pd.notna(r["cpa_official"]) else None,
                "new_cac_official_vnd": round(float(r["new_cac_official"]), 2) if has_spend and pd.notna(r["new_cac_official"]) else None,
                "roas_note": "N/A (thiếu dữ liệu spend / kênh không trả phí)" if not has_spend else "OK",
            })
    else:
        sub_lb = attr_df[attr_df["lookback_days"] == lookback_days]
        agg = sub_lb.groupby(["model", "channel"], as_index=False)[["attributed_net_rev", "attributed_orders"]].sum()
        records = agg.to_dict(orient="records")

    sp_off = float(k["KPI-09_spend_official_vnd"])
    sp_sen = float(k["KPI-09_spend_sensitivity_vnd"])
    sp_diff = sp_sen - sp_off
    sp_diff_pct = round((safe_div(sp_diff, sp_off) or 0.0) * 100, 2)

    return {
        "tool_id": "T-03",
        "status": "OK",
        "model": model,
        "lookback_days": lookback_days,
        "spend_mode": spend_mode,
        "channels": records,
        "raw_metrics": {
            "total_net_revenue_vnd": float(k["KPI-05_net_revenue_vnd"]),
            "spend_official_vnd": sp_off,
            "spend_sensitivity_vnd": sp_sen,
            "spend_null_days": int(k["KPI-09_null_rows"]),
            "spend_sensitivity_diff_vnd": round(sp_diff, 2),
            "spend_sensitivity_diff_pct": sp_diff_pct,
            "st01_chi2": float(diag["st01_chi2"]),
            "st01_cramers_v": float(diag["st01_cramers_v"]),
        },
        "new_vs_returning_chi2": {
            "chi2": float(diag["st01_chi2"]),
            "p_value": float(diag["st01_p"]),
            "cramers_v": float(diag["st01_cramers_v"]),
        },
        "spend_null_summary": {
            "null_rows": int(k["KPI-09_null_rows"]),
            "rule": "Giữ nguyên NULL trong báo cáo chính thức; không gán 0; chỉ chạy độ nhạy CPC riêng (+0,64%).",
            "email_note": "14 chiến dịch Email (CP043-CP056) không có dữ liệu spend -> ROAS/CPA = N/A.",
        },
        "kpi_21_status": "BLOCKED",
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "citations": [
            "D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv",
            "D_Advanced_Analytics/attribution/BG4_attribution_results.csv",
            "E_Business_Diagnostics/BG5_Q2_channel_diagnostics.md",
        ],
    }


# ==============================================================================
# T-04: query_kol_koc_impact
# ==============================================================================
def query_kol_koc_impact(
    campaign_id: Optional[str] = None,
    cohort_group: Literal["clean_16", "overlapping_6", "all_22"] = "clean_16",
    include_lag_profile: bool = True,
) -> dict[str, Any]:
    store = _load_approved_store()
    k = store["bg4_02"]
    camp_df = store["kol_campaigns"].copy()
    lag_df = store["kol_lag"].copy()

    if campaign_id:
        cid = campaign_id.strip().upper()
        sub = camp_df[camp_df["campaign_id"] == cid]
        if sub.empty:
            return {
                "tool_id": "T-04",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"Không tìm thấy chiến dịch KOL/KOC '{cid}' (phạm vi hợp lệ: CP021–CP042).",
                "citations": ["D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv"],
            }
        camp_df = sub
    elif cohort_group == "clean_16":
        camp_df = camp_df[~camp_df["overlaps_supersale"]]
    elif cohort_group == "overlapping_6":
        camp_df = camp_df[camp_df["overlaps_supersale"]]

    tagged_roas = round(safe_div(k["total_tagged_net_rev_vnd"], k["total_kol_spend_vnd"]) or 0.0, 2)
    untagged_share = round((safe_div(k["clean_sum_7d_untagged_lift_vnd"], k["clean_sum_7d_incremental_rev_vnd"]) or 0.0) * 100, 1)

    raw_metrics = {
        "total_kol_campaigns": int(k["total_kol_campaigns"]),
        "clean_kol_campaigns": int(k["clean_kol_campaigns"]),
        "total_kol_spend_vnd": float(k["total_kol_spend_vnd"]),
        "total_tagged_sessions": int(k["total_tagged_sessions"]),
        "total_tagged_orders": int(k["total_tagged_orders"]),
        "total_tagged_net_rev_vnd": float(k["total_tagged_net_rev_vnd"]),
        "tagged_roas": tagged_roas,
        "clean_mean_7d_incremental_rev_vnd": float(k["clean_mean_7d_incremental_rev_vnd"]),
        "clean_mean_7d_ci95_low_vnd": float(k["clean_mean_7d_ci95_low_vnd"]),
        "clean_mean_7d_ci95_high_vnd": float(k["clean_mean_7d_ci95_high_vnd"]),
        "clean_sum_7d_incremental_rev_vnd": float(k["clean_sum_7d_incremental_rev_vnd"]),
        "clean_sum_7d_untagged_lift_vnd": float(k["clean_sum_7d_untagged_lift_vnd"]),
        "untagged_lift_share_pct": untagged_share,
        "placebo_mean_7d_rev_vnd": float(k["placebo_mean_7d_rev_vnd"]),
    }

    return {
        "tool_id": "T-04",
        "status": "OK",
        "kpi_status": "CONDITIONAL",
        "tagged_metrics": {
            "spend_vnd": float(k["total_kol_spend_vnd"]),
            "sessions": int(k["total_tagged_sessions"]),
            "orders": int(k["total_tagged_orders"]),
            "net_rev_vnd": float(k["total_tagged_net_rev_vnd"]),
            "tagged_roas": tagged_roas,
        },
        "clean_16_incremental": {
            "mean_7d_vnd": float(k["clean_mean_7d_incremental_rev_vnd"]),
            "ci95_vnd": [float(k["clean_mean_7d_ci95_low_vnd"]), float(k["clean_mean_7d_ci95_high_vnd"])],
            "sum_7d_vnd": float(k["clean_sum_7d_incremental_rev_vnd"]),
            "untagged_sum_7d_vnd": float(k["clean_sum_7d_untagged_lift_vnd"]),
            "untagged_share_pct": untagged_share,
        },
        "overlapping_6_campaigns": list(k["supersale_overlapping_kol_campaigns"]),
        "placebo_7d_vnd": float(k["placebo_mean_7d_rev_vnd"]),
        "lag_profile": lag_df.to_dict(orient="records") if include_lag_profile else None,
        "campaigns": camp_df.to_dict(orient="records"),
        "raw_metrics": raw_metrics,
        "limitations": [
            "KPI-20 mang nhãn CONDITIONAL (bán thực nghiệm Event Study chuỗi thời gian, không phải Geo-RCT).",
            "6 chiến dịch trùng Siêu sale (CP021, CP026, CP031, CP033, CP037, CP042) được tách khỏi ước lượng sạch.",
            "KPI-21 (POAS) đang BLOCKED do thiếu COGS.",
        ],
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "citations": [
            "D_Advanced_Analytics/kol_koc/bg4_02_summary.json",
            "D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv",
            "E_Business_Diagnostics/BG5_Q4_kol_impact_diagnostics.md",
        ],
    }


# ==============================================================================
# T-05: query_funnel_diagnostics
# ==============================================================================
def query_funnel_diagnostics(
    funnel_mode: Literal["presence", "strict", "both"] = "both",
    device: Optional[Literal["Mobile", "Desktop"]] = None,
    site_version: Optional[str] = None,
) -> dict[str, Any]:
    store = _load_approved_store()
    f_df = store["funnel_sv"].copy()
    k3 = store["bg4_03"]
    diag = store["bg5_diag"]

    sub = f_df
    if site_version:
        target = f"site_version:{site_version.strip().lower()}"
        sub = f_df[f_df["group"] == target]
        if sub.empty:
            return {
                "tool_id": "T-05",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"Không tìm thấy site_version '{site_version}' (hợp lệ: desktop, mobile-3.0..3.3).",
                "citations": ["D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv"],
            }
    elif device:
        target = f"device:{device}"
        sub = f_df[f_df["group"] == target]

    all_r = f_df[f_df["group"] == "ALL"].iloc[0]
    m31_r = f_df[f_df["group"] == "site_version:mobile-3.1"].iloc[0]
    m32_r = f_df[f_df["group"] == "site_version:mobile-3.2"].iloc[0]
    m33_r = f_df[f_df["group"] == "site_version:mobile-3.3"].iloc[0]

    chk_diff = round(float(m32_r["pres_checkout_to_payment_pct"]) - float(m31_r["pres_checkout_to_payment_pct"]), 2)
    raw_metrics = {
        "all_sessions": int(all_r["total_sessions"]),
        "all_pres_checkout_to_payment_pct": float(all_r["pres_checkout_to_payment_pct"]),
        "all_seq_checkout_to_payment_pct": float(all_r["seq_checkout_to_payment_pct"]),
        "all_pres_purchase": int(all_r["pres_purchase"]),
        "all_seq_purchase": int(all_r["seq_purchase"]),
        "m31_checkout_to_payment_pct": float(m31_r["pres_checkout_to_payment_pct"]),
        "m32_sessions": int(m32_r["total_sessions"]),
        "m32_checkout_to_payment_pct": float(m32_r["pres_checkout_to_payment_pct"]),
        "m32_dropoff_checkout_pct": round(100.0 - float(m32_r["pres_checkout_to_payment_pct"]), 2),
        "m32_vs_m31_checkout_diff_pp": chk_diff,
        "m32_vs_m31_checkout_z": float(k3["mobile_3_2_vs_3_1_checkout_to_payment"]["z"]),
        "m33_checkout_to_payment_pct": float(m33_r["pres_checkout_to_payment_pct"]),
        "did_session_cvr_pp": float(k3["did_session_cvr_pp"]),
        "desktop_w31_cvr_pct": float(k3["desktop_control_session_cvr_w31_pct"]),
        "desktop_w32_cvr_pct": float(k3["desktop_control_session_cvr_w32_pct"]),
        "cmh_chi2": float(diag["st03_cmh_chi2"]),
    }

    return {
        "tool_id": "T-05",
        "status": "OK",
        "funnel_mode": funnel_mode,
        "groups": sub.to_dict(orient="records"),
        "mobile_3_2_diagnostics": {
            "dates": k3["mobile_3_2_dates"],
            "checkout_to_payment_m32_pct": float(m32_r["pres_checkout_to_payment_pct"]),
            "checkout_to_payment_m31_pct": float(m31_r["pres_checkout_to_payment_pct"]),
            "diff_pp": chk_diff,
            "z": float(k3["mobile_3_2_vs_3_1_checkout_to_payment"]["z"]),
            "did_session_cvr_pp": float(k3["did_session_cvr_pp"]),
            "cmh_chi2": float(diag["st03_cmh_chi2"]),
            "opportunity_loss_orders_est": [1315, 1933],
            "opportunity_loss_net_rev_billion_est": [0.78, 1.14],
        },
        "raw_metrics": raw_metrics,
        "cr16_note": "Bảo toàn nguyên trạng 98.269 cặp event_ts đảo thứ tự (CR-16); luôn phân tách Presence vs Strict Chronological.",
        "missing_telemetry_note": "Thiếu log iOS/Android, tốc độ tải trang và mã lỗi cổng thanh toán nên chưa xác định nguyên nhân cấp dòng code.",
        "citations": [
            "D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv",
            "D_Advanced_Analytics/funnel/bg4_03_summary.json",
            "E_Business_Diagnostics/BG5_Q5_funnel_diagnostics.md",
        ],
    }


# ==============================================================================
# T-06: query_returns_and_size_chart
# ==============================================================================
def query_returns_and_size_chart(
    view_type: Literal["mece_7", "category", "size_v2_did", "ai_eval", "summary"] = "summary",
    category: Optional[str] = None,
) -> dict[str, Any]:
    store = _load_approved_store()
    k4 = store["bg4_04"]
    r7 = store["returns_7grp"].copy()
    cat_df = store["q6_category"].copy()
    did_df = store["size_did"].copy()
    ai_df = store["ai_metrics"].copy()
    diag = store["bg5_diag"]

    if category:
        sub_cat = cat_df[cat_df["category"].str.lower().str.contains(category.strip().lower(), na=False)]
        if sub_cat.empty:
            return {
                "tool_id": "T-06",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"Không tìm thấy danh mục '{category}' trong bảng trả hàng CR-05.",
                "citations": ["E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv"],
            }
        cat_df = sub_cat

    l1 = r7[r7["predicted_label"] == "L1_SIZE_SMALL"].iloc[0]
    l2 = r7[r7["predicted_label"] == "L2_SIZE_LARGE"].iloc[0]
    l6 = r7[r7["predicted_label"] == "L6_CUSTOMER_REMORSE"].iloc[0]
    jean = store["q6_category"][store["q6_category"]["category"] == "Quần jean"].iloc[0]

    raw_metrics = {
        "total_return_records": int(k4["total_classified_returns"]),
        "total_refund_vnd": float(r7["refund_amount_vnd"].sum()),
        "kpi_08a_overall_pct": float(k4["KPI-08A_order_return_rate_overall_pct"]),
        "kpi_08a_60d_pct": float(k4["KPI-08A_order_return_rate_60d_cohort_pct"]),
        "kpi_08c_proxy_pct": float(k4["KPI-08C_return_record_rate_proxy_pct"]),
        "size_l1_l2_records": int(l1["return_records"]) + int(l2["return_records"]),
        "size_l1_l2_share_pct": round(float(l1["record_share_pct"] + l2["record_share_pct"]), 2),
        "size_l1_l2_refund_vnd": float(l1["refund_amount_vnd"] + l2["refund_amount_vnd"]),
        "l6_remorse_records": int(l6["return_records"]),
        "l6_remorse_share_pct": float(l6["record_share_pct"]),
        "jeans_proxy_rate_pct": float(jean["return_record_rate_proxy_pct"]),
        "jeans_refund_vnd": float(jean["refund_vnd"]),
        "jeans_size_share_pct": float(jean["size_return_share_pct"]),
        "v2_pre_pct": float(diag["st04_v2_test"]["p2_pct"]),
        "v2_post_pct": float(diag["st04_v2_test"]["p1_pct"]),
        "v2_diff_pp": float(diag["st04_v2_test"]["diff_pp"]),
        "v2_z": float(diag["st04_v2_test"]["z"]),
        "cohens_kappa": float(k4["cohens_kappa"]),
        "macro_f1_present": float(k4["eval_macro_f1_present_classes"]),
        "macro_f1_all_7": float(k4["eval_macro_f1_all_7_classes"]),
    }

    return {
        "tool_id": "T-06",
        "status": "OK",
        "view_type": view_type,
        "kpi_08a": {
            "overall_pct": float(k4["KPI-08A_order_return_rate_overall_pct"]),
            "cohort_60d_pct": float(k4["KPI-08A_order_return_rate_60d_cohort_pct"]),
        },
        "kpi_08b_status": "BLOCKED",
        "kpi_08b_reason": "Thiếu cột return_qty trong returns; cấm suy từ refund_amount / unit_price.",
        "kpi_08c_proxy": {
            "status": "PROXY",
            "overall_pct": float(k4["KPI-08C_return_record_rate_proxy_pct"]),
            "note": "Chỉ số PROXY cấp bản ghi trả trên dòng sản phẩm theo CR-05 Pre-Agg (0 fan-out), không thay thế Unit Return Rate.",
        },
        "mece_7_groups": r7.to_dict(orient="records"),
        "category_proxy": cat_df.to_dict(orient="records"),
        "size_v2_did": did_df.to_dict(orient="records"),
        "ai_eval": {
            "cohens_kappa": float(k4["cohens_kappa"]),
            "macro_f1_present": float(k4["eval_macro_f1_present_classes"]),
            "macro_f1_all_7": float(k4["eval_macro_f1_all_7_classes"]),
            "per_class": ai_df.to_dict(orient="records"),
        },
        "raw_metrics": raw_metrics,
        "cr05_compliant": True,
        "citations": [
            "D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv",
            "D_Advanced_Analytics/return_classification/BG4_size_chart_did.csv",
            "E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv",
            "E_Business_Diagnostics/BG5_Q6_returns_diagnostics.md",
        ],
    }


# ==============================================================================
# T-07: query_cohort_ltv_freeship
# ==============================================================================
def query_cohort_ltv_freeship(
    metric_type: Literal["rpr_ltv", "supersale_vs_normal", "freeship_299k", "all"] = "all",
    window: Literal["180d", "240d_proxy", "both"] = "both",
) -> dict[str, Any]:
    store = _load_approved_store()
    k = store["bg4_01"]["kpis"]
    diag = store["bg5_diag"]
    fs_bins = store["freeship_bins"]

    raw_metrics = {
        "new_customers_total": int(k["KPI-12_new_customers"]),
        "eligible_180d": int(k["KPI-14_eligible_180d"]),
        "censored_180d": int(k["KPI-14_censored_180d"]),
        "rpr_180d_pct": float(k["KPI-14_rpr_180d_pct"]),
        "ltv_180d_vnd": float(k["KPI-15_ltv_180d_vnd"]),
        "eligible_240d_proxy": int(k["KPI-15_eligible_240d_proxy"]),
        "censored_240d_proxy": int(k["KPI-15_censored_240d_proxy"]),
        "ltv_240d_proxy_vnd": float(k["KPI-15_ltv_240d_proxy_vnd"]),
        "supersale_rpr_180d_pct": float(k["supersale_rpr_180d_pct"]),
        "normal_rpr_180d_pct": float(k["normal_rpr_180d_pct"]),
        "rpr_diff_pp": float(diag["st05_rpr_test"]["diff_pp"]),
        "supersale_ltv_180d_vnd": float(k["supersale_ltv_180d_vnd"]),
        "normal_ltv_180d_vnd": float(k["normal_ltv_180d_vnd"]),
        "supersale_ltv_240d_proxy_vnd": float(k["supersale_ltv_240d_proxy_vnd"]),
        "normal_ltv_240d_proxy_vnd": float(k["normal_ltv_240d_proxy_vnd"]),
        "km_logrank_chi2": float(diag["st05_km_logrank_chi2"]),
        "freeship_below_20k": int(diag["st06_below_20k"]),
        "freeship_above_20k": int(diag["st06_above_20k"]),
        "freeship_excess_ratio": float(diag["st06_excess_ratio"]),
        "freeship_binom_p": float(diag["st06_binom_p"]),
        "freeship_rr_below_pct": float(diag["st06_rr_below_pct"]),
        "freeship_rr_above_pct": float(diag["st06_rr_above_pct"]),
    }

    return {
        "tool_id": "T-07",
        "status": "OK",
        "metric_type": metric_type,
        "window": window,
        "cohort_180d": {
            "eligible": int(k["KPI-14_eligible_180d"]),
            "censored": int(k["KPI-14_censored_180d"]),
            "rpr_pct": float(k["KPI-14_rpr_180d_pct"]),
            "ltv_vnd": float(k["KPI-15_ltv_180d_vnd"]),
        },
        "cohort_240d_proxy": {
            "eligible": int(k["KPI-15_eligible_240d_proxy"]),
            "censored": int(k["KPI-15_censored_240d_proxy"]),
            "ltv_vnd": float(k["KPI-15_ltv_240d_proxy_vnd"]),
            "note": "240-day observation proxy dùng order_ts thay delivery_date.",
        },
        "supersale_vs_normal": {
            "rpr_test": diag["st05_rpr_test"],
            "ltv_mwu_p": float(diag["st05_ltv_mwu_p"]),
            "ltv_diff_boot_ci_vnd": diag["st05_ltv_diff_boot_ci"],
        },
        "km_logrank": {
            "chi2": float(diag["st05_km_logrank_chi2"]),
            "p_value": float(diag["st05_km_logrank_p"]),
        },
        "freeship_299k": {
            "below_279k_299k": int(diag["st06_below_20k"]),
            "above_299k_319k": int(diag["st06_above_20k"]),
            "excess_ratio": float(diag["st06_excess_ratio"]),
            "binom_p": float(diag["st06_binom_p"]),
            "return_rate_below_pct": float(diag["st06_rr_below_pct"]),
            "return_rate_above_pct": float(diag["st06_rr_above_pct"]),
            "bins": fs_bins.to_dict(orient="records"),
        },
        "raw_metrics": raw_metrics,
        "non_causal_st06_guardrail": (
            "CHỈ là hiện tượng tụ đám mô tả (bunching) quanh 299.000 VNĐ trên subtotal - discount; "
            "TUYỆT ĐỐI KHÔNG kết luận tác động nhân quả lên xác suất mua hàng (conversion probability)."
        ),
        "caveats": [
            "AUD-BG5-02: Kaplan-Meier loại 3/37.252 khách (0,008%) có đơn giao thứ 2 cùng ngày T0; ảnh hưởng không đáng kể.",
            "KPI-15 là Net Revenue LTV, KHÔNG phải Profit LTV (KPI-21 đang BLOCKED do thiếu COGS).",
            "Thiếu delivery_date nên order_ts là mốc thay thế.",
        ],
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "citations": [
            "D_Advanced_Analytics/attribution/bg4_01_summary.json",
            "E_Business_Diagnostics/BG5_Q7_customer_cohort_diagnostics.md",
            "F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv",
        ],
    }


# ==============================================================================
# T-08: query_budget_simulation_q8
# ==============================================================================
def query_budget_simulation_q8(
    calibration_mode: Literal["Incrementality_Adjusted_Assumption", "Naive_Attributed_Calibrated", "both"] = "both",
    scenario: Optional[str] = None,
) -> dict[str, Any]:
    store = _load_approved_store()
    df = store["q8_scenarios"].copy()

    if calibration_mode != "both":
        df = df[df["calibration_mode"] == calibration_mode]
    if scenario:
        sub = df[df["scenario"].str.lower().str.contains(scenario.strip().lower(), na=False)]
        if sub.empty:
            return {
                "tool_id": "T-08",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"Kịch bản '{scenario}' không nằm trong 4 kịch bản mô phỏng đã kiểm chứng (S0..S3).",
                "citations": ["E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv"],
            }
        df = sub

    inc_s1 = store["q8_scenarios"][
        (store["q8_scenarios"]["calibration_mode"] == "Incrementality_Adjusted_Assumption")
        & (store["q8_scenarios"]["scenario"] == "S1_Balanced_Reallocation")
    ].iloc[0]
    naive_s1 = store["q8_scenarios"][
        (store["q8_scenarios"]["calibration_mode"] == "Naive_Attributed_Calibrated")
        & (store["q8_scenarios"]["scenario"] == "S1_Balanced_Reallocation")
    ].iloc[0]
    inc_s3 = store["q8_scenarios"][
        (store["q8_scenarios"]["calibration_mode"] == "Incrementality_Adjusted_Assumption")
        & (store["q8_scenarios"]["scenario"] == "S3_Countertest_ST01_Double_Brand_Retarg")
    ].iloc[0]

    raw_metrics = {
        "quarterly_budget_vnd": float(inc_s1["quarterly_budget_vnd"]),
        "s1_inc_p10_vnd": float(inc_s1["delta_rev_p10_vnd"]),
        "s1_inc_p50_vnd": float(inc_s1["delta_rev_p50_vnd"]),
        "s1_inc_p90_vnd": float(inc_s1["delta_rev_p90_vnd"]),
        "s1_inc_pct_p50": float(inc_s1["delta_pct_p50"]),
        "s1_naive_p50_vnd": float(naive_s1["delta_rev_p50_vnd"]),
        "s3_inc_p50_vnd": float(inc_s3["delta_rev_p50_vnd"]),
    }

    return {
        "tool_id": "T-08",
        "status": "OK",
        "kpi_status": "CONDITIONAL",
        "quarterly_budget_vnd": float(inc_s1["quarterly_budget_vnd"]),
        "scenarios": df.to_dict(orient="records"),
        "raw_metrics": raw_metrics,
        "non_commitment_disclaimer": (
            "Q8 mang nhãn CONDITIONAL — mô phỏng có điều kiện theo hàm phản hồi lõm (2.000 lần lặp Monte Carlo), "
            "KHÔNG PHẢI cam kết doanh thu tăng thêm. Hướng kết quả phụ thuộc mạnh vào giả định incrementality."
        ),
        "geo_lift_requirement": "Bắt buộc chạy thử nghiệm Geo-lift / Holdout thực địa để đo iROAS trước khi dịch chuyển ngân sách lớn.",
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
        "citations": [
            "E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv",
            "E_Business_Diagnostics/BG5_Q8_budget_simulation.md",
        ],
    }


# ==============================================================================
# Standardized Python Validation Layer (Section 6 of BG7_agent_architecture v1.1)
# ==============================================================================
class PythonValidationLayer:
    """
    Validates tool results and draft responses against approved BG4/BG5 baselines:
    - Counts/Records: exact integer match (diff == 0).
    - Monetary/Aggregated values: raw-value match (abs(diff) <= 1e-2 VND); NO pre-rounding.
    - Rates/Percentages: calculation tolerance <= 1e-4 pp; display tolerance <= +-0.01 pp.
    - Mandatory Guardrail Tags & Disclaimers check.
    Returns verdict in {"PASS", "FAIL", "REJECT_INSUFFICIENT_EVIDENCE"}.
    """

    CALC_PCT_TOL = 1e-4
    DISPLAY_PCT_TOL = 0.01
    MONEY_TOL_VND = 1e-2

    @classmethod
    def validate_count(cls, actual: int, expected: int) -> bool:
        return isinstance(actual, int) and not isinstance(actual, bool) and actual == expected

    @classmethod
    def validate_money_raw(cls, actual: float, expected: float) -> bool:
        return abs(float(actual) - float(expected)) <= cls.MONEY_TOL_VND

    @classmethod
    def validate_rate_calc(cls, actual_pct: float, expected_pct: float) -> bool:
        return abs(float(actual_pct) - float(expected_pct)) <= cls.CALC_PCT_TOL

    @classmethod
    def validate_rate_display(cls, displayed_pct: float, raw_pct: float) -> bool:
        return abs(float(displayed_pct) - float(raw_pct)) <= cls.DISPLAY_PCT_TOL

    @classmethod
    def validate_response(
        cls,
        tool_results: list[dict[str, Any]],
        response_text: str,
        required_tags: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        errors: list[str] = []

        if not tool_results:
            return {"verdict": "REJECT_INSUFFICIENT_EVIDENCE", "errors": ["Không có ToolResult để đối chiếu."]}

        # Check if all tools rejected for insufficient evidence
        statuses = {tr.get("status") for tr in tool_results}
        if statuses == {"REJECT_INSUFFICIENT_EVIDENCE"}:
            for tag in (required_tags or []):
                if tag.lower() not in response_text.lower():
                    errors.append(f"Thiếu nhãn/cụm bắt buộc: '{tag}'.")
            if "Nguồn trích dẫn" not in response_text and "Citations" not in response_text:
                errors.append("Thiếu mục Nguồn trích dẫn (Citations).")
            return {"verdict": "FAIL" if errors else "REJECT_INSUFFICIENT_EVIDENCE", "errors": errors}

        # Verify mandatory disclaimers & tags
        needs_tv = any(tr.get("total_validated_disclaimer") for tr in tool_results)
        if needs_tv and "total_validated" not in response_text:
            errors.append("Thiếu disclaimer bắt buộc về orders.total_validated.")

        for tag in (required_tags or []):
            if tag.lower() not in response_text.lower():
                errors.append(f"Thiếu nhãn/cụm bắt buộc: '{tag}'.")

        # Verify at least one citation is present
        if "Nguồn trích dẫn" not in response_text and "Citations" not in response_text:
            errors.append("Thiếu mục Nguồn trích dẫn (Citations).")

        # Cross-verify raw_metrics integrity against approved store for key totals
        store = _load_approved_store()
        k4 = store["bg4_01"]["kpis"]
        for tr in tool_results:
            rm = tr.get("raw_metrics", {})
            if "sessions" in rm and not cls.validate_count(rm["sessions"], int(k4["KPI-01_sessions"])):
                errors.append("Sai lệch số đếm KPI-01 sessions so với BG4 APPROVED.")
            if "delivered_orders" in rm and not cls.validate_count(rm["delivered_orders"], int(k4["KPI-04_delivered_orders"])):
                errors.append("Sai lệch số đếm KPI-04 delivered_orders so với BG4 APPROVED.")
            if "net_revenue_vnd" in rm and not cls.validate_money_raw(rm["net_revenue_vnd"], float(k4["KPI-05_net_revenue_vnd"])):
                errors.append("Sai lệch giá trị gốc KPI-05 net_revenue_vnd so với BG4 APPROVED.")

        verdict = "PASS" if not errors else "FAIL"
        return {"verdict": verdict, "errors": errors}
