"""
Area C — G – AI GROWTH ASSISTANT (Integrated 6-Block Executive UI Module — v1.1 Dynamic Query Routing).
Uses CoolmateGrowthAssistantV12 (G_AI_Agent/query_tools_v1_2) with:
- Dynamic Vietnamese Query Planner & Date/Dimension Filters (quarters, months, custom ranges, period comparisons, device conversion)
- Live Read-Only Phase-3 Parquet Analytical Tool (T-09) + Approved Tools (T-01..T-08)
- Parameterized SHA-256 Query Cache (zero cross-query stale reuse)
- PythonValidationLayerV12 & Per-Turn ExecutionTrace (Unique Execution ID)
- Zero edits to BG7 v1.0 APPROVED (G_AI_Agent/query_tools/*, demo/*).
"""

from __future__ import annotations

import difflib
import html
import json
import re
from datetime import datetime
from typing import Any

import streamlit as st

from G_AI_Agent.query_tools.data_query_tools import (
    TOTAL_VALIDATED_DISCLAIMER,
    query_business_performance,
    query_returns_and_size_chart,
)
from G_AI_Agent.query_tools.growth_assistant import fmt_int, fmt_num, fmt_vnd
from G_AI_Agent.query_tools_v1_2.growth_assistant_v1_2 import CoolmateGrowthAssistantV12
from Unified_App.formula_explainer import build_turn_explanations, explain_term_for_turn
from Unified_App.views.overview_view import render_common_header


@st.cache_resource
def get_assistant_v12() -> CoolmateGrowthAssistantV12:
    return CoolmateGrowthAssistantV12()


@st.cache_resource
def get_executive_snapshot() -> dict[str, Any]:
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

SIDEBAR_GROUP_META: dict[str, tuple[str, str]] = {
    "📊 Tra cứu KPI": ("Tra cứu KPI", ":material/bar_chart:"),
    "📣 So sánh kênh": ("So sánh kênh", ":material/hub:"),
    "📦 Trả hàng": ("Trả hàng", ":material/assignment_return:"),
    "🛒 Phân tích phễu": ("Phân tích phễu", ":material/filter_alt:"),
    "💰 Ngân sách": ("Ngân sách", ":material/account_balance_wallet:"),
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
    "PERIOD_COMPARISON_ANALYSIS": "Đối chiếu Biến động Kỳ Thời gian (T-09 Live)",
    "DEVICE_CONVERSION_ANALYSIS": "Phân tích Chuyển đổi theo Thiết bị (T-09 Live)",
    "DIMENSION_BREAKDOWN_ANALYSIS": "Phân rã Chỉ số theo Chiều Phân tích (T-09 Live)",
    "BUSINESS_KPI_LOOKUP": "Tra cứu Chỉ số Kinh doanh theo Kỳ lọc (T-09 Live)",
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
    "GUARDRAIL_OUT_OF_SCOPE_DATE": "Kiểm soát Phạm vi Kỳ Dữ liệu",
    "GUARDRAIL_READ_ONLY": "Kiểm soát Chế độ Chỉ đọc",
    "OUT_OF_SCOPE_UNKNOWN": "Ngoài Phạm vi Dữ liệu Phê duyệt",
}

INTENT_ANALYTICAL_NOTES: dict[str, str] = {
    "PERIOD_COMPARISON_ANALYSIS": "Các chỉ số chênh lệch tuyệt đối và tỷ lệ tăng trưởng được tính trực tiếp từ dữ liệu Parquet đã làm sạch theo đúng hai kỳ đối chiếu.",
    "DEVICE_CONVERSION_ANALYSIS": "Tỷ lệ chuyển đổi phiên (`KPI-03 Session CVR`) được tính theo số phiên có ít nhất một đơn giao thành công chia cho tổng số phiên hợp lệ của từng nhóm thiết bị trong đúng kỳ lọc.",
    "DIMENSION_BREAKDOWN_ANALYSIS": "Phân rã chỉ số theo chiều phân tích được tổng hợp trực tiếp trên tập đơn hàng đã giao thuộc khung thời gian truy vấn.",
    "BUSINESS_KPI_LOOKUP": "Các chỉ số tổng hợp được tính trực tiếp trên tập dữ liệu sạch Phase 3 trong đúng khung ngày lọc.",
    "ATTRIBUTION_ROAS": "Mô hình Chạm cuối (*Last-click*) thường thổi phồng vai trò của kênh thu hoạch khách cũ ở cuối phễu; trong khi mô hình Theo vị trí (*Position-based*) phản ánh công bằng hơn năng lực thu hút khách mới (*Prospecting*).",
    "KOL_IMPACT": "Đo lường KOL chỉ qua đường dẫn gắn mã (*Tagged UTM*) bỏ sót phần lớn khách xem nội dung rồi tự tìm kiếm thương hiệu sau đó (*Untagged Lift* 7 ngày).",
    "FUNNEL_MOBILE": "Phép đối chứng với máy tính để bàn (*DiD*) và kiểm định phân tầng theo kênh (*CMH*) giúp loại trừ giả thuyết nhiễu do mùa vụ hay thay đổi nguồn lưu lượng.",
    "RETURNS_SIZE_V2": "Phân loại MECE 7 nhóm bóc tách rõ lỗi kích cỡ/sản phẩm khỏi lý do khách đổi ý; phép đối chứng `v2` vs `v1` cô lập trực tiếp điểm nghẽn vận hành.",
    "COHORT_LTV": "So sánh theo nhóm khách cùng kỳ (*Cohort*) tách riêng tập khách bị cắt phải (*Censored*) để không làm sai lệch tỷ lệ mua lại và LTV.",
    "COHORT_FREESHIP_299K": "Hiện tượng gom đơn tại ngưỡng (*Bunching*) là bằng chứng hành vi mô tả trên dữ liệu lịch sử một chính sách, không đồng nghĩa với quan hệ nhân quả.",
    "BUDGET_SIMULATION_Q8": "Kết quả mô phỏng phụ thuộc trực tiếp vào hệ số tăng thêm thực (*Incrementality*) của từng kênh quảng cáo.",
    "EXECUTIVE_ST07": "Nguyên tắc điều hành cốt lõi là vá điểm rò rỉ vận hành trước khi mở rộng phễu marketing.",
    "OUT_OF_SCOPE_UNKNOWN": "Hệ thống chỉ trả lời dựa trên dữ liệu đã kiểm chứng trong dự án, tuyệt đối không ước đoán hay sinh số liệu ngoài phạm vi.",
}

TURN_METRIC_LABELS: dict[str, tuple[str, str]] = {
    "net_revenue_vnd": ("Doanh thu thuần", "vnd"),
    "delivered_orders": ("Đơn giao thành công", "int"),
    "session_cvr_pct": ("Tỷ lệ chuyển đổi (CVR)", "pct"),
    "spend_official_vnd": ("Chi phí QC (Official)", "vnd"),
    "ad_spend_vnd": ("Chi phí QC (Official)", "vnd"),
    "kpi_08a_overall_pct": ("Tỷ lệ đơn hoàn trả (KPI-08A)", "pct"),
    "kpi_08c_proxy_pct": ("Tỷ lệ phiếu trả (KPI-08C PROXY)", "pct"),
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
    "L6_CUSTOMER_REMORSE": "L6 • Khách đổi ý / Đặt nhầm",
    "L7_OTHER": "L7 • Lý do khác",
}


def extract_turn_kpi_cards(tool_results: list[dict[str, Any]], max_cards: int = 4) -> list[tuple[str, str]]:
    """Extract query-specific KPI mini-cards strictly from the active turn's tool_results."""
    if not tool_results:
        return []

    tr0 = tool_results[0]
    q_mode = tr0.get("query_mode")

    # 1. Dynamic cards for Live Device Conversion (e.g. TEST B Q4/2025 Mobile vs Desktop)
    if q_mode == "LIVE_DEVICE_CONVERSION":
        comp = tr0.get("comparison")
        rows = tr0.get("rows", [])
        if comp and len(rows) >= 2:
            mob = next((r for r in rows if r["device"] == "Mobile"), rows[0])
            dsk = next((r for r in rows if r["device"] == "Desktop"), rows[-1])
            diff_pp = comp["diff_mobile_minus_desktop_pp"]
            sign = "+" if diff_pp > 0 else ""
            return [
                (f"Session CVR • Mobile ({fmt_int(mob['sessions'])} phiên)", f"{fmt_num(mob['session_cvr_pct'], 2)}%"),
                (f"Session CVR • Desktop ({fmt_int(dsk['sessions'])} phiên)", f"{fmt_num(dsk['session_cvr_pct'], 2)}%"),
                ("Chênh lệch tuyệt đối (Mobile − Desktop)", f"{sign}{fmt_num(diff_pp, 2)} pp ({sign}{fmt_num(diff_pp, 4)} pp)"),
                ("Nhóm có CVR thấp hơn", str(comp["lower_conversion_device"])),
            ]

    # 2. Dynamic cards for Live Period Comparison (e.g. TEST A 2024 vs 2025)
    if q_mode == "LIVE_PERIOD_COMPARISON":
        deltas = tr0.get("deltas", [])
        cards: list[tuple[str, str]] = []
        for d in deltas:
            if d["is_rate"]:
                sign = "+" if d["abs_diff_pp"] > 0 else ""
                cards.append((f"{d['metric_label']} ({d['p2_label']})", f"{fmt_num(d['p2_value'], 2)}% ({sign}{fmt_num(d['abs_diff_pp'], 2)} pp)"))
            elif d["unit"] == "vnd":
                sign = "+" if d["abs_diff"] > 0 else ""
                gsign = "+" if (d["growth_pct"] or 0) > 0 else ""
                cards.append((f"{d['metric_label']} ({d['p2_label']})", fmt_vnd(d["p2_value"])))
                cards.append((f"Chênh lệch & Tăng trưởng ({d['p2_label']} vs {d['p1_label']})", f"{sign}{fmt_vnd(d['abs_diff'])} ({gsign}{fmt_num(d['growth_pct'] or 0, 2)}%)"))
            else:
                sign = "+" if d["abs_diff"] > 0 else ""
                gsign = "+" if (d["growth_pct"] or 0) > 0 else ""
                cards.append((f"{d['metric_label']} ({d['p2_label']})", fmt_int(d["p2_value"])))
                cards.append((f"Chênh lệch & Tăng trưởng ({d['p2_label']} vs {d['p1_label']})", f"{sign}{fmt_int(d['abs_diff'])} ({gsign}{fmt_num(d['growth_pct'] or 0, 2)}%)"))
            if len(cards) >= max_cards:
                return cards[:max_cards]
        if cards:
            return cards[:max_cards]

    # 3. Standard fallback for T-01..T-08 & KPI Summary
    cards = []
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
    if not tool_results:
        return ""

    tr0 = tool_results[0]
    t_kind = tr0.get("table_kind")

    # 1. Live Device Conversion Table (TEST B & any filtered device query)
    if t_kind == "device_conversion" and tr0.get("rows"):
        dfa = tr0.get("date_filter_applied", {})
        rows_html = []
        for r in tr0["rows"]:
            rows_html.append(
                f"<tr>"
                f"<td><b>{html.escape(str(r['device']))}</b></td>"
                f"<td class='num'>{fmt_int(r['sessions'])}</td>"
                f"<td class='num'>{fmt_num(r['traffic_share_pct'], 2)}%</td>"
                f"<td class='num'>{fmt_int(r['converted_sessions'])}</td>"
                f"<td class='num'><b>{fmt_num(r['session_cvr_pct'], 4)}%</b> ({fmt_num(r['session_cvr_pct'], 2)}%)</td>"
                f"</tr>"
            )
        return (
            "<div class='pro-table-wrap'><table class='pro-table'>"
            "<thead><tr>"
            f"<th>Thiết bị ({html.escape(str(dfa.get('label', '')))})</th>"
            "<th class='num'>Số phiên (KPI-01)</th>"
            "<th class='num'>Tỷ trọng phiên</th>"
            "<th class='num'>Số phiên có đơn giao</th>"
            "<th class='num'>Session CVR (KPI-03)</th>"
            "</tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody></table></div>"
        )

    # 2. Live Period Comparison Table (TEST A & any period comparison query)
    if t_kind == "period_comparison" and tr0.get("deltas"):
        deltas = tr0["deltas"]
        p1_lbl = deltas[0]["p1_label"]
        p2_lbl = deltas[0]["p2_label"]
        rows_html = []
        for d in deltas:
            if d["is_rate"]:
                v1_s = f"{fmt_num(d['p1_value'], 4)}%"
                v2_s = f"{fmt_num(d['p2_value'], 4)}%"
                sign = "+" if d["abs_diff_pp"] > 0 else ""
                diff_s = f"{sign}{fmt_num(d['abs_diff_pp'], 4)} pp"
                gr_s = f"{'+' if (d['relative_change_pct'] or 0) > 0 else ''}{fmt_num(d['relative_change_pct'] or 0, 2)}% (tương đối)"
            elif d["unit"] == "vnd":
                v1_s = fmt_vnd(d["p1_value"])
                v2_s = fmt_vnd(d["p2_value"])
                sign = "+" if d["abs_diff"] > 0 else ""
                diff_s = f"{sign}{fmt_vnd(d['abs_diff'])}"
                gsign = "+" if (d["growth_pct"] or 0) > 0 else ""
                gr_s = f"{gsign}{fmt_num(d['growth_pct'] or 0, 2)}%"
            else:
                v1_s = fmt_int(d["p1_value"])
                v2_s = fmt_int(d["p2_value"])
                sign = "+" if d["abs_diff"] > 0 else ""
                diff_s = f"{sign}{fmt_int(d['abs_diff'])}"
                gsign = "+" if (d["growth_pct"] or 0) > 0 else ""
                gr_s = f"{gsign}{fmt_num(d['growth_pct'] or 0, 2)}%"
            rows_html.append(
                f"<tr>"
                f"<td><b>{html.escape(d['metric_label'])}</b></td>"
                f"<td class='num'>{v1_s}</td>"
                f"<td class='num'>{v2_s}</td>"
                f"<td class='num'><b>{diff_s}</b></td>"
                f"<td class='num'><b>{gr_s}</b></td>"
                f"</tr>"
            )
        return (
            "<div class='pro-table-wrap'><table class='pro-table'>"
            "<thead><tr>"
            "<th>Chỉ tiêu so sánh</th>"
            f"<th class='num'>{html.escape(p1_lbl)}</th>"
            f"<th class='num'>{html.escape(p2_lbl)}</th>"
            "<th class='num'>Chênh lệch tuyệt đối</th>"
            "<th class='num'>Tỷ lệ tăng trưởng</th>"
            "</tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody></table></div>"
        )

    # 3. Live Dimension Breakdown Table (City / Customer Type)
    if t_kind == "dimension_breakdown" and tr0.get("rows"):
        dim_vi = tr0.get("dimension_name_vi", "Phân khúc")
        rows_html = []
        for r in tr0["rows"][:8]:
            rows_html.append(
                f"<tr>"
                f"<td><b>{html.escape(str(r['group_label']))}</b></td>"
                f"<td class='num'>{fmt_int(r['delivered_orders'])}</td>"
                f"<td class='num'>{fmt_vnd(r['net_revenue_vnd'])}</td>"
                f"<td class='num'>{fmt_num(r['rev_share_pct'], 2)}%</td>"
                f"</tr>"
            )
        return (
            "<div class='pro-table-wrap'><table class='pro-table'>"
            "<thead><tr>"
            f"<th>{html.escape(dim_vi)}</th>"
            "<th class='num'>Đơn giao thành công</th>"
            "<th class='num'>Doanh thu thuần</th>"
            "<th class='num'>Tỷ trọng doanh thu</th>"
            "</tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody></table></div>"
        )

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
                "S3_Countertest_ST01_Double_Brand_Retarg": "S3 • Nhân đôi Brand/Retarg (ST-01)",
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

    analysis_lines: list[str] = []
    action_lines: list[str] = []
    for line in [ln.strip() for ln in sec3_combined.splitlines() if ln.strip()]:
        low = line.lower()
        if any(k in low for k in ["khuyến nghị", "hành động", "lưu ý nghiệp vụ", "cần phê duyệt", "vui lòng đặt câu hỏi"]):
            cleaned_act = re.sub(r"^-\s*\*\*Khuyến nghị(?:\s+[^:*]+)?:\*\*\s*", "- ", line)
            action_lines.append(cleaned_act)
        else:
            analysis_lines.append(line)

    base_note = INTENT_ANALYTICAL_NOTES.get(intent, "")
    # Use query-specific analysis lines directly when available (no static boilerplate repetition!)
    sec3_analysis = "\n".join(analysis_lines) if analysis_lines else base_note
    sec4_action = "\n".join(action_lines) if action_lines else sec3_combined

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
    }


def suggest_nearest_questions(user_query: str, top_k: int = 3) -> list[dict[str, str]]:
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
        for fid in ["bg_01", "kp_01", "rt_02"]:
            if fid not in {x["id"] for x in top} and len(top) < top_k:
                top.append(next(x for x in SUGGESTION_CATALOG if x["id"] == fid))
    return top[:top_k]


def format_display_markdown_from_result(result: dict[str, Any]) -> str:
    if result["validation"]["verdict"] == "FAIL":
        return (
            "### ❌ Chặn Đầu ra bởi `PythonValidationLayerV12` (`FAIL`)\n"
            f"- Phát hiện lỗi đối chiếu số liệu hoặc thiếu nhãn bắt buộc: "
            f"`{json.dumps(result['validation']['errors'], ensure_ascii=False)}`\n"
            "- Hệ thống từ chối hiển thị nội dung chưa đạt kiểm chứng."
        )
    return result["response"]


def build_markdown_export(messages: list[dict[str, Any]]) -> str:
    lines = [
        "# LỊCH SỬ HỘI THOẠI – COOLMATE ANALYTICS AGENT (`Unified App v1.1 – Port 8500 | Backend v1.2`)",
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
            exec_id = meta.get("execution_id", "N/A")
            verdict = meta.get("validation", {}).get("verdict", "N/A")
            intent = meta.get("intent", "N/A")
            tools = ", ".join(meta.get("tools_called", []))
            cache_st = meta.get("execution_trace", {}).get("cache", {}).get("status", "N/A")
            lines.append(
                f"### Trợ lý AI (`Execution ID: {exec_id}` | `Verdict: {verdict}` | `Intent: {intent}` | `Tools: {tools}` | `Cache: {cache_st}`)"
            )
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
                    "execution_id": meta.get("execution_id"),
                    "question": current_q,
                    "intent": meta.get("intent"),
                    "plan_id": meta.get("plan_id"),
                    "tools_called": meta.get("tools_called", []),
                    "validation": meta.get("validation", {}),
                    "execution_trace": meta.get("execution_trace", {}),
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
        "assistant_version": "COOLMATE ANALYTICS AGENT Unified App v1.1 (BG7 Backend v1.2 Dynamic Query Planner)",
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


def process_user_question(question: str) -> None:
    with st.spinner("Đang phân tích Query Plan, truy vấn dữ liệu Parquet sạch và kiểm chứng PythonValidationLayerV12..."):
        assistant = get_assistant_v12()
        result = assistant.answer(question)
        displayed_md = format_display_markdown_from_result(result)
        suggestions = (
            suggest_nearest_questions(question, top_k=3)
            if result["intent"] == "OUT_OF_SCOPE_UNKNOWN"
            else []
        )
        formula_bundle = build_turn_explanations(
            exec_id=result["execution_id"],
            intent=result["intent"],
            response_text=displayed_md,
            tool_results=result["tool_results"],
            execution_trace=result["execution_trace"],
        )
        meta_payload = {
            "execution_id": result["execution_id"],
            "execution_trace": result["execution_trace"],
            "intent": result["intent"],
            "plan_id": result["plan_id"],
            "tools_called": result["tools_called"],
            "validation": result["validation"],
            "tool_results": result["tool_results"],
            "suggestions": suggestions,
            "formula_bundle": formula_bundle,
        }
        st.session_state["uni_chat_messages"].append({"role": "user", "content": question})
        st.session_state["uni_chat_messages"].append(
            {"role": "assistant", "content": displayed_md, "meta": meta_payload}
        )


def _render_contextual_formula_section(
    msg_idx: int,
    exec_id: str,
    intent: str,
    content: str,
    meta: dict[str, Any],
) -> None:
    """
    Render clickable Contextual Formula Explanation chips (hover tooltip on desktop,
    click/tap toggle for desktop & mobile) and bounded scrollable 5-part explanation panels
    with individual Close buttons. Bound strictly to (msg_idx, exec_id).
    """
    bundle = meta.get("formula_bundle")
    if not bundle or bundle.get("execution_id") != exec_id:
        bundle = build_turn_explanations(
            exec_id=exec_id,
            intent=intent,
            response_text=content,
            tool_results=meta.get("tool_results", []),
            execution_trace=meta.get("execution_trace", {}),
        )
        meta["formula_bundle"] = bundle

    detected_terms: list[dict[str, Any]] = bundle.get("detected_terms", [])
    if not detected_terms:
        return

    open_key = f"uni_open_formulas_{msg_idx}_{exec_id}"
    if open_key not in st.session_state:
        st.session_state[open_key] = []
    open_list: list[str] = list(st.session_state[open_key])

    st.markdown(
        f"""
        <div class="formula-strip-box">
            <div class="formula-strip-title">
                <span>📐 Giải thích Công thức &amp; Thuật ngữ theo Ngữ cảnh ({len(detected_terms)} thuật ngữ • {html.escape(exec_id)})</span>
                <span class="formula-strip-hint">Di chuột xem tóm tắt • Nhấn/chạm mở panel chi tiết (hỗ trợ mở nhiều panel cùng lúc)</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Responsive chip rows (up to 4 chips per row -> wraps cleanly on laptop/mobile)
    cols_per_row = 4
    for r_start in range(0, len(detected_terms), cols_per_row):
        chunk = detected_terms[r_start : r_start + cols_per_row]
        chip_cols = st.columns(cols_per_row)
        for c_i, term_item in enumerate(chunk):
            tid = term_item["term_id"]
            is_open = tid in open_list
            btn_prefix = "▾ " if is_open else "ⓘ "
            with chip_cols[c_i]:
                if st.button(
                    f"{btn_prefix}{term_item['label']}",
                    key=f"fchip_{msg_idx}_{exec_id}_{tid}",
                    type="primary" if is_open else "secondary",
                    use_container_width=True,
                    help=f"{term_item['short_hover']} (Nhấn để {'đóng' if is_open else 'xem 5 mục giải thích chi tiết'} • {exec_id})",
                ):
                    cur = list(st.session_state.get(open_key, []))
                    if tid in cur:
                        cur.remove(tid)
                    else:
                        cur.append(tid)
                    st.session_state[open_key] = cur
                    st.rerun()

    if len(open_list) > 1:
        if st.button(
            f"✕ Đóng tất cả {len(open_list)} panel công thức đang mở",
            key=f"fclose_all_{msg_idx}_{exec_id}",
            type="secondary",
        ):
            st.session_state[open_key] = []
            st.rerun()

    explanations_map: dict[str, dict[str, Any]] = bundle.get("explanations", {})
    for tid in list(open_list):
        exp = explanations_map.get(tid)
        if not exp:
            exp = explain_term_for_turn(
                term_id=tid,
                exec_id=exec_id,
                intent=intent,
                response_text=content,
                tool_results=meta.get("tool_results", []),
                execution_trace=meta.get("execution_trace", {}),
            )

        with st.container(border=True, key=f"fpanel_{msg_idx}_{exec_id}_{tid}"):
            top_l, top_r = st.columns([5.2, 1.0])
            with top_l:
                st.markdown(
                    f"""
                    <div class="fpanel-head">
                        <span class="fpanel-title">📐 {html.escape(exp.get('display_name', tid))}</span>
                        <div class="fpanel-badges">
                            <span class="fpanel-badge">{html.escape(exp.get('category', 'Thuật ngữ'))}</span>
                            <span class="fpanel-badge fpanel-badge-pink">🆔 {html.escape(exec_id)}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with top_r:
                if st.button(
                    "✕ Đóng",
                    key=f"fclose_{msg_idx}_{exec_id}_{tid}",
                    type="secondary",
                    use_container_width=True,
                    help="Đóng panel giải thích này",
                ):
                    cur = [x for x in st.session_state.get(open_key, []) if x != tid]
                    st.session_state[open_key] = cur
                    st.rerun()

            # Bounded height scrollable body (does not cover the full AI answer)
            with st.container(height=240, border=False, key=f"fscroll_{msg_idx}_{exec_id}_{tid}"):
                if exp.get("status") != "OK":
                    st.warning(
                        f"**Chưa có định nghĩa được phê duyệt:** {exp.get('meaning_vi', '')} "
                        f"({exp.get('limits_vi', '')})"
                    )
                else:
                    secs = exp["sections"]
                    st.markdown('<div class="fsec-label">1. Thuật ngữ có nghĩa là gì?</div>', unsafe_allow_html=True)
                    st.markdown(secs["1_meaning"])
                    st.markdown('<div class="fsec-label">2. Công thức / Cách tính</div>', unsafe_allow_html=True)
                    st.markdown(secs["2_formula"])
                    st.markdown('<div class="fsec-label fsec-label-pink">3. Ý nghĩa của kết quả hiện tại</div>', unsafe_allow_html=True)
                    st.markdown(secs["3_current_significance"])
                    st.markdown('<div class="fsec-label fsec-label-pink">4. Ví dụ dựa trên số liệu của câu trả lời hiện tại</div>', unsafe_allow_html=True)
                    st.markdown(secs["4_current_example"])
                    st.markdown('<div class="fsec-label">5. Giới hạn và những điều không thể kết luận</div>', unsafe_allow_html=True)
                    st.markdown(secs["5_limitations"])


def render_assistant_message(msg_idx: int, content: str, meta: dict[str, Any]) -> None:
    verdict = meta["validation"]["verdict"]
    errors = meta["validation"].get("errors", [])
    intent = meta["intent"]
    exec_id = meta.get("execution_id", "N/A")
    trace = meta.get("execution_trace", {})
    cache_st = trace.get("cache", {}).get("status", "N/A")
    ans_ref = trace.get("final_answer_reference", {}).get("answer_id", "N/A")
    intent_vi = INTENT_VI_LABELS.get(intent, intent)
    tools_str = ", ".join(meta["tools_called"]) if meta["tools_called"] else "NONE"

    if verdict == "PASS":
        pill_html = '<span class="verdict-pill-pass">✅ Đạt kiểm chứng (PASS) • Live Computed &amp; Verified</span>'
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
                    <span class="ai-name">🟣 Coolmate AI Growth Assistant v1.2</span>
                    <span class="ai-intent-tag">{html.escape(intent_vi)}</span>
                    <span class="ai-intent-tag">🆔 {html.escape(exec_id)}</span>
                    <span class="ai-intent-tag">⚡ Cache: {html.escape(cache_st)}</span>
                </div>
                {pill_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if verdict == "FAIL" or errors:
            st.error(
                f"PythonValidationLayerV12 chặn lỗi ({verdict}): "
                f"{'; '.join(errors) if errors else 'Không đạt đối chiếu số học.'}"
            )
            st.markdown(content)
        else:
            parsed = parse_six_response_blocks(content, intent)
            if not parsed.get("is_structured"):
                st.markdown(content)
            else:
                with st.container(border=True, key=f"sec_exec_{msg_idx}"):
                    st.markdown(
                        '<div class="resp-sec-header"><span class="resp-sec-title">01 • Kết luận điều hành</span></div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(parsed["exec_conclusion"])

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

                chips = [f'<span class="cite-chip cite-chip-tool">🔖 Ref: {html.escape(ans_ref)}</span>']
                if parsed["tools_label"]:
                    chips.append(
                        f'<span class="cite-chip cite-chip-tool">🛠️ Công cụ truy vấn: {html.escape(parsed["tools_label"])}</span>'
                    )
                for cf in parsed["cite_files"]:
                    chips.append(f'<span class="cite-chip">📄 {html.escape(cf)}</span>')
                chips_joined = "".join(chips)
                with st.container(border=True, key=f"sec_cit_{msg_idx}"):
                    st.markdown(
                        f'<div class="resp-sec-header"><span class="resp-sec-title">06 • Nguồn trích dẫn</span></div>'
                        f'<div class="chip-row">{chips_joined}</div>',
                        unsafe_allow_html=True,
                    )

                _render_contextual_formula_section(
                    msg_idx=msg_idx,
                    exec_id=exec_id,
                    intent=intent,
                    content=content,
                    meta=meta,
                )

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
                        st.session_state["uni_selected_qid"] = sug["id"]
                        st.session_state["uni_pending_prompt"] = sug["question"]
                        st.rerun()

        with st.expander(
            f"🔍 Execution Trace & PythonValidationLayer ({exec_id} | {badge} | Intent: {intent} | Tools: {tools_str} | Cache: {cache_st})"
        ):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Execution ID", exec_id)
            c2.metric("Validation Verdict", verdict)
            c3.metric("Query Plan", str(trace.get("query_plan", {}).get("plan_id", meta.get("plan_id", "N/A"))))
            c4.metric("Cache Status", f"{cache_st} ({tools_str})")
            if errors:
                st.error(f"Chi tiết lỗi Validation: {errors}")
            st.json(trace if trace else meta)


def render_g_assistant_page() -> None:
    render_common_header(
        title="G • Coolmate AI Growth Assistant v1.2 (Dynamic Query Routing & Execution Trace)",
        subtitle=(
            "Query Planner Động • Công cụ Live Parquet T-09 + T-01..T-08 • Cache theo Tham số SHA-256 • "
            "Execution ID Riêng Mỗi Lượt • Bảo toàn 100% Hội thoại khi Chuyển Trang"
        ),
        badge_label="Hạng mục G • Engine v1.2",
    )

    snap = get_executive_snapshot()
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
        <div class="gov-strip">
            <div class="gov-item gov-item-purple">
                <b>🛡️ Quy tắc Kiểm soát Dữ liệu &amp; KPI:</b> Lọc loại <code>2</code> đơn ngày <code>2026-01-01</code> tại tầng truy vấn (<code>CR-07</code>);
                <code>0</code> nhân bản bản ghi (<code>CR-05 Pre-Agg</code>) •
                <code>KPI-08B = BLOCKED</code> | <code>KPI-21 = BLOCKED</code> | <code>KPI-08C = PROXY</code> | <code>KPI-20 &amp; Q8 = CONDITIONAL</code>.
            </div>
            <div class="gov-item gov-item-pink">
                <b>⚠️ Lưu ý doanh thu:</b> {TOTAL_VALIDATED_DISCLAIMER}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if len(st.session_state["uni_chat_messages"]) == 0:
        st.markdown(
            """
            <div class="welcome-card">
                <span class="welcome-eyebrow">✨ TRỢ LÝ PHÂN TÍCH ĐIỀU HÀNH v1.2 (DYNAMIC PARQUET QUERY + EXECUTION TRACE)</span>
                <h2 class="welcome-title">👋 Xin chào! Tôi là Coolmate AI Growth Assistant</h2>
                <p class="welcome-desc">
                    Mọi câu hỏi đều được cấp <b>Execution ID riêng</b>, phân tích <b>Query Plan &amp; Bộ lọc thời gian/chiều dữ liệu động</b>,
                    tính toán trực tiếp bằng Python trên dữ liệu sạch <code>phase3_ckpt03</code> và kiểm chứng qua <code>PythonValidationLayerV12</code>:
                </p>
                <div class="cap-grid">
                    <div class="cap-card">
                        <div class="cap-title">📊 Đối chiếu Kỳ &amp; KPI</div>
                        <div class="cap-text">So sánh 2024 vs 2025, theo Quý/Tháng, chênh lệch tuyệt đối, tỷ lệ tăng trưởng và vùng địa lý.</div>
                    </div>
                    <div class="cap-card">
                        <div class="cap-title">📱 Chuyển đổi Thiết bị</div>
                        <div class="cap-text">Lọc theo Quý/Tháng/Năm bất kỳ để đối chiếu <code>Session CVR</code> giữa Mobile và Desktop.</div>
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
                        <div class="cap-title">💰 Phễu &amp; Ngân sách</div>
                        <div class="cap-text">Điểm rơi <code>mobile-3.2</code>, mô phỏng quý <code>Q8 [CONDITIONAL]</code>, Freeship <code>299k</code> và <code>ST-07</code>.</div>
                    </div>
                </div>
                <div class="welcome-tip">
                    <b>Hướng dẫn:</b> Bấm chọn một chủ đề khởi động nhanh bên dưới, chọn trong <b>18 câu hỏi mẫu</b> ở thanh bên trái,
                    hoặc gõ trực tiếp câu hỏi tiếng Việt (VD: so sánh theo năm, theo quý, theo thiết bị Mobile/Desktop) vào khung nhập cuối trang.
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
                    st.session_state["uni_selected_qid"] = qid_ref
                    st.session_state["uni_pending_prompt"] = btn_q
                    st.rerun()
    else:
        for m_idx, msg in enumerate(st.session_state["uni_chat_messages"]):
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
