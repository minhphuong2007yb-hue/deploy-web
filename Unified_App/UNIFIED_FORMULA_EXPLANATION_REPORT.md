# BÁO CÁO NÂNG CẤP CONTEXTUAL FORMULA EXPLANATION (`UNIFIED APP v1.2`)

**Dự án:** `COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)`  
**Ngày hoàn tất:** `17/12/2026 15:50 UTC+7`  
**Phiên bản mới:** `Unified App v1.2` (`Unified_App/`)  
**Bảo toàn Baseline:** `132/132` tệp `BG1–BG9 APPROVED` + `4/4` tệp `Query Planner & Live Data Query Tools v1.2` + toàn bộ `Dashboard F` **bất biến 100% (`0` chỉnh sửa)**  
**Trạng thái Stage-Gate:** **`READY_FOR_REVIEW`** *(chờ `USER – HITL` phê duyệt)*

---

## 1. Kiến trúc & Các Thành phần Bổ sung

1. **Từ điển Thuật ngữ Mở rộng Độc lập ([formula_glossary.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/formula_glossary.py)):**
   - Đăng ký `19` thuật ngữ/ký hiệu thống kê & phân tích kinh doanh kèm hàm mở rộng `register_term()` và tra cứu an toàn `get_glossary_entry()`:
     - Kiểm định & Bất định: `Binomial p-value`, `z-test`, `Chỉ số z`, `p-value`, `95% CI`, `Bootstrap`, `Monte Carlo`, `P50`.
     - Chỉ số & Mô hình: `CVR (Session / Step CVR)`, `ROAS`, `LTV (Net Revenue LTV 180d)`, `RPR180`, `Incremental Revenue (KPI-20)`, `Excess Mass Ratio`, `DiD`, `Cohen's Kappa`, `Cramér's V`.
     - Ký hiệu & Đơn vị: `pp (Điểm phần trăm)`, `Ký hiệu khoa học (vd 8.59e-05)`.
   - Nếu tra cứu một thuật ngữ chưa có định nghĩa được phê duyệt, hệ thống trả về `status = "UNDEFINED_TERM"` kèm thông báo minh bạch, **tuyệt đối không tự bịa giải thích**.
2. **Module Giải thích Theo Ngữ cảnh Lượt Truy vấn ([formula_explainer.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/formula_explainer.py)):**
   - Tự động quét văn bản trả lời và `tool_results` của **đúng lượt hiện tại** (`detect_contextual_terms`).
   - Sinh đủ **5 mục tiếng Việt đơn giản** gắn chặt với **`Execution ID`** của lượt đó (`explain_term_for_turn`):
     1. *Thuật ngữ có nghĩa là gì?*
     2. *Công thức / Cách tính* (hỗ trợ KaTeX rõ ràng).
     3. *Ý nghĩa của kết quả hiện tại* (gắn `Execution ID` & kỳ lọc hiện tại).
     4. *Ví dụ dựa trên số liệu của câu trả lời hiện tại* (lấy trực tiếp từ `tool_results` của lượt đang xem, không hardcode số mẫu vào kết quả thật, không lấy số cũ).
     5. *Giới hạn và những điều không thể kết luận* (tuân thủ `ST-06`, `AUD-BG5-01`, `KPI-21 BLOCKED`, `CONDITIONAL`, `orders.total_validated`).
3. **Giao diện Chip & Panel Cuộn Độc lập ([assistant_view.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/views/assistant_view.py), [styles.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/styles.py)):**
   - Phong cách Tím / Hồng pastel / Trắng đồng nhất, không đụng chạm `Dashboard F` (`dashboard_views.py` không thay đổi).
   - Mỗi chip hỗ trợ **di chuột xem tóm tắt trên Desktop (`help` tooltip)** và **nhấn/chạm trên Desktop & Mobile** để bật/tắt panel.
   - Mỗi panel có khung cuộn riêng giới hạn chiều cao (`st.container(height=240)`, tổng chiều cao thẻ `306px`), nút **`✕ Đóng`** riêng từng panel và nút **`✕ Đóng tất cả`** khi mở nhiều panel cùng lúc, không che toàn bộ câu trả lời AI.
   - Trạng thái mở/đóng tách riêng theo khóa `uni_open_formulas_{msg_idx}_{exec_id}` và được dọn sạch khi đặt lại hội thoại.

---

## 2. Kết quả Kiểm thử Tự động & Trực quan (`7/7 PASS` + `8/8 PASS`)

- **Bộ kiểm thử chuyên biệt [test_formula_explanation.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/test_formula_explanation.py) (`F-TEST-01..F-TEST-07` = `7/7 PASS`):**
  - `F-TEST-01` (**Binomial p-value, Excess Mass Ratio & `8.59e-05`**): `PASS` — hiển thị đúng `2.024` vs `1.791` đơn, `1,1301×`, quy đổi `8.59e-05 = 0,0000859`, cảnh báo phi nhân quả `ST-06`.
  - `F-TEST-02` (**CVR, z-test, `z` & `pp` trên Quý IV/2025**): `PASS` — hiển thị đúng `251.806` phiên Mobile (`3,5047%`) vs `93.804` phiên Desktop (`4,0617%`), `-0,5570 pp`, `z = -7,76`.
  - `F-TEST-03` (**RPR180, LTV & Khoảng tin cậy `95% CI`**): `PASS` — hiển thị đúng `27.006` khách đủ 180 ngày (`10.246` censored), `19,61%` vs `28,77%`, cảnh báo `Net Revenue LTV ≠ Profit LTV (KPI-21 BLOCKED)`.
  - `F-TEST-04` (**Incremental Revenue `KPI-20` & `Bootstrap 95% CI`**): `PASS` — hiển thị đúng `+112.210.710 VNĐ`/đợt (`16` KOL sạch, `95% CI [+48,46M ; +175,96M]`) và dải Bootstrap LTV `[-165.764 ; -132.332 VNĐ]`.
  - `F-TEST-05` (**Monte Carlo & `P50` + DiD / Cohen's Kappa / Cramér's V**): `PASS` — hiển thị đúng `2.000` lần lặp, `S1 P50 = +61.146.165 VNĐ [CONDITIONAL]` đối chứng `Naive = -9.314.847 VNĐ`, nhận diện chuẩn `DiD`, `Cohen's Kappa = 0,9090`, `Cramér's V = 0,6686`.
  - `F-TEST-06` (**Mở/đóng nhiều panel, cách ly 2 câu liên tiếp & thuật ngữ chưa định nghĩa**): `PASS` — câu hỏi CVR Q4/2025 (`251.806` phiên) và câu hỏi CVR Toàn kỳ (`1.446.601` phiên) liền kề giữ riêng 100% số liệu & `Execution ID`; thuật ngữ lạ trả `UNDEFINED_TERM`; chuyển sang 3 trang `Dashboard F` `0` lỗi.
  - `F-TEST-07` (**Tính bất biến SHA-256**): `PASS` — **`132/132`** tệp `BG1–BG9 APPROVED` + **`4/4`** tệp `G_AI_Agent/query_tools_v1_2/*` khớp `100%`.
- **Bộ kiểm thử tích hợp [test_unified_app.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/Unified_App/test_unified_app.py):** **`8/8 PASS` (`0 FAIL`)**.
- **Kiểm chứng Chrome thật (Desktop & Mobile):**
  - Desktop `1440×1080`: `scrollWidth == clientWidth == 1440`, chiều cao mỗi panel giới hạn đúng `306px` có thanh cuộn nội bộ.
  - Mobile `390×844` (`touch=True`): `scrollWidth == clientWidth == 390` (`0` tràn ngang), thao tác chạm mở/đóng mượt.
