# BG3.1 – ĐẶC TẢ CÁCH LY DỮ LIỆU (QUARANTINE SPECIFICATION)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Nhiệm vụ:** `BG3.1 – Cleaning Rules & Quarantine Specification`  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026`  
**Cơ sở đầu vào đã phê duyệt:** `B2.5 v1.1.1 (APPROVED)`, `B2.6 v1.0 (APPROVED)`, `BG2_FINAL_AUDIT_REPORT.md` (`CONDITIONAL GO -> BG3.1`)  
**Trạng thái hiện tại:** **`APPROVED` (`USER – HITL`, `16/12/2026 14:59 UTC+7`)** *(khóa baseline `BG3.1 v1.0`; chấp thuận thiết kế `7` nhóm `QT-01`–`QT-07`, KHÔNG cho phép xóa/loại bản ghi khỏi dữ liệu chính khi chưa có quyết định HITL riêng; KHÔNG coi là phê duyệt `BG3.2`)*  
**Phạm vi thực thi:** **CHỈ THIẾT KẾ ĐẶC TẢ** — chưa tạo bất kỳ tệp nào trong `data/quarantine/` hay `data/cleaned/`; chưa sửa `10` CSV nguồn; chưa triển khai `BG3.2`.  

---

## 1. Nguyên tắc Cốt lõi của Cơ chế Cách ly (Quarantine Design Principles)

1. **Không phá hủy dữ liệu nguồn (Non-Destructive Guarantee):** `10` tệp CSV gốc luôn ở chế độ chỉ đọc (`read-only`). Mọi quy trình BG3.2 (khi được mở khóa) chỉ đọc từ dữ liệu gốc và ghi sản phẩm sang `data/cleaned/` và `data/quarantine/`.
2. **Bảo toàn 100% số dòng cân đối (Zero Silent Row Loss):** Với mọi bảng $T$, phương trình kiểm toán bắt buộc phải thỏa mãn:
   $$\text{Raw Rows}(T) = \text{Cleaned Rows}(T) + \text{Extracted Quarantine Rows}(T)$$
   (Đối với chế độ `FLAG_AND_MIRROR_NO_DELETE`, $\text{Extracted Quarantine Rows}(T) = 0$ vì toàn bộ bản ghi vẫn ở lại bảng chính và chỉ sao chép phản chiếu vào bảng cách ly để giám sát/duyệt IT).
3. **Truy vết đến từng dòng vật lý (`source_row_id`):** Mọi bản ghi cách ly phải lưu `source_row_id` (chỉ số dòng `1-based` trong CSV gốc, không tính dòng tiêu đề) kèm `source_file_sha256` để tái lập và khôi phục chính xác 100%.
4. **Phân tách rạch ròi 2 chế độ cách ly:**
   - **Chế độ A – `EXTRACT_DUPLICATE_TO_QUARANTINE`:** Chỉ áp dụng cho bản ghi trùng lặp **hoàn toàn 100% tất cả các cột** (`0` xung đột nội dung) trên `sessions`, `events`, `orders` (`QT-01`, `QT-02`, `QT-03`) và **CHỈ kích hoạt sau khi có phê duyệt HITL `CKPT-02`**. Bản ghi đầu tiên có `source_row_id` nhỏ nhất được giữ lại; các bản ghi trùng dư chuyển sang bảng cách ly.
   - **Chế độ B – `FLAG_AND_MIRROR_NO_DELETE`:** Bắt buộc áp dụng cho mọi ngoại lệ có rủi ro tài chính, khóa ghép M:N hoặc biên thời gian (`QT-04`, `QT-05`, `QT-06`, `QT-07`). **Tuyệt đối không xóa bản ghi khỏi bảng chính**; chỉ gắn cờ kiểm toán trên bảng staging và sao chép bản ghi sang bảng cách ly để Con người/IT rà soát và ra quyết định.

---

## 2. Cấu trúc Chuẩn của Bảng Cách ly & Dấu vết Kiểm toán (Audit Trail Schema)

Mỗi bảng cách ly `QT-01` đến `QT-07` (và bộ bảo vệ `QT-PARSE-ERR`) tại `data/quarantine/` khi triển khai ở BG3.2 phải chứa đủ **16 cột siêu dữ liệu kiểm toán chuẩn** nối liền với **100% các cột dữ liệu gốc** của bảng nguồn:

| # | Tên cột siêu dữ liệu | Kiểu logic | Bắt buộc | Mục đích kiểm toán & khôi phục |
|---:|---|---|---|---|
| 1 | `quarantine_record_id` | `VARCHAR(36)` | `NOT NULL` | Mã định danh duy nhất của dòng cách ly (`<QT_ID>-<seq>`). |
| 2 | `quarantine_table_id` | `VARCHAR(16)` | `NOT NULL` | Mã bảng cách ly (`QT-01` .. `QT-07`, `QT-PARSE-ERR`). |
| 3 | `rule_id` | `VARCHAR(10)` | `NOT NULL` | Mã quy tắc trong `BG3_1_CLEANING_RULES_REGISTER.csv` (`CR-01` .. `CR-07`). |
| 4 | `source_table` | `VARCHAR(40)` | `NOT NULL` | Tên bảng CSV gốc (`sessions`, `events`, `orders`, `order_items`, `returns`, `customers`, `product_reviews`). |
| 5 | `source_file_sha256` | `CHAR(64)` | `NOT NULL` | Mã băm SHA-256 tệp CSV gốc tại thời điểm đọc (chứng minh bất biến nguồn). |
| 6 | `source_row_id` | `BIGINT` | `NOT NULL` | Chỉ số dòng gốc `1-based` trong CSV (khóa truy vết vật lý bắt buộc để khôi phục). |
| 7 | `entity_key_value` | `VARCHAR(100)` | `NOT NULL` | Giá trị khóa chính/khóa ghép của bản ghi (VD: `SS00000583`, `DH0004901|CM002|M`). |
| 8 | `quarantine_mode` | `VARCHAR(35)` | `NOT NULL` | `EXTRACT_DUPLICATE_TO_QUARANTINE` hoặc `FLAG_AND_MIRROR_NO_DELETE`. |
| 9 | `quarantine_reason_code` | `VARCHAR(50)` | `NOT NULL` | Mã lý do chuẩn hóa (VD: `EXACT_FULL_ROW_DUPLICATE`, `ORDER_TOTAL_10X_ANOMALY`). |
| 10 | `quarantine_reason_detail` | `TEXT` | `NOT NULL` | Mô tả định lượng chi tiết (VD: tổng chênh lệch, mã nhóm trùng, `kept_source_row_id`). |
| 11 | `quarantined_at_utc7` | `TIMESTAMP` | `NOT NULL` | Thời điểm tạo dòng cách ly theo ISO-8601 (`UTC+7`). |
| 12 | `pipeline_run_id` | `VARCHAR(40)` | `NOT NULL` | Mã định danh lượt chạy BG3.2 để đối chiếu log thực thi. |
| 13 | `restorable_flag` | `BOOLEAN` | `NOT NULL` | Luôn = `True` (mọi dòng cách ly đều phải khôi phục được về bảng gốc). |
| 14 | `restore_instruction` | `TEXT` | `NOT NULL` | Quy tắc tái hợp nhất/hủy cờ theo `(source_table, source_row_id)`. |
| 15 | `hitl_resolution_status` | `VARCHAR(30)` | `NOT NULL` | Khởi tạo `PENDING_HITL`; sau duyệt chuyển `APPROVED_KEEP_QUARANTINED` / `APPROVED_RESTORE` / `APPROVED_DERIVED_OVERRIDE`. |
| 16 | `hitl_decision_ref` | `VARCHAR(80)` | `NULLABLE` | Mã phiên nhật ký `BG10` (`LOG-XX`) và thời điểm Người dùng/IT phê duyệt. |
| 17+ | `raw_*` *(100% cột gốc)* | Như CSV gốc | Theo nguồn | Lưu nguyên văn toàn bộ cột của bản ghi gốc (không làm tròn, không chuẩn hóa chữ hoa/thường). |

---

## 3. Danh mục Chi tiết 7 Bảng Cách ly (`QT-01` – `QT-07`) & Bộ Bảo vệ Lỗi Parse

| Mã QT | Tệp dự kiến tại `data/quarantine/` (BG3.2) | Quy tắc (`CR`) | Bảng nguồn | Chế độ cách ly | Điều kiện kích hoạt cách ly | Quy mô BG2 đã kiểm chứng | Checkpoint HITL bắt buộc |
|---|---|---|---|---|---|---|---|
| **QT-01** | `QT01_sessions_exact_duplicates.csv` | `CR-01` | `sessions` | `EXTRACT_DUPLICATE_TO_QUARANTINE` | Trùng `session_id` và khớp 100% cả 10 cột (`row_number() OVER (PARTITION BY session_id ORDER BY source_row_id) > 1`). | `4.000` dòng dư (`4.000` nhóm, `0` xung đột nội dung). | `CKPT-02` |
| **QT-02** | `QT02_events_exact_duplicates.csv` | `CR-02` | `events` | `EXTRACT_DUPLICATE_TO_QUARANTINE` | Trùng `event_id` và khớp 100% cả 4 cột (`row_number() OVER (PARTITION BY event_id ORDER BY source_row_id) > 1`). | `6.000` dòng dư (`6.000` nhóm, `0` xung đột nội dung). | `CKPT-02` |
| **QT-03** | `QT03_orders_exact_duplicates.csv` | `CR-03` | `orders` | `EXTRACT_DUPLICATE_TO_QUARANTINE` | Trùng `order_id` và khớp 100% cả 10 cột (`row_number() OVER (PARTITION BY order_id ORDER BY source_row_id) > 1`). | `150` dòng dư (`150` nhóm, `0` xung đột nội dung). | `CKPT-02` |
| **QT-04** | `QT04_order_items_dup_and_qty_conflicts.csv` | `CR-04` | `order_items` | **`FLAG_AND_MIRROR_NO_DELETE`** | Nhóm `(order_id, sku, UPPER(TRIM(size)))` có `COUNT(*) > 1`: gồm (a) `241` nhóm (`242` dòng dư / `240` đơn) trùng hoàn toàn 5 cột; (b) `88` nhóm raw / `89` nhóm `UPPER(size)` khác `qty`. **KHÔNG XÓA DÒNG.** | `659` dòng raw / `661` dòng theo `UPPER(size)` (rủi ro lệch `76.860.000 VNĐ` nếu xóa). | `CKPT-03` |
| **QT-05** | `QT05_returns_order_items_m2n_keys.csv` | `CR-05` | `order_items`, `returns` | **`FLAG_AND_MIRROR_NO_DELETE`** | Tổ hợp `(order_id, sku, UPPER(TRIM(size)))` có `COUNT(*) > 1` đồng thời ở cả `order_items` và `returns` (`3` khóa chung: `DH0004901/CM002/M`, `DH0042982/CM036/M`, `DH0052484/CM030/L`). | `3` khóa M:N chung (gây `+23` dòng fan-out nếu JOIN trực tiếp). | `CKPT-03` |
| **QT-06** | `QT06_orders_total_10x_anomalies.csv` | `CR-06` | `orders` | **`FLAG_AND_MIRROR_NO_DELETE`** | `orders.total != (subtotal - discount + shipping_fee)` và `orders.total == 10 * (subtotal - discount + shipping_fee)`. **KHÔNG SỬA `orders.total` GỐC.** | `145` đơn duy nhất (`137` Đã giao + `8` Hủy; lệch `+854.253.000 VNĐ`). | `CKPT-03` |
| **QT-07** | `QT07_temporal_oos_and_eoy_clusters.csv` | `CR-07` | `orders`, `events`, `customers`, `returns`, `product_reviews` | **`FLAG_AND_MIRROR_NO_DELETE`** | (a) Ngày `> 2025-12-31` (`is_out_of_scope_2026`); (b) Ngày `== 2025-12-31` trên `returns.return_date` (`156` dòng, gồm `15/15` lag=0) và `product_reviews.review_date` (`354` dòng) (`is_eoy_20251231_cluster`). | `8` dòng `2026-01-01` (`2` đơn, `5` events, `1` khách) + `510` dòng cụm `2025-12-31`. | `CKPT-04` |
| **QT-PARSE-ERR** *(Safeguard)* | `QT00_unexpected_parse_errors.csv` | `CR-08`, `CR-13` | `ALL_10_RAW_TABLES` | `FAIL_FAST_HALT` | Bất kỳ dòng nào lỗi parse ngày/số/schema so với kết quả `0` lỗi của B1. | Dự kiến **`0`** dòng (nếu `> 0`, dừng toàn bộ pipeline BG3.2 ngay lập tức). | `CKPT-01` |

---

## 4. Quy trình Khôi phục (Reversibility & Recovery Procedure)

1. **Khôi phục cho Chế độ A (`QT-01`, `QT-02`, `QT-03`):**
   - Vì mỗi dòng trong `QT-01..03` lưu đầy đủ `source_row_id` và `100%` cột nguyên bản `raw_*`, việc khôi phục hoàn toàn về bảng gốc được thực hiện tất định bằng phép hợp (`UNION ALL`) giữa bảng staging/cleaned và bảng `QT-0x` (chọn đúng các cột `raw_*`), sắp xếp lại theo `source_row_id ASC`.
   - Kiểm chứng sau khôi phục: `COUNT(*)` và `SHA-256` tổng dòng phải khớp `100%` với CSV gốc (`1.977.412` sessions; `2.309.330` events; `65.315` orders).
2. **Khôi phục cho Chế độ B (`QT-04`, `QT-05`, `QT-06`, `QT-07`):**
   - Toàn bộ bản ghi vẫn nằm nguyên vẹn trong bảng chính (không bị xóa hay ghi đè giá trị thô). Để hoàn tác, chỉ cần bỏ cột cờ kiểm toán (`is_*`) hoặc đặt `hitl_resolution_status = APPROVED_RESTORE` mà không cần di chuyển lại dòng dữ liệu.
3. **Nhật ký kiểm toán vòng đời (`data/quarantine/BG3_quarantine_manifest.csv` — dự kiến tạo ở BG3.2):**
   - Mỗi lần chạy BG3.2 bắt buộc xuất tệp tổng hợp ghi nhận: `pipeline_run_id`, `quarantine_table_id`, `row_count`, `affected_financial_vnd` (nếu có), `source_file_sha256`, `quarantine_file_sha256`, và xác nhận phương trình cân đối dòng `raw == cleaned + extracted_quarantine`.

---

## 5. Danh mục Ngoại lệ `BLOCKED` KHÔNG Đưa vào Cách ly Xóa Bỏ (In-Place Preservation)

Nhằm ngăn ngừa sai lệch thống kê hoặc tự ý suy diễn dữ liệu khi thiếu cơ sở nghiệp vụ/IT, các ngoại lệ thuộc nhóm **`BLOCKED` (`CR-15`–`CR-22`)** được **giữ nguyên tại chỗ** trong dữ liệu (không xóa, không điền giá trị giả, không chuyển rời khỏi bảng chính):

| Mã quy tắc | Đối tượng `BLOCKED` | Lý do KHÔNG cách ly tách rời & Quy tắc bảo toàn |
|---|---|---|
| **`CR-15`** | `events.event_ts` (`98.269` cặp đảo thứ tự) | Nếu tách/xóa các sự kiện đảo thứ tự sẽ làm mất `-74,01%` phiên purchase (`65.165` → `16.939`); bắt buộc giữ nguyên `event_ts` gốc + gắn cờ cấp phiên. |
| **`CR-16`** | `ad_daily_spend.spend_vnd NULL` (`33` dòng) | Không điền `0`, không nội suy, không xóa dòng (vì có `13.110` clicks & `11.074` sessions thực); giữ nguyên `NULL` + cờ `is_spend_vnd_null` cho phân tích độ nhạy. |
| **`CR-17`, `CR-18`** | `returns.return_qty` (thiếu) & `refund_amount` | Không chế tạo `return_qty` bằng `refund_amount / unit_price` và không sửa `refund_amount`; giữ `KPI-08B = BLOCKED`. |
| **`CR-19`** | Thiếu `events.order_id` & `orders.delivery_date` | Khoảng trống schema gốc; không tạo khóa/ngày giả. |
| **`CR-20`** | `sessions.customer_id NULL` (`4.863` khách) & `514` cặp phiên chồng lấn | Chưa có xác nhận IT về cơ chế hệ thống; không backfill và không tự gộp phiên. |
| **`CR-21`, `CR-22`** | `14` chiến dịch Email thiếu spend, `272` ngày KOL, và `4` thuộc tính snapshot (`site_version`, `size_chart_version`, `first_order_date`, `email_subscribed`) | Thiếu dữ liệu nguồn hoặc thiếu bảng lịch sử SCD2; giữ nguyên dữ liệu gốc và xử lý bằng phương pháp phân tích tại BG4/BG5. |
