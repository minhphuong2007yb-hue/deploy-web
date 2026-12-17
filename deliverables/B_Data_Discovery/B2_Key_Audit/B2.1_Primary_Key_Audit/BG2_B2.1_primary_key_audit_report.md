# BÁO CÁO B2.1 – PRIMARY KEY AUDIT (KIỂM TRA KHÓA CHÍNH 10 BẢNG CSV GỐC)
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Data Discovery (`BG2` / Nhiệm vụ `B2.1`)  
**Vai trò thực hiện:** Senior Data Engineer & Database Quality Auditor  
**Ngày thực hiện:** `15/12/2026` | **Phạm vi dữ liệu:** `01/01/2024 – 31/12/2025`  
**Script tái lập:** [scripts/BG2/B2.1_primary_key_audit.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.1_primary_key_audit.py)  
**Execution Log:** [logs/BG2/B2.1_primary_key_audit_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.1_primary_key_audit_log.txt)  
**Trạng thái hiện tại:** `B2.1 = READY_FOR_REVIEW` *(Không tự phê duyệt BG2; chưa chạy B2.2 hay các nhiệm vụ tiếp theo)*  

---

## 1. Mục tiêu, Phạm vi và Nguyên tắc Kiểm chứng

Nhiệm vụ **B2.1 – Primary Key Audit** kiểm định chính thức các khóa chính ứng viên (đơn cột và khóa ghép) trên toàn bộ **10 tệp CSV gốc** dựa trên 7 tiêu chí định lượng: tính duy nhất (Uniqueness), tính đầy đủ (Completeness), tỷ lệ NULL, số dòng khóa trùng, số nhóm khóa trùng, phân tách trùng hoàn toàn vs. trùng khác nội dung, và khả năng dùng làm Primary Key.

**Tuân thủ nguyên tắc kiểm toán:**
- **Chỉ đọc 10 CSV gốc (Read-only):** Không xóa, không sửa, không ghi đè bất kỳ bản ghi hay tệp gốc nào; mọi thao tác chuẩn hóa `UPPER(size)` cho `order_items` chỉ tồn tại tạm thời trong bộ nhớ.
- **Đơn bảng thuần túy (No Joins):** Không nối bảng ở B2.1 (kiểm tra khóa ngoại & đối chiếu liên bảng thuộc phạm vi B2.2).
- **Đối chiếu 2 tầng độc lập:** Toàn bộ 10 bảng đã được đối chiếu khớp **100%** tổng dòng với kết quả **B1** (`4.534.646` dòng) và khớp **100%** với kiểm chứng độc lập bằng `csv.reader` + `collections.Counter` (chạy xong trong `20,39` giây, `0` lỗi).
- **Phân tách rõ 3 tầng trạng thái khóa:** (1) Kết luận khóa chính trực tiếp trên dữ liệu gốc; (2) Khả năng sử dụng sau khi xử lý ngoại lệ ở BG3; (3) Khóa chưa đủ điều kiện xác nhận cần điều tra thêm.

---

## 2. Bảng Tổng hợp Kết quả Kiểm định Khóa chính 10 Bảng (Trích từ `BG2_B2.1_primary_key_summary.csv`)

| STT | Bảng | Khóa ứng viên | Tổng dòng (= B1) | Khóa duy nhất | NULL (%) | Dòng trùng dư | Nhóm trùng (Trùng toàn dòng / Khác nội dung) | Tỷ lệ Uniqueness (%) | Kiểm chứng độc lập | Kết luận trên dữ liệu gốc | Trạng thái sau xử lý ngoại lệ |
|---:|---|---|---:|---:|---:|---:|---|---:|:---:|---|---|
| 1 | `campaigns` | `campaign_id` | `56` | `56` | `0 (0%)` | `0` | `0 (0 / 0)` | `100,000000%` | `True` | **`VALID_PRIMARY_KEY`** | Dùng trực tiếp làm Primary Key |
| 2 | `ad_daily_spend` | `date + campaign_id` | `3.677` | `3.677` | `0 (0%)` | `0` | `0 (0 / 0)` | `100,000000%` | `True` | **`COMPOSITE_KEY_CANDIDATE`** | Khóa ghép hợp lệ trên dữ liệu gốc; xác minh FK `campaign_id` ở B2.2 |
| 3 | `sessions` | `session_id` | `1.977.412` | `1.973.412` | `0 (0%)` | **`4.000`** | **`4.000 (4.000 / 0)`** | `99,797715%` | `True` | **`INVALID_PRIMARY_KEY`** | **`CANDIDATE_KEY`** sau khi khử `4.000` dòng trùng hoàn toàn ở BG3 |
| 4 | `events` | `event_id` | `2.309.330` | `2.303.330` | `0 (0%)` | **`6.000`** | **`6.000 (6.000 / 0)`** | `99,740184%` | `True` | **`INVALID_PRIMARY_KEY`** | **`CANDIDATE_KEY`** sau khi khử `6.000` dòng trùng hoàn toàn ở BG3 |
| 5 | `orders` | `order_id` | `65.315` | `65.165` | `0 (0%)` | **`150`** | **`150 (150 / 0)`** | `99,770344%` | `True` | **`INVALID_PRIMARY_KEY`** | **`CANDIDATE_KEY`** sau khi khử `150` dòng trùng hoàn toàn ở BG3 |
| 6 | `order_items` | `order_id + sku + size` | `122.968` | `122.638` | `0 (0%)` | **`330`** | **`329 (241 / 88)`** | `99,731637%` | `True` | **`NEEDS_INVESTIGATION`** | **UNCONFIRMED** (Chưa đủ điều kiện xác nhận PK; cần B2.2 + IT; cân nhắc surrogate key) |
| 7 | `products` | `sku` | `64` | `64` | `0 (0%)` | `0` | `0 (0 / 0)` | `100,000000%` | `True` | **`VALID_PRIMARY_KEY`** | Dùng trực tiếp làm Primary Key |
| 8 | `customers` | `customer_id` | `38.369` | `38.369` | `0 (0%)` | `0` | `0 (0 / 0)` | `100,000000%` | `True` | **`VALID_PRIMARY_KEY`** | Dùng trực tiếp làm Primary Key |
| 9 | `returns` | `return_id` | `5.845` | `5.845` | `0 (0%)` | `0` | `0 (0 / 0)` | `100,000000%` | `True` | **`VALID_PRIMARY_KEY`** | Dùng trực tiếp làm Primary Key |
| 10 | `product_reviews` | `review_id` | `11.610` | `11.610` | `0 (0%)` | `0` | `0 (0 / 0)` | `100,000000%` | `True` | **`VALID_PRIMARY_KEY`** | Dùng trực tiếp làm Primary Key |

**Tóm tắt phân nhóm kết luận trên 10 bảng:**
- **`VALID_PRIMARY_KEY` (5 bảng):** `campaigns`, `products`, `customers`, `returns`, `product_reviews` — đạt 100% duy nhất và 0 NULL trực tiếp trên dữ liệu thô.
- **`COMPOSITE_KEY_CANDIDATE` (1 bảng):** `ad_daily_spend` (`date + campaign_id`) — đạt 100% duy nhất và 0 NULL trực tiếp trên dữ liệu thô, cần xác minh tính toàn vẹn khóa ngoại `campaign_id` ở B2.2 trước khi khóa cứng ERD.
- **`INVALID_PRIMARY_KEY` trên dữ liệu gốc / `CANDIDATE_KEY` sau xử lý ngoại lệ (3 bảng):** `sessions` (`session_id`), `events` (`event_id`), `orders` (`order_id`) — vi phạm duy nhất trên dữ liệu gốc, nhưng 100% các nhóm trùng đều là trùng hoàn toàn cả dòng (`0` nhóm xung đột nội dung) và `0` NULL.
- **`NEEDS_INVESTIGATION` (1 bảng):** `order_items` — không có khóa tự nhiên nào đạt tính duy nhất trên dữ liệu gốc (kể cả khi mở rộng đủ 5 cột hay chuẩn hóa `UPPER(size)`).

---

## 3. Phân tích Chi tiết Các Nhóm Ngoại lệ Trùng lặp (Trích từ `BG2_B2.1_duplicate_key_details.csv`)

Toàn bộ **`10.479` nhóm khóa trùng** phát hiện trên 4 bảng (`4.000` `sessions` + `6.000` `events` + `150` `orders` + `329` `order_items`) đã được ghi nhận đầy đủ 100% vào tệp `BG2_B2.1_duplicate_key_details.csv` (không cắt xén):

1. **`sessions` (`session_id`):** Đúng `4.000` nhóm trùng, mỗi nhóm xuất hiện đúng `2` lần (`8.000` dòng liên quan, `4.000` dòng dư), **100% (`4.000/4.000`) là `EXACT_FULL_ROW_DUPLICATE`** (`0` nhóm khác nội dung). Tính nhất quán toán học: `1.977.412 - 4.000 = 1.973.412` khóa duy nhất.
2. **`events` (`event_id`):** Đúng `6.000` nhóm trùng, mỗi nhóm xuất hiện đúng `2` lần (`12.000` dòng liên quan, `6.000` dòng dư), **100% (`6.000/6.000`) là `EXACT_FULL_ROW_DUPLICATE`** (`0` nhóm khác nội dung). Tính nhất quán toán học: `2.309.330 - 6.000 = 2.303.330` khóa duy nhất.
3. **`orders` (`order_id`):** Đúng `150` nhóm trùng, mỗi nhóm xuất hiện đúng `2` lần (`300` dòng liên quan, `150` dòng dư), **100% (`150/150`) là `EXACT_FULL_ROW_DUPLICATE`** (`0` nhóm khác nội dung). Tính nhất quán toán học: `65.315 - 150 = 65.165` khóa duy nhất.
4. **`order_items` (`order_id + sku + size`):** Đúng `329` nhóm trùng (`659` dòng liên quan, `330` dòng dư), gồm **`241` nhóm `EXACT_FULL_ROW_DUPLICATE`** (tạo `242` dòng dư — tức `240` nhóm lặp 2 lần và `1` nhóm lặp 3 lần, trải trên `240` đơn hàng) và **`88` nhóm `CONFLICTING_CONTENT_DUPLICATE`** (khác cột `qty`, không khác `unit_price`).

---

## 4. Phân tích Chuyên sâu Khóa Ghép (Trích từ `BG2_B2.1_composite_key_analysis.csv`)

### 4.1. Bảng `ad_daily_spend` (`3.677` dòng)
| Tổ hợp kiểm tra | Chuẩn hóa tạm? | Khóa duy nhất | NULL | Dòng trùng dư | Nhóm trùng | Uniqueness (%) | Đánh giá |
|---|:---:|---:|---:|---:|---:|---:|---|
| `date` | Không | `731` | `0` | `2.946` | `731` | `19,880337%` | Thành phần đơn lẻ, không duy nhất |
| `campaign_id` | Không | `42` | `0` | `3.635` | `20` | `1,142236%` | Thành phần đơn lẻ, không duy nhất |
| **`date + campaign_id`** | **Không** | **`3.677`** | **`0`** | **`0`** | **`0`** | **`100,000000%`** | **`COMPOSITE_KEY_CANDIDATE` (Hợp lệ 100% trên dữ liệu gốc)** |

### 4.2. Bảng `order_items` (`122.968` dòng)
*Mọi thử nghiệm `UPPER(size)` được thực hiện hoàn toàn trên bản sao tạm trong bộ nhớ, không sửa dữ liệu gốc.*

| Tổ hợp kiểm tra | Chuẩn hóa tạm? | Khóa duy nhất | Dòng trùng dư | Nhóm trùng | Trùng toàn dòng | Khác nội dung | Uniqueness (%) | Nhận xét kiểm toán |
|---|:---:|---:|---:|---:|---:|---:|---:|---|
| `order_id` | Không | `65.165` | `57.803` | `40.917` | `79` | `40.838` | `52,993462%` | Quan hệ 1–nhiều tự nhiên |
| `sku` | Không | `64` | `122.904` | `64` | `0` | `64` | `0,052046%` | Không duy nhất |
| `size` (raw) | Không | `10` | `122.958` | `10` | `0` | `10` | `0,008132%` | Lẫn 5 cặp chữ hoa/thường |
| `UPPER(size)` | **Có (tạm)** | `5` | `122.963` | `5` | `0` | `5` | `0,004066%` | Gộp về 5 size chuẩn (`S..XXL`) |
| `qty` / `unit_price` | Không | `2` / `56` | `122.966` / `122.912` | `2` / `56` | `0` / `0` | `2` / `56` | `0,0016%` / `0,0455%` | Thuộc tính đo lường |
| `order_id + sku` | Không | `121.708` | `1.260` | `1.247` | `234` | `1.013` | `98,975343%` | 1 đơn có thể mua nhiều size cùng SKU |
| **`order_id + sku + size` (raw)** | **Không** | **`122.638`** | **`330`** | **`329`** | **`241`** | **`88`** | **`99,731637%`** | **KHÔNG hợp lệ PK:** `diff_qty = 88`, `diff_unit_price = 0` |
| **`order_id + sku + UPPER(size)`** | **Có (tạm)** | **`122.637`** | **`331`** | **`330`** | **`241`** | **`89`** | **`99,730824%`** | **Vẫn KHÔNG duy nhất:** phát sinh thêm `1` nhóm khác `qty` (`89` nhóm) do khác hoa/thường `size` |
| `order_id + sku + size + qty` | Không | `122.726` | `242` | `241` | `241` | `0` | `99,803201%` | Vẫn còn `242` bản ghi trùng hoàn toàn |
| `order_id + sku + size + unit_price` | Không | `122.638` | `330` | `329` | `241` | `88` | `99,731637%` | Thêm `unit_price` không giảm số trùng (`diff_price = 0`) |
| **`order_id + sku + size + qty + unit_price`** | **Không / Có** | **`122.726`** | **`242`** | **`241`** | **`241`** | **`0`** | **`99,803201%`** | **Ngay cả khóa đủ 5 cột vẫn còn `242` dòng dư trên `240` đơn hàng** |

**Kết luận kiểm toán đối với `order_items`:**
- Không có bất kỳ tổ hợp cột tự nhiên nào đạt tính duy nhất 100% trên `order_items.csv`.
- **Chưa được xóa `242` dòng trùng hoàn toàn hay gộp `88`/`89` nhóm khác `qty`** ở B2.1. Cần đối chiếu tổng giá trị dòng hàng với `orders.subtotal` ở **B2.2** và nhận xác nhận nghiệp vụ/IT trước khi quyết định ở **BG3** (khả năng cao cần sinh khóa thay thế **`order_item_surrogate_id`** hoặc cộng dồn `qty` theo `(order_id, sku, UPPER(size))` nếu xác minh đây là nhiều dòng giỏ hàng hợp lệ).

---

## 5. Kết luận & Điều kiện Chuyển sang B2.2

Nhiệm vụ **B2.1 – Primary Key Audit** đã hoàn tất đầy đủ 4 tệp đầu ra, script tái lập và execution log (`0` lỗi, `10/10` bảng khớp B1 và khớp kiểm chứng độc lập `csv.reader`, `10/10` CSV gốc nguyên vẹn).

- **Chưa chạy** B2.2 (Foreign Key Audit & Referential Integrity) hoặc các bước tiếp theo.
- **Không tự phê duyệt** BG2.

**TRẠNG THÁI CUỐI: `B2.1 = READY_FOR_REVIEW`.**
