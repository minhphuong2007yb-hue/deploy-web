"""
BG7 v1.1 UI Regression & New Feature Verification Suite.
Strictly tests G_AI_Agent/demo_v1_1/chat_app_v1_1.py via Streamlit AppTest + unit checks.
Does NOT re-run the 30-question evaluation suite (G_AI_Agent/evaluation_suite/).
Verifies 132/132 locked BG1-BG9 SHA-256 baselines (including all 13/13 BG7 v1.0 APPROVED files).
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

from G_AI_Agent.demo_v1_1.chat_app_v1_1 import (
    QUICK_PROMPT_GROUPS,
    build_json_evidence_export,
    build_markdown_export,
    format_display_markdown_from_result,
    suggest_nearest_questions,
)

APP_PATH = ROOT_DIR / "G_AI_Agent" / "demo_v1_1" / "chat_app_v1_1.py"
EVIDENCE_JSON_PATH = ROOT_DIR / "G_AI_Agent" / "demo_v1_1" / "bg7_v1_1_ui_test_evidence.json"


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
    # T-UI-01: Empty State, Vietnamese Welcome Card, Banners & Disabled Exports
    # -------------------------------------------------------------------------
    at = AppTest.from_file(str(APP_PATH), default_timeout=60)
    at.run()

    no_exc_init = len(at.exception) == 0
    msgs_init = list(at.session_state["bg7_v11_messages"])
    all_md_init = "\n".join(m.value for m in at.markdown)
    has_welcome_vi = "Xin chào! Tôi là Coolmate AI Growth Assistant" in all_md_init
    has_guardrail = "KPI-08B = BLOCKED" in all_md_init and "KPI-21 = BLOCKED" in all_md_init
    has_disclaimer = "total_validated" in all_md_init
    es_keys = ["es_kp", "es_ch", "es_rt", "es_fn", "es_bg"]
    button_keys_init = {b.key for b in at.button}
    has_all_es_buttons = all(k in button_keys_init for k in es_keys)

    add_test(
        results,
        "T-UI-01",
        "Empty State: Lời chào tiếng Việt, Guardrail/Disclaimer banner & 5 nút khởi động nhanh",
        no_exc_init
        and len(msgs_init) == 0
        and has_welcome_vi
        and has_guardrail
        and has_disclaimer
        and has_all_es_buttons,
        {
            "exceptions": len(at.exception),
            "initial_message_count": len(msgs_init),
            "has_welcome_vi": has_welcome_vi,
            "has_guardrail_banner": has_guardrail,
            "has_total_validated_disclaimer": has_disclaimer,
            "empty_state_buttons_found": sorted(k for k in es_keys if k in button_keys_init),
            "quick_prompt_group_count": len(QUICK_PROMPT_GROUPS),
            "quick_prompt_groups": list(QUICK_PROMPT_GROUPS.keys()),
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-02: Quick Prompts Across All 5 Domains (KPI, Kênh, Trả hàng, Phễu, Ngân sách)
    # -------------------------------------------------------------------------
    # Click 1st prompt via Empty-State button es_kp, then 4 remaining groups via sidebar sb_*
    domain_test_keys = ["es_kp", "sb_ch_01", "sb_rt_02", "sb_fn_01", "sb_bg_01"]
    domain_verdicts: dict[str, str] = {}
    domain_exceptions = 0

    for bkey in domain_test_keys:
        at.button(key=bkey).click().run()
        domain_exceptions += len(at.exception)
        last_msg = at.session_state["bg7_v11_messages"][-1]
        domain_verdicts[bkey] = last_msg["meta"]["validation"]["verdict"]

    all_md_after_prompts = "\n".join(m.value for m in at.markdown)
    empty_hero_hidden = "Xin chào! Tôi là Coolmate AI Growth Assistant" not in all_md_after_prompts

    add_test(
        results,
        "T-UI-02",
        "Quick Prompts 5 nhóm chủ đề (Tra cứu KPI, So sánh kênh, Trả hàng, Phân tích phễu, Ngân sách)",
        domain_exceptions == 0
        and len(at.session_state["bg7_v11_messages"]) == 10
        and empty_hero_hidden
        and all(v == "PASS" for v in domain_verdicts.values()),
        {
            "exceptions": domain_exceptions,
            "message_count_after_5_turns": len(at.session_state["bg7_v11_messages"]),
            "empty_state_hidden_after_first_turn": empty_hero_hidden,
            "verdicts_by_button": domain_verdicts,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-03: Guardrail Regression (KPI-08B BLOCKED, KPI-21 BLOCKED, 01/01/2026 REJECT)
    # -------------------------------------------------------------------------
    guardrail_checks: dict[str, dict[str, Any]] = {}
    gr_exc = 0
    for bkey, expected_verdict in [
        ("sb_rt_03", "PASS"),  # Explains KPI-08B BLOCKED cleanly with verified tool citation
        ("sb_kp_04", "PASS"),  # Explains KPI-21 BLOCKED cleanly with verified tool citation
        ("sb_bg_04", "REJECT_INSUFFICIENT_EVIDENCE"),  # Out-of-period 01/01/2026 CR-07
    ]:
        at.button(key=bkey).click().run()
        gr_exc += len(at.exception)
        last_msg = at.session_state["bg7_v11_messages"][-1]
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
    # T-UI-04: Unknown Intent + Top-3 Nearest Supported Suggestions + Click Suggestion
    # -------------------------------------------------------------------------
    unknown_query = "Tư vấn cách chọn chất liệu vải áo mùa hè và xu hướng thời trang quốc tế?"
    at.chat_input[0].set_value(unknown_query).run()
    unk_exc = len(at.exception)
    unk_msg = at.session_state["bg7_v11_messages"][-1]
    unk_intent = unk_msg["meta"]["intent"]
    unk_verdict = unk_msg["meta"]["validation"]["verdict"]
    unk_suggestions = unk_msg["meta"]["suggestions"]
    # Confirm zero invented numbers in unknown-intent response (only period label 2024-2025 allowed)
    stripped_resp = unk_msg["content"].replace("2024–2025", "").replace("2024-2025", "").replace("T-01..T-08", "")
    invented_digits = re.findall(r"\d+(?:[.,]\d+)?%", stripped_resp)

    # Click the first rendered suggestion button to verify smooth transition to supported query
    unk_msg_idx = len(at.session_state["bg7_v11_messages"]) - 1
    first_sug_btn_key = f"sug_btn_{unk_msg_idx}_0_{unk_suggestions[0]['id']}" if unk_suggestions else ""
    sug_click_verdict = None
    if first_sug_btn_key and first_sug_btn_key in {b.key for b in at.button}:
        at.button(key=first_sug_btn_key).click().run()
        unk_exc += len(at.exception)
        sug_click_verdict = at.session_state["bg7_v11_messages"][-1]["meta"]["validation"]["verdict"]

    add_test(
        results,
        "T-UI-04",
        "Unknown Intent: Từ chối an toàn (0 tự bịa số liệu), hiển thị 3 câu hỏi gợi ý gần nhất & bấm chạy thành công",
        unk_exc == 0
        and unk_intent == "OUT_OF_SCOPE_UNKNOWN"
        and unk_verdict == "REJECT_INSUFFICIENT_EVIDENCE"
        and len(unk_suggestions) == 3
        and len(invented_digits) == 0
        and sug_click_verdict == "PASS",
        {
            "exceptions": unk_exc,
            "query": unknown_query,
            "intent": unk_intent,
            "verdict": unk_verdict,
            "suggestions_returned": [s["label"] for s in unk_suggestions],
            "invented_percentage_numbers": invented_digits,
            "clicked_suggestion_key": first_sug_btn_key,
            "clicked_suggestion_verdict": sug_click_verdict,
            "unit_helper_check_quần_size": [
                s["id"] for s in suggest_nearest_questions("Hỏi về đổi size quần bò?", top_k=3)
            ],
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-05: Unified Validation UI (PASS, REJECT_INSUFFICIENT_EVIDENCE, and FAIL Blocking)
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

    # Inject synthetic FAIL into session history and trigger a rerun by submitting another valid query
    msgs_copy = list(at.session_state["bg7_v11_messages"])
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
    at.session_state["bg7_v11_messages"] = msgs_copy
    at.button(key="sb_kp_02").click().run()

    rendered_md_all = "\n".join(m.value for m in at.markdown)
    has_pass_pill = "verdict-pill-pass" in rendered_md_all
    has_reject_pill = "verdict-pill-reject" in rendered_md_all
    has_fail_pill = "verdict-pill-fail" in rendered_md_all
    error_boxes_count = len(at.error)

    add_test(
        results,
        "T-UI-05",
        "Unified Validation UI: Hiển thị thống nhất PASS, REJECT_INSUFFICIENT_EVIDENCE và FAIL (chặn cứng + st.error)",
        len(at.exception) == 0
        and not leaked_unverified
        and has_pass_pill
        and has_reject_pill
        and has_fail_pill
        and error_boxes_count >= 1,
        {
            "exceptions": len(at.exception),
            "unverified_content_leaked": leaked_unverified,
            "has_pass_pill_in_history": has_pass_pill,
            "has_reject_pill_in_history": has_reject_pill,
            "has_fail_pill_in_history": has_fail_pill,
            "st_error_count_rendered": error_boxes_count,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-06: Export Conversation Markdown (.md) & JSON Evidence (.json) + Reset History
    # -------------------------------------------------------------------------
    current_history = list(at.session_state["bg7_v11_messages"])
    md_out = build_markdown_export(current_history)
    json_out = build_json_evidence_export(current_history)
    parsed_json = json.loads(json_out)

    export_valid = (
        "# LỊCH SỬ HỘI THOẠI – COOLMATE AI GROWTH ASSISTANT (`BG7 v1.1`)" in md_out
        and "total_validated" in md_out
        and parsed_json["turn_count"] == len(current_history) // 2
        and len(parsed_json["turns"]) >= 9
        and "total_validated" in parsed_json["total_validated_disclaimer"]
    )

    # Click Clear History button and confirm return to Empty State
    at.button(key="clear_history_v11").click().run()
    cleared_ok = (
        len(at.exception) == 0
        and len(at.session_state["bg7_v11_messages"]) == 0
        and "Xin chào! Tôi là Coolmate AI Growth Assistant" in "\n".join(m.value for m in at.markdown)
    )

    add_test(
        results,
        "T-UI-06",
        "Export & Reset: Xuất Markdown (.md), Bằng chứng JSON (.json) hợp lệ và Xóa lịch sử quay về Empty State",
        export_valid and cleared_ok,
        {
            "markdown_bytes": len(md_out.encode("utf-8")),
            "json_bytes": len(json_out.encode("utf-8")),
            "exported_turn_count": parsed_json["turn_count"],
            "history_cleared_to_zero": len(at.session_state["bg7_v11_messages"]) == 0,
            "empty_state_restored": cleared_ok,
        },
    )

    # -------------------------------------------------------------------------
    # T-UI-07: Strict Immutability of 132/132 Locked BG1-BG9 Baselines (incl. 13/13 BG7 v1.0)
    # -------------------------------------------------------------------------
    bt = chr(96)
    snap = json.loads((ROOT_DIR / "reports/aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8"))
    c_aud = sum(
        1 for g in snap["groups"].values() for e in g if sha256_file(ROOT_DIR / e["path"]) == e["sha256"]
    )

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
            for rel, exp in dict(pat_b.findall((ROOT_DIR / vh).read_text(encoding="utf-8"))).items()
            if sha256_file(ROOT_DIR / rel) == exp
        )
        for vh in [
            "D_Advanced_Analytics/VERSION_HISTORY.md",
            "E_Business_Diagnostics/VERSION_HISTORY.md",
            "F_Dashboard/VERSION_HISTORY.md",
        ]
    )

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
    bg7_v1_rows = pat7.findall((ROOT_DIR / "G_AI_Agent/VERSION_HISTORY.md").read_text(encoding="utf-8"))
    c_7 = sum(1 for fp, exp in bg7_v1_rows if sha256_file(ROOT_DIR / fp) == exp)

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
    h_rows = pat_h.findall((ROOT_DIR / "H_Final_Delivery/VERSION_HISTORY.md").read_text(encoding="utf-8"))
    c_h = sum(1 for fp, exp in h_rows if sha256_file(ROOT_DIR / fp) == exp)

    total_locked_verified = c_aud + c_bg3 + c_456 + c_7 + c_h
    v1_chat_hash = sha256_file(ROOT_DIR / "G_AI_Agent/demo/chat_app.py")
    v1_engine_hash = sha256_file(ROOT_DIR / "G_AI_Agent/query_tools/growth_assistant.py")
    v1_tools_hash = sha256_file(ROOT_DIR / "G_AI_Agent/query_tools/data_query_tools.py")

    add_test(
        results,
        "T-UI-07",
        "Tính bất biến Baseline: 132/132 tệp BG1–BG9 APPROVED (gồm 13/13 tệp BG7 v1.0) khớp 100% SHA-256",
        total_locked_verified == 132
        and c_7 == 13
        and v1_chat_hash == "31575f70981454b9668c51a6cf1f3f40e57481bc0297c92a59f0766e8f550a7b"
        and v1_engine_hash == "75a7c661622f5aa5a23f7ea81bdc1b1c48ac2af51a3abbba98effa22c9294286"
        and v1_tools_hash == "8f06efb2e625cacb9a393e6bbf722182df788faa1c361f88ff8d6d66b0a03c4c",
        {
            "BG1_and_B1_B24": c_aud,
            "BG3_Phase3_Parquet": c_bg3,
            "BG4_BG5_BG6": c_456,
            "BG7_v1_0_APPROVED": c_7,
            "BG8_and_BG9_APPROVED": c_h,
            "total_locked_verified": total_locked_verified,
            "demo_chat_app_v1_0_sha256": v1_chat_hash,
            "growth_assistant_v1_1_sha256": v1_engine_hash,
            "data_query_tools_v1_0_sha256": v1_tools_hash,
        },
    )

    passed_count = sum(1 for r in results if r["status"] == "PASS")
    failed_count = sum(1 for r in results if r["status"] != "PASS")
    payload = {
        "suite": "BG7 v1.1 UI Regression & Feature Verification (Streamlit AppTest)",
        "executed_at_utc7": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target_app": "G_AI_Agent/demo_v1_1/chat_app_v1_1.py",
        "reran_30_question_eval_suite": False,
        "total_tests": len(results),
        "passed": passed_count,
        "failed": failed_count,
        "overall_status": "PASS" if failed_count == 0 else "FAIL",
        "results": results,
    }
    EVIDENCE_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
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
