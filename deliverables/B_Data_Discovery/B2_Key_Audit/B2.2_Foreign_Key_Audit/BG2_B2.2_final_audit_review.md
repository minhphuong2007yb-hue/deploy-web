# BÁO CÁO HIỆU CHỈNH KIỂM ĐỊNH CUỐI – B2.2 FINAL AUDIT REVIEW (`v1.1`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Data Discovery (`BG2` / Nhiệm vụ `B2.2 – Foreign Key Audit & Referential Integrity`)  
**Ngày hiệu chỉnh:** `16/12/2026` | **Vai trò:** Senior Data Engineer & Database Integrity Auditor  
**Phiên bản lưu trữ đối chiếu:** Toàn bộ 6 tệp B2.2 `v1.0` được bảo toàn nguyên vẹn byte-for-byte tại [v1.0_archive/](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/v1.0_archive/)  
**Trạng thái cuối:** **`B2.2 = READY_FOR_HUMAN_REVIEW`** *(Không chạy B2.3 hay BG3; không tự phê duyệt toàn bộ BG2; 0 thay đổi trên 10 CSV gốc)*  

---

## 1. Mục tiêu Hiệu chỉnh & Nguyên tắc Bảo toàn Bằng chứng

Đợt hiệu chỉnh kiểm định độc lập (`v1.0` $\rightarrow$ `v1.1`) chuẩn hóa lại **thuật ngữ học thuật và cách diễn giải phân loại** trong bộ hồ sơ B2.2 mà **giữ nguyên 100% toàn bộ các số đếm đã được kiểm chứng bằng Python** ở `scripts/BG2/B2.2_foreign_key_audit.py` (không làm lại phép tính hay tự ý thay đổi số liệu).

---

## 2. Chi tiết 3 Nhóm Hiệu chỉnh Trọng yếu

### 2.1. Hiệu chỉnh Phân loại Cardinality (`REL-02` và `REL-04`)
Phân định rạch ròi 3 khái niệm khác nhau về trùng lặp khóa trên tập khóa giao nhau:
- **Duplicate Parent Key (`common_keys_multi_left`):** Khóa xuất hiện $>1$ lần ở bảng cha.
- **Duplicate Child Key (`common_keys_multi_right`):** Khóa xuất hiện $>1$ lần ở bảng con.
- **Shared Duplicated Join Key / Shared M:N Key (`common_keys_multi_both_M_to_N`):** **CHỈ gọi là `shared M:N key` khi CÙNG MỘT giá trị khóa xuất hiện $>1$ lần ở CẢ HAI PHÍA đồng thời.**

| Mã quan hệ | Cặp bảng & Chế độ | Nhãn cũ tại `v1.0` | Nhãn đã hiệu chỉnh tại `v1.1` | Số đếm giữ nguyên (Python Verified) |
|---|---|---|---|---|
| `REL-01` | `sessions – events` (`RAW_TO_RAW`) | `Many-to-Many (M:N)` | `Many-to-Many (M:N - 707 shared M:N keys)` | `parent_dup = 3.175`, `child_dup = 353.591`, **`shared M:N = 707`**, fan-out `+4.621` |
| **`REL-02`** | **`sessions – orders` (`RAW_TO_RAW`)** | ~~`Many-to-Many (M:N)`~~ | **`Raw parent-key duplication / mixed cardinality (0 shared M:N keys)`** | `parent_dup = 126`, `child_dup = 150`, **`shared M:N = 0`** *(126 và 150 không giao nhau)*, fan-out `+126` |
| **`REL-02`** | **`sessions – orders` (sau dedup)** | ~~`One-to-Many (1:N)`~~ | **`One-to-Zero-or-One (1:0..1) ở cấp session đối với tập đơn hàng sau dedup`** *(khi chỉ dedup cha, `orders` còn 150 dòng trùng con)* | `65.165` phiên có đúng 1 đơn; `1.908.247` phiên có 0 đơn |
| `REL-03` | `orders – order_items` (`RAW_TO_RAW`) | `Many-to-Many (M:N)` | `Many-to-Many (M:N - 91 shared M:N keys)` | `parent_dup = 150`, `child_dup = 40.917`, **`shared M:N = 91`**, fan-out `+272` |
| **`REL-04`** | **`orders – returns` (`RAW_TO_RAW`)** | ~~`Many-to-Many (M:N)`~~ | **`Raw parent-key duplication (0 shared M:N keys)`** | `parent_dup = 9`, `child_dup = 181`, **`shared M:N = 0`** *(9 và 181 không giao nhau)*, fan-out `+9` |
| **`REL-04`** | **`orders – returns` (`DISTINCT_PARENT_KEY`)** | `One-to-Many (1:N)` | **`One-to-Many (1:N)`** | `parent_dup = 0`, `child_dup = 181`, **`shared M:N = 0`**, fan-out `+0` |
| `REL-05A/B` | `order_items – returns` (`raw` & `UPPER(size)`) | `Many-to-Many (M:N)` | `Many-to-Many (M:N - 3 shared M:N keys)` | `left_dup = 20`, `right_dup = 3`, **`shared M:N = 3`**, fan-out `+23` |

### 2.2. Hiệu chỉnh Tên nhóm Ngoại lệ (`BG2_B2.2_orphan_records.csv` & Báo cáo chính)
Tách rạch ròi 2 nhóm ngoại lệ (bổ sung cột `exception_group` trong `BG2_B2.2_orphan_records.csv`), **không gọi 19 dòng lệch khóa ghép là orphan FK đơn cột**:
- **`Single-column FK Orphan`:** **`0`** bản ghi trên toàn bộ **12/12** quan hệ FK đơn cột.
- **`Composite Key Mismatch`:** **`19`** bản ghi `returns` không khớp ở khóa ghép nguyên bản `order_id + sku + size (raw)` do chữ thường `size` ở `order_items`.
- **Sau chuẩn hóa tạm `UPPER(TRIM(size))`:** **`0` unmatched**, nhưng vẫn còn **`3` shared M:N composite keys** và **`+23` dòng fan-out** (`5.868` vs `5.845`).

### 2.3. Hiệu chỉnh Kết luận Referential Integrity (Reference Existence vs. FK Constraint Readiness)
- **Reference Existence:** Cả **12/12 quan hệ FK đơn cột đạt `100% Reference Existence`** (`0` Single-column FK Orphan, xác minh độc lập `indep=True`).
- **FK Constraint Readiness:** Tuy nhiên, **4/12 quan hệ CHƯA ĐỦ ĐIỀU KIỆN triển khai ràng buộc `FOREIGN KEY` chính thức (FK constraint)** trên dữ liệu gốc do bảng cha còn trùng khóa chính (`duplicate primary keys`), bắt buộc xử lý khử trùng bảng cha tại BG3 trước khi áp dụng ràng buộc:
  1. `events` $\rightarrow$ `sessions` (`+4.621` dòng fan-out do trùng `session_id`)
  2. `orders` $\rightarrow$ `sessions` (`+126` dòng fan-out do trùng `session_id`)
  3. `order_items` $\rightarrow$ `orders` (`+272` dòng fan-out do trùng `order_id`)
  4. `returns` $\rightarrow$ `orders` (`+9` dòng fan-out do trùng `order_id`)

---

## 3. Xác nhận Bảo toàn 100% Các Kết quả Đã Kiểm chứng bằng Python

Đối chiếu tự động xác nhận **0 thay đổi** trên toàn bộ 8 con số kiểm chứng cốt lõi giữa `v1.0_archive/` và bản hiệu chỉnh `v1.1`:

| Chỉ số đã kiểm chứng bằng Python | Giá trị `v1.0` | Giá trị `v1.1` | Trạng thái bảo toàn |
|---|---:|---:|:---:|
| Số Single-column FK Orphan trên 12/12 FK | `0` | `0` | **KHỚP 100%** |
| Fan-out Raw Parent: `events → sessions` | `+4.621` | `+4.621` | **KHỚP 100%** |
| Fan-out Raw Parent: `orders → sessions` | `+126` | `+126` | **KHỚP 100%** |
| Fan-out Raw Parent: `order_items → orders` | `+272` | `+272` | **KHỚP 100%** |
| Fan-out Raw Parent: `returns → orders` | `+9` | `+9` | **KHỚP 100%** |
| Số `Composite Key Mismatch` raw (`order_id + sku + size`) | `19` | `19` | **KHỚP 100%** |
| Số `shared M:N composite keys` sau `UPPER(TRIM(size))` | `3` | `3` | **KHỚP 100%** |
| Fan-out `returns LEFT JOIN order_items` sau `UPPER(TRIM(size))` | `+23` | `+23` | **KHỚP 100%** |

---

## 4. Danh mục Tệp Đã Tạo / Cập nhật & Lưu trữ Phiên bản

- **Lưu trữ bảo toàn `v1.0`:** 6 tệp nguyên bản tại `deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/v1.0_archive/` (SHA-256 verified).
- **Tạo mới:** `BG2_B2.2_final_audit_review.md` (tài liệu này) & `deliverables/B_Data_Discovery/VERSION_HISTORY.md`.
- **Cập nhật (`v1.1`):** `BG2_B2.2_foreign_key_audit_report.md`, `BG2_B2.2_cardinality_analysis.csv`, `BG2_B2.2_join_fanout_risk.csv`, `BG2_B2.2_orphan_records.csv`, `DELIVERY_MANIFEST.md`, `BG10_Governance_and_Logs/BG10_AI_usage_log.md` (`LOG-09`).

**TRẠNG THÁI CUỐI: `B2.2 = READY_FOR_HUMAN_REVIEW`.** *(Chưa chạy B2.3 hay BG3; không tự phê duyệt toàn bộ BG2).*
