# BG5 – Q4: CHẨN ĐOÁN TÁC ĐỘNG CHIẾN DỊCH KOL/KOC (`ST-02`, `KPI-20`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Nguồn kế thừa:** `BG4 v1.0 APPROVED` ([BG4_kol_koc_impact.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/BG4_kol_koc_impact.md), [BG4_kol_koc_campaign_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv), [BG4_kol_koc_lag_profile.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/BG4_kol_koc_lag_profile.csv))  
**Mức độ chắc chắn:** **Trung bình – Khá (Quasi-Experimental / Bán thực nghiệm)** — có bằng chứng định lượng dương mạnh trên nhóm sạch và kiểm định Placebo đạt chuẩn, nhưng không thay thế hoàn toàn thí nghiệm ngẫu nhiên Geo-RCT.

---

## 1. Kết luận Chính (Executive Verdict)

- **Bác bỏ nhận định `ST-02` (*"KOL không hiệu quả: chiến dịch KOL mang về rất ít đơn có gắn mã theo dõi"*).**
- **Bằng chứng (`Evidence`):** Nếu chỉ đo trực tiếp qua mã theo dõi UTM (`campaign_id`), toàn bộ `22` chiến dịch KOL/KOC (`CP021–CP042`, chi phí **`692.700.000 VNĐ`**) chỉ ghi nhận **`20.044` phiên**, **`588` đơn giao** và **`329.886.000 VNĐ`** doanh thu thuần (`Tagged ROAS = 0,48×`). Tuy nhiên, trên **`16` chiến dịch KOL sạch** (không trùng Siêu sale), phân tích Event Study có kiểm soát thứ trong tuần, mùa vụ, ngày lễ, Siêu sale và chi phí quảng cáo các kênh khác ghi nhận **`KPI-20` Incremental Net Revenue = `+112.210.710 VNĐ`/đợt** (`95% CI: [+48.459.357 ; +175.962.063]` VNĐ), tổng cộng **`+1.795.371.362 VNĐ`** trong `7` ngày hậu đăng bài — trong đó **`69,0%` (`+1.238.658.210 VNĐ`)** đến từ lưu lượng **không gắn mã** (`Direct`, `Organic`, `Google Brand`).
- **Kiểm chứng độ tin cậy:** Kiểm định Placebo trên `16` ngày thường ngẫu nhiên ngoài cửa sổ KOL cho kết quả **`-4.092.245 VNĐ`/7 ngày** (gần `0`), chứng minh mô hình phản thực không bị thiên lệch dương có hệ thống.

---

## 2. Phân tách Bằng chứng (`Evidence`), Suy luận (`Inference`) và Giới hạn

| Thành phần | Nội dung chi tiết |
|---|---|
| **Evidence (Bằng chứng dữ liệu)** | `22` chiến dịch (`16` sạch; `6` trùng Siêu sale: `CP021`, `CP026`, `CP031`, `CP033`, `CP037`, `CP042`). Tổng chi phí `692,70M VNĐ` (`0` ngày `NULL`). Tagged Net Rev `329,89M VNĐ` (`0,48×`). Clean 7d Incremental Net Rev `+1.795,37M VNĐ` (`95% CI > 0`); Untagged Lift `+1.238,66M VNĐ` (`69,0%`). Placebo `-4,09M VNĐ`. Biểu đồ độ trễ: [bg4_kol_lag_profile.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/kol_koc/charts/bg4_kol_lag_profile.png). |
| **Inference (Suy luận)** | Người tiêu dùng sau khi xem video/bài đăng KOL thường không nhấn trực tiếp liên kết gắn UTM mà tìm kiếm thương hiệu Coolmate trên Google hoặc truy cập trực tiếp website sau 1–7 ngày (hiệu ứng halo/view-through). Đánh giá KOL bằng Last-click UTM dẫn đến sai lệch đánh giá thấp hiệu quả thực. |
| **Giới hạn suy luận nhân quả** | (1) Thiết kế bán thực nghiệm chuỗi thời gian (`KPI-20 = CONDITIONAL`) không loại trừ hoàn toàn các biến nhiễu không quan sát được (như biến động đối thủ hoặc truyền thông tự nhiên cùng tuần); (2) `6/22` chiến dịch trùng Siêu sale không thể tách rạch ròi đóng góp riêng của KOL; (3) `orders.total_validated` là giá trị tính toán công thức và thiếu COGS (`KPI-21 = BLOCKED`) nên chưa kết luận lợi nhuận ròng POAS. |

---

## 3. Đề xuất Hành động (`Recommendations`)

1. **Ngừng dùng Last-click UTM làm thước đo duy nhất cho KOL/KOC:** Chuyển sang bộ chỉ số kép gồm Tagged Orders + 7-day Baseline-Adjusted Untagged Lift (`KPI-20`) trên lịch triển khai không chồng lấn Siêu sale.
2. **Thiết kế thí nghiệm Geo-lift / Mã ưu đãi riêng (Unique Promo Code):** Thử nghiệm phân vùng địa lý (Hà Nội vs TP.HCM hoặc tỉnh đối chứng) hoặc mã giảm giá độc quyền theo từng KOL để đo độ tăng thêm thực tế chặt chẽ hơn trước khi mở rộng mạnh ngân sách.
3. **Giãn lịch đăng bài KOL sạch:** Tránh xếp lịch KOL sát nhau `< 7` ngày hoặc chồng lấn trực tiếp với ngày đôi khi mục tiêu là đo hiệu quả độc lập của từng creator.
