# HẠNG MỤC H — BG8 v1.2: BỘ SƠ ĐỒ QUY TRÌNH CHUẨN HÓA TRỰC QUAN (VISUAL DIAGRAM UPGRADE)

- **Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)
- **Hạng mục:** H — Final Delivery (`BG8_Process_Flows_v1_2`)
- **Phiên bản:** `v1.2` (Bản nâng cấp trực quan từ `BG8 v1.1 APPROVED`, bảo toàn 100% baseline `132/132` tệp `BG1–BG9 APPROVED`)
- **Trạng thái Stage-Gate:** `READY_FOR_REVIEW` (Chờ quyết định `USER – HITL APPROVAL`)
- **Ngày tạo:** `2026-12-17`

---

## 1. QUY CHUẨN THIẾT KẾ TRỰC QUAN (VISUAL DESIGN SYSTEM)

Toàn bộ 4 sơ đồ quy trình (`PF-01`..`PF-04`) được thiết kế đồng nhất theo phong cách sơ đồ khối chuẩn trình chiếu Ban Giám đốc:

| Ký hiệu chuẩn | Hình khối hình học | Mã màu hiển thị | Ý nghĩa trong quy trình |
| :--- | :--- | :--- | :--- |
| **Bắt đầu / Kết thúc** | Hình viên thuốc bo tròn (`Stadium / Pill`, `rx = height/2`) | Nền đỏ `#F0444D`, viền `#D9323B`, chữ trắng in đậm `#FFFFFF` | Điểm khởi đầu luồng nghiệp vụ hoặc điểm kết thúc / điểm dừng an toàn (`Halt / Reject / Done`) |
| **Quy trình xử lý** | Hình chữ nhật vuông vức (`Rectangle`, `rx = 3px`) | Nền xanh dương `#1868A8`, viền `#125388`, chữ trắng in đậm `#FFFFFF` | Bước thao tác kỹ thuật, biến đổi dữ liệu, kiểm định mô hình hoặc hành động vận hành |
| **Điều kiện quyết định** | Hình thoi cân xứng (`Diamond / Rhombus`) | Nền xanh lá `#27A86E`, viền `#1E8A59`, chữ trắng in đậm `#FFFFFF` | Cổng rẽ nhánh kiểm tra điều kiện logic, ngưỡng chất lượng hoặc kiểm duyệt |
| **Dữ liệu vào / ra / lưu trữ** | Hình bình hành nghiêng (`Parallelogram`, `skew = 12px`) | Nền xanh nhạt `#EBF5FF`, viền xanh dương `#1868A8` (`2.2px`), chữ xanh đậm `#0F2942` | Nguồn dữ liệu đầu vào, kho cách ly Quarantine, bảng Parquet phân tích hoặc hồ sơ đầu ra |
| **Luồng điều hướng & Nhánh rẽ** | Mũi tên vuông góc (`Orthogonal Connector`) kèm nhãn viên thuốc | Đường nối `#1D6FA5` (`2.3px`); nhãn `CÓ` / `ĐẠT` (`#166534` trên nền trắng viền `#86EFAC`), `KHÔNG` / `KHÔNG ĐẠT` (`#B91C1C` trên nền trắng viền `#FCA5A5`) | Chỉ rõ hướng đi tuần tự từ trái sang phải / trên xuống dưới, không cắt chéo qua ô nội dung |
| **Khung nền & Chú giải** | Nền trắng tinh khiết (`#FFFFFF`), thanh tiêu đề và thanh `CHÚ GIẢI KÝ HIỆU` ở chân trang | Viền khung `#E2E8F0`, tiêu đề `#0F172A`, font `Inter / Segoe UI / Arial` tiếng Việt có dấu | Sẵn sàng nhúng trực tiếp vào báo cáo `.docx`, slide `.pptx` hoặc mở chỉnh sửa trên Illustrator / Figma / Inkscape / draw.io |

---

## 2. DANH MỤC ĐỊNH DẠNG BÀN GIAO CHO 4 SƠ ĐỒ

Mỗi sơ đồ được xuất đồng bộ ở **4 định dạng độc lập** (Vector có thể chỉnh sửa chữ `<text>`, ảnh PNG độ phân giải Retina 2×, mã nguồn Mermaid có định kiểu màu và tệp đa tab `draw.io`):

| Mã sơ đồ | Tên sơ đồ tiếng Việt | File Vector SVG (Editable) | File Ảnh PNG (Retina 2×) | File Mermaid Source | Tệp draw.io Đa Tab |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **PF-01** | Sơ đồ Luồng Dữ liệu Tổng thể (Data Flow) | `svg/PF01_data_flow.svg` (`1960×1180`) | `png/PF01_data_flow.png` (`3920×2360`) | `mermaid/PF01_data_flow.mmd` | `drawio/BG8_process_flows_v1_2.drawio` (Tab 1) |
| **PF-02** | Quy trình AI Phân loại Yêu cầu Trả hàng | `svg/PF02_ai_return_classification.svg` (`1960×1180`) | `png/PF02_ai_return_classification.png` (`3920×2360`) | `mermaid/PF02_ai_return_classification.mmd` | `drawio/BG8_process_flows_v1_2.drawio` (Tab 2) |
| **PF-03** | Quy trình Truy vấn & Kiểm chứng Số liệu của AI Agent | `svg/PF03_ai_agent_query_flow.svg` (`1960×1180`) | `png/PF03_ai_agent_query_flow.png` (`3920×2360`) | `mermaid/PF03_ai_agent_query_flow.mmd` | `drawio/BG8_process_flows_v1_2.drawio` (Tab 3) |
| **PF-04** | Sơ đồ Phối hợp Liên Phòng ban Xử lý Sụt giảm Phễu (Swimlane) | `svg/PF04_swimlane_operations.svg` (`1960×1220`) | `png/PF04_swimlane_operations.png` (`3920×2440`) | `mermaid/PF04_swimlane_operations.mmd` | `drawio/BG8_process_flows_v1_2.drawio` (Tab 4) |

---

## 3. CHI TIẾT TỪNG SƠ ĐỒ & ĐỐI CHIẾU NGHIỆP VỤ BG8 v1.1 APPROVED

### 3.1. Sơ đồ 1 (`PF-01`): Sơ đồ Luồng Dữ liệu Tổng thể (Data Flow)

- **Chuỗi luồng chính:** Hệ thống nguồn (`10 CSV gốc — 4.534.646 dòng + Lịch VN 731 ngày`) → Tiếp nhận Read-Only & khóa SHA-256 → Kiểm tra Schema, PK/FK & đối soát `B1–B2.3` (`ĐẠT` / `KHÔNG ĐẠT`) → Làm sạch `AUTO_SAFE` (`CR-08..CR-14`) → Kiểm tra bản sao trùng & ngoại lệ `CR-01..CR-06` (`CÓ` → tách `10.150` dòng bản sao dư & mirror vào `QT-01..QT-06` / `KHÔNG`) → Xử lý & tổng hợp (`OPT-4A/5A/6A`, Pre-Aggregation `CR-05`, lọc kỳ `CR-07`) → Dữ liệu phân tích (`13 bảng Parquet Phase 3` & bảng tổng hợp `BG4–BG5`) → Đối soát `10/10` chỉ tiêu khớp `BG5` (`ĐẠT` / `KHÔNG ĐẠT`) → Kết xuất Dashboard (`Port 8500`, kèm nhãn `BLOCKED` / `PROXY` / `CONDITIONAL` và disclaimer `orders.total_validated`).
- **Tệp hình ảnh:** `svg/PF01_data_flow.svg` | `png/PF01_data_flow.png`.

```mermaid
flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    START(["Bắt đầu Pipeline"]):::startEnd
    RAW[/"Hệ thống Nguồn: 10 CSV gốc (4,53M dòng) + Lịch VN (731 ngày)"/]:::dataNode
    INGEST["Tiếp nhận Dữ liệu: Đọc Read-Only & Khóa SHA-256"]:::proc
    CHK_DQ{"Kiểm tra Schema, PK/FK & Đối soát B1–B2.3?"}:::dec
    ERR_SCHEMA["Ghi Sổ Ngoại lệ & Báo Data Steward (HITL)"]:::proc
    END_HALT(["Dừng Pipeline (Chờ xử lý HITL)"]):::startEnd
    CLEAN["Làm sạch AUTO_SAFE: Chuẩn hóa CR-08..CR-14"]:::proc
    CHK_ANOM{"Có bản sao trùng / ngoại lệ CR-01..06?"}:::dec
    QT_STORE[/"Kho Quarantine QT-01..06 (Tách 10.150 dòng & Mirror)"/]:::dataNode
    PROCESS["Xử lý & Tổng hợp: OPT-4A/5A/6A, Pre-Agg CR-05 & Lọc CR-07"]:::proc
    PARQUET[/"Dữ liệu Phân tích: 13 Bảng Parquet Phase 3 & BG4–BG5"/]:::dataNode
    CHK_RECON{"Đối soát 10/10 chỉ tiêu khớp BG5 (lệch = 0)?"}:::dec
    ERR_RECON["Chặn xuất bản & Truy vết sai số"]:::proc
    END_BLOCK(["Tạm dừng Xuất bản"]):::startEnd
    DASH["Kết xuất Dashboard F (3 Trang + Nhãn KPI & Disclaimer)"]:::proc
    END_OK(["Kết thúc: Dashboard Sẵn sàng (Port 8500)"]):::startEnd

    START --> RAW --> INGEST --> CHK_DQ
    CHK_DQ -- "KHÔNG ĐẠT" --> ERR_SCHEMA --> END_HALT
    CHK_DQ -- "ĐẠT" --> CLEAN --> CHK_ANOM
    CHK_ANOM -- "CÓ" --> QT_STORE --> PROCESS
    CHK_ANOM -- "KHÔNG" --> PROCESS
    PROCESS --> PARQUET --> CHK_RECON
    CHK_RECON -- "KHÔNG ĐẠT" --> ERR_RECON --> END_BLOCK
    CHK_RECON -- "ĐẠT" --> DASH --> END_OK
```

---

### 3.2. Sơ đồ 2 (`PF-02`): Quy trình AI Phân loại Yêu cầu Trả hàng (AI Return Classification)

- **Chuỗi luồng chính & 2 nhánh bảo vệ bắt buộc:**
  1. **Nhánh lỗi dữ liệu (`KHÔNG ĐẠT` tại bước Kiểm tra Dữ liệu):** Khi phiếu trả hàng thiếu khóa (`order_id`, `sku`, `size`), không khớp đơn gốc hoặc thiếu `reason_text`, hệ thống cách ly bản ghi lỗi và chuyển CSKH bổ sung thông tin trước khi phân loại.
  2. **Nhánh ngoại lệ khóa ghép đa trị (`CÓ` tại cổng `CR-05`):** Gắn cờ `QT-05` (`20` khóa ghép đa trị / `63` dòng `order_items`), bắt buộc nối qua `returns_preagg` (`5.842` khóa tổng hợp từ `5.845` phiếu `returns`) để chống fan-out `refund_amount` và giữ `KPI-08B = BLOCKED` (do thiếu cột `return_qty`).
  3. **Phân loại AI & Đánh giá độ tin cậy / ngưỡng:** Gán nhãn 7 nhóm MECE (Cohen's Kappa = `0,9090` trên `n = 200`). Nếu nhãn mơ hồ (`L7` hoặc xung đột từ khóa → `KHÔNG ĐẠT`) thì chuyển **Người kiểm tra (QA/CSKH)**; nếu `ĐẠT` thì tổng hợp `KPI-08A` & `KPI-08C [PROXY]` và kiểm tra ngưỡng cảnh báo (`KPI-08C > 10%` hoặc tăng đột biến DiD như Bảng size v2 `23,86%`, DiD `+8,25 pp`, `p = 8,59e-05`) để chuyển **Bộ phận Sản phẩm / R&D**.
- **Tách bạch As-Is / To-Be (bảo toàn `AUD-BG8-01`):** Số liệu Bảng size v2 (`23,86%`, hoạt động tiếp diễn đến `31/12/2025`) là quan sát lịch sử `[As-Is]`; cơ chế tự động đẩy phiếu cảnh báo sang R&D để rà soát bảng size là quy trình mục tiêu `[To-Be]`.
- **Tệp hình ảnh:** `svg/PF02_ai_return_classification.svg` | `png/PF02_ai_return_classification.png`.

```mermaid
flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    START(["Bắt đầu Tiếp nhận"]):::startEnd
    RET_DATA[/"Yêu cầu Trả hàng OMS/CSKH (5.845 phiếu: order_id, sku, size, lý do)"/]:::dataNode
    INGEST["Tiếp nhận & Chuẩn hóa UPPER(TRIM(size))"]:::proc
    CHK_VALID{"Kiểm tra Dữ liệu: Đủ khóa, khớp đơn & lý do hợp lệ?"}:::dec
    DQ_ERR["Nhánh Lỗi Dữ liệu: Cách ly & Chuyển CSKH bổ sung"]:::proc
    END_ERR(["Dừng: Chờ Bổ sung Dữ liệu"]):::startEnd
    CHK_CR05{"Ngoại lệ Khóa đa trị M:N (CR-05)?"}:::dec
    QT05[/"Ngoại lệ QT-05 (20 khóa): Gắn cờ & Nối Pre-Agg (KPI-08B BLOCKED)"/]:::dataNode
    AI_CLS["Phân loại AI: Gán nhãn 7 nhóm MECE (Kappa = 0,9090)"]:::proc
    CHK_CONF{"Đánh giá Độ tin cậy: Nhãn L1..L6 rõ ràng?"}:::dec
    HUMAN["Chuyển Người Kiểm tra (QA/CSKH duyệt nhãn L7/xung đột)"]:::proc
    END_QA(["Kết thúc: Hoàn tất Kiểm duyệt QA"]):::startEnd
    AGG_KPI["Tổng hợp KPI-08A & KPI-08C [PROXY] theo SKU"]:::proc
    CHK_ALERT{"Vượt ngưỡng KPI-08C > 10% hoặc tăng DiD?"}:::dec
    ESC_PROD["Chuyển Bộ phận Sản phẩm / R&D (vd Size v2 = 23,86%)"]:::proc
    END_PROD(["Kết thúc: Cảnh báo Khẩn Sản phẩm"]):::startEnd
    STD_DATA[/"Dữ liệu Báo cáo 7 Nhóm MECE & Hoàn tiền chuẩn"/]:::dataNode
    END_STD(["Kết thúc: Luồng Đổi trả Tiêu chuẩn"]):::startEnd

    START --> RET_DATA --> INGEST --> CHK_VALID
    CHK_VALID -- "KHÔNG ĐẠT" --> DQ_ERR --> END_ERR
    CHK_VALID -- "ĐẠT" --> CHK_CR05
    CHK_CR05 -- "CÓ" --> QT05 --> AI_CLS
    CHK_CR05 -- "KHÔNG" --> AI_CLS
    AI_CLS --> CHK_CONF
    CHK_CONF -- "KHÔNG ĐẠT" --> HUMAN --> END_QA
    CHK_CONF -- "ĐẠT" --> AGG_KPI --> CHK_ALERT
    CHK_ALERT -- "CÓ" --> ESC_PROD --> END_PROD
    CHK_ALERT -- "KHÔNG" --> STD_DATA --> END_STD
```

---

### 3.3. Sơ đồ 3 (`PF-03`): Quy trình Truy vấn & Kiểm chứng Số liệu của AI Agent (AI Agent Query Flow)

- **Chuỗi luồng chính & 3 nhánh bảo vệ:**
  1. **Nhánh Từ chối Guardrail (`KHÔNG ĐẠT` tại `Input Guardrail`):** Chặn mọi yêu cầu ghi/xóa/sửa dữ liệu nguồn (chế độ `Read-Only`) và từ chối truy vấn ngoài phạm vi kỳ `2024–2025` (`CR-07`: năm 2023 hoặc 2 đơn ngày `2026-01-01`).
  2. **Nhánh Thiếu dữ liệu / KPI `BLOCKED` (`KHÔNG` tại cổng Kiểm tra Phạm vi & Trạng thái KPI):** Trả trạng thái `REJECT_INSUFFICIENT_EVIDENCE` cho `KPI-08B` (thiếu `return_qty`), `KPI-21` (thiếu COGS/chi phí vận hành) hoặc chủ đề ngoài phạm vi, kèm gợi ý Top-3 câu hỏi hợp lệ — tuyệt đối không suy diễn số liệu.
  3. **Luồng truy vấn chuẩn & Python Validation:** `Intent Classifier` → `Query Planner` (tách kỳ thời gian, chiều phân tích, công thức) → `Data Query Tools` (`T-01..T-09` Read-Only + Cache khóa tham số SHA-256) → `Python Validation Layer` đối chiếu số đếm (`±0`), tiền tệ (`±0,01 VND`), tỷ lệ (`±0,01 pp`), nhãn `PROXY` / `CONDITIONAL`, độ nhạy `33` ngày `spend_vnd NULL` và disclaimer `orders.total_validated`. Nếu `KHÔNG ĐẠT` → chặn xuất đầu ra (`FAIL`); nếu `ĐẠT` → tổng hợp câu trả lời có bằng chứng + `Execution Trace`.
- **Tệp hình ảnh:** `svg/PF03_ai_agent_query_flow.svg` | `png/PF03_ai_agent_query_flow.png`.

```mermaid
flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    START(["Bắt đầu Truy vấn"]):::startEnd
    USER_Q[/"Câu hỏi Người dùng (Tiếng Việt + Execution ID riêng)"/]:::dataNode
    GUARD{"Input Guardrail: Chỉ đọc & trong kỳ 2024–2025?"}:::dec
    REJ_GUARD["Từ chối Thao tác Ghi / Ngoài kỳ (CR-07: 2023, 2026)"]:::proc
    END_REJ(["Kết thúc: Từ chối An toàn"]):::startEnd
    INTENT["Intent Classifier: Chuẩn hóa & Phân loại Ý định"]:::proc
    CHK_DATA{"Có đủ dữ liệu & KPI không bị BLOCKED?"}:::dec
    MISS_DATA["Thông báo Thiếu Dữ liệu / KPI BLOCKED + Gợi ý Top-3"]:::proc
    END_MISS(["Kết thúc: Báo Thiếu Dữ liệu / BLOCKED"]):::startEnd
    PLANNER["Query Planner: Bóc tách Kỳ lọc, Chiều & Công thức"]:::proc
    TOOLS["Data Query Tools (T-01..T-09 Read-Only + Cache SHA-256)"]:::proc
    RAW_RES[/"Dữ liệu Kết quả Truy vấn: raw_metrics & row_counts"/]:::dataNode
    PY_VAL{"Python Validation: Khớp số gốc, nhãn & disclaimer?"}:::dec
    BLK_FAIL["Chặn Xuất Đầu ra (FAIL) & Ghi log kiểm toán"]:::proc
    END_FAIL(["Kết thúc: Chặn Lỗi Validation"]):::startEnd
    ANSWER["Tổng hợp Trả lời Có Bằng chứng (6 khối + Citations)"]:::proc
    TRACE_OUT[/"Hồ sơ Phản hồi & Execution Trace (.md / .json)"/]:::dataNode
    END_PASS(["Kết thúc: Trả lời Đạt Kiểm chứng"]):::startEnd

    START --> USER_Q --> GUARD
    GUARD -- "KHÔNG ĐẠT" --> REJ_GUARD --> END_REJ
    GUARD -- "ĐẠT" --> INTENT --> CHK_DATA
    CHK_DATA -- "KHÔNG" --> MISS_DATA --> END_MISS
    CHK_DATA -- "CÓ" --> PLANNER --> TOOLS --> RAW_RES --> PY_VAL
    PY_VAL -- "KHÔNG ĐẠT" --> BLK_FAIL --> END_FAIL
    PY_VAL -- "ĐẠT" --> ANSWER --> TRACE_OUT --> END_PASS
```

---

### 3.4. Sơ đồ 4 (`PF-04`): Sơ đồ Phối hợp Liên Phòng ban Xử lý Sụt giảm Phễu (Operational Swimlane)

- **Phân làn ngang rõ 4 bộ phận & người chịu trách nhiệm:**
  - **Làn 1 — BI & Analytics (`Chịu trách nhiệm: BI Lead / Data Analyst`):** Phát hiện cảnh báo phễu giảm (`Checkout → Payment` tại `mobile-3.2` = `34,63%`, giảm `-19,47 pp` so với `mobile-3.1` `54,10%`), kiểm định DiD & CMH loại trừ nhiễu mùa vụ (`CÓ` / `KHÔNG`), và đo lại chuyển đổi sau khắc phục trên cả hai chuẩn Presence & Strict (`CR-16`; quan sát lịch sử `[As-Is]` tại `mobile-3.3` = `55,35%`).
  - **Làn 2 — Sản phẩm Số / Product (`Chịu trách nhiệm: Digital Product Manager`):** Khoanh vùng phiên bản `mobile-3.2`, báo hãm mở rộng traffic trả phí vào luồng lỗi, phối hợp đặc tả log cổng thanh toán (`GAP-BG8-02`) và nghiệm thu ngưỡng phục hồi CVR (`≥ 54,10%`).
  - **Làn 3 — Công nghệ / IT & QA (`Chịu trách nhiệm: Engineering Lead & QA`):** Vá lỗi kỹ thuật luồng thanh toán, bổ sung telemetry cổng thanh toán, kiểm thử QA Staging & Canary Rollout `10% → 50% → 100%` `[Quy trình đề xuất To-Be]` (`ĐẠT` / `KHÔNG ĐẠT`), kích hoạt Rollback khẩn nếu chưa đạt và lưu hồ sơ nghiệm thu.
  - **Làn 4 — Marketing & Ban Giám đốc (`Chịu trách nhiệm: Growth Lead & Giám đốc`):** Tạm hãm mở rộng chi tiêu quảng cáo vào phiên bản lỗi; chỉ sau khi QA `ĐẠT` mới kích hoạt thí điểm dịch chuyển ngân sách Kịch bản S1 (`15–20%`, `[CONDITIONAL / To-Be]`) kết hợp kiểm định thực địa Geo-lift / Holdout.
- **Tệp hình ảnh:** `svg/PF04_swimlane_operations.svg` | `png/PF04_swimlane_operations.png`.

```mermaid
flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    subgraph L1["Làn 1: BI & Phân tích Dữ liệu (BI Lead / Data Analyst)"]
        S_ALERT(["Bắt đầu: Phát hiện Cảnh báo Phễu Giảm"]):::startEnd
        D_ALERT[/"Dữ liệu Cảnh báo: Checkout → Payment giảm (-19,47 pp ở mobile-3.2)"/]:::dataNode
        CHK_NOISE{"Kiểm định DiD & CMH: Lỗi do phiên bản (không phải mùa vụ)?"}:::dec
        END_NOISE(["Kết thúc: Ghi nhận Biến động Mùa vụ"]):::startEnd
        REMEASURE["Đo lại Chuyển đổi: Presence & Strict (CR-16; mobile-3.3 = 55,35%)"]:::proc
    end

    subgraph L2["Làn 2: Bộ phận Sản phẩm Số (Digital Product Manager)"]
        PROD_CHK["Product Kiểm tra: Khoanh vùng bản mobile-3.2 & bước rơi thanh toán"]:::proc
        PROD_ROLL["Phối hợp Rollback Khẩn & Bổ sung Đặc tả Log Cổng TT"]:::proc
        CHK_RECOV{"CVR phục hồi đạt ngưỡng chuẩn (>= 54,10%)?"}:::dec
    end

    subgraph L3["Làn 3: Bộ phận Công nghệ / IT & QA (Engineering Lead & QA)"]
        IT_FIX["IT Sửa lỗi: Vá luồng thanh toán, thêm telemetry & Canary"]:::proc
        CHK_QA{"QA Staging & Canary 10%→50% đạt chuẩn?"}:::dec
        IT_REOPEN["IT Kích hoạt Rollback Bản ổn định & Mở phiếu vá lại"]:::proc
        D_SIGN[/"Hồ sơ Nghiệm thu Phục hồi CVR & Hiệu quả Kịch bản"/]:::dataNode
    end

    subgraph L4["Làn 4: Bộ phận Marketing & Ban Giám đốc (Growth Lead & HITL)"]
        MKT_ADJ["Marketing Điều chỉnh Ngân sách: Hãm khi lỗi; sau vá thí điểm S1 (15–20%) + Geo-lift"]:::proc
        END_ROLL(["Dừng Thí điểm: Giữ Bản Ổn định"]):::startEnd
        END_DONE(["Kết thúc: Hoàn tất Khắc phục & Tối ưu"]):::startEnd
    end

    S_ALERT --> D_ALERT --> CHK_NOISE
    CHK_NOISE -- "KHÔNG" --> END_NOISE
    CHK_NOISE -- "CÓ" --> PROD_CHK --> IT_FIX --> CHK_QA
    CHK_QA -- "KHÔNG ĐẠT" --> PROD_ROLL --> PROD_CHK
    CHK_QA -- "ĐẠT" --> MKT_ADJ --> REMEASURE --> CHK_RECOV
    CHK_RECOV -- "KHÔNG ĐẠT" --> IT_REOPEN --> END_ROLL
    CHK_RECOV -- "ĐẠT" --> D_SIGN --> END_DONE
```

---

## 4. BẢO TOÀN CAVEAT, GAP & TÍNH BẤT BIẾN CỦA BASELINE

1. **Bảo toàn 100% Baseline `BG1–BG9 APPROVED` (`132/132` tệp):** Không chỉnh sửa hay ghi đè bất kỳ tệp nào trong `H_Final_Delivery/BG8_Process_Flows/` (`BG8 v1.1 APPROVED`) hoặc `H_Final_Delivery/BG9_executive_report_and_slides/` (`BG9 v1.0 APPROVED`). Toàn bộ sản phẩm nâng cấp trực quan được đóng gói độc lập tại `H_Final_Delivery/BG8_Process_Flows_v1_2/`.
2. **Giữ nguyên các trạng thái quản trị & giới hạn bằng chứng:**
   - `BG3.2 = CONDITIONALLY_CLOSED` (`CR-07` lọc ở tầng truy vấn; `CR-15..CR-22` giữ `BLOCKED`).
   - `KPI-08B` và `KPI-21 = BLOCKED`; `KPI-08C = PROXY`; `KPI-20` và `Q8 = CONDITIONAL`.
   - `orders.total_validated` là giá trị đối soát tính toán (`subtotal - discount + shipping_fee`), chưa phải số tiền thực thu đã xác minh từ cổng thanh toán.
   - Bảo toàn nguyên trạng 4 khoảng trống vận hành `GAP-BG8-01..04` đã công bố tại `BG8_recommendations_and_gaps.md`.
