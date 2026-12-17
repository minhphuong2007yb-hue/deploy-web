# BÁO CÁO KIỂM ĐỊNH ĐỘC LẬP & BẰNG CHỨNG PYTHON – BG1 v1.1
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Giai đoạn:** BG1 – Audit & Correction v1.1  
**Vai trò thực hiện:** Senior Data Analyst, Data Quality Auditor & Independent Analytics Reviewer  
**Kịch bản kiểm toán tái lập:** `scratch/bg1_v1_1_audit.py` (chỉ đọc 10 tệp CSV gốc; **0 thay đổi trên dữ liệu gốc**; giữ nguyên toàn bộ 5 tệp BG1 v1.0 để đối chiếu lịch sử)  
**Trạng thái cuối:** `BG1 = PENDING HUMAN REVIEW`  

---

## 1. Tóm tắt Kết quả Kiểm định Tổng thể 10 Tệp CSV Gốc (Bằng chứng Python)

Toàn bộ 10 tệp dữ liệu gốc tại `C:\Users\cong chua sofia\Downloads\COOLMATE` đã được kiểm toán độc lập bằng Python (chế độ đọc thuần túy). Không có bất kỳ tệp CSV gốc nào bị sửa hoặc ghi đè.

| STT | Tệp CSV gốc | Tổng dòng thô | Khóa kiểm tra | Tổng khóa duy nhất | Bản ghi trùng hoàn toàn | Phát hiện chất lượng & sai lệch tài chính (Python Verified) |
|---:|---|---:|---|---:|---:|---|
| 1 | `sessions.csv` | `1.977.412` | `session_id` | `1.973.412` | **`4.000`** *(0 xung đột)* | **`237.120`** dòng thô `session_start` định dạng `DD/MM/YYYY` (`236.629` sau khử trùng); `1.702.129` phiên duy nhất NULL `customer_id`; `520.167` NULL `campaign_id`; lẫn chữ hoa/thường `traffic_channel`. |
| 2 | `events.csv` | `2.309.330` | `event_id` | `2.303.330` | **`6.000`** *(0 xung đột)* | `65.325` dòng `purchase` thô $\rightarrow$ **`65.165` `event_id` `purchase` duy nhất** & **`65.165` `session_id` `purchase` duy nhất**, **khớp 100% (1-1, 0 lệch)** với `65.165` đơn hàng duy nhất của `orders.csv`. Chênh lệch `160` ban đầu hoàn toàn do bản ghi trùng `event_id`. |
| 3 | `orders.csv` | `65.315` | `order_id` | `65.165` | **`150`** *(0 xung đột)* | `61.921` đơn Đã giao + `3.244` đơn Hủy; **`145` đơn sai hệ số 10x** (`137` Đã giao + `8` Hủy, lệch **`854.253.000 VNĐ`** toàn bộ / **`795.573.000 VNĐ`** đơn Đã giao); **`2` đơn biên `01/01/2026`** (`DH0065164`, `DH0065165`); quy tắc freeship `subtotal - discount >= 299k` khớp **100%** (`51.178` ship 0đ + `13.987` ship 25.000đ). |
| 4 | `order_items.csv` | `122.968` | `(order_id, sku, size, qty, unit_price)` | `122.726` nhóm | **`242` dòng dư** (`241` nhóm / `240` đơn) | **`88` nhóm** (exact case; **`89` nhóm** sau `UPPER(size)`) trùng `(order_id, sku, size)` nhưng khác `qty`; **`394` dòng `size` viết thường**. `SUM(qty × unit_price)` thô khớp `orders.subtotal` **100%** (lệch `0 VNĐ`); giả lập xóa 242 dòng trùng làm **240 đơn lệch `subtotal` tổng cộng `76.860.000 VNĐ`**. **CẤM tự xóa.** |
| 5 | `returns.csv` | `5.845` | `return_id` | `5.845` (`5.660` đơn) | `0` | **Không có cột `return_qty`** (`KPI-08B` = `BLOCKED`); `2.080/5.845` dòng có `refund_amount < list_price` (do chiết khấu) và `3.765` dòng `= 1x list_price` $\rightarrow$ không thể dùng `refund_amount / unit_price` để suy ra số lượng trả; `0` dòng trùng đơn Hủy. |
| 6 | `ad_daily_spend.csv` | `3.677` | `(date, campaign_id)` | `3.677` | `0` | **`33` dòng `spend_vnd = NULL`** (trên 15 chiến dịch), **33/33 dòng đều có `impressions > 0` & `clicks > 0`** $\rightarrow$ giữ NULL ở staging, chỉ chạy sensitivity riêng; `14` chiến dịch Email (`CP043–CP056`) không có dòng chi phí. |
| 7 | `customers.csv` | `38.369` | `customer_id` | `38.369` | `0` | `37.252` khách có $\ge 1$ đơn giao thành công trong `2024–2025`; **`1.117` khách không có đơn giao** (chỉ có đơn Hủy); **`773` khách lệch `first_order_date`** so với đơn giao đầu tiên. Cắt cụt phải: **`10.246` khách** chưa đủ 180d (`27.006` đủ); **`13.047` khách** chưa đủ 240d (`24.205` đủ). |
| 8 | `campaigns.csv` | `56` | `campaign_id` | `56` | `0` | `42` chiến dịch trả phí (`CP001–CP042`) + `14` chiến dịch Email (`CP043–CP056`); `channel` khác cấp độ với `sessions.traffic_channel` $\rightarrow$ bắt buộc nối bằng `campaign_id`. |
| 9 | `products.csv` | `64` | `sku` | `64` | `0` | 9 danh mục; `size_chart_version = v2 (từ 15/03/2025)` chỉ áp dụng trên **4 SKU Quần jean** (`CM027–CM030`), đối chứng `v1` trên **2 SKU Quần jean** (`CM031–CM032`) và 58 SKU danh mục khác. |
| 10 | `product_reviews.csv` | `11.610` | `review_id` | `11.610` | `0` | Không có khóa trùng hay NULL; dùng đối chiếu bổ trợ cho Q6. |

---

## 2. Chi tiết Các Sai lệch Tài chính & Ngoại lệ Trọng yếu (Financial & Integrity Audit)

### 2.1. Sai lệch hệ số 10x trên `orders.total` (`EX-02` / `R12`)
- **Phát hiện Python:** Đúng **`145`** đơn hàng duy nhất vi phạm đẳng thức `total = subtotal - discount + shipping_fee`, và **100% (145/145)** đều tuân theo chính xác quy luật lỗi `total = 10 × (subtotal - discount + shipping_fee)` (`0` đơn lệch theo bất kỳ quy luật nào khác).
- **Phân rã theo trạng thái đơn hàng:**
  - `137` đơn `Đã giao` $\rightarrow$ thổi phồng **`795.573.000 VNĐ`** doanh thu.
  - `8` đơn `Hủy` $\rightarrow$ thổi phồng **`58.680.000 VNĐ`** tổng giá trị đơn hủy.
  - **Tổng sai lệch tài chính thổi phồng:** **`854.253.000 VNĐ`**.
- **Quy tắc kiểm tra, lưu lỗi và đề xuất xử lý cho BG2:**
  1. Giữ nguyên cột `total` gốc trong tệp CSV và tạo cờ kiểm định `is_total_10x_error = (total == 10 * (subtotal - discount + shipping_fee))`.
  2. Xuất toàn bộ `145` đơn ra bảng lỗi riêng (`staging_orders_total_10x_exceptions.csv`) phục vụ kiểm toán.
  3. Đề xuất Con người phê duyệt dùng cột dẫn xuất `total_validated = subtotal - discount + shipping_fee` cho các chỉ số Net Revenue (`KPI-05`), AOV (`KPI-16`), ROAS (`KPI-10`) và Net LTV (`KPI-15`) ở BG2, đồng thời công bố bảng đối chiếu trước/sau chuẩn hóa.

### 2.2. Ngoại lệ trùng & bất đồng nhất dòng hàng trên `order_items.csv` (`EX-01` / `R11`)
- **Phát hiện Python:**
  - `242` bản ghi dư nằm trong `241` nhóm trùng hoàn toàn `(order_id, sku, size, qty, unit_price)`, ảnh hưởng `240` đơn hàng.
  - `88` nhóm trùng `(order_id, sku, size)` theo chữ hoa/thường nguyên bản (`89` nhóm sau chuẩn hóa `UPPER(size)`) nhưng có `qty` khác nhau.
  - Đối chiếu tài chính với `orders.subtotal`:
    - **Dữ liệu thô `order_items.csv`:** `0` đơn lệch, tổng sai lệch tuyệt đối = **`0 VNĐ`** (khớp 100% toàn bộ `65.165` đơn!).
    - **Giả lập xóa `242` dòng trùng hoàn toàn:** **`240` đơn không còn khớp `subtotal`**, tổng sai lệch tuyệt đối = **`76.860.000 VNĐ`**.
- **Quyết định kiểm toán:** **TUYỆT ĐỐI KHÔNG tự động xóa các dòng này.** Đưa toàn bộ vào Exception Register (`EX-01`) để IT/Nghiệp vụ xác nhận đây là hành vi giỏ hàng hợp lệ (tách nhiều dòng khi khách thêm lặp lại cùng SKU/size) chứ không phải lỗi trùng ETL.

### 2.3. Đối chiếu `events.csv` vs. `orders.csv` (`R04` – Đã giải thích 100%)
- **Bằng chứng Python:**
  - `events.csv`: `2.309.330` dòng thô $-$ `6.000` dòng trùng hoàn toàn `event_id` $= 2.303.330$ sự kiện duy nhất.
  - Sự kiện `purchase`: `65.325` dòng thô $\rightarrow$ `65.165` `event_id` duy nhất (chênh đúng `160` dòng trùng) $\rightarrow$ `65.165` `session_id` duy nhất.
  - Giao với `65.165` `session_id` duy nhất của `orders.csv`: `65.165` khớp, **`0` phiên `purchase` thiếu trong `orders.csv`**, **`0` phiên `orders.csv` thiếu sự kiện `purchase`**.
- **Đính chính so với v1.0:** Gỡ bỏ hoàn toàn suy đoán về "160 giao dịch không khớp"; chênh lệch 160 ban đầu được chứng minh 100% do bản ghi trùng `event_id`.

### 2.4. Xác minh quy tắc Freeship `299.000 VNĐ` (`KPI-16` & Q7)
- **Bằng chứng Python trên toàn bộ `65.165` đơn duy nhất:**
  - `subtotal - discount >= 299.000 VNĐ`: **`51.178` đơn** — **100%** có `shipping_fee = 0 VNĐ`.
  - `subtotal - discount < 299.000 VNĐ`: **`13.987` đơn** — **100%** có `shipping_fee = 25.000 VNĐ`.
  - **Số đơn ngoại lệ:** `0 / 65.165` (độ khớp 100,00%, xác nhận đúng ghi chú IT trong hồ sơ dự án).

---

## 3. Nhật ký Đối chiếu Hiệu chỉnh từ BG1 v1.0 sang BG1 v1.1

| Hạng mục | Thực trạng tại v1.0 | Hiệu chỉnh bắt buộc tại v1.1 | Trạng thái |
|---|---|---|---|
| **1. Q3 – Nguồn hồ sơ `CM-GRW-DA-10`** | Đánh dấu BLOCKER thiếu Mục 3. | Đã chạy kiểm tra đệ quy Python (`os.walk`) trên toàn workspace: `cm_grw_da_10_found = false` (chưa có tệp văn bản hồ sơ gốc trong `C:\Users\cong chua sofia\Downloads\COOLMATE`). Theo đúng nguyên tắc *"Xóa trạng thái BLOCKER thiếu Mục 3 **nếu** nội dung đã được bổ sung"*, **GIỮ BLOCKER `R01`**, đồng thời chuẩn hóa cấu trúc `ST-01`–`ST-06` (6 nhận định kiểm chứng) vs `ST-07` (định hướng Giám đốc, không ép $H_0/H_1$). | Đã kiểm chứng – Chờ bổ sung tệp hồ sơ gốc |
| **2. Kiểm toán Data Quality** | Chưa phát hiện 6.000 `event_id` trùng, 242 dòng trùng `order_items`, 145 đơn 10x; diễn giải nhầm chênh lệch 160 `purchase`. | Hoàn tất kiểm toán Python 10/10 CSV; đính chính `R04`; bổ sung `EX-01` (`76.860.000 VNĐ`), `EX-02` (`854.253.000 VNĐ` / `795.573.000 VNĐ`), `EX-03` (`33/33` NULL spend có `impressions>0 & clicks>0`), xác minh 100% quy tắc freeship `subtotal - discount`. | Hoàn tất 100% |
| **3. Từ điển KPI** | `KPI-03` dùng `order_id`; `KPI-08B` cho phép kiểm tra `refund/unit_price`; `KPI-09` gợi ý nội suy 7 ngày; `KPI-14/15` chưa tách rõ 240 ngày & thiếu `delivery_date`. | Sửa `KPI-03` theo `DISTINCT session_id`; đánh dấu `KPI-08B` = `BLOCKED`, tách `KPI-08C` = `Return Record Rate (proxy)`; `KPI-09` giữ nguyên NULL trong staging & chỉ chạy sensitivity riêng; `KPI-12..15` thống nhất cohort theo đơn giao đầu tiên, làm rõ mốc 180d (`27.006`/`10.246`) & 240d (`24.205`/`13.047`) + `order_ts` là proxy cho `delivery_date`; chốt `KPI-16` trên `subtotal - discount`. | Hoàn tất 100% |
| **4. Sổ Rủi ro** | Lệch số lượng "9 nhóm" vs `R01–R10`; thiếu mã rủi ro cho `order_items`, đơn 10x, spend NULL. | Chuẩn hóa **9 nhóm cấp cao (G1–G9)** ánh xạ tường minh sang **13 mã rủi ro (`R01`–`R13`)**; bổ sung `R11`, `R12`, `R13`; nâng cấp `R08` & đính chính `R04`; tách riêng **Exception Register (`EX-01`–`EX-05`)**. | Hoàn tất 100% |
| **5. Nghiên cứu Thị trường** | Gộp nhầm số MOIT 2025 vào 2024; giữ "15 ngày" của YODY từ nguồn không chính thống; giữ khoảng benchmark quốc tế thiếu mẫu số/nguồn gốc. | Đính chính chuẩn MOIT 2024 (>25 tỷ USD, >20%), VECOM 2024 (32 tỷ USD, 27%), MOIT 2025 (~31 tỷ USD, 25,5%), VECOM 2025 (38,5 tỷ USD, 21%), Metric 2025 (429,7 nghìn tỷ VNĐ, 4 sàn); gỡ "15 ngày" của YODY & đánh dấu chưa đủ bằng chứng trực tiếp; chuẩn hóa benchmark quốc tế theo đúng nguồn/năm/mẫu/địa lý/mẫu số (IRP Commerce, Dynamic Yield, NRF); tách rõ chính sách Coolmate/Routine hiện tại (`15/12/2026`) vs 2024–2025. | Hoàn tất 100% |
| **6. Phương pháp Q6–Q8** | Q6 đặt ngưỡng 0,85 chưa rõ chuẩn đề bài; Q7 chưa nhấn mạnh ranh giới bunching vs nhân quả; Q8 chưa có bước identifiability. | Q6: chốt **Macro-F1 $\ge 0,80$** là chuẩn chấp nhận chính (0,85 là mục tiêu nội bộ) + cảnh báo DiD `4 SKU v2` vs `2 SKU v1`; Q7: phân tích trên `subtotal - discount`, phân biệt tuyệt đối *bunching* với *tác động nhân quả freeship*; Q8: thêm bước bắt buộc **kiểm tra khả năng nhận diện từng kênh (identifiability)** trước khi dùng response curve, không cam kết doanh thu tăng thêm. | Hoàn tất 100% |

---

## 4. Kiểm tra Nghiệm thu 8 Tiêu chí (Mục 8 – BG1 v1.1)

| STT | Tiêu chí nghiệm thu | Bằng chứng kiểm tra tự động (Python) | Kết quả |
|---:|---|---|---|
| 1 | Tổng dòng dữ liệu 10 tệp CSV gốc | Đã thống kê và khớp chính xác 10/10 tệp (`bg1_v1_1_audit.py`) | ĐẠT |
| 2 | Tổng khóa duy nhất 10 tệp CSV gốc | Đã xác minh 10/10 tệp (`0` bỏ sót) | ĐẠT |
| 3 | Tổng bản ghi trùng & đối chiếu `events` ↔ `orders` | `6.000` events, `4.000` sessions, `150` orders, `242` dòng dư `order_items` (`241` nhóm / `240` đơn), `88`/`89` nhóm khác `qty`; `65.165/65.165` purchase ↔ orders khớp 100% | ĐẠT |
| 4 | Tổng sai lệch tài chính | `order_items` giả lập xóa trùng: **`76.860.000 VNĐ`** (`240` đơn); `orders` lỗi 10x: **`854.253.000 VNĐ`** (`145` đơn) / **`795.573.000 VNĐ`** (`137` đơn Đã giao) | ĐẠT |
| 5 | Công thức & tính toàn vẹn `BG1_KPI_dictionary_v1.1.csv` | Đã kiểm tra tự động 23 dòng KPI × 15 cột, 0 ô trống, UTF-8 BOM, phản ánh đủ hiệu chỉnh `KPI-03`, `08B`, `08C`, `09`, `14`, `15`, `16` | ĐẠT |
| 6 | Danh sách giả thuyết Q1–Q8 | Đầy đủ Q1, Q2, Q4, Q5, Q6, Q7, Q8 có $H_0/H_1$ bác bỏ được; Q3 giữ BLOCKER `R01` trung thực vì chưa có tệp văn bản gốc `CM-GRW-DA-10` trong workspace | ĐẠT CÓ ĐIỀU KIỆN (Chờ tệp `CM-GRW-DA-10` cho Q3) |
| 7 | Tính truy xuất nguồn nghiên cứu thị trường | 12 nhóm nguồn có tổ chức phát hành, năm, URL, ngày truy cập `15/12/2026`, phạm vi & mẫu số rõ ràng; đã loại số liệu không xác minh trực tiếp | ĐẠT |
| 8 | Danh sách dữ liệu thiếu & giới hạn phương pháp | Đầy đủ 6 nhóm chỉ số thiếu dữ liệu (`return_qty`, `COGS`, `reverse_logistics_cost`, Email spend, `delivery_date`, view-through) & giới hạn phương pháp Q4–Q8 | ĐẠT |

---

## 5. Khuyến nghị Hành động Trước khi Phê duyệt BG1

1. **Bổ sung tệp hồ sơ gốc `CM-GRW-DA-10`** (hoặc dán nguyên văn Mục 3 gồm 7 phát biểu `ST-01`–`ST-07`) vào thư mục `C:\Users\cong chua sofia\Downloads\COOLMATE` để đóng dứt điểm BLOCKER `R01`.
2. **Phê duyệt hướng xử lý cho 3 ngoại lệ dữ liệu trọng yếu:** giữ nguyên `242` dòng `order_items` chờ xác minh IT (`EX-01`), chuẩn hóa `145` đơn sai hệ số 10x bằng `subtotal - discount + shipping_fee` ở staging BG2 (`EX-02`), và giữ NULL `33` ngày `spend_vnd` kèm sensitivity (`EX-03`).
3. **Rà soát và phê duyệt bộ 6 tệp BG1 v1.1** để mở khóa triển khai giai đoạn BG2.

**TRẠNG THÁI CUỐI: BG1 = PENDING HUMAN REVIEW.**
