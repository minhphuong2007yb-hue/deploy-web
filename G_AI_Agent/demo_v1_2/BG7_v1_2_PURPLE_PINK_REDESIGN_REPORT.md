# BÁO CÁO THIẾT KẾ LẠI GIAO DIỆN SAAS (PURPLE / PASTEL PINK) – `BG7 UI v1.2`

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục G – AI Agent (`BG7`)  
**Phiên bản giao diện mới:** `BG7 UI v1.2` *(Isolated Purple / Pastel Pink SaaS Package tại `G_AI_Agent/demo_v1_2/`)*  
**Ngày thực hiện:** `17/12/2026 05:05 UTC+7`  
**Trạng thái:** **`READY_FOR_REVIEW`** *(Không tự phê duyệt; giữ nguyên `BG7 v1.0 = APPROVED` và giữ nguyên `BG7 UI v1.1` không ghi đè)*

---

## 1. Bảo toàn Tuyệt đối Chức năng & Baseline Quản trị

1. **Tạo gói phiên bản độc lập (`G_AI_Agent/demo_v1_2/`):**
   - Tuyệt đối không sửa hoặc ghi đè `BG7 v1.0 APPROVED` (`13/13` tệp, bao gồm `G_AI_Agent/demo/chat_app.py`, `growth_assistant.py v1.1`, `data_query_tools.py v1.0`).
   - Tuyệt đối không sửa hoặc ghi đè `BG7 UI v1.1` (`4/4` tệp trong `G_AI_Agent/demo_v1_1/` khớp `100%` SHA-256).
   - Bảo toàn nguyên vẹn **`.streamlit/config.toml`** (thuộc baseline khóa SHA-256 của `BG6`) và **`132/132`** tệp baseline `BG1–BG9 APPROVED` (`0` mismatch).
2. **Bảo toàn `100%` logic phân tích & kiểm soát:**
   - Tái sử dụng trực tiếp ở chế độ chỉ đọc (`100% Read-Only`) toàn bộ `8` Data Query Tools (`T-01..T-08`), `Query Planner`, `PythonValidationLayer`, `Guardrails` (`KPI-08B = BLOCKED`, `KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`, `CR-05`, `CR-07`, `33` ngày `spend_vnd NULL`, disclaimer `orders.total_validated`), `Evidence & Citations`, `18` câu hỏi mẫu thuộc `5` nhóm chủ đề, xuất Markdown/JSON, xóa lịch sử và xử lý `Unknown Intent` gợi ý `3` câu hỏi gần nhất.

---

## 2. Hệ thống Thiết kế Giao diện Mới (`Purple / Pastel Pink SaaS Dashboard`)

| Thành phần UI | Thiết kế tại `BG7 UI v1.2` (`G_AI_Agent/demo_v1_2/chat_app_v1_2.py`) |
|---|---|
| **Hệ màu & Nền sáng** | Không dùng nền đen/dark mode hay màu neon. Nền trang tím rất nhạt (`#FAF8FF`), bề mặt thẻ trắng tinh (`#FFFFFF`), màu chủ đạo Tím SaaS (`#6D28D9` / `#7C3AED`), màu nhấn Hồng pastel (`#FDF2F8` / `#FBCFE8` / `#DB2777`), chữ xám chàm đậm độ tương phản cao (`#1E1B4B` / `#334155`). |
| **Typography** | Font `Plus Jakarta Sans` & `Inter` kèm chuỗi fallback hệ thống an toàn (`-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif`). |
| **Sidebar** | Nền chuyển sắc tím–hồng pastel dịu (`linear-gradient(168deg, #F3E8FF 0%, #FDF2F8 54%, #F6F2FF 100%)`), thẻ nhận diện thương hiệu `Coolmate Growth AI`, `5` nhóm `st.expander` chứa đủ `18` câu hỏi mẫu với icon đồng bộ; câu đang chọn tự động mở nhóm và nổi bật bằng nút `primary` tím–hồng kèm ký hiệu `✦` chữ trắng. |
| **Header & `4` Thẻ KPI Tổng quan** | Thẻ Header SaaS có viền đỉnh tím `#6D28D9`, nhãn phiên bản và `3` chip trạng thái (`100% Read-Only`, `8 Data Query Tools`, `PythonValidationLayer`). Ngay bên dưới là dải `4` thẻ KPI trắng có viền mảnh, bóng đổ nhẹ và thanh nhấn đỉnh tím–hồng hiển thị số liệu chuẩn từ `T-02` & `T-06` (Doanh thu thuần `36.593.494.000 VNĐ`, `1.973.412` phiên / CVR `3,14%`, Chi phí QC `4.549.501.000 VNĐ`, Tỷ lệ hoàn trả `9,14%`). |
| **Welcome Card (Empty State)** | Thẻ chào mừng hiện đại nền trắng bo góc `18px`, huy hiệu pastel tím–hồng, lưới `5` ô năng lực cân đối trên một hàng ngang ở màn hình Desktop và hộp hướng dẫn sử dụng nền hồng pastel `#FDF2F8`, đi kèm `5` nút khởi động nhanh. |
| **Khung Chat & Thẻ KPI theo Lượt** | Tách biệt rõ thẻ **Câu hỏi Người dùng** (nền tím–hồng nhạt bo góc `16px 16px 6px 16px`) và thẻ **Câu trả lời AI** (thẻ trắng bo góc `16px`, thanh tiêu đề gắn huy hiệu `PASS` / `REJECT_INSUFFICIENT_EVIDENCE` / `FAIL` đồng nhất cho cả lịch sử lẫn lượt mới, kèm các mini-card số liệu nổi bật trích trực tiếp từ `raw_metrics` của tool). |
| **Nút thao tác & Xuất báo cáo** | Đồng bộ hoàn toàn hệ màu tím/hồng cho cả `st.button` và `st.download_button`: trạng thái thường nền trắng viền tím nhạt, hover viền tím ánh hồng, trạng thái kích hoạt (`primary`) gradient tím–hồng chữ trắng `#FFFFFF`, trạng thái `disabled` viền nét đứt xám nhạt rõ ràng khi chưa có lịch sử. |
| **Thanh nhập câu hỏi & Responsive** | Thanh `st.chat_input` nền trắng tinh `#FFFFFF`, viền tím `#C4B5FD`, hiệu ứng focus ring tím mềm và nút gửi tròn tím–hồng. Responsive đa kích thước (`1440px`, `1024px`, `640px`), kiểm chứng DOM thực tế `scrollWidth == clientWidth == 1440` (`0` thanh cuộn ngang). |

---

## 3. Kết quả Kiểm thử Tự động & Kiểm chứng Trực quan (`8/8 PASS`)

Bằng chứng lưu tại `G_AI_Agent/demo_v1_2/bg7_v1_2_ui_test_evidence.json` (`0` exception, `reran_30_question_eval_suite = false`):

| Mã kiểm thử | Nội dung kiểm chứng | Kết quả | Chi tiết bằng chứng |
|---|---|---|---|
| **`T-UI-01`** | Empty State & SaaS Purple/Pink Layout: Header, `4` KPI Cards, Welcome Card, `18` câu mẫu & `5` nút khởi động | **`PASS`** | `0` exception; đủ biến CSS tím/hồng, `4` KPI cards, Guardrails/Disclaimer, `5` nhóm = `18` câu hỏi mẫu. |
| **`T-UI-02`** | Quick Prompts `5` nhóm chủ đề, trạng thái chọn nổi bật (`✦`) và phân biệt thẻ Chat Người dùng / AI | **`PASS`** | `0` exception; `5/5` nhóm đạt `PASS`, `active_selected_qid = bg_01` hiển thị nhãn `✦ ...`, Empty State tự ẩn. |
| **`T-UI-03`** | Hồi quy Guardrails (`KPI-08B BLOCKED`, `KPI-21 BLOCKED`, lọc ngoài kỳ `01/01/2026 CR-07`) | **`PASS`** | Bảo toàn `100%` quy tắc chặn & nhãn quản trị. |
| **`T-UI-04`** | Unknown Intent: Từ chối an toàn (`0` tự bịa số liệu), gợi ý `3` câu gần nhất & bấm chạy thành công | **`PASS`** | Trả về `OUT_OF_SCOPE_UNKNOWN` / `REJECT_INSUFFICIENT_EVIDENCE`, `0` số liệu tự bịa, bấm nút gợi ý trả về `PASS`. |
| **`T-UI-05`** | Unified Validation UI (`PASS`, `REJECT_INSUFFICIENT_EVIDENCE` và chặn cứng `FAIL` + `st.error`) | **`PASS`** | Không rò rỉ dữ liệu chưa kiểm chứng (`unverified_content_leaked = false`); hiển thị đủ `3` loại huy hiệu & `st.error`. |
| **`T-UI-06`** | Xuất Markdown (`.md`), Bằng chứng JSON (`.json`) và Reset lịch sử về Empty State | **`PASS`** | Xuất `22.275` B `.md` & `18.922` B `.json` (`12` lượt); bấm xóa lịch sử đưa hội thoại & trạng thái chọn về mặc định. |
| **`T-UI-07`** | Tính bất biến Baseline: **`132/132`** tệp `BG1–BG9 APPROVED` + **`4/4`** tệp `BG7 UI v1.1` khớp `100%` SHA-256 | **`PASS`** | `132/132` baseline dự án và `4/4` tệp `demo_v1_1/` không thay đổi bất kỳ byte nào. |
| **`T-UI-08`** | Kiểm chứng trực tiếp **`8/8`** Read-Only Data Query Tools (`T-01..T-08`) | **`PASS`** | Cả `8/8` công cụ trả về `status = OK` kèm nguồn trích dẫn hợp lệ. |

**Bằng chứng ảnh chụp màn hình Desktop thực tế (`1440×1080`, `scrollWidth = clientWidth = 1440`):**
1. `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_empty_state.png` (`492.076` bytes) — Màn hình Desktop trạng thái chào mừng (Empty State, Header, `4` KPI Cards, Sidebar gradient tím–hồng, Welcome Card `5` cột, nút xuất báo cáo `disabled`).
2. `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_active_chat.png` (`408.878` bytes) — Màn hình Desktop trạng thái hội thoại đang hoạt động (câu hỏi đang chọn nổi bật tím–hồng trên Sidebar, nút xuất `.md` bật sáng tím–hồng, thẻ Câu hỏi Người dùng, thẻ Câu trả lời AI gắn huy hiệu `PASS` và `4` thẻ KPI theo lượt).

---

## 4. Hướng dẫn Chạy Ứng dụng `BG7 UI v1.2`

Từ thư mục gốc dự án (`c:\Users\cong chua sofia\Downloads\COOLMATE`):

```powershell
streamlit run G_AI_Agent/demo_v1_2/chat_app_v1_2.py --server.port 8504
```

Chạy bộ kiểm thử tự động `BG7 UI v1.2`:

```powershell
python G_AI_Agent/demo_v1_2/test_bg7_v1_2_ui.py
```

---

## 5. Danh mục Tệp Bàn giao & Mã băm SHA-256 (`G_AI_Agent/demo_v1_2/`)

| Tệp bàn giao `BG7 UI v1.2` | Vai trò | Dung lượng (bytes) | SHA-256 | Trạng thái |
|---|---|---:|---|---|
| `G_AI_Agent/demo_v1_2/chat_app_v1_2.py` | Ứng dụng giao diện SaaS Purple/Pastel Pink `BG7 UI v1.2` | `52,146` | `c1653a33dd18bb3ab2609d8475aa8d63102fa48f40d64380a0ec953b20f570ee` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2/test_bg7_v1_2_ui.py` | Bộ kiểm thử hồi quy UI & `8` Data Query Tools (`T-UI-01..08`) | `20,852` | `950eb9e6414236ca5a77b48f5dcfdd76bc89db50227e812ad31eb0f65c538cfd` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2/bg7_v1_2_ui_test_evidence.json` | Bằng chứng kết quả kiểm thử tự động (`8/8 PASS`) | `6,241` | `bb242b9501f1730e6a8287dc68ccc6f0cf439b7c18c7e2632357aa7e5004a1d4` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_empty_state.png` | Ảnh chụp giao diện Desktop `1440×1080` – Empty State | `492,076` | `c87be92d5d405682df28d1bda90466a78661ef2cc88b22b085e85a5a27a2a672` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_active_chat.png` | Ảnh chụp giao diện Desktop `1440×1080` – Active Chat | `408,878` | `906287b5825de55f7b788c873ae53ba3f9f912c200de953b60b51f1d5f99644d` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2/BG7_v1_2_PURPLE_PINK_REDESIGN_REPORT.md` | Báo cáo thiết kế lại giao diện `BG7 UI v1.2` | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | `READY_FOR_REVIEW` |
