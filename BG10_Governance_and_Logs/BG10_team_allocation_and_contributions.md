# BG10 – BẢNG PHÂN CÔNG VÀ ĐÓNG GÓP THÀNH VIÊN

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Ngày cập nhật:** `17/12/2026` | **Trạng thái:** `READY_FOR_REVIEW` *(Đã điền đầy đủ danh sách 5 thành viên chính thức & tỷ trọng đóng góp do nhóm cung cấp; không tự tạo chữ ký, ngày giờ ký hoặc biên bản minh chứng nội bộ)*

---

## 1. Bảng Phân công Trách nhiệm Theo 8 Hạng mục (`A–H` & `BG10`)

> **Lưu ý quản trị về Người kiểm định (`Human Reviewer`):** Cột *"Người kiểm định dự kiến"* ghi nhận **phân công vai trò rà soát dự kiến** trong nhóm (luân phiên và **khác với Lead** của cùng hạng mục), **không** đồng nghĩa cá nhân đó đã ký duyệt nếu chưa có biên bản xác nhận thực tế. Mọi trạng thái `APPROVED` của `BG1–BG9` trong dự án đều căn cứ theo lịch sử xác nhận `USER – HITL` đã ghi nhận trong `DELIVERY_MANIFEST.md` và `BG10_AI_usage_log.md`.

| Mã | Hạng mục | Mã bàn giao | Thành viên phụ trách chính (`Lead`) | Thành viên hỗ trợ | Vai trò AI Agent | Người kiểm định dự kiến (`Planned Human Reviewer`) |
|---|---|---|---|---|---|---|
| **A** | Planning | `BG1` | **Vũ Thị Minh Phương** | Đào Thị Bảo Châu, Trần Quang Minh | Lập kế hoạch `Q1–Q8`, KPI Dictionary, Nghiên cứu thị trường, Mẫu 100 trả hàng, Kiểm toán `v1.1` | **Trần Quang Minh** |
| **B** | Data Discovery | `BG2` | **Trần Quang Minh** | Vũ Thị Minh Phương, Nguyễn Minh Hoàng | Profiling `10` bảng, ERD, Data Dictionary, Kiểm tra PK/FK, Đối soát & Dữ liệu ngoài | **Đào Thị Bảo Châu** |
| **C** | Data Cleaning | `BG3` | **Đào Thị Bảo Châu** | Lê Anh Khôi, Trần Quang Minh | Xây dựng Cleaning Rules, Working Copy Parquet, Quarantine `QT-01..06`, Pre-Agg `CR-05` & Validation Logs | **Nguyễn Minh Hoàng** |
| **D** | Advanced Analytics | `BG4` | **Nguyễn Minh Hoàng** | Lê Anh Khôi, Vũ Thị Minh Phương | Attribution, KOL/KOC, Funnel, Hỗ trợ gán nhãn/đánh giá phân loại trả hàng (`300` mẫu & Kappa) | **Lê Anh Khôi** |
| **E** | Business Diagnostics | `BG5` | **Lê Anh Khôi** | Nguyễn Minh Hoàng, Đào Thị Bảo Châu | Báo cáo `Q1–Q8`, Kiểm định/Mô hình thống kê `STAT-01..06`, Mô phỏng `Q8` & Phụ lục phương pháp | **Vũ Thị Minh Phương** |
| **F** | Dashboard | `BG6` | **Trần Quang Minh** | Lê Anh Khôi, Đào Thị Bảo Châu | Hỗ trợ chuẩn bị bảng tổng hợp, xây dựng `3` trang Streamlit & đối chiếu `10/10` chỉ tiêu | **Nguyễn Minh Hoàng** |
| **G** | AI Agent | `BG7` | **Nguyễn Minh Hoàng** | Vũ Thị Minh Phương, Lê Anh Khôi | Thiết kế kiến trúc, System Prompt, `8` Data Query Tools, Chạy bộ `30` câu kiểm thử & Demo `≤ 5` phút | **Đào Thị Bảo Châu** |
| **H** | Final Delivery | `BG8`, `BG9` | **Vũ Thị Minh Phương** | Trần Quang Minh, Đào Thị Bảo Châu, Nguyễn Minh Hoàng, Lê Anh Khôi | Dự thảo `4` sơ đồ luồng, `3` kịch bản mô phỏng, `5` hành động ưu tiên, Báo cáo tổng hợp (`.md`/`.docx`) & Slide `15` phút | **Lê Anh Khôi** |
| **BG10** | Governance & Logs | `BG10` | **Đào Thị Bảo Châu** | Toàn nhóm (`5` thành viên) | Ghi nhật ký `BG10_AI_usage_log.md` sau mỗi phiên, đồng bộ `DELIVERY_MANIFEST.md` & kiểm tra SHA-256 | **Vũ Thị Minh Phương** |

---

## 2. Bảng Tổng hợp Tỷ trọng Đóng góp (`5` Thành viên Chính thức)

> **Tuyên bố minh bạch:** Tỷ trọng dưới đây là **tỷ trọng do nhóm cung cấp để hoàn thiện hồ sơ hành chính**, không tự tạo bằng chứng đo lường khối lượng công việc thực tế ngoài hồ sơ xác nhận của nhóm.

| STT | Họ và tên thành viên | Vai trò Lead chính | Tỷ trọng đóng góp (%) | Trạng thái xác nhận nội bộ |
|---:|---|---|---:|---|
| 1 | **Vũ Thị Minh Phương** | Lead Hạng mục **A (`BG1`)** & **H (`BG8–BG9`)**; Reviewer dự kiến **E**, **BG10** | **`21,00%`** | Theo tỷ trọng nhóm cung cấp *(chưa kèm chữ ký cá nhân)* |
| 2 | **Trần Quang Minh** | Lead Hạng mục **B (`BG2`)** & **F (`BG6`)**; Reviewer dự kiến **A** | **`19,75%`** | Theo tỷ trọng nhóm cung cấp *(chưa kèm chữ ký cá nhân)* |
| 3 | **Đào Thị Bảo Châu** | Lead Hạng mục **C (`BG3`)** & **BG10**; Reviewer dự kiến **B**, **G** | **`19,75%`** | Theo tỷ trọng nhóm cung cấp *(chưa kèm chữ ký cá nhân)* |
| 4 | **Nguyễn Minh Hoàng** | Lead Hạng mục **D (`BG4`)** & **G (`BG7`)**; Reviewer dự kiến **C**, **F** | **`19,75%`** | Theo tỷ trọng nhóm cung cấp *(chưa kèm chữ ký cá nhân)* |
| 5 | **Lê Anh Khôi** | Lead Hạng mục **E (`BG5`)**; Hỗ trợ kỹ thuật **C, D, F, G, H**; Reviewer dự kiến **D**, **H** | **`19,75%`** | Theo tỷ trọng nhóm cung cấp *(chưa kèm chữ ký cá nhân)* |
| | **Tổng cộng (`5` thành viên)** | | **`100,00%`** | **Khớp đúng `100%`** |

---

## 3. Quy tắc Quản trị & Điểm Cần Nhóm Xác nhận Trước Khi Nộp LMS

1. Mọi thành viên tham gia kiểm định, gán nhãn Gold Standard (`300` mẫu ở `BG4`), xây dựng Dashboard (`BG6`), nghiệm thu AI Agent (`BG7`) hoặc rà soát `BG8–BG9` chỉ được ghi nhận là đã phê duyệt chính thức (`APPROVED`) khi có xác nhận thực tế theo quy trình **Human-in-the-Loop (HITL)**.
2. **Mục còn cần nhóm xác nhận trước khi tải lên LMS:**
   - Nhóm rà soát lại sự phân công vai trò Lead / Hỗ trợ / Reviewer dự kiến giữa 5 thành viên cho phù hợp với thực tế phân chia nội bộ của nhóm.
   - Các thành viên tự ký xác nhận hoặc lưu minh chứng đồng thuận nội bộ về tỷ trọng (`21%` + `4 × 19,75%` = `100%`) theo quy định môn học (nếu giảng viên/LMS yêu cầu).
