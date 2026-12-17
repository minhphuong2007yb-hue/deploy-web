# BÁO CÁO XÁC NHẬN ĐÓNG GIAI ĐOẠN BG3.2 (CLOSURE ACKNOWLEDGEMENT)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục C – Data Cleaning (`BG3.2`)  
**Thời điểm ghi nhận HITL:** `16/12/2026 16:29 UTC+7`  
**Người phê duyệt:** Người dùng (`USER – HITL`)  
**Kết luận chính thức:**
- **`CKPT-04 = PASS`** *(5/5 kiểm tra độc lập)*
- **`BG3.2 = CONDITIONALLY_CLOSED`**

---

## 1. Quyết định Phê duyệt & Chốt Bộ Dữ liệu Chính thức

Căn cứ kết quả kiểm toán cuối cùng `CKPT-04` (`PASS 5/5`, xác minh `85/85` mã băm SHA-256), Người dùng (`USER – HITL`) chính thức phê duyệt đóng giai đoạn `BG3.2` với trạng thái **`CONDITIONALLY_CLOSED`** và chốt bộ dữ liệu làm việc chính thức cho các giai đoạn phân tích tiếp theo:

1. **Bộ dữ liệu làm việc chính thức (Official Working Dataset):**
   - Thư mục: `data/cleaned/phase3_ckpt03/` (`11` bảng chính + `2` bảng tiền tổng hợp `*_preagg_by_sku_size.parquet` = `13` tệp Parquet).
   - Manifest khóa: [BG3_2_phase3_ckpt03_run_manifest.json](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json) (`13/13` tệp khớp `output_sha256` 100%).
2. **Hồ sơ Quarantine (`QT-01..QT-06`):**
   - Thư mục: `data/quarantine/` (`12/12` tệp `.parquet` + `.csv` cho `QT-01` đến `QT-06`, tổng `11.019` bản ghi có `quarantine_record_id` duy nhất toàn cục và `restore_mapping`, `0` `QT-07`).
3. **Hợp đồng Tiền tổng hợp (`CR-05`):**
   - Tài liệu: [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md) (`SHA-256: 130e7e54c080d9f65eb28da12c91bfd5ba3b467e5417bafc0620a64efda30a5f`).

---

## 2. Sổ Khóa SHA-256 Hồ sơ `CKPT-04` (Đã Phê duyệt `PASS`)

| Tệp bàn giao `CKPT-04` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| [BG3_2_CKPT04_FINAL_VALIDATION_REPORT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT04_FINAL_VALIDATION_REPORT.md) | `10,754` | `29edf2b2ec491ae666cf24d029401961d8d8c4491eb2c11e174ca188192bf8d4` |
| [BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv) | `7,328` | `e8a7248dc8df1cdbc733b3cc7ab4d0489530ec508833a0370e829833e2e7a1f4` |
| [BG3_2_CKPT04_VALIDATION_METRICS.json](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT04_VALIDATION_METRICS.json) | `5,167` | `de3f1a2808227936bc603549773e8f82c7799528158c39b527451d548ba7694d` |
| [BG3_2_CKPT04_execution_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_CKPT04_execution_log.txt) | `2,134` | `5e4e8e437ff279d17510c3c6b45b268f9bb35c291fa560e2516e3a549fa237df` |

---

## 3. Bảy Điều kiện Bắt buộc Đi kèm (`CONDITIONALLY_CLOSED`)

1. **Giữ nguyên trạng thái ngoại lệ:** Bảo toàn `CR-07 = OPEN` và `CR-15..CR-22 = BLOCKED`.
2. **Bảo toàn `AUD-07 = OPEN`:** Không tự đánh dấu `BG1` hoặc `B1–B2.4` là `APPROVED` khi chưa có quyết định HITL riêng của Người dùng.
3. **Lọc kỳ `2024–2025` ở tầng truy vấn:** `BG4` chỉ phân tích kỳ `01/01/2024 – 31/12/2025`; bắt buộc lọc loại `2` đơn `2026-01-01` (`DH0065164`, `DH0065165`) ở tầng truy vấn, **tuyệt đối không xóa dữ liệu**.
4. **Tuân thủ Hợp đồng Tiền tổng hợp:** Mọi phép nối `returns ↔ order_items` ở `BG4+` bắt buộc tuân thủ [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md) (JOIN trên `order_items_preagg_by_sku_size` và `returns_preagg_by_sku_size` theo `(order_id, sku, size_normalized)`).
5. **Giới hạn diễn giải `orders.total_validated`:** Không dùng `orders.total_validated` như số tiền thực thu đã xác minh từ cổng thanh toán/COD; luôn ghi nhận đây là giá trị tính toán theo công thức `subtotal - discount + shipping_fee`.
6. **Cấm suy diễn trường `BLOCKED`:** Không tự nội suy, điền giả (`spend_vnd = 0`), sửa ngược (`return_qty = refund_amount / unit_price`), hay tự gộp định danh đối với các trường thuộc `CR-15..CR-22`.
7. **Bất biến Baseline:** Không chỉnh sửa 10 CSV gốc trong `data/raw/` hoặc bất kỳ baseline nào đã được `APPROVED` (`B2.5 v1.1.1`, `B2.6 v1.0`, `BG3.1 v1.0`, `Phase 1`, `Phase 2`, `Phase 3`, `QT-01..06`).
