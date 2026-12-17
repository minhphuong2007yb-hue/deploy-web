# BG5 – TÓM TẮT ĐIỀU HÀNH CHO BAN GIÁM ĐỐC (`EXECUTIVE SUMMARY`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Kỳ phân tích:** `01/01/2024 – 31/12/2025`

---

## 1. Bức tranh Tổng quan & 5 Phát hiện Cốt lõi

Trong giai đoạn `2024–2025`, Coolmate tăng trưởng doanh thu thuần **`+56,52%` YoY** (`14,27 tỷ → 22,33 tỷ VNĐ`, tổng `36,59 tỷ VNĐ` trên `61.919` đơn giao), nhưng **giá trị hoàn tiền tăng gấp đôi tốc độ doanh thu (`+115,30%` YoY)** và nhiều giả định vận hành nội bộ không đúng với dữ liệu thực tế:

1. **Sự cố Bảng size `v2` Quần jean là điểm rò rỉ nghiêm trọng nhất (`Q6`, `ST-04`):** Trả hàng **không** phải chủ yếu do khách đổi ý (`L6` chỉ chiếm `14,80%`). Lỗi kích cỡ chiếm **`46,29%`** số bản ghi trả (`50,63%` tiền hoàn = `929,14M VNĐ`). Riêng 4 mã Quần jean áp dụng bảng size `v2` (`CM027–CM030`) tăng vọt tỷ lệ bản ghi trả do size từ **`1,63%`** lên **`23,86%`** sau `15/03/2025` ($p < 0,0001$).
2. **Bản cập nhật `mobile-3.2` đã gây sụt giảm chuyển đổi rất nặng (`Q5`, `ST-03`):** Tỷ lệ `begin_checkout → payment_submitted` rơi **`-19,47` điểm %** (`54,10% → 34,63%`, $p < 0,0001$), DiD `-1,32` pp so với Desktop cùng kỳ và vẫn giữ nguyên ý nghĩa thống kê sau kiểm soát kênh (CMH $\chi^2 = 432,92$).
3. **Không nên tăng gấp đôi ngân sách Google Brand & Tiếp thị lại (`Q2`, `Q8`, `ST-01`):** Dù Last-click ROAS cao nhất (`16,67×` & `10,69×`), trên **`60%–66%`** doanh thu đến từ **Khách cũ** ($\chi^2 = 16.847, p < 0,0001$, Cramér's $V = 0,6686$). Dưới mô phỏng hiệu quả biên có chiết khấu khách cũ, nhân đôi ngân sách 2 kênh này làm **giảm `-50,37M VNĐ/quý`**.
4. **KOL/KOC hiệu quả hơn nhiều so với số đơn gắn mã (`Q4`, `ST-02`):** Tuy Tagged ROAS chỉ `0,48×` (`588` đơn), trên `16` đợt KOL sạch, mức tăng ròng phản thực đạt **`+112,21M VNĐ`/đợt** (`95% CI > 0`), với **`69,0%`** rơi vào kênh không gắn mã (`Direct/Organic/Brand`).
5. **Siêu sale tạo doanh thu ngắn hạn (`1,96×` ngày thường) nhưng chất lượng khách trung thành thấp hơn rõ rệt (`Q7`, `ST-05`):** Khách mới Siêu sale có `RPR 180d` thấp hơn `-9,16` pp (`19,61%` vs `28,77%`) và `Net LTV 180d` thấp hơn **`-149,6k VNĐ`** (`669k` vs `819k`, KM Log-Rank $p < 0,0001$).

---

## 2. Thứ tự Hành động Ưu tiên Trả lời Ban Giám đốc (`ST-07`)

| Ưu tiên | Hành động trọng tâm | Bộ phận phụ trách | Tác động kỳ vọng / Kiểm soát |
|---|---|---|---|
| **1 (Khẩn cấp)** | Kiểm tra, thu hồi/hiệu chỉnh **bảng size `v2`** cho 4 mã Quần jean (`CM027–CM030`) & chuẩn hóa thông số size áo/quần (`L1` `34,64%`). | Sản phẩm / R&D / Merchandising | Cắt giảm trực tiếp nhóm hoàn tiền lớn nhất (`561,12M VNĐ` ở Quần jean; `929,14M VNĐ` toàn nhóm size). |
| **2 (Khẩn cấp)** | Áp dụng **Canary Rollout (`10%→50%→100%`)** & bổ sung telemetry lỗi cổng thanh toán cho Mobile Checkout. | Kỹ thuật / Product | Ngăn lặp lại tổn thất kiểu `mobile-3.2` (`~0,78–1,14 tỷ VNĐ` cơ hội trong 72 ngày) & thu hẹp khoảng cách Mobile vs Desktop. |
| **3 (Ngắn hạn)** | Chuyển báo cáo Marketing sang **Position-based + New Customer CAC**; thí điểm tái phân bổ **`S1` (`-15%..-20%` Brand/Retarg → Google Generic & KOL sạch)** kèm **Geo-lift/Holdout Test**. | Growth / Performance Marketing | Kiểm chứng iROAS thực tế thay vì dựa vào giả định mô phỏng (`S1` ước tính `+61,15M VNĐ/quý` P50, không cam kết trước thí nghiệm). |
| **4 (Trung hạn)** | Thiết kế kịch bản CRM/Email kích hoạt đơn thứ 2 trong `30–60` ngày riêng cho cohort khách mới Siêu sale. | CRM / Retention | Thu hẹp khoảng cách RPR 180d (`19,61%` vs `28,77%`). |
| **5 (Nền tảng dữ liệu)** | Bổ sung **`return_qty`**, **`COGS`**, chi phí logistics ngược, `delivery_date` và chi phí `14` chiến dịch Email vào hệ thống dữ liệu. | IT / Tài chính / Data | Gỡ khóa **`KPI-08B`** (Unit Return Rate) và **`KPI-21`** (POAS / Lợi nhuận quảng cáo) cho các quý tiếp theo. |
