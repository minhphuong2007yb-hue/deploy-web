# BG8 – HỆ THỐNG 4 SƠ ĐỒ LUỒNG XỬ LÝ (`PROCESS FLOW DIAGRAMS v1.0`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục H – Final Delivery (`BG8 v1.0`) | **Ngày lập:** `17/12/2026`  
**Cơ sở kế thừa:** Toàn bộ `119/119` tệp baseline `BG1–BG7 APPROVED` (`BG3.2 = CONDITIONALLY_CLOSED`)  
**Trạng thái:** `READY_FOR_REVIEW` *(chưa tự phê duyệt; chưa kiểm thử đọc hiểu bởi người ngoài nhóm – xem Mục 6)*

---

## Quy ước Ký hiệu Flowchart Chuẩn Áp dụng Xuyên suốt

- `([...])` **Hình bầu dục (Terminator):** Điểm bắt đầu / Điểm kết thúc hoặc Đầu vào / Đầu ra cuối.
- `[...]` **Hình chữ nhật (Process Step):** Bước xử lý kỹ thuật hoặc hành động nghiệp vụ (ghi rõ `[Bộ phận chịu trách nhiệm]`).
- `{...}` **Hình thoi (Decision / Gate):** Điểm kiểm tra điều kiện logic, ngưỡng cảnh báo hoặc chốt chặn `HITL`.
- `[(...)]` **Hình trụ (Data Store / Baseline):** Kho dữ liệu bất biến, bảng sạch Parquet, sổ Quarantine hoặc báo cáo `APPROVED`.

---

## 1. Sơ đồ 1 (`PF-01`): Luồng Dữ liệu Từ Hệ thống Nguồn Đến Dashboard (`End-to-End Data Flow`)

### 1.1. Sơ đồ Mermaid (`PF-01`)

```mermaid
flowchart TD
    SRC(["Đầu vào: 10 CSV Nguồn data/raw (4.534.646 dòng) + Lịch VN B2.5 (731 ngày)"])
    ING["[Data Engineering] Tiếp nhận Read-Only & Khóa SHA-256 (0 ghi đè CSV gốc)"]
    CHK_STRUCT{"[Data Quality] Kiểm tra Schema, PK/FK & Đối soát B1-B2.3?"}
    ERR_SCHEMA["[Data Steward + HITL] Ghi nhận Exception Register & Dừng Pipeline nếu vỡ bất biến"]
    P1["[Data Engineering] Phase 1 AUTO_SAFE (CR-08..CR-14: chỉ thêm cột chuẩn hóa, giữ 4.534.646 dòng)"]
    CHK_DUP{"[Database Auditor] Phát hiện Exact Full-Row Duplicates (CKPT-02)?"}
    QT_123[("Quarantine QT-01..03: Tách 10.150 bản sao dư (sessions 4.000, events 6.000, orders 150)")]
    P2["[Data Engineering] Phase 2 Dedup Working Copy (4.524.496 dòng, giữ MIN source_row_id)"]
    CHK_ANOM{"[Data Quality + HITL] Ngoại lệ qty/M:N/10x/ngoài kỳ/NULL (CKPT-03 & CKPT-04)?"}
    QT_456[("Mirror QT-04..06 (661 + 63 + 145 dòng) + Khóa BLOCKED CR-15..22 (giữ 33 NULL spend, 98.269 đảo ts)")]
    MODEL[("Mô hình Dữ liệu Chuẩn Phase 3: 11 bảng + 2 bảng CR-05 Pre-Agg (0 fan-out)")]
    QRY_FILTER["[Analytics Layer] Bộ lọc truy vấn kỳ 2024-2025 (loại 2 đơn 2026-01-01 theo CR-07) & tổng hợp BG4-BG5"]
    CHK_RECON{"[QA Reviewer] Đối chiếu 10/10 chỉ tiêu với BG4-BG5 sai lệch = 0?"}
    DASH(["Đầu ra: BG6 Streamlit Dashboard 3 Trang (kèm nhãn BLOCKED/PROXY/CONDITIONAL & Disclaimer)"])

    SRC --> ING --> CHK_STRUCT
    CHK_STRUCT -- "Lỗi cấu trúc / lệch SHA-256" --> ERR_SCHEMA
    CHK_STRUCT -- "Đạt 100% Reference Existence" --> P1 --> CHK_DUP
    CHK_DUP -- "Có 10.150 dòng trùng hoàn toàn (HITL CKPT-02)" --> QT_123 --> P2
    CHK_DUP -- "Không trùng" --> P2
    P2 --> CHK_ANOM
    CHK_ANOM -- "Có ngoại lệ CR-04..06 & CR-15..22 (HITL CKPT-03)" --> QT_456 --> MODEL
    CHK_ANOM -- "Bản ghi chuẩn" --> MODEL
    MODEL --> QRY_FILTER --> CHK_RECON
    CHK_RECON -- "Sai lệch khác 0" --> ERR_SCHEMA
    CHK_RECON -- "Khớp 10/10 = 100%" --> DASH
```

### 1.2. Đặc tả Đầu vào, Đầu ra, Quyết định, Ngoại lệ & Trách nhiệm (`PF-01`)

| Thành phần | Nội dung chi tiết (căn cứ `BG2–BG6 APPROVED`) | Bộ phận chịu trách nhiệm |
|---|---|---|
| **Đầu vào** | `10` tệp CSV gốc tại `data/raw/` (`4.534.646` dòng, `64` cột vật lý) + bảng lịch `BG2_B2.5_vn_calendar_2024_2025.csv` (`731` ngày). | Data Engineering |
| **Quyết định & Chốt chặn HITL** | (1) Kiểm tra Schema/SHA-256 & `12/12` FK; (2) `HITL CKPT-02` duyệt tách `10.150` dòng trùng hoàn toàn; (3) `HITL CKPT-03` duyệt `OPT-4A/5A/6A` (Flag-and-Mirror, không xóa dòng); (4) Đối soát `10/10` chỉ tiêu trước khi hiển thị lên `BG6`. | Data Quality Auditor + `USER – HITL` |
| **Xử lý ngoại lệ** | `QT-01..03` lưu bản sao dư khôi phục `100%` bằng `UNION ALL`; `QT-04..06` lưu bản sao đối chiếu (`661` dòng trùng/lệch `qty`, `63` dòng khóa đa trị `M:N`, `145` đơn `total` gấp `10×`); `2` đơn `2026-01-01` (`DH0065164`, `DH0065165`) giữ trong kho và lọc ở tầng truy vấn (`CR-07`); giữ nguyên `33` ngày `spend_vnd NULL` và `98.269` cặp `event_ts` đảo thứ tự (`CR-16`). | Data Steward + Analytics Engineer |
| **Đầu ra** | Kho `data/cleaned/phase3_ckpt03/` (`13` bảng Parquet), bảng tổng hợp `BG4`/`BG5` và `BG6 Dashboard` 3 trang kèm nhãn `KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`, disclaimer `orders.total_validated`. | BI / Analytics Team |

---

## 2. Sơ đồ 2 (`PF-02`): Quy trình Phân loại Lý do Trả hàng Bằng AI (`AI Return Classification Flow`)

### 2.1. Sơ đồ Mermaid (`PF-02` — Bắt buộc có Nhánh Lỗi Dữ liệu & Kiểm tra Ngưỡng)

```mermaid
flowchart TD
    RET_IN(["Đầu vào: Yêu cầu trả hàng mới từ OMS/CSKH (return_id, order_id, sku, size, reason_text, refund_amount)"])
    DQ_CHK{"[Data Quality Gate] Kiểm tra hợp lệ: đủ khóa, reason_text khác rỗng, khớp đơn hàng?"}
    DQ_ERR["[Nhánh Lỗi Dữ liệu - CSKH / Data Steward] Cách ly bản ghi lỗi schema/khóa mồ côi & yêu cầu CSKH bổ sung"]
    CR05_CHK{"[Data Engineering] Khóa (order_id, sku, UPPER(TRIM(size))) thuộc nhóm đa trị M:N (CR-05)?"}
    CR05_TAG["[Data Engineering] Gắn cờ is_cr05_multivalued_key = True, Mirror QT-05 & bắt buộc nối qua bảng Pre-Agg (cấm suy return_qty)"]
    AI_CLS["[AI Classification Engine] Chuẩn hóa văn bản tiếng Việt & gán nhãn 7 nhóm MECE (L1..L7; Kappa = 0,9090)"]
    CONF_CHK{"[Threshold Gate] Nhãn rõ ràng hay rơi vào L7 / xung đột đa từ khóa?"}
    HUM_REV["[Human Annotator - CSKH/QA] Kiểm tra thủ công, gán nhãn chuẩn & cập nhật tập đối chiếu Gold Standard"]
    AGG_KPI["[Analytics Engine] Tổng hợp KPI-08A (cấp đơn) & KPI-08C [PROXY] theo SKU/Danh mục (giữ KPI-08B = BLOCKED)"]
    ALERT_CHK{"[Threshold Gate] Tỷ lệ trả size KPI-08C [PROXY] của SKU/Cohort vượt ngưỡng cảnh báo (> 10% hoặc tăng đột biến DiD)?"}
    ESC_PROD(["Đầu ra A [Bộ phận Sản phẩm / R&D]: Phiếu khẩn rà soát Bảng size / Chất lượng lô hàng (vd CM027-030 = 23,86%)"])
    STD_LOG(["Đầu ra B [Vận hành / Kho / CSKH]: Ghi nhận báo cáo định kỳ & luồng xử lý đổi trả tiêu chuẩn"])

    RET_IN --> DQ_CHK
    DQ_CHK -- "Lỗi: thiếu khóa / reason_text rỗng / lệch đơn" --> DQ_ERR
    DQ_CHK -- "Hợp lệ (5.845 bản ghi kỳ 2024-2025)" --> CR05_CHK
    CR05_CHK -- "Đa trị (20 khóa / 23 dòng returns)" --> CR05_TAG --> AI_CLS
    CR05_CHK -- "Khóa 1:1 chuẩn (5.822 dòng)" --> AI_CLS
    AI_CLS --> CONF_CHK
    CONF_CHK -- "Mơ hồ (L7) hoặc khớp >1 nhóm lý do [GAP-BG8-01]" --> HUM_REV --> AGG_KPI
    CONF_CHK -- "Khớp đơn trị rõ ràng (L1..L6)" --> AGG_KPI
    AGG_KPI --> ALERT_CHK
    ALERT_CHK -- "Vượt ngưỡng (vd Quần jean size v2 = 23,86% > 10%)" --> ESC_PROD
    ALERT_CHK -- "Trong ngưỡng nền (vd nhóm v1 = 1,15%-1,32%)" --> STD_LOG
```

### 2.2. Đặc tả Đầu vào, Đầu ra, Nhánh Lỗi Dữ liệu & Trách nhiệm (`PF-02`)

| Thành phần | Nội dung chi tiết (căn cứ `BG1 Q6`, `BG3 CR-05`, `BG4` & `BG5 Q6`) | Bộ phận chịu trách nhiệm |
|---|---|---|
| **Đầu vào** | Bản ghi trả hàng (`returns`: `5.845` bản ghi kỳ `2024–2025`, tổng hoàn `1.835.367.000 VNĐ`). | OMS / CSKH |
| **Nhánh lỗi dữ liệu (Bắt buộc)** | (1) **Lỗi thiếu/sai cấu trúc (`DQ_ERR`):** Nếu `order_id`/`sku` không tồn tại, `refund_amount < 0` hoặc `reason_text` rỗng/ký tự rác → chuyển `Data Steward` & `CSKH` xác minh trước khi phân loại. (2) **Ngoại lệ khóa đa trị `CR-05` (`CR05_TAG`):** `19` dòng lệch chữ hoa/thường size thô + `20` khóa đa trị (`23` dòng `returns` / `63` dòng `order_items` trong `QT-05`) → chuẩn hóa `UPPER(TRIM(size))`, bắt buộc đi qua `CR-05 Pre-Aggregation Contract` (`0` fan-out), giữ cứng **`KPI-08B = BLOCKED`** (thiếu `return_qty`, cấm chia `refund_amount / unit_price`). | Data Steward / Data Engineering |
| **Kiểm tra ngưỡng (`2` tầng)** | **Tầng 1 (Ngưỡng độ chắc chắn nhãn):** Bộ phân loại `BG4` đạt $\kappa = 0,9090$, Macro-F1 `1,0000` (6 lớp có mẫu) / `0,8571` (7 lớp). Bản ghi rơi vào `L7_OTHER_AMBIGUOUS` hoặc chứa từ khóa xung đột (vừa lỗi size vừa lỗi may) được chuyển **Người kiểm tra (`Human Annotator`)** *(ghi rõ `GAP-BG8-01`: bộ phân loại hiện tại là rule-based tất định, chưa sinh xác suất `[0..1]`)*. **Tầng 2 (Ngưỡng nghiệp vụ cấp SKU/Danh mục):** Khi `KPI-08C [PROXY]` vượt ngưỡng tham chiếu (`> 10%` hoặc DiD tăng có ý nghĩa thống kê $p < 0,01$, thực tế `CM027–030` vọt lên `23,86%` từ `1,63%`), kích hoạt phiếu khẩn gửi **Bộ phận Sản phẩm / R&D**. | QA Annotator & Bộ phận Sản phẩm / R&D |
| **Đầu ra** | Bảng phân loại `7` nhóm MECE, cảnh báo khẩn cấp SKU lỗi size/chất lượng cho Sản phẩm/R&D, hoặc luồng hoàn trả chuẩn cho Kho/CSKH. | Sản phẩm / R&D / CSKH |

---

## 3. Sơ đồ 3 (`PF-03`): Luồng Xử lý Truy vấn của AI Agent (`AI Agent Query Flow`)

### 3.1. Sơ đồ Mermaid (`PF-03`)

```mermaid
flowchart TD
    USR_Q(["Đầu vào: Câu hỏi tiếng Việt của Người dùng (Ban Giám đốc / Marketing / Product / Vận hành)"])
    IN_GRD{"[Input Guardrail & Intent Classifier] Hỏi thao tác ghi/sửa, ngoài kỳ 2024-2025, hay KPI BLOCKED?"}
    INT_TRAP["[Guardrail Router] Gắn cờ bắt buộc: GUARDRAIL_KPI_08B / KPI_21 / OUT_OF_SCOPE_2026 / 2023 / READ_ONLY"]
    INT_BIZ["[Query Planner] Ánh xạ miền câu hỏi Q1..Q8 sang danh sách công cụ chỉ đọc T-01..T-08"]
    TOOLS["[Read-Only Data Query Tools T-01..T-08] Truy xuất bảng chuẩn BG1/BG4/BG5/BG6 APPROVED (0 ghi file, 0 đọc raw CSV)"]
    PY_VAL{"[PythonValidationLayer] Kiểm chứng: đếm lệch = 0, tiền khớp số gốc, % trong +-0,01 pp, đủ nhãn & disclaimer?"}
    REJ_OUT(["Đầu ra Từ chối / Chặn an toàn: REJECT_INSUFFICIENT_EVIDENCE hoặc Thông báo KPI BLOCKED kèm lý do & chỉ số thay thế"])
    FAIL_BLK(["Đầu ra Chặn lỗi nội bộ: FAIL Validation - Chặn xuất câu trả lời chưa khớp bằng chứng & ghi log kiểm tra"])
    EVID_REC["[Evidence, Citation & Recommendation Engine] Lắp ghép khuôn 5 phần: Kết luận -> Bằng chứng -> Khuyến nghị -> Giới hạn -> Citations"]
    ANS_OUT(["Đầu ra Phản hồi Hợp lệ (PASS): Câu trả lời 5 phần + Ngăn JSON raw_metrics & đường dẫn tệp APPROVED"])

    USR_Q --> IN_GRD
    IN_GRD -- "Trúng bẫy KPI BLOCKED / Ngoài kỳ 2023, 2026 / Ghi file" --> INT_TRAP --> TOOLS
    IN_GRD -- "Câu hỏi phân tích hợp lệ trong kỳ 2024-2025" --> INT_BIZ --> TOOLS
    TOOLS --> PY_VAL
    PY_VAL -- "status = REJECT_INSUFFICIENT_EVIDENCE (vd 2023, 2026-01-01, kênh lạ)" --> REJ_OUT
    PY_VAL -- "verdict = FAIL (lệch số gốc hoặc thiếu disclaimer/tag)" --> FAIL_BLK
    PY_VAL -- "verdict = PASS (bao gồm giải thích chuẩn cho KPI BLOCKED)" --> EVID_REC --> ANS_OUT
```

### 3.2. Đặc tả Đầu vào, Đầu ra, Quyết định, Từ chối & Trách nhiệm (`PF-03`)

| Thành phần | Nội dung chi tiết (căn cứ `BG7 Phase 1–4 APPROVED`, `Run 2 = 30/30 PASS`) | Bộ phận / Mô-đun chịu trách nhiệm |
|---|---|---|
| **Đầu vào** | Câu hỏi ngôn ngữ tự nhiên qua `G_AI_Agent/demo/chat_app.py` hoặc API `CoolmateGrowthAssistant.answer()`. | Người dùng cuối |
| **Phân loại ý định & Truy vấn công cụ** | `classify_intent()` nhận diện `11` nhóm ý định (ưu tiên bắt `5` nhóm bẫy Guardrail trước), lập kế hoạch gọi `8` công cụ chỉ đọc `T-01..T-08` trong `data_query_tools.py`. | `CoolmateGrowthAssistant` + `data_query_tools.py` |
| **Kiểm chứng `PythonValidationLayer`** | Đối chiếu số đếm nguyên (`sai lệch = 0`), giá trị tiền gốc chưa làm tròn (`≤ 0,01 VNĐ`), tỷ lệ hiển thị (`±0,01 pp`), kiểm tra bắt buộc nhãn `BLOCKED`/`PROXY`/`CONDITIONAL`, quy tắc phi nhân quả `ST-06`, không cam kết doanh thu `Q8`, và disclaimer `orders.total_validated`. | `PythonValidationLayer` (Tự động) |
| **Nhánh trả lời vs Từ chối** | - **`PASS`:** Xuất phản hồi 5 phần chuẩn tiếng Việt kèm trích dẫn tệp nguồn.<br/>- **`REJECT_INSUFFICIENT_EVIDENCE`:** Từ chối minh bạch khi hỏi ngoài kỳ (`2023`, `01/01/2026` `CR-07`) hoặc ngoài phạm vi dữ liệu.<br/>- **`FAIL`:** Chặn cứng trên giao diện `chat_app.py`, tuyệt đối không hiển thị số liệu sai lệch. | Analytics Owner / AI Governance |

---

## 4. Sơ đồ 4 (`PF-04`): Sơ đồ Phối hợp Liên phòng ban Xử lý Sụt giảm Phễu (`Operational Swimlane Flow`)

### 4.1. Sơ đồ Mermaid Swimlane theo Làn Trách nhiệm (`PF-04`)

```mermaid
flowchart TD
    subgraph L1["Làn 1: Hệ thống Giám sát BI & Analytics (Data / BI Team)"]
        A1(["Phát hiện Cảnh báo: Bước phễu Checkout -> Payment giảm mạnh (vd mobile-3.2 rơi -19,47 pp xuống 34,63%)"])
        A2["[BI Analyst] Chạy kiểm chứng phân rã device x site_version, đối chứng Desktop DiD & phân tầng kênh CMH"]
        A3{"[Decision Gate] Sụt giảm thực sự do phiên bản sản phẩm hay do nhiễu mùa vụ / cơ cấu kênh?"}
        A4(["Ghi nhận biến động mùa vụ / cơ cấu kênh & tiếp tục theo dõi định kỳ"])
        A8["[BI Analyst] Đo lại chuyển đổi sau bản vá (Presence & Strict Chronological theo CR-16) & lập báo cáo nghiệm thu"]
    end

    subgraph L2["Làn 2: Đội Sản phẩm số & Kỹ thuật (Digital Product & Engineering)"]
        P1["[Product + QA/Eng] Khoanh vùng bản phát hành gây lỗi (vd mobile-3.2 từ 10/06-20/08/2025) & kiểm tra luồng thanh toán"]
        P2{"[Decision Gate] Đủ log kỹ thuật xác định nguyên nhân gốc & bản vá đạt QA Staging?"}
        P3["[Engineering] Bổ sung telemetry lỗi cổng thanh toán / trình duyệt [GAP-BG8-02] hoặc kích hoạt Rollback khẩn về bản ổn định"]
        P4["[Product + Eng + HITL] Triển khai bản sửa lỗi qua Canary Rollout 10% -> 50% -> 100% (vd phát hành mobile-3.3)"]
    end

    subgraph L3["Làn 3: Đội Tăng trưởng & Marketing (Performance Marketing & Growth)"]
        M1["[Marketing] Tạm dừng tăng ngân sách mở rộng lưu lượng lạnh vào phễu Mobile đang rò rỉ để tránh đốt chi phí"]
        M2{"[Decision Gate + HITL] Chuyển đổi Mobile sau sửa lỗi đã phục hồi về ngưỡng chuẩn (>= 54%, thực tế mobile-3.3 = 55,35%)?"}
        M3["[Marketing + HITL] Khôi phục & thí điểm tái phân bổ ngân sách thận trọng theo kịch bản S1 (-15%..-20% Brand/Retarg) kèm Geo-lift"]
    end

    A1 --> A2 --> A3
    A3 -- "Chỉ là nhiễu mùa vụ / pha trộn kênh" --> A4
    A3 -- "Xác nhận lỗi tập trung tại site_version (DiD = -1,3221 pp, CMH = 432,92)" --> P1
    A3 -- "Thông báo đồng thời tạm hãm scale traffic Mobile" --> M1
    P1 --> P2
    P2 -- "Chưa rõ lỗi code / QA FAIL" --> P3 --> P1
    P2 -- "Bản vá đạt QA" --> P4 --> A8 --> M2
    M1 --> M2
    M2 -- "Chưa phục hồi (< ngưỡng nền)" --> P3
    M2 -- "Đã phục hồi (mobile-3.3 đạt 55,35%)" --> M3 --> A8
```

### 4.2. Đặc tả Phối hợp Liên phòng ban, Chốt chặn & Trách nhiệm (`PF-04`)

| Làn / Bộ phận | Vai trò, Hành động & Quyết định (căn cứ `BG4 Funnel`, `BG5 Q5` & `BG5 Q8`) | Đầu vào / Đầu ra bàn giao |
|---|---|---|
| **BI & Analytics** | Phát hiện điểm gãy bước `begin_checkout → payment_submitted`; chạy đối chứng **Desktop DiD** và **Cochran-Mantel-Haenszel (CMH)** để loại trừ giả thuyết nhiễu mùa vụ/kênh trước khi báo động kỹ thuật; đo lường lại cả `Presence` và `Strict Chronological` (`CR-16`) sau khi vá lỗi. | **Vào:** Bảng `events`/`sessions` sạch.<br/>**Ra:** Phiếu chẩn đoán kỹ thuật + Báo cáo đo lại CVR sau sửa lỗi. |
| **Sản phẩm số & Kỹ thuật** | Kiểm tra bản phát hành (`mobile-3.2`), thực hiện Rollback nếu chưa khắc phục được ngay, bổ sung telemetry lỗi cổng thanh toán (`GAP-BG8-02`), và phát hành bản sửa lỗi (`mobile-3.3`) theo cơ chế **Canary Rollout `10% → 50% → 100%`**. | **Vào:** Phiếu chẩn đoán điểm gãy phễu.<br/>**Ra:** Bản phát hành đã vá lỗi & đạt QA. |
| **Marketing & Ban Giám đốc (`HITL`)** | **Quy tắc thứ tự vàng (`ST-07`):** Không mở rộng hoặc nhân đôi ngân sách quảng cáo khi phễu Mobile đang rò rỉ; chỉ sau khi BI xác nhận CVR phục hồi (`mobile-3.3` đạt `55,35%`), Marketing mới thí điểm dịch chuyển thận trọng `15%–20%` theo kịch bản `S1` (`Q8 [CONDITIONAL]`) kèm **Geo-lift / Holdout Test**, rồi chuyển lại BI đo lường vòng lặp tiếp theo. | **Vào:** Xác nhận phễu đã phục hồi.<br/>**Ra:** Kế hoạch ngân sách thí điểm có kiểm soát thực địa. |

---

## 5. Ma trận Kiểm tra Tính Nhất quán Xuyên suốt 4 Sơ đồ (`PF-01 ↔ PF-04`)

| Khớp nối / Bất biến quản trị | `PF-01` (Data Flow) | `PF-02` (AI Return Flow) | `PF-03` (AI Agent Flow) | `PF-04` (Operational Swimlane) | Kết luận nhất quán |
|---|---|---|---|---|---|
| **Nguồn dữ liệu chuẩn** | Sinh kho `phase3_ckpt03` + `2` bảng `CR-05 Pre-Agg` | Đọc `returns` nối qua bảng `CR-05 Pre-Agg` (`0` fan-out) | Công cụ `T-01..T-08` chỉ đọc kết quả chuẩn từ `Phase 3`/`BG4`/`BG5`/`BG6` | Cảnh báo & đo lại dựa trên cùng bảng phễu `BG4`/`Phase 3` | **`NHẤT QUÁN 100%`** |
| **Xử lý KPI bị chặn (`KPI-08B`, `KPI-21`)** | Không tự suy `return_qty` hoặc `COGS` | Giữ `KPI-08B = BLOCKED`; dùng `KPI-08A` & `KPI-08C [PROXY]` | Chặn cứng câu hỏi `KPI-08B`/`KPI-21`, trả `BLOCKED` kèm lý do | Không dùng `POAS` giả định khi điều chỉnh ngân sách Marketing | **`NHẤT QUÁN 100%`** |
| **Quy tắc `CR-07` (`2024–2025`) & `CR-16` (`event_ts`)** | Giữ `2` đơn `2026-01-01` trong Parquet, lọc ở tầng truy vấn; giữ `98.269` cặp đảo `ts` | Thống kê `5.845` bản ghi trả trong kỳ `2024–2025` | Từ chối `2026-01-01` (`REJECT_INSUFFICIENT_EVIDENCE`); tách Presence vs Strict | Đo lại phễu sau bản vá trên cả Presence & Strict (`CR-16`) | **`NHẤT QUÁN 100%`** |
| **Điểm kiểm soát Con người (`HITL`)** | `CKPT-02` (Dedup) & `CKPT-03` (`OPT-4A/5A/6A`) | `Human Annotator` duyệt nhãn mơ hồ & Giám đốc SP duyệt thu hồi bảng size `v2` | Chặn cứng `FAIL` validation; gắn nhãn `[CẦN PHÊ DUYỆT QUẢN TRỊ]` cho quyết định lớn | Phê duyệt Canary Rollout & phê duyệt thí điểm ngân sách `S1` + Geo-lift | **`NHẤT QUÁN 100%`** |

---

## 6. Sổ Đăng ký Khoảng trống Bằng chứng (`GAP Register`) & Trạng thái Kiểm thử Đọc hiểu

Tuân thủ nguyên tắc không tự giả định khi chưa có bằng chứng thực tế trong dữ liệu dự án:

| Mã GAP | Sơ đồ liên quan | Mô tả khoảng trống bằng chứng hiện tại | Cách xử lý trung thực trong `BG8 v1.0` |
|---|---|---|---|
| **`GAP-BG8-01`** | `PF-02` | Bộ phân loại lý do trả hàng `BG4` là bộ quy tắc từ khóa tất định (`deterministic rule-based`, đạt $\kappa = 0,9090$, Macro-F1 `1,0000` trên 6 lớp có mẫu), **chưa xuất điểm xác suất tin cậy liên tục `[0,00..1,00]`** cho từng dòng. | Thiết kế cổng ngưỡng `CONF_CHK` chuyển người kiểm tra khi bản ghi rơi vào `L7_OTHER_AMBIGUOUS` hoặc khớp xung đột nhiều nhóm từ khóa; ghi nhận việc bổ sung điểm confidence xác suất khi nâng cấp mô hình ML/LLM ở giai đoạn vận hành sau. |
| **`GAP-BG8-02`** | `PF-04` | Dữ liệu lịch sử `events`/`sessions` không có log hệ điều hành (`iOS`/`Android`), phiên bản trình duyệt, thời gian tải trang và mã lỗi trả về từ cổng thanh toán cho sự cố `mobile-3.2`. | Không tự bịa nguyên nhân cấp dòng code; đưa bước bổ sung telemetry kỹ thuật thành hành động bắt buộc trong làn `Sản phẩm số & Kỹ thuật` (`P3`). |
| **`GAP-BG8-03`** | `PF-01`, `PF-02`, `PF-04` | Hồ sơ dữ liệu `CM-GRW-DA-10` là dữ liệu lịch sử theo lô, chưa có thông số hạ tầng cảnh báo thời gian thực (webhook, tần suất cron job thực tế, SLA phản hồi tính bằng phút/giờ của từng phòng ban). | Chỉ quy định ngưỡng định lượng có bằng chứng từ dữ liệu (`KPI-08C`, DiD, CMH) và đánh dấu cấu hình tần suất vận hành/SLA là đề xuất kiến trúc cần chốt với IT/Vận hành Coolmate. |
| **`GAP-BG8-04`** | Toàn bộ `PF-01..PF-04` | **Kiểm thử khả năng đọc hiểu sơ đồ bởi người ngoài nhóm dự án (`External Non-Team Readability Test`).** | **Trạng thái: `CHƯA THỰC HIỆN (NOT_CONDUCTED)`.** Trong môi trường thực thi AI hiện tại không có người tham gia độc lập ngoài nhóm dự án; tuyệt đối không tự tuyên bố đã kiểm thử người đọc ngoài nhóm. Đề xuất thực hiện bước review nhanh `10–15` phút với `1–2` thành viên ngoài nhóm trước khi báo cáo cuối `BG9`. |
