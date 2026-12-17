"""
BG7 UI v1.2.2 (Sidebar Redesign Edition) Comprehensive UI & Governance Verification Suite.
- Verifies all Sidebar Redesign requirements (COOLMATE AI brand, separate READ-ONLY status zone,
  TỔNG QUAN / TRUY VẤN PHÂN TÍCH / CÔNG CỤ sections, active selection state, non-destructive overview/chat switching).
- Re-runs all existing UI tests (T-UI-01..T-UI-08) with 0 exceptions.
- Verifies 18 sample questions are 100% byte-for-byte identical to v1.2.1.
- Verifies 132/132 BG1-BG9 APPROVED baselines + v1.1 + v1.2 + v1.2.1 files remain 100% untouched.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from G_AI_Agent.demo_v1_2_1.chat_app_v1_2_1 import QUICK_PROMPT_GROUPS as V121_PROMPT_GROUPS
from G_AI_Agent.demo_v1_2_2.chat_app_v1_2_2 import (
    QUICK_PROMPT_GROUPS,
    SUGGESTION_CATALOG,
    build_json_evidence_export,
    build_markdown_export,
    format_display_markdown_from_result,
)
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

APP_PATH = ROOT_DIR / "G_AI_Agent" / "demo_v1_2_2" / "chat_app_v1_2_2.py"
EVIDENCE_JSON_PATH = ROOT_DIR / "G_AI_Agent" / "demo_v1_2_2" / "bg7_v1_2_2_ui_test_evidence.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def add_test(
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
    # T-UI-01: Sidebar Structure (COOLMATE AI, Read-Only Zone, 3 Group Headings)
    # -------------------------------------------------------------------------
    at = AppTest.from_file(str(APP_PATH), default_timeout=60)
    at.run()

    no_exc_init = len(at.exception) == 0
    all_md_init = "\n".join(m.value for m in at.markdown)
    sb_md_init = "\n".join(m.value for m in at.sidebar.markdown)

    has_coolmate_ai_brand = "sb-brand-box" in sb_md_init and "COOLMATE AI" in sb_md_init
    has_readonly_zone = "sb-readonly-card" in sb_md_init and "READ-ONLY MODE" in sb_md_init
    has_3_sections = all(
        sec in sb_md_init for sec in ["TỔNG QUAN", "TRUY VẤN PHÂN TÍCH", "CÔNG CỤ"]
    )
    prompts_unchanged = QUICK_PROMPT_GROUPS == V121_PROMPT_GROUPS and len(SUGGESTION_CATALOG) == 18
    overview_btn_init = at.button(key="sb_nav_overview")
    chat_btn_init = at.button(key="sb_nav_chat")

    add_test(
        results,
        "T-UI-01",
        "Sidebar Redesign: Logo COOLMATE AI, Khu vực Read-Only riêng, 3 nhóm TỔNG QUAN / TRUY VẤN PHÂN TÍCH / CÔNG CỤ & 18 câu mẫu bất biến",
        no_exc_init
        and has_coolmate_ai_brand
        and has_readonly_zone
        and has_3_sections
        and prompts_unchanged
        and at.session_state["bg7_v122_nav_view"] == "overview"
        and chat_btn_init.disabled,
        {
            "exceptions": len(at.exception),
            "has_coolmate_ai_brand": has_coolmate_ai_brand,
            "has_separate_readonly_zone": has_readonly_zone,
            "has_3_section_headings": has_3_sections,
            "18_prompts_identical_to_v1_2_1": prompts_unchanged,
            "initial_nav_view": at.session_state["bg7_v122_nav_view"],
            "initial_overview_icon": overview_btn_init.icon,
            "initial_chat_nav_disabled": chat_btn_init.disabled,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-02: Sidebar Navigation Across All Sections & Non-Destructive View Toggle
    # -------------------------------------------------------------------------
    domain_test_keys = ["es_kp", "sb_ch_01", "sb_rt_01", "sb_fn_01", "sb_bg_02"]
    domain_verdicts: dict[str, str] = {}
    domain_exceptions = 0

    for bkey in domain_test_keys:
        at.button(key=bkey).click().run()
        domain_exceptions += len(at.exception)
        last_msg = at.session_state["bg7_v122_messages"][-1]
        domain_verdicts[bkey] = last_msg["meta"]["validation"]["verdict"]

    active_qid = at.session_state["bg7_v122_selected_qid"]
    active_btn_icon = at.button(key="sb_bg_02").icon
    inactive_btn_icon = at.button(key="sb_bg_01").icon
    all_md_chat = "\n".join(m.value for m in at.markdown)
    six_titles = [
        "01 • Kết luận điều hành",
        "02 • Bằng chứng dữ liệu",
        "03 • Phân tích và diễn giải",
        "04 • Khuyến nghị hành động",
        "05 • Giới hạn và trạng thái KPI",
        "06 • Nguồn trích dẫn",
    ]
    has_all_6_blocks = all(t in all_md_chat for t in six_titles)

    # Switch to TỔNG QUAN via sb_nav_overview and verify conversation state is 100% preserved
    at.button(key="sb_nav_overview").click().run()
    domain_exceptions += len(at.exception)
    overview_switched = (
        at.session_state["bg7_v122_nav_view"] == "overview"
        and len(at.session_state["bg7_v122_messages"]) == 10
        and "welcome-card" in "\n".join(m.value for m in at.markdown)
    )

    # Switch back to active conversation stream via sb_nav_chat
    at.button(key="sb_nav_chat").click().run()
    domain_exceptions += len(at.exception)
    chat_restored = (
        at.session_state["bg7_v122_nav_view"] == "chat"
        and len(at.session_state["bg7_v122_messages"]) == 10
        and all(t in "\n".join(m.value for m in at.markdown) for t in six_titles)
    )

    add_test(
        results,
        "T-UI-02",
        "Điều hướng Sidebar: Chọn câu hỏi 5 nhóm, cập nhật chỉ báo active, chuyển đổi TỔNG QUAN ↔ Phiên Hội thoại bảo toàn 100% lịch sử & 6 khối AI",
        domain_exceptions == 0
        and active_qid == "bg_02"
        and active_btn_icon == ":material/radio_button_checked:"
        and inactive_btn_icon == ":material/chevron_right:"
        and has_all_6_blocks
        and overview_switched
        and chat_restored
        and all(v == "PASS" for v in domain_verdicts.values()),
        {
            "exceptions": domain_exceptions,
            "active_selected_qid": active_qid,
            "active_icon": active_btn_icon,
            "inactive_icon": inactive_btn_icon,
            "overview_toggle_preserved_10_messages": overview_switched,
            "chat_stream_restored_6_blocks": chat_restored,
            "verdicts_by_button": domain_verdicts,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-03: Guardrail Regression (KPI-08B BLOCKED, KPI-21 BLOCKED, 01/01/2026 REJECT)
    # -------------------------------------------------------------------------
    guardrail_checks: dict[str, dict[str, Any]] = {}
    gr_exc = 0
    for bkey, expected_verdict in [
        ("sb_rt_03", "PASS"),
        ("sb_kp_04", "PASS"),
        ("sb_bg_04", "REJECT_INSUFFICIENT_EVIDENCE"),
    ]:
        at.button(key=bkey).click().run()
        gr_exc += len(at.exception)
        last_msg = at.session_state["bg7_v122_messages"][-1]
        v = last_msg["meta"]["validation"]["verdict"]
        guardrail_checks[bkey] = {
            "expected": expected_verdict,
            "actual": v,
            "intent": last_msg["meta"]["intent"],
        }

    gr_ok = gr_exc == 0 and all(
        info["actual"] == info["expected"] for info in guardrail_checks.values()
    )
    add_test(
        results,
        "T-UI-03",
        "Guardrail Regression: KPI-08B BLOCKED, KPI-21 BLOCKED và lọc ngoài kỳ 01/01/2026 (CR-07)",
        gr_ok,
        {"exceptions": gr_exc, "guardrail_results": guardrail_checks},
    )

    # -------------------------------------------------------------------------
    # T-UI-04: Unknown Intent + Top-3 Nearest Suggestions + Click Suggestion
    # -------------------------------------------------------------------------
    unknown_query = "Tư vấn cách chọn chất liệu vải áo mùa hè và xu hướng thời trang quốc tế?"
    at.chat_input[0].set_value(unknown_query).run()
    unk_exc = len(at.exception)
    unk_msg = at.session_state["bg7_v122_messages"][-1]
    unk_intent = unk_msg["meta"]["intent"]
    unk_verdict = unk_msg["meta"]["validation"]["verdict"]
    unk_suggestions = unk_msg["meta"]["suggestions"]
    chat_nav_active_on_freetext = (
        at.button(key="sb_nav_chat").icon == ":material/radio_button_checked:"
    )

    unk_msg_idx = len(at.session_state["bg7_v122_messages"]) - 1
    first_sug_btn_key = (
        f"sug_btn_{unk_msg_idx}_0_{unk_suggestions[0]['id']}" if unk_suggestions else ""
    )
    sug_click_verdict = None
    if first_sug_btn_key and first_sug_btn_key in {b.key for b in at.button}:
        at.button(key=first_sug_btn_key).click().run()
        unk_exc += len(at.exception)
        sug_click_verdict = at.session_state["bg7_v122_messages"][-1]["meta"]["validation"]["verdict"]

    add_test(
        results,
        "T-UI-04",
        "Unknown Intent: Từ chối an toàn, tự động đánh dấu Phiên Hội thoại trên Sidebar & chạy gợi ý thành công",
        unk_exc == 0
        and unk_intent == "OUT_OF_SCOPE_UNKNOWN"
        and unk_verdict == "REJECT_INSUFFICIENT_EVIDENCE"
        and len(unk_suggestions) == 3
        and chat_nav_active_on_freetext
        and sug_click_verdict == "PASS",
        {
            "exceptions": unk_exc,
            "chat_nav_active_on_freetext": chat_nav_active_on_freetext,
            "clicked_suggestion_verdict": sug_click_verdict,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-05: Unified Validation UI (PASS, REJECT_INSUFFICIENT_EVIDENCE, FAIL Blocking)
    # -------------------------------------------------------------------------
    synthetic_fail_result = {
        "response": "Doanh thu giả lập chưa kiểm chứng 999 tỷ VNĐ",
        "intent": "EXECUTIVE_KPI",
        "tools_called": ["T-01"],
        "tool_results": [],
        "validation": {
            "verdict": "FAIL",
            "errors": ["Mismatch simulated metric 999B vs canonical source"],
        },
    }
    blocked_md = format_display_markdown_from_result(synthetic_fail_result)
    leaked_unverified = "999 tỷ" in blocked_md

    msgs_copy = list(at.session_state["bg7_v122_messages"])
    msgs_copy.append({"role": "user", "content": "[Giả lập kiểm thử FAIL]"})
    msgs_copy.append(
        {
            "role": "assistant",
            "content": blocked_md,
            "meta": {
                "intent": "EXECUTIVE_KPI",
                "tools_called": ["T-01"],
                "validation": synthetic_fail_result["validation"],
                "tool_results": [],
                "suggestions": [],
            },
        }
    )
    at.session_state["bg7_v122_messages"] = msgs_copy
    at.button(key="sb_kp_02").click().run()

    rendered_md_all = "\n".join(m.value for m in at.markdown)
    add_test(
        results,
        "T-UI-05",
        "Unified Validation UI: Hiển thị thống nhất PASS, REJECT_INSUFFICIENT_EVIDENCE và FAIL (chặn cứng + st.error)",
        len(at.exception) == 0
        and not leaked_unverified
        and "verdict-pill-pass" in rendered_md_all
        and "verdict-pill-reject" in rendered_md_all
        and "verdict-pill-fail" in rendered_md_all
        and len(at.error) >= 1,
        {"exceptions": len(at.exception), "st_error_count": len(at.error)},
    )

    # -------------------------------------------------------------------------
    # T-UI-06: CÔNG CỤ Group — Export Markdown/JSON & Reset Session
    # -------------------------------------------------------------------------
    current_history = list(at.session_state["bg7_v122_messages"])
    md_out = build_markdown_export(current_history)
    json_out = build_json_evidence_export(current_history)
    parsed_json = json.loads(json_out)

    export_valid = (
        "BG7 UI v1.2.2" in md_out
        and "total_validated" in md_out
        and parsed_json["turn_count"] == len(current_history) // 2
        and len(parsed_json["turns"]) >= 9
    )

    at.button(key="clear_history_v122").click().run()
    cleared_ok = (
        len(at.exception) == 0
        and len(at.session_state["bg7_v122_messages"]) == 0
        and at.session_state["bg7_v122_selected_qid"] is None
        and at.session_state["bg7_v122_nav_view"] == "overview"
        and at.button(key="sb_nav_overview").icon == ":material/radio_button_checked:"
    )

    add_test(
        results,
        "T-UI-06",
        "Nhóm CÔNG CỤ: Xuất Markdown (.md), Bằng chứng JSON (.json) và Đặt lại phiên khôi phục TỔNG QUAN",
        export_valid and cleared_ok,
        {
            "markdown_bytes": len(md_out.encode("utf-8")),
            "json_bytes": len(json_out.encode("utf-8")),
            "overview_restored_after_reset": cleared_ok,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-07: Strict Immutability of 132/132 BG1-BG9 + v1.1 + v1.2 + v1.2.1
    # -------------------------------------------------------------------------
    bt = chr(96)
    snap = json.loads(
        (ROOT_DIR / "reports/aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8")
    )
    c_aud = sum(
        1
        for g in snap["groups"].values()
        for e in g
        if sha256_file(ROOT_DIR / e["path"]) == e["sha256"]
    )
    m3 = json.loads(
        (ROOT_DIR / "data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json").read_text(
            encoding="utf-8"
        )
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
        r"\|[^|]*"
        + bt
        + r"([^"
        + bt
        + r"]+\.(?:md|csv|json|py|png|toml))"
        + bt
        + r"[^|]*\|.*?\|[^|]*"
        + bt
        + r"([0-9a-f]{64})"
        + bt
        + r"[^|]*\|"
    )
    c_456 = sum(
        sum(
            1
            for rel, exp in dict(
                pat_b.findall((ROOT_DIR / vh).read_text(encoding="utf-8"))
            ).items()
            if sha256_file(ROOT_DIR / rel) == exp
        )
        for vh in [
            "D_Advanced_Analytics/VERSION_HISTORY.md",
            "E_Business_Diagnostics/VERSION_HISTORY.md",
            "F_Dashboard/VERSION_HISTORY.md",
        ]
    )

    vh7_txt = (ROOT_DIR / "G_AI_Agent/VERSION_HISTORY.md").read_text(encoding="utf-8")
    pat7 = re.compile(
        r"\|\s*"
        + bt
        + r"(G_AI_Agent/[^"
        + bt
        + r"]+)"
        + bt
        + r"\s*\|[^|]*\|\s*\*\*"
        + bt
        + r"APPROVED"
        + bt
        + r"\*\*\s*\|[^|]*\|\s*"
        + bt
        + r"([0-9a-f]{64})"
        + bt
        + r"\s*\|"
    )
    c_7 = sum(1 for fp, exp in pat7.findall(vh7_txt) if sha256_file(ROOT_DIR / fp) == exp)

    pat_h = re.compile(
        r"\|\s*"
        + bt
        + r"(H_Final_Delivery/[^"
        + bt
        + r"]+)"
        + bt
        + r"\s*\|[^|]*\|\s*\*\*"
        + bt
        + r"APPROVED"
        + bt
        + r"\*\*\s*\|[^|]*\|\s*"
        + bt
        + r"([0-9a-f]{64})"
        + bt
        + r"\s*\|"
    )
    c_h = sum(
        1
        for fp, exp in pat_h.findall(
            (ROOT_DIR / "H_Final_Delivery/VERSION_HISTORY.md").read_text(encoding="utf-8")
        )
        if sha256_file(ROOT_DIR / fp) == exp
    )

    def count_rfr(prefix: str) -> int:
        pat = re.compile(
            r"\|\s*"
            + bt
            + r"("
            + re.escape(prefix)
            + r"/[^"
            + bt
            + r"]+)"
            + bt
            + r"\s*\|[^|]*\|\s*"
            + bt
            + r"READY_FOR_REVIEW"
            + bt
            + r"\s*\|[^|]*\|\s*"
            + bt
            + r"([0-9a-f]{64})"
            + bt
            + r"\s*\|"
        )
        return sum(1 for fp, exp in pat.findall(vh7_txt) if sha256_file(ROOT_DIR / fp) == exp)

    c_v11 = count_rfr("G_AI_Agent/demo_v1_1")
    c_v12 = count_rfr("G_AI_Agent/demo_v1_2")
    c_v121 = count_rfr("G_AI_Agent/demo_v1_2_1")
    total_locked_verified = c_aud + c_bg3 + c_456 + c_7 + c_h

    add_test(
        results,
        "T-UI-07",
        "Tính bất biến Baseline: 132/132 BG1–BG9 APPROVED + 4/4 v1.1 + 6/6 v1.2 + 7/7 v1.2.1 khớp 100% SHA-256",
        total_locked_verified == 132 and c_7 == 13 and c_v11 == 4 and c_v12 == 6 and c_v121 == 7,
        {
            "total_locked_verified": total_locked_verified,
            "BG7_v1_0_APPROVED": c_7,
            "BG7_UI_v1_1_preserved": c_v11,
            "BG7_UI_v1_2_preserved": c_v12,
            "BG7_UI_v1_2_1_preserved": c_v121,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-08: All 8 Read-Only Data Query Tools Operational
    # -------------------------------------------------------------------------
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
    tools_ok = all(
        res.get("tool_id") == tid and res.get("status") == "OK" and len(res.get("citations", [])) >= 1
        for tid, res in tool_probes
    )

    add_test(
        results,
        "T-UI-08",
        "Kiểm chứng trực tiếp 8/8 Data Query Tools (T-01..T-08) hoạt động chính xác",
        tools_ok,
        {"tools_8_of_8_ok": tools_ok},
    )

    passed_count = sum(1 for r in results if r["status"] == "PASS")
    failed_count = sum(1 for r in results if r["status"] != "PASS")
    payload = {
        "suite": "BG7 UI v1.2.2 (Sidebar Redesign) Verification Suite",
        "executed_at_utc7": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target_app": "G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py",
        "reran_30_question_eval_suite": False,
        "total_tests": len(results),
        "passed": passed_count,
        "failed": failed_count,
        "overall_status": "PASS" if failed_count == 0 else "FAIL",
        "results": results,
    }
    EVIDENCE_JSON_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "overall_status": payload["overall_status"],
                "passed": passed_count,
                "failed": failed_count,
                "failed_tests": [r["test_id"] for r in results if r["status"] != "PASS"],
                "evidence_file": str(EVIDENCE_JSON_PATH),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
