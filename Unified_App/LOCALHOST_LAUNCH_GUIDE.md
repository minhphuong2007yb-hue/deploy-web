# HƯỚNG DẪN KHỞI CHẠY LOCALHOST THỐNG NHẤT (`http://localhost:8500`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Phiên bản:** `Unified App v1.0` *(Tích hợp `BG6 Marketing Dashboard` + `BG7 AI Growth Assistant`)*

---

## 1. Yêu cầu Môi trường

- **Hệ điều hành:** Windows / macOS / Linux (đã kiểm chứng trên Windows, Python `3.12`).
- **Thư viện bắt buộc:** `streamlit >= 1.68.0`, `plotly >= 7.2.0`, `pandas >= 3.1.1`, `pyarrow >= 26.0.1`.
- **Thư mục làm việc (`Working Directory`):** Phải đứng tại thư mục gốc dự án `COOLMATE` (nơi chứa `F_Dashboard/`, `G_AI_Agent/`, `D_Advanced_Analytics/`, `E_Business_Diagnostics/` và `Unified_App/`).

---

## 2. Khởi động Ứng dụng Tích hợp Từ Một Lệnh Duy nhất (Cổng `8500`)

Mở PowerShell hoặc Terminal tại thư mục gốc dự án và chạy đúng **1 lệnh duy nhất**:

```powershell
streamlit run Unified_App/unified_app.py --server.port 8500
```

Sau khi máy chủ hiển thị thông báo `You can now view your Streamlit app in your browser`, mở trình duyệt tại:

- **URL truy cập chính thức:** `http://localhost:8500`

*(Toàn bộ 5 phân khu — Tổng quan, 3 trang Marketing Dashboard F và AI Growth Assistant G — vận hành chung trên một tiến trình Streamlit duy nhất, không cần chạy 2 cổng riêng lẻ và không sử dụng `iframe`).*

---

## 3. Lệnh Chạy Bộ Kiểm thử Nghiệm thu & Đối soát Tự động

Để kiểm tra tự động toàn bộ `5` trang, bộ lọc thời gian, chuyển trang bảo toàn hội thoại AI, xuất `.md`/`.json`, đối soát `10/10` chỉ tiêu với `BG5` và kiểm tra tính bất biến `132/132` mã băm SHA-256:

```powershell
python Unified_App/test_unified_app.py
```

---

## 4. Xử lý Sự cố Thường gặp

1. **Cổng `8500` đang bận bởi phiên chạy trước:** Đóng cửa sổ Terminal cũ hoặc kiểm tra tiến trình bằng lệnh PowerShell `Get-NetTCPConnection -LocalPort 8500 -ErrorAction SilentlyContinue` rồi khởi chạy lại lệnh mục 2.
2. **Lỗi `ModuleNotFoundError`:** Đảm bảo bạn đang đứng đúng ở thư mục gốc `COOLMATE` trước khi gọi `streamlit run Unified_App/unified_app.py --server.port 8500`.
3. **Bảo toàn dữ liệu gốc:** Ứng dụng chạy ở chế độ **`100% Read-Only`**, không ghi hay sửa bất kỳ tệp nào trong `F_Dashboard/`, `G_AI_Agent/demo/`, `data/cleaned/` hay `10` CSV gốc.
