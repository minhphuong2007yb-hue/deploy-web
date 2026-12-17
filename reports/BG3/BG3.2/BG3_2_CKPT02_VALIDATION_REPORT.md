# BG3.2 – CKPT-02: BÁO CÁO KIỂM CHỨNG RÀ SOÁT TRÙNG LẶP (VALIDATION REPORT)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Checkpoint:** `CKPT-02 – Duplicate Review (CR-01, CR-02, CR-03)`  
**Phiên bản:** `v1.0` | **Thời điểm kiểm chứng:** `16/12/2026 15:22 (UTC+7)`  
**Scripts & Execution Logs:**
- Phân tích & sinh Register: [BG3_2_ckpt02_duplicate_review.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_ckpt02_duplicate_review.py) | [BG3_2_ckpt02_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt02_execution_log.txt) (`7,63s`)
- Kiểm chứng độc lập: [BG3_2_ckpt02_validate.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_ckpt02_validate.py) | [BG3_2_ckpt02_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt02_validation_log.txt) (`1,58s`)

**TRẠNG THÁI HIỆN TẠI:** **`READY_FOR_HUMAN_REVIEW`** *(Chỉ phân tích; chưa tạo dữ liệu Quarantine thực tế; chưa xóa/deduplicate; không thay đổi baseline `APPROVED`)*

---

## 1. Kết quả 5 Kiểm tra Độc lập (`5/5 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng | Kết quả | Bằng chứng định lượng từ Python |
|---|---|---|---|
| **CK2-01** | Cấu trúc, số lượng & tính duy nhất của `BG3_2_CKPT02_DUPLICATE_REGISTER.csv` | **`PASS`** | Đúng **`10.150`** dòng (`sessions`: `4.000`, `events`: `6.000`, `orders`: `150`) × `19` cột, `0` ô trống, `100%` duy nhất trên `(table_name, key_value)` và `(table_name, quarantine_source_row_id)`. |
| **CK2-02** | Kiểm chứng độc lập `df.equals()` từng phần tử cặp `(kept vs quarantine)` & cấu trúc khối đuôi | **`PASS`** | Trên cả `3/3` bảng (`sessions`, `events`, `orders`): `exact_df_equals = True` (trùng khớp tuyệt đối mọi cột gốc & dẫn xuất Phase 1 kể cả `NaN`), `all_kept_in_head = True`, `quar_is_exact_contiguous_tail = True` (`[1.973.413..1.977.412]`, `[2.303.331..2.309.330]`, `[65.166..65.315]`), và `head_100pct_unique_pk = True`. |
| **CK2-03** | Thiết kế Quarantine (`source_row_id`, `reason_code`, `original_row_hash`, `restore_mapping`) & `0` xung đột | **`PASS`** | `10.150/10.150` dòng (`100%`) là `EXACT_FULL_ROW_DUPLICATE`, `hash_match_exact = True` (`SHA-256` 64 ký tự), `reason_code` & `restore_mapping_spec` (`UNION_ALL(...)`) hợp lệ `100%`; `0` nhóm xung đột nội dung. |
| **CK2-04** | Xác nhận CHƯA tạo Quarantine thực tế & CHƯA chạy Phase 2 deduplication | **`PASS`** | `0` tệp dữ liệu trong `data/quarantine/` (chỉ có `README.md`); `data/cleaned/` chỉ chứa đúng thư mục `phase1_auto_safe` đã duyệt. |
| **CK2-05** | Bất biến SHA-256 trên toàn bộ **`36/36`** tệp nguồn & baseline `APPROVED` | **`PASS`** | `10/10` CSV nguồn khớp SHA-256; `11/11` Parquet Phase 0–1 khớp manifest; `3/3` tệp meta/báo cáo Phase 0–1 khớp SHA-256 khóa; `12/12` tệp baseline `BG2` (`B2.5`/`B2.6`) & `BG3.1` khớp SHA-256 khóa. |

---

## 2. Dấu vân tay Kiểm toán (SHA-256) Sản phẩm CKPT-02

| Tệp đầu ra `CKPT-02 v1.0` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| [BG3_2_CKPT02_DUPLICATE_REVIEW.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REVIEW.md) | `13,960` | `554301d7a91715c61b8d1cbc42a402e1b5a02bad7d31ea11bfb1c1ecb2dbd1ac` |
| [BG3_2_CKPT02_DUPLICATE_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REGISTER.csv) | `4,621,212` | `b636b5cdd68662363cbb0ffb0e5af963b06bbf0ff1a97293c21de96141304e91` |

---

**TRẠNG THÁI CUỐI:** **`CKPT-02 Duplicate Review = READY_FOR_HUMAN_REVIEW`**.  
*Không tự phê duyệt `CKPT-02`; chưa thực thi Phase 2 và chưa ghi dữ liệu vào `data/quarantine/`.*
