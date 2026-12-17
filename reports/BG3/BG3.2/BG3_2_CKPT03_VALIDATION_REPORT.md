# BG3.2 – CKPT-03: BÁO CÁO KIỂM CHỨNG RÀ SOÁT SỐ LƯỢNG & GIÁ TRỊ ĐƠN HÀNG (VALIDATION REPORT)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Checkpoint:** `CKPT-03 – Quantity & Order Value Review (CR-04, CR-05, CR-06)`  
**Phiên bản:** `v1.0` | **Thời điểm kiểm chứng:** `16/12/2026 15:38 (UTC+7)`  
**Scripts & Execution Logs:**
- Phân tích & sinh Exception Register: [BG3_2_ckpt03_review.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_ckpt03_review.py) | [BG3_2_ckpt03_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt03_execution_log.txt) (`67,32s`)
- Kiểm chứng độc lập: [BG3_2_ckpt03_validate.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_ckpt03_validate.py) | [BG3_2_ckpt03_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt03_validation_log.txt) (`0,74s`)

**TRẠNG THÁI HIỆN TẠI:** **`READY_FOR_HUMAN_REVIEW`** *(Chỉ phân tích Read-Only; chưa thực thi `CR-04`, `CR-05`, `CR-06`; chưa tạo `QT-04`–`QT-06`; không tự phê duyệt `CKPT-03`)*

---

## 1. Kết quả 5 Kiểm tra Độc lập (`5/5 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng | Kết quả | Bằng chứng định lượng từ Python (`0,74s`) |
|---|---|---|---|
| **CK3-01** | Cấu trúc, độ phủ & tính không tự chọn của `BG3_2_CKPT03_EXCEPTION_REGISTER.csv` | **`PASS`** | **`495`** dòng (`CR-04`: `330` nhóm, `CR-05`: `20` khóa đa trị, `CR-06`: `145` đơn `10×`) × `15` cột, `0` ô trống, mã duy nhất `100%`, `hitl_status = PENDING_CKPT03_DECISION` trên `100%` dòng, mọi dòng đều liệt kê phương án khả nghịch mà không tự chọn. |
| **CK3-02** | Đối chiếu độc lập số liệu `CR-04`, `CR-05`, `CR-06` trực tiếp từ Phase 2 Parquet | **`PASS`** | Khớp `100%`: `CR-04A` (`242` dòng dư / `-76.860.000 VNĐ`), `CR-04` tổng `330` nhóm chuẩn hóa (`89` nhóm khác `qty`), `CR-05` (`3` khóa `Shared M:N`), `CR-06` (`65.020` đơn `1×` + `145` đơn `10×` + `0` lệch khác = `65.165` đơn; phần thổi phồng `9×` = `+854.253.000 VNĐ`). |
| **CK3-03** | Phân tách rõ `Evidence` / `Inference` / `INSUFFICIENT_EVIDENCE` & phương án đảo ngược | **`PASS`** | Đủ `9/9` dấu hiệu kiểm toán bắt buộc và bảng tác động tài chính tách bạch đơn `Đã giao` vs `Hủy`. |
| **CK3-04** | Xác nhận CHƯA thực thi `CR-04`/`05`/`06` & CHƯA tạo `QT-04`–`QT-07` hay thư mục Phase 3 | **`PASS`** | `data/quarantine/` giữ nguyên chỉ gồm `QT01..QT03` + `BG3_quarantine_manifest.csv`; `data/cleaned/` chỉ gồm `phase1_auto_safe` và `phase2_ckpt02_dedup`. |
| **CK3-05** | Bất biến SHA-256 trên toàn bộ **`59/59`** tệp nguồn, working copy & baseline `APPROVED` | **`PASS`** | Khớp `100%` SHA-256: `10/10` CSV nguồn + `11/11` Parquet Phase 1 + `11/11` Parquet Phase 2 + `6/6` tệp `QT-01..03` (Parquet+CSV) + `21/21` tài liệu/manifest baseline đã khóa. |

---

## 2. Dấu vân tay Kiểm toán (SHA-256) Sản phẩm CKPT-03

| Tệp đầu ra `CKPT-03 v1.0` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| [BG3_2_CKPT03_QUANTITY_ORDER_VALUE_REVIEW.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT03_QUANTITY_ORDER_VALUE_REVIEW.md) | `20,949` | `99f2ae09b791fe767978c4ad02f041e6825b368ddb022a9e0fc306963e2f77a3` |
| [BG3_2_CKPT03_EXCEPTION_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT03_EXCEPTION_REGISTER.csv) | `177,273` | `b84502dbea0523044010fafdf65245de55cb81cca321dc772cf559a20b934d41` |

---

**TRẠNG THÁI CUỐI:** **`CKPT-03 Review = READY_FOR_HUMAN_REVIEW`**.  
*Không tự phê duyệt `CKPT-03`; dừng lại chờ quyết định lựa chọn phương án của Người dùng.*
