# HƯỚNG DẪN SỬ DỤNG HỆ THỐNG TÍCH HỢP (`1–2 TRANG`) – COOLMATE ANALYTICS AGENT

**URL truy cập duy nhất:** `http://localhost:8500` | **Mã hồ sơ:** `CM-GRW-DA-10` | **Kỳ dữ liệu:** `01/01/2024 – 31/12/2025`

---

## 1. Cấu trúc Thanh Điều hướng Bên trái (`Sidebar Thống nhất`)

Thanh Sidebar màu tím – hồng pastel bên trái là trung tâm điều hướng xuyên suốt của toàn hệ thống (có thể thu gọn bằng nút `<<` góc trên bên phải Sidebar và mở lại bằng nút `>>` mà **không làm mất trạng thái bộ lọc hay lịch sử hội thoại AI**):

1. **Khu vực Nhận diện & An toàn Dữ liệu:** Hiển thị tên hệ thống **`COOLMATE ANALYTICS AGENT`** và hộp **`READ-ONLY MODE • SAFE`** (cam kết chỉ đọc từ dữ liệu chuẩn `BG1–BG9`, không sửa dữ liệu nguồn).
2. **Nhóm `TỔNG QUAN`:** Mở **Bàn làm việc Hệ thống** để xem `4` KPI toàn kỳ, bảng trạng thái kiểm soát KPI và `4` nút đi tắt vào từng phân hệ.
3. **Nhóm `DASHBOARD F` (3 Trang Báo cáo Trực quan):**
   - `1. Hiệu quả Kênh & KOL`
   - `2. Phễu Chuyển đổi & Thiết bị`
   - `3. Trả hàng, Size v2 & Cohort`
4. **Nhóm `AI ASSISTANT G` & `XUẤT HỒ SƠ`:** Mở **Trợ lý Tăng trưởng AI** (hiển thị số lượt hội thoại đang lưu), duyệt **`18` câu hỏi mẫu** chia theo `5` nhóm nghiệp vụ, tải biên bản **Markdown (`.md`)**, tải bằng chứng **JSON (`.json`)** hoặc **Đặt lại phiên hội thoại AI**.

---

## 2. Cách Khai thác `3` Trang Marketing Dashboard (Hạng mục F)

| Trang | Bộ lọc Thời gian & Chiều phân tích | Câu hỏi & Quyết định Quản trị Hỗ trợ |
|---|---|---|
| **F1. Hiệu quả Kênh & KOL** | • **Kỳ thời gian:** `Toàn kỳ 2024–2025` / `Năm 2024` / `Năm 2025`<br/>• **Mô hình:** `Position-based` / `Last-click` / `Linear`<br/>• **Lookback:** `30` / `14` / `7` ngày<br/>• **Chi phí:** `Chính thức (giữ 33 NULL)` vs `Độ nhạy CPC`<br/>• **Chiều kênh:** Đa chọn `7` kênh | • Đánh giá sai lệch khi chỉ nhìn `Last-click` (kênh Brand/Retargeting có `60%–66%` doanh thu từ Khách cũ).<br/>• Kiểm tra độ nhạy `33` ngày thiếu `spend_vnd` (`+0,64%`, không đảo thứ hạng kênh) và hiệu ứng lan tỏa `7` ngày của `16` đợt KOL sạch (`+112,21M VNĐ/đợt [CONDITIONAL]`).<br/>• Tra cứu mô phỏng tái phân bổ ngân sách quý `Q8 [CONDITIONAL]` trước khi thiết kế thử nghiệm Geo-lift. |
| **F2. Phễu Chuyển đổi & Thiết bị** | • **Khoảng tháng:** Thanh trượt `2024-01` → `2025-12`<br/>• **Chế độ phễu (`CR-16`):** `Presence` vs `Strict Chronological`<br/>• **Chiều phiên bản & thiết bị:** `ALL`, `Desktop`, `Mobile`, `mobile-3.0..3.3` | • Tách biệt hiệu ứng đồng hồ sự kiện (`CR-16`) khỏi điểm rơi chuyển đổi thực.<br/>• Chẩn đoán sự cố bản cập nhật `mobile-3.2` (`10/06–20/08/2025`) làm tỷ lệ `Checkout → Payment` sụt xuống `34,63%` (`-19,47 pp` so với `mobile-3.1`), đối chứng trực tiếp với `Desktop` để ra quyết định áp dụng quy trình phát hành `Canary Rollout`. |
| **F3. Trả hàng, Size v2 & Cohort** | • **Kỳ thời gian:** `Toàn kỳ` / `2024` / `2025` / `Trước & Sau 15/03/2025`<br/>• **Chiều lý do:** `7` nhóm `MECE`<br/>• **Chiều sản phẩm:** Danh mục hàng hóa<br/>• **Cửa sổ LTV:** `180 ngày` vs `240-day proxy` | • Xác định nhóm nguyên nhân trả hàng lớn nhất là **Lỗi kích cỡ (`46,29%`)**, bác bỏ nhận định chủ yếu do khách đổi ý (`14,80%`).<br/>• Theo dõi điểm nóng danh mục **Quần jean (`11,80% [PROXY]`)** và cú nhảy hoàn trả sau cập nhật **Bảng size `v2` (`23,86%`, `+22,24 pp`)**.<br/>• So sánh mua lại `180` ngày giữa khách mới Siêu sale và Ngày thường; đọc đúng phân phối gom đơn Freeship `299k` (chỉ mô tả, phi nhân quả). |

---

## 3. Cách Khai thác Trợ lý Tăng trưởng AI (Hạng mục G)

1. **Đặt câu hỏi:** Chọn nhanh `1` trong `5` nút gợi ý trên màn hình chào mừng, chọn trong `18` câu hỏi mẫu theo `5` mảng ở Sidebar (bấm từ bất kỳ trang Dashboard nào cũng sẽ tự động mở sang trang AI và trả lời ngay), hoặc gõ câu hỏi tiếng Việt tự do vào thanh chat dưới đáy trang.
2. **Đọc cấu trúc `6` khối điều hành:** Mỗi câu trả lời đạt kiểm chứng (`✅ PASS`) được tách rõ thành `6` thẻ: **(01) Kết luận điều hành** → **(02) Bằng chứng dữ liệu** (kèm thẻ KPI & bảng số liệu căn phải) → **(03) Phân tích & diễn giải** → **(04) Khuyến nghị hành động** → **(05) Giới hạn & trạng thái KPI** → **(06) Nguồn trích dẫn**.
3. **Chuyển trang liền mạch & Xuất biên bản:** Bạn có thể chuyển sang F1/F2/F3 để đối chiếu biểu đồ rồi quay lại trang G mà phiên trò chuyện vẫn giữ nguyên `100%`. Dùng nút **Tải báo cáo hội thoại (`.md`)** hoặc **Tải bằng chứng kiểm chứng (`.json`)** trên Sidebar để lưu hồ sơ họp.

---

## 4. Quy tắc Đọc Nhãn Quản trị & Giới hạn Bắt buộc

- **`BLOCKED` (Khóa cứng – Không tự suy diễn):** `KPI-08B` (*Unit Return Rate* — thiếu số lượng chiếc trả `return_qty`) và `KPI-21` (*POAS / Lợi nhuận quảng cáo* — thiếu giá vốn `COGS` và chi phí vận hành).
- **`PROXY` (Chỉ số đại diện):** `KPI-08C` (*Return Record Rate* — tính ở cấp bản ghi trả trên bảng tiền tổng hợp `CR-05 Pre-Agg`, `0` nhân bản dòng).
- **`CONDITIONAL` (Kết quả có điều kiện):** `KPI-20` (*KOL 7d Lift*) và mô phỏng ngân sách `Q8` (phụ thuộc giả định hệ số tăng thêm thực, không phải cam kết doanh thu chắc chắn).
- **Lưu ý bắt buộc về doanh thu (`orders.total_validated`):** Là giá trị tính toán theo công thức `subtotal - discount + shipping_fee` (đã xử lý `145` đơn bất thường `10×` theo `CR-06`), **chưa phải** số tiền thực thu đã đối soát với cổng thanh toán hoặc đối tác COD.
