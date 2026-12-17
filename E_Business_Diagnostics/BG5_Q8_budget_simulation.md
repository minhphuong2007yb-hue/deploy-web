# BG5 – Q8: MÔ PHỎNG PHÂN BỔ LẠI NGÂN SÁCH MARKETING CÓ ĐIỀU KIỆN (`ST-07`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Script:** [bg5_q8_incrementality_sensitivity.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_q8_incrementality_sensitivity.py)  
**Bảng kịch bản:** [bg5_q8_simulation_scenarios.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv) | **Biểu đồ:** [bg5_q8_budget_scenarios.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/charts/bg5_q8_budget_scenarios.png)  
**Cảnh báo bắt buộc (`NON-COMMITMENT`):** Toàn bộ kết quả dưới đây là **mô phỏng có điều kiện dựa trên giả định hiệu quả biên giảm dần**, **KHÔNG phải cam kết doanh thu tăng thêm** và **KHÔNG thay thế thí nghiệm Geo-lift/RCT**; lợi nhuận ròng (`KPI-21` POAS) hiện **`BLOCKED`**.

---

## 1. Kiểm tra Khả năng Nhận diện (Identifiability) & Thiết kế Mô hình

- **Độ biến thiên chi tiêu hàng ngày (`ad_daily_spend` CV):** `Facebook Ads` (`0,458`), `Google – từ khóa chung` (`0,443`), `Google – từ khóa thương hiệu` (`0,445`), `Tiếp thị lại` (`0,440`), `TikTok Ads` (`0,430`), `KOL/KOC` (`0,788`). Chi tiêu có biến thiên theo mùa/siêu sale nhưng thiếu cú sốc độc lập kiểu thí nghiệm ngẫu nhiên → **không đủ nhận diện hàm phản hồi nhân quả thuần túy từ dữ liệu quan sát**.
- **Hàm phản hồi hiệu quả biên giảm dần (Concave Power Response, không giả định tuyến tính):**
  $$R_c(S_{\text{new}}) = R_{c,\text{base}} \cdot \left(\frac{S_{\text{new}}}{S_{c,\text{base}}}\right)^{\gamma_c}$$
  - Tham số độ lõm $\gamma_c$ (Monte Carlo `2.000` lần lặp, phân phối chuẩn cắt ngưỡng `[0,20 ; 0,95]`): `Google Brand` ($\mu=0,45, \sigma=0,10$), `Tiếp thị lại` ($\mu=0,50, \sigma=0,10$ — bão hòa nhanh hơn), `Google Generic` ($\mu=0,72, \sigma=0,08$), `Facebook` ($\mu=0,68, \sigma=0,08$), `TikTok` ($\mu=0,70, \sigma=0,08$), `KOL/KOC` ($\mu=0,65, \sigma=0,15$).
- **Quy mô ngân sách quý cơ sở (`6` kênh trả phí, bằng tổng chi phí chính thức 2 năm / 8 quý):** **`568.687.625 VNĐ/quý`** (giữ nguyên `33` ngày `NULL`; `14` chiến dịch Email thiếu spend không nằm trong mô phỏng ngân sách trả phí).
- **Hai chế độ hiệu chỉnh độ nhạy (`Calibration Sensitivity`):**
  1. **Chế độ A – `Incrementality_Adjusted_Assumption` (Khuyến nghị tham chiếu):** Chiết khấu giả định tỷ lệ tăng thêm thực cho `Google Brand` (`25%`) và `Tiếp thị lại` (`35%`) do thiên lệch `60%–66%` khách cũ; `Google Generic/FB/TikTok` (`85%`); `KOL/KOC` hiệu chỉnh bảo thủ `2,50×` từ kết quả bán thực nghiệm `BG4` (`~3,56×` trên `16` đợt sạch).
  2. **Chế độ B – `Naive_Attributed_Calibrated` (Đối chứng rủi ro ngộ nhận):** Dùng nguyên Position-based Attributed Revenue mà không chiết khấu thiên lệch khách cũ.

---

## 2. Kết quả Mô phỏng Kịch bản (Ngân sách Không đổi `568,69M VNĐ/quý`)

| Chế độ hiệu chỉnh | Kịch bản phân bổ lại | Chênh lệch P10 (VNĐ/quý) | Chênh lệch P50 (VNĐ/quý) | Chênh lệch P90 (VNĐ/quý) | % Thay đổi P50 |
|---|---|---:|---:|---:|---:|
| **A. Incrementality-Adjusted** *(Giả định)* | `S0_Status_Quo` | `0` | `0` | `0` | `0,00%` |
| **A. Incrementality-Adjusted** *(Giả định)* | **`S1_Balanced_Reallocation`** (`-20%` Brand/Retarg → `+50%` Generic, `+30%` KOL, `+10%` FB, `+10%` TikTok) | **`+47.096.599`** | **`+61.146.165`** | **`+75.221.773`** | **`+3,01%`** |
| **A. Incrementality-Adjusted** *(Giả định)* | **`S2_Acquisition_Push`** (`-25%` Brand/Retarg → `+55%` Generic, `+30%` KOL, `+7,5%` FB, `+7,5%` TikTok) | **`+63.254.307`** | **`+82.604.991`** | **`+102.287.458`** | **`+4,06%`** |
| **A. Incrementality-Adjusted** *(Giả định)* | **`S3_Countertest_ST01`** (`+100%` Brand & Retarg, cắt FB/TikTok/KOL) | **`-87.809.054`** | **`-50.370.768`** | **`-10.441.987`** | **`-2,48%`** |
| **B. Naive Attributed** *(Không chiết khấu)* | `S1_Balanced_Reallocation` | `-37.058.750` | `-9.313.798` | `+16.767.097` | `-0,30%` |
| **B. Naive Attributed** *(Không chiết khấu)* | `S3_Countertest_ST01` *(Gây ảo giác tăng trưởng do không trừ khách cũ)* | `+158.313.544` | `+263.361.937` | `+367.903.631` | `+8,36%` |

---

## 3. Diễn giải, Giới hạn & Đề xuất Lộ trình (`ST-07`)

1. **Phát hiện trọng yếu về độ nhạy giả định:** Chế độ B (Naive Attributed) chứng minh vì sao tối ưu hóa theo ROAS phân bổ thô dẫn đến quyết định sai (`S3` trông như tăng `+8,36%`). Khi tính đến thiên lệch khách cũ (Chế độ A), `S3` (tăng gấp đôi Brand/Retargeting) thực chất **gây suy giảm doanh thu tăng thêm (`-50,37M VNĐ/quý`)**, trong khi tái phân bổ có kiểm soát `20%–25%` sang `Google – từ khóa chung` và `KOL/KOC` sạch (`S1`/`S2`) ước tính mang lại **`+61,15M` đến `+82,60M VNĐ/quý` (`P50`)**.
2. **Thứ tự ưu tiên trả lời Giám đốc (`ST-07`):** **Sửa rò rỉ trước khi tăng/dịch chuyển mạnh ngân sách** — (Ưu tiên 1) Khắc phục bảng size `v2` Quần jean (`CM027–CM030`, đang gây tỷ lệ trả `23,86%`); (Ưu tiên 2) Siết QA/Canary cho Mobile Checkout (ngăn lặp lại sự cố `mobile-3.2` mất `-19,47` pp); (Ưu tiên 3) Chạy thử nghiệm phân bổ lại từng phần theo `S1` (`-15%..-20%` Brand/Retarg) đi kèm **Geo-lift / Holdout Test** để đo iROAS thực tế thay vì tin vào giả định mô phỏng.
