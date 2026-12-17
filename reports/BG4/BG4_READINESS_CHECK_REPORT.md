# BÁO CÁO RÀ SOÁT MỨC ĐỘ SẴN SÀNG CHO BG4 (BG4 READINESS CHECK)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục rà soát:** Hạng mục D – Advanced Analytics (`BG4`)  
**Thời điểm kiểm tra:** `16/12/2026 16:29 UTC+7`  
**Script kiểm chứng:** [BG4_readiness_check.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG4/BG4_readiness_check.py)  
**Log thực thi:** [BG4_readiness_check_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG4/BG4_readiness_check_log.txt)  
**Trạng thái hiện tại của `BG4`:** **`NOT_STARTED [LOCKED]`** *(Chỉ rà soát đầu vào; chưa thực hiện phân tích `BG4` và không tự mở khóa `BG4`)*

---

## 1. Kết quả Kiểm tra Kỹ thuật Đầu vào (Read-Only)

| Hạng mục kiểm tra | Kết quả thực tế | Trạng thái |
|---|---|---|
| **Working Dataset `data/cleaned/phase3_ckpt03/`** | Đủ `11` bảng chính + `2` bảng Pre-Agg (`13/13` khớp `output_sha256` 100%) | **`PASS`** |
| **Quarantine Mirrors `data/quarantine/` (`QT-01..06`)** | `12/12` tệp `.parquet` & `.csv` hiện diện đầy đủ | **`PASS`** |
| **Pre-Aggregation Contract (`CR-05`)** | [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md) tồn tại & khớp SHA-256 | **`PASS`** |
| **Biên thời gian `CR-07` (`2026-01-01`)** | `2` đơn (`DH0065164`, `DH0065165`) còn nguyên trong `orders.parquet`, sẵn sàng lọc ở tầng truy vấn | **`PASS`** |
| **KPI Dictionary (`BG1 v1.1`)** | Đọc đủ `23/23` KPI trong [BG1_KPI_dictionary_v1.1.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv) | **`PASS`** |
| **Cô lập thực thi `D_Advanced_Analytics/`** | `0` tệp phân tích `BG4` được sinh ra (chỉ có `README.md` khởi tạo khung) | **`PASS`** |

### Bảng Kiểm kê 13 Tệp Parquet Đầu vào Chính thức (`data/cleaned/phase3_ckpt03/`)

| Bảng / Tệp | Số dòng | Số cột | SHA-256 khớp Manifest |
|---|---:|---:|:---:|
| `sessions.parquet` | `1,973,412` | `16` | `True` |
| `events.parquet` | `2,303,330` | `7` | `True` |
| `orders.parquet` | `65,165` | `17` | `True` |
| `order_items.parquet` | `122,968` | `12` | `True` |
| `returns.parquet` | `5,845` | `11` | `True` |
| `customers.parquet` | `38,369` | `8` | `True` |
| `products.parquet` | `64` | `7` | `True` |
| `campaigns.parquet` | `56` | `8` | `True` |
| `ad_daily_spend.parquet` | `3,677` | `7` | `True` |
| `product_reviews.parquet` | `11,610` | `8` | `True` |
| `vn_calendar_2024_2025.parquet` | `731` | `21` | `True` |
| `order_items_preagg_by_sku_size.parquet` *(PreAgg)* | `122,637` | `8` | `True` |
| `returns_preagg_by_sku_size.parquet` *(PreAgg)* | `5,842` | `6` | `True` |

---

## 2. Phân loại KPI Có thể Tính vs. KPI Bị chặn (`23` KPI từ `BG1`)

Tham chiếu [BG1_KPI_validation_summary.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/A_Planning/v1.1.1/BG1_KPI_validation_summary.md):

### 2.1. Nhóm KPI Sẵn sàng Tính toán (`19` KPI `READY` với quy tắc kiểm soát)
- **Đo lường cơ bản & Chuyển đổi (`5` KPI):** `KPI-01` (Sessions), `KPI-02` (Unique Visitors), `KPI-03` (Session CVR — tử số `COUNT(DISTINCT orders.session_id)`), `KPI-04` (Orders — đơn `"Đã giao"` trong `2024–2025`), `KPI-16` (AOV & Giá trị xét Freeship `subtotal - discount >= 299.000 VNĐ`).
- **Doanh thu & Hoàn tiền (`4` KPI):** `KPI-05` (Net Revenue — dùng `total_validated` kèm disclaimer `145` đơn 10x), `KPI-06` (Gross Revenue), `KPI-07` (Refund Amount — lưu ý right-censoring 60 ngày), `KPI-08A` (Order Return Rate — lọc `order_ts <= 01/11/2025` khi so cohort).
- **Chi phí QC & Hiệu suất cần chạy độ nhạy (`3` KPI `SENSITIVITY REQUIRED`):** `KPI-09` (Ad Spend — giữ nguyên `33` dòng `spend_vnd = NULL`, chạy độ nhạy riêng; `14` chiến dịch Email không có spend), `KPI-10` (ROAS — tách khách mới/cũ, không đồng nhất với POAS/iROAS), `KPI-11` (Order CPA & New Customer CAC).
- **Cohort & Giá trị Khách hàng (`4` KPI):** `KPI-12` (New Customer — `37.252` khách theo đơn giao đầu tiên), `KPI-13` (Returning Customer), `KPI-14` (RPR 180d — `27.006` khách đủ 180d, gắn cờ `censored` cho `10.246` khách), `KPI-15` (Net Revenue LTV 180d — công bố song song chuẩn 180d `27.006` khách & `240-day observation proxy` `24.205` khách).
- **Phễu & Phân bổ (`3` KPI):** `KPI-17` (Funnel CVR), `KPI-18` (Funnel Drop-off Rate), `KPI-19` (Attributed Revenue — Last-click, Linear, Position-based).

### 2.2. Nhóm KPI Proxy & Điều kiện (`2` KPI)
- **`KPI-08C` (`READY — PROXY ONLY`):** Return Record Rate (tỷ lệ bản ghi trả hàng cấp dòng, dùng thay cho `KPI-08B` ở Q6; **không gọi là Unit Return Rate**).
- **`KPI-20` (`CONDITIONAL / QUASI-EXPERIMENTAL`):** Incremental Revenue (chỉ ước lượng bán thực nghiệm BSTS/Event Study cho Q4 KOL/KOC sạch & mô phỏng có kiểm tra identifiability ở Q8, kèm `95% CI`, không khẳng định nhân quả RCT).

### 2.3. Nhóm KPI Bị chặn Tuyệt đối (`2` KPI `BLOCKED`)
- **`KPI-08B` (`BLOCKED`):** Unit Return Rate — thiếu cột `return_qty` trong `returns`; cấm dùng `refund_amount / unit_price` để suy ra số chiếc.
- **`KPI-21` (`BLOCKED`):** Marketing Profit / POAS — thiếu `COGS`, `reverse_logistics_cost`, phí cổng thanh toán và chi phí Email.

---

## 3. Quy tắc Dữ liệu Bắt buộc khi Triển khai `BG4`

Mọi script trong `D_Advanced_Analytics/` khi được mở khóa phải tuân thủ nghiêm ngặt 7 quy tắc sau:
1. **Nguồn đọc duy nhất:** Đọc từ `data/cleaned/phase3_ckpt03/*.parquet` (tuyệt đối không sửa `data/raw/` hay baseline đã khóa).
2. **Lọc `CR-07` ở tầng truy vấn:** Áp dụng bộ lọc `2024-01-01 <= date <= 2025-12-31` để loại `2` đơn `2026-01-01` (`DH0065164`, `DH0065165`) tại truy vấn phân tích.
3. **Tuân thủ Hợp đồng `CR-05`:** Khi nối `returns` và `order_items`, bắt buộc sử dụng `order_items_preagg_by_sku_size.parquet` và `returns_preagg_by_sku_size.parquet` trên khóa `(order_id, sku, size_normalized)`.
4. **Quy tắc `CR-06` (`total_validated`):** Dùng `total_validated` cho tính toán doanh thu chuẩn hóa, luôn đính kèm disclaimer đây là giá trị tính toán công thức (không phải xác minh thực thu cổng thanh toán/COD).
5. **Quy tắc `CR-15..CR-22` (`BLOCKED`):** Giữ nguyên `33` `spend_vnd = NULL` (chỉ chạy sensitivity riêng), không sửa thứ tự `98.269` cặp `event_ts` đảo thứ tự (`CR-16`: phân biệt Presence Funnel vs Strict Chronological Funnel), giữ nguyên `86,25%` `sessions.customer_id = NULL`, không tự điền `return_qty`/`COGS`.
6. **Chính sách Đổi trả & Censoring:** Tách `37.252` khách có đơn giao thành công (`1.117` khách không có đơn giao), gắn cờ `censored` cho `10.246` khách sau `04/07/2025` (180d) và `13.047` khách sau `05/05/2025` (240d proxy).
7. **Tuân thủ 6 Guardrails `Q3`:** Xem [Q3_claims_reference.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/A_Planning/v1.1.1/Q3_claims_reference.md).

---

## 4. Mức độ Sẵn sàng Câu hỏi Kinh doanh (`Q1–Q8` & `ST-01..ST-07`)

| Nhóm Câu hỏi / Sản phẩm `BG4` | Phạm vi phân tích | Trạng thái Sẵn sàng Dữ liệu | Ghi chú / Điều kiện ràng buộc |
|---|---|---|---|
| **Attribution (`Q2`, `ST-01`)** | Last-click vs Linear & Position-based; Khách mới vs Khách cũ | `READY` | `sessions` + `orders` + `returns` + `campaigns`; thiếu view-through & `86,25%` `customer_id = NULL` ở phiên (dùng `visitor_id` stitching có ghi nhận giới hạn). |
| **KOL/KOC Impact (`Q4`, `ST-02`)** | Event Study / BSTS có độ trễ $t_0..t_{14}$ trên tagged & untagged traffic | `READY` | `CP021–CP042` + `vn_calendar_2024_2025`; tách nhóm KOL sạch vs trùng Siêu sale (`CP031`, `CP033`, `CP041`). |
| **Funnel Analysis (`Q5`, `ST-03`)** | 5 bước `view_product → purchase` theo `device × site_version × time` | `READY` | Tách song song Presence Funnel và Strict Chronological Funnel (`CR-16` bất biến). |
| **Return Classification (`Q6`, `ST-04`)** | 7 nhãn MECE, 300 Gold Standard (`150` Dev / `150` Locked Eval), Cohen's Kappa $\ge 0,80$, Macro-F1 $\ge 0,80$, DiD `v2 vs v1` | `READY` *(dùng `KPI-08C` Proxy)* | `returns` (`5.845` dòng `reason_text`) + `products`; `KPI-08B` bị chặn nên dùng `KPI-08C` Proxy & `KPI-08A`. |
| **Cohort / LTV & Freeship (`Q7`, `ST-05`, `ST-06`)** | RPR 180d, Net Revenue LTV 180d & 240d proxy, Kaplan-Meier, Bunching `299.000đ` | `READY` | Kiểm soát censoring và chỉ phân tích bunching mô tả trên `subtotal - discount` (phi nhân quả). |
| **Xu hướng & Mô phỏng Ngân sách (`Q1`, `Q8`, `ST-07`)** | Chuyển giao kết quả `BG4` sang `BG5` cho mô phỏng Q1/Q8 & định hướng `ST-07` | `READY` | `BG4` tập trung vào các mô hình nâng cao (Attribution, KOL/KOC, Funnel, Return AI Classification); `Q1–Q8` hoàn chỉnh tổng hợp tại `BG5`. |

---

## 5. Kết luận Gate Readiness

- **Khía cạnh kỹ thuật dữ liệu:** **`READY`** (`13/13` Parquet khớp SHA-256, `12/12` Quarantine files, `CR-05` Contract sẵn sàng).
- **Khía cạnh quản trị (Stage-Gate):** **`BG4 = NOT_STARTED [LOCKED]`**. Còn chờ:
  1. Quyết định xử lý **`AUD-07`** (rà soát & phê duyệt `BG1` và `B1–B2.4` từ `READY_FOR_REVIEW` sang `APPROVED`).
  2. Lệnh phê duyệt mở khóa triển khai **`BG4`** chính thức từ Người dùng (`USER – HITL`).
