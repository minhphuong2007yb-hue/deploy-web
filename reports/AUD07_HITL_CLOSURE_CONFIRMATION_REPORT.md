# BÁO CÁO XÁC NHẬN PHÊ DUYỆT HITL & ĐÓNG `AUD-07` (`AUD-07 = CLOSED`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Thời điểm phê duyệt:** `16/12/2026 16:36 UTC+7`  
**Người phê duyệt:** Người dùng (`USER – HITL`)  
**Kết luận chính thức:**
- **`6/6` sản phẩm đạt `APPROVED` (`USER – HITL`):** `BG1 v1.1.2`, `B1`, `B2.1`, `B2.2 v1.1`, `B2.3 v1.1`, `B2.4 v1.1`
- **`AUD-07 = CLOSED`**
- **`BG3.2 = CONDITIONALLY_CLOSED`** *(giữ nguyên)*
- **`BG4 = NOT_STARTED [LOCKED]`** *(giữ nguyên; chưa mở khóa và chưa chạy phân tích `BG4`)*

---

## 1. Xác nhận 6/6 Sản phẩm Đạt `APPROVED` & Khóa SHA-256 Baseline

| STT | Sản phẩm | Phiên bản | Số tệp khóa SHA-256 | Sổ đăng ký SHA-256 | Trạng thái |
|---|---|---|---:|---|---|
| 1 | **BG1 – Planning** | `v1.1.2` | `9` | [A_Planning/VERSION_HISTORY.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/A_Planning/VERSION_HISTORY.md) | **`APPROVED` (`USER – HITL`)** |
| 2 | **B1 – Data Profiling** | `v1.0` | `7` | [B_Data_Discovery/VERSION_HISTORY.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/VERSION_HISTORY.md) | **`APPROVED` (`USER – HITL`)** |
| 3 | **B2.1 – Primary Key Audit** | `v1.0` | `4` | [B_Data_Discovery/VERSION_HISTORY.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/VERSION_HISTORY.md) | **`APPROVED` (`USER – HITL`)** |
| 4 | **B2.2 – Foreign Key Audit** | `v1.1` | `7` | [B_Data_Discovery/VERSION_HISTORY.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/VERSION_HISTORY.md) | **`APPROVED` (`USER – HITL`)** |
| 5 | **B2.3 – Data Reconciliation** | `v1.1` | `7` | [B_Data_Discovery/VERSION_HISTORY.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/VERSION_HISTORY.md) | **`APPROVED` (`USER – HITL`)** |
| 6 | **B2.4 – Customer Journey** | `v1.1` | `7` | [B_Data_Discovery/VERSION_HISTORY.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/VERSION_HISTORY.md) | **`APPROVED` (`USER – HITL`)** |
| — | **Tổng cộng** | — | **`41`** | Đối chiếu khớp `41/41` trước/sau khóa | **`6/6 APPROVED`; `AUD-07 = CLOSED`** |

---

## 2. Kiểm chứng Tính Toàn vẹn & Ràng buộc Tuân thủ

1. **SHA-256 trước/sau đăng ký baseline:** Khớp **`41/41`** tệp deliverables (`BG1 v1.1.2` + `B1–B2.4`), `0` tệp bị sửa nội dung.
2. **Bảo toàn dữ liệu gốc & baseline trước đó:** `10/10` CSV trong `data/raw/` và toàn bộ baseline đã `APPROVED` (`B2.5 v1.1.1`, `B2.6 v1.0`, `BG3.1 v1.0`, `Phase 1–3`, `QT-01..06`, `CKPT-04`) bất biến 100%.
3. **Không tự chuyển đổi KPI:** `KPI-08B` (Unit Return Rate) và `KPI-21` (POAS / Marketing Profit) giữ nguyên **`BLOCKED`**.
4. **Trạng thái Gate:** `BG1 = APPROVED`, `BG2 = APPROVED`, `BG3.2 = CONDITIONALLY_CLOSED`, `BG4 = NOT_STARTED [LOCKED]`.

---

## 3. Các Ngoại lệ & Hạng mục `OPEN / BLOCKED` Còn Tồn tại

- **`CR-07` (`OPEN`):** `2` đơn ngày `01/01/2026` (`DH0065164`, `DH0065165`) còn nguyên trong `orders.parquet`; `BG4` bắt buộc lọc `2024–2025` ở tầng truy vấn, không xóa dòng.
- **`CR-15..CR-22` (`BLOCKED`):** Giữ nguyên `33` dòng `spend_vnd = NULL` (chỉ chạy độ nhạy riêng), `98.269` cặp `event_ts` đảo thứ tự (`CR-16`), `86,25%` `sessions.customer_id = NULL`, thiếu `return_qty` (`KPI-08B`), thiếu `COGS` & chi phí logistics ngược (`KPI-21`), thiếu `delivery_date` (dùng `order_ts` làm proxy), và các cờ kiểm soát trong `product_reviews`/`customers.first_order_date`.
- **Hợp đồng `CR-05`:** Bắt buộc nối `returns ↔ order_items` qua `order_items_preagg_by_sku_size.parquet` và `returns_preagg_by_sku_size.parquet`.
- **Cổng `BG4`:** Đang ở trạng thái **`NOT_STARTED [LOCKED]`** — chờ lệnh mở khóa `BG4` riêng từ Người dùng (`USER – HITL`).
