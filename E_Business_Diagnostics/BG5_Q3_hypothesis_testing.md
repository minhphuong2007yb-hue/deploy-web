# BG5 – Q3: KIỂM ĐỊNH 7 PHÁT BIỂU NGHIỆP VỤ (`ST-01`–`ST-07`, `MỤC 3 CM-GRW-DA-10`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Nguồn tham chiếu giả thuyết:** [Q3_claims_reference.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/A_Planning/v1.1.1/Q3_claims_reference.md) (`BG1 v1.1.2 APPROVED`)  
**Bảng kết quả kiểm định:** [bg5_statistical_tests_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/statistical_tests/bg5_statistical_tests_summary.csv)

---

## 1. Bảng Phán quyết Tổng hợp `ST-01` đến `ST-07`

| Mã | Nguyên văn phát biểu (`CM-GRW-DA-10`) | Phép kiểm định / Mô hình | Chỉ số, $p$-value, Effect Size & 95% CI | Phán quyết |
|---|---|---|---|---|
| **`ST-01`** | *"Google từ khóa thương hiệu và tiếp thị lại có ROAS cao nhất, nên tăng gấp đôi ngân sách hai kênh này."* | Đa mô hình Attribution + Chi-square tỷ lệ Khách cũ (`STAT-02`) | Last-click ROAS cao nhất (`16,67×`, `10,69×`), nhưng **$\chi^2 = 16.847,16$, $p < 0,0001$, Cramér's $V = 0,6686$** (`66,2%` & `60,1%` khách cũ); Position-based giảm `-14,9%..-16,0%`. | **BÁC BỎ vế *"tăng gấp đôi ngân sách"*** *(Đúng vế Last-click ROAS cao nhất nhưng sai về khuyến nghị chi tiêu do selection bias; không có RCT/iROAS).* |
| **`ST-02`** | *"KOL không hiệu quả: chiến dịch KOL mang về rất ít đơn có gắn mã theo dõi."* | Event Study / Counterfactual OLS (`KPI-20`, `16` KOL sạch) + Placebo | Tagged ROAS `0,48×` (`588` đơn), nhưng Clean 7d Incremental Net Rev **`+112,21M VNĐ`/đợt** (**95% CI: `[+48,46M ; +175,96M]`**), `69,0%` untagged; Placebo `-4,09M`. | **BÁC BỎ** *(Đánh giá bằng đơn gắn mã bỏ sót `69%` tác động tăng thêm không gắn mã; mức chắc chắn bán thực nghiệm).* |
| **`ST-03`** | *"Bản cập nhật giao diện thanh toán giữa năm 2025 không ảnh hưởng gì đến chuyển đổi."* | Two-prop z-test + DiD Mobile vs Desktop + CMH phân tầng theo kênh (`STAT-03`) | `mobile-3.2` vs `3.1`: `Checkout→Payment` giảm **`-19,47 pp`** ($z = -42,56, p < 0,0001$); `Session CVR` DiD **`-1,32 pp`** vs Desktop; CMH **$\chi^2 = 432,92, p < 0,0001$**. | **BÁC BỎ MẠNH** *(Bản `mobile-3.2` có sụt giảm chuyển đổi nghiêm trọng tại bước thanh toán kể cả sau kiểm soát kênh & Desktop).* |
| **`ST-04`** | *"Trả hàng chủ yếu do khách đổi ý, không liên quan đến sản phẩm hay bảng size."* | AI Classification (`Macro-F1 = 1,00 / 0,857`) + Proportion z-test + DiD bảng size `v2` (`STAT-04`) | `L6` chỉ chiếm **`14,80%`** (Wilson 95% CI: `[13,91% ; 15,73%]`, $p < 0,0001$ vs `50%`). Lỗi size `L1+L2` chiếm **`46,29%`** (`95% CI: [45,02% ; 47,58%]`); `v2` tăng **`+22,24 pp`** ($z = 25,38, p < 0,0001$, $h = 0,7649$). | **BÁC BỎ MẠNH** *(Kích cỡ và sản phẩm/mô tả chiếm `77,74%` tổng bản ghi trả hàng; bảng size `v2` làm vọt trả hàng Quần jean).* |
| **`ST-05`** | *"Siêu sale là cách tốt nhất để có khách hàng trung thành."* | Two-prop z-test (`RPR 180d`) + Mann-Whitney U (`LTV`) + Kaplan-Meier Log-Rank (`STAT-05`) | `RPR 180d` Siêu sale **`19,61%`** vs Ngày thường **`28,77%`** (`-9,16 pp`, $z = -12,14, p < 0,0001$, $h = -0,2147$); `LTV 180d` thấp hơn **`[-165,8k ; -132,3k]` VNĐ** ($p < 10^{-55}$); KM Log-Rank **$\chi^2 = 307,40, p < 0,0001$**. | **BÁC BỎ MẠNH** *(Khách mới từ Siêu sale có tỷ lệ mua lại và LTV 180d thấp hơn rõ rệt ngày thường trên cả cohort đủ 180d lẫn toàn tập KM).* |
| **`ST-06`** | *"Ngưỡng miễn phí vận chuyển không ảnh hưởng hành vi mua."* | **CHỈ kiểm định tụ đám (Bunching)** quanh `299.000đ` trên `subtotal - discount` (`STAT-06`) | Bin `[299k, 319k)` = **`2.024`** đơn vs `[279k, 299k)` = **`1.791`** đơn; Excess mass ratio = **`1,1301×`**, Binomial $p = 8,59 \times 10^{-5}$. | **BÁC BỎ tính trơn tru phân phối (có Bunching)** — **KHÔNG kết luận nhân quả đến xác suất mua hàng.** |
| **`ST-07`** | *"Tôi chỉ muốn biết quý tới nên phân bổ ngân sách marketing thế nào và cần sửa gì trước."* | **KHÔNG lập $H_0/H_1$** *(Định hướng quản trị Giám đốc)* | Ánh xạ sang thứ tự ưu tiên sửa lỗi (`mobile-3.2` QA & Bảng size `v2`) và khung mô phỏng có điều kiện `Q8`. | **ĐỊNH HƯỚNG QUẢN TRỊ** *(Trả lời tại `BG5_Q8` & `BG5_EXECUTIVE_SUMMARY.md`).* |

---

## 2. Tuân thủ 6 Giới hạn Kết luận Bắt buộc (`Q3 Audit Guardrails`)

1. Không suy diễn Attributed ROAS (`ST-01`) thành iROAS hay POAS (`KPI-21 = BLOCKED`).
2. Không lấy số đơn KOL gắn mã (`588` đơn) làm thước đo duy nhất (`ST-02`).
3. Không quy lỗi `mobile-3.2` về một dòng code cụ thể vì thiếu log trình duyệt/cổng thanh toán (`ST-03`).
4. Không đồng nhất `reason_text` khách khai với nguyên nhân gốc của `100%` trường hợp (`ST-04`).
5. Không gộp `10.246` khách censored vào mẫu số RPR 180d (`ST-05`).
6. Không suy luận nhân quả về xác suất chuyển đổi từ kết quả bunching quanh `299.000đ` (`ST-06`).
