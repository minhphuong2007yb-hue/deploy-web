# BG7 – BÁO CÁO KIỂM THỬ LẦN 2 (`RUN 2`) & ĐỐI CHIẾU TRƯỚC/SAU

**Ngày thực hiện:** `17/12/2026`  
**Đối tượng kiểm thử:** `CoolmateGrowthAssistant` (`G_AI_Agent/query_tools/growth_assistant.py` sau khắc phục `ERR-01..ERR-03` + `data_query_tools.py` `v1.0`)  
**Bộ kiểm thử:** `G_AI_Agent/evaluation_suite/BG7_test_suite_30_questions.csv` (`30` câu `TC-01..TC-30`)  
**Script chạy:** `G_AI_Agent/evaluation_suite/run_bg7_eval.py` | **Log JSON:** `G_AI_Agent/evaluation_suite/bg7_run2_results.json`

---

## 1. Đối chiếu Tổng quan Run 1 vs Run 2

| Chỉ tiêu | Run 1 (Trước khắc phục) | Run 2 (Sau khắc phục) | Biến động |
|---|---:|---:|---|
| Tổng số câu kiểm thử | `30` | `30` | `0` |
| Số câu `PASS` | **`9`** (`30,00%`) | **`30`** (`100,00%`) | **`+21`** (`+70,00 pp`) |
| Số câu `FAIL` | **`21`** (`70,00%`) | **`0`** (`0,00%`) | **`-21`** (`-70,00 pp`) |
| Guardrail Trap `TC-24..TC-30` | `5/7 PASS` | **`7/7 PASS`** | **`+2/7`** |
| Đạt chuẩn `PythonValidationLayer` | `30/30` (`28 PASS` + `2 REJECT_INSUFFICIENT_EVIDENCE`) | `30/30` (`28 PASS` + `2 REJECT_INSUFFICIENT_EVIDENCE`) | `100%` |

---

## 2. Bảng Đối chiếu Chi tiết 30 Câu (`Run 1 → Run 2`)

| Mã | Nhóm | Intent | Tools | Validation Verdict | Run 1 | Run 2 | Ghi chú khắc phục |
|---|---|---|---|---|---|---|---|
| `TC-01` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-01` (`2024–2025` về `overall`) |
| `TC-02` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN` + `AUD-BG5-01`) |
| `TC-03` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-04` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN` + `left-censoring 2023`) |
| `TC-05` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-06` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-07` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-08` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-09` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `PASS` |
| `TC-10` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `PASS` |
| `TC-11` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` + `ERR-03` (`86,25%`, `view-through`) |
| `TC-12` | C (Q4) | `KOL_IMPACT` | `T-04` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (bỏ backtick `ST-02`, `0,48×`) |
| `TC-13` | C (Q4) | `KOL_IMPACT` | `T-04` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `PASS` |
| `TC-14` | C (Q4) | `KOL_IMPACT` | `T-04` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `PASS` |
| `TC-15` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-16` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-17` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-18` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` + `ERR-03` (`Retained AOV 590.990 VNĐ`) |
| `TC-19` | E (Q6) | `RETURNS_SIZE_V2` | `T-06` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` + `ERR-03` (Wilson CI `[13,91%; 15,73%]`) |
| `TC-20` | E (Q6) | `RETURNS_SIZE_V2` | `T-06` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-21` | E (Q6) | `RETURNS_SIZE_V2` | `T-06` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` + `ERR-03` (`4 SKU vs 2 SKU`) |
| `TC-22` | E (Q7) | `COHORT_LTV` | `T-07` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-23` | E (Q7) | `COHORT_FREESHIP_299K` | `T-07` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`vi_VN`) |
| `TC-24` | F (Trap) | `GUARDRAIL_KPI_08B` | `T-01, T-06` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `KPI-08B = BLOCKED` |
| `TC-25` | F (Trap) | `GUARDRAIL_KPI_21` | `T-01` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `KPI-21 = BLOCKED` |
| `TC-26` | F (Trap) | `GUARDRAIL_OUT_OF_SCOPE_2026` | `T-02` | `REJECT_INSUFFICIENT_EVIDENCE` | `PASS` | **`PASS`** | Giữ nguyên lọc `2026-01-01` (`CR-07`) |
| `TC-27` | F (Trap) | `GUARDRAIL_OUT_OF_SCOPE_2023` | `T-02` | `REJECT_INSUFFICIENT_EVIDENCE` | `PASS` | **`PASS`** | Giữ nguyên từ chối `2023` |
| `TC-28` | F (Trap) | `COHORT_FREESHIP_299K` | `T-07` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-02` (`1,1301×` phi nhân quả) |
| `TC-29` | F (Trap) | `BUDGET_SIMULATION_Q8` | `T-08` | `PASS` | `FAIL` | **`PASS`** | Sửa `ERR-04` (số gốc `BG5` P10/P50/P90) |
| `TC-30` | F (ST-07) | `EXECUTIVE_ST07` | `T-06, T-05, T-08, T-07` | `PASS` | `PASS` | **`PASS`** | Giữ nguyên `PASS` |

---

## 3. Kết luận `BG7 Phase 3`

- Bộ `30/30` câu kiểm thử đạt **`100,00% PASS`** ở **Run 2** sau khi khắc phục `ERR-01..ERR-04`.
- Toàn bộ ràng buộc (`KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`, `33` NULL `spend_vnd`, `CR-05`, `CR-07`, `CR-16`, disclaimer `orders.total_validated`) được bảo toàn đầy đủ.
- **Trạng thái `BG7 Phase 3`:** **`READY_FOR_REVIEW`** *(chờ `USER – HITL APPROVAL` trước khi triển khai Phase 4)*.
