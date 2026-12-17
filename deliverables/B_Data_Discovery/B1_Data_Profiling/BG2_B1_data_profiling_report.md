# BÁO CÁO B1 – DATA PROFILING (10 BẢNG DỮ LIỆU GỐC)
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Khám phá, Tích hợp và Làm giàu Dữ liệu (`BG2` / Nhiệm vụ `B1`)  
**Phạm vi dữ liệu:** `01/01/2024 – 31/12/2025`  
**Ngày thực hiện:** `15/12/2026` | **Vai trò:** Senior Data Analyst & Data Quality Engineer  
**Script tái lập:** [scripts/BG2/B1_data_profiling.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B1_data_profiling.py)  
**Execution Log:** [logs/BG2/B1_execution_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B1_execution_log.txt)  
**Trạng thái hiện tại:** `B1 = READY_FOR_REVIEW` *(Không tự phê duyệt BG2; chưa chạy B2–B6)*  

---

## 1. Mục tiêu và Phạm vi

Nhiệm vụ **B1 – Data Profiling** thực hiện khảo sát định lượng toàn diện trên toàn bộ **10 tệp CSV gốc** của dự án `CM-GRW-DA-10` nhằm lập hồ sơ cấu trúc, giá trị thiếu, trùng lặp, phân bố thống kê, thời gian, định danh và đánh giá chất lượng dữ liệu ban đầu theo 5 chiều.

**Tuân thủ tuyệt đối 10 nguyên tắc kiểm soát của B1:**
- **Chỉ đọc dữ liệu gốc (Read-only):** Toàn bộ 10 tệp CSV gốc giữ nguyên vị trí, tên tệp và dung lượng byte ban đầu; không sửa, không ghi đè, không đổi tên.
- **Đơn bảng thuần túy (Single-table only):** Không thực hiện bất kỳ phép nối (join) hay gộp bảng nào trong B1.
- **Không tiền xử lý lên dữ liệu:** Không xóa bản ghi trùng, không điền giá trị thiếu, không chuẩn hóa định dạng hay làm sạch dữ liệu.
- **Truy xuất 100% từ Python & kiểm chứng độc lập:** Toàn bộ số liệu trong báo cáo được trích xuất trực tiếp từ kết quả chạy thực tế của `scripts/BG2/B1_data_profiling.py` (Python 3.12.10, Pandas 3.1.1, NumPy 2.5.5, `random_seed = 42`, chạy xong trong `85,35` giây với `0` lỗi) kết hợp kiểm chứng độc lập số dòng & tiêu đề cột bằng thư viện chuẩn `csv.reader`.
- **Phân biệt Evidence – Inference – Assumption:** Không tự kết luận dữ liệu sai chỉ vì giá trị khác thường; mọi bất thường đều gắn cờ để điều tra ở B2 và quyết định quy tắc ở BG3.

---

## 2. Danh sách 10 Bảng Dữ liệu và Bảng Ánh xạ Tệp Thực tế

Kiểm tra tự động cho thấy thư mục `data/raw/` hiện mới chỉ chứa `README.md`; cả **10 tệp CSV gốc** đang nằm nguyên vẹn tại thư mục gốc dự án (`C:\Users\cong chua sofia\Downloads\COOLMATE\`) với tên chuẩn (không có tệp mang hậu tố `(1)`). Script thực hiện đọc trực tiếp không di chuyển và không đổi tên tệp:

| STT | Tên bảng logic | Tên tệp thực tế | Đường dẫn thực tế (so với root) | Nằm trong `data/raw/`? | Dung lượng (bytes) | Dung lượng (MB) | Encoding phát hiện | Tình trạng đọc |
|---:|---|---|---|---:|---:|---:|---|---|
| 1 | `campaigns` | `campaigns.csv` | `campaigns.csv` | Không *(ở root)* | `4.371` | `0,0042` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 2 | `ad_daily_spend` | `ad_daily_spend.csv` | `ad_daily_spend.csv` | Không *(ở root)* | `132.718` | `0,1266` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 3 | `sessions` | `sessions.csv` | `sessions.csv` | Không *(ở root)* | `201.418.452` | `192,0876` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 4 | `events` | `events.csv` | `events.csv` | Không *(ở root)* | `129.611.242` | `123,6069` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 5 | `orders` | `orders.csv` | `orders.csv` | Không *(ở root)* | `5.876.947` | `5,6047` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 6 | `order_items` | `order_items.csv` | `order_items.csv` | Không *(ở root)* | `3.348.260` | `3,1932` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 7 | `products` | `products.csv` | `products.csv` | Không *(ở root)* | `3.511` | `0,0033` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 8 | `customers` | `customers.csv` | `customers.csv` | Không *(ở root)* | `1.576.973` | `1,5039` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 9 | `returns` | `returns.csv` | `returns.csv` | Không *(ở root)* | `483.343` | `0,4610` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| 10 | `product_reviews` | `product_reviews.csv` | `product_reviews.csv` | Không *(ở root)* | `828.784` | `0,7904` | `utf-8-sig` (BOM) | `OK` (0 lỗi) |
| | **Tổng cộng (10 bảng)** | | | | **`343.284.601`** | **`327,3817`** | **10/10 `utf-8-sig`** | **10/10 `OK`** |

*Lưu ý môi trường thực thi:* Môi trường Python hiện cài `pandas 3.1.1`, `numpy 2.5.5`, `pyarrow 26.0.1` (`duckdb` và `polars` chưa được cài đặt trong môi trường sandbox). Toàn bộ kiểm chứng độc lập số dòng được thực hiện bằng thư viện chuẩn `csv.reader`.

---

## 3. Tổng quan Số Dòng, Số Cột và Đối chiếu Hồ sơ Gốc

| Bảng dữ liệu | Số dòng (`pandas`) | Số dòng độc lập (`csv.reader`) | Khớp độc lập? | Số cột | Danh sách cột (theo đúng thứ tự gốc) |
|---|---:|---:|:---:|---:|---|
| `campaigns` | `56` | `56` | `True` | `6` | `campaign_id`, `channel`, `campaign_name`, `objective`, `start_date`, `end_date` |
| `ad_daily_spend` | `3.677` | `3.677` | `True` | `5` | `date`, `campaign_id`, `spend_vnd`, `impressions`, `clicks` |
| `sessions` | `1.977.412` | `1.977.412` | `True` | `10` | `session_id`, `visitor_id`, `customer_id`, `session_start`, `device`, `site_version`, `traffic_channel`, `campaign_id`, `landing_page`, `pages_viewed` |
| `events` | `2.309.330` | `2.309.330` | `True` | `4` | `event_id`, `session_id`, `event_ts`, `event_name` |
| `orders` | `65.315` | `65.315` | `True` | `10` | `order_id`, `session_id`, `customer_id`, `order_ts`, `subtotal`, `discount`, `shipping_fee`, `total`, `payment_method`, `order_status` |
| `order_items` | `122.968` | `122.968` | `True` | `5` | `order_id`, `sku`, `size`, `qty`, `unit_price` |
| `products` | `64` | `64` | `True` | `5` | `sku`, `category`, `product_name`, `price`, `size_chart_version` |
| `customers` | `38.369` | `38.369` | `True` | `6` | `customer_id`, `first_order_date`, `city`, `gender`, `birth_year`, `email_subscribed` |
| `returns` | `5.845` | `5.845` | `True` | `7` | `return_id`, `order_id`, `sku`, `size`, `return_date`, `reason_text`, `refund_amount` |
| `product_reviews` | `11.610` | `11.610` | `True` | `6` | `review_id`, `sku`, `customer_id`, `review_date`, `rating`, `review_text` |
| **Tổng cộng** | **`4.534.646`** | **`4.534.646`** | **`10/10 True`** | **`64` cột** | **100% số dòng đọc thành công (`0` dòng lỗi)** |

**Đối chiếu tổng dòng với Hồ sơ `CM-GRW-DA-10`:**
- Toàn bộ 10 bảng khớp 100% giữa `pandas` và `csv.reader` độc lập (`4.534.646` dòng tổng cộng, `64` cột), đồng thời khớp tuyệt đối với các mốc kiểm toán đã xác nhận trong BG1 v1.1 (`events`: `2.309.330`; `order_items`: `122.968`; `orders`: `65.315`; `sessions`: `1.977.412`).
- **Lưu ý minh bạch (Evidence vs. Gap):** Vì tệp văn bản gốc đầy đủ của hồ sơ `CM-GRW-DA-10` (phần mô tả bảng số dòng dự kiến ban đầu) chưa được chép vào thư mục `docs/` của Workspace, báo cáo không tự điền số dòng kỳ vọng giả định từ hồ sơ mà đánh dấu để Con người đối chiếu nhanh với bảng số dòng trong hồ sơ gốc khi rà soát B1.

---

## 4. Kết quả Profiling Chi tiết Từng Bảng (Chi tiết đầy đủ tại `BG2_B1_column_profile.csv`)

### 4.1. `campaigns.csv` (`56` dòng × `6` cột)
- **Định danh & thời gian:** `56` `campaign_id` duy nhất (`CP001`–`CP056`), `0` NULL, `0` trùng; `start_date` từ `2024-01-01` đến `2025-12-10`, `end_date` từ `2024-02-07` đến `2025-12-31`, `0` chiến dịch có `end_date < start_date`.
- **Phân loại:** `channel` có 5 nhóm sạch (`KOL/KOC`: 22 [39,29%], `Email`: 14 [25,00%], `Facebook Ads`: 8 [14,29%], `Google Ads`: 8 [14,29%], `TikTok Ads`: 4 [7,14%]); `objective` có 5 nhóm (`KOL`: 22, `Email`: 14, `Tìm khách mới`: 12, `Thương hiệu`: 4, `Tiếp thị lại`: 4). Không có bất thường chữ hoa/thường hay khoảng trắng.

### 4.2. `ad_daily_spend.csv` (`3.677` dòng × `5` cột)
- **Cấu trúc & khóa:** `731` ngày duy nhất (`2024-01-01`..`2025-12-31`, đủ 366 ngày năm nhuận 2024 + 365 ngày 2025), `42` `campaign_id` duy nhất (chú ý nhỏ hơn 56 chiến dịch ở `campaigns`, sẽ đối chiếu ở B2), `0` dòng trùng toàn dòng hay trùng `(date, campaign_id)`.
- **Cột số (chỉ số gốc, không loại ngoại lệ):**
  - `spend_vnd` (`n=3.644`, thiếu `33` dòng = `0,8975%`): Mean `1.248.490,94` VNĐ, Median `813.000`, Std `3.117.006,82`, Min `132.000`, P25 `588.000`, P75 `1.375.000`, P95 `2.419.000`, **Max `111.300.000` VNĐ** (`0` giá trị 0, `0` âm, `138` IQR outliers cần điều tra — khả năng là phí booking KOL trọn gói hoặc đỉnh Siêu sale, *Inference cần kiểm tra ở B2*).
  - `impressions` (`n=3.677`): Mean `25.101,46`, Median `11.577`, Min `1.931`, P95 `55.272,6`, **Max `1.200.000`** (`97` IQR outliers).
  - `clicks` (`n=3.677`): Mean `596,11`, Median `424`, Min `45`, P95 `1.528,6`, Max `5.027` (`400` IQR outliers).

### 4.3. `sessions.csv` (`1.977.412` dòng × `10` cột)
- **Định danh & thiếu:** `1.973.412` `session_id` duy nhất (`4.000` dòng trùng hoàn toàn); `1.215.938` `visitor_id` duy nhất (tối đa 128 phiên/visitor); `customer_id` trống `1.705.614` dòng (`86,2549%`, `33.506` mã duy nhất); `campaign_id` trống `521.240` dòng (`26,3597%`, `56` mã duy nhất).
- **Cột số:** `pages_viewed` (`n=1.977.412`): Mean `3,3608`, Median `3,0`, Std `1,7597`, Min `1`, P25 `2`, P75 `4`, P95 `6`, Max `21` (`0` giá trị 0/âm, `50.330` IQR outliers trên 7 trang).
- **Phân loại:**
  - `device`: `Mobile` `1.449.492` (`73,30%`), `Desktop` `527.920` (`26,70%`) — sạch, 0 lỗi hoa/thường.
  - `site_version` (5 giá trị sạch): `mobile-3.1` (`29,73%`), `desktop` (`26,70%`), `mobile-3.0` (`19,03%`), `mobile-3.3` (`17,13%`), `mobile-3.2` (`7,41%`).
  - `landing_page` (5 giá trị sạch): `Trang chủ` (`30,00%`), `Trang sản phẩm` (`29,95%`), `Trang danh mục` (`20,05%`), `Trang khuyến mãi` (`12,00%`), `Bài viết blog` (`8,00%`).
  - **`traffic_channel` (`18` giá trị chuỗi gốc):** Phát hiện **9 nhóm bất đồng nhất chữ hoa/thường** (toàn bộ 9 kênh đều có biến thể viết thường, tổng cộng `7.646` dòng viết thường như `facebook ads`: 1.720, `tiktok ads`: 1.244, `google – từ khóa chung`: 1.192, `trực tiếp (direct)`: 945, `tiếp thị lại`: 749, `tự nhiên (organic)`: 747, `google – từ khóa thương hiệu`: 640, `email`: 318, `kol/koc`: 91).

### 4.4. `events.csv` (`2.309.330` dòng × `4` cột)
- **Định danh & trùng:** `2.303.330` `event_id` duy nhất (`6.000` dòng trùng hoàn toàn = `0,2598%`, `0` xung đột nội dung); `1.591.677` `session_id` duy nhất.
- **Phân bố `event_name` (5 giá trị sạch, 0 NULL):** `view_product` `1.595.845` (`69,10%`), `add_to_cart` `351.241` (`15,21%`), `begin_checkout` `194.445` (`8,42%`), `payment_submitted` `102.474` (`4,44%`), `purchase` `65.325` (`2,83%` — trong đó `65.165` `event_id` và `65.165` `session_id` duy nhất, tức `160` dòng `purchase` trùng hoàn toàn `event_id`).
- **Thời gian:** `5` sự kiện rơi vào đầu ngày `2026-01-01` (`00:00:03` đến `00:06:14`).

### 4.5. `orders.csv` (`65.315` dòng × `10` cột)
- **Định danh & trùng:** `65.165` `order_id` duy nhất & `65.165` `session_id` duy nhất (`150` dòng trùng hoàn toàn = `0,2297%`, `0` xung đột); `38.369` `customer_id` duy nhất (tối đa 15 đơn/khách).
- **Cột số (trên toàn bộ `65.315` dòng thô):**
  - `subtotal`: Mean `641.365,35`, Median `545.000`, Std `433.848,85`, Min `51.000`, P25 `332.000`, P75 `857.000`, P95 `1.496.000`, Max `4.215.000` (`0` bằng 0/âm; `2.171` IQR outliers).
  - `discount`: Mean `26.843,42`, Median `0`, P75 `29.000`, P95 `139.300`, Max `986.000` (`42.241` dòng = 0; `0` âm).
  - `shipping_fee`: Chỉ nhận 2 giá trị là `0` (`51.290` dòng thô) và `25.000` (`14.025` dòng thô); kiểm tra nội bảng trên `65.165` đơn duy nhất xác nhận **0 ngoại lệ** với quy tắc `subtotal - discount >= 299.000` (`51.178` ship `0đ`; `13.987` ship `25.000đ`).
  - **`total`:** Mean `632.969,12`, Median `516.000`, P95 `1.453.300`, **Max `25.420.000` VNĐ** (`2.374` IQR outliers). Kiểm tra đẳng thức nội bảng (`total` vs `subtotal - discount + shipping_fee`) phát hiện đúng **`145` đơn duy nhất** (`137` Đã giao + `8` Hủy; `0` đơn lệch theo quy luật khác) có `total = 10 × (subtotal - discount + shipping_fee)`, tổng chênh lệch **`854.253.000` VNĐ** (riêng đơn Đã giao: **`795.573.000` VNĐ**).
- **Phân loại:** `payment_method` (4 giá trị sạch): `COD` (`42,08%`), `Ví điện tử` (`29,90%`), `Thẻ` (`17,86%`), `Chuyển khoản` (`10,16%`); `order_status` (2 giá trị sạch): `Đã giao` (`62.059` dòng thô = `95,01%`), `Hủy` (`3.256` dòng thô = `4,99%`).

### 4.6. `order_items.csv` (`122.968` dòng × `5` cột)
- **Định danh & phân loại:** `65.165` `order_id` duy nhất, `64` `sku` duy nhất, `0` NULL. Cột **`size`** có **`10` giá trị chuỗi gốc** tạo **5 nhóm lẫn chữ hoa/thường** (`L`/`l`: 125, `M`/`m`: 124, `XL`/`xl`: 76, `S`/`s`: 39, `XXL`/`xxl`: 30 — tổng `394` dòng viết thường).
- **Cột số:** `qty` chỉ nhận giá trị `1` và `2` (Mean `1,1420`, Median `1,0`, `17.457` dòng có `qty = 2`); `unit_price` Mean `296.484,35`, Median `274.000`, Min `51.000`, P95 `601.000`, Max `684.000` (`0` outliers, `0` âm/bằng 0).
- **Trùng lặp phức hợp:** Ghi nhận `242` dòng trùng hoàn toàn (`241` nhóm / `240` đơn) và `88` nhóm (`89` nhóm khi `UPPER(size)`) trùng `(order_id, sku, size)` nhưng khác `qty` (`0` nhóm khác `unit_price`). Chưa xóa và chưa nối với `orders.subtotal` ở B1.

### 4.7. `products.csv` (`64` dòng × `5` cột)
- **Cấu trúc sạch:** `64` `sku` duy nhất (`CM001`–`CM064`), `0` NULL, `0` trùng; `9` danh mục (`Áo thun`: 10, `Áo polo`/`Quần short`/`Quần lót – boxer`/`Đồ thể thao`: 8 mỗi loại, `Quần jean`/`Áo khoác`/`Áo sơ mi`: 6 mỗi loại, `Tất`: 4); `size_chart_version` gồm `v1` (`60` SKU = `93,75%`) và `v2 (từ 15/03/2025)` (`4` SKU = `6,25%`).
- **Cột số:** `price` Mean `308.218,75`, Median `283.000`, Min `51.000`, Max `684.000` (`1` IQR outlier tại mức `684.000` VNĐ — áo khoác, hợp lệ về ngữ nghĩa).

### 4.8. `customers.csv` (`38.369` dòng × `6` cột)
- **Cấu trúc sạch:** `38.369` `customer_id` duy nhất, `0` NULL, `0` trùng; `city` có 6 nhóm (`TP.HCM`: 33,85%, `Hà Nội`: 30,41%, `Tỉnh khác`: 21,65%, `Đà Nẵng`: 5,88%, `Cần Thơ`: 4,13%, `Hải Phòng`: 4,09%); `gender` gồm `Nam` (`81,70%`) và `Nữ` (`18,30%`).
- **Cột số:** `birth_year` Min `1975`, Median `1991`, Max `2006` (`0` outliers); `email_subscribed` nhị phân `0`/`1` (`55,23%` đăng ký nhận email). Có `1` dòng `first_order_date = 2026-01-01` ngoài biên 2025.

### 4.9. `returns.csv` (`5.845` dòng × `7` cột)
- **Cấu trúc & thiếu schema:** `5.845` `return_id` duy nhất (`0` trùng, `0` NULL trên 7 cột hiện hữu), `5.660` `order_id` duy nhất, `64` `sku` duy nhất; **`size`** sạch 100% chữ hoa (5 giá trị `S/M/L/XL/XXL`). **Đặc biệt: cột `return_qty` KHÔNG TỒN TẠI trong schema.**
- **Cột số & văn bản:** `refund_amount` Mean `314.006,33`, Median `276.000`, Min `36.000`, Max `684.000` (`0` outliers, `0` bằng 0/âm). `reason_text` có `24` chuỗi phân biệt (`0` NULL), phát hiện **`200` dòng viết tắt `'ko'` thay `'không'`**.
- **Bất thường ngày nổi bật:** `return_date` ghi nhận **`156` dòng tập trung vào đúng một ngày `2025-12-31`** (cao gấp 6,5 lần ngày cao thứ hai là `2025-06-13` với `24` dòng) — cần điều tra ở B2.

### 4.10. `product_reviews.csv` (`11.610` dòng × `6` cột)
- **Cấu trúc sạch:** `11.610` `review_id` duy nhất, `9.796` `customer_id` duy nhất, `64` `sku` duy nhất, `0` NULL, `0` trùng.
- **Cột số & văn bản:** `rating` (1–5 sao): Mean `4,3009`, Median `5,0`, P25 `4,0` (`1.059` dòng 1–2 sao rơi dưới ngưỡng IQR `2,5`, hoàn toàn tự nhiên với thang Likert). `review_text` có `15` mẫu câu sạch.
- **Bất thường ngày nổi bật:** Tương tự `returns`, `review_date` ghi nhận **`354` dòng tập trung vào đúng ngày `2025-12-31`** (cao gấp 9,3 lần ngày cao thứ hai là `2025-12-02` với `38` dòng) — cần điều tra ở B2.

---

## 5. Missing Value Analysis (Chi tiết 65 dòng tại `BG2_B1_missing_value_report.csv`)

Trên tổng số `64` cột thực tế của 10 bảng, **61/64 cột có tỷ lệ thiếu `0,00%`** (`0` empty string, `0` whitespace-only, `0` special token như `NULL`/`NA`/`N/A`). Chỉ có **3 cột có giá trị thiếu thực tế** và **1 cột thiếu hoàn toàn ở mức schema**:

| Bảng | Cột cần chú ý | Tổng dòng | Số giá trị thiếu | Tỷ lệ thiếu (%) | Kiểu thiếu phát hiện | Đánh giá ảnh hưởng & Đề xuất kiểm tra tiếp |
|---|---|---:|---:|---:|---|---|
| `ad_daily_spend` | **`spend_vnd`** | `3.677` | **`33`** | **`0,8975%`** | `empty_string/NULL(33)` | **High:** Cả `33/33` dòng đều có `impressions > 0` & `clicks > 0` trên 15 chiến dịch (`CP001..CP020`). Không gán 0, không tự nội suy; giữ NULL và chạy sensitivity ở BG4/BG5. |
| `sessions` | **`customer_id`** | `1.977.412` | **`1.705.614`** | **`86,2549%`** | `empty_string/NULL(1705614)` | **High:** Phiên ẩn danh chưa đăng nhập; kiểm tra khả năng stitching qua `visitor_id` ở B2. |
| `sessions` | **`campaign_id`** | `1.977.412` | **`521.240`** | **`26,3597%`** | `empty_string/NULL(521240)` | **Medium:** Phiên Direct, Organic hoặc KOL untagged; đối chiếu tỷ lệ thiếu theo `traffic_channel` ở B2. |
| `sessions` | `session_start` | `1.977.412` | `0` | `0,00%` | `None` | **Low (về thiếu)** nhưng **High về định dạng** (xem Mục 7). |
| `sessions` | `site_version` | `1.977.412` | `0` | `0,00%` | `None` | **Low:** Đầy đủ 100%, 5 giá trị sạch. |
| `returns` | `reason_text` | `5.845` | `0` | `0,00%` | `None` | **Low (về thiếu):** Đầy đủ 100%, lưu ý `200` dòng viết tắt `'ko'`. |
| `returns` | **`return_qty`** | `5.845` | **`5.845`** | **`100,00%`** | **`COLUMN_NOT_EXIST_IN_SCHEMA`** | **Critical:** Chặn hoàn toàn `KPI-08B` (Unit Return Rate); dùng `KPI-08C` (Return Record Rate proxy) và xác minh nghiệp vụ ở B2. |

---

## 6. Duplicate Analysis (Chi tiết 34 kiểm tra tại `BG2_B1_duplicate_report.csv`)

Không có bản ghi nào bị xóa ở B1. Các phát hiện trùng lặp trọng yếu chia làm 3 nhóm:

1. **Trùng hoàn toàn cả dòng (Exact Full-Row Duplicates – `0` xung đột nội dung):**
   - `sessions.csv`: **`4.000`** dòng dư (`4.000` nhóm, `0,2023%` bảng), trùng chính xác trên cả `session_id` và toàn dòng.
   - `events.csv`: **`6.000`** dòng dư (`6.000` nhóm, `0,2598%` bảng), trùng chính xác trên `event_id` và toàn dòng (trong đó có `160` dòng `purchase` trùng).
   - `orders.csv`: **`150`** dòng dư (`150` nhóm, `0,2297%` bảng), trùng chính xác trên `order_id`, `session_id` và toàn dòng.
   - 6 bảng `campaigns`, `ad_daily_spend`, `products`, `customers`, `returns`, `product_reviews`: **`0`** dòng trùng hoàn toàn.
2. **Trường hợp đặc biệt `order_items.csv` (phân biệt 3 tầng theo yêu cầu B1.3):**
   - **Trùng hoàn toàn cả dòng `(order_id, sku, size, qty, unit_price)`:** **`242`** dòng dư trong **`241`** nhóm (`483` dòng liên quan, `0,1968%`), ảnh hưởng **`240`** đơn hàng.
   - **Trùng khóa ghép `(order_id, sku, size)` – phân biệt hoa/thường:** **`330`** dòng dư trong **`329`** nhóm (`0,2684%`), gồm **`88` nhóm khác `qty`** và **`0` nhóm khác `unit_price`**.
   - **Trùng khóa ghép `(order_id, sku, UPPER(size))` – không phân biệt hoa/thường:** **`331`** dòng dư trong **`330`** nhóm (`0,2692%`), gồm **`89` nhóm khác `qty`** và **`0` nhóm khác `unit_price`**.
   - *Quy tắc kiểm soát:* Tuyệt đối không xóa ở B1; đối chiếu tổng `qty × unit_price` với `orders.subtotal` ở B2 để xác minh bản chất giỏ hàng trước khi lập quy tắc BG3.
3. **Trùng định danh do quan hệ 1–nhiều tự nhiên (không phải lỗi):** `visitor_id` trên `sessions` (`761.474` lượt lặp trên `422.757` visitor quay lại), `customer_id` trên `orders` (`26.946` lượt mua lặp trên `15.836` khách), `session_id` trên `events` (`717.653` sự kiện đa bước), `order_id` trên `order_items` (`57.803` dòng đa sản phẩm) và `returns` (`185` dòng trả nhiều món trên `181` đơn), `campaign_id` trên `ad_daily_spend` & `sessions`, `sku` trên bảng giao dịch.

---

## 7. Date & Time Analysis (Chi tiết 9 cột tại `BG2_B1_date_time_profile.csv`)

Toàn bộ `9` cột thời gian đều được kiểm tra bằng regex và parse trong bộ nhớ (không sửa dữ liệu gốc), đạt **`0` giá trị không parse được (`unparseable_count = 0`)**:

| Bảng | Cột thời gian | Phân bố định dạng phát hiện | Lỗi parse | Nhỏ nhất | Lớn nhất | Trước `2024-01-01` | Sau `2025-12-31` | Bất thường & Quan sát nổi bật |
|---|---|---|---:|---|---|---:|---:|---|
| `campaigns` | `start_date` | `YYYY-MM-DD`: 56 | `0` | `2024-01-01` | `2025-12-10` | `0` | `0` | Sạch, trong phạm vi. |
| `campaigns` | `end_date` | `YYYY-MM-DD`: 56 | `0` | `2024-02-07` | `2025-12-31` | `0` | `0` | `0` chiến dịch có `end_date < start_date`. |
| `ad_daily_spend` | `date` | `YYYY-MM-DD`: 3.677 | `0` | `2024-01-01` | `2025-12-31` | `0` | `0` | Đủ `731` ngày liên tục (`2024` nhuận + `2025`). |
| `sessions` | **`session_start`** | **`YYYY-MM-DD HH:MM:SS`: 1.740.292; `DD/MM/YYYY HH:MM`: 237.120** | `0` | `2024-01-01 00:03:20` | `2025-12-31 23:59:57` | `0` | `0` | **Lẫn 2 định dạng (11,99% thiếu giây `HH:MM`)**; phủ đủ 24/24 giờ. |
| `events` | **`event_ts`** | `YYYY-MM-DD HH:MM:SS`: 2.309.330 | `0` | `2024-01-01 00:04:17` | **`2026-01-01 00:06:14`** | `0` | **`5`** | `5` sự kiện rơi vào 6 phút đầu `2026-01-01`; phủ 24/24 giờ. |
| `orders` | **`order_ts`** | `YYYY-MM-DD HH:MM:SS`: 65.315 | `0` | `2024-01-01 00:50:32` | **`2026-01-01 00:02:44`** | `0` | **`2`** | `2` đơn đặt rạng sáng `2026-01-01` (`00:01:08`, `00:02:44`); phủ 24/24 giờ. |
| `customers` | **`first_order_date`** | `YYYY-MM-DD`: 38.369 | `0` | `2024-01-01` | **`2026-01-01`** | `0` | **`1`** | `1` khách có ngày đơn đầu tiên `2026-01-01`. |
| `returns` | **`return_date`** | `YYYY-MM-DD`: 5.845 | `0` | `2024-01-07` | `2025-12-31` | `0` | `0` | **Tụ điểm bất thường: `156` dòng dồn vào ngày `2025-12-31`** (ngày cao thứ hai chỉ `24` dòng). |
| `product_reviews` | **`review_date`** | `YYYY-MM-DD`: 11.610 | `0` | `2024-01-06` | `2025-12-31` | `0` | `0` | **Tụ điểm bất thường: `354` dòng dồn vào ngày `2025-12-31`** (ngày cao thứ hai chỉ `38` dòng). |

---

## 8. Identifier Analysis (Chi tiết 21 lượt xuất hiện tại `BG2_B1_identifier_profile.csv`)

Kiểm tra regex trên cả **21 lượt xuất hiện của 9 mã định danh** xác nhận **`0` giá trị sai mẫu định dạng** (`^CP\d{3}$`, `^SS\d{8}$`, `^EV\d{9}$`, `^V\d{7}$`, `^KH\d{6}$`, `^DH\d{7}$`, `^CM\d{3}$`, `^TH\d{6}$`, `^DG\d{6}$`):

- **5 khóa sẵn sàng làm Primary Key ngay trên dữ liệu thô (`0` NULL, `0` trùng):** `campaigns.campaign_id` (`56`), `products.sku` (`64`), `customers.customer_id` (`38.369`), `returns.return_id` (`5.845`), `product_reviews.review_id` (`11.610`). *(Ngoài ra khóa ghép `(date, campaign_id)` trên `ad_daily_spend` duy nhất `3.677/3.677`).*
- **3 khóa tiềm năng làm Primary Key nhưng chưa duy nhất trên dữ liệu thô (cần xử lý ở B2/BG3):** `sessions.session_id` (`4.000` trùng), `events.event_id` (`6.000` trùng), `orders.order_id` (`150` trùng).
- **1 bảng chưa có Primary Key tự nhiên rõ ràng:** `order_items` (không có cột `order_item_id`; khóa ghép `(order_id, sku, size)` vẫn trùng `330`/`331` dòng).
- **Khóa ngoại tiềm năng cần kiểm tra toàn vẹn tham chiếu (Referential Integrity) ở B2:** `ad_daily_spend.campaign_id` (`42` vs `56` ở `campaigns`), `sessions.campaign_id` (`26,36%` NULL), `sessions.customer_id` (`86,25%` NULL), `sessions.visitor_id` (quan hệ với `customer_id`), `events.session_id`, `orders.session_id`, `orders.customer_id`, `order_items.order_id`/`sku`, `returns.order_id`/`sku`, `product_reviews.customer_id`/`sku`.

---

## 9. Data Quality Assessment Theo 5 Chiều (Chi tiết tại `BG2_B1_quality_assessment.csv`)

| Mã | Chiều chất lượng | Bảng / Phạm vi | Mức độ | Bằng chứng định lượng (Evidence) | Hướng kiểm tra tiếp (không kết luận nguyên nhân ở B1) |
|---|---|---|---|---|---|
| `DQ-01` | **Completeness** | `returns.return_qty` | **Critical** | Cột `return_qty` không tồn tại trong schema (`5.845/5.845` thiếu 100%). | Xác minh quy tắc ghi nhận số lượng trả ở B2; giữ `KPI-08B` BLOCKED. |
| `DQ-04` | **Uniqueness** | `sessions`, `events`, `orders` | **Critical** | Trùng hoàn toàn: `4.000` `sessions`, `6.000` `events` (gồm `160` `purchase`), `150` `orders` (`0` xung đột nội dung). | Xác minh cơ chế phát sinh trùng & tác động khóa ngoại ở B2 trước khi khử ở BG3. |
| `DQ-05` | **Uniqueness** | `order_items` | **Critical** | `242` dòng trùng hoàn toàn (`241` nhóm / `240` đơn); `88`/`89` nhóm trùng `(order_id, sku, size)` khác `qty`. | Cấm xóa ở B1; đối chiếu tổng tiền với `orders.subtotal` ở B2. |
| `DQ-06` | **Validity** | `orders.total` | **Critical** | `145` đơn duy nhất (`137` Đã giao, `8` Hủy) có `total = 10 × (subtotal - discount + shipping_fee)`, chênh lệch `854.253.000` VNĐ (`795.573.000` VNĐ đơn Đã giao). | Ghi nhận bất thường toán học nội bảng; đề xuất quy tắc cách ly/chuẩn hóa ở B2/BG3. |
| `DQ-02` | **Completeness** | `ad_daily_spend.spend_vnd` | **High** | `33` dòng (`0,8975%`) thiếu `spend_vnd` trên 15 chiến dịch; `33/33` đều có `impressions > 0` & `clicks > 0`. | Giữ NULL ở staging, kiểm tra phân bố ngày/chiến dịch ở B2. |
| `DQ-08` | **Consistency** | `sessions` (`session_start`, `traffic_channel`) | **High** | `session_start` lẫn 2 định dạng (`237.120` dòng `DD/MM/YYYY HH:MM` thiếu giây); `traffic_channel` có 9 nhóm lẫn hoa/thường (`7.646` dòng viết thường). | Kiểm tra ảnh hưởng làm tròn giây lên thứ tự `session_start` vs `event_ts` ở B2. |
| `DQ-09` | **Consistency** | `order_items.size` | **High** | `10` giá trị (5 nhóm lẫn hoa/thường, `394` dòng viết thường) so với `5` giá trị chữ hoa ở `returns.size`. | Kiểm tra độ khớp khi nối theo `size` ở B2; chuẩn hóa `UPPER` ở BG3. |
| `DQ-12` | **Timeliness** | `orders` & `returns` | **High** | Thiếu `delivery_date`; `returns.return_date` dừng tại `2025-12-31` (kèm tụ điểm `156` dòng đúng ngày `2025-12-31`). | Kiểm soát cắt cụt phải 60d/180d/`240-day observation proxy` ở BG4/BG5. |
| `DQ-03` | **Completeness** | `sessions` (`customer_id`, `campaign_id`) | **Medium** | `customer_id` trống `86,2549%` (`1.705.614`); `campaign_id` trống `26,3597%` (`521.240`). | Kiểm tra phân bố trống `campaign_id` theo kênh & stitching `visitor_id` ở B2. |
| `DQ-10` | **Consistency** | `returns.reason_text` | **Medium** | `200` dòng viết tắt `'ko'` thay `'không'` trên 24 chuỗi lý do. | Chuẩn hóa văn bản tiếng Việt trước bước phân loại AI ở BG4. |
| `DQ-11` | **Timeliness** | `orders`, `events`, `customers` | **Medium** | Dòng sau `2025-12-31 23:59:59`: `5` `events`, `2` `orders`, `1` `customers`. | Kiểm tra ở B2 xem thuộc phiên chuyển giao nửa đêm `31/12/2025` hay không. |
| `DQ-07` | **Validity** | `orders.shipping_fee` | **Low** | `0` ngoại lệ trên `65.165` đơn duy nhất với quy tắc `subtotal - discount >= 299.000đ`. | Đạt chuẩn hợp lệ nội bảng 100%. |

---

## 10. Các Phát hiện Quan trọng (Phân tách Evidence – Inference – Assumption)

1. **[Evidence] Mất độ chính xác giây trên `237.120` dòng `sessions.session_start`:** Không chỉ khác thứ tự ngày/tháng (`DD/MM/YYYY` vs `YYYY-MM-DD`), nhóm này còn bị cắt thành phần giây (`HH:MM` thay vì `HH:MM:SS`). **[Inference]:** Có thể làm `session_start` bị làm tròn về `:00` giây khi đối chiếu thứ tự với `events.event_ts` ở B2.
2. **[Evidence] Tụ điểm bất thường vào đúng ngày cuối kỳ `2025-12-31`:** `returns.return_date` có **`156`** dòng (gấp 6,5 lần ngày cao thứ hai) và `product_reviews.review_date` có **`354`** dòng (gấp 9,3 lần ngày cao thứ hai) tập trung tại `2025-12-31`. **[Inference]:** Có khả năng ngày thực tế vượt quá `31/12/2025` đã bị kẹp trần (clamped) về `2025-12-31` — cần xác minh phân bố khoảng cách `return_date - order_ts` và `review_date - order_ts` tại B2.
3. **[Evidence] 145 đơn sai hệ số 10x trên `orders.total` (`854.253.000` VNĐ):** Xuất hiện rõ ở `orders.total` Max = `25.420.000` VNĐ trong khi `subtotal` Max = `4.215.000` VNĐ. Chưa kết luận nguyên nhân lỗi hệ thống thanh toán hay lỗi nhập liệu cho đến khi đối chiếu thêm ở B2.
4. **[Evidence] Trùng lặp 3 tầng ở `order_items.csv`:** `242` dòng trùng hoàn toàn (`240` đơn) + `88`/`89` nhóm trùng khóa khác `qty` + `0` nhóm khác `unit_price`. Không tự xóa ở B1.
5. **[Evidence] Trùng hoàn toàn có hệ thống ở 3 bảng sự kiện/giao dịch lớn:** `4.000` `sessions`, `6.000` `events` (gồm `160` `purchase`), `150` `orders` — tất cả đều có `0` xung đột nội dung.
6. **[Evidence] Thiếu `spend_vnd` trên `33` ngày vẫn chạy quảng cáo (`impressions > 0`, `clicks > 0`) và chỉ có `42` `campaign_id` trong `ad_daily_spend` so với `56` ở `campaigns`.**
7. **[Evidence] 100% quy tắc freeship `subtotal - discount >= 299.000đ` hợp lệ nội bảng (`0` ngoại lệ trên `65.165` đơn).**
8. **[Evidence] Ngoại lệ phân bố chi tiêu `ad_daily_spend.spend_vnd` đạt Max `111.300.000` VNĐ (`138` IQR outliers) và `impressions` Max `1.200.000`:** Cần đối chiếu với `campaigns.channel` ở B2 (khả năng là chi phí KOL hoặc siêu sale, không mặc định là lỗi).

---

## 11. Danh sách Vấn đề Bàn giao Cần Giải quyết ở B2 (Data Integration & ERD)

1. **Kiểm tra toàn vẹn tham chiếu (Referential Integrity & Orphan Keys)** cho toàn bộ 13 cặp khóa ngoại tiềm năng giữa 10 bảng (tuyệt đối chưa nối ở B1).
2. **Đối chiếu `order_items` ↔ `orders.subtotal`:** Xác minh tác động tài chính của `242` dòng trùng hoàn toàn và `88`/`89` nhóm khác `qty` để phân định bản ghi hợp lệ vs. bản ghi trùng ETL.
3. **Đối chiếu `campaigns.campaign_id` (`56`) vs. `ad_daily_spend.campaign_id` (`42`) & `sessions.traffic_channel` vs. `campaigns.channel`:** Xác nhận 14 chiến dịch không có spend và lập bảng ánh xạ kênh chính thức qua `campaign_id`.
4. **Kiểm tra quan hệ `events` ↔ `sessions` ↔ `orders` quanh mốc nửa đêm `31/12/2025 – 01/01/2026`:** Xác minh `5` events, `2` orders và `1` customer ngày `01/01/2026`, cũng như thứ tự thời gian giữa `session_start` thiếu giây (`DD/MM/YYYY HH:MM`) với `event_ts`.
5. **Điều tra hiện tượng tụ điểm ngày `2025-12-31`** trên `returns.return_date` (`156` dòng) và `product_reviews.review_date` (`354` dòng) thông qua độ trễ so với `orders.order_ts`.
6. **Kiểm tra phân bố `ad_daily_spend.spend_vnd` (Max `111,3` triệu & `33` NULL)** theo loại chiến dịch (`campaigns.channel`/`objective`).
7. **Đánh giá khả năng stitching `visitor_id` ↔ `customer_id`** trên `sessions` (quan hệ 1-1 hay nhiều-nhiều) và tỷ lệ `campaign_id` trống theo từng `traffic_channel`.
8. **Xác nhận vị trí chuẩn của 10 tệp CSV gốc** (giữ ở root hay di chuyển có log SHA-256 vào `data/raw/`) và đối chiếu tổng dòng với tệp văn bản gốc `CM-GRW-DA-10` khi được bổ sung vào `docs/`.

---

## 12. Kết luận

Nhiệm vụ **B1 – Data Profiling** đã hoàn tất đầy đủ 7 mục nghiệp vụ (`B1.1`–`B1.7`) với toàn bộ **7 sản phẩm đầu ra**, **1 script tái lập** và **1 execution log** (0 lỗi, 10/10 bảng khớp đối chứng độc lập giữa `pandas` và `csv.reader`, 10/10 tệp CSV gốc nguyên vẹn).

- **Chưa chạy** B2, B3, B4, B5 hoặc B6.
- **Không tự phê duyệt** BG2.

**TRẠNG THÁI CUỐI: `B1 = READY_FOR_REVIEW`.**
