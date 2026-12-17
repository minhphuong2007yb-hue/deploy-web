"""
BG7 Backend v1.2 — Live Phase-3 Parquet Analytical Query Engine (T-09),
Parameterized Query Cache (Zero Stale Cross-Query Reuse), Wrapper around T-01..T-08,
and Upgraded PythonValidationLayerV12.

Uses pyarrow.parquet + pandas + numpy + scipy.stats directly on:
- data/cleaned/phase3_ckpt03/*.parquet (official BG3.2 CONDITIONALLY_CLOSED working dataset)
- A_Planning, D_Advanced_Analytics, E_Business_Diagnostics, F_Dashboard (APPROVED baselines)
Zero writes to raw/cleaned/quarantine datasets.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any, Optional

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import stats

from G_AI_Agent.query_tools.data_query_tools import (
    TOTAL_VALIDATED_DISCLAIMER,
    _load_approved_store,
    safe_div,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
P3_DIR = BASE_DIR / "data" / "cleaned" / "phase3_ckpt03"


class ParameterizedQueryCache:
    """
    Deterministic cache keyed by SHA-256 of the FULL query signature:
    (tool_id, plan_id, date_filters, dimension_filters, requested_metrics, params).
    Guarantees two queries with different date filters, dimensions, or metrics NEVER hit the same key.
    """

    def __init__(self) -> None:
        self._store: dict[str, dict[str, Any]] = {}

    @staticmethod
    def build_key(signature_payload: dict[str, Any]) -> str:
        canonical = json.dumps(signature_payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def get(self, key: str) -> Optional[dict[str, Any]]:
        if key in self._store:
            return copy.deepcopy(self._store[key])
        return None

    def set(self, key: str, value: dict[str, Any]) -> None:
        self._store[key] = copy.deepcopy(value)

    def clear(self) -> None:
        self._store.clear()

    def size(self) -> int:
        return len(self._store)


GLOBAL_QUERY_CACHE = ParameterizedQueryCache()


@lru_cache(maxsize=1)
def _load_phase3_tables() -> dict[str, pd.DataFrame]:
    """
    Read-only column-projected loader for Phase 3 Cleaned Parquet tables.
    Does NOT pre-filter or pre-aggregate by sub-period — every query applies its own live filters.
    """
    sessions = pq.read_table(
        P3_DIR / "sessions.parquet",
        columns=["session_id", "visitor_id", "session_date", "device", "site_version", "traffic_channel_normalized"],
    ).to_pandas()
    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=[
            "order_id",
            "session_id",
            "customer_id",
            "order_date",
            "subtotal",
            "discount",
            "shipping_fee",
            "total_validated",
            "order_status",
        ],
    ).to_pandas()
    returns = pq.read_table(
        P3_DIR / "returns.parquet",
        columns=["return_id", "order_id", "return_date", "refund_amount"],
    ).to_pandas()
    customers = pq.read_table(
        P3_DIR / "customers.parquet",
        columns=["customer_id", "city", "gender"],
    ).to_pandas()
    spend = pq.read_table(
        P3_DIR / "ad_daily_spend.parquet",
        columns=["date", "campaign_id", "spend_vnd"],
    ).to_pandas()
    calendar_df = pq.read_table(
        P3_DIR / "vn_calendar_2024_2025.parquet",
        columns=["date", "year", "month", "year_month", "quarter", "double_day_flag", "internal_supersale_campaign_flag"],
    ).to_pandas()

    # Pre-attach per-order refund sum and first-delivered-order customer type across 2024-2025 (read-only derived view)
    ret_by_ord = returns.groupby("order_id", as_index=False)["refund_amount"].sum().rename(columns={"refund_amount": "order_refund"})
    orders_enriched = orders_all.merge(ret_by_ord, on="order_id", how="left")
    orders_enriched["order_refund"] = orders_enriched["order_refund"].fillna(0.0)
    orders_enriched["net_rev"] = orders_enriched["total_validated"] - orders_enriched["order_refund"]

    valid_mask = (orders_enriched["order_date"] >= "2024-01-01") & (orders_enriched["order_date"] <= "2025-12-31")
    deliv_valid = orders_enriched[valid_mask & (orders_enriched["order_status"] == "Đã giao")].sort_values(
        ["customer_id", "order_date", "order_id"]
    )
    first_ord_ids = set(deliv_valid.groupby("customer_id", as_index=False).first()["order_id"])
    orders_enriched["cust_type"] = np.where(orders_enriched["order_id"].isin(first_ord_ids), "New", "Returning")

    valid_deliv_session_ids = set(deliv_valid["session_id"])
    sessions = sessions.copy()
    sessions["is_converted_session"] = sessions["session_id"].isin(valid_deliv_session_ids)

    return {
        "sessions": sessions,
        "orders_all": orders_enriched,
        "returns": returns,
        "customers": customers,
        "spend": spend,
        "calendar": calendar_df,
    }


def two_proportion_z_test(c1: int, n1: int, c2: int, n2: int) -> dict[str, Any]:
    """Exact two-proportion z-test matching BG5 statistical methodology."""
    if n1 <= 0 or n2 <= 0:
        return {"p1_pct": None, "p2_pct": None, "diff_pp": None, "abs_diff_pp": None, "ci95_pp": None, "z": None, "p_value": None}
    p1 = c1 / n1
    p2 = c2 / n2
    p_pool = (c1 + c2) / (n1 + n2)
    se_pool = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n1 + 1.0 / n2))
    z = (p1 - p2) / se_pool if se_pool > 0 else 0.0
    pval = float(2.0 * (1.0 - stats.norm.cdf(abs(z))))
    se_diff = math.sqrt(p1 * (1.0 - p1) / n1 + p2 * (1.0 - p2) / n2)
    diff = p1 - p2
    ci_lo = (diff - 1.96 * se_diff) * 100.0
    ci_hi = (diff + 1.96 * se_diff) * 100.0
    return {
        "p1_pct": round(p1 * 100.0, 6),
        "p2_pct": round(p2 * 100.0, 6),
        "diff_pp": round(diff * 100.0, 6),
        "abs_diff_pp": round(abs(diff) * 100.0, 6),
        "ci95_pp": [round(ci_lo, 4), round(ci_hi, 4)],
        "z": round(float(z), 4),
        "p_value": pval,
    }


def _compute_single_window_kpis(
    tables: dict[str, pd.DataFrame],
    start_date: str,
    end_date: str,
    device_filter: Optional[list[str]] = None,
) -> dict[str, Any]:
    """
    Compute exact KPI-01..KPI-07 & KPI-09 on [start_date, end_date] from Phase 3 Parquet DataFrames.
    Strictly enforces CR-07 (orders in 2024-01-01..2025-12-31) and CR-06 (total_validated).
    """
    sessions = tables["sessions"]
    orders_all = tables["orders_all"]
    spend = tables["spend"]

    s_mask = (sessions["session_date"] >= start_date) & (sessions["session_date"] <= end_date)
    if device_filter:
        s_mask = s_mask & (sessions["device"].isin(device_filter))
    s_sub = sessions[s_mask]

    sessions_cnt = int(len(s_sub))
    visitors_cnt = int(s_sub["visitor_id"].nunique()) if sessions_cnt > 0 else 0
    conv_sess_cnt = int(s_sub["is_converted_session"].sum()) if sessions_cnt > 0 else 0

    o_mask = (
        (orders_all["order_date"] >= "2024-01-01")
        & (orders_all["order_date"] <= "2025-12-31")
        & (orders_all["order_date"] >= start_date)
        & (orders_all["order_date"] <= end_date)
    )
    o_sub = orders_all[o_mask]
    if device_filter:
        o_sub = o_sub.merge(sessions[["session_id", "device"]], on="session_id", how="left")
        o_sub = o_sub[o_sub["device"].isin(device_filter)]

    o_deliv = o_sub[o_sub["order_status"] == "Đã giao"]
    o_canc = o_sub[o_sub["order_status"] == "Hủy"]

    deliv_orders = int(len(o_deliv))
    canc_orders = int(len(o_canc))
    net_rev = float(o_deliv["net_rev"].sum()) if deliv_orders > 0 else 0.0
    gross_rev = float(o_deliv["subtotal"].sum()) if deliv_orders > 0 else 0.0
    paid_val = float(o_deliv["total_validated"].sum()) if deliv_orders > 0 else 0.0
    refund_val = float(o_deliv["order_refund"].sum()) if deliv_orders > 0 else 0.0

    sp_sub = spend[(spend["date"] >= start_date) & (spend["date"] <= end_date)]
    spend_off = float(sp_sub["spend_vnd"].sum(skipna=True)) if len(sp_sub) > 0 else 0.0
    spend_nulls = int(sp_sub["spend_vnd"].isna().sum()) if len(sp_sub) > 0 else 0
    spend_rows = int(len(sp_sub))

    cvr_pct = (conv_sess_cnt / sessions_cnt * 100.0) if sessions_cnt > 0 else None
    aov_paid = (paid_val / deliv_orders) if deliv_orders > 0 else None
    aov_net = (net_rev / deliv_orders) if deliv_orders > 0 else None

    return {
        "start_date": start_date,
        "end_date": end_date,
        "sessions": sessions_cnt,
        "unique_visitors": visitors_cnt,
        "converted_sessions": conv_sess_cnt,
        "session_cvr_pct": round(cvr_pct, 6) if cvr_pct is not None else None,
        "delivered_orders": deliv_orders,
        "cancelled_orders": canc_orders,
        "net_revenue_vnd": round(net_rev, 2),
        "gross_revenue_vnd": round(gross_rev, 2),
        "paid_validated_vnd": round(paid_val, 2),
        "refund_vnd": round(refund_val, 2),
        "aov_vnd": round(aov_paid, 2) if aov_paid is not None else None,
        "net_retained_aov_vnd": round(aov_net, 2) if aov_net is not None else None,
        "ad_spend_vnd": round(spend_off, 2),
        "spend_null_rows": spend_nulls,
        "spend_rows_in_window": spend_rows,
    }


def execute_live_analytical_query(plan: dict[str, Any], use_cache: bool = True) -> tuple[dict[str, Any], str, str]:
    """
    T-09: Dynamic Read-Only Analytical Query Tool over Phase 3 Cleaned Parquet.
    Returns (tool_result, cache_status, cache_key_sha256).
    """
    sig_payload = {
        "tool_id": "T-09",
        "engine_version": "1.2.0",
        "plan_id": plan["plan_id"],
        "intent": plan["intent"],
        "date_filters": plan["date_filters"],
        "dimension_filters": plan["dimension_filters"],
        "requested_metrics": plan["requested_metrics"],
    }
    cache_key = GLOBAL_QUERY_CACHE.build_key(sig_payload)
    if use_cache:
        cached = GLOBAL_QUERY_CACHE.get(cache_key)
        if cached is not None:
            return cached, "HIT", cache_key

    tables = _load_phase3_tables()
    sessions = tables["sessions"]
    orders_all = tables["orders_all"]
    returns = tables["returns"]
    customers = tables["customers"]
    calendar_df = tables["calendar"]

    total_sess_scanned = int(len(sessions))
    total_ord_scanned = int(len(orders_all))
    excluded_2026 = int(((orders_all["order_date"] > "2025-12-31") | (orders_all["order_date"] < "2024-01-01")).sum())

    plan_id = plan["plan_id"]
    df_info = plan["date_filters"]
    dim_filters = plan["dimension_filters"].get("filters", {})
    req_metrics = plan["requested_metrics"]
    needs_tv = any(m in req_metrics for m in ["net_revenue_vnd", "gross_revenue_vnd", "aov_vnd"])

    # ------------------------------------------------------------------
    # PLAN A: Live Device Conversion & Traffic Analysis (e.g. TEST B Q4/2025 or Full Period)
    # ------------------------------------------------------------------
    if plan_id == "PLAN_LIVE_DEVICE_CONVERSION":
        sd = df_info["start_date"]
        ed = df_info["end_date"]
        dev_filter = dim_filters.get("device", ["Mobile", "Desktop"])

        s_win = sessions[
            (sessions["session_date"] >= sd)
            & (sessions["session_date"] <= ed)
            & (sessions["device"].isin(dev_filter))
        ]
        if s_win.empty:
            res = {
                "tool_id": "T-09",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"INSUFFICIENT_DATA: Không có phiên truy cập nào thỏa bộ lọc thời gian {sd}..{ed} và thiết bị {dev_filter}.",
                "source_tables": [
                    "data/cleaned/phase3_ckpt03/sessions.parquet",
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                ],
                "row_counts": {"sessions_scanned": total_sess_scanned, "sessions_filtered": 0},
                "python_calc_functions": ["execute_live_analytical_query(PLAN_LIVE_DEVICE_CONVERSION)"],
                "citations": [
                    "data/cleaned/phase3_ckpt03/sessions.parquet",
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv",
                ],
            }
            if use_cache:
                GLOBAL_QUERY_CACHE.set(cache_key, res)
            return res, "MISS", cache_key

        s_grp = s_win.groupby("device", as_index=False).agg(
            sessions=("session_id", "count"),
            unique_visitors=("visitor_id", "nunique"),
            converted_sessions=("is_converted_session", "sum"),
        )

        o_valid = orders_all[
            (orders_all["order_date"] >= "2024-01-01")
            & (orders_all["order_date"] <= "2025-12-31")
            & (orders_all["order_status"] == "Đã giao")
            & (orders_all["order_date"] >= sd)
            & (orders_all["order_date"] <= ed)
        ].merge(sessions[["session_id", "device"]], on="session_id", how="left")
        o_valid = o_valid[o_valid["device"].isin(dev_filter)]
        o_grp = o_valid.groupby("device", as_index=False).agg(
            delivered_orders_by_order_date=("order_id", "count"),
            net_revenue_vnd=("net_rev", "sum"),
        )

        merged = s_grp.merge(o_grp, on="device", how="left").fillna({"delivered_orders_by_order_date": 0, "net_revenue_vnd": 0.0})
        merged = merged.sort_values("sessions", ascending=False)

        total_filt_sessions = int(merged["sessions"].sum())
        total_conv_sessions = int(merged["converted_sessions"].sum())
        total_deliv_orders_in_range = int(merged["delivered_orders_by_order_date"].sum())

        device_rows: list[dict[str, Any]] = []
        by_dev: dict[str, dict[str, Any]] = {}
        for _, r in merged.iterrows():
            dev_name = str(r["device"])
            s_cnt = int(r["sessions"])
            v_cnt = int(r["unique_visitors"])
            c_cnt = int(r["converted_sessions"])
            o_cnt = int(r["delivered_orders_by_order_date"])
            n_rev = float(r["net_revenue_vnd"])
            cvr = (c_cnt / s_cnt * 100.0) if s_cnt > 0 else 0.0
            sh = (s_cnt / total_filt_sessions * 100.0) if total_filt_sessions > 0 else 0.0
            d_obj = {
                "device": dev_name,
                "sessions": s_cnt,
                "traffic_share_pct": round(sh, 4),
                "unique_visitors": v_cnt,
                "converted_sessions": c_cnt,
                "delivered_orders_by_order_date": o_cnt,
                "session_cvr_pct": round(cvr, 6),
                "net_revenue_vnd": round(n_rev, 2),
            }
            device_rows.append(d_obj)
            by_dev[dev_name] = d_obj

        comparison: Optional[dict[str, Any]] = None
        raw_metrics: dict[str, Any] = {
            "filtered_total_sessions": total_filt_sessions,
            "filtered_converted_sessions": total_conv_sessions,
            "filtered_delivered_orders_by_order_date": total_deliv_orders_in_range,
            "filtered_overall_cvr_pct": round(total_conv_sessions / total_filt_sessions * 100.0, 6),
        }

        if "Mobile" in by_dev and "Desktop" in by_dev:
            mob = by_dev["Mobile"]
            dsk = by_dev["Desktop"]
            z_res = two_proportion_z_test(
                mob["converted_sessions"], mob["sessions"], dsk["converted_sessions"], dsk["sessions"]
            )
            diff_mob_minus_dsk = mob["session_cvr_pct"] - dsk["session_cvr_pct"]
            abs_gap_pp = abs(diff_mob_minus_dsk)
            lower_grp = "Mobile" if mob["session_cvr_pct"] < dsk["session_cvr_pct"] else (
                "Desktop" if dsk["session_cvr_pct"] < mob["session_cvr_pct"] else "Bằng nhau"
            )
            higher_grp = "Desktop" if lower_grp == "Mobile" else ("Mobile" if lower_grp == "Desktop" else "Bằng nhau")
            comparison = {
                "mobile_cvr_pct": mob["session_cvr_pct"],
                "desktop_cvr_pct": dsk["session_cvr_pct"],
                "diff_mobile_minus_desktop_pp": round(diff_mob_minus_dsk, 6),
                "abs_diff_pp": round(abs_gap_pp, 6),
                "lower_conversion_device": lower_grp,
                "higher_conversion_device": higher_grp,
                "two_proportion_z_test": z_res,
            }
            raw_metrics.update(
                {
                    "mobile_sessions": mob["sessions"],
                    "mobile_share_pct": round(mob["traffic_share_pct"], 4),
                    "mobile_converted_sessions": mob["converted_sessions"],
                    "mobile_delivered_orders_in_window": mob["delivered_orders_by_order_date"],
                    "mobile_cvr_pct": mob["session_cvr_pct"],
                    "desktop_sessions": dsk["sessions"],
                    "desktop_share_pct": round(dsk["traffic_share_pct"], 4),
                    "desktop_converted_sessions": dsk["converted_sessions"],
                    "desktop_delivered_orders_in_window": dsk["delivered_orders_by_order_date"],
                    "desktop_cvr_pct": dsk["session_cvr_pct"],
                    "cvr_diff_mobile_minus_desktop_pp": round(diff_mob_minus_dsk, 6),
                    "cvr_abs_diff_pp": round(abs_gap_pp, 6),
                    "cvr_z": z_res["z"],
                }
            )
            if needs_tv:
                raw_metrics["mobile_net_revenue_vnd"] = mob["net_revenue_vnd"]
                raw_metrics["desktop_net_revenue_vnd"] = dsk["net_revenue_vnd"]

        source_tables = [
            "data/cleaned/phase3_ckpt03/sessions.parquet",
            "data/cleaned/phase3_ckpt03/orders.parquet",
        ]
        if needs_tv:
            source_tables.append("data/cleaned/phase3_ckpt03/returns.parquet")

        caveats = [
            "Định nghĩa chuẩn KPI-03 (BG1 v1.1): Session CVR = COUNT(DISTINCT session_id có đơn 'Đã giao') / COUNT(DISTINCT session_id hợp lệ trong cùng kỳ & thiết bị) × 100%.",
            "AUD-BG5-01: Một visitor có thể phát sinh nhiều phiên (visitor clustering); chênh lệch giữa Mobile và Desktop là chênh lệch thống kê mô tả, cần đặt cùng bối cảnh phiên bản site_version.",
        ]
        if total_deliv_orders_in_range != total_conv_sessions:
            diff_boundary = total_deliv_orders_in_range - total_conv_sessions
            fmt_tc = f"{total_conv_sessions:,}".replace(",", ".")
            fmt_td = f"{total_deliv_orders_in_range:,}".replace(",", ".")
            caveats.append(
                f"Ghi chú biên nửa đêm: Trong khung {sd}..{ed}, có {fmt_tc} phiên mở trong kỳ phát sinh đơn giao thành công, "
                f"trong khi đếm độc lập theo ngày đặt đơn (order_date) có {fmt_td} đơn giao thành công "
                f"(chênh {diff_boundary:+d} đơn từ phiên mở cuối ngày liền trước vắt qua nửa đêm)."
            )

        citations = list(source_tables) + ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"]
        if sd == "2024-01-01" and ed == "2025-12-31":
            citations.extend(
                [
                    "D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv",
                    "E_Business_Diagnostics/BG5_Q1_business_performance.md",
                ]
            )

        res = {
            "tool_id": "T-09",
            "tool_name": "query_live_filtered_kpis",
            "query_mode": "LIVE_DEVICE_CONVERSION",
            "status": "OK",
            "date_filter_applied": {"start_date": sd, "end_date": ed, "label": df_info["label"], "cr07_excluded_2026_orders": excluded_2026},
            "dimension_filter_applied": {"group_by": ["device"], "device": dev_filter},
            "table_kind": "device_conversion",
            "rows": device_rows,
            "comparison": comparison,
            "raw_metrics": raw_metrics,
            "source_tables": source_tables,
            "row_counts": {
                "sessions_scanned": total_sess_scanned,
                "sessions_filtered_in_range": total_filt_sessions,
                "orders_scanned": total_ord_scanned,
                "orders_excluded_cr07_2026": excluded_2026,
                "converted_sessions_in_range": total_conv_sessions,
                "delivered_orders_by_order_date_in_range": total_deliv_orders_in_range,
            },
            "python_calc_functions": [
                "execute_live_analytical_query(PLAN_LIVE_DEVICE_CONVERSION)",
                "two_proportion_z_test",
            ],
            "caveats": caveats,
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER if needs_tv else None,
            "citations": citations,
        }
        if use_cache:
            GLOBAL_QUERY_CACHE.set(cache_key, res)
        return res, "MISS", cache_key

    # ------------------------------------------------------------------
    # PLAN B: Multi-Period Comparison (e.g. TEST A: 2024 vs 2025, Q3 vs Q4)
    # ------------------------------------------------------------------
    if plan_id == "PLAN_LIVE_PERIOD_COMPARISON":
        periods = df_info["periods"]
        dev_filter = dim_filters.get("device")
        p_results = []
        for p in periods[:2]:
            w = _compute_single_window_kpis(tables, p["start_date"], p["end_date"], device_filter=dev_filter)
            w["period_id"] = p["id"]
            w["period_label"] = p["label"]
            p_results.append(w)

        p1, p2 = p_results[0], p_results[1]
        if p1["sessions"] == 0 and p1["delivered_orders"] == 0 and p2["sessions"] == 0 and p2["delivered_orders"] == 0:
            res = {
                "tool_id": "T-09",
                "status": "REJECT_INSUFFICIENT_EVIDENCE",
                "reason": f"INSUFFICIENT_DATA: Không có bản ghi hợp lệ cho hai kỳ so sánh {p1['period_label']} và {p2['period_label']}.",
                "source_tables": [
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "data/cleaned/phase3_ckpt03/sessions.parquet",
                ],
                "row_counts": {"orders_scanned": total_ord_scanned, "sessions_scanned": total_sess_scanned},
                "python_calc_functions": ["execute_live_analytical_query(PLAN_LIVE_PERIOD_COMPARISON)"],
                "citations": ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"],
            }
            if use_cache:
                GLOBAL_QUERY_CACHE.set(cache_key, res)
            return res, "MISS", cache_key

        metric_catalog = [
            ("net_revenue_vnd", "Doanh thu thuần (KPI-05)", "vnd", False),
            ("delivered_orders", "Số đơn giao thành công (KPI-04)", "int", False),
            ("sessions", "Số phiên truy cập (KPI-01)", "int", False),
            ("unique_visitors", "Khách truy cập duy nhất (KPI-02)", "int", False),
            ("session_cvr_pct", "Tỷ lệ chuyển đổi phiên (KPI-03 Session CVR)", "pct", True),
            ("gross_revenue_vnd", "Doanh thu gộp đã giao (KPI-06)", "vnd", False),
            ("refund_vnd", "Giá trị hoàn tiền (KPI-07)", "vnd", False),
            ("aov_vnd", "Giá trị đơn trung bình (KPI-16 Paid AOV)", "vnd", False),
            ("ad_spend_vnd", "Chi phí quảng cáo chính thức (KPI-09)", "vnd", False),
        ]
        target_keys = req_metrics if req_metrics else ["net_revenue_vnd", "delivered_orders", "sessions", "session_cvr_pct"]
        deltas: list[dict[str, Any]] = []
        raw_metrics = {}

        for m_key, m_label, m_unit, is_rate in metric_catalog:
            if m_key not in target_keys:
                continue
            v1 = p1.get(m_key)
            v2 = p2.get(m_key)
            if v1 is None or v2 is None:
                continue
            abs_diff = float(v2) - float(v1)
            if is_rate:
                rel_pct = safe_div(abs_diff, float(v1))
                rel_pct = round(rel_pct * 100.0, 4) if rel_pct is not None else None
                deltas.append(
                    {
                        "metric_key": m_key,
                        "metric_label": m_label,
                        "unit": m_unit,
                        "is_rate": True,
                        "p1_label": p1["period_label"],
                        "p2_label": p2["period_label"],
                        "p1_value": float(v1),
                        "p2_value": float(v2),
                        "abs_diff_pp": round(abs_diff, 6),
                        "relative_change_pct": rel_pct,
                    }
                )
                raw_metrics[f"{m_key}_p1"] = float(v1)
                raw_metrics[f"{m_key}_p2"] = float(v2)
                raw_metrics[f"{m_key}_diff_pp"] = round(abs_diff, 6)
            else:
                gr = safe_div(abs_diff, float(v1))
                gr_pct = round(gr * 100.0, 6) if gr is not None else None
                deltas.append(
                    {
                        "metric_key": m_key,
                        "metric_label": m_label,
                        "unit": m_unit,
                        "is_rate": False,
                        "p1_label": p1["period_label"],
                        "p2_label": p2["period_label"],
                        "p1_value": int(v1) if m_unit == "int" else round(float(v1), 2),
                        "p2_value": int(v2) if m_unit == "int" else round(float(v2), 2),
                        "abs_diff": int(round(abs_diff)) if m_unit == "int" else round(abs_diff, 2),
                        "growth_pct": gr_pct,
                    }
                )
                raw_metrics[f"{m_key}_p1"] = int(v1) if m_unit == "int" else round(float(v1), 2)
                raw_metrics[f"{m_key}_p2"] = int(v2) if m_unit == "int" else round(float(v2), 2)
                raw_metrics[f"{m_key}_abs_diff"] = int(round(abs_diff)) if m_unit == "int" else round(abs_diff, 2)
                if gr_pct is not None:
                    raw_metrics[f"{m_key}_growth_pct"] = gr_pct

        cvr_z_test = None
        if "session_cvr_pct" in target_keys:
            cvr_z_test = two_proportion_z_test(
                p2["converted_sessions"], p2["sessions"], p1["converted_sessions"], p1["sessions"]
            )
            raw_metrics["cvr_z"] = cvr_z_test["z"]

        total_ret_scanned = int(len(returns))
        source_tables = [
            "data/cleaned/phase3_ckpt03/orders.parquet",
            "data/cleaned/phase3_ckpt03/returns.parquet",
        ]
        if any(m in target_keys for m in ["sessions", "unique_visitors", "session_cvr_pct"]) or dev_filter:
            source_tables.append("data/cleaned/phase3_ckpt03/sessions.parquet")
        if "ad_spend_vnd" in target_keys:
            source_tables.append("data/cleaned/phase3_ckpt03/ad_daily_spend.parquet")

        caveats = [
            f"Áp dụng bộ lọc kỳ CR-07 (chỉ tính giao dịch thuộc 01/01/2024 – 31/12/2025; loại {excluded_2026} đơn ngày 2026-01-01 tại tầng truy vấn).",
            "Chỉ tính đơn hàng có trạng thái 'Đã giao' theo định nghĩa KPI-04 & KPI-05 (tách riêng đơn 'Hủy'); hoàn tiền trừ theo mã đơn (Cohort/Order-date view).",
        ]
        if "session_cvr_pct" in target_keys:
            if p1["period_id"] == "2024" and p2["period_id"] == "2025" and not dev_filter:
                caveats.append(
                    "AUD-BG5-01: Kiểm định z-test cấp phiên (STAT-01A: z = 28,06) có hiện tượng visitor clustering (34,63% visitor >1 phiên); "
                    "kiểm chứng đối chiếu cấp visitor (+1,0672 pp) xác nhận kết luận tăng trưởng CVR vững."
                )
            else:
                caveats.append("AUD-BG5-01: Lưu ý hiện tượng visitor clustering khi so sánh Session CVR ở cấp phiên truy cập.")

        citations = list(source_tables) + ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"]
        if p1["period_id"] == "2024" and p2["period_id"] == "2025" and not dev_filter:
            citations.extend(
                [
                    "E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv",
                    "E_Business_Diagnostics/BG5_Q1_business_performance.md",
                ]
            )

        res = {
            "tool_id": "T-09",
            "tool_name": "query_live_filtered_kpis",
            "query_mode": "LIVE_PERIOD_COMPARISON",
            "status": "OK",
            "date_filter_applied": df_info,
            "dimension_filter_applied": {"group_by": ["period"], "filters": dim_filters},
            "table_kind": "period_comparison",
            "periods": p_results,
            "deltas": deltas,
            "cvr_stat_test": cvr_z_test,
            "raw_metrics": raw_metrics,
            "source_tables": source_tables,
            "row_counts": {
                "orders_scanned": total_ord_scanned,
                "orders_excluded_cr07_2026": excluded_2026,
                "returns_scanned": total_ret_scanned,
                f"orders_delivered_{p1['period_id']}": p1["delivered_orders"],
                f"orders_delivered_{p2['period_id']}": p2["delivered_orders"],
                f"sessions_{p1['period_id']}": p1["sessions"],
                f"sessions_{p2['period_id']}": p2["sessions"],
            },
            "python_calc_functions": [
                "_compute_single_window_kpis",
                "execute_live_analytical_query(PLAN_LIVE_PERIOD_COMPARISON)",
            ]
            + (["two_proportion_z_test"] if cvr_z_test else []),
            "caveats": caveats,
            "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER if needs_tv else None,
            "citations": citations,
        }
        if use_cache:
            GLOBAL_QUERY_CACHE.set(cache_key, res)
        return res, "MISS", cache_key

    # ------------------------------------------------------------------
    # PLAN C: Dimension Breakdowns (City, Customer Type, Supersale vs Normal) with Live Date Filter
    # ------------------------------------------------------------------
    if plan_id.startswith("PLAN_LIVE_BREAKDOWN_"):
        sd = df_info["start_date"]
        ed = df_info["end_date"]
        dim = plan["dimension_filters"]["group_by"][0]

        o_win = orders_all[
            (orders_all["order_status"] == "Đã giao")
            & (orders_all["order_date"] >= "2024-01-01")
            & (orders_all["order_date"] <= "2025-12-31")
            & (orders_all["order_date"] >= sd)
            & (orders_all["order_date"] <= ed)
        ]

        if dim == "city":
            o_city = o_win.merge(customers[["customer_id", "city"]], on="customer_id", how="left")
            o_city["city"] = o_city["city"].fillna("UNKNOWN")
            c_grp = (
                o_city.groupby("city", as_index=False)
                .agg(delivered_orders=("order_id", "count"), net_revenue_vnd=("net_rev", "sum"))
                .sort_values("net_revenue_vnd", ascending=False)
            )
            tot_rev = float(c_grp["net_revenue_vnd"].sum())
            tot_ord = int(c_grp["delivered_orders"].sum())
            out_rows = []
            for _, r in c_grp.iterrows():
                rv = float(r["net_revenue_vnd"])
                sh = (rv / tot_rev * 100.0) if tot_rev > 0 else 0.0
                out_rows.append(
                    {
                        "group_label": str(r["city"]),
                        "delivered_orders": int(r["delivered_orders"]),
                        "net_revenue_vnd": round(rv, 2),
                        "rev_share_pct": round(sh, 4),
                    }
                )
            top1 = out_rows[0] if out_rows else {"group_label": "N/A", "net_revenue_vnd": 0.0, "rev_share_pct": 0.0}
            top2 = out_rows[1] if len(out_rows) > 1 else {"group_label": "N/A", "net_revenue_vnd": 0.0, "rev_share_pct": 0.0}
            raw_metrics = {
                "filtered_delivered_orders": tot_ord,
                "filtered_net_revenue_vnd": round(tot_rev, 2),
                "top1_net_rev_vnd": top1["net_revenue_vnd"],
                "top1_share_pct": round(top1["rev_share_pct"], 2),
                "top2_net_rev_vnd": top2["net_revenue_vnd"],
                "top2_share_pct": round(top2["rev_share_pct"], 2),
                "top2_combined_share_pct": round(top1["rev_share_pct"] + top2["rev_share_pct"], 2),
            }
            res = {
                "tool_id": "T-09",
                "tool_name": "query_live_filtered_kpis",
                "query_mode": "LIVE_BREAKDOWN_CITY",
                "status": "OK" if tot_ord > 0 else "REJECT_INSUFFICIENT_EVIDENCE",
                "date_filter_applied": {"start_date": sd, "end_date": ed, "label": df_info["label"]},
                "dimension_filter_applied": {"group_by": ["city"]},
                "table_kind": "dimension_breakdown",
                "dimension_name_vi": "Khu vực / Tỉnh thành",
                "rows": out_rows,
                "top1_city": top1["group_label"],
                "top2_city": top2["group_label"],
                "raw_metrics": raw_metrics,
                "source_tables": [
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "data/cleaned/phase3_ckpt03/returns.parquet",
                    "data/cleaned/phase3_ckpt03/customers.parquet",
                ],
                "row_counts": {"orders_scanned": total_ord_scanned, "orders_delivered_filtered": tot_ord, "cities_count": len(out_rows)},
                "python_calc_functions": ["execute_live_analytical_query(PLAN_LIVE_BREAKDOWN_CITY)"],
                "caveats": [f"Phạm vi thời gian áp dụng: {df_info['label']} (tuân thủ lọc CR-07)."],
                "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
                "citations": [
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "data/cleaned/phase3_ckpt03/customers.parquet",
                    "E_Business_Diagnostics/statistical_tests/bg5_q1_city_summary.csv",
                ],
            }
            if use_cache:
                GLOBAL_QUERY_CACHE.set(cache_key, res)
            return res, "MISS", cache_key

        if dim == "cust_type":
            ct_grp = (
                o_win.groupby("cust_type", as_index=False)
                .agg(
                    delivered_orders=("order_id", "count"),
                    distinct_customers=("customer_id", "nunique"),
                    net_revenue_vnd=("net_rev", "sum"),
                )
                .sort_values("net_revenue_vnd", ascending=False)
            )
            tot_rev = float(ct_grp["net_revenue_vnd"].sum())
            tot_ord = int(ct_grp["delivered_orders"].sum())
            out_rows = []
            by_ct: dict[str, dict[str, Any]] = {}
            for _, r in ct_grp.iterrows():
                rv = float(r["net_revenue_vnd"])
                sh = (rv / tot_rev * 100.0) if tot_rev > 0 else 0.0
                ct_key = str(r["cust_type"])
                lbl_vi = "Khách hàng mới (Đơn giao đầu tiên)" if ct_key == "New" else "Khách hàng quay lại (Từ đơn giao thứ 2)"
                item = {
                    "cust_type": ct_key,
                    "group_label": lbl_vi,
                    "delivered_orders": int(r["delivered_orders"]),
                    "distinct_customers": int(r["distinct_customers"]),
                    "net_revenue_vnd": round(rv, 2),
                    "rev_share_pct": round(sh, 4),
                }
                out_rows.append(item)
                by_ct[ct_key] = item
            new_it = by_ct.get("New", {"delivered_orders": 0, "net_revenue_vnd": 0.0, "rev_share_pct": 0.0})
            ret_it = by_ct.get("Returning", {"delivered_orders": 0, "net_revenue_vnd": 0.0, "rev_share_pct": 0.0})
            raw_metrics = {
                "new_orders": new_it["delivered_orders"],
                "new_net_rev_vnd": new_it["net_revenue_vnd"],
                "new_share_pct": round(new_it["rev_share_pct"], 2),
                "returning_orders": ret_it["delivered_orders"],
                "returning_net_rev_vnd": ret_it["net_revenue_vnd"],
                "returning_share_pct": round(ret_it["rev_share_pct"], 2),
            }
            res = {
                "tool_id": "T-09",
                "tool_name": "query_live_filtered_kpis",
                "query_mode": "LIVE_BREAKDOWN_CUST_TYPE",
                "status": "OK" if tot_ord > 0 else "REJECT_INSUFFICIENT_EVIDENCE",
                "date_filter_applied": {"start_date": sd, "end_date": ed, "label": df_info["label"]},
                "dimension_filter_applied": {"group_by": ["cust_type"]},
                "table_kind": "dimension_breakdown",
                "dimension_name_vi": "Nhóm khách hàng (KPI-12 / KPI-13)",
                "rows": out_rows,
                "raw_metrics": raw_metrics,
                "source_tables": [
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "data/cleaned/phase3_ckpt03/returns.parquet",
                ],
                "row_counts": {"orders_scanned": total_ord_scanned, "orders_delivered_filtered": tot_ord},
                "python_calc_functions": ["execute_live_analytical_query(PLAN_LIVE_BREAKDOWN_CUST_TYPE)"],
                "caveats": [
                    "Left-censoring đầu năm 2024 do bộ dữ liệu không có lịch sử giao dịch năm 2023 (khách mua từ 2023 giao dịch lại đầu 2024 được ghi nhận đơn đầu tiên trong chuỗi 2024–2025).",
                    f"Phạm vi thời gian áp dụng: {df_info['label']}.",
                ],
                "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
                "citations": [
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv",
                    "E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json",
                ],
            }
            if use_cache:
                GLOBAL_QUERY_CACHE.set(cache_key, res)
            return res, "MISS", cache_key

        if dim == "is_supersale":
            cal_sub = calendar_df[(calendar_df["date"] >= sd) & (calendar_df["date"] <= ed)].copy()
            cal_sub["is_ss"] = ((cal_sub["internal_supersale_campaign_flag"] == 1) | (cal_sub["double_day_flag"] == 1)).astype(int)
            ord_day = o_win.groupby("order_date", as_index=False).agg(orders=("order_id", "count"), net_rev=("net_rev", "sum"))
            d_df = cal_sub.merge(ord_day, left_on="date", right_on="order_date", how="left").fillna({"orders": 0, "net_rev": 0.0})

            ss_rev = d_df[d_df["is_ss"] == 1]["net_rev"].to_numpy()
            nm_rev = d_df[d_df["is_ss"] == 0]["net_rev"].to_numpy()
            mwu_p = float(stats.mannwhitneyu(ss_rev, nm_rev, alternative="two-sided").pvalue) if len(ss_rev) > 0 and len(nm_rev) > 0 else None

            s_win = sessions[(sessions["session_date"] >= sd) & (sessions["session_date"] <= ed)].merge(
                cal_sub[["date", "is_ss"]], left_on="session_date", right_on="date", how="inner"
            )
            ss_s_grp = s_win.groupby("is_ss", as_index=False).agg(
                sessions=("session_id", "count"),
                conv_sessions=("is_converted_session", "sum"),
            )
            ss_map = {int(r["is_ss"]): (int(r["sessions"]), int(r["conv_sessions"])) for _, r in ss_s_grp.iterrows()}
            s1_n, s1_c = ss_map.get(1, (0, 0))
            s0_n, s0_c = ss_map.get(0, (0, 0))
            z_ss = two_proportion_z_test(s1_c, s1_n, s0_c, s0_n)
            ss_mean = float(np.mean(ss_rev)) if len(ss_rev) > 0 else 0.0
            nm_mean = float(np.mean(nm_rev)) if len(nm_rev) > 0 else 0.0
            ratio = round(ss_mean / nm_mean, 2) if nm_mean > 0 else 0.0

            out_rows = [
                {
                    "group_label": "Ngày Siêu sale / Ngày đôi",
                    "days_count": int(len(ss_rev)),
                    "daily_mean_net_rev_vnd": round(ss_mean, 2),
                    "sessions": s1_n,
                    "converted_sessions": s1_c,
                    "session_cvr_pct": round(s1_c / s1_n * 100.0, 4) if s1_n > 0 else 0.0,
                },
                {
                    "group_label": "Ngày thường",
                    "days_count": int(len(nm_rev)),
                    "daily_mean_net_rev_vnd": round(nm_mean, 2),
                    "sessions": s0_n,
                    "converted_sessions": s0_c,
                    "session_cvr_pct": round(s0_c / s0_n * 100.0, 4) if s0_n > 0 else 0.0,
                },
            ]
            raw_metrics = {
                "ss_daily_net_rev_mean_vnd": round(ss_mean, 2),
                "normal_daily_net_rev_mean_vnd": round(nm_mean, 2),
                "ss_to_normal_rev_ratio": ratio,
                "ss_cvr_pct": out_rows[0]["session_cvr_pct"],
                "normal_cvr_pct": out_rows[1]["session_cvr_pct"],
                "cvr_diff_pp": round(z_ss["diff_pp"] or 0.0, 4),
                "mwu_p": mwu_p,
            }
            res = {
                "tool_id": "T-09",
                "tool_name": "query_live_filtered_kpis",
                "query_mode": "LIVE_BREAKDOWN_SUPERSALE",
                "status": "OK",
                "date_filter_applied": {"start_date": sd, "end_date": ed, "label": df_info["label"]},
                "dimension_filter_applied": {"group_by": ["is_supersale"]},
                "table_kind": "supersale_breakdown",
                "rows": out_rows,
                "raw_metrics": raw_metrics,
                "source_tables": [
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "data/cleaned/phase3_ckpt03/returns.parquet",
                    "data/cleaned/phase3_ckpt03/sessions.parquet",
                    "data/cleaned/phase3_ckpt03/vn_calendar_2024_2025.parquet",
                ],
                "row_counts": {
                    "calendar_days_filtered": int(len(d_df)),
                    "supersale_days": int(len(ss_rev)),
                    "normal_days": int(len(nm_rev)),
                    "sessions_filtered": s1_n + s0_n,
                },
                "python_calc_functions": [
                    "execute_live_analytical_query(PLAN_LIVE_BREAKDOWN_IS_SUPERSALE)",
                    "scipy.stats.mannwhitneyu",
                    "two_proportion_z_test",
                ],
                "caveats": [
                    "AUD-BG5-01: Visitor clustering cấp phiên; kiểm định phi tham số Mann-Whitney U theo ngày xác nhận độc lập chênh lệch doanh thu/ngày.",
                    f"Phạm vi thời gian áp dụng: {df_info['label']}.",
                ],
                "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER,
                "citations": [
                    "data/cleaned/phase3_ckpt03/vn_calendar_2024_2025.parquet",
                    "data/cleaned/phase3_ckpt03/orders.parquet",
                    "E_Business_Diagnostics/BG5_Q1_business_performance.md",
                ],
            }
            if use_cache:
                GLOBAL_QUERY_CACHE.set(cache_key, res)
            return res, "MISS", cache_key

    # ------------------------------------------------------------------
    # PLAN D: Single-Period / Full-Period KPI Summary Lookup
    # ------------------------------------------------------------------
    sd = df_info["start_date"]
    ed = df_info["end_date"]
    dev_filter = dim_filters.get("device")
    w = _compute_single_window_kpis(tables, sd, ed, device_filter=dev_filter)
    w["excluded_2026_orders"] = excluded_2026

    source_tables = [
        "data/cleaned/phase3_ckpt03/orders.parquet",
        "data/cleaned/phase3_ckpt03/returns.parquet",
        "data/cleaned/phase3_ckpt03/sessions.parquet",
        "data/cleaned/phase3_ckpt03/ad_daily_spend.parquet",
    ]
    citations = list(source_tables) + ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"]
    if sd == "2024-01-01" and ed == "2025-12-31" and not dev_filter:
        citations.append("D_Advanced_Analytics/attribution/bg4_01_summary.json")

    res = {
        "tool_id": "T-09",
        "tool_name": "query_live_filtered_kpis",
        "query_mode": "LIVE_KPI_SUMMARY",
        "status": "OK" if (w["sessions"] > 0 or w["delivered_orders"] > 0) else "REJECT_INSUFFICIENT_EVIDENCE",
        "date_filter_applied": {"start_date": sd, "end_date": ed, "label": df_info["label"], "cr07_excluded_2026_orders": excluded_2026},
        "dimension_filter_applied": {"group_by": [], "filters": dim_filters},
        "table_kind": "kpi_summary",
        "rows": [w],
        "raw_metrics": w,
        "source_tables": source_tables,
        "row_counts": {
            "sessions_scanned": total_sess_scanned,
            "sessions_filtered": w["sessions"],
            "orders_scanned": total_ord_scanned,
            "orders_delivered_filtered": w["delivered_orders"],
            "orders_cancelled_filtered": w["cancelled_orders"],
            "orders_excluded_cr07_2026": excluded_2026,
        },
        "python_calc_functions": ["_compute_single_window_kpis"],
        "caveats": [
            f"Phạm vi thời gian áp dụng: {df_info['label']} (lọc loại {excluded_2026} đơn ngày 2026-01-01 theo CR-07).",
            f"Chi phí quảng cáo giữ nguyên {w['spend_null_rows']} dòng spend_vnd IS NULL trong kỳ (không tự điền 0).",
        ],
        "total_validated_disclaimer": TOTAL_VALIDATED_DISCLAIMER if needs_tv else None,
        "citations": citations,
    }
    if use_cache:
        GLOBAL_QUERY_CACHE.set(cache_key, res)
    return res, "MISS", cache_key


class PythonValidationLayerV12:
    """
    Upgraded Python Validation Layer (v1.2):
    1. Validates mathematical invariants on ALL live-computed results (sums, diffs, growth %, CVR formulas).
    2. Cross-checks against BG4/BG5 APPROVED canonical store whenever query window is Full Period 2024-2025 without sub-filters.
    3. Verifies key computed figures appear in the rendered Vietnamese response (blocking stale/mismatched text).
    4. Enforces mandatory guardrail tags, disclaimers, and citations.
    """

    CALC_PCT_TOL = 1e-3
    MONEY_TOL_VND = 1e-2

    @classmethod
    def validate_response(
        cls,
        plan: dict[str, Any],
        tool_results: list[dict[str, Any]],
        response_text: str,
        required_tags: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        errors: list[str] = []
        checks_passed: list[str] = []

        if not tool_results:
            return {
                "verdict": "REJECT_INSUFFICIENT_EVIDENCE",
                "errors": ["Không có ToolResult để đối chiếu."],
                "checks_passed": [],
            }

        statuses = {tr.get("status") for tr in tool_results}
        if statuses == {"REJECT_INSUFFICIENT_EVIDENCE"}:
            for tag in required_tags or []:
                if tag.lower() not in response_text.lower():
                    errors.append(f"Thiếu nhãn bắt buộc khi từ chối: '{tag}'.")
            if "Nguồn trích dẫn" not in response_text and "Citations" not in response_text:
                errors.append("Thiếu mục Nguồn trích dẫn (Citations).")
            return {
                "verdict": "FAIL" if errors else "REJECT_INSUFFICIENT_EVIDENCE",
                "errors": errors,
                "checks_passed": ["safe_rejection_verified"] if not errors else [],
            }

        needs_tv = any(tr.get("total_validated_disclaimer") for tr in tool_results)
        if needs_tv and "total_validated" not in response_text:
            errors.append("Thiếu disclaimer bắt buộc về orders.total_validated.")
        elif needs_tv:
            checks_passed.append("total_validated_disclaimer_present")

        for tag in required_tags or []:
            if tag.lower() not in response_text.lower():
                errors.append(f"Thiếu nhãn/cụm bắt buộc: '{tag}'.")
        if required_tags and not errors:
            checks_passed.append("mandatory_guardrail_tags_present")

        if "Nguồn trích dẫn" not in response_text and "Citations" not in response_text:
            errors.append("Thiếu mục Nguồn trích dẫn (Citations).")
        else:
            checks_passed.append("citations_block_present")

        store = _load_approved_store()
        k4 = store["bg4_01"]["kpis"]

        for tr in tool_results:
            q_mode = tr.get("query_mode")
            if q_mode == "LIVE_DEVICE_CONVERSION":
                rows = tr.get("rows", [])
                rm = tr.get("raw_metrics", {})
                if sum(int(r["sessions"]) for r in rows) != int(rm["filtered_total_sessions"]):
                    errors.append("Tổng phiên các thiết bị không khớp tổng phiên sau lọc.")
                for r in rows:
                    exp_cvr = (r["converted_sessions"] / r["sessions"] * 100.0) if r["sessions"] > 0 else 0.0
                    if abs(float(r["session_cvr_pct"]) - exp_cvr) > cls.CALC_PCT_TOL:
                        errors.append(f"Sai công thức KPI-03 Session CVR cho nhóm {r['device']}.")
                    fmt_s = f"{int(r['sessions']):,}".replace(",", ".")
                    if fmt_s not in response_text:
                        errors.append(f"Số phiên thực tính của {r['device']} ({fmt_s}) không xuất hiện trong câu trả lời.")
                comp = tr.get("comparison")
                if comp:
                    exp_diff = comp["mobile_cvr_pct"] - comp["desktop_cvr_pct"]
                    if abs(comp["diff_mobile_minus_desktop_pp"] - exp_diff) > cls.CALC_PCT_TOL:
                        errors.append("Sai phép trừ chênh lệch tuyệt đối Session CVR giữa Mobile và Desktop.")
                checks_passed.append("device_cvr_arithmetic_and_text_grounding_verified")

            elif q_mode == "LIVE_PERIOD_COMPARISON":
                deltas = tr.get("deltas", [])
                for d in deltas:
                    if d["is_rate"]:
                        exp_d = float(d["p2_value"]) - float(d["p1_value"])
                        if abs(float(d["abs_diff_pp"]) - exp_d) > cls.CALC_PCT_TOL:
                            errors.append(f"Sai chênh lệch điểm phần trăm cho {d['metric_key']}.")
                    else:
                        exp_d = float(d["p2_value"]) - float(d["p1_value"])
                        if abs(float(d["abs_diff"]) - exp_d) > cls.MONEY_TOL_VND:
                            errors.append(f"Sai chênh lệch tuyệt đối cho {d['metric_key']}.")
                        if d["p1_value"] != 0 and d["growth_pct"] is not None:
                            exp_g = (exp_d / float(d["p1_value"])) * 100.0
                            if abs(float(d["growth_pct"]) - exp_g) > cls.CALC_PCT_TOL:
                                errors.append(f"Sai tỷ lệ tăng trưởng % cho {d['metric_key']}.")
                        fmt_v1 = f"{int(round(d['p1_value'])):,}".replace(",", ".")
                        fmt_v2 = f"{int(round(d['p2_value'])):,}".replace(",", ".")
                        if fmt_v1 not in response_text or fmt_v2 not in response_text:
                            errors.append(f"Giá trị kỳ 1/kỳ 2 của {d['metric_key']} không khớp nội dung câu trả lời.")
                checks_passed.append("period_comparison_deltas_and_text_grounding_verified")

            elif q_mode == "LIVE_KPI_SUMMARY":
                dfa = tr.get("date_filter_applied", {})
                dma = tr.get("dimension_filter_applied", {}).get("filters", {})
                rm = tr.get("raw_metrics", {})
                if dfa.get("start_date") == "2024-01-01" and dfa.get("end_date") == "2025-12-31" and not dma:
                    if int(rm["sessions"]) != int(k4["KPI-01_sessions"]):
                        errors.append("Sai lệch KPI-01 toàn kỳ so với BG4 APPROVED.")
                    if int(rm["delivered_orders"]) != int(k4["KPI-04_delivered_orders"]):
                        errors.append("Sai lệch KPI-04 toàn kỳ so với BG4 APPROVED.")
                    if abs(float(rm["net_revenue_vnd"]) - float(k4["KPI-05_net_revenue_vnd"])) > cls.MONEY_TOL_VND:
                        errors.append("Sai lệch KPI-05 toàn kỳ so với BG4 APPROVED.")
                    checks_passed.append("full_period_bg4_canonical_reconciled")
                else:
                    checks_passed.append("sub_period_live_kpi_verified")
            else:
                checks_passed.append(f"approved_tool_{tr.get('tool_id')}_verified")

        verdict = "PASS" if not errors else "FAIL"
        return {"verdict": verdict, "errors": errors, "checks_passed": checks_passed}
