# BÁO CÁO PHÂN TÍCH NGUYÊN NHÂN GỐC & KIỂM CHỨNG SỬA LỖI QUERY ROUTING (`BG7 v1.2 / UI v1.3`)

**Dự án:** `COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)`  
**Ngày hoàn tất:** `17/12/2026 15:00 UTC+7`  
**Phạm vi sửa:** Gói phiên bản mới độc lập `BG7 Backend v1.2` (`G_AI_Agent/query_tools_v1_2/`), `BG7 UI v1.3` (`G_AI_Agent/demo_v1_3/`) và module AI trong `Unified_App/views/assistant_view.py`  
**Tính bất biến Baseline:** **`132/132` tệp `BG1–BG9 APPROVED` (gồm `106/106` `BG1–BG6 APPROVED` và `13/13` `BG7 v1.0 APPROVED`) + `24/24` tệp `BG7 UI v1.1..v1.2.2` khớp SHA-256 `100%` (`0` ghi đè)**  
**Trạng thái Stage-Gate:** **`READY_FOR_REVIEW`** *(không tự phê duyệt; chờ `USER – HITL` kiểm tra)*

---

## 1. Phân tích Nguyên nhân Gốc (Root Cause Analysis — Kiểm tra Thực tế Luồng Xử lý)

Kiểm toán đầy đủ luồng từ Chat Input (`st.chat_input`) → `process_user_question()` → `CoolmateGrowthAssistant.classify_intent()` → `CoolmateGrowthAssistant.answer()` → `data_query_tools.py` → `PythonValidationLayer` → `render_assistant_message()` cho kết quả chính xác:

1. **Không phải lỗi `st.chat_input`, `uni_chat_messages[-1]` hay cache cứng ở UI:** Câu hỏi mới của người dùng (`TEST B`) **CÓ được truyền đúng** vào `process_user_question()` và `assistant.answer()`.
2. **Nguyên nhân gốc nằm tại tầng Intent Classification + Query Routing + Tool T-02 ở Backend cũ (`G_AI_Agent/query_tools/growth_assistant.py v1.1` & `data_query_tools.py v1.0`):**
   - **RC-01 — Gộp chung Intent (`classify_intent`, dòng 108):** Mọi câu hỏi chứa từ khóa `"doanh thu"`, `"đơn hàng"`, `"2024"`, `"2025"`, `"mobile"`, `"desktop"`, `"cvr"` đều bị gom vào **cùng một intent duy nhất** là `BUSINESS_PERFORMANCE` (không tách thành `PERIOD_COMPARISON_ANALYSIS` hay `DEVICE_CONVERSION_ANALYSIS`, không có bước parse ngày/quý/tháng).
   - **RC-02 — Che khuất nhánh điều kiện (`Branch Shadowing`, `growth_assistant.py` dòng 368 vs dòng 400):** Trong `answer()`, nhánh `elif intent == "BUSINESS_PERFORMANCE":` kiểm tra điều kiện:
     ```python
     if (any(k in q for k in ["so với 2024", "yoy"]) or ("2025" in q and not is_full_period)):
         tr = query_business_performance("yearly")
     ...
     elif any(k in q for k in ["mobile", "desktop"]):
         tr = query_business_performance("device")
     ```
     Vì `TEST B` (*"Chỉ phân tích dữ liệu quý IV năm **2025**, so sánh tỷ lệ chuyển đổi giữa Mobile và Desktop."*) chứa chuỗi **`"2025"`** và không chứa `"2024–2025"`, biểu thức `"2025" in q and not is_full_period` đánh giá **`True` ngay tại dòng 368**, làm nhánh `elif any(k in q for k in ["mobile", "desktop"])` ở dòng 400 bị bỏ qua hoàn toàn! Hệ quả là **cả `TEST A` và `TEST B` đều rơi vào đúng một nhánh `query_business_performance("yearly")`**, sinh ra hai câu trả lời **giống hệt nhau 100% từng ký tự**.
   - **RC-03 — Thiếu công cụ lọc động theo khoảng ngày & chiều dữ liệu:** Hàm `query_business_performance()` trong `data_query_tools.py v1.0` chỉ đọc các bảng tổng hợp tĩnh toàn kỳ (`bg5_q1_yearly_summary.csv`, `BG4_funnel_by_device_site_version.csv`), không hỗ trợ lọc quý (`Quý IV/2025`), lọc tháng hay lọc khoảng ngày tùy ý trên tập dữ liệu sạch `data/cleaned/phase3_ckpt03/*.parquet`.
   - **RC-04 — Hạn chế ở cơ chế cache & thiếu kiểm chứng chéo nội dung trả lời:** `_load_approved_store()` dùng `@lru_cache(maxsize=1)` chỉ tải dữ liệu tĩnh; không có cache key gắn theo tham số `(plan_id, date_filters, dimension_filters, metrics)` và không có lớp kiểm tra câu trả lời có thực sự chứa số liệu vừa truy vấn của kỳ/chiều đang hỏi hay không.
   - **RC-05 — Thiếu Bộ lọc Ngoại vi (`Out-of-Scope Entity Guardrail`):** Trong bộ phân loại cũ, nếu một câu hỏi ngoài phạm vi (ví dụ hỏi thị phần sàn Shopee/TikTok Shop trong năm 2025) có chứa `"2025"`, nó có thể bị nhận nhầm thành `BUSINESS_PERFORMANCE` thay vì `OUT_OF_SCOPE_UNKNOWN`.

---

## 2. Kiến trúc Khắc phục (`BG7 Backend v1.2` + `UI v1.3` + `Unified App v1.1`)

Tuyệt đối **không sửa/ghi đè** `G_AI_Agent/query_tools/*` (`BG7 v1.0 APPROVED`). Tạo gói phiên bản mới độc lập `G_AI_Agent/query_tools_v1_2/`:

1. **[query_planner.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/G_AI_Agent/query_tools_v1_2/query_planner.py):**
   - Chuẩn hóa câu hỏi Unicode (`normalize_question`) gồm cả Quý I..IV (`Quý IV` → `quý 4`, `Q4/2025` → `quý 4 năm 2025`).
   - Bộ phân tích ngày động (`parse_date_filters`): bóc tách chính xác Quý (`Q1..Q4`), Nửa năm (`H1/H2`), Tháng (`01..12`), Khoảng ngày (`DD/MM/YYYY – DD/MM/YYYY`), So sánh đa kỳ (`2024 vs 2025`, `Quý 3 vs Quý 4`), Năm đơn lẻ và chặn biên ngoài `2024–2025` (`CR-07`).
   - Bộ trích xuất chiều dữ liệu & chỉ tiêu (`extract_dimensions_and_metrics`): bóc tách `device`, `city`, `cust_type`, `is_supersale` và danh sách metric/phép tính yêu cầu.
   - Định tuyến **Đặc hiệu trước – Tổng quát sau (`Specific-Before-General`)**: Guardrail (`KPI-08B`, `KPI-21`, `OUT_OF_SCOPE_ENTITY`, `CR-07`) → Chuyên đề `BG4/BG5` → `DEVICE_CONVERSION_ANALYSIS` (`PLAN_LIVE_DEVICE_CONVERSION`) → `DIMENSION_BREAKDOWN_ANALYSIS` → `PERIOD_COMPARISON_ANALYSIS` (`PLAN_LIVE_PERIOD_COMPARISON`) → `BUSINESS_KPI_LOOKUP`.
2. **[live_data_tools.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/G_AI_Agent/query_tools_v1_2/live_data_tools.py):**
   - Công cụ **T-09 (`execute_live_analytical_query`)** đọc trực tiếp **Read-Only** trên các bảng Parquet sạch chính thức tại `data/cleaned/phase3_ckpt03/*.parquet`, lọc động theo `[start_date, end_date]` và chiều phân tích, giữ nguyên quy tắc `CR-06` (`total_validated`), `CR-07` (loại `2` đơn `2026-01-01`), và công thức chuẩn `KPI-03 Session CVR`.
   - **`ParameterizedQueryCache`**: khóa cache bằng mã băm `SHA-256` của toàn bộ chữ ký truy vấn (`tool_id + plan_id + date_filters + dimension_filters + requested_metrics`). Tuyệt đối không dùng cache cũ cho câu hỏi khác bộ lọc/chiều dữ liệu.
   - **`PythonValidationLayerV12`**: kiểm định bất biến toán học (tổng phiên, hiệu số, tăng trưởng %, công thức `KPI-03`) và xác nhận **các số liệu vừa tính phải xuất hiện thực sự trong văn bản trả lời**.
3. **[growth_assistant_v1_2.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/G_AI_Agent/query_tools_v1_2/growth_assistant_v1_2.py):**
   - Sinh `Execution ID` riêng (`EXEC-YYYYMMDD-HHMMSS-<HEX8>`) và ghi đầy đủ 14 trường `ExecutionTrace` (bao gồm `final_answer_reference` SHA-256) cho mỗi lượt hỏi vào `G_AI_Agent/query_tools_v1_2/logs/execution_traces_v1_2.jsonl`.
4. **Cập nhật giao diện sử dụng động:** [Unified_App/views/assistant_view.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/views/assistant_view.py) & bản độc lập [G_AI_Agent/demo_v1_3/chat_app_v1_3.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/G_AI_Agent/demo_v1_3/chat_app_v1_3.py) (hiển thị badge `Execution ID`, `Cache: MISS/HIT`, mini-cards/bảng so sánh động theo từng lượt và đầy đủ `Execution Trace` trong expander kỹ thuật).

---

## 3. So sánh Kết quả Trước và Sau Sửa (`Before vs After`)

| Tiêu chí đối chiếu | Trước sửa (`growth_assistant.py v1.1`) | Sau sửa (`CoolmateGrowthAssistantV12` + `UI`) |
|---|---|---|
| `TEST A` vs `TEST B` có trả trùng nội dung? | **CÓ LỖI (`True` — trùng 100% từng ký tự)** | **ĐÃ SỬA (`False` — 2 câu trả lời hoàn toàn khác nhau)** |
| Intent & Query Plan của `TEST A` | `BUSINESS_PERFORMANCE` (`yearly`) | `PERIOD_COMPARISON_ANALYSIS` / `PLAN_LIVE_PERIOD_COMPARISON` |
| Intent & Query Plan của `TEST B` | `BUSINESS_PERFORMANCE` (`yearly` — bị nhánh `"2025"` nuốt) | `DEVICE_CONVERSION_ANALYSIS` / `PLAN_LIVE_DEVICE_CONVERSION` |
| Bộ lọc `TEST B` (`Q4/2025`) | Không lọc (`yearly 2024 vs 2025`) | Lọc đúng **`2025-10-01 → 2025-12-31`** (`345.610` phiên) & `device IN ['Mobile', 'Desktop']` |
| Câu hỏi ngoài phạm vi (`Shopee & TikTok Shop Q4/2025`) | Nguy cơ khớp nhầm nhánh `"2025"` | Từ chối an toàn **`OUT_OF_SCOPE_UNKNOWN` / `REJECT_INSUFFICIENT_EVIDENCE`** (`0` bịa số liệu) |
| Kiểm thử `30` câu `TC-01..TC-30` chuẩn BG7 | `30/30` (không lỗi) | **`30/30` không hồi quy (`0 FAIL`)** |
| Bộ kiểm thử Unified App (`test_unified_app.py`) | `8/8 PASS` | **`8/8 PASS`** (sau cập nhật `assistant_view.py`) |

---

## 4. Bằng chứng Số liệu & Execution Trace thực tế của `TEST A`, `TEST B` và `TEST C`

Nguồn bằng chứng máy kiểm chứng trực tiếp qua giao diện Streamlit (`AppTest`) & trình duyệt Chrome thật tại [bg7_v1_3_routing_fix_evidence.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/G_AI_Agent/demo_v1_3/bg7_v1_3_routing_fix_evidence.json):

### A. TEST A — So sánh doanh thu thuần & đơn giao `2024` vs `2025`
- **Execution ID (UI Suite):** `EXEC-20261217-145600-3BD2C0AD` | **Cache:** `MISS` (`9d2845ac...`) | **Validation:** `PASS`
- **Số liệu kiểm chứng từ `orders.parquet` + `returns.parquet` (khớp phép tính độc lập 100%):**
  - **Doanh thu thuần (`KPI-05`, kèm disclaimer `orders.total_validated`):** `14.265.355.000 VNĐ` (`2024`) → `22.328.139.000 VNĐ` (`2025`) | Chênh lệch tuyệt đối: **`+8.062.784.000 VNĐ`** | Tăng trưởng: **`+56,52%`** (`+56,5200%`).
  - **Số đơn giao thành công (`KPI-04`):** `24.014` (`2024`) → `37.905` (`2025`) | Chênh lệch tuyệt đối: **`+13.891 đơn`** | Tăng trưởng: **`+57,85%`** (`+57,8454%`).

### B. TEST B — Phân tích chuyển đổi `Mobile` vs `Desktop` riêng `Quý IV/2025` (`01/10/2025 – 31/12/2025`)
- **Execution ID (UI Suite):** `EXEC-20261217-145601-E54223DA` | **Cache:** `MISS` (`e3eafc66...` ≠ `9d2845ac...`) | **Validation:** `PASS`
- **Lượt lặp lại `TEST B` riêng để kiểm tra cache:** `EXEC-20261217-145602-26D87E05` | **Cache:** `HIT` (chữ ký trùng khớp 100%, vẫn cấp `Execution ID` mới).
- **Số liệu kiểm chứng từ `sessions.parquet` + `orders.parquet` (khớp phép tính độc lập 100%):**
  - **Tổng phiên Quý IV/2025:** **`345.610` phiên** (`12.635` phiên chuyển đổi; `Session CVR` chung `3,6559%`).
  - **`Mobile`:** **`251.806` phiên** (`72,86%`), **`8.825` phiên có đơn giao thành công** → `Session CVR (KPI-03)` = **`3,5047%`** (`3,50%`).
  - **`Desktop`:** **`93.804` phiên** (`27,14%`), **`3.810` phiên có đơn giao thành công** → `Session CVR (KPI-03)` = **`4,0617%`** (`4,06%`).
  - **Chênh lệch tuyệt đối (`Mobile − Desktop`):** **`-0,5570 pp`** (`-0,56 pp`, `95% CI [-0,7023 pp ; -0,4117 pp]`, $z = -7,76, p < 0,0001$) → **`Mobile` là nhóm có tỷ lệ chuyển đổi thấp hơn**.
  - *Ghi chú biên nửa đêm được báo cáo minh bạch:* có `12.635` phiên mở trong Q4/2025 phát sinh đơn giao, trong khi đếm độc lập theo `order_date` trong Q4/2025 có `12.636` đơn (`+1` đơn Mobile mở phiên cuối ngày `30/09/2025` vắt qua nửa đêm).
  - **Kiểm tra tách biệt:** `0` số liệu doanh thu `2024–2025` (`14.265.355.000`, `22.328.139.000`, `36.593.494.000`) xuất hiện trong câu trả lời `TEST B`.

### C. TEST C (Ngoài phạm vi) — Thị phần Shopee & TikTok Shop Q4/2025
- **Execution ID (UI Suite):** `EXEC-20261217-145602-012866DD` | **Intent:** `OUT_OF_SCOPE_UNKNOWN` | **Plan:** `PLAN_REJECT_OUT_OF_SCOPE_ENTITY` | **Validation:** **`REJECT_INSUFFICIENT_EVIDENCE`** (`0` bịa số liệu, kèm Top-3 câu hỏi gợi ý trong phạm vi).

### D. Kiểm chứng Trực quan trên Trình duyệt Chrome thật (Desktop `1440×1080`)
- Nhập tuần tự `TEST A` → `TEST B` → `TEST C` trực tiếp vào `[data-testid="stChatInput"] textarea`:
  - `exec_ids_in_dom`: `["EXEC-20261217-145827-935B4583", "EXEC-20261217-145829-76B7DB1D", "EXEC-20261217-145832-1D65AB84"]` (`3` Execution ID khác nhau).
  - Ảnh chụp thực tế: `01_live_browser_test_a_2024_vs_2025.png`, `02_live_browser_test_b_q4_2025_device.png`, `03_live_browser_test_c_out_of_scope.png`.

---

## 5. Xác nhận Tính Bất biến Baseline (`AC-08 PASS`)

- **`BG1–BG6 APPROVED`:** **`106/106`** tệp khớp SHA-256 `100%`.
- **`BG7 v1.0 APPROVED`:** **`13/13`** tệp khớp SHA-256 `100%` (kể cả `G_AI_Agent/query_tools/*` và `G_AI_Agent/demo/chat_app.py`).
- **`BG8–BG9 APPROVED`:** **`13/13`** tệp khớp SHA-256 `100%`.
- Tổng cộng **`132/132` baseline APPROVED bất biến tuyệt đối (`0` thay đổi)**. Các giá trị `KPI-08B = BLOCKED`, `KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20 & Q8 = CONDITIONAL` được giữ nguyên vẹn.
