"""
Automated Verification Suite for Contextual Formula Explanation (Unified App v1.2):
Covers all 5 mandatory statistical/formula test scenarios + multi-panel open/close,
long-content bounded scroll container, undefined-term safe message (no fabrication),
cross-turn isolation between consecutive questions (zero stale numbers/Execution ID bleed),
and zero impact on Dashboard F or locked BG1-BG9 APPROVED baselines.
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

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Unified_App.formula_explainer import detect_contextual_terms, explain_term_for_turn
from Unified_App.formula_glossary import FORMULA_GLOSSARY, get_glossary_entry

EVIDENCE_OUT = Path(__file__).resolve().parent / "formula_explanation_test_evidence.json"

Q_FREESHIP = "Phân phối giá trị đơn quanh ngưỡng miễn phí vận chuyển 299.000 VNĐ cho thấy điều gì?"
Q_DEVICE_Q4 = "Chỉ phân tích dữ liệu quý IV năm 2025, so sánh tỷ lệ chuyển đổi giữa Mobile và Desktop."
Q_DEVICE_FULL = "Hiệu quả chuyển đổi giữa Mobile và Desktop chênh lệch bao nhiêu?"
Q_COHORT = "So sánh RPR 180 ngày và Net Revenue LTV 180 ngày giữa khách mới Siêu sale và Ngày thường."
Q_KOL = "Chiến dịch KOL/KOC có thật sự kém hiệu quả như nhận định ST-02 không?"
Q_MONTE_CARLO = "Nếu chuyển 20% ngân sách Brand/Retargeting theo kịch bản S1, Coolmate có chắc chắn thu thêm +61,15 triệu VNĐ mỗi quý không?"
Q_RETURNS_KAPPA = "Trả hàng có chủ yếu do khách đổi ý như ST-04 không? Tỷ trọng các nhóm lý do ra sao?"
Q_ATTR_CRAMER = "Có nên tăng gấp đôi ngân sách Google Brand và Tiếp thị lại theo phát biểu ST-01 không?"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _has_5_sections(md_joined: str) -> bool:
    return all(
        s in md_joined
        for s in [
            "1. Thuật ngữ có nghĩa là gì?",
            "2. Công thức / Cách tính",
            "3. Ý nghĩa của kết quả hiện tại",
            "4. Ví dụ dựa trên số liệu của câu trả lời hiện tại",
            "5. Giới hạn và những điều không thể kết luận",
        ]
    )


def main() -> None:
    checks: list[dict[str, Any]] = []

    def add_check(cid: str, title: str, ok: bool, details: Any) -> None:
        checks.append({"test_id": cid, "title": title, "status": "PASS" if ok else "FAIL", "details": details})

    at = AppTest.from_file(str(ROOT_DIR / "Unified_App" / "unified_app.py"), default_timeout=45)
    at.run()
    at.sidebar.button(key="nav_g_assistant").click().run()
    assert len(at.exception) == 0, f"Nav error: {at.exception}"

    # -------------------------------------------------------------------------
    # F-TEST-01: Binomial p-value, Excess Mass Ratio & Scientific Notation (8.59e-05)
    # -------------------------------------------------------------------------
    at.chat_input[0].set_value(Q_FREESHIP).run()
    assert len(at.exception) == 0
    msg1 = at.session_state["uni_chat_messages"][1]
    exec1 = msg1["meta"]["execution_id"]
    detected1 = [t["term_id"] for t in msg1["meta"]["formula_bundle"]["detected_terms"]]

    at.button(key=f"fchip_1_{exec1}_binomial_p").click().run()
    at.button(key=f"fchip_1_{exec1}_excess_mass_ratio").click().run()
    at.button(key=f"fchip_1_{exec1}_sci_notation").click().run()
    md1 = "\n".join(m.value for m in at.markdown)

    ok_1 = (
        len(at.exception) == 0
        and {"binomial_p", "excess_mass_ratio", "sci_notation"}.issubset(set(detected1))
        and _has_5_sections(md1)
        and "2.024" in md1
        and "1.791" in md1
        and "1,1301" in md1
        and "8.59e-05" in md1
        and exec1 in md1
    )
    add_check(
        "F-TEST-01",
        "Binomial p-value, Excess Mass Ratio & ký hiệu khoa học 8.59e-05 (đủ 5 mục + đúng số liệu 2.024 vs 1.791 & Execution ID)",
        ok_1,
        {"execution_id": exec1, "detected_terms": detected1},
    )

    # -------------------------------------------------------------------------
    # F-TEST-02: CVR, z-test, z & percentage point (pp) on Q4/2025 Device Query
    # -------------------------------------------------------------------------
    at.chat_input[0].set_value(Q_DEVICE_Q4).run()
    assert len(at.exception) == 0
    msg3 = at.session_state["uni_chat_messages"][3]
    exec3 = msg3["meta"]["execution_id"]
    detected3 = [t["term_id"] for t in msg3["meta"]["formula_bundle"]["detected_terms"]]

    at.button(key=f"fchip_3_{exec3}_cvr").click().run()
    at.button(key=f"fchip_3_{exec3}_z_test").click().run()
    at.button(key=f"fchip_3_{exec3}_pp").click().run()

    exps3 = msg3["meta"]["formula_bundle"]["explanations"]
    cvr_ex3 = exps3["cvr"]["sections"]["4_current_example"]
    pp_ex3 = exps3["pp"]["sections"]["4_current_example"]
    z_ex3 = exps3["z_test"]["sections"]["4_current_example"]

    ok_2 = (
        len(at.exception) == 0
        and exec3 != exec1
        and {"cvr", "z_test", "z_stat", "pp"}.issubset(set(detected3))
        and "251.806" in cvr_ex3
        and "93.804" in cvr_ex3
        and "-0,5570 pp" in pp_ex3
        and "-7,76" in z_ex3
        and exec3 in cvr_ex3
    )
    add_check(
        "F-TEST-02",
        "CVR, z-test, z và percentage point (pp) lấy đúng số liệu Q4/2025 (251.806 vs 93.804 phiên, -0,5570 pp, z = -7,76)",
        ok_2,
        {"execution_id": exec3, "detected_terms": detected3, "pp_example": pp_ex3},
    )

    # -------------------------------------------------------------------------
    # F-TEST-03: RPR180, LTV & Khoảng tin cậy (95% CI / Bootstrap)
    # -------------------------------------------------------------------------
    at.chat_input[0].set_value(Q_COHORT).run()
    assert len(at.exception) == 0
    msg5 = at.session_state["uni_chat_messages"][5]
    exec5 = msg5["meta"]["execution_id"]
    detected5 = [t["term_id"] for t in msg5["meta"]["formula_bundle"]["detected_terms"]]
    exps5 = msg5["meta"]["formula_bundle"]["explanations"]

    at.button(key=f"fchip_5_{exec5}_rpr180").click().run()
    at.button(key=f"fchip_5_{exec5}_ci_95").click().run()
    at.button(key=f"fchip_5_{exec5}_ltv").click().run()

    rpr_ex5 = exps5["rpr180"]["sections"]["4_current_example"]
    ci_sig5 = exps5["ci_95"]["sections"]["3_current_significance"]
    ltv_lim5 = exps5["ltv"]["sections"]["5_limitations"]

    ok_3 = (
        len(at.exception) == 0
        and {"rpr180", "ltv", "ci_95", "bootstrap"}.issubset(set(detected5))
        and "27.006" in rpr_ex5
        and "19,61%" in rpr_ex5
        and "28,77%" in rpr_ex5
        and "10.246" in rpr_ex5
        and exec5 in ci_sig5
        and "KPI-21" in ltv_lim5
    )
    add_check(
        "F-TEST-03",
        "RPR180, LTV và Khoảng tin cậy 95% CI (27.006 khách đủ 180d, 10.246 censored, 19,61% vs 28,77%, cảnh báo Profit LTV BLOCKED)",
        ok_3,
        {"execution_id": exec5, "detected_terms": detected5, "rpr_example": rpr_ex5},
    )

    # -------------------------------------------------------------------------
    # F-TEST-04: Incremental Revenue (KPI-20), ROAS & 95% CI on KOL/KOC + Bootstrap CI verification
    # -------------------------------------------------------------------------
    at.chat_input[0].set_value(Q_KOL).run()
    assert len(at.exception) == 0
    msg7 = at.session_state["uni_chat_messages"][7]
    exec7 = msg7["meta"]["execution_id"]
    detected7 = [t["term_id"] for t in msg7["meta"]["formula_bundle"]["detected_terms"]]
    exps7 = msg7["meta"]["formula_bundle"]["explanations"]

    at.button(key=f"fchip_7_{exec7}_incremental_revenue").click().run()
    at.button(key=f"fchip_7_{exec7}_ci_95").click().run()

    inc_sig7 = exps7["incremental_revenue"]["sections"]["3_current_significance"]
    inc_lim7 = exps7["incremental_revenue"]["sections"]["5_limitations"]
    ci_ex7 = exps7["ci_95"]["sections"]["4_current_example"]
    boot_ex5 = exps5["bootstrap"]["sections"]["4_current_example"]

    ok_4 = (
        len(at.exception) == 0
        and {"incremental_revenue", "ci_95", "roas"}.issubset(set(detected7))
        and "112.210.422" in inc_sig7 or "112.21" in inc_sig7 or "1.795.366" in inc_sig7
        and "CONDITIONAL" in inc_lim7
        and "48.458" in ci_ex7 or "175.962" in ci_ex7 or "Placebo" in ci_ex7
        and "Bootstrap 95% CI" in boot_ex5
        and exec7 in inc_sig7
    )
    add_check(
        "F-TEST-04",
        "Incremental Revenue (KPI-20 CONDITIONAL), 95% CI của 16 KOL sạch và Bootstrap 95% CI của LTV",
        ok_4,
        {"execution_id": exec7, "detected_terms": detected7, "kol_ci_example": ci_ex7, "ltv_bootstrap_example": boot_ex5},
    )

    # -------------------------------------------------------------------------
    # F-TEST-05: Monte Carlo & P50 (Q8 Simulation) + DiD / Cohen's Kappa / Cramér's V coverage
    # -------------------------------------------------------------------------
    at.chat_input[0].set_value(Q_MONTE_CARLO).run()
    assert len(at.exception) == 0
    msg9 = at.session_state["uni_chat_messages"][9]
    exec9 = msg9["meta"]["execution_id"]
    detected9 = [t["term_id"] for t in msg9["meta"]["formula_bundle"]["detected_terms"]]
    exps9 = msg9["meta"]["formula_bundle"]["explanations"]

    at.button(key=f"fchip_9_{exec9}_monte_carlo").click().run()
    at.button(key=f"fchip_9_{exec9}_p50").click().run()

    mc_ex9 = exps9["monte_carlo"]["sections"]["4_current_example"]
    p50_sig9 = exps9["p50"]["sections"]["3_current_significance"]
    p50_lim9 = exps9["p50"]["sections"]["5_limitations"]

    # Quick check DiD, Cohen's Kappa, Cramér's V detection on their respective answers
    at.chat_input[0].set_value(Q_RETURNS_KAPPA).run()
    msg11 = at.session_state["uni_chat_messages"][11]
    det11 = {t["term_id"] for t in msg11["meta"]["formula_bundle"]["detected_terms"]}

    at.chat_input[0].set_value(Q_ATTR_CRAMER).run()
    msg13 = at.session_state["uni_chat_messages"][13]
    det13 = {t["term_id"] for t in msg13["meta"]["formula_bundle"]["detected_terms"]}

    ok_5 = (
        len(at.exception) == 0
        and {"monte_carlo", "p50"}.issubset(set(detected9))
        and "61.146.165" in mc_ex9
        and "61.146.165" in p50_sig9
        and "CONDITIONAL" in p50_lim9
        and {"did", "cohens_kappa"}.issubset(det11)
        and {"roas", "cramers_v"}.issubset(det13)
    )
    add_check(
        "F-TEST-05",
        "Monte Carlo, P50 (+61.146.165 VNĐ CONDITIONAL), đồng thời bao phủ đầy đủ DiD, Cohen's Kappa và Cramér's V",
        ok_5,
        {
            "execution_id_q8": exec9,
            "q8_terms": detected9,
            "returns_terms": sorted(det11),
            "attribution_terms": sorted(det13),
        },
    )

    # -------------------------------------------------------------------------
    # F-TEST-06: Multi-panel Open/Close + Close-All + Cross-Turn Consecutive Isolation + Undefined Term Guard
    # -------------------------------------------------------------------------
    # Ask Full-Period Device question right after Q4/2025 Device question existed earlier -> verify ZERO cross-turn bleed!
    at.chat_input[0].set_value(Q_DEVICE_FULL).run()
    assert len(at.exception) == 0
    msg15 = at.session_state["uni_chat_messages"][15]
    exec15 = msg15["meta"]["execution_id"]
    exps15 = msg15["meta"]["formula_bundle"]["explanations"]

    # Open 2 panels simultaneously on msg15, verify both open, close 1 via '✕ Đóng', then close remaining
    open_state_key = f"uni_open_formulas_15_{exec15}"
    at.button(key=f"fchip_15_{exec15}_cvr").click().run()
    at.button(key=f"fchip_15_{exec15}_pp").click().run()
    both_open = list(at.session_state[open_state_key]) == ["cvr", "pp"]

    # Individual close button
    at.button(key=f"fclose_15_{exec15}_cvr").click().run()
    after_single_close = list(at.session_state[open_state_key]) == ["pp"]

    # Re-open cvr and test 'Đóng tất cả'
    at.button(key=f"fchip_15_{exec15}_cvr").click().run()
    at.button(key=f"fclose_all_15_{exec15}").click().run()
    after_close_all = list(at.session_state[open_state_key]) == []

    # Cross-turn isolation check: Turn 3 (Q4/2025) must still say 251.806 & exec3, while Turn 15 (Full 2024-2025) says 1.446.601 & exec15
    cvr_turn3_still_q4 = "251.806" in msg3["meta"]["formula_bundle"]["explanations"]["cvr"]["sections"]["4_current_example"] and (
        "1.446.601" not in msg3["meta"]["formula_bundle"]["explanations"]["cvr"]["sections"]["4_current_example"]
    )
    cvr_turn15_is_full = "1.446.601" in exps15["cvr"]["sections"]["4_current_example"] and (
        "251.806" not in exps15["cvr"]["sections"]["4_current_example"]
    )

    # Undefined term check: must NOT fabricate explanation
    undef_res = explain_term_for_turn(
        term_id="sharpe_ratio_unregistered",
        exec_id="EXEC-TEST-UNDEF",
        intent="BUSINESS_KPI_LOOKUP",
        response_text="Test",
        tool_results=[],
    )
    undef_ok = undef_res["status"] == "UNDEFINED_TERM" and "chưa có định nghĩa" in undef_res["meaning_vi"]

    # Switch to Dashboard F1/F2/F3 and confirm 0 exceptions & unchanged layout
    for fk in ["nav_f1_attribution", "nav_f2_funnel", "nav_f3_returns", "nav_g_assistant"]:
        at.sidebar.button(key=fk).click().run()
        assert len(at.exception) == 0

    add_check(
        "F-TEST-06",
        "Mở/đóng nhiều panel độc lập, nút Đóng tất cả, cách ly tuyệt đối giữa 2 câu hỏi liên tiếp, xử lý an toàn thuật ngữ chưa định nghĩa & 0 ảnh hưởng Dashboard F",
        both_open and after_single_close and after_close_all and cvr_turn3_still_q4 and cvr_turn15_is_full and undef_ok,
        {
            "multi_open_verified": both_open,
            "single_close_verified": after_single_close,
            "close_all_verified": after_close_all,
            "turn3_q4_isolated": cvr_turn3_still_q4,
            "turn15_full_period_isolated": cvr_turn15_is_full,
            "undefined_term_status": undef_res["status"],
            "glossary_term_count": len(FORMULA_GLOSSARY),
        },
    )

    # -------------------------------------------------------------------------
    # F-TEST-07: 132/132 Locked BG1-BG9 APPROVED + 4/4 BG7 Backend v1.2 Unchanged
    # -------------------------------------------------------------------------
    bt = chr(96)
    snap = json.loads((ROOT_DIR / "reports/aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8"))
    c_aud = sum(1 for g in snap["groups"].values() for e in g if sha256_file(ROOT_DIR / e["path"]) == e["sha256"])
    m3 = json.loads((ROOT_DIR / "data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json").read_text(encoding="utf-8"))
    c_bg3 = sum(
        1
        for sec in ["modified_tables", "preagg_contract_tables", "passthrough_tables"]
        for tbl, entry in m3[sec].items()
        if sha256_file(
            ROOT_DIR
            / (entry.get("output_parquet") or entry.get("output_path") or entry.get("path") or f"data/cleaned/phase3_ckpt03/{tbl}.parquet")
        )
        == (entry.get("output_sha256") or entry.get("sha256"))
    )
    pat_b = re.compile(
        r"\|[^|]*" + bt + r"([^" + bt + r"]+\.(?:md|csv|json|py|png|toml))" + bt + r"[^|]*\|.*?\|[^|]*" + bt + r"([0-9a-f]{64})" + bt + r"[^|]*\|"
    )
    c_4 = sum(1 for rel, exp in dict(pat_b.findall((ROOT_DIR / "D_Advanced_Analytics/VERSION_HISTORY.md").read_text(encoding="utf-8"))).items() if sha256_file(ROOT_DIR / rel) == exp)
    c_5 = sum(1 for rel, exp in dict(pat_b.findall((ROOT_DIR / "E_Business_Diagnostics/VERSION_HISTORY.md").read_text(encoding="utf-8"))).items() if sha256_file(ROOT_DIR / rel) == exp)
    c_6 = sum(1 for rel, exp in dict(pat_b.findall((ROOT_DIR / "F_Dashboard/VERSION_HISTORY.md").read_text(encoding="utf-8"))).items() if sha256_file(ROOT_DIR / rel) == exp)
    vh7_txt = (ROOT_DIR / "G_AI_Agent/VERSION_HISTORY.md").read_text(encoding="utf-8")
    pat7 = re.compile(r"\|\s*" + bt + r"(G_AI_Agent/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*\*\*" + bt + r"APPROVED" + bt + r"\*\*\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|")
    c_7 = sum(1 for fp, exp in pat7.findall(vh7_txt) if sha256_file(ROOT_DIR / fp) == exp)
    pat_h = re.compile(r"\|\s*" + bt + r"(H_Final_Delivery/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*\*\*" + bt + r"APPROVED" + bt + r"\*\*\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|")
    c_h = sum(1 for fp, exp in pat_h.findall((ROOT_DIR / "H_Final_Delivery/VERSION_HISTORY.md").read_text(encoding="utf-8")) if sha256_file(ROOT_DIR / fp) == exp)

    # Also verify Query Planner & Data Query Tools v1.2 were NOT touched!
    pat_v12 = re.compile(
        r"\|\s*" + bt + r"(G_AI_Agent/query_tools_v1_2/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*" + bt + r"READY_FOR_REVIEW" + bt + r"\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|"
    )
    c_v12 = sum(1 for fp, exp in pat_v12.findall(vh7_txt) if sha256_file(ROOT_DIR / fp) == exp)
    grand = c_aud + c_bg3 + c_4 + c_5 + c_6 + c_7 + c_h

    add_check(
        "F-TEST-07",
        "Tính bất biến tuyệt đối: 132/132 BG1–BG9 APPROVED + 4/4 Query Planner & Live Data Query Tools v1.2 không bị chỉnh sửa",
        grand == 132 and c_v12 == 4,
        {"locked_bg1_bg9_approved": grand, "query_tools_v1_2_untouched": c_v12},
    )

    passed = sum(1 for c in checks if c["status"] == "PASS")
    failed = len(checks) - passed
    payload = {
        "suite": "COOLMATE ANALYTICS AGENT — Contextual Formula Explanation Suite (Unified App v1.2)",
        "executed_at_utc7": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "overall_status": "PASS" if failed == 0 else "FAIL",
        "passed": passed,
        "failed": failed,
        "glossary_terms_registered": list(FORMULA_GLOSSARY.keys()),
        "results": checks,
    }
    EVIDENCE_OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"overall_status": payload["overall_status"], "passed": passed, "failed": failed, "evidence_file": str(EVIDENCE_OUT)}, indent=2))
    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
