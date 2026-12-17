# NGHIÊN CỨU THỊ TRƯỜNG VÀ TÀI LIỆU KỸ THUẬT (A4)
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Giai đoạn:** BG1 – Lập kế hoạch phân tích  
**Ngày thu thập dữ liệu bên ngoài:** 15/12/2026  
**Phạm vi dữ liệu nội bộ đối chiếu:** 01/01/2024 – 31/12/2025  

> **Nguyên tắc minh bạch nguồn & phân tách lớp thông tin:**  
> - Tài liệu này phân tách rõ **Bằng chứng công khai từ nguồn bên ngoài (External Evidence)**, **Suy luận ngữ cảnh (Inference)** và **Giả định tham chiếu (Assumption)**.  
> - **Phân biệt phạm vi địa lý:** Dữ liệu thị trường **Việt Nam** (Mục 1–4) được tách biệt hoàn toàn với chuẩn ngành **Quốc tế** (Mục 5).  
> - **Giới hạn sử dụng chuẩn ngành:** Các chuẩn ngành về tỷ lệ chuyển đổi (CVR) và tỷ lệ trả hàng dưới đây chỉ dùng để *đặt ngữ cảnh tham chiếu* khi diễn giải kết quả của Coolmate, **không khẳng định là chuẩn đại diện tuyệt đối cho Coolmate** do khác biệt về mô hình D2C, chính sách đổi trả 60 ngày, hành vi mua sắm COD tại Việt Nam và cơ cấu sản phẩm nam giới cơ bản (basics).  
> - **Hạn chế truy cập nguồn:** Một số báo cáo thương mại trả phí toàn văn (như bản PDF chi tiết của Metric hoặc báo cáo nội bộ của các nền tảng quốc tế) không thể truy cập trực tiếp toàn văn trong môi trường hiện tại; các số liệu trích dẫn dưới đây được thu thập từ thông cáo công bố công khai, trang tổng quan chính thức của tổ chức phát hành và bài báo khoa học truy cập mở/DOI xác thực.

---

## 1. Quy mô và Tốc độ Tăng trưởng Thương mại Điện tử Việt Nam (2024–2025)

### 1.1. Bức tranh toàn thị trường bán lẻ trực tuyến Việt Nam
Các tổ chức chính thống tại Việt Nam ghi nhận quy mô thương mại điện tử (TMĐT) tiếp tục duy trì tốc độ tăng trưởng thuộc nhóm dẫn đầu khu vực Đông Nam Á trong hai năm 2024–2025, đồng thời chuyển dịch từ tăng trưởng nóng theo số lượng sang tăng trưởng chất lượng và sàng lọc nhà bán:

| Năm | Tổ chức công bố | Quy mô thị trường | Tốc độ tăng trưởng (YoY) | Phạm vi & Phương pháp ghi nhận |
|---|---|---|---|---|
| **2024** | Bộ Công Thương (Cục TMĐT và Kinh tế số – iDEA) | ~31 tỷ USD (~10% tổng mức bán lẻ hàng hóa & dịch vụ cả nước) | ~25,5% | Tổng quy mô TMĐT B2C toàn thị trường Việt Nam |
| **2024** | Hiệp hội TMĐT Việt Nam (VECOM – Báo cáo EBI 2025) | ~32 tỷ USD | ~27% | Thị trường bán lẻ trực tuyến Việt Nam (ước tính dựa trên khảo sát doanh nghiệp và chỉ số EBI) |
| **2025** | Hiệp hội TMĐT Việt Nam (VECOM – Chỉ số EBI) | ~38,5 tỷ USD | ~21% | Thị trường bán lẻ trực tuyến Việt Nam; chuyển dịch sang giai đoạn phát triển nhanh và bền vững |
| **2025** | Metric (Dữ liệu Big Data 4 sàn lớn) | ~429,7 nghìn tỷ VNĐ | +34,75% (doanh số); +15,23% (sản lượng) | Tổng hợp dữ liệu giao dịch trên 4 sàn TMĐT lớn (Shopee, TikTok Shop, Lazada, Tiki) từ 01/01/2025 đến 31/12/2025 |

### 1.2. Xu hướng cấu trúc tác động trực tiếp đến bài toán phân tích (2024–2025)
1. **Thanh lọc nhà bán và ưu thế thương hiệu chính hãng (Evidence – Metric 2025):** Số lượng nhà bán phát sinh đơn trên sàn giảm khoảng `-7,43%` trong năm 2025 dù tổng doanh số tăng `+34,75%`, phản ánh xu hướng người tiêu dùng ưu tiên các thương hiệu chính hãng (*Mall* / D2C uy tín) hơn các hộ kinh doanh nhỏ lẻ.
2. **Tính mùa vụ và siêu sale cuối năm (Evidence – Metric 2025):** Quý IV/2025 ghi nhận doanh thu trên 4 sàn đạt `123,7 nghìn tỷ VNĐ` (`+19,43%` so với Quý III/2025), thúc đẩy mạnh bởi chuỗi ngày đôi (`10.10`, `11.11`, `12.12`) và Black Friday. Điều này củng cố yêu cầu tách biến kiểm soát **siêu sale** và **mùa vụ** trong Q1, Q2, Q4 và Q7.
3. **Bùng nổ Social Commerce / Content-to-Commerce (Evidence – VECOM & Metric):** TikTok Shop và nội dung video ngắn/KOL/KOC trở thành động lực thu hút lưu lượng và chuyển đổi quan trọng, nhưng đồng thời tạo ra bài toán khó về đo lường đóng góp thực (view-through, phiên tìm kiếm thương hiệu gián tiếp không gắn UTM) — trọng tâm của Q2 và Q4.

---

## 2. Thị trường Thời trang Trực tuyến Việt Nam (2024–2025)

- **Động lực tăng trưởng từ kênh trực tuyến (Evidence – YouNet ECI, 2025):** Kênh online là động lực tăng trưởng chính của ngành hàng thời trang trong giai đoạn 2024–2025; riêng nửa đầu năm 2025, doanh thu thời trang chính hãng trên các sàn TMĐT lớn đạt hơn `9.000 tỷ VNĐ` (`+21%` YoY).
- **Phân hóa phân khúc và lợi thế thời trang nam ứng dụng (Evidence – DoanhnhanVN / YouNet ECI, 2025):** Trong khi nhiều chuỗi thời trang nữ chịu áp lực mặt bằng và hàng giá rẻ xuyên biên giới, các thương hiệu nội địa tập trung vào phân khúc **thời trang nam và đồ casual tối giản (basics/activewear)** như Coolmate, YODY, Owen, Routine ghi nhận tốc độ tăng trưởng trực tuyến tích cực nhờ tập trung vào chất liệu, tính ứng dụng cao và độ bền.
- **Vị thế thương hiệu Việt tại khu vực (Evidence – Campaign Asia-Pacific / VnEconomy, 2025):** Năm 2025, các thương hiệu nội địa như Coolmate và YODY xuất hiện trong nhóm thương hiệu thời trang được đánh giá cao tại Đông Nam Á, cho thấy sức cạnh tranh ngày càng lớn về trải nghiệm khách hàng và nhận diện thương hiệu số.

---

## 3. Mô hình Kinh doanh, Sản phẩm và Chính sách Công bố của Coolmate

### 3.1. Mô hình kinh doanh và danh mục sản phẩm (External Evidence)
- **Mô hình cốt lõi:** Khởi nguồn là thương hiệu **D2C (Direct-to-Consumer)** bán trực tuyến (website `coolmate.me` và các sàn TMĐT), tích hợp dọc từ R&D công nghệ vải, đặt gia công trực tiếp tại nhà máy Việt Nam, đến marketing số, vận hành kho (fulfillment) và chăm sóc khách hàng. Từ giai đoạn 2024–2025, Coolmate mở rộng thêm đồ thể thao (Activewear), thử nghiệm đa kênh/quốc tế (Amazon Mỹ) và gọi vốn mở rộng.
- **Lưu ý phạm vi dữ liệu dự án (Assumption / Scope Boundary):** Trong hồ sơ dự án giả định `CM-GRW-DA-10`, phạm vi phân tích tập trung vào kênh bán hàng trực tuyến thời trang nam giai đoạn 2024–2025 với 64 SKU thuộc 9 danh mục trong `products.csv` (Áo thun, Áo polo, Quần short, Quần jean, Quần lót – boxer, Áo khoác, Tất, Áo sơ mi, Đồ thể thao). Không suy diễn trực tiếp dữ liệu ngoài phạm vi (như doanh thu cửa hàng offline hay Amazon Mỹ) vào tập CSV nội bộ.

### 3.2. Chính sách đổi trả và vận chuyển được công bố (External Evidence – `coolmate.me`)
- **Chính sách "60 ngày đổi trả vì bất kỳ lý do gì":**
  - Thời hạn: **60 ngày** kể từ ngày nhận hàng.
  - Điều kiện đặc biệt: Áp dụng ngay cả với sản phẩm **đã qua giặt và sử dụng** (loại trừ một số dòng đặc thù như hàng Outlet, săn deal giới hạn, áo in theo yêu cầu hoặc pack đóng gói cố định).
  - Số lần hỗ trợ: Tối đa **3 lần/đơn hàng**.
  - **Suy luận nghiệp vụ (Inference):** Chính sách cực kỳ thông thoáng giúp giảm rào cản tâm lý mua hàng online (tăng CVR), nhưng đồng thời làm gia tăng áp lực chi phí logistics ngược và có thể đẩy tỷ lệ trả hàng cao hơn khi bảng size chưa chuẩn hoặc sản phẩm khác mô tả.
- **Chính sách miễn phí vận chuyển (Freeship):** Website công bố ngưỡng miễn phí vận chuyển theo từng giai đoạn chương trình (ví dụ mức `200.000đ` hoặc `299.000đ`). Trong phạm vi bài toán **Q7** của dự án `CM-GRW-DA-10`, ngưỡng phân tích được cố định tại **299.000 VNĐ** để kiểm định hành vi gom đơn/tăng giỏ hàng quanh ngưỡng freeship.

---

## 4. So sánh Cạnh tranh: Coolmate vs. YODY và Routine

Hai thương hiệu nội địa có tệp khách hàng nam giới và kênh bán hàng trực tuyến giao thoa trực tiếp với Coolmate được lựa chọn so sánh là **YODY** (mô hình Omnichannel đại chúng mạnh về chất liệu cơ bản/polo) và **Routine** (mô hình Urban Casual / Smart Casual mạnh về thời trang nam đô thị).

| Tiêu chí so sánh | Coolmate (Đối tượng phân tích) | YODY (Đối thủ 1) | Routine (Đối thủ 2) |
|---|---|---|---|
| **Định vị & Mô hình** | D2C thuần số (Digital-native), tập trung thời trang nam cơ bản, đồ thể thao, công nghệ vải | Omnichannel đại chúng (hàng trăm cửa hàng toàn quốc + sàn TMĐT + Livestream), thời trang gia đình | Omnichannel Urban/Smart Casual hướng tới nam giới trẻ & công sở đô thị (cửa hàng vị trí đắc địa + Online) |
| **Mặt bằng giá tham khảo** *(External Evidence)* | Áo thun/polo cơ bản phổ biến ~180k–370k VNĐ; Quần jean/áo khoác ~460k–680k VNĐ *(tham chiếu `products.csv` & web)* | Áo thun ~119k–250k VNĐ; Áo polo (Cafe, Coolmax, Airycool) ~199k–399k VNĐ | Tầm trung (thường nhỉnh hơn đồ basics thuần túy, tập trung vào thiết kế & form dáng Smart Casual) |
| **Chính sách đổi trả công bố** | **60 ngày** đổi trả với mọi lý do, kể cả đã giặt/sử dụng (tối đa 3 lần/đơn; trừ hàng Outlet/đặc thù) | **15 ngày** đổi trả (yêu cầu nguyên tem mác, chưa giặt/sử dụng; loại trừ đồ lót/giảm giá sâu); bảo hành lỗi NSX **6 tháng**; cho phép thử đồ khi nhận hàng | **30 ngày** đổi trả (yêu cầu nguyên tem tag, chưa sử dụng/giặt tẩy, có hóa đơn); **chỉ đổi 1 lần/SP**, **không đổi hàng sale ≥ 30%**, không hoàn tiền thừa |
| **Chính sách vận chuyển** | Freeship theo ngưỡng (trong phạm vi dự án: ngưỡng **299.000 VNĐ**) | Freeship theo ngưỡng đơn (công bố phổ biến từ ~498.000 VNĐ tùy đợt) + đồng giá ship | Biểu phí vận chuyển/freeship theo chương trình & kênh; khuyến khích đổi tại cửa hàng |
| **Chiến lược Marketing nổi bật** | Performance ads đa kênh (Facebook, TikTok, Google), KOL/KOC review nam giới (fitness/tech/lifestyle), siêu sale ngày đôi, nội dung minh bạch sản xuất | Phủ rộng Omnichannel, livestream tần suất cao trên TikTok Shop/Shopee, truyền thông chất liệu & hài lòng khách hàng | Brand aesthetics trên Instagram/TikTok/Lookbook, kéo phễu social sang web/store, tận dụng cửa hàng vật lý để upsell khi đổi size |

**Suy luận quản trị (Inference):** So với YODY (15 ngày, nguyên tem mác) và Routine (30 ngày, nguyên tem mác, chặn đổi hàng sale ≥ 30%), chính sách **60 ngày đổi trả cả đồ đã dùng** của Coolmate là lợi thế cạnh tranh mạnh nhất về niềm tin, nhưng cũng tạo ra **rủi ro chi phí trả hàng cao nhất** nếu không kiểm soát chặt bảng size (đặc biệt quần jean/áo) và độ trung thực của mô tả/hình ảnh.

---

## 5. Chuẩn ngành Quốc tế về Tỷ lệ Chuyển đổi (CVR) và Tỷ lệ Trả hàng Thời trang Trực tuyến

> **Cảnh báo phạm vi địa lý (Mandatory Disclaimer):** Các số liệu dưới đây chủ yếu tổng hợp từ thị trường **Quốc tế (Âu – Mỹ / Toàn cầu)** giai đoạn 2024–2025 do thị trường Việt Nam chưa có bộ thống kê chuẩn ngành công khai, chuẩn hóa phương pháp đo riêng cho D2C thời trang nam. **Tuyệt đối không coi đây là chuẩn đại diện tuyệt đối cho Coolmate.**

### 5.1. Tỷ lệ Chuyển đổi (Conversion Rate – CVR) – Tham chiếu Quốc tế
- **Trung vị ngành thời trang TMĐT (2024–2025):** Khoảng **1,5% – 3,3%**, với mức trung vị phổ biến quanh **2,4%** (theo tổng hợp ngành của Centra / On Tap Group / 3DLOOK).
- **Phân tầng theo nhóm ngành con:**
  - Thời trang nam (*Men's Fashion*): Thường dao động thấp hơn mặt bằng chung, khoảng **0,8% – 1,5%** (chu kỳ cân nhắc dài hơn hoặc tần suất mua thấp hơn thời trang nữ ~3,6%).
  - Đồ thể thao (*Sportswear*): Khoảng **2,8%**.
  - Nhóm hiệu suất thấp (Bottom 20%): `< 1,0%`; Nhóm dẫn đầu (Top 10%): `> 6,1%`.
- **Chênh lệch thiết bị (Smart Insights, 2024–2025):** Dù thiết bị **Mobile** chiếm khoảng ~70% tổng lưu lượng truy cập, **Desktop** thường có tỷ lệ chuyển đổi cao hơn Mobile khoảng **1,5x – 1,7x** do sự thuận tiện ở bước điền thông tin và thanh toán. *(Cơ sở tham chiếu cho Q1 và Q5 khi tách Mobile/Desktop).*

### 5.2. Tỷ lệ Trả hàng (Return Rate) – Tham chiếu Quốc tế
- **Mặt bằng thời trang trực tuyến:** Cao hơn đáng kể so với TMĐT nói chung (15%–20%), thường dao động **20% – 30%** đối với trang phục thông thường tại thị trường Mỹ/toàn cầu, và có thể lên tới **30% – 45%** tại các thị trường châu Âu có chính sách miễn phí trả hàng rộng rãi (Reveni / Rovela, 2024–2025).
- **Theo nhóm sản phẩm nhạy cảm với phom dáng:**
  - Quần jean & quần dài (*Jeans & Trousers*): **25% – 35%**.
  - Áo thun & áo cơ bản (*Tops & Tees*): **15% – 25%**.
- **Nguyên nhân trả hàng chủ đạo (Quốc tế):**
  - **Sai kích cỡ / Không vừa phom (Size/Fit):** Chiếm khoảng **50% – 53%** tổng lượng hàng trả lại (Size.ly, 2024–2025).
  - **Hành vi mua nhiều size để thử (Bracketing):** Chiếm khoảng **15% – 18%** ở thị trường Âu – Mỹ (Reveni, 2024–2025).
  - **Khác mô tả / Hình ảnh (Chất vải, màu sắc):** Nguyên nhân lớn tiếp theo (Returnless, 2024–2025).

**Lý do không áp đặt trực tiếp cho Coolmate Việt Nam:** Tại Việt Nam, tỷ lệ đơn COD cao, mức độ *bracketing* thấp hơn Âu – Mỹ, và tỷ lệ giao hàng thất bại/hủy đơn (đã tách riêng ở `order_status = 'Hủy'`) vận hành khác với trả hàng sau giao thành công (`returns.csv`).

---

## 6. Cơ sở Kỹ thuật về Marketing Attribution và Incrementality

Để giải quyết trọng tâm của Q2, Q4 và Q8 — đặc biệt là phân biệt **Attributed Revenue** với **Incremental Revenue** — kế hoạch phân tích dựa trên **4 tài liệu kỹ thuật nền tảng** sau:

1. **Gordon, B. R., Zettelmeyer, F., Bhargava, N., & Chapsky, D. (2019)** – *"A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook"*, *Marketing Science*, 38(2), 193–225.
   - **Đóng góp cốt lõi:** So sánh thực nghiệm quy mô lớn (15 thí nghiệm ngẫu nhiên – RCT trên hàng trăm triệu người dùng) với các phương pháp quan sát (observational attribution / propensity matching). Kết quả cho thấy các mô hình quan sát thường **ước lượng lệch đáng kể (thường phóng đại)** hiệu quả thực của quảng cáo do *selection bias* (quảng cáo nhắm vào nhóm người vốn đã có ý định mua cao).
   - **Ứng dụng cho Coolmate:** Căn cứ để cảnh báo rằng Last-click ROAS cao ở **Brand Search** và **Tiếp thị lại (Remarketing)** không đồng nghĩa với doanh thu tăng thêm (Incrementality).

2. **Gordon, B. R., Moakler, R., & Zettelmeyer, F. (2023)** – *"Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement"*, *Marketing Science*, 42(4), 768–793.
   - **Đóng góp cốt lõi:** Mở rộng đánh giá trên 663 thí nghiệm quảng cáo, chứng minh rằng ngay cả khi dùng nhiều biến kiểm soát và mô hình học máy phức tạp trên dữ liệu quan sát, sai số so với thực nghiệm ngẫu nhiên (RCT) vẫn lớn (trung vị sai số tương đối vượt mức đáng tin cậy cho quyết định ngân sách lớn) nếu thiếu tín hiệu biến thiên ngoại sinh.
   - **Ứng dụng cho Coolmate:** Cơ sở khoa học để Q8 **không cam kết doanh thu tăng thêm chắc chắn** từ mô phỏng trên dữ liệu quan sát, mà phải kèm khoảng không chắc chắn và đề xuất kiểm nghiệm thực tế (Geo-lift / Holdout test) ở giai đoạn tiếp theo.

3. **Brodersen, K. H., Gallusser, F., Koehler, J., Remy, N., & Scott, S. L. (2015)** – *"Inferring causal impact using Bayesian structural time-series models"*, *The Annals of Applied Statistics*, 9(1), 247–274 (Google Research – `CausalImpact`).
   - **Đóng góp cốt lõi:** Đề xuất mô hình chuỗi thời gian cấu trúc Bayes (BSTS) để xây dựng đường cơ sở phản thực (synthetic counterfactual) dự báo kịch bản *"điều gì sẽ xảy ra nếu không có can thiệp marketing"*, kèm khoảng tin cậy hậu nghiệm (posterior credible intervals).
   - **Ứng dụng cho Coolmate:** Khung phương pháp lý tưởng cho **Q4 (đo tác động KOL/KOC sau ngày đăng video)** nhằm đo phần tăng thêm vượt đường cơ sở (bao gồm cả hiệu ứng lan tỏa sang các phiên Direct/Organic/Brand Search không có mã theo dõi) và kiểm soát tính mùa vụ/ngày trong tuần.

4. **Jin, Y., Wang, Y., Sun, Y., Chan, D., & Koehler, J. (2017)** – *"Bayesian Methods for Media Mix Modeling with Carryover and Shape Effects"* (Google Research) & **Tài liệu kỹ thuật Google Meridian (2024–2025)**.
   - **Đóng góp cốt lõi:** Mô hình hóa hai hiệu ứng phi tuyến quan trọng của ngân sách marketing: **(a) Hiệu ứng lưu giữ/độ trễ (Adstock/Carryover)** và **(b) Hiệu ứng bão hòa / lợi suất biên giảm dần (Diminishing Returns qua hàm Hill)**; đồng thời nhấn mạnh việc hiệu chỉnh (calibration) mô hình MMM bằng kết quả thí nghiệm Incrementality.
   - **Ứng dụng cho Coolmate:** Nền tảng thiết kế **Q4** (cửa sổ độ trễ sau ngày KOL đăng bài) và **Q8** (giả định đường cong lợi suất biên giảm dần – marginal ROAS – thay vì giả định ROAS tuyến tính bất biến khi điều chuyển ngân sách).

---

## 7. Danh mục Nguồn Tham khảo Truy xuất được

*Ngày thu thập toàn bộ các nguồn bên dưới: **15/12/2026**.*

| STT | Tên tài liệu / Nguồn | Tổ chức phát hành / Tác giả | Ngày / Năm xuất bản | URL truy xuất | Phạm vi & Ghi chú hạn chế |
|---|---|---|---|---|---|
| 1 | Báo cáo Chỉ số Thương mại điện tử Việt Nam (EBI 2024 & EBI 2025) | Hiệp hội Thương mại điện tử Việt Nam (VECOM) | 24/04/2024 (EBI 2024); 27/04/2025 (EBI 2025) | https://vecom.vn/bao-cao-ebi | Thị trường VN. Trích xuất từ công bố công khai trên cổng VECOM. |
| 2 | Tổng kết quy mô TMĐT Việt Nam 2024 (~31 tỷ USD, +25,5%) | Bộ Công Thương (Cục TMĐT và Kinh tế số – iDEA) | Cuối năm 2024 / đầu 2025 | https://moit.gov.vn | Thị trường VN. Số liệu tổng hợp từ công bố báo chí chính thức của Bộ Công Thương. |
| 3 | Báo cáo Tổng quan Thị trường sàn bán lẻ trực tuyến năm 2024 & Báo cáo Thị trường TMĐT Việt Nam 2025 | Metric (`metric.vn`) | Đầu năm 2025 (báo cáo 2024); Đầu năm 2026 (báo cáo 2025) | https://metric.vn | Thị trường VN (4–5 sàn TMĐT lớn). Chưa truy cập toàn văn PDF trả phí; trích dẫn từ công bố tóm tắt công khai. |
| 4 | Phân tích thị trường thời trang trực tuyến Việt Nam H1/2025 & thương hiệu nội địa | YouNet ECI / DoanhnhanVN / Campaign Asia-Pacific (qua VnEconomy) | 2025 | https://doanhnhanvn.vn ; https://vneconomy.vn | Thị trường VN (ngành hàng thời trang trên sàn TMĐT). Trích dẫn từ bài tổng hợp báo chí có nêu nguồn nghiên cứu. |
| 5 | Chính sách Dịch vụ 60 ngày đổi trả & Chính sách đổi trả Coolmate | Công ty TNHH Fastech Asia (Coolmate) | Cập nhật công khai (truy cập 15/12/2026) | https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra ; https://www.coolmate.me/page/chinh-sach-doi-tra | Chính sách công bố chính thức của Coolmate. |
| 6 | Chính sách đổi trả, bảo hành & sản phẩm YODY | Công ty Cổ phần Thời trang YODY | Cập nhật công khai (truy cập 15/12/2026) | https://yody.vn | Đối thủ tham chiếu #1 tại VN. Lưu ý một số chi tiết điều kiện cụ thể có thể thay đổi theo từng chiến dịch khuyến mãi. |
| 7 | Chính sách đổi trả sản phẩm Routine | Công ty TNHH Routine Vietnam | Cập nhật công khai (truy cập 15/12/2026) | https://routine.vn | Đối thủ tham chiếu #2 tại VN. |
| 8 | eCommerce Fashion Conversion & Return Rate Benchmarks 2024–2025 | Centra / On Tap Group / Smart Insights / Reveni / Size.ly / 3DLOOK | 2024–2025 | https://centra.com ; https://smartinsights.com ; https://reveni.com ; https://size.ly | **Chuẩn Quốc tế (Âu – Mỹ/Toàn cầu)**. Không đại diện tuyệt đối cho Việt Nam/Coolmate; chỉ dùng làm ngữ cảnh so sánh. |
| 9 | *A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook* | Gordon, B. R., Zettelmeyer, F., Bhargava, N., & Chapsky, D. (*Marketing Science*, 38(2), 193–225) | 2019 | https://doi.org/10.1287/mksc.2018.1135 | Tài liệu học thuật peer-reviewed về Attribution vs. Incrementality (RCT). |
| 10 | *Close Enough? A Large-Scale Exploration of Non-Experimental Approaches to Advertising Measurement* | Gordon, B. R., Moakler, R., & Zettelmeyer, F. (*Marketing Science*, 42(4), 768–793) | 2023 | https://doi.org/10.1287/mksc.2022.1413 | Tài liệu học thuật peer-reviewed về giới hạn của phương pháp quan sát so với thực nghiệm. |
| 11 | *Inferring causal impact using Bayesian structural time-series models* | Brodersen, K. H., Gallusser, F., Koehler, J., Remy, N., & Scott, S. L. (*Annals of Applied Statistics*, 9(1), 247–274) | 2015 | https://doi.org/10.1214/14-AOAS788 ; https://arxiv.org/abs/1506.00356 | Tài liệu kỹ thuật Google Research (CausalImpact / BSTS) ứng dụng cho Q4. |
| 12 | *Bayesian Methods for Media Mix Modeling with Carryover and Shape Effects* & Google Meridian Documentation | Jin, Y., Wang, Y., Sun, Y., Chan, D., & Koehler, J. (Google Research) & Google Meridian Team | 2017 (paper); 2024–2025 (Meridian docs) | https://developers.google.com/meridian ; https://github.com/google/meridian | Tài liệu kỹ thuật về Adstock, hàm bão hòa Hill và lợi suất biên ứng dụng cho Q4 & Q8. |
