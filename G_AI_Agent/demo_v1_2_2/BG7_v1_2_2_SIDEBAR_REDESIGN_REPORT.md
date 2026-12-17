# BÁO CÁO NÂNG CẤP SIDEBAR – COOLMATE AI GROWTH ASSISTANT (`BG7 UI v1.2.2`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục G – AI Agent (`BG7`)  
**Tệp nguồn tham chiếu thực tế:** `G_AI_Agent/demo_v1_2_1/chat_app_v1_2_1.py` *(bảo toàn nguyên vẹn `7/7` tệp `v1.2.1`, không ghi đè)*  
**Thư mục phiên bản độc lập mới:** `G_AI_Agent/demo_v1_2_2/`  
**Ngày thực hiện:** `17/12/2026 13:20 UTC+7`  
**Trạng thái:** **`READY_FOR_REVIEW`** *(Chờ `USER – HITL APPROVAL`; không tự phê duyệt)*

---

## 1. Phạm vi Thay đổi & Nguyên tắc Bảo toàn (`100%` Chỉ Nâng cấp Sidebar)

- **Phạm vi cô lập tuyệt đối:** Chỉ nâng cấp khu vực điều hướng **Sidebar** (`[data-testid="stSidebar"]` và khối `with st.sidebar:`). Toàn bộ phần thân ứng dụng chính (Header thu gọn, `4` thẻ KPI đồng chiều cao `122px`, dải Guardrails/Disclaimer, Welcome Card, bộ kết xuất **`6` khối AI Response** kèm bảng số liệu căn phải và thanh Chat Input) được giữ nguyên `100%` từ phiên bản `v1.2.1`.
- **Bảo toàn dữ liệu, công cụ & câu hỏi mẫu:**
  - `18` câu hỏi mẫu thuộc `5` nhóm nghiệp vụ khớp từng ký tự (`QUICK_PROMPT_GROUPS == V121_PROMPT_GROUPS`).
  - Không sửa `8` Data Query Tools (`T-01..T-08`), `Query Planner`, `Guardrails`, `PythonValidationLayer`, `Evidence/Citation` và quy trình `HITL`.
  - Bảo toàn **`132/132`** mã băm SHA-256 baseline `BG1–BG9 APPROVED` (gồm `13/13` tệp `BG7 v1.0`), `4/4` tệp `v1.1`, `6/6` tệp `v1.2` và `7/7` tệp `v1.2.1`.

---

## 2. Chi tiết `10` Hạng mục Thiết kế Sidebar `v1.2.2`

| STT | Yêu cầu thiết kế | Thực thi tại `G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py` |
|---:|---|---|
| **1** | **Nền gradient tím chủ đạo + hồng pastel** | Gradient tím SaaS sâu (`#3B0764 → #4C1D95 → #5B21B6 → #6D28D9`) kết hợp `2` lớp ánh hồng pastel tinh tế (`rgba(251, 207, 232, 0.28)` ở đỉnh và `rgba(244, 114, 182, 0.18)` ở chân Sidebar). |
| **2** | **Khu vực Logo & Tên `COOLMATE AI`** | Khối nhận diện `.sb-brand-box` riêng biệt ở đầu Sidebar gồm biểu trưng SVG vector đồ thị tăng trưởng trên nền vuông bo góc `10px` (`38×38px`) và tiêu đề **`COOLMATE AI`** (`Growth Analytics • v1.2.2`). |
| **3** | **Khu vực trạng thái `Read-only` riêng** | Thẻ trạng thái độc lập `.sb-readonly-card` ngay dưới khu vực thương hiệu: icon ổ khóa vector, tiêu đề **`READ-ONLY MODE`** (*Chế độ Chỉ đọc • Khóa chuẩn BG1–BG6*) và huy hiệu trạng thái `● SAFE` hồng pastel. |
| **4** | **`3` Nhóm chức năng có tiêu đề chuẩn** | Phân tách mạch lạc bằng tiêu đề in hoa `.sb-sec-heading` kèm icon vector `13×13px`: **`TỔNG QUAN`** (`Bàn làm việc Tổng quan`, `Phiên Hội thoại`), **`TRUY VẤN PHÂN TÍCH`** (`5` nhóm × `18` câu hỏi mẫu), **`CÔNG CỤ`** (`Tải báo cáo .md`, `Tải bằng chứng .json`, `Đặt lại phiên hội thoại`). |
| **5** | **Hệ thống Icon đồng bộ** | Thay thế toàn bộ emoji rời rạc trên Sidebar bằng bộ **Material Symbols / Vector SVG đơn sắc** đồng nhất kích thước, độ dày nét và tông màu hồng phấn `#FBCFE8` (khi chưa chọn) / hồng đậm `#DB2777` (khi đang chọn). |
| **6** | **Trạng thái Đang chọn nổi bật** | Mục đang chọn chuyển sang **nền sáng trắng–hồng phấn** (`#FFFFFF → #FDF2F8`), **chữ tím đậm `#4C1D95` in đậm**, thanh chỉ báo dọc `4px` màu hồng `#F472B6` bên trái và icon chỉ báo trạng thái `:material/radio_button_checked:`. |
| **7** | **Hiệu ứng Hover mượt, `0` giật bố cục** | Hover làm sáng nhẹ nền kính mờ (`rgba(255,255,255,0.17)`), viền hồng pastel và trượt nhẹ `padding-left` trong `box-sizing: border-box` (`0.15s ease`), cố định `min-height: 2.28rem` nên tuyệt đối không làm xê dịch chiều cao hay giật layout. |
| **8** | **Khoảng cách, lề, chiều rộng & cỡ chữ** | Cố định chiều rộng mở rộng chuẩn `314px` (`306px–322px`), lề ngang đồng bộ `0.92rem`, khoảng cách nhóm `12px`, cỡ chữ mục điều hướng `0.80rem–0.81rem` nhất quán từ đầu đến cuối Sidebar. |
| **9** | **Thu gọn / Mở rộng Sidebar ổn định** | Tinh chỉnh nút thu gọn (`<<` `stSidebarCollapseButton`) luôn hiển thị rõ trên góc phải đỉnh Sidebar và nút mở rộng (`>>` `stExpandSidebarButton`) viền tím nổi bật khi thu gọn; đóng/mở giữ nguyên `100%` lịch sử hội thoại. |
| **10** | **Responsive Desktop & Laptop** | Kiểm chứng thực tế trên Desktop (`1440×1020`, cả mở rộng & thu gọn) và Laptop (`1280×800`): `scrollWidth == clientWidth` (`0` thanh cuộn ngang, không tràn chữ). |

---

## 3. Kết quả Kiểm thử Tự động & Kiểm chứng Trực quan (`8/8 PASS`)

Bằng chứng chi tiết tại `G_AI_Agent/demo_v1_2_2/bg7_v1_2_2_ui_test_evidence.json` (`0` exception, `reran_30_question_eval_suite = false`):

- **`T-UI-01` (`PASS`):** Xác nhận khu vực thương hiệu `COOLMATE AI`, khu vực `READ-ONLY MODE` riêng, đủ `3` tiêu đề nhóm `TỔNG QUAN` / `TRUY VẤN PHÂN TÍCH` / `CÔNG CỤ` và `18` câu hỏi mẫu bất biến `100%`.
- **`T-UI-02` (`PASS`):** Kiểm tra điều hướng xuyên `5` nhóm câu hỏi mẫu, cập nhật chính xác icon chỉ báo trạng thái đang chọn (`:material/radio_button_checked:`), chuyển đổi qua lại `Bàn làm việc Tổng quan` ↔ `Phiên Hội thoại (5 lượt)` giữ nguyên `100%` lịch sử `10` thông điệp và `6` khối trả lời AI.
- **`T-UI-03`..`T-UI-06` (`4/4 PASS`):** Hồi quy Guardrails (`KPI-08B`, `KPI-21`, `01/01/2026 CR-07`), Unknown Intent (tự động kích hoạt mục `Phiên Hội thoại` trên Sidebar + chạy gợi ý thành công), Unified Validation (`PASS`/`REJECT`/`FAIL`) và nhóm `CÔNG CỤ` (xuất `.md`, `.json`, đặt lại phiên khôi phục trạng thái chọn về `Bàn làm việc Tổng quan`).
- **`T-UI-07` (`PASS`):** Đối chiếu **`132/132`** SHA-256 `BG1–BG9 APPROVED` + **`4/4`** `v1.1` + **`6/6`** `v1.2` + **`7/7`** `v1.2.1` khớp `100%`.
- **`T-UI-08` (`PASS`):** Cả `8/8` Read-Only Data Query Tools (`T-01..T-08`) hoạt động chính xác.

**Bằng chứng ảnh chụp Sidebar trạng thái Mở rộng & Thu gọn:**
1. `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_expanded_desktop.png` (`1440×1020`, `scrollWidth = clientWidth = 1440`) — Sidebar **Mở rộng** trên Desktop: hiển thị rõ logo `COOLMATE AI`, thẻ `READ-ONLY MODE • SAFE`, `3` nhóm `TỔNG QUAN` / `TRUY VẤN PHÂN TÍCH` / `CÔNG CỤ`, mục đang chọn nền trắng chữ tím đậm kèm chỉ báo hồng và nút thu gọn `<<`.
2. `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_collapsed_desktop.png` (`1440×1020`, `scrollWidth = clientWidth = 1440`, `conversationPreserved = true`) — Sidebar **Thu gọn** trên Desktop: nút mở rộng `>>` góc trên bên trái rõ nét, vùng nội dung `6` khối AI tự căn giữa rộng rãi, bảo toàn nguyên vẹn câu trả lời.
3. `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_expanded_laptop_1280x800.png` (`1280×800`, `scrollWidth = clientWidth = 1280`, `conversationPreservedAfterReExpand = true`) — Mở rộng lại Sidebar trên màn hình **Laptop `1280×800`**, xác nhận thu gọn → mở rộng không làm mất trạng thái hội thoại hay trạng thái mục đang chọn.

---

## 4. Hướng dẫn Khởi chạy & Danh mục SHA-256 (`G_AI_Agent/demo_v1_2_2/`)

```powershell
streamlit run G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py --server.port 8506
```

| Tệp bàn giao `BG7 UI v1.2.2` | Dung lượng (bytes) | SHA-256 | Trạng thái |
|---|---:|---|---|
| `G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py` | `97,302` | `38bb00bf3df772b6f4593eb63d8270622340b983c839206ce3e2f1e0d145d202` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_2/test_bg7_v1_2_2_ui.py` | `20,152` | `b6696acec5d4b765bd0f40fedb981cf273798236917e41c84ba2eec3fb18899e` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_2/bg7_v1_2_2_ui_test_evidence.json` | `4,155` | `abbeef371bb5f0015d359c8faab5b3e3a1a8a1351b4f6e06156196e733faeb80` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_expanded_desktop.png` | `637,643` | `4698240e75976e0254bffc3ec5914f571a07a6b7a7cbf164540e11a46b1d59a3` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_collapsed_desktop.png` | `336,859` | `6bbcca7986ba4f9e1a96be8d730d36b4301c94a2e13dc24bb4a8c398a8449f44` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_expanded_laptop_1280x800.png` | `488,146` | `dd83afe37f4f92a31a2a6e144bde1200507058f5a85c43d7bcc6e95c54f36ca0` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_2/BG7_v1_2_2_SIDEBAR_REDESIGN_REPORT.md` | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | `READY_FOR_REVIEW` |
