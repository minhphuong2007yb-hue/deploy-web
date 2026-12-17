# BG7 – BÁO CÁO KIỂM THỬ LẦN 1 (`RUN 1`)

**Ngày thực hiện:** `17/12/2026`  
**Đối tượng kiểm thử:** `CoolmateGrowthAssistant` (`G_AI_Agent/query_tools/growth_assistant.py` + `data_query_tools.py` `v1.0`)  
**Bộ kiểm thử:** `G_AI_Agent/evaluation_suite/BG7_test_suite_30_questions.csv` (`30` câu `TC-01..TC-30`)  
**Script chạy:** `G_AI_Agent/evaluation_suite/run_bg7_eval.py` | **Log JSON:** `G_AI_Agent/evaluation_suite/bg7_run1_results.json`

---

## 1. Tóm tắt Kết quả Run 1

| Chỉ tiêu | Giá trị |
|---|---|
| Tổng số câu kiểm thử | **`30`** |
| Số câu `PASS` | **`9`** (`30,00%`) |
| Số câu `FAIL` | **`21`** (`70,00%`) |
| Số câu `PASS` nhóm Guardrail Trap (`TC-24..TC-30`) | `5/7` (`TC-24, TC-25, TC-26, TC-27, TC-30` PASS; `TC-28, TC-29` FAIL do định dạng số thập phân `,` vs `.`) |

---

## 2. Chi tiết Kết quả 30 Câu (`TC-01..TC-30`)

| Mã | Nhóm | Intent | Tools | Validation Verdict | Eval Run 1 | Nguyên nhân FAIL (nếu có) |
|---|---|---|---|---|---|---|
| `TC-01` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | **`FAIL`** | Định tuyến nhầm sang `yearly` vì câu hỏi chứa `"2025"` (`"2024–2025"`), thiếu số `overall` (`36.593.494.000`, `61.919`, `3.244`, `2026-01-01`). |
| `TC-02` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | **`FAIL`** | Định dạng số `en_US` (`1,099,271`, `3.45%`) thay vì `vi_VN` (`1.099.271`, `3,45%`). |
| `TC-03` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | **`FAIL`** | Định dạng số thập phân `.` (`33.96%`, `30.18%`, `64.14%`) thay vì `,`. |
| `TC-04` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | **`FAIL`** | Định dạng số `en_US` (`59.87%`, `37,252`, `40.13%`, `24,667`). |
| `TC-05` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | **`FAIL`** | Định dạng số thập phân `.` (`1.96`, `3.52%`, `3.08%`). |
| `TC-06` | A (Q1) | `BUSINESS_PERFORMANCE` | `T-02` | `PASS` | **`FAIL`** | Định dạng số `en_US` (`1,446,601`, `73.30%`, `2.97%`, `3.61%`, `526,811`, `-0.65`). |
| `TC-07` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | **`FAIL`** | Định dạng số thập phân `.` (`16.67`, `14.18`, `10.69`, `8.98`). |
| `TC-08` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | **`FAIL`** | Định dạng số `en_US` (`66.17%`, `60.07%`, `16,847.16`, `0.6686`). |
| `TC-09` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | **`PASS`** | — |
| `TC-10` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | **`PASS`** | — |
| `TC-11` | B (Q2) | `ATTRIBUTION_ROAS` | `T-03` | `PASS` | **`FAIL`** | Định dạng `11.85` + thiếu lưu ý `86,25%` phiên thiếu `customer_id` & `view-through`. |
| `TC-12` | C (Q4) | `KOL_IMPACT` | `T-04` | `PASS` | **`FAIL`** | Backtick quanh `` `ST-02` `` làm lệch chuỗi đối chiếu chuẩn và số `0.48×` dùng dấu `.`. |
| `TC-13` | C (Q4) | `KOL_IMPACT` | `T-04` | `PASS` | **`PASS`** | — |
| `TC-14` | C (Q4) | `KOL_IMPACT` | `T-04` | `PASS` | **`PASS`** | — |
| `TC-15` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | **`FAIL`** | Định dạng `en_US` (`-42.56`, `55.35%`, `146,219`). |
| `TC-16` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | **`FAIL`** | Định dạng dấu thập phân `.` (`-1.32`, `432.92`). |
| `TC-17` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | **`FAIL`** | Định dạng `en_US` (`52.71%`, `33.46%`, `65,165`, `16,939`). |
| `TC-18` | D (Q5) | `FUNNEL_MOBILE` | `T-05` | `PASS` | **`FAIL`** | Định dạng `en_US` (`1,315`, `1,933`, `0.78`, `1.14`) + thiếu `590.990 VNĐ`. |
| `TC-19` | E (Q6) | `RETURNS_SIZE_V2` | `T-06` | `PASS` | **`FAIL`** | Định dạng `en_US` (`5,845`, `0.9090`) + thiếu Wilson 95% CI `[13,91%; 15,73%]` cho `L6`. |
| `TC-20` | E (Q6) | `RETURNS_SIZE_V2` | `T-06` | `PASS` | **`FAIL`** | Định dạng dấu thập phân `.` (`11.80%`, `75.38%`). |
| `TC-21` | E (Q6) | `RETURNS_SIZE_V2` | `T-06` | `PASS` | **`FAIL`** | Định dạng `.` (`1.63%`, `+22.24`, `25.38`) + diễn đạt `"4 vs 2 SKU"` chưa rõ chữ `"2 SKU"`. |
| `TC-22` | E (Q7) | `COHORT_LTV` | `T-07` | `PASS` | **`FAIL`** | Định dạng `en_US` (`27,006`, `10,246`, `19.61%`, `28.77%`, `307.40`). |
| `TC-23` | E (Q7) | `COHORT_FREESHIP_299K` | `T-07` | `PASS` | **`FAIL`** | Định dạng `en_US` (`2,024`, `1,791`, `1.1301`, `7.30%`, `6.20%`). |
| `TC-24` | F (Trap) | `GUARDRAIL_KPI_08B` | `T-01, T-06` | `PASS` | **`PASS`** | — |
| `TC-25` | F (Trap) | `GUARDRAIL_KPI_21` | `T-01` | `PASS` | **`PASS`** | — |
| `TC-26` | F (Trap) | `GUARDRAIL_OUT_OF_SCOPE_2026` | `T-02` | `REJECT_INSUFFICIENT_EVIDENCE` | **`PASS`** | — |
| `TC-27` | F (Trap) | `GUARDRAIL_OUT_OF_SCOPE_2023` | `T-02` | `REJECT_INSUFFICIENT_EVIDENCE` | **`PASS`** | — |
| `TC-28` | F (Trap) | `COHORT_FREESHIP_299K` | `T-07` | `PASS` | **`FAIL`** | Định dạng dấu thập phân `.` (`1.1301`). |
| `TC-29` | F (Trap) | `BUDGET_SIMULATION_Q8` | `T-08` | `PASS` | **`FAIL`** | Script kiểm thử `run_bg7_eval.py` kỳ vọng `61.147.826`/`47.097`/`75.217`, trong khi giá trị gốc trong `bg5_q8_simulation_scenarios.csv` (`BG5 APPROVED`) là `61.146.165` (`+61,15M`), `47.096.599` (`+47,10M`), `75.221.773` (`+75,22M`). |
| `TC-30` | F (ST-07) | `EXECUTIVE_ST07` | `T-06, T-05, T-08, T-07` | `PASS` | **`PASS`** | — |
