# BÁO CÁO LÀM GIÀU DỮ LIỆU BÊN NGOÀI (TASK B2.5 – EXTERNAL DATA ENRICHMENT v1.1.1)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Khám phá, Tích hợp và Làm giàu Dữ liệu (`BG2`)  
**Nhiệm vụ:** B2.5 – External Data Enrichment *(Phiên bản `v1.1.1` – Final Evidence Check, tiếp nối `v1.1` Remediation theo [BG2_B2.5_final_requirement_audit.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_final_requirement_audit.md))*  
**Phiên bản:** `v1.1.1` *(bảo toàn đầy đủ 4 tệp `v1.0` tại `reports/BG2/B2.5/v1.0_archive/` và giữ nguyên bản Audit)* | **Ngày lập:** `16/12/2026`  
**Phạm vi đối chiếu nội bộ:** `01/01/2024 – 31/12/2025` (`731` ngày = `366` ngày 2024 + `365` ngày 2025)  
**Script kiểm chứng:** [B2.5_v1_1_remediation.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.5_v1_1_remediation.py) (`0,05 giây`, `0` lỗi; không đọc lại CSV lớn, không sửa 10 CSV gốc)  
**Execution Log:** [B2.5_v1_1_remediation_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.5_v1_1_remediation_log.txt) (đã nối vào [B2.5_execution_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.5_execution_log.txt))  
**Trạng thái hiện tại:** **`APPROVED` (HITL – Người dùng phê duyệt lúc `16/12/2026 14:21 UTC+7`)**  
> **Quyết định phê duyệt HITL:** Chấp nhận `YC1 = PARTIAL` và `YC2 = PARTIAL` theo đúng giới hạn bằng chứng đã công bố; chấp nhận `YC3 = PASS` và `YC4 = PASS`. Phiên bản `v1.1.1` được khóa làm bản phê duyệt chính thức (không ghi đè mất bản đã duyệt); mở khóa B2.6 chờ lệnh triển khai.

---

## 1. TỔNG QUAN KHẮC PHỤC v1.1 VÀ PHÂN LOẠI 3 NHÓM NGUỒN

Phiên bản `v1.1.1` (Final Evidence Check) hoàn thiện tính chặt chẽ bằng chứng cho 4 yêu cầu `YC1–YC4` từ [BG2_B2.5_final_requirement_audit.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_final_requirement_audit.md), với tổng cộng **`29` hạng mục** trong [BG2_B2.5_external_data_catalog.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_external_data_catalog.csv):
- **`VERIFIED_SOURCE` (`19` mục):** `EXT-01`, `EXT-02`, `EXT-03A`, `EXT-03B`, `EXT-04`–`EXT-09`, `EXT-10A`–`EXT-10D`, `EXT-17`, `EXT-18`, `EXT-19`, `EXT-20A`, `EXT-20B`. Toàn bộ `19/19` đều có URL/DOI công khai `https://`, ngày thu thập rõ ràng, và **không chứa `campaigns.csv` nội bộ**.
- **`NOT_YET_COLLECTED` (`6` mục):** `EXT-11`–`EXT-16` *(bổ sung `EXT-16` cho quy mô riêng ngành thời trang online VN cả năm 2024–2025 theo kênh)*.
- **`ASSUMPTION_TO_VERIFY` (`4` mục):** `ASM-01`–`ASM-04`.

---

## 2. YC1 – THỊ TRƯỜNG THỜI TRANG TRỰC TUYẾN VIỆT NAM & PHÂN RÃ KÊNH BÁN

### 2.1. Dữ liệu có nguồn xác thực (`EXT-04` đến `EXT-09`)
| Mã | Phạm vi & Kênh bán | Quy mô & Tăng trưởng xác thực | Tổ chức phát hành & URL | Thu thập / Mức độ URL |
|---|---|---|---|---|
| **EXT-04** | Toàn thị trường TMĐT B2C VN *(gồm Sàn + D2C + Social)* | **2024:** `> 25 tỷ USD` (`> +20%`, `~9%` tổng bán lẻ); **2025:** `~31 tỷ USD` (`+25,5%`, `~10%` tổng bán lẻ). | Bộ Công Thương – Cục TMĐT & KTS (iDEA): `https://idea.gov.vn` ; `https://moit.gov.vn` | `15/12/2026` (tái XN `16/12/2026`) / `PORTAL_REDIRECT_ONLY` |
| **EXT-05** | Toàn thị trường bán lẻ trực tuyến VN *(mô hình EBI)* | **2024 (`EBI 2025`):** `32 tỷ USD` (`+27%`); **2025 (`EBI 2026`):** `38,5 tỷ USD` (`+21%`). | VECOM: `https://vecom.vn/bao-cao-ebi` | `15/12/2026` (tái XN `16/12/2026`) / `EXACT_DEEP_LINK` |
| **EXT-06** | **Kênh Sàn TMĐT & Shoppertainment** *(4 sàn: Shopee, TikTok Shop, Lazada, Tiki; KHÔNG gồm D2C website)* | **2025:** `429,7 nghìn tỷ VNĐ` (`+34,75%` doanh số); `3,94 tỷ` sản phẩm (`+15,23%`); `~601.700` shop có đơn (`-7,43%`). | Metric.vn: `https://metric.vn` *(thông cáo công khai; PDF đầy đủ trả phí)* | `15/12/2026` (tái XN `16/12/2026`) / `PORTAL_REDIRECT_ONLY` |
| **EXT-07** | Bán lẻ hàng hóa & dịch vụ VN *(online + offline)* | **2024:** `6.391 nghìn tỷ VNĐ` (`+9,0%`); **2025:** `7.008,9 nghìn tỷ VNĐ` (`+9,2%` danh nghĩa / `+6,7%` thực); bán lẻ hàng hóa `5.335,1 nghìn tỷ` (`+8,0%`), riêng **hàng may mặc `+9,1%`**. | Cục/Tổng cục Thống kê (GSO): `https://www.gso.gov.vn` ; `https://vneconomy.vn` | `16/12/2026` / `PORTAL_REDIRECT_ONLY` |
| **EXT-08** | **Riêng ngành Thời trang chính hãng trên 3 sàn** *(Shopee, Lazada, Tiki; quần áo váy đầm; KHÔNG gồm TikTok Shop & D2C website)* | **H1/2025:** **`9.069 tỷ VNĐ`** (**`+21%` YoY**). | YouNet ECI (YouNet Group): `https://younetgroup.com` ; `https://youneteci.com` *(đã nâng cấp từ nguồn thứ cấp sang nguồn gốc)* | `15/12/2026` (nâng cấp `16/12/2026`) / `PORTAL_REDIRECT_ONLY` |
| **EXT-09** | So sánh mô hình kênh & chính sách đổi trả đối thủ VN *(tại `15/12/2026`)* | **Coolmate:** D2C website + sàn (`60` ngày bất kỳ lý do); **Routine:** Omnichannel + sàn (`30` ngày nguyên tem, đổi 1 lần, loại trừ giảm `>=30%`); **YODY:** Omnichannel + livestream sàn *(thời hạn cụ thể: chưa đủ bằng chứng trực tiếp)*. | `https://www.coolmate.me/page/dich-vu-60-ngay-doi-tra` ; `https://routine.vn` ; `https://yody.vn` | `15/12/2026` / `MIXED_DEEP_LINK_AND_PORTAL` |

### 2.2. Làm rõ cấu trúc 3 kênh bán & Giới hạn minh bạch (`EXT-16 = NOT_YET_COLLECTED`)
- **Phân biệt 3 kênh bán thời trang trực tuyến tại Việt Nam:**
  1. **Sàn TMĐT truyền thống (Shopee, Lazada, Tiki):** Có bằng chứng định lượng riêng cho thời trang chính hãng ở mức nửa năm (`EXT-08`: `9.069 tỷ VNĐ`, `+21%` H1/2025) và tổng 4 sàn cả năm 2025 (`EXT-06`: `429,7 nghìn tỷ VNĐ`).
  2. **Social Commerce / Shoppertainment (TikTok Shop, Livestream):** Là động lực tăng trưởng chính ghi nhận trong báo cáo Metric 2025 (`EXT-06`), nơi đối thủ như YODY đầu tư mạnh livestream, nhưng chưa có tách riêng doanh số ngành thời trang nam.
  3. **Website D2C riêng (như `coolmate.me` trong bộ dữ liệu `CM-GRW-DA-10`):** Không nằm trong phạm vi quét của Metric (`EXT-06`) hay YouNet ECI 3 sàn (`EXT-08`); chủ động dữ liệu khách hàng & biên lợi nhuận nhưng chịu chi phí thu hút lưu lượng quảng cáo trực tiếp (Facebook/TikTok/Google/KOL).
- **Minh bạch thiếu hụt (`EXT-16 = NOT_YET_COLLECTED`):** Hiện **chưa có báo cáo công khai miễn phí nào công bố quy mô & tăng trưởng riêng của ngành thời trang trực tuyến Việt Nam cho cả năm 2024 và cả năm 2025 phân rã theo 3 kênh (D2C website / Sàn TMĐT / Social Commerce)**. Tuân thủ nguyên tắc không suy rộng từ tổng thị trường TMĐT (`EXT-04`/`05`/`06`) hay nhân đôi số liệu `H1/2025` (`EXT-08`).
- **Minh bạch giới hạn URL:** Do công cụ tìm kiếm trong môi trường sandbox trả về liên kết chuyển hướng (grounding redirect) thay vì đường dẫn slug bài viết gốc đối với `EXT-04`, `EXT-06`, `EXT-07`, `EXT-08`, hệ thống ghi nhận đúng cổng/tên miền tổ chức phát hành chính thức (`url_granularity = PUBLISHER_PORTAL_REDIRECT_ONLY`) và **tuyệt đối không tự suy diễn slug URL chưa xác minh**.

---

## 3. YC2 – CHUẨN NGÀNH CHUYỂN ĐỔI VÀ TRẢ HÀNG (ĐÃ TÁCH ĐỘC LẬP 4 NGUỒN — TRẠNG THÁI `PARTIAL`)

Toàn bộ `EXT-10` đã được tách thành **4 dòng độc lập (`EXT-10A`–`EXT-10D`)**, phân tách rạch ròi **Benchmark Chuyển đổi (CVR) ngành Thời trang** (`EXT-10A`, `EXT-10B`) với **Benchmark Trả hàng Bán lẻ trực tuyến nói chung tại Hoa Kỳ** (`EXT-10C`, `EXT-10D`), **không tự suy ra cỡ mẫu** và **không trình bày số liệu động hiện tại như chuỗi lịch sử cố định `2024–2025`**:

| Mã | Loại benchmark | Tổ chức phát hành & URL đích | Thời điểm dữ liệu / Ngày thu thập | Phạm vi địa lý | Định nghĩa & Mẫu số | Tỷ lệ quan sát / công bố | Cỡ mẫu (theo công bố nguồn) |
|---|---|---|---|---|---|---|---|
| **EXT-10A** | **CHUYỂN ĐỔI (CVR) – THỜI TRANG** (*Fashion Clothing & Accessories*) | **IRP Commerce** — *Ecommerce Market Data Centre* (`https://www.irpcommerce.com/en/gb/ecommercemarketdata.htm`) | **Số liệu động** *(rolling/live monthly dashboard tại thời điểm truy cập `15/12/2026`; chưa có bản trích xuất lịch sử cố định `2024–2025`)* | Anh & Ireland (`UK/IE`) | **Session-based CVR:** `Transactions / Total Sessions × 100%` | **`1,29% – 1,89%`** *(dải động quan sát được tại thời điểm truy cập; không khẳng định là chuỗi lịch sử cố định từng tháng 2024–2025)* | Nhóm nhà bán lẻ TMĐT SMB UK/IE *(không công bố số cửa hàng chính xác — không tự suy ra)*. |
| **EXT-10B** | **CHUYỂN ĐỔI (CVR) – THỜI TRANG** (*Fashion, Accessories & Apparel*) | **Dynamic Yield (Mastercard)** — *Experience Index XP²* (`https://www.dynamicyield.com/` — `PORTAL_REDIRECT_ONLY`) | **Số liệu động** *(rolling 12-month live benchmark tổng hợp tại `15–16/12/2026`; chưa có chuỗi lịch sử cố định `2024–2025`)* | Toàn cầu (`Global`) | **Visitor/User-based CVR:** `Completed Purchases / Visitors × 100%` | **`~2,74% – 3,06%`** *(dải động 12 tháng trượt theo nguồn trích dẫn công khai; không khẳng định là chuỗi lịch sử cố định 2024–2025)* | Hàng trăm thương hiệu trung bình–lớn toàn cầu *(không tự suy con số chính xác từng kỳ)*. |
| **EXT-10C** | **TRẢ HÀNG – BÁN LẺ ONLINE NÓI CHUNG** *(KHÔNG phải riêng thời trang)* | **NRF & Happy Returns** — *Consumer Returns in the Retail Industry* (`https://nrf.com/research/consumer-returns-in-the-retail-industry`) | **Báo cáo lịch sử năm `2024`** *(xuất bản `12/2024`; thu thập `15/12/2026`, tái XN `16/12/2026`)* | Hoa Kỳ (`US`) | **Sales-dollar-based Return Rate:** `% tổng doanh số bị trả lại` | Tổng bán lẻ `16,9%` (\$890 tỷ); **Online toàn ngành `≈ 20%`** | Khảo sát bán lẻ Mỹ *(bản tóm tắt công khai không nêu số doanh nghiệp — không tự suy ra)*. |
| **EXT-10D** | **TRẢ HÀNG – BÁN LẺ ONLINE NÓI CHUNG** *(KHÔNG phải riêng thời trang)* | **NRF & Happy Returns** — *2025 Retail Returns Landscape* (`https://nrf.com/research/2025-retail-returns-landscape`) | **Báo cáo lịch sử năm `2025`** *(xuất bản `2025`; thu thập `15/12/2026`, tái XN `16/12/2026`)* | Hoa Kỳ (`US`) | **Sales-dollar-based Return Rate:** `% tổng doanh số bị trả lại` | Tổng bán lẻ `15,8%` (\$849,9 tỷ); **Online toàn ngành `19,3%`** | Khảo sát bán lẻ & người tiêu dùng Mỹ *(không tự suy cỡ mẫu)*. |

- **Lý do xếp `YC2 = PARTIAL` (minh bạch tuyệt đối):**
  1. **Chưa có nguồn xác thực cho tỷ lệ trả hàng riêng ngành thời trang** (`EXT-10C`/`EXT-10D` của NRF là chuẩn trả hàng **bán lẻ online nói chung tại Mỹ**, còn chuẩn trả hàng riêng ngành thời trang online/D2C Việt Nam giữ trạng thái `EXT-14 = NOT_YET_COLLECTED`).
  2. **Giới hạn thời điểm dữ liệu của IRP (`EXT-10A`) và Dynamic Yield XP² (`EXT-10B`):** Cả hai nguồn đều là **bảng số liệu động (rolling/live benchmark)** tại thời điểm truy cập `15–16/12/2026`, chưa truy xuất được bản lưu cố định (static archived dataset) chứng minh riêng cho từng tháng lịch sử `01/01/2024 – 31/12/2025`. Do đó không trình bày các khoảng `1,29%–1,89%` và `2,74%–3,06%` như số liệu lịch sử 2024–2025, và tuyệt đối không coi chuẩn quốc tế đại diện cho thị trường Việt Nam.

---

## 4. YC3 – TÀI LIỆU KỸ THUẬT MÔ HÌNH PHÂN BỔ, INCREMENTALITY & MMM (5 NGUỒN XÁC THỰC ĐỘC LẬP)

Đã đưa chính thức **5 nguồn kỹ thuật độc lập có DOI/URL đích chính thức (`EXT-17`, `EXT-18`, `EXT-19`, `EXT-20A`, `EXT-20B`)** vào bộ hồ sơ B2.5 (`BG2_B2.5_external_data_catalog.csv` & `INT-07`) — tách bạch hoàn toàn nghiên cứu nền tảng **Jin et al. (2017)** khỏi bộ tài liệu phần mềm **Google Meridian** (không gán Jin et al. là tác giả của Google Meridian):

| Mã | Tác giả / Tổ chức & Năm | DOI / URL đích chính thức (Thu thập) | Phương pháp cốt lõi | Giới hạn áp dụng | Vai trò hỗ trợ trực tiếp cho Q2 / Q4 / Q8 trong BG4–BG5 |
|---|---|---|---|---|---|
| **EXT-17** | **Gordon, Zettelmeyer, Bhargava & Chapsky (2019)** — *Marketing Science*, 38(2), 193–225 | `https://doi.org/10.1287/mksc.2018.1135` (`15/12/2026`, tái XN `16/12/2026`) | Đối chiếu 15 thí nghiệm thực địa ngẫu nhiên (RCT) tại Facebook với mô hình phân bổ/quan sát; định lượng thiên lệch chọn mẫu (*selection bias*). | Kết quả thực nghiệm trên Facebook Mỹ; không cung cấp hệ số hiệu chỉnh sẵn cho thị trường VN. | **Q2 (BG4):** Cơ sở lý thuyết bắt buộc tách **`Attributed Revenue` (Last-click / MTA)** khỏi **`Incremental Revenue`**, bác bỏ suy diễn tăng gấp đôi ngân sách Google Brand & Retargeting chỉ dựa trên ROAS cao (`ST-01`). |
| **EXT-18** | **Gordon, Moakler & Zettelmeyer (2023)** — *Marketing Science*, 42(4), 768–793 | `https://doi.org/10.1287/mksc.2022.1413` (`15/12/2026`) | Tổng hợp kiểm định **663 thí nghiệm quảng cáo (RCT)** để đánh giá độ sai lệch của các phương pháp đo phi thực nghiệm. | Không thể khôi phục hiệu ứng nhân quả hoàn hảo chỉ từ dữ liệu quan sát khi thiếu biến kiểm soát đầy đủ. | **Q2 & Q8 (BG4–BG5):** Cơ sở không cam kết doanh thu tăng thêm tuyệt đối khi mô phỏng tái phân bổ ngân sách ở Q8; bắt buộc trình bày khoảng bất định và đề xuất chạy Geo/Holdout test xác thực. |
| **EXT-19** | **Brodersen, Gallusser, Koehler, Remy & Scott (2015)** — *The Annals of Applied Statistics*, 9(1), 247–274 | `https://doi.org/10.1214/14-AOAS788` ; `https://arxiv.org/abs/1506.00356` (`15/12/2026`) | Mô hình chuỗi thời gian cấu trúc Bayes (**BSTS / CausalImpact**) ước lượng đường cơ sở phản thực hậu can thiệp kèm khoảng tin cậy Bayes. | Giả định chuỗi đối chứng không chịu tác động tràn và không có biến cố đồng thời chưa được kiểm soát. | **Q4 (BG4):** Khung phương pháp chính để đo tác động KOL/KOC sau ngày đăng video có độ trễ (`11–15` ngày) và bao gồm cả lưu lượng không gắn mã theo dõi, kết hợp biến kiểm soát ngày lễ/siêu sale từ lịch B2.5. |
| **EXT-20A** | **Jin, Y., Wang, Y., Sun, Y., Chan, D., & Koehler, J. (2017)** — Google Research | `https://research.google/pubs/bayesian-methods-for-media-mix-modeling-with-carryover-and-shape-effects/` (`16/12/2026`) | Nền tảng học thuật **Bayesian Media Mix Modeling** với hàm trễ (*Adstock / Carryover*) và hàm biến dạng lợi suất biên giảm dần (*Hill Shape / Saturation*). | Đòi hỏi biến thiên chi tiêu đủ lớn giữa các kênh và chọn prior hợp lý để nhận diện tham số. | **Q2 & Q8 (BG4–BG5):** Cơ sở toán học trực tiếp cho giả định hiệu quả biên giảm dần (*diminishing returns*) và hiệu ứng trễ khi xây dựng mô phỏng tái phân bổ ngân sách Q8 thay vì tuyến tính hóa ROAS. |
| **EXT-20B** | **Google LLC / Google Meridian Team (2024–2025)** — *Meridian Open-Source MMM Documentation* *(kế thừa hướng tiếp cận Bayesian MMM, KHÔNG gán tác giả Jin et al. 2017)* | `https://developers.google.com/meridian` ; `https://github.com/google/meridian` (`15/12/2026`, tái XN `16/12/2026`) | Tài liệu kỹ thuật & mã nguồn mở triển khai **Bayesian MMM** kế thừa carryover/shape, bổ sung hiệu chỉnh theo thí nghiệm (**GeoX calibration**) và kiểm tra tính nhận diện (*identifiability*). | Khi dữ liệu chỉ có 2 năm và chưa có thí nghiệm địa lý/holdout, độ bất định hậu nghiệm rộng. | **Q2 & Q8 (BG4–BG5):** Quy chuẩn thực hành kiểm tra khả năng nhận diện riêng từng kênh trước khi dùng response curve và xác định điều kiện tiên quyết để hiệu chỉnh mô hình bằng thực nghiệm. |

---

## 5. YC4 – LỊCH NGÀY ĐÔI, BLACK FRIDAY (LỊCH THAM CHIẾU HOA KỲ) & ĐỐI CHIẾU PYTHON VỚI `CP043–CP056`

Bảng [BG2_B2.5_vn_calendar_2024_2025.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_vn_calendar_2024_2025.csv) (`731` ngày duy nhất `2024-01-01..2025-12-31`, phủ `100%` `ad_daily_spend.csv`) đã **tách rạch ròi 3 trường độc lập** (không trộn `campaigns.csv` làm nguồn ngoài):
1. **Ngày đôi công khai (`double_day_flag` — `EXT-03B`):** `24` ngày (`01.01` đến `12.12` cho 2024 & 2025).
2. **Black Friday theo lịch tham chiếu Hoa Kỳ (`black_friday_flag` — `EXT-03A`, `https://www.timeanddate.com/holidays/us/black-friday`):** Đúng **`2` ngày** (`2024-11-29` và `2025-11-28` — Thứ Sáu ngay sau Lễ Tạ ơn Hoa Kỳ). **Lưu ý bắt buộc:** Đây là **ngày theo lịch tham chiếu Hoa Kỳ, KHÔNG mặc định là ngày khuyến mại thực tế tại Việt Nam**; việc giữ tách riêng cột `black_friday_flag` và `internal_supersale_campaign_flag` cho phép kiểm chứng độc lập xem doanh nghiệp nội bộ có thực sự tổ chức chiến dịch vào mốc này hay không.
3. **Chiến dịch siêu sale nội bộ (`internal_supersale_campaign_flag` — đối chiếu từ `campaigns.csv` `CP043–CP056`):** **`42` ngày** (`14` chiến dịch × `3` ngày).

### Kết quả đối chiếu độc lập bằng Python (Phân rã MECE toàn bộ `731` ngày)

| Trạng thái đối chiếu (`public_vs_internal_match_status`) | Số ngày | Chi tiết đối chiếu Python |
|---|---:|---|
| **`MATCHED_PUBLIC_AND_INTERNAL`** | **`14`** | Khớp `100%` `14/14` ngày kết thúc (ngày đỉnh) của `CP043–CP056`: gồm `12` ngày đôi (`03.03`, `06.06`, `09.09`, `10.10`, `11.11`, `12.12` × 2 năm) và `2` ngày Black Friday (`2024-11-29` = `CP048`, `2025-11-28` = `CP055`). |
| **`INTERNAL_PRE_SALE_WINDOW_ONLY`** | **`28`** | `2` ngày khởi động (pre-sale) liền trước mỗi ngày đỉnh của `14` chiến dịch `CP043–CP056`. |
| **`PUBLIC_SHOPPING_DAY_NO_INTERNAL_EMAIL`** | **`12`** | `12` ngày đôi công khai (`01.01`, `02.02`, `04.04`, `05.05`, `07.07`, `08.08` × 2 năm) không có chiến dịch Email riêng trong `campaigns.csv` (cần kiểm chứng biến động thực tế trên `orders` ở BG5 — `ASM-01`). |
| **`REGULAR_DAY`** | **`677`** | Các ngày thường còn lại (trong đó có `35` ngày lễ chính thức VN không trùng ngày đôi; `3` ngày lễ trùng ngày đôi `01.01.2024`, `01.01.2025`, `02.02.2025`). |
| **TỔNG CỘNG** | **`731`** | **`14 + 28 + 12 + 677 = 731` ngày duy nhất (`VERIFIED`)** |

- **Mô tả giao thoa lịch (thuần túy mô tả thời điểm — KHÔNG kết luận nhân quả):**
  - Cửa sổ 7 ngày của `22` chiến dịch KOL/KOC giao về mặt lịch ngày với: **`5` ngày** chiến dịch siêu sale nội bộ (`2024-11-10`, `2024-11-11`, `2024-12-10`, `2024-12-11`, `2024-12-12`), **`5` ngày** sự kiện mua sắm công khai, và **`8` ngày** nghỉ lễ chính thức VN.
  - Ngày lễ chính thức VN (`38` ngày) giao `0` ngày với siêu sale nội bộ (`Hol ∩ InternalSale = 0`) và `3` ngày với ngày đôi công khai (`2024-01-01`, `2025-01-01`, `2025-02-02`).
  - *Ghi chú phương pháp:* Các con số giao thoa trên chỉ là quan sát trùng lặp trên trục lịch ngày để làm biến kiểm soát trong BG4/BG5, không hàm ý bất kỳ kết luận nhân quả nào về doanh thu hay lưu lượng.

---

## 6. ĐÁNH GIÁ TRẠNG THÁI YC1–YC4 SAU FINAL EVIDENCE CHECK (`v1.1.1`)

| Yêu cầu | Trước (`v1.0` Audit) | Sau (`v1.1.1` Final Evidence Check) | Bằng chứng xác minh |
|---|---|---|---|
| **YC1** (Thị trường thời trang online) | `PARTIAL` | **`PARTIAL`** | Đã nâng cấp `EXT-08` lên nguồn gốc YouNet ECI (`9.069 tỷ VNĐ`, `+21%`, H1/2025, 3 sàn), tách rõ 3 kênh D2C / Sàn / Social Commerce, và bổ sung `EXT-16 = NOT_YET_COLLECTED` cho quy mô riêng thời trang online VN cả năm 2024–2025 (không suy rộng). Giữ `PARTIAL` do: (1) chưa có báo cáo công khai miễn phí riêng ngành thời trang online VN cả năm 2024–2025 theo kênh (`EXT-16`); (2) công cụ tìm kiếm chỉ trả redirect cho `EXT-04`, `EXT-06`, `EXT-07`, `EXT-08` (`PUBLISHER_PORTAL_REDIRECT_ONLY`). |
| **YC2** (Chuẩn ngành CVR & trả hàng) | `PARTIAL` | **`PARTIAL`** *(đã hạ từ `PASS` xuống `PARTIAL` theo kiểm chứng bằng chứng)* | Đã tách 4 nguồn độc lập (`EXT-10A` IRP & `EXT-10B` Dynamic Yield XP² là **benchmark chuyển đổi ngành thời trang**; `EXT-10C`/`EXT-10D` NRF là **benchmark trả hàng bán lẻ online nói chung tại Mỹ**), không tự suy cỡ mẫu. **Giữ `PARTIAL`** vì: (1) **chưa có nguồn công khai xác thực cho tỷ lệ trả hàng riêng ngành thời trang** (`EXT-14 = NOT_YET_COLLECTED`); (2) `EXT-10A` (`1,29%–1,89%`) và `EXT-10B` (`~2,74%–3,06%`) là **số liệu động tại thời điểm truy cập `15–16/12/2026`**, chưa chứng minh được chuỗi lịch sử cố định `2024–2025` (đã hiệu chỉnh `time_scope` để không trình bày như dữ liệu lịch sử). |
| **YC3** (Tài liệu kỹ thuật phân bổ) | **`FAIL`** | **`PASS`** | Đã có **5 tài liệu kỹ thuật độc lập (`EXT-17`, `EXT-18`, `EXT-19`, `EXT-20A`, `EXT-20B`)** với DOI/URL đích chính thức — bao gồm tách riêng **Jin et al. (2017)** (`https://research.google/pubs/bayesian-methods-for-media-mix-modeling-with-carryover-and-shape-effects/`) khỏi **Google Meridian Documentation** (`https://developers.google.com/meridian`), không gán nhầm tác giả và ánh xạ trực tiếp vào Q2, Q4, Q8 tại BG4–BG5. |
| **YC4** (Lịch siêu sale công khai & đối chiếu) | `PARTIAL` | **`PASS`** | Đã ghi rõ **Black Friday (`2024-11-29`, `2025-11-28`) là ngày theo lịch tham chiếu Hoa Kỳ** (KHÔNG mặc định là ngày khuyến mại thực tế tại VN), giữ tách biệt hoàn toàn `black_friday_flag`, `double_day_flag` và `internal_supersale_campaign_flag` (`CP043–CP056`), gỡ hoàn toàn `campaigns.csv` khỏi `VERIFIED_SOURCE`, đối chiếu Python `14 + 28 + 12 + 677 = 731` ngày và giữ giao thoa ở mức mô tả thuần túy. |

---

## 7. ĐÁNH GIÁ KHẢ NĂNG TÍCH HỢP (`INT-01`–`INT-07`) & KẾT LUẬN

Chi tiết 7 nhóm tích hợp tại [BG2_B2.5_integration_assessment.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_integration_assessment.csv):
- **`READY_FOR_JOIN` (`2` nhóm):** `INT-01` (38 ngày lễ VN) & `INT-02` (24 ngày đôi + 2 ngày Black Friday theo lịch tham chiếu Hoa Kỳ + 42 ngày chiến dịch nội bộ `CP043–CP056`) ghép cấp ngày `YYYY-MM-DD` sau khi BG3 chuẩn hóa `sessions.session_start` và xử lý biên `2` đơn `2026-01-01`.
- **`METHODOLOGY_REFERENCE_READY` (`1` nhóm):** `INT-07` (5 tài liệu kỹ thuật độc lập Attribution/Incrementality/BSTS/Bayesian MMM phục vụ trực tiếp BG4–BG5).
- **`CONTEXT_ONLY_NO_DIRECT_JOIN` (`2` nhóm):** `INT-03` (bối cảnh TMĐT & vĩ mô VN) & `INT-04` (đối thủ & 4 chuẩn ngành quốc tế tách độc lập, ghi rõ tính chất số liệu động của IRP/Dynamic Yield và phạm vi bán lẻ chung của NRF).
- **`BLOCKED_NOT_COLLECTED` (`2` nhóm):** `INT-05` (thời tiết vùng miền — thiếu cả dữ liệu thời tiết lẫn cột tỉnh/thành nội bộ) & `INT-06` (`EXT-12`–`EXT-16`: thời trang online VN cả năm 2024–2025 theo kênh, Google Trends, giá đối thủ, chuẩn D2C/trả hàng thời trang VN, CPI tháng).

---

**TRẠNG THÁI NGHIỆM THU B2.5 `v1.1.1`:** **`APPROVED` (HITL)**  
- **Người phê duyệt:** Người dùng (`USER`)  
- **Thời gian phê duyệt:** `16/12/2026 14:21 (UTC+7)`  
- **Nội dung phê duyệt:** Chấp nhận `YC1 = PARTIAL`, `YC2 = PARTIAL` theo đúng giới hạn bằng chứng đã công bố; chấp nhận `YC3 = PASS`, `YC4 = PASS`. Lưu `v1.1.1` làm phiên bản chính thức được phê duyệt; bảo toàn nguyên vẹn `v1.0_archive/`, bản Audit, B1–B2.4 và 10/10 CSV nguồn. Mở khóa cổng nhiệm vụ B2.6 (chưa chạy B2.6 hoặc BG3).
