# NGHIÊN CỨU THỊ TRƯỜNG VÀ TÀI LIỆU KỸ THUẬT – PHIÊN BẢN v1.1 (A4)
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Giai đoạn:** BG1 – Lập kế hoạch phân tích (Audit & Correction v1.1; giữ nguyên bản v1.0 để đối chiếu lịch sử)  
**Ngày truy cập & thu thập dữ liệu bên ngoài:** `15/12/2026`  
**Phạm vi dữ liệu nội bộ đối chiếu:** `01/01/2024 – 31/12/2025`  

> **Thay đổi trọng yếu so với v1.0 (Audit Change Log):**  
> 1. **Hiệu chỉnh số liệu TMĐT Việt Nam 2024–2025:** Tách chính xác Bộ Công Thương 2024 (trên 25 tỷ USD, tăng > 20%) và Bộ Công Thương 2025 (~31 tỷ USD, tăng 25,5%) khỏi VECOM 2024 (32 tỷ USD, tăng 27%), VECOM 2025 (38,5 tỷ USD, tăng 21%) và Metric 2025 (429,7 nghìn tỷ VNĐ trên 4 sàn lớn). Ghi rõ phạm vi và phương pháp từng nguồn.  
> 2. **Hiệu chỉnh hồ sơ đối thủ YODY:** Gỡ bỏ thời hạn "15 ngày" do không xác minh được trực tiếp từ trang chính sách chính thức `yody.vn` (nguồn thứ cấp trỏ qua miền bên thứ ba không chính thống); chỉ giữ các điều kiện xác minh được trực tiếp và đánh dấu rõ phần `CHƯA ĐỦ BẰNG CHỨNG TRỰC TIẾP`.  
> 3. **Siết chuẩn trích dẫn Benchmark quốc tế:** Ghi rõ nguồn, năm dữ liệu, cỡ mẫu, phạm vi địa lý và **mẫu số tính toán** (session-based vs. user-based vs. sales-dollar-based); loại bỏ hoàn toàn các khoảng số liệu không truy xuất được nguồn gốc rõ ràng và không quy đổi tỷ lệ doanh nghiệp trả lời khảo sát thành tỷ lệ sản phẩm bị trả hàng.  
> 4. **Phân tách thời điểm chính sách Coolmate & Routine:** Ghi rõ ngày truy cập `15/12/2026` và phân biệt **chính sách công bố hiện tại** với **chính sách lịch sử giai đoạn 2024–2025**.

---

## 1. Quy mô và Tốc độ Tăng trưởng Thương mại Điện tử Việt Nam (2024–2025)

Các báo cáo chính thống công bố giai đoạn 2024–2025 có sự khác biệt nhất định về con số tuyệt đối do **khác biệt phạm vi thống kê và phương pháp ước lượng** (điều tra doanh nghiệp B2C toàn thị trường vs. chỉ số EBI vs. dữ liệu giao dịch quét trực tiếp trên 4 sàn TMĐT). Do đó, không gộp lẫn số liệu giữa các tổ chức:

| Năm | Tổ chức phát hành | Quy mô công bố | Tốc độ tăng trưởng (YoY) | Phạm vi & Phương pháp ghi nhận |
|---|---|---|---|---|
| **2024** | **Bộ Công Thương** (Cục TMĐT và Kinh tế số – iDEA) | **Trên 25 tỷ USD** (~9% tổng mức bán lẻ hàng hóa & dịch vụ cả nước) | **Tăng trên 20%** | Quy mô TMĐT bán lẻ B2C toàn thị trường Việt Nam (tổng hợp khảo sát doanh nghiệp & ước tính quản lý nhà nước). |
| **2024** | **VECOM** (Hiệp hội TMĐT Việt Nam – Báo cáo EBI 2025) | **32 tỷ USD** | **Tăng 27%** | Ước tính quy mô thị trường bán lẻ trực tuyến Việt Nam dựa trên khảo sát doanh nghiệp toàn quốc và mô hình Chỉ số TMĐT (EBI). |
| **2025** | **Bộ Công Thương** (Cục TMĐT và Kinh tế số – iDEA) | **Khoảng 31 tỷ USD** (~10%–11% tổng mức bán lẻ hàng hóa) | **Tăng 25,5%** | Quy mô TMĐT bán lẻ B2C toàn thị trường Việt Nam năm 2025. |
| **2025** | **VECOM** (Hiệp hội TMĐT Việt Nam) | **38,5 tỷ USD** | **Tăng 21%** | Ước tính quy mô bán lẻ trực tuyến Việt Nam; ghi nhận chuyển dịch từ tăng trưởng nóng sang giai đoạn phát triển nhanh và bền vững. |
| **2025** | **Metric** (Báo cáo Thị trường TMĐT Việt Nam 2025) | **429,7 nghìn tỷ VNĐ** | **+34,75%** (doanh số); **+15,23%** (sản lượng) | **Phạm vi 4 sàn TMĐT lớn** (Shopee, TikTok Shop, Lazada, Tiki) từ 01/01/2025 đến 31/12/2025, thu thập bằng phương pháp Big Data quét dữ liệu giao dịch công khai trên sàn *(không bao gồm doanh thu website D2C riêng như `coolmate.me`)*. |

**Suy luận ngữ cảnh (Inference):** Bối cảnh TMĐT Việt Nam 2024–2025 duy trì tăng trưởng hai chữ số (~20%–35% tùy phạm vi đo), kèm xu hướng sàng lọc nhà bán nhỏ lẻ (số shop có đơn trên 4 sàn giảm ~7,43% theo Metric 2025) và dồn mạnh doanh số vào Quý IV / các ngày Siêu sale. Điều này tạo cơ sở trực tiếp để Q1, Q2, Q4 và Q7 phải kiểm soát yếu tố mùa vụ và Siêu sale.

---

## 2. Thị trường Thời trang Trực tuyến Việt Nam (2024–2025)

- **Tăng trưởng kênh chính hãng (External Evidence – YouNet ECI, công bố 2025):** Doanh thu ngành hàng thời trang chính hãng trên các sàn TMĐT lớn đạt hơn `9.000 tỷ VNĐ` trong nửa đầu năm 2025 (`+21%` YoY).
- **Lợi thế phân khúc thời trang nam cơ bản (External Evidence – YouNet ECI / Campaign Asia-Pacific qua báo chí VN, 2025):** Các thương hiệu nội địa tập trung vào thời trang nam và đồ ứng dụng cơ bản (Coolmate, YODY, Owen, Routine) giữ nhịp tăng trưởng tốt hơn nhóm thời trang nữ thuần cửa hàng vốn chịu áp lực mặt bằng và hàng giá rẻ xuyên biên giới.
- **Giới hạn dữ liệu thị trường VN:** Hiện chưa có báo cáo công khai, chuẩn hóa phương pháp riêng về tỷ lệ chuyển đổi (CVR) và tỷ lệ trả hàng cho kênh **website D2C thời trang nam tại Việt Nam**.

---

## 3. Mô hình Kinh doanh, Sản phẩm và Chính sách Công bố của Coolmate

*Ngày truy cập kiểm chứng công khai: **15/12/2026**.*

### 3.1. Mô hình kinh doanh & danh mục sản phẩm (External Evidence)
- **Mô hình:** Thương hiệu D2C (Direct-to-Consumer) bán trực tuyến, tích hợp chuỗi giá trị từ R&D công nghệ vải, gia công trực tiếp tại nhà máy Việt Nam đến marketing số, kho vận và chăm sóc khách hàng (giai đoạn 2024–2025 mở rộng thêm đồ thể thao, kênh bán quốc tế/đa kênh).
- **Phạm vi đối chiếu dữ liệu dự án (`CM-GRW-DA-10`):** Tập dữ liệu nội bộ chỉ phản ánh kênh bán trực tuyến thời trang nam giai đoạn `01/01/2024 – 31/12/2025` với 64 SKU thuộc 9 danh mục trong `products.csv`.

### 3.2. Phân tách Chính sách Công bố Hiện tại vs. Chính sách Lịch sử 2024–2025
| Nội dung chính sách | Chính sách công bố hiện tại trên `coolmate.me` *(truy cập 15/12/2026)* | Chính sách lịch sử áp dụng trong dữ liệu dự án (`2024–2025`) |
|---|---|---|
| **Chính sách đổi trả** | Công bố dịch vụ **60 ngày đổi trả với bất kỳ lý do gì**, áp dụng cả sản phẩm đã giặt/sử dụng (tối đa 3 lần/đơn; trừ một số nhóm như hàng Outlet, săn deal, in theo yêu cầu, pack cố định). | **Cần lưu ý phân biệt:** Chính sách đọc ngày `15/12/2026` là bản công bố hiện tại; cần đối chiếu với điều khoản lịch sử 2024–2025 nếu từng có thay đổi nhỏ. Trong phân tích Q6–Q7, mốc 60 ngày được dùng để cảnh báo cắt cụt phải (right-censoring) và lưu ý thiếu trường `delivery_date` (chỉ có `order_ts` thay thế). |
| **Chính sách miễn phí vận chuyển (Freeship)** | Website công bố các mức ưu đãi freeship theo chương trình từng thời điểm (ví dụ 200.000đ hoặc 299.000đ tùy đợt). | **Bằng chứng xác minh trực tiếp bằng Python trên `orders.csv` (100% khớp 65.165/65.165 đơn duy nhất) & ghi chú IT hồ sơ dự án:** Áp dụng quy tắc cố định trên **`subtotal - discount`**: $\ge 299.000$ VNĐ $\Rightarrow$ `shipping_fee = 0`; $< 299.000$ VNĐ $\Rightarrow$ `shipping_fee = 25.000` VNĐ. |

---

## 4. So sánh Cạnh tranh: Coolmate vs. YODY và Routine

*Ngày truy cập kiểm chứng công khai: **15/12/2026**. Mọi chính sách đối thủ dưới đây là **chính sách công bố tại thời điểm truy cập 15/12/2026**, không tự động giả định không thay đổi trong giai đoạn 2024–2025.*

| Tiêu chí | Coolmate (Đối tượng phân tích) | YODY (Đối thủ 1) | Routine (Đối thủ 2) |
|---|---|---|---|
| **Định vị & Kênh bán** | D2C thuần số (website + sàn TMĐT), thời trang nam basics & activewear | Omnichannel đại chúng (hệ thống cửa hàng toàn quốc + website `yody.vn` + sàn TMĐT/Livestream), thời trang gia đình | Omnichannel Urban/Smart Casual cho nam giới trẻ & công sở (hệ thống cửa hàng + `routine.vn` + sàn TMĐT) |
| **Mặt bằng giá tham khảo** | Áo thun/polo ~180k–370k VNĐ; Quần jean/áo khoác ~460k–680k VNĐ *(theo `products.csv` 2024–2025)* | Áo thun ~119k–250k VNĐ; Áo polo ~199k–399k VNĐ *(tham khảo công khai, biến động theo khuyến mãi)* | Phân khúc tầm trung Smart Casual (nhỉnh hơn đồ basics thuần túy; biến động theo dòng sản phẩm) |
| **Chính sách đổi trả (kiểm chứng trực tiếp tại `15/12/2026`)** | **60 ngày** đổi trả với bất kỳ lý do gì, kể cả đã giặt/sử dụng (tối đa 3 lần/đơn; có danh mục ngoại trừ) – xác minh trực tiếp tại `coolmate.me` | **Xác minh được trực tiếp từ `yody.vn`:** Hỗ trợ đổi trả linh hoạt qua cả kênh online và trực tiếp tại hệ thống cửa hàng YODY toàn quốc; hỗ trợ kiểm tra/thử đồ khi nhận hàng online. **Thời hạn đổi trả cụ thể (số ngày) và điều kiện tem mác chi tiết: CHƯA ĐỦ BẰNG CHỨNG TRỰC TIẾP** từ trang chính sách chính thức `yody.vn` *(đã gỡ con số "15 ngày" của v1.0 do trích từ nguồn thứ cấp không chính thống `rf.gd`)*. | **30 ngày** kể từ ngày mua/giao thành công; yêu cầu nguyên tem tag, chưa sử dụng/giặt tẩy, kèm hóa đơn; chỉ đổi **1 lần/SP**; không đổi hàng giảm giá từ **30% trở lên**; không hoàn tiền thừa – xác minh tại `routine.vn` *(chính sách hiện hành tại 15/12/2026; chưa có bằng chứng lịch sử 2024–2025)*. |
| **Marketing nổi bật** | Performance ads đa kênh, KOL/KOC nam giới, siêu sale ngày đôi, truyền thông minh bạch công nghệ vải | Phủ rộng Omnichannel, livestream dày đặc trên TikTok Shop/Shopee, nhấn mạnh chất liệu & dịch vụ | Hình ảnh thẩm mỹ Lookbook trên Instagram/TikTok, dẫn phễu online-to-offline |

---

## 5. Chuẩn ngành Quốc tế về Tỷ lệ Chuyển đổi (CVR) và Trả hàng (Chỉ Dùng Đặt Ngữ cảnh)

> **Quy tắc sử dụng nghiêm ngặt (Audit Correction v1.1):**  
> - **Không giữ** các khoảng số liệu không rõ nguồn, không rõ mẫu hoặc trộn lẫn mẫu số (đã loại bỏ các khoảng chung chung như "30%–45% châu Âu", "50%–53% lỗi size" không có báo cáo gốc xác minh mẫu số từ bản v1.0).  
> - **Không quy đổi** tỷ lệ doanh nghiệp/nhà bán trả lời khảo sát (ví dụ "% nhà bán cho biết size là nguyên nhân lớn") thành tỷ lệ % sản phẩm/đơn hàng bị trả lại.  
> - **Không coi chuẩn quốc tế (Anh/Mỹ/Toàn cầu) là chuẩn đại diện cho Coolmate Việt Nam.**

### 5.1. Benchmark Tỷ lệ Chuyển đổi (Conversion Rate) Thời trang Trực tuyến
| Nguồn & Tên báo cáo | Năm dữ liệu | Phạm vi địa lý & Cỡ mẫu | Mẫu số (Denominator) | Giá trị công bố | Lưu ý so sánh với Coolmate |
|---|---|---|---|---|---|
| **IRP Commerce** – *Ecommerce Market Data Centre* (`irpcommerce.com`) | 2024–2025 (cập nhật theo tháng) | **Anh & Ireland (UK/IE)**; tập các nhà bán lẻ TMĐT độc lập quy mô vừa & nhỏ (SMB) | **Session-based:** `Transactions / Total Sessions × 100%` | Ngành *Fashion Clothing & Accessories*: **1,29% – 1,89%** (dao động theo tháng, cao hơn vào Q4) | Tương đồng mẫu số theo phiên với `KPI-03` của Coolmate (nhưng khác thị trường, hành vi COD và mô hình D2C). |
| **Dynamic Yield (Mastercard)** – *Experience Index (XP²)* (`dynamicyield.com`) | 2024–2025 | **Toàn cầu**; hơn **400 thương hiệu** quy mô trung bình – lớn (>200 triệu người dùng duy nhất/tháng) | **User-based:** `% người dùng duy nhất (unique users)` phát sinh giao dịch trong kỳ | Ngành *Fashion & Apparel*: **~2,81% – 3,06%** | **KHÔNG so sánh trực tiếp** với Session CVR (`KPI-03`) vì mẫu số theo *người dùng* luôn cho tỷ lệ cao hơn mẫu số theo *phiên* (1 người truy cập nhiều phiên trước khi mua). |

### 5.2. Benchmark Tỷ lệ Trả hàng (Return Rate) Bán lẻ Trực tuyến
| Nguồn & Tên báo cáo | Năm dữ liệu | Phạm vi địa lý & Cỡ mẫu | Mẫu số (Denominator) | Giá trị công bố | Lưu ý so sánh với Coolmate |
|---|---|---|---|---|---|
| **National Retail Federation (NRF) & Happy Returns** – *Consumer Returns in the Retail Industry / Retail Returns Landscape* (`nrf.com`) | 2024 & 2025 | **Hoa Kỳ (US)**; khảo sát doanh nghiệp bán lẻ toàn ngành Mỹ | **Sales-dollar-based:** `% tổng doanh số bán lẻ / doanh số bán hàng trực tuyến bị trả lại` | Tổng bán lẻ Mỹ: **16,9%** (2024; \$890 tỷ) và **15,8%** (2025; \$849,9 tỷ). Riêng **bán lẻ trực tuyến (Online)**: **~20%** (2024) và **19,3%** (2025). | Đây là tỷ lệ **toàn ngành bán lẻ online tại Mỹ theo giá trị doanh số**, không tách riêng D2C thời trang nam Việt Nam và không phải tỷ lệ đơn hàng (`KPI-08A`) hay tỷ lệ đơn vị sản phẩm (`KPI-08B`). |

*Ghi chú minh bạch:* Các con số riêng cho tỷ lệ trả hàng *ngành may mặc online* (thường trích dẫn thứ cấp quanh 24%–40% từ Coresight Research) hay tỷ trọng nguyên nhân lỗi size từ các blog thương mại (`size.ly`, `reveni.com`) **chưa xác minh được báo cáo gốc, mẫu số (đơn hàng vs. sản phẩm vs. doanh số vs. % doanh nghiệp khảo sát) và phạm vi năm cụ thể** nên **được loại khỏi bảng chuẩn định lượng** của bản v1.1.

---

## 6. Cơ sở Kỹ thuật về Marketing Attribution và Incrementality

Giữ nguyên 4 tài liệu kỹ thuật kinh điển (đều có DOI/URL xác thực) làm nền tảng phương pháp cho Q2, Q4 và Q8:

1. **Gordon, B. R., Zettelmeyer, F., Bhargava, N., & Chapsky, D. (2019)** – *"A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook"*, *Marketing Science*, 38(2), 193–225. (`https://doi.org/10.1287/mksc.2018.1135`) — Chứng minh các mô hình quan sát/phân bổ thường lệch lớn so với RCT do selection bias.
2. **Gordon, B. R., Moakler, R., & Zettelmeyer, F. (2023)** – *"Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement"*, *Marketing Science*, 42(4), 768–793. (`https://doi.org/10.1287/mksc.2022.1413`) — Kiểm định 663 thí nghiệm quảng cáo, cho thấy mô hình quan sát không đủ để thay thế thực nghiệm khi ra quyết định ngân sách lớn; cơ sở để Q8 **không cam kết doanh thu tăng thêm**.
3. **Brodersen, K. H., Gallusser, F., Koehler, J., Remy, N., & Scott, S. L. (2015)** – *"Inferring causal impact using Bayesian structural time-series models"*, *The Annals of Applied Statistics*, 9(1), 247–274. (`https://doi.org/10.1214/14-AOAS788` ; `https://arxiv.org/abs/1506.00356`) — Cơ sở xây dựng đường cơ sở phản thực BSTS cho Q4 (KOL/KOC lag & untagged lift).
4. **Jin, Y., Wang, Y., Sun, Y., Chan, D., & Koehler, J. (2017)** – *"Bayesian Methods for Media Mix Modeling with Carryover and Shape Effects"* (Google Research) & **Google Meridian Documentation (2024–2025)** (`https://developers.google.com/meridian` ; `https://github.com/google/meridian`) — Cơ sở mô hình hóa độ trễ (adstock), lợi suất biên giảm dần (Hill curve) và yêu cầu kiểm tra khả năng nhận diện (identifiability) từng kênh trước khi tối ưu hóa ở Q8.

---

## 7. Danh mục Nguồn Tham khảo Truy xuất được (v1.1)

*Ngày thu thập & kiểm chứng toàn bộ các nguồn bên dưới: **15/12/2026**.*

| STT | Tên tài liệu / Nguồn | Tổ chức phát hành / Tác giả | Ngày / Năm xuất bản | URL truy xuất | Ghi chú phạm vi & hạn chế truy cập |
|---|---|---|---|---|---|
| 1 | Báo cáo tổng kết TMĐT bán lẻ Việt Nam 2024 (>25 tỷ USD, >20%) & 2025 (~31 tỷ USD, +25,5%) | Bộ Công Thương (Cục TMĐT & Kinh tế số – iDEA) | 2024–2025 | https://moit.gov.vn | Thị trường B2C VN. Trích xuất từ công bố công khai trên cổng Bộ Công Thương và báo chí kinh tế dẫn nguồn trực tiếp. |
| 2 | Báo cáo Chỉ số Thương mại điện tử Việt Nam (EBI 2024 & EBI 2025) | Hiệp hội TMĐT Việt Nam (VECOM) | 24/04/2024; 27/04/2025 | https://vecom.vn/bao-cao-ebi | Thị trường bán lẻ trực tuyến VN (32 tỷ USD năm 2024; 38,5 tỷ USD năm 2025). |
| 3 | Báo cáo Thị trường Thương mại Điện tử Việt Nam 2025 | Metric (`metric.vn`) | Đầu năm 2026 (dữ liệu 2025) | https://metric.vn | Phạm vi 4 sàn TMĐT lớn (429,7 nghìn tỷ VNĐ). Chưa truy cập toàn văn PDF trả phí; trích từ thông cáo công khai. |
| 4 | Thị trường thời trang trực tuyến chính hãng H1/2025 | YouNet ECI (trích dẫn công khai) | 2025 | https://doanhnhanvn.vn | Ngành thời trang trên các sàn TMĐT VN. Nguồn thứ cấp dẫn báo cáo YouNet ECI. |
| 5 | Chính sách Dịch vụ 60 ngày đổi trả Coolmate | Công ty TNHH Fastech Asia (Coolmate) | Chính sách hiện hành (truy cập 15/12/2026) | https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra ; https://www.coolmate.me/page/chinh-sach-doi-tra | Nguồn trực tiếp chính thức; cần phân biệt với lịch sử chính sách 2024–2025. |
| 6 | Thông tin sản phẩm & kênh đổi trả YODY | Công ty CP Thời trang YODY | Truy cập 15/12/2026 | https://yody.vn | Nguồn trực tiếp chỉ xác nhận kênh đổi trả online/cửa hàng & thử đồ khi nhận; **thời hạn đổi trả cụ thể đánh dấu chưa đủ bằng chứng trực tiếp**. |
| 7 | Chính sách đổi trả sản phẩm Routine | Công ty TNHH Routine Vietnam | Chính sách hiện hành (truy cập 15/12/2026) | https://routine.vn | Nguồn trực tiếp chính thức tại thời điểm truy cập 15/12/2026; chưa xác minh thay đổi lịch sử 2024–2025. |
| 8 | *Ecommerce Market Data Centre* (Fashion Clothing & Accessories CVR) | IRP Commerce | 2024–2025 | https://www.irpcommerce.com/en/gb/ecommercemarketdata.htm | Quốc tế (UK/IE SMB), mẫu số **session-based**. |
| 9 | *Experience Index (XP²)* (Fashion & Apparel CVR) | Dynamic Yield (Mastercard) | 2024–2025 | https://www.dynamicyield.com/ | Quốc tế (400+ thương hiệu), mẫu số **user-based** (không so trực tiếp Session CVR). |
| 10 | *Consumer Returns in the Retail Industry (2024)* & *2025 Retail Returns Landscape* | National Retail Federation (NRF) & Happy Returns | 2024 & 2025 | https://nrf.com/research/consumer-returns-in-the-retail-industry ; https://nrf.com/research/2025-retail-returns-landscape | Quốc tế (US toàn ngành bán lẻ), mẫu số **% doanh số (sales-dollar-based)**. |
| 11 | *A Comparison of Approaches to Advertising Measurement* (2019) & *Close Enough?* (2023) | Gordon, Zettelmeyer, Bhargava, Chapsky; Gordon, Moakler, Zettelmeyer (*Marketing Science*) | 2019 & 2023 | https://doi.org/10.1287/mksc.2018.1135 ; https://doi.org/10.1287/mksc.2022.1413 | Tài liệu học thuật peer-reviewed về Attribution vs. Incrementality. |
| 12 | *Inferring causal impact using Bayesian structural time-series models* & *Bayesian MMM / Google Meridian* | Brodersen et al. (2015); Jin et al. (2017); Google Meridian Team | 2015; 2017; 2024–2025 | https://arxiv.org/abs/1506.00356 ; https://developers.google.com/meridian | Tài liệu kỹ thuật Google Research về BSTS, Adstock, Saturation & MMM. |
