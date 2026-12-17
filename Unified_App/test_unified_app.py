"""
COOLMATE ANALYTICS AGENT — Unified App Acceptance & Reconciliation Verification Suite.
Verifies all Section 5 Acceptance Criteria:
  U-TEST-01: Overview Page & Unified Sidebar (COOLMATE ANALYTICS AGENT, Read-Only Safe Zone, 3 Navigation Groups).
  U-TEST-02: All 3 Marketing Dashboard Pages (F1 Attribution, F2 Funnel, F3 Returns) + Empty Multiselect Guards.
  U-TEST-03: Time Period & Dimension Filters across F1, F2, F3 (2024 vs 2025 vs Month Range).
  U-TEST-04: AI Growth Assistant (G) KPI Queries, 6-Block Layout, Citations, PythonValidationLayer, Unknown Intent.
  U-TEST-05: Bidirectional Page Switching (G -> F1 -> F2 -> F3 -> OVERVIEW -> G) with 100% Conversation State Preservation.
  U-TEST-06: Markdown (.md) & JSON (.json) Export and Session Reset.
  U-TEST-07: 10-Metric Independent Reconciliation against BG4/BG5 APPROVED Reports (>= 5 required; 0 discrepancy).
  U-TEST-08: 132/132 Locked BG1-BG9 APPROVED SHA-256 Baselines + All BG7 UI v1.1..v1.2.2 Files 100% Unchanged.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parent.parent
DASH_DIR = ROOT_DIR / "F_Dashboard"
for p in (str(ROOT_DIR), str(DASH_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from F_Dashboard.data_loader import load_all_dashboard_data
from G_AI_Agent.query_tools.data_query_tools import (
    get_kpi_definition_and_status,
    query_attribution_roas,
    query_budget_simulation_q8,
    query_business_performance,
    query_cohort_ltv_freeship,
    query_funnel_diagnostics,
    query_kol_koc_impact,
    query_returns_and_size_chart,
)
from Unified_App.views.assistant_view import (
    SUGGESTION_CATALOG,
    build_json_evidence_export,
    build_markdown_export,
)

APP_PATH = ROOT_DIR / "Unified_App" / "unified_app.py"
EVIDENCE_PATH = ROOT_DIR / "Unified_App" / "unified_acceptance_evidence.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def add_check(
    results: list[dict[str, Any]],
    test_id: str,
    title: str,
    passed: bool,
    details: dict[str, Any],
) -> None:
    results.append(
        {
            "test_id": test_id,
            "title": title,
            "status": "PASS" if passed else "FAIL",
            "details": details,
        }
    )


def main() -> None:
    results: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # U-TEST-01: Overview Page & Unified Sidebar Structure
    # -------------------------------------------------------------------------
    at = AppTest.from_file(str(APP_PATH), default_timeout=60)
    at.run()

    exc_01 = len(at.exception)
    sb_md = "\n".join(m.value for m in at.sidebar.markdown)
    main_md = "\n".join(m.value for m in at.markdown)

    has_brand = "COOLMATE ANALYTICS AGENT" in sb_md and "READ-ONLY MODE" in sb_md
    has_nav_groups = all(g in sb_md for g in ["TỔNG QUAN", "DASHBOARD F", "AI ASSISTANT G"])
    has_overview_content = (
        "Bàn làm việc Tổng quan" in main_md
        and "36.593.494.000 VNĐ" in main_md
        and "total_validated" in main_md
    )

    add_check(
        results,
        "U-TEST-01",
        "Trang TỔNG QUAN & Sidebar Thống nhất (Logo COOLMATE ANALYTICS AGENT, Read-Only Safe, 3 nhóm điều hướng)",
        exc_01 == 0
        and at.session_state["uni_active_page"] == "OVERVIEW"
        and has_brand
        and has_nav_groups
        and has_overview_content
        and len(SUGGESTION_CATALOG) == 18,
        {
            "exceptions": exc_01,
            "active_page": at.session_state["uni_active_page"],
            "has_brand_and_readonly": has_brand,
            "has_3_nav_groups": has_nav_groups,
            "sample_questions_count": len(SUGGESTION_CATALOG),
        },
    )

    # -------------------------------------------------------------------------
    # U-TEST-02: All 3 Dashboard Pages Render Cleanly + Empty Multiselect Guards
    # -------------------------------------------------------------------------
    page_checks: dict[str, Any] = {}
    exc_02 = 0

    # F1 Attribution
    at.button(key="nav_f1_attribution").click().run()
    exc_02 += len(at.exception)
    md_f1 = "\n".join(m.value for m in at.markdown)
    f1_ok = (
        at.session_state["uni_active_page"] == "F1_ATTRIBUTION"
        and "Hiệu quả Kênh Marketing" in md_f1
        and "Độ tin cậy, Nguồn Dữ liệu Chuẩn" in md_f1
        and len(at.metric) == 5
    )
    # Empty multiselect guard on F1
    at.multiselect(key="f1_channels").set_value([]).run()
    exc_02 += len(at.exception)
    f1_empty_guard = len(at.warning) >= 1
    # Restore channels
    all_ch = at.multiselect(key="f1_channels").options
    at.multiselect(key="f1_channels").set_value(all_ch).run()
    exc_02 += len(at.exception)
    page_checks["F1_ATTRIBUTION"] = {"ok": f1_ok, "empty_filter_warning_guard": f1_empty_guard}

    # F2 Funnel
    at.button(key="nav_f2_funnel").click().run()
    exc_02 += len(at.exception)
    md_f2 = "\n".join(m.value for m in at.markdown)
    f2_ok = (
        at.session_state["uni_active_page"] == "F2_FUNNEL"
        and "Phễu Chuyển đổi 5 Bước" in md_f2
        and "Độ tin cậy, Nguồn Dữ liệu Chuẩn" in md_f2
        and len(at.metric) == 5
    )
    at.multiselect(key="f2_sv_multi").set_value([]).run()
    exc_02 += len(at.exception)
    f2_empty_guard = len(at.warning) >= 1
    at.multiselect(key="f2_sv_multi").set_value(at.multiselect(key="f2_sv_multi").options).run()
    exc_02 += len(at.exception)
    page_checks["F2_FUNNEL"] = {"ok": f2_ok, "empty_filter_warning_guard": f2_empty_guard}

    # F3 Returns
    at.button(key="nav_f3_returns").click().run()
    exc_02 += len(at.exception)
    md_f3 = "\n".join(m.value for m in at.markdown)
    f3_ok = (
        at.session_state["uni_active_page"] == "F3_RETURNS"
        and "Phân tích Trả hàng" in md_f3
        and "Độ tin cậy, Nguồn Dữ liệu Chuẩn" in md_f3
        and len(at.metric) == 6
    )
    at.multiselect(key="f3_cats").set_value([]).run()
    exc_02 += len(at.exception)
    f3_empty_guard = len(at.warning) >= 1
    at.multiselect(key="f3_cats").set_value(at.multiselect(key="f3_cats").options).run()
    exc_02 += len(at.exception)
    page_checks["F3_RETURNS"] = {"ok": f3_ok, "empty_filter_warning_guard": f3_empty_guard}

    add_check(
        results,
        "U-TEST-02",
        "Đủ 3 trang Dashboard F (Hiệu quả kênh, Phễu chuyển đổi, Trả hàng) + Khối độ tin cậy/nguồn + Cảnh báo lọc rỗng",
        exc_02 == 0
        and all(v["ok"] and v["empty_filter_warning_guard"] for v in page_checks.values()),
        {"exceptions": exc_02, "pages": page_checks},
    )

    # -------------------------------------------------------------------------
    # U-TEST-03: Time Period & Dimension Filters on F1, F2, F3
    # -------------------------------------------------------------------------
    exc_03 = 0
    # F1 Time Filter -> Năm 2025
    at.button(key="nav_f1_attribution").click().run()
    at.selectbox(key="f1_period").set_value("Năm 2025").run()
    at.selectbox(key="f1_model").set_value("Last-click").run()
    exc_03 += len(at.exception)
    f1_2025_metric_val = at.metric[0].value  # 22.33 tỷ VNĐ
    f1_2025_orders_val = at.metric[2].value  # 37,905

    # F2 Time Slider -> ("2025-06", "2025-08") & Strict Chronological
    at.button(key="nav_f2_funnel").click().run()
    at.select_slider(key="f2_month_range").set_value(("2025-06", "2025-08")).run()
    at.radio(key="f2_mode").set_value("Strict Chronological (Đúng thứ tự ts)").run()
    exc_03 += len(at.exception)
    f2_range_metric_lbl = at.metric[0].label

    # F3 Time Filter -> Sau 15/03/2025 (Size v2) & 240-day proxy
    at.button(key="nav_f3_returns").click().run()
    at.selectbox(key="f3_period").set_value("Năm 2025").run()
    at.radio(key="f3_cohort_win").set_value("240-day observation proxy (24.205 khách)").run()
    exc_03 += len(at.exception)
    f3_2025_refund_val = at.metric[0].value  # 1.25 tỷ VNĐ

    add_check(
        results,
        "U-TEST-03",
        "Bộ lọc Thời gian & Chiều phân tích hoạt động chính xác trên cả 3 trang Dashboard F",
        exc_03 == 0
        and "22.33" in f1_2025_metric_val
        and f1_2025_orders_val == "37,905"
        and "2025-06 → 2025-08" in f2_range_metric_lbl
        and "1.25" in f3_2025_refund_val,
        {
            "exceptions": exc_03,
            "f1_2025_net_rev": f1_2025_metric_val,
            "f1_2025_orders": f1_2025_orders_val,
            "f2_filtered_label": f2_range_metric_lbl,
            "f3_2025_refund": f3_2025_refund_val,
        },
    )

    # -------------------------------------------------------------------------
    # U-TEST-04: AI Growth Assistant (G) KPI Queries, 6 Blocks, Citations, Guardrails & 8 Tools
    # -------------------------------------------------------------------------
    exc_04 = 0
    # Trigger a sample prompt directly from Sidebar while currently on F3 -> jumps straight to G_ASSISTANT!
    at.button(key="sb_ch_01").click().run()
    exc_04 += len(at.exception)
    jumped_to_ai = at.session_state["uni_active_page"] == "G_ASSISTANT"

    # Trigger KPI query, Guardrail query, and Out-of-Scope Unknown Intent query
    at.button(key="sb_kp_01").click().run()
    at.button(key="sb_rt_03").click().run()  # KPI-08B BLOCKED guardrail
    at.chat_input[0].set_value("Tư vấn cách phối đồ dạo phố mùa thu?").run()
    exc_04 += len(at.exception)

    msgs_g = list(at.session_state["uni_chat_messages"])
    md_g = "\n".join(m.value for m in at.markdown)
    six_blocks_present = all(
        b in md_g
        for b in [
            "01 • Kết luận điều hành",
            "02 • Bằng chứng dữ liệu",
            "03 • Phân tích và diễn giải",
            "04 • Khuyến nghị hành động",
            "05 • Giới hạn và trạng thái KPI",
            "06 • Nguồn trích dẫn",
        ]
    )
    last_unk = msgs_g[-1]["meta"]
    unk_ok = (
        last_unk["intent"] == "OUT_OF_SCOPE_UNKNOWN"
        and last_unk["validation"]["verdict"] == "REJECT_INSUFFICIENT_EVIDENCE"
        and len(last_unk["suggestions"]) == 3
    )

    tool_probes = [
        ("T-01", get_kpi_definition_and_status(kpi_id="KPI-01")),
        ("T-02", query_business_performance()),
        ("T-03", query_attribution_roas()),
        ("T-04", query_kol_koc_impact()),
        ("T-05", query_funnel_diagnostics()),
        ("T-06", query_returns_and_size_chart()),
        ("T-07", query_cohort_ltv_freeship()),
        ("T-08", query_budget_simulation_q8()),
    ]
    all_8_tools_ok = all(r.get("tool_id") == tid and r.get("status") == "OK" for tid, r in tool_probes)

    add_check(
        results,
        "U-TEST-04",
        "AI Growth Assistant (G): 6 khối điều hành, Citations, Guardrails, Unknown Intent & 8/8 Data Query Tools",
        exc_04 == 0
        and jumped_to_ai
        and len(msgs_g) == 8
        and six_blocks_present
        and unk_ok
        and all_8_tools_ok,
        {
            "exceptions": exc_04,
            "jumped_from_f3_to_g": jumped_to_ai,
            "messages_count": len(msgs_g),
            "six_blocks_rendered": six_blocks_present,
            "unknown_intent_3_suggestions": unk_ok,
            "all_8_tools_ok": all_8_tools_ok,
        },
    )

    # -------------------------------------------------------------------------
    # U-TEST-05: Bidirectional Page Switching Preserves 100% Conversation State
    # -------------------------------------------------------------------------
    exc_05 = 0
    msg_snapshot_before = json.dumps(list(at.session_state["uni_chat_messages"]), ensure_ascii=False)

    for nav_key in ["nav_f1_attribution", "nav_f2_funnel", "nav_f3_returns", "nav_overview", "nav_g_assistant"]:
        at.button(key=nav_key).click().run()
        exc_05 += len(at.exception)

    msg_snapshot_after = json.dumps(list(at.session_state["uni_chat_messages"]), ensure_ascii=False)
    md_g_restored = "\n".join(m.value for m in at.markdown)

    add_check(
        results,
        "U-TEST-05",
        "Chuyển qua lại G ↔ F1 ↔ F2 ↔ F3 ↔ Tổng quan ↔ G: Bảo toàn 100% lịch sử hội thoại & không xung đột session_state",
        exc_05 == 0
        and at.session_state["uni_active_page"] == "G_ASSISTANT"
        and msg_snapshot_before == msg_snapshot_after
        and "01 • Kết luận điều hành" in md_g_restored,
        {
            "exceptions": exc_05,
            "messages_preserved_exact": msg_snapshot_before == msg_snapshot_after,
            "turn_count_preserved": len(at.session_state["uni_chat_messages"]) // 2,
        },
    )

    # -------------------------------------------------------------------------
    # U-TEST-06: Export Markdown (.md) & JSON (.json) + Reset Conversation
    # -------------------------------------------------------------------------
    hist_for_export = list(at.session_state["uni_chat_messages"])
    md_export = build_markdown_export(hist_for_export)
    json_export = build_json_evidence_export(hist_for_export)
    parsed_export = json.loads(json_export)

    export_ok = (
        "COOLMATE ANALYTICS AGENT" in md_export
        and "Port 8500" in md_export
        and "total_validated" in md_export
        and parsed_export["turn_count"] == 4
        and "total_validated" in parsed_export["total_validated_disclaimer"]
    )

    at.button(key="clear_history_uni").click().run()
    reset_ok = (
        len(at.exception) == 0
        and len(at.session_state["uni_chat_messages"]) == 0
        and "welcome-card" in "\n".join(m.value for m in at.markdown)
    )

    add_check(
        results,
        "U-TEST-06",
        "Xuất Báo cáo Markdown (.md), Bằng chứng JSON (.json) và Đặt lại phiên hội thoại AI",
        export_ok and reset_ok,
        {
            "markdown_bytes": len(md_export.encode("utf-8")),
            "json_bytes": len(json_export.encode("utf-8")),
            "exported_turns": parsed_export["turn_count"],
            "reset_restored_welcome": reset_ok,
        },
    )

    # -------------------------------------------------------------------------
    # U-TEST-07: 10-Metric Independent Reconciliation vs BG5 APPROVED Reports (>= 5 required)
    # -------------------------------------------------------------------------
    dash_data = load_all_dashboard_data()
    bg5_diag = json.loads(
        (ROOT_DIR / "E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json").read_text(encoding="utf-8")
    )
    bg5_yearly = pd.read_csv(ROOT_DIR / "E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv")
    bg5_q6 = pd.read_csv(ROOT_DIR / "E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv")
    bg5_q8 = pd.read_csv(ROOT_DIR / "E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv")

    f_all = dash_data["funnel_sv"][dash_data["funnel_sv"]["group"] == "ALL"].iloc[0]
    f_m32 = dash_data["funnel_sv"][dash_data["funnel_sv"]["group"] == "site_version:mobile-3.2"].iloc[0]
    jeans_dash = float(
        dash_data["q6_category"][dash_data["q6_category"]["category"] == "Quần jean"][
            "return_record_rate_proxy_pct"
        ].iloc[0]
    )
    jeans_bg5 = float(
        bg5_q6[bg5_q6["category"] == "Quần jean"]["return_record_rate_proxy_pct"].iloc[0]
    )
    v2_dash = float(
        dash_data["size_did"][
            (dash_data["size_did"]["group"] == "v2_CM027_030")
            & (dash_data["size_did"]["period"] == "Post_2025_03_15")
        ]["size_return_record_rate_proxy_pct"].iloc[0]
    )
    s1_dash = float(
        dash_data["q8_scenarios"][
            (dash_data["q8_scenarios"]["calibration_mode"] == "Incrementality_Adjusted_Assumption")
            & (dash_data["q8_scenarios"]["scenario"] == "S1_Balanced_Reallocation")
        ]["delta_rev_p50_vnd"].iloc[0]
    )
    s1_bg5 = float(
        bg5_q8[
            (bg5_q8["calibration_mode"] == "Incrementality_Adjusted_Assumption")
            & (bg5_q8["scenario"] == "S1_Balanced_Reallocation")
        ]["delta_rev_p50_vnd"].iloc[0]
    )

    reconcile_pairs = [
        ("KPI-01 Tổng phiên 2024–2025", int(f_all["total_sessions"]), int(bg5_yearly["sessions"].sum())),
        ("KPI-04 Đơn giao thành công 2024–2025", int(dash_data["bg4_01"]["kpis"]["KPI-04_delivered_orders"]), int(bg5_yearly["orders"].sum())),
        ("KPI-05 Doanh thu thuần 2024–2025 (VNĐ)", float(dash_data["bg4_01"]["kpis"]["KPI-05_net_revenue_vnd"]), float(bg5_yearly["net_rev"].sum())),
        ("KPI-09 Chi phí QC chính thức (VNĐ)", float(dash_data["bg4_01"]["kpis"]["KPI-09_spend_official_vnd"]), float(bg5_yearly["spend_vnd"].sum())),
        ("KPI-07 Tổng tiền hoàn trả (VNĐ)", float(dash_data["bg4_01"]["kpis"]["KPI-07_refund_delivered_vnd"]), float(bg5_yearly["refund"].sum())),
        ("KPI-17 Checkout->Payment mobile-3.2 (%)", round(float(f_m32["pres_checkout_to_payment_pct"]), 2), 34.63),
        ("ST-03 CMH Chi-square mobile-3.2", round(float(dash_data["bg5_diag"]["st03_cmh_chi2"]), 2), round(float(bg5_diag["st03_cmh_chi2"]), 2)),
        ("KPI-08C Quần jean Return Record Rate [PROXY] (%)", round(jeans_dash, 2), round(jeans_bg5, 2)),
        ("DiD Bảng size v2 Sau 15/03/2025 (%)", round(v2_dash, 2), 23.86),
        ("Q8 S1 P50 Delta Doanh thu Quý [CONDITIONAL] (VNĐ)", round(s1_dash, 0), round(s1_bg5, 0)),
    ]
    rec_rows = [
        {"metric": name, "unified_dashboard": u_val, "bg5_canonical": b_val, "match": u_val == b_val}
        for name, u_val, b_val in reconcile_pairs
    ]

    add_check(
        results,
        "U-TEST-07",
        "Đối soát độc lập 10/10 chỉ tiêu trọng yếu giữa Unified Dashboard và báo cáo BG5 APPROVED (sai lệch = 0)",
        all(r["match"] for r in rec_rows) and len(rec_rows) == 10,
        {"matched_count": sum(1 for r in rec_rows if r["match"]), "total_metrics": len(rec_rows), "items": rec_rows},
    )

    # -------------------------------------------------------------------------
    # U-TEST-08: 132/132 BG1-BG9 APPROVED Baselines + BG7 UI v1.1..v1.2.2 Unchanged
    # -------------------------------------------------------------------------
    bt = chr(96)
    snap = json.loads((ROOT_DIR / "reports/aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8"))
    c_aud = sum(1 for g in snap["groups"].values() for e in g if sha256_file(ROOT_DIR / e["path"]) == e["sha256"])

    m3 = json.loads(
        (ROOT_DIR / "data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json").read_text(encoding="utf-8")
    )
    c_bg3 = 0
    for sec in ["modified_tables", "preagg_contract_tables", "passthrough_tables"]:
        for tbl, entry in m3[sec].items():
            rel = (
                entry.get("output_parquet")
                or entry.get("output_path")
                or entry.get("path")
                or f"data/cleaned/phase3_ckpt03/{tbl}.parquet"
            )
            if sha256_file(ROOT_DIR / rel) == (entry.get("output_sha256") or entry.get("sha256")):
                c_bg3 += 1

    pat_b = re.compile(
        r"\|[^|]*" + bt + r"([^" + bt + r"]+\.(?:md|csv|json|py|png|toml))" + bt + r"[^|]*\|.*?\|[^|]*" + bt + r"([0-9a-f]{64})" + bt + r"[^|]*\|"
    )
    c_4 = sum(
        1
        for rel, exp in dict(pat_b.findall((ROOT_DIR / "D_Advanced_Analytics/VERSION_HISTORY.md").read_text(encoding="utf-8"))).items()
        if sha256_file(ROOT_DIR / rel) == exp
    )
    c_5 = sum(
        1
        for rel, exp in dict(pat_b.findall((ROOT_DIR / "E_Business_Diagnostics/VERSION_HISTORY.md").read_text(encoding="utf-8"))).items()
        if sha256_file(ROOT_DIR / rel) == exp
    )
    c_6 = sum(
        1
        for rel, exp in dict(pat_b.findall((ROOT_DIR / "F_Dashboard/VERSION_HISTORY.md").read_text(encoding="utf-8"))).items()
        if sha256_file(ROOT_DIR / rel) == exp
    )

    vh7_txt = (ROOT_DIR / "G_AI_Agent/VERSION_HISTORY.md").read_text(encoding="utf-8")
    pat7 = re.compile(
        r"\|\s*" + bt + r"(G_AI_Agent/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*\*\*" + bt + r"APPROVED" + bt + r"\*\*\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|"
    )
    c_7 = sum(1 for fp, exp in pat7.findall(vh7_txt) if sha256_file(ROOT_DIR / fp) == exp)

    pat_h = re.compile(
        r"\|\s*" + bt + r"(H_Final_Delivery/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*\*\*" + bt + r"APPROVED" + bt + r"\*\*\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|"
    )
    c_h = sum(
        1
        for fp, exp in pat_h.findall((ROOT_DIR / "H_Final_Delivery/VERSION_HISTORY.md").read_text(encoding="utf-8"))
        if sha256_file(ROOT_DIR / fp) == exp
    )

    def count_rfr(prefix: str) -> int:
        pat = re.compile(
            r"\|\s*" + bt + r"(" + re.escape(prefix) + r"/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*" + bt + r"READY_FOR_REVIEW" + bt + r"\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|"
        )
        return sum(1 for fp, exp in pat.findall(vh7_txt) if sha256_file(ROOT_DIR / fp) == exp)

    c_v11 = count_rfr("G_AI_Agent/demo_v1_1")
    c_v12 = count_rfr("G_AI_Agent/demo_v1_2")
    c_v121 = count_rfr("G_AI_Agent/demo_v1_2_1")
    c_v122 = count_rfr("G_AI_Agent/demo_v1_2_2")
    grand_locked = c_aud + c_bg3 + c_4 + c_5 + c_6 + c_7 + c_h

    add_check(
        results,
        "U-TEST-08",
        "Tính bất biến Baseline: 132/132 BG1–BG9 APPROVED (gồm 10/10 BG6 & 13/13 BG7 v1.0) + 24/24 tệp UI v1.1..v1.2.2 khớp 100%",
        grand_locked == 132
        and c_6 == 10
        and c_7 == 13
        and (c_v11, c_v12, c_v121, c_v122) == (4, 6, 7, 7),
        {
            "BG1_and_B1_B24": c_aud,
            "BG3_Phase3_Parquet": c_bg3,
            "BG4_APPROVED": c_4,
            "BG5_APPROVED": c_5,
            "BG6_Dashboard_APPROVED": c_6,
            "BG7_v1_0_APPROVED": c_7,
            "BG8_BG9_APPROVED": c_h,
            "grand_total_locked_approved": grand_locked,
            "BG7_UI_v1_1_to_v1_2_2_preserved": {
                "v1_1": c_v11,
                "v1_2": c_v12,
                "v1_2_1": c_v121,
                "v1_2_2": c_v122,
            },
        },
    )

    passed_cnt = sum(1 for r in results if r["status"] == "PASS")
    failed_cnt = sum(1 for r in results if r["status"] != "PASS")
    payload = {
        "suite": "COOLMATE ANALYTICS AGENT — Unified App (Port 8500) Acceptance & Reconciliation Suite",
        "executed_at_utc7": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target_entry_point": "Unified_App/unified_app.py",
        "target_url": "http://localhost:8500",
        "architecture": "Single-process Streamlit internal router (0 iframes)",
        "total_checks": len(results),
        "passed": passed_cnt,
        "failed": failed_cnt,
        "overall_status": "PASS" if failed_cnt == 0 else "FAIL",
        "results": results,
    }
    EVIDENCE_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "overall_status": payload["overall_status"],
                "passed": passed_cnt,
                "failed": failed_cnt,
                "failed_ids": [r["test_id"] for r in results if r["status"] != "PASS"],
                "evidence_file": str(EVIDENCE_PATH),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
