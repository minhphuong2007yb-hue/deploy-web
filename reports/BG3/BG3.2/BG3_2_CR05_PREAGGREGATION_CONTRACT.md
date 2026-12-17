# BG3.2 – CR-05 (`OPT-5A`): HỢP ĐỒNG TỔNG HỢP TRƯỚC KHI NỐI (`PRE-AGGREGATION CONTRACT`) CHO `returns ↔ order_items`

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Quy tắc áp dụng:** `CR-05` — Phương án **`OPT-5A`** *(được phê duyệt có điều kiện tại `HITL APPROVAL – BG3.2 CKPT-03`, `16/12/2026 15:41 UTC+7`)*  
**Tệp tham chiếu vật lý đã tạo sẵn trong Phase 3:**
- `data/cleaned/phase3_ckpt03/order_items_preagg_by_sku_size.parquet` (`122.637` khóa duy nhất)
- `data/cleaned/phase3_ckpt03/returns_preagg_by_sku_size.parquet` (`5.842` khóa duy nhất)
- Bảng phản chiếu cách ly: `data/quarantine/QT05_returns_order_items_m2n_keys.{parquet,csv}` (`63` dòng = `40` `order_items` + `23` `returns` thuộc `20` khóa đa trị)

---

## 1. Lý do Bắt buộc Áp dụng Hợp đồng

- Bảng `order_items` (`122.968` dòng, giữ nguyên theo `OPT-4A`) có `330` nhóm trùng khóa `(order_id, sku, size_normalized)` (đã cấp `order_item_surrogate_id` duy nhất `1..122.968`).
- Bảng `returns` (`5.845` dòng, `5.842` khóa `(order_id, sku, size_normalized)` duy nhất) không có cột `order_item_surrogate_id` và không có cột `return_qty` (`CR-17 BLOCKED`).
- Giữa hai bảng tồn tại **`20` khóa đa trị** (`3` khóa `Shared M:N` + `17` khóa `1 Return : Multi Order_Items`). Nếu thực hiện `returns LEFT JOIN order_items` trực tiếp ở cấp dòng chi tiết sẽ sinh **`+23` dòng fan-out** (`5.845 → 5.868`) và làm **thổi phồng `SUM(refund_amount)` thêm `+6.668.000 VNĐ`** (`1.835.367.000 → 1.842.035.000 VNĐ`).

---

## 2. Quy tắc Hợp đồng Bắt buộc (Áp dụng cho BG4, BG5, BG6, BG7)

1. **NGHIÊM CẤM (`FORBIDDEN`):**
   - Nghiêm cấm nối trực tiếp `returns` với `order_items` ở cấp dòng (`ON order_id AND sku AND size[_normalized]`) trong mọi script Python, truy vấn SQL/DuckDB, Dashboard (BG6) và Data Query Tools của AI Agent (BG7).
2. **BẮT BUỘC (`MANDATORY`):**
   - Mọi phép nối giữa `returns` và `order_items` bắt buộc đi qua grain đã tổng hợp duy nhất **`(order_id, sku, size_normalized)`** (sử dụng 2 bảng `*_preagg_by_sku_size.parquet` hoặc CTE tương đương):
   ```sql
   WITH oi_preagg AS (
       SELECT
           order_id,
           sku,
           size_normalized,
           COUNT(*) AS oi_line_rows,
           SUM(qty) AS oi_total_qty,
           MIN(unit_price) AS oi_unit_price,
           SUM(qty * unit_price) AS oi_gross_item_amount
       FROM order_items
       GROUP BY order_id, sku, size_normalized
   ),
   rt_preagg AS (
       SELECT
           order_id,
           sku,
           size_normalized,
           COUNT(*) AS return_record_count,
           SUM(refund_amount) AS total_refund_amount
       FROM returns
       GROUP BY order_id, sku, size_normalized
   )
   SELECT r.*, o.oi_line_rows, o.oi_total_qty, o.oi_unit_price, o.oi_gross_item_amount
   FROM rt_preagg r
   LEFT JOIN oi_preagg o
     ON r.order_id = o.order_id
    AND r.sku = o.sku
    AND r.size_normalized = o.size_normalized;
   ```
3. **Bất biến Kiểm toán Phải Đạt (`Invariants`):**
   - `COUNT(*)` của `rt_preagg LEFT JOIN oi_preagg` `==` `5.842` khóa (`0` dòng nhân bản, `0` dòng không khớp).
   - `SUM(return_record_count) == 5.845` bản ghi trả hàng gốc.
   - `SUM(total_refund_amount) == 1.835.367.000 VNĐ` (`0 VNĐ` thổi phồng).
   - `SUM(oi_total_qty)` trên toàn `oi_preagg` `== 140.425` sp và `SUM(oi_gross_item_amount) == 41.801.579.000 VNĐ` (`== SUM(orders.subtotal)`).
   - Khi phân tích văn bản `reason_text` ở cấp `return_id` (`5.845` dòng cho Q6), chỉ được `LEFT JOIN oi_preagg` (vì `oi_preagg` đã duy nhất `100%` theo `(order_id, sku, size_normalized)`, phép nối `returns (5.845) LEFT JOIN oi_preagg (122.637)` cũng giữ nguyên đúng **`5.845` dòng, `0` fan-out, `SUM(refund_amount) == 1.835.367.000 VNĐ`**!).
