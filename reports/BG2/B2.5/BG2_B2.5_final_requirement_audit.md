# B2.5 – FINAL REQUIREMENT AUDIT (KIỂM ĐỊNH ĐỘC LẬP THEO MỤC 6.3 ĐỀ BÀI GỐC)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Data Discovery (`BG2` / `B2.5 – External Data Enrichment`)  
**Ngày kiểm định:** `16/12/2026`  
**Phạm vi kiểm định:** Chỉ rà soát 4 tệp B2.5 hiện có tại `reports/BG2/B2.5/` (không đọc lại 10 CSV gốc lớn, không thu thập dữ liệu mới, không ghi đè sản phẩm cũ):
1. [BG2_B2.5_external_data_enrichment_report.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_external_data_enrichment_report.md)
2. [BG2_B2.5_external_data_catalog.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_external_data_catalog.csv)
3. [BG2_B2.5_integration_assessment.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_integration_assessment.csv)
4. [BG2_B2.5_vn_calendar_2024_2025.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_vn_calendar_2024_2025.csv)

**Trạng thái hiện tại:** **`READY_FOR_HUMAN_REVIEW`** *(Có 1 hạng mục `FAIL` và 3 hạng mục `PARTIAL` cần Con người quyết định bổ sung trước khi phê duyệt B2.5; không tự `APPROVED`, chưa chạy B2.6 hoặc BG3).*

---

## 1. BẢNG TỔNG HỢP KẾT QUẢ KIỂM ĐỊNH 4 YÊU CẦU BẮT BUỘC

| STT | Yêu cầu bắt buộc (Mục 6.3 đề bài gốc) | Kết quả | Tệp & Dòng bằng chứng chính | Tóm tắt thiếu sót chính |
|---:|---|---|---|---|
| **1** | **Thị trường thời trang trực tuyến:** quy mô, tăng trưởng, kênh bán và nguồn | **`PARTIAL`** | `BG2_B2.5_external_data_catalog.csv` (L5–L9: `EXT-04`–`EXT-08`); `BG2_B2.5_external_data_enrichment_report.md` (L35–L39) | Mới có 1 số liệu riêng ngành thời trang online (`EXT-08`: chỉ `H1/2025` trên sàn TMĐT, nguồn thứ cấp `doanhnhanvn.vn`); thiếu quy mô/tăng trưởng riêng ngành thời trang online cho cả năm `2024` & `2025`, thiếu phân rã theo kênh bán (D2C website vs sàn vs Social Commerce); URL `EXT-04`–`EXT-08` mới ghi tên miền gốc, chưa có link đích tới báo cáo/bài viết. |
| **2** | **Chuẩn ngành chuyển đổi và trả hàng:** tỷ lệ, mẫu số, phạm vi địa lý, thời gian và nguồn | **`PARTIAL`** | `BG2_B2.5_external_data_catalog.csv` (L11: `EXT-10`, L15: `EXT-14`); `BG2_B2.5_integration_assessment.csv` (L5: `INT-04`); `BG2_B2.5_external_data_enrichment_report.md` (L41, L48, L80) | Đã có tỷ lệ, mẫu số (`session-based`, `user-based`, `sales-dollar-based`), phạm vi địa lý, năm `2024–2025`, ngày thu thập `15/12/2026` và cảnh báo không dùng chuẩn quốc tế đại diện cho VN. Tuy nhiên: (a) gộp 3 nguồn IRP/Dynamic Yield/NRF vào 1 dòng `EXT-10` nên thiếu URL đích cụ thể của Dynamic Yield XP² & báo cáo NRF 2024 và thiếu cỡ mẫu trực tiếp trong B2.5; (b) NRF là tỷ lệ trả hàng toàn ngành bán lẻ online Mỹ, chưa có chuẩn trả hàng riêng ngành thời trang xác minh được nguồn gốc. |
| **3** | **Mô hình phân bổ:** có ít nhất 2 nguồn tài liệu kỹ thuật đáng tin cậy | **`FAIL`** | Toàn bộ 4 tệp trong `reports/BG2/B2.5/` (`0` dòng đề cập tài liệu kỹ thuật Attribution/Incrementality/MMM) | **Không có bất kỳ tài liệu kỹ thuật nào về mô hình phân bổ trong hồ sơ B2.5 (`0/2` nguồn).** Dù Hạng mục A (`BG1_market_research_v1.1.md`, L90–L98) đã có 4 tài liệu DOI/URL, theo quy tắc không dùng sản phẩm hạng mục A thay thế nghiệm thu hạng mục B, B2.5 hiện đang **thiếu hoàn toàn** yêu cầu này. |
| **4** | **Lịch siêu sale:** ngày đôi & Black Friday `2024–2025`, đối chiếu với dữ liệu nội bộ | **`PARTIAL`** | `BG2_B2.5_vn_calendar_2024_2025.csv` (L1, L335, L699; `24` ngày đôi & `42` ngày nội bộ); `BG2_B2.5_external_data_catalog.csv` (L4: `EXT-03`, L17: `ASM-01`); `BG2_B2.5_integration_assessment.csv` (L3: `INT-02`) | Đã có đủ `24` ngày đôi (`general_double_day_flag`) và đối chiếu `14` chiến dịch nội bộ `CP043–CP056` (`42` ngày). Tuy nhiên: (a) **chưa có cột độc lập cho Black Friday công khai (`2024-11-29`, `2025-11-28`)** trong `BG2_B2.5_vn_calendar_2024_2025.csv` — hiện 2 ngày này chỉ gắn cờ qua chiến dịch nội bộ `CP048`/`CP055`; (b) `EXT-03` ghi `url = Internal: campaigns.csv` trong nhóm nguồn ngoài `VERIFIED_SOURCE`, làm lẫn nguồn công khai với dữ liệu nội bộ; (c) đối chiếu nội bộ mới ở mức lịch `campaigns.csv`, chưa đối chiếu biến động đơn hàng/doanh thu thực tế (để ở `ASM-01`). |

---

## 2. KIỂM ĐỊNH CHI TIẾT TỪNG YÊU CẦU VÀ CHẤT LƯỢNG NGUỒN

### 2.1. Yêu cầu 1 – Thị trường thời trang trực tuyến (`PARTIAL`)
- **Bằng chứng truy xuất được:**
  - `BG2_B2.5_external_data_catalog.csv` L5 (`EXT-04`, Bộ Công Thương): TMĐT B2C VN `>25 tỷ USD (>+20%)` năm 2024; `~31 tỷ USD (+25,5%)` năm 2025; thu thập `15/12/2026`.
  - `BG2_B2.5_external_data_catalog.csv` L6 (`EXT-05`, VECOM `EBI 2025`/`2026`): `32 tỷ USD (+27%)` năm 2024; `38,5 tỷ USD (+21%)` năm 2025; thu thập `15/12/2026`.
  - `BG2_B2.5_external_data_catalog.csv` L7 (`EXT-06`, Metric): 4 sàn TMĐT 2025 `429,7 nghìn tỷ VNĐ` (`+34,75%` doanh số, `+15,23%` sản lượng); thu thập `15/12/2026`.
  - `BG2_B2.5_external_data_catalog.csv` L8 (`EXT-07`, GSO): tổng mức bán lẻ 2024 `6.391 nghìn tỷ VNĐ (+9,0%)`; 2025 `7.008,9 nghìn tỷ VNĐ (+9,2%`; hàng may mặc `+9,1%`); thu thập `16/12/2026`.
  - `BG2_B2.5_external_data_catalog.csv` L9 (`EXT-08`, YouNet ECI qua `doanhnhanvn.vn`): thời trang chính hãng trên sàn TMĐT VN `H1/2025 > 9.000 tỷ VNĐ (+21% YoY)`; thu thập `15/12/2026`.
- **Kiểm tra chuẩn nguồn (URL, ngày thu thập, đơn vị đo, phạm vi):**
  - **Đạt:** Có đủ ngày thu thập (`15/12/2026`, `16/12/2026`), đơn vị đo rõ (`tỷ USD`, `nghìn tỷ VNĐ`, `% YoY`), phạm vi phân tách rõ (toàn B2C vs 4 sàn vs online+offline).
  - **Thiếu sót:** (1) Số liệu **chuyên ngành thời trang trực tuyến** quá mỏng (chỉ 1 điểm `H1/2025` trên sàn ở `EXT-08`, không có cả năm 2024/2025 và không có phân tích cơ cấu **kênh bán** thời trang trực tuyến như D2C website / Sàn TMĐT / Social Commerce); (2) Toàn bộ URL ở `EXT-04`–`EXT-08` chỉ dừng ở tên miền gốc (`https://moit.gov.vn`, `https://metric.vn`, `https://doanhnhanvn.vn`...), chưa có URL bài viết/báo cáo cụ thể để kiểm chứng trực tiếp từng con số.

### 2.2. Yêu cầu 2 – Chuẩn ngành chuyển đổi và trả hàng (`PARTIAL`)
- **Bằng chứng truy xuất được:**
  - `BG2_B2.5_external_data_catalog.csv` L11 (`EXT-10`): IRP Commerce Fashion CVR `1,29%–1,89%` (`UK/IE`, `session-based`, `2024–2025`, `https://www.irpcommerce.com/en/gb/ecommercemarketdata.htm`); Dynamic Yield XP² `2,81%–3,06%` (`Global`, `user-based`, `2024–2025`, `https://www.dynamicyield.com/`); NRF US Online Return Rate `~20%` (2024) & `19,3%` (2025, `US`, `sales-dollar-based`, `https://nrf.com/research/2025-retail-returns-landscape`). Ngày thu thập: `15/12/2026`.
  - `BG2_B2.5_external_data_catalog.csv` L15 (`EXT-14`): ghi rõ chuẩn CVR/Return Rate D2C thời trang nam VN ở trạng thái `NOT_YET_COLLECTED` (không tự bịa số liệu).
  - `BG2_B2.5_integration_assessment.csv` L5 (`INT-04`) & báo cáo L41, L80: cảnh báo rõ **không coi chuẩn quốc tế là chuẩn đại diện cho thị trường Việt Nam** và không so nhầm mẫu số.
- **Thiếu sót:**
  1. Cả 3 nguồn chuẩn ngành bị dồn vào 1 dòng `EXT-10` trong `BG2_B2.5_external_data_catalog.csv`, khiến thiếu URL cụ thể của trang báo cáo **NRF 2024** (`consumer-returns-in-the-retail-industry`), URL trang đích của **Dynamic Yield XP²** (hiện chỉ ghi trang chủ `https://www.dynamicyield.com/`), và thiếu cột/thông tin **cỡ mẫu** trực tiếp trong file B2.5.
  2. Tỷ lệ trả hàng `~20%` (2024) và `19,3%` (2025) của NRF là **toàn ngành bán lẻ online Hoa Kỳ**, chưa phải tỷ lệ trả hàng riêng ngành thời trang online (và đã minh bạch không tự tạo con số khi thiếu nguồn gốc xác minh).

### 2.3. Yêu cầu 3 – Mô hình phân bổ (`FAIL`)
- **Bằng chứng kiểm tra:** Quét toàn bộ 4 tệp tại `reports/BG2/B2.5/` cho thấy:
  - `BG2_B2.5_external_data_catalog.csv` (L1–L20): **0 dòng** về tài liệu kỹ thuật Marketing Attribution / Multi-Touch Attribution / Incrementality / MMM.
  - `BG2_B2.5_external_data_enrichment_report.md` (L1–L98): chỉ nhắc ngắn gọn tên phương pháp `BSTS/Baseline` ở L67 (phần chồng lấn KOL), **không trích dẫn bất kỳ nguồn tài liệu kỹ thuật nào**.
- **Kết luận:** **`FAIL` (`0 / 2` nguồn kỹ thuật trong bộ tệp B2.5)**. Lưu ý không tự lấy `BG1_market_research_v1.1.md` (Hạng mục A) để chấm đạt cho B2.5; cần bổ sung chính thức tối thiểu 2 (khuyến nghị đủ 4) nguồn kỹ thuật có DOI/URL xác thực (Gordon et al. 2019, Gordon et al. 2023, Brodersen et al. 2015, Jin et al. 2017 / Google Meridian) vào `BG2_B2.5_external_data_catalog.csv`, `BG2_B2.5_integration_assessment.csv` và `BG2_B2.5_external_data_enrichment_report.md` trong bản hiệu chỉnh B2.5 `v1.1`.

### 2.4. Yêu cầu 4 – Lịch siêu sale (`PARTIAL`)
- **Bằng chứng truy xuất được:**
  - `BG2_B2.5_vn_calendar_2024_2025.csv` (`731` dòng):
    - Cột `general_double_day_flag`: gắn cờ đủ `24` ngày đôi công khai (`01.01` đến `12.12` cho cả năm `2024` và `2025`).
    - Cột `internal_supersale_campaign_flag` / `internal_supersale_campaign_id`: gắn cờ đủ `42` ngày thuộc `14` chiến dịch Email nội bộ `CP043–CP056` (`21` ngày/năm), trong đó có `2024-11-29` (`CP048`, dòng `335`) và `2025-11-28` (`CP055`, dòng `699`).
  - `BG2_B2.5_external_data_enrichment_report.md` L66–L67: ghi nhận `Hol ∩ Sale = 0`, `KOL ∩ Sale = 5`, `KOL ∩ Hol = 8`.
- **Thiếu sót và rủi ro lập luận cần chỉnh sửa:**
  1. **Thiếu cột Black Friday công khai độc lập:** Trên `BG2_B2.5_vn_calendar_2024_2025.csv`, tại dòng `335` (`2024-11-29`) và dòng `699` (`2025-11-28`), `general_double_day_flag = 0` và chỉ có `internal_supersale_campaign_flag = 1`. Việc thiếu cột `public_black_friday_flag` (hoặc `public_shopping_event_flag`) dẫn đến **Black Friday công khai không tách khỏi lịch chiến dịch nội bộ** — vi phạm nguyên tắc không coi lịch siêu sale nội bộ là thay thế cho lịch ngày đôi/Black Friday công khai.
  2. **Lẫn nguồn ngoài và nguồn nội bộ tại `EXT-03`:** `BG2_B2.5_external_data_catalog.csv` L4 (`EXT-03`) xếp lịch chiến dịch nội bộ vào nhóm `VERIFIED_SOURCE` của dữ liệu bên ngoài với `url = Internal: campaigns.csv (CP043–CP056)`. Cần tách rõ: (a) nguồn lịch ngày đôi & Black Friday công khai (thứ Sáu sau Lễ Tạ ơn Mỹ — ngày `29/11/2024` và `28/11/2025`, kèm nguồn tham chiếu công khai) là dữ liệu ngoài; và (b) `CP043–CP056` là cột đối chiếu nội bộ.
  3. **Kiểm soát diễn giải nhân quả (L67 báo cáo):** Câu ở L67 *"Nếu không ghép bảng lịch... hiệu ứng KOL/KOC sẽ bị nhiễu nặng bởi Siêu sale và Ngày lễ"* là cảnh báo biến gây nhiễu (confounding) hợp lý, nhưng cần giữ chặt ranh giới: sự trùng khớp ngày (`KOL ∩ Sale = 5`, `KOL ∩ Hol = 8`) mới chỉ là **chồng lấn thời điểm quan sát được**, tuyệt đối không suy diễn thành kết luận nhân quả về mức tăng/giảm doanh số khi chưa kiểm định định lượng ở BG4/BG5.

---

## 3. TỔNG HỢP CÁC THIẾU SÓT CẦN BỔ SUNG ĐỂ ĐẠT CHUẨN MỤC 6.3

Để B2.5 đạt `PASS` cả 4/4 yêu cầu trước khi Con người phê duyệt, cần thực hiện 5 hạng mục bổ sung ở bản `B2.5 v1.1` (sau khi Con người xác nhận):

1. **[Bắt buộc – khắc phục `FAIL` Yêu cầu 3]:** Bổ sung tối thiểu 2 (khuyến nghị đủ 4) nguồn tài liệu kỹ thuật về **Mô hình phân bổ (Attribution & Incrementality / MMM)** có DOI/URL đích xác thực, ngày xuất bản, ngày thu thập và ứng dụng vào Q2/Q4/Q8 vào chính `BG2_B2.5_external_data_catalog.csv` và `BG2_B2.5_external_data_enrichment_report.md`.
2. **[Khắc phục `PARTIAL` Yêu cầu 4]:** Thêm cột công khai độc lập (`public_black_friday_flag` / `public_shopping_event_name`) vào `BG2_B2.5_vn_calendar_2024_2025.csv` cho ngày đôi (`24` ngày) và Black Friday (`2024-11-29`, `2025-11-28`), đồng thời tách `EXT-03` thành nguồn lịch công khai độc lập đối chiếu với `campaigns.csv` nội bộ (không để `url = Internal: campaigns.csv` làm nguồn bên ngoài).
3. **[Khắc phục `PARTIAL` Yêu cầu 2]:** Tách dòng gộp `EXT-10` thành 3 dòng độc lập (IRP Commerce, Dynamic Yield XP², NRF 2024 & 2025) kèm đầy đủ URL đích cụ thể, cỡ mẫu và ghi chú rõ NRF là tỷ lệ trả hàng toàn ngành bán lẻ online Mỹ (không đại diện cho thị trường Việt Nam).
4. **[Khắc phục `PARTIAL` Yêu cầu 1]:** Cập nhật URL bài viết/báo cáo cụ thể (thay vì tên miền gốc) cho `EXT-04`–`EXT-08`; bổ sung nguồn công khai chính thống (nếu tìm được) về quy mô/tăng trưởng & kênh bán riêng của **thị trường thời trang trực tuyến Việt Nam 2024–2025**, hoặc ghi rõ giới hạn `NOT_YET_COLLECTED` cho phần chưa có báo cáo công khai mà không tự tạo số liệu.
5. **[Kiểm soát diễn giải]:** Giữ nguyên cam kết không suy diễn nhân quả từ chồng lấn ngày lễ/KOL/siêu sale (`5` và `8` ngày) và bảo toàn 100% 4 tệp B2.5 `v1.0` gốc trước khi tạo bản `v1.1`.

---

**TRẠNG THÁI CUỐI B2.5:** **`READY_FOR_HUMAN_REVIEW`** *(Có 1 `FAIL` & 3 `PARTIAL` đã chỉ rõ để Con người xem xét và chỉ đạo bổ sung bản `v1.1`; không tự ghi `APPROVED`, không chạy B2.6 hoặc BG3).*
