# BG6 – HƯỚNG DẪN SỬ DỤNG DASHBOARD (`DASHBOARD USER GUIDE v1.0`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục F – Dashboard (`BG6 v1.0`) | **Công nghệ:** Streamlit (`1.68.0`) + Plotly (`7.2.0`)  
**Điểm vào duy nhất (Single Entry Point):** [F_Dashboard/app.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/F_Dashboard/app.py)  
**Giao diện:** Tiếng Việt, nền sáng trắng/xanh lá (`.streamlit/config.toml`).

---

## 1. Cách Khởi chạy Ứng dụng

Mở terminal tại thư mục gốc dự án (`C:\Users\cong chua sofia\Downloads\COOLMATE`) và chạy:

```powershell
streamlit run F_Dashboard/app.py
```

Trình duyệt mặc định sẽ mở tại `http://localhost:8501`. Dữ liệu được nạp chỉ đọc từ các tệp đã được phê duyệt ở `BG4 v1.0 APPROVED`, `BG5 v1.0 APPROVED` và bảng tần suất freeship kỳ `2024–2025` (thời gian nạp `< 1` giây nhờ cơ chế `@st.cache_data`).

---

## 2. Cấu trúc 3 Dashboard & Hướng dẫn Bộ lọc

Thanh điều hướng bên trái (Sidebar) chuyển đổi giữa 3 Dashboard chính và luôn hiển thị quy tắc quản trị dữ liệu:

### 2.1. Dashboard 1: Attribution & KOL/KOC (`F_Dashboard/attribution_dashboard/view.py`)
- **Bộ lọc:**
  - *Mô hình phân bổ chính:* `Position-based (40-20-40)` (mặc định khuyến nghị), `Last-click`, `Linear`.
  - *Cửa sổ nhìn lại (Lookback):* `30 ngày` (chuẩn), `14 ngày`, `7 ngày`.
  - *Chế độ chi phí (`KPI-09`):* `Chính thức (giữ 33 NULL)` hoặc `Độ nhạy CPC (33 NULL)` (tăng `+0,64%` chi phí ước tính, không ghi đè dữ liệu gốc).
  - *Chọn kênh:* Lọc đa chọn theo `9` kênh truy cập đã chuẩn hóa.
- **Nội dung chính:** So sánh doanh thu phân bổ 3 mô hình; phân tách Khách mới vs. Khách cũ (`ST-01`); độ nhạy ROAS cho `33` ngày `spend_vnd NULL`; hồ sơ độ trễ `16` chiến dịch KOL/KOC sạch (`KPI-20 [CONDITIONAL]`); mô phỏng tái phân bổ ngân sách quý (`Q8 [CONDITIONAL]`) với 2 chế độ hiệu chỉnh.

### 2.2. Dashboard 2: Funnel & Mobile Checkout (`F_Dashboard/funnel_dashboard/view.py`)
- **Bộ lọc:**
  - *Chế độ tính phễu (`CR-16`):* `Presence` (xuất hiện sự kiện) hoặc `Strict Chronological` (đúng thứ tự `event_ts`, bảo toàn `98.269` cặp đảo thứ tự).
  - *Chọn phiên bản giao diện (`site_version`):* `desktop`, `mobile-3.0`, `mobile-3.1`, `mobile-3.2`, `mobile-3.3`.
  - *Phiên bản xem phễu 5 bước chi tiết:* Mặc định chọn `mobile-3.2` để nổi bật điểm rơi `begin_checkout → payment_submitted` (`34,63%`).
- **Nội dung chính:** Phễu 5 bước tương tác; so sánh `Checkout → Payment CVR` và `Session CVR` theo `site_version`; xu hướng tháng `2024–2025` đánh dấu vùng `mobile-3.2` (`06–08/2025`).

### 2.3. Dashboard 3: Returns, Size v2 & Cohort / Freeship (`F_Dashboard/returns_dashboard/view.py`)
- **Bộ lọc:**
  - *7 nhóm lý do trả hàng MECE* (`L1`–`L6`, `L7` `0` mẫu).
  - *Danh mục sản phẩm* (tính theo hợp đồng `CR-05 Pre-Agg`, `0` fan-out).
  - *Cửa sổ quan sát LTV (`KPI-15`):* `Chuẩn 180 ngày (27.006 khách)` hoặc `240-day observation proxy (24.205 khách)`.
- **Nội dung chính:** Phân bổ `5.845` bản ghi trả hàng; tỷ lệ bản ghi trả theo danh mục (`KPI-08C [PROXY]`, nổi bật Quần jean `11,80%`); kiểm định DiD bảng size `v2` (`1,63% → 23,86%`); so sánh Cohort Siêu sale vs. Ngày thường (`RPR 180d`, `Net LTV 180d`, KM Log-Rank); biểu đồ tụ đám quanh `299.000 VNĐ` (`ST-06` — phi nhân quả).

---

## 3. Quy tắc Đọc Chỉ số & Cảnh báo Bắt buộc

1. **`orders.total_validated` Disclaimer:** Mọi chỉ số doanh thu thuần (`KPI-05`, `KPI-15`, `KPI-19`) được tính từ `total_validated = subtotal - discount + shipping_fee`, **chưa phải số tiền thực thu đã xác minh từ cổng thanh toán/COD**.
2. **`KPI-08B` & `KPI-21` = `BLOCKED`:** Không hiển thị số giả cho *Unit Return Rate* (thiếu `return_qty`) và *POAS / Marketing Profit* (thiếu `COGS`, logistics ngược, phí thanh toán & chi phí `14` chiến dịch Email).
3. **`KPI-08C` = `PROXY`:** Đo cấp bản ghi trả trên dòng sản phẩm theo hợp đồng `CR-05`, không thay thế tỷ lệ trả hàng theo chiếc.
4. **`KPI-20` & `Q8` = `CONDITIONAL`:** Kết quả KOL/KOC là bán thực nghiệm Event Study; mô phỏng Q8 dựa trên giả định hiệu quả biên lõm, không phải cam kết doanh thu.
5. **`ST-06` (Freeship `299k`):** Chỉ mô tả tụ đám trên `subtotal - discount`, không kết luận nhân quả lên xác suất chuyển đổi.
