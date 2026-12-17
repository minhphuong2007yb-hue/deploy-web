# BÁO CÁO LÀM GIÀU DỮ LIỆU BÊN NGOÀI (TASK B2.5 – EXTERNAL DATA ENRICHMENT)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Khám phá, Tích hợp và Làm giàu Dữ liệu (`BG2`)  
**Nhiệm vụ:** B2.5 – External Data Enrichment (Xác định, phân loại nguồn dữ liệu ngoài và đánh giá khả năng tích hợp)  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026`  
**Phạm vi đối chiếu nội bộ:** `01/01/2024 – 31/12/2025` (`731` ngày = `366` ngày năm nhuận 2024 + `365` ngày năm 2025)  
**Script kiểm chứng:** [B2.5_external_data_enrichment.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.5_external_data_enrichment.py) (`0,07 giây`, `0` lỗi; không đọc lại CSV lớn)  
**Execution Log:** [B2.5_execution_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.5_execution_log.txt)  
**Trạng thái hiện tại:** **`READY_FOR_HUMAN_REVIEW`** *(Không tự ghi `APPROVED`; chưa triển khai B2.6 hay BG3)*

---

## 1. TỔNG QUAN VÀ NGUYÊN TẮC THỰC HIỆN

Nhiệm vụ **B2.5** tổng hợp, chuẩn hóa danh mục các yếu tố dữ liệu bên ngoài (mùa vụ, ngày lễ, chiến dịch mua sắm/siêu sale, thị trường TMĐT & kinh tế vĩ mô Việt Nam, đối thủ và chuẩn ngành quốc tế) phục vụ phân tích Q1–Q8, đồng thời đánh giá chặt chẽ khả năng tích hợp theo cấp **ngày / tháng / năm** với dữ liệu nội bộ Coolmate.

- **Tận dụng kết quả BG1/BG2, không đọc lại CSV lớn:** Kế thừa dữ liệu thị trường đã kiểm định từ [BG1_market_research_v1.1.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/A_Planning/v1.1/BG1_market_research_v1.1.md) (truy cập `15/12/2026`), bổ sung xác minh lịch nghỉ lễ chính thức 2024–2025 (Bộ LĐ-TB&XH) và số liệu bán lẻ vĩ mô GSO (truy cập `16/12/2026`), đối chiếu chỉ đọc với các bảng nhẹ nội bộ (`campaigns.csv` 56 dòng, `ad_daily_spend.csv` 3.677 dòng, `products.csv` 64 dòng) và tóm tắt BG2 (`B1`, `B2.3`, `B2.4`).
- **Phân loại minh bạch 3 nhóm (`19` mục trong [BG2_B2.5_external_data_catalog.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_external_data_catalog.csv)):**
  - **`VERIFIED_SOURCE` (`10` mục — `EXT-01` đến `EXT-10`):** Dữ liệu có nguồn công khai xác thực, đủ tổ chức phát hành, URL, ngày xuất bản, ngày thu thập, phạm vi và độ tin cậy.
  - **`NOT_YET_COLLECTED` (`5` mục — `EXT-11` đến `EXT-15`):** Dữ liệu hữu ích nhưng chưa thu thập được chuỗi số liệu thực tế; tuyệt đối không tự bịa số liệu thay thế.
  - **`ASSUMPTION_TO_VERIFY` (`4` mục — `ASM-01` đến `ASM-04`):** Các giả định về bối cảnh bên ngoài cần kiểm chứng bằng dữ liệu nội bộ ở BG4/BG5 hoặc xác nhận nghiệp vụ.

---

## 2. DANH MỤC DỮ LIỆU BÊN NGOÀI THEO 3 PHÂN NHÓM

### 2.1. Nhóm 1 – Dữ liệu có nguồn xác thực (`VERIFIED_SOURCE` — 10 mục)

| Mã | Lĩnh vực | Nội dung & Số liệu xác thực | Tổ chức phát hành & URL | Xuất bản / Thu thập | Phạm vi & Độ hạt | Độ tin cậy |
|---|---|---|---|---|---|---|
| **EXT-01** | Ngày lễ VN 2024 | `18` ngày nghỉ lễ/Tết chính thức 2024: Tết DL (`01/01`), Tết Giáp Thìn (`08–14/02`, 7 ngày), Giỗ Tổ (`18/04`), 30/4–1/5 (`27/04–01/05`, 5 ngày), Quốc khánh (`31/08–03/09`, 4 ngày). | Bộ LĐ-TB&XH (TB `5015/TB-LĐTBXH`, `1570/TB-BLĐTBXH`), BLLĐ 2019 (`https://thuvienphapluat.vn`) | `22/11/2023`, `12/04/2024` / `16/12/2026` | VN, `2024` / **Ngày** | **High** |
| **EXT-02** | Ngày lễ VN 2025 | `20` ngày nghỉ lễ/Tết chính thức 2025: Tết DL (`01/01`), Tết Ất Tỵ (`25/01–02/02`, 9 ngày), Giỗ Tổ (`07/04`), 30/4–1/5 (`30/04–04/05`, 5 ngày), Quốc khánh (`30/08–02/09`, 4 ngày). | Bộ LĐ-TB&XH (TB `6150/TB-BLĐTBXH`), BLLĐ 2019 (`https://thuvienphapluat.vn`, `https://luatvietnam.vn`) | `03/12/2024` / `16/12/2026` | VN, `2025` / **Ngày** | **High** |
| **EXT-03** | Siêu sale & Ngày đôi | `14` đợt siêu sale nội bộ khớp lịch ngày đôi TMĐT & Black Friday: `03.03`, `06.06`, `09.09`, `10.10`, `11.11`, Black Friday (`29/11/2024`, `28/11/2025`), `12.12` (`42` ngày = `21` ngày/năm). | Đối chiếu `campaigns.csv` (`CP043–CP056`) với lịch ngày đôi TMĐT & Black Friday | `2024–2025` / `16/12/2026` | Coolmate / VN, `2024–2025` / **Ngày** | **High** |
| **EXT-04** | TMĐT VN (MOIT) | Quy mô B2C toàn thị trường VN: **2024 > 25 tỷ USD (`> +20%`)**; **2025 ~ 31 tỷ USD (`+25,5%`)**. | Bộ Công Thương – Cục TMĐT & KTS (iDEA) (`https://moit.gov.vn`) | `2024–2025` / `15/12/2026` | VN toàn B2C, `2024–2025` / **Năm** | **High** |
| **EXT-05** | TMĐT VN (VECOM) | Quy mô bán lẻ trực tuyến VN: **2024 = 32 tỷ USD (`+27%`)**; **2025 = 38,5 tỷ USD (`+21%`)**. | VECOM – Báo cáo `EBI 2025` (số liệu 2024) & `EBI 2026` (số liệu 2025) (`https://vecom.vn/bao-cao-ebi`) | `2025 & 2026` / `15/12/2026` | VN (mô hình EBI), `2024–2025` / **Năm** | **High** |
| **EXT-06** | 4 sàn TMĐT VN | Doanh số 4 sàn lớn (Shopee, TikTok Shop, Lazada, Tiki) năm **2025 = 429,7 nghìn tỷ VNĐ** (`+34,75%` doanh số, `+15,23%` sản lượng). *(Không gồm website D2C).* | Metric (`https://metric.vn`) | Đầu `2026` / `15/12/2026` | VN – 4 sàn, `2025` / **Năm** | **Medium** |
| **EXT-07** | Bán lẻ vĩ mô VN (GSO) | Tổng mức bán lẻ hàng hóa & dịch vụ tiêu dùng: **2024 = 6.391 nghìn tỷ VNĐ (`+9,0%`)**; **2025 = 7.008,9 nghìn tỷ VNĐ (`+9,2%` danh nghĩa / `+6,7%` thực; riêng hàng may mặc `+9,1%`)**. | Cục/Tổng cục Thống kê (GSO) qua báo chí kinh tế (`https://thoibaotaichinhvietnam.vn`, `https://vneconomy.vn`, `https://congthuong.vn`) | `01/2025 & 01/2026` / `16/12/2026` | VN (online + offline), `2024–2025` / **Năm** | **High** |
| **EXT-08** | Thời trang TMĐT VN | Thời trang chính hãng trên sàn TMĐT VN **H1/2025 > 9.000 tỷ VNĐ (`+21%` YoY)**. | YouNet ECI qua báo chí kinh tế (`https://doanhnhanvn.vn`) | `2025` / `15/12/2026` | VN – sàn TMĐT, `H1/2025` / **Nửa năm** | **Medium** |
| **EXT-09** | Đối thủ & Chính sách | Chính sách công bố tại `15/12/2026`: Coolmate (`60` ngày bất kỳ lý do), Routine (`30` ngày nguyên tem, đổi 1 lần, không áp dụng giảm `>=30%`), YODY (đổi trả online/cửa hàng & thử đồ — *số ngày chưa đủ bằng chứng trực tiếp*). | Coolmate (`coolmate.me`), Routine (`routine.vn`), YODY (`yody.vn`) | Hiện hành / `15/12/2026` | VN, tại `15/12/2026` / **Ngữ cảnh** | **Medium** |
| **EXT-10** | Chuẩn ngành Quốc tế | **IRP Commerce** Fashion CVR `1,29%–1,89%` (UK/IE, *session-based*); **Dynamic Yield XP²** `2,81%–3,06%` (Global, *user-based*); **NRF** US Online Return Rate `~20%` (2024) & `19,3%` (2025, *sales-dollar-based*). | IRP (`irpcommerce.com`), Dynamic Yield (`dynamicyield.com`), NRF (`nrf.com`) | `2024–2025` / `15/12/2026` | Quốc tế (UK/US/Global), `2024–2025` / **Ngữ cảnh** | **High** |

### 2.2. Nhóm 2 – Dữ liệu chưa thu thập được (`NOT_YET_COLLECTED` — 5 mục)

1. **`EXT-11` (Thời tiết thực đo theo ngày Bắc–Nam 2024–2025):** Nhiệt độ/lượng mưa Hà Nội – TP.HCM chưa thu thập; quan trọng hơn, dữ liệu nội bộ (`orders.csv`, `customers.csv`) **không có trường tỉnh/thành giao hàng**, nên kể cả khi có dữ liệu thời tiết vùng miền cũng không thể ghép đúng khu vực khách hàng.
2. **`EXT-12` (Google Trends lịch sử 2024–2025):** Chuỗi tìm kiếm tuần/ngày cho từ khóa `"Coolmate"` và danh mục sản phẩm chưa được xuất thành file chuỗi thời gian; là biến kiểm soát hữu ích cho Q2 (Google Brand) và Q4 (KOL lift).
3. **`EXT-13` (Lịch khuyến mãi & giá bán đối thủ theo ngày 2024–2025):** Không có dữ liệu lịch sử theo ngày của YODY/Routine/Owen → cần ghi nhận là biến gây nhiễu không quan sát được (*unobserved competitor confounding*).
4. **`EXT-14` (Chuẩn ngành CPM/CPC theo tháng & CVR/Return Rate D2C thời trang nam VN):** Không tồn tại nguồn công khai chuẩn hóa phương pháp cho D2C Việt Nam → dùng đường cơ sở nội bộ Coolmate 2024–2025, không tự tạo chuẩn ngành giả định.
5. **`EXT-15` (Chuỗi CPI may mặc & tổng mức bán lẻ GSO cấp 24 tháng 01/2024–12/2025):** Mới xác minh tổng hợp cấp năm (`EXT-07`), chưa số hóa đủ 24 điểm dữ liệu tháng.

### 2.3. Nhóm 3 – Giả định cần kiểm chứng (`ASSUMPTION_TO_VERIFY` — 4 mục)

1. **`ASM-01`:** Giả định `14` chiến dịch Email (`CP043–CP056`, `42` ngày) bao phủ toàn bộ đợt siêu sale của Coolmate trong 2024–2025 — cần kiểm tra xem các ngày đôi khác (`01.01`, `02.02`, `04.04`, `05.05`, `07.07`, `08.08`) có đột biến `discount`/`sessions` hay không tại BG5.
2. **`ASM-02`:** Giả định mùa lịch (`vn_calendar_season_ref`: Xuân/Hè/Thu/Đông) phản ánh chu kỳ tiêu thụ của 9 danh mục sản phẩm — cần kiểm chứng bằng dữ liệu `order_items` theo tháng (cảnh báo khác biệt khí hậu miền Bắc vs miền Nam).
3. **`ASM-03`:** Giả định chính sách đổi trả công bố ngày `15/12/2026` (Coolmate 60 ngày, Routine 30 ngày) áp dụng nhất quán xuyên suốt `2024–2025` — cần xác nhận nghiệp vụ về lịch sử chính sách.
4. **`ASM-04`:** Giả định lịch nghỉ lễ khu vực nhà nước (Thông báo `5015`, `1570`, `6150`) đại diện cho thời điểm gián đoạn mua sắm/giao vận thực tế — thực tế hãng vận chuyển thường ngừng lấy hàng sớm hơn 2–3 ngày trước Tết.

---

## 3. KIỂM CHỨNG BẢNG LỊCH THAM CHIẾU 731 NGÀY (`2024–2025`) VỚI DỮ LIỆU NỘI BỘ

Bảng lịch [BG2_B2.5_vn_calendar_2024_2025.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_vn_calendar_2024_2025.csv) đã được xây dựng và kiểm chứng bằng Python (`assert` 100% khớp, `0` lỗi):

- **Độ phủ ngày tuyệt đối:** `731` ngày (`366` ngày năm 2024 + `365` ngày năm 2025), khớp **`100%` (`731/731`)** tập ngày duy nhất trong `ad_daily_spend.csv`.
- **Ngày lễ chính thức Việt Nam:** Tổng **`38` ngày** (`18` ngày năm 2024 + `20` ngày năm 2025). Đáng chú ý, **Tết Nguyên đán dịch chuyển hoàn toàn từ Tháng 2/2024 (`08–14/02/2024`) sang cuối Tháng 1/2025 (`25/01–02/02/2025`)**, là yếu tố bắt buộc phải kiểm soát khi so sánh YoY Tháng 1 và Tháng 2 giữa 2024 và 2025 tại Q1.
- **Lịch siêu sale nội bộ (`CP043–CP056`):** Tổng **`42` ngày** (`21` ngày năm 2024 + `21` ngày năm 2025), khớp `100%` `14` chiến dịch Email; **`0` ngày** trùng với ngày lễ chính thức VN (`Hol ∩ Sale = 0`).
- **Phát hiện chồng lấn lịch quan trọng cho Q4 (KOL/KOC):** Cửa sổ 7 ngày của `22` chiến dịch KOL/KOC có **`5` ngày trùng trực tiếp với ngày Siêu sale nội bộ (`KOL ∩ Sale = 5`)** và **`8` ngày trùng với Ngày lễ chính thức VN (`KOL ∩ Hol = 8`)** (ví dụ `CP022` `12–18/02/2024` rơi đúng Tết Giáp Thìn; `CP036–CP037` `26/04–07/05/2025` rơi đúng kỳ nghỉ 30/4–01/5). Nếu không ghép bảng lịch `BG2_B2.5_vn_calendar_2024_2025.csv` để kiểm soát đồng thời trong mô hình BSTS/Baseline tại Q4, hiệu ứng KOL/KOC sẽ bị nhiễu nặng bởi Siêu sale và Ngày lễ.

---

## 4. ĐÁNH GIÁ KHẢ NĂNG TÍCH HỢP THEO NGÀY / THÁNG / NĂM & NGUY CƠ SAI LỆCH

Chi tiết trích xuất từ [BG2_B2.5_integration_assessment.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_integration_assessment.csv):

| Mã tích hợp | Dữ liệu bên ngoài | Độ hạt ghép (Grain) | Bảng nội bộ đích & Khóa ghép | Trạng thái tích hợp | Giới hạn & Nguy cơ sai lệch chính |
|---|---|---|---|---|---|
| **INT-01** | Lịch nghỉ lễ VN 2024–2025 (`EXT-01`, `EXT-02`) | **Ngày (`YYYY-MM-DD`)** | `ad_daily_spend.date`, `DATE(sessions.session_start)`, `DATE(orders.order_ts)`, `returns.return_date` | **`READY_FOR_JOIN`** | Dịch chuyển Tết giữa Tháng 2/2024 & Tháng 1/2025; `2` đơn & `5` events ngày `2026-01-01` nằm ngoài phạm vi `731` ngày; cần chuẩn hóa `237.120` dòng `DD/MM/YYYY HH:MM` của `sessions` ở BG3 trước khi ghép. |
| **INT-02** | Lịch 14 đợt siêu sale (`42` ngày) & cờ ngày đôi (`EXT-03`, `ASM-01`) | **Ngày (`YYYY-MM-DD`)** | `sessions`, `orders`, `ad_daily_spend`, `campaigns` | **`READY_FOR_JOIN`** | Hiệu ứng kéo cầu trước/sau siêu sale (*pull-forward*), thiên lệch chọn mẫu khách siêu sale (`Q7`), `14` Email campaigns thiếu `ad_daily_spend`, và `5` ngày chồng lấn với chiến dịch KOL (`Q4`). |
| **INT-03** | Tăng trưởng TMĐT VN & Bán lẻ GSO (`EXT-04`–`EXT-07`) | **Năm (`YYYY`)** | Tổng hợp năm từ `orders` (`Đã giao`) & `sessions` | **`CONTEXT_ONLY_NO_DIRECT_JOIN`** | Sai lệch độ hạt (`Năm` vs `Ngày`); khác biệt phạm vi (toàn B2C / 4 sàn vs D2C thời trang nam). **Không được** nội suy xuống cấp tháng/ngày hoặc tính thị phần trực tiếp. |
| **INT-04** | Ngành thời trang, Đối thủ & Chuẩn quốc tế (`EXT-08`–`EXT-10`, `ASM-03`) | **Kỳ tham chiếu (Non-joinable)** | Đối chiếu sau tính `KPI-03`, `KPI-08A`, `Q6` | **`CONTEXT_ONLY_NO_DIRECT_JOIN`** | Nguy cơ sai lệch nghiêm trọng nếu so nhầm mẫu số (*Session CVR* vs *User CVR* vs *% Sales-dollar Return*), nhầm thị trường (UK/US vs VN) hoặc đồng nhất chính sách `15/12/2026` với `2024–2025`. |
| **INT-05** | Thời tiết thực đo Bắc–Nam (`EXT-11`, `ASM-02`) | **Ngày × Khu vực** | `orders`, `order_items`, `products` | **`BLOCKED_NOT_COLLECTED`** | Chưa có dữ liệu thời tiết **VÀ dữ liệu nội bộ thiếu cột tỉnh/thành** → ghép thời tiết vùng vào tổng quốc gia sẽ gây sai lệch sinh thái (*ecological fallacy*). |
| **INT-06** | Google Trends, Giá/KM đối thủ, CPC/CPM VN, CPI tháng (`EXT-12`–`EXT-15`) | **Ngày / Tuần / Tháng** | `ad_daily_spend`, `sessions`, `orders` | **`BLOCKED_NOT_COLLECTED`** | Thiếu chuỗi dữ liệu thực; tạo thành biến gây nhiễu không quan sát được cho Q1, Q2, Q4, Q8 — phải công bố minh bạch trong mục giới hạn thay vì tự ước lượng. |

---

## 5. KẾT LUẬN VÀ CÁC ĐIỂM CẦN CON NGƯỜI XÁC MINH

1. **Khả năng làm giàu sẵn sàng ngay (`READY_FOR_JOIN`):** Bảng lịch `731 ngày` (`BG2_B2.5_vn_calendar_2024_2025.csv`) phủ `100%` giai đoạn dự án (`38` ngày lễ VN chính thức + `42` ngày siêu sale nội bộ) sẵn sàng ghép ở cấp ngày `YYYY-MM-DD` sau khi BG3 chuẩn hóa định dạng ngày của `sessions.csv` và xử lý biên `2` đơn `01/01/2026`.
2. **Dữ liệu bối cảnh không ghép dòng (`CONTEXT_ONLY`):** Toàn bộ số liệu MOIT, VECOM (`EBI 2025`/`2026`), Metric, GSO, YouNet ECI, đối thủ và benchmark quốc tế (IRP, Dynamic Yield, NRF) chỉ sử dụng để đặt ngữ cảnh diễn giải cho Q1/Q6/BG9 với đầy đủ nguồn, năm và mẫu số.
3. **Các quyết định cần Con người xác nhận trước khi phê duyệt B2.5:**
   - Xác nhận phạm vi **chấp nhận không thu thập thêm** nhóm `NOT_YET_COLLECTED` (`EXT-11`–`EXT-15`: thời tiết, giá đối thủ, CPC/CPM VN) hay có nhu cầu Con người cung cấp bổ sung file CSV Google Trends (`EXT-12`) / CPI theo tháng (`EXT-15`) để nâng độ chính xác cho Q1 & Q4.
   - Xác nhận danh sách `14` đợt siêu sale (`CP043–CP056`) là ranh giới chính thức phân nhóm siêu sale cho Q1/Q7 (hay cần bổ sung thêm các đợt khuyến mãi khác ngoài `campaigns.csv` nếu có).
   - Xác nhận quy tắc kiểm soát `5` ngày KOL trùng Siêu sale và `8` ngày KOL trùng Ngày lễ khi triển khai Q4 tại BG4/BG5.

---

**TRẠNG THÁI NGHIỆM THU B2.5:** **`READY_FOR_HUMAN_REVIEW`**  
*(Toàn bộ 10 tệp CSV gốc và các sản phẩm B1–B2.4 còn nguyên vẹn; không tự ghi `APPROVED`; chưa triển khai B2.6 hoặc BG3).*
