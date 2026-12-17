# BG5 – Q1: PHÂN TÍCH HIỆU QUẢ KINH DOANH TỔNG THỂ (`2024–2025`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Phạm vi:** `01/01/2024 – 31/12/2025` *(lọc `2` đơn `2026-01-01` ở tầng truy vấn)*  
**Script kiểm chứng:** [bg5_run_diagnostics.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_run_diagnostics.py) | **Biểu đồ:** [bg5_q1_monthly_trend.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/charts/bg5_q1_monthly_trend.png)  
**Mức độ chắc chắn:** **Cao (Bằng chứng mô tả & kiểm định thống kê trực tiếp)** — lưu ý `orders.total_validated` là giá trị tính toán công thức, chưa xác minh thực thu cổng thanh toán/COD; `KPI-21` (POAS) giữ **`BLOCKED`**.

---

## 1. Kết luận Chính (Executive Verdict)

1. **Tăng trưởng mạnh năm 2025 so với 2024 (`H0a` bị bác bỏ, $p < 0,0001$):** Phiên truy cập tăng **`+25,75%`** (`874.141 → 1.099.271`), đơn giao thành công tăng **`+57,85%`** (`24.014 → 37.905`), doanh thu thuần (`KPI-05`) tăng **`+56,52%`** (`14,27 tỷ → 22,33 tỷ VNĐ`) trong khi chi phí quảng cáo (`KPI-09`) chỉ tăng **`+7,24%`** (`2,20 tỷ → 2,35 tỷ VNĐ`). `Session CVR` tăng **`+0,7010` điểm %** (`2,7472% → 3,4482%`, $z = 28,06$, $p < 0,0001$, 95% CI: `[+0,6527 ; +0,7494]` pp, Cohen's $h = 0,0405$).
2. **Động lực Siêu sale (`H0b` bị bác bỏ, $p < 0,0001$):** Doanh thu thuần bình quân ngày Siêu sale đạt **`91,60 triệu VNĐ/ngày`**, gấp **`1,96×`** ngày thường (`46,75 triệu VNĐ/ngày`, Mann-Whitney U $p = 1,19 \times 10^{-12}$); `Session CVR` ngày Siêu sale cao hơn **`+0,4469` điểm %** (`3,5248%` vs `3,0778%`, $z = 12,26$, $p < 0,0001$).
3. **Khoảng cách thiết bị Mobile vs Desktop (`H0c` bị bác bỏ, $p < 0,0001$):** Mobile chiếm **`73,30%`** tổng lưu lượng (`1.446.601` phiên) nhưng `Session CVR` thấp hơn Desktop **`-0,6462` điểm %** (`2,9652%` vs `3,6114%`, $z = -23,03$, $p < 0,0001$, 95% CI: `[-0,7037 ; -0,5887]` pp).

---

## 2. Bằng chứng Định lượng Theo Năm, Khu vực & Nhóm Khách hàng (`Evidence`)

### 2.1. Đối chiếu Năm 2024 vs. 2025 ([bg5_q1_yearly_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv))

| Chỉ tiêu | Năm 2024 | Năm 2025 | Biến động YoY |
|---|---:|---:|---:|
| Phiên truy cập (`KPI-01`) | `874.141` | `1.099.271` | `+25,75%` |
| Đơn giao thành công (`KPI-04`) | `24.014` | `37.905` | `+57,85%` |
| Session CVR (`KPI-03`) | `2,7472%` | `3,4482%` | `+0,7010 pp` ($p < 0,0001$) |
| Doanh thu thuần (`KPI-05`) | `14.265.355.000 VNĐ` | `22.328.139.000 VNĐ` | `+56,52%` ($p < 10^{-50}$) |
| Giá trị hoàn tiền (`KPI-07`) | `582.094.000 VNĐ` | `1.253.273.000 VNĐ` | **`+115,30%`** *(cảnh báo!)* |
| Chi phí QC chính thức (`KPI-09`) | `2.195.244.000 VNĐ` | `2.354.257.000 VNĐ` | `+7,24%` *(33 ngày `NULL` giữ nguyên)* |

### 2.2. Cơ cấu Khu vực (`customers.city`) & Nhóm Khách hàng

- **Khu vực dẫn đầu ([bg5_q1_city_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/statistical_tests/bg5_q1_city_summary.csv)):** `TP.HCM` (`33,96%` Net Rev = `12,43 tỷ VNĐ`, `21.083` đơn) và `Hà Nội` (`30,18%` = `11,05 tỷ VNĐ`, `18.736` đơn) chiếm **`64,14%`** tổng doanh thu thuần; tiếp theo là `Tỉnh khác` (`21,64%`), `Đà Nẵng` (`6,08%`) và `Hải Phòng` (`4,11%`). AOV đồng đều giữa các khu vực (`~619k–626k VNĐ`).
- **Khách mới vs Khách cũ:** **Khách mới** đóng góp **`59,87%`** doanh thu thuần (`21,91 tỷ VNĐ`, `37.252` đơn, AOV `616.925đ`); **Khách quay lại** đóng góp **`40,13%`** (`14,68 tỷ VNĐ`, `24.667` đơn, AOV `626.228đ`).

---

## 3. Suy luận (`Inference`), Giới hạn & Đề xuất

- **Điểm cảnh báo cốt lõi:** Dù doanh thu thuần 2025 tăng `+56,52%`, **giá trị hoàn tiền tăng `+115,30%`** (gấp đôi tốc độ tăng doanh thu, dù tháng 11–12/2025 còn bị cắt cụt phải 60 ngày). Nguyên nhân trực tiếp gắn với sự cố bảng size `v2` (Q6) và quy mô trả hàng tăng nhanh hơn doanh thu.
- **Giới hạn:** Thiếu lịch sử 2023 (left-censoring đầu 2024 làm tỷ trọng Khách mới đầu 2024 cao giả tạo); thiếu COGS (`KPI-21 = BLOCKED`) và chi phí `14` chiến dịch Email.
- **Đề xuất:** (1) Tập trung tối ưu trải nghiệm Mobile (chiếm `73,3%` traffic nhưng CVR thấp hơn Desktop `-0,65` pp); (2) Kiểm soát khẩn tốc độ tăng hoàn tiền (`+115,3%` YoY) trước khi mở rộng thêm chi tiêu tìm khách mới.
