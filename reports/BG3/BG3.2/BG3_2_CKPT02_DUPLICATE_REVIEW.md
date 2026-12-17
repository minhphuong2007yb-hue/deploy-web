# BG3.2 – CKPT-02: BÁO CÁO RÀ SOÁT TRÙNG LẶP KHÓA CHÍNH (DUPLICATE REVIEW)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Checkpoint:** `CKPT-02 – Duplicate Review (CR-01, CR-02, CR-03)`  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026 15:21 (UTC+7)`  
**Baseline đầu vào đã phê duyệt:**
- `BG3.1 v1.0 APPROVED` (`USER – HITL`, `16/12/2026 14:59`)
- `BG3.2 Phase 0–1 AUTO_SAFE APPROVED` (`Run ID: BG3_2_P0_P1_20261216_150808`, `USER – HITL`, `16/12/2026 15:13`)  

**Phạm vi thực thi:** **CHỈ PHÂN TÍCH (READ-ONLY)** — **CHƯA** trích tách, **CHƯA** xóa/deduplicate bản ghi, **CHƯA** tạo dữ liệu Quarantine thực tế tại `data/quarantine/`, **KHÔNG** sửa đổi working copy Phase 0–1, CSV nguồn hay bất kỳ baseline `APPROVED` nào.  
**Trạng thái hiện tại:** **`READY_FOR_HUMAN_REVIEW`** *(dừng tại `CKPT-02` chờ quyết định HITL của Người dùng)*

---

## 1. Tóm tắt Điều hành (Executive Summary)

Phân tích độc lập bằng Python trên `3` bảng working copy Phase 0–1 (`sessions.parquet`, `events.parquet`, `orders.parquet`) xác nhận **100% số lượng trùng lặp khớp với kiểm toán BG2 (B2.1/B2.2)** và phát hiện thêm bằng chứng vị trí vật lý quan trọng trên `source_row_id`:

| Bảng | Quy tắc / QT | Khóa kiểm tra | Tổng dòng Phase 1 | Khóa duy nhất | Số nhóm trùng | Tổng dòng trong nhóm | Số dòng dư | Exact Full-Row Dup | Trùng khóa khác nội dung | Dòng dư nằm ở khối đuôi (`> distinct`) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`sessions`** | `CR-01` / `QT-01` | `session_id` | `1,977,412` | `1,973,412` | `4,000` | `8,000` | **`4,000`** | **`4,000` (100%)** | **`0`** | `4,000 / 4,000` (`100%`) |
| **`events`** | `CR-02` / `QT-02` | `event_id` | `2,309,330` | `2,303,330` | `6,000` | `12,000` | **`6,000`** | **`6,000` (100%)** | **`0`** | `6,000 / 6,000` (`100%`) |
| **`orders`** | `CR-03` / `QT-03` | `order_id` | `65,315` | `65,165` | `150` | `300` | **`150`** | **`150` (100%)** | **`0`** | `150 / 150` (`100%`) |
| **Tổng cộng** | `CR-01..03` | `3` khóa PK | **`4,352,057`** | **`4,341,907`** | **`10,150`** | **`20,300`** | **`10,150`** | **`10,150` (100%)** | **`0`** | **`10,150 / 10,150` (`100%`)** |

**Điểm mấu chốt (Evidence):**
1. **Không có bất kỳ xung đột nội dung nào (`0 / 10.150` nhóm):** Cả `10.150` nhóm trùng lặp đều có kích thước đúng bằng **`2`** (`group_size == 2`) và khớp **`100%`** trên **toàn bộ cột gốc lẫn cột chuẩn hóa/dẫn xuất Phase 1** (`0` sai khác cột, `0` sai khác mã băm `SHA-256 original_row_hash`).
2. **Cấu trúc khối đuôi liên tục (`Contiguous Tail Block Evidence`):** Trên cả `3` bảng, **`100%`** bản ghi đầu tiên (`kept`) nằm trọn trong phần thân đầu `source_row_id ∈ [1 .. distinct_keys]`, còn **`100%`** bản ghi trùng dư nằm trọn trong khối đuôi liên tục ngay sau đó (`source_row_id ∈ [distinct_keys + 1 .. total_rows]`). *Lưu ý: Nguyên nhân hệ thống sinh ra khối đuôi này là `UNKNOWN / NEEDS_CONFIRMATION` (không suy diễn).*
3. **Không giao thoa với ngoại lệ `10×` và `2026-01-01`:** Trong `150` dòng `orders` trùng dư, có **`0`** đơn lỗi `10×` và **`0`** đơn ngày `2026-01-01` (`events`: `0` dòng dư ngày `2026-01-01`).

---

## 2. Phân tích Chi tiết Từng Bảng & Tác động Dữ liệu

### 2.1. `sessions` (`CR-01` → dự kiến `QT-01`)

- **Quy mô:** `1.977.412` dòng Phase 1 → `1.973.412` `session_id` duy nhất → `4.000` nhóm trùng (`8.000` dòng thuộc nhóm, `4.000` dòng dư; `100%` nhóm có `group_size = 2`).
- **Phân loại nội dung:** `4.000 / 4.000` là `EXACT_FULL_ROW_DUPLICATE` trên cả `10` cột gốc và `4` cột Phase 1 (`session_start_ts_std`, `is_minute_precision_only`, `session_date`, `traffic_channel_normalized`); `0` nhóm trùng khóa khác nội dung; `0` lỗi khớp `SHA-256`.
- **Phân tích vị trí dòng (`source_row_id`):**
  - Toàn bộ `4.000` bản ghi xuất hiện đầu tiên nằm trong `[583 .. 1.973.072]` ($\le 1.973.412$).
  - Toàn bộ `4.000` bản ghi trùng dư chiếm trọn khối đuôi liên tục **`[1.973.413 .. 1.977.412]`**.
  - Khoảng cách `source_row_id_gap`: Min `363`, Median `996.180`, Max `1.975.597`.
- **Cơ cấu `4.000` dòng dư:** `2.891` Mobile / `1.109` Desktop; `491` dòng `is_minute_precision_only = True`; `3.485` dòng `customer_id NULL`; `1.073` dòng `campaign_id NULL`.
- **Tác động khóa ngoại nếu KHÔNG xử lý:** Chặn `REL-FK-04` (`events → sessions`, gây fan-out **`+4.621`** dòng events, `707` shared M:N keys) và `REL-FK-05` (`orders → sessions`, gây fan-out **`+126`** dòng orders, `0` shared M:N keys).

### 2.2. `events` (`CR-02` → dự kiến `QT-02`)

- **Quy mô:** `2.309.330` dòng Phase 1 → `2.303.330` `event_id` duy nhất → `6.000` nhóm trùng (`12.000` dòng thuộc nhóm, `6.000` dòng dư; `100%` `group_size = 2`).
- **Phân loại nội dung:** `6.000 / 6.000` là `EXACT_FULL_ROW_DUPLICATE` trên cả `4` cột gốc và cột `event_date`; `0` nhóm khác nội dung; `0` lỗi khớp `SHA-256`.
- **Phân tích vị trí dòng (`source_row_id`):**
  - Toàn bộ `6.000` bản ghi đầu tiên nằm trong `[123 .. 2.303.310]` ($\le 2.303.330$).
  - Toàn bộ `6.000` bản ghi trùng dư chiếm trọn khối đuôi liên tục **`[2.303.331 .. 2.309.330]`**.
  - Khoảng cách `source_row_id_gap`: Min `966`, Median `1.158.830,5`, Max `2.307.194`.
- **Cơ cấu `6.000` dòng dư theo `event_name`:** `view_product = 4.168`, `add_to_cart = 894`, `begin_checkout = 523`, `payment_submitted = 255`, **`purchase = 160`** (giải thích chính xác chênh lệch `65.325` raw vs `65.165` purchase duy nhất và loại bỏ toàn bộ `818` phiên `> 5` sự kiện ở raw); `0` dòng dư ngày `2026-01-01`.
- **Lưu ý bảo toàn `CR-15`:** Trích tách `6.000` bản ghi trùng toàn dòng **không hề sửa hay đảo thứ tự** bất kỳ `event_ts` nào (`98.269` cặp đảo thứ tự thuộc `CR-15 BLOCKED` vẫn giữ nguyên 100%).

### 2.3. `orders` (`CR-03` → dự kiến `QT-03`)

- **Quy mô:** `65.315` dòng Phase 1 → `65.165` `order_id` duy nhất → `150` nhóm trùng (`300` dòng thuộc nhóm, `150` dòng dư; `100%` `group_size = 2`).
- **Phân loại nội dung:** `150 / 150` là `EXACT_FULL_ROW_DUPLICATE` trên cả `10` cột gốc và `2` cột Phase 1 (`order_date`, `freeship_eligible_value`); `0` nhóm khác nội dung; `0` lỗi khớp `SHA-256`.
- **Phân tích vị trí dòng (`source_row_id`):**
  - Toàn bộ `150` bản ghi đầu tiên nằm trong `[74 .. 64.740]` ($\le 65.165$).
  - Toàn bộ `150` bản ghi trùng dư chiếm trọn khối đuôi liên tục **`[65.166 .. 65.315]`**.
  - Khoảng cách `source_row_id_gap`: Min `445`, Median `37.187`, Max `65.212`.
- **Ảnh hưởng tài chính & trạng thái của `150` dòng dư (nếu để trùng trong báo cáo):**
  - Trạng thái: `138` đơn `Đã giao` + `12` đơn `Hủy`.
  - Tổng giá trị bị tính đúp nếu không khử trùng: `subtotal = 89.199.000 VNĐ`, `discount = 3.402.000 VNĐ`, `shipping_fee = 950.000 VNĐ`, `total = 86.747.000 VNĐ` (`89.199.000 - 3.402.000 + 950.000 = 86.747.000 VNĐ`).
  - Giao thoa ngoại lệ khác: **`0`** đơn lỗi `10×` (`CR-06`), **`0`** đơn ngày `2026-01-01` (`CR-07`).
- **Tác động khóa ngoại nếu KHÔNG xử lý:** Chặn `REL-FK-07` (`order_items → orders`, gây fan-out **`+272`** dòng order_items, `91` shared M:N keys) và `REL-FK-09` (`returns → orders`, gây fan-out **`+9`** dòng returns, `0` shared M:N keys). Đồng thời, `SUM(orders.subtotal)` chỉ khớp `100%` với `SUM(order_items.qty * unit_price) = 41.801.579.000 VNĐ` sau khi loại `150` dòng trùng này (B2.3.4).

---

## 3. Đề xuất Tiêu chí Giữ lại Bản ghi Có Bằng chứng (Retention Criterion)

- **Tiêu chí đề xuất (`MIN_SOURCE_ROW_ID_CONTENT_INVARIANT`):** Giữ lại bản ghi có **`source_row_id` nhỏ nhất** trong mỗi nhóm khóa trùng và chuyển bản ghi có `source_row_id` lớn hơn sang bảng cách ly `QT-01` / `QT-02` / `QT-03`.
- **Cơ sở bằng chứng định lượng (2 tầng):**
  1. **Bất biến nội dung (`Content-Invariant`):** Vì `10.150 / 10.150` nhóm (`100%`) trùng khớp tuyệt đối mọi cột gốc & dẫn xuất (`original_row_hash == kept_row_hash`, `0` xung đột cột), việc chọn bất kỳ bản sao nào trong cặp cũng cho ra tập dữ liệu nghiệp vụ y hệt nhau.
  2. **Nhất quán vị trí vật lý (`Contiguous Primary Body Preservation`):** Toàn bộ `10.150 / 10.150` bản ghi có `MIN(source_row_id)` nằm trọn trong thân đầu `1..distinct_keys` theo thứ tự tự nhiên của tệp gốc, còn toàn bộ `10.150` bản ghi dư nằm gọn ở khối đuôi bị nối thêm (`distinct_keys + 1 .. total_rows`).
- **Cam kết an toàn:** Nếu trong bất kỳ lượt chạy tương lai nào xuất hiện dù chỉ `1` nhóm có `hash_match_exact == False` (trùng khóa khác nội dung), pipeline **phải dừng tự động** và gắn nhãn `DO_NOT_AUTO_SELECT_NEEDS_HITL` (tuyệt đối không tự chọn).

---

## 4. Thiết kế Bản sao Quarantine (`QT-01`, `QT-02`, `QT-03`) & Sơ đồ Khôi phục (`Restore Mapping`)

*(Chỉ là bản thiết kế chờ `CKPT-02 APPROVED` — chưa ghi tệp vào `data/quarantine/`.)*

### 4.1. Danh mục 3 Tệp Quarantine Dự kiến

| Mã QT | Tệp dự kiến (khi `CKPT-02 APPROVED`) | Bảng nguồn | Số dòng dự kiến | Khối `source_row_id` cách ly | `reason_code` |
|---|---|---|---:|---|---|
| **QT-01** | `data/quarantine/QT01_sessions_exact_duplicates.parquet` (+ `.csv`) | `sessions` | `4,000` | `1,973,413 .. 1,977,412` | `EXACT_FULL_ROW_DUPLICATE` |
| **QT-02** | `data/quarantine/QT02_events_exact_duplicates.parquet` (+ `.csv`) | `events` | `6,000` | `2,303,331 .. 2,309,330` | `EXACT_FULL_ROW_DUPLICATE` |
| **QT-03** | `data/quarantine/QT03_orders_exact_duplicates.parquet` (+ `.csv`) | `orders` | `150` | `65,166 .. 65,315` | `EXACT_FULL_ROW_DUPLICATE` |

### 4.2. Lược đồ Bản sao Quarantine & Thuật toán Hash Chuẩn

Mỗi dòng trong `QT-01`, `QT-02`, `QT-03` kế thừa đầy đủ `16` trường audit trail của `BG3_1_QUARANTINE_SPEC.md` và bổ sung cụ thể:
- **`source_row_id`:** Số thứ tự dòng vật lý `1-based` trong CSV gốc (đã gắn tại Phase 0 `CR-13`).
- **`reason_code`:** `EXACT_FULL_ROW_DUPLICATE` (chỉ được áp dụng khi `original_row_hash == kept_row_hash`).
- **`original_row_hash`:** `SHA-256` trên chuỗi nối chuẩn hóa bằng ký tự phân tách `0x1F` (Unit Separator) của toàn bộ cột gốc theo đúng thứ tự schema (`<NULL>` cho giá trị thiếu; `%.6f` cho số thực), đã được tính sẵn cho toàn bộ `10.150` dòng trong [BG3_2_CKPT02_DUPLICATE_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REGISTER.csv).
- **`restore_mapping`:** Mỗi dòng cách ly lưu tường minh cặp ánh xạ `(quarantine_source_row_id, kept_source_row_id, key_value, original_row_hash, source_file_sha256)` theo công thức khôi phục tất định:
  ```text
  RESTORED(table) = SORT_BY(source_row_id ASC) [
      CLEANED_PHASE2(table)[raw_cols + source_row_id]
      UNION ALL
      QUARANTINE(QT-0x)[raw_cols + source_row_id]
  ]
  ```
- **Điều kiện nghiệm thu khôi phục (100% Reversible):**
  - `COUNT(RESTORED) == COUNT(PHASE1) == COUNT(RAW_CSV)` (`1.977.412` / `2.309.330` / `65.315`).
  - `HASH_BY_ROW(RESTORED[raw_cols]) == HASH_BY_ROW(RAW_CSV[raw_cols])` khớp từng dòng theo đúng thứ tự `source_row_id`.

---

## 5. Khuyến nghị Quyết định HITL cho `CKPT-02`

| Nội dung xin quyết định Người dùng tại `CKPT-02` | Trạng thái đề xuất | Ghi chú kiểm soát |
|---|---|---|
| Phê duyệt triển khai **BG3.2 Phase 2 (`CR-01`, `CR-02`, `CR-03`)**: trích tách `4.000` sessions + `6.000` events + `150` orders exact duplicates sang `QT-01..QT-03` theo tiêu chí `MIN(source_row_id)` | **Đề xuất `APPROVE` cho Phase 2** *(chờ quyết định `USER – HITL`)* | `100%` exact duplicate (`0` xung đột nội dung), `100%` nằm khối đuôi liên tục, khôi phục được `100%`; mở khóa `4/12` FK logic (`REL-FK-04`, `05`, `07`, `09`) và loại `89,20 triệu VNĐ` subtotal trùng đúp. |
| Phạm vi ngoại lệ KHÔNG thay đổi dù `CKPT-02` được duyệt | **GIỮ NGUYÊN `LOCKED` / `BLOCKED`** | `CR-04..07` (`order_items`, `orders.total 10×`, biên `2026`/`2025-12-31`) vẫn chờ `CKPT-03`/`CKPT-04`; `CR-15..22` (`event_ts`, `spend_vnd NULL`, `returns`) giữ nguyên `BLOCKED`. |

---

## 6. Hồ sơ Liên quan

- Sổ đăng ký đầy đủ `10.150` dòng trùng lặp (kèm `original_row_hash` & `restore_mapping`): [BG3_2_CKPT02_DUPLICATE_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REGISTER.csv)
- Báo cáo kiểm chứng độc lập bằng Python: [BG3_2_CKPT02_VALIDATION_REPORT.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT02_VALIDATION_REPORT.md)
- Nhật ký thực thi & kiểm chứng: [BG3_2_ckpt02_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt02_execution_log.txt) | [BG3_2_ckpt02_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt02_validation_log.txt)

**TRẠNG THÁI CUỐI:** **`CKPT-02 Duplicate Review = READY_FOR_HUMAN_REVIEW`**.
