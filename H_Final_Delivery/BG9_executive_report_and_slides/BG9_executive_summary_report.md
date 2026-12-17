# BÁO CÁO TỔNG HỢP DÀNH CHO BAN GIÁM ĐỐC (`BG9 – EXECUTIVE SUMMARY REPORT`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục H – Final Delivery (`BG9 – Phase 1: Executive Report v1.0`)  
**Kỳ dữ liệu phân tích chính thức:** `01/01/2024 – 31/12/2025` *(lọc loại `2` đơn ngày `01/01/2026` tại tầng truy vấn theo `CR-07`)*  
**Cơ sở bằng chứng:** Kế thừa nguyên vẹn `100%` từ **`124/124` tệp baseline đã khóa SHA-256** thuộc `BG1–BG8 APPROVED` (`BG3.2 = CONDITIONALLY_CLOSED`)  
**Trạng thái bàn giao:** `READY_FOR_REVIEW` *(chờ `USER – HITL` nghiệm thu đóng dự án)*

> **Tuyên bố Minh bạch Quản trị & Giới hạn Trọng yếu (Đọc trước khi ra quyết định):**
> 1. **Lưu ý về Doanh thu (`orders.total_validated`):** Toàn bộ chỉ tiêu doanh thu trong báo cáo được tính trên `orders.total_validated = subtotal - discount + shipping_fee` (đã hiệu chỉnh `145` đơn bất thường gấp `10×` tại `QT-06`) — đây là **giá trị công thức trên hệ thống đặt hàng, chưa phải số tiền thực thu đã xác minh từ cổng thanh toán hoặc đối soát COD**.
> 2. **Chỉ số bị khóa cứng (`BLOCKED`):** **`KPI-08B`** (*Unit Return Rate* – thiếu `return_qty`, tuyệt đối không lấy `refund_amount / unit_price`) và **`KPI-21`** (*POAS / Lợi nhuận quảng cáo & Profit LTV* – thiếu giá vốn `COGS`, phí logistics ngược, phí cổng thanh toán và chi phí `14` chiến dịch Email).
> 3. **Chỉ số đại diện & có điều kiện:** **`KPI-08C`** mang nhãn **`[PROXY]`** (tỷ lệ bản ghi trả hàng trên dòng sản phẩm theo hợp đồng `CR-05 Pre-Aggregation`, `0` fan-out); **`KPI-20`** (*KOL 7d Incremental Lift*) và **`Q8`** (*Mô phỏng tái phân bổ ngân sách*) mang nhãn **`[CONDITIONAL]`** — không phải bằng chứng RCT và **không phải cam kết doanh thu chắc chắn**.

---

## 1. Tóm tắt Điều hành (`Executive Summary` & Trả lời Trực diện `ST-07`)

### 1.1. Câu trả lời Điều hành cho Ban Giám đốc (`ST-07`)
Trước câu hỏi trọng tâm của Giám đốc tại Mục 3 hồ sơ dự án (*`ST-07`: "Tôi chỉ muốn biết quý tới nên phân bổ ngân sách marketing thế nào và cần sửa gì trước"*), bằng chứng định lượng xuyên suốt `BG2–BG8` dẫn tới kết luận quản trị dứt khoát:

- **Sửa 2 điểm rò rỉ vận hành khẩn cấp TRƯỚC (`ACT-01`, `ACT-02`):** Trong giai đoạn `2024–2025`, doanh thu thuần của Coolmate tăng trưởng mạnh **`+56,52%` YoY** (`14,27 tỷ → 22,33 tỷ VNĐ`, tổng `36.593.494.000 VNĐ` trên `61.919` đơn giao), nhưng **giá trị hoàn tiền tăng gấp đôi tốc độ tăng doanh thu (`+115,30%` YoY**, tổng `1.835.367.000 VNĐ`). Hai điểm rò rỉ lớn nhất đều nằm ở khâu sản phẩm và kỹ thuật:
  1. **Bảng size `v2` trên Quần jean (`CM027–CM030`):** Sau ngày `15/03/2025`, tỷ lệ bản ghi trả hàng do lỗi kích cỡ (`KPI-08C [PROXY]`) tăng vọt từ **`1,63%` lên `23,86%`** (`+22,24 pp`, $p < 0,0001$) và tiếp diễn đến cuối năm 2025.
  2. **Sự cố luồng thanh toán Mobile (`mobile-3.2`):** Trong `72` ngày (`10/06–20/08/2025`), tỷ lệ chuyển đổi bước `begin_checkout → payment_submitted` sụt **`-19,47 pp`** (`54,10% → 34,63%`, $p < 0,0001$), ước tính làm mất cơ hội (`INFERENCE`) khoảng `~1.315–1.933` đơn hàng (`~0,78–1,14 tỷ VNĐ`).
- **Tái phân bổ ngân sách Marketing thận trọng theo Kịch bản `S1` kèm Thử nghiệm Thực địa (`ACT-03`):** **Không tăng gấp đôi** ngân sách `Google – từ khóa thương hiệu` và `Tiếp thị lại` theo nhận định `ST-01`, vì **`60,07%–66,17%`** doanh thu của hai kênh này đến từ **Khách hàng cũ** ($\chi^2 = 16.847,16, p < 0,0001$). Thay vào đó, giữ nguyên tổng ngân sách quý (`568.687.625 VNĐ`, `Δ Ngân sách = 0`), chuyển báo cáo điều hành sang **Position-based Attribution + New Customer CAC**, và **thí điểm dịch chuyển `15%–20%` ngân sách** từ Brand/Retargeting sang `Google – từ khóa chung` (`New CAC` thấp nhất: `50.785 VNĐ`), `KOL/KOC` lịch sạch và `Social Prospecting` đi kèm **Geo-lift / Holdout Test** để đo lường iROAS thực tế.

### 1.2. Bảng Kiểm chứng `7` Phát biểu Nội bộ (`Q3`: `ST-01` đến `ST-07`)

| Mã | Nguyên văn nhận định nội bộ (`CM-GRW-DA-10` Mục 3) | Kết luận kiểm định | Bằng chứng định lượng cốt lõi (`BG4–BG5 APPROVED`) |
|---|---|---|---|
| **`ST-01`** | Google Brand & Tiếp thị lại có ROAS cao nhất, nên tăng gấp đôi ngân sách hai kênh này. | **Bác bỏ vế nhân đôi ngân sách** | Last-click ROAS cao nhất (`16,67×` & `10,69×`), nhưng `66,17%` & `60,07%` doanh thu là Khách cũ ($\chi^2 = 16.847,16$, Cramér's $V = 0,6686$). Chuyển sang Position-based giảm `-14,90%..-16,03%`; mô phỏng `S3` nhân đôi ngân sách dưới chế độ chiết khấu khách cũ làm giảm `-50,37M VNĐ/quý` (`[CONDITIONAL]`). |
| **`ST-02`** | KOL không hiệu quả: chiến dịch KOL mang về rất ít đơn có gắn mã theo dõi. | **Bác bỏ** *(`KPI-20 [CONDITIONAL]`)* | Tagged ROAS chỉ `0,48×` (`588` đơn / `692,70M` chi phí), nhưng trên `16` đợt KOL sạch (tách `6` đợt trùng Siêu sale), doanh thu tăng thêm 7 ngày đạt **`+112,21M VNĐ/đợt`** (`95% CI: [+48,46M ; +175,96M]`), với **`69,0%`** rơi vào lưu lượng không gắn mã; Placebo = `-4,09M`. |
| **`ST-03`** | Bản cập nhật giao diện thanh toán giữa năm 2025 không ảnh hưởng gì đến chuyển đổi. | **Bác bỏ mạnh** | `mobile-3.2` (`10/06–20/08/2025`, `146.219` phiên) làm rơi `-19,47 pp` tại `Checkout→Payment` (`54,10% → 34,63%`, $z = -42,56, p < 0,0001$); Desktop cùng kỳ tăng `3,68% → 4,10%` (`DiD = -1,3221 pp`), CMH phân tầng kênh $\chi^2 = 432,92$. |
| **`ST-04`** | Trả hàng chủ yếu do khách đổi ý, không liên quan đến sản phẩm hay bảng size. | **Bác bỏ mạnh** | Trên `5.845` bản ghi trả ($\kappa = 0,9090$): khách đổi ý (`L6`) chỉ chiếm **`14,80%`** (`865` dòng); lỗi kích cỡ (`L1+L2`) chiếm **`46,29%`** (`929,14M VNĐ` = `50,63%` tiền hoàn); sản phẩm/mô tả (`L3+L4`) chiếm **`31,45%`**. Bảng size `v2` trên `CM027–030` vọt từ `1,63%` lên **`23,86%`**. |
| **`ST-05`** | Siêu sale là cách tốt nhất để có khách hàng trung thành. | **Bác bỏ mạnh** | Cohort đủ `180` ngày (`27.006` khách; `10.246` censored): khách mới Siêu sale có `RPR 180d = 19,61%` vs Ngày thường `28,77%` (`-9,16 pp`, $z = -12,14$) và `Net LTV 180d = 669.045 VNĐ` vs `818.612 VNĐ` (KM Log-Rank $\chi^2 = 307,40, p < 0,0001$). |
| **`ST-06`** | Ngưỡng miễn phí vận chuyển không ảnh hưởng hành vi mua. | **Bác bỏ mô tả (Phi nhân quả)** | Trên `subtotal - discount`, bin `[299k, 319k)` có `2.024` đơn vs `[279k, 299k)` có `1.791` đơn (Excess Mass Ratio = **`1,1301×`**, Binomial $p = 8,59 \times 10^{-5}$). **Chỉ kết luận tụ đám mô tả giỏ hàng, tuyệt đối không kết luận nhân quả lên xác suất mua.** |
| **`ST-07`** | Quý tới nên phân bổ ngân sách thế nào và cần sửa gì trước? | **Định hướng Quản trị** *(Không đặt $H_0/H_1$)* | Thực thi theo thứ tự `5` hành động `ACT-01 → ACT-05`: (1) Sửa Bảng size `v2`; (2) Canary Rollout + Telemetry Mobile; (3) Position-based + Thí điểm `S1` (`15–20%`) kèm Geo-lift; (4) CRM khách Siêu sale; (5) Bổ sung `return_qty` & `COGS`. |

---

## 2. Bối cảnh, Mục tiêu và Phạm vi Dự án

- **Bối cảnh doanh nghiệp:** Coolmate là thương hiệu thời trang nam bán trực tuyến theo mô hình D2C tại Việt Nam, vận hành đồng thời nhiều kênh tiếp thị số (`Google Brand`, `Google Generic`, `Facebook Ads`, `TikTok Ads`, `Tiếp thị lại`, `KOL/KOC`, `Email`, cùng lưu lượng `Direct` và `Organic`). Khi quy mô đơn hàng mở rộng nhanh trong năm 2025, Ban Giám đốc đối mặt với bốn bài toán cốt lõi: (1) Độ tin cậy thực sự của ROAS đa kênh và hiệu quả KOL/KOC; (2) Điểm nghẽn chuyển đổi trên thiết bị Mobile; (3) Nguyên nhân gốc khiến chi phí hoàn trả tăng đột biến; và (4) Giá trị dài hạn của khách hàng mới thu hút qua các kỳ Siêu sale.
- **Phạm vi dữ liệu khóa cứng:** Từ `01/01/2024` đến `31/12/2025`. Hai đơn hàng phát sinh rạng sáng `01/01/2026` (`DH0065164`, `DH0065165`) được bảo toàn nguyên vẹn trong kho Parquet nhưng lọc loại tại tầng truy vấn phân tích (`CR-07 = OPEN`).
- **Kiến trúc bàn giao toàn diện (`A–H` / `BG1–BG10`):** Dự án không dừng ở báo cáo phân tích tĩnh mà xây dựng trọn chuỗi khép kín gồm Kế hoạch & Từ điển `23` KPI (`BG1`), Khám phá & Đối soát `10` bảng dữ liệu + lịch ngoại sinh (`BG2`), Làm sạch & Cách ly có kiểm toán SHA-256 (`BG3`), Mô hình hóa Attribution/KOL/Funnel/AI Return (`BG4`), Chẩn đoán Thống kê `Q1–Q8` (`BG5`), Ứng dụng Dashboard 3 trang (`BG6`), Trợ lý AI Hỏi–Đáp Chỉ đọc có lớp kiểm chứng Python (`BG7`), Hệ thống `4` Quy trình Vận hành & Mô phỏng Kịch bản (`BG8`), và Báo cáo/Slide Điều hành (`BG9`) dưới sự giám sát xuyên suốt của Nhật ký Quản trị AI (`BG10`).

---

## 3. Dữ liệu và Phương pháp Phân tích

### 3.1. Quản trị Chất lượng Dữ liệu & Làm sạch Không Phá hủy (`BG2` & `BG3.2 CONDITIONALLY_CLOSED`)
Hệ thống tiếp nhận `10` tệp CSV gốc (`campaigns`, `ad_daily_spend`, `sessions`, `events`, `orders`, `order_items`, `products`, `customers`, `returns`, `product_reviews`) với tổng cộng **`4.534.646` dòng / `64` cột vật lý**, tích hợp thêm bảng lịch sự kiện & ngày lễ Việt Nam `2024–2025` (`731` ngày từ `B2.5`). Quá trình làm sạch tuân thủ nghiêm ngặt nguyên tắc bất biến dữ liệu nguồn:
- **Khử trùng lặp toàn dòng có khả năng khôi phục `100%` (`CKPT-02`):** Tách `10.150` bản sao trùng hoàn toàn (`sessions`: `4.000` → `QT-01`; `events`: `6.000` → `QT-02`; `orders`: `150` → `QT-03`) theo quy tắc giữ `MIN(source_row_id)`, đưa tập dữ liệu làm việc về **`4.524.496` dòng** với khóa chính duy nhất `100%` trên `sessions`, `events`, `orders`.
- **Bảo toàn & Mirror ngoại lệ phức tạp (`CKPT-03`):**
  - `order_items` (`CR-04`, `OPT-4A`): Giữ nguyên `122.968` dòng (nếu tự ý xóa dòng trùng sẽ làm lệch `subtotal` của `240` đơn hàng với tổng sai số `76.860.000 VNĐ`), cấp khóa thay thế `order_item_surrogate_id` và Mirror `661` dòng trùng/lệch `qty` (thuộc `329` đơn) sang `QT-04`.
  - Hợp đồng tiền tổng hợp `returns ↔ order_items` (`CR-05`, `OPT-5A`): Chuẩn hóa `UPPER(TRIM(size))` xử lý `19` dòng lệch chữ hoa/thường, Mirror `63` dòng `order_items` đa trị (thuộc `20` đơn / `20` khóa ghép đối ứng `23` dòng `returns`) sang `QT-05`, và bắt buộc nối qua `2` bảng `*_preagg_by_sku_size.parquet` (`5.842` khóa tổng hợp từ `5.845` dòng `returns`), triệt tiêu hoàn toàn nguy cơ nhân bản dòng (**`0` fan-out**).
  - Bất thường `orders.total` gấp `10×` (`CR-06`, `OPT-6A`): Giữ nguyên cột `total` gốc, tạo `total_validated = subtotal - discount + shipping_fee`, gắn cờ và Mirror `145` đơn (`145` dòng) sang `QT-06` chờ Kế toán đối soát thực thu.
- **Bảo toàn nguyên trạng các quy tắc `BLOCKED` (`CR-15..CR-22`):** Không tự điền `0` cho `33` ngày `spend_vnd NULL`; không tự sửa `98.269` cặp `event_ts` đảo thứ tự (`CR-16`); không tự suy diễn `return_qty` hoặc `COGS`.

### 3.2. Phương pháp Mô hình hóa & Kiểm định Thống kê (`BG4` & `BG5`)
- **Phân bổ đa điểm chạm (`Attribution`):** Đối chiếu `3` mô hình (`Last-click`, `Linear`, `Position-based` `40%-20%-40%`) trên `3` cửa sổ nhìn lại (`7`, `14`, `30` ngày), kết hợp tách nhóm Khách mới vs Khách cũ và chạy phân tích độ nhạy CPC cho `33` ngày thiếu chi phí quảng cáo.
- **Đánh giá KOL/KOC bán thực nghiệm:** Thiết kế Event Study phản thực cửa sổ `7` ngày sau đăng bài trên `16` chiến dịch KOL sạch (loại trừ nhiễu của `6` chiến dịch trùng kỳ Siêu sale), kiểm chứng đối chiếu với tập `Placebo` (`16` mốc ngày thường ngẫu nhiên).
- **Chẩn đoán phễu & trả hàng:** Tách bạch `Presence Funnel` và `Strict Chronological Funnel` (`CR-16`); áp dụng kiểm định `Difference-in-Differences (DiD)` và `Cochran-Mantel-Haenszel (CMH)` cho sự cố `mobile-3.2`; xây dựng bộ chuẩn `Gold Standard 300` mẫu (`150 DEV / 150 LOCKED_EVAL`, hai người gán nhãn độc lập đạt Cohen's $\kappa = 0,9090$) để đánh giá bộ phân loại `7` nhóm lý do trả hàng MECE trước khi phân tích `DiD` bảng size `v2`.
- **Phân tích Cohort, Sống còn & Mô phỏng Ngân sách:** Kiểm định `Two-proportion z-test`, `Mann-Whitney U`, `Bootstrap 95% CI`, phân tích sống còn `Kaplan-Meier / Log-Rank` cho dữ liệu bị kiểm duyệt phải (`right-censored`), kiểm định nhị thức `Binomial bunching` quanh ngưỡng `299.000 VNĐ`, và mô phỏng `Monte Carlo` (`2.000` lần lặp) với hàm phản hồi lõm đối chứng `2` chế độ hiệu chỉnh (`Incrementality_Adjusted` vs `Naive_Attributed`).

---

## 4. Kết quả Kinh doanh Tổng thể & Động lực Tăng trưởng (`Q1`)

| Chỉ tiêu (`2024–2025`, lọc `CR-07`) | Toàn kỳ `2024–2025` | Năm `2024` | Năm `2025` | Biến động YoY / Kiểm định (`BG5`) |
|---|---:|---:|---:|---|
| **Số phiên truy cập (`KPI-01`)** | **`1.973.412`** | `874.141` | `1.099.271` | **`+25,75%`** |
| **Khách truy cập duy nhất (`KPI-02`)** | **`1.215.938`** | — | — | `34,63%` visitor có `>1` phiên |
| **Tỷ lệ chuyển đổi phiên (`KPI-03`)** | **`3,1377%`** | `2,7472%` | `3,4482%` | **`+0,7010 pp`** ($z = 28,06, p < 0,0001$; cấp visitor `+1,0672 pp`) |
| **Đơn giao thành công (`KPI-04`)** | **`61.919`** | `24.014` | `37.905` | **`+57,85%`** *(tách riêng `3.244` đơn Hủy)* |
| **Doanh thu giao trước hoàn (`KPI-06`)** | **`39.758.808.000 VNĐ`** | — | — | GMV đặt hàng: `41.800.982.000 VNĐ` |
| **Giá trị hoàn tiền (`KPI-07`)** | **`1.835.367.000 VNĐ`** | `582.094.000 VNĐ` | `1.253.273.000 VNĐ` | **`+115,30%` YoY** *(Cảnh báo đỏ)* |
| **Doanh thu thuần (`KPI-05`, `total_validated`)** | **`36.593.494.000 VNĐ`** | `14.265.171.000 VNĐ` | `22.328.323.000 VNĐ` | **`+56,52%` YoY** (MWU $p = 2,73 \times 10^{-51}$) |
| **AOV thực trả / sau hoàn (`KPI-16`)** | **`620.631 / 590.990 VNĐ`** | — | — | Tính trên đơn giao thành công |

- **Phân bổ địa lý & nhóm khách hàng (`FACT`):** Hai thị trường trọng điểm **`TP.HCM`** (`12.426.872.000 VNĐ`, **`33,96%`**) và **`Hà Nội`** (`11.045.422.000 VNĐ`, **`30,18%`**) chiếm tổng cộng **`64,14%`** doanh thu thuần toàn quốc. Nhóm **Khách hàng mới** (`37.252` đơn, `21.909.451.000 VNĐ`) đóng góp **`59,87%`** doanh thu thuần, trong khi **Khách hàng quay lại** (`24.667` đơn, `14.684.043.000 VNĐ`) đóng góp **`40,13%`** *(lưu ý hiện tượng left-censoring đầu năm 2024 do không có dữ liệu lịch sử năm 2023)*.
- **Hiệu ứng Siêu sale & Thiết bị (`FACT`):** Các ngày Siêu sale tạo doanh thu thuần bình quân **`91.599.870 VNĐ/ngày`**, gấp **`1,96×`** ngày thường (`46.746.087 VNĐ/ngày`, Mann-Whitney U $p = 1,19 \times 10^{-12}$), với `Session CVR` cao hơn `+0,4469 pp` (`3,5248%` vs `3,0778%`). Ngược lại, kênh **Mobile** chiếm tới **`73,30%`** tổng lưu lượng (`1.446.601` phiên) nhưng `Session CVR` chỉ đạt **`2,9652%`**, thấp hơn **Desktop** (`3,6114%` trên `526.811` phiên) đúng **`-0,6462 pp`** ($z = -23,03, p < 0,0001$).

---

## 5. Phân tích Attribution Đa kênh, KOL/KOC và Phễu Chuyển đổi (`Q2, Q4, Q5`)

### 5.1. Attribution Đa kênh & Lý do Không Nhân đôi Ngân sách Brand/Retargeting (`Q2`, `ST-01`)

| Kênh tiếp thị (Cửa sổ `30` ngày) | Chi phí QC chính thức (`KPI-09`, giữ `33` NULL) | Doanh thu thuần `Last-click` | ROAS `Last-click` | Doanh thu thuần `Position-based` | ROAS `Position-based` | Tỷ trọng DT Khách cũ (`LC`) | New Customer CAC (`Position-based`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Google – từ khóa thương hiệu** | `335.548.000` | `5.592.741.000` | **`16,67×`** | `4.759.271.536` | **`14,18×`** | **`66,17%`** | `164.185 VNĐ` |
| **Tiếp thị lại (Retargeting)** | `571.451.000` | `6.109.132.000` | **`10,69×`** | `5.129.843.549` | **`8,98×`** | **`60,07%`** | `216.483 VNĐ` |
| **Google – từ khóa chung** | `570.200.000` | `5.234.514.000` | `9,18×` | `6.757.028.803` | **`11,85×`** | `6,34%` | **`50.785 VNĐ`** |
| **Facebook Ads** | `1.521.994.000` | `3.403.625.000` | `2,24×` | `4.381.831.067` | **`2,88×`** | `6,33%` | `209.557 VNĐ` |
| **TikTok Ads** | `857.608.000` | `1.899.648.000` | `2,22×` | `2.437.470.883` | **`2,84×`** | `6,34%` | `213.702 VNĐ` |
| **KOL/KOC (gắn mã trực tiếp)** | `692.700.000` | `329.886.000` | `0,48×` | `444.347.067` | `0,64×` | `6,80%` | `931.967 VNĐ` |
| **Email (`14` CP `CP043–CP056`)** | `NULL` *(thiếu dữ liệu)* | `2.635.727.000` | **`N/A`** | `2.277.033.850` | **`N/A`** | `60,99%` | **`N/A`** |
| **Trực tiếp (`Direct`) & Tự nhiên (`Organic`)** | Không trả phí | `11.388.221.000` | **`N/A`** | `10.406.667.245` | **`N/A`** | — | **`N/A`** |
| **Tổng cộng toàn hệ thống** | **`4.549.501.000 VNĐ`** | **`36.593.494.000`** | — | **`36.593.494.000`** | — | — | — |

- **Phát hiện trọng tâm (`FACT` & `INFERENCE`):** Mô hình `Last-click` thổi phồng công trạng chốt đơn cuối của `Google Brand` và `Tiếp thị lại` (hai kênh có tới `60,07%–66,17%` doanh thu từ khách hàng đã từng mua, $\chi^2 = 16.847,16, p < 0,0001$, Cramér's $V = 0,6686$). Khi chuyển sang `Position-based`, doanh thu quy cho hai kênh này giảm `-14,90%` và `-16,03%`, trả lại **`+28,31%..+29,09%`** giá trị mở phễu cho nhóm kênh Prospecting. Đặc biệt, **`Google – từ khóa chung`** là kênh thu hút khách mới hiệu quả nhất với `New Customer CAC = 50.785 VNĐ` và `ROAS = 11,85×`.
- **Kiểm soát dữ liệu thiếu (`FACT`):** Tổng chi phí quảng cáo chính thức giữ nguyên `33` ngày `spend_vnd NULL` là **`4.549.501.000 VNĐ`**; kịch bản độ nhạy nội suy theo CPC chiến dịch đạt **`4.578.574.620 VNĐ`** (chênh lệch chỉ `+29,07M VNĐ` hay **`+0,64%`**, hoàn toàn không làm thay đổi thứ hạng hiệu quả giữa các kênh).

### 5.2. Tác động Lan tỏa Không Gắn mã của KOL/KOC (`Q4`, `ST-02`, `KPI-20 [CONDITIONAL]`)
- Trên toàn bộ `22` chiến dịch KOL/KOC (`CP021–CP042`, chi phí `692.700.000 VNĐ`), lưu lượng có gắn mã UTM trực tiếp chỉ ghi nhận `18.308` phiên, `588` đơn giao và `329.892.000 VNĐ` (`Tagged ROAS = 0,48×`).
- Tuy nhiên, sau khi tách riêng `6` chiến dịch bị chồng lấn kỳ Siêu sale (`CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042`) để tránh nhiễu khuyến mại, phân tích Event Study phản thực trên **`16` chiến dịch KOL sạch** cho thấy mức doanh thu thuần tăng thêm trung bình trong `7` ngày đạt **`+112.210.710 VNĐ/chiến dịch`** (`95% CI: [+48.458.554 ; +175.962.866]`, tổng `7` ngày = **`+1.795.371.362 VNĐ`**). Trong đó, **`+1.238.658.210 VNĐ` (`69,0%`)** đến từ lưu lượng không gắn mã (`Direct`, `Organic`, `Google Brand`). Kiểm định đối chứng `Placebo` trên `16` ngày thường ngẫu nhiên cho giá trị gần `0` (`-4.092.245 VNĐ`/7 ngày), củng cố tính hợp lý của tín hiệu lan tỏa *(gắn nhãn `CONDITIONAL` do thiết kế bán thực nghiệm chuỗi thời gian, chưa phải Geo-RCT)*.

### 5.3. Chẩn đoán Phễu Chuyển đổi & Sự cố `mobile-3.2` (`Q5`, `ST-03`)
- **Tách bạch hai chế độ phễu theo `CR-16` (`FACT`):** Do bảo toàn nguyên trạng `98.269` cặp `event_ts` đảo thứ tự ở cấp giây, toàn hệ thống (`1.973.412` phiên) luôn được báo cáo song song: bước `Checkout → Payment` đạt **`52,71%`** theo `Presence Funnel` (`65.165` phiên `purchase`) so với **`33,46%`** theo `Strict Chronological Funnel` (`16.939` phiên `purchase` nghiêm ngặt thứ tự thời gian).
- **Bằng chứng đứt gãy tại `mobile-3.2` (`FACT`):** Trong giai đoạn `10/06/2025 – 20/08/2025` (`146.219` phiên `mobile-3.2`), tỷ lệ `begin_checkout → payment_submitted` (Presence) lao dốc xuống **`34,63%`** (`5.221/15.077`), giảm **`-19,47 pp`** so với `mobile-3.1` trước đó (`54,10%`, $z = -42,56, p < 0,0001$). Hai kiểm định loại trừ biến nhiễu đều xác nhận lỗi nằm tại phiên bản Mobile: (1) Nhóm đối chứng **Desktop** trong cùng khung ngày tăng `Session CVR` từ `3,6758%` lên `4,0988%` $\Rightarrow$ **`DiD = -1,3221 pp`**; và (2) Kiểm định phân tầng theo kênh truy cập **CMH** đạt $\chi^2_{\text{CMH}} = 432,92$ ($p < 0,0001$).
- **Phục hồi lịch sử & Quy mô cơ hội (`FACT` vs `INFERENCE`):** Dữ liệu lịch sử ghi nhận ngày `21/08/2025` hệ thống chuyển đổi tức thời `100%` sang `mobile-3.3` (`338.053` phiên tới cuối năm 2025) và tỷ lệ `Checkout → Payment` lập tức phục hồi lên **`55,35%`** *(trong quá khứ chưa có bằng chứng áp dụng Canary Rollout)*. Quy mô cơ hội mất đi trong `72` ngày chạy `mobile-3.2` được ước tính mô tả (`INFERENCE`) khoảng **`~1.315–1.933` đơn giao** (tương đương **`~0,78–1,14 tỷ VNĐ`** theo `Retained AOV = 590.990 VNĐ`).

---

## 6. Phân tích Khách hàng, Cohort, LTV và Ngưỡng Freeship `299k` (`Q7`)

- **Chất lượng dài hạn của Khách mới Siêu sale (`ST-05` – `FACT`):** Trên tập **`27.006` khách hàng mới đủ `180` ngày quan sát** (tách riêng **`10.246` khách `right-censored`** mua lần đầu sau `04/07/2025`), tỷ lệ mua lại `RPR 180d` toàn cục đạt `27,37%` và `Net Revenue LTV 180d` đạt `795.789 VNĐ`. Tuy nhiên, nhóm khách mới thu hút vào ngày **Siêu sale** có hiệu suất giữ chân kém hơn rõ rệt so với nhóm **Ngày thường**:
  - `RPR 180d`: **`19,61%`** (Siêu sale) so với **`28,77%`** (Ngày thường) — thấp hơn **`-9,16 pp`** ($z = -12,14, p < 0,0001$).
  - `Net Revenue LTV 180d`: **`669.045 VNĐ`** so với **`818.612 VNĐ`** — thấp hơn **`-149.568 VNĐ`/khách** (`Bootstrap 95% CI: [-165.814 ; -132.337] VNĐ`, Mann-Whitney U $p < 10^{-55}$).
  - Kiểm chứng độ vững trên chuẩn `240-day observation proxy` (`24.205` khách đủ / `13.047` censored: `679.456 VNĐ` vs `822.236 VNĐ`) và phân tích sống còn **Kaplan-Meier / Log-Rank** trên toàn bộ `37.252` khách mới ($\chi^2 = 307,40, p < 0,0001$, lưu ý `AUD-BG5-02` loại `3` khách có đơn thứ 2 cùng ngày `T0`) đều cho kết luận đồng nhất. *(Lưu ý: `KPI-15` là Net Revenue LTV, không phải Profit LTV do `KPI-21 = BLOCKED`)*.
- **Hiện tượng tụ đám quanh ngưỡng Freeship `299.000 VNĐ` (`ST-06` – `FACT` mô tả phi nhân quả):** Trên biến `freeship_eligible_value = subtotal - discount` của `65.163` đơn kỳ `2024–2025`, vùng ngay trên ngưỡng `[299.000, 319.000)` tập trung **`2.024` đơn** so với **`1.791` đơn** ở vùng ngay dưới ngưỡng `[279.000, 299.000)` (`Excess Mass Ratio = 1,1301×`, kiểm định nhị thức $p = 8,59 \times 10^{-5}$). Đồng thời, tỷ lệ đơn phát sinh hoàn tiền ở vùng `[299k, 350k)` là **`7,30%`**, cao hơn vùng `[250k, 299k)` (**`6,20%`**). Vì toàn kỳ chỉ tồn tại duy nhất một ngưỡng cố định `299.000 VNĐ`, kết quả này **chỉ chứng minh hành vi gom giá trị giỏ hàng (bunching), tuyệt đối không đủ điều kiện suy luận nhân quả lên xác suất mua hàng**.

---

## 7. Phân tích Trả hàng Bằng AI và Vấn đề Bảng Size `v2` (`Q6`)

- **Độ tin cậy của Mô hình Phân loại Lý do Trả hàng (`FACT`):** Quy trình đánh giá độc lập trên bộ `Gold Standard 300` mẫu (`150 Development Set` / `150 Locked Evaluation Set`) đạt độ đồng thuận giữa hai người gán nhãn **Cohen's $\kappa = 0,9090$** (`92,67%` đồng thuận tuyệt đối). Trên tập `Locked Evaluation Set` (`150` mẫu khóa kín), mô hình đạt `Accuracy = 100,0%`, **`Macro-F1 = 1,0000`** trên `6` lớp có mẫu thực tế (`0,8571` khi tính trung bình đại số cả lớp `L7_OTHER_AMBIGUOUS` có `0` mẫu).
- **Cơ cấu `7` nhóm lý do trả hàng MECE trên `5.845` bản ghi (`1.835.367.000 VNĐ` – `FACT`):**
  1. **`L1_SIZE_SMALL` (Chật / Ngắn):** `2.025` bản ghi (**`34,64%`**), hoàn `735.173.000 VNĐ` (`40,06%`).
  2. **`L3_NOT_AS_DESCRIBED` (Khác mô tả / Màu / Chất vải):** `1.008` bản ghi (**`17,25%`**), hoàn `297.903.000 VNĐ` (`16,23%`).
  3. **`L6_CUSTOMER_REMORSE` (Khách đổi ý):** `865` bản ghi (**`14,80%`**, Wilson 95% CI `[13,91%; 15,73%]`), hoàn `242.918.000 VNĐ` (`13,24%`).
  4. **`L4_QUALITY_DEFECT` (Lỗi đường may / Khóa kéo / Chất lượng):** `830` bản ghi (**`14,20%`**), hoàn `237.313.000 VNĐ` (`12,93%`).
  5. **`L2_SIZE_LARGE` (Rộng / Dài):** `681` bản ghi (**`11,65%`**), hoàn `193.970.000 VNĐ` (`10,57%`).
  6. **`L5_FULFILLMENT_ERROR` (Giao sai mẫu / Sai size / Thiếu hàng):** `436` bản ghi (**`7,46%`**), hoàn `128.090.000 VNĐ` (`6,98%`).
  7. **`L7_OTHER_AMBIGUOUS`:** `0` bản ghi (`0,00%`).
  - $\Rightarrow$ Tổ hợp **lỗi kích cỡ (`L1 + L2`) chiếm tới `46,29%` số bản ghi (`2.706` dòng) và `50,63%` tổng tiền hoàn (`929.143.000 VNĐ`)**, bác bỏ hoàn toàn nhận định `ST-04`.
- **Điểm nóng Quần jean & Bằng chứng `DiD` Bảng size `v2` (`FACT` / `KPI-08C [PROXY]`):** Tuân thủ hợp đồng `CR-05 Pre-Aggregation` (`0` fan-out; `KPI-08A` toàn cục = `9,14%`, cohort 60d = `8,95%`; `KPI-08C [PROXY]` toàn cục = `5,00%`; `KPI-08B = BLOCKED`), danh mục **Quần jean** có `KPI-08C [PROXY]` lên tới **`11,80%`** (`1.064/9.018` dòng, hoàn **`561.122.000 VNĐ`** = `30,57%` tổng hoàn toàn công ty, trong đó `75,38%` do lỗi size), gấp `2,4×–2,9×` tám danh mục còn lại (`4,13%–4,84%`). Phân tích `DiD` trước và sau mốc `15/03/2025` (trên tập đơn `<=01/11/2025` đủ cửa sổ theo dõi trả hàng) chứng minh:
  - Nhóm `4` SKU áp dụng **Bảng size `v2` (`CM027–CM030`)**: tỷ lệ bản ghi trả do lỗi size tăng vọt từ **`1,63%`** (`49/3.012`) lên **`23,86%`** (`540/2.263`, **`+22,24 pp`**, $z = 25,38, p < 0,0001$, Cohen's $h = 0,7649$).
  - Nhóm đối chứng `2` SKU giữ **Bảng size `v1` (`CM031–CM032`)**: duy trì ổn định **`1,32%` → `1,15%`** (`19/1.440` → `13/1.131`).

---

## 8. Kết quả Giải pháp Công nghệ Bàn giao: Dashboard (`BG6`) & AI Agent (`BG7`)

1. **Hệ thống Quản trị Trực quan `BG6` (`F_Dashboard/app.py` – `APPROVED`):**
   - Ứng dụng Web `Streamlit + Plotly` giao diện tiếng Việt gồm `3` trang chuyên biệt: **(1) Attribution, KOL/KOC & Mô phỏng Q8**; **(2) Funnel 5 bước & Chẩn đoán `mobile-3.2`** (hỗ trợ chuyển đổi `Presence` vs `Strict`); và **(3) Returns 7 nhóm MECE, DiD Bảng size `v2`, Cohort LTV & Freeship `299k`**.
   - Đạt kiểm định đối soát độc lập **`10/10` chỉ tiêu trọng yếu khớp `100%` (`sai lệch = 0`)** so với `BG4`/`BG5 APPROVED`, vượt qua `Streamlit AppTest` và hiển thị đầy đủ các nhãn `BLOCKED`/`PROXY`/`CONDITIONAL` cùng disclaimer `orders.total_validated`.
2. **Trợ lý Tăng trưởng AI Chỉ đọc `BG7` (`Coolmate AI Growth Assistant` – `APPROVED`):**
   - Kiến trúc `Tool-First + Zero-Hallucination` gồm `System Prompt` `7` khối quy tắc, `8` công cụ truy vấn chỉ đọc `T-01..T-08` (`data_query_tools.py`, `0` thao tác ghi tệp, `0` đọc CSV thô), lớp đối chiếu số học tự động `PythonValidationLayer` (sai số đếm `= 0`, tiền đối chiếu giá trị gốc chưa làm tròn, tỷ lệ hiển thị `±0,01 pp`), tầng trích dẫn `Citations` và giao diện Chat độc lập `G_AI_Agent/demo/chat_app.py` kèm kịch bản demo `04m45s` (`≤ 5` phút).
   - Quy trình kiểm thử kép trên bộ **`30` câu hỏi chuẩn (`TC-01..TC-30`)**: từ **Run 1** (`9/30 PASS`, phát hiện `4` nhóm lỗi định tuyến/định dạng `ERR-01..ERR-04`) đã khắc phục có kiểm soát để đạt **`30/30 PASS` (`100,00%`, `0 FAIL`) ở Run 2**, trong đó vượt qua tuyệt đối **`7/7` câu hỏi bẫy Guardrail** (chặn cứng yêu cầu tính `KPI-08B`, `KPI-21`, từ chối kỳ `2023` và `01/01/2026` với `REJECT_INSUFFICIENT_EVIDENCE`, bác bỏ ép kết luận nhân quả `ST-06` và từ chối cam kết doanh thu `Q8`).

---

## 9. Quy trình Vận hành, Mô phỏng Kịch bản và Kiểm soát Rủi ro (`BG8 v1.1`)

- **Bốn luồng quy trình chuẩn hóa (`PF-01..PF-04`):**
  1. `PF-01` (*End-to-End Data Flow*): Từ `10` nguồn dữ liệu → khóa SHA-256 → khử trùng `QT-01..03` → Mirror `QT-04..06` & bảng `CR-05 Pre-Agg` → lọc `CR-07` → đối soát `10/10` → `BG6 Dashboard`.
  2. `PF-02` (*AI Return Classification Flow*): Tiếp nhận yêu cầu hoàn trả → cổng kiểm tra lỗi dữ liệu & cờ đa trị `CR-05` → AI phân loại `7` nhóm MECE → cổng kiểm duyệt con người cho mẫu mơ hồ (`L7`/xung đột) & cổng cảnh báo ngưỡng SKU (`KPI-08C [PROXY] > 10%`) phát phiếu khẩn cho Bộ phận Sản phẩm/R&D.
  3. `PF-03` (*AI Agent Query Flow*): Câu hỏi người dùng → Input Guardrail → `T-01..T-08` → `PythonValidationLayer` (`PASS` / `REJECT_INSUFFICIENT_EVIDENCE` / chặn cứng `FAIL`) → phản hồi `5` phần kèm trích dẫn.
  4. `PF-04` (*Operational Swimlane*): Phối hợp `3` làn **BI & Analytics ↔ Sản phẩm số & Kỹ thuật ↔ Performance Marketing** với quy tắc chốt chặn: khi phễu Mobile sụt giảm thực sự (đã qua kiểm chứng Desktop DiD & CMH), Marketing tạm hãm mở rộng lưu lượng lạnh cho tới khi Kỹ thuật phát hành bản vá qua Canary Rollout và BI xác nhận CVR phục hồi về ngưỡng nền.
- **Kết quả mô phỏng `3` kịch bản dữ liệu thực (`SIM-01..SIM-03`, tách rõ `As-Is` vs `To-Be`):** Đã kiểm chứng tự động bằng Python trên các bản ghi thực (`DH0000001`, `TH000001`, `DH0052061` `QT-03`, `DH0000033` `10×` `QT-06`, `TH000177` `CR-05` `5.842 == 5.842` `0` fan-out, `TH002455` `CM027` Size `v2` `23,86%`, và chuỗi `mobile-3.2` `34,63%` → cutover tức thời `21/08/2025` sang `mobile-3.3` `55,35%`), phân định minh bạch giữa bằng chứng lịch sử (`As-Is`) và phản ứng quy trình đề xuất cho kỳ tới (`To-Be`).

---

## 10. Khuyến nghị Chiến lược, Mô phỏng Ngân sách `Q8` và Kế hoạch Hành động (`ACT-01..ACT-05`)

### 10.1. Kết quả Mô phỏng Ngân sách Quý tới (`Q8 [CONDITIONAL]` – Ngân sách cố định `568.687.625 VNĐ/quý`)

| Kịch bản mô phỏng (`2.000` vòng lặp Monte Carlo, hàm phản hồi lõm) | Thay đổi ngân sách so với cơ sở (`S0`) | Chế độ A: `Incrementality_Adjusted` (P50 & dải `P10..P90`) | Chế độ B: `Naive_Attributed` (P50 – không trừ khách cũ) | Diễn giải quản trị |
|---|---|---|---|---|
| **`S1_Balanced_Reallocation`** *(Khuyến nghị thí điểm)* | `-20%` Brand & Retarg → chuyển sang `+50%` Generic, `+30%` KOL sạch, `+20%` FB/TikTok (`Δ Budget = 0`) | **`+61.146.165 VNĐ/quý`** (`+3,01%`)<br/>`[+47,10M .. +75,22M]` | `-9.313.798 VNĐ/quý` (`-0,30%`) | Hiệu quả dương bền vững nếu giả định chiết khấu khách cũ đúng; rủi ro âm nhẹ nếu Naive đúng $\Rightarrow$ **cần Geo-lift kiểm chứng**. |
| **`S2_Acquisition_Push`** | `-25%` Brand & Retarg → đẩy mạnh hơn vào Prospecting (`Δ Budget = 0`) | **`+82.604.991 VNĐ/quý`** (`+4,06%`)<br/>`[+63,25M .. +102,29M]` | `-6.086.148 VNĐ/quý` (`-0,19%`) | Biên độ dao động lớn hơn `S1`; chỉ xem xét sau khi `S1` thắng trên thực địa. |
| **`S3_Countertest_ST01`** *(Phản kiểm `ST-01`)* | Nhân đôi ngân sách Brand & Retarg bằng cách cắt giảm Prospecting (`Δ Budget = 0`) | **`-50.370.768 VNĐ/quý`** (`-2,48%`)<br/>`[-87,81M .. -10,44M]` | `+263.361.937 VNĐ/quý` (`+8,36%`) | Minh họa rõ "ảo ảnh Last-click": Naive hứa hẹn `+263,36M` nhưng thực chất làm hụt nguồn khách mới và giảm doanh thu khi tính hiệu quả biên thực. |

### 10.2. Lộ trình `5` Hành động Ưu tiên Trình Ban Giám đốc Phê duyệt (`To-Be Action Plan`)

| Ưu tiên | Mã | Hành động cụ thể & Điều kiện triển khai (`RECOMMENDATION`) | Chủ trì & Chốt `HITL` | Khung thời gian & Thước đo nghiệm thu |
|---:|---|---|---|---|
| **1** | **`ACT-01`** | **Đo kiểm, thu hồi/hiệu chỉnh ngay Bảng size `v2` trên `4` mã Quần jean `CM027–CM030`** và chuẩn hóa hướng dẫn chọn size cho nhóm `L1_SIZE_SMALL` (`34,64%` hoàn trả). | Sản phẩm / R&D<br/>*(HITL: Giám đốc SP)* | **Khẩn cấp (Tuần 1–2)**<br/>Kéo `KPI-08C [PROXY]` lỗi size của `CM027–030` từ `23,86%` về ngưỡng nền `< 3%`. |
| **2** | **`ACT-02`** | **Thiết lập Canary Rollout (`10% → 50% → 100%`), cầu dao Rollback tự động & bổ sung telemetry mã lỗi cổng thanh toán / OS** cho luồng Mobile Checkout (`PF-04`). | Sản phẩm số & Kỹ thuật<br/>*(HITL: Tech/Product Lead)* | **Khẩn cấp (Tuần 1–4)**<br/>Giữ `Checkout → Payment` trên Mobile ổn định `>= 54%`, `0` sự cố kéo dài quá `24h`. |
| **3** | **`ACT-03`** | **Chuyển báo cáo Marketing sang `Position-based + New Customer CAC`; thí điểm dịch chuyển `15%–20%` ngân sách theo `S1`** (giãn lịch KOL sạch khỏi kỳ Siêu sale) đi kèm **Geo-lift / Holdout Test** (`Δ Ngân sách quý = 0`). | Growth / Marketing<br/>*(HITL: CMO / CEO)* | **Ngắn hạn (Quý tới – 4..6 tuần test)**<br/>Xác định iROAS thực địa > ngưỡng hòa vốn trước khi mở rộng toàn phần. |
| **4** | **`ACT-04`** | **Xây dựng kịch bản CRM/Email hậu mãi kích hoạt đơn hàng thứ 2 trong `30–60` ngày** thiết kế riêng cho tập khách mới đến từ Siêu sale *(tách ưu đãi khỏi xả tồn)*. | CRM / Retention<br/>*(HITL: Trưởng bộ phận CRM)* | **Trung hạn (Quý tới)**<br/>Thu hẹp khoảng cách `RPR 180d` của cohort Siêu sale (`19,61%` hướng tới ngưỡng `28,77%`). |
| **5** | **`ACT-05`** | **Nâng cấp hợp đồng dữ liệu ERP/OMS/Tracking:** bổ sung `return_qty`, `COGS`, phí logistics ngược, `delivery_date`, chi phí `14` CP Email, đối soát thực thu `145` đơn `QT-06` & đồng bộ đồng hồ `events.event_ts`. | IT / Data / Tài chính<br/>*(HITL: CFO & Data Gov)* | **Nền tảng (1–2 Quý)**<br/>Chính thức mở khóa **`KPI-08B`** (Unit Return Rate) và **`KPI-21`** (POAS / Profit LTV). |

- **Khung chi phí vận hành (`Opex` – Trung thực dữ liệu):** Pipeline dữ liệu, Dashboard `BG6` và AI Agent `BG7` chạy trên ngăn xếp mã nguồn mở cục bộ (**`0 VNĐ` phí bản quyền phần mềm tăng thêm**); kịch bản `S1` giữ nguyên tổng ngân sách quảng cáo quý (`568.687.625 VNĐ`, **`Δ = 0 VNĐ`**). Các khoản đơn giá nội bộ chưa có trong hồ sơ dữ liệu (`GAP-OPEX-01..04`: hạ tầng hosting nhiều người dùng, giờ công QA duyệt mẫu trả hàng mơ hồ, nhân công R&D đo lại lô hàng Quần jean và chi phí vận hành Email) được để mở minh bạch để Phòng Tài chính & IT điền dự toán thực tế.

---

## 11. Hạn chế Dữ liệu, Sổ Caveat Bắt buộc và Điều kiện Triển khai

Để đảm bảo tính trung thực khoa học tuyệt đối, Ban Giám đốc cần lưu ý `9` giới hạn khi sử dụng báo cáo này:
1. **Trạng thái `BG3.2 = CONDITIONALLY_CLOSED`:** Vẫn giữ `CR-07 = OPEN` (`2` đơn `2026-01-01` lọc ở tầng truy vấn) và `CR-15..CR-22 = BLOCKED` (không tự ý sửa dữ liệu gốc khi chưa có xác nhận hệ thống nguồn).
2. **`KPI-08B` & `KPI-21 = BLOCKED`:** Chưa đo được tỷ lệ hoàn trả theo số lượng đơn vị sản phẩm (`return_qty`) và chưa đo được lợi nhuận ròng sau giá vốn/vận hành (`POAS`). Mọi quyết định phân bổ ngân sách hiện dựa trên `Net Revenue` công thức, chưa phải `Gross Profit`.
3. **Nhãn `PROXY` & `CONDITIONAL`:** `KPI-08C` chỉ là chỉ số đại diện cấp bản ghi trả theo hợp đồng `CR-05`; `KPI-20` (KOL Lift) và `Q8` (Mô phỏng ngân sách) là ước lượng có điều kiện, phụ thuộc giả định mô hình.
4. **Giới hạn `orders.total_validated`:** Chưa đối soát sao kê tiền thực thu cổng thanh toán/COD, đặc biệt trên `145` đơn bất thường gấp `10×` (`QT-06`).
5. **Dữ liệu chi phí quảng cáo thiếu cục bộ:** `33` bản ghi ngày-chiến dịch có `spend_vnd NULL` (đã kiểm chứng độ nhạy CPC chỉ lệch `+0,64%`) và `14` chiến dịch Email (`CP043–CP056`) không có chi phí (`ROAS = N/A`).
6. **Giới hạn định danh & chuỗi thời gian hành vi:** `86,25%` phiên truy cập không có `customer_id` (khách chưa đăng nhập); không có dữ liệu `view-through` ấn tượng quảng cáo; thiếu lịch sử năm `2023` (gây left-censoring khách mới đầu năm 2024); thiếu `delivery_date` thực tế (dùng `order_ts` thay thế); cỡ mẫu DiD bảng size cấp SKU nhỏ (`4 SKU vs 2 SKU`).
7. **Hai lưu ý phương pháp thống kê `BG5` (`AUD-BG5-01`, `AUD-BG5-02`):** Kiểm định z-test cấp phiên có hiện tượng phân cụm theo visitor (đã kiểm chứng chéo cấp visitor cho kết luận không đổi); phân tích Kaplan-Meier loại `3/37.252` khách (`0,008%`) có đơn giao thứ 2 trùng ngày `T0`.
8. **Giới hạn môi trường kiểm thử phần mềm (`BG6`, `BG7`):** `BG6 Dashboard` và `BG7 Chat UI` đã đạt `100%` qua `Streamlit AppTest` và đối soát Python, nhưng chưa kiểm thử trực quan trên trình duyệt thật ngoài sandbox (`AUD-BG6-01`, `AUD-BG7-02`) và chưa xuất tệp video `.mp4` do môi trường thiếu `ffmpeg`/trình ghi màn hình (`AUD-BG7-01` — tuyệt đối không tạo video giả; kèm lưu ý giao diện mức thấp `AUD-BG6-02..03`).
9. **Giới hạn quy trình `BG8` (`GAP-BG8-01..04`):** Bộ phân loại trả hàng tất định chưa xuất điểm xác suất liên tục `[0..1]`; thiếu telemetry kỹ thuật cấp dòng code của `mobile-3.2`; thiếu thông số SLA hạ tầng thời gian thực; và **chưa thực hiện kiểm thử đọc hiểu sơ đồ bởi người độc lập ngoài nhóm dự án (`GAP-BG8-04 = NOT_CONDUCTED`)**.

---

## 12. Kết luận

Coolmate đã có nền tảng cầu thị trường và tăng trưởng doanh thu rất tích cực trong năm 2025 (`+56,52%` YoY), nhưng hiệu quả ròng đang bị bào mòn bởi hai lỗ hổng vận hành có thể khắc phục ngay nội bộ (**Bảng size `v2` Quần jean `23,86%`** và **rủi ro phát hành Mobile Checkout không qua cổng Canary như `mobile-3.2` `-19,47 pp`**) cùng thói quen đánh giá kênh theo `Last-click ROAS` thiên lệch về khách cũ. Việc thực thi kỷ luật lộ trình **`Sửa rò rỉ vận hành trước (ACT-01, ACT-02) → Thí điểm tái phân bổ ngân sách S1 có Geo-lift kiểm chứng (ACT-03) → Chăm sóc CRM khách Siêu sale & mở khóa dữ liệu lợi nhuận (ACT-04, ACT-05)`**, vận hành trên bộ công cụ **Dashboard `BG6`**, **AI Growth Assistant `BG7`** và **4 Quy trình Chuẩn `BG8`**, sẽ giúp Coolmate chuyển đổi từ tăng trưởng doanh thu bề nổi sang tăng trưởng bền vững dựa trên bằng chứng.

---

## 13. Phụ lục Truy xuất Bằng chứng và Phương pháp (`BG1–BG8 Traceability`)

| Hạng mục / Cổng | Phiên bản & Trạng thái Khóa | Tệp Bằng chứng Gốc Tiêu biểu | Số Tệp Khóa SHA-256 |
|---|---|---|---:|
| **A (`BG1`) & B (`BG2`)** | `BG1 v1.1.2` & `B1–B2.6` = **`APPROVED`** (`AUD-07 = CLOSED`) | `A_Planning/v1.1.2/BG1_analysis_plan_v1.1.2.md`; `A_Planning/v1.1.1/Q3_claims_reference.md`; `A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv`; `reports/BG2/BG2_FINAL_AUDIT_REPORT.md` | `41` *(BG1 + B1..B2.4)* *(+ B2.5, B2.6)* |
| **C (`BG3.2`)** | `Phase 3 CKPT-03` = **`CONDITIONALLY_CLOSED`** (`CKPT-04 = PASS`) | `data/cleaned/phase3_ckpt03/*.parquet` (`13` bảng); `data/quarantine/QT01..QT06`; `reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md`; `BG3_2_CLOSURE_CONFIRMATION_REPORT.md` | `13` *(Parquet Phase 3 trong chuẩn `124`)* |
| **D (`BG4`)** | `BG4 v1.0` = **`APPROVED`** | `D_Advanced_Analytics/BG4_SUMMARY_AND_KPI_SCORECARD.md`; `bg4_01..04_summary.json`; `BG4_channel_roas_cpa_30d.csv`; `BG4_funnel_by_device_site_version.csv`; `BG4_returns_7_group_summary.csv`; `BG4_size_chart_did.csv` | `22` |
| **E (`BG5`)** | `BG5 v1.0` = **`APPROVED`** | `E_Business_Diagnostics/BG5_EXECUTIVE_SUMMARY.md`; `BG5_BUSINESS_DIAGNOSTICS_REPORT.md`; `BG5_Q1..Q8_*.md`; `BG5_METHODS_APPENDIX.md`; `statistical_tests/bg5_diagnostics_summary.json`; `bg5_q8_simulation_scenarios.csv` | `20` |
| **F (`BG6`)** | `BG6 v1.0` = **`APPROVED`** | `F_Dashboard/app.py`; `F_Dashboard/reconciliation/BG6_reconciliation_report.md` (`10/10` chỉ tiêu lệch `= 0`); `BG6_FINAL_ACCEPTANCE_AUDIT_REPORT.md` | `10` |
| **G (`BG7`)** | `BG7 v1.0` = **`APPROVED`** | `G_AI_Agent/design_and_prompts/BG7_agent_architecture.md` (`v1.1`); `BG7_system_prompt.md`; `query_tools/data_query_tools.py`; `growth_assistant.py` (`v1.1`); `evaluation_suite/BG7_test_run_2.md` (`30/30 PASS`); `demo/chat_app.py`; `BG7_demo_script_5min.md` | `13` |
| **H (`BG8`)** | `BG8 v1.1` = **`APPROVED`** | `H_Final_Delivery/BG8_Process_Flows/BG8_process_flow_diagrams.md`; `BG8_scenario_simulations.md` (`v1.1`); `BG8_recommendations_opex_and_risks.md`; `bg8_verify_and_simulate.py`; `bg8_simulation_evidence.json` | `5` |
| **Tổng cộng Baseline** | **Toàn bộ `BG1–BG8` bất biến trước & trong `BG9`** | Đối chiếu tự động qua sổ `VERSION_HISTORY.md` của từng hạng mục | **`124 / 124`** |
