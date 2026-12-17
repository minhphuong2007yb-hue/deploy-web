# BG5 – Q7: CHẨN ĐOÁN COHORT KHÁCH MỚI, LTV 180 NGÀY & NGƯỠNG FREESHIP `299.000 VNĐ` (`ST-05`, `ST-06`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Script:** [bg5_run_diagnostics.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_run_diagnostics.py)  
**Biểu đồ:** [bg5_q7_freeship_bunching.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/charts/bg5_q7_freeship_bunching.png)  
**Mức độ chắc chắn:** **Cao về chênh lệch chất lượng cohort Siêu sale vs Ngày thường (`ST-05`); Chỉ mang tính mô tả phi nhân quả về tụ đám quanh `299.000đ` (`ST-06`).**

---

## 1. Kết luận Chính (Executive Verdict)

1. **Bác bỏ mạnh `ST-05` (*"Siêu sale là cách tốt nhất để có khách hàng trung thành"*):**
   - Thống nhất cohort theo đơn giao thành công đầu tiên trong `2024–2025` (`37.252` khách; loại `1.117` khách không có đơn giao gồm `1.116` hủy + `1` đơn `01/01/2026`).
   - **Trên `27.006` khách đủ `180` ngày (`T0 <= 04/07/2025`; `10.246` khách gắn cờ `censored`):**
     - `RPR 180d` (`KPI-14`): Khách mới **Siêu sale = `19,61%`** so với **Ngày thường = `28,77%`** (**`-9,16` điểm %**, $z = -12,14, p < 0,0001$, 95% CI: `[-10,51 ; -7,81]` pp, Cohen's $h = -0,2147$).
     - `Net Revenue LTV 180d` (`KPI-15`): Siêu sale = **`669.045 VNĐ`** so với Ngày thường = **`818.612 VNĐ`** (chênh lệch trung bình **`-149.568 VNĐ`/khách**, Mann-Whitney U $p = 5,31 \times 10^{-56}$, Bootstrap 95% CI: **`[-165.764 ; -132.332]` VNĐ**).
   - **Chuẩn `240-day observation proxy` (`24.205` khách đủ `T0 <= 05/05/2025`; `13.047` censored, dùng `order_ts` thay `delivery_date`):** Siêu sale = **`679.456 VNĐ`** vs Ngày thường = **`822.236 VNĐ`** (xu hướng nhất quán hoàn toàn).
   - **Phân tích sống còn Kaplan-Meier & Log-Rank trên toàn bộ `37.252` khách (bao gồm cả `10.246` khách `censored` H2/2025):** **$\chi^2_{\text{Log-Rank}} = 307,40, p < 0,0001$**, xác nhận tốc độ mua lại của khách mới Siêu sale thấp hơn rõ rệt ngay cả khi đưa toàn bộ cohort H2/2025 vào phân tích kiểm soát cắt cụt phải.
2. **Kiểm định Tụ đám (Bunching) quanh Ngưỡng Freeship `299.000 VNĐ` (`ST-06` – PHI NHÂN QUẢ):**
   - Trên biến chuẩn `freeship_eligible_value = subtotal - discount` (`KPI-16`): số đơn trong bin ngay trên ngưỡng `[299k, 319k)` đạt **`2.024` đơn**, vượt **`+13,01%`** so với bin ngay dưới ngưỡng `[279k, 299k)` (`1.791` đơn; Binomial $p = 8,59 \times 10^{-5}$, Excess Mass Ratio = **`1,1301×`**).
   - **Cảnh báo tỷ lệ hoàn hàng:** Tỷ lệ đơn có phát sinh hoàn tiền ở vùng ngay trên ngưỡng `[299k, 350k)` là **`7,30%`**, cao hơn vùng ngay dưới ngưỡng `[250k, 299k)` (`6,20%`), gợi ý khả năng một phần khách mua thêm món nhỏ để đạt freeship rồi trả bớt (cần kiểm chứng thêm, chưa phải nhân quả).

---

## 2. Giới hạn & Đề xuất

- **Giới hạn bắt buộc:** (1) `KPI-15` là **Net Revenue LTV**, không phải Profit LTV (`KPI-21 = BLOCKED` do thiếu COGS); (2) Không có `delivery_date` nên `order_ts` chỉ là mốc thay thế cho `240-day observation proxy`; (3) **Tuyệt đối không kết luận tác động nhân quả của ngưỡng `299.000đ` lên xác suất chuyển đổi (conversion probability) từ kết quả bunching** vì giai đoạn 2024–2025 chỉ có một ngưỡng duy nhất.
- **Đề xuất:** (1) Tách rõ mục tiêu Siêu sale là **tăng trưởng doanh thu ngắn hạn / xả tồn**, không dùng làm chỉ tiêu thu hút khách trung thành giá trị cao; thiết kế chuỗi CRM/Email kích hoạt đơn thứ 2 trong 30–60 ngày riêng cho cohort Siêu sale; (2) Nếu muốn tối ưu ngưỡng freeship, triển khai A/B test có kiểm soát (`299k` vs `349k`) và đo Net Retained Margin thay vì chỉ nhìn AOV.
