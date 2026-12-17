# BG5 – Q2: CHẨN ĐOÁN HIỆU QUẢ PHÂN BỔ ĐA KÊNH (`ATTRIBUTION DIAGNOSTICS`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Nguồn kế thừa:** `BG4 v1.0 APPROVED` ([BG4_attribution_report.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/attribution/BG4_attribution_report.md), [BG4_channel_roas_cpa_30d.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv))  
**Mức độ chắc chắn:** **Cao đối với chênh lệch mô hình tương quan; Thấp đối với suy luận nhân quả chi tiêu biên** (không có dữ liệu RCT/Geo-lift; `KPI-21 = BLOCKED`).

---

## 1. Kết luận Chính (Executive Verdict)

1. **Last-click gây thiên lệch mạnh về phía kênh đóng đơn cuối (`Google Brand` & `Tiếp thị lại`):**
   - Chuyển từ **Last-click** sang **Position-based (40-20-40)** làm doanh thu phân bổ của `Google – từ khóa thương hiệu` giảm **`-14,90%`** (`5,593 tỷ → 4,759 tỷ VNĐ`; ROAS `16,67× → 14,18×`) và `Tiếp thị lại` giảm **`-16,03%`** (`6,109 tỷ → 5,130 tỷ VNĐ`; ROAS `10,69× → 8,98×`).
   - Ngược lại, các kênh tạo nhu cầu đầu phễu được trả lại giá trị đóng góp đáng kể: `Google – từ khóa chung` tăng **`+29,09%`** (`5,235 tỷ → 6,757 tỷ VNĐ`; ROAS `9,18× → 11,85×`), `Facebook Ads` tăng **`+28,74%`** (`3,404 tỷ → 4,382 tỷ VNĐ`; ROAS `2,24× → 2,88×`) và `TikTok Ads` tăng **`+28,31%`** (`1,900 tỷ → 2,437 tỷ VNĐ`; ROAS `2,22× → 2,84×`).
2. **Thiên lệch chọn mẫu khách cũ có ý nghĩa thống kê rất cao (`STAT-02`):**
   - Kiểm định Chi-square về tỷ trọng **Khách cũ** giữa nhóm (`Google Brand` + `Tiếp thị lại`) với nhóm Prospecting (`Google Generic` + `Facebook` + `TikTok`) cho kết quả **$\chi^2 = 16.847,16$, $p < 0,0001$, Cramér's $V = 0,6686$** (mức hiệu ứng cực lớn). Cụ thể, `66,17%` doanh thu Last-click của Brand Search và `60,07%` của Tiếp thị lại đến từ Khách cũ, trong khi `~100%` đơn Last-click của 3 kênh Prospecting là Khách mới.

---

## 2. Phân tích Độ nhạy `33` Dòng `spend_vnd = NULL` (`KPI-09`, `KPI-10`, `KPI-11`)

- Tổng chi phí quảng cáo chính thức (`NULL` giữ nguyên): **`4.549.501.000 VNĐ`** (`42/56` chiến dịch; `14` chiến dịch Email không có dữ liệu chi phí nên `ROAS/CPA = N/A`).
- Kịch bản độ nhạy riêng (ước tính CPC trung bình chiến dịch cho `33` ngày `NULL`): **`4.578.574.620 VNĐ`** (chênh lệch **`+29,07 triệu VNĐ`**, tương đương **`+0,64%`**).
- **Nhận định:** Mức chênh lệch `< 0,7%` không làm thay đổi thứ hạng ROAS hay CPA giữa các kênh (ví dụ `Tiếp thị lại` đổi từ `10,69×` xuống `10,51×` ở Last-click, `Google Brand` từ `16,67×` xuống `16,60×`).

---

## 3. Giới hạn & Đề xuất

- **Giới hạn:** (1) `86,25%` phiên trong `sessions` có `customer_id = NULL` khiến stitching dựa trên `visitor_id` không theo dõi được khách đổi thiết bị/xóa cookie; (2) Thiếu dữ liệu view-through (đặc biệt bất lợi cho Facebook/TikTok/KOL); (3) **Attributed ROAS không phải Incremental ROAS (iROAS) và không phải POAS (`KPI-21 = BLOCKED`)**.
- **Đề xuất:** (1) Chuyển báo cáo điều hành marketing từ Last-click sang **Position-based kết hợp tách New Customer CAC vs Returning Order CPA**; (2) Không dùng Last-click ROAS của Brand Search/Tiếp thị lại làm cơ sở nhân đôi ngân sách; (3) Triển khai thử nghiệm Holdout/Geo-lift để đo iROAS thực tế của Brand Search & Tiếp thị lại.
