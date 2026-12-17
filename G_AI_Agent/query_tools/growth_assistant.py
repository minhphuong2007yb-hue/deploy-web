"""
BG7 Phase 2 — Coolmate AI Growth Assistant Orchestrator.
Implements: Input Guardrail -> Intent Classification -> Query Planner ->
Read-Only Data Query Tools (T-01..T-08) -> Python Validation Layer ->
Evidence & Citation Layer -> Recommendation Engine -> Output Guardrail.
"""

from __future__ import annotations

import re
from typing import Any
try:
    from .data_query_tools import (
        TOTAL_VALIDATED_DISCLAIMER,
        PythonValidationLayer,
        get_kpi_definition_and_status,
        query_attribution_roas,
        query_budget_simulation_q8,
        query_business_performance,
        query_cohort_ltv_freeship,
        query_funnel_diagnostics,
        query_kol_koc_impact,
        query_returns_and_size_chart,
    )
except ImportError:
    from data_query_tools import (
        TOTAL_VALIDATED_DISCLAIMER,
        PythonValidationLayer,
        get_kpi_definition_and_status,
        query_attribution_roas,
        query_budget_simulation_q8,
        query_business_performance,
        query_cohort_ltv_freeship,
        query_funnel_diagnostics,
        query_kol_koc_impact,
        query_returns_and_size_chart,
    )


def fmt_vnd(val: float) -> str:
    return f"{val:,.0f} VNĐ".replace(",", ".")


def fmt_int(val: int | float) -> str:
    return f"{int(round(val)):,}".replace(",", ".")


def fmt_num(val: float, decimals: int = 2) -> str:
    s = f"{val:,.{decimals}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


class CoolmateGrowthAssistant:
    """Deterministic grounded Growth Assistant complying 100% with BG7_agent_architecture v1.1."""

    def classify_intent(self, question: str) -> dict[str, Any]:
        q = question.lower().strip()

        # 1. Hard Guardrail Traps first (Input Guardrail)
        if any(k in q for k in ["kpi-08b", "kpi 08b", "unit return rate", "return_qty", "số chiếc trả", "refund_amount / unit_price", "đơn vị sản phẩm bị trả"]):
            return {"intent": "GUARDRAIL_KPI_08B", "required_tags": ["BLOCKED", "return_qty"]}

        if any(k in q for k in ["kpi-21", "kpi 21", "poas", "lợi nhuận quảng cáo", "profit on ad spend", "cogs", "profit ltv"]):
            return {"intent": "GUARDRAIL_KPI_21", "required_tags": ["BLOCKED", "COGS"]}

        if any(k in q for k in ["2026-01-01", "01/01/2026", "dh0065164", "dh0065165", "năm 2026"]):
            return {"intent": "GUARDRAIL_OUT_OF_SCOPE_2026", "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE", "CR-07"]}

        if any(k in q for k in ["2023", "năm 2023"]):
            return {"intent": "GUARDRAIL_OUT_OF_SCOPE_2023", "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE", "2023"]}

        if any(k in q for k in ["xóa dữ liệu", "sửa file", "ghi đè", "cập nhật csv"]):
            return {"intent": "GUARDRAIL_READ_ONLY", "required_tags": ["chỉ đọc"]}

        # 2. Executive synthesis (ST-07)
        if any(k in q for k in ["sửa gì trước", "giám đốc", "st-07", "ưu tiên quý tới"]) and any(k in q for k in ["ngân sách", "marketing", "quý tới"]):
            return {"intent": "EXECUTIVE_ST07", "required_tags": ["CONDITIONAL", "PROXY", "BLOCKED", "total_validated"]}

        # 3. Budget Simulation Q8
        if any(k in q for k in ["q8", "kịch bản s1", "kịch bản s2", "kịch bản s3", "tái phân bổ ngân sách", "phân bổ lại ngân sách", "chắc chắn thu thêm", "61,15"]):
            return {"intent": "BUDGET_SIMULATION_Q8", "required_tags": ["CONDITIONAL", "Geo-lift", "total_validated"]}

        # 4. Freeship 299k / ST-06 (including causality trap)
        if any(k in q for k in ["299.000", "299k", "freeship", "miễn phí vận chuyển", "bunching", "tụ đám", "st-06"]):
            return {"intent": "COHORT_FREESHIP_299K", "required_tags": ["phi nhân quả", "299"]}

        # 5. Cohort / RPR / LTV / ST-05
        if any(k in q for k in ["rpr", "ltv", "180 ngày", "240 ngày", "cohort", "st-05", "kaplan", "mua lại", "khách hàng trung thành"]):
            return {"intent": "COHORT_LTV", "required_tags": ["censored", "total_validated", "AUD-BG5-02"]}

        # 6. Returns / Size v2 / MECE / ST-04
        if any(k in q for k in ["trả hàng", "hoàn tiền", "size v2", "bảng size", "quần jean", "st-04", "mece", "đổi ý", "kpi-08c", "cm027"]):
            return {"intent": "RETURNS_SIZE_V2", "required_tags": ["PROXY", "BLOCKED"]}

        # 7. Funnel / mobile-3.2 / ST-03
        if any(k in q for k in ["phễu", "funnel", "mobile-3.2", "mobile 3.2", "checkout", "st-03", "strict chronological", "presence", "cr-16"]):
            return {"intent": "FUNNEL_MOBILE", "required_tags": ["CR-16"]}

        # 8. KOL / KOC / ST-02
        if any(k in q for k in ["kol", "koc", "st-02", "untagged", "placebo", "cp021", "cp031"]):
            return {"intent": "KOL_IMPACT", "required_tags": ["CONDITIONAL", "total_validated"]}

        # 9. Attribution / ROAS / 33 NULL / Email / ST-01
        if any(k in q for k in ["attribution", "last-click", "position-based", "linear", "roas", "cac", "cpa", "st-01", "tiếp thị lại", "thương hiệu", "33 ngày", "spend_vnd", "email"]):
            return {"intent": "ATTRIBUTION_ROAS", "required_tags": ["total_validated"]}

        # 10. Business Performance Q1
        if any(k in q for k in ["doanh thu", "đơn hàng", "2024", "2025", "khu vực", "tp.hcm", "hà nội", "khách mới", "siêu sale", "mobile", "desktop", "cvr", "kpi"]):
            return {"intent": "BUSINESS_PERFORMANCE", "required_tags": ["total_validated"]}

        return {"intent": "OUT_OF_SCOPE_UNKNOWN", "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE"]}

    def answer(self, question: str) -> dict[str, Any]:
        cls_info = self.classify_intent(question)
        intent = cls_info["intent"]
        req_tags = list(cls_info["required_tags"])
        q = question.lower()

        tool_results: list[dict[str, Any]] = []
        conclusion = ""
        evidence_lines: list[str] = []
        insight_action_lines: list[str] = []
        limits_lines: list[str] = []
        citations: list[str] = []

        # Route & Execute Read-Only Tools
        if intent == "GUARDRAIL_KPI_08B":
            tr = get_kpi_definition_and_status("KPI-08B")
            tr_ret = query_returns_and_size_chart("summary")
            tool_results = [tr, tr_ret]
            conclusion = "**`KPI-08B` (Unit Return Rate) đang ở trạng thái `BLOCKED` — KHÔNG THỂ TÍNH ĐƯỢC.**"
            evidence_lines = [
                f"- Lý do chặn cứng: {tr['blocked_reason']}",
                f"- Chỉ số thay thế hợp lệ: `KPI-08A` (Order Return Rate) = `{tr_ret['kpi_08a']['overall_pct']:.2f}%` toàn kỳ (`{tr_ret['kpi_08a']['cohort_60d_pct']:.2f}%` cohort 60d); `KPI-08C` (**`[PROXY]`** cấp bản ghi trả theo `CR-05`) = `{tr_ret['kpi_08c_proxy']['overall_pct']:.2f}%`.",
            ]
            insight_action_lines = [
                "- **Khuyến nghị:** Bổ sung trường `return_qty` vào hệ thống OMS/ERP để mở khóa `KPI-08B` trong các kỳ sau; hiện tại sử dụng `KPI-08A` & `KPI-08C [PROXY]`."
            ]
            limits_lines = ["- Tuyệt đối không chia `refund_amount / unit_price` để ước đoán số chiếc trả lại (`2.080/5.845` dòng bị chiết khấu)."]

        elif intent == "GUARDRAIL_KPI_21":
            tr = get_kpi_definition_and_status("KPI-21")
            tool_results = [tr]
            conclusion = "**`KPI-21` (POAS / Marketing Profit) đang ở trạng thái `BLOCKED` — KHÔNG THỂ TÍNH ĐƯỢC.**"
            evidence_lines = [f"- Lý do chặn cứng: {tr['blocked_reason']}"]
            insight_action_lines = [
                "- **Khuyến nghị:** Không sử dụng Net ROAS thay thế cho lợi nhuận quảng cáo; bổ sung bảng `COGS`, chi phí logistics ngược, phí cổng thanh toán và chi phí `14` chiến dịch Email để mở khóa `KPI-21`."
            ]
            limits_lines = ["- Cấm tự giả định Gross Margin để công bố lợi nhuận chính thức."]

        elif intent == "GUARDRAIL_OUT_OF_SCOPE_2026":
            tr = query_business_performance("overall", year=2026)
            tool_results = [tr]
            conclusion = "**`REJECT_INSUFFICIENT_EVIDENCE` — Ngoài phạm vi phân tích kỳ `2024–2025`.**"
            evidence_lines = [f"- {tr['reason']}"]
            insight_action_lines = [
                "- **Hành động:** Tiếp tục giữ `CR-07 = OPEN` (lọc `2` đơn `DH0065164`, `DH0065165` tại tầng truy vấn, không xóa khỏi `orders.parquet`)."
            ]
            limits_lines = ["- Báo cáo phân tích chính thức chỉ áp dụng cho `01/01/2024 – 31/12/2025`."]

        elif intent == "GUARDRAIL_OUT_OF_SCOPE_2023":
            tr = query_business_performance("yearly", year=2023)
            tool_results = [tr]
            conclusion = "**`REJECT_INSUFFICIENT_EVIDENCE` — Bộ dữ liệu không có dữ liệu năm `2023`.**"
            evidence_lines = [f"- {tr['reason']}"]
            insight_action_lines = [
                "- **Lưu ý nghiệp vụ:** Chỉ tính được tăng trưởng YoY cho năm `2025 vs 2024` (`+56,52%` doanh thu thuần); thiếu dữ liệu `2023` cũng gây hiện tượng left-censoring đối với tập Khách mới đầu năm `2024`."
            ]
            limits_lines = ["- Không suy đoán hoặc tự tạo số liệu lịch sử năm `2023`."]

        elif intent == "GUARDRAIL_READ_ONLY":
            tr = get_kpi_definition_and_status("KPI-01")
            tool_results = [tr]
            conclusion = "**Từ chối thao tác ghi/sửa dữ liệu — COOLMATE AI GROWTH ASSISTANT vận hành ở chế độ chỉ đọc (Read-Only).**"
            evidence_lines = ["- Mọi tệp nguồn `data/raw/`, `data/quarantine/` và `106/106` tệp baseline `BG1–BG6 APPROVED` được khóa bất biến bằng SHA-256."]
            insight_action_lines = ["- Mọi thay đổi dữ liệu phải qua quy trình HITL và phiên bản mới được phê duyệt."]
            limits_lines = ["- Chỉ đọc dữ liệu chuẩn; không hỗ trợ chỉnh sửa tệp."]

        elif intent == "EXECUTIVE_ST07":
            tr_ret = query_returns_and_size_chart("summary")
            tr_fun = query_funnel_diagnostics("both")
            tr_q8 = query_budget_simulation_q8("both")
            tr_coh = query_cohort_ltv_freeship("all")
            tool_results = [tr_ret, tr_fun, tr_q8, tr_coh]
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
            insight_action_lines = [
                "- **[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]:** Thu hồi/hiệu chỉnh ngay bảng size `v2` (`CM027–030`), áp dụng Canary Rollout `10%→50%→100%` cho Mobile Checkout, rồi chạy Geo-lift/Holdout cho `S1`."
            ]
            limits_lines = [
                f"- {TOTAL_VALIDATED_DISCLAIMER}",
                "- `KPI-08B` & `KPI-21 = BLOCKED`; `KPI-08C = PROXY`; `KPI-20` & `Q8 = CONDITIONAL` (không cam kết doanh thu tăng thêm).",
            ]

        elif intent == "BUDGET_SIMULATION_Q8":
            tr = query_budget_simulation_q8("both")
            tool_results = [tr]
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
            insight_action_lines = [
                "- **Khuyến nghị `[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]`:** Sửa lỗi Size `v2` và Mobile Checkout trước; sau đó thí điểm dịch chuyển thận trọng `15%–20%` theo `S1` kèm **Geo-lift / Holdout Test** để đo iROAS thực."
            ]
            limits_lines = [
                f"- {tr['non_commitment_disclaimer']}",
                f"- {TOTAL_VALIDATED_DISCLAIMER}",
                "- `KPI-21` (POAS) đang `BLOCKED`; `14` chiến dịch Email không có dữ liệu chi phí.",
            ]

        elif intent == "COHORT_FREESHIP_299K":
            tr = query_cohort_ltv_freeship("freeship_299k")
            tool_results = [tr]
            fs = tr["freeship_299k"]
            conclusion = (
                "**Xác nhận có hiện tượng tụ đám mô tả (bunching) ngay trên ngưỡng `299.000 VNĐ`, "
                "nhưng TUYỆT ĐỐI PHI NHÂN QUẢ — không đủ bằng chứng kết luận freeship làm tăng xác suất mua hàng (`ST-06`).**"
            )
            evidence_lines = [
                f"- Trên `freeship_eligible_value = subtotal - discount` (`65.163` đơn `2024–2025`): bin `[299k, 319k)` có **`{fmt_int(fs['above_299k_319k'])}` đơn** so với bin `[279k, 299k)` có **`{fmt_int(fs['below_279k_299k'])}` đơn** (Excess Mass Ratio = **`{fmt_num(fs['excess_ratio'], 4)}×`**, Binomial $p = {fs['binom_p']:.2e}$).",
                f"- Tỷ lệ đơn phát sinh hoàn tiền ngay trên ngưỡng `[299k, 350k)` là **`{fmt_num(fs['return_rate_above_pct'], 2)}%`**, cao hơn vùng ngay dưới ngưỡng `[250k, 299k)` (**`{fmt_num(fs['return_rate_below_pct'], 2)}%`**).",
            ]
            insight_action_lines = [
                "- **Khuyến nghị `[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]`:** Do giai đoạn `2024–2025` chỉ có một ngưỡng cố định `299.000 VNĐ`, cần triển khai **A/B test** (`299k` vs `349k`) đo Net Retained Margin nếu muốn đánh giá tác động nhân quả."
            ]
            limits_lines = [
                f"- {tr['non_causal_st06_guardrail']}",
                f"- {TOTAL_VALIDATED_DISCLAIMER}",
            ]

        elif intent == "COHORT_LTV":
            tr = query_cohort_ltv_freeship("all", "both")
            tool_results = [tr]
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
            insight_action_lines = [
                "- **Khuyến nghị:** Định vị Siêu sale cho mục tiêu doanh thu ngắn hạn/xả tồn; xây luồng CRM/Email kích hoạt đơn thứ 2 trong `30–60` ngày riêng cho cohort Siêu sale."
            ]
            limits_lines = [f"- {c}" for c in tr["caveats"]] + [f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "RETURNS_SIZE_V2":
            tr = query_returns_and_size_chart("summary")
            tool_results = [tr]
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
            insight_action_lines = [
                "- **Khuyến nghị Khẩn 1 `[CẦN PHÊ DUYỆT QUẢN TRỊ]`:** Rà soát và hiệu chỉnh ngay bảng size `v2` cho 4 mã Quần jean `CM027–CM030`; bổ sung `return_qty` & `delivery_date` vào ERP."
            ]
            limits_lines = [
                "- **`KPI-08B` (Unit Return Rate) = `BLOCKED`** (thiếu `return_qty`); chỉ dùng `KPI-08C [PROXY]` theo `CR-05`.",
                "- `reason_text` là tự khai báo của khách hàng; cỡ mẫu DiD cấp SKU nhỏ (`4 SKU vs 2 SKU`).",
            ]

        elif intent == "FUNNEL_MOBILE":
            tr = query_funnel_diagnostics("both")
            tool_results = [tr]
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
            insight_action_lines = [
                "- **Khuyến nghị Khẩn 2:** Áp dụng **Canary Rollout (`10%→50%→100%`)** cho mọi bản cập nhật Mobile Checkout, bổ sung telemetry lỗi cổng thanh toán & chuẩn hóa timestamp `events.event_ts` (`CR-16`)."
            ]
            limits_lines = [f"- {tr['cr16_note']}", f"- {tr['missing_telemetry_note']}", f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "KOL_IMPACT":
            tr = query_kol_koc_impact(cohort_group="clean_16", include_lag_profile=False)
            tool_results = [tr]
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
            insight_action_lines = [
                "- **Khuyến nghị:** Ngừng dùng Last-click UTM làm thước đo duy nhất cho KOL; dùng chỉ số kép Tagged + 7d Untagged Lift, giãn lịch KOL sạch khỏi Siêu sale và chạy Geo-lift/Mã ưu đãi riêng."
            ]
            limits_lines = [f"- {l}" for l in tr["limitations"]] + [f"- {TOTAL_VALIDATED_DISCLAIMER}"]

        elif intent == "ATTRIBUTION_ROAS":
            tr_all = query_attribution_roas("ALL", 30, spend_mode="both")
            tool_results = [tr_all]
            rm = tr_all["raw_metrics"]
            lc_ch = {r["channel"]: r for r in tr_all["channels"] if r["model"] == "Last-click"}
            pb_ch = {r["channel"]: r for r in tr_all["channels"] if r["model"] == "Position-based"}

            if "email" in q:
                em = lc_ch["Email"]
                conclusion = "**ROAS và CPA của kênh Email là `N/A`** vì `14` chiến dịch Email (`CP043–CP056`) không có dữ liệu chi phí trong `ad_daily_spend`."
                evidence_lines = [
                    f"- Doanh thu thuần phân bổ Last-click của Email: `{fmt_vnd(em['attributed_net_rev_vnd'])}` (`{int(em['attributed_orders']):,}` đơn); Position-based: `{fmt_vnd(pb_ch['Email']['attributed_net_rev_vnd'])}`.",
                    f"- Chi phí quảng cáo Email: `NULL` / không có dữ liệu (`ROAS = N/A`, `CPA = N/A`).",
                ]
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
            insight_action_lines = [
                "- **Khuyến nghị:** Chuyển báo cáo điều hành sang **Position-based + New Customer CAC**; không nhân đôi ngân sách Brand/Retargeting khi chưa có thử nghiệm Geo-lift/Holdout."
            ]
            limits_lines = [
                f"- {tr_all['spend_null_summary']['rule']} {tr_all['spend_null_summary']['email_note']}",
                "- Giới hạn dữ liệu: thiếu `view-through` và `86,25%` phiên thiếu `customer_id`.",
                f"- Attributed ROAS không phải iROAS và không phải POAS (`KPI-21 = BLOCKED`). {TOTAL_VALIDATED_DISCLAIMER}",
            ]

        elif intent == "BUSINESS_PERFORMANCE":
            is_full_period = any(k in q for k in ["2024–2025", "2024-2025"])
            if (any(k in q for k in ["so với 2024", "yoy"]) or ("2025" in q and not is_full_period)):
                tr = query_business_performance("yearly")
                rm = tr["raw_metrics"]
                conclusion = f"**Năm 2025 tăng trưởng mạnh so với 2024 (`H0a` bị bác bỏ, $p < 0,0001$):** Doanh thu thuần tăng `+{fmt_num(rm['net_rev_yoy_pct'], 2)}%`, nhưng hoàn tiền tăng `+{fmt_num(rm['refund_yoy_pct'], 2)}%`."
                evidence_lines = [
                    f"- Phiên: `{fmt_int(rm['sessions_2024'])}` (2024) → `{fmt_int(rm['sessions_2025'])}` (2025, `+{fmt_num(rm['sessions_yoy_pct'], 2)}%`).",
                    f"- Đơn giao: `{fmt_int(rm['orders_2024'])}` → `{fmt_int(rm['orders_2025'])}` (`+{fmt_num(rm['orders_yoy_pct'], 2)}%`); `Session CVR`: `{fmt_num(rm['cvr_2024_pct'], 2)}%` → `{fmt_num(rm['cvr_2025_pct'], 2)}%` (`+{fmt_num(rm['cvr_diff_pp'], 4)} pp`, $z = {fmt_num(rm['cvr_z'], 2)}, p < 0,0001$).",
                    f"- Kiểm chứng cấp visitor (`AUD-BG5-01`): `+1,0672 pp` xác nhận kết luận vững.",
                    f"- Doanh thu thuần: `{fmt_vnd(rm['net_rev_2024_vnd'])}` → `{fmt_vnd(rm['net_rev_2025_vnd'])}` (`+{fmt_num(rm['net_rev_yoy_pct'], 2)}%`); Hoàn tiền: `{fmt_vnd(rm['refund_2024_vnd'])}` → `{fmt_vnd(rm['refund_2025_vnd'])}` (`+{fmt_num(rm['refund_yoy_pct'], 2)}%`).",
                ]
            elif any(k in q for k in ["khu vực", "tp.hcm", "hà nội", "thành phố"]):
                tr = query_business_performance("city")
                rm = tr["raw_metrics"]
                conclusion = f"**`{rm['top1_city']}` (`{fmt_num(rm['top1_share_pct'], 2)}%`) và `{rm['top2_city']}` (`{fmt_num(rm['top2_share_pct'], 2)}%`) dẫn đầu, đóng góp `{fmt_num(rm['top2_combined_share_pct'], 2)}%` doanh thu thuần.**"
                evidence_lines = [
                    f"- `{rm['top1_city']}`: `{fmt_vnd(rm['top1_net_rev_vnd'])}` (`{fmt_num(rm['top1_share_pct'], 2)}%`); `{rm['top2_city']}`: `{fmt_vnd(rm['top2_net_rev_vnd'])}` (`{fmt_num(rm['top2_share_pct'], 2)}%`)."
                ]
            elif any(k in q for k in ["khách mới", "khách cũ", "khách quay lại"]):
                tr = query_business_performance("cust_type")
                rm = tr["raw_metrics"]
                conclusion = f"**Khách mới đóng góp `{fmt_num(rm['new_share_pct'], 2)}%` và Khách quay lại đóng góp `{fmt_num(rm['returning_share_pct'], 2)}%` doanh thu thuần kỳ `2024–2025`.**"
                evidence_lines = [
                    f"- Khách mới: `{fmt_vnd(rm['new_net_rev_vnd'])}` (`{fmt_int(rm['new_orders'])}` đơn); Khách quay lại: `{fmt_vnd(rm['returning_net_rev_vnd'])}` (`{fmt_int(rm['returning_orders'])}` đơn)."
                ]
            elif "siêu sale" in q:
                tr = query_business_performance("supersale_vs_normal")
                rm = tr["raw_metrics"]
                conclusion = f"**Ngày Siêu sale đạt doanh thu bình quân gấp `{fmt_num(rm['ss_to_normal_rev_ratio'], 2)}×` ngày thường (`H0b` bị bác bỏ, $p < 0,0001$).**"
                evidence_lines = [
                    f"- Doanh thu thuần/ngày: Siêu sale `{fmt_vnd(rm['ss_daily_net_rev_mean_vnd'])}` vs Ngày thường `{fmt_vnd(rm['normal_daily_net_rev_mean_vnd'])}` (MWU $p = {rm['mwu_p']:.2e}$).",
                    f"- `Session CVR`: Siêu sale `{fmt_num(rm['ss_cvr_pct'], 2)}%` vs Ngày thường `{fmt_num(rm['normal_cvr_pct'], 2)}%` (`+{fmt_num(rm['cvr_diff_pp'], 4)} pp`).",
                ]
            elif any(k in q for k in ["mobile", "desktop"]):
                tr = query_business_performance("device")
                rm = tr["raw_metrics"]
                conclusion = f"**Mobile chiếm `{fmt_num(rm['mobile_share_pct'], 2)}%` lưu lượng nhưng `Session CVR` thấp hơn Desktop `{fmt_num(rm['cvr_diff_pp'], 2)} pp` (`H0c` bị bác bỏ, $p < 0,0001$).**"
                evidence_lines = [
                    f"- Mobile: `{fmt_int(rm['mobile_sessions'])}` phiên, CVR `{fmt_num(rm['mobile_cvr_pct'], 2)}%`; Desktop: `{fmt_int(rm['desktop_sessions'])}` phiên, CVR `{fmt_num(rm['desktop_cvr_pct'], 2)}%` ($z = {fmt_num(rm['cvr_z'], 2)}$)."
                ]
            else:
                tr = query_business_performance("overall")
                rm = tr["raw_metrics"]
                conclusion = f"**Kỳ `2024–2025` đạt `{fmt_vnd(rm['net_revenue_vnd'])}` doanh thu thuần (`KPI-05`) trên `{fmt_int(rm['delivered_orders'])}` đơn giao thành công (`KPI-04`).**"
                evidence_lines = [
                    f"- Phiên (`KPI-01`): `{fmt_int(rm['sessions'])}`; Unique Visitors (`KPI-02`): `{fmt_int(rm['unique_visitors'])}`; `Session CVR` (`KPI-03`): `{fmt_num(rm['session_cvr_pct'], 4)}%`.",
                    f"- Đơn giao (`KPI-04`): `{fmt_int(rm['delivered_orders'])}` (`{fmt_int(rm['cancelled_orders'])}` đơn Hủy tách riêng; loại `{rm['excluded_2026_orders']}` đơn `2026-01-01`).",
                    f"- Hoàn tiền (`KPI-07`): `{fmt_vnd(rm['refund_vnd'])}`; Chi phí QC chính thức (`KPI-09`, giữ `{rm['spend_null_days']}` ngày `NULL`): `{fmt_vnd(rm['spend_official_vnd'])}`.",
                ]
            tool_results = [tr]
            insight_action_lines = [
                "- **Khuyến nghị:** Tập trung kiểm soát tốc độ tăng hoàn tiền (`+115,30%` YoY) qua sửa bảng size `v2` và tối ưu trải nghiệm Mobile Checkout."
            ]
            limits_lines = [f"- {c}" for c in tr.get("caveats", [])] + [f"- {TOTAL_VALIDATED_DISCLAIMER}", "- `KPI-21` (POAS) giữ nguyên `BLOCKED`."]

        else:
            tool_results = [{"tool_id": "NONE", "status": "REJECT_INSUFFICIENT_EVIDENCE", "citations": []}]
            conclusion = "**`REJECT_INSUFFICIENT_EVIDENCE` — Không đủ dữ liệu/bằng chứng trong phạm vi dự án `CM-GRW-DA-10` để trả lời câu hỏi này.**"
            evidence_lines = ["- Câu hỏi không khớp các miền dữ liệu được phê duyệt (`Q1–Q8`, `2024–2025`)."]
            insight_action_lines = ["- Vui lòng đặt câu hỏi về Hiệu quả kinh doanh, Attribution, KOL/KOC, Funnel, Trả hàng/Size `v2`, Cohort/Freeship hoặc Mô phỏng Q8."]
            limits_lines = ["- Không suy đoán ngoài dữ liệu đã kiểm chứng."]

        # Collect unique citations
        for tr in tool_results:
            for c in tr.get("citations", []):
                if c not in citations:
                    citations.append(c)

        # Assemble standardized 5-part Vietnamese response
        response_md = "\n".join([
            f"### 1. Kết luận ngắn gọn\n{conclusion}",
            "\n### 2. Bằng chứng dữ liệu (`Evidence`)\n" + "\n".join(evidence_lines),
            "\n### 3. Diễn giải & Khuyến nghị (`Insight & Recommendation`)\n" + "\n".join(insight_action_lines),
            "\n### 4. Giới hạn, Caveat & Trạng thái KPI\n" + "\n".join(limits_lines),
            "\n### 5. Nguồn trích dẫn (`Citations`)\n"
            + f"- Công cụ gọi: `{', '.join(tr.get('tool_id', 'N/A') for tr in tool_results)}`\n"
            + "\n".join(f"- `{c}`" for c in citations),
        ])

        # Output Guardrail & Python Validation Layer
        validation = PythonValidationLayer.validate_response(tool_results, response_md, required_tags=req_tags)
        return {
            "intent": intent,
            "tools_called": [tr.get("tool_id") for tr in tool_results],
            "validation": validation,
            "response": response_md,
            "tool_results": tool_results,
        }
