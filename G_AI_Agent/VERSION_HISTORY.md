# LỊCH SỬ PHIÊN BẢN – HẠNG MỤC G: AI AGENT (`BG7`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Quy tắc quản trị:** Thực thi theo giai đoạn (Phase 1 Design → Phase 2–4 Implementation); không tự phê duyệt; bảo toàn `106/106` tệp baseline `BG1–BG6 APPROVED` và giữ `BG8–BG9 = NOT_STARTED [LOCKED]`.

| Giai đoạn / Sản phẩm | Phiên bản | Ngày cập nhật | Thư mục lưu trữ | Lý do & Tóm tắt thực hiện | Trạng thái |
|---|---|---|---|---|---|
| **BG7 – Phase 1: Architecture & Design** | `v1.0` | `17/12/2026 00:26` | `G_AI_Agent/design_and_prompts/` | Bản thiết kế kiến trúc ban đầu (SHA-256 lịch sử: `7af70674f2d5b1ddafef1ebedfbc03fda21104a7f3ce6cd5a726699c2610cf2e`). Final Design Audit yêu cầu bổ sung `v1.1` (NEEDS_REVISION). | **SUPERSEDED (Lịch sử)** |
| **BG7 – Phase 1: Architecture & Design** | `v1.1` *(Targeted Revision)* | `17/12/2026 00:57` | `G_AI_Agent/design_and_prompts/` | **HITL APPROVED (`USER – HITL 17/12/2026 00:57 UTC+7`):** Đạt Final Acceptance Audit `5/5 PASS` (8 tools `T-01..T-08`, chuẩn `Python Validation Layer`, bảng `Recommendation Mapping` 6 nhóm, 30 test cases `TC-01..TC-30` đủ 4 cột & quy định Demo). Khóa SHA-256 baseline `f7eb26464840...`; mở khóa `BG7 Phase 2`. | **`APPROVED`** *(USER – HITL)* |
| **BG7 – Phase 2: System Prompt, Data Query Tools & Guardrails** | `v1.0` *(Lock)* → `v1.1` *(Fix `ERR-01..03`)* | `17/12/2026 01:28` | `G_AI_Agent/design_and_prompts/`; `G_AI_Agent/query_tools/` | **HITL APPROVED (`USER – HITL`):** `BG7_system_prompt.md` & `data_query_tools.py` (`v1.0`, `17/12/2026 01:23`); `growth_assistant.py` (`v1.1`, `17/12/2026 01:28`, khóa SHA-256 `75a7c661622f...`). | **`APPROVED`** *(USER – HITL)* |
| **BG7 – Phase 3: Evaluation Suite (30 câu `TC-01..TC-30`), Run 1, Error Analysis & Run 2** | `v1.0` | `17/12/2026 01:28` | `G_AI_Agent/evaluation_suite/` | **HITL APPROVED (`USER – HITL 17/12/2026 01:28 UTC+7`):** Final Acceptance Audit `5/5 PASS`; khóa SHA-256 toàn bộ `7/7` tệp Phase 3 (`Run 1: 9/30` → `Run 2: 30/30 PASS`, `7/7` Guardrail Trap PASS) cùng `growth_assistant.py v1.1`. Mở khóa `BG7 Phase 4 – Demo`. | **`APPROVED`** *(USER – HITL)* |
| **BG7 – Phase 4: Standalone Chat Demo UI & Kịch bản Demo `≤ 5` phút** | `v1.0` | `17/12/2026 01:38` | `G_AI_Agent/demo/` | **HITL APPROVED (`USER – HITL 17/12/2026 01:38 UTC+7`):** Final Acceptance Audit `4/4 PASS`; khóa SHA-256 `chat_app.py` (`31575f709814...`) và `BG7_demo_script_5min.md` (`7a29d6fb52f3...`). Ghi nhận và bảo toàn 2 giới hạn môi trường (`AUD-BG7-01`: chưa có `.mp4` do môi trường thiếu `ffmpeg`/`cv2`/`moviepy`/`playwright`, không tạo video giả; `AUD-BG7-02`: kiểm thử qua `Streamlit AppTest` `13` thao tác UI / `0` exception, chưa kiểm thử trực quan trên trình duyệt thật). **Đóng cổng `BG7 = APPROVED` (`13/13` tệp khóa SHA-256) và mở khóa Hạng mục H (`BG8–BG9` theo thứ tự Stage-Gate).** | **`APPROVED`** *(USER – HITL)* |
| **BG7 – UI Upgrade Package: Coolmate Growth Assistant UI `v1.1` *(Isolated)*** | `v1.1` | `17/12/2026 03:43` | `G_AI_Agent/demo_v1_1/` | Nâng cấp giao diện trong thư mục độc lập `G_AI_Agent/demo_v1_1/` (bảo toàn `100%` `BG7 v1.0 = APPROVED` `13/13` tệp và `132/132` baseline `BG1–BG9`, không sửa `chat_app.py`/`growth_assistant.py`/`data_query_tools.py`, không chạy lại 30 test đánh giá cũ): (1) Empty State tiếng Việt + 5 nút khởi động nhanh; (2) Quick Prompts phân 5 nhóm chủ đề (`18` câu); (3) Export `.md` & bằng chứng `.json`; (4) Unified Validation UI (`PASS`/`FAIL`/`REJECT_INSUFFICIENT_EVIDENCE`) đồng nhất cả lịch sử & câu mới; (5) Unknown Intent gợi ý top-3 câu hỏi gần nhất (`0` tự tạo số liệu); (6) Nền trắng, xanh Coolmate, responsive. Kiểm thử `Streamlit AppTest` `T-UI-01..07` đạt **`7/7 PASS`**. Chờ `USER – HITL` xem xét. | `READY_FOR_REVIEW` |
| **BG7 – Visual Redesign Package: Modern SaaS Purple / Pastel Pink Dashboard UI `v1.2` *(Isolated)*** | `v1.2` | `17/12/2026 05:05` | `G_AI_Agent/demo_v1_2/` | Thiết kế lại giao diện theo phong cách SaaS Dashboard hiện đại Tím (`#6D28D9`) / Hồng pastel (`#FDF2F8`, `#DB2777`) trên nền trắng–tím rất nhạt (`#FAF8FF`), font `Plus Jakarta Sans`/`Inter` kèm fallback an toàn, tạo gói độc lập tại `G_AI_Agent/demo_v1_2/` (không ghi đè `BG7 UI v1.1` `4/4` tệp, không sửa `BG7 v1.0 APPROVED` `13/13` tệp, bảo toàn `132/132` baseline `BG1–BG9`): Sidebar gradient tím–hồng + nổi bật câu đang chọn (`✦`), Header + `4` thẻ KPI trắng, Welcome Card `5` cột, thẻ Chat Người dùng / AI tách biệt kèm mini-cards KPI theo lượt, đồng bộ nút xuất `.md`/`.json` & thanh chat input hiện đại. Kiểm thử `T-UI-01..T-UI-08` đạt **`8/8 PASS`** (`7` UI tests + `8/8` Data Query Tools `T-01..T-08`), kèm `2` ảnh chụp màn hình Desktop `1440×1080` (`scrollWidth == clientWidth == 1440`). Chờ `USER – HITL` xem xét. | `READY_FOR_REVIEW` |
| **BG7 – UI Polish Package: Professional SaaS Analytics Edition `v1.2.1` *(Isolated)*** | `v1.2.1` | `17/12/2026 05:47` | `G_AI_Agent/demo_v1_2_1/` | Tinh chỉnh giao diện lên bản chuyên nghiệp `v1.2.1` từ nguồn `G_AI_Agent/demo_v1_2/chat_app_v1_2.py`, lưu độc lập tại `G_AI_Agent/demo_v1_2_1/` (bảo toàn `6/6` tệp `v1.2`, `4/4` tệp `v1.1`, `13/13` tệp `BG7 v1.0 APPROVED` và `132/132` baseline `BG1–BG9`): (A) Header một dòng gọn gàng + badge `100% Read-Only` đồng kích thước `24px`; (B) Sidebar tối ưu tỷ lệ, trạng thái chọn `●` tinh tế không rực; (C) `4` KPI Cards đồng chiều cao tuyệt đối (`122px`), `tabular-nums`; (D) **AI Response tách chuẩn `6` khối thẻ độc lập** (`01 Kết luận điều hành`, `02 Bằng chứng dữ liệu` + mini-cards + bảng số liệu căn phải, `03 Phân tích & diễn giải`, `04 Khuyến nghị hành động`, `05 Giới hạn & trạng thái KPI`, `06 Nguồn trích dẫn`); (E–F) Chat input cố định đáy `5.5rem` không che thẻ trên cả Desktop (`1440px`) & Laptop (`1280×800`), micro-interactions `0` giật bố cục. Kiểm thử `T-UI-01..T-UI-08` đạt **`8/8 PASS`**, kèm `3` ảnh chụp Sau đối chiếu `2` ảnh Trước. Chờ `USER – HITL APPROVAL`. | `READY_FOR_REVIEW` |
| **BG7 – Sidebar Redesign Package: Premium SaaS Navigation Rail `v1.2.2` *(Isolated)*** | `v1.2.2` | `17/12/2026 13:20` | `G_AI_Agent/demo_v1_2_2/` | Chỉ nâng cấp riêng khu vực **Sidebar** từ tệp nguồn `G_AI_Agent/demo_v1_2_1/chat_app_v1_2_1.py`, lưu độc lập tại `G_AI_Agent/demo_v1_2_2/` (bảo toàn `7/7` tệp `v1.2.1`, `6/6` tệp `v1.2`, `4/4` tệp `v1.1`, `13/13` tệp `BG7 v1.0 APPROVED`, `132/132` baseline `BG1–BG9` và giữ nguyên `100%` phần trả lời `6` khối AI + `18` câu hỏi mẫu): (1) Nền gradient tím chủ đạo (`#3B0764 → #6D28D9`) điểm nhấn hồng pastel; (2) Khu vực logo SVG & tên `COOLMATE AI`; (3) Khu vực trạng thái `READ-ONLY MODE • SAFE` riêng; (4) `3` nhóm tiêu đề `TỔNG QUAN`, `TRUY VẤN PHÂN TÍCH`, `CÔNG CỤ`; (5–8) Bộ icon Material/SVG đơn sắc đồng bộ, mục đang chọn nền trắng–hồng phấn chữ tím đậm `#4C1D95` + chỉ báo `:material/radio_button_checked:`, hover mượt `0` giật layout; (9–10) Nút thu gọn/mở rộng ổn định bảo toàn trạng thái hội thoại trên Desktop (`1440px`) & Laptop (`1280×800`). Kiểm thử `T-UI-01..T-UI-08` đạt **`8/8 PASS`**, kèm `3` ảnh chụp Mở rộng & Thu gọn. Chờ `USER – HITL APPROVAL`. | `READY_FOR_REVIEW` |
| **BG7 – Query Routing, Live Parquet Engine & Execution Trace (`Backend v1.2` + `UI v1.3`) *(Isolated)*** | `Backend v1.2` / `UI v1.3` | `17/12/2026 15:00` | `G_AI_Agent/query_tools_v1_2/`; `G_AI_Agent/demo_v1_3/` | Khắc phục dứt điểm lỗi `TEST A == TEST B` (che khuất nhánh `"2025" in q` và bảng tổng hợp tĩnh không lọc theo Quý/Tháng/Chiều dữ liệu), bảo toàn nguyên vẹn `13/13` tệp `BG7 v1.0 APPROVED` & `132/132` baseline `BG1–BG9`: (1) Xây dựng `query_planner.py` bóc tách Quý (`Q1..Q4`), Tháng, Năm, So sánh đa kỳ, Chiều `device/city/cust_type/is_supersale` và chặn chủ đề ngoại vi (Shopee/TikTok Shop...); (2) Bổ sung công cụ **T-09 (`execute_live_analytical_query`)** đọc trực tiếp **Read-Only** từ `data/cleaned/phase3_ckpt03/*.parquet` kèm `ParameterizedQueryCache` (khóa SHA-256 đủ tham số) & `PythonValidationLayerV12`; (3) Ghi `Execution ID` & 14 trường `ExecutionTrace` cho từng lượt (`execution_traces_v1_2.jsonl`); (4) Đạt **`8/8 PASS`** (`AC-01..AC-08`), `30/30 TC` không hồi quy, kiểm chứng DOM Chrome thật tại cổng `8500`. Chờ `USER – HITL APPROVAL`. | `READY_FOR_REVIEW` |

---

## Sổ Đăng ký Mã băm SHA-256 `BG7 Phase 1 v1.1` (`APPROVED` – Khóa Baseline)

| Tệp bàn giao `BG7 Phase 1` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/design_and_prompts/BG7_agent_architecture.md` | `v1.1` *(Locked)* | **`APPROVED`** | `60,787` | `f7eb26464840a7fa23e1de2a00bc4829570fa3175b0815772fcb26c0d176658d` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 Phase 2` (`APPROVED` – Khóa Baseline)

| Tệp bàn giao `BG7 Phase 2` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/design_and_prompts/BG7_system_prompt.md` | `v1.0` *(Locked)* | **`APPROVED`** | `8,111` | `e4bf9fd504240ef09c332d56b28afe6980b16bfff1d437d4e83bfe06ff789a12` |
| `G_AI_Agent/query_tools/data_query_tools.py` | `v1.0` *(Locked)* | **`APPROVED`** | `49,204` | `8f06efb2e625cacb9a393e6bbf722182df788faa1c361f88ff8d6d66b0a03c4c` |
| `G_AI_Agent/query_tools/growth_assistant.py` | `v1.1` *(Locked)* | **`APPROVED`** | `37,810` | `75a7c661622f5aa5a23f7ea81bdc1b1c48ac2af51a3abbba98effa22c9294286` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 Phase 3 v1.0` (`APPROVED` – Khóa Baseline)

| Tệp bàn giao `BG7 Phase 3` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/evaluation_suite/BG7_test_suite_30_questions.csv` | `v1.0` *(Locked)* | **`APPROVED`** | `18,623` | `2adbe3c258aeb9d069ce05c0e5f5fe35bf22ef20b0004c775eba7401175dd150` |
| `G_AI_Agent/evaluation_suite/run_bg7_eval.py` | `v1.0` *(Locked)* | **`APPROVED`** | `9,565` | `63644813929e1ec8958d0be5761fccafa4afc72b393bae5d7eca77acfa89f42f` |
| `G_AI_Agent/evaluation_suite/bg7_run1_results.json` | `v1.0` *(Locked)* | **`APPROVED`** | `24,944` | `b82da23ef1dd4dcdf92152f22ccb855d4c49960e2379f7ddd4ebc1698b26acf8` |
| `G_AI_Agent/evaluation_suite/BG7_test_run_1.md` | `v1.0` *(Locked)* | **`APPROVED`** | `5,334` | `21d37464306326c03b640cc82a660120c2bad2559493f9775da2625848f4da29` |
| `G_AI_Agent/evaluation_suite/BG7_error_analysis_and_fixes.md` | `v1.0` *(Locked)* | **`APPROVED`** | `3,548` | `f8158184497cab596999ac8655723dcbb746d8670d3a319fe35386ef1dd5f710` |
| `G_AI_Agent/evaluation_suite/bg7_run2_results.json` | `v1.0` *(Locked)* | **`APPROVED`** | `22,884` | `4a321dfee134d9f182e9775073ac0d59fad71db5b68932c38935ad854dde53a9` |
| `G_AI_Agent/evaluation_suite/BG7_test_run_2.md` | `v1.0` *(Locked)* | **`APPROVED`** | `5,534` | `299f9019b85e5ff52a0ceff6a9196828aa1706607f74c797eb15fb3d2a21b07a` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 Phase 4 v1.0` (`APPROVED` – Khóa Baseline)

| Tệp bàn giao `BG7 Phase 4` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/demo/chat_app.py` | `v1.0` *(Locked)* | **`APPROVED`** | `9,729` | `31575f70981454b9668c51a6cf1f3f40e57481bc0297c92a59f0766e8f550a7b` |
| `G_AI_Agent/demo/BG7_demo_script_5min.md` | `v1.0` *(Locked)* | **`APPROVED`** | `9,333` | `7a29d6fb52f35101dcedbcb611393c7674e5b10d64d9102d89e3fb3229ab84b6` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 – UI Upgrade v1.1` *(Isolated Package – `READY_FOR_REVIEW`)*

| Tệp bàn giao `BG7 UI v1.1` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/demo_v1_1/chat_app_v1_1.py` | `v1.1` | `READY_FOR_REVIEW` | `25,321` | `c23c52cf9eb5ef4440403771a86a6bd429b72f32f196fa0f5277966d793bba8f` |
| `G_AI_Agent/demo_v1_1/test_bg7_v1_1_ui.py` | `v1.1` | `READY_FOR_REVIEW` | `18,308` | `ed18edc5f755be38e997eb7338e05cb15b08d2d33d685b3dd8be35783346d1f5` |
| `G_AI_Agent/demo_v1_1/bg7_v1_1_ui_test_evidence.json` | `v1.1` | `READY_FOR_REVIEW` | `5,089` | `bb82a2445637002143d3df4d9fb10a66f3222b01e491f66b4f38c6b63f99d440` |
| `G_AI_Agent/demo_v1_1/BG7_v1_1_UI_UPGRADE_REPORT.md` | `v1.1` | `READY_FOR_REVIEW` | `9,173` | `7048df865b2a6bdb0ca1234b8504cfbf65e007db091e4e0d639b5dc834384992` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 – Visual Redesign v1.2 (Purple / Pastel Pink SaaS)` *(Isolated Package – `READY_FOR_REVIEW`)*

| Tệp bàn giao `BG7 UI v1.2` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/demo_v1_2/chat_app_v1_2.py` | `v1.2` | `READY_FOR_REVIEW` | `52,146` | `c1653a33dd18bb3ab2609d8475aa8d63102fa48f40d64380a0ec953b20f570ee` |
| `G_AI_Agent/demo_v1_2/test_bg7_v1_2_ui.py` | `v1.2` | `READY_FOR_REVIEW` | `20,852` | `950eb9e6414236ca5a77b48f5dcfdd76bc89db50227e812ad31eb0f65c538cfd` |
| `G_AI_Agent/demo_v1_2/bg7_v1_2_ui_test_evidence.json` | `v1.2` | `READY_FOR_REVIEW` | `6,241` | `bb242b9501f1730e6a8287dc68ccc6f0cf439b7c18c7e2632357aa7e5004a1d4` |
| `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_empty_state.png` | `v1.2` | `READY_FOR_REVIEW` | `492,076` | `c87be92d5d405682df28d1bda90466a78661ef2cc88b22b085e85a5a27a2a672` |
| `G_AI_Agent/demo_v1_2/screenshots/bg7_v1_2_desktop_active_chat.png` | `v1.2` | `READY_FOR_REVIEW` | `408,878` | `906287b5825de55f7b788c873ae53ba3f9f912c200de953b60b51f1d5f99644d` |
| `G_AI_Agent/demo_v1_2/BG7_v1_2_PURPLE_PINK_REDESIGN_REPORT.md` | `v1.2` | `READY_FOR_REVIEW` | `10,103` | `7a75ff9c6e1a40c394359c8804e4102fd23ae19198c7e377a4faef0b9202f211` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 – UI Polish v1.2.1 (Professional Edition)` *(Isolated Package – `READY_FOR_REVIEW`)*

| Tệp bàn giao `BG7 UI v1.2.1` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/demo_v1_2_1/chat_app_v1_2_1.py` | `v1.2.1` | `READY_FOR_REVIEW` | `80,742` | `77c8147ff9ec1e3ca8a119ca316e91330be20d13d0bde3b983f163637d26aaf8` |
| `G_AI_Agent/demo_v1_2_1/test_bg7_v1_2_1_ui.py` | `v1.2.1` | `READY_FOR_REVIEW` | `20,841` | `1eea96bced59b00fd1815bf7826924983ee76560aeca1d58a08d83938200e8e6` |
| `G_AI_Agent/demo_v1_2_1/bg7_v1_2_1_ui_test_evidence.json` | `v1.2.1` | `READY_FOR_REVIEW` | `4,274` | `7ad4c11d4efbde85422faeac4670191984e9f9286d46be76b46708d9567367ea` |
| `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_desktop_empty_state.png` | `v1.2.1` | `READY_FOR_REVIEW` | `378,897` | `fa997a238c518164751fb98137ef5c50a6af17081655beb565d9fa117521edc6` |
| `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_desktop_6block_response.png` | `v1.2.1` | `READY_FOR_REVIEW` | `451,657` | `9b48dc631cdbb16c0537f77962bea3b569315968de5d571e42eb754d05598169` |
| `G_AI_Agent/demo_v1_2_1/screenshots/bg7_v1_2_1_laptop_1280x800.png` | `v1.2.1` | `READY_FOR_REVIEW` | `258,164` | `6f6f08211f24b356f41b7e11253b317a86ab4603d966a696101b34917692b12b` |
| `G_AI_Agent/demo_v1_2_1/BG7_v1_2_1_PROFESSIONAL_POLISH_REPORT.md` | `v1.2.1` | `READY_FOR_REVIEW` | `8,788` | `066969ac733a022c841d6e212963d4654ecba1167586781836dba9ed3dacf6e2` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 – Sidebar Redesign v1.2.2` *(Isolated Package – `READY_FOR_REVIEW`)*

| Tệp bàn giao `BG7 UI v1.2.2` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py` | `v1.2.2` | `READY_FOR_REVIEW` | `97,302` | `38bb00bf3df772b6f4593eb63d8270622340b983c839206ce3e2f1e0d145d202` |
| `G_AI_Agent/demo_v1_2_2/test_bg7_v1_2_2_ui.py` | `v1.2.2` | `READY_FOR_REVIEW` | `20,152` | `b6696acec5d4b765bd0f40fedb981cf273798236917e41c84ba2eec3fb18899e` |
| `G_AI_Agent/demo_v1_2_2/bg7_v1_2_2_ui_test_evidence.json` | `v1.2.2` | `READY_FOR_REVIEW` | `4,155` | `abbeef371bb5f0015d359c8faab5b3e3a1a8a1351b4f6e06156196e733faeb80` |
| `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_expanded_desktop.png` | `v1.2.2` | `READY_FOR_REVIEW` | `637,643` | `4698240e75976e0254bffc3ec5914f571a07a6b7a7cbf164540e11a46b1d59a3` |
| `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_collapsed_desktop.png` | `v1.2.2` | `READY_FOR_REVIEW` | `336,859` | `6bbcca7986ba4f9e1a96be8d730d36b4301c94a2e13dc24bb4a8c398a8449f44` |
| `G_AI_Agent/demo_v1_2_2/screenshots/bg7_v1_2_2_sidebar_expanded_laptop_1280x800.png` | `v1.2.2` | `READY_FOR_REVIEW` | `488,146` | `dd83afe37f4f92a31a2a6e144bde1200507058f5a85c43d7bcc6e95c54f36ca0` |
| `G_AI_Agent/demo_v1_2_2/BG7_v1_2_2_SIDEBAR_REDESIGN_REPORT.md` | `v1.2.2` | `READY_FOR_REVIEW` | `9,294` | `ef8b8a37a57b671942413644b254bf4fdca1ef3b5cc47bbed2db4a3bd95531c9` |

## Sổ Đăng ký Mã băm SHA-256 `BG7 – Backend v1.2 & UI v1.3 (Dynamic Query Routing + Execution Trace)` *(Isolated – `READY_FOR_REVIEW`)*

| Tệp bàn giao `BG7 Backend v1.2 / UI v1.3` | Phiên bản | Trạng thái | Dung lượng (bytes) | SHA-256 |
|---|---|---|---:|---|
| `G_AI_Agent/query_tools_v1_2/__init__.py` | `v1.2` | `READY_FOR_REVIEW` | `222` | `9f57b490e81facbb2f0674cfde51343ee706e5ed0862abeba19eeaa2ad135d18` |
| `G_AI_Agent/query_tools_v1_2/query_planner.py` | `v1.2` | `READY_FOR_REVIEW` | `36,456` | `6729d10d0df9d1c75370b412b38610467cc3fcd4edc7682d240fb86c85133e61` |
| `G_AI_Agent/query_tools_v1_2/live_data_tools.py` | `v1.2` | `READY_FOR_REVIEW` | `52,878` | `c435d4cf8548174e867cf0ea9bd427ea75fe40944d62ef8f87a231e680b0e642` |
| `G_AI_Agent/query_tools_v1_2/growth_assistant_v1_2.py` | `v1.2` | `READY_FOR_REVIEW` | `63,933` | `5cb6f132c3cb72762b4dbaf34bf8566479279913111c69cdc1c06bc21f28fd58` |
| `G_AI_Agent/demo_v1_3/chat_app_v1_3.py` | `v1.3` | `READY_FOR_REVIEW` | `6,407` | `2db8d597603b2e2db6b93daa54e131ca636fda3599d1f36af28fea449e995d12` |
| `G_AI_Agent/demo_v1_3/test_query_routing_and_trace.py` | `v1.3` | `READY_FOR_REVIEW` | `20,045` | `d4a4bc0093344e86981a37360359263230e46d9ac32d0bee870eca453e59ec56` |
| `G_AI_Agent/demo_v1_3/bg7_v1_3_routing_fix_evidence.json` | `v1.3` | `READY_FOR_REVIEW` | `27,425` | `5efbb0110e638e57cad269fe7abcdcc81ffd306d6db049334b487348eb983cfc` |
| `G_AI_Agent/demo_v1_3/BG7_v1_3_QUERY_ROUTING_RCA_AND_VERIFICATION_REPORT.md` | `v1.3` | `READY_FOR_REVIEW` | `13,360` | `5864990edb03319750721d59c55da6ca5217f8a52cb773c16582a103372ac486` |
| `G_AI_Agent/demo_v1_3/screenshots/01_live_browser_test_a_2024_vs_2025.png` | `v1.3` | `READY_FOR_REVIEW` | `692,231` | `031777647468f5d9cd578264b2139ad05240a9d93ce97f3cfec1efa0edbade12` |
| `G_AI_Agent/demo_v1_3/screenshots/02_live_browser_test_b_q4_2025_device.png` | `v1.3` | `READY_FOR_REVIEW` | `669,242` | `b72ff0998e43df16ab8bf2364ff06515f448bdf035128546fb4a07e3419603f9` |
| `G_AI_Agent/demo_v1_3/screenshots/03_live_browser_test_c_out_of_scope.png` | `v1.3` | `READY_FOR_REVIEW` | `609,427` | `a2ddfbb3ed447174d01993e33b395c40433bb5cb2abbb271c06d68944deaf34c` |
