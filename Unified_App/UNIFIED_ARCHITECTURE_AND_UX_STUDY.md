# KIẾN TRÚC TÍCH HỢP, SƠ ĐỒ BỐ CỤC & NGHIÊN CỨU TRẢI NGHIỆM NGƯỜI DÙNG (`UNIFIED APP v1.0`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**URL hợp nhất mục tiêu:** `http://localhost:8500`  
**Thư mục tích hợp độc lập:** `Unified_App/` *(Không sửa hoặc ghi đè `F_Dashboard/*` `APPROVED`, `G_AI_Agent/demo/*` `APPROVED` hay `G_AI_Agent/demo_v1_*`)*  
**Ngày lập thiết kế:** `17/12/2026 13:30 UTC+7` | **Trạng thái:** `READY_FOR_REVIEW`

---

## 1. Kiểm kê Entry Points, Trạng thái Phiên bản & Xung đột Tiềm ẩn Trước Tích hợp

### 1.1. Danh mục Entry Points Thực tế đã Xác minh

| Thành phần | Đường dẫn thực tế | Phiên bản & Trạng thái hiện tại | Vai trò trong `Unified_App` |
|---|---|---|---|
| **BG6 Dashboard Entry** | `F_Dashboard/app.py` | `v1.0` — **`APPROVED`** *(khóa SHA-256 `7772f1dcce89...`)* | Giữ nguyên bất biến; tái sử dụng `F_Dashboard/data_loader.py` và logic của 3 module view. |
| **BG6 Render Modules** | `F_Dashboard/attribution_dashboard/view.py`<br/>`F_Dashboard/funnel_dashboard/view.py`<br/>`F_Dashboard/returns_dashboard/view.py` | `v1.0` — **`APPROVED`** *(khóa SHA-256 `10/10` tệp `BG6`)* | Tái sử dụng qua lớp wrapper `Unified_App/views/dashboard_views.py` để bổ sung bộ lọc thời gian, khắc phục 2 caveat `AUD-BG6-02`/`03` và đồng bộ bảng màu mà `0` sửa tệp gốc. |
| **BG7 Core Engine & Tools** | `G_AI_Agent/query_tools/growth_assistant.py`<br/>`G_AI_Agent/query_tools/data_query_tools.py` | `v1.1` / `v1.0` — **`APPROVED`** *(khóa SHA-256 `13/13` tệp `BG7`)* | Import chỉ đọc trực tiếp (`CoolmateGrowthAssistant`, `T-01..T-08`, `PythonValidationLayer`, `TOTAL_VALIDATED_DISCLAIMER`). |
| **BG7 UI Entry (Mới nhất)** | `G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py` *(kế thừa `v1.2.1` `6` khối AI & `v1.2.2` Sidebar SaaS)* | `v1.2.2` — `READY_FOR_REVIEW` *(bản `v1.0` `G_AI_Agent/demo/chat_app.py` đang **`APPROVED`**)* | Tái sử dụng nguyên vẹn bộ render `6` khối điều hành, `18` câu hỏi mẫu, Unknown Intent, Export `.md`/`.json` và Sidebar Purple/Pastel-Pink. |

### 1.2. Danh sách `5` Xung đột Kỹ thuật Tiềm ẩn & Giải pháp Cô lập

1. **Xung đột `st.set_page_config()` (Critical):** Cả `F_Dashboard/app.py` và `G_AI_Agent/demo_v1_2_2/chat_app_v1_2_2.py` đều gọi `st.set_page_config()` ở cấp module khi import.
   - *Giải pháp:* Chỉ gọi `st.set_page_config()` **đúng 1 lần duy nhất** ở dòng đầu tiên của `Unified_App/unified_app.py`; tách hàm render AI sang `Unified_App/views/assistant_view.py` và chỉ import `data_loader` + view wrappers của Dashboard (không import `F_Dashboard/app.py`).
2. **Xung đột Đường dẫn `sys.path` (`from data_loader import ...`):** Ba tệp `F_Dashboard/*/view.py` dùng import tương đối `from data_loader import ...` phụ thuộc vào `F_Dashboard` nằm trong `sys.path`.
   - *Giải pháp:* Đăng ký tường minh cả `ROOT_DIR` và `ROOT_DIR / "F_Dashboard"` vào `sys.path` trong `Unified_App/unified_app.py`.
3. **Xung đột Trạng thái `st.session_state` khi Chuyển trang:** Khi người dùng chuyển từ trang **G – AI Growth Assistant** sang **F – Marketing Dashboard** rồi quay lại, các widget không hiển thị sẽ bị Streamlit thu hồi key nếu dùng trực tiếp widget key làm nơi lưu trữ.
   - *Giải pháp:* Lưu toàn bộ lịch sử hội thoại, câu hỏi đang chọn và bộ lọc trong namespace bền vững `uni_*` (`uni_active_page`, `uni_chat_messages`, `uni_selected_qid`, `uni_pending_prompt`), hoàn toàn độc lập với widget keys của từng trang.
4. **Xung đột Hệ màu CSS (`Green BG6` vs `Purple/Pink SaaS BG7 v1.2.2`) & `.streamlit/config.toml`:** `.streamlit/config.toml` thuộc danh sách `10` tệp khóa SHA-256 của `BG6 v1.0 APPROVED`.
   - *Giải pháp:* Tuyệt đối không sửa `.streamlit/config.toml`; áp dụng hệ thống CSS Scoped thống nhất (Tím chủ đạo `#5B21B6`/`#6D28D9` – Hồng pastel `#FDF2F8`/`#DB2777` – Nền sáng `#F9F8FC`) tại `Unified_App/styles.py`.
5. **Caveat cũ của BG6 (`AUD-BG6-02` rỗng `multiselect`, `AUD-BG6-03` thiếu lặp lại disclaimer Trang 3 & Bộ lọc thời gian đồng nhất):**
   - *Giải pháp:* Trong `Unified_App/views/dashboard_views.py`, bổ sung thanh **Bộ lọc Thời gian chuẩn (`Toàn kỳ 2024–2025` / `Năm 2024` / `Năm 2025` / `Khoảng tháng YYYY-MM` từ dữ liệu đã duyệt `bg5_q1_yearly_summary.csv` & `bg5_q1_monthly_trend.csv`, không tính lại dữ liệu thô)**, kiểm tra `if not multiselect:` hiển thị `st.warning` an toàn ở cả 3 trang và gắn thẻ **Độ tin cậy, Nguồn dữ liệu & Trạng thái KPI** (kèm disclaimer `orders.total_validated`) ở cuối mỗi trang.

---

## 2. Sơ đồ Kiến trúc Tích hợp (`Single-Process Streamlit Architecture — Port 8500`)

```mermaid
flowchart TD
    U["Người dùng Trình duyệt<br/>http://localhost:8500"] --> ENTRY["Unified_App/unified_app.py<br/>Single Streamlit Process (Không dùng iframe)"]
    ENTRY --> SB["Sidebar Thống nhất (Purple / Pastel Pink)<br/>COOLMATE ANALYTICS AGENT • Read-Only Safe Zone<br/>Điều hướng 5 trang + 18 Câu hỏi mẫu AI + Xuất .md/.json"]
    ENTRY --> STATE["Persistent Session State (uni_*)<br/>Bảo toàn 100% lịch sử hội thoại AI khi chuyển trang"]

    SB --> P0["Khu vực A: TỔNG QUAN<br/>Giới thiệu • Trạng thái Kiểm chứng 132/132 • Điều hướng nhanh"]
    SB --> PF1["Hạng mục F – Trang 1: Hiệu quả Kênh<br/>Last-click vs Position-based • 33 NULL • KOL • Q8"]
    SB --> PF2["Hạng mục F – Trang 2: Phễu Chuyển đổi<br/>Thiết bị & site_version • Sự cố mobile-3.2 • CR-16"]
    SB --> PF3["Hạng mục F – Trang 3: Trả hàng & Cohort<br/>7 nhóm MECE • Danh mục & Bảng size v2 • Freeship 299k"]
    SB --> PG["Hạng mục G – AI Growth Assistant<br/>Giao diện 6 Khối Điều hành • 18 Câu mẫu • Xuất .md/.json"]

    PF1 & PF2 & PF3 --> DL["F_Dashboard/data_loader.py (APPROVED - Read-Only)"]
    PG --> ENG["G_AI_Agent/query_tools/growth_assistant.py v1.1 (APPROVED)<br/>8 Read-Only Tools T-01..T-08 + PythonValidationLayer"]

    DL & ENG --> STORE[("Baseline Đã Khóa SHA-256 (100% Read-Only)<br/>A_Planning (BG1) • D_Advanced_Analytics (BG4)<br/>E_Business_Diagnostics (BG5) • F_Dashboard CSV")]
```

---

## 3. Sơ đồ Bố cục Giao diện (`Wireframe Blueprint`) Trước Khi Hoàn thiện

```mermaid
flowchart LR
    subgraph SIDEBAR["SIDEBAR THỐNG NHẤT (314px • Thu gọn/Mở rộng)"]
        B1["Logo SVG + COOLMATE ANALYTICS AGENT"]
        B2["Hộp Trạng thái: READ-ONLY MODE • SAFE"]
        B3["Nhóm 1: TỔNG QUAN<br/>• Bàn làm việc Hệ thống"]
        B4["Nhóm 2: F – MARKETING DASHBOARD<br/>• 1. Hiệu quả Kênh & Đa điểm chạm<br/>• 2. Phễu Chuyển đổi & Thiết bị<br/>• 3. Trả hàng, Size v2 & Cohort"]
        B5["Nhóm 3: G – AI GROWTH ASSISTANT<br/>• Không gian Hỏi đáp AI (n lượt)<br/>• 5 Nhóm × 18 Câu hỏi mẫu (khi ở trang AI)<br/>• Công cụ Xuất .md / .json / Đặt lại"]
        B1 --> B2 --> B3 --> B4 --> B5
    end

    subgraph MAIN["KHUNG NỘI DUNG CHÍNH (Nền sáng #F9F8FC • 0 Cuộn ngang)"]
        H["Header Điều hành Thu gọn: Tên Trang • Mã CM-GRW-DA-10 • Badges Read-Only / Validation"]
        F["Thanh Bộ lọc Thời gian & Chiều Phân tích (trên 3 trang Dashboard F)"]
        K["Dải Thẻ KPI Đồng chiều cao (tabular-nums • Nhãn BLOCKED / PROXY / CONDITIONAL)"]
        C["Vùng Nội dung Chính:<br/>- Tổng quan: Thẻ trạng thái dữ liệu + Card điều hướng F & G<br/>- Dashboard F: Biểu đồ Plotly tương tác + Bảng đối chiếu chi tiết<br/>- AI Assistant G: Welcome Card hoặc Luồng 6 Khối Điều hành + Thanh Chat Input đáy"]
        T["Khối Độ tin cậy, Nguồn dữ liệu BG4/BG5 & Disclaimer orders.total_validated"]
        H --> F --> K --> C --> T
    end
```

---

## 4. Nghiên cứu Trải nghiệm Người dùng (`UX Discovery, Persona Interviews & Friction Audit`)

### 4.1. Phỏng vấn Giả định Người dùng Theo Từng Trang (`Simulated Persona Interviews`)

> **Lưu ý minh bạch bằng chứng:** Bảng dưới đây là **phỏng vấn chân dung người dùng giả định (`Simulated UX Persona Interviews`)** được xây dựng từ bối cảnh nghiệp vụ đề bài `CM-GRW-DA-10` để định hướng thiết kế bố cục thông tin, **không phải** biên bản phỏng vấn nhân sự thực tế bên ngoài.

| Trang giao diện | Chân dung người dùng giả định | Câu hỏi trăn trở cốt lõi | Quyết định quản trị cần đưa ra trên trang | Thiết kế đáp ứng trong `Unified_App` |
|---|---|---|---|---|
| **A. Tổng quan Hệ thống** | **CEO / Giám đốc Tăng trưởng** (có `3` phút đầu cuộc họp giao ban tuần) | *"Số liệu kỳ 2024–2025 đã khóa kiểm toán chưa, bức tranh lớn thế nào và tôi nên mở báo cáo trực quan hay hỏi thẳng trợ lý AI?"* | Chọn đúng điểm bắt đầu (đi vào Dashboard chuyên sâu hay tra cứu câu hỏi điều hành `ST-07`) và nắm rõ ranh giới KPI nào dùng được / bị chặn. | Hiển thị ngay `4` KPI toàn kỳ, bảng trạng thái kiểm chứng `BG1–BG9` (`132/132` SHA-256), thẻ tóm tắt `BLOCKED`/`PROXY`/`CONDITIONAL` và `4` thẻ điều hướng `1` cú nhấp tới F1, F2, F3, G. |
| **F1. Hiệu quả Kênh** | **Performance Marketing Lead** | *"Có nên nhân đôi ngân sách Google Brand & Tiếp thị lại theo đề xuất ST-01 không? 33 ngày thiếu chi phí và chiến dịch KOL không gắn mã làm thay đổi bức tranh ra sao?"* | Quyết định phân bổ ngân sách quý (`568,69 triệu VNĐ`), chọn thước đo điều hành (`Position-based + New Customer CAC`) và thiết kế thử nghiệm Geo-lift cho kịch bản `S1`. | Đặt bộ lọc Thời gian + Mô hình (`Position-based`/`Last-click`/`Linear`) + Chế độ chi phí (`33 NULL`) ngay đầu trang; đặt biểu đồ `Khách mới vs Khách cũ` cạnh `3 mô hình` và biểu đồ độ trễ `16 KOL sạch` + mô phỏng `Q8 [CONDITIONAL]`. |
| **F2. Phễu Chuyển đổi** | **Product Manager (Web/App Checkout)** | *"Tỷ lệ mua hàng quý hè 2025 giảm do nhu cầu thị trường yếu hay do bản cập nhật giao diện thanh toán `mobile-3.2`?"* | Quyết định quy trình phát hành bản vá thanh toán di động (`Canary Rollout 10% → 50% → 100%`) và yêu cầu đội kỹ thuật chuẩn hóa đồng hồ sự kiện (`CR-16`). | Cho phép lọc Khoảng tháng (`2024-01`..`2025-12`), chuyển đổi tức thời `Presence` vs `Strict Chronological (CR-16)` và đối chiếu trực tiếp `mobile-3.2` (`34,63%`) với `Desktop` trên cùng biểu đồ. |
| **F3. Trả hàng & Size** | **Merchandising & Operations Lead** | *"Khách trả hàng chủ yếu vì đổi ý hay vì sản phẩm/bảng size? Ngưỡng freeship 299k và đợt Siêu sale ảnh hưởng gì tới hoàn trả & mua lại?"* | Quyết định thu hồi/hiệu chỉnh khẩn bảng size `v2` trên `4` mã Quần jean (`CM027–CM030`), điều chỉnh kịch bản chăm sóc khách mới Siêu sale và đề xuất A/B test ngưỡng freeship. | Hiển thị song hành `7` nhóm lý do AI phân loại (`Lỗi size = 46,29%`), tỷ lệ trả theo danh mục (`CR-05 Pre-Agg`), biểu đồ DiD Bảng size `v2` (`+22,24 pp`) và biểu đồ tụ đám `299k` gắn nhãn **Phi nhân quả**. |
| **G. AI Growth Assistant** | **Chuyên viên Phân tích / Quản lý Bộ phận** cần câu trả lời có trích dẫn ngay trong cuộc họp | *"Tôi muốn hỏi nhanh bằng tiếng Việt và tải biên bản kèm nguồn chứng minh mà không sợ AI tự bịa con số."* | Trích xuất kết luận điều hành đã kiểm chứng số học (`PythonValidationLayer`) để đưa vào biên bản họp Ban Giám đốc. | Giữ trọn vẹn cấu trúc `6` khối điều hành độc lập, `18` câu hỏi mẫu `5` nhóm, gợi ý `Unknown Intent` `0` bịa số, tải `.md`/`.json` và bảo toàn phiên chat xuyên suốt khi chuyển qua lại với `3` trang Dashboard. |

---

### 4.2. Kịch bản Thử nghiệm Khả dụng `10` Phút Cho Người Ngoài Nhóm (`10-Minute External Usability Test Protocol`)

> **Trạng thái thực thi thực tế (`Honest Disclosure`):** **`PROTOCOL_READY — NOT_YET_CONDUCTED_BY_EXTERNAL_PARTICIPANT`**. Kịch bản dưới đây đã sẵn sàng để nhóm tổ chức đo kiểm với người dùng ngoài nhóm; **không giả mạo hoặc tự điền kết quả thử nghiệm của người ngoài nhóm** khi chưa có xác nhận thực tế từ Người dùng.

- **Đối tượng mục tiêu:** `1–3` người dùng ngoài nhóm dự án (sinh viên ngành Kinh doanh/Phân tích dữ liệu hoặc nhân sự Marketing/Product chưa xem mã nguồn `CM-GRW-DA-10`).
- **Môi trường chuẩn bị:** Mở sẵn `http://localhost:8500` trên trình duyệt Desktop/Laptop ở màn hình mặc định **Tổng quan**.

| Khung giờ | Nhiệm vụ giao cho người thử nghiệm (Không gợi ý vị trí nút) | Tiêu chí quan sát đạt (`Success Criteria`) |
|---|---|---|
| **Phút 00:00 – 01:30** *(1,5 phút)* | **Khám phá Tổng quan:** Xem trang mở đầu và cho biết: (1) Kỳ dữ liệu phân tích là giai đoạn nào? (2) Hệ thống có cho phép sửa dữ liệu gốc không? (3) Có những chỉ số nào đang bị khóa `BLOCKED`? | Nhận diện đúng kỳ `01/01/2024 – 31/12/2025`, chế độ `READ-ONLY MODE` trên Sidebar/Header và `2` chỉ số `KPI-08B`, `KPI-21 = BLOCKED` trong `< 90` giây. |
| **Phút 01:30 – 04:00** *(2,5 phút)* | **Tác vụ Dashboard Kênh (F1):** Chuyển sang trang *Hiệu quả Kênh*, lọc xem riêng **Năm 2025** ở phần xu hướng thời gian, sau đó so sánh mô hình `Last-click` và `Position-based` để trả lời: *"Kênh Google Brand có tỷ trọng doanh thu từ Khách cũ khoảng bao nhiêu %?"* | Điều hướng đúng từ Sidebar sang F1, thao tác được bộ lọc thời gian Năm `2025` và đọc đúng cơ cấu Khách cũ chi phối kênh Brand (`~66%`). |
| **Phút 04:00 – 06:30** *(2,5 phút)* | **Tác vụ Phễu & Trả hàng (F2 & F3):** Chuyển sang *Phễu Chuyển đổi* tìm phiên bản mobile gây sụt giảm thanh toán giữa năm 2025; sau đó sang *Trả hàng* xác định nhóm lý do trả hàng lớn nhất và danh mục sản phẩm có tỷ lệ trả cao nhất. | Xác định đúng `mobile-3.2` (`34,63%`), nhóm lỗi kích cỡ `L1+L2` (`46,29%`) và danh mục `Quần jean` (`11,80% [PROXY]`). |
| **Phút 06:30 – 09:00** *(2,5 phút)* | **Tác vụ AI Assistant & Bảo toàn trạng thái (G):** Mở *AI Growth Assistant*, chọn một câu hỏi mẫu về *Ngân sách* hoặc nhập câu hỏi ngoài phạm vi (VD: *"Dự báo doanh thu năm 2027"*), chuyển ngược về trang *Hiệu quả Kênh* rồi quay lại *AI Growth Assistant* và bấm tải tệp `.md`. | Thấy rõ `6` khối trả lời (hoặc thông báo từ chối an toàn + `3` gợi ý khi hỏi năm `2027`), xác nhận lịch sử chat **không bị mất** khi chuyển trang và tải được tệp `.md`. |
| **Phút 09:00 – 10:00** *(1,0 phút)* | **Phản hồi nhanh (Debrief):** Chấm điểm mức độ dễ hiểu (`1–5`) và nêu `1` điểm gây bối rối nhất về thuật ngữ hoặc bộ lọc. | Ghi nhận nguyên văn phản hồi của người thử nghiệm vào nhật ký HITL trước khi phát hành bản kế tiếp. |

---

### 4.3. Nhật ký Điểm Dễ Gây Nhầm lẫn (`Friction Audit`) & Giải pháp Đã Áp dụng Ngay Trong `Unified_App`

| Mã điểm nghẽn | Điểm có nguy cơ gây nhầm lẫn khi gộp BG6 + BG7 | Giải pháp thiết kế đã khắc phục trong `Unified_App v1.0` |
|---|---|---|
| **`UX-FRIC-01`** | **Phạm vi tác động của Bộ lọc Thời gian:** Các bảng phân bổ đa chạm (`BG4_attribution_results.csv`) và phân loại trả hàng (`BG4_returns_7_group_summary.csv`) là bảng tổng hợp khóa cứng toàn kỳ `2024–2025`, trong khi xu hướng tháng/năm (`bg5_q1_monthly_trend.csv`, `bg5_q1_yearly_summary.csv`) và chiến dịch KOL (`start_date`) lọc được theo năm/tháng. Nếu không ghi rõ, người dùng dễ tưởng bộ lọc tháng cắt nhỏ cả bảng Multi-touch toàn kỳ. | Tách nhãn hiển thị minh bạch ngay trên thanh lọc thời gian: các biểu đồ/chỉ số theo tháng–năm cập nhật trực tiếp theo kỳ chọn (`2024`, `2025`, `YYYY-MM`), đồng thời gắn huy hiệu **`[ Chuẩn toàn kỳ 2024–2025 ]`** trên các biểu đồ đối soát cố định để không bao giờ gây hiểu nhầm hoặc tự nội suy số liệu giả. |
| **`UX-FRIC-02`** | **Xóa hết lựa chọn trong `st.multiselect` gây khung biểu đồ trống (`AUD-BG6-02`):** Ở bản BG6 gốc, bỏ chọn hết `site_version` hoặc danh mục sản phẩm làm biểu đồ rỗng không lời giải thích. | Bổ sung kiểm tra an toàn ở cả `3/3` trang Dashboard: hiển thị hộp hướng dẫn `st.warning` tiếng Việt rõ ràng ngay khi bộ lọc đa chọn đang để trống. |
| **`UX-FRIC-03`** | **Hiểu nhầm `orders.total_validated` là tiền thực thu ngân hàng (`AUD-BG6-03`):** Người xem Trang 3 (Trả hàng/LTV) có thể bỏ qua cảnh báo nếu chỉ đặt ở Trang 1. | Đặt khối **Độ tin cậy, Nguồn dữ liệu & Trạng thái KPI** (kèm nguyên văn disclaimer `orders.total_validated`) thống nhất trên **tất cả các trang** của `Unified_App`. |
| **`UX-FRIC-04`** | **Quá tải danh sách trên Sidebar thống nhất:** Nếu hiển thị cùng lúc `5` trang điều hướng + toàn bộ `18` nút câu hỏi mẫu AI trên mọi trang Dashboard, Sidebar sẽ quá dài. | Thiết kế Sidebar ngữ cảnh thông minh: `3` nhóm điều hướng cấp cao (`TỔNG QUAN`, `F – MARKETING DASHBOARD`, `G – AI GROWTH ASSISTANT`) luôn cố định; danh mục `5` nhóm × `18` câu hỏi mẫu và công cụ Xuất `.md`/`.json` hiển thị gọn trong phân khu AI (hoặc mở nhanh `1` cú nhấp), giữ Sidebar luôn tinh gọn. |
