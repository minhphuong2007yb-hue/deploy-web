# BG3.1 – KẾ HOẠCH LÀM SẠCH DỮ LIỆU, PHỤ THUỘC & ĐIỂM KIỂM SOÁT HITL (CLEANING PLAN)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Nhiệm vụ:** `BG3.1 – Cleaning Rules & Quarantine Specification`  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026`  
**Trạng thái hiện tại:** **`APPROVED` (`USER – HITL`, `16/12/2026 14:59 UTC+7`)** *(khóa baseline `BG3.1 v1.0`; chấp thuận `7` quy tắc `AUTO_SAFE` chỉ tạo cột mới không ghi đè nguồn, thiết kế `7` nhóm Quarantine chưa cấp phép xóa, giữ nguyên `8` quy tắc `BLOCKED`; KHÔNG coi là phê duyệt triển khai `BG3.2`)*  

---

## 1. Bối cảnh Stage-Gate & Hợp đồng Bảo toàn 6 Ngoại lệ Bắt buộc

Kế hoạch này được lập trên cơ sở hai baseline BG2 đã được Người dùng phê duyệt chính thức (`B2.5 v1.1.1 APPROVED` lúc `16/12/2026 14:21`, `B2.6 v1.0 APPROVED` lúc `16/12/2026 14:40`) và kết luận **`CONDITIONAL GO`** tại [BG2_FINAL_AUDIT_REPORT.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/BG2_FINAL_AUDIT_REPORT.md) (`GO` cho thiết kế `BG3.1`; `NO-GO` cho thực thi `BG3.2` cho tới khi hoàn tất phê duyệt HITL & quy tắc IT).

### Hợp đồng 6 Giới hạn Không Sửa Đổi Bắt buộc (Non-Negotiable Safeguards)

| # | Ngoại lệ bắt buộc bảo toàn | Quy tắc ánh xạ | Phân loại bắt buộc | Ràng buộc nghiêm ngặt trong BG3 |
|---:|---|---|---|---|
| **1** | `order_items.qty` (`242` dòng trùng hoàn toàn / `88`–`89` nhóm khác `qty`) | `CR-04`, `CR-05` | `QUARANTINE_PENDING_HITL` | **KHÔNG tự xóa** dòng (tránh sai lệch `76.860.000 VNĐ` trên `240` đơn); chỉ Flag-and-Mirror sang `QT-04`/`QT-05` chờ IT chọn Phương án A (`order_item_surrogate_id`) hoặc Phương án B (`SUM(qty)`). |
| **2** | `orders.total` (`145` đơn bất thường `10×`, lệch `+854.253.000 VNĐ`) | `CR-06` | `QUARANTINE_PENDING_HITL` | **KHÔNG tự sửa** cột `orders.total` gốc; chỉ Flag-and-Mirror sang `QT-06` và chỉ kích hoạt cột dẫn xuất `total_validated` sau HITL `CKPT-03`. |
| **3** | Duplicate PK tại `sessions` (`4.000`), `events` (`6.000`), `orders` (`150`) | `CR-01`, `CR-02`, `CR-03` | `QUARANTINE_PENDING_HITL` | **KHÔNG tự xóa** bản ghi và **KHÔNG tự tạo FK constraint** (`REL-FK-04`, `05`, `07`, `09`) trước khi có phê duyệt HITL `CKPT-02`. |
| **4** | `events.event_ts` (`98.269` cặp đảo thứ tự `t_next < t_prev`) | `CR-15` | `BLOCKED` | **KHÔNG tự đảo thứ tự** hoặc sửa timestamp gốc; chỉ gắn cờ kiểm toán cấp phiên và báo cáo song song Presence & Strict Chronological. |
| **5** | `ad_daily_spend.spend_vnd NULL` (`33` dòng có `13.110` clicks) | `CR-16` | `BLOCKED` | **KHÔNG tự điền `0`** và không nội suy thành số chính thức; giữ nguyên `NULL` và chạy độ nhạy riêng ở BG4/BG5. |
| **6** | `returns` (thiếu `return_qty`, chưa xác minh công thức `refund_amount`) | `CR-17`, `CR-18` | `BLOCKED` | **KHÔNG tự suy diễn `return_qty`** từ `refund_amount / unit_price` và không sửa `refund_amount`; giữ `KPI-08B = BLOCKED`. |

---

## 2. Phân loại Toàn bộ 22 Quy tắc (`BG3_1_CLEANING_RULES_REGISTER.csv`)

| Phân loại | Số quy tắc | Danh sách mã quy tắc | Nguyên tắc thực thi ở BG3.2 |
|---|---:|---|---|
| **`AUTO_SAFE`** | **`7`** | `CR-08`, `CR-09`, `CR-10`, `CR-11`, `CR-12`, `CR-13`, `CR-14` | Không xóa dòng, không ghi đè cột gốc, chỉ ép kiểu/chuẩn hóa sang cột mới & ghép lịch B2.5 qua `LEFT JOIN`. Được chạy ngay sau phê duyệt `CKPT-01`. |
| **`QUARANTINE_PENDING_HITL`** | **`7`** | `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-06`, `CR-07` | Mọi bản ghi gắn `source_row_id` và đưa vào `QT-01`–`QT-07`. Bắt buộc dừng chờ quyết định HITL/IT tương ứng tại `CKPT-02`, `CKPT-03`, `CKPT-04`. |
| **`BLOCKED`** | **`8`** | `CR-15`, `CR-16`, `CR-17`, `CR-18`, `CR-19`, `CR-20`, `CR-21`, `CR-22` | Bảo toàn nguyên trạng tại chỗ; nghiêm cấm điền giả/sửa giá trị gốc; ghi nhận thành giới hạn phương pháp và cờ kiểm toán chuyển tiếp sang BG4/BG5. |
| **Tổng cộng** | **`22`** | `CR-01` – `CR-22` | `100%` quy tắc truy xuất bằng chứng định lượng từ BG2; `0` ngưỡng nghiệp vụ tự đặt thiếu căn cứ. |

---

## 3. Thứ tự Thực thi, Quan hệ Phụ thuộc (DAG) & Điểm Kiểm soát HITL

Để đảm bảo không phát sinh fan-out khi nối bảng, không làm sai lệch đối soát tài chính (`orders.subtotal == SUM(qty*unit_price)`) và giữ nguyên khả năng khôi phục 100%, luồng thực thi **BG3.2** (khi được mở khóa) bắt buộc tuân thủ đúng **5 pha tuần tự** và **4 điểm dừng HITL (`CKPT-01`..`CKPT-04`)**:

```mermaid
flowchart TD
    GATE0["BG2 FINAL AUDIT: CONDITIONAL GO"] --> CKPT1{"CKPT-01: HITL duyệt BG3.1 + đóng AUD-07 B1-B2.4/BG1"}
    CKPT1 -- "APPROVED" --> P0["PHASE 0: CR-13 Read-Only Ingestion + source_row_id + SHA-256 Lock"]
    P0 --> P1["PHASE 1 AUTO_SAFE: CR-08, CR-09, CR-10, CR-11, CR-12 (Non-Destructive Columns)"]
    P1 --> CKPT2{"CKPT-02: HITL duyệt khử exact duplicates (CR-01, CR-02, CR-03)"}
    CKPT2 -- "APPROVED" --> P2["PHASE 2: Dedup sessions/events/orders -> QT-01, QT-02, QT-03 (Mở khóa 4 FK)"]
    P2 --> CKPT3{"CKPT-03: IT/HITL chốt order_items (CR-04/05) & orders.total 10x (CR-06)"}
    CKPT3 -- "APPROVED" --> P3["PHASE 3: Flag-and-Mirror QT-04, QT-05, QT-06 + Áp dụng Phương án IT đã chọn"]
    P3 --> P4["PHASE 4: CR-07 Flag Temporal QT-07 + CR-14 LEFT JOIN vn_calendar_2024_2025"]
    P4 --> CKPT4{"CKPT-04: HITL duyệt biên thời gian + Đối soát Trước/Sau BG3"}
    CKPT4 -- "APPROVED" --> OUT["BG3 CLOSED -> Mở khóa BG4 Advanced Analytics"]

    P2 -. "Bảo toàn nguyên trạng" .-> BLK["BLOCKED HOLD: CR-15..CR-22 (Không sửa event_ts, spend_vnd NULL, returns, schema gaps)"]
    BLK -. "Gắn cờ kiểm toán & chuyển giao" .-> OUT
```

### Bảng Chi tiết Pha Thực thi & Phụ thuộc (`Dependencies`)

| Pha | Quy tắc thuộc pha | Tiền điều kiện (Dependencies) | Đầu ra dự kiến ở BG3.2 | Điểm dừng HITL |
|---|---|---|---|---|
| **PHASE 0 – Staging Ingestion** | `CR-13` | `CKPT-01` | Đọc `10` CSV gốc (khớp 100% `4.534.646` dòng B1 & byte gốc), gắn `source_row_id` và `source_file_sha256`; dừng ngay (`QT-PARSE-ERR`) nếu có bất kỳ lỗi parse nào. | `CKPT-01` |
| **PHASE 1 – `AUTO_SAFE` Standardization** | `CR-08`, `CR-09`, `CR-10`, `CR-11`, `CR-12` | `CR-13` | Thêm `session_start_ts_std`, `is_minute_precision_only`, `session_date`, `traffic_channel_normalized`, `size_normalized`, `order_date`, `event_date`, `freeship_eligible_value` (giữ nguyên toàn bộ cột gốc). | `CKPT-01` |
| **PHASE 2 – Exact Duplicate Isolation** | `CR-01`, `CR-02`, `CR-03` | `CR-13` + `CKPT-02` | Trích tách `4.000` sessions, `6.000` events, `150` orders trùng toàn dòng sang `QT-01..03`; xác minh `0` duplicate PK còn lại trên 3 bảng trước khi mở khóa `4/12` FK logic (`REL-FK-04`, `05`, `07`, `09`). | **`CKPT-02`** |
| **PHASE 3 – Financial & Composite Resolution** | `CR-04`, `CR-05`, `CR-06` | `CR-03`, `CR-10` + `CKPT-03` | Flag-and-Mirror `QT-04` (`order_items`), `QT-05` (`3` khóa M:N), `QT-06` (`145` đơn 10×); chỉ tạo `order_item_surrogate_id` (hoặc `SUM(qty)`) và `total_validated` theo đúng phương án IT đã ký duyệt; kiểm tra lại `SUM(qty*unit_price) == SUM(orders.subtotal)` (`41.801.579.000 VNĐ`, lệch `0`). | **`CKPT-03`** |
| **PHASE 4 – Temporal Flagging & Calendar Join** | `CR-07`, `CR-14` | `CR-01..03`, `CR-08`, `CR-11` | Flag-and-Mirror `QT-07` (`2026-01-01` & cụm `2025-12-31`); kiểm tra tích hợp `LEFT JOIN` với `BG2_B2.5_vn_calendar_2024_2025.csv` (đúng SHA-256 `a02ba5ad...`, `0` nhân bản dòng). | **`CKPT-04`** |
| **HOLD – `BLOCKED` Governance** | `CR-15`–`CR-22` | `CR-01`, `CR-02`, `CR-08`, `CR-13` | Giữ nguyên hiện trạng dữ liệu gốc; chỉ xuất báo cáo cờ cảnh báo (`has_out_of_order_event_ts`, `is_spend_vnd_null`, danh sách `SCHEMA_ABSENT`) bàn giao sang BG4/BG5. | `BLOCKED` (chờ IT/Nghiệp vụ) |

---

## 4. Chi tiết 4 Điểm Kiểm soát HITL (`CKPT-01` – `CKPT-04`)

| Checkpoint | Nội dung Người dùng / IT cần phê duyệt | Tiêu chí mở khóa bước tiếp theo |
|---|---|---|
| **`CKPT-01`** *(Pre-BG3.2 Gate)* | (1) Phê duyệt bộ đặc tả `BG3.1` (`22` quy tắc, `7` bảng quarantine); (2) Đóng `AUD-07` từ `BG2_FINAL_AUDIT_REPORT.md` (phê duyệt đóng `B1–B2.4` & `BG1`, hoặc xác nhận miễn trừ duyệt riêng lẻ). | Cho phép khởi chạy **BG3.2** (`PHASE 0` + `PHASE 1 AUTO_SAFE`). |
| **`CKPT-02`** *(Duplicate PK Gate)* | Phê duyệt quy tắc trích tách `4.000` sessions + `6.000` events + `150` orders trùng toàn dòng (`0` xung đột nội dung) sang `QT-01..03` theo `source_row_id` nhỏ nhất. | Mở khóa `PHASE 2` và xác nhận `PK`/`FK` logic trên `sessions`, `events`, `orders`. |
| **`CKPT-03`** *(IT Financial & Composite Policy Gate)* | (1) Chọn **Phương án A** (`order_item_surrogate_id` giữ nguyên `122.968` dòng) hay **Phương án B** (tổng hợp `SUM(qty)` theo `(order_id, sku, size_normalized)`) cho `CR-04`; (2) Xác nhận quy tắc pre-aggregation cho `3` khóa M:N (`CR-05`); (3) Phê duyệt kích hoạt cột dẫn xuất `total_validated` cho `145` đơn `10×` (`CR-06`). | Mở khóa `PHASE 3`; cam kết tổng tiền hàng trước chiết khấu giữ nguyên `41.801.579.000 VNĐ` (`lệch 0 VNĐ`). |
| **`CKPT-04`** *(BG3 Closure & Release Gate)* | (1) Quyết định quy tắc lọc báo cáo cho `8` bản ghi `2026-01-01` và ghi chú kiểm toán cho cụm `2025-12-31` (`CR-07`); (2) Nghiệm thu Báo cáo Trước/Sau (`BG3_data_quality_before_after.md`), `data/cleaned/`, `data/quarantine/` và `validation_logs/`. | Chuyển `BG3 = APPROVED` và mở khóa **Hạng mục D (`BG4 – Advanced Analytics`)**. |

---

## 5. Tiêu chí Nghiệm thu Tự động Dự kiến khi Chạy BG3.2 (Reconciliation Gates)

Khi `BG3.2` được phép triển khai sau `CKPT-01`, kịch bản thực thi bắt buộc vượt qua 6 cổng kiểm tra định lượng tự động:
1. **Bảo toàn 100% số dòng:** `raw_rows == cleaned_rows + extracted_quarantine_rows` trên cả `10/10` bảng.
2. **Bảo toàn 100% bất biến nguồn:** `10/10` CSV gốc khớp byte & SHA-256 trước và sau khi chạy.
3. **Bảo toàn 100% tổng tiền hàng:** `SUM(order_items.qty * unit_price) == SUM(dedup orders.subtotal) == 41.801.579.000 VNĐ` (`diff == 0`).
4. **Không sửa giá trị `BLOCKED`:** `0` giá trị `events.event_ts` thay đổi; `33/33` dòng `ad_daily_spend.spend_vnd` vẫn giữ `NULL`; `0` cột `return_qty` tự bịa; `0` giá trị `orders.total` gốc bị ghi đè.
5. **Khử sạch fan-out ở 4 FK bị chặn (chỉ sau `CKPT-02`):** `0` duplicate PK trên `sessions`/`events`/`orders` sạch; `0` fan-out khi `child LEFT JOIN parent` trên cả `12/12` quan hệ FK đơn cột.
6. **Kiểm chứng khôi phục mẫu:** Thử nghiệm khôi phục `QT-01..03` về dữ liệu gốc đạt khớp `100%` số dòng & nội dung.

---

**Xác nhận phạm vi BG3.1:** Tài liệu này chỉ hoàn thiện giai đoạn **thiết kế đặc tả (`BG3.1`)**. Không có tệp nào được tạo trong `data/cleaned/` hay `data/quarantine/`, không có CSV gốc nào bị sửa và **`BG3.2` chưa được triển khai**.
