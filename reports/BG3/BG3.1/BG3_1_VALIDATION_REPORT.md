# BG3.1 – BÁO CÁO KIỂM CHỨNG ĐẶC TẢ QUY TẮC LÀM SẠCH & CÁCH LY (VALIDATION REPORT)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Nhiệm vụ:** `BG3.1 – Cleaning Rules & Quarantine Specification`  
**Phiên bản:** `v1.0` | **Thời điểm kiểm chứng:** `16/12/2026 14:53 (UTC+7)`  
**Script kiểm chứng độc lập:** [BG3_1_validate_specification.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_1_validate_specification.py)  
**Nhật ký thực thi (Execution Log):** [BG3_1_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_1_execution_log.txt)  
**Trạng thái hiện tại:** **`APPROVED` (`USER – HITL`, `16/12/2026 14:59 UTC+7`)** *(khóa baseline `BG3.1 v1.0`; không coi là phê duyệt `BG3.2`; chưa triển khai `BG3.2`)*  

---

## 1. Phạm vi Kiểm chứng

Kiểm tra tự động bằng Python (`0,03s`) **chỉ tập trung vào cấu trúc, tính nhất quán, đồ thị phụ thuộc (DAG), độ phủ bằng chứng BG2 và tuân thủ ràng buộc không sửa dữ liệu** của bộ đặc tả `BG3.1`. Tuyệt đối không chạy làm sạch dữ liệu, không đọc nội dung CSV lớn và không chạy lại kiểm toán BG2.

---

## 2. Kết quả 8 Kiểm tra Cấu trúc & Nhất quán (`8/8 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng | Kết quả | Bằng chứng định lượng từ Python |
|---|---|---|---|
| **SPEC-01** | Cấu trúc & tính đầy đủ của `BG3_1_CLEANING_RULES_REGISTER.csv` | **`PASS`** | `22` quy tắc (`CR-01`–`CR-22`) × `15` cột chuẩn, `100%` mã quy tắc duy nhất, `0` ô trống. |
| **SPEC-02** | Phân loại đúng 3 nhóm chuẩn & đồng bộ trạng thái HITL | **`PASS`** | `AUTO_SAFE = 7` (`CR-08`–`CR-14`), `QUARANTINE_PENDING_HITL = 7` (`CR-01`–`CR-07`), `BLOCKED = 8` (`CR-15`–`CR-22`); `0` nhãn lạ, `0` xung đột trạng thái HITL. |
| **SPEC-03** | Tuân thủ 6 ràng buộc không sửa đổi bắt buộc | **`PASS`** | `6/6` ràng buộc đạt 100%: `order_items.qty` (`CR-04`, cấm xóa `242` dòng / `76,86 triệu VNĐ`), `orders.total` (`CR-06`, cấm sửa `145` đơn 10× / `+854,25 triệu VNĐ`), Duplicate PK `sessions`/`events`/`orders` (`CR-01..03`, cấm tự xóa & tạo FK trước `CKPT-02`), `events.event_ts` (`CR-15`, `BLOCKED` `98.269` cặp), `spend_vnd NULL` (`CR-16`, `BLOCKED` `33` dòng không điền `0`), `returns` (`CR-17/18`, `BLOCKED` `return_qty` & `refund_amount`). |
| **SPEC-04** | Nhất quán giữa Rules Register & Quarantine Specification | **`PASS`** | `7/7` quy tắc `QUARANTINE_PENDING_HITL` khớp 1-1 với `QT-01`–`QT-07` trong `BG3_1_QUARANTINE_SPEC.md`; đủ `16` trường metadata audit trail (`source_row_id`, `source_file_sha256`, `restorable_flag`, `restore_instruction`), 2 chế độ cách ly và bộ bảo vệ `QT-PARSE-ERR`. |
| **SPEC-05** | Đồ thị phụ thuộc (DAG) không chu trình & Mermaid hợp lệ | **`PASS`** | Thuật toán Kahn xác nhận sắp xếp topo đủ `22/22` nút (`0` chu trình, `0` mã phụ thuộc không tồn tại); đủ `4/4` Checkpoint (`CKPT-01`–`CKPT-04`); `1/1` khối Mermaid `flowchart TD` hợp lệ cú pháp. |
| **SPEC-06** | Độ phủ `100%` bằng chứng ngoại lệ từ BG2 | **`PASS`** | Phủ `13/13` mã ngoại lệ BG2 (`EXC-B23-01`–`07` và `EXC-B24-01`–`06`) và `11/11` cột gắn `UNKNOWN / NEEDS_CONFIRMATION` trong `BG2_B2.6_data_dictionary.csv`. |
| **SPEC-07** | Đảm bảo CHƯA triển khai `BG3.2` | **`PASS`** | `0` tệp dữ liệu sạch hay dữ liệu cách ly trong `data/cleaned/` và `data/quarantine/` (chỉ có tệp `README.md` tạo khung từ `LOG-03`). |
| **SPEC-08** | Bất biến `10/10` CSV nguồn & `8/8` baseline BG2 `APPROVED` | **`PASS`** | `10/10` CSV nguồn khớp nguyên vẹn kích thước byte gốc; `4/4` tệp `B2.5 v1.1.1` và `4/4` tệp `B2.6 v1.0` khớp `100%` SHA-256 đã khóa. |

---

## 3. Dấu vân tay Kiểm toán (SHA-256) Các Tệp Đặc tả BG3.1

| Tệp đặc tả `BG3.1 v1.0` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| [BG3_1_CLEANING_RULES_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.1/BG3_1_CLEANING_RULES_REGISTER.csv) | `22,050` | `68b0d336b494692b5bb48bf65cb8f024538c1bfde7a67e0f2f915b660512f9d7` |
| [BG3_1_QUARANTINE_SPEC.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.1/BG3_1_QUARANTINE_SPEC.md) | `12,622` | `ed4b996547c355f061419ae9e72bacadbd1c8e200590852a8819f30c913dce62` |
| [BG3_1_CLEANING_PLAN.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.1/BG3_1_CLEANING_PLAN.md) | `11,674` | `10c622b852ff80e305d1e6384b16874a0f63c04d647ebf09d22c11480f850e91` |

---

## 4. Các Điểm Cần Người dùng Quyết định Trước Khi Chuyển Sang `BG3.2`

1. **`CKPT-01`:** Phê duyệt bộ đặc tả `BG3.1 v1.0` và xác nhận đóng `AUD-07` (`B1–B2.4` & `BG1`) để mở khóa `PHASE 0` & `PHASE 1 (AUTO_SAFE)`.
2. **`CKPT-02`:** Phê duyệt trích tách `4.000` sessions, `6.000` events, `150` orders trùng toàn dòng sang `QT-01..03` (`CR-01`–`CR-03`) nhằm mở khóa `4/12` FK constraint.
3. **`CKPT-03`:** Chốt chính sách IT/Nghiệp vụ cho `CR-04` (`order_items`: Phương án A `order_item_surrogate_id` vs Phương án B `SUM(qty)`), `CR-05` (`3` khóa M:N), và `CR-06` (`145` đơn `10×` dùng `total_validated`).
4. **`CKPT-04`:** Chốt cách xử lý phạm vi ngày `2026-01-01` và cụm `2025-12-31` (`CR-07`).

**TRẠNG THÁI CUỐI CÙNG: `BG3.1 v1.0 = APPROVED` (`USER – HITL`, `16/12/2026 14:59 UTC+7`).**  
*Phiên bản đặc tả `BG3.1 v1.0` đã được khóa bằng SHA-256 (xem Sổ đăng ký SHA-256 tại `C_Data_Cleaning/VERSION_HISTORY.md`); việc phê duyệt `BG3.1` KHÔNG cấu thành phê duyệt thực thi `BG3.2`; chưa triển khai `BG3.2` trong lượt này.*
