# BG5 – PHỤ LỤC PHƯƠNG PHÁP, KIỂM ĐỊNH THỐNG KÊ & GIỚI HẠN (`METHODS APPENDIX`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`)  
**Script tái lập:** [bg5_run_diagnostics.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_run_diagnostics.py) & [bg5_q8_incrementality_sensitivity.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_q8_incrementality_sensitivity.py)

---

## 1. Quy tắc Chuẩn hóa Dữ liệu & Công thức Kế thừa

- **Nguồn dữ liệu:** `data/cleaned/phase3_ckpt03/*.parquet` (`BG3.2 = CONDITIONALLY_CLOSED`).
- **Lọc biên thời gian (`CR-07`):** `2024-01-01 <= order_date <= 2025-12-31` (loại `DH0065164`, `DH0065165` ngày `2026-01-01` ở tầng truy vấn, không xóa khỏi Parquet).
- **Hợp đồng `CR-05`:** Mọi phân tích cấp sản phẩm/danh mục nối `returns ↔ order_items` đều dùng `order_items_preagg_by_sku_size.parquet` và `returns_preagg_by_sku_size.parquet` trên `(order_id, sku, size_normalized)` → `0` fan-out.
- **Công thức KPI:** Tuân thủ tuyệt đối `BG1_KPI_dictionary_v1.1.csv` (`APPROVED`); giữ nguyên **`KPI-08B = BLOCKED`** và **`KPI-21 = BLOCKED`**.

---

## 2. Danh mục `6` Nhóm Kiểm định & Mô hình Thống kê Đã Sử dụng

| Mã | Nhóm kiểm định / Mô hình | Giả thuyết $H_0 / H_1$ & Điều kiện áp dụng | Kết quả chính ($p$-value, Effect Size, 95% CI) |
|---|---|---|---|
| **STAT-01** | **Two-proportion z-test & Mann-Whitney U** (`Q1`: `H0a`, `H0b`, `H0c`) | Kiểm định chênh lệch tỷ lệ (`Session CVR`, cỡ mẫu lớn $n > 10^5$) và doanh thu ngày (phi tham số do phân phối lệch phải). Kiểm soát đa kiểm định Bonferroni ($\alpha_{\text{adj}} = 0,05 / 8 = 0,00625$). | `H0a` (2025 vs 2024): $z = 28,06, p < 0,0001, h = 0,0405$; `H0b` (Siêu sale vs Thường): $z = 12,26, p < 0,0001$, MWU $p = 1,19 \times 10^{-12}$; `H0c` (Mobile vs Desktop): $z = -23,03, p < 0,0001, h = -0,0363$. |
| **STAT-02** | **Chi-square Test of Independence** (`Q2`/`ST-01`) | $H_0$: Tỷ lệ Khách cũ độc lập với nhóm kênh (Brand+Retarg vs Prospecting). Điều kiện tần suất kỳ vọng $\ge 5$ thỏa mãn tuyệt đối. | $\chi^2 = 16.847,16, p < 0,0001$, **Cramér's $V = 0,6686$** (hiệu ứng cực lớn). |
| **STAT-03** | **Cochran-Mantel-Haenszel (CMH) & Difference-in-Differences (DiD)** (`Q5`/`ST-03`) | $H_0$: Chuyển đổi `mobile-3.2` không giảm so với `mobile-3.1` sau khi phân tầng theo `traffic_channel_normalized` và đối chứng Desktop cùng khung ngày `10/06–20/08/2025`. | $\chi^2_{\text{CMH}} = 432,92, p < 0,0001$; `Checkout→Payment` `-19,47 pp` ($z = -42,56$); DiD `Session CVR` = **`-1,3221 pp`**. |
| **STAT-04** | **Proportion z-test, Wilson 95% CI & Pre/Post DiD** (`Q6`/`ST-04`) | $H_0$: `L6_CUSTOMER_REMORSE` $\ge 50\%$; bảng size `v2` không làm tăng tỷ lệ trả hàng do size (`KPI-08C` Proxy, cohort `<= 01/11/2025`). | `L6 = 14,80%` (Wilson 95% CI: `[13,91% ; 15,73%]`, $p < 0,0001$); `v2` tăng **`+22,24 pp`** ($z = 25,38, p < 0,0001$, $h = 0,7649$). |
| **STAT-05** | **Kaplan-Meier Survival + Log-Rank Test, Mann-Whitney U & Bootstrap 95% CI** (`Q7`/`ST-05`) | $H_0$: Thời gian mua lại và LTV 180d của khách mới Siêu sale $\ge$ Ngày thường. Kaplan-Meier xử lý trọn vẹn `10.246` khách right-censored sau `04/07/2025`. | `RPR 180d` `-9,16 pp` ($z = -12,14, p < 0,0001, h = -0,2147$); `LTV` Bootstrap 95% CI `[-165,8k ; -132,3k]` ($p = 5,31 \times 10^{-56}$); **KM Log-Rank $\chi^2 = 307,40, p < 0,0001$**. |
| **STAT-06 & Q8** | **Binomial Bunching Test (`ST-06`) & Concave Monte Carlo Simulation (`Q8`)** | Kiểm định tính đối xứng mật độ quanh `299k` (phi nhân quả); mô phỏng hàm phản hồi lõm $R_c(S_{\text{new}}) = R_{c,\text{base}} (S_{\text{new}}/S_{c,\text{base}})^{\gamma_c}$ (`2.000` lần lặp) dưới 2 chế độ hiệu chỉnh. | Bunching `1,1301×` ($p = 8,59 \times 10^{-5}$); Q8 `S1` Incrementality-Adjusted P50 **`+61,15M VNĐ/quý`** (`P10–P90: +47,10M..+75,22M`) vs Naive `-9,31M`. |

*(Chi tiết bảng số liệu kiểm định: [bg5_statistical_tests_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/statistical_tests/bg5_statistical_tests_summary.csv)).*

---

## 3. Tổng hợp Giới hạn & Phương pháp Kiểm chứng

1. **Giới hạn dữ liệu không thể khắc phục trong BG5:** Thiếu `return_qty` (`KPI-08B` BLOCKED), thiếu `COGS` & logistics ngược (`KPI-21` BLOCKED), thiếu `delivery_date` (dùng `order_ts` làm proxy), thiếu log lỗi kỹ thuật Mobile, thiếu dữ liệu năm 2023 (left-censoring đầu 2024), `86,25%` phiên trống `customer_id`, `33` ngày `spend_vnd = NULL` và `14` chiến dịch Email không có spend.
2. **Kiểm chứng độc lập:** Toàn bộ số liệu trọng yếu được đối chiếu chéo tự động giữa `BG4 v1.0 APPROVED`, `data/cleaned/phase3_ckpt03/` và các tệp báo cáo `BG5` bằng script [bg5_verify_all.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_verify_all.py).
