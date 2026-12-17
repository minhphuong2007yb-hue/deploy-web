# BG3.2 – CKPT-04: BÁO CÁO KIỂM CHỨNG CUỐI CÙNG & ĐÓNG GIAI ĐOẠN LÀM SẠCH (`FINAL VALIDATION & BG3.2 CLOSURE`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Checkpoint:** `CKPT-04 – Final Validation & BG3.2 Closure`  
**Phiên bản:** `v1.0` | **Ngày kiểm chứng:** `16/12/2026 15:52 (UTC+7)`  
**Phương pháp:** Kiểm toán chỉ đọc tận dụng toàn bộ manifest, SHA-256, validation metrics và execution logs đã có của `BG3.1`, `Phase 1`, `Phase 2`, `Phase 3` và `QT-01..06` (không chạy lại profiling/cleaning trên `4,5` triệu dòng; không sửa bất kỳ baseline `APPROVED` nào).  
**Script & Đầu ra Kiểm chứng:**
- Script & Log: [BG3_2_ckpt04_final_validation.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_ckpt04_final_validation.py) | [BG3_2_CKPT04_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_CKPT04_execution_log.txt) (`1,06s`)
- Sổ đóng ngoại lệ (`23` dòng = `22` quy tắc `CR-01..22` + `AUD-07`): [BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv)
- Metrics JSON: [BG3_2_CKPT04_VALIDATION_METRICS.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT04_VALIDATION_METRICS.json)

---

## 1. Kết luận Riêng Từng Trạng thái (Executive Gate Summary)

| Hạng mục kết luận | Trạng thái chính thức | Cơ sở bằng chứng |
|---|---|---|
| **1. `CKPT-04`** | **`PASS` (`5/5` kiểm tra đạt)** | Toàn bộ đối soát `Raw → P1 → P2 → P3`, `85/85` SHA-256, `6/6` tệp `QT-01..06` (`11.019` ID duy nhất, có `restore_mapping`, `0` `QT-07`), `2` bảng Pre-Aggregation (`0` fan-out, `0 VNĐ` lệch) và bảo toàn ngoại lệ đều đạt `100%`. |
| **2. `BG3.2`** | **Đề xuất `CONDITIONALLY_CLOSED`** *(chờ Người dùng xác nhận đóng)* | Mọi bước làm sạch được phê duyệt (`CR-08..14`, `CR-01..03`, `CR-04..06`) đã hoàn tất và vượt qua `100%` kiểm chứng độc lập, nhưng còn các ngoại lệ `OPEN`/`BLOCKED` được bảo toàn nguyên trạng theo quy tắc quản trị. |
| **3. Ngoại lệ còn `OPEN` / `BLOCKED`** | **`10` hạng mục** | `CR-07` (`OPEN_PENDING_HITL`), `8` quy tắc `CR-15`–`CR-22` (`BLOCKED_PRESERVED`) và **`AUD-07`** của `BG2/BG1` (`OPEN_GOVERNANCE_CONDITION`). |
| **4. Chuyển sang `BG4`** | **`NOT_STARTED (PENDING_HUMAN_SIGNOFF)`** | Chưa tự phê duyệt `BG4`; cần hoàn tất **4 điều kiện** tại Mục 5 trước khi mở khóa `BG4`. |

---

## 2. Kết quả 5 Kiểm tra Tổng thể `CKPT-04` (`5/5 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng | Kết quả | Bằng chứng định lượng (`1,06s`) |
|---|---|---|---|
| **CHK4-01** | Đối soát toàn trình `10` bảng nguồn + lịch B2.5 (`Raw → Phase 1 → Phase 2 → Phase 3`) & toàn bộ log kiểm chứng | **`PASS`** | `11/11` bảng cân đối tuyệt đối (`4.534.646` raw `+ 731` lịch `==` `4.524.496 + 731` Phase 3 `+ 10.150` dòng trích tách `QT-01..03`); `P1 = 6/6 PASS`, `P2 = 7/7 PASS`, `P3 = 7/7 PASS`. |
| **CHK4-02** | Xác minh `SHA-256` toàn diện (`Raw` + `P1` + `P2` + `P3` + `PreAgg` + `QT-01..06` + `Locked Docs`) | **`PASS`** | Khớp **`85 / 85` mã băm SHA-256**: `10/10` CSV nguồn + `11/11` Parquet Phase 1 + `11/11` Parquet Phase 2 + `13/13` Parquet Phase 3 & Pre-Agg + `12/12` tệp `QT-01..06` (Parquet+CSV) + `28/28` tài liệu/manifest baseline khóa. |
| **CHK4-03** | Kiểm tra `QT-01..QT-06` (đầy đủ, không trùng ID toàn cục, có `restore_mapping`) & xác nhận KHÔNG có `QT-07` | **`PASS`** | Đủ `6/6` nhóm QT (`11.019` dòng: `10.150` extracted `QT-01..03` + `869` mirrored `QT-04..06`), **`11.019 / 11.019` `quarantine_record_id` duy nhất toàn cục**, `100%` có `restore_mapping_spec` & `original_row_hash`; **`0` tệp `QT-07`**. |
| **CHK4-04** | Kiểm tra `2` bảng Pre-Aggregation (`0` fan-out, `0` lệch tiền) & khả năng khôi phục `Phase 2 / Phase 1` | **`PASS`** | `order_items_preagg_by_sku_size` (`122.637` khóa, `140.425` sp, `41.801.579.000 VNĐ`) & `returns_preagg_by_sku_size` (`5.842` khóa, `5.845` rec, `1.835.367.000 VNĐ`); bằng chứng `P2V-04`, `P3V-04`, `P3V-05` đều `PASS` (`0` fan-out, `df.equals = True` khôi phục `100%`). |
| **CHK4-05** | Kiểm tra phạm vi & trạng thái: `CR-01..06` đã chạy, `CR-07` (`OPEN`) & `CR-15..22` (`BLOCKED`) bảo toàn, ghi nhận `AUD-07` | **`PASS`** | `CR-08..14` & `CR-01..06` hoàn tất theo đúng phê duyệt HITL; `CR-07` & `CR-15..22` giữ nguyên trạng; `AUD-07` (`BG2/BG1`) vẫn `OPEN` trong `DELIVERY_MANIFEST.md` và được ghi nhận tường minh. |

---

## 3. Bảng Đối soát Toàn trình `Raw → Phase 1 → Phase 2 → Phase 3`

| Bảng | Raw CSV | Phase 1 (`AUTO_SAFE`) | Phase 2 (`CKPT-02`) | Trích tách `QT-01..03` | Phase 3 (`CKPT-03`) | Cột bổ sung sạch (tích lũy) |
|---|---:|---:|---:|---:|---:|---|
| `campaigns` | `56` | `56` | `56` | `0` | `56` | `source_row_id`, `source_file_sha256` |
| `ad_daily_spend` | `3,677` | `3,677` | `3,677` | `0` | `3,677` | `source_row_id`, `source_file_sha256` *(giữ `33` NULL)* |
| `sessions` | `1,977,412` | `1,977,412` | `1,973,412` | `4,000` (`QT-01`) | `1,973,412` | `+source_row_id/sha256`, `session_start_ts_std`, `is_minute_precision_only`, `session_date`, `traffic_channel_normalized` |
| `events` | `2,309,330` | `2,309,330` | `2,303,330` | `6,000` (`QT-02`) | `2,303,330` | `+source_row_id/sha256`, `event_date` *(giữ nguyên `event_ts`)* |
| `orders` | `65,315` | `65,315` | `65,165` | `150` (`QT-03`) | `65,165` | `+source_row_id/sha256`, `order_date`, `freeship_eligible_value`, `total_validated`, `is_total_10x_anomaly`, `total_validation_note` *(mirror `145` đơn `QT-06`)* |
| `order_items` | `122,968` | `122,968` | `122,968` | `0` | `122,968` | `+source_row_id/sha256`, `size_normalized`, `order_item_surrogate_id`, `is_oi_dup_key_review`, `oi_dup_subtype`, `is_cr05_multivalued_key` *(mirror `661` `QT-04`, `40` `QT-05`)* |
| `products` | `64` | `64` | `64` | `0` | `64` | `source_row_id`, `source_file_sha256` |
| `customers` | `38,369` | `38,369` | `38,369` | `0` | `38,369` | `source_row_id`, `source_file_sha256` |
| `returns` | `5,845` | `5,845` | `5,845` | `0` | `5,845` | `+source_row_id/sha256`, `size_normalized`, `is_cr05_multivalued_key` *(mirror `23` `QT-05`)* |
| `product_reviews` | `11,610` | `11,610` | `11,610` | `0` | `11,610` | `source_row_id`, `source_file_sha256` |
| `vn_calendar_2024_2025` *(B2.5)* | `731` | `731` | `731` | `0` | `731` | `source_row_id`, `source_file_sha256` |
| **Tổng (`11` bảng chính)** | **`4,535,377`** | **`4,535,377`** | **`4,525,227`** | **`10,150`** | **`4,525,227`** | **Bảo toàn `100%` (`4.525.227 + 10.150 == 4.535.377`)** |

---

## 4. Danh sách Đầy đủ `10` Hạng mục Còn `OPEN` / `BLOCKED`

*(Chi tiết từng mã kèm quy tắc xử lý bắt buộc tại BG4 xem [BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv).)*

1. **`CR-07` (`OPEN_PENDING_HITL`):** `8` bản ghi ngày `2026-01-01` (`2` đơn, `5` events, `1` khách `KH031468`) và cụm cuối kỳ `2025-12-31` (`156` returns gồm `15/15` lag=0; `354` product_reviews) — giữ nguyên, chưa tạo `QT-07`.
2. **`CR-15` (`BLOCKED_PRESERVED`):** `98.269` cặp `events.event_ts` đảo thứ tự (`t_next < t_prev`) — giữ nguyên timestamp gốc, báo cáo song song Presence & Strict Chronological.
3. **`CR-16` (`BLOCKED_PRESERVED`):** `33` dòng `ad_daily_spend.spend_vnd NULL` (`13.110` clicks) — giữ `NULL`, chỉ chạy độ nhạy.
4. **`CR-17` (`BLOCKED_PRESERVED`):** Thiếu cột `returns.return_qty` — giữ `KPI-08B = BLOCKED`, dùng `KPI-08C` proxy.
5. **`CR-18` (`BLOCKED_PRESERVED`):** Chưa rõ công thức khấu trừ `returns.refund_amount` — giữ nguyên giá trị gốc.
6. **`CR-19` (`BLOCKED_PRESERVED`):** Thiếu `events.order_id` (`REL-IND-01` qua `session_id`) & thiếu `orders.delivery_date` (`240-day observation proxy` theo `order_ts`).
7. **`CR-20` (`BLOCKED_PRESERVED`):** `sessions.customer_id NULL` (`4.863` khách mua không xuất hiện, gồm `479` phiên hậu-đơn-đầu) & `514` cặp phiên chồng lấn.
8. **`CR-21` (`BLOCKED_PRESERVED`):** `14` chiến dịch Email thiếu spend (`CP043–CP056`), `272` ngày KOL session-only & `19` chiến dịch lệch `sessions/clicks`.
9. **`CR-22` (`BLOCKED_PRESERVED`):** `4` cột snapshot/ETL thiếu lịch sử SCD2 (`site_version`, `size_chart_version`, `customers.first_order_date` `773` lệch, `email_subscribed`).
10. **`AUD-07 (BG2/BG1)` (`OPEN_GOVERNANCE_CONDITION`):** `BG1 v1.1.2` và `5/7` nhiệm vụ `BG2` (`B1`, `B2.1`, `B2.2 v1.1`, `B2.3 v1.1`, `B2.4 v1.1`) trong `DELIVERY_MANIFEST.md` vẫn ở trạng thái `READY_FOR_REVIEW` (chưa có quyết định HITL `APPROVED` đóng tổng thể thượng nguồn).

---

## 5. Các Điều kiện Còn Thiếu Để Được Phép Chuyển Sang `BG4`

1. **Phê duyệt đóng `CKPT-04` & `BG3.2 = CONDITIONALLY_CLOSED`:** Người dùng xác nhận kết quả `CKPT-04 = PASS` và đồng ý chốt `BG3.2` ở trạng thái `CONDITIONALLY_CLOSED` (chỉ sử dụng `data/cleaned/phase3_ckpt03/` làm đầu vào sạch chính thức cho BG4).
2. **Đóng `AUD-07` (`BG1` & `B1–B2.4`):** Người dùng phê duyệt đóng tổng thể `BG1 v1.1.2` và `5/7` phần còn lại của `BG2` (hoặc xác nhận miễn trừ duyệt riêng lẻ do `B2.6` & `BG3` đã kế thừa trọn vẹn).
3. **Quyết định xử lý hoặc xác nhận quy tắc lọc cho `CR-07` (`2026-01-01` & `2025-12-31`):** Người dùng chọn (a) giữ nguyên và chỉ lọc trong tầng truy vấn phân tích `BG4` theo điều kiện `2024-01-01..2025-12-31`, hoặc (b) ban hành lệnh riêng nếu muốn tạo `QT-07`.
4. **Cam kết tuân thủ các giới hạn `BLOCKED` (`CR-15..22`) & hợp đồng `CR-05` (`OPT-5A`) / `CR-06` (`OPT-6A`):** Mọi phân tích tại `BG4` bắt buộc áp dụng `BG3_2_CR05_PREAGGREGATION_CONTRACT.md` và ghi rõ `orders.total_validated` là giá trị tính toán công thức (chưa xác minh thực thu).

---

**KẾT LUẬN CUỐI CÙNG:**
- **`CKPT-04`:** **`PASS` (`5/5`)**
- **`BG3.2`:** **Đề xuất `CONDITIONALLY_CLOSED`** *(chờ quyết định HITL của Người dùng; chưa mở khóa hoặc tự phê duyệt `BG4`)*
