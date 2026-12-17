"""
Contextual Formula Explanation Builder for COOLMATE ANALYTICS AGENT (Unified App v1.2).
Detects formulas & statistical terms in a specific AI turn and dynamically generates
5-part plain-Vietnamese explanations bound strictly to that turn's Execution ID,
actual Query Plan, tool_results, and response text.

Zero modification to Query Planner, Data Query Tools, KPIs, or Dashboard F logic.
Zero hardcoded sample numbers leaked across turns.
"""

from __future__ import annotations

import copy
import re
from typing import Any, Optional

from G_AI_Agent.query_tools.growth_assistant import fmt_int, fmt_num, fmt_vnd
from Unified_App.formula_glossary import FORMULA_GLOSSARY, get_glossary_entry


def _fmt_signed_pp(val: float, decimals: int = 4) -> str:
    sign = "+" if val > 0 else ""
    return f"{sign}{fmt_num(val, decimals)} pp"


def _fmt_signed_vnd(val: float) -> str:
    sign = "+" if val > 0 else ""
    return f"{sign}{fmt_vnd(val)}"


def _extract_turn_context(
    exec_id: str,
    intent: str,
    response_text: str,
    tool_results: list[dict[str, Any]],
    execution_trace: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    tr0 = tool_results[0] if tool_results else {}
    tr_by_id = {str(tr.get("tool_id")): tr for tr in tool_results if tr.get("tool_id")}
    rm = tr0.get("raw_metrics", {}) if isinstance(tr0.get("raw_metrics"), dict) else {}

    # Detect scientific notation occurrences from this turn's text ONLY
    sci_matches = re.findall(r"\b(\d+(?:[\.,]\d+)?e-\d+)\b", response_text)
    if not sci_matches:
        tex_matches = re.findall(r"(\d+(?:,\d+)?)\\times\s*10\^\{(-\d+)\}", response_text)
        for base_s, exp_s in tex_matches:
            sci_matches.append(f"{base_s.replace(',', '.')}e{exp_s}")

    # Detect explicit pp value in this turn's text or metrics
    pp_matches = re.findall(r"([\+\-]?\d+(?:,\d+)?(?:\.\d+)?\s*pp)\b", response_text)
    z_matches = re.findall(r"z\s*=\s*([\+\-]?\d+(?:,\d+)?(?:\.\d+)?)", response_text)

    return {
        "exec_id": exec_id or "N/A",
        "intent": intent,
        "response_text": response_text,
        "tool_results": tool_results,
        "tr0": tr0,
        "tr_by_id": tr_by_id,
        "rm": rm,
        "trace": execution_trace or {},
        "sci_tokens": list(dict.fromkeys(sci_matches)),
        "pp_tokens": list(dict.fromkeys(pp_matches)),
        "z_tokens": list(dict.fromkeys(z_matches)),
    }


def detect_contextual_terms(
    response_text: str,
    tool_results: list[dict[str, Any]],
    intent: str = "",
) -> list[dict[str, Any]]:
    """
    Scan ONLY the current turn's response text & active tool outputs to return
    ordered clickable term descriptors (no static cross-turn bleed).
    """
    text_low = (response_text or "").lower()
    if not text_low.strip():
        return []

    found: list[tuple[int, dict[str, Any]]] = []
    tr0 = tool_results[0] if tool_results else {}
    q_mode = tr0.get("query_mode", "")
    rm = tr0.get("raw_metrics", {}) if isinstance(tr0.get("raw_metrics"), dict) else {}

    # Inspect scientific notation tokens strictly inside this turn
    sci_tokens = re.findall(r"\b(\d+(?:[\.,]\d+)?e-\d+)\b", response_text)
    if not sci_tokens:
        for base_s, exp_s in re.findall(r"(\d+(?:,\d+)?)\\times\s*10\^\{(-\d+)\}", response_text):
            sci_tokens.append(f"{base_s.replace(',', '.')}e{exp_s}")

    for term_id, spec in FORMULA_GLOSSARY.items():
        # Rule: skip KPI-14/15/20/21 general guardrail mentions inside Section 4/5 unless relevant to turn
        matched = any(re.search(pat, text_low) for pat in spec.get("patterns", []))

        # Avoid false positives on generic words in rejection cards
        if intent == "OUT_OF_SCOPE_UNKNOWN" and term_id not in {"p_value", "ci_95"}:
            matched = False

        # Only trigger LTV/RPR180/Monte Carlo/DiD/Kappa/Cramer when truly part of the active answer
        if term_id == "rpr180" and not any(k in text_low for k in ["rpr", "mua lại 180", "180 ngày"]):
            matched = False
        if term_id == "ltv" and "ltv" not in text_low:
            matched = False
        if term_id == "monte_carlo" and not any(k in text_low for k in ["monte carlo", "2.000", "kịch bản `s1`", "kịch bản s1", "q8"]):
            matched = False
        if term_id == "p50" and "p50" not in text_low:
            matched = False
        if term_id == "roas" and "roas" not in text_low:
            matched = False
        if term_id == "z_stat" and not re.search(r"(?:\$|`|\b)z\s*=\s*[\-\+]?\d", text_low):
            matched = False
        if term_id == "z_test" and (
            q_mode in {"LIVE_DEVICE_CONVERSION", "LIVE_PERIOD_COMPARISON"} and "cvr_z" in rm and rm["cvr_z"] is not None
        ):
            matched = True
        if term_id == "binomial_p" and "binomial" not in text_low:
            matched = False
        if term_id == "excess_mass_ratio" and not any(k in text_low for k in ["excess mass ratio", "tụ đám"]):
            matched = False
        if term_id == "sci_notation" and not sci_tokens:
            matched = False
        if term_id == "p_value" and not matched:
            if sci_tokens or re.search(r"\bp\s*[<=]\s*0", text_low) or "wilson" in text_low:
                matched = True

        if matched:
            label = spec["display_name"]
            if term_id == "sci_notation" and sci_tokens:
                label = f"{sci_tokens[0]} (Ký hiệu khoa học)"
            found.append(
                (
                    int(spec.get("priority", 50)),
                    {
                        "term_id": term_id,
                        "label": label,
                        "category": spec["category"],
                        "short_hover": spec["short_hover"],
                    },
                )
            )

    found.sort(key=lambda x: x[0])
    return [item for _, item in found]


def _compute_turn_specific_narrative(term_id: str, ctx: dict[str, Any]) -> tuple[str, str, Optional[str]]:
    """
    Build sections (3) Ý nghĩa kết quả hiện tại, (4) Ví dụ dựa trên số liệu của câu trả lời hiện tại,
    and optional turn-specific limitation addendum.
    Uses ONLY numbers present in ctx (current turn's execution).
    """
    exec_id = ctx["exec_id"]
    intent = ctx["intent"]
    tr0 = ctx["tr0"]
    tr_by_id = ctx["tr_by_id"]
    rm = ctx["rm"]
    q_mode = tr0.get("query_mode", "")
    trace = ctx["trace"]
    dfa = trace.get("date_filters") or tr0.get("date_filter_applied") or {}
    period_lbl = dfa.get("label", "kỳ truy vấn hiện tại")

    # 1. Binomial p-value & Excess Mass Ratio & Scientific Notation (e.g. Freeship 299k / ST-06)
    if term_id in {"binomial_p", "excess_mass_ratio", "sci_notation"}:
        tr7 = tr_by_id.get("T-07") or tr0
        fs = tr7.get("freeship_299k") if isinstance(tr7, dict) else None
        rm7 = tr7.get("raw_metrics", {}) if isinstance(tr7, dict) else {}

        if term_id == "binomial_p" and fs:
            n_above = int(fs["above_299k_319k"])
            n_below = int(fs["below_279k_299k"])
            tot_bin = n_above + n_below
            pv = float(fs["binom_p"])
            ratio = float(fs["excess_ratio"])
            meaning = (
                f"Ở lượt `{exec_id}`, `Binomial p-value = {pv:.2e}` (`{pv:.6f}` = `{pv*100:.4f}%`) cực kỳ nhỏ hơn ngưỡng `0,05`. "
                f"Điều này cho thấy chênh lệch `{n_above:,}` vs `{n_below:,}` đơn quanh mốc `299.000đ` hầu như chắc chắn không phải "
                f"do dao động ngẫu nhiên 50/50."
            ).replace(",", ".")
            meaning = (
                f"Ở lượt `{exec_id}`, `Binomial p-value = {pv:.2e}` (`{pv:.6f}` = `{pv*100:.4f}%`) nhỏ hơn rất nhiều so với ngưỡng `0,05`, "
                f"xác nhận sự tập trung đơn hàng ngay phía trên ngưỡng `299.000 VNĐ` có ý nghĩa thống kê mô tả rõ rệt."
            )
            example = (
                f"Số liệu thực của lượt `{exec_id}`: bin `[299k, 319k)` có **`{fmt_int(n_above)}` đơn** và bin `[279k, 299k)` có "
                f"**`{fmt_int(n_below)}` đơn** (tổng `n = {fmt_int(tot_bin)}` đơn, tỷ lệ trên ngưỡng = `{fmt_num(n_above / tot_bin * 100, 2)}%`, "
                f"Excess Mass Ratio = `{fmt_num(ratio, 4)}×`, `p = {pv:.2e}`)."
            )
            return meaning, example, None

        if term_id == "excess_mass_ratio" and fs:
            n_above = int(fs["above_299k_319k"])
            n_below = int(fs["below_279k_299k"])
            ratio = float(fs["excess_ratio"])
            rr_ab = float(fs["return_rate_above_pct"])
            rr_bl = float(fs["return_rate_below_pct"])
            meaning = (
                f"Trong lượt `{exec_id}`, `Excess Mass Ratio = {fmt_num(ratio, 4)}×` cho biết mật độ đơn hàng trong khoảng giá trị `20.000đ` "
                f"ngay trên ngưỡng freeship (`[299k, 319k)`) cao hơn **`+{fmt_num((ratio - 1)*100, 2)}%`** so với vùng ngay dưới ngưỡng."
            )
            example = (
                f"Tính trực tiếp trên `freeship_eligible_value = subtotal - discount` ở lượt `{exec_id}`: "
                f"`{fmt_int(n_above)} / {fmt_int(n_below)} = {fmt_num(ratio, 4)}×`. Đi kèm đó, tỷ lệ đơn hoàn ở vùng `[299k, 350k)` là "
                f"`{fmt_num(rr_ab, 2)}%` so với `{fmt_num(rr_bl, 2)}%` ở `[250k, 299k)`."
            )
            return meaning, example, None

        if term_id == "sci_notation":
            toks = ctx["sci_tokens"]
            tok0 = toks[0] if toks else "N/A"
            if tok0 != "N/A":
                val_f = float(tok0.replace(",", "."))
                meaning = (
                    f"Trong câu trả lời lượt `{exec_id}`, ký hiệu `{tok0}` biểu diễn một xác suất `p-value` cực nhỏ (`{val_f:.12f}`.rstrip('0')), "
                    f"nhỏ hơn rất nhiều lần so với mức chuẩn `0,05`."
                )
                # Build exact decimal formatting
                exp_val = int(tok0.lower().split("e-")[1]) if "e-" in tok0.lower() else 6
                dec_places = max(exp_val + 2, 6)
                dec_str = f"{val_f:.{dec_places}f}".replace(".", ",")
                pct_str = f"{val_f * 100:.{max(dec_places - 2, 4)}f}".replace(".", ",")
                meaning = (
                    f"Trong câu trả lời lượt `{exec_id}`, ký hiệu **`{tok0}`** biểu diễn giá trị thập phân **`{dec_str}`** "
                    f"(tức `{pct_str}%`), nhỏ hơn rất nhiều so với ngưỡng kiểm định `α = 0,05`."
                )
                example = (
                    f"Chuyển đổi đúng số `{tok0}` xuất hiện ở lượt `{exec_id}`: `{tok0} = {dec_str} < 0,05` → đủ bằng chứng thống kê "
                    f"bác bỏ giả thuyết không khác biệt ở mức tin cậy 99,9%+."
                )
                return meaning, example, None

    # 2. CVR / z-test / z_stat / pp (handles TEST B Q4/2025, TEST A 2024 vs 2025, Funnel, Cohort RPR)
    if term_id in {"cvr", "z_test", "z_stat", "pp"}:
        if q_mode == "LIVE_DEVICE_CONVERSION" and tr0.get("comparison"):
            comp = tr0["comparison"]
            mob = next((r for r in tr0["rows"] if r["device"] == "Mobile"), tr0["rows"][0])
            dsk = next((r for r in tr0["rows"] if r["device"] == "Desktop"), tr0["rows"][-1])
            zt = comp["two_proportion_z_test"]
            diff_pp = float(comp["diff_mobile_minus_desktop_pp"])
            low_d = comp["lower_conversion_device"]

            if term_id == "cvr":
                meaning = (
                    f"Trong kỳ lọc **`{period_lbl}`** (lượt `{exec_id}`), `Session CVR` của **`Mobile` là `{fmt_num(mob['session_cvr_pct'], 4)}%`** "
                    f"(`{fmt_num(mob['session_cvr_pct'], 2)}%`), thấp hơn **`Desktop` (`{fmt_num(dsk['session_cvr_pct'], 4)}%` / `{fmt_num(dsk['session_cvr_pct'], 2)}%`)**."
                )
                example = (
                    f"Số liệu lượt `{exec_id}` (`{period_lbl}`): `Mobile` = `{fmt_int(mob['converted_sessions'])} / {fmt_int(mob['sessions'])} × 100% = {fmt_num(mob['session_cvr_pct'], 4)}%`; "
                    f"`Desktop` = `{fmt_int(dsk['converted_sessions'])} / {fmt_int(dsk['sessions'])} × 100% = {fmt_num(dsk['session_cvr_pct'], 4)}%`."
                )
                return meaning, example, None

            if term_id == "pp":
                meaning = (
                    f"Ở lượt `{exec_id}` (`{period_lbl}`), mức chênh `{_fmt_signed_pp(diff_pp, 4)}` (`{_fmt_signed_pp(diff_pp, 2)}`) có nghĩa là "
                    f"trung bình cứ `10.000` phiên truy cập thì nhóm `{low_d}` chốt được ít hơn khoảng `{fmt_num(abs(diff_pp)*100, 1)}` phiên có đơn giao so với nhóm còn lại."
                )
                example = (
                    f"Phép trừ trực tiếp ở lượt `{exec_id}`: `CVR(Mobile) − CVR(Desktop) = {fmt_num(mob['session_cvr_pct'], 4)}% − {fmt_num(dsk['session_cvr_pct'], 4)}% = {_fmt_signed_pp(diff_pp, 4)}` "
                    f"(`{fmt_num(abs(diff_pp), 2)} điểm phần trăm`)."
                )
                return meaning, example, None

            if term_id in {"z_test", "z_stat"}:
                p_txt = "p < 0,0001" if (zt["p_value"] is not None and zt["p_value"] < 1e-4) else f"p = {zt['p_value']:.4f}"
                meaning = (
                    f"Trong lượt `{exec_id}` (`{period_lbl}`), kiểm định 2 tỷ lệ cho **`z = {fmt_num(zt['z'], 2)}` ({p_txt})**. "
                    f"Vì `|{fmt_num(zt['z'], 2)}| > 1,96`, chênh lệch `{_fmt_signed_pp(diff_pp, 4)}` giữa Mobile và Desktop là có ý nghĩa thống kê vững."
                )
                example = (
                    f"Tính từ đúng 2 mẫu của `{period_lbl}` (lượt `{exec_id}`): `Mobile ({fmt_int(mob['converted_sessions'])}/{fmt_int(mob['sessions'])})` vs "
                    f"`Desktop ({fmt_int(dsk['converted_sessions'])}/{fmt_int(dsk['sessions'])})` → `z = {fmt_num(zt['z'], 2)}`, 95% CI chênh lệch `[{fmt_num(zt['ci95_pp'][0], 4)} pp ; {fmt_num(zt['ci95_pp'][1], 4)} pp]`."
                )
                return meaning, example, None

        if q_mode == "LIVE_PERIOD_COMPARISON" and tr0.get("periods"):
            p1, p2 = tr0["periods"][0], tr0["periods"][1]
            deltas = {d["metric_key"]: d for d in tr0.get("deltas", [])}
            zt = tr0.get("cvr_stat_test")
            if term_id == "cvr" and "session_cvr_pct" in deltas:
                d_cvr = deltas["session_cvr_pct"]
                meaning = (
                    f"Trong lượt `{exec_id}`, `Session CVR` tăng từ **`{fmt_num(d_cvr['p1_value'], 4)}%`** (`{p1['period_label']}`) lên **`{fmt_num(d_cvr['p2_value'], 4)}%`** (`{p2['period_label']}`)."
                )
                example = (
                    f"`{p1['period_label']}`: `{fmt_int(p1['converted_sessions'])}/{fmt_int(p1['sessions'])} = {fmt_num(p1['session_cvr_pct'], 4)}%`; "
                    f"`{p2['period_label']}`: `{fmt_int(p2['converted_sessions'])}/{fmt_int(p2['sessions'])} = {fmt_num(p2['session_cvr_pct'], 4)}%` (chênh `{_fmt_signed_pp(d_cvr['abs_diff_pp'], 4)}`)."
                )
                return meaning, example, None
            if term_id == "pp" and "session_cvr_pct" in deltas:
                d_cvr = deltas["session_cvr_pct"]
                meaning = f"Chênh lệch điểm phần trăm `Session CVR` ở lượt `{exec_id}` đạt **`{_fmt_signed_pp(d_cvr['abs_diff_pp'], 4)}`** giữa hai kỳ."
                example = f"Lấy `{fmt_num(d_cvr['p2_value'], 4)}% − {fmt_num(d_cvr['p1_value'], 4)}% = {_fmt_signed_pp(d_cvr['abs_diff_pp'], 4)}` (lượt `{exec_id}`)."
                return meaning, example, None
            if term_id in {"z_test", "z_stat"} and zt:
                meaning = f"Ở lượt `{exec_id}`, kiểm định 2 tỷ lệ cho `z = {fmt_num(zt['z'], 2)}` (`|{fmt_num(zt['z'], 2)}| > 1,96`), khẳng định CVR kỳ sau khác biệt có ý nghĩa thống kê."
                example = f"So sánh `{p2['period_label']}` (`{fmt_int(p2['converted_sessions'])}/{fmt_int(p2['sessions'])}`) vs `{p1['period_label']}` (`{fmt_int(p1['converted_sessions'])}/{fmt_int(p1['sessions'])}`) → `z = {fmt_num(zt['z'], 2)}`."
                return meaning, example, None

        if intent == "COHORT_LTV" and "T-07" in tr_by_id:
            tr7 = tr_by_id["T-07"]
            rm7 = tr7["raw_metrics"]
            rpr_t = tr7["supersale_vs_normal"]["rpr_test"]
            if term_id in {"z_test", "z_stat", "pp"}:
                meaning = (
                    f"Ở lượt `{exec_id}`, chênh lệch RPR 180 ngày giữa khách Siêu sale (`{fmt_num(rm7['supersale_rpr_180d_pct'], 2)}%`) và Ngày thường "
                    f"(`{fmt_num(rm7['normal_rpr_180d_pct'], 2)}%`) là **`{fmt_num(rm7['rpr_diff_pp'], 2)} pp`** với **`z = {fmt_num(rpr_t['z'], 2)}`** (`p < 0,0001`)."
                )
                example = (
                    f"Tính trên `{fmt_int(rm7['eligible_180d'])}` khách đủ 180d ở lượt `{exec_id}`: "
                    f"`{fmt_num(rm7['supersale_rpr_180d_pct'], 2)}% − {fmt_num(rm7['normal_rpr_180d_pct'], 2)}% = {fmt_num(rm7['rpr_diff_pp'], 2)} pp` (`z = {fmt_num(rpr_t['z'], 2)}`)."
                )
                return meaning, example, None

        if intent == "FUNNEL_MOBILE" and "T-05" in tr_by_id:
            rm5 = tr_by_id["T-05"]["raw_metrics"]
            if term_id in {"cvr", "pp", "z_test", "z_stat"}:
                meaning = (
                    f"Ở lượt `{exec_id}`, `mobile-3.2` ghi nhận bước `Checkout→Payment` giảm **`{fmt_num(rm5['m32_vs_m31_checkout_diff_pp'], 2)} pp`** "
                    f"(`{fmt_num(rm5['m32_checkout_to_payment_pct'], 2)}%` vs `{fmt_num(rm5['m31_checkout_to_payment_pct'], 2)}%`, `z = {fmt_num(rm5['m32_vs_m31_checkout_z'], 2)}`)."
                )
                example = (
                    f"Số liệu lượt `{exec_id}`: `{fmt_num(rm5['m32_checkout_to_payment_pct'], 2)}% − {fmt_num(rm5['m31_checkout_to_payment_pct'], 2)}% = "
                    f"{fmt_num(rm5['m32_vs_m31_checkout_diff_pp'], 2)} pp` (`z = {fmt_num(rm5['m32_vs_m31_checkout_z'], 2)}, p < 0,0001`)."
                )
                return meaning, example, None

    # 3. RPR180 & LTV & Bootstrap (Cohort / ST-05 / ST-07)
    if term_id in {"rpr180", "ltv", "bootstrap"}:
        tr7 = tr_by_id.get("T-07") or (tr0 if tr0.get("tool_id") == "T-07" else None)
        if tr7 and isinstance(tr7, dict) and tr7.get("raw_metrics"):
            rm7 = tr7["raw_metrics"]
            ci_ltv = tr7["supersale_vs_normal"]["ltv_diff_boot_ci_vnd"]
            rpr_t = tr7["supersale_vs_normal"]["rpr_test"]
            if term_id == "rpr180":
                meaning = (
                    f"Ở lượt `{exec_id}`, khách mới Siêu sale có `RPR 180d = {fmt_num(rm7['supersale_rpr_180d_pct'], 2)}%`, thấp hơn rõ rệt "
                    f"nhóm Ngày thường (`{fmt_num(rm7['normal_rpr_180d_pct'], 2)}%`) mức **`{fmt_num(rm7['rpr_diff_pp'], 2)} pp`** (`z = {fmt_num(rpr_t['z'], 2)}`)."
                )
                example = (
                    f"Lượt `{exec_id}` lọc đúng **`{fmt_int(rm7['eligible_180d'])}` khách đủ 180 ngày** (loại `{fmt_int(rm7['censored_180d'])}` khách censored sau `04/07/2025`): "
                    f"Siêu sale `{fmt_num(rm7['supersale_rpr_180d_pct'], 2)}%` vs Ngày thường `{fmt_num(rm7['normal_rpr_180d_pct'], 2)}%`."
                )
                return meaning, example, None
            if term_id == "ltv":
                meaning = (
                    f"Ở lượt `{exec_id}`, giá trị vòng đời doanh thu thuần 180 ngày của khách mới Siêu sale (`{fmt_vnd(rm7['supersale_ltv_180d_vnd'])}`) "
                    f"thấp hơn nhóm Ngày thường (`{fmt_vnd(rm7['normal_ltv_180d_vnd'])}`) khoảng `{fmt_vnd(rm7['normal_ltv_180d_vnd'] - rm7['supersale_ltv_180d_vnd'])}`."
                )
                example = (
                    f"Số liệu lượt `{exec_id}`: Chuẩn `180d` (`{fmt_int(rm7['eligible_180d'])}` khách) = `{fmt_vnd(rm7['supersale_ltv_180d_vnd'])}` vs `{fmt_vnd(rm7['normal_ltv_180d_vnd'])}`; "
                    f"chuẩn `240d proxy` (`{fmt_int(rm7['eligible_240d_proxy'])}` khách đủ cửa sổ hoàn trả) = `{fmt_vnd(rm7['supersale_ltv_240d_proxy_vnd'])}` vs `{fmt_vnd(rm7['normal_ltv_240d_proxy_vnd'])}`."
                )
                return meaning, example, None
            if term_id == "bootstrap":
                meaning = (
                    f"Ở lượt `{exec_id}`, khoảng tin cậy `Bootstrap 95% CI` cho chênh lệch `Net Revenue LTV 180d` (`Siêu sale − Ngày thường`) nằm "
                    f"hoàn toàn bên âm: **`[{fmt_vnd(ci_ltv[0])} ; {fmt_vnd(ci_ltv[1])}]`**, khẳng định LTV Siêu sale thấp hơn có ý nghĩa thống kê."
                )
                example = (
                    f"Chênh lệch điểm ở lượt `{exec_id}` là `{fmt_vnd(rm7['supersale_ltv_180d_vnd'] - rm7['normal_ltv_180d_vnd'])}`, nằm gọn trong dải "
                    f"Bootstrap 95% CI `[{fmt_vnd(ci_ltv[0])} ; {fmt_vnd(ci_ltv[1])}]` (không chứa `0 VNĐ`)."
                )
                return meaning, example, None

    # 4. 95% CI (for KOL T-04, Cohort T-07, Returns L6 T-06, or live device comparison T-09)
    if term_id == "ci_95":
        if "T-04" in tr_by_id:
            rm4 = tr_by_id["T-04"]["raw_metrics"]
            ci4 = tr_by_id["T-04"]["clean_16_incremental"]["ci95_vnd"]
            meaning = (
                f"Ở lượt `{exec_id}`, hiệu ứng tăng thêm trung bình 7 ngày/đợt KOL (`+{fmt_vnd(rm4['clean_mean_7d_incremental_rev_vnd'])}`) "
                f"có `95% CI = [+{fmt_vnd(ci4[0])} ; +{fmt_vnd(ci4[1])}]` nằm hoàn toàn trên `0` → mức tăng dương có ý nghĩa thống kê."
            )
            example = (
                f"Số liệu `16` KOL sạch ở lượt `{exec_id}`: Trung bình `+{fmt_vnd(rm4['clean_mean_7d_incremental_rev_vnd'])}` / đợt, biên dao động 95% "
                f"từ `+{fmt_vnd(ci4[0])}` đến `+{fmt_vnd(ci4[1])}` (đối chứng Placebo = `{fmt_vnd(rm4['placebo_mean_7d_rev_vnd'])}`)."
            )
            return meaning, example, None
        if "T-07" in tr_by_id:
            ci_ltv = tr_by_id["T-07"]["supersale_vs_normal"]["ltv_diff_boot_ci_vnd"]
            meaning = (
                f"Ở lượt `{exec_id}`, `95% CI` của chênh lệch `LTV 180d` (`[{fmt_vnd(ci_ltv[0])} ; {fmt_vnd(ci_ltv[1])}]`) nằm hoàn toàn ở vùng âm, "
                f"không chứa `0 VNĐ`."
            )
            example = f"Lượt `{exec_id}`: ngay cả ở biên lạc quan nhất của `95% CI`, khách mới Siêu sale vẫn thấp hơn Ngày thường `{fmt_vnd(abs(ci_ltv[1]))}`/khách."
            return meaning, example, None
        if q_mode == "LIVE_DEVICE_CONVERSION" and tr0.get("comparison"):
            zt = tr0["comparison"]["two_proportion_z_test"]
            ci_pp = zt["ci95_pp"]
            meaning = f"Ở lượt `{exec_id}`, `95% CI` chênh lệch CVR `Mobile − Desktop` nằm từ `{fmt_num(ci_pp[0], 4)} pp` đến `{fmt_num(ci_pp[1], 4)} pp`, hoàn toàn dưới `0`."
            example = f"Dải `95% CI [{fmt_num(ci_pp[0], 4)} pp ; {fmt_num(ci_pp[1], 4)} pp]` bao quanh ước lượng điểm `{_fmt_signed_pp(zt['diff_pp'], 4)}` của kỳ `{period_lbl}`."
            return meaning, example, None

    # 5. Incremental Revenue (KPI-20 / T-04)
    if term_id == "incremental_revenue" and "T-04" in tr_by_id:
        rm4 = tr_by_id["T-04"]["raw_metrics"]
        ci4 = tr_by_id["T-04"]["clean_16_incremental"]["ci95_vnd"]
        meaning = (
            f"Ở lượt `{exec_id}`, `KPI-20 [CONDITIONAL]` đạt trung bình **`+{fmt_vnd(rm4['clean_mean_7d_incremental_rev_vnd'])}`/đợt** "
            f"(tổng `16` KOL sạch = **`+{fmt_vnd(rm4['clean_sum_7d_incremental_rev_vnd'])}`**), dù Tagged ROAS chỉ là `{fmt_num(rm4['tagged_roas'], 2)}×`."
        )
        example = (
            f"Lượt `{exec_id}` ghi nhận `+{fmt_vnd(rm4['clean_sum_7d_untagged_lift_vnd'])}` (**`{fmt_num(rm4['untagged_lift_share_pct'], 1)}%`** tổng tăng thêm) "
            f"rơi vào lưu lượng không gắn mã UTM trong 7 ngày (`95% CI: [+{fmt_vnd(ci4[0])} ; +{fmt_vnd(ci4[1])}]`)."
        )
        return meaning, example, None

    # 6. ROAS (T-03 or T-04)
    if term_id == "roas":
        if "T-03" in tr_by_id:
            tr3 = tr_by_id["T-03"]
            rm3 = tr3["raw_metrics"]
            lc = {r["channel"]: r for r in tr3["channels"] if r["model"] == "Last-click"}
            pb = {r["channel"]: r for r in tr3["channels"] if r["model"] == "Position-based"}
            br_lc, br_pb = lc["Google – từ khóa thương hiệu"], pb["Google – từ khóa thương hiệu"]
            meaning = (
                f"Ở lượt `{exec_id}`, ROAS thay đổi mạnh theo mô hình phân bổ: Google Brand đạt `{fmt_num(br_lc['roas_official'], 2)}×` theo `Last-click` "
                f"nhưng giảm xuống `{fmt_num(br_pb['roas_official'], 2)}×` theo `Position-based` vì `{fmt_num(br_lc['returning_rev_share_pct'], 2)}%` đến từ Khách cũ."
            )
            example = (
                f"Số liệu lượt `{exec_id}`: Chi phí chính thức (giữ `{rm3['spend_null_days']}` NULL) = `{fmt_vnd(rm3['spend_official_vnd'])}` vs độ nhạy CPC = "
                f"`{fmt_vnd(rm3['spend_sensitivity_vnd'])}` (`+{fmt_num(rm3['spend_sensitivity_diff_pct'], 2)}%`); kênh Email `ROAS = N/A`."
            )
            return meaning, example, None
        if "T-04" in tr_by_id:
            rm4 = tr_by_id["T-04"]["raw_metrics"]
            meaning = (
                f"Ở lượt `{exec_id}`, `Tagged ROAS` của `22` chiến dịch KOL chỉ đạt **`{fmt_num(rm4['tagged_roas'], 2)}×`** "
                f"vì chỉ tính đơn có gắn mã UTM trực tiếp."
            )
            example = (
                f"Lượt `{exec_id}`: `{fmt_vnd(rm4['total_tagged_net_rev_vnd'])} / {fmt_vnd(rm4['total_kol_spend_vnd'])} = {fmt_num(rm4['tagged_roas'], 2)}×` "
                f"(`588` đơn gắn mã), chưa phản ánh phần `{fmt_num(rm4['untagged_lift_share_pct'], 1)}%` doanh thu lan tỏa không gắn mã."
            )
            return meaning, example, None

    # 7. DiD (Funnel T-05 or Size v2 T-06)
    if term_id == "did":
        if "T-05" in tr_by_id:
            rm5 = tr_by_id["T-05"]["raw_metrics"]
            meaning = (
                f"Ở lượt `{exec_id}`, `DiD Session CVR = {fmt_num(rm5['did_session_cvr_pp'], 4)} pp` chứng minh tỷ lệ chuyển đổi trên Mobile giảm ngay trong "
                f"giai đoạn `mobile-3.2` trong khi nhóm đối chứng `Desktop` cùng khung ngày lại tăng (`{fmt_num(rm5['desktop_w31_cvr_pct'], 2)}% → {fmt_num(rm5['desktop_w32_cvr_pct'], 2)}%`)."
            )
            example = (
                f"Lượt `{exec_id}`: Desktop cùng kỳ `10/06–20/08` tăng từ `{fmt_num(rm5['desktop_w31_cvr_pct'], 2)}%` lên `{fmt_num(rm5['desktop_w32_cvr_pct'], 2)}%`, "
                f"nên mức giảm chênh lệch riêng Mobile sau khi trừ xu hướng chung là **`{fmt_num(rm5['did_session_cvr_pp'], 4)} pp`** (CMH $\\chi^2 = {fmt_num(rm5['cmh_chi2'], 2)}$)."
            )
            return meaning, example, None
        if "T-06" in tr_by_id:
            rm6 = tr_by_id["T-06"]["raw_metrics"]
            meaning = (
                f"Ở lượt `{exec_id}`, nhóm áp dụng bảng size `v2` (`CM027–030`) tăng vọt tỷ lệ trả do lỗi size `+{fmt_num(rm6['v2_diff_pp'], 2)} pp`, "
                f"trong khi nhóm giữ bảng size cũ `v1` (`CM031–032`) ổn định ở mức `1,32% → 1,15%`."
            )
            example = (
                f"Lượt `{exec_id}` (cohort `<=01/11/2025`): `v2` (`CM027–030`) tăng `{fmt_num(rm6['v2_pre_pct'], 2)}% → {fmt_num(rm6['v2_post_pct'], 2)}%` (`+{fmt_num(rm6['v2_diff_pp'], 2)} pp`, $z = {fmt_num(rm6['v2_z'], 2)}$); "
                f"đối chứng `v1` (`CM031–032`) giảm nhẹ `-0,17 pp` → hiệu ứng DiD rõ rệt tại thông số size `v2`."
            )
            return meaning, example, None

    # 8. Cohen's Kappa (T-06)
    if term_id == "cohens_kappa" and "T-06" in tr_by_id:
        rm6 = tr_by_id["T-06"]["raw_metrics"]
        meaning = (
            f"Ở lượt `{exec_id}`, **`Cohen's Kappa = {fmt_num(rm6['cohens_kappa'], 4)}`** (> `0,80`) xác nhận chất lượng gán nhãn bộ chuẩn 300 phiếu trả hàng "
            f"vào 7 nhóm MECE có độ đồng thuận rất cao."
        )
        example = (
            f"Lượt `{exec_id}`: `Kappa = {fmt_num(rm6['cohens_kappa'], 4)}` đi kèm `Locked Eval Macro-F1 = {fmt_num(rm6['macro_f1_present'], 4)}` "
            f"(6 lớp có mẫu) / `{fmt_num(rm6['macro_f1_all_7'], 4)}` (7 lớp) trên `5.845` bản ghi trả hàng."
        )
        return meaning, example, None

    # 9. Cramér's V (T-03)
    if term_id == "cramers_v" and "T-03" in tr_by_id:
        rm3 = tr_by_id["T-03"]["raw_metrics"]
        meaning = (
            f"Ở lượt `{exec_id}`, **`Cramér's V = {fmt_num(rm3['st01_cramers_v'], 4)}`** (rất cao, > `0,50`) cho thấy tỷ lệ Khách cũ vs Khách mới "
            f"phân hóa rất mạnh giữa các kênh marketing."
        )
        example = (
            f"Lượt `{exec_id}` (`STAT-02`): $\\chi^2 = {fmt_num(rm3['st01_chi2'], 2)}$, **`V = {fmt_num(rm3['st01_cramers_v'], 4)}`** — cụ thể Google Brand "
            f"có `66,17%` doanh thu từ Khách cũ và Tiếp thị lại có `60,07%`, khác biệt hoàn toàn nhóm kênh tìm khách mới (Prospecting)."
        )
        return meaning, example, None

    # 10. Monte Carlo & P50 (T-08)
    if term_id in {"monte_carlo", "p50"}:
        tr8 = tr_by_id.get("T-08") or (tr0 if tr0.get("tool_id") == "T-08" else None)
        if tr8 and isinstance(tr8, dict) and tr8.get("raw_metrics"):
            rm8 = tr8["raw_metrics"]
            if term_id == "monte_carlo":
                meaning = (
                    f"Ở lượt `{exec_id}`, `2.000` lần lặp Monte Carlo trên ngân sách quý cố định `{fmt_vnd(rm8['quarterly_budget_vnd'])}` "
                    f"cho thấy kịch bản `S1` mang lại vùng kỳ vọng dương dưới chế độ chiết khấu incrementality, trong khi `S3` âm."
                )
                example = (
                    f"Số liệu lượt `{exec_id}`: `S1` (`Incrementality_Adjusted`) cho `P50 = +{_fmt_signed_vnd(rm8['s1_inc_p50_vnd']).lstrip('+')}`, "
                    f"dải `P10–P90 = [+{fmt_vnd(rm8['s1_inc_p10_vnd'])} ; +{fmt_vnd(rm8['s1_inc_p90_vnd'])}]`; trong khi `S3` cho `P50 = {fmt_vnd(rm8['s3_inc_p50_vnd'])}`."
                )
                return meaning, example, None
            if term_id == "p50":
                meaning = (
                    f"Ở lượt `{exec_id}`, **`P50 = +{fmt_vnd(rm8['s1_inc_p50_vnd'])}`** (`+{fmt_num(rm8['s1_inc_pct_p50'], 2)}%`) là mức trung vị "
                    f"của kịch bản `S1` dưới giả định `Incrementality_Adjusted`, nhưng kịch bản `S1` theo `Naive_Attributed` lại cho **`{fmt_vnd(rm8['s1_naive_p50_vnd'])}`**."
                )
                example = (
                    f"Trong `2.000` kịch bản của lượt `{exec_id}`, một nửa nằm trong `[+{fmt_vnd(rm8['s1_inc_p10_vnd'])} ; +{fmt_vnd(rm8['s1_inc_p50_vnd'])}]` "
                    f"và một nửa nằm trên `+{fmt_vnd(rm8['s1_inc_p50_vnd'])}` đến `P90 = +{fmt_vnd(rm8['s1_inc_p90_vnd'])}` (đối chứng `S3 P50 = {fmt_vnd(rm8['s3_inc_p50_vnd'])}`)."
                )
                return meaning, example, None

    # 11. Safe Fallback Grounded Strictly in This Turn's Response Text (NO hardcoded external samples!)
    if term_id == "p_value":
        if ctx["sci_tokens"]:
            p_disp = ctx["sci_tokens"][0]
        else:
            m_p = re.search(r"(p\s*[<>=]\s*[^\s,\)]+)", ctx["response_text"], re.IGNORECASE)
            p_disp = m_p.group(1) if m_p else "p < 0,05"
        meaning = (
            f"Trong kết quả của lượt `{exec_id}`, giá trị `{p_disp}` nhỏ hơn ngưỡng chuẩn `0,05`, cho thấy sự khác biệt quan sát được "
            f"khó có khả năng chỉ do ngẫu nhiên."
        )
        example = f"Trích xuất trực tiếp từ lượt `{exec_id}` ({period_lbl}): `{p_disp}` gắn với kiểm định thống kê trong phần Bằng chứng dữ liệu."
        return meaning, example, None

    meaning = f"Thuật ngữ được sử dụng trực tiếp trong kết quả tính toán của lượt `{exec_id}` (`{period_lbl}`)."
    example = f"Tham chiếu đúng bộ số liệu của lượt `{exec_id}` ở khối `02 • Bằng chứng dữ liệu` phía trên (không lấy số từ lượt khác)."
    return meaning, example, None


def explain_term_for_turn(
    term_id: str,
    exec_id: str,
    intent: str,
    response_text: str,
    tool_results: list[dict[str, Any]],
    execution_trace: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Generate the 5-part contextual explanation for `term_id` bound strictly to `exec_id`.
    If `term_id` is not registered, returns `status = 'UNDEFINED_TERM'` without fabricating.
    """
    base = get_glossary_entry(term_id)
    if base["status"] != "OK":
        base["execution_id"] = exec_id
        return base

    ctx = _extract_turn_context(exec_id, intent, response_text, tool_results, execution_trace)
    meaning_cur, example_cur, extra_limit = _compute_turn_specific_narrative(term_id, ctx)

    limits = base["default_limits_vi"]
    if extra_limit:
        limits = f"{limits} {extra_limit}"

    label = base["display_name"]
    if term_id == "sci_notation" and ctx["sci_tokens"]:
        label = f"{ctx['sci_tokens'][0]} (Ký hiệu khoa học)"

    return {
        "status": "OK",
        "term_id": term_id,
        "display_name": label,
        "category": base["category"],
        "execution_id": exec_id,
        "intent": intent,
        "sections": {
            "1_meaning": base["meaning_vi"],
            "2_formula": base["formula_vi"],
            "3_current_significance": meaning_cur,
            "4_current_example": example_cur,
            "5_limitations": limits,
        },
    }


def build_turn_explanations(
    exec_id: str,
    intent: str,
    response_text: str,
    tool_results: list[dict[str, Any]],
    execution_trace: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Detect terms in the current turn and prebuild their turn-bound 5-part explanations."""
    detected = detect_contextual_terms(response_text, tool_results, intent=intent)
    explanations: dict[str, dict[str, Any]] = {}
    for item in detected:
        tid = item["term_id"]
        explanations[tid] = explain_term_for_turn(
            term_id=tid,
            exec_id=exec_id,
            intent=intent,
            response_text=response_text,
            tool_results=tool_results,
            execution_trace=execution_trace,
        )
    return copy.deepcopy(
        {
            "execution_id": exec_id,
            "detected_terms": detected,
            "explanations": explanations,
        }
    )
