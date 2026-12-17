# BG5 – Q5: CHẨN ĐOÁN PHỄU CHUYỂN ĐỔI & SỰ CỐ MOBILE CHECKOUT (`ST-03`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục E – Business Diagnostics (`BG5`) | **Nguồn kế thừa:** `BG4 v1.0 APPROVED` ([BG4_funnel_analysis.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/funnel/BG4_funnel_analysis.md), [BG4_funnel_by_device_site_version.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv))  
**Mức độ chắc chắn:** **Rất cao về tồn tại sụt giảm chuyển đổi tại `mobile-3.2` (đã kiểm soát đối chứng Desktop và cơ cấu kênh bằng CMH); Trung bình về nguyên nhân kỹ thuật chi tiết** (thiếu log trình duyệt/cổng thanh toán).

---

## 1. Kết luận Chính (Executive Verdict)

- **Bác bỏ mạnh `ST-03` (*"Bản cập nhật giao diện thanh toán giữa năm 2025 không ảnh hưởng gì đến chuyển đổi"*).**
- **Bằng chứng (`Evidence`):** Phiên bản **`mobile-3.2`** (`10/06/2025 – 20/08/2025`, `146.219` phiên) ghi nhận tỷ lệ chuyển bước `begin_checkout → payment_submitted` (Presence) rơi thẳng xuống **`34,63%`** (rơi rụng `KPI-18 = 65,37%`, mất `9.856/15.077` phiên) so với **`54,10%`** ở `mobile-3.1` (`-19,47` điểm %, $z = -42,56, p < 0,0001$) và sau đó phục hồi lên **`55,35%`** ở `mobile-3.3`.
- **Kiểm soát biến nhiễu (`STAT-03`):**
  1. **Đối chứng DiD (Mobile vs Desktop cùng khung ngày):** Trong cùng cửa sổ `10/06–20/08/2025`, `Session CVR` trên Desktop tăng từ `3,6758%` lên `4,0988%` (`+0,42` pp), trong khi Mobile giảm từ `3,1745%` xuống `2,2754%` (`-0,90` pp) → **DiD `Session CVR` = `-1,3221` điểm %**.
  2. **Kiểm định phân tầng Cochran-Mantel-Haenszel (CMH) theo `traffic_channel_normalized`:** **$\chi^2_{\text{CMH}} = 432,92, p < 0,0001$**, khẳng định sự sụt giảm của `mobile-3.2` không phải do thay đổi cơ cấu kênh quảng cáo.
- **Bảo toàn `CR-16`:** Toàn bộ phễu được công bố song song **Presence** (`52,71%` toàn hệ thống) và **Strict Chronological** (`33,46%` toàn hệ thống; `mobile-3.2` giảm xuống `22,26%`), không sửa `98.269` cặp `event_ts` đảo thứ tự.

---

## 2. Ước tính Quy mô Tổn thất Cơ hội (`Inference`) & Giới hạn

- **Quy mô phiên mất ước tính (mô tả):** Nếu `mobile-3.2` duy trì `Session CVR` ở mức `3,1745%` của `mobile-3.1` (hoặc điều chỉnh theo xu hướng tăng của Desktop), `146.219` phiên trong giai đoạn `mobile-3.2` đã mất ước tính khoảng **`~1.315` đến `~1.933` đơn giao thành công** (tương ứng khoảng **`~0,78–1,14 tỷ VNĐ`** doanh thu thuần theo Retained AOV `590.990 VNĐ`).
- **Giới hạn:** Thiếu log lỗi cổng thanh toán, tốc độ tải trang, loại HĐH (iOS/Android) và kích thước màn hình nên chưa xác định được lỗi ở cấp dòng code; số liệu tổn thất là ước tính quy mô cơ hội, không phải cam kết hoàn lại.

---

## 3. Đề xuất Hành động (`Recommendations`)

1. **Thiết lập cổng QA & Canary Release cho mọi bản cập nhật Mobile Checkout:** Bắt buộc chạy A/B rollout `10% → 50% → 100%` kèm cảnh báo tự động khi `begin_checkout → payment_submitted` lệch `> 3` điểm % so với phiên bản trước.
2. **Bổ sung telemetry kỹ thuật tại bước thanh toán:** Ghi nhận mã lỗi API thanh toán, thời gian tải trang (LCP/INP), trình duyệt/HĐH và chuẩn hóa đồng bộ timestamp `events.event_ts` (`CR-16`) để loại bỏ `98.269` cặp đảo thứ tự.
3. **Thu hẹp khoảng cách Mobile (`2,97%`) vs Desktop (`3,61%`):** Tối ưu trường nhập địa chỉ/thanh toán một chạm trên Mobile vì Mobile chiếm tới `73,30%` lưu lượng.
