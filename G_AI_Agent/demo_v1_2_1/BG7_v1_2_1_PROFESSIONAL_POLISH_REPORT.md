# BÁO CÁO NÂNG CẤP GIAO DIỆN CHUYÊN NGHIỆP – `BG7 UI v1.2.1 (PROFESSIONAL EDITION)`

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục G – AI Agent (`BG7`)  
**Nguồn tham chiếu:** `G_AI_Agent/demo_v1_2/chat_app_v1_2.py` *(bảo toàn nguyên vẹn `6/6` tệp `v1.2`, không ghi đè)*  
**Thư mục phiên bản độc lập mới:** `G_AI_Agent/demo_v1_2_1/`  
**Ngày thực hiện:** `17/12/2026 05:47 UTC+7`  
**Trạng thái:** **`READY_FOR_REVIEW`** *(Chờ `USER – HITL APPROVAL`; không tự phê duyệt)*

---

## 1. Bảo toàn Nghiệp vụ & Tính Bất biến Baseline (`100%`)

- **Không ghi đè phiên bản cũ:**
  - `BG7 v1.0 APPROVED` (`13/13` tệp tại `G_AI_Agent/demo/`, `query_tools/`, `design_and_prompts/`, `evaluation_suite/`): khớp `100%` SHA-256.
  - `BG7 UI v1.1` (`4/4` tệp tại `G_AI_Agent/demo_v1_1/`): khớp `100%` SHA-256.
  - `BG7 UI v1.2` (`6/6` tệp tại `G_AI_Agent/demo_v1_2/`, bao gồm `2` ảnh chụp màn hình **Trước** nâng cấp): khớp `100%` SHA-256.
  - Toàn bộ dự án `BG1–BG9 APPROVED`: **`132/132`** mã băm SHA-256 bất biến (`0` mismatch).
- **Bảo toàn tuyệt đối logic nghiệp vụ:** Tái sử dụng chỉ đọc (`100% Read-Only`) `8` Data Query Tools `T-01..T-08`, `Query Planner`, `PythonValidationLayer`, `Guardrails` (`KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`, `CR-05`, `CR-07`, `33` ngày `spend_vnd NULL`, lưu ý `orders.total_validated`), `18` câu hỏi mẫu thuộc `5` nhóm nghiệp vụ, `Unknown Intent` top-3 gợi ý, xuất Markdown/JSON và đặt lại phiên.

---

## 2. Đối chiếu Tinh chỉnh Giao diện (`v1.2` → `v1.2.1 Professional Edition`)

| Khu vực | Phiên bản Trước (`v1.2`) | Phiên bản Sau (`v1.2.1 Professional Edition`) |
|---|---|---|
| **A. Header & Thanh Quản trị** | Thẻ Header cao, `2` hộp Guardrail & Disclaimer xếp chồng dọc chiếm nhiều diện tích đầu trang. | Thu gọn thành thanh Header điều hành một dòng (`1.26rem`, hiện rõ tên sản phẩm, mã `CM-GRW-DA-10`, kỳ dữ liệu và `4` huy hiệu đồng kích thước `24px` gồm `Chỉ đọc 100% Read-Only`); gộp Guardrails & Disclaimer thành dải `2` cột gọn gàng giúp toàn bộ màn hình chào mừng hiển thị trọn vẹn trong `1` khung nhìn Desktop. |
| **B. Sidebar** | Nút đang chọn dùng nền gradient đậm nguyên khối. | Tối ưu chiều rộng (`290px–330px`, hỗ trợ đóng/mở linh hoạt), nền chuyển sắc tím–hồng rất dịu; trạng thái câu hỏi đang chọn dùng nền tím–hồng phấn nhạt (`#F2ECFF → #FCEBF3`) kèm viền trái `#6D28D9` `4px` và ký hiệu `●` chữ tím đậm `#4C1D95` tinh tế, dễ đọc, không rực. |
| **C. KPI Cards** | Chiều cao thẻ phụ thuộc độ dài dòng mô tả. | Cố định cấu trúc Flexbox đồng nhất (`kpiCardHeights = [122px, 122px, 122px, 122px]` đo thực tế trên DOM ở cả Desktop & Laptop), căn lề chuẩn `tabular-nums`, gắn nhãn mã KPI (`KPI-05`, `KPI-01/03`, `KPI-09 Giữ 33 NULL`, `KPI-08A CR-05`). |
| **D. AI Response (`6` Khối Điều hành – Ưu tiên #1)** | Hiển thị toàn bộ câu trả lời dạng một luồng Markdown liền mạch `5` tiêu đề. | Tách thành **`6` thẻ điều hành độc lập** qua `st.container(border=True)`: **(01) Kết luận điều hành** (callout nổi bật viền trái tím); **(02) Bằng chứng dữ liệu** (kèm mini-cards KPI và **bảng dữ liệu chuẩn căn phải số liệu `tabular-nums`** cho so sánh kênh `T-03`, `7` nhóm trả hàng MECE `T-06`, kịch bản ngân sách `T-08`); **(03) Phân tích và diễn giải** (giải thích tiếng Việt rõ ràng các thuật ngữ chuyên môn) song hành cùng **(04) Khuyến nghị hành động** (viền hồng pastel); **(05) Giới hạn và trạng thái KPI** (gắn chip `BLOCKED`/`PROXY`/`CONDITIONAL`); **(06) Nguồn trích dẫn** (chip công cụ & tệp nguồn). |
| **E. Chat Input** | Khoảng đệm đáy ngắn dễ chạm thẻ cuối trên màn hình nhỏ. | Cố định mượt ở đáy vùng nội dung với khoảng đệm an toàn `5.5rem`, không che khuất thẻ `06 • Nguồn trích dẫn` trên cả Desktop (`1440×1080`) và Laptop (`1280×800`), bổ sung trạng thái `st.spinner` tiếng Việt rõ ràng khi xử lý. |
| **F. Typography & Micro-interactions** | Hover có `translateY(-1px)`. | Chuẩn hóa font `Inter` / `Plus Jakarta Sans` kèm fallback hệ thống, `tabular-nums` cho mọi con số; hiệu ứng hover/focus chỉ chuyển màu nền, viền và bóng đổ nhẹ (`0.14s ease`), loại bỏ hoàn toàn hiện tượng giật hoặc dịch chuyển bố cục. |

---

## 3. Bằng chứng Ảnh chụp Màn hình Trước / Sau (`Desktop` & `Laptop`)

- **Ảnh Trước nâng cấp (`v1.2` – bảo toàn tại `G_AI_Agent/demo_v1_2/screenshots/`):**
  1. `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_empty_state.png`
  2. `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_active_chat.png`
- **Ảnh Sau nâng cấp (`v1.2.1` – lưu tại `G_AI_Agent/demo_v1_2_1/screenshots/`):**
  1. `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_desktop_empty_state.png` (`1440×960`, `scrollWidth = clientWidth = 1440`, `kpiCardHeights = [122, 122, 122, 122]`) — Toàn cảnh Header thu gọn, `4` thẻ KPI bằng nhau, Welcome Card và `5` nút khởi động nhanh nằm gọn trên thanh Chat Input.
  2. `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_desktop_6block_response.png` (`1440×1080`, `scrollWidth = clientWidth = 1440`) — Câu trả lời phân tích đa kênh hiển thị rõ cấu trúc thẻ điều hành, bảng so sánh `7` kênh căn phải số liệu, công thức KaTeX và trạng thái chọn tinh tế `●` trên Sidebar.
  3. `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_laptop_1280x800.png` (`1280×800`, `scrollWidth = clientWidth = 1280`) — Kiểm chứng khung nhìn Laptop và cuộn nội dung dài xuống khối `03`, `04`, `05` (`BLOCKED`), `06` mà không bị thanh Chat Input che khuất.

---

## 4. Kết quả Kiểm thử Tự động (`8/8 PASS`) & Hướng dẫn Vận hành

Bằng chứng chi tiết tại `G_AI_Agent/demo_v1_2_1/bg7_v1_2_1_ui_test_evidence.json` (`0` exception, `reran_30_question_eval_suite = false`):
- **`T-UI-01`..`T-UI-06` (`6/6 PASS`):** Kiểm chứng Header thu gọn, `4` thẻ KPI đồng nhất, `18` câu hỏi mẫu `5` nhóm, cấu trúc **`6` khối AI Response**, bảng số liệu căn phải, hồi quy Guardrails (`KPI-08B`, `KPI-21`, `01/01/2026 CR-07`), Unknown Intent (`0` tự bịa số liệu + bấm gợi ý thành công), Unified Validation (`PASS`/`REJECT`/`FAIL`), xuất `.md`/`.json` và đặt lại phiên.
- **`T-UI-07` (`PASS`):** Đối chiếu **`132/132`** SHA-256 `BG1–BG9 APPROVED` + **`4/4`** `BG7 UI v1.1` + **`6/6`** `BG7 UI v1.2` khớp `100%`.
- **`T-UI-08` (`PASS`):** Kiểm chứng trực tiếp **`8/8`** Data Query Tools (`T-01..T-08`), bộ tách `6` khối và bộ tạo bảng dữ liệu chuẩn.

**Lệnh khởi chạy ứng dụng `BG7 UI v1.2.1` (cổng `8505`):**
```powershell
streamlit run G_AI_Agent/demo_v1_2_1/chat_app_v1_2_1.py --server.port 8505
```

---

## 5. Danh mục Tệp Bàn giao & Mã băm SHA-256 (`G_AI_Agent/demo_v1_2_1/`)

| Tệp bàn giao `BG7 UI v1.2.1` | Dung lượng (bytes) | SHA-256 | Trạng thái |
|---|---:|---|---|
| `G_AI_Agent/demo_v1_2_1/chat_app_v1_2_1.py` | `80,742` | `77c8147ff9ec1e3ca8a119ca316e91330be20d13d0bde3b983f163637d26aaf8` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_1/test_bg7_v1_2_1_ui.py` | `20,841` | `1eea96bced59b00fd1815bf7826924983ee76560aeca1d58a08d83938200e8e6` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_1/bg7_v1_2_1_ui_test_evidence.json` | `4,274` | `7ad4c11d4efbde85422faeac4670191984e9f9286d46be76b46708d9567367ea` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_desktop_empty_state.png` | `378,897` | `fa997a238c518164751fb98137ef5c50a6af17081655beb565d9fa117521edc6` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_desktop_6block_response.png` | `451,657` | `9b48dc631cdbb16c0537f77962bea3b569315968de5d571e42eb754d05598169` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_laptop_1280x800.png` | `258,164` | `6f6f08211f24b356f41b7e11253b317a86ab4603d966a696101b34917692b12b` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_2_1/BG7_v1_2_1_PROFESSIONAL_POLISH_REPORT.md` | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | `READY_FOR_REVIEW` |
