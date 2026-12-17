# BG3.2 – BÁO CÁO KIỂM CHỨNG THỰC THI PHASE 0 & PHASE 1 (`AUTO_SAFE`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Phạm vi:** `BG3.2 – Phase 0 (CR-13) & Phase 1 AUTO_SAFE (CR-08..CR-12, CR-14)`  
**Run ID:** `BG3_2_P0_P1_20261216_150808` | **Ngày thực thi:** `16/12/2026 15:08–15:09 (UTC+7)`  
**Cơ sở baseline áp dụng:** `BG3.1 v1.0 APPROVED (USER – HITL, 16/12/2026 14:59)`  
**Script & Execution Logs:**
- Pipeline thực thi: [BG3_2_phase0_phase1_auto_safe.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_phase0_phase1_auto_safe.py) | [BG3_2_phase1_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_phase1_execution_log.txt) (`27,45s`)
- Kiểm chứng độc lập: [BG3_2_phase1_validate.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_phase1_validate.py) | [BG3_2_phase1_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_phase1_validation_log.txt) (`13,98s`)
- Machine-readable manifests: [BG3_2_phase1_run_manifest.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase1_auto_safe/BG3_2_phase1_run_manifest.json) | [BG3_2_phase1_validation_metrics.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase1_auto_safe/BG3_2_phase1_validation_metrics.json)

**TRẠNG THÁI HIỆN TẠI:** **`APPROVED` (`USER – HITL`, `16/12/2026 15:13 UTC+7`)** *(khóa baseline `BG3.2 Phase 0–1 AUTO_SAFE v1.0`; KHÔNG phê duyệt Phase 2 và KHÔNG cho phép xóa bản ghi khỏi dữ liệu chính; Phase 2 dừng ở trạng thái chờ quyết định HITL `CKPT-02`)*

---

## 1. Kết quả 6 Kiểm tra Độc lập Bắt buộc (`6/6 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng | Kết quả | Bằng chứng định lượng thực tế từ Python |
|---|---|---|---|
| **VAL-01** | Đối chiếu số dòng trước/sau từng bảng (`0` xóa, `0` dedup) | **`PASS`** | `10/10` bảng gốc khớp tuyệt đối: **`4.534.646`** dòng raw `==` **`4.534.646`** dòng working copy (`0` sai lệch) + **`731`** dòng `vn_calendar_2024_2025`. |
| **VAL-02** | Bảo toàn `64/64` cột gốc từng phần tử & siêu dữ liệu `CR-13` | **`PASS`** | Khớp `100%` từng giá trị & vị trí `NULL` trên cả **`64/64`** cột gốc của `10` bảng (`0` sai lệch); `source_row_id` đúng `1..N` và `source_file_sha256` khớp `10/10` bảng. |
| **VAL-03** | Kiểu dữ liệu, `NULL`, giá trị chuẩn hóa & logic dẫn xuất (`CR-08`–`CR-12`) | **`PASS`** | `CR-08` (`237.120` dòng phút + `1.740.292` ISO, `0` lỗi parse), `CR-09` (`18 → 9` kênh, `7.646` dòng chuẩn hóa, `0` NULL), `CR-10` (`10 → 5` size `{S,M,L,XL,XXL}`, `394` dòng chuẩn hóa, `0` NULL), `CR-11` (`0` NULL, giữ `2` đơn + `5` events ngày `2026-01-01`), `CR-12` (`65.315/65.315` khớp `100%` quy tắc `shipping_fee` `299.000 VNĐ`, `0` sai lệch). |
| **VAL-04** | Chứng minh KHÔNG thực thi `CR-01`–`CR-07`, `CR-15`–`CR-22` & KHÔNG ghi Quarantine | **`PASS`** | Toàn bộ ngoại lệ giữ nguyên `100%`: `sessions` `4.000` dup, `events` `6.000` dup, `orders` `150` dup, `order_items` `242` full-row dup, `orders.total` `10×` `145` đơn (`145` dòng raw), `spend_vnd NULL` `33` dòng, `sessions.customer_id NULL` `1.705.614` dòng; `0` cột Phase 2/`BLOCKED` bị tạo; **`0`** tệp dữ liệu trong `data/quarantine/`. |
| **VAL-05** | Nhất quán lịch B2.5 (`CR-14`) & `LEFT JOIN` `0` fan-out trên `5/5` bảng | **`PASS`** | `vn_calendar_2024_2025` có `731` ngày duy nhất, `24` ngày đôi, `2` Black Friday lịch tham chiếu Hoa Kỳ (`2024-11-29`, `2025-11-28`), `42` ngày siêu sale nội bộ; chạy `pd.merge(..., how="left")` thực tế trên `5/5` bảng cho **`0` dòng fan-out** và bảo toàn đúng `2` đơn + `5` events ngày `2026-01-01`. |
| **VAL-06** | Xác minh SHA-256 của `10` CSV nguồn & `12` tệp baseline `APPROVED` | **`PASS`** | `10/10` CSV nguồn khớp SHA-256 trước/sau và kích thước byte gốc; `12/12` tệp baseline `APPROVED` (`B2.5 v1.1.1` `4/4`, `B2.6 v1.0` `4/4`, `BG3.1 v1.0` `4/4`) bất biến `100%`. |

---

## 2. Đối chiếu Trước / Sau Từng Bảng Làm việc (`data/cleaned/phase1_auto_safe/`)

| Bảng | Số dòng Raw | Số dòng Working | Chênh lệch dòng | Cột Raw → Working | Cột mới được thêm (`AUTO_SAFE` ONLY) | Dung lượng Parquet | Toàn vẹn cột gốc |
|---|---:|---:|---:|---:|---|---:|---|
| `campaigns` | `56` | `56` | `0` | `6 → 8` | `source_row_id`, `source_file_sha256` | `7,388 B` | `100%` |
| `ad_daily_spend` | `3,677` | `3,677` | `0` | `5 → 7` | `source_row_id`, `source_file_sha256` | `75,700 B` | `100%` |
| `sessions` | `1,977,412` | `1,977,412` | `0` | `10 → 16` | `source_row_id`, `source_file_sha256`, `session_start_ts_std`, `is_minute_precision_only`, `session_date`, `traffic_channel_normalized` | `57,261,337 B` | `100%` |
| `events` | `2,309,330` | `2,309,330` | `0` | `4 → 7` | `source_row_id`, `source_file_sha256`, `event_date` | `44,016,998 B` | `100%` |
| `orders` | `65,315` | `65,315` | `0` | `10 → 14` | `source_row_id`, `source_file_sha256`, `order_date`, `freeship_eligible_value` | `2,582,803 B` | `100%` |
| `order_items` | `122,968` | `122,968` | `0` | `5 → 8` | `source_row_id`, `source_file_sha256`, `size_normalized` | `1,620,282 B` | `100%` |
| `products` | `64` | `64` | `0` | `5 → 7` | `source_row_id`, `source_file_sha256` | `6,706 B` | `100%` |
| `customers` | `38,369` | `38,369` | `0` | `6 → 8` | `source_row_id`, `source_file_sha256` | `579,749 B` | `100%` |
| `returns` | `5,845` | `5,845` | `0` | `7 → 9` | `source_row_id`, `source_file_sha256` | `141,831 B` | `100%` |
| `product_reviews` | `11,610` | `11,610` | `0` | `6 → 8` | `source_row_id`, `source_file_sha256` | `252,328 B` | `100%` |
| **Tổng 10 bảng nguồn** | **`4,534,646`** | **`4,534,646`** | **`0`** | **`64 → 92`** | `20` cột lineage (`CR-13`) + `8` cột chuẩn hóa/dẫn xuất (`CR-08..12`) | **`106,545,122 B`** | **`100%`** |
| `vn_calendar_2024_2025` *(B2.5)* | `731` | `731` | `0` | `19 → 21` | `source_row_id`, `source_file_sha256` | `24,338 B` | `100%` |

---

## 3. Chi tiết Số liệu Thực tế Của 7 Quy tắc `AUTO_SAFE` (`CR-08` – `CR-14`)

1. **`CR-13` (Staging Ingestion & Lineage):** Nạp thành công `10/10` bảng gốc (`4.534.646` dòng, `64` cột) và `vn_calendar_2024_2025` (`731` dòng, `19` cột), `0` lỗi parse, gắn đầy đủ `source_row_id` (`1..N`) và `source_file_sha256`.
2. **`CR-08` (`sessions.session_start`):** Chuẩn hóa `1.977.412` dòng sang `session_start_ts_std` (`2024-01-01 00:03:20` .. `2025-12-31 23:59:57`), `0` lỗi parse; gồm `1.740.292` dòng ISO chuẩn (`is_minute_precision_only=False`) và `237.120` dòng `DD/MM/YYYY HH:MM` (`is_minute_precision_only=True`); tạo `session_date` phủ đủ `731` ngày `2024–2025`.
3. **`CR-09` (`sessions.traffic_channel`):** Ánh xạ tất định `18` giá trị raw về đúng `9` nhãn kênh chuẩn; số dòng thực tế được chuẩn hóa chữ hoa/thường: **`7.646`** dòng; `0` giá trị NULL/không khớp.
4. **`CR-10` (`order_items.size`):** Chuẩn hóa `UPPER(TRIM(size))` từ `10` giá trị raw về đúng `5` nhãn `{S, M, L, XL, XXL}`; số dòng thực tế được chuẩn hóa: **`394`** dòng (`0,32%`); `0` lỗi; không gộp/xóa dòng trùng.
5. **`CR-11` (`orders.order_date`, `events.event_date`):** Dẫn xuất `65.315` `order_date` (`2024-01-01..2026-01-01`, bảo toàn `2` dòng `2026-01-01`) và `2.309.330` `event_date` (`2024-01-01..2026-01-01`, bảo toàn `5` dòng `2026-01-01`); `0` lỗi parse; giữ nguyên tuyệt đối `order_ts` và `event_ts` gốc.
6. **`CR-12` (`orders.freeship_eligible_value`):** Tính `subtotal - discount` trên `65.315` dòng (`0` NULL; Min `36.000`, Median `514.000`, Max `4.215.000 VNĐ`); phân rã **`51.290`** dòng `>= 299.000 VNĐ` (`shipping_fee == 0`) và **`14.025`** dòng `< 299.000 VNĐ` (`shipping_fee == 25.000`), **`0` dòng sai lệch (`100,00%` khớp quy tắc phí vận chuyển)**.
7. **`CR-14` (`vn_calendar_2024_2025` `LEFT JOIN` Verification):**

| Bảng nội bộ | Khóa nối | Số dòng trước JOIN | Số dòng sau `LEFT JOIN` | Fan-out | Khớp `2024–2025` | Ngoài phạm vi `2026-01-01` (bảo toàn) |
|---|---|---:|---:|---:|---:|---:|
| `ad_daily_spend` | `date` | `3,677` | `3,677` | **`0`** | `3,677` | `0` |
| `sessions` | `session_date` | `1,977,412` | `1,977,412` | **`0`** | `1,977,412` | `0` |
| `orders` | `order_date` | `65,315` | `65,315` | **`0`** | `65,313` | `2` |
| `returns` | `return_date` | `5,845` | `5,845` | **`0`** | `5,845` | `0` |
| `events` | `event_date` | `2,309,330` | `2,309,330` | **`0`** | `2,309,325` | `5` |

---

## 4. Xác nhận Bảo toàn `100%` Ngoại lệ Chưa Xử lý & Tính Bất biến SHA-256

- **Các ngoại lệ `QUARANTINE_PENDING_HITL` & `BLOCKED` còn nguyên vẹn trong working copy:**
  - Duplicate raw chưa bị chạm tới: `sessions` (`4.000`), `events` (`6.000`), `orders` (`150`), `order_items` (`242` full-row dups).
  - `orders.total` `10×`: còn nguyên `145` đơn (`145` dòng raw), cột `total_validated` chưa tạo.
  - `ad_daily_spend.spend_vnd`: còn nguyên `33` giá trị `NULL` (`0` dòng bị điền `0`).
  - `events.event_ts`: khớp 100% từng ký tự với `events.csv` gốc (`98.269` cặp đảo thứ tự giữ nguyên).
  - `returns`: không có cột `return_qty` tự bịa, `refund_amount` giữ nguyên 100%.
  - `sessions.customer_id`: còn nguyên `1.705.614` giá trị `NULL`.
  - `data/quarantine/`: **`0`** tệp dữ liệu được ghi.
- **SHA-256 `10/10` CSV nguồn (trước == sau thực thi):** khớp `10/10` (chi tiết trong `BG3_2_phase1_run_manifest.json`).
- **SHA-256 `12/12` tệp baseline `APPROVED` (`B2.5 v1.1.1`, `B2.6 v1.0`, `BG3.1 v1.0`):** khớp `12/12`.

---

**TRẠNG THÁI CUỐI:** **`BG3.2 Phase 0–1 (AUTO_SAFE) = APPROVED` (`USER – HITL`, `16/12/2026 15:13 UTC+7`)**.  
*Đã khóa working copy `data/cleaned/phase1_auto_safe/`, manifest, metrics và báo cáo kiểm chứng bằng SHA-256 (xem Sổ đăng ký SHA-256 tại `C_Data_Cleaning/VERSION_HISTORY.md`). Giữ nguyên `CR-01`–`CR-07` và `CR-15`–`CR-22`; **Phase 2 vẫn ở trạng thái chờ quyết định HITL (`READY_FOR_HUMAN_REVIEW` / `CKPT-02`)** và chưa được triển khai.*
