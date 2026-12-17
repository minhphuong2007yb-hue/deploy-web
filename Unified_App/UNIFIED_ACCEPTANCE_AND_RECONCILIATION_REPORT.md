# BÁO CÁO KIỂM THỬ NGHIỆM THU & ĐỐI SOÁT DỮ LIỆU — UNIFIED APP (`PORT 8500`)

**Dự án:** `COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)`  
**Kỳ dữ liệu phân tích:** `01/01/2024 – 31/12/2025` *(lọc kỳ `CR-07` tại tầng truy vấn; loại `2` đơn ngày `2026-01-01`)*  
**Ngày kiểm chứng:** `17/12/2026 13:52 UTC+7`  
**URL mục tiêu:** `http://localhost:8500`  
**Entry point duy nhất:** `Unified_App/unified_app.py`  
**Kiến trúc:** Một tiến trình Streamlit duy nhất điều hướng nội bộ (`0` iframe nhúng hai máy chủ)  
**Trạng thái:** **`READY_FOR_REVIEW`** *(tuân thủ Stage-Gate, chờ `USER – HITL` phê duyệt)*

---

## 1. Xác nhận Khởi chạy Một Lệnh Duy nhất & Tuân thủ Nguyên tắc Bất biến

- **Lệnh khởi chạy chuẩn:**
  ```powershell
  streamlit run Unified_App/unified_app.py --server.port 8500
  ```
- **Bằng chứng không dùng iframe:** Toàn bộ 5 phân hệ (`TỔNG QUAN`, `F1 – Hiệu quả kênh`, `F2 – Phễu chuyển đổi`, `F3 – Trả hàng`, `G – AI Growth Assistant`) chạy trong cùng một ứng dụng `Unified_App/unified_app.py`, dùng một lệnh `st.set_page_config` duy nhất và bộ định tuyến nội bộ `st.session_state["uni_active_page"]`.
- **Bảo toàn tuyệt đối các sản phẩm đã khóa (`0` ghi đè):**
  - `F_Dashboard/*` (`BG6 v1.0 = APPROVED`, `10/10` tệp): **bất biến 100%**.
  - `G_AI_Agent/demo/*` & `query_tools/*` (`BG7 v1.0 = APPROVED`, `13/13` tệp): **bất biến 100%**.
  - `G_AI_Agent/demo_v1_1/*` (`4/4` tệp), `demo_v1_2/*` (`6/6` tệp), `demo_v1_2_1/*` (`7/7` tệp), `demo_v1_2_2/*` (`7/7` tệp): **bất biến 100%**.
  - Tổng thể baseline dự án `BG1–BG9 APPROVED`: **`132/132` tệp khớp SHA-256 tuyệt đối (`0` sai lệch)**.

---

## 2. Kết quả Bộ Kiểm thử Tự động (`U-TEST-01..U-TEST-08` = `8/8 PASS`)

Thực thi bằng `python Unified_App/test_unified_app.py` (kết xuất bằng chứng JSON tại `Unified_App/unified_acceptance_evidence.json`):

| Mã kiểm thử | Hạng mục kiểm chứng | Kết quả | Bằng chứng định lượng |
|---|---|---|---|
| **`U-TEST-01`** | Trang `TỔNG QUAN` & Sidebar Thống nhất (`COOLMATE ANALYTICS AGENT`, vùng `READ-ONLY MODE • SAFE` riêng, 3 nhóm điều hướng `TỔNG QUAN` / `DASHBOARD F` / `AI ASSISTANT G`) | **`PASS`** | `0` exception; `has_brand_and_readonly = true`; `has_3_nav_groups = true`; `18` câu hỏi mẫu thuộc `5` nhóm nghiệp vụ. |
| **`U-TEST-02`** | Đủ `3` trang Dashboard F (`Hiệu quả kênh`, `Phễu chuyển đổi`, `Trả hàng`) + Khối độ tin cậy, nguồn dữ liệu & trạng thái KPI + Cảnh báo `st.warning` khi bộ lọc đa lựa chọn rỗng | **`PASS`** | `0` exception trên cả `F1`, `F2`, `F3`; `empty_filter_warning_guard = true` ở cả 3 trang (khắc phục caveat `AUD-BG6-02`/`03` mà không chạm vào baseline `F_Dashboard/`). |
| **`U-TEST-03`** | Bộ lọc Thời gian & Chiều phân tích hoạt động chính xác trên cả 3 trang Dashboard F | **`PASS`** | `F1` lọc `Năm 2025` → Doanh thu thuần `22.33 tỷ VNĐ` (`37,905` đơn giao thành công); `F2` lọc khoảng tháng `2025-06 → 2025-08` cập nhật tức thì; `F3` lọc `Năm 2025` → Hoàn tiền `1.25 tỷ VNĐ`. |
| **`U-TEST-04`** | `G – AI Growth Assistant`: Kết xuất đủ `6` khối điều hành, Citations, Guardrails, Unknown Intent gợi ý Top-3 (`0` tự bịa số liệu) & `8/8` Read-only Data Query Tools (`T-01..T-08`) | **`PASS`** | `0` exception; nhảy trực tiếp từ `F3` sang `G`; `six_blocks_rendered = true`; `unknown_intent_3_suggestions = true`; `all_8_tools_ok = true`. |
| **`U-TEST-05`** | Chuyển trang hai chiều `G → F1 → F2 → F3 → Tổng quan → G` bảo toàn `100%` trạng thái hội thoại & không xung đột `session_state` | **`PASS`** | `0` exception; `messages_preserved_exact = true`; giữ nguyên `4` lượt hỏi–đáp (`8` message objects) sau vòng chuyển qua toàn bộ 5 trang. |
| **`U-TEST-06`** | Xuất Báo cáo Hội thoại Markdown (`.md`), Bằng chứng JSON (`.json`) và Đặt lại phiên làm việc AI | **`PASS`** | Xuất `.md` (`7.470` bytes) & `.json` (`6.612` bytes, `4` turns); nút Đặt lại khôi phục màn hình chào mừng sạch sẽ. |
| **`U-TEST-07`** | Đối soát độc lập `10/10` chỉ tiêu trọng yếu giữa Unified App và báo cáo `BG5 v1.0 APPROVED` | **`PASS`** | **`10/10` chỉ tiêu khớp `100%` (`sai lệch = 0`)** — xem Bảng mục 3 bên dưới. |
| **`U-TEST-08`** | Kiểm định bất biến SHA-256 trên toàn bộ `132/132` tệp `BG1–BG9 APPROVED` + `24/24` tệp `BG7 UI v1.1..v1.2.2` | **`PASS`** | `132/132` locked `APPROVED` (`10/10` `BG6`, `13/13` `BG7 v1.0`) + `24/24` tệp UI mở rộng khớp `100%`. |

---

## 3. Bảng Đối soát Độc lập `10/10` Chỉ tiêu với Báo cáo `BG5 APPROVED` (Yêu cầu tối thiểu `≥ 5`)

| STT | Mã & Tên chỉ tiêu | Nguồn chuẩn `BG4 / BG5 APPROVED` | Giá trị chuẩn `BG5` | Giá trị hiển thị / truy xuất trên `Unified App` | Chênh lệch | Kết luận |
|---:|---|---|---:|---:|---:|---|
| 1 | **`KPI-01`** Tổng phiên truy cập (`2024–2025`, sau dedup `QT-01`) | `BG5_Q1_business_performance.md` | `1.973.412` phiên | `1.973.412` phiên | `0` | **`PASS`** |
| 2 | **`KPI-04`** Tổng đơn giao thành công (`delivered`, `2024–2025`) | `BG5_Q1_business_performance.md` | `61.919` đơn | `61.919` đơn | `0` | **`PASS`** |
| 3 | **`KPI-05`** Doanh thu thuần sau hoàn trả (`2024–2025`, VNĐ) | `BG5_Q1_business_performance.md` | `36.593.494.000` VNĐ | `36.593.494.000` VNĐ | `0` | **`PASS`** |
| 4 | **`KPI-09`** Tổng chi phí quảng cáo chính thức (`33` NULL giữ nguyên, VNĐ) | `BG5_Q2_channel_attribution_roas.md` | `4.549.501.000` VNĐ | `4.549.501.000` VNĐ | `0` | **`PASS`** |
| 5 | **`KPI-07`** Tổng giá trị tiền hoàn trả (`2024–2025`, VNĐ) | `BG5_Q6_returns_and_size_chart.md` | `1.835.367.000` VNĐ | `1.835.367.000` VNĐ | `0` | **`PASS`** |
| 6 | **`KPI-17`** Tỷ lệ `Checkout → Payment` trên `mobile-3.2` (%) | `BG5_Q5_funnel_and_mobile_checkout.md` | `34,63%` | `34,63%` | `0,00 pp` | **`PASS`** |
| 7 | **`ST-03`** Kiểm định CMH $\chi^2_{CMH}$ suy giảm `mobile-3.2` | `bg5_statistical_tests_summary.csv` | `432,92` | `432,92` | `0,00` | **`PASS`** |
| 8 | **`KPI-08C [PROXY]`** Return Record Rate ngành hàng `Quần jean` (%) | `bg5_q6_category_returns_proxy.csv` | `11,80%` | `11,80%` | `0,00 pp` | **`PASS`** |
| 9 | **`ST-05`** Tỷ trọng lỗi Size sau triển khai Bảng size `v2` (`15/03/2025`, %) | `BG4_size_chart_did.csv` / `BG5_Q6` | `23,86%` | `23,86%` | `0,00 pp` | **`PASS`** |
| 10 | **`Q8-S1 [CONDITIONAL]`** Trung vị `P50` $\Delta$ Doanh thu Quý dịch chuyển `15%` ngân sách (VNĐ) | `bg5_q8_simulation_scenarios.csv` | `+61.146.165` VNĐ | `+61.146.165` VNĐ | `0` | **`PASS`** |

---

## 4. Kiểm chứng Trực quan trên Trình duyệt Headless Chrome (`Port 8500`, `1440×1080`)

Đã khởi chạy máy chủ thực tế tại `http://127.0.0.1:8500` và kiểm chứng DOM + chụp ảnh 5 trang qua Chrome DevTools Protocol (`Unified_App/screenshots/`):

| Tệp ảnh chụp | Phân hệ | Biểu đồ Plotly kết xuất | Khung chờ Skeleton | `scrollWidth / clientWidth` | Kết quả |
|---|---|---:|---:|---:|---|
| `01_unified_overview_port8500.png` | `A. TỔNG QUAN` | `0` *(trang thẻ điều hành)* | `0` | `1440 / 1440` (`0` tràn ngang) | **`PASS`** |
| `02_unified_f1_attribution_port8500.png` | `F1. Hiệu quả kênh` | `6` biểu đồ Plotly | `0` | `1440 / 1440` (`0` tràn ngang) | **`PASS`** |
| `03_unified_f2_funnel_port8500.png` | `F2. Phễu chuyển đổi` | `3` biểu đồ Plotly | `0` | `1440 / 1440` (`0` tràn ngang) | **`PASS`** |
| `04_unified_f3_returns_port8500.png` | `F3. Trả hàng` | `5` biểu đồ Plotly | `0` | `1440 / 1440` (`0` tràn ngang) | **`PASS`** |
| `05_unified_g_assistant_port8500.png` | `G. AI Growth Assistant` | `0` *(6 khối điều hành + bảng số)* | `0` | `1440 / 1440` (`0` tràn ngang) | **`PASS`** |

---

## 5. Tuân thủ Ràng buộc Quản trị Dữ liệu & Minh bạch Kiểm thử Người dùng

1. **Ràng buộc KPI & Dữ liệu bắt buộc:**
   - `KPI-08B` (*Item Return Rate theo sản phẩm*) = **`BLOCKED`** (thiếu `returns.return_qty`).
   - `KPI-21` (*True Profit / Margin ROAS*) = **`BLOCKED`** (thiếu giá vốn `COGS` và chi phí vận hành).
   - `KPI-08C` (*Return Record Rate theo ngành hàng*) = **`PROXY`** (tuân thủ `CR-05 Pre-Aggregation Contract`, `0` fan-out).
   - `KPI-20` (*KOL/KOC Spillover*) & `Q8` (*Mô phỏng ngân sách*) = **`CONDITIONAL`**.
   - `33` dòng `spend_vnd IS NULL` được giữ nguyên, kèm chế độ đối chiếu độ nhạy `Exclude` vs `Zero-fill`; tuyệt đối không tự điền giá trị vào dữ liệu gốc.
   - `orders.total_validated` hiển thị đầy đủ disclaimer ở tất cả các trang: *đây là cột kiểm chứng công thức số học từ `CR-06`, KHÔNG phải doanh thu thực thu đã xác minh kế toán*.
2. **Công bố trung thực về Kiểm thử Người dùng Ngoài nhóm (10 phút):**
   - Hồ sơ `Unified_App/UNIFIED_ARCHITECTURE_AND_UX_STUDY.md` đã xây dựng đầy đủ phỏng vấn giả lập theo Persona cho cả 5 trang, sơ đồ bố cục màn hình, phân tích 4 điểm gây khó hiểu đã khắc phục trên giao diện và **kịch bản kiểm thử 10 phút với người ngoài nhóm**.
   - Trạng thái thực thi kiểm thử người thật bên ngoài được ghi nhận trung thực là **`PROTOCOL_READY — NOT_YET_CONDUCTED_BY_EXTERNAL_PARTICIPANT`** (không tự nhận đã có người ngoài nhóm thực hiện khi chưa diễn ra).
