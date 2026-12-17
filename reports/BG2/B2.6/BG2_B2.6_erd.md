# BG2 – B2.6: MÔ HÌNH QUAN HỆ THỰC THỂ (ERD) & KIẾN TRÚC TÍCH HỢP DỮ LIỆU

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** B – Data Discovery (`BG2`) | **Nhiệm vụ:** `B2.6 – ERD & Data Dictionary`  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026`  
**Điều kiện mở khóa (Stage-Gate):** `B2.5 v1.1.1 = APPROVED (HITL – Người dùng, 16/12/2026 14:21 UTC+7)`  
**Trạng thái hiện tại:** **`APPROVED` (HITL – Người dùng `USER – HITL`, `16/12/2026 14:40 UTC+7`)** *(khóa phiên bản `v1.0`; giữ nguyên toàn bộ ngoại lệ `UNKNOWN / NEEDS_CONFIRMATION`; không coi quan hệ dự kiến sau BG3 là quan hệ đã xác nhận trên dữ liệu thô)*  

---

## 1. Phạm vi & Phân loại Tầng Dữ liệu

Mô hình ERD dưới đây hợp nhất trung thực toàn bộ bằng chứng kiểm toán đã xác nhận từ **B1 (Data Profiling)**, **B2.1 (Primary Key Audit)**, **B2.2 v1.1 (Foreign Key Audit)**, **B2.3 v1.1 (Data Reconciliation)**, **B2.4 v1.1 (Customer Journey Analysis)** và **B2.5 v1.1.1 APPROVED (External Data Enrichment)**.

| Tầng dữ liệu | Số bảng trong ERD | Tên bảng / Tệp nguồn | Số cột hiện hữu | Vai trò trong mô hình |
|---|---:|---|---:|---|
| **1. Dữ liệu nguồn (`RAW_SOURCE`)** | `10` | `campaigns`, `ad_daily_spend`, `sessions`, `events`, `orders`, `order_items`, `products`, `customers`, `returns`, `product_reviews` | `64` | 10 tệp CSV gốc tại thư mục dự án (`4.534.646` dòng); bất biến, không sửa đổi. |
| **2. Dữ liệu bổ sung có JOIN (`EXTERNAL_ENRICHMENT` + `DERIVED_FIELD`)** | `1` | `vn_calendar_2024_2025` *(tệp vật lý: `reports/BG2/B2.5/BG2_B2.5_vn_calendar_2024_2025.csv`, `731` ngày)* | `19` (`15` ngoài + `4` dẫn xuất đối chiếu nội bộ) | Bảng chiều lịch tham chiếu 2024–2025 tích hợp ở cấp ngày `YYYY-MM-DD` (đã HITL `APPROVED`). |
| **3. Dữ liệu tham chiếu bối cảnh & phương pháp (`CONTEXT_ONLY_NO_DIRECT_JOIN` / `METHODOLOGY_REFERENCE_READY`)** | **`0` (Loại trừ khỏi ERD)** | `INT-03` (MOIT, VECOM EBI, Metric, GSO, YouNet ECI), `INT-04` (Routine, YODY, IRP, Dynamic Yield, NRF), `INT-07` (5 tài liệu kỹ thuật Attribution/BSTS/MMM) | `0` | **KHÔNG** vẽ thành bảng có quan hệ JOIN trong ERD; chỉ dùng đối chiếu ngữ cảnh/phương pháp luận ở BG4/BG5. |
| **4. Dữ liệu chưa thu thập được (`BLOCKED_NOT_COLLECTED`)** | **`0` (Loại trừ khỏi ERD)** | `INT-05` (Thời tiết vùng miền), `INT-06` (Thời trang online VN cả năm theo kênh, Google Trends, Giá/KM đối thủ, Chuẩn D2C VN, CPI tháng) | `0` | **KHÔNG** tạo bảng/cột giả; ghi nhận là giới hạn quan sát. |
| **5. Cột đề xuất chưa tạo (`PROPOSED_NOT_YET_CREATED`)** | **`0` cột trong ERD** | `12` cột đề xuất/thiếu schema (VD: `session_date`, `total_validated`, `size_normalized`, `order_item_surrogate_id`, `return_qty [ABSENT]`, `delivery_date [ABSENT]`) | `0` trong ERD (`12` dòng đánh dấu `exists_in_current_data=False` trong Data Dictionary) | **KHÔNG** ghi thành cột đã tồn tại trong hộp thực thể ERD; chỉ theo dõi trong `BG2_B2.6_data_dictionary.csv` cho BG3/BG4. |

---

## 2. Quy ước Ký hiệu ERD (As-Is Discovery Model)

Để **không đơn giản hóa sai lệch các quan hệ bất thường** thành quan hệ `1:N` sạch khi dữ liệu thô chưa được làm sạch ở BG3, sơ đồ tuân thủ nghiêm ngặt các quy ước sau:

1. **Đánh dấu `PK`:** Chỉ gắn `PK` cho các bảng đạt `VALID_PRIMARY_KEY` (`campaigns`, `products`, `customers`, `returns`, `product_reviews`, `vn_calendar_2024_2025`) và `COMPOSITE_KEY_CANDIDATE` (`ad_daily_spend: date + campaign_id`). **KHÔNG** gắn `PK` cho `sessions.session_id` (`4.000` trùng), `events.event_id` (`6.000` trùng), `orders.order_id` (`150` trùng) và `order_items` (`242` dòng trùng hoàn toàn + `88/89` nhóm trùng khóa khác `qty`).
2. **Nét liền (`--`) vs Nét đứt (`..`):**
   - **Nét liền (`||--o{`, `||--|{`, `|o--o{`):** Quan hệ FK trực tiếp **đủ điều kiện áp dụng FK constraint** (`8/12` quan hệ FK đơn cột có bảng cha `VALID_PRIMARY_KEY`, `0` orphan, `0` parent-dup fan-out).
   - **Nét đứt (`}o..o{`, `}|..o{`, `}o..o|`, `||..o{`, `|o..o{`):** Gồm (a) `4/12` quan hệ FK bị chặn bởi duplicate khóa bảng cha ở dữ liệu thô, (b) quan hệ khóa ghép M:N `order_items ↔ returns`, (c) quan hệ gián tiếp qua `session_id` `events ⤑ orders`, (d) quan hệ đối chiếu cấp tổng hợp `ad_daily_spend ↔ sessions`, và (e) `6` liên kết tích hợp lịch `vn_calendar_2024_2025`.
3. **Tên thực thể Mermaid:** Tệp `BG2_B2.5_vn_calendar_2024_2025.csv` được đặt bí danh hợp lệ cú pháp Mermaid là `vn_calendar_2024_2025` (khớp 100% 19 cột vật lý).

---

## 3. Sơ đồ 1 – ERD Tổng thể (10 Bảng Nguồn + 1 Bảng Lịch B2.5)

```mermaid
erDiagram
    campaigns {
        string campaign_id PK "VALID_PK 56 rows"
        string channel "5 channels"
        string campaign_name "56 unique names"
        string objective "5 objectives not in sessions"
        date start_date "YYYY-MM-DD"
        date end_date "YYYY-MM-DD"
    }

    ad_daily_spend {
        date date PK "COMPOSITE_PK part 1 of 2"
        string campaign_id PK,FK "COMPOSITE_PK part 2; FK campaigns"
        float spend_vnd "33 NULL rows keep NULL"
        int impressions "3677 rows 0 NULL"
        int clicks "2191908 total clicks"
    }

    sessions {
        string session_id "INVALID_PK raw 4000 dups; post-BG3 PK"
        string visitor_id "1215938 visitors; non-FK identity"
        string customer_id FK "NULLABLE 86.25pct; 0 orphan"
        timestamp session_start "237120 rows DD/MM/YYYY HH:MM"
        string device "Mobile Desktop"
        string site_version "5 UI versions"
        string traffic_channel "18 raw vals 9 case groups"
        string campaign_id FK "NULLABLE 26.36pct; 0 orphan"
        string landing_page "5 page groups"
        int pages_viewed "1 to 21"
    }

    events {
        string event_id "INVALID_PK raw 6000 dups; post-BG3 PK"
        string session_id FK "NO_FK_CONSTRAINT parent dup"
        timestamp event_ts "98269 out-of-order pairs; 5 in 2026"
        string event_name "5 funnel events; NO order_id"
    }

    orders {
        string order_id "INVALID_PK raw 150 dups; post-BG3 PK"
        string session_id FK "NO_FK_CONSTRAINT parent dup"
        string customer_id FK "VALID_FK customers"
        timestamp order_ts "2 rows 2026-01-01; proxy delivery"
        float subtotal "Matches raw order_items 0 diff"
        float discount "VND non-negative"
        float shipping_fee "0 or 25000 VND"
        float total "145 rows 10x anomaly +854.253M"
        string payment_method "4 methods"
        string order_status "Da giao 95.02pct vs Huy 4.98pct"
    }

    order_items {
        string order_id FK "NO_FK_CONSTRAINT; unconfirmed composite"
        string sku FK "VALID_FK products"
        string size "394 lowercase rows; 19 raw mismatches"
        int qty "242 full dups and 88-89 diff qty"
        float unit_price "56 prices; 0 price conflicts"
    }

    products {
        string sku PK "VALID_PK 64 rows"
        string category "9 categories"
        string product_name "64 unique names"
        float price "Current catalog price VND"
        string size_chart_version "v1 60 SKUs vs v2 4 SKUs"
    }

    customers {
        string customer_id PK "VALID_PK 38369 rows"
        date first_order_date "773 differ first delivered; 1 in 2026"
        string city "6 regions"
        string gender "Nam Nu"
        int birth_year "1975 to 2006"
        int email_subscribed "0 or 1 snapshot"
    }

    returns {
        string return_id PK "VALID_PK 5845 rows; NO return_qty"
        string order_id FK "NO_FK_CONSTRAINT parent dup"
        string sku FK "VALID_FK products"
        string size "5 uppercase sizes"
        date return_date "156 cluster 2025-12-31; lag 0-19d"
        string reason_text "24 unique strings; 200 ko"
        float refund_amount "VND; do not divide by unit_price"
    }

    product_reviews {
        string review_id PK "VALID_PK 11610 rows"
        string sku FK "VALID_FK products"
        string customer_id FK "VALID_FK customers"
        date review_date "354 cluster 2025-12-31"
        int rating "1 to 5 stars"
        string review_text "15 unique strings"
    }

    vn_calendar_2024_2025 {
        date date PK "APPROVED_PK 731 days YYYY-MM-DD"
        int year "2024 2025"
        int month "1 to 12"
        string year_month "YYYY-MM"
        string quarter "YYYY-Q1..Q4"
        int day_of_week_iso "1 to 7"
        int is_weekend "0 or 1"
        int vn_public_holiday_flag "38 official VN holidays"
        string vn_holiday_name "Nullable 693"
        string vn_holiday_source "Official legal notices"
        int double_day_flag "24 public double days"
        int black_friday_flag "2 days US Calendar Ref only"
        int public_shopping_event_flag "26 public ref days"
        string public_shopping_event_name "Nullable 705"
        int internal_supersale_campaign_flag "Derived 42 days CP043-CP056"
        string internal_supersale_campaign_id FK "Derived ref campaigns CP043-CP056"
        string internal_supersale_name "Derived nullable 689"
        string public_vs_internal_match_status "4 MECE statuses"
        string vn_calendar_season_ref "4 calendar seasons ref only"
    }

    campaigns ||--o{ ad_daily_spend : "REL-FK-01 campaign_id (1:0..N; 14 Email missing)"
    campaigns |o--o{ sessions : "REL-FK-02 campaign_id (0..1:1..N; 26.36pct NULL)"
    customers |o--o{ sessions : "REL-FK-03 customer_id (0..1:0..N; 86.25pct NULL)"
    customers ||--|{ orders : "REL-FK-06 customer_id (1:1..N; VALID_FK)"
    customers ||--o{ product_reviews : "REL-FK-12 customer_id (1:0..N; VALID_FK)"
    products ||--|{ order_items : "REL-FK-08 sku (1:1..N; VALID_FK)"
    products ||--|{ returns : "REL-FK-10 sku (1:1..N; VALID_FK)"
    products ||--|{ product_reviews : "REL-FK-11 sku (1:1..N; VALID_FK)"

    sessions }o..o{ events : "REL-FK-04 session_id [RAW M:N 707 keys +4621; post-BG3 1:0..N; NO_FK]"
    sessions }|..o{ orders : "REL-FK-05 session_id [RAW parent-dup 0 M:N +126; post-BG3 1:0..1; NO_FK]"
    orders }o..o{ order_items : "REL-FK-07 order_id [RAW M:N 91 keys +272; post-BG3 1:1..N; NO_FK]"
    orders }|..o{ returns : "REL-FK-09 order_id [RAW parent-dup 0 M:N +9; post-BG3 1:0..N; NO_FK]"

    order_items }o..o{ returns : "REL-COMP-01 (order_id,sku,size) [19 raw mismatch; 3 M:N keys +23 fanout]"
    events }o..o| orders : "REL-IND-01 indirect via session_id [NO order_id in events; 65165 pairs]"
    ad_daily_spend |o..o{ sessions : "REL-AGG-01 (campaign_id,date) [AGGREGATED ONLY; 3991 pairs; NO raw JOIN]"

    vn_calendar_2024_2025 ||..|{ ad_daily_spend : "REL-EXT-01 date (731/731 direct)"
    vn_calendar_2024_2025 ||..o{ sessions : "REL-EXT-02 DATE(session_start) [after BG3 date std]"
    vn_calendar_2024_2025 |o..o{ orders : "REL-EXT-03 DATE(order_ts) [LEFT JOIN; 2 in 2026]"
    vn_calendar_2024_2025 ||..o{ returns : "REL-EXT-04 return_date (720/731 direct)"
    vn_calendar_2024_2025 |o..o{ events : "REL-EXT-05 DATE(event_ts) [LEFT JOIN; 5 in 2026]"
    campaigns |o..o{ vn_calendar_2024_2025 : "REL-EXT-06 internal_supersale_campaign_id (Audit ref CP043-CP056)"
```

---

## 4. Sơ đồ 2 – Cận cảnh Vùng Bất thường Khóa, Fan-out & Liên kết Gián tiếp

Sơ đồ dưới đây trích xuất riêng 6 thực thể cốt lõi chứa các điểm nghẽn chất lượng dữ liệu đã kiểm chứng ở B2.1–B2.5 (chỉ sử dụng đúng các cột đang tồn tại trong dữ liệu, không thêm cột tự bịa):

```mermaid
erDiagram
    sessions {
        string session_id "INVALID_PK raw 4000 dups"
        string visitor_id "1215938 unique"
        string customer_id FK "86.25pct NULL; 4863 buyers absent"
        timestamp session_start "237120 DD/MM/YYYY HH:MM"
    }

    events {
        string event_id "INVALID_PK raw 6000 dups"
        string session_id FK "NO_FK_CONSTRAINT raw"
        timestamp event_ts "98269 out-of-order pairs"
        string event_name "purchase lacks order_id"
    }

    orders {
        string order_id "INVALID_PK raw 150 dups"
        string session_id FK "NO_FK_CONSTRAINT raw"
        timestamp order_ts "2 rows 2026-01-01"
        float total "145 rows 10x anomaly"
        string order_status "61921 Da giao; 3244 Huy"
    }

    order_items {
        string order_id FK "NO_FK_CONSTRAINT raw"
        string sku FK "VALID_FK products"
        string size "394 lowercase"
        int qty "242 full dups; 88-89 diff qty"
    }

    returns {
        string return_id PK "VALID_PK; NO return_qty"
        string order_id FK "NO_FK_CONSTRAINT raw"
        string sku FK "VALID_FK products"
        string size "Uppercase S-XXL"
        date return_date "156 rows 2025-12-31"
    }

    vn_calendar_2024_2025 {
        date date PK "731 days 2024-2025"
        int double_day_flag "24 public double days"
        int black_friday_flag "2 US Calendar Ref days"
        int internal_supersale_campaign_flag "Derived 42 days CP043-CP056"
    }

    sessions }o..o{ events : "RAW M:N 707 keys (+4621 fanout) -> BG3 1:0..N"
    sessions }|..o{ orders : "RAW parent-dup 0 M:N (+126 fanout) -> BG3 1:0..1"
    events }o..o| orders : "INDIRECT session_id ONLY (CAT-5 order_id INSUFFICIENT_EVIDENCE)"
    orders }o..o{ order_items : "RAW M:N 91 keys (+272 fanout) -> BG3 1:1..N"
    orders }|..o{ returns : "RAW parent-dup 0 M:N (+9 fanout) -> BG3 1:0..N"
    order_items }o..o{ returns : "COMPOSITE M:N (19 raw size mismatch; 3 M:N keys +23 fanout)"
    vn_calendar_2024_2025 ||..o{ sessions : "DATE(session_start) after BG3 std"
    vn_calendar_2024_2025 |o..o{ orders : "DATE(order_ts) LEFT JOIN 2 OOS"
    vn_calendar_2024_2025 ||..o{ returns : "return_date direct"
```

---

## 5. Giải thích Chi tiết 7 Phát hiện Bắt buộc Kế thừa trong ERD

| # | Phát hiện kế thừa (B1–B2.5) | Bằng chứng định lượng | Ảnh hưởng thiết kế ERD & Quy tắc sử dụng |
|---|---|---|---|
| **1** | **Trùng khóa chính thô ở 3 bảng lớn** (`sessions`, `events`, `orders`) | `sessions`: `4.000` dup (`100%` exact); `events`: `6.000` dup (`100%` exact); `orders`: `150` dup (`100%` exact) (B2.1). | Không gắn `PK` cho 3 bảng này ở ERD thực trạng; đánh dấu `INVALID_PK raw` / `CANDIDATE_KEY post-BG3`. Cấm JOIN raw vì gây fan-out `+4.621` / `+126` / `+272` / `+9` dòng. |
| **2** | **`order_items` chưa có khóa chính duy nhất** | `(order_id, sku, size)` raw có `330` dòng dư / `329` nhóm (`241` nhóm = `242` dòng full-row dup trên `240` đơn; `88` nhóm khác `qty`; sau `UPPER(size)` tăng lên `89` nhóm khác `qty`). Tổng `qty*unit_price` raw khớp `100%` `orders.subtotal` (`41.801.579.000 VNĐ`, lệch `0`); xóa `242` dòng gây lệch `76.860.000 VNĐ` (B2.1, B2.3.4). | Không tự chỉ định PK và không xóa dòng. Gắn nhãn `PK_UNCONFIRMED_COMPOSITE`, yêu cầu IT quyết định tại cổng BG3 (`order_item_surrogate_id` vs tổng hợp `SUM(qty)`). |
| **3** | **12/12 FK đạt `100%` Reference Existence nhưng chỉ `8/12` đủ điều kiện FK constraint** | `0` Single-column FK Orphan trên cả 12 quan hệ; nhưng `4/12` quan hệ (`events→sessions`, `orders→sessions`, `order_items→orders`, `returns→orders`) bị chặn áp dụng FK constraint do bảng cha còn duplicate PK (B2.2 v1.1). | Tách rõ trong ERD bằng nét liền (`8/12` đủ điều kiện) và nét đứt gắn nhãn `NO_FK` (`4/12` chưa đủ điều kiện). Không gộp `REL-02`/`REL-04` thành `M:N` vì `0` shared M:N keys (ghi đúng `Raw parent-key duplication`). |
| **4** | **Quan hệ khóa ghép `returns ↔ order_items` bị mismatch & M:N** | Raw `(order_id, sku, size)`: `19` Composite Key Mismatch (`99,6749%` match) do `394` dòng `order_items.size` viết thường; sau `UPPER(TRIM(size))` tạm thời: `0` mismatch nhưng vẫn còn **`3` khóa chung bị M:N** (`DH0004901/CM002/M`, `DH0042982/CM036/M`, `DH0052484/CM030/L`, `+23` fan-out) (B2.2 v1.1, B2.3.5). | Vẽ bằng ký hiệu `}o..o{` nét đứt (`REL-COMP-01`), bắt buộc pre-aggregate mỗi phía trước khi JOIN; không mặc định `1 return = 1 order_item`. |
| **5** | **Liên kết `events (purchase) ⤑ orders` chỉ là gián tiếp qua `session_id`** | `events.csv` chỉ có 4 cột (`event_id`, `session_id`, `event_ts`, `event_name`), **KHÔNG có `order_id`** (`CAT-5 = INSUFFICIENT_EVIDENCE`). Đối chiếu gián tiếp qua `session_id` sau khử trùng khớp `65.165/65.165` phiên (`61.921` Đã giao + `3.244` Hủy) (B2.3.3 v1.1, B2.4 v1.1). | Biểu diễn riêng `REL-IND-01` bằng nét đứt `indirect via session_id`; luôn tách sự kiện `purchase` khỏi đơn `Đã giao` (`KPI-03`). |
| **6** | **NULL hợp lệ trên `sessions.campaign_id` và `sessions.customer_id`** | `campaign_id` NULL `521.240` dòng (`26,36%` — Direct, Organic, `73.962` phiên Email không gắn mã); `customer_id` NULL `1.705.614` dòng (`86,25%` — toàn bộ đơn đầu & `4.863` khách mua không xuất hiện tại cột này, gồm `479` phiên hậu-đơn-đầu vẫn NULL) (B2.2, B2.3 v1.1, B2.4 v1.1). | Ký hiệu `|o--o{` (Nullable FK, `0` orphan). Tuyệt đối không đánh đồng NULL với orphan và không dùng `sessions.customer_id` để đếm tổng khách mua. |
| **7** | **Tích hợp lịch ngoài `vn_calendar_2024_2025` ở cấp ngày `YYYY-MM-DD`** | `731` ngày duy nhất (`2024-01-01..2025-12-31`); tách độc lập `double_day_flag` (`24`), `black_friday_flag` (`2` ngày theo **lịch tham chiếu Hoa Kỳ**: `2024-11-29`, `2025-11-28`) và `internal_supersale_campaign_flag` (`42` ngày dẫn xuất từ `CP043–CP056`) (B2.5 v1.1.1 APPROVED). | Gắn 5 liên kết ngày (`REL-EXT-01`–`05`) và 1 liên kết truy vết nội bộ (`REL-EXT-06`). Bắt buộc dùng `LEFT JOIN` cho `orders`/`events` (bảo toàn `2` đơn & `5` events ngày `2026-01-01`) và chuẩn hóa `237.120` dòng `session_start` ở BG3 trước khi ghép `sessions`. |

---

## 6. Danh mục Nguồn Bên ngoài KHÔNG Tạo Bảng / KHÔNG JOIN trong ERD

Theo yêu cầu phạm vi B2.6 và kết quả phê duyệt HITL `B2.5 v1.1.1`, các nhóm dữ liệu sau được **loại trừ hoàn toàn** khỏi các thực thể và đường JOIN của ERD:

| Mã tích hợp B2.5 | Nhóm dữ liệu | Trạng thái B2.5 | Lý do không đưa thành bảng JOIN trong ERD |
|---|---|---|---|
| **INT-03** | Thị trường TMĐT VN (MOIT, VECOM EBI 2025/2026, Metric 4 sàn), Bán lẻ GSO, Thời trang 3 sàn H1/2025 (YouNet ECI) | `CONTEXT_ONLY_NO_DIRECT_JOIN` | Grain cấp năm/nửa năm và khác phạm vi kênh bán so với D2C website; chỉ đối chiếu ngữ cảnh cấp báo cáo. |
| **INT-04** | Đối thủ VN (Routine, YODY) & Chuẩn ngành quốc tế tách riêng (IRP, Dynamic Yield XP² – số liệu động; NRF 2024/2025 – bán lẻ online Mỹ) | `CONTEXT_ONLY_NO_DIRECT_JOIN` | Tham chiếu benchmark ngoài không có khóa nối; không đại diện cho thị trường Việt Nam. |
| **INT-07** | 5 tài liệu kỹ thuật độc lập (`EXT-17`–`EXT-19`, `EXT-20A` Jin et al. 2017, `EXT-20B` Google Meridian) | `METHODOLOGY_REFERENCE_READY` | Tài liệu phương pháp luận hướng dẫn thiết kế mô hình Q2/Q4/Q8 (BG4–BG5), không phải bảng dữ liệu. |
| **INT-05** | Thời tiết thực đo theo ngày × vùng miền | `BLOCKED_NOT_COLLECTED` | Chưa thu thập được và dữ liệu nội bộ thiếu phân rã cấp tỉnh chi tiết (`21,65%` gộp `'Tỉnh khác'`). |
| **INT-06** | Thời trang online VN cả năm 2024–2025 theo kênh (`EXT-16`), Google Trends, Giá/KM đối thủ, Chuẩn D2C VN, CPI tháng | `BLOCKED_NOT_COLLECTED` | Chưa thu thập được nguồn xác thực công khai; tuyệt đối không tự tạo dữ liệu giả. |

---

## 7. Hồ sơ Đồng bộ & Tệp Bàn giao Liên quan

- Từ điển dữ liệu chi tiết (`95` dòng = `64` cột nguồn + `19` cột lịch B2.5 + `12` cột đề xuất/thiếu schema): [BG2_B2.6_data_dictionary.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_data_dictionary.csv)
- Danh mục quan hệ & quy tắc JOIN an toàn (`21` quan hệ): [BG2_B2.6_relationship_register.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_relationship_register.csv)
- Báo cáo kiểm chứng độc lập bằng Python: [BG2_B2.6_validation_report.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_validation_report.md)
