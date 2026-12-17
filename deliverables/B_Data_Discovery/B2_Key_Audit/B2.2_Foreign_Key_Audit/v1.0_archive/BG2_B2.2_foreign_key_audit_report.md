# BÁO CÁO B2.2 – FOREIGN KEY AUDIT & REFERENTIAL INTEGRITY
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Data Discovery (`BG2` / Nhiệm vụ `B2.2`)  
**Vai trò thực hiện:** Senior Data Engineer & Database Integrity Auditor  
**Ngày thực hiện:** `15/12/2026` | **Phạm vi dữ liệu:** `01/01/2024 – 31/12/2025`  
**Script tái lập:** [scripts/BG2/B2.2_foreign_key_audit.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.2_foreign_key_audit.py)  
**Execution Log:** [logs/BG2/B2.2_foreign_key_audit_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.2_foreign_key_audit_log.txt)  
**Trạng thái hiện tại:** `B2.2 = READY_FOR_REVIEW` *(Không chạy B2.3 hay BG3; không tự phê duyệt BG2)*  

---

## 1. Mục tiêu, Phạm vi và Phương pháp Kiểm chứng

Nhiệm vụ **B2.2 – Foreign Key Audit & Referential Integrity** kiểm định toàn vẹn tham chiếu trên **12 quan hệ Foreign Key**, kiểm tra chuyên sâu **4 cấp khóa khớp `returns ↔ order_items`**, đánh giá **Cardinality & Join Fan-out Risk** cho 10+ cặp bảng, và định lượng các điểm nghi vấn kỹ thuật từ B1 và B2.1.

**Kiểm soát kỹ thuật & kiểm chứng độc lập:**
- **Chỉ đọc 10 CSV gốc (Read-only):** Không sửa, xóa, ghi đè hay làm sạch bất kỳ tệp dữ liệu gốc nào.
- **Đối chiếu khớp 100% với B1 & B2.1:** Toàn bộ 10 bảng khớp tuyệt đối tổng dòng với B1 (`4.534.646` dòng) và khớp tuyệt đối số khóa duy nhất với B2.1 (`PASS`).
- **Kiểm tra orphan bằng 2 phương pháp độc lập:** (1) Pandas `Series.isin(distinct_parent_set)` và (2) Pure-Python `csv.reader` duyệt độc lập trên đĩa — **12/12 quan hệ khớp `indep=True`** (`0` sai lệch).
- **Không vật chất hóa bảng JOIN lớn:** Toàn bộ số dòng sau JOIN và tỷ lệ fan-out được tính chính xác tuyệt đối bằng công thức toán học trên bảng tần suất GROUP BY (`Counter`): $\sum_{k \in L \cap R} c_L(k) \cdot c_R(k)$ và $N_{\text{null}} + \sum_{k} c_R(k) \cdot \max(c_L(k), 1)$ (thời gian chạy toàn bộ: `184,13` giây, `0` lỗi).

---

## 2. B2.2.1 & B2.2.2 – Kiểm tra 12 Foreign Key (Raw Parent vs. Distinct Parent Key)

*Chi tiết đầy đủ tại [BG2_B2.2_referential_integrity.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_referential_integrity.csv) và [BG2_B2.2_orphan_records.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_orphan_records.csv).*

| Mã | Bảng con.FK $\rightarrow$ Bảng cha.PK | Tổng dòng con | FK NULL (%) | Phân loại NULL | FK khác NULL | Khớp hợp lệ (Mode B: Distinct Parent) | Orphan (`indep=True`) | RI Rate (%) | Khớp Mode A (Raw Parent) | Nhân bản do trùng cha (`+dòng`) | Trạng thái RI |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| `FK-01` | `ad_daily_spend.campaign_id` $\rightarrow$ `campaigns` | `3.677` | `0 (0%)` | `NONE` | `3.677` | `3.677` | **`0`** | `100,00%` | `3.677` | `+0` | `VALID_REFERENCE` *(14 cha chưa tham chiếu)* |
| `FK-02` | `sessions.campaign_id` $\rightarrow$ `campaigns` | `1.977.412` | `521.240 (26,36%)` | **`NULL_OPTIONAL`** | `1.456.172` | `1.456.172` | **`0`** | `100,00%` | `1.456.172` | `+0` | `VALID_REFERENCE (NULL_OPTIONAL)` |
| `FK-03` | `sessions.customer_id` $\rightarrow$ `customers` | `1.977.412` | `1.705.614 (86,25%)` | **`NULL_OPTIONAL`** | `271.798` | `271.798` | **`0`** | `100,00%` | `271.798` | `+0` | `VALID_REFERENCE (NULL_OPTIONAL)` |
| `FK-04` | `events.session_id` $\rightarrow$ `sessions` | `2.309.330` | `0 (0%)` | `NONE` | `2.309.330` | `2.309.330` | **`0`** | `100,00%` | **`2.313.951`** | **`+4.621`** | `VALID_REFERENCE_WITH_PARENT_DUPLICATE_FANOUT` |
| `FK-05` | `orders.session_id` $\rightarrow$ `sessions` | `65.315` | `0 (0%)` | `NONE` | `65.315` | `65.315` | **`0`** | `100,00%` | **`65.441`** | **`+126`** | `VALID_REFERENCE_WITH_PARENT_DUPLICATE_FANOUT` |
| `FK-06` | `orders.customer_id` $\rightarrow$ `customers` | `65.315` | `0 (0%)` | `NONE` | `65.315` | `65.315` | **`0`** | `100,00%` | `65.315` | `+0` | `VALID_REFERENCE` |
| `FK-07` | `order_items.order_id` $\rightarrow$ `orders` | `122.968` | `0 (0%)` | `NONE` | `122.968` | `122.968` | **`0`** | `100,00%` | **`123.240`** | **`+272`** | `VALID_REFERENCE_WITH_PARENT_DUPLICATE_FANOUT` |
| `FK-08` | `order_items.sku` $\rightarrow$ `products` | `122.968` | `0 (0%)` | `NONE` | `122.968` | `122.968` | **`0`** | `100,00%` | `122.968` | `+0` | `VALID_REFERENCE` |
| `FK-09` | `returns.order_id` $\rightarrow$ `orders` | `5.845` | `0 (0%)` | `NONE` | `5.845` | `5.845` | **`0`** | `100,00%` | **`5.854`** | **`+9`** | `VALID_REFERENCE_WITH_PARENT_DUPLICATE_FANOUT` |
| `FK-10` | `returns.sku` $\rightarrow$ `products` | `5.845` | `0 (0%)` | `NONE` | `5.845` | `5.845` | **`0`** | `100,00%` | `5.845` | `+0` | `VALID_REFERENCE` |
| `FK-11` | `product_reviews.sku` $\rightarrow$ `products` | `11.610` | `0 (0%)` | `NONE` | `11.610` | `11.610` | **`0`** | `100,00%` | `11.610` | `+0` | `VALID_REFERENCE` |
| `FK-12` | `product_reviews.customer_id` $\rightarrow$ `customers` | `11.610` | `0 (0%)` | `NONE` | `11.610` | `11.610` | **`0`** | `100,00%` | `11.610` | `+0` | `VALID_REFERENCE` |

**Giải thích chênh lệch giữa Chế độ A (Raw Parent) và Chế độ B (Distinct Parent Key):**
- Trên cả **12/12 quan hệ FK đơn cột**, tỷ lệ **Referential Integrity = `100,0000%` (`0` bản ghi orphan)** được xác nhận độc lập bởi cả `pandas` và `csv.reader`.
- Hai cột có NULL ở `sessions` (`customer_id`: `1.705.614` dòng = `86,25%`; `campaign_id`: `521.240` dòng = `26,36%`) được phân loại là **`NULL_OPTIONAL`** (tuyệt đối không đánh đồng với orphan): `521.240` phiên thiếu `campaign_id` gồm `258.663` Direct, `188.443` Organic và `74.134` Email thường ngoài 14 đợt siêu sale.
- **Tuy nhiên, khi JOIN trên dữ liệu gốc (Mode A – Raw Parent):** Do `sessions.session_id` có `4.000` bản ghi trùng và `orders.order_id` có `150` bản ghi trùng, phép JOIN trực tiếp gây **nhân bản dữ liệu trên 4 quan hệ**: `FK-04` (`+4.621` dòng events từ `3.175` session cha trùng), `FK-05` (`+126` dòng orders từ `126` session cha trùng), `FK-07` (`+272` dòng order_items từ `150` order cha trùng), và `FK-09` (`+9` dòng returns từ `9` order cha trùng). Khi dùng Mode B (Distinct Parent Key), toàn bộ `5.028` dòng nhân bản này biến mất về `0`.

---

## 3. B2.2.3 – Kiểm tra Chuyên sâu Quan hệ `returns` $\leftrightarrow$ `order_items`

*Chi tiết tại [BG2_B2.2_returns_order_items_match.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_returns_order_items_match.csv) và danh sách 19 dòng không khớp tại [BG2_B2.2_orphan_records.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_orphan_records.csv).*

| Cấp khóa kiểm tra | Chuẩn hóa tạm? | `returns` khớp / tổng (%) | `returns` không khớp | Khóa lặp phía `returns` (giao nhau) | Khóa lặp phía `order_items` (giao nhau) | **Khóa lặp CẢ 2 PHÍA (`M:N`)** | Dòng `returns LEFT JOIN oi` | Nhân bản (`+dòng` / tỷ lệ) | Đánh giá rủi ro `M:N` |
|---|:---:|---|---:|---:|---:|---:|---:|---:|---|
| `L1`: `order_id` | Không | `5.845 / 5.845` (`100,00%`) | `0` | `181` | `4.516` | **`181`** | `13.456` | **`+7.611` (`2,3021x`)** | `HIGH_M2M_RISK` |
| `L2`: `order_id + sku` | Không | `5.845 / 5.845` (`100,00%`) | `0` | `7` | `97` | **`7`** | `5.950` | **`+105` (`1,0180x`)** | `HIGH_M2M_RISK` |
| **`L3`: `order_id + sku + size` (raw)** | **Không** | **`5.826 / 5.845` (`99,67%`)** | **`19`** | **`3`** | **`20`** | **`3`** | **`5.868`** | **`+23` (`1,0039x`)** | **`HIGH_M2M_RISK`** |
| **`L4`: `order_id + sku + UPPER(TRIM(size))`** | **Có (tạm)** | **`5.845 / 5.845` (`100,00%`)** | **`0`** | **`3`** | **`20`** | **`3`** | **`5.868`** | **`+23` (`1,0039x`)** | **`HIGH_M2M_RISK`** |

**Hai phát hiện định lượng đặc biệt quan trọng (Evidence):**
1. **Tác động của chữ hoa/thường `size`:** Ở cấp `L3` nguyên bản, có chính xác **`19` bản ghi `returns`** (ví dụ: `DH0001498 | CM022 | XXL`, `DH0004575 | CM056 | XXL`, `DH0006482 | CM010 | S`, `DH0011502 | CM017 | M`, `DH0033642 | CM049 | L`) **bị rớt không khớp** do `order_items.size` viết thường (`xxl`, `s`, `m`, `l`). Khi áp dụng tạm `UPPER(TRIM(size))` trong bộ nhớ (`L4`), tỷ lệ khớp tăng từ `99,6749%` lên **`100,0000%` (`0` bản ghi không khớp)**.
2. **Quan hệ `Many-to-Many (M:N)` tồn tại ngay cả ở `L4`:** Có **`3` khóa ghép `(order_id, sku, UPPER(size))`** xuất hiện từ 2 lần trở lên ở **CẢ hai bảng `returns` và `order_items`** và **`20` khóa** xuất hiện nhiều lần ở phía `order_items`, tạo ra **`+23` dòng nhân bản** (`5.868` so với `5.845`) khi thực hiện `returns LEFT JOIN order_items`. **Kết luận:** Tuyệt đối không giả định 1 bản ghi `returns` tương ứng đúng 1 dòng `order_items` và cấm JOIN trực tiếp hai bảng này để tính tổng `refund_amount` hay `qty` khi chưa tổng hợp (pre-aggregate) theo `(order_id, sku, UPPER(size))` ở BG3/BG4.

---

## 4. B2.2.4 – Cardinality & Join Fan-out Risk (10 Cặp Bắt buộc + 3 Cặp Bổ sung)

*Chi tiết đầy đủ 18 phép đánh giá tại [BG2_B2.2_cardinality_analysis.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_cardinality_analysis.csv) và [BG2_B2.2_join_fanout_risk.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_join_fanout_risk.csv).*

| Mã | Cặp bảng (Cha/Trái – Con/Phải) | Khóa JOIN | Chế độ | Cardinality thực tế | Dòng con trước / sau `Child LJ Parent` (`+nhân bản`) | Dòng cha trước / sau `Parent LJ Child` (tỷ lệ fan-out) | Khóa đụng `M:N` | Mức độ rủi ro Fan-out |
|---|---|---|---|---|---:|---:|---:|---|
| `REL-01` | `sessions – events` | `session_id` | `RAW_TO_RAW` | **`M:N`** | `2.309.330` $\rightarrow$ `2.313.951` (**`+4.621`**) | `1.977.412` $\rightarrow$ `2.696.511` (`1,3637x`) | **`707`** | **CRITICAL (`M:N`)** |
| `REL-01` | `sessions – events` | `session_id` | `DISTINCT_PARENT` | **`1:N`** | `2.309.330` $\rightarrow$ `2.309.330` (`+0`) | `1.973.412` $\rightarrow$ `2.691.065` (`1,3637x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-02` | `sessions – orders` | `session_id` | `RAW_TO_RAW` | **`M:N`** | `65.315` $\rightarrow$ `65.441` (**`+126`**) | `1.977.412` $\rightarrow$ `1.977.562` (`1,0001x`) | `0` | **HIGH (Parent Dup)** |
| `REL-02` | `sessions – orders` | `session_id` | `DISTINCT_PARENT` | `1:N` *(1:1 sau khử trùng `orders`)* | `65.315` $\rightarrow$ `65.315` (`+0`) | `1.973.412` $\rightarrow$ `1.973.562` (`1,0001x`) | `0` | MEDIUM *(1:1 sau BG3)* |
| `REL-03` | `orders – order_items` | `order_id` | `RAW_TO_RAW` | **`M:N`** | `122.968` $\rightarrow$ `123.240` (**`+272`**) | `65.315` $\rightarrow$ `123.240` (`1,8869x`) | **`91`** | **CRITICAL (`M:N`)** |
| `REL-03` | `orders – order_items` | `order_id` | `DISTINCT_PARENT` | **`1:N`** | `122.968` $\rightarrow$ `122.968` (`+0`) | `65.165` $\rightarrow$ `122.968` (`1,8870x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-04` | `orders – returns` | `order_id` | `RAW_TO_RAW` | **`M:N`** | `5.845` $\rightarrow$ `5.854` (**`+9`**) | `65.315` $\rightarrow$ `65.500` (`1,0028x`) | `0` | **HIGH (Parent Dup)** |
| `REL-04` | `orders – returns` | `order_id` | `DISTINCT_PARENT` | **`1:N`** | `5.845` $\rightarrow$ `5.845` (`+0`) | `65.165` $\rightarrow$ `65.350` (`1,0028x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-05A` | `order_items – returns` | `order_id+sku+size` (raw) | `RAW_TO_RAW` | **`M:N`** | `5.845` $\rightarrow$ `5.868` (**`+23`**) | `122.968` $\rightarrow$ `122.974` (`1,00005x`) | **`3`** | **CRITICAL (`M:N`)** |
| `REL-05B` | `order_items – returns` | `order_id+sku+UPPER(size)` | `TEMP_UPPER_SIZE` | **`M:N`** | `5.845` $\rightarrow$ `5.868` (**`+23`**) | `122.968` $\rightarrow$ `122.974` (`1,00005x`) | **`3`** | **CRITICAL (`M:N`)** |
| `REL-06` | `products – order_items` | `sku` | `RAW_TO_RAW` | `1:N` | `122.968` $\rightarrow$ `122.968` (`+0`) | `64` $\rightarrow$ `122.968` (`1.921,38x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-07` | `products – returns` | `sku` | `RAW_TO_RAW` | `1:N` | `5.845` $\rightarrow$ `5.845` (`+0`) | `64` $\rightarrow$ `5.845` (`91,33x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-08` | `customers – sessions` | `customer_id` | `RAW_TO_RAW` | `1:N` | `1.977.412` $\rightarrow$ `1.977.412` (`+0`) | `38.369` $\rightarrow$ `276.661` (`7,21x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-09` | `customers – orders` | `customer_id` | `RAW_TO_RAW` | `1:N` | `65.315` $\rightarrow$ `65.315` (`+0`) | `38.369` $\rightarrow$ `65.315` (`1,70x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-10` | `customers – product_reviews` | `customer_id` | `RAW_TO_RAW` | `1:N` | `11.610` $\rightarrow$ `11.610` (`+0`) | `38.369` $\rightarrow$ `40.183` (`1,05x`) | `0` | MEDIUM *(1:N tự nhiên)* |
| `REL-11..13` | `campaigns–spend`, `campaigns–sessions`, `products–reviews` | `campaign_id`, `sku` | `RAW_TO_RAW` | `1:N` | Nhân bản chiều con = `+0` trên cả 3 cặp | Fan-out tự nhiên chiều cha (`65,9x`; `26.003x`; `181,4x`) | `0` | MEDIUM *(1:N tự nhiên)* |

---

## 5. B2.2.5 – Kết quả Kiểm tra Định lượng Các Điểm Nghi vấn (Không Tự Quyết định Xử lý)

1. **`4.000` `session_id` trùng ở `sessions`:** Có `3.175` khóa trùng được tham chiếu bởi **`4.621` dòng `events`** và `126` khóa trùng được tham chiếu bởi **`126` dòng `orders`** → tạo đúng `+4.621` và `+126` dòng nhân bản nếu JOIN thô.
2. **`6.000` `event_id` trùng ở `events`:** Gồm `view_product`: `4.168`, `add_to_cart`: `894`, `begin_checkout`: `523`, `payment_submitted`: `255`, và `purchase`: `160`. Sau khi xét tập `session_id` duy nhất có sự kiện `purchase` (`65.165`) đối chiếu với `orders.session_id` duy nhất (`65.165`): **khớp 100% (`65.165 / 65.165`, `0` phiên lệch ở cả hai phía)**.
3. **`150` `order_id` trùng ở `orders`:** Toàn bộ `150` khóa trùng được tham chiếu bởi **`272` dòng `order_items`**, và `9` khóa trùng được tham chiếu bởi **`9` dòng `returns`** → tạo `+272` và `+9` dòng nhân bản nếu JOIN thô.
4. **`242` dòng dư & `88`/`89` nhóm khác `qty` ở `order_items`:**
   - Tổng `SUM(qty × unit_price)` của **`order_items` thô** khớp `orders.subtotal` trên **100% (`65.165/65.165` đơn, sai lệch `0 VNĐ`)**.
   - Nếu giả lập xóa `242` dòng trùng hoàn toàn sẽ làm **`240` đơn không còn khớp `subtotal`** với tổng sai lệch **`76.860.000 VNĐ`**.
   - Ngoài ra có **`27` đơn** trong số 240 đơn này cũng phát sinh bản ghi trong `returns.csv`.
5. **`33` dòng `spend_vnd` NULL:** Toàn bộ `33/33` dòng tham chiếu hợp lệ vào `campaigns` (`Facebook Ads`: `16`, `Google Ads`: `10`, `TikTok Ads`: `7`; theo mục tiêu: `Tìm khách mới`: `17`, `Tiếp thị lại`: `12`, `Thương hiệu`: `4`; `0` dòng thuộc KOL/KOC).
6. **`14` chiến dịch Email thiếu chi phí (`CP043`–`CP056`):** 100% thuộc `campaigns.channel = 'Email'`, vắng mặt hoàn toàn trong `ad_daily_spend`, nhưng được tham chiếu bởi **`7.261` phiên** trong `sessions.csv` (trong khi `74.134` phiên Email còn lại có `campaign_id = NULL`). Đồng thời kiểm tra chéo `sessions.traffic_channel` vs `campaigns.channel` (khi `campaign_id` khác NULL) xác nhận **0 xung đột ánh xạ kênh** khi nối qua `campaign_id` (`facebook ads` `451.019` + `tiếp thị lại` `199.612` $\rightarrow$ `Facebook Ads`; `google chung` `302.589` + `google thương hiệu` `165.239` $\rightarrow$ `Google Ads`).
7. **Bản ghi ngoài phạm vi thời gian (`2026-01-01`) & tụ điểm `2025-12-31`:**
   - **Bằng chứng nguồn gốc `2026-01-01`:** Cả `5` `events` (`SS01973403`, `SS01973406`, `SS01973408`, `SS01973411`), `2` `orders` (`DH0065164` của `SS01973357`; `DH0065165` của `SS01973361`) và `1` `customer` (`KH031468`) đều xuất phát từ **6 phiên hợp lệ bắt đầu vào cuối ngày `31/12/2025`** (`23:41:24` đến `23:59:54`) và hoàn tất thao tác sau 00:00 vài phút.
   - **Bằng chứng tụ điểm `2025-12-31` ở `returns`:** Toàn bộ `156` dòng `returns` ngày `2025-12-31` gắn với các đơn đặt từ `2025-12-12 22:17:57` đến tận **`2025-12-31 23:04:45`** (đơn đặt 23h04 ngày 31/12 nhưng `return_date` ngay `31/12/2025`), củng cố dấu hiệu ngày hoàn trả vượt cuối năm đã bị kẹp trần (clamped) về `2025-12-31` — cần xác nhận nghiệp vụ/IT.

---

## 6. Kết luận Tổng hợp & Phân loại Xử lý cho BG3 / IT

1. **Quan hệ hợp lệ ngay trên dữ liệu gốc (8/12 FK – `RI = 100%`, `0` orphan, `0` fan-out bảng cha):** `FK-01` (`ad_daily_spend → campaigns`), `FK-02` (`sessions.campaign_id → campaigns`, kèm `NULL_OPTIONAL`), `FK-03` (`sessions.customer_id → customers`, kèm `NULL_OPTIONAL`), `FK-06` (`orders → customers`), `FK-08` (`order_items → products`), `FK-10` (`returns → products`), `FK-11` (`product_reviews → products`), `FK-12` (`product_reviews → customers`).
2. **Quan hệ có toàn vẹn tham chiếu `100%` nhưng BẮT BUỘC xử lý trùng bảng cha ở BG3 trước khi JOIN (4/12 FK):** `FK-04` (`events → sessions`, `+4.621`), `FK-05` (`orders → sessions`, `+126`), `FK-07` (`order_items → orders`, `+272`), `FK-09` (`returns → orders`, `+9`).
3. **Quan hệ có nguy cơ `Many-to-Many (M:N)` & chưa đủ điều kiện JOIN 1-1:** `order_items ↔ returns` (cấp `L3` raw rớt `19` dòng vì chữ thường `size`; cấp `L4` `UPPER(TRIM(size))` khớp `100%` nhưng vẫn còn **`3` khóa đụng `M:N` cả hai phía** và `+23` dòng fan-out). Cần chuẩn hóa `UPPER(TRIM(size))` và tổng hợp trước khi nối tại BG3/BG4.
4. **Số bản ghi orphan:** **`0` bản ghi orphan** trên toàn bộ 12 FK đơn cột; **`19` bản ghi `returns` không khớp** ở cấp khóa ghép raw `order_id + sku + size` (giảm về **`0`** sau `UPPER(TRIM(size))` tạm thời).
5. **Danh mục ngoại lệ phải xin xác nhận IT / Nghiệp vụ trước BG3:**
   - **IT-01 (`order_items`):** Xác nhận bản chất `242` dòng trùng hoàn toàn (`240` đơn, lệch `76.860.000 VNĐ` nếu xóa) và `88`/`89` nhóm khác `qty` (nên giữ nguyên kèm surrogate key hay gộp `SUM(qty)`).
   - **IT-02 (`orders.total`):** Xác nhận quy tắc chuẩn hóa `145` đơn sai hệ số 10x (`854.253.000 VNĐ` / `795.573.000 VNĐ` đơn đã giao).
   - **IT-03 (`ad_daily_spend`):** Xác nhận `33` ngày `spend_vnd` NULL & phạm vi `14` chiến dịch Email thiếu chi phí.
   - **IT-04 (Ranh giới thời gian):** Xác nhận quy tắc lọc `5` events / `2` orders / `1` customer phiên chuyển giao nửa đêm `01/01/2026` và bản chất kẹp trần ngày `2025-12-31` của `156` returns & `354` reviews.

**TRẠNG THÁI CUỐI: `B2.2 = READY_FOR_REVIEW`.** *(Không chạy B2.3 hay BG3; không tự phê duyệt BG2).*
