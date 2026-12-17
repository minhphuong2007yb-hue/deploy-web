# BG5 – BÁO CÁO CHẨN ĐOÁN KINH DOANH TỔNG HỢP (`Q1–Q8`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Phạm vi dữ liệu:** `01/01/2024 – 31/12/2025` *(lọc `2` đơn `2026-01-01` ở tầng truy vấn)*  
**Nguồn dữ liệu & Kế thừa:** Working Dataset `data/cleaned/phase3_ckpt03/` (`BG3.2 = CONDITIONALLY_CLOSED`), `BG1 v1.1.2 APPROVED`, `BG2 APPROVED`, `BG4 v1.0 APPROVED` (`D_Advanced_Analytics/`).  
**Tuân thủ bắt buộc:** [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md); giữ nguyên **`KPI-08B = BLOCKED`**, **`KPI-21 = BLOCKED`**, **`KPI-08C = PROXY`**, **`KPI-20 = CONDITIONAL`**, và `orders.total_validated` chỉ là giá trị công thức (chưa xác minh thực thu cổng thanh toán/COD).

---

## Mục lục Cấu trúc Q1–Q8
- **Phần 1 (Q1):** Hiệu quả kinh doanh tổng thể (`2024–2025`, khu vực, nhóm khách hàng, Siêu sale vs Ngày thường) → [BG5_Q1_business_performance.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q1_business_performance.md)
- **Phần 2 (Q2):** Chẩn đoán phân bổ đa kênh & độ nhạy `33` ngày `spend_vnd NULL` → [BG5_Q2_channel_diagnostics.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q2_channel_diagnostics.md)
- **Phần 3 (Q3):** Kiểm định 7 phát biểu nghiệp vụ (`ST-01`–`ST-07`) → [BG5_Q3_hypothesis_testing.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q3_hypothesis_testing.md)
- **Phần 4 (Q4):** Chẩn đoán tác động KOL/KOC & hiệu ứng lan tỏa không gắn mã → [BG5_Q4_kol_impact_diagnostics.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q4_kol_impact_diagnostics.md)
- **Phần 5 (Q5):** Chẩn đoán phễu chuyển đổi & sự cố `mobile-3.2` → [BG5_Q5_funnel_diagnostics.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q5_funnel_diagnostics.md)
- **Phần 6 (Q6):** Chẩn đoán trả hàng 7 nhóm MECE & sự cố bảng size `v2` → [BG5_Q6_returns_diagnostics.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q6_returns_diagnostics.md)
- **Phần 7 (Q7):** Cohort khách mới, RPR/LTV 180 ngày & bunching ngưỡng `299.000 VNĐ` → [BG5_Q7_customer_cohort_diagnostics.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q7_customer_cohort_diagnostics.md)
- **Phần 8 (Q8):** Mô phỏng phân bổ lại ngân sách marketing có điều kiện → [BG5_Q8_budget_simulation.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/BG5_Q8_budget_simulation.md)

---

## Phần 1 – Q1: Hiệu quả Kinh doanh Tổng thể (`2024–2025`)

- **Bức tranh tăng trưởng (`Evidence`):** Trong hai năm `2024–2025`, Coolmate đạt **`1.973.412` phiên**, **`1.215.938` unique visitors**, **`61.919` đơn giao thành công** (`3.244` đơn Hủy), **`36.593.494.000 VNĐ`** doanh thu thuần (`KPI-05`) và **`1.835.367.000 VNĐ`** hoàn tiền (`KPI-07`). Năm 2025 vượt trội năm 2024 trên mọi chỉ số tăng trưởng: phiên `+25,75%` (`874.141 → 1.099.271`), đơn giao `+57,85%` (`24.014 → 37.905`), doanh thu thuần `+56,52%` (`14,27 tỷ → 22,33 tỷ VNĐ`, Mann-Whitney U $p = 2,73 \times 10^{-51}$) và `Session CVR` tăng `+0,7010` điểm % (`2,7472% → 3,4482%`, $z = 28,06, p < 0,0001$).
- **Cảnh báo rủi ro vận hành:** Giá trị hoàn tiền tăng **`+115,30%` YoY** (`582,09M → 1.253,27M VNĐ`), gấp đôi tốc độ tăng doanh thu thuần.
- **Khu vực & Khách hàng:** `TP.HCM` (`33,96%`) và `Hà Nội` (`30,18%`) đóng góp **`64,14%`** doanh thu thuần; Khách mới đóng góp **`59,87%`** (`21,91 tỷ VNĐ`), Khách quay lại **`40,13%`** (`14,68 tỷ VNĐ`). Doanh thu bình quân ngày Siêu sale đạt `91,60M VNĐ/ngày` (`1,96×` ngày thường `46,75M VNĐ/ngày`, $p = 1,19 \times 10^{-12}$). Mobile chiếm `73,30%` traffic nhưng CVR thấp hơn Desktop `-0,6462` pp (`2,9652%` vs `3,6114%`, $z = -23,03, p < 0,0001$).

---

## Phần 2 – Q2: Chẩn đoán Phân bổ Đa kênh

- **Chênh lệch Last-click vs Đa điểm chạm (`Evidence`):** Chuyển từ Last-click sang Position-based làm doanh thu phân bổ của `Google – từ khóa thương hiệu` giảm `-14,90%` (`ROAS 16,67× → 14,18×`) và `Tiếp thị lại` giảm `-16,03%` (`ROAS 10,69× → 8,98×`), trong khi trả lại `+28,31%..+29,09%` cho các kênh Prospecting (`Google – từ khóa chung` `9,18× → 11,85×`, `Facebook Ads` `2,24× → 2,88×`, `TikTok Ads` `2,22× → 2,84×`).
- **Thiên lệch Khách cũ (`STAT-02`):** Kiểm định Chi-square xác nhận tỷ trọng Khách cũ ở Brand Search (`66,17%`) và Tiếp thị lại (`60,07%`) vượt trội cực mạnh so với Prospecting ($\chi^2 = 16.847,16, p < 0,0001$, Cramér's $V = 0,6686$).
- **Độ nhạy `33` ngày `spend_vnd NULL`:** Tổng chi phí chính thức `4.549.501.000 VNĐ` vs độ nhạy CPC `4.578.574.620 VNĐ` (`+0,64%`), không đảo chiều thứ hạng kênh.

---

## Phần 3 – Q3: Tổng kết Kiểm định 7 Phát biểu (`ST-01`–`ST-07`)

- **5/6 phát biểu nghiệp vụ bị bác bỏ mạnh bằng bằng chứng định lượng:** `ST-01` (bác bỏ vế nhân đôi ngân sách), `ST-02` (bác bỏ nhận định KOL không hiệu quả), `ST-03` (bác bỏ nhận định `mobile-3.2` không ảnh hưởng chuyển đổi), `ST-04` (bác bỏ nhận định trả hàng chủ yếu do khách đổi ý), `ST-05` (bác bỏ nhận định Siêu sale tạo khách trung thành tốt nhất).
- **`ST-06` (Freeship `299.000đ`):** Xác nhận có hiện tượng tụ đám (bunching) ngay trên ngưỡng (`1,1301×`, $p = 8,59 \times 10^{-5}$), **nhưng không kết luận nhân quả đến xác suất mua hàng**.
- **`ST-07` (Định hướng Giám đốc):** Không kiểm định $H_0/H_1$; trả lời bằng thứ tự ưu tiên sửa lỗi trước (Bảng size `v2` & QA Mobile Checkout) kết hợp thí nghiệm tái phân bổ ngân sách ở Q8.

---

## Phần 4 – Q4: Chẩn đoán Tác động KOL/KOC (`KPI-20`)

- Dù `22` chiến dịch KOL (`692,70M VNĐ`) chỉ thu `588` đơn gắn mã (`329,89M VNĐ`, ROAS `0,48×`), trên **`16` chiến dịch KOL sạch** (tách `6` chiến dịch trùng Siêu sale `CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042`), Event Study phản thực ghi nhận **`+112,21M VNĐ`/đợt** (`95% CI: [+48,46M ; +175,96M]`), tổng **`+1.795,37M VNĐ`** trong `7` ngày (`69,0%` rơi vào kênh không gắn mã). Kiểm định Placebo đạt `-4,09M VNĐ`. Giới hạn: bán thực nghiệm (`KPI-20 = CONDITIONAL`), chưa phải Geo-RCT.

---

## Phần 5 – Q5: Chẩn đoán Phễu Chuyển đổi & Mobile Checkout

- Phiên bản **`mobile-3.2`** (`10/06–20/08/2025`) rơi rụng **`65,37%`** tại bước `begin_checkout → payment_submitted` (CVR bước chỉ còn **`34,63%`** so với **`54,10%`** của `mobile-3.1`, `-19,47 pp`, $z = -42,56, p < 0,0001$), và phục hồi lên `55,35%` ở `mobile-3.3`.
- Đã kiểm soát biến nhiễu bằng **DiD vs Desktop** (`-1,3221` pp trên `Session CVR` khi Desktop cùng kỳ tăng `3,68% → 4,10%`) và **CMH phân tầng theo kênh** ($\chi^2_{\text{CMH}} = 432,92, p < 0,0001$). Tách rõ Presence vs Strict Chronological (`CR-16`).

---

## Phần 6 – Q6: Chẩn đoán Trả hàng & Sự cố Bảng Size `v2`

- Trên `5.845` bản ghi phân loại bằng mô hình AI (Gold Standard `300` mẫu `150/150`, $\kappa = 0,9090$, Locked Eval Macro-F1 `1,0000` / `0,8571`): lỗi kích cỡ (`L1` `34,64%` + `L2` `11,65%`) chiếm **`46,29%`** (`50,63%` tiền hoàn = `929,14M VNĐ`); sản phẩm/mô tả (`L3` `17,25%` + `L4` `14,20%`) chiếm **`31,45%`**; khách đổi ý (`L6`) chỉ chiếm **`14,80%`**.
- Theo hợp đồng `CR-05`, **Quần jean** có `KPI-08C` Proxy = **`11,80%`** (gấp `2,4×–2,9×` các danh mục khác), chiếm `30,57%` tổng tiền hoàn (`561,12M VNĐ`). Sau cập nhật bảng size `v2` (`15/03/2025`), tỷ lệ bản ghi trả do size trên `CM027–CM030` vọt từ **`1,63%`** lên **`23,86%`** (`+22,24 pp`, $z = 25,38, p < 0,0001$, $h = 0,7649$), trong khi nhóm `v1` (`CM031–CM032`) ổn định (`1,32% → 1,15%`). `KPI-08B` giữ **`BLOCKED`**.

---

## Phần 7 – Q7: Cohort Khách mới, LTV 180 Ngày & Ngưỡng Freeship `299k`

- Trên `27.006` khách đủ `180` ngày (`10.246` censored): khách mới Siêu sale có `RPR 180d` thấp hơn `-9,16` pp (`19,61%` vs `28,77%`, $z = -12,14, p < 0,0001$) và `Net Revenue LTV 180d` thấp hơn `-149,6k VNĐ` (`669.045đ` vs `818.612đ`, Bootstrap 95% CI: `[-165,8k ; -132,3k]`, $p < 10^{-55}$). Kết quả giữ vững ở chuẩn `240-day observation proxy` (`24.205` khách) và **Kaplan-Meier Log-Rank trên toàn bộ `37.252` khách** ($\chi^2 = 307,40, p < 0,0001$).
- Quanh ngưỡng freeship `299.000đ` (`subtotal - discount`), xuất hiện tụ đám mô tả (`2.024` đơn `[299k,319k)` vs `1.791` đơn `[279k,299k)`, tỷ số `1,1301×`, $p = 8,59 \times 10^{-5}$), kèm tỷ lệ đơn hoàn tiền nhỉnh hơn (`7,30%` vs `6,20%`); không suy luận nhân quả.

---

## Phần 8 – Q8: Mô phỏng Phân bổ Ngân sách Có Điều kiện

- Với ngân sách quý cố định `568,69M VNĐ` và hàm phản hồi lõm (hiệu quả biên giảm dần, Monte Carlo `2.000` lần):
  - Dưới giả định chiết khấu khách cũ (**Chế độ A – Incrementality-Adjusted**): kịch bản `S1` (`-20%` Brand/Retarg → `+50%` Generic, `+30%` KOL, `+20%` FB/TikTok) ước tính **`+61,15M VNĐ/quý` (`+3,01%`, P10–P90: `+47,10M..+75,22M`)**, `S2` (`-25%`) đạt **`+82,60M VNĐ/quý` (`+4,06%`)**, còn `S3` (nhân đôi Brand/Retarg theo `ST-01`) **giảm `-50,37M VNĐ/quý` (`-2,48%`)**.
  - Đối chứng **Chế độ B (Naive Attributed)** cho thấy nếu không trừ thiên lệch khách cũ, mô hình sẽ dự báo ngược `S3 = +263,36M` (`+8,36%`). Điều này khẳng định Q8 chỉ là mô phỏng có điều kiện, bắt buộc kiểm nghiệm thực địa bằng **Geo-lift / Holdout** trước khi dịch chuyển ngân sách lớn.
