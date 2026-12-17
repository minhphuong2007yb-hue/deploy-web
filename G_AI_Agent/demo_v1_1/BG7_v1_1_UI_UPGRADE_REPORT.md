# BÁO CÁO NÂNG CẤP GIAO DIỆN – COOLMATE AI GROWTH ASSISTANT (`BG7 UI v1.1`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục G – AI Agent (`BG7`)  
**Phiên bản giao diện:** `BG7 UI v1.1` *(Isolated UI Package tại `G_AI_Agent/demo_v1_1/`)*  
**Ngày thực hiện:** `17/12/2026 03:43 UTC+7`  
**Trạng thái đề xuất:** **`READY_FOR_REVIEW`** *(Không tự phê duyệt; giữ nguyên `BG7 v1.0 = APPROVED`)*

---

## 1. Nguyên tắc Bảo toàn Baseline (`100%` Không Ghi đè `BG7 v1.0`)

- **Bảo toàn tuyệt đối `BG7 v1.0 APPROVED` (`13/13` tệp khóa SHA-256):**
  - Giao diện gốc `G_AI_Agent/demo/chat_app.py` (`SHA-256: 31575f70981454b9668c51a6cf1f3f40e57481bc0297c92a59f0766e8f550a7b`) không bị sửa đổi.
  - Engine lõi `G_AI_Agent/query_tools/growth_assistant.py` (`v1.1 APPROVED`, `SHA-256: 75a7c661622f5aa5a23f7ea81bdc1b1c48ac2af51a3abbba98effa22c9294286`) và `8` Read-only Data Query Tools `T-01..T-08` tại `G_AI_Agent/query_tools/data_query_tools.py` (`v1.0 APPROVED`, `SHA-256: 8f06efb2e625cacb9a393e6bbf722182df788faa1c361f88ff8d6d66b0a03c4c`) được tái sử dụng nguyên trạng ở chế độ chỉ đọc (`import` trực tiếp, `0` dòng chỉnh sửa).
  - Không chạy lại bộ `30` câu kiểm thử đánh giá Agent (`G_AI_Agent/evaluation_suite/`).
- **Bảo toàn toàn bộ dự án:** **`132/132`** tệp baseline đã khóa SHA-256 xuyên suốt `BG1–BG9` khớp `100%` (`0` mismatch).

---

## 2. Chi tiết `6` Hạng mục Nâng cấp Giao diện (`v1.0` → `v1.1`)

| STT | Hạng mục nâng cấp | Hiện trạng `BG7 v1.0` (`demo/chat_app.py`) | Nâng cấp tại `BG7 v1.1` (`demo_v1_1/chat_app_v1_1.py`) |
|---:|---|---|---|
| **1** | **Empty State** | Khung hội thoại trống hoàn toàn khi mới mở trang. | Hiển thị thẻ chào mừng tiếng Việt (`empty-hero`), tóm tắt `5` năng lực phân tích kèm cam kết `0` tự bịa số liệu, hướng dẫn sử dụng `3` bước và `5` nút khởi động nhanh (`es_kp`, `es_ch`, `es_rt`, `es_fn`, `es_bg`) tự ẩn ngay khi có lượt hỏi đầu tiên. |
| **2** | **Quick Prompts phân nhóm** | `11` nút câu hỏi mẫu liệt kê phẳng tại Sidebar. | Tổ chức thành **`5` nhóm chủ đề nghiệp vụ** dạng `st.expander` tại Sidebar (`18` câu hỏi mẫu): `📊 Tra cứu KPI` (`4`), `📣 So sánh kênh` (`4`), `📦 Trả hàng` (`3`), `🛒 Phân tích phễu` (`3`), `💰 Ngân sách` (`4`). |
| **3** | **Export Hội thoại & Bằng chứng** | Chưa hỗ trợ tải xuống kết quả phiên hỏi đáp. | Bổ sung `2` nút `st.download_button` tại Sidebar (tự vô hiệu hóa khi chưa có lịch sử và tự bật ngay sau lượt hỏi đầu tiên): tải lịch sử hội thoại **Markdown (`.md`)** và tải hồ sơ truy vết bằng chứng **JSON (`.json`)** chứa đầy đủ `verdict`, `intent`, `tools_called`, `raw_metrics`, `citations` và disclaimer `orders.total_validated`. |
| **4** | **Unified Validation UI** | Nhánh render lịch sử và nhánh render câu trả lời mới tách rời (`FAIL` hiển thị `st.error` ở lượt mới nhưng lượt cũ chỉ hiện badge trong expander). | Hợp nhất `100%` qua hàm duy nhất `render_assistant_message(msg_idx, content, meta)` và `format_display_markdown_from_result(result)`: hiển thị đồng nhất pill trạng thái (`PASS` xanh lá / `REJECT_INSUFFICIENT_EVIDENCE` vàng hổ phách / `FAIL` đỏ), hộp `st.error` và chặn cứng nội dung chưa kiểm chứng ở cả lượt mới lẫn toàn bộ lịch sử. |
| **5** | **Unknown Intent Helper** | Chỉ thông báo từ chối chung khi gặp câu hỏi ngoài phạm vi (`OUT_OF_SCOPE_UNKNOWN`). | Bổ sung bộ gợi ý xác định `suggest_nearest_questions(user_query, top_k=3)` (so khớp từ khóa tiếng Việt + độ tương đồng chuỗi, **`0` sinh số liệu giả**): hiển thị `3` nút câu hỏi gần nhất trong phạm vi dữ liệu `2024–2025` đã phê duyệt để người dùng bấm tra cứu ngay. |
| **6** | **Thiết kế & Guardrails** | Nền sáng cơ bản. | Nền trắng `#FFFFFF`, bảng màu xanh lá Coolmate (`#1E7E48` / `#145A32`), CSS responsive (`@media (max-width: 768px)`), `100%` tiếng Việt; giữ nguyên hộp Guardrails (`KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`, `CR-05`, `CR-07`, `33` NULL `spend_vnd`) và hộp lưu ý bắt buộc `orders.total_validated`. |

---

## 3. Hướng dẫn Chạy Ứng dụng `BG7 UI v1.1`

Từ thư mục gốc dự án (`c:\Users\cong chua sofia\Downloads\COOLMATE`), chạy lệnh:

```powershell
streamlit run G_AI_Agent/demo_v1_1/chat_app_v1_1.py --server.port 8503
```

*(Lưu ý: Trên Windows, khi muốn mở trực tiếp trên trình duyệt ngoài sandbox, khởi chạy lệnh trên ở terminal người dùng hoặc chế độ ngoài sandbox; cổng `8503` tách biệt hoàn toàn với Dashboard `BG6` cổng `8501` và bản `BG7 v1.0` cổng `8502`).*

Để chạy bộ kiểm thử hồi quy giao diện `BG7 v1.1` (không chạy lại bộ 30 câu đánh giá cũ):

```powershell
python G_AI_Agent/demo_v1_1/test_bg7_v1_1_ui.py
```

---

## 4. Kết quả Kiểm thử Hồi quy & Tính năng Giao diện (`7/7 PASS`)

Bằng chứng chi tiết lưu tại `G_AI_Agent/demo_v1_1/bg7_v1_1_ui_test_evidence.json` (`reran_30_question_eval_suite = false`):

| Mã kiểm thử | Nội dung kiểm chứng | Kết quả | Bằng chứng chính |
|---|---|---|---|
| **`T-UI-01`** | Empty State, lời chào tiếng Việt, Guardrail/Disclaimer banner & `5` nút khởi động nhanh | **`PASS`** | `0` exception; hiển thị lời chào tiếng Việt, đủ `5` nút `es_*`, đủ `5` nhóm Quick Prompts. |
| **`T-UI-02`** | Quick Prompts xuyên suốt `5` nhóm chủ đề (`KPI`, `Kênh`, `Trả hàng`, `Phễu`, `Ngân sách`) | **`PASS`** | `0` exception; `5/5` lượt trả về `verdict = PASS`; thẻ Empty State tự ẩn sau lượt hỏi đầu tiên. |
| **`T-UI-03`** | Hồi quy Guardrails (`KPI-08B BLOCKED`, `KPI-21 BLOCKED`, lọc ngoài kỳ `01/01/2026 CR-07`) | **`PASS`** | `sb_rt_03` (`GUARDRAIL_KPI_08B`), `sb_kp_04` (`GUARDRAIL_KPI_21`), `sb_bg_04` (`REJECT_INSUFFICIENT_EVIDENCE`) hoạt động chính xác `100%`. |
| **`T-UI-04`** | Unknown Intent + `3` gợi ý câu hỏi gần nhất + bấm nút gợi ý | **`PASS`** | Câu hỏi ngoài phạm vi trả về `OUT_OF_SCOPE_UNKNOWN` / `REJECT_INSUFFICIENT_EVIDENCE`, `0` số liệu tự bịa, hiển thị đúng `3` nút gợi ý; bấm nút gợi ý đầu tiên trả về `PASS`. |
| **`T-UI-05`** | Unified Validation UI (`PASS`, `REJECT_INSUFFICIENT_EVIDENCE` và giả lập `FAIL`) | **`PASS`** | Chặn cứng văn bản chưa kiểm chứng (`unverified_content_leaked = false`), hiển thị đủ `3` loại pill và `st.error` đồng nhất trong lịch sử. |
| **`T-UI-06`** | Xuất lịch sử Markdown (`.md`), bằng chứng JSON (`.json`) & Xóa lịch sử | **`PASS`** | Xuất hợp lệ `22.270` bytes Markdown & `18.901` bytes JSON (`12` lượt, kèm disclaimer `total_validated`); bấm `clear_history_v11` đưa lịch sử về `0` và khôi phục Empty State. |
| **`T-UI-07`** | Kiểm chứng tính bất biến `132/132` SHA-256 baseline `BG1–BG9` (gồm `13/13` tệp `BG7 v1.0`) | **`PASS`** | `41` (`BG1`+`B1–B2.4`) + `13` (`BG3`) + `52` (`BG4–BG6`) + `13` (`BG7 v1.0`) + `13` (`BG8–BG9`) = **`132/132` khớp `100%`**. |

---

## 5. Danh mục Tệp Tạo mới (`G_AI_Agent/demo_v1_1/`) & Giới hạn Bảo toàn

| Tệp bàn giao `BG7 UI v1.1` | Vai trò | Dung lượng (bytes) | SHA-256 | Trạng thái |
|---|---|---:|---|---|
| `G_AI_Agent/demo_v1_1/chat_app_v1_1.py` | Ứng dụng giao diện Streamlit `BG7 v1.1` (cô lập, chỉ đọc) | `25,321` | `c23c52cf9eb5ef4440403771a86a6bd429b72f32f196fa0f5277966d793bba8f` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_1/test_bg7_v1_1_ui.py` | Script kiểm thử hồi quy & tính năng UI `AppTest` (`T-UI-01..07`) | `18,308` | `ed18edc5f755be38e997eb7338e05cb15b08d2d33d685b3dd8be35783346d1f5` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_1/bg7_v1_1_ui_test_evidence.json` | Bằng chứng kết quả thực thi kiểm thử UI (`7/7 PASS`) | `5,089` | `bb82a2445637002143d3df4d9fb10a66f3222b01e491f66b4f38c6b63f99d440` | `READY_FOR_REVIEW` |
| `G_AI_Agent/demo_v1_1/BG7_v1_1_UI_UPGRADE_REPORT.md` | Báo cáo nâng cấp giao diện `BG7 v1.1` | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | *(ghi tại `G_AI_Agent/VERSION_HISTORY.md`)* | `READY_FOR_REVIEW` |

**Giới hạn môi trường tiếp tục công bố minh bạch:**
- `AUD-BG7-01`: Môi trường không có `ffmpeg`/`playwright` để ghi video `.mp4` (giữ nguyên quy tắc không tạo video giả).
- `AUD-BG7-02`: Giao diện `v1.1` đã kiểm chứng tự động qua `Streamlit AppTest` (`7/7 PASS`, `0` exception); kiểm thử trực quan trên trình duyệt thực tế do Người dùng thực hiện ngoài sandbox.
