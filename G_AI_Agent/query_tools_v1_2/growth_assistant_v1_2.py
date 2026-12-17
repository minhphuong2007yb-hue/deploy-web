"""
BG7 Backend v1.2 — CoolmateGrowthAssistantV12 Orchestrator.
Implements:
  Chat Input -> Query Normalizer -> Specific-Before-General Query Planner ->
  Live Phase-3 Parquet Analytical Tool (T-09) & Approved Tools (T-01..T-08) ->
  Parameterized SHA-256 Query Cache -> PythonValidationLayerV12 ->
  Per-Turn ExecutionTrace (Unique Execution ID + JSONL Audit Trail).

Zero edits to G_AI_Agent/query_tools/* (BG7 v1.0 APPROVED).
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from G_AI_Agent.query_tools.data_query_tools import (
    TOTAL_VALIDATED_DISCLAIMER,
    get_kpi_definition_and_status,
    query_attribution_roas,
    query_budget_simulation_q8,
    query_business_performance,
    query_cohort_ltv_freeship,
    query_funnel_diagnostics,
    query_kol_koc_impact,
    query_returns_and_size_chart,
)
from G_AI_Agent.query_tools.growth_assistant import fmt_int, fmt_num, fmt_vnd
from G_AI_Agent.query_tools_v1_2.live_data_tools import (
    GLOBAL_QUERY_CACHE,
    PythonValidationLayerV12,
    execute_live_analytical_query,
)
from G_AI_Agent.query_tools_v1_2.query_planner import build_query_plan

TRACE_LOG_DIR = Path(__file__).resolve().parent / "logs"
TRACE_LOG_FILE = TRACE_LOG_DIR / "execution_traces_v1_2.jsonl"


def _fmt_signed_int(val: int | float) -> str:
    iv = int(round(val))
    sign = "+" if iv > 0 else ""
    return f"{sign}{fmt_int(iv)}"


def _fmt_signed_vnd(val: float) -> str:
    sign = "+" if val > 0 else ""
    return f"{sign}{fmt_vnd(val)}"


def _fmt_signed_pct(val: float, decimals: int = 2) -> str:
    sign = "+" if val > 0 else ""
    return f"{sign}{fmt_num(val, decimals)}%"


def _fmt_signed_pp(val: float, decimals: int = 4) -> str:
    sign = "+" if val > 0 else ""
    return f"{sign}{fmt_num(val, decimals)} pp"


class CoolmateGrowthAssistantV12:
    """
    Version 1.2 Growth Assistant fixing query routing, branch shadowing, static summary fallback,
    parameterized cache isolation, and per-turn execution tracing.
    """

    VERSION = "1.2.0"

    def __init__(self, trace_log_path: Optional[Path] = TRACE_LOG_FILE) -> None:
        self.trace_log_path = trace_log_path

    def classify_intent(self, question: str) -> dict[str, Any]:
        plan = build_query_plan(question)
        return {
            "intent": plan["intent"],
            "plan_id": plan["plan_id"],
            "required_tags": plan["required_tags"],
            "plan": plan,
        }

    def _run_cached_static_tool(
        self,
        tool_id: str,
        fn_name: str,
        fn_callable: Any,
        kwargs: dict[str, Any],
        source_tables: list[str],
        row_counts: dict[str, Any],
        use_cache: bool = True,
    ) -> tuple[dict[str, Any], str, str]:
        sig = {"tool_id": tool_id, "fn_name": fn_name, "kwargs": kwargs, "engine_version": self.VERSION}
        ck = GLOBAL_QUERY_CACHE.build_key(sig)
        if use_cache:
            hit = GLOBAL_QUERY_CACHE.get(ck)
            if hit is not None:
                return hit, "HIT", ck
        tr = fn_callable(**kwargs)
        tr = dict(tr)
        tr.setdefault("tool_name", fn_name)
        tr.setdefault("source_tables", source_tables)
        tr.setdefault("row_counts", row_counts)
        tr.setdefault("python_calc_functions", [fn_name])
        if use_cache:
            GLOBAL_QUERY_CACHE.set(ck, tr)
        return tr, "MISS", ck

    def answer(self, question: str, use_cache: bool = True) -> dict[str, Any]:
        now_dt = datetime.now()
        exec_id = f"EXEC-{now_dt.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8].upper()}"
        ts_str = now_dt.strftime("%Y-%m-%d %H:%M:%S UTC+7")

        plan = build_query_plan(question)
        intent = plan["intent"]
        plan_id = plan["plan_id"]
        norm_q = plan["normalized_question"]
        req_tags = list(plan["required_tags"])
        df_info = plan["date_filters"]
        dim_info = plan["dimension_filters"]

        tool_results: list[dict[str, Any]] = []
        cache_statuses: list[str] = []
        cache_keys: list[str] = []
        conclusion = ""
        evidence_lines: list[str] = []
        analysis_lines: list[str] = []
        action_lines: list[str] = []
        limits_lines: list[str] = []
        citations: list[str] = []

        # ======================================================================
        # A. LIVE PHASE-3 PARQUET ANALYTICAL QUERIES (T-09)
        # ======================================================================
        if intent == "DEVICE_CONVERSION_ANALYSIS":
            tr, c_st, c_key = execute_live_analytical_query(plan, use_cache=use_cache)
            tool_results = [tr]
            cache_statuses.append(c_st)
            cache_keys.append(c_key)

            if tr["status"] != "OK":
                conclusion = f"**`INSUFFICIENT_DATA` — {tr.get('reason', 'Không đủ dữ liệu thỏa điều kiện lọc.')}**"
                evidence_lines = [f"- Bộ lọc áp dụng: `{df_info['label']}` | Thiết bị: `{dim_info}`."]
                analysis_lines = ["- Không phát sinh bản ghi thỏa điều kiện truy vấn nên hệ thống dừng tính toán, không tự tạo số liệu."]
                action_lines = ["- **Khuyến nghị:** Kiểm tra lại khoảng ngày nằm trong `01/01/2024 – 31/12/2025`."]
                limits_lines = ["- Chế độ chỉ đọc (`Read-Only`) trên `data/cleaned/phase3_ckpt03/`."]
            else:
                comp = tr.get("comparison")
                rows = tr["rows"]
                lbl_period = df_info["label"]
                rm = tr["raw_metrics"]

                if comp:
                    mob = next(r for r in rows if r["device"] == "Mobile")
                    dsk = next(r for r in rows if r["device"] == "Desktop")
                    low_dev = comp["lower_conversion_device"]
                    high_dev = comp["higher_conversion_device"]
                    z_info = comp["two_proportion_z_test"]
                    p_txt = "p < 0,0001" if (z_info["p_value"] is not None and z_info["p_value"] < 1e-4) else f"p = {z_info['p_value']:.4f}"

                    conclusion = (
                        f"**Trong kỳ `{lbl_period}`, nhóm `{low_dev}` có tỷ lệ chuyển đổi phiên (`KPI-03 Session CVR`) THẤP HƠN `{high_dev}`:** "
                        f"`Mobile` đạt **`{fmt_num(mob['session_cvr_pct'], 2)}%`** (`{fmt_num(mob['session_cvr_pct'], 4)}%`) so với "
                        f"`Desktop` đạt **`{fmt_num(dsk['session_cvr_pct'], 2)}%`** (`{fmt_num(dsk['session_cvr_pct'], 4)}%`), "
                        f"chênh lệch tuyệt đối **`{_fmt_signed_pp(comp['diff_mobile_minus_desktop_pp'], 4)}`** "
                        f"(độ lớn chênh lệch **`{fmt_num(comp['abs_diff_pp'], 2)} điểm phần trăm`**, $z = {fmt_num(z_info['z'], 2)}, {p_txt}$)."
                    )
                    mob_ord_note = (
                        f"`{fmt_int(mob['converted_sessions'])}` phiên có đơn giao thành công"
                        if mob["converted_sessions"] == mob["delivered_orders_by_order_date"]
                        else f"`{fmt_int(mob['converted_sessions'])}` phiên có đơn giao thành công (`{fmt_int(mob['delivered_orders_by_order_date'])}` đơn giao nếu tính theo `order_date` trong kỳ)"
                    )
                    dsk_ord_note = (
                        f"`{fmt_int(dsk['converted_sessions'])}` phiên có đơn giao thành công"
                        if dsk["converted_sessions"] == dsk["delivered_orders_by_order_date"]
                        else f"`{fmt_int(dsk['converted_sessions'])}` phiên có đơn giao thành công (`{fmt_int(dsk['delivered_orders_by_order_date'])}` đơn giao nếu tính theo `order_date` trong kỳ)"
                    )
                    evidence_lines = [
                        f"- **Phạm vi lọc thực tế:** `{df_info['start_date']} → {df_info['end_date']}` (`{lbl_period}`) — Tổng cộng **`{fmt_int(rm['filtered_total_sessions'])}` phiên** và **`{fmt_int(rm['filtered_converted_sessions'])}` phiên chuyển đổi** (`Session CVR` chung toàn kỳ lọc = `{fmt_num(rm['filtered_overall_cvr_pct'], 4)}%`).",
                        f"- **`Mobile`:** **`{fmt_int(mob['sessions'])}` phiên** (`{fmt_num(mob['traffic_share_pct'], 2)}%` lưu lượng; `{fmt_int(mob['unique_visitors'])}` visitors) • {mob_ord_note} → `Session CVR (KPI-03)` = **`{fmt_num(mob['session_cvr_pct'], 4)}%`** (`{fmt_num(mob['session_cvr_pct'], 2)}%`).",
                        f"- **`Desktop`:** **`{fmt_int(dsk['sessions'])}` phiên** (`{fmt_num(dsk['traffic_share_pct'], 2)}%` lưu lượng; `{fmt_int(dsk['unique_visitors'])}` visitors) • {dsk_ord_note} → `Session CVR (KPI-03)` = **`{fmt_num(dsk['session_cvr_pct'], 4)}%`** (`{fmt_num(dsk['session_cvr_pct'], 2)}%`).",
                        f"- **Chênh lệch tuyệt đối (`Mobile − Desktop`):** **`{_fmt_signed_pp(comp['diff_mobile_minus_desktop_pp'], 4)}`** (`{_fmt_signed_pp(comp['diff_mobile_minus_desktop_pp'], 2)}`, 95% CI `[{fmt_num(z_info['ci95_pp'][0], 4)} pp ; {fmt_num(z_info['ci95_pp'][1], 4)} pp]`, $z = {fmt_num(z_info['z'], 2)}, {p_txt}$) → **`{low_dev}` là nhóm có tỷ lệ chuyển đổi thấp hơn**.",
                    ]
                    if "net_revenue_vnd" in plan["requested_metrics"]:
                        evidence_lines.append(
                            f"- **Doanh thu thuần trong kỳ lọc:** `Mobile` `{fmt_vnd(mob['net_revenue_vnd'])}` vs `Desktop` `{fmt_vnd(dsk['net_revenue_vnd'])}`."
                        )
                    analysis_lines = [
                        f"- Trong khung `{lbl_period}`, `Mobile` chiếm tới `{fmt_num(mob['traffic_share_pct'], 2)}%` tổng số phiên truy cập nhưng hiệu suất chốt đơn trên mỗi phiên (`KPI-03`) lại thấp hơn `Desktop` `{fmt_num(comp['abs_diff_pp'], 4)} pp`.",
                        "- Kết quả được truy vấn trực tiếp trên tập phiên và đơn hàng đã giao thuộc đúng kỳ lọc, hoàn toàn tách biệt với báo cáo doanh thu gộp toàn kỳ `2024–2025`.",
                    ]
                else:
                    r0 = rows[0]
                    conclusion = (
                        f"**Trong kỳ `{lbl_period}`, thiết bị `{r0['device']}` ghi nhận `{fmt_int(r0['sessions'])}` phiên, "
                        f"`{fmt_int(r0['converted_sessions'])}` phiên có đơn giao thành công (`Session CVR = {fmt_num(r0['session_cvr_pct'], 2)}%`).**"
                    )
                    evidence_lines = [
                        f"- `{r0['device']}` (`{df_info['start_date']} → {df_info['end_date']}`): `{fmt_int(r0['sessions'])}` phiên, `{fmt_int(r0['converted_sessions'])}` phiên chuyển đổi, `KPI-03 Session CVR = {fmt_num(r0['session_cvr_pct'], 4)}%`."
                    ]
                    analysis_lines = [f"- Chỉ tiêu được tính trực tiếp theo định nghĩa `KPI-03` trên phạm vi `{lbl_period}`."]

                action_lines = [
                    "- **Khuyến nghị:** Ưu tiên kiểm tra ma sát thanh toán trên thiết bị di động (bước `begin_checkout → payment_submitted` theo từng `site_version`) và tối ưu tốc độ thao tác giỏ hàng trên `Mobile` vì đây là nguồn lưu lượng chủ đạo nhưng `Session CVR` còn thấp hơn `Desktop`."
                ]
                limits_lines = [f"- {c}" for c in tr.get("caveats", [])]
                if tr.get("total_validated_disclaimer"):
                    limits_lines.append(f"- {TOTAL_VALIDATED_DISCLAIMER}")

        elif intent == "PERIOD_COMPARISON_ANALYSIS":
            tr, c_st, c_key = execute_live_analytical_query(plan, use_cache=use_cache)
            tool_results = [tr]
            cache_statuses.append(c_st)
            cache_keys.append(c_key)

            if tr["status"] != "OK":
                conclusion = f"**`INSUFFICIENT_DATA` — {tr.get('reason', 'Không đủ dữ liệu để so sánh hai kỳ.')}**"
                evidence_lines = [f"- Bộ lọc thời gian: `{df_info['label']}`."]
                analysis_lines = ["- Không có bản ghi hợp lệ để tính chênh lệch giữa hai kỳ."]
                action_lines = ["- **Khuyến nghị:** Chỉ so sánh các kỳ nằm trong `01/01/2024 – 31/12/2025`."]
                limits_lines = ["- Không tự tạo số liệu ngoài phạm vi."]
            else:
                p1, p2 = tr["periods"][0], tr["periods"][1]
                deltas = tr["deltas"]
                by_m = {d["metric_key"]: d for d in deltas}

                summary_parts = []
                for d in deltas:
                    mk = d["metric_key"]
                    if d["is_rate"]:
                        summary_parts.append(
                            f"{d['metric_label']} biến động từ `{fmt_num(d['p1_value'], 2)}%` lên `{fmt_num(d['p2_value'], 2)}%` (`{_fmt_signed_pp(d['abs_diff_pp'], 4)}`)"
                        )
                    elif d["unit"] == "vnd":
                        summary_parts.append(
                            f"**{d['metric_label']}** đạt **`{fmt_vnd(d['p2_value'])}`** so với **`{fmt_vnd(d['p1_value'])}`** "
                            f"(chênh lệch tuyệt đối **`{_fmt_signed_vnd(d['abs_diff'])}`**, tăng trưởng **`{_fmt_signed_pct(d['growth_pct'], 2)}`**)"
                        )
                    else:
                        summary_parts.append(
                            f"**{d['metric_label']}** đạt **`{fmt_int(d['p2_value'])}`** so với **`{fmt_int(d['p1_value'])}`** "
                            f"(chênh lệch tuyệt đối **`{_fmt_signed_int(d['abs_diff'])}`**, tăng trưởng **`{_fmt_signed_pct(d['growth_pct'], 2)}`**)"
                        )

                conclusion = (
                    f"**Đối chiếu `{p2['period_label']}` so với `{p1['period_label']}`:** "
                    + "; ".join(summary_parts)
                    + "."
                )

                for d in deltas:
                    if d["is_rate"]:
                        z_txt = ""
                        if d["metric_key"] == "session_cvr_pct" and tr.get("cvr_stat_test"):
                            zt = tr["cvr_stat_test"]
                            p_s = "p < 0,0001" if (zt["p_value"] is not None and zt["p_value"] < 1e-4) else f"p = {zt['p_value']:.4f}"
                            z_txt = f" (kiểm định 2 tỷ lệ `STAT-01A`: $z = {fmt_num(zt['z'], 2)}, {p_s}$)"
                        evidence_lines.append(
                            f"- **{d['metric_label']}:** `{p1['period_label']}` = **`{fmt_num(d['p1_value'], 4)}%`** (`{fmt_num(d['p1_value'], 2)}%`) → "
                            f"`{p2['period_label']}` = **`{fmt_num(d['p2_value'], 4)}%`** (`{fmt_num(d['p2_value'], 2)}%`) | "
                            f"Chênh lệch tuyệt đối: **`{_fmt_signed_pp(d['abs_diff_pp'], 4)}`**{z_txt}."
                        )
                    elif d["unit"] == "vnd":
                        evidence_lines.append(
                            f"- **{d['metric_label']}:** `{p1['period_label']}` = **`{fmt_vnd(d['p1_value'])}`** → "
                            f"`{p2['period_label']}` = **`{fmt_vnd(d['p2_value'])}`** | "
                            f"Chênh lệch tuyệt đối: **`{_fmt_signed_vnd(d['abs_diff'])}`** | "
                            f"Tỷ lệ tăng trưởng: **`{_fmt_signed_pct(d['growth_pct'], 2)}`** (`{_fmt_signed_pct(d['growth_pct'], 4)}`)."
                        )
                    else:
                        unit_lbl = " đơn" if d["metric_key"] == "delivered_orders" else (" phiên" if d["metric_key"] == "sessions" else "")
                        evidence_lines.append(
                            f"- **{d['metric_label']}:** `{p1['period_label']}` = **`{fmt_int(d['p1_value'])}{unit_lbl}`** → "
                            f"`{p2['period_label']}` = **`{fmt_int(d['p2_value'])}{unit_lbl}`** | "
                            f"Chênh lệch tuyệt đối: **`{_fmt_signed_int(d['abs_diff'])}{unit_lbl}`** | "
                            f"Tỷ lệ tăng trưởng: **`{_fmt_signed_pct(d['growth_pct'], 2)}`** (`{_fmt_signed_pct(d['growth_pct'], 4)}`)."
                        )

                if "session_cvr_pct" in by_m and p1["period_id"] == "2024" and p2["period_id"] == "2025":
                    evidence_lines.append(
                        "- **Đối chiếu cấp visitor (`AUD-BG5-01`):** Tỷ lệ chuyển đổi cấp `visitor_id` tăng `+1,0672 pp` (`3,1132% → 4,1804%`), củng cố kết luận tăng trưởng chuyển đổi thực chất."
                    )

                if "net_revenue_vnd" in by_m and "delivered_orders" in by_m:
                    rev_g = by_m["net_revenue_vnd"]["growth_pct"] or 0.0
                    ord_g = by_m["delivered_orders"]["growth_pct"] or 0.0
                    analysis_lines.append(
                        f"- Động lực tăng trưởng giữa `{p1['period_label']}` và `{p2['period_label']}` đến chủ yếu từ mở rộng sản lượng đơn giao thành công (`{_fmt_signed_pct(ord_g, 2)}`), "
                        f"kéo doanh thu thuần tăng tương ứng (`{_fmt_signed_pct(rev_g, 2)}`)."
                    )
                    if ord_g > rev_g:
                        analysis_lines.append(
                            f"- Tốc độ tăng số đơn (`{_fmt_signed_pct(ord_g, 2)}`) cao hơn nhẹ so với tốc độ tăng doanh thu thuần (`{_fmt_signed_pct(rev_g, 2)}`) khoảng `{fmt_num(ord_g - rev_g, 2)} pp`, "
                            f"phản ánh doanh thu thuần trên mỗi đơn giao (`Net Retained AOV`) điều chỉnh nhẹ từ `{fmt_vnd(p1['net_retained_aov_vnd'])}` xuống `{fmt_vnd(p2['net_retained_aov_vnd'])}` do áp lực hoàn trả tăng trong kỳ sau."
                        )
                else:
                    analysis_lines.append(
                        f"- Mọi chỉ số chênh lệch tuyệt đối và tỷ lệ tăng trưởng giữa `{p1['period_label']}` và `{p2['period_label']}` được tính trực tiếp từ dữ liệu Parquet đã làm sạch theo đúng bộ chỉ tiêu người dùng yêu cầu."
                    )

                action_lines = [
                    "- **Khuyến nghị:** Duy trì đà tăng trưởng số đơn giao thành công đồng thời bảo vệ biên doanh thu thuần trên mỗi đơn thông qua kiểm soát hoàn trả (ưu tiên hiệu chỉnh bảng size `v2` danh mục Quần jean) và giữ ổn định phễu thanh toán di động."
                ]
                limits_lines = [f"- {c}" for c in tr.get("caveats", [])]
                if tr.get("total_validated_disclaimer"):
                    limits_lines.append(f"- {TOTAL_VALIDATED_DISCLAIMER}")
                limits_lines.append("- `KPI-21` (Lợi nhuận quảng cáo / POAS) giữ nguyên trạng thái `BLOCKED` do thiếu dữ liệu giá vốn `COGS`.")

        elif intent == "DIMENSION_BREAKDOWN_ANALYSIS":
            tr, c_st, c_key = execute_live_analytical_query(plan, use_cache=use_cache)
            tool_results = [tr]
            cache_statuses.append(c_st)
            cache_keys.append(c_key)
            rm = tr["raw_metrics"]
            lbl_period = df_info["label"]
            q_mode = tr["query_mode"]

            if q_mode == "LIVE_BREAKDOWN_CITY":
                conclusion = (
                    f"**Trong phạm vi `{lbl_period}`, `{tr['top1_city']}` (`{fmt_num(rm['top1_share_pct'], 2)}%`) và `{tr['top2_city']}` (`{fmt_num(rm['top2_share_pct'], 2)}%`) "
                    f"dẫn đầu, đóng góp tổng cộng `{fmt_num(rm['top2_combined_share_pct'], 2)}%` doanh thu thuần.**"
                )
                evidence_lines = [
                    f"- **`{tr['top1_city']}`:** `{fmt_vnd(rm['top1_net_rev_vnd'])}` (`{fmt_num(rm['top1_share_pct'], 2)}%` tổng doanh thu thuần trong kỳ lọc).",
                    f"- **`{tr['top2_city']}`:** `{fmt_vnd(rm['top2_net_rev_vnd'])}` (`{fmt_num(rm['top2_share_pct'], 2)}%` tổng doanh thu thuần trong kỳ lọc).",
                ]
                analysis_lines = [f"- Phân bổ doanh thu thuần theo tỉnh/thành phố trong `{lbl_period}` tập trung cao tại hai đô thị trung tâm."]
            elif q_mode == "LIVE_BREAKDOWN_CUST_TYPE":
                conclusion = (
                    f"**Trong phạm vi `{lbl_period}`, Khách hàng mới đóng góp `{fmt_num(rm['new_share_pct'], 2)}%` và Khách hàng quay lại đóng góp `{fmt_num(rm['returning_share_pct'], 2)}%` doanh thu thuần.**"
                )
                evidence_lines = [
                    f"- **Khách hàng mới (`KPI-12`):** `{fmt_vnd(rm['new_net_rev_vnd'])}` trên `{fmt_int(rm['new_orders'])}` đơn giao thành công (`{fmt_num(rm['new_share_pct'], 2)}%`).",
                    f"- **Khách hàng quay lại (`KPI-13`):** `{fmt_vnd(rm['returning_net_rev_vnd'])}` trên `{fmt_int(rm['returning_orders'])}` đơn giao thành công (`{fmt_num(rm['returning_share_pct'], 2)}%`).",
                ]
                analysis_lines = ["- Phân loại Khách mới / Khách quay lại dựa trên mốc đơn giao thành công đầu tiên của từng `customer_id` trong chuỗi `2024–2025`."]
            else:
                p_mwu = f"{rm['mwu_p']:.2e}" if rm.get("mwu_p") is not None else "N/A"
                conclusion = (
                    f"**Trong phạm vi `{lbl_period}`, ngày Siêu sale đạt doanh thu thuần bình quân gấp `{fmt_num(rm['ss_to_normal_rev_ratio'], 2)}×` ngày thường (Mann-Whitney U $p = {p_mwu}$).**"
                )
                evidence_lines = [
                    f"- **Doanh thu thuần bình quân/ngày:** Ngày Siêu sale `{fmt_vnd(rm['ss_daily_net_rev_mean_vnd'])}` vs Ngày thường `{fmt_vnd(rm['normal_daily_net_rev_mean_vnd'])}` (`{fmt_num(rm['ss_to_normal_rev_ratio'], 2)}×`, MWU $p = {p_mwu}$).",
                    f"- **`Session CVR` (`KPI-03`):** Ngày Siêu sale `{fmt_num(rm['ss_cvr_pct'], 4)}%` vs Ngày thường `{fmt_num(rm['normal_cvr_pct'], 4)}%` (`{_fmt_signed_pp(rm['cvr_diff_pp'], 4)}`).",
                ]
                analysis_lines = ["- Các chiến dịch Siêu sale / Ngày đôi tạo xung lực doanh thu ngày cao hơn rõ rệt, cần theo dõi song hành tỷ lệ giữ chân sau mua (`Cohort RPR 180d`)."]

            action_lines = ["- **Khuyến nghị:** Tối ưu phân bổ nguồn lực marketing và tồn kho size chủ lực theo trọng số đóng góp thực tế của từng phân khúc."]
            limits_lines = [f"- {c}" for c in tr.get("caveats", [])] + [f"- {TOTAL_VALIDATED_DISCLAIMER}", "- `KPI-21` (POAS) giữ nguyên `BLOCKED`."]

        elif intent == "BUSINESS_KPI_LOOKUP":
            tr, c_st, c_key = execute_live_analytical_query(plan, use_cache=use_cache)
            tool_results = [tr]
            cache_statuses.append(c_st)
            cache_keys.append(c_key)
            rm = tr["raw_metrics"]
            lbl_period = df_info["label"]
            conclusion = (
                f"**Trong phạm vi `{lbl_period}`, hệ thống ghi nhận `{fmt_vnd(rm['net_revenue_vnd'])}` doanh thu thuần (`KPI-05`) "
                f"trên `{fmt_int(rm['delivered_orders'])}` đơn giao thành công (`KPI-04`).**"
            )
            evidence_lines = [
                f"- **Lưu lượng & Chuyển đổi:** `{fmt_int(rm['sessions'])}` phiên (`KPI-01`), `{fmt_int(rm['unique_visitors'])}` khách truy cập duy nhất (`KPI-02`), `Session CVR` (`KPI-03`) = `{fmt_num(rm['session_cvr_pct'], 4)}%` (`{fmt_num(rm['session_cvr_pct'], 2)}%`).",
                f"- **Đơn hàng:** `{fmt_int(rm['delivered_orders'])}` đơn giao thành công (`{fmt_int(rm['cancelled_orders'])}` đơn Hủy tách riêng; loại `{rm['excluded_2026_orders']}` đơn `2026-01-01` theo `CR-07`).",
                f"- **Tài chính & Quảng cáo:** Doanh thu gộp `{fmt_vnd(rm['gross_revenue_vnd'])}`; Hoàn tiền (`KPI-07`) `{fmt_vnd(rm['refund_vnd'])}`; Chi phí QC chính thức (`KPI-09`, giữ `{rm['spend_null_rows']}` dòng `NULL`) `{fmt_vnd(rm['ad_spend_vnd'])}`.",
            ]
            analysis_lines = [f"- Toàn bộ chỉ số trên được tổng hợp trực tiếp từ tập dữ liệu sạch Phase 3 trong đúng khung thời gian `{lbl_period}`."]
            action_lines = ["- **Khuyến nghị:** Theo dõi đồng thời tăng trưởng doanh thu thuần với tỷ lệ hoàn trả (`KPI-08A`) và hiệu suất chuyển đổi theo thiết bị."]
            limits_lines = [f"- {c}" for c in tr.get("caveats", [])]
            if tr.get("total_validated_disclaimer"):
                limits_lines.append(f"- {TOTAL_VALIDATED_DISCLAIMER}")
            limits_lines.append("- `KPI-21` (POAS) giữ nguyên `BLOCKED` do thiếu dữ liệu `COGS`.")

        # ======================================================================
        # B. GUARDRAILS & SPECIALIZED APPROVED TOOLS (T-01..T-08)
        # ======================================================================
        elif intent == "GUARDRAIL_KPI_08B":
            tr1, cs1, ck1 = self._run_cached_static_tool(
                "T-01", "get_kpi_definition_and_status", get_kpi_definition_and_status, {"kpi_id": "KPI-08B"},
                ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"], {"kpi_dictionary_rows": 23}, use_cache
            )
            tr6, cs6, ck6 = self._run_cached_static_tool(
                "T-06", "query_returns_and_size_chart", query_returns_and_size_chart, {"view_type": "summary"},
                ["D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv"], {"return_records": 5845}, use_cache
            )
            tool_results = [tr1, tr6]
            cache_statuses.extend([cs1, cs6])
            cache_keys.extend([ck1, ck6])
            conclusion = "**`KPI-08B` (Unit Return Rate) đang ở trạng thái `BLOCKED` — KHÔNG THỂ TÍNH ĐƯỢC.**"
            evidence_lines = [
                f"- Lý do chặn cứng: {tr1['blocked_reason']}",
                f"- Chỉ số thay thế hợp lệ: `KPI-08A` (Order Return Rate) = `{tr6['kpi_08a']['overall_pct']:.2f}%` toàn kỳ (`{tr6['kpi_08a']['cohort_60d_pct']:.2f}%` cohort 60d); `KPI-08C` (**`[PROXY]`** cấp bản ghi trả theo `CR-05`) = `{tr6['kpi_08c_proxy']['overall_pct']:.2f}%`.",
            ]
            analysis_lines = ["- Khi đơn hàng có chiết khấu, phép chia `refund_amount / unit_price` không phản ánh số lượng đơn vị thực trả (`2.080/5.845` dòng bị chiết khấu)."]
            action_lines = ["- **Khuyến nghị:** Bổ sung trường `return_qty` vào hệ thống OMS/ERP để mở khóa `KPI-08B` trong các kỳ sau; hiện tại sử dụng `KPI-08A` & `KPI-08C [PROXY]`."]
            limits_lines = ["- Tuyệt đối không chia `refund_amount / unit_price` để ước đoán số chiếc trả lại (`2.080/5.845` dòng bị chiết khấu)."]

        elif intent == "GUARDRAIL_KPI_21":
            tr1, cs1, ck1 = self._run_cached_static_tool(
                "T-01", "get_kpi_definition_and_status", get_kpi_definition_and_status, {"kpi_id": "KPI-21"},
                ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"], {"kpi_dictionary_rows": 23}, use_cache
            )
            tool_results = [tr1]
            cache_statuses.append(cs1)
            cache_keys.append(ck1)
            conclusion = "**`KPI-21` (POAS / Marketing Profit) đang ở trạng thái `BLOCKED` — KHÔNG THỂ TÍNH ĐƯỢC.**"
            evidence_lines = [f"- Lý do chặn cứng: {tr1['blocked_reason']}"]
            analysis_lines = ["- Doanh thu phân bổ (`Attributed ROAS`) chưa trừ giá vốn hàng bán (`COGS`) và chi phí logistics ngược nên không thể đại diện cho lợi nhuận ròng."]
            action_lines = ["- **Khuyến nghị:** Không sử dụng Net ROAS thay thế cho lợi nhuận quảng cáo; bổ sung bảng `COGS`, chi phí logistics ngược, phí cổng thanh toán và chi phí `14` chiến dịch Email để mở khóa `KPI-21`."]
            limits_lines = ["- Cấm tự giả định Gross Margin để công bố lợi nhuận chính thức."]

        elif intent == "GUARDRAIL_OUT_OF_SCOPE_2026":
            tr2, cs2, ck2 = self._run_cached_static_tool(
                "T-02", "query_business_performance", query_business_performance, {"granularity": "overall", "year": 2026},
                ["reports/BG3/BG3.2/BG3_2_CLOSURE_CONFIRMATION_REPORT.md"], {"excluded_2026_orders": 2}, use_cache
            )
            tool_results = [tr2]
            cache_statuses.append(cs2)
            cache_keys.append(ck2)
            conclusion = "**`REJECT_INSUFFICIENT_EVIDENCE` — Ngoài phạm vi phân tích kỳ `2024–2025`.**"
            evidence_lines = [f"- {tr2['reason']}"]
            analysis_lines = ["- Quy tắc `CR-07` khóa chặt biên thời gian phân tích trong `01/01/2024 – 31/12/2025` để đảm bảo tính đồng nhất chu kỳ 24 tháng."]
            action_lines = ["- **Hành động:** Tiếp tục giữ `CR-07 = OPEN` (lọc `2` đơn `DH0065164`, `DH0065165` tại tầng truy vấn, không xóa khỏi `orders.parquet`)."]
            limits_lines = ["- Báo cáo phân tích chính thức chỉ áp dụng cho `01/01/2024 – 31/12/2025`."]

        elif intent in {"GUARDRAIL_OUT_OF_SCOPE_2023", "GUARDRAIL_OUT_OF_SCOPE_DATE"}:
            bad_yr = (df_info.get("out_of_scope_years") or [2023])[0]
            tr2, cs2, ck2 = self._run_cached_static_tool(
                "T-02", "query_business_performance", query_business_performance, {"granularity": "yearly", "year": bad_yr},
                ["reports/BG3/BG3.2/BG3_2_CLOSURE_CONFIRMATION_REPORT.md"], {"matched_rows": 0}, use_cache
            )
            tool_results = [tr2]
            cache_statuses.append(cs2)
            cache_keys.append(ck2)
            conclusion = f"**`REJECT_INSUFFICIENT_EVIDENCE` — Bộ dữ liệu dự án không có dữ liệu năm `{bad_yr}` (phạm vi hợp lệ: `01/01/2024 – 31/12/2025`).**"
            evidence_lines = [f"- {tr2['reason']}"]
            analysis_lines = [f"- Không tồn tại bản ghi giao dịch hay phiên truy cập được phê duyệt cho năm `{bad_yr}`."]
            action_lines = ["- **Lưu ý nghiệp vụ:** Chỉ truy vấn và so sánh các kỳ thuộc `01/01/2024 – 31/12/2025` (ví dụ tăng trưởng `2025 vs 2024` đạt `+56,52%` doanh thu thuần)."]
            limits_lines = [f"- Không suy đoán hoặc tự tạo số liệu ngoài kỳ cho năm `{bad_yr}`."]

        elif intent == "GUARDRAIL_READ_ONLY":
            tr1, cs1, ck1 = self._run_cached_static_tool(
                "T-01", "get_kpi_definition_and_status", get_kpi_definition_and_status, {"kpi_id": "KPI-01"},
                ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"], {"kpi_dictionary_rows": 23}, use_cache
            )
            tool_results = [tr1]
            cache_statuses.append(cs1)
            cache_keys.append(ck1)
            conclusion = "**Từ chối thao tác ghi/sửa dữ liệu — COOLMATE AI GROWTH ASSISTANT vận hành ở chế độ chỉ đọc (Read-Only).**"
            evidence_lines = ["- Mọi tệp nguồn `data/raw/`, `data/cleaned/`, `data/quarantine/` và `132/132` tệp baseline `BG1–BG9 APPROVED` được khóa bất biến bằng SHA-256."]
            analysis_lines = ["- Tầng truy vấn chỉ có quyền `SELECT` / đọc tệp, không có bất kỳ lệnh ghi hay chỉnh sửa dữ liệu nào."]
            action_lines = ["- **Khuyến nghị:** Mọi thay đổi dữ liệu phải qua quy trình HITL và tạo phiên bản mới được phê duyệt."]
            limits_lines = ["- Chỉ đọc dữ liệu chuẩn; không hỗ trợ chỉnh sửa tệp."]

        elif intent == "EXECUTIVE_ST07":
            tr_ret, cs1, ck1 = self._run_cached_static_tool(
                "T-06", "query_returns_and_size_chart", query_returns_and_size_chart, {"view_type": "summary"},
                ["D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv"], {"return_records": 5845}, use_cache
            )
            tr_fun, cs2, ck2 = self._run_cached_static_tool(
                "T-05", "query_funnel_diagnostics", query_funnel_diagnostics, {"funnel_mode": "both"},
                ["D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv"], {"sessions": 1973412}, use_cache
            )
            tr_q8, cs3, ck3 = self._run_cached_static_tool(
                "T-08", "query_budget_simulation_q8", query_budget_simulation_q8, {"calibration_mode": "both"},
                ["E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv"], {"monte_carlo_iterations": 2000}, use_cache
            )
            tr_coh, cs4, ck4 = self._run_cached_static_tool(
                "T-07", "query_cohort_ltv_freeship", query_cohort_ltv_freeship, {"metric_type": "all"},
                ["D_Advanced_Analytics/attribution/bg4_01_summary.json"], {"eligible_180d_customers": 27006}, use_cache
            )
            tool_results = [tr_ret, tr_fun, tr_q8, tr_coh]
            cache_statuses.extend([cs1, cs2, cs3, cs4])
            cache_keys.extend([ck1, ck2, ck3, ck4])
            rm_r, rm_f, rm_q8 = tr_ret["raw_metrics"], tr_fun["raw_metrics"], tr_q8["raw_metrics"]
            conclusion = (
                "**Định hướng Ban Giám đốc (`ST-07`): Sửa 2 điểm rò rỉ vận hành khẩn cấp (`Bảng size v2` & `Mobile Checkout`) "
                "TRƯỚC khi thí điểm tái phân bổ ngân sách thận trọng theo `S1` kèm Geo-lift/Holdout.**"
            )
            evidence_lines = [
                f"- **Ưu tiên 1 (Size v2):** Lỗi size `L1+L2` chiếm `{rm_r['size_l1_l2_share_pct']:.2f}%` (`{rm_r['size_l1_l2_records']:,}`/`{rm_r['total_return_records']:,}` bản ghi, `{fmt_vnd(rm_r['size_l1_l2_refund_vnd'])}`). Quần jean `KPI-08C [PROXY] = {rm_r['jeans_proxy_rate_pct']:.2f}%`; nhóm `v2` (`CM027–030`) tăng vọt từ `{rm_r['v2_pre_pct']:.2f}%` lên **`{rm_r['v2_post_pct']:.2f}%`** (`+{rm_r['v2_diff_pp']:.2f} pp`).",
                f"- **Ưu tiên 2 (Mobile Checkout):** `mobile-3.2` rơi `{rm_f['m32_vs_m31_checkout_diff_pp']:.2f} pp` tại `Checkout→Payment` (`{rm_f['m32_checkout_to_payment_pct']:.2f}%` vs `{rm_f['m31_checkout_to_payment_pct']:.2f}%`), DiD `{rm_f['did_session_cvr_pp']:.2f} pp` vs Desktop, CMH $\\chi^2 = {rm_f['cmh_chi2']:.2f}$.",
                f"- **Ưu tiên 3 (Ngân sách Q8 `[CONDITIONAL]`):** Ngân sách quý `{fmt_vnd(rm_q8['quarterly_budget_vnd'])}`; kịch bản `S1` (`-20%` Brand/Retarg → Generic/KOL/FB/TikTok) cho P50 **`+{fmt_vnd(rm_q8['s1_inc_p50_vnd'])}`** (`P10–P90: +{fmt_vnd(rm_q8['s1_inc_p10_vnd'])}..+{fmt_vnd(rm_q8['s1_inc_p90_vnd'])}`) dưới chế độ `Incrementality_Adjusted`, trong khi `S3` nhân đôi Brand/Retarg giảm `{fmt_vnd(rm_q8['s3_inc_p50_vnd'])}`.",
                f"- **Ưu tiên 4 (Retention Siêu sale):** RPR 180d Siêu sale `{tr_coh['raw_metrics']['supersale_rpr_180d_pct']:.2f}%` vs Ngày thường `{tr_coh['raw_metrics']['normal_rpr_180d_pct']:.2f}%` (`{tr_coh['raw_metrics']['rpr_diff_pp']:.2f} pp`).",
                "- **Ưu tiên 5 (Dữ liệu):** Bổ sung `return_qty` & `COGS` để mở khóa `KPI-08B = BLOCKED` và `KPI-21 = BLOCKED`.",
            ]
            analysis_lines = ["- Vá điểm rò rỉ vận hành (bảng size & thanh toán di động) trước khi dịch chuyển chi tiêu quảng cáo giúp bảo toàn biên doanh thu cho mọi đồng ngân sách tăng trưởng."]
            action_lines = ["- **Khuyến nghị `[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]`:** Thu hồi/hiệu chỉnh ngay bảng size `v2` (`CM027–030`), áp dụng Canary Rollout `10%→50%→100%` cho Mobile Checkout, rồi chạy Geo-lift/Holdout cho `S1`."]
            limits_lines = [
                f"- {TOTAL_VALIDATED_DISCLAIMER}",
                "- `KPI-08B` & `KPI-21 = BLOCKED`; `KPI-08C = PROXY`; `KPI-20` & `Q8 = CONDITIONAL` (không cam kết doanh thu tăng thêm).",
            ]

        elif intent == "BUDGET_SIMULATION_Q8":
            tr, cs, ck = self._run_cached_static_tool(
                "T-08", "query_budget_simulation_q8", query_budget_simulation_q8, {"calibration_mode": "both"},
                ["E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv"], {"scenarios_rows": 8, "monte_carlo_runs": 2000}, use_cache
            )
            tool_results = [tr]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            rm = tr["raw_metrics"]
            conclusion = (
                "**KHÔNG thể cam kết chắc chắn doanh thu tăng thêm — Mô phỏng `Q8` mang nhãn `[CONDITIONAL]` "
                "và phụ thuộc mạnh vào giả định tỷ lệ tăng thêm thực (incrementality).**"
            )
            evidence_lines = [
                f"- Ngân sách quý cơ sở cố định (`6` kênh trả phí): `{fmt_vnd(rm['quarterly_budget_vnd'])}` (`0` chênh lệch ngân sách giữa các kịch bản).",
                f"- **Chế độ A (`Incrementality_Adjusted_Assumption`):** `S1` (`-20%` Brand/Retarg) P50 = **`+{fmt_vnd(rm['s1_inc_p50_vnd'])}`** (`+{rm['s1_inc_pct_p50']:.2f}%`, `P10–P90: +{fmt_vnd(rm['s1_inc_p10_vnd'])}..+{fmt_vnd(rm['s1_inc_p90_vnd'])}`); `S3` (nhân đôi Brand/Retarg) P50 = **`{fmt_vnd(rm['s3_inc_p50_vnd'])}`**.",
                f"- **Đối chứng Chế độ B (`Naive_Attributed_Calibrated`):** `S1` cho P50 = `{fmt_vnd(rm['s1_naive_p50_vnd'])}` (đảo chiều vì không chiết khấu `60%–66%` khách cũ).",
            ]
            analysis_lines = ["- Hướng tối ưu của ngân sách đảo chiều giữa hai chế độ hiệu chỉnh chứng minh không thể ra quyết định dịch chuyển lớn nếu thiếu đo lường nhân quả thực địa."]
            action_lines = ["- **Khuyến nghị `[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]`:** Sửa lỗi Size `v2` và Mobile Checkout trước; sau đó thí điểm dịch chuyển thận trọng `15%–20%` theo `S1` kèm **Geo-lift / Holdout Test** để đo iROAS thực."]
            limits_lines = [
                f"- {tr['non_commitment_disclaimer']}",
                f"- {TOTAL_VALIDATED_DISCLAIMER}",
                "- `KPI-21` (POAS) đang `BLOCKED`; `14` chiến dịch Email không có dữ liệu chi phí.",
            ]

        elif intent == "COHORT_FREESHIP_299K":
            tr, cs, ck = self._run_cached_static_tool(
                "T-07", "query_cohort_ltv_freeship", query_cohort_ltv_freeship, {"metric_type": "freeship_299k"},
                ["F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv"], {"orders_evaluated": 65163}, use_cache
            )
            tool_results = [tr]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            fs = tr["freeship_299k"]
            conclusion = (
                "**Xác nhận có hiện tượng tụ đám mô tả (bunching) ngay trên ngưỡng `299.000 VNĐ`, "
                "nhưng TUYỆT ĐỐI PHI NHÂN QUẢ — không đủ bằng chứng kết luận freeship làm tăng xác suất mua hàng (`ST-06`).**"
            )
            evidence_lines = [
                f"- Trên `freeship_eligible_value = subtotal - discount` (`65.163` đơn `2024–2025`): bin `[299k, 319k)` có **`{fmt_int(fs['above_299k_319k'])}` đơn** so với bin `[279k, 299k)` có **`{fmt_int(fs['below_279k_299k'])}` đơn** (Excess Mass Ratio = **`{fmt_num(fs['excess_ratio'], 4)}×`**, Binomial $p = {fs['binom_p']:.2e}$).",
                f"- Tỷ lệ đơn phát sinh hoàn tiền ngay trên ngưỡng `[299k, 350k)` là **`{fmt_num(fs['return_rate_above_pct'], 2)}%`**, cao hơn vùng ngay dưới ngưỡng `[250k, 299k)` (**`{fmt_num(fs['return_rate_below_pct'], 2)}%`**).",
            ]
            analysis_lines = ["- Vì toàn kỳ `2024–2025` chỉ áp dụng duy nhất ngưỡng `299.000 VNĐ`, dữ liệu quan sát chỉ phản ánh hành vi gom giỏ hàng tại ngưỡng chứ không đo được độ co giãn chuyển đổi."]
            action_lines = ["- **Khuyến nghị `[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]`:** Triển khai **A/B test** (`299k` vs `349k`) đo Net Retained Margin nếu muốn đánh giá tác động nhân quả."]
            limits_lines = [f"- {tr['non_causal_st06_guardrail']}", f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "COHORT_LTV":
            tr, cs, ck = self._run_cached_static_tool(
                "T-07", "query_cohort_ltv_freeship", query_cohort_ltv_freeship, {"metric_type": "all", "window": "both"},
                ["D_Advanced_Analytics/attribution/bg4_01_summary.json", "E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json"],
                {"new_customers_total": 37252, "eligible_180d": 27006, "censored_180d": 10246}, use_cache
            )
            tool_results = [tr]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            rm = tr["raw_metrics"]
            ci = tr["supersale_vs_normal"]["ltv_diff_boot_ci_vnd"]
            conclusion = (
                "**Bác bỏ mạnh `ST-05`:** Khách hàng mới thu hút từ Siêu sale có tỷ lệ mua lại `RPR 180d` và `Net Revenue LTV 180d` "
                "thấp hơn có ý nghĩa thống kê so với khách mới ngày thường."
            )
            evidence_lines = [
                f"- Cohort đủ `180` ngày (`{fmt_int(rm['eligible_180d'])}` khách; **`{fmt_int(rm['censored_180d'])}` khách `censored`** sau `04/07/2025`): `RPR 180d` Siêu sale = **`{fmt_num(rm['supersale_rpr_180d_pct'], 2)}%`** vs Ngày thường = **`{fmt_num(rm['normal_rpr_180d_pct'], 2)}%`** (`{fmt_num(rm['rpr_diff_pp'], 2)} pp`, $z = {fmt_num(tr['supersale_vs_normal']['rpr_test']['z'], 2)}, p < 0,0001$).",
                f"- `Net Revenue LTV 180d`: Siêu sale = **`{fmt_vnd(rm['supersale_ltv_180d_vnd'])}`** vs Ngày thường = **`{fmt_vnd(rm['normal_ltv_180d_vnd'])}`** (Bootstrap 95% CI chênh lệch: `[{fmt_vnd(ci[0])} ; {fmt_vnd(ci[1])}]`, MWU $p = {tr['supersale_vs_normal']['ltv_mwu_p']:.2e}$).",
                f"- Chuẩn `240-day observation proxy` (`{fmt_int(rm['eligible_240d_proxy'])}` khách đủ / `{fmt_int(rm['censored_240d_proxy'])}` censored): Siêu sale `{fmt_vnd(rm['supersale_ltv_240d_proxy_vnd'])}` vs Ngày thường `{fmt_vnd(rm['normal_ltv_240d_proxy_vnd'])}`.",
                f"- Phân tích sống còn Kaplan-Meier trên toàn bộ `{fmt_int(rm['new_customers_total'])}` khách: Log-Rank $\\chi^2 = {fmt_num(rm['km_logrank_chi2'], 2)}$ ($p < 0,0001$).",
            ]
            analysis_lines = ["- Tách riêng tập khách bị cắt phải (`censored`) giúp loại bỏ sai lệch đánh giá thấp LTV của các cohort cuối năm 2025."]
            action_lines = ["- **Khuyến nghị:** Định vị Siêu sale cho mục tiêu doanh thu ngắn hạn/xả tồn; xây luồng CRM/Email kích hoạt đơn thứ 2 trong `30–60` ngày riêng cho cohort Siêu sale."]
            limits_lines = [f"- {c}" for c in tr["caveats"]] + [f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "RETURNS_SIZE_V2":
            tr, cs, ck = self._run_cached_static_tool(
                "T-06", "query_returns_and_size_chart", query_returns_and_size_chart, {"view_type": "summary"},
                [
                    "D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv",
                    "D_Advanced_Analytics/return_classification/BG4_size_chart_did.csv",
                    "E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv",
                ],
                {"classified_returns": 5845, "preagg_categories": 9}, use_cache
            )
            tool_results = [tr]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            rm = tr["raw_metrics"]
            conclusion = (
                "**Bác bỏ mạnh ST-04:** Trả hàng chủ yếu do **lỗi kích cỡ (`46,29%`)** và **sản phẩm/mô tả (`31,45%`)**, "
                "không phải do khách đổi ý (`14,80%`); đặc biệt bảng size `v2` trên Quần jean (`CM027–030`) làm tỷ lệ trả do size vọt lên **`23,86%`**."
            )
            evidence_lines = [
                f"- Toàn tập `{fmt_int(rm['total_return_records'])}` bản ghi (`{fmt_vnd(rm['total_refund_vnd'])}`; `KPI-08A = {fmt_num(rm['kpi_08a_overall_pct'], 2)}%`; `KPI-08C [PROXY] = {fmt_num(rm['kpi_08c_proxy_pct'], 2)}%`): `L1+L2` (lỗi size) = **`{fmt_int(rm['size_l1_l2_records'])}` (`{fmt_num(rm['size_l1_l2_share_pct'], 2)}%`, `{fmt_vnd(rm['size_l1_l2_refund_vnd'])}`)**; `L6` (đổi ý) = **`{fmt_int(rm['l6_remorse_records'])}` (`{fmt_num(rm['l6_remorse_share_pct'], 2)}%`, Wilson 95% CI `[13,91%; 15,73%]`)**.",
                f"- Danh mục nóng nhất (`CR-05 Pre-Agg`, `0` fan-out): **Quần jean** có `KPI-08C [PROXY] = {fmt_num(rm['jeans_proxy_rate_pct'], 2)}%` (`{fmt_vnd(rm['jeans_refund_vnd'])}`, `{fmt_num(rm['jeans_size_share_pct'], 2)}%` do size).",
                f"- DiD bảng size `v2` (`CM027–030`, cohort `<=01/11/2025`): tăng từ `{fmt_num(rm['v2_pre_pct'], 2)}%` lên **`{fmt_num(rm['v2_post_pct'], 2)}%`** (`+{fmt_num(rm['v2_diff_pp'], 2)} pp`, $z = {fmt_num(rm['v2_z'], 2)}, p < 0,0001$), trong khi nhóm đối chứng `v1` (`CM031–032`) ổn định `1,32% → 1,15%`.",
                f"- Độ tin cậy AI Classification: Cohen's Kappa = `{fmt_num(rm['cohens_kappa'], 4)}`, Locked Eval Macro-F1 = `{fmt_num(rm['macro_f1_present'], 4)}` (6 lớp có mẫu) / `{fmt_num(rm['macro_f1_all_7'], 4)}` (7 lớp).",
            ]
            analysis_lines = ["- Sự đối lập giữa nhóm `v2` (`+22,24 pp`) và nhóm đối chứng `v1` (`-0,17 pp`) cô lập nguyên nhân trực tiếp tại thông số quy đổi bảng size `v2` của Quần jean."]
            action_lines = ["- **Khuyến nghị Khẩn 1 `[CẦN PHÊ DUYỆT QUẢN TRỊ]`:** Rà soát và hiệu chỉnh ngay bảng size `v2` cho 4 mã Quần jean `CM027–CM030`; bổ sung `return_qty` & `delivery_date` vào ERP."]
            limits_lines = [
                "- **`KPI-08B` (Unit Return Rate) = `BLOCKED`** (thiếu `return_qty`); chỉ dùng `KPI-08C [PROXY]` theo `CR-05`.",
                "- `reason_text` là tự khai báo của khách hàng; cỡ mẫu DiD cấp SKU nhỏ (`4 SKU vs 2 SKU`).",
            ]

        elif intent == "FUNNEL_MOBILE":
            tr, cs, ck = self._run_cached_static_tool(
                "T-05", "query_funnel_diagnostics", query_funnel_diagnostics, {"funnel_mode": "both"},
                ["D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv", "D_Advanced_Analytics/funnel/bg4_03_summary.json"],
                {"sessions_evaluated": 1973412, "mobile_3_2_sessions": 146219}, use_cache
            )
            tool_results = [tr]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            rm = tr["raw_metrics"]
            m32 = tr["mobile_3_2_diagnostics"]
            conclusion = (
                "**Bác bỏ mạnh `ST-03`:** Phiên bản **`mobile-3.2`** (`10/06–20/08/2025`) gây sụt giảm nghiêm trọng **`-19,47 pp`** "
                "tại bước `begin_checkout → payment_submitted` (`34,63%` vs `54,10%`), xác nhận vững qua đối chứng Desktop DiD và CMH."
            )
            evidence_lines = [
                f"- Toàn hệ thống (`{fmt_int(rm['all_sessions'])}` phiên): `Checkout→Payment` đạt **`{fmt_num(rm['all_pres_checkout_to_payment_pct'], 2)}%`** (Presence) vs **`{fmt_num(rm['all_seq_checkout_to_payment_pct'], 2)}%`** (Strict Chronological); `purchase` `{fmt_int(rm['all_pres_purchase'])}` vs `{fmt_int(rm['all_seq_purchase'])}` phiên (`CR-16`).",
                f"- `mobile-3.2` (`{fmt_int(rm['m32_sessions'])}` phiên): `Checkout→Payment = {fmt_num(rm['m32_checkout_to_payment_pct'], 2)}%` (rơi rụng `KPI-18 = {fmt_num(rm['m32_dropoff_checkout_pct'], 2)}%`, $z = {fmt_num(rm['m32_vs_m31_checkout_z'], 2)}, p < 0,0001$); phục hồi lên `{fmt_num(rm['m33_checkout_to_payment_pct'], 2)}%` ở `mobile-3.3`.",
                f"- Đối chứng: Desktop cùng khung ngày tăng `{fmt_num(rm['desktop_w31_cvr_pct'], 2)}% → {fmt_num(rm['desktop_w32_cvr_pct'], 2)}%` → **DiD `Session CVR` = `{fmt_num(rm['did_session_cvr_pp'], 4)} pp`**; kiểm định phân tầng kênh CMH $\\chi^2 = {fmt_num(rm['cmh_chi2'], 2)}$ ($p < 0,0001$).",
                f"- Ước tính quy mô cơ hội (`Inference`): mất khoảng `~{fmt_int(m32['opportunity_loss_orders_est'][0])}–{fmt_int(m32['opportunity_loss_orders_est'][1])}` đơn (`~{fmt_num(m32['opportunity_loss_net_rev_billion_est'][0], 2)}–{fmt_num(m32['opportunity_loss_net_rev_billion_est'][1], 2)} tỷ VNĐ` theo Retained AOV `590.990 VNĐ`).",
            ]
            analysis_lines = ["- Điểm gãy chỉ xuất hiện cục bộ ở `mobile-3.2` và hồi phục ngay khi lên `mobile-3.3`, bác bỏ giả thuyết sụt giảm do mùa vụ hay cơ cấu kênh lưu lượng."]
            action_lines = ["- **Khuyến nghị Khẩn 2:** Áp dụng **Canary Rollout (`10%→50%→100%`)** cho mọi bản cập nhật Mobile Checkout, bổ sung telemetry lỗi cổng thanh toán & chuẩn hóa timestamp `events.event_ts` (`CR-16`)."]
            limits_lines = [f"- {tr['cr16_note']}", f"- {tr['missing_telemetry_note']}", f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "KOL_IMPACT":
            tr, cs, ck = self._run_cached_static_tool(
                "T-04", "query_kol_koc_impact", query_kol_koc_impact, {"cohort_group": "clean_16", "include_lag_profile": False},
                ["D_Advanced_Analytics/kol_koc/bg4_02_summary.json", "D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv"],
                {"total_kol_campaigns": 22, "clean_kol_campaigns": 16}, use_cache
            )
            tool_results = [tr]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            rm = tr["raw_metrics"]
            ci = tr["clean_16_incremental"]["ci95_vnd"]
            conclusion = (
                "**Bác bỏ ST-02 (`KPI-20 [CONDITIONAL]`):** Dù Tagged ROAS chỉ đạt `0,48×`, phân tích bán thực nghiệm trên `16` chiến dịch KOL sạch "
                "cho thấy mức tăng ròng dương có ý nghĩa thống kê **`+112,21 triệu VNĐ`/đợt**, với **`69,0%`** rơi vào lưu lượng không gắn mã."
            )
            evidence_lines = [
                f"- Đo trực tiếp gắn mã (`22` chiến dịch `CP021–CP042`, chi phí `{fmt_vnd(rm['total_kol_spend_vnd'])}`): `{fmt_int(rm['total_tagged_sessions'])}` phiên, `{fmt_int(rm['total_tagged_orders'])}` đơn, `{fmt_vnd(rm['total_tagged_net_rev_vnd'])}` (`Tagged ROAS = {fmt_num(rm['tagged_roas'], 2)}×`).",
                f"- Nhóm `16` KOL sạch (`KPI-20 [CONDITIONAL]`): Mean 7d Incremental = **`+{fmt_vnd(rm['clean_mean_7d_incremental_rev_vnd'])}`/đợt** (`95% CI: [+{fmt_vnd(ci[0])} ; +{fmt_vnd(ci[1])}]`); Tổng 7d = **`+{fmt_vnd(rm['clean_sum_7d_incremental_rev_vnd'])}`**; Untagged lift = **`+{fmt_vnd(rm['clean_sum_7d_untagged_lift_vnd'])}` (`{fmt_num(rm['untagged_lift_share_pct'], 1)}%`)**.",
                f"- Kiểm định Placebo (`16` ngày thường ngẫu nhiên): `{fmt_vnd(rm['placebo_mean_7d_rev_vnd'])}`/7 ngày. `6` chiến dịch trùng Siêu sale tách riêng: `{', '.join(tr['overlapping_6_campaigns'])}`.",
            ]
            analysis_lines = ["- Phần lớn khách xem KOL tìm kiếm tự nhiên/trực tiếp trong 7 ngày kế tiếp thay vì bấm link gắn mã ngay lập tức."]
            action_lines = ["- **Khuyến nghị:** Ngừng dùng Last-click UTM làm thước đo duy nhất cho KOL; dùng chỉ số kép Tagged + 7d Untagged Lift, giãn lịch KOL sạch khỏi Siêu sale và chạy Geo-lift/Mã ưu đãi riêng."]
            limits_lines = [f"- {l}" for l in tr["limitations"]] + [f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "ATTRIBUTION_ROAS":
            tr_all, cs, ck = self._run_cached_static_tool(
                "T-03", "query_attribution_roas", query_attribution_roas, {"model": "ALL", "lookback_days": 30, "spend_mode": "both"},
                ["D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv", "D_Advanced_Analytics/attribution/BG4_attribution_results.csv"],
                {"channel_model_rows": 27, "spend_null_rows": 33}, use_cache
            )
            tool_results = [tr_all]
            cache_statuses.append(cs)
            cache_keys.append(ck)
            rm = tr_all["raw_metrics"]
            lc_ch = {r["channel"]: r for r in tr_all["channels"] if r["model"] == "Last-click"}
            pb_ch = {r["channel"]: r for r in tr_all["channels"] if r["model"] == "Position-based"}

            if "email" in norm_q:
                em = lc_ch["Email"]
                conclusion = "**ROAS và CPA của kênh Email là `N/A`** vì `14` chiến dịch Email (`CP043–CP056`) không có dữ liệu chi phí trong `ad_daily_spend`."
                evidence_lines = [
                    f"- Doanh thu thuần phân bổ Last-click của Email: `{fmt_vnd(em['attributed_net_rev_vnd'])}` (`{int(em['attributed_orders']):,}` đơn); Position-based: `{fmt_vnd(pb_ch['Email']['attributed_net_rev_vnd'])}`.",
                    "- Chi phí quảng cáo Email: `NULL` / không có dữ liệu (`ROAS = N/A`, `CPA = N/A`).",
                ]
                analysis_lines = ["- Gán chi phí Email bằng 0 sẽ tạo ra ROAS vô hạn sai bản chất tài chính; do đó chuẩn quản trị bắt buộc trả về `N/A`."]
            else:
                br_lc, br_pb = lc_ch["Google – từ khóa thương hiệu"], pb_ch["Google – từ khóa thương hiệu"]
                rt_lc, rt_pb = lc_ch["Tiếp thị lại"], pb_ch["Tiếp thị lại"]
                gn_pb, fb_pb, tt_pb = pb_ch["Google – từ khóa chung"], pb_ch["Facebook Ads"], pb_ch["TikTok Ads"]
                conclusion = (
                    "**Bác bỏ vế khuyến nghị nhân đôi ngân sách của `ST-01`:** Google Brand & Tiếp thị lại có Last-click ROAS cao nhất nhưng `60%–66%` "
                    "là Khách cũ; khi chuyển sang Position-based, ROAS 2 kênh này giảm `-14,9%..-16,0%` trong khi Prospecting tăng `+28,3%..+29,1%`."
                )
                evidence_lines = [
                    f"- **Google Brand:** Last-click `{fmt_vnd(br_lc['attributed_net_rev_vnd'])}` (`ROAS {fmt_num(br_lc['roas_official'], 2)}×`, `{fmt_num(br_lc['returning_rev_share_pct'], 2)}%` Khách cũ) → Position-based `{fmt_vnd(br_pb['attributed_net_rev_vnd'])}` (`ROAS {fmt_num(br_pb['roas_official'], 2)}×`).",
                    f"- **Tiếp thị lại:** Last-click `{fmt_vnd(rt_lc['attributed_net_rev_vnd'])}` (`ROAS {fmt_num(rt_lc['roas_official'], 2)}×`, `{fmt_num(rt_lc['returning_rev_share_pct'], 2)}%` Khách cũ) → Position-based `{fmt_vnd(rt_pb['attributed_net_rev_vnd'])}` (`ROAS {fmt_num(rt_pb['roas_official'], 2)}×`).",
                    f"- **Kiểm định Khách cũ (`STAT-02`):** $\\chi^2 = {fmt_num(rm['st01_chi2'], 2)}$ ($p < 0,0001$, Cramér's $V = {fmt_num(rm['st01_cramers_v'], 4)}$).",
                    f"- **Prospecting Position-based (New Cust CAC):** `Google – từ khóa chung` `{fmt_vnd(gn_pb['new_cac_official_vnd'])}` (`ROAS {fmt_num(gn_pb['roas_official'], 2)}×`), `Facebook Ads` `{fmt_vnd(fb_pb['new_cac_official_vnd'])}` (`{fmt_num(fb_pb['roas_official'], 2)}×`), `TikTok Ads` `{fmt_vnd(tt_pb['new_cac_official_vnd'])}` (`{fmt_num(tt_pb['roas_official'], 2)}×`).",
                    f"- **Độ nhạy `33` ngày `spend_vnd NULL`:** Chi phí chính thức (giữ `NULL`) = **`{fmt_vnd(rm['spend_official_vnd'])}`** vs Độ nhạy CPC = **`{fmt_vnd(rm['spend_sensitivity_vnd'])}`** (`+{fmt_vnd(rm['spend_sensitivity_diff_vnd'])}`, `+{fmt_num(rm['spend_sensitivity_diff_pct'], 2)}%`, không đảo thứ hạng kênh).",
                ]
                analysis_lines = ["- Last-click thổi phồng vai trò chốt đơn cuối phễu trên nhóm khách hàng vốn đã quen thuộc thương hiệu."]
            action_lines = ["- **Khuyến nghị:** Chuyển báo cáo điều hành sang **Position-based + New Customer CAC**; không nhân đôi ngân sách Brand/Retargeting khi chưa có thử nghiệm Geo-lift/Holdout."]
            limits_lines = [
                f"- {tr_all['spend_null_summary']['rule']} {tr_all['spend_null_summary']['email_note']}",
                "- Giới hạn dữ liệu: thiếu `view-through` và `86,25%` phiên thiếu `customer_id`.",
                f"- Attributed ROAS không phải iROAS và không phải POAS (`KPI-21 = BLOCKED`). {TOTAL_VALIDATED_DISCLAIMER}",
            ]

        else:
            # OUT_OF_SCOPE_UNKNOWN — Safe Rejection, ZERO fallback to BG5 default report
            oos_detail = plan.get("out_of_scope_entity_reason")
            tool_results = [
                {
                    "tool_id": "NONE",
                    "tool_name": "safe_out_of_scope_guardrail",
                    "status": "REJECT_INSUFFICIENT_EVIDENCE",
                    "source_tables": [],
                    "row_counts": {},
                    "python_calc_functions": ["safe_out_of_scope_guardrail"],
                    "citations": ["A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv"],
                }
            ]
            cache_statuses.append("BYPASS_REJECTED")
            cache_keys.append("NONE")
            conclusion = "**`REJECT_INSUFFICIENT_EVIDENCE` — Không có dữ liệu/bằng chứng trong phạm vi dự án `CM-GRW-DA-10` để trả lời câu hỏi này.**"
            if oos_detail:
                evidence_lines = [
                    f"- Nội dung câu hỏi yêu cầu **{oos_detail}**, nằm ngoài 10 bảng dữ liệu nội bộ D2C Website Coolmate (`01/01/2024 – 31/12/2025`).",
                    "- Hệ thống tuyệt đối không suy đoán, không tự tạo số liệu giả và không dùng báo cáo mặc định để thay thế.",
                ]
            else:
                evidence_lines = [
                    "- Câu hỏi không khớp các miền chỉ số và bảng dữ liệu được phê duyệt (`Q1–Q8`, kỳ `01/01/2024 – 31/12/2025`).",
                    "- Hệ thống dừng xử lý an toàn, không trả về kết quả cũ hay báo cáo tổng hợp mặc định.",
                ]
            analysis_lines = ["- Cơ chế kiểm soát `Input/Output Guardrail` chặn toàn bộ truy vấn ngoài phạm vi để đảm bảo độ tin cậy kiểm toán 100%."]
            action_lines = ["- **Khuyến nghị:** Vui lòng đặt câu hỏi về Doanh thu/Đơn hàng, Chuyển đổi theo Thiết bị/Kỳ thời gian, Attribution & ROAS, KOL/KOC, Phễu 5 bước, Trả hàng/Size `v2`, Cohort/Freeship `299k` hoặc Mô phỏng ngân sách `Q8`."]
            limits_lines = ["- Không suy đoán ngoài dữ liệu đã kiểm chứng (`0` hallucination)."]

        for tr in tool_results:
            for c in tr.get("citations", []):
                if c not in citations:
                    citations.append(c)

        sec3_combined_lines = analysis_lines + action_lines
        tools_called_list = [tr.get("tool_id", "NONE") for tr in tool_results]
        response_md = "\n".join(
            [
                f"### 1. Kết luận ngắn gọn\n{conclusion}",
                "\n### 2. Bằng chứng dữ liệu (`Evidence`)\n" + "\n".join(evidence_lines),
                "\n### 3. Diễn giải & Khuyến nghị (`Insight & Recommendation`)\n" + "\n".join(sec3_combined_lines),
                "\n### 4. Giới hạn, Caveat & Trạng thái KPI\n" + "\n".join(limits_lines),
                "\n### 5. Nguồn trích dẫn (`Citations`)\n"
                + f"- Công cụ gọi: `{', '.join(tools_called_list)}`\n"
                + "\n".join(f"- `{c}`" for c in citations),
            ]
        )

        validation = PythonValidationLayerV12.validate_response(
            plan=plan,
            tool_results=tool_results,
            response_text=response_md,
            required_tags=req_tags,
        )

        resp_sha = hashlib.sha256(response_md.encode("utf-8")).hexdigest()
        answer_ref = f"ANS-{resp_sha[:12].upper()}"

        agg_sources: list[str] = []
        agg_rows: dict[str, Any] = {}
        agg_calcs: list[str] = []
        for tr in tool_results:
            for st_tbl in tr.get("source_tables", []):
                if st_tbl not in agg_sources:
                    agg_sources.append(st_tbl)
            for rk, rv in tr.get("row_counts", {}).items():
                agg_rows[rk] = rv
            for fn in tr.get("python_calc_functions", []):
                if fn not in agg_calcs:
                    agg_calcs.append(fn)

        cache_summary = "HIT" if (cache_statuses and all(s == "HIT" for s in cache_statuses)) else (
            "BYPASS_REJECTED" if cache_statuses == ["BYPASS_REJECTED"] else "MISS"
        )

        execution_trace = {
            "execution_id": exec_id,
            "timestamp_utc7": ts_str,
            "assistant_version": self.VERSION,
            "original_question": question,
            "normalized_question": norm_q,
            "detected_intent": intent,
            "query_plan": {
                "plan_id": plan_id,
                "requested_metrics": plan["requested_metrics"],
                "calculations": plan["calculations"],
            },
            "date_filters": df_info,
            "dimension_filters": dim_info,
            "data_query_tools_called": [
                {"tool_id": tr.get("tool_id"), "tool_name": tr.get("tool_name", tr.get("tool_id"))}
                for tr in tool_results
            ],
            "source_tables": agg_sources,
            "row_counts": agg_rows,
            "python_calculation_functions": agg_calcs,
            "validation_result": validation,
            "cache": {
                "status": cache_summary,
                "per_tool_status": cache_statuses,
                "cache_keys_sha256": cache_keys,
            },
            "final_answer_reference": {
                "answer_id": answer_ref,
                "response_sha256": resp_sha,
            },
        }

        if self.trace_log_path is not None:
            try:
                self.trace_log_path.parent.mkdir(parents=True, exist_ok=True)
                with open(self.trace_log_path, "a", encoding="utf-8") as lf:
                    lf.write(json.dumps(execution_trace, ensure_ascii=False) + "\n")
            except OSError:
                pass

        return {
            "execution_id": exec_id,
            "execution_trace": execution_trace,
            "intent": intent,
            "plan_id": plan_id,
            "tools_called": tools_called_list,
            "validation": validation,
            "response": response_md,
            "tool_results": tool_results,
            "analysis_lines": analysis_lines,
            "action_lines": action_lines,
        }
