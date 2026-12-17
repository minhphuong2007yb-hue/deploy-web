# BG4 – BÁO CÁO PHÂN TÍCH PHÂN BỔ ĐA KÊNH & ĐỘ NHẠY CHI PHÍ (`ATTRIBUTION REPORT`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục D – Advanced Analytics (`BG4`) | **Phạm vi:** `01/01/2024 – 31/12/2025` *(lọc `2` đơn `2026-01-01` ở tầng truy vấn)*  
**Dữ liệu nguồn:** `data/cleaned/phase3_ckpt03/` | **Script:** [bg4_01_attribution.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/scripts/bg4_01_attribution.py)  
**Lưu ý bắt buộc:** Doanh thu phân bổ tính trên `orders.total_validated - refund_amount` (giá trị công thức đã kiểm định `145` đơn 10×, **không phải** số tiền thực thu đã xác minh từ cổng thanh toán/COD). `KPI-21` (POAS) giữ nguyên **`BLOCKED`**.

---

## 1. Bảng Phân bổ Doanh thu Thuần & ROAS (`30d` Lookback — `KPI-09`, `KPI-10`, `KPI-11`, `KPI-19`)

| Kênh (`traffic_channel_normalized`) | Last-click Net Rev (VNĐ) | Linear Net Rev (VNĐ) | Position-based Net Rev (VNĐ) | Ad Spend Chính thức (`NULL` giữ nguyên) | Ad Spend Độ nhạy (`33` ngày `NULL`) | Last-click Net ROAS *(Official / Sens)* | Position-based Net ROAS *(Official / Sens)* | Order CPA Last-click (VNĐ) | New Cust CAC Last-click (VNĐ) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Google – từ khóa thương hiệu** | `5.592.741.000` | `4.772.287.527` | `4.759.271.536` | `335.548.000` | `336.967.507` | `16,67×` / `16,60×` | `14,18×` / `14,12×` | `35.742` | `105.784` |
| **Tiếp thị lại** | `6.109.132.000` | `5.146.471.820` | `5.129.843.549` | `571.451.000` | `581.508.753` | `10,69×` / `10,51×` | `8,98×` / `8,82×` | `55.621` | `138.132` |
| **Google – từ khóa chung** | `5.234.514.000` | `6.717.394.871` | `6.757.028.803` | `570.200.000` | `574.345.440` | `9,18×` / `9,11×` | `11,85×` / `11,76×` | `63.454` | `63.454` |
| **Facebook Ads** | `3.403.625.000` | `4.357.268.721` | `4.381.831.067` | `1.521.994.000` | `1.528.468.535` | `2,24×` / `2,23×` | `2,88×` / `2,87×` | `262.051` | `262.051` |
| **TikTok Ads** | `1.899.648.000` | `2.422.639.032` | `2.437.470.883` | `857.608.000` | `864.584.384` | `2,22×` / `2,20×` | `2,84×` / `2,82×` | `265.021` | `265.021` |
| **KOL/KOC** *(chỉ gắn mã)* | `329.886.000` | `443.481.083` | `444.347.067` | `692.700.000` | `692.700.000` | `0,48×` | `0,64×` | `1.178.061` | `1.178.061` |
| **Email** *(14 CP thiếu spend)* | `2.635.727.000` | `2.290.415.928` | `2.277.033.850` | `N/A` | `N/A` | `N/A` | `N/A` | `N/A` | `N/A` |
| **Trực tiếp (Direct)** | `7.660.082.000` | `6.756.800.656` | `6.721.144.910` | `0` | `0` | `N/A` | `N/A` | `N/A` | `N/A` |
| **Tự nhiên (Organic)** | `3.728.139.000` | `3.686.734.363` | `3.685.522.335` | `0` | `0` | `N/A` | `N/A` | `N/A` | `N/A` |

*(Dữ liệu chi tiết lookback `30d`, `14d`, `7d` lưu tại [BG4_attribution_results.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/attribution/BG4_attribution_results.csv) và [BG4_channel_roas_cpa_30d.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv)).*

---

## 2. Phân tách Khách mới vs. Khách cũ (`ST-01` Verification)

- **Google – từ khóa thương hiệu:** Trong `5,593 tỷ VNĐ` Last-click Net Revenue, chỉ có **`1,892 tỷ VNĐ` (`33,83%`)** đến từ **Khách mới** (`3.172/9.388` đơn), phần lớn **`66,17%`** là **Khách cũ**. Khi chuyển sang Position-based, doanh thu phân bổ giảm từ `5,593 tỷ` xuống **`4,759 tỷ VNĐ` (`-14,90%`)**, ROAS giảm từ `16,67×` xuống **`14,18×`**.
- **Tiếp thị lại (Retargeting):** Chỉ có **`2,440 tỷ VNĐ` (`39,93%`)** từ **Khách mới** (`4.137/10.274` đơn), **`60,07%`** là **Khách cũ**. Chuyển sang Position-based làm doanh thu phân bổ giảm từ `6,109 tỷ` xuống **`5,130 tỷ VNĐ` (`-16,03%`)**, ROAS giảm từ `10,69×` xuống **`8,98×`**.
- **Các kênh Prospecting (`Google – từ khóa chung`, `Facebook Ads`, `TikTok Ads`):**
  - Ở Last-click, `100%` đơn phân bổ là Khách mới; khi chuyển sang Position-based, doanh thu phân bổ tăng mạnh: `Google – từ khóa chung` tăng **`+29,09%`** (`5,235 tỷ → 6,757 tỷ VNĐ`, ROAS `9,18× → 11,85×`), `Facebook Ads` tăng **`+28,74%`** (`3,404 tỷ → 4,382 tỷ VNĐ`, ROAS `2,24× → 2,88×`), `TikTok Ads` tăng **`+28,31%`** (`1,900 tỷ → 2,437 tỷ VNĐ`, ROAS `2,22× → 2,84×`).

---

## 3. Biểu đồ Trực quan & Kết luận (`ST-01`)

- Biểu đồ so sánh kênh: [bg4_attr_channel_comparison.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/attribution/charts/bg4_attr_channel_comparison.png)
- Biểu đồ Khách mới vs Khách cũ: [bg4_attr_new_vs_returning.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/attribution/charts/bg4_attr_new_vs_returning.png)

**Kết luận & Giới hạn:**
1. **Bác bỏ vế khuyến nghị *"tăng gấp đôi ngân sách"* của `ST-01`:** Dù Google Brand và Tiếp thị lại có Last-click ROAS cao nhất (`16,67×` và `10,69×`), trên **`60%–66%`** doanh thu Last-click của hai kênh này đến từ **Khách cũ** (nhu cầu sẵn có / selection bias) và giảm `~15%–16%` khi tính đa điểm chạm. Không có bằng chứng RCT/iROAS cho thấy tăng gấp đôi ngân sách sẽ tạo doanh thu tăng thêm tương ứng.
2. **Độ nhạy `33` ngày `spend_vnd = NULL` (`KPI-09`):** Tổng chi phí chính thức `4.549.501.000 VNĐ` so với kịch bản độ nhạy CPC trung bình `4.578.574.620 VNĐ` (chênh `+29,07 triệu VNĐ`, tương đương `+0,64%`), không làm đảo chiều thứ hạng kênh.
