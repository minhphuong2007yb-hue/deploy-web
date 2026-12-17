# BG3.2 – CKPT-03: BÁO CÁO RÀ SOÁT SỐ LƯỢNG DÒNG HÀNG & GIÁ TRỊ ĐƠN HÀNG (QUANTITY & ORDER VALUE REVIEW)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** C – Data Cleaning (`BG3`) | **Checkpoint:** `CKPT-03 – Quantity & Order Value Review (CR-04, CR-05, CR-06)`  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026 15:34 (UTC+7)`  
**Baseline đầu vào:** `BG3.2 Phase 2 (CKPT-02) APPROVED` (`data/cleaned/phase2_ckpt02_dedup/`, `Run ID: BG3_2_P2_CKPT02_20261216_152629`)  
**Phạm vi thực thi:** **CHỈ PHÂN TÍCH (READ-ONLY)** — **KHÔNG** sửa dữ liệu, **KHÔNG** tạo tệp Quarantine mới (`QT-04`–`QT-07`), **KHÔNG** xóa hay gộp dòng, **KHÔNG** tự chọn phương án xử lý.  
**Trạng thái hiện tại:** **`READY_FOR_HUMAN_REVIEW`** *(Không thực thi `CR-04`, `CR-05`, `CR-06` và không tự phê duyệt `CKPT-03`)*

---

## 1. Phân tích `CR-04`: `order_items.qty` & Trùng Khóa Ghép `(order_id, sku, size)`

Trên tổng số **`122.968` dòng** của `order_items` (`140.425` đơn vị sản phẩm, tổng `SUM(qty × unit_price) = 41.801.579.000 VNĐ`), kiểm tra theo khóa chuẩn hóa `(order_id, sku, size_normalized)` ghi nhận **`330` nhóm trùng khóa** (`661` dòng, `331` dòng dư trên `329` đơn hàng duy nhất; **`0` nhóm khác `unit_price`**), tách thành **2 phân nhóm bản chất khác nhau**:

| Phân nhóm `CR-04` | Số nhóm | Tổng dòng | Dòng dư | Đơn ảnh hưởng (`Đã giao` / `Hủy`) | Mẫu `qty` quan sát | Tổng `qty` (Phần dư) | Tổng giá trị nhóm (VNĐ) | Chênh lệch nếu loại/gộp sai (VNĐ) |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| **`CR-04A`: Exact Full-Row Dup** *(cùng `order_id, sku, size, qty, unit_price`)* | **`241`** | `483` | **`242`** | **`240`** (`221` / `19`) | `1\|1` (236), `2\|2` (4), `1\|1\|1` (1) | `491` (`246`) | `153.159.000` | **`-76.860.000`** *(nếu xóa 242 dòng dư)* |
| **`CR-04B1`: Cùng khóa thô, khác `qty`** *(cùng `size` thô, khác `qty`)* | **`88`** | `176` | **`88`** | **`88`** (`86` / `2`) | `2\|1` hoặc `1\|2` | `264` (`88` / `176`) | `84.036.000` | `-28.012.000` *(giữ `MAX`)* / `-56.024.000` *(giữ `MIN`)* |
| **`CR-04B2`: Đụng độ chữ hoa/thường `size`, khác `qty`** *(`DH0038924 \| CM001 \| m vs M`)* | **`1`** | `2` | **`1`** | **`1`** (`1` / `0`) | `1\|2` (`m:1`, `M:2`) | `3` (`1` / `2`) | `651.000` | `-217.000` *(giữ `MAX`)* / `-434.000` *(giữ `MIN`)* |
| **Tổng `CR-04B` (`CR-04B1 + B2`)** | **`89`** | `178` | **`89`** | **`89`** (`87` / `2`) | `2\|1` (46), `1\|2` (43) | `267` (`89` / `178`) | `84.687.000` | **`-28.229.000`** *(MAX)* / **`-56.458.000`** *(MIN)* |
| **Tổng toàn bộ `CR-04`** | **`330`** | **`661`** | **`331`** | **`329`** *(0 giao thoa CR-06)* | — | **`758`** | **`237.846.000`** | **`-105.089.000`** *(xóa 242 + giữ MAX 89)* |

### Bằng chứng thực nghiệm (`Evidence`) vs Suy luận (`Inference`) cho `CR-04`

- **Evidence 1 (Khớp tuyệt đối `orders.subtotal`):** Tổng `SUM(qty × unit_price)` của toàn bộ `122.968` dòng giữ nguyên khớp **`100%` (`65.165 / 65.165` đơn, lệch `0 VNĐ`)** với `orders.subtotal` (`41.801.579.000 VNĐ`). Bất kỳ thao tác xóa `242` dòng hay chọn `MAX/MIN(qty)` trên `89` nhóm đều phá vỡ cân đối `subtotal` của đúng `240` hoặc `89` đơn hàng đó.
- **Evidence 2 (Vị trí vật lý liền kề trong cùng đơn hàng — đối lập hoàn toàn với `CKPT-02`):** Trong khi `10.150` dòng trùng của `sessions`/`events`/`orders` ở `CKPT-02` nằm 100% ở khối đuôi cuối tệp (`gap` trung vị `37.187`–`1.158.830` dòng), thì ở `order_items` cả **`242/242` dòng `CR-04A` và `89/89` dòng `CR-04B`** đều có **`source_row_id_gap ∈ [1 .. 4]` (trung vị `= 1,0`)** — tức nằm ngay sát nhau bên trong cụm dòng hàng của cùng một đơn.
- **Evidence 3 (Bằng chứng ngưỡng Freeship `299.000 VNĐ`):** Có **`53 / 240` đơn `CR-04A`** và **`9 / 89` đơn `CR-04B`** (tổng **`62` đơn**) chỉ đạt `subtotal - discount >= 299.000 VNĐ` và được hưởng **`shipping_fee = 0 VNĐ`** khi cộng đủ cả các dòng lặp; nếu loại dòng lặp thì giá trị đơn rơi xuống `< 299.000 VNĐ` (mâu thuẫn với `shipping_fee = 0`).
- **Evidence 4 (Bằng chứng hoàn tiền `returns` trên 3 khóa M:N — xem Mục 2):** Trên cả `3` đơn `DH0004901`, `DH0042982`, `DH0052484` (đều thuộc nhóm `CR-04A` có 2 dòng `qty = 1|1`), khách hàng đã phát sinh **2 mã trả hàng riêng biệt (`2 × refund_amount`)** với tổng tiền hoàn lớn hơn `1 × unit_price` nhưng `<= 2 × unit_price`. Nếu xóa 1 dòng `CR-04A`, tổng tiền hoàn trả sẽ vượt quá tổng tiền mua của SKU đó!
- **Inference & Giới hạn (`UNKNOWN / NEEDS_CONFIRMATION`):** Các bằng chứng trên ủng hộ mạnh mẽ suy luận rằng hệ thống giỏ hàng/checkout đã ghi tách nhiều dòng hàng khi khách thêm cùng một `SKU + size` nhiều lần trong giỏ (thay vì gộp `qty`), và toàn bộ số lượng đó là hàng đặt mua thực tế. Tuy nhiên, cơ chế kỹ thuật chính xác của giỏ hàng vẫn là **`UNKNOWN / NEEDS_CONFIRMATION` (cần xác nhận IT)**; tuyệt đối không tự ý xóa dòng.

---

## 2. Phân tích `CR-05`: Đối chiếu Chéo `order_items ↔ products, orders, returns`

| Hạng mục đối soát chéo | Bằng chứng định lượng (`Evidence`) | Kết luận & Rủi ro |
|---|---|---|
| **`order_items.unit_price` vs `products.price`** | **`0 / 122.968` dòng khác biệt** (`100%` khớp giá niêm yết danh mục; `0` SKU mồ côi). | Nhất quán `100%` (chiết khấu chỉ ghi ở cấp đơn `orders.discount`, không trừ trực tiếp vào `unit_price`). |
| **`order_items` vs `orders` (`65.165` đơn Phase 2)** | `0` đơn thiếu dòng hàng; `0` dòng hàng mồ côi; `0` đơn lệch `subtotal`. Giao thoa giữa `329` đơn `CR-04` và `145` đơn `CR-06 (10×)`: **`0` đơn**. | Hai nhóm ngoại lệ `CR-04` và `CR-06` hoàn toàn độc lập (`disjoint`), không gây nhiễu chéo. |
| **Lệch chữ hoa/thường `size` khi nối `returns`** | Khóa thô `(order_id, sku, size)`: **`19` dòng `returns` không khớp**; khi dùng cột `order_items.size_normalized` (Phase 1): **`0` dòng không khớp** (`5.845 / 5.845` khớp `100%`). | Đã có sẵn cột `size_normalized` (`CR-10` Phase 1 `APPROVED`) giải quyết triệt để `19` mismatch mà không sửa cột gốc. |
| **Đa trị & Fan-out `returns ↔ order_items` (`REL-COMP-01`)** | Sau chuẩn hóa size có **`20` khóa** xuất hiện nhiều dòng ở `order_items` được tham chiếu bởi `returns`: gồm **`3` khóa `Shared M:N`** (lặp cả 2 phía) và **`17` khóa `1 Return : Multi Order_Items`** (`0` khóa `Multi Return : 1 Order_Item`; `0` return thuộc đơn `Hủy`). Nếu `returns LEFT JOIN order_items` trực tiếp ở cấp dòng sẽ sinh **`+23` dòng nhân bản** và thổi phồng `SUM(refund_amount)` thêm **`+6.668.000 VNĐ`**. | **CẤM JOIN trực tiếp cấp dòng** giữa `returns` và `order_items`; bắt buộc tổng hợp trước (`pre-aggregate`) mỗi bảng theo `(order_id, sku, size_normalized)` trước khi nối. |
| **Kiểm tra trần hoàn tiền (`refund_amount` vs giá mua)** | Trên `5.845` dòng `returns`: `3.765` dòng có `refund_amount == 1 × unit_price`, `2.080` dòng `< 1 × unit_price`, **`0` dòng `> 1 × unit_price`**. Ở cấp khóa tổng hợp `(order_id, sku, size_normalized)`: **`0 / 5.842` khóa** có `SUM(refund_amount) > SUM(qty × unit_price)`. | Không có bản ghi hoàn tiền vượt trần giá trị dòng hàng khi bảo toàn đầy đủ các dòng `order_items`; vẫn giữ `CR-17/18 BLOCKED` (không suy diễn `return_qty` từ `refund_amount`). |

**Chi tiết 3 khóa `Shared M:N` (`CR-05` / `QT-05`):**
1. `DH0004901 | CM002 | M`: `order_items` có `2` dòng (`qty = 1|1`, `unit_price = 246.000`) ↔ `returns` có `2` dòng (`TH000405`, `TH000406`, hoàn `246.000 | 246.000`) → JOIN thô tạo `2 × 2 = 4` dòng (`+2` dòng dư).
2. `DH0042982 | CM036 | M`: `order_items` có `2` dòng (`qty = 1|1`, `unit_price = 86.000`) ↔ `returns` có `2` dòng (`TH003624`, `TH003625`, hoàn `86.000 | 86.000`) → JOIN thô tạo `4` dòng (`+2` dòng dư).
3. `DH0052484 | CM030 | L`: `order_items` có `2` dòng (`qty = 1|1`, `unit_price = 584.000`) ↔ `returns` có `2` dòng (`TH004542`, `TH004543`, hoàn `526.000 | 526.000`) → JOIN thô tạo `4` dòng (`+2` dòng dư).
*(Cộng thêm `17` khóa có `1` dòng return nối vào `2..3` dòng `order_items` tạo thêm `+17` dòng dư → tổng cộng **`+23` dòng fan-out**.)*

---

## 3. Phân tích `CR-06`: `145` Đơn Hàng Bất thường `orders.total = 10×`

Kiểm tra công thức chuẩn $\text{expected\_total}_{1\times} = \text{subtotal} - \text{discount} + \text{shipping\_fee}$ trên toàn bộ **`65.165` đơn hàng duy nhất** của Phase 2:
- **`65.020` đơn (`99,7775%`):** `orders.total == 1 × expected_total_1x` (khớp chính xác tuyệt đối `0 VNĐ`).
- **`145` đơn (`0,2225%`):** `orders.total == 10 × expected_total_1x` (gấp chính xác `10,000000` lần).
- **`0` đơn (`0,0000%`):** Không có bất kỳ đơn hàng nào lệch theo công thức hay tỷ lệ khác!

### 3.1. Phân rã Đặc trưng & 3 Bằng chứng Độc lập Chứng minh Quy mô `1×` (`Evidence`)

- **Phân rã `145` đơn:** Trạng thái gồm **`137` đơn `Đã giao`** và **`8` đơn `Hủy`**; Năm gồm `62` đơn (`2024`) và `83` đơn (`2025`); Phương thức thanh toán trải đều cả 4 kênh: `COD` (`55`), `Ví điện tử` (`37`), `Thẻ` (`31`), `Chuyển khoản` (`22`).
- **Evidence 1 (`order_items` khớp `1× subtotal`):** Cả **`145 / 145` đơn (`100%`)** có `SUM(order_items.qty × unit_price) == 1 × orders.subtotal` (`0` đơn khớp mức `10×`).
- **Evidence 2 (Quy tắc `shipping_fee` ngưỡng `299.000 VNĐ` khớp `1×`):** Trong `145` đơn có **`30` đơn** mang `1× (subtotal - discount) < 299.000 VNĐ` (nhưng nếu tính theo `10×` thì tất cả đều `> 600.000 VNĐ >= 299.000 VNĐ`). Kết quả thực tế: **`30 / 30` đơn (`100%`) đều bị thu `shipping_fee = 25.000 VNĐ`**, và **`115 / 115` đơn** có `1× >= 299.000 VNĐ` đều có `shipping_fee = 0 VNĐ` — chứng minh `subtotal`, `discount`, `shipping_fee` đều ở đúng thang `1×` thực tế, chỉ riêng trường kết quả `orders.total` bị nhân `10`.
- **Evidence 3 (`returns.refund_amount` trên các đơn bị lỗi `10×` khớp `1×`):** Có **`10` bản ghi trả hàng** phát sinh từ tập `145` đơn này; **`10 / 10` bản ghi (`100%`)** có `refund_amount <= 1 × expected_total_1x` (cao nhất `584.000 VNĐ`, khớp đúng `1× unit_price`, không có bản ghi nào hoàn theo mức `10×`).

### 3.2. Phần Chưa Đủ Bằng chứng (`INSUFFICIENT_EVIDENCE` / `UNKNOWN`)

1. **Số tiền thực thu qua cổng thanh toán (`Ví điện tử`: `37`, `Thẻ`: `31`, `Chuyển khoản`: `22`) và phiếu thu `COD` (`55`):** Bộ dữ liệu không có bảng đối soát sao kê ngân hàng / cổng thanh toán (`payment_gateway_settlement`). Do đó, việc lỗi `10×` chỉ là lỗi ghi log/ETL vào cột `orders.total` (Inference có xác suất cao nhất) hay có trường hợp nào cổng thanh toán thực sự gọi lệnh thu `10×` là **`INSUFFICIENT_EVIDENCE` (cần IT & Kế toán thanh toán xác nhận)**.
2. **Nguyên nhân gốc trong mã nguồn/ETL** (do lỗi nhân nhầm hệ số đơn vị tiền tệ hay lỗi parse chuỗi số trên `0,22%` giao dịch): **`UNKNOWN / NEEDS_CONFIRMATION`**.

---

## 4. Định lượng Tác động Tài chính Theo Từng Giả thuyết (Tách Bạch `Đã giao` vs `Hủy`)

**Mốc tham chiếu Phase 2 hiện tại (`61.921` đơn `Đã giao` / `65.165` tổng đơn):**
- Tổng `subtotal` (`KPI-06 Gross Merchandise Subtotal`): **`39.759.405.000 VNĐ`** (`Đã giao`) | `41.801.579.000 VNĐ` (Toàn bộ đơn).
- Tổng `orders.total` thô (chưa xử lý `10×`): **`39.225.056.000 VNĐ`** (`Đã giao`) | `41.255.631.000 VNĐ` (Toàn bộ đơn).
- Tổng `expected_total_1x = subtotal - discount + shipping_fee`: **`38.429.483.000 VNĐ`** (`Đã giao`) | `40.401.378.000 VNĐ` (Toàn bộ đơn).
- Tổng hoàn tiền `returns.refund_amount`: **`1.835.367.000 VNĐ`** (`100%` thuộc đơn `Đã giao`).

| Mã giả thuyết | Mô tả giả thuyết nghiệp vụ / dữ liệu | Phân loại căn cứ | Tác động trên đơn `Đã giao` (`KPI-05`, `ROAS`, `LTV`, `AOV`) | Tác động trên đơn `Hủy` | Tổng tác động toàn tập đơn | Hệ quả kiểm toán nếu áp dụng |
|---|---|---|---:|---:|---:|---|
| **`H-CR04-1`** *(Bảo toàn số lượng)* | Toàn bộ `330` nhóm trùng khóa trong `order_items` là lượng mua thực của khách (tách dòng giỏ hàng) | **Supported by 4 Evidences** *(Subtotal, Gap=1, Freeship 62 đơn, Returns 3 đơn)* | **`0 VNĐ`** *(giữ khớp `39.759.405.000`)* | `0 VNĐ` | **`0 VNĐ`** *(giữ khớp `41.801.579.000`)* | Bảo toàn `100%` cân đối `orders.subtotal` và trần hoàn tiền `returns`. |
| **`H-CR04-2`** *(Giả lập xóa `242` dòng exact dup)* | Coi `242` dòng dư `CR-04A` là lỗi nhân bản dòng và xóa bỏ | **Contradicted by Evidence** *(vỡ 240 subtotal, 53 freeship, 3 M:N returns)* | **`-70.862.000 VNĐ`** *(221 đơn Đã giao)* | `-5.998.000 VNĐ` *(19 đơn Hủy)* | **`-76.860.000 VNĐ`** *(240 đơn, `-246` sp)* | Làm `240` đơn lệch `orders.subtotal` và `3` đơn có tiền hoàn `>` tiền mua. |
| **`H-CR04-3`** *(Giả lập gộp `89` nhóm khác `qty` lấy `MAX` / `MIN`)* | Coi `89` nhóm `CR-04B` là ghi đè trạng thái giỏ hàng chưa xóa dòng cũ | **Contradicted by Evidence** *(vỡ 89 subtotal & 9 freeship)* | **`-27.442.000 VNĐ`** *(MAX)* / **`-54.884.000 VNĐ`** *(MIN)* | `-787.000` *(MAX)* / `-1.574.000` *(MIN)* | **`-28.229.000 VNĐ`** *(MAX)* / **`-56.458.000 VNĐ`** *(MIN)* | Làm `89` đơn lệch `orders.subtotal`. |
| **`H-CR05-Fanout`** *(Nếu JOIN thô `returns ↔ order_items`)* | JOIN trực tiếp cấp dòng không pre-aggregate trên `20` khóa đa trị | **Verified Join Risk** *(Evidence)* | Thổi phồng hoàn tiền **`+6.668.000 VNĐ`** (`+23` dòng return giả) | `0 VNĐ` | **`+6.668.000 VNĐ`** (`+23` dòng) | Làm sai giảm Net Revenue & làm lệch phân phối lý do trả hàng Q6. |
| **`H-CR06-1`** *(Lỗi nhân hệ số `10×` trên cột `orders.total`)* | Giá trị giao dịch thực là `1× (subtotal - discount + shipping_fee)`; cột `total` bị nhân `10` do lỗi hệ thống | **Supported by 3 Evidences** *(Order Items 145/145, Freeship 30/30, Returns 10/10)*; **Settlement = INSUFFICIENT_EVIDENCE** | Giảm phần thổi phồng `9×`: **`-795.573.000 VNĐ`** *(trên `137` đơn Đã giao: từ `883,97M` về `88,40M`; tương đương `2,07%` tổng doanh thu)* | `-58.680.000 VNĐ` *(trên `8` đơn Hủy: từ `65,20M` về `6,52M`)* | **`-854.253.000 VNĐ`** *(trên `145` đơn: từ `949,17M` về `94,92M`)* | Đưa `100%` (`65.165/65.165`) đơn về công thức tài chính nhất quán mà vẫn giữ nguyên `orders.total` gốc. |
| **`H-CR06-2`** *(Loại trừ tạm thời `145` đơn khỏi KPI doanh thu)* | Tạm tách `145` đơn khỏi mẫu tính doanh thu chính thức trong khi chờ Kế toán đối soát sao kê | **Conservative Sensitivity Scenario** | Loại khỏi mẫu: **`-883.970.000 VNĐ`** *(so với raw)* hoặc **`-88.397.000 VNĐ`** *(so với chuẩn `1×`)* | Loại `8` đơn Hủy | Loại `145` đơn (`0,22%` tổng đơn) | Dùng làm kịch bản độ nhạy (sensitivity bound) ở BG4/BG5 nếu IT chưa kịp xác nhận. |

---

## 5. Đề xuất Các Phương án Xử lý Có Thể Đảo Ngược (Reversible Options — Chờ HITL Chọn)

*(Báo cáo này **KHÔNG tự chọn phương án**. Mọi phương án dưới đây đều tuân thủ nguyên tắc **100% khả nghịch**, không xóa cột gốc và bảo toàn `source_row_id`.)*

### 5.1. Nhóm `CR-04` (`order_items` — `330` nhóm trùng khóa / `661` dòng)
- **`OPT-4A` (Bảo toàn dòng + Khóa thay thế `order_item_surrogate_id` + Flag-and-Mirror `QT-04`):** Giữ nguyên toàn bộ `122.968` dòng và toàn bộ giá trị gốc; thêm cột `order_item_surrogate_id` (`1..122.968`) làm PK kỹ thuật, gắn cờ `is_oi_Lookup_dup_key = True` cho `661` dòng và sao chép phản chiếu sang `QT-04` (`FLAG_AND_MIRROR_NO_DELETE`). *Đảo ngược 100%: chỉ cần bỏ cột surrogate/cờ.*
- **`OPT-4B` (Giữ bảng chi tiết nguyên gốc + Tạo View/Bảng tổng hợp `order_items_agg_by_sku_size` cho JOIN):** Giữ nguyên `order_items.parquet` (`122.968` dòng) giống `OPT-4A`, đồng thời xuất thêm bảng dẫn xuất tổng hợp `SUM(qty)` và `SUM(qty × unit_price)` theo `(order_id, sku, size_normalized)` (`122.637` dòng duy nhất `100%`, tổng tiền vẫn đúng `41.801.579.000 VNĐ`) kèm danh sách `source_row_ids` nối chuỗi để truy vết ngược.
- **`OPT-4C` (Giữ nguyên hiện trạng + Chờ IT xác nhận trước khi cấp PK):** Chỉ xuất bản sao phản chiếu `QT-04` để gửi IT kiểm tra, chưa cấp `order_item_surrogate_id` hay bảng tổng hợp.

### 5.2. Nhóm `CR-05` (`order_items ↔ returns` — `20` khóa đa trị / `+23` fan-out, gồm `3` khóa `Shared M:N`)
- **`OPT-5A` (Flag-and-Mirror `QT-05` + Bắt buộc Pre-Aggregation Contract khi nối `returns`):** Không xóa dòng ở cả `order_items` lẫn `returns`; sao chép phản chiếu các dòng thuộc `20` khóa đa trị (đánh dấu riêng `3` khóa `Shared M:N`) vào `QT-05` (`FLAG_AND_MIRROR_NO_DELETE`), và áp đặt quy tắc bắt buộc mọi truy vấn nối `order_items ↔ returns` ở BG4–BG7 phải nối qua khóa đã tổng hợp `(order_id, sku, size_normalized)` (`0` fan-out, `0 VNĐ` thổi phồng hoàn tiền).
- **`OPT-5B` (Chỉ nối `returns → orders` và `returns → products`, cấm nối `returns ↔ order_items`):** Hạn chế phân tích hoàn trả ở cấp đơn hàng và cấp SKU danh mục cho tới khi IT bổ sung mã dòng đơn hàng (`order_item_id`) vào bảng `returns`.

### 5.3. Nhóm `CR-06` (`orders.total` — `145` đơn bất thường `10×`)
- **`OPT-6A` (Giữ nguyên `orders.total` gốc + Thêm cột `total_validated` + Flag-and-Mirror `QT-06`):** Tuyệt đối không ghi đè cột `orders.total` gốc; tạo cột mới `total_validated = subtotal - discount + shipping_fee` và cờ `is_total_10x_anomaly` (`True` trên `145` đơn), đồng thời sao chép phản chiếu `145` đơn sang `QT-06` (`FLAG_AND_MIRROR_NO_DELETE`). Cho phép chạy đối chiếu độ nhạy song song giữa `total_validated` và kịch bản loại `137` đơn Đã giao ở BG4/BG5. *Đảo ngược 100%: cột `orders.total` gốc còn nguyên vẹn.*
- **`OPT-6B` (Trích tách tạm `145` đơn sang `QT-06` khỏi bảng `orders` chính chờ Kế toán đối soát):** Tách `145` đơn sang `QT-06` kèm `restore_mapping` (nhưng lưu ý sẽ ảnh hưởng khóa ngoại `order_items.order_id` và `10` bản ghi `returns.order_id` nếu không tách đồng bộ theo cascade).
- **`OPT-6C` (Chỉ gắn cờ `is_total_10x_anomaly` + Mirror `QT-06`, chưa tạo `total_validated`):** Giữ nguyên và chặn tính KPI dựa trên `orders.total` (chỉ dùng `subtotal - discount` cho tới khi IT/Kế toán xác nhận).

---

## 6. Hồ sơ Kiểm chứng & Bàn giao Rà soát `CKPT-03`

- Sổ đăng ký chi tiết `495` mục ngoại lệ (`330` nhóm `CR-04` + `20` khóa đa trị `CR-05` + `145` đơn `CR-06`): [BG3_2_CKPT03_EXCEPTION_REGISTER.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT03_EXCEPTION_REGISTER.csv)
- Báo cáo kiểm chứng độc lập bằng Python (`59/59` tệp bất biến SHA-256): [BG3_2_CKPT03_VALIDATION_REPORT.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CKPT03_VALIDATION_REPORT.md)
- Nhật ký thực thi: [BG3_2_ckpt03_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt03_execution_log.txt) | [BG3_2_ckpt03_validation_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG3/BG3_2_ckpt03_validation_log.txt)

**TRẠNG THÁI CUỐI:** **`CKPT-03 Review = READY_FOR_HUMAN_REVIEW`**.  
*Chưa thực thi `CR-04`, `CR-05`, `CR-06`; chưa tạo `QT-04`–`QT-06`; không tự phê duyệt `CKPT-03`.*
