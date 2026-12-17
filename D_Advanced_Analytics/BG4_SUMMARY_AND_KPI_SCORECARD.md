# BG4 – TỔNG HỢP KPI SCORECARD & KẾT QUẢ PHÂN TÍCH NÂNG CAO (`D_ADVANCED_ANALYTICS`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục D – Advanced Analytics (`BG4`) | **Ngày hoàn thành:** `16/12/2026`  
**Working Dataset:** `data/cleaned/phase3_ckpt03/` *(lọc `2` đơn `2026-01-01` ở tầng truy vấn; tuân thủ `CR-05` Pre-Aggregation Contract)*.

---

## 1. Bảng Điểm Đầy đủ `23` Chỉ số KPI (`KPI-01` đến `KPI-21`)

| KPI ID | Tên chỉ số | Trạng thái | Giá trị thực đo (Kỳ `2024–2025`) | Ghi chú / Giới hạn bắt buộc |
|---|---|---|---|---|
| `KPI-01` | Sessions | `READY` | **`1.973.412`** phiên | Khử `4.000` trùng `QT-01` |
| `KPI-02` | Unique Visitors | `READY` | **`1.215.938`** visitors | Non-additive qua các kỳ |
| `KPI-03` | Session CVR | `READY` | **`3,1377%`** | Tử số `61.919` phiên có đơn `"Đã giao"` |
| `KPI-04` | Delivered Orders | `READY` | **`61.919`** đơn | Loại `3.244` đơn Hủy & `2` đơn `2026-01-01` |
| `KPI-05` | Net Revenue | `READY` | **`36.593.494.000 VNĐ`** | Tính từ `total_validated - refund_amount` *(chưa xác minh thực thu COD/cổng)* |
| `KPI-06` | Gross Delivered Revenue | `READY` | **`39.758.808.000 VNĐ`** | Gross Booked GMV (gồm Hủy): `41.800.982.000 VNĐ` |
| `KPI-07` | Refund Amount | `READY` | **`1.835.367.000 VNĐ`** | `5.845` bản ghi; right-censoring 60d cuối 2025 |
| `KPI-08A` | Order Return Rate | `READY` | **`9,1410%`** (`8,9474%` cohort 60d) | Cấp đơn hàng (`5.660/61.919` toàn kỳ) |
| **`KPI-08B`** | **Unit Return Rate** | **`BLOCKED`** | **`BLOCKED`** | **Thiếu cột `return_qty` trong `returns`; cấm suy từ `refund_amount / unit_price`** |
| `KPI-08C` | Return Record Rate *(Proxy)* | `READY (PROXY)` | **`4,9997%`** | Proxy cấp dòng trả (`CR-05` Pre-Agg), **không thay thế `KPI-08B`** |
| `KPI-09` | Advertising Spend | `READY (SENSITIVITY)` | **`4.549.501.000 VNĐ`** *(Sens: `4.578.574.620`)* | Giữ nguyên `33` ngày `NULL`; `14` chiến dịch Email thiếu spend |
| `KPI-10` | ROAS | `READY (SENSITIVITY)` | Brand `16,67×` / Retarg `10,69×` / Search `9,18×` / FB `2,24×` / TT `2,22×` | Last-click; không đồng nhất với POAS hay iROAS |
| `KPI-11` | CPA / New Customer CAC | `READY (SENSITIVITY)` | Brand CAC `105.784đ` / Search `63.454đ` / FB `262.051đ` / TT `265.021đ` | Chịu độ nhạy `33` ngày `spend_vnd NULL` |
| `KPI-12` | New Customers | `READY` | **`37.252`** khách | Theo đơn giao đầu tiên (`1.117` khách chỉ hủy/2026 bị loại) |
| `KPI-13` | Returning Customers | `READY` | **`14.825`** khách | Khách có `>= 2` đơn giao thành công trong kỳ |
| `KPI-14` | RPR 180d | `READY (CENSORED)` | **`27,3680%`** *(trên `27.006` khách)* | `10.246` khách sau `04/07/2025` gắn cờ `censored`. Siêu sale `19,61%` vs Ngày thường `28,77%` |
| `KPI-15` | Net Revenue LTV 180d | `READY (180d & 240d)` | **`795.789 VNĐ`** *(180d)* / **`800.629 VNĐ`** *(240d proxy)* | `24.205` đủ / `13.047` censored ở `240d proxy`. Siêu sale `669.045đ` vs Ngày thường `818.612đ` |
| `KPI-16` | AOV & Freeship (`299k`) | `READY` | Net Paid AOV **`620.631 VNĐ`**; Retained **`590.990 VNĐ`** | Bunching quanh `299k` (`subtotal - discount`): `[279k,299k) = 1.791` vs `[299k,319k) = 2.024` đơn *(phi nhân quả)* |
| `KPI-17` | Funnel Step CVR | `READY` | Checkout → Payment **`52,71%`** (`mobile-3.2`: **`34,63%`**) | Tách Presence vs Strict Chronological (`33,46%`, `CR-16`) |
| `KPI-18` | Funnel Drop-off | `READY` | Checkout → Payment **`47,29%`** (`mobile-3.2`: **`65,37%`**) | `mobile-3.2` sụt `-19,47` pp so với `mobile-3.1` (`p < 0,0001`) |
| `KPI-19` | Attributed Net Revenue | `READY` | Tổng **`36.593.494.000 VNĐ`** | Chạy đủ Last-click, Linear, Position-based (`30d/14d/7d`) |
| `KPI-20` | Incremental Revenue *(Quasi)* | `CONDITIONAL` | **`+112,21M VNĐ`/đợt KOL sạch** (`95% CI: +48,46M..+175,96M`) | Bán thực nghiệm Event Study (`16` KOL sạch); không phải RCT |
| **`KPI-21`** | **Marketing Profit / POAS** | **`BLOCKED`** | **`BLOCKED`** | **Thiếu `COGS`, `reverse_logistics_cost`, phí thanh toán & Email spend** |

---

## 2. Kết luận Trọng tâm Chuyển giao Sang `BG5` (Khi được Mở khóa)
1. **Attribution (`ST-01`):** Không tăng gấp đôi ngân sách Brand Search / Tiếp thị lại vì `>60%` là khách cũ; các kênh Prospecting (`Google Generic`, `Facebook`, `TikTok`) đóng góp cao hơn `~28–29%` dưới mô hình đa điểm chạm.
2. **KOL/KOC (`ST-02`):** Bác bỏ nhận định KOL kém hiệu quả — `69%` tác động tăng thêm rơi vào kênh không gắn mã (`+1,24 tỷ VNĐ` trên `16` đợt sạch).
3. **Funnel Mobile (`ST-03`):** Lỗi rơi rụng nặng ở `mobile-3.2` tại `begin_checkout → payment_submitted` (`34,63%`, DiD `-1,32` pp vs Desktop).
4. **Trả hàng & Bảng size (`ST-04`):** `46,29%` bản ghi trả do lỗi size (`L1 + L2`), chỉ `14,80%` do đổi ý (`L6`). Cần kiểm tra khẩn bảng size `v2` trên `CM027–CM030` (tỷ lệ trả do size tăng vọt lên `23,86%`).
5. **Cohort Siêu sale (`ST-05` & `ST-06`):** Khách mới Siêu sale có RPR 180d (`19,61%` vs `28,77%`) và LTV 180d (`669k` vs `819k`) **thấp hơn rõ rệt** ngày thường.
