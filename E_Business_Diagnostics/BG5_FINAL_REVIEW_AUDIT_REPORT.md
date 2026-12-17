# BG5 – BÁO CÁO KIỂM ĐỊNH ĐỘC LẬP CUỐI CÙNG (`FINAL REVIEW AUDIT REPORT`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Đối tượng kiểm định:** Hạng mục E – Business Diagnostics (`BG5 v1.0`)  
**Chế độ kiểm định:** **READ-ONLY** *(không chỉnh sửa bất kỳ deliverable `BG5` hay baseline `BG1–BG4 APPROVED` nào)*  
**Ngày kiểm định:** `16/12/2026 17:10 UTC+7` | **Script kiểm chứng:** [bg5_final_review_audit.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_final_review_audit.py) & [bg5_verify_all.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/scripts/bg5_verify_all.py)

---

## 1. Bảng Tổng hợp Kết quả Kiểm định (`PASS / FAIL`)

| Mã kiểm tra | Hạng mục kiểm định | Kết quả | Bằng chứng định lượng & Truy vết |
|---|---|---|---|
| **AUD-BG5-01** | **Q1 – Two-proportion z-test** (giả định độc lập, mẫu số, đơn vị quan sát & quan sát lặp) | **`PASS_WITH_CAVEAT`** | Đơn vị quan sát = `session_id` (`1.973.412`), tử số = `COUNT(DISTINCT orders.session_id)` (`61.919`). **Phát hiện phương pháp:** `421.109/1.215.938` (`34,63%`) `visitor_id` có `>1` phiên (TB `1,6230` phiên/visitor) → giả định độc lập i.i.d. ở cấp phiên bị vi phạm nhẹ do clustering theo visitor và chưa dùng cluster-robust SE trong `bg5_run_diagnostics.py`. **Kiểm chứng độ vững:** Chuyển sang cấp `visitor_id` (`2024 = 3,1132%` vs `2025 = 4,1804%`, `+1,0672 pp`) và $|z| \in [12,26 ; 28,06]$ xác nhận kết luận thống kê không đổi. |
| **AUD-BG5-02** | **Q7 – Kaplan-Meier / Log-Rank** (event, time origin, right-censoring & điều kiện áp dụng) | **`PASS_WITH_CAVEAT`** | Time origin $T_0$ = `MIN(order_date WHERE order_status='Đã giao')` (`37.252` khách, `order_date` proxy thay `delivery_date`). Right-censoring hành chính tại `31/12/2025` (`22.427` khách chưa có đơn thứ 2, `14.825` khách có `>=2` đơn). **Phát hiện biên:** Điều kiện `days_from_t0 > 0` trong `bg5_run_diagnostics.py` loại **`3` khách (`0,008%`)** có đơn giao thứ 2 trong cùng ngày `T0` (`days_to_2nd == 0`), trong khi `RPR 180d` (`orders_180 >= 2`) tính cả `3` khách này. Ảnh hưởng lên $\chi^2_{\text{Log-Rank}} = 307,40$ ($p < 0,0001$) không đáng kể. |
| **AUD-BG5-03** | **Q8 – Mô phỏng Ngân sách** (tham số, hàm lõm, ràng buộc ngân sách, 2.000 lần lặp & P50 Incrementality-Adjusted) | **`PASS`** | Ràng buộc ngân sách bất biến `100%` qua cả `8` dòng (`568.687.625 VNĐ/quý` = `4.549.501.000 / 8`, lệch `0 VNĐ`). Hàm lõm $R_c(S_{\text{new}}) = R_{c,\text{base}}(S_{\text{new}}/S_{c,\text{base}})^{\gamma_c}$, `N = 2.000` (`seed=42`), tham số `inc_factor` & `gamma_spec` truy vết đầy đủ trong `bg5_q8_incrementality_sensitivity.py`. P50 Incrementality-Adjusted khớp chính xác: `S1 = +61.146.165 VNĐ` (`P10: +47.096.599`, `P90: +75.221.773`), `S3 = -50.370.768 VNĐ`. Được gắn nhãn rõ là **giả định có điều kiện, không phải cam kết doanh thu**. |
| **AUD-BG5-04** | **Thống nhất `8` báo cáo `Q1–Q8` với `BG5_BUSINESS_DIAGNOSTICS_REPORT.md`** | **`PASS`** | `7/7` kiểm tra đối chiếu số liệu trọng yếu (`36.593.494.000`, `16.847,16`, `34,63%`, `23,86%`, `307,40`, `+61,15M`, `KPI-08B/21 BLOCKED`) khớp 100%. |
| **AUD-BG5-05** | **`20/20` SHA-256 khớp `E_Business_Diagnostics/VERSION_HISTORY.md`** | **`PASS`** | `20/20` tệp deliverables `BG5` (11 Markdown + 6 CSV + 3 PNG) khớp SHA-256 100%. |
| **AUD-BG5-06** | **`5/5` đối soát số liệu với `BG4 v1.0 APPROVED`** | **`PASS`** | Khớp tuyệt đối `Sessions` (`1.973.412`), `Orders` (`61.919`), `Net Revenue` (`36.593.494.000`), `Refund` (`1.835.367.000`), `Ad Spend Official` (`4.549.501.000`). |
| **AUD-BG5-07** | **Nhãn `BLOCKED`, `PROXY`, `CONDITIONAL` & Disclaimer** | **`PASS`** | `KPI-08B` & `KPI-21` giữ nguyên `BLOCKED`; `KPI-08C` gắn nhãn `PROXY`; `KPI-20` & `Q8` gắn nhãn `CONDITIONAL`; `orders.total_validated` có disclaimer không phải thực thu xác minh. |
| **AUD-BG5-08** | **Bất biến toàn bộ Baseline `BG1–BG4 APPROVED` & Cô lập `BG6`** | **`PASS`** | `41/41` tệp `BG1 + B1–B2.4`, `13/13` Parquet `phase3_ckpt03`, `22/22` tệp `BG4 v1.0` khớp SHA-256 `100%` (`76/76`); `F_Dashboard/` (`BG6`) có `0` tệp phân tích. |

---

## 2. Chi tiết 2 Lưu ý Phương pháp (`Caveats`) Cần Ghi nhận

1. **Q1 – Quan sát lặp cấp `visitor_id` (`AUD-BG5-01`):** `34,63%` visitor có nhiều hơn 1 phiên (`1,623` phiên/visitor). Phép kiểm `Two-proportion z-test` cấp phiên không hiệu chỉnh sai số chuẩn theo cụm (cluster-robust SE) nên khoảng tin cậy 95% trên cấp phiên hẹp hơn một chút so với khoảng tin cậy hiệu chỉnh cụm. Tuy nhiên, kiểm chứng độc lập ở cấp `visitor_id` xác nhận hướng và độ lớn chênh lệch vẫn giữ vững (`+1,0672` pp năm 2025 vs 2024). **Không làm sai lệch kết luận kinh doanh.**
2. **Q7 – `3` khách mua lại trong cùng ngày `T0` (`AUD-BG5-02`):** `days_from_t0 > 0` trong Kaplan-Meier loại `3/37.252` khách (`0,008%`) có đơn giao thứ 2 đúng ngày `T0`. Độ lệch so với tập `RPR 180d` là không đáng kể (`0,008%`) và không ảnh hưởng tới $\chi^2_{\text{Log-Rank}} = 307,40$ ($p < 0,0001$). Đồng thời cần giữ nguyên lưu ý giả định *non-informative censoring* (cohort Siêu sale H2/2025 có thời gian theo dõi ngắn hơn cohort 2024).

---

## 3. Kết luận Kiểm định & Kiến nghị Cho `USER – HITL`

- **Tổng kết:** **`8/8` kiểm tra đạt (`6 PASS` + `2 PASS_WITH_CAVEAT`, `0 FAIL`)**. Không có lỗi toàn vẹn dữ liệu, không có sai lệch đối soát số liệu với `BG4`, không có vi phạm baseline `BG1–BG4`.
- **Khuyến nghị:** **`BG5 v1.0` ĐỦ ĐIỀU KIỆN ĐỂ `USER – HITL` XEM XÉT PHÊ DUYỆT `APPROVED`** kèm ghi nhận 2 lưu ý phương pháp nhỏ (`AUD-BG5-01`, `AUD-BG5-02`) vào hồ sơ nghiệm thu (hoặc yêu cầu bổ sung ghi chú vào `v1.0.1` nếu Người dùng muốn chuẩn hóa tuyệt đối trước khi khóa).
- **Trạng thái hiện tại:** Giữ nguyên **`BG5 = READY_FOR_REVIEW`** và **`BG6 = NOT_STARTED [LOCKED]`**. Chờ quyết định của `USER – HITL`.
