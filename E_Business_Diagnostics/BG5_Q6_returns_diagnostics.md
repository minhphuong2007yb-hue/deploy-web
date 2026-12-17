# BG5 – Q6: CHẨN ĐOÁN TRẢ HÀNG THEO LÝ DO, DANH MỤC, SIZE & BẢNG SIZE `v2` (`ST-04`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Nguồn kế thừa:** `BG4 v1.0 APPROVED` ([BG4_cohens_kappa_report.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/BG4_cohens_kappa_report.md), [BG4_ai_classification_eval.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/BG4_ai_classification_eval.md), [BG4_returns_classified_full.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/BG4_returns_classified_full.csv))  
**Tuân thủ bắt buộc:** [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md); **`KPI-08B` = `BLOCKED`** (thiếu `return_qty`); **`KPI-08C` = `PROXY ONLY`**.  
**Mức độ chắc chắn:** **Cao về phân bổ 7 nhóm lý do & sự cố tăng vọt Quần jean `v2`; Giới hạn về đơn vị chiếc (`KPI-08B` bị chặn) và cỡ mẫu SKU (`4` vs `2` SKU).**

---

## 1. Kết luận Chính (Executive Verdict)

1. **Bác bỏ mạnh `ST-04` (*"Trả hàng chủ yếu do khách đổi ý, không liên quan đến sản phẩm hay bảng size"*):**
   - Trên toàn bộ `5.845` bản ghi trả hàng (`1.835.367.000 VNĐ` hoàn tiền; `KPI-08A = 9,14%` toàn kỳ / `8,95%` cohort 60d; `KPI-08C Proxy = 5,00%`), nhóm **`L6_CUSTOMER_REMORSE` (Đổi ý/Đặt nhầm)** chỉ chiếm **`14,80%`** (`865` bản ghi; Wilson 95% CI: `[13,91% ; 15,73%]`, $p < 0,0001$ so với ngưỡng `50%`) và **`13,24%`** giá trị hoàn tiền (`242,92M VNĐ`).
   - Ngược lại, **lỗi kích cỡ (`L1_SIZE_SMALL` `34,64%` + `L2_SIZE_LARGE` `11,65%`) chiếm `46,29%`** (`2.706` bản ghi; Wilson 95% CI: `[45,02% ; 47,58%]`) và **`50,63%` tổng tiền hoàn (`929,14M VNĐ`)**. Kết hợp thêm `L3_NOT_AS_DESCRIBED` (`17,25%`) và `L4_QUALITY_DEFECT` (`14,20%`), tổng cộng **`77,74%`** bản ghi trả hàng xuất phát từ kích cỡ và sản phẩm/mô tả.
2. **Danh mục nóng nhất – Quần jean ([bg5_q6_category_returns_proxy.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv)):**
   - **Quần jean** có `KPI-08C` (*Return Record Rate – Proxy*) lên tới **`11,80%`** (`1.064/9.018` dòng giao, cao gấp **`2,4×–2,9×`** toàn bộ 8 danh mục còn lại vốn nằm trong dải `4,13%–4,84%`), hoàn **`561,12 triệu VNĐ`** (`30,57%` tổng hoàn tiền toàn công ty) với **`75,38%`** là lỗi size!
3. **Sự cố bảng size `v2` (`CM027–CM030`) sau `15/03/2025` (`STAT-04`):**
   - Trên nhóm `v2` (`CM027–CM030`), `KPI-08C` (*Size-Return Record Rate Proxy*, lọc cohort `<= 01/11/2025`) tăng vọt từ **`1,63%`** (`49/3.012`) lên **`23,86%`** (`540/2.263`, **`+22,24` điểm %**, $z = 25,38, p < 0,0001$, 95% CI: `[+20,42 ; +24,05]` pp, Cohen's $h = 0,7649$), trong khi nhóm đối chứng `v1` (`CM031–CM032`) ổn định (`1,32% → 1,15%`).

---

## 2. Độ tin cậy Phân loại AI & Giới hạn

- **Chất lượng bộ phân loại (`BG4`):** `300` Gold Standard (`150` Dev / `150` Locked Eval), Cohen's Kappa $\kappa = 0,9090$ ($\ge 0,80$), Locked Eval Macro-F1 = `1,0000` (6 lớp có mẫu) / `0,8571` (đủ 7 lớp gồm `L7_OTHER_UNKNOWN` 0-support).
- **Giới hạn bắt buộc:** (1) `KPI-08B` (Unit Return Rate) tiếp tục **`BLOCKED`** do thiếu `return_qty`; (2) `reason_text` là tự khai báo của khách hàng, không đồng nhất 100% với nguyên nhân gốc; (3) DiD bảng size chỉ gồm `4` SKU `v2` vs `2` SKU `v1` nên có giới hạn cỡ mẫu cấp SKU; (4) Thiếu `delivery_date` và chi phí logistics ngược (`KPI-21 = BLOCKED`).

---

## 3. Đề xuất Hành động (`Recommendations`)

1. **Rà soát và thu hồi/hiệu chỉnh khẩn bảng size `v2` cho 4 mã Quần jean (`CM027–CM030`):** Kiểm tra sai lệch thông số thực tế so với bảng size công bố trên web (đặc biệt độ chật bụng/form nhỏ vì `L1_SIZE_SMALL` chiếm `34,64%` toàn tập).
2. **Nâng cấp hình ảnh, mô tả chất liệu & QC đầu ra cho nhóm `L3` (`17,25%`) và `L4` (`14,20%`):** Chuẩn hóa màu ảnh studio so với thực tế và kiểm tra độ bền màu/đường may.
3. **Bổ sung trường `return_qty` và `delivery_date` vào hệ thống OMS/ERP:** Gỡ khóa `KPI-08B` và đo chính xác cửa sổ đổi trả 60 ngày kể từ ngày nhận hàng.
