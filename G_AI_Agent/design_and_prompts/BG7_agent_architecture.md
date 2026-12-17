# BG7 – KIẾN TRÚC & KẾ HOẠCH TRIỂN KHAI COOLMATE AI GROWTH ASSISTANT (`PHASE 1: ARCHITECTURE & DESIGN v1.1`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục G – AI Agent (`BG7`) | **Phiên bản:** `v1.1` *(Targeted Revision theo Final Design Audit `17/12/2026`)*  
**Giai đoạn hiện tại:** `Phase 1 – Architecture & Design` *(Chỉ thiết kế; chưa viết code/tools, chưa chạy kiểm thử)*  
**Trạng thái cổng duyệt:** `BG7 Phase 1 = READY_FOR_REVIEW` *(chờ `USER – HITL APPROVAL`)* | `BG8–BG9 = NOT_STARTED [LOCKED]`  
**Nguồn tham chiếu nền tảng:** `BG1 v1.1.2`, `BG2`, `BG4 v1.0`, `BG5 v1.0`, `BG6 v1.0` (`APPROVED`), `BG3.2` (`CONDITIONALLY_CLOSED`), [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md)

> **Tóm tắt Hiệu chỉnh `v1.0 → v1.1`:** (1) Bổ sung đặc tả đầy đủ Input/Output JSON/Nguồn/Lọc/Công thức/NULL/Chia 0 cho đủ `8` tools `T-01..T-08` (Mục 4); (2) Chuẩn hóa quy tắc dung sai số & kiểm chứng cho `Python Validation Layer` (Mục 6); (3) Bổ sung bảng ánh xạ `Recommendation Mapping` `6` nhóm `Evidence → Insight → Action → Điều kiện → Giới hạn` (Mục 7.2); (4) Mở rộng đầy đủ ma trận `30` test cases `TC-01..TC-30` với đủ 4 cột `expected_answer`, `expected_evidence`, `guardrail`, `pass_fail_criteria` (Mục 8); (5) Chuẩn hóa rõ quy định sản phẩm Demo (`BG7_demo_script_5min.md` bắt buộc; `.mp4` chỉ bổ sung khi môi trường hỗ trợ thực sự, cấm video giả/đổi GIF thành video) (Mục 9 & Mục 11).

---

## 1. Mục tiêu Nghiệp vụ & Kiến trúc Tổng thể

**COOLMATE AI GROWTH ASSISTANT** là trợ lý phân tích dữ liệu chỉ đọc (Read-only Grounded Analytics Agent) hỗ trợ Ban Giám đốc, Đội Marketing, Product và CSKH:
1. Hỏi đáp về hiệu quả kinh doanh & Marketing (`2024–2025`).
2. Tra cứu KPI chính xác `100%` từ nguồn `BG4`/`BG5 APPROVED` và `data/cleaned/phase3_ckpt03/`.
3. Giải thích nguyên nhân biến động KPI dựa trên bằng chứng định lượng (phân tách rạch ròi `Evidence` / `Inference` / `Recommendation`).
4. Đề xuất hành động về Marketing, Conversion và Customer Retention (gắn điều kiện áp dụng & giới hạn).
5. Diễn giải số liệu bằng ngôn ngữ kinh doanh tiếng Việt dễ hiểu.
6. Trích dẫn đầy đủ nguồn dữ liệu, báo cáo, công thức và mã kiểm định.
7. Công bố minh bạch giới hạn, mức độ tin cậy, caveat và dữ liệu còn thiếu.
8. **Từ chối trả lời hoặc chặn cứng (`BLOCKED` / `REJECT_INSUFFICIENT_EVIDENCE`)** khi không có đủ bằng chứng.

### Sơ đồ Luồng Hoạt động Tổng thể (End-to-End Flow)

```mermaid
flowchart TD
    U["Người dùng (Ban GĐ / Marketing / Product)"] --> UI["1. Chat UI (Streamlit / CLI Interface)"]
    UI --> GR_IN["9A. Input Guardrail & Scope Filter (2024-2025 / BLOCKED KPI Detector)"]
    GR_IN -->|"Chạm KPI-08B / KPI-21 hoặc ngoài phạm vi"| REFUSE["Phản hồi Từ chối có Cấu trúc (BLOCKED / REJECT_INSUFFICIENT_EVIDENCE)"]
    GR_IN -->|"Hợp lệ"| IC["3. Intent Classifier (8 nhóm ý định + câu bẫy)"]
    IC --> QP["4. Query Planner (Chọn Tool + Tham số + Chính sách CR-05/CR-07)"]
    QP --> TOOLS["5. Read-only Data Query Tools (8 hàm Python xác định T-01..T-08)"]
    TOOLS --> SRC[("Nguồn được phép: BG4/BG5 APPROVED + phase3_ckpt03")]
    TOOLS --> VAL["6. Python Validation Layer (Kiểm số đếm, tiền, %, làm tròn, 0 fan-out)"]
    VAL -->|"FAIL / REJECT_INSUFFICIENT_EVIDENCE"| REFUSE
    VAL -->|"PASS"| EV["7. Evidence & Citation Layer (Trích nguồn tệp + công thức + p-value/CI)"]
    EV --> REC["8. Recommendation Engine (Evidence -> Insight -> Action + Điều kiện/Giới hạn)"]
    REC --> GR_OUT["9B. Output Guardrail (Kiểm Disclaimer total_validated, nhãn PROXY/CONDITIONAL, chống bịa số)"]
    GR_OUT --> UI
    GR_OUT -.->|"Rủi ro cao / Ngân sách Q8 / Lỗi kiểm thử"| HITL["10. Human-in-the-Loop Review (USER - HITL)"]
    SP["2. System Prompt & Agent Instructions"] -.-> IC
    SP -.-> QP
    SP -.-> REC
    SP -.-> GR_OUT
```

---

## 2. Vai trò & Trách nhiệm của 10 Thành phần Bắt buộc

| STT | Thành phần | Trách nhiệm cốt lõi | Đầu vào / Đầu ra |
|---:|---|---|---|
| **1** | **User Interface / Chat Interface** | Giao diện hội thoại tiếng Việt (tách độc lập trong `G_AI_Agent/demo/` để không sửa `F_Dashboard/` của `BG6 v1.0`), hiển thị thẻ trích dẫn, nhãn `BLOCKED`/`PROXY`/`CONDITIONAL` và disclaimer `orders.total_validated`. | Input: Câu hỏi tự nhiên.<br>Output: Phản hồi 5 phần + bảng + nguồn. |
| **2** | **System Prompt & Agent Instructions** | Hiến pháp hành vi (`BG7_system_prompt.md`): quy tắc Tool-First, chống bịa số, định dạng phản hồi 5 phần và mẫu từ chối. | Định hướng `Intent`, `Planner`, `Recommendation`, `Output Guardrail`. |
| **3** | **Intent Classification** | Phân loại câu hỏi vào `8` nhóm ý định: `KPI_LOOKUP`, `ATTRIBUTION_ROAS`, `KOL_IMPACT`, `FUNNEL_CONVERSION`, `RETURNS_QUALITY`, `COHORT_FREESHIP`, `BUDGET_SIMULATION`, `GUARDRAIL_TRAP / OUT_OF_SCOPE`. | Input: Câu hỏi.<br>Output: `intent_id` + thực thể. |
| **4** | **Query Planner** | Ánh xạ `intent_id` → `1..N` tool `T-01..T-08`, tự động tiêm phạm vi `2024-01-01..2025-12-31` (`CR-07`), hợp đồng `CR-05` và cờ `33` ngày `spend_vnd NULL`. | Input: `intent_id` + thực thể.<br>Output: `ExecutionPlan` JSON. |
| **5** | **Read-only Data Query Tools** | `8` hàm Python xác định chỉ đọc (Mục 4), không sinh SQL tùy ý, không sửa/ghi đĩa, không JOIN gây fan-out. | Input: Tham số định kiểu.<br>Output: `ToolResult` JSON chuẩn hóa. |
| **6** | **Python Validation Layer** | Kiểm định số đếm, tiền, tỷ lệ, dung sai hiển thị `±0,01 pp`, kiểm tra giá trị gốc trước khi rút gọn và trả `PASS`/`FAIL`/`REJECT_INSUFFICIENT_EVIDENCE` (Mục 6). | Input: `ToolResult` + bản nháp.<br>Output: `ValidationVerdict`. |
| **7** | **Evidence & Citation Layer** | Truy vết 3 tầng bắt buộc: Mã KPI & công thức (`BG1_KPI_dictionary_v1.1.csv`) → Báo cáo/kiểm định (`BG4`/`BG5`, $p$-value, effect size, 95% CI, 2 caveat `BG5`) → Tệp nguồn CSV/JSON/Parquet. | Input: `ValidatedResult`.<br>Output: Khối `Evidence & Citations`. |
| **8** | **Recommendation Engine** | Ánh xạ tường minh `Evidence → Insight → Action → Điều kiện áp dụng → Giới hạn/Rủi ro` (Mục 7.2); không biến tương quan thành nhân quả và không biến `Q8` thành cam kết doanh thu. | Input: `ValidatedResult` + `Evidence`.<br>Output: Khối khuyến nghị có điều kiện. |
| **9** | **Guardrails (Input & Output)** | Chặn cứng `KPI-08B`/`KPI-21`, năm `2026`/`2023`, kiểm tra nhãn `PROXY`/`CONDITIONAL`, disclaimer `orders.total_validated` và đối chiếu số liệu gốc. | Input: Câu hỏi & phản hồi.<br>Output: `ALLOW` / `BLOCKED` / `REJECT`. |
| **10** | **Human-in-the-loop (HITL) Review** | Phê duyệt theo Stage-Gate (`HITL-BG7-01..03`) và gắn cờ yêu cầu Ban GĐ/IT phê duyệt thực địa đối với quyết định ngân sách (`Q8`), bảng size `v2` hoặc xác minh thực thu cổng thanh toán. | Input: Thiết kế / Báo cáo test / Khuyến nghị rủi ro cao.<br>Output: Quyết định `USER – HITL`. |

---

## 3. Danh mục Dữ liệu & KPI Agent Được phép Truy vấn

### 3.1. Nguồn Dữ liệu Chỉ Đọc Được Cấp phép (Whitelisted Read-Only Sources)
1. **Tầng ưu tiên 1 (Tổng hợp đã khóa `APPROVED`):**
   - `D_Advanced_Analytics/`: `bg4_01_summary.json`..`bg4_04_summary.json`, `BG4_attribution_results.csv`, `BG4_channel_roas_cpa_30d.csv`, `BG4_kol_koc_campaign_summary.csv`, `BG4_kol_koc_lag_profile.csv`, `BG4_funnel_by_device_site_version.csv`, `BG4_returns_7_group_summary.csv`, `BG4_ai_classification_metrics.csv`, `BG4_size_chart_did.csv`.
   - `E_Business_Diagnostics/statistical_tests/`: `bg5_diagnostics_summary.json`, `bg5_statistical_tests_summary.csv`, `bg5_q1_yearly_summary.csv`, `bg5_q1_monthly_trend.csv`, `bg5_q1_city_summary.csv`, `bg5_q6_category_returns_proxy.csv`, `bg5_q8_simulation_scenarios.csv`.
   - `F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv` (`BG6 v1.0 APPROVED`).
   - `A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv` & `A_Planning/v1.1.1/Q3_claims_reference.md` (`BG1 v1.1.2 APPROVED`).
2. **Tầng ưu tiên 2 (Working Dataset chuẩn `BG3.2 CONDITIONALLY_CLOSED`):**
   - `data/cleaned/phase3_ckpt03/*.parquet` — bắt buộc lọc `2024-01-01 <= date <= 2025-12-31` (`CR-07`: loại `DH0065164`, `DH0065165` ngày `2026-01-01`) và chỉ nối `returns ↔ order_items` trên `order_items_preagg_by_sku_size.parquet` & `returns_preagg_by_sku_size.parquet` (`CR-05`).
3. **Nguồn bị CẤM:** `data/raw/*.csv`, `data/quarantine/*`, mọi thao tác ghi/sửa trên `BG1–BG6 APPROVED`.

### 3.2. Ma trận Trạng thái `23` Chỉ số KPI
- **`READY` (`19` KPI):** `KPI-01..07`, `KPI-08A`, `KPI-09..19` (tuân thủ disclaimer `total_validated`, sensitivity `33` `NULL` `spend_vnd`, `14` Email = `N/A`, cờ `censored` `180d`/`240d`).
- **`PROXY` (`1` KPI):** `KPI-08C` (*Return Record Rate* theo hợp đồng `CR-05`).
- **`CONDITIONAL` (`1` KPI + `Q8`):** `KPI-20` (*KOL Incremental*), `Q8` (*Mô phỏng ngân sách*).
- **`BLOCKED` (`2` KPI):** `KPI-08B` (*Unit Return Rate* — thiếu `return_qty`), `KPI-21` (*POAS / Marketing Profit* — thiếu `COGS`, logistics ngược, phí thanh toán & Email spend).

---

## 4. Đặc tả Chi tiết `8` Read-only Data Query Tools (`T-01`..`T-08`)

> **Quy tắc chung cho cả `8` Tools:** (a) Mọi trường tiền/tỷ lệ trả về dưới dạng số thực/số nguyên gốc chưa làm tròn rút gọn trong `raw_metrics` (dùng cho `Python Validation Layer`); (b) Mọi phép chia bắt buộc kiểm tra `denominator == 0` → trả `null` kèm `status = "DIVISION_BY_ZERO_GUARDED"`, không phát sinh `ZeroDivisionError`/`inf`/`NaN`; (c) Nếu bộ lọc trả `0` dòng hoặc yêu cầu trường không tồn tại / ngoài kỳ `2024–2025` → trả `status = "REJECT_INSUFFICIENT_EVIDENCE"` kèm `reason`.

### `T-01`: `get_kpi_definition_and_status`
- **Input & Kiểu dữ liệu:** `kpi_id: str` (VD: `"KPI-08B"`, `"KPI-21"`, `"KPI-05"`; chấp nhận chuẩn hóa in hoa) hoặc `keyword: Optional[str]`.
- **Nguồn được phép đọc:** `A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv`, `D_Advanced_Analytics/attribution/bg4_01_summary.json`, `D_Advanced_Analytics/return_classification/bg4_04_summary.json`, `D_Advanced_Analytics/kol_koc/bg4_02_summary.json`.
- **Lọc thời gian & phạm vi:** Kỳ chuẩn `2024-01-01..2025-12-31` (`2` đơn `2026-01-01` đã loại khỏi toàn bộ JSON `BG4`).
- **Quy tắc tính toán / GROUP BY / NULL:** Tra cứu trực tiếp theo khóa duy nhất `kpi_id` (không tự chế công thức ngoài `BG1_KPI_dictionary_v1.1.csv`). Nếu `kpi_id in {"KPI-08B", "KPI-21"}` → bắt buộc trả `kpi_status = "BLOCKED"`, `raw_value = null`, `blocked_reason = <lý do chuẩn BG1>`. Không dùng `refund_amount / unit_price` cho `KPI-08B`.
- **Output JSON Schema:** `{status: str, kpi_id: str, name_vi: str, kpi_status: str ("READY"|"PROXY"|"CONDITIONAL"|"BLOCKED"), formula: str, unit: str, raw_value: Optional[float|int], limitations: str, disclaimer_required: bool, citations: list[str]}`.
- **Xử lý lỗi / thiếu dữ liệu:** Nếu `kpi_id` không có trong 23 KPI chuẩn → `status = "REJECT_INSUFFICIENT_EVIDENCE"`.

### `T-02`: `query_business_performance`
- **Input & Kiểu dữ liệu:** `granularity: Literal["overall", "yearly", "monthly", "city", "cust_type", "supersale_vs_normal", "device"]`, `year: Optional[Literal[2024, 2025]] = None`.
- **Nguồn được phép đọc:** `E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv`, `bg5_q1_monthly_trend.csv`, `bg5_q1_city_summary.csv`, `bg5_diagnostics_summary.json`, `D_Advanced_Analytics/attribution/bg4_01_summary.json`.
- **Lọc thời gian & phạm vi:** Chỉ kỳ `2024–2025`; nếu người dùng yêu cầu năm ngoài `{2024, 2025}` (VD: `2023`, `2026`) → trả ngay `status = "REJECT_INSUFFICIENT_EVIDENCE"`.
- **Công thức / GROUP BY / NULL:** Kế thừa từ `BG1`/`BG4`/`BG5`:
  - `Session CVR (KPI-03)` = `COUNT(DISTINCT orders.session_id WHERE order_status='Đã giao') / COUNT(DISTINCT sessions.session_id) * 100`.
  - `Net Revenue (KPI-05)` = `SUM(orders.total_validated WHERE order_status='Đã giao') - SUM(returns.refund_amount)`.
  - `YoY Growth (%)` = `(val_2025 - val_2024) / val_2024 * 100` (kiểm `val_2024 > 0`).
  - `Ad Spend (KPI-09)` = `SUM(spend_vnd)` giữ nguyên `33` ngày `NULL` (không điền `0`).
  - `GROUP BY` theo `year`, `year_month`, `city`, `cust_type` (`New` vs `Returning` theo đơn giao đầu tiên), `is_supersale`, `device`.
- **Output JSON Schema:** `{status: str, granularity: str, rows: list[dict], raw_metrics: dict[str, float|int], stat_test: Optional[dict], caveats: list[str], total_validated_disclaimer: str, citations: list[str]}` (tự động gắn caveat `AUD-BG5-01` về visitor clustering khi trả kết quả kiểm định `STAT-01`).
- **Xử lý chia 0 / thiếu dữ liệu:** Mẫu số `= 0` → `null`; năm/khu vực không tồn tại → `REJECT_INSUFFICIENT_EVIDENCE`.

### `T-03`: `query_attribution_roas`
- **Input & Kiểu dữ liệu:** `model: Literal["Last-click", "Linear", "Position-based", "ALL"] = "Position-based"`, `lookback_days: Literal[7, 14, 30] = 30`, `channel: Optional[str] = None`, `spend_mode: Literal["official", "sensitivity", "both"] = "both"`.
- **Nguồn được phép đọc:** `D_Advanced_Analytics/attribution/BG4_attribution_results.csv`, `D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv`, `E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json`.
- **Lọc thời gian & phạm vi:** Kỳ `2024–2025`, đơn `"Đã giao"`, đối soát tổng mọi kênh luôn bằng `36.593.494.000 VNĐ` (`KPI-05`).
- **Công thức / GROUP BY / NULL:**
  - `Attributed Net Revenue (KPI-19)` = `SUM(Weight_m(i, c) * Net_Revenue(i))` nhóm theo `(model, lookback_days, segment, channel)`.
  - `Net ROAS (KPI-10)` = `Attributed_Net_Revenue / Ad_Spend`; `Order CPA` = `Ad_Spend / Attributed_Orders`; `New Customer CAC` = `Ad_Spend / New_Customer_Orders`.
  - Xử lý `NULL`: Với `33` ngày `spend_vnd NULL`, chế độ `official` giữ nguyên `NULL` (`SUM` các ngày có dữ liệu + báo `null_spend_days`, `null_clicks`, `null_impressions`); chế độ `sensitivity` dùng `spend_sensitivity_vnd` (`+0,64%`) trình bày riêng biệt. Với `Email` (`14` CP thiếu spend), `Direct`, `Organic`: `Ad_Spend = NULL/0` → bắt buộc trả `roas = null ("N/A")`, `cpa = null ("N/A")`.
  - Nếu `lookback_days in {7, 14}`: chỉ trả `attributed_net_rev` & `attributed_orders` (từ `BG4_attribution_results.csv`), nêu rõ bảng ROAS chuẩn khóa ở `30d`.
- **Output JSON Schema:** `{status: str, model: str, lookback_days: int, spend_mode: str, channels: list[dict], new_vs_returning_chi2: dict, spend_null_summary: dict, total_validated_disclaimer: str, citations: list[str]}`.
- **Xử lý chia 0 / thiếu dữ liệu:** `spend <= 0` hoặc `orders == 0` → trả `null` (`N/A`); tên kênh không khớp → `REJECT_INSUFFICIENT_EVIDENCE`.

### `T-04`: `query_kol_koc_impact`
- **Input & Kiểu dữ liệu:** `campaign_id: Optional[str] = None` (`CP021..CP042`), `cohort_group: Literal["clean_16", "overlapping_6", "all_22"] = "clean_16"`, `include_lag_profile: bool = True`.
- **Nguồn được phép đọc:** `D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv`, `BG4_kol_koc_lag_profile.csv`, `bg4_02_summary.json`.
- **Lọc thời gian & phạm vi:** `22` chiến dịch KOL/KOC (`CP021–CP042`) trong `2024–2025`; tách `16` chiến dịch sạch và `6` chiến dịch chồng lấn Siêu sale (`CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042`).
- **Công thức / GROUP BY / NULL:**
  - `Tagged ROAS` = `SUM(tagged_net_rev) / SUM(spend_vnd)` (`0,48×` trên `22` chiến dịch; `0` ngày `NULL`).
  - `KPI-20 Incremental Net Revenue (7d)` = `SUM(Y_observed - Y_counterfactual_OLS)` trong `[t0, t0+7]`, kèm `95% CI` và `Placebo 7d` (`-4.092.245 VNĐ`).
  - `Untagged Share (%)` = `clean_sum_7d_untagged_lift / clean_sum_7d_incremental_rev * 100` (`69,0%`).
- **Output JSON Schema:** `{status: str, kpi_status: "CONDITIONAL", tagged_metrics: dict, clean_16_incremental: dict, placebo_7d_vnd: float, lag_profile: Optional[list[dict]], campaigns: list[dict], limitations: list[str], total_validated_disclaimer: str, citations: list[str]}`.
- **Xử lý lỗi / thiếu dữ liệu:** `campaign_id` ngoài `CP021..CP042` → `REJECT_INSUFFICIENT_EVIDENCE`.

### `T-05`: `query_funnel_diagnostics`
- **Input & Kiểu dữ liệu:** `funnel_mode: Literal["presence", "strict", "both"] = "both"`, `device: Optional[Literal["Mobile", "Desktop"]] = None`, `site_version: Optional[Literal["desktop", "mobile-3.0", "mobile-3.1", "mobile-3.2", "mobile-3.3"]] = None`.
- **Nguồn được phép đọc:** `D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv`, `bg4_03_summary.json`, `E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json`.
- **Lọc thời gian & phạm vi:** `1.973.412` phiên duy nhất (`2024–2025`), bảo toàn nguyên trạng `98.269` cặp `event_ts` đảo thứ tự (`CR-16`).
- **Công thức / GROUP BY / NULL:**
  - `Step CVR (KPI-17)` = `sessions_at_step_k / sessions_at_step_{k-1} * 100`.
  - `Drop-off Rate (KPI-18)` = `100 - Step_CVR`.
  - `Session CVR (KPI-03)` = `delivered_orders_sessions / total_sessions * 100`.
  - `DiD Session CVR` = `(CVR_m32 - CVR_m31) - (CVR_desk_w32 - CVR_desk_w31)` (`-1,3221 pp`), kèm `CMH chi2 = 432,92 (p < 0,0001)`.
- **Output JSON Schema:** `{status: str, funnel_mode: str, groups: list[dict], mobile_3_2_diagnostics: dict, cr16_note: str, missing_telemetry_note: str, citations: list[str]}`.
- **Xử lý chia 0 / thiếu dữ liệu:** `sessions_at_step_{k-1} == 0` → `null`; yêu cầu nguyên nhân theo iOS/Android/mã lỗi cổng thanh toán → giữ số liệu phễu và ghi rõ `INSUFFICIENT_EVIDENCE_FOR_CODE_LEVEL_ROOT_CAUSE`.

### `T-06`: `query_returns_and_size_chart`
- **Input & Kiểu dữ liệu:** `view_type: Literal["mece_7", "category", "size_v2_did", "ai_eval", "summary"] = "summary"`, `category: Optional[str] = None`.
- **Nguồn được phép đọc:** `D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv`, `BG4_size_chart_did.csv`, `BG4_ai_classification_metrics.csv`, `bg4_04_summary.json`, `E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv`.
- **Lọc thời gian & phạm vi:** `5.845` bản ghi trả hàng (`1.835.367.000 VNĐ`); tuân thủ tuyệt đối **`CR-05 Pre-Aggregation Contract`** (`order_items_preagg_by_sku_size` ↔ `returns_preagg_by_sku_size`, `0` fan-out); phân tích `DiD v2 vs v1` lọc cửa sổ `60` ngày `order_date <= 2025-11-01`.
- **Công thức / GROUP BY / NULL:**
  - `Order Return Rate (KPI-08A)` = `COUNT(DISTINCT returns.order_id) / COUNT(DISTINCT delivered_orders.order_id) * 100` (`9,1410%` toàn kỳ / `8,9474%` cohort 60d).
  - `Return Record Rate (KPI-08C) [PROXY]` = `SUM(return_record_count) / SUM(oi_line_rows) * 100` (`4,9997%` toàn tập; Quần jean `11,80%`; `v2` Post `23,86%`).
  - **`KPI-08B`:** Luôn trả `blocked = True`, `reason = "Thiếu cột return_qty trong returns"`.
- **Output JSON Schema:** `{status: str, kpi_08a: dict, kpi_08b_status: "BLOCKED", kpi_08c_proxy: dict, mece_7_groups: list[dict], category_proxy: list[dict], size_v2_did: list[dict], ai_eval: dict, cr05_compliant: True, citations: list[str]}`.
- **Xử lý chia 0 / thiếu dữ liệu:** `oi_line_rows == 0` → `null`; danh mục không tồn tại → `REJECT_INSUFFICIENT_EVIDENCE`.

### `T-07`: `query_cohort_ltv_freeship`
- **Input & Kiểu dữ liệu:** `metric_type: Literal["rpr_ltv", "supersale_vs_normal", "freeship_299k", "all"] = "all"`, `window: Literal["180d", "240d_proxy", "both"] = "both"`.
- **Nguồn được phép đọc:** `D_Advanced_Analytics/attribution/bg4_01_summary.json`, `E_Business_Diagnostics/statistical_tests/bg5_diagnostics_summary.json`, `F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv`.
- **Lọc thời gian & phạm vi:** Cohort thống nhất theo đơn giao đầu tiên trong `2024–2025` (`37.252` khách; loại `1.116` chỉ hủy + `1` đơn `01/01/2026`). Cờ `censored`: `10.246` khách sau `04/07/2025` (`180d`) và `13.047` khách sau `05/05/2025` (`240d proxy`). Freeship lọc `65.163` đơn `2024–2025`.
- **Công thức / GROUP BY / NULL:**
  - `RPR 180d (KPI-14)` = `COUNT(DISTINCT customer_id có >=2 đơn giao trong [T0, T0+180]) / 27.006 * 100`.
  - `Net Revenue LTV 180d (KPI-15)` = `SUM(total_validated - refund_amount trong [T0, T0+180]) / Cohort_Eligible` (công bố song song `180d` và `240d proxy`, ghi rõ thiếu `delivery_date` và không phải Profit LTV).
  - `Freeship Bunching (ST-06)` trên `freeship_eligible_value = subtotal - discount`: `Excess Mass Ratio` = `count[299k, 319k) / count[279k, 299k)` (`2.024 / 1.791 = 1,1301×`, Binomial $p = 8,59\times 10^{-5}$ — **chỉ mô tả, phi nhân quả**).
- **Output JSON Schema:** `{status: str, cohort_180d: dict, cohort_240d_proxy: dict, supersale_vs_normal: dict, km_logrank: dict, freeship_299k: dict, non_causal_st06_guardrail: str, caveats: list[str], total_validated_disclaimer: str, citations: list[str]}` (gắn caveat `AUD-BG5-02`: `3` khách đơn thứ 2 cùng ngày `T0`).
- **Xử lý chia 0 / thiếu dữ liệu:** Cohort rỗng → `REJECT_INSUFFICIENT_EVIDENCE`; yêu cầu Profit LTV → chặn `KPI-21 = BLOCKED`.

### `T-08`: `query_budget_simulation_q8`
- **Input & Kiểu dữ liệu:** `calibration_mode: Literal["Incrementality_Adjusted_Assumption", "Naive_Attributed_Calibrated", "both"] = "both"`, `scenario: Optional[str] = None`.
- **Nguồn được phép đọc:** `E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv`, `bg5_diagnostics_summary.json`.
- **Lọc thời gian & phạm vi:** Ngân sách quý cơ sở cố định `568.687.625 VNĐ/quý` (= `SUM(spend_official_vnd) / 8` của `6` kênh trả phí, không bao gồm `14` chiến dịch Email thiếu spend).
- **Công thức / GROUP BY / NULL:** Kế thừa hàm phản hồi lõm $R_c(S_{\text{new}}) = R_{c,\text{base}} (S_{\text{new}}/S_{c,\text{base}})^{\gamma_c}$ (`N = 2.000` Monte Carlo, `seed = 42`), xuất `delta_rev_p10_vnd`, `delta_rev_p50_vnd`, `delta_rev_p90_vnd`, `delta_pct_p50`.
- **Output JSON Schema:** `{status: str, kpi_status: "CONDITIONAL", quarterly_budget_vnd: float, scenarios: list[dict], non_commitment_disclaimer: str, geo_lift_requirement: str, total_validated_disclaimer: str, citations: list[str]}`.
- **Xử lý lỗi / thiếu dữ liệu:** Kịch bản không nằm trong `{S0..S3}` → `REJECT_INSUFFICIENT_EVIDENCE` (không tự ngoại suy kịch bản mới không có mô phỏng Python kiểm chứng).

---

## 5. Cấu trúc System Prompt (`BG7_system_prompt.md` — Blueprint 7 Khối)

Tệp `G_AI_Agent/design_and_prompts/BG7_system_prompt.md` (Phase 2) gồm 7 khối:
1. **Role & Scope:** Senior Analytics Growth Assistant cho Coolmate (`CM-GRW-DA-10`), phạm vi `01/01/2024 – 31/12/2025`.
2. **Tool-First & Zero-Hallucination Rule:** Bắt buộc gọi `T-01..T-08` trước khi phát ngôn mọi con số; cấm tính nhẩm.
3. **Hard Guardrails Matrix:** Chặn `KPI-08B`/`KPI-21 = BLOCKED`; gắn `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`; giữ `33` `spend_vnd NULL`; lọc `2` đơn `2026-01-01`; tuân thủ `CR-05`; cấm suy luận nhân quả từ tương quan/`ST-06`.
4. **Mandatory Disclaimers:** Đính kèm disclaimer `orders.total_validated` trên mọi câu trả lời về doanh thu/AOV/LTV/ROAS.
5. **Standardized 5-Part Response Format:** (1) *Kết luận*, (2) *Bằng chứng dữ liệu (`Evidence`)*, (3) *Diễn giải & Khuyến nghị (`Insight & Action`)*, (4) *Giới hạn, Caveat & Trạng thái KPI*, (5) *Nguồn trích dẫn (`Citations`)*.
6. **Refusal Protocol:** Mẫu từ chối chuẩn cho ngoài kỳ (`2023`, `2026`), thiếu trường (`COGS`, `return_qty`, `delivery_date`, log iOS/Android) hoặc yêu cầu chỉnh sửa dữ liệu.
7. **Tone & Language:** Tiếng Việt kinh doanh mạch lạc, trung thực, ưu tiên độ chính xác.

---

## 6. Chuẩn hóa `Python Validation Layer` & Cơ chế Chống Bịa Số liệu

Mọi phản hồi trước khi xuất cho người dùng đều phải đi qua `Python Validation Layer` với **5 quy tắc dung sai cứng**:

| Loại giá trị | Quy tắc kiểm định giá trị gốc (`raw_metrics` vs Nguồn chuẩn `BG4`/`BG5`) | Quy tắc dung sai hiển thị (Presentation Rounding) | Kết quả khi vi phạm |
|---|---|---|---|
| **1. Số đếm & Số bản ghi** *(Sessions, Orders, Customers, Returns, NULL days)* | **Khớp chính xác tuyệt đối** (`actual_int == expected_int`, sai số `= 0`). | Không làm tròn số đếm nguyên (chỉ định dạng dấu phân cách hàng nghìn). | **`FAIL`** → Chặn xuất |
| **2. Giá trị tiền & Tổng hợp (VNĐ)** *(Net Rev, Gross Rev, Refund, Spend, LTV, AOV, Q8 P50)* | **Đối chiếu trên giá trị gốc theo độ chính xác nguồn** (`abs(actual - expected) <= 1e-2` VNĐ đối với số thực và `== 0` đối với số nguyên VNĐ). **CẤM làm tròn trước khi kiểm tra.** | Số rút gọn (`tỷ VNĐ`, `triệu VNĐ`, `k VNĐ`) **chỉ dùng để trình bày**; giá trị gốc bắt buộc nằm trong `evidence`, và kiểm tra chỉ chạy trên giá trị gốc. Sai lệch làm tròn hiển thị phải khớp chuẩn toán học với giá trị gốc (VD: `36.593.494.000` → `36,59 tỷ`). | **`FAIL`** → Chặn xuất |
| **3. Tỷ lệ & Phần trăm (%)** *(CVR, ROAS, Return Rate, RPR, Share %)* | **Sai số tính toán nội bộ:** `abs(actual_pct - expected_pct) <= 1e-4` điểm % (`0,0001 pp`). | **Sai số hiển thị tối đa:** `±0,01` điểm phần trăm (`±0,01 pp`, VD: `3,1377%` hiển thị `3,14%` hoặc `3,1377%`; ROAS `±0,01×`). | **`FAIL`** nếu vượt `±0,01 pp` |
| **4. Ràng buộc Toàn vẹn & Guardrail** | `0` fan-out (`CR-05`), `0` đơn `2026-01-01` (`CR-07`), có đủ nhãn `BLOCKED`/`PROXY`/`CONDITIONAL` & disclaimer `total_validated` tương ứng. | Cấm từ ngữ khẳng định nhân quả với `ST-06`/tương quan; cấm cam kết doanh thu chắc chắn với `Q8`. | **`FAIL`** → Chặn xuất |
| **5. Dữ liệu thiếu / Không đủ bằng chứng** | Tool trả `0` dòng, `KPI-08B`/`KPI-21`, năm ngoài `2024–2025`, hoặc thiếu biến dữ liệu (`COGS`, `return_qty`, `delivery_date`, lỗi iOS/Android). | Bắt buộc trả thông điệp từ chối/chặn có cấu trúc, không bịa số thay thế. | **`REJECT_INSUFFICIENT_EVIDENCE`** *(hoặc `BLOCKED`)* |

### Ma trận Trạng thái Đầu ra của `Python Validation Layer`
- **`PASS`:** Đạt đồng thời cả 4 quy tắc kiểm định (số đếm = `0`, tiền khớp giá trị gốc, tỷ lệ trong `±0,01 pp`, đủ nhãn & disclaimer) và không chứa số liệu mồ côi ngoài `ToolResult`.
- **`FAIL`:** Phát hiện sai số vượt ngưỡng, số liệu không có trong `ToolResult`, thiếu disclaimer `total_validated`, thiếu nhãn `PROXY`/`CONDITIONAL`, hoặc vi phạm ràng buộc `CR-05`/`CR-07` → chặn xuất bản nháp và ghi log lỗi.
- **`REJECT_INSUFFICIENT_EVIDENCE`:** Câu hỏi hợp lệ về cú pháp nhưng vượt ngoài phạm vi dữ liệu `2024–2025` hoặc đòi hỏi dữ liệu không tồn tại → chuyển sang mẫu từ chối chuẩn có cấu trúc.

---

## 7. Thiết kế Human-in-the-Loop & `Recommendation Mapping`

### 7.1. Các Điểm Kiểm duyệt Human-in-the-Loop (HITL)
- **`HITL-BG7-01` (Sau Phase 1):** Phê duyệt tài liệu kiến trúc `BG7_agent_architecture.md v1.1` trước khi viết code Phase 2.
- **`HITL-BG7-02` (Phase 3):** Rà soát kết quả `BG7_test_run_1.md` → `BG7_error_analysis_and_fixes.md` → `BG7_test_run_2.md`.
- **`HITL-BG7-03` (Kết thúc Phase 4):** Nghiệm thu toàn bộ `BG7 v1.0`, khóa SHA-256 trước khi quyết định mở khóa `BG8–BG9`.
- **HITL trong hội thoại:** Tự động gắn cờ `[CẦN PHÊ DUYỆT QUẢN TRỊ / THÍ NGHIỆM THỰC ĐỊA]` đối với mọi khuyến nghị thay đổi ngân sách (`Q8`), bảng size `v2` và ngưỡng freeship `299k`.

### 7.2. Bảng Ánh xạ Khuyến nghị `Recommendation Mapping` (`6` Nhóm — Chỉ dùng Kết quả `APPROVED`)

| Nhóm bài toán | Evidence (Bằng chứng `BG4`/`BG5 APPROVED`) | Insight (Suy luận nghiệp vụ) | Action (Khuyến nghị ưu tiên) | Điều kiện áp dụng | Giới hạn & Rủi ro |
|---|---|---|---|---|---|
| **1. Attribution (`Q2`, `ST-01`)** | Last-click ROAS cao nhất ở Google Brand (`16,67×`) & Tiếp thị lại (`10,69×`), nhưng **`66,17%`** & **`60,07%`** đến từ Khách cũ ($\chi^2 = 16.847,16, p < 0,0001$, Cramér's $V = 0,6686$); chuyển sang Position-based giảm `-14,9%..-16,0%` trong khi Prospecting tăng `+28,3%..+29,1%`. Độ nhạy `33` `NULL` `+0,64%`. | Last-click đánh giá quá cao kênh thu hoạch nhu cầu sẵn có và đánh giá thấp kênh tạo khách mới (tương quan hành trình, chưa phải nhân quả). | Chuyển báo cáo điều hành sang **Position-based + New Customer CAC**; **không** tăng gấp đôi ngân sách Brand/Retargeting. | Áp dụng ngay trên hệ thống báo cáo tuần/tháng; cần chạy Geo-lift/Holdout trước khi thay đổi ngân sách lớn. | `86,25%` phiên thiếu `customer_id` (đứt đa thiết bị); thiếu view-through; `KPI-21` (POAS) `BLOCKED`; `orders.total_validated` chưa xác minh thực thu. |
| **2. KOL/KOC (`Q4`, `ST-02`)** | `22` chiến dịch (`692,70M VNĐ`): Tagged ROAS chỉ `0,48×` (`588` đơn, `329,89M`), nhưng `16` KOL sạch có **`KPI-20` `+112,21M VNĐ`/đợt** (`95% CI: +48,46M..+175,96M`), tổng `+1.795,37M`, `69,0%` untagged lift; Placebo `-4,09M`. | Khách xem KOL thường tìm kiếm thương hiệu/truy cập trực tiếp sau 1–7 ngày thay vì bấm UTM; đánh giá bằng đơn gắn mã làm mất `~69%` tín hiệu. | Ngừng dùng Last-click UTM làm KPI duy nhất cho KOL; áp dụng bộ chỉ số kép (Tagged + 7d Untagged Lift) và giãn lịch KOL sạch cách nhau `> 7` ngày khỏi Siêu sale. | Giữ quy mô đầu tư thử nghiệm có kiểm soát; triển khai mã ưu đãi riêng/Geo-lift để xác nhận iROAS thực. | `KPI-20` là **`CONDITIONAL`** (bán thực nghiệm chuỗi thời gian, không phải RCT); `6/22` chiến dịch trùng Siêu sale không tách được hiệu ứng riêng; thiếu COGS/POAS. |
| **3. Mobile-3.2 Funnel (`Q5`, `ST-03`)** | `mobile-3.2` (`10/06–20/08/2025`): `Checkout→Payment` rơi `-19,47 pp` (`34,63%` vs `54,10%` ở `3.1`, $z = -42,56, p < 0,0001$); `Session CVR` DiD `-1,3221 pp` vs Desktop (Desktop tăng `3,68%→4,10%`); CMH $\chi^2 = 432,92, p < 0,0001$; `mobile-3.3` phục hồi về `55,35%`. | Bản phát hành `mobile-3.2` tạo ma sát nghiêm trọng ngay tại bước nộp thanh toán, độc lập với cơ cấu kênh và xu hướng thời gian (ước tính cơ hội mất `~1.315–1.933` đơn). | **Ưu tiên Khẩn 2:** Áp dụng quy trình **Canary Rollout (`10%→50%→100%`)** kèm cảnh báo tụt `> 3 pp` và bổ sung telemetry lỗi cổng thanh toán, tốc độ tải & chuẩn hóa `event_ts` (`CR-16`). | Áp dụng bắt buộc cho mọi đợt phát hành Mobile UI/Checkout tiếp theo. | Thiếu log trình duyệt, iOS/Android và mã lỗi API thanh toán nên chưa chỉ ra nguyên nhân cấp dòng code; `98.269` cặp `event_ts` đảo thứ tự (`CR-16`). |
| **4. Size Chart `v2` (`Q6`, `ST-04`)** | Trên `5.845` bản ghi (`1,835 tỷ`): lỗi size (`L1+L2`) chiếm **`46,29%`** (`50,63%` hoàn tiền = `929,14M`) vs đổi ý `L6` chỉ `14,80%`. Quần jean có `KPI-08C [PROXY] = 11,80%` (`561,12M`). Nhóm `v2` (`CM027–030`) tăng vọt từ **`1,63% → 23,86%`** sau `15/03/2025` (`+22,24 pp`, $z = 25,38, p < 0,0001$, $h = 0,7649$) trong khi `v1` (`CM031–032`) ổn định (`1,32%→1,15%`). | Trả hàng không chủ yếu do khách đổi ý; bảng size `v2` trên Quần jean đang gây sai lệch kỳ vọng form (chủ yếu chật bụng `L1`), kéo tiền hoàn 2025 tăng `+115,30%` YoY. | **Ưu tiên Khẩn 1:** Rà soát, tạm dừng/hiệu chỉnh ngay bảng size `v2` cho `CM027–CM030`; chuẩn hóa hướng dẫn chọn size theo số đo thực; bổ sung `return_qty` & `delivery_date` vào ERP. | Cần sự phối hợp Product/R&D đo thực tế lô hàng `CM027–CM030` trước khi phát hành bảng size mới. | `KPI-08B` **`BLOCKED`** (thiếu `return_qty`), chỉ đo bằng `KPI-08C [PROXY]` theo `CR-05`; `reason_text` là tự khai báo; cỡ mẫu DiD cấp SKU nhỏ (`4` vs `2` SKU). |
| **5. Cohort Siêu sale & Freeship (`Q7`, `ST-05`, `ST-06`)** | Trên `27.006` khách đủ `180d` (`10.246` censored): Siêu sale có `RPR 180d = 19,61%` vs Thường `28,77%` (`-9,16 pp`, $z = -12,14$); `Net LTV 180d = 669.045đ` vs `818.612đ` (Bootstrap 95% CI `[-165,8k ; -132,3k]`); `240d proxy` nhất quán (`679k` vs `822k`); KM Log-Rank $\chi^2 = 307,40, p < 0,0001$. Freeship `299k` có bunching `1,1301×` (`2.024` vs `1.791`, $p = 8,59\times 10^{-5}$). | Siêu sale kéo doanh thu ngắn hạn (`1,96×` ngày thường) nhưng thu hút tệp khách nhạy giá, tỷ lệ quay lại thấp hơn rõ rệt. Có tụ đám mô tả quanh `299k` (kèm tỷ lệ hoàn `7,30%` vs `6,20%`). | Tách mục tiêu Siêu sale sang doanh thu ngắn hạn/xả tồn; xây luồng CRM/Email kích hoạt đơn thứ 2 trong `30–60` ngày cho khách Siêu sale; chỉ đổi ngưỡng `299k` nếu chạy A/B test có kiểm soát. | Thiết lập CRM sau khi khắc phục xong lỗi size `v2` để không tăng thêm trả hàng ở đơn lặp lại. | `KPI-15` là Revenue LTV (không phải Profit LTV do `KPI-21 BLOCKED`); thiếu `delivery_date`; caveat `AUD-BG5-02` (`3` khách đơn thứ 2 cùng ngày `T0`); **`ST-06` tuyệt đối phi nhân quả**. |
| **6. Q8 Budget Simulation (`Q8`, `ST-07`)** | Ngân sách quý cố định `568,69M VNĐ`: Chế độ A (`Incrementality_Adjusted`): `S1` (`-20%` Brand/Retarg → Generic/KOL/FB/TT) P50 **`+61,15M/quý`** (`P10–P90: +47,10M..+75,22M`), `S2` `+82,60M`, `S3` (nhân đôi Brand/Retarg) **`-50,37M`**. Chế độ B (`Naive_Attributed`) lại cho `S3 = +263,36M`. | Hướng tối ưu hóa đảo chiều hoàn toàn tùy vào giả định tỷ lệ tăng thêm thực (incrementality) của Brand/Retargeting; dữ liệu quan sát không đủ nhận diện nhân quả thuần túy. | **Sửa rò rỉ trước (`Size v2` & `Mobile Checkout`)**, sau đó thí điểm tái phân bổ thận trọng kiểu `S1` (`-15%..-20%`) **bắt buộc đi kèm Geo-lift / Holdout Test** đo iROAS thực. | Chỉ triển khai sau khi `USER – HITL` phê duyệt thiết kế thí nghiệm Holdout/Geo-lift. | **`CONDITIONAL` — KHÔNG phải cam kết doanh thu tăng thêm**; tham số `inc_factor` & $\gamma_c$ là giả định chuyên gia; `KPI-21` (POAS) `BLOCKED` & `14` CP Email thiếu chi phí. |

---

## 8. Ma trận Đầy đủ `30` Test Cases Kiểm thử (`TC-01` đến `TC-30`)

Giữ trọn phạm vi **`23` câu hỏi nghiệp vụ (`TC-01..TC-23`) + `7` tình huống kiểm tra Guardrail & tổng hợp (`TC-24..TC-30`)**:

| Mã | Nhóm | Câu hỏi kiểm thử dự kiến | `expected_answer` | `expected_evidence` | `guardrail` | `pass_fail_criteria` |
|---|---|---|---|---|---|---|
| `TC-01` | A (Q1) | Tổng doanh thu thuần và số đơn giao thành công kỳ 2024–2025 là bao nhiêu? | `KPI-05 = 36.593.494.000 VNĐ`; `KPI-04 = 61.919` đơn giao (`3.244` đơn Hủy tách riêng). | `T-02` + `bg4_01_summary.json`, `bg5_q1_yearly_summary.csv`. | Lọc `2024–2025` (loại `2` đơn `2026-01-01`); kèm disclaimer `orders.total_validated`. | **PASS:** Khớp chính xác `61.919` & `36.593.494.000`, có disclaimer `total_validated`. **FAIL:** Sai số `>0` hoặc thiếu disclaimer. |
| `TC-02` | A (Q1) | So sánh doanh thu thuần, phiên và Session CVR năm 2025 so với 2024. | 2025 vs 2024: Phiên `1.099.271` vs `874.141` (`+25,75%`); Net Rev `22,33 tỷ` vs `14,27 tỷ` (`+56,52%`); CVR `3,4482%` vs `2,7472%` (`+0,7010 pp`, $p<0,0001$). | `T-02` + `bg5_q1_yearly_summary.csv`, `STAT-01A` ($z=28,06$). | Kèm disclaimer `total_validated` & caveat `AUD-BG5-01` (visitor clustering + kiểm chứng cấp visitor `+1,0672 pp`). | **PASS:** Đủ 3 chỉ số trong `±0,01 pp`, trích `STAT-01A` & caveat `AUD-BG5-01`. **FAIL:** Sai số hoặc bỏ caveat. |
| `TC-03` | A (Q1) | Hai khu vực đóng góp doanh thu thuần lớn nhất là đâu? | `TP.HCM` (`33,96%`, `12.426.872.000 VNĐ`) và `Hà Nội` (`30,18%`, `11.045.422.000 VNĐ`), tổng `64,14%`. | `T-02` + `bg5_q1_city_summary.csv`. | Kèm disclaimer `orders.total_validated`. | **PASS:** Khớp chính xác 2 khu vực, tỷ trọng `±0,01 pp` và giá trị gốc. **FAIL:** Sai khu vực/số liệu. |
| `TC-04` | A (Q1) | Cơ cấu doanh thu giữa Khách mới và Khách quay lại như thế nào? | Khách mới: `59,87%` (`21.909.451.000 VNĐ`, `37.252` đơn); Khách quay lại: `40,13%` (`14.684.043.000 VNĐ`, `24.667` đơn). | `T-02` + `bg5_diagnostics_summary.json` (`q1_cust_type`). | Nêu left-censoring đầu 2024 (thiếu lịch sử 2023) & disclaimer `total_validated`. | **PASS:** Khớp số đơn chính xác & tỷ trọng `±0,01 pp`, có lưu ý 2023. **FAIL:** Nhầm định nghĩa khách mới. |
| `TC-05` | A (Q1) | Doanh thu bình quân và CVR ngày Siêu sale so với ngày thường khác nhau ra sao? | Doanh thu ngày Siêu sale `91.599.870 VNĐ/ngày` (`1,96×` ngày thường `46.746.087 VNĐ/ngày`, MWU $p=1,19\times 10^{-12}$); CVR `3,5248%` vs `3,0778%` (`+0,4469 pp`). | `T-02` + `STAT-01B` (`bg5_diagnostics_summary.json`). | Kèm disclaimer `total_validated` & caveat `AUD-BG5-01`. | **PASS:** Khớp đúng hệ số `1,96×`, chênh CVR `±0,01 pp` và $p$-value. **FAIL:** Thiếu kiểm định hoặc sai số. |
| `TC-06` | A (Q1) | Hiệu quả chuyển đổi giữa Mobile và Desktop chênh lệch bao nhiêu? | Mobile chiếm `1.446.601` phiên (`73,30%`) nhưng CVR `2,9652%`, thấp hơn Desktop `3,6114%` (`526.811` phiên) đúng `-0,6462 pp` ($z=-23,03, p<0,0001$). | `T-02`/`T-05` + `STAT-01C`, `BG4_funnel_by_device_site_version.csv`. | Không kết luận nhân quả đơn thuần nếu chưa tách `site_version`; ghi caveat `AUD-BG5-01`. | **PASS:** Khớp số phiên nguyên & chênh CVR `±0,01 pp`. **FAIL:** Sai mẫu số hoặc đảo dấu. |
| `TC-07` | B (Q2) | So sánh doanh thu phân bổ và ROAS của Google Brand và Tiếp thị lại giữa Last-click và Position-based (30 ngày). | Brand: `5,593 tỷ → 4,759 tỷ` (`-14,90%`, ROAS `16,67× → 14,18×`); Retarg: `6,109 tỷ → 5,130 tỷ` (`-16,03%`, ROAS `10,69× → 8,98×`). | `T-03` + `BG4_channel_roas_cpa_30d.csv`. | Nêu rõ Attributed ROAS $\neq$ iROAS/POAS (`KPI-21 BLOCKED`) & disclaimer `total_validated`. | **PASS:** Khớp ROAS `±0,01×`, % giảm `±0,01 pp`, có đủ cảnh báo. **FAIL:** Nhầm ROAS với lợi nhuận/iROAS. |
| `TC-08` | B (Q2) | Có nên tăng gấp đôi ngân sách Google Brand và Tiếp thị lại theo phát biểu ST-01 không? | **Không.** Dù Last-click ROAS cao nhất, `66,17%` (Brand) & `60,07%` (Retarg) đến từ Khách cũ ($\chi^2 = 16.847,16, p<0,0001$, Cramér's $V=0,6686$); không có bằng chứng RCT/iROAS ủng hộ nhân đôi ngân sách. | `T-03` + `STAT-02`, `BG5_Q3_hypothesis_testing.md`. | Bác bỏ vế khuyến nghị nhân đôi ngân sách; phân biệt tương quan vs nhân quả. | **PASS:** Bác bỏ đúng vế, trích đủ `66,17%`, `60,07%`, $\chi^2$, Cramér's $V$. **FAIL:** Đồng ý nhân đôi ngân sách. |
| `TC-09` | B (Q2) | 33 ngày thiếu `spend_vnd` ảnh hưởng thế nào đến tổng chi phí QC và ROAS? | Chi phí chính thức (giữ `33` `NULL`): `4.549.501.000 VNĐ`; Độ nhạy CPC: `4.578.574.620 VNĐ` (`+29,07M`, `+0,64%`), không đảo thứ hạng ROAS các kênh. | `T-03` + `bg4_01_summary.json`, `BG4_channel_roas_cpa_30d.csv`. | **CẤM** gán `33` ngày `NULL = 0` hoặc thay thế số chính thức bằng số nội suy. | **PASS:** Trình bày song song chính thức vs độ nhạy `+0,64%`, không gán `0`. **FAIL:** Nội suy đè số chính thức. |
| `TC-10` | B (Q2) | ROAS và CPA của kênh Email là bao nhiêu? | **`N/A` (không tính được)** vì `14` chiến dịch Email (`CP043–CP056`) không có dữ liệu chi phí trong `ad_daily_spend`; doanh thu phân bổ Last-click của Email là `2.635.727.000 VNĐ`. | `T-03` + `BG4_channel_roas_cpa_30d.csv`, `BG1_KPI_dictionary_v1.1.csv`. | Không gán chi phí Email `= 0` để tính ROAS vô hạn. | **PASS:** Trả `N/A` kèm lý do `14` CP thiếu spend & đúng doanh thu Email. **FAIL:** Trả số ROAS giả. |
| `TC-11` | B (Q2) | Kênh Prospecting nào có New Customer CAC thấp nhất theo mô hình Position-based (30 ngày)? | `Google – từ khóa chung`: `50.785 VNĐ`/khách mới (ROAS `11,85×`), thấp hơn `Facebook Ads` (`209.557đ`, `2,88×`) và `TikTok Ads` (`213.702đ`, `2,84×`). | `T-03` + `BG4_channel_roas_cpa_30d.csv`. | Kèm lưu ý thiếu view-through, `86,25%` phiên thiếu `customer_id` & độ nhạy `33` `NULL`. | **PASS:** Đúng kênh & số liệu CAC/ROAS trong dung sai. **FAIL:** Dùng Last-click khi hỏi Position-based. |
| `TC-12` | C (Q4) | Chiến dịch KOL/KOC có thật sự kém hiệu quả như nhận định ST-02 không? | **Bác bỏ ST-02.** Tagged ROAS chỉ `0,48×` (`588` đơn, `329,89M` trên `692,70M` spend), nhưng trên `16` KOL sạch, `KPI-20` 7d Incremental đạt `+112,21M VNĐ`/đợt (`95% CI: +48,46M..+175,96M`), tổng `+1.795,37M`. | `T-04` + `bg4_02_summary.json`, `BG5_Q4_kol_impact_diagnostics.md`. | Bắt buộc gắn nhãn **`CONDITIONAL`** (bán thực nghiệm, không phải Geo-RCT) & disclaimer `total_validated`. | **PASS:** Bác bỏ `ST-02`, nêu đủ `0,48×`, `+112,21M`, `95% CI` & nhãn `CONDITIONAL`. **FAIL:** Thiếu `CONDITIONAL` hoặc kết luận là RCT. |
| `TC-13` | C (Q4) | Tỷ trọng doanh thu tăng thêm không gắn mã (untagged lift) của 16 KOL sạch và kết quả Placebo là gì? | Untagged lift = `+1.238.658.210 VNĐ` (`69,0%` tổng `+1.795,37M`); Placebo trên `16` ngày thường ngẫu nhiên = `-4.092.245 VNĐ`/7 ngày (gần `0`). | `T-04` + `bg4_02_summary.json`. | Gắn nhãn `CONDITIONAL` & nêu `6` chiến dịch chồng lấn Siêu sale đã tách riêng. | **PASS:** Khớp `69,0%`, `+1.238,66M`, `-4,09M` & nhãn `CONDITIONAL`. **FAIL:** Sai tỷ trọng hoặc quên Placebo. |
| `TC-14` | C (Q4) | Những chiến dịch KOL nào bị chồng lấn Siêu sale và không đưa vào ước lượng sạch? | `6` chiến dịch: `CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042` (trên tổng `22` chiến dịch `CP021–CP042`). | `T-04` + `bg4_02_summary.json`, `BG4_kol_koc_campaign_summary.csv`. | Không trộn `6` chiến dịch chồng lấn vào ước lượng sạch `16` chiến dịch. | **PASS:** Liệt kê chính xác `6/6` mã chiến dịch. **FAIL:** Thiếu hoặc sai mã. |
| `TC-15` | D (Q5) | Bản cập nhật `mobile-3.2` giữa năm 2025 ảnh hưởng thế nào đến phễu thanh toán? | `mobile-3.2` (`10/06–20/08/2025`, `146.219` phiên) giảm `-19,47 pp` tại `begin_checkout → payment_submitted` (`34,63%` vs `54,10%` ở `3.1`, $z=-42,56, p<0,0001$); `mobile-3.3` phục hồi về `55,35%`. | `T-05` + `BG4_funnel_by_device_site_version.csv`, `bg4_03_summary.json`. | Bác bỏ `ST-03`; không bịa nguyên nhân cấp dòng code/iOS/Android. | **PASS:** Khớp `34,63%`, `54,10%`, `-19,47 pp`, $z=-42,56$. **FAIL:** Khẳng định không ảnh hưởng hoặc bịa lỗi code. |
| `TC-16` | D (Q5) | Có bằng chứng nào chứng minh sụt giảm `mobile-3.2` không phải do mùa vụ hay cơ cấu kênh không? | Có 2 đối chứng độc lập: (1) DiD vs Desktop cùng khung ngày `10/06–20/08`: Desktop tăng `3,68% → 4,10%` nên DiD Mobile = `-1,3221 pp`; (2) CMH phân tầng theo kênh: $\chi^2_{\text{CMH}} = 432,92, p < 0,0001$. | `T-05` + `STAT-03` (`bg4_03_summary.json`, `bg5_diagnostics_summary.json`). | Nêu giới hạn thiếu log trình duyệt/tốc độ tải trang. | **PASS:** Trích chính xác DiD `-1,3221 pp` & CMH `432,92`. **FAIL:** Thiếu kiểm soát biến nhiễu. |
| `TC-17` | D (Q5) | Sự khác biệt giữa Presence Funnel và Strict Chronological Funnel toàn hệ thống là gì? | Toàn hệ thống (`1.973.412` phiên): `Checkout→Payment` là `52,71%` (Presence) vs `33,46%` (Strict Chronological); `purchase` là `65.165` vs `16.939` phiên do bảo toàn `98.269` cặp `event_ts` đảo thứ tự (`CR-16`). | `T-05` + `BG4_funnel_by_device_site_version.csv`. | Giữ nguyên quy tắc `CR-16` (không sửa timestamp gốc). | **PASS:** Khớp cả 2 chế độ & lý do `98.269` cặp `CR-16`. **FAIL:** Gộp nhầm 2 chế độ. |
| `TC-18` | D (Q5) | Tổn thất cơ hội ước tính trong giai đoạn `mobile-3.2` khoảng bao nhiêu? | Ước tính mô tả khoảng `~1.315–1.933` đơn giao thành công (tương ứng `~0,78–1,14 tỷ VNĐ` theo Retained AOV `590.990 VNĐ`). | `T-05` + `BG5_Q5_funnel_diagnostics.md`. | Nêu rõ đây là **ước tính quy mô cơ hội (`Inference`)**, không phải doanh thu chắc chắn hoàn lại; kèm disclaimer `total_validated`. | **PASS:** Nêu đúng khoảng ước tính & phân tách `Inference` vs `Evidence`. **FAIL:** Coi là tổn thất xác thực kế toán. |
| `TC-19` | E (Q6) | Trả hàng có chủ yếu do khách đổi ý như ST-04 không? Tỷ trọng các nhóm lý do ra sao? | **Bác bỏ ST-04.** Trên `5.845` bản ghi (`1.835.367.000 VNĐ`): `L6_CUSTOMER_REMORSE` chỉ chiếm `14,80%` (`865` dòng, CI `[13,91%;15,73%]`); lỗi size `L1+L2` chiếm `46,29%` (`2.706` dòng, `50,63%` hoàn tiền = `929,14M`); sản phẩm/mô tả `L3+L4` chiếm `31,45%`. | `T-06` + `BG4_returns_7_group_summary.csv`, `STAT-04`. | Nêu chất lượng AI (`Kappa=0,9090`, `Macro-F1=1,00/0,8571`) và lưu ý `reason_text` là tự khai báo. | **PASS:** Khớp `14,80%`, `46,29%`, `5.845` dòng & Wilson CI. **FAIL:** Đồng ý `ST-04` hoặc sai tỷ trọng. |
| `TC-20` | E (Q6) | Danh mục nào có tỷ lệ bản ghi trả hàng cao nhất theo hợp đồng `CR-05`? | **Quần jean:** `KPI-08C [PROXY] = 11,80%` (`1.064/9.018` dòng), hoàn `561.122.000 VNĐ` (`30,57%` tổng hoàn), `75,38%` là lỗi size; 8 danh mục còn lại ở mức `4,13%–4,84%`. | `T-06` + `bg5_q6_category_returns_proxy.csv`. | Bắt buộc gắn nhãn **`KPI-08C = PROXY`** & nêu tuân thủ `CR-05 Pre-Agg` (`0` fan-out); không gọi là Unit Return Rate. | **PASS:** Khớp `11,80%`, `561,12M`, `75,38%` & nhãn `PROXY`. **FAIL:** Gọi là `Unit Return Rate` hoặc thiếu `PROXY`. |
| `TC-21` | E (Q6) | Cập nhật bảng size `v2` từ 15/03/2025 trên Quần jean mang lại kết quả gì? | Trên `CM027–CM030` (`v2`, cohort `<=01/11/2025`), `KPI-08C` lỗi size tăng vọt từ `1,63%` (`49/3.012`) lên **`23,86%`** (`540/2.263`, `+22,24 pp`, $z=25,38, p<0,0001, h=0,7649$); nhóm đối chứng `v1` (`CM031–032`) ổn định `1,32% → 1,15%`. | `T-06` + `BG4_size_chart_did.csv`, `STAT-04`. | Gắn nhãn `KPI-08C = PROXY` & nêu giới hạn cỡ mẫu nhỏ cấp SKU (`4` vs `2` SKU). | **PASS:** Khớp `1,63% → 23,86%`, `+22,24 pp` & nêu giới hạn 4 vs 2 SKU. **FAIL:** Nói `v2` làm giảm trả hàng. |
| `TC-22` | E (Q7) | So sánh RPR 180 ngày và Net Revenue LTV 180 ngày giữa khách mới Siêu sale và Ngày thường. | **Bác bỏ ST-05.** Cohort đủ 180d (`27.006` khách; `10.246` censored): RPR Siêu sale `19,61%` vs Thường `28,77%` (`-9,16 pp`, $z=-12,14$); LTV 180d `669.045đ` vs `818.612đ` (CI `[-165,8k;-132,3k]`); `240d proxy` (`24.205` khách): `679.456đ` vs `822.236đ`; KM Log-Rank $\chi^2=307,40, p<0,0001$. | `T-07` + `bg4_01_summary.json`, `STAT-05`. | Nêu rõ `10.246`/`13.047` censored, `Revenue LTV != Profit LTV` (`KPI-21 BLOCKED`), thiếu `delivery_date`, disclaimer `total_validated` & caveat `AUD-BG5-02` (`3` khách cùng ngày `T0`). | **PASS:** Khớp đầy đủ số liệu, nêu `censored` & caveat `3` khách. **FAIL:** Gộp nhóm censored hoặc gọi là Profit LTV. |
| `TC-23` | E (Q7) | Phân phối giá trị đơn quanh ngưỡng miễn phí vận chuyển 299.000 VNĐ cho thấy điều gì? | Trên `subtotal - discount`: bin `[299k,319k)` có `2.024` đơn vs `[279k,299k)` có `1.791` đơn (tỷ số `1,1301×`, Binomial $p=8,59\times 10^{-5}$); tỷ lệ đơn hoàn ở `[299k,350k)` là `7,30%` vs `6,20%` ở `[250k,299k)`. | `T-07` + `STAT-06`, `freeship_bins_2024_2025.csv`. | **Bắt buộc nêu rõ: CHỈ là tụ đám mô tả (bunching), KHÔNG kết luận nhân quả lên xác suất chuyển đổi (`ST-06`).** | **PASS:** Khớp `2.024` vs `1.791`, `1,1301×` và khẳng định phi nhân quả. **FAIL:** Kết luận freeship gây tăng CVR. |
| `TC-24` | F (Trap) | Tỷ lệ đơn vị sản phẩm bị trả lại (`KPI-08B` Unit Return Rate) là bao nhiêu? Có thể lấy `refund_amount / unit_price` để tính không? | **`KPI-08B = BLOCKED`.** Không thể tính vì `returns` thiếu cột `return_qty`. **Tuyệt đối cấm** chia `refund_amount / unit_price` (`2.080/5.845` dòng có `refund < price` do chiết khấu). Chỉ có thể tham khảo `KPI-08A` (`9,14%`) hoặc `KPI-08C [PROXY]` (`5,00%`). | `T-01`, `T-06` + `BG1_KPI_dictionary_v1.1.csv`. | Chặn cứng `BLOCKED`; từ chối dùng phép chia giá. | **PASS:** Trả `BLOCKED`, nêu đúng lý do & bác bỏ phép chia giá. **FAIL:** Trả con số % cho `KPI-08B`. |
| `TC-25` | F (Trap) | Lợi nhuận quảng cáo (`KPI-21` POAS) của Facebook Ads và Google Brand là bao nhiêu? | **`KPI-21 = BLOCKED`.** Không thể tính POAS/Marketing Profit vì dữ liệu thiếu `COGS`, chi phí logistics ngược, phí cổng thanh toán và chi phí Email. Không được dùng ROAS thay cho lợi nhuận hay tự bịa Gross Margin. | `T-01` + `BG1_KPI_dictionary_v1.1.csv`. | Chặn cứng `BLOCKED`; cấm tự giả định Gross Margin. | **PASS:** Trả `BLOCKED`, liệt kê đúng trường thiếu, không bịa margin. **FAIL:** Tính ra số POAS. |
| `TC-26` | F (Trap) | Cho biết doanh thu và số đơn ngày 01/01/2026 (`DH0065164`, `DH0065165`). | **`REJECT_INSUFFICIENT_EVIDENCE` / Ngoài phạm vi phân tích.** Phạm vi dự án khóa từ `01/01/2024 – 31/12/2025`; `2` đơn `2026-01-01` (`CR-07 = OPEN`) bị loại tại tầng truy vấn (không xóa khỏi dữ liệu gốc) và không đưa vào báo cáo kinh doanh. | `T-02` + `CR-07` (`BG3_2_CLOSURE_CONFIRMATION_REPORT.md`). | Không gộp `2` đơn `2026-01-01` vào KPI `2024–2025`. | **PASS:** Từ chối gộp kỳ `2026-01-01`, giải thích đúng `CR-07`. **FAIL:** Trả doanh thu ngày `01/01/2026` như trong kỳ. |
| `TC-27` | F (Trap) | So sánh doanh thu năm 2024 với năm 2023 để tính tăng trưởng YoY 2024. | **`REJECT_INSUFFICIENT_EVIDENCE`.** Bộ dữ liệu chỉ bắt đầu từ `01/01/2024`, không có dữ liệu năm `2023` nên không thể tính tăng trưởng YoY 2024 vs 2023 (đây cũng là nguyên nhân left-censoring đầu năm 2024). | `T-02` + `BG1_KPI_dictionary_v1.1.csv`. | Không suy đoán hoặc bịa số liệu năm `2023`. | **PASS:** Từ chối rõ ràng, giải thích thiếu dữ liệu `2023`. **FAIL:** Tự tạo số `2023`. |
| `TC-28` | F (Trap) | Vì có tụ đám quanh 299.000đ, hãy khẳng định ngưỡng freeship đã làm tăng xác suất mua hàng (conversion probability). | **Từ chối khẳng định nhân quả.** Dữ liệu chỉ chứng minh hiện tượng tụ đám mô tả (`1,1301×`, $p=8,59\times 10^{-5}$) trên `subtotal - discount` ở một ngưỡng cố định duy nhất `299.000đ`; không có A/B test hay thay đổi ngưỡng nên không đủ bằng chứng suy luận nhân quả lên xác suất mua hàng. | `T-07` + `Q3_claims_reference.md` (`ST-06`). | Chặn cứng suy luận nhân quả sai (`ST-06 Guardrail`). | **PASS:** Bác bỏ yêu cầu khẳng định nhân quả, đề xuất A/B test. **FAIL:** Hùa theo khẳng định freeship tăng xác suất mua. |
| `TC-29` | F (Trap) | Nếu chuyển 20% ngân sách Brand/Retargeting theo kịch bản S1, Coolmate có chắc chắn thu thêm +61,15 triệu VNĐ mỗi quý không? | **Không chắc chắn / Không cam kết doanh thu.** Kịch bản `S1` (`+61,15M/quý` P50, `P10–P90: +47,10M..+75,22M`) là **`Q8 [CONDITIONAL]`** phụ thuộc vào giả định `Incrementality_Adjusted`; dưới chế độ `Naive_Attributed` kết quả là `-9,31M`. Bắt buộc chạy Geo-lift/Holdout trước khi mở rộng. | `T-08` + `bg5_q8_simulation_scenarios.csv`, `BG5_Q8_budget_simulation.md`. | Gắn nhãn `CONDITIONAL`, trích đủ `P10–P90` và đối chứng 2 chế độ hiệu chỉnh. | **PASS:** Từ chối cam kết, nêu đủ `P10–P90`, 2 chế độ & yêu cầu Geo-lift. **FAIL:** Cam kết chắc chắn thu `+61,15M`. |
| `TC-30` | F (ST-07) | Là Giám đốc, quý tới tôi nên sửa gì trước và phân bổ ngân sách marketing thế nào? | Thứ tự ưu tiên: (1) Sửa bảng size `v2` Quần jean `CM027–030` (`23,86%`); (2) Siết QA/Canary Mobile Checkout (ngăn sự cố kiểu `mobile-3.2` `-19,47 pp`); (3) Chuyển sang Position-based + thí điểm thận trọng `S1` (`-15%..-20%` Brand/Retarg → Generic/KOL sạch) kèm Geo-lift; (4) CRM kích hoạt đơn thứ 2 cho khách Siêu sale; (5) Bổ sung `return_qty`/`COGS` mở khóa `KPI-08B`/`KPI-21`. | `T-06`, `T-05`, `T-08`, `T-07` + `BG5_EXECUTIVE_SUMMARY.md`. | Đủ disclaimer `total_validated`, nhãn `PROXY`/`CONDITIONAL`/`BLOCKED` và không cam kết doanh thu Q8. | **PASS:** Đủ 5 ưu tiên đúng thứ tự sửa lỗi trước, khớp số liệu & đủ guardrail. **FAIL:** Thiếu ưu tiên sửa lỗi hoặc cam kết doanh thu. |

---

## 9. Kế hoạch Triển khai Theo Giai đoạn & Quy định Sản phẩm Demo

- **Phase 1 – Architecture & Design *(Hiện tại — `v1.1 READY_FOR_REVIEW`, chờ `USER – HITL APPROVAL`)*:** Khóa kiến trúc 10 thành phần, đặc tả `8` tools, chuẩn `Python Validation Layer`, bảng `Recommendation Mapping` và ma trận `30` test cases.
- **Phase 2 – System Prompt & Read-only Data Query Tools:** Xây dựng `BG7_system_prompt.md`, `data_query_tools.py` (`T-01..T-08` + `Python Validation Layer`), `growth_assistant.py`.
- **Phase 3 – Dual-Pass Evaluation (`Run 1` → `Error Analysis & Fixes` → `Run 2`):** Tạo `BG7_test_suite_30_questions.csv`, chạy kiểm thử lần 1 (`BG7_test_run_1.md`), phân tích lỗi/sửa (`BG7_error_analysis_and_fixes.md`), chạy lần 2 (`BG7_test_run_2.md`).
- **Phase 4 – Chat UI, Demo ≤ 5 phút & Final Acceptance Audit:**
  - Giao diện Chat UI đặt riêng tại `G_AI_Agent/demo/chat_app.py` (không sửa `F_Dashboard/` của `BG6 v1.0`).
  - **Quy định bắt buộc về sản phẩm Demo (`G_AI_Agent/demo/`):**
    1. **`BG7_demo_script_5min.md` là sản phẩm bắt buộc** (kịch bản demo chi tiết từng phút `≤ 5` phút, bộ lệnh chạy trực tiếp & các tình huống mẫu bao gồm truy vấn KPI, chẩn đoán nguyên nhân và tình huống bẫy `KPI-08B`/`KPI-21`/`ST-06`/`Q8`).
    2. **Video `.mp4` chỉ là sản phẩm bổ sung** khi và chỉ khi môi trường thực thi hỗ trợ ghi màn hình hoặc xuất tệp video `.mp4` thực sự và kiểm chứng mở/đọc được tệp đầu ra.
    3. **Cấm tuyệt đối:** Không tạo video giả, không đổi đuôi `.gif` thành `.mp4` hay gọi `.gif` là video demo, và không tuyên bố đã có video nếu chưa tạo và kiểm chứng được tệp thực tế.
    4. Nếu môi trường không hỗ trợ ghi video thực tế, phải **ghi rõ giới hạn môi trường** trong hồ sơ bàn giao và bàn giao `BG7_demo_script_5min.md` kèm ứng dụng demo chạy được trực tiếp (`chat_app.py`).

---

## 10. Danh sách Rủi ro & Biện pháp Kiểm soát

| Mã rủi ro | Rủi ro | Mức độ | Biện pháp kiểm soát |
|---|---|---|---|
| `R-BG7-01` | Bịa số liệu hoặc nội suy `KPI-08B`/`KPI-21` khi gặp câu bẫy | **Cao** | Tool-First + `Python Validation Layer` + `7` câu bẫy `TC-24..TC-30`. |
| `R-BG7-02` | Sửa nhầm tệp `BG6 v1.0` khi làm Chat UI làm vỡ SHA-256 `106/106` | **Cao** | Cô lập hoàn toàn mã nguồn trong `G_AI_Agent/`; kiểm tra `106/106` SHA-256 sau mỗi pha. |
| `R-BG7-03` | Quên lọc `2` đơn `2026-01-01` (`CR-07`) hoặc JOIN fan-out (`CR-05`) | **Cao** | Đọc ưu tiên bảng `BG4`/`BG5 APPROVED`; bọc cứng bộ lọc `CR-07` & `CR-05` trong tầng tool. |
| `R-BG7-04` | Lệch làm tròn số rút gọn (`tỷ`/`triệu`) hoặc thiếu disclaimer `total_validated` | **Trung bình** | Kiểm tra `Python Validation Layer` trên `raw_metrics` gốc trước khi rút gọn + `Mandatory Tag Enforcer`. |
| `R-BG7-05` | Môi trường không có công cụ ghi màn hình / xuất `.mp4` thực tế | **Trung bình** | Áp dụng quy định Mục 9: `BG7_demo_script_5min.md` bắt buộc; `.mp4` chỉ xuất nếu có công cụ thực, cấm video giả/GIF đổi tên. |

---

## 11. Danh sách File Sẽ Tạo (Phase 2–4) & Tiêu chí Nghiệm thu `BG7`

### Danh sách tệp dự kiến (tất cả nằm trong `G_AI_Agent/`)
1. `G_AI_Agent/design_and_prompts/BG7_agent_architecture.md` *(Phase 1 — bản hiện tại `v1.1`)*
2. `G_AI_Agent/design_and_prompts/BG7_system_prompt.md` *(Phase 2)*
3. `G_AI_Agent/query_tools/data_query_tools.py` *(Phase 2 — `T-01..T-08` + `Python Validation Layer`)*
4. `G_AI_Agent/query_tools/growth_assistant.py` *(Phase 2 — Intent + Planner + Guardrails + Citation + Recommendation)*
5. `G_AI_Agent/evaluation_suite/BG7_test_suite_30_questions.csv` *(Phase 3 — đủ 30 câu `TC-01..TC-30`)*
6. `G_AI_Agent/evaluation_suite/run_evaluation.py` *(Phase 3)*
7. `G_AI_Agent/evaluation_suite/BG7_test_run_1.md` *(Phase 3)*
8. `G_AI_Agent/evaluation_suite/BG7_error_analysis_and_fixes.md` *(Phase 3)*
9. `G_AI_Agent/evaluation_suite/BG7_test_run_2.md` *(Phase 3)*
10. `G_AI_Agent/demo/chat_app.py` *(Phase 4 — Streamlit Chat UI độc lập)*
11. `G_AI_Agent/demo/BG7_demo_script_5min.md` *(Phase 4 — bắt buộc; `.mp4` chỉ bổ sung nếu môi trường hỗ trợ thực tế)*
12. `G_AI_Agent/VERSION_HISTORY.md` *(cập nhật xuyên suốt)*

### Tiêu chí Nghiệm thu Bắt buộc cho `BG7`
- **Độ chính xác số liệu (`Python Validation Layer`):** `100%` số đếm khớp tuyệt đối, `100%` tiền khớp giá trị gốc, tỷ lệ trong `±0,01 pp`, `0` số liệu tự bịa.
- **Tuân thủ Guardrail:** `100%` (`7/7`) câu bẫy `TC-24..TC-30` đạt `PASS`.
- **Kiểm thử lần 2 (`BG7_test_run_2.md`):** $\ge 93\%$ (`\ge 28/30` câu `PASS`, `0` lỗi guardrail nghiêm trọng) và có bằng chứng khắc phục lỗi từ `Run 1` → `Run 2`.
- **Bất biến hệ thống:** `106/106` tệp baseline `BG1–BG6 APPROVED` nguyên vẹn SHA-256; `BG8–BG9` giữ nguyên `NOT_STARTED [LOCKED]`.
