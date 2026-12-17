# BG3.2 – PHASE 2 (`CKPT-02`): BÁO CÁO THỰC THI & KIỂM CHỨNG TRÍCH TÁCH TRÙNG LẶP (`CR-01`, `CR-02`, `CR-03`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Giai đoạn:** `BG3.2 – Phase 2 (CKPT-02 Execution)`  
**Run ID:** `BG3_2_P2_CKPT02_20261216_152629` | **Thời điểm thực thi:** `16/12/2026 15:26–15:28 (UTC+7)`  
**Ủy quyền HITL:** `USER – HITL APPROVED CKPT-02` (`16/12/2026 15:25 UTC+7`, ghi nhận tại `BG10 LOG-27`)  
**Tiêu chí trích tách được phê duyệt:** `MIN_SOURCE_ROW_ID_CONTENT_INVARIANT` *(chỉ xử lý `EXACT_FULL_ROW_DUPLICATE` tại `QT-01`, `QT-02`, `QT-03`)*  
**Scripts & Execution Logs:**
- Pipeline thực thi nguyên tử: [BG3_2_phase2_ckpt02_execute.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_phase2_ckpt02_execute.py) | [BG3_2_phase2_ckpt02_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_phase2_ckpt02_execution_log.txt) (`20,66s`)
- Kiểm chứng độc lập sau thực thi: [BG3_2_phase2_ckpt02_validate.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_phase2_ckpt02_validate.py) | [BG3_2_phase2_ckpt02_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_phase2_ckpt02_validation_log.txt) (`76,78s`)
- Manifests & Metrics: [BG3_2_phase2_ckpt02_run_manifest.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase2_ckpt02_dedup/BG3_2_phase2_ckpt02_run_manifest.json) | [BG3_2_phase2_ckpt02_validation_metrics.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase2_ckpt02_dedup/BG3_2_phase2_ckpt02_validation_metrics.json) | [BG3_quarantine_manifest.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/quarantine/BG3_quarantine_manifest.csv)

**TRẠNG THÁI CUỐI:** **`CKPT-02 EXECUTION COMPLETED – READY_FOR_CKPT03_REVIEW`** *(Không tự phê duyệt `CKPT-03`; chưa xử lý `CR-04`–`CR-22`)*

---

## 1. Kết quả 7 Kiểm chứng Độc lập Sau Thực thi (`7/7 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng bắt buộc | Kết quả | Bằng chứng định lượng từ Python (`76,78s`) |
|---|---|---|---|
| **P2V-01** | Bảo toàn số dòng (`Phase 1 == Phase 2 + Quarantine`) & `8` bảng passthrough bất biến | **`PASS`** | `sessions`: `1.977.412 == 1.973.412 + 4.000`; `events`: `2.309.330 == 2.303.330 + 6.000`; `orders`: `65.315 == 65.165 + 150`; `8/8` bảng passthrough khớp `100%` SHA-256 Phase 1. |
| **P2V-02** | Khóa chính duy nhất `100%` & `0` NULL trên `sessions`, `events`, `orders` (Phase 2) | **`PASS`** | `sessions.session_id`: `1.973.412 / 1.973.412` (`0` NULL, `0` dup); `events.event_id`: `2.303.330 / 2.303.330`; `orders.order_id`: `65.165 / 65.165`. |
| **P2V-03** | Audit trail (`20` cột), SHA-256 hash, `MIN(source_row_id)`, `reason_code` & `restore_mapping` trên `10.150` dòng QT | **`PASS`** | `QT-01` (`4.000`) + `QT-02` (`6.000`) + `QT-03` (`150`) = `10.150` dòng; `original_row_hash == kept_row_hash` `100%` (`64` hex); `kept_source_row_id < source_row_id` `100%`; lược đồ Parquet `==` CSV `100%`. |
| **P2V-04** | Khả năng khôi phục `100%` qua `UNION ALL` sắp xếp `source_row_id ASC` | **`PASS`** | Kiểm tra trực tiếp `restored.equals(phase1_df)`: `sessions = True`, `events = True`, `orders = True` (khôi phục từng phần tử, từng `NaN` và đúng thứ tự dòng gốc). |
| **P2V-05** | Kiểm chứng `4` quan hệ FK bị ảnh hưởng & đối soát tài chính `subtotal` | **`PASS`** | **`0` orphan & `0` fan-out** trên cả `4/4` FK (`REL-FK-04`, `05`, `07`, `09`); `REL-FK-05` đạt `1:0..1` (`max=1` đơn/phiên); `events` `max=5` sự kiện/phiên, `purchase = 65.165`; `SUM(orders.subtotal) == SUM(order_items.qty * unit_price) == 41.801.579.000 VNĐ` (`diff = 0`). |
| **P2V-06** | Chứng minh KHÔNG xử lý `CR-04`–`CR-22` & KHÔNG có `QT-04`–`QT-07` | **`PASS`** | `data/quarantine/` chỉ chứa đúng `QT01..QT03` (Parquet+CSV) + `BG3_quarantine_manifest.csv`; `order_items` còn nguyên `242` full-row dup (`122.968` dòng); `orders` còn nguyên `145` đơn `10×` (không có `total_validated`); `ad_daily_spend` còn nguyên `33` `spend_vnd NULL`; bảo toàn `2` đơn & `5` events `2026-01-01`; `0` cột Phase 3/`BLOCKED`. |
| **P2V-07** | Bất biến SHA-256 toàn bộ **`38/38`** tệp nguồn & baseline `APPROVED` trước đó | **`PASS`** | `10/10` CSV nguồn + `11/11` Parquet Phase 0–1 + `17/17` tệp baseline (`B2.5` `4/4`, `B2.6` `4/4`, `BG3.1` `4/4`, Phase 1 meta `3/3`, CKPT-02 review `2/2`) khớp `100%` SHA-256. |

---

## 2. Đối chiếu Trước / Sau Trích tách & Tác động Quan hệ Khóa ngoại

### 2.1. Bảng Cân đối Dòng (`data/cleaned/phase2_ckpt02_dedup/` vs `data/quarantine/`)

| Bảng | Quy tắc / QT | Trước (Phase 1) | Sau (Phase 2 Cleaned) | Cách ly (Quarantine) | Cân đối | PK duy nhất | Khôi phục `UNION ALL` |
|---|---|---:|---:|---:|---|---|---|
| `sessions` | `CR-01` / `QT-01` | `1,977,412` | `1,973,412` | `4,000` | `OK (0 lệch)` | `100%` | `100% (df.equals)` |
| `events` | `CR-02` / `QT-02` | `2,309,330` | `2,303,330` | `6,000` | `OK (0 lệch)` | `100%` | `100% (df.equals)` |
| `orders` | `CR-03` / `QT-03` | `65,315` | `65,165` | `150` | `OK (0 lệch)` | `100%` | `100% (df.equals)` |
| `8` bảng còn lại *(Passthrough)* | `NONE` | `183,320` *(10 nguồn: `182,589` + lịch `731`)* | `183,320` | `0` | `OK (8/8 SHA-256 = P1)` | Không đổi | N/A |
| **Tổng cộng (`11` bảng)** | `CR-01..03` | **`4,535,377`** | **`4,525,227`** | **`10,150`** | **`OK (0 lệch)`** | **`3/3` mở khóa** | **`100%`** |

### 2.2. Giải phóng Fan-out trên 4 Quan hệ FK Từng Bị Chặn (So sánh B2.2 Raw vs Phase 2)

| Mã quan hệ | Quan hệ (`Child → Parent`) | Fan-out Raw (B2.2) | Fan-out Phase 2 | Orphan Phase 2 | Cardinality sau Phase 2 |
|---|---|---:|---:|---:|---|
| **`REL-FK-04`** | `events.session_id → sessions.session_id` | `+4,621` *(707 M:N keys)* | **`0`** | **`0`** | `1:0..N` (`max=5` event/phiên) |
| **`REL-FK-05`** | `orders.session_id → sessions.session_id` | `+126` *(0 M:N keys)* | **`0`** | **`0`** | `1:0..1` (`max=1` đơn/phiên, `65.165` đơn) |
| **`REL-FK-07`** | `order_items.order_id → orders.order_id` | `+272` *(91 M:N keys)* | **`0`** | **`0`** | `1:1..N` (`SUM(qty*price) == orders.subtotal = 41.801.579.000 VNĐ`) |
| **`REL-FK-09`** | `returns.order_id → orders.order_id` | `+9` *(0 M:N keys)* | **`0`** | **`0`** | `1:0..N` (`5.845` returns / `5.660` đơn) |

---

## 3. Dấu vân tay Kiểm toán (SHA-256) Sản phẩm Phase 2 & Quarantine (`QT-01`–`QT-03`)

| Tệp đầu ra (`Phase 2` & `Quarantine`) | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| `data/cleaned/phase2_ckpt02_dedup/sessions.parquet` | `57,088,141` | `861ca8b02326d7a25002d70f05927654e26db20bd9de7a55a47d93de53f21c64` |
| `data/cleaned/phase2_ckpt02_dedup/events.parquet` | `43,827,318` | `506ce1a4a390f821a6664acad3d05804cb387006b98303fc7c3e7fb4b655831e` |
| `data/cleaned/phase2_ckpt02_dedup/orders.parquet` | `2,578,958` | `37d551cb84e6d8eb5e3505e5d55c90f1eedcf8c5837d14f6a58be75443b4c8f5` |
| `data/quarantine/QT01_sessions_exact_duplicates.parquet` | *(4.000 dòng)* | `22fa26d70f0f9c29ba9f140f003a29c1ecaed7a9f81e383fd1aa4a8ec42819c6` |
| `data/quarantine/QT01_sessions_exact_duplicates.csv` | *(4.000 dòng)* | `e676ffb200c0a1101c850e93c239bacd4a2dc67332fc3b264289c73f60d844f8` |
| `data/quarantine/QT02_events_exact_duplicates.parquet` | *(6.000 dòng)* | `58d5eed5013223e5701fb1ece1f0a84ce71d666b6d20df27a5a068fc1e090650` |
| `data/quarantine/QT02_events_exact_duplicates.csv` | *(6.000 dòng)* | `6934a960f97e8fe90a4cf14294d2a60db71d1d5d6f1be6f47504ef085c838d68` |
| `data/quarantine/QT03_orders_exact_duplicates.parquet` | *(150 dòng)* | `5c7e823b4ed5629cffca7e323b1fa7ebbc8b540be5c01a041efbd3f39c812efa` |
| `data/quarantine/QT03_orders_exact_duplicates.csv` | *(150 dòng)* | `c4aca46bb12ccf7d1666929926554e9bae80d722047227ca45387c49a9d7343a` |
| `data/quarantine/BG3_quarantine_manifest.csv` | *(3 nhóm QT)* | `1e93add7f1cc7c3a5c9775dbaa1e64c7fa431ea8a146e114365488535430d1f7` |

---

## 4. Điểm Dừng Stage-Gate Tiếp theo (`CKPT-03`)

Các ngoại lệ ngoài phạm vi `QT-01..QT-03` được **bảo toàn nguyên trạng** và chuyển sang **Checkpoint tiếp theo (`CKPT-03`)**:
- **`CR-04` (`order_items`):** `242` dòng trùng hoàn toàn (`241` nhóm / `240` đơn) + `88` nhóm raw / `89` nhóm `UPPER` khác `qty` (chờ IT chọn Phương án A `order_item_surrogate_id` vs Phương án B `SUM(qty)`).
- **`CR-05` (`returns ↔ order_items`):** `3` shared M:N keys (`+23` fan-out).
- **`CR-06` (`orders.total` `10×`):** `145` đơn (`+854.253.000 VNĐ`, chờ phê duyệt Flag-and-Mirror `QT-06` & cột dẫn xuất `total_validated`).
- **`CR-07` (Biên thời gian)** chờ `CKPT-04`; **`CR-15`–`CR-22`** giữ nguyên trạng thái `BLOCKED`.

---

**TRẠNG THÁI CUỐI:** **`CKPT-02 EXECUTION COMPLETED – READY_FOR_CKPT03_REVIEW`**.  
*Không tự phê duyệt `CKPT-03`; dừng lại chờ Người dùng rà soát và ban hành quyết định tiếp theo.*
