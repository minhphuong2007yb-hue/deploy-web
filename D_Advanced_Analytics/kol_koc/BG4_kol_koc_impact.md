# BG4 – BÁO CÁO ĐÁNH GIÁ TÁC ĐỘNG KOL/KOC (`KPI-20`, `Q4`, `ST-02`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục D – Advanced Analytics (`BG4`) | **Script:** [bg4_02_kol_koc.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/scripts/bg4_02_kol_koc.py)  
**Dữ liệu:** `22` chiến dịch KOL/KOC (`CP021`–`CP042`), `731` ngày `vn_calendar_2024_2025` & `orders.parquet` (đã lọc `2024–2025`).

---

## 1. Tóm tắt Kết quả Đo lường Trực tiếp (Tagged) vs. Bán thực nghiệm (`KPI-20`)

| Chỉ tiêu | Giá trị thực đo | Ghi chú / Phạm vi |
|---|---:|---|
| **Tổng số chiến dịch KOL/KOC (`CP021–CP042`)** | `22` | `16` chiến dịch **sạch** (không trùng Siêu sale); `6` chiến dịch **trùng Siêu sale** (`CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042`) |
| **Tổng chi phí KOL (`ad_daily_spend`)** | `692.700.000 VNĐ` | Đầy đủ dữ liệu chi phí (`0` ngày `NULL`) |
| **Phiên gắn mã KOL (`tagged_sessions`)** | `20.044` phiên | Trung bình `~911` phiên/chiến dịch |
| **Đơn giao gắn mã KOL (`tagged_orders`)** | `588` đơn | Doanh thu thuần gắn mã: **`329.886.000 VNĐ`** (`Tagged ROAS = 0,48×`) |
| **`KPI-20` (16 KOL sạch – Mean 7d Incremental Net Rev)** | **`+112.210.710 VNĐ`** / đợt | **95% CI: `[+48.459.357 ; +175.962.063]` VNĐ** (độ tin cậy thống kê dương rõ rệt) |
| **`KPI-20` (16 KOL sạch – Tổng 7d Incremental Net Rev)** | **`+1.795.371.362 VNĐ`** | Trong đó **`+1.238.658.210 VNĐ` (`69,0%`)** đến từ lưu lượng **không gắn mã** (`Direct`, `Organic`, `Google Brand`) |
| **Kiểm định Placebo (16 ngày thường ngẫu nhiên)** | **`-4.092.245 VNĐ`** / 7 ngày | Gần `0`, xác nhận mô hình đường cơ sở phản thực không bị thiên lệch dương |

*(Số liệu từng chiến dịch & độ trễ $t_{-7}..t_{+14}$ lưu tại [BG4_kol_koc_campaign_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv) và [BG4_kol_koc_lag_profile.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/BG4_kol_koc_lag_profile.csv)).*

---

## 2. Biểu đồ Độ trễ & Kết luận (`ST-02`)

- Biểu đồ độ trễ $t_{-7}..t_{+14}$: [bg4_kol_lag_profile.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/charts/bg4_kol_lag_profile.png)

**Kết luận & Giới hạn:**
1. **Bác bỏ `ST-02` (*"KOL không hiệu quả"*):** Nếu chỉ nhìn `588` đơn gắn mã (`329,89 triệu VNĐ`, ROAS `0,48×`), KOL có vẻ lỗ nặng. Tuy nhiên, phân tích Event Study có kiểm soát thứ trong tuần, mùa vụ, Siêu sale và chi tiêu quảng cáo các kênh khác trên **`16` đợt KOL sạch** cho thấy mức tăng ròng dương có ý nghĩa thống kê **`+112,21 triệu VNĐ`/đợt** (`95% CI > 0`), với **`69,0%`** phần tăng thêm rơi vào kênh **không gắn mã theo dõi** trong cửa sổ trễ sau đăng bài.
2. **Giới hạn phương pháp:** Đây là ước lượng bán thực nghiệm (Quasi-Experimental Counterfactual OLS) trên chuỗi thời gian, không phải thí nghiệm ngẫu nhiên Geo-RCT; các đợt `CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042` bị tách khỏi ước lượng sạch do chồng lấn Siêu sale.
