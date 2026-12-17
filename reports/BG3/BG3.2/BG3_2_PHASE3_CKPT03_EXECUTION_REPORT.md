# BG3.2 – PHASE 3 (`CKPT-03`): BÁO CÁO THỰC THI & KIỂM CHỨNG (`CR-04 OPT-4A`, `CR-05 OPT-5A`, `CR-06 OPT-6A`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Giai đoạn:** `BG3.2 – Phase 3 (CKPT-03 Execution)`  
**Run ID:** `BG3_2_P3_CKPT03_20261216_154406` | **Thời điểm thực thi:** `16/12/2026 15:44–15:46 (UTC+7)`  
**Ủy quyền HITL (Có điều kiện):** `USER – HITL CONDITIONAL APPROVAL CKPT-03` (`16/12/2026 15:41 UTC+7`, ghi nhận tại `BG10 LOG-29`):
- **`CR-04`:** Phương án **`OPT-4A`** *(giữ nguyên `122.968` dòng `order_items`, bổ sung `order_item_surrogate_id`, Flag-and-Mirror `QT-04`)*
- **`CR-05`:** Phương án **`OPT-5A`** *(Flag-and-Mirror `20` khóa đa trị vào `QT-05`, thiết lập Pre-Aggregation Contract cho `returns ↔ order_items`)*
- **`CR-06`:** Phương án **`OPT-6A`** *(bảo toàn `orders.total` gốc, tạo `total_validated` & `is_total_10x_anomaly`, Flag-and-Mirror `145` đơn vào `QT-06`; ghi rõ `total_validated` là giá trị tính toán, chưa phải số tiền thực thu đã xác minh)*

**Scripts, Contract & Execution Logs:**
- Pipeline thực thi nguyên tử: [BG3_2_phase3_ckpt03_execute.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_phase3_ckpt03_execute.py) | [BG3_2_phase3_ckpt03_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_phase3_ckpt03_execution_log.txt) (`9,38s`)
- Kiểm chứng độc lập sau thực thi: [BG3_2_phase3_ckpt03_validate.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG3/BG3_2_phase3_ckpt03_validate.py) | [BG3_2_phase3_ckpt03_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_phase3_ckpt03_validation_log.txt) (`1,12s`)
- Hợp đồng Pre-Aggregation `CR-05`: [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md)
- Manifests & Metrics: [BG3_2_phase3_ckpt03_run_manifest.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json) | [BG3_2_phase3_ckpt03_validation_metrics.json](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_validation_metrics.json) | [BG3_quarantine_manifest_ckpt03.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/quarantine/BG3_quarantine_manifest_ckpt03.csv)

**TRẠNG THÁI CUỐI:** **`CKPT-03 EXECUTION COMPLETED – READY_FOR_CKPT04_REVIEW`** *(Không tự phê duyệt `CKPT-04`)*

---

## 1. Kết quả 7 Kiểm chứng Độc lập Sau Thực thi (`7/7 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng bắt buộc | Kết quả | Bằng chứng định lượng từ Python (`1,12s`) |
|---|---|---|---|
| **P3V-01** | Đối soát số dòng trước/sau trên cả `11` bảng (`0` dòng bị xóa/gộp) | **`PASS`** | `order_items = 122.968 == 122.968`; `orders = 65.165 == 65.165`; `returns = 5.845 == 5.845`; `8/8` bảng còn lại giống bit-for-bit Phase 2 (`8/8` khớp SHA-256). |
| **P3V-02** | Tính duy nhất `100%`, không `NULL` & ổn định của `order_item_surrogate_id` (`OPT-4A`) | **`PASS`** | `122.968 / 122.968` duy nhất, `0` NULL, tất định `1..122.968 == source_row_id`; gắn cờ `is_oi_dup_key_review = True` đúng `661` dòng (`330` nhóm). |
| **P3V-03** | Đối soát `qty`, `subtotal`, bảo toàn `orders.total` gốc & công thức `total_validated` (`OPT-6A`) | **`PASS`** | `SUM(qty) = 140.425`; `SUM(qty * unit_price) == SUM(orders.subtotal) == 41.801.579.000 VNĐ` (`diff = 0`); `orders.total` gốc khớp `100%` Phase 2 (`df.equals=True`); `is_total_10x_anomaly = True` đúng `145` đơn; `SUM(total_validated) = 40.401.378.000 VNĐ` (`38.429.483.000 VNĐ` trên `61.921` đơn Đã giao). |
| **P3V-04** | Kiểm chứng `CR-05` Pre-Aggregation Contract (`0` fan-out, `0 VNĐ` thổi phồng hoàn tiền) | **`PASS`** | Bảng `order_items_preagg_by_sku_size` (`122.637` khóa, `41.801.579.000 VNĐ`) & `returns_preagg_by_sku_size` (`5.842` khóa, `1.835.367.000 VNĐ`): nối cấp khóa cho đúng `5.842` dòng (`0` fan-out) và nối từ `returns` (`5.845` dòng) sang `oi_preagg` cho đúng `5.845` dòng (`0` fan-out, `SUM(refund_amount) == 1.835.367.000 VNĐ`, `0 VNĐ` lệch). |
| **P3V-05** | Lineage, SHA-256 hash, `restore_mapping` trên `QT-04`–`QT-06` & khôi phục `100%` về Phase 2 | **`PASS`** | `QT-04` (`661` dòng), `QT-05` (`63` dòng = `40` `order_items` + `23` `returns` trên `20` khóa đa trị), `QT-06` (`145` dòng) đều ở chế độ `FLAG_AND_MIRROR_NO_DELETE` đủ `original_row_hash` (64 hex) & `restore_mapping_spec`; bỏ các cột mới Phase 3 trên `order_items`, `orders`, `returns` khớp `100%` Phase 2 (`df.equals=True` cả 3 bảng). |
| **P3V-06** | Xác nhận ngoại lệ ngoài phạm vi (`CR-07` & `CR-15`–`CR-22`) giữ nguyên `100%` | **`PASS`** | Chưa tạo `QT-07`; giữ nguyên `2` đơn + `5` events + `1` khách ngày `2026-01-01` và cụm `156` returns + `354` reviews ngày `2025-12-31` (chờ `CKPT-04`); giữ nguyên `33` `spend_vnd NULL`, `events.event_ts` gốc và không tạo `return_qty`/`delivery_date`/`events.order_id`. |
| **P3V-07** | Bất biến SHA-256 toàn bộ **`61/61`** tệp gốc, Phase 1, Phase 2, `QT-01..03` & Baselines | **`PASS`** | Khớp `100%` SHA-256: `10/10` CSV nguồn + `11/11` Parquet Phase 1 + `11/11` Parquet Phase 2 + `6/6` tệp `QT-01..03` + `23/23` tài liệu/manifest baseline `APPROVED`. |

---

## 2. Lưu ý Quản trị Trọng yếu về `orders.total_validated` (`CR-06 OPT-6A`)

> **TUYÊN BỐ GIỚI HẠN BẰNG CHỨNG BẮT BUỘC:**
> Cột `orders.total_validated` (`= subtotal - discount + shipping_fee`) là **giá trị tính toán theo công thức nghiệp vụ chuẩn ở thang `1×`**, **CHƯA phải là số tiền thực thu đã được xác minh qua sao kê ngân hàng / cổng thanh toán (`Ví điện tử`, `Thẻ`, `Chuyển khoản`) hay phiếu thu `COD`**.
> - Cột `orders.total` gốc được giữ nguyên 100%.
> - Cột `orders.total_validation_note` trên cả `145` đơn bất thường `10×` ghi tường minh nhãn: `COMPUTED_FORMULA_1X_NOT_VERIFIED_CASH_SETTLEMENT (raw total = 10x formula)`.

---

## 3. Tổng hợp Tệp Đầu ra Phase 3 & Quarantine Mirrors (`QT-04`–`QT-06`)

| Tệp đầu ra (`data/cleaned/phase3_ckpt03/` & `data/quarantine/`) | Số dòng | SHA-256 |
|---|---:|---|
| `data/cleaned/phase3_ckpt03/order_items.parquet` *(+4 cột OPT-4A/5A)* | `122,968` | `6ec0191a26a8719df3c0a00f1698fe57622e2272bc2632d2668d7810b518c059` |
| `data/cleaned/phase3_ckpt03/orders.parquet` *(+3 cột OPT-6A)* | `65,165` | `8d38f3098cd92bb1ce3161241fedc858a1f1b6a04f7b603c36173a13197a13fd` |
| `data/cleaned/phase3_ckpt03/returns.parquet` *(+2 cột OPT-5A)* | `5,845` | `fb36b92c040d7093f1a64f21ba2aa7371c29bc29b7c05808180cf572e48be908` |
| `data/cleaned/phase3_ckpt03/order_items_preagg_by_sku_size.parquet` *(Contract)* | `122,637` | `64a4004396c433f099f978891222d4e1fdd215a2e62213c37fb838022f93a491` |
| `data/cleaned/phase3_ckpt03/returns_preagg_by_sku_size.parquet` *(Contract)* | `5,842` | `a9cf3acd84bfd8c88858341c0bfe6379ff7d75a4d0f77bc3713ed8d438d550fe` |
| `data/quarantine/QT04_order_items_dup_and_qty_conflicts.parquet` *(Mirror)* | `661` | `d6b06c9833934b8543adf259e4ddeb9d587e196a247d913f9caea0002fe7e003` |
| `data/quarantine/QT05_returns_order_items_m2n_keys.parquet` *(Mirror `40 oi + 23 ret`)* | `63` | `c55781a4b043f88425af710379ac5d9d01293df9446d4c76fb2540b492b04b9c` |
| `data/quarantine/QT06_orders_total_10x_anomalies.parquet` *(Mirror)* | `145` | `33e892623414559cba125c8f971dfd69c74ffd33a77ddefe8a1cfa6a2864bf18` |
| `data/quarantine/BG3_quarantine_manifest_ckpt03.csv` | `3` | `0e376e22b552e4e7a91192642c53b09e2a5275b5971723f07292c4c8aa1986e9` |

---

## 4. Điểm Dừng Stage-Gate Tiếp theo (`CKPT-04`)

- Còn lại **`CR-07` (`CKPT-04 – Temporal Scope & BG3 Final Release Audit`):** rà soát & gắn cờ biên thời gian `2026-01-01` (`2` đơn, `5` events, `1` khách `KH031468`), cụm cuối kỳ `2025-12-31` (`156` returns, `354` product_reviews) vào `QT-07` (`FLAG_AND_MIRROR_NO_DELETE`), kèm Báo cáo Chất lượng Dữ liệu Trước/Sau toàn diện để trình duyệt đóng `BG3`.
- Các quy tắc `CR-15`–`CR-22` tiếp tục giữ nguyên trạng thái **`BLOCKED`**.

**TRẠNG THÁI CUỐI:** **`CKPT-03 EXECUTION COMPLETED – READY_FOR_CKPT04_REVIEW`**.
