# BG8 – ĐỀ XUẤT TỐI ĐA 5 HÀNH ĐỘNG ƯU TIÊN, CHI PHÍ VẬN HÀNH & QUẢN TRỊ RỦI RO (`v1.0`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục H – Final Delivery (`BG8 v1.0`) | **Ngày lập:** `17/12/2026`  
**Liên kết trực tiếp:** 4 sơ đồ luồng xử lý `PF-01..PF-04` và kết quả kiểm định `BG4–BG7 APPROVED`

---

## 1. Đề xuất Đúng `5` Hành động Ưu tiên (`≤ 5` Hành động, Xếp theo Thứ tự `ST-07`)

> **Nguyên tắc điều hành cốt lõi:** Bịt 2 điểm rò rỉ vận hành đã có bằng chứng thống kê rất mạnh (**Bảng size `v2`** & **Mobile Checkout**) **TRƯỚC** khi dịch chuyển ngân sách quảng cáo theo mô phỏng có điều kiện (`Q8 [CONDITIONAL]`).

| Thứ tự | Mã hành động | Hành động đề xuất & Luồng áp dụng | Bằng chứng định lượng từ dự án (`Evidence`) | Bộ phận chịu trách nhiệm & Chốt chặn HITL |
|---:|---|---|---|---|
| **1** | **`ACT-01`** | **Thu hồi/hiệu chỉnh khẩn Bảng size `v2` trên 4 mã Quần jean `CM027–CM030` & rà soát chuẩn phom nhóm `L1_SIZE_SMALL`** *(Áp dụng `PF-02`)* | Lỗi size `L1+L2` chiếm **`46,29%`** số bản ghi trả (`2.706/5.845` dòng, hoàn **`929.143.000 VNĐ`** = `50,63%` tổng hoàn). Riêng `CM027–030` sau cập nhật `v2` (`15/03/2025`) tăng tỷ lệ `KPI-08C [PROXY]` lỗi size từ **`1,63%` lên `23,86%`** (`+22,24 pp`, $z = 25,38, p < 0,0001$), trong khi nhóm `v1` ổn định `1,32% → 1,15%`. | **Chủ trì:** Sản phẩm / R&D / Merchandising.<br/>**HITL:** Giám đốc Sản phẩm phê duyệt thông số bảng size hiệu chỉnh trước khi xuất bản. |
| **2** | **`ACT-02`** | **Áp dụng quy trình Canary Rollout (`10% → 50% → 100%`), cầu dao Rollback tự động & bổ sung telemetry thanh toán cho Mobile Checkout** *(Áp dụng `PF-04`)* | Phiên bản `mobile-3.2` (`10/06–20/08/2025`, `146.219` phiên) làm tỷ lệ `begin_checkout → payment_submitted` giảm **`-19,47 pp`** (`54,10% → 34,63%`, $z = -42,56$), DiD `-1,3221 pp` so với Desktop, CMH $\chi^2 = 432,92$. Quy mô cơ hội mất đi ước tính (`Inference`) khoảng `~1.315–1.933` đơn (`~0,78–1,14 tỷ VNĐ` theo Retained AOV `590.990 VNĐ`). | **Chủ trì:** Sản phẩm số & Kỹ thuật.<br/>**HITL:** Product Lead & Tech Lead ký duyệt cổng Canary sau khi kiểm tra không sụt CVR quá ngưỡng. |
| **3** | **`ACT-03`** | **Chuyển báo cáo Marketing sang `Position-based + New Customer CAC` & thí điểm dịch chuyển thận trọng `15%–20%` theo kịch bản `S1` kèm `Geo-lift / Holdout Test`** *(Áp dụng `PF-03` & `PF-04`)* | Google Brand & Tiếp thị lại có `66,17%` và `60,07%` doanh thu từ Khách cũ ($\chi^2 = 16.847,16$, Cramér's $V = 0,6686$). Kịch bản `S1` (`Q8 [CONDITIONAL]`, ngân sách quý cố định `568.687.625 VNĐ`) ước tính P50 **`+61.146.165 VNĐ/quý`** (`P10–P90: +47,10M..+75,22M`) dưới giả định `Incrementality_Adjusted`, nhưng đạt `-9.313.798 VNĐ` dưới `Naive_Attributed` (không cam kết doanh thu trước thí nghiệm thực địa). | **Chủ trì:** Growth / Performance Marketing.<br/>**HITL:** CMO / Ban Giám đốc phê duyệt thiết kế thí nghiệm Geo-lift/Holdout trước khi dịch chuyển ngân sách lớn. |
| **4** | **`ACT-04`** | **Triển khai luồng CRM/Email hậu mãi kích hoạt đơn hàng thứ 2 trong `30–60` ngày riêng cho tập khách mới mua dịp Siêu sale** *(Áp dụng `PF-01` & `PF-03`)* | Cohort đủ `180` ngày (`27.006` khách; `10.246` censored): khách mới Siêu sale có `RPR 180d = 19,61%` vs Ngày thường `28,77%` (`-9,16 pp`, $z = -12,14$) và `Net Revenue LTV 180d = 669.045 VNĐ` vs `818.612 VNĐ` (KM Log-Rank $\chi^2 = 307,40, p < 0,0001$). | **Chủ trì:** CRM / Retention Marketing.<br/>**HITL:** Kiểm tra tách chi phí `14` chiến dịch Email (`CP043–CP056`) để đo hiệu quả thực. |
| **5** | **`ACT-05`** | **Nâng cấp hợp đồng dữ liệu ERP/OMS/Tracking: bổ sung `return_qty`, `COGS`, phí logistics ngược, `delivery_date`, chi phí Email & sửa đồng bộ `events.event_ts`** *(Áp dụng `PF-01` & `PF-02`)* | Hiện tại `KPI-08B` (Unit Return Rate) và `KPI-21` (POAS) đang **`BLOCKED`**; `orders.total` có `145` đơn lỗi `10×` (`QT-06`); `ad_daily_spend` có `33` ngày `spend_vnd NULL`; `events` có `98.269` cặp đảo thứ tự timestamp (`CR-16`). | **Chủ trì:** IT / Data Engineering / Tài chính.<br/>**HITL:** Data Governance duyệt mở khóa `KPI-08B` & `KPI-21` sau khi đối soát kế toán khớp `100%`. |

---

## 2. Khung Chi phí Vận hành (`Opex`) & Công bố Trung thực Các Khoảng trống Đơn giá (`Cost GAPs`)

> **Nguyên tắc trung thực dữ liệu:** Bộ dữ liệu `CM-GRW-DA-10` **không chứa** bảng lương nhân sự nội bộ, bảng giá hạ tầng cloud của Coolmate, phí bản quyền phần mềm hay biểu phí logistics ngược. Do đó, báo cáo **tuyệt đối không tự bịa số tiền chi phí vận hành giả định**, mà phân tách rõ: (a) các cấu phần chạy trên tài nguyên mã nguồn mở sẵn có (`0` phí bản quyền phần mềm tăng thêm), (b) ngân sách quảng cáo đã xác thực trong dữ liệu, và (c) các hạng mục `GAP` cần Phòng Tài chính/IT điền đơn giá thực tế.

| Hạng mục vận hành | Nguồn lực / Hạ tầng kỹ thuật | Bằng chứng chi phí trong dữ liệu hiện có | Khoảng trống cần Tài chính/IT xác nhận (`GAP`) |
|---|---|---|---|
| **Vận hành Pipeline Dữ liệu, Dashboard `BG6` & AI Agent `BG7` (`PF-01`, `PF-03`)** | Python, Pandas/PyArrow, Parquet, Streamlit, Plotly & `PythonValidationLayer` cục bộ (không phụ thuộc API LLM trả phí theo token khi chạy bộ công cụ tất định `T-01..T-08`). | **`0 VNĐ` phí bản quyền phần mềm bên thứ ba** trên kiến trúc hiện tại. | **`GAP-OPEX-01`:** Chi phí máy chủ nội bộ/cloud hosting khi triển khai multi-user & giờ công bảo trì định kỳ của Data Engineer. |
| **Phân loại AI Lý do Trả hàng & Kiểm duyệt Mẫu mơ hồ (`PF-02`)** | Bộ phân loại 7 nhóm MECE chạy tự động trên `5.845` bản ghi (`~2,63` giây xử lý batch trong `BG4`) + nhân sự CSKH/QA duyệt mẫu rơi vào `L7`/xung đột. | Xử lý tự động nhóm nhãn rõ ràng không tốn phí gọi API ngoài. | **`GAP-OPEX-02`:** Đơn giá giờ công nhân sự QA/CSKH rà soát mẫu mơ hồ & chi phí API/GPU nếu sau này nâng cấp lên mô hình LLM/ML xác suất. |
| **Đo đạc Lại Bảng Size `v2` & Bổ sung Telemetry Mobile (`ACT-01`, `ACT-02`)** | Đội R&D/Merchandising đo mẫu vật lý `CM027–CM030`; đội Engineering cấu hình Canary & logging cổng thanh toán. | Tổn thất hoàn tiền đang gánh ở Quần jean là **`561.122.000 VNĐ`** (`1.064` bản ghi trả). | **`GAP-OPEX-03`:** Chi phí nhân công R&D đo kiểm lại lô hàng, chi phí thu hồi/đổi nhãn size tại kho và công kỹ thuật tích hợp APM/logging. |
| **Thí điểm Ngân sách Marketing Kịch bản `S1` & Geo-lift (`ACT-03`)** | Dịch chuyển nội bộ `15%–20%` ngân sách từ Google Brand + Tiếp thị lại sang Google Generic + KOL sạch + Facebook/TikTok. | **Tổng ngân sách quý giữ nguyên `568.687.625 VNĐ`** (`Δ Ngân sách = 0 VNĐ`, không yêu cầu cấp thêm ngân sách quảng cáo). | **`GAP-OPEX-04`:** Chi phí thiết kế sản xuất nội dung/booking bổ sung (nếu có) và chi phí `14` chiến dịch Email (`CP043–CP056`) hiện chưa được ghi nhận trong `ad_daily_spend`. |

---

## 3. Ma trận Rủi ro Vận hành & Cơ chế Kiểm soát (`Operational Risks & Controls`)

| Mã rủi ro | Mô tả rủi ro khi đưa vào vận hành thực tế | Mức độ | Biện pháp kiểm soát trong `PF-01..PF-04` |
|---|---|---|---|
| **`RISK-OP-01`** | Tự động xóa dòng trùng/lệch `qty` trong `order_items` làm lệch tổng `subtotal` đơn hàng (`76.860.000 VNĐ` trên `240` đơn). | **Cao** | Khóa quy tắc `OPT-4A` trong `PF-01`: giữ nguyên `122.968` dòng, cấp `order_item_surrogate_id` và chỉ Mirror sang `QT-04`. |
| **`RISK-OP-02`** | JOIN trực tiếp `returns` với `order_items` gây nhân bản dòng (`+23` dòng fan-out) hoặc chia `refund_amount / unit_price` tạo ra số lượng trả hàng sai. | **Cao** | Bắt buộc đi qua `CR-05 Pre-Aggregation Contract` trong `PF-01`/`PF-02` và khóa cứng `KPI-08B = BLOCKED` trong `PF-03` cho tới khi OMS có cột `return_qty` thực. |
| **`RISK-OP-03`** | Dịch chuyển ngân sách theo `S1` nhưng hiệu quả tăng thêm thực tế thấp hơn giả định mô phỏng (`Naive_Attributed` cho `-9,31M VNĐ/quý`). | **Cao** | Gắn nhãn `Q8 [CONDITIONAL]`; giới hạn biên dịch chuyển thử nghiệm `15%–20%`, triển khai **Geo-lift / Holdout Test** trong `4–6` tuần và đặt ngưỡng dừng nếu New Customer CAC vượt trần. |
| **`RISK-OP-04`** | Dùng `orders.total_validated` như báo cáo quyết toán tiền mặt thực thu trong khi chưa đối soát cổng thanh toán/COD cho `145` đơn bất thường `10×`. | **Trung bình – Cao** | Hiển thị cố định hộp cảnh báo `TOTAL_VALIDATED_DISCLAIMER` trên `BG6 Dashboard`, `BG7 AI Agent` và yêu cầu Kế toán đối soát sao kê thực thu cho `145` đơn trong `QT-06`. |
| **`RISK-OP-05`** | Hiện tượng lệch ngôn ngữ/ký hiệu khi các phòng ban không chuyên dữ liệu đọc sơ đồ kỹ thuật (`GAP-BG8-04`). | **Thấp – Trung bình** | Đính kèm bảng giải thích ký hiệu chuẩn, phân làn trách nhiệm rõ ràng trong `PF-04` và tổ chức phiên walkthrough `15` phút với đại diện Sản phẩm/Marketing/CSKH trước khi vận hành chính thức. |
