# BG6 – BÁO CÁO ĐỐI CHIẾU SỐ LIỆU DASHBOARD (`RECONCILIATION REPORT v1.0`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục F – Dashboard (`BG6 v1.0`) | **Ngày đối chiếu:** `16/12/2026`  
**Script kiểm thử & đối chiếu tự động:** [bg6_test_and_reconcile.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/F_Dashboard/reconciliation/bg6_test_and_reconcile.py)  
**Nguồn chuẩn đối chiếu:** `BG4 v1.0 APPROVED` (`D_Advanced_Analytics/`) & `BG5 v1.0 APPROVED` (`E_Business_Diagnostics/`)  
**Kết luận:** **`PASS — 10/10` chỉ tiêu trọng yếu khớp `100,00%` (`0` sai lệch)** *(vượt yêu cầu tối thiểu `5` số liệu đối chiếu)*.

---

## 1. Bảng Đối chiếu `10` Số liệu Trọng yếu (Dashboard vs. BG4/BG5 APPROVED)

| STT | Chỉ tiêu đối chiếu | Dashboard hiển thị | Giá trị trên `F_Dashboard/data_loader.py` | Giá trị chuẩn `BG4` / `BG5 APPROVED` | Sai lệch | Trạng thái |
|---:|---|---|---:|---:|---:|:---:|
| 1 | **`KPI-01` Tổng phiên truy cập (2024–2025)** | Funnel (`BG4/BG5`) | `1.973.412` | `1.973.412` | `0` | **`MATCH 100%`** |
| 2 | **`KPI-04` Đơn giao thành công (2024–2025)** | Attribution & Funnel | `61.919` | `61.919` | `0` | **`MATCH 100%`** |
| 3 | **`KPI-05` Doanh thu thuần (`total_validated - refund`)** | Attribution | `36.593.494.000 VNĐ` | `36.593.494.000 VNĐ` | `0 VNĐ` | **`MATCH 100%`** |
| 4 | **`KPI-09` Chi phí QC chính thức (giữ 33 `NULL`)** | Attribution | `4.549.501.000 VNĐ` | `4.549.501.000 VNĐ` | `0 VNĐ` | **`MATCH 100%`** |
| 5 | **`KPI-20` KOL Clean 7d Incremental/đợt `[CONDITIONAL]`** | Attribution | `+112.210.710,11 VNĐ` | `+112.210.710,11 VNĐ` | `0 VNĐ` | **`MATCH 100%`** |
| 6 | **`KPI-17` `Checkout → Payment` trên `mobile-3.2`** | Funnel | `34,63%` | `34,63%` | `0,00 pp` | **`MATCH 100%`** |
| 7 | **`KPI-07` Tổng giá trị hoàn tiền (`5.845` bản ghi)** | Returns | `1.835.367.000 VNĐ` | `1.835.367.000 VNĐ` | `0 VNĐ` | **`MATCH 100%`** |
| 8 | **`KPI-08C` Quần jean Return Record Rate `[PROXY]` (`CR-05`)** | Returns | `11,80%` (`1.064/9.018`) | `11,80%` | `0,00 pp` | **`MATCH 100%`** |
| 9 | **DiD Bảng size `v2` (`CM027–030`) Sau `15/03/2025`** | Returns | `23,86%` (`540/2.263`) | `23,86%` | `0,00 pp` | **`MATCH 100%`** |
| 10 | **Freeship Bunching bin `[299k, 319k)` vs `[279k, 299k)`** | Returns | `2.024` vs `1.791` | `2.024` vs `1.791` | `0` | **`MATCH 100%`** |

---

## 2. Xác nhận Tuân thủ Ràng buộc Hiển thị & Quản trị

- **`KPI-08B` & `KPI-21`:** Hiển thị cứng nhãn **`BLOCKED`** trên thẻ KPI và phần chú thích; không nội suy hoặc bịa số liệu.
- **`KPI-08C`:** Hiển thị rõ nhãn **`[PROXY]`** và tuân thủ `BG3_2_CR05_PREAGGREGATION_CONTRACT.md` (`0` fan-out).
- **`KPI-20` & `Q8`:** Hiển thị rõ nhãn **`[CONDITIONAL]`** (bán thực nghiệm / mô phỏng có điều kiện, không cam kết doanh thu).
- **Disclaimer `orders.total_validated`:** Hiển thị cố định trên thanh Sidebar của cả 3 Dashboard và trong hộp thông báo Dashboard Attribution.
- **Bất biến Baseline `BG1–BG5`:** Kiểm tra SHA-256 tự động xác nhận `96/96` tệp baseline `BG1–BG5` nguyên vẹn `100%`.
