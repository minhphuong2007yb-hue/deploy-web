# BÁO CÁO ĐỐI SOÁT DỮ LIỆU ĐA NGUỒN (TASK B2.3 – DATA RECONCILIATION)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Khám phá, Tích hợp và Làm giàu Dữ liệu (`BG2`)  
**Nhiệm vụ:** B2.3 – Data Reconciliation (Đối soát dữ liệu đa nguồn)  
**Phiên bản:** `v1.0` | **Ngày lập:** `16/12/2026`  
**Phạm vi dữ liệu:** `01/01/2024 – 31/12/2025` (8 bảng CSV gốc trực tiếp tham gia đối soát, chỉ đọc – Read-Only)  
**Script thực thi:** [B2.3_data_reconciliation.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.3_data_reconciliation.py)  
**Execution Log:** [B2.3_execution_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.3_execution_log.txt) (`37,05 giây`, `0` lỗi)  
**Trạng thái hiện tại:** **`READY_FOR_HUMAN_REVIEW`** *(Không tự phê duyệt; chưa triển khai B2.4 hoặc BG3)*

---

## 1. BÁO CÁO TỔNG HỢP (EXECUTIVE SUMMARY)

Nhiệm vụ **B2.3** thực hiện đối soát chéo 5 luồng dữ liệu cốt lõi giữa quảng cáo (`campaigns`, `ad_daily_spend`), hành vi website (`sessions`, `events`), giao dịch (`orders`, `order_items`) và hoàn trả (`returns`, tham chiếu `products`) nhằm xác định mức độ nhất quán trước khi chuyển sang các bước tích hợp sâu và làm sạch dữ liệu (`BG3`). Toàn bộ phép tính được thực thi trực tiếp trên các tệp CSV gốc bằng Python (`Pandas 3.1.1`, `NumPy 2.5.5`) kèm kiểm chứng độc lập bằng `csv.reader` / `csv.DictReader` / `Counter`, **không chỉnh sửa hay ghi đè dữ liệu gốc** và **không dùng số dòng JOIN trực tiếp làm số lượng thực thể**.

### Bảng Tổng hợp Kết quả 5 Nhiệm vụ Đối soát (B2.3.1 – B2.3.5)

| Mã nhiệm vụ | Phạm vi đối soát | Quy mô đầu vào & Khóa duy nhất | Kết quả khớp chính (Evidence) | Dị biệt / Rủi ro trọng yếu | Nhãn kiểm định | Tệp chi tiết |
|---|---|---|---|---|---|---|
| **B2.3.1** | `ad_daily_spend.clicks` ↔ `sessions` (theo `campaign_id`, ngày & UTM) | `2.191.908` clicks (`3.677` dòng, `42` paid campaigns) vs `1.977.412` raw / `1.973.412` distinct sessions (`1.453.245` có `campaign_id`: `1.445.993` paid + `7.252` Email) | Tổng tỷ lệ `paid distinct sessions / clicks = 0,6597` (`diff = 745.915`). Cấp ngày `(campaign_id, date)`: `3.677` cặp khớp, `0` spend-only, `272` paid session-only (100% KOL/KOC), `42` Email session-only. `0` `campaign_id` lạ; `100%` khớp ánh xạ `(channel, objective)` ↔ `LOWER(traffic_channel)`. | `19/42` chiến dịch paid có tỷ lệ ngoài `[0,5; 1,2]` (Google Brand `0,11–0,20`; TikTok/FB Retargeting `1,21–1,57`); `22` KOL/KOC chỉ ghi `spend` 1 ngày nhưng phiên kéo dài `11–15` ngày (`1.038` phiên sau `end_date`); `14` chiến dịch Email không có `ad_daily_spend` & `33` ngày `spend_vnd` NULL (`13.110` clicks / `11.074` sessions). | `NEEDS_INVESTIGATION` / `INSUFFICIENT_EVIDENCE` (Email) | [BG2_B2.3_clicks_sessions_reconciliation.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.3/BG2_B2.3_clicks_sessions_reconciliation.csv) (`4.047` dòng) |
| **B2.3.2** | `sessions.session_id` ↔ `events.session_id` | `1.973.412` distinct sessions (`4.000` trùng) vs `2.303.330` unique events (`6.000` trùng) trên `1.591.677` distinct event sessions | `1.591.677` sessions có ≥1 event (`80,6561%`), `381.735` sessions có `0` event (`19,3439%`); `0` event session mồ côi; `0` sự kiện có `event_ts < session_start`. | JOIN thô với `4.000` sessions trùng gây fan-out `+4.621` dòng events; `6.000` `event_id` trùng tạo `818` phiên giả có `>5` event ở dữ liệu thô (`max = 7`) → về `0` phiên (`max = 5`) sau khử trùng tạm; `88,9%` phiên 0-event vẫn xem ≥2 trang (`pages_viewed >= 2`). | `VERIFIED` | [BG2_B2.3_sessions_events_reconciliation.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.3/BG2_B2.3_sessions_events_reconciliation.csv) (`5` dòng) |
| **B2.3.3** | `events` (`purchase`) ↔ `orders` | `65.325` raw / `65.165` unique `purchase` (`160` trùng) vs `65.315` raw / `65.165` unique `orders` (`150` trùng) | Qua khóa gián tiếp `session_id`: khớp `65.165/65.165` (`100%`), `0` purchase thiếu order, `0` order thiếu purchase (`61.921` Đã giao + `3.244` Hủy). | **`events.csv` KHÔNG có cột `order_id`** (chỉ có 4 cột) → không thể xác minh quan hệ trực tiếp cấp `order_id`. Chênh lệch `order_ts - event_ts` trải từ `-705s` đến `+1.403s` (`14.760` phiên có `order_ts < event_ts`, chỉ `51` cặp khớp tới giây). | `VERIFIED` (cấp `session_id`) / `INSUFFICIENT_EVIDENCE` (cấp `order_id`) | [BG2_B2.3_purchase_orders_reconciliation.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.3/BG2_B2.3_purchase_orders_reconciliation.csv) (`5` dòng) |
| **B2.3.4** | `orders.order_id` ↔ `order_items.order_id` | `65.165` unique orders (`150` trùng) vs `122.968` raw `order_items` (`242` dòng dư trùng hoàn toàn trong `241` nhóm / `240` đơn) | `65.165/65.165` đơn có chi tiết sản phẩm (`0` thiếu, `0` mồ côi). Trên dữ liệu gốc: `SUM(qty × unit_price) = 41.801.579.000 VNĐ == SUM(orders.subtotal)` trên **100% đơn (`0` VNĐ chênh lệch)**, kể cả trên `88` đơn có nhóm trùng khóa khác `qty`. | **Mô phỏng xóa `242` dòng trùng hoàn toàn** làm **`240` đơn mất cân đối với `orders.subtotal`, tổng lệch `76.860.000 VNĐ`**. Ngoài ra, `145` đơn (`137` Đã giao + `8` Hủy) có `orders.total = 10 × (subtotal - discount + shipping_fee)` (+`854.253.000 VNĐ`). | `VERIFIED` (Raw `subtotal`) / `NEEDS_INVESTIGATION` (242 dups & 145 đơn 10x) | [BG2_B2.3_orders_order_items_reconciliation.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.3/BG2_B2.3_orders_order_items_reconciliation.csv) (`3` dòng) |
| **B2.3.5** | `returns` ↔ `orders` & `order_items` | `5.845` returns (`5.660` distinct `order_id`) vs `65.165` unique orders & `122.968` `order_items` | `returns → orders`: `5.845/5.845` (`100%`, toàn bộ là đơn `Đã giao`, `0` đơn có tổng hoàn tiền `> subtotal`). `order_id+sku`: `5.845/5.845` (`100%`). `order_id+sku+size` raw: `5.826/5.845` (`99,6749%`, `19` rớt) → sau `UPPER(TRIM(size))` tạm: `5.845/5.845` (`100%`). | `19` lệch raw do `order_items.size` viết thường; sau `UPPER(TRIM(size))` vẫn còn **`3` khóa `shared M:N`** (`+23` dòng fan-out nếu JOIN trực tiếp); thiếu cột `return_qty`; `15` bản ghi trả cùng ngày đặt (`lag = 0`) đều rơi đúng cụm **`156` returns ngày `2025-12-31`**. | `VERIFIED` (`order_id`, `order_id+sku`) / `NEEDS_INVESTIGATION` (`size`, M:N, tụ điểm `31/12/2025`) | [BG2_B2.3_returns_reconciliation.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.3/BG2_B2.3_returns_reconciliation.csv) (`5` dòng) |

---

## 2. PHƯƠNG PHÁP ĐỐI SOÁT VÀ KIỂM SOÁT CHẤT LƯỢNG

1. **Nguyên tắc chỉ đọc (Read-Only) và bảo toàn nguồn:** Toàn bộ 8 tệp CSV được ánh xạ tự động theo tên thực tế (xác nhận không có hậu tố `(1)` trong workspace; đọc bằng `dtype=str, keep_default_na=False, encoding='utf-8-sig'`). Tuyệt đối không sửa, xóa hay ghi đè dữ liệu gốc; mọi thao tác nhận diện trùng lặp, chuẩn hóa tạm `UPPER(TRIM(size))` hay parse đa định dạng `session_start` (`YYYY-MM-DD HH:MM:SS` và `DD/MM/YYYY HH:MM`) chỉ thực hiện trong bộ nhớ.
2. **Chống sai lệch nhân bản (Anti-Fan-Out):** Không sử dụng số dòng kết quả của phép `JOIN` làm số lượng thực thể. Toàn bộ số đếm thực thể (`sessions`, `events`, `orders`, `returns`) được tính qua tập khóa duy nhất (`DISTINCT` / `set` / `Counter` / `GROUP BY` trước khi so sánh); ảnh hưởng fan-out được tính chính xác bằng công thức số học `SUM(count_A[k] × count_B[k])` mà không làm sai lệch bảng đếm gốc.
3. **Kiểm chứng độc lập (Independent Verification):** Các tổng số và tập khóa trọng yếu được tính bằng 2 luồng độc lập: (a) `pandas` dataframe pipeline và (b) `pure-Python csv.reader / csv.DictReader / Counter` đọc trực tiếp từ tệp gốc trên đĩa. Toàn bộ khẳng định (`assert`) đều đạt khớp 100% (`0` sai số):
   - Tổng `ad_daily_spend.clicks`: `2.191.908 == 2.191.908` (`True`).
   - Tập `session_id` duy nhất của `sessions` (`1.973.412`) và `events` (`1.591.677`): khớp tuyệt đối (`True`).
   - Tập `session_id` của `purchase` events (`65.165`) và `orders` (`65.165`): khớp tuyệt đối (`True`).
   - Tập `order_id` duy nhất của `order_items` (`65.165`) và tổng giá trị `SUM(qty × unit_price)` (`41.801.579.000 VNĐ`): khớp tuyệt đối (`True`).
   - Đối soát 4 cấp `returns ↔ order_items`: khớp tuyệt đối với kiểm định B2.2 (`19` raw mismatch, `3` shared M:N keys, `+23` fan-out).
4. **Quy tắc gắn nhãn & phân tách lập luận:** Mỗi mục đối soát đều ghi đủ: `input_records`, `unique_keys`, `matched_records`, `unmatched_records`, `duplicate_records`, `match_rate_pct`, `formula`, `independent_verification` và 1 trong 4 nhãn chuẩn (`VERIFIED`, `NEEDS_INVESTIGATION`, `INSUFFICIENT_EVIDENCE`, `BLOCKED`), đồng thời tách bạch **Evidence** (bằng chứng dữ liệu), **Interpretation** (diễn giải phi nhân quả) và **Recommendation** (kiến nghị hành động).

---

## 3. KẾT QUẢ CHI TIẾT TỪNG NHIỆM VỤ ĐỐI SOÁT

### 3.1. B2.3.1 – Đối soát Clicks (`ad_daily_spend`) và Sessions (`sessions`)

#### A. Evidence (Bằng chứng định lượng từ Python)

1. **Phân rã tổng thể Sessions và phân biệt nhóm không có `campaign_id`:**
   - Tổng `sessions.csv` gốc: `1.977.412` dòng = `1.973.412` `session_id` duy nhất + `4.000` bản ghi trùng hoàn toàn.
   - **Sessions không có `campaign_id` (NULL/rỗng):** `521.240` dòng thô (`520.167` distinct sessions, chiếm `26,36%`). Phân rã theo `traffic_channel` trên tập distinct: `Trực tiếp (Direct)` = `257.180` + `trực tiếp (direct)` = `944` (`258.124`); `Tự nhiên (Organic)` = `187.334` + `tự nhiên (organic)` = `747` (`188.081`); `Email` không gắn chiến dịch = `73.667` + `email` = `295` (`73.962`).
   - **Sessions có `campaign_id`:** `1.456.172` dòng thô (`1.453.245` distinct sessions, chiếm `73,64%`):
     - `0` sessions có `campaign_id` không tồn tại trong `campaigns.csv` (`unknown_campaign_id = 0`).
     - **`1.445.993` distinct sessions** thuộc **42 chiến dịch trả phí** có dữ liệu trong `ad_daily_spend.csv`.
     - **`7.252` distinct sessions** (`7.261` raw) thuộc **14 chiến dịch Email** (`CP043`–`CP056`) tồn tại hợp lệ trong `campaigns.csv` nhưng có `0` dòng trong `ad_daily_spend.csv`.
2. **Đối chiếu tính nhất quán nguồn UTM (`sessions.traffic_channel` ↔ `campaigns`):**
   - Nếu so sánh trực tiếp `sessions.traffic_channel` với cột đơn `campaigns.channel`, có `669.155` dòng khác chuỗi (`666.086` khác nội dung + `3.069` khác chữ hoa/thường). Tuy nhiên, khi ánh xạ đầy đủ theo cặp **`(campaigns.channel, campaigns.objective)`**, ta ghi nhận **song ánh 100% (0 dòng gán nhầm kênh)** sau khi chuẩn hóa chữ hoa/thường (`5.648` distinct campaign sessions viết thường):
     - `(Facebook Ads, Tìm khách mới)` ↔ `Facebook Ads` (`448.417`) / `facebook ads` (`1.719`) = `450.136`.
     - `(Facebook Ads, Tiếp thị lại)` ↔ `Tiếp thị lại` (`198.453`) / `tiếp thị lại` (`749`) = `199.202`.
     - `(Google Ads, Tìm khách mới)` ↔ `Google – từ khóa chung` (`300.749`) / `google – từ khóa chung` (`1.191`) = `301.940`.
     - `(Google Ads, Thương hiệu)` ↔ `Google – từ khóa thương hiệu` (`164.305`) / `google – từ khóa thương hiệu` (`639`) = `164.944`.
     - `(TikTok Ads, Tìm khách mới)` ↔ `TikTok Ads` (`308.487`) / `tiktok ads` (`1.240`) = `309.727`.
     - `(KOL/KOC, KOL)` ↔ `KOL/KOC` (`19.953`) / `kol/koc` (`91`) = `20.044`.
     - `(Email, Email)` ↔ `Email` (`7.233`) / `email` (`19`) = `7.252`.
3. **Đối soát tổng hợp Clicks vs. Paid Distinct Sessions theo Kênh & Mục tiêu (42 chiến dịch trả phí):**
   - Tổng `clicks` (`ad_daily_spend.csv`): **`2.191.908`** | Tổng `paid distinct sessions`: **`1.445.993`** | Chênh lệch (`clicks - sessions`): **`+745.915`** | Tỷ lệ tổng `sessions/clicks`: **`0,6597`**.

| Kênh (`campaigns.channel`) | Mục tiêu (`objective`) | Số chiến dịch | Tổng Clicks | Distinct Sessions | Chênh lệch (`Clicks - Sessions`) | Tỷ lệ `Sessions / Clicks` | Nhãn kiểm định |
|---|---|---:|---:|---:|---:|---:|---|
| **Google Ads** | Thương hiệu (`CP013–CP016`) | 4 | `1.014.179` | `164.944` | `+849.235` | **`0,1626`** | `NEEDS_INVESTIGATION` |
| **Google Ads** | Tìm khách mới (`CP009–CP012`) | 4 | `385.724` | `301.940` | `+83.784` | `0,7828` | `VERIFIED` |
| **Facebook Ads** | Tìm khách mới (`CP001–CP004`) | 4 | `374.906` | `450.136` | `-75.230` | **`1,2007`** | `NEEDS_INVESTIGATION` (`CP002`, `CP004`) |
| **Facebook Ads** | Tiếp thị lại (`CP017–CP020`) | 4 | `150.187` | `199.202` | `-49.015` | **`1,3264`** | `NEEDS_INVESTIGATION` (`CP019`, `CP020`) |
| **TikTok Ads** | Tìm khách mới (`CP005–CP008`) | 4 | `231.312` | `309.727` | `-78.415` | **`1,3390`** | `NEEDS_INVESTIGATION` (4/4) |
| **KOL/KOC** | KOL (`CP021–CP042`) | 22 | `35.600` | `20.044` | `+15.556` | `0,5630` | `NEEDS_INVESTIGATION` (7/22 & ngày không khớp) |
| **TỔNG 42 CHIẾN DỊCH TRẢ PHÍ** | — | **42** | **`2.191.908`** | **`1.445.993`** | **`+745.915`** | **`0,6597`** | **`NEEDS_INVESTIGATION`** |
| **Email** *(tách riêng)* | Email (`CP043–CP056`) | 14 | `N/A` (không có bảng spend) | `7.252` | `N/A` | `N/A` | `INSUFFICIENT_EVIDENCE` |

4. **Đối soát theo cấp ngày `(campaign_id, date)` (tổng `3.991` dòng chi tiết trong CSV):**
   - Trên 42 chiến dịch trả phí: **`3.677` cặp khớp cả `spend` và `sessions`**, **`0` cặp chỉ có `spend` mà không có `sessions`**, và **`272` cặp chỉ có `sessions` mà không có `spend`**. Toàn bộ `272` cặp session-only này thuộc **22 chiến dịch KOL/KOC**: mỗi chiến dịch KOL/KOC chỉ có duy nhất **1 ngày ghi nhận chi phí và clicks** (`start_date`), trong khi các phiên truy cập gắn `campaign_id` kéo dài **`11–15 ngày`** (`offset = 0..14 ngày` kể từ `start_date`), bao gồm **`1.038` distinct sessions phát sinh sau ngày `end_date`** của khung 7 ngày chiến dịch.
   - Trên 14 chiến dịch Email: `42` cặp `(campaign_id, date)` (`14 × 3 ngày`) đều là `session-only` do không có bảng chi phí Email.
   - Đối với **`33` dòng `spend_vnd` NULL** trong `ad_daily_spend.csv`: cả 33 ngày-chiến dịch này đều có đầy đủ `clicks` (`13.110` clicks) và `sessions` (`11.074` distinct sessions) bình thường.
5. **19 chiến dịch có tỷ lệ `sessions/clicks` bất thường (ngoài vùng tham chiếu `[0,5; 1,2]`):**
   - **Tỷ lệ rất thấp (`< 0,5`):** 4 chiến dịch Google Brand (`CP013 = 0,1143`; `CP014 = 0,1387`; `CP015 = 0,1900`; `CP016 = 0,1980`) và 7 chiến dịch KOL/KOC (`CP037 = 0,3975`; `CP040 = 0,4085`; `CP024 = 0,4350`; `CP041 = 0,4350`; `CP023 = 0,4506`; `CP028 = 0,4510`; `CP022 = 0,4617`).
   - **Tỷ lệ cao bất thường (`> 1,2`, nhiều phiên hơn số click):** 4 chiến dịch TikTok Ads (`CP005 = 1,3292`; `CP006 = 1,3462`; `CP007 = 1,3410`; `CP008 = 1,3381`), 2 chiến dịch Facebook Retargeting 2025 (`CP019 = 1,5108`; `CP020 = 1,5748`) và 2 chiến dịch Facebook Prospecting H2 (`CP002 = 1,2134`; `CP004 = 1,2085`).

#### B. Interpretation (Diễn giải có kiểm soát – Không kết luận nhân quả)

- Không mặc định `clicks == sessions`. Sự chênh lệch ở mức cực đoan theo hai chiều đối lập (`0,11–0,20` ở Google Brand so với `1,21–1,57` ở Facebook/TikTok) cho thấy cơ chế đo đếm click của nền tảng quảng cáo và cơ chế khởi tạo phiên (`session`) trên website có sự khác biệt hệ thống theo từng kênh:
  - **Nhóm `sessions << clicks` (Google Brand `0,11–0,20`, KOL/KOC `0,40–0,73`):** Các nguyên nhân khả dĩ bao gồm người dùng nhấp quảng cáo nhiều lần trong cùng một phiên, thoát trang trước khi mã tracking tải xong, trình chặn quảng cáo/tracking (ad-blocker/ITP), click không hợp lệ hoặc click vào các phần mở rộng quảng cáo/liên kết không tạo phiên gắn UTM đầy đủ. Riêng với Google Brand, mức chênh lệch `~849.235` clicks (`ratio 0,16`) lớn bất thường và cần xác minh lại định nghĩa `clicks` (ví dụ: có bao gồm tương tác/click lặp hay mất tham số `gclid`/UTM khi chuyển hướng không).
  - **Nhóm `sessions > clicks` (TikTok `1,33–1,35`, Facebook Retargeting 2025 `1,51–1,57`):** Các nguyên nhân khả dĩ gồm một người dùng quay lại website nhiều lần qua liên kết/tab lưu sẵn còn tham số UTM (session timeout 30 phút tạo phiên mới nhưng không phát sinh ad click mới), cơ chế chia sẻ link có sẵn UTM, hoặc khác biệt giữa `link clicks` trên ad platform với `sessions` trên analytics.
  - **KOL/KOC (`272` ngày session-only, `offset 0..14 ngày`):** Phản ánh đặc thù chi phí booking KOL được hạch toán một lần vào ngày đăng video (`start_date`), trong khi người xem tiếp tục truy cập qua link gắn mã trong suốt `11–15` ngày sau đó (kể cả sau `end_date`). Do đó, **không được đối soát hay tính hiệu quả KOL ở cấp đơn ngày**, mà bắt buộc gom theo cửa sổ hậu đăng bài (khớp thiết kế Q4 ở BG1).

#### C. Recommendation (Kiến nghị)

- **Tuyệt đối không dùng `clicks` thay thế `sessions`** (hoặc ngược lại) trong tính toán Conversion Rate và Funnel.
- Yêu cầu đội Marketing/IT xác minh nguyên nhân kỹ thuật của tỷ lệ `0,11–0,20` ở Google Brand (`CP013–CP016`) và `1,33–1,57` ở TikTok/FB Retargeting (`CP005–CP008`, `CP019–CP020`), cũng như xác nhận phạm vi `14` chiến dịch Email và `33` ngày `spend_vnd` NULL trước khi triển khai BG3/BG4.

---

### 3.2. B2.3.2 – Đối soát Sessions (`sessions`) và Events (`events`)

#### A. Evidence (Bằng chứng định lượng từ Python)

1. **Độ phủ thực thể trên tập khóa duy nhất (chống fan-out):**
   - `sessions`: `1.977.412` dòng thô → `1.973.412` distinct `session_id` (`4.000` trùng hoàn toàn).
   - `events`: `2.309.330` dòng thô → `2.303.330` unique `event_id` (`6.000` trùng hoàn toàn), nằm trên `1.591.677` distinct `session_id`.
   - **Sessions có ≥ 1 event:** **`1.591.677`** (`80,6561%` tổng distinct sessions) — `VERIFIED`.
   - **Sessions không có event (`0` event):** **`381.735`** (`19,3439%` tổng distinct sessions) — `VERIFIED`.
   - **Event sessions không tìm thấy trong `sessions.csv` (orphan):** **`0`** (`100,0000%` khớp) — `VERIFIED`.
2. **Phân bố số lượng sự kiện trên mỗi phiên (`events/session`) — Thô vs. Khử trùng `event_id`:**
   - Thống kê trên toàn bộ `1.973.412` distinct sessions (sau khử `6.000` trùng `event_id`): `mean = 1,1672`, `median = 1,0`, `P75 = 1,0`, `P95 = 4,0`, **`max_dedup = 5`** (so với **`max_raw = 7`**).

| Số event trên 1 phiên | Số distinct sessions (Dữ liệu thô – còn `6.000` `event_id` trùng) | Số distinct sessions (Sau khử trùng tạm `6.000` `event_id`) | Ghi chú đối soát |
|---:|---:|---:|---|
| `0` | `381.735` | `381.735` | Không phát sinh bước `view_product` trở đi |
| `1` | `1.238.086` | `1.241.330` | Chỉ đạt bước `view_product` |
| `2` | `158.847` | `156.425` | Đạt tối đa `add_to_cart` |
| `3` | `91.810` | `91.703` | Đạt tối đa `begin_checkout` |
| `4` | `37.373` | `37.054` | Đạt tối đa `payment_submitted` |
| `5` | `64.743` | **`65.165`** | **Khớp chính xác `65.165` phiên có `purchase` / `orders`!** |
| **`6`** | **`813`** | **`0`** | Phiên bất thường hoàn toàn do `event_id` trùng |
| **`7`** | **`5`** | **`0`** | Phiên bất thường hoàn toàn do `event_id` trùng |
| **Tổng distinct sessions** | **`1.973.412`** | **`1.973.412`** | Khớp `100%` kiểm chứng độc lập `csv.reader` |

3. **Kiểm tra phiên bất thường (`> 5` events), tính hợp lý thời gian và đặc điểm nhóm `0` event:**
   - Toàn bộ **`818` phiên có `> 5` events** trên dữ liệu thô (`813` phiên có 6 event + `5` phiên có 7 event) giảm về đúng **`0` phiên** sau khi loại bỏ tạm `6.000` bản ghi trùng `event_id`.
   - Nếu thực hiện `JOIN` trực tiếp `sessions` (còn `4.000` trùng `session_id`) với `events` sẽ làm nhân bản sai lệch thêm **`+4.621` dòng events**.
   - Kiểm tra thứ tự thời gian (`event_ts < session_start` trên `2.303.330` unique events sau parse đa định dạng trong bộ nhớ): **`0` sự kiện vi phạm** (`0` ở định dạng ISO, `0` ở nhóm `237.120` phiên định dạng `DD/MM/YYYY HH:MM` bị lược giây về `:00`).
   - Phân bố `pages_viewed` của `381.735` phiên không có event: `1 trang` = `42.362` (`11,10%`), `2 trang` = `92.852` (`24,32%`), `3 trang` = `102.952` (`26,97%`), `4 trang` = `74.469` (`19,51%`), `5–13 trang` = `69.100` (`18,10%`).

#### B. Interpretation & C. Recommendation

- **Interpretation:** Toàn bộ `818` phiên có `> 5` events ở bản thô không phải hành vi bot hay lặp bước phễu, mà được chứng minh `100%` là hệ quả của `6.000` bản ghi trùng `event_id`. Đồng thời, vì `88,90%` trong số `381.735` phiên không có event vẫn có `pages_viewed >= 2`, nhóm này **không thể quy chụp hoàn toàn là single-page bounce** — nhiều khả năng người dùng chỉ duyệt trang chủ/danh mục/bộ sưu tập mà chưa vào trang chi tiết sản phẩm (`view_product`).
- **Recommendation:** Tại `BG3`, bắt buộc khử trùng `4.000` bản ghi `sessions` và `6.000` bản ghi `events` trước mọi phép `JOIN` phân tích phễu (`Q5`), và luôn giữ đầy đủ tập `1.973.412` distinct sessions làm mẫu số cho Session CVR (`KPI-03`).

---

### 3.3. B2.3.3 – Đối soát Purchase Events (`events`) và Orders (`orders`)

#### A. Evidence (Khám phá Schema & Đối soát 5 phân loại bắt buộc)

1. **Khám phá Schema thực tế `events.csv`:**
   - Danh sách cột thực tế (4 cột): `['event_id', 'session_id', 'event_ts', 'event_name']`.
   - **`events.csv` KHÔNG chứa cột `order_id`** (`order_id in events.columns == False`) và không chứa mã giao dịch thay thế nào khác ngoài `session_id`.
   - 5 giá trị `event_name` trên dữ liệu thô (`2.309.330` dòng): `view_product` (`1.595.845`), `add_to_cart` (`351.241`), `begin_checkout` (`194.445`), `payment_submitted` (`102.474`), **`purchase` (`65.325`)**.
2. **Nhận diện trùng lặp trước khi đối soát (chỉ trong bộ nhớ):**
   - `purchase` events: `65.325` dòng thô → **`65.165` unique `event_id`** (`160` bản ghi trùng hoàn toàn), phân bố trên **`65.165` distinct `session_id`** (tối đa `1` unique purchase event/session).
   - `orders`: `65.315` dòng thô → **`65.165` unique `order_id`** (`150` bản ghi trùng hoàn toàn), phân bố trên **`65.165` distinct `session_id`** (tối đa `1` unique order/session), gồm `61.921` đơn `Đã giao` và `3.244` đơn `Hủy`.
3. **Bảng 5 Phân loại Bắt buộc (trích xuất từ `BG2_B2.3_purchase_orders_reconciliation.csv`):**

| Mã nhóm | Phân loại đối soát | Khóa liên kết | Input (Raw) | Unique Keys | Khớp | Không khớp | Bản ghi trùng | Tỷ lệ khớp | Nhãn kiểm định |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **CAT-1** | Purchase event có đơn hàng tương ứng (qua `session_id`) | `session_id` *(proxy)* | `65.325` | `65.165` | **`65.165`** | `0` | `160` | `100,00%` | `VERIFIED` |
| **CAT-2** | Purchase event không tìm thấy đơn hàng tương ứng (qua `session_id`) | `session_id` | `65.325` | `65.165` | `0` | **`0`** | `160` | `0,00%` | `VERIFIED` |
| **CAT-3** | Đơn hàng có purchase event tương ứng (qua `session_id`) | `session_id` | `65.315` | `65.165` | **`65.165`** | `0` | `150` | `100,00%` | `VERIFIED` |
| **CAT-4** | Đơn hàng không tìm thấy purchase event tương ứng (qua `session_id`) | `session_id` | `65.315` | `65.165` | `0` | **`0`** | `150` | `0,00%` | `VERIFIED` |
| **CAT-5** | **Quan hệ trực tiếp `event_id ↔ order_id` (thiếu cột `order_id`)** | `order_id` *(ABSENT)* | `65.325` | `65.165` | `0` | `65.165` | `160` | `N/A` | **`INSUFFICIENT_EVIDENCE`** |

4. **Kiểm tra đối chiếu thời gian có dấu (`order_ts - purchase_event_ts` trên `65.165` cặp phiên khớp):**
   - `min = -705,0s`, `P25 = +34,0s`, `median = +347,0s` (~5,8 phút), `P75 = +662,0s`, `max = +1.403,0s` (~23,4 phút).
   - `order_ts > event_ts`: `50.354` cặp (`77,27%`); `order_ts == event_ts` (khớp tới giây): `51` cặp (`0,08%`); **`order_ts < event_ts`**: **`14.760` cặp (`22,65%`)**.
   - Đặc biệt, **`2` đơn hàng ngày `2026-01-01`** (`DH0065164`, `DH0065165`) có `purchase` event nằm vào cuối đêm `2025-12-31` (`purchase_events_2026_count = 0`), phản ánh độ trễ đồng bộ `order_ts` vắt qua nửa đêm giao thừa.

#### B. Interpretation & C. Recommendation

- **Interpretation:** Ở cấp độ `session_id`, tập phiên phát sinh `purchase` và tập phiên phát sinh `orders` trùng khớp `100%` (`65.165 == 65.165`, mỗi phiên đúng 1 bản ghi sau khử trùng; chênh lệch `160` dòng ở dữ liệu thô được giải thích 100% bởi `160` `event_id` trùng). Tuy nhiên, do `events.csv` **không có cột `order_id`** và `order_ts` lệch `event_ts` cả hai chiều (`-705s` đến `+1.403s`), **không đủ bằng chứng để khẳng định tồn tại ràng buộc khóa ngoại 1:1 trực tiếp cấp giao dịch trong hệ thống nguồn** — đây chỉ là phép đối chiếu gián tiếp qua `session_id`. Lưu ý thêm: `purchase` event bao gồm cả `3.244` đơn sau đó bị `Hủy`.
- **Recommendation:** Chấp nhận đối chiếu gián tiếp qua `session_id` cho mục đích phân tích phễu (`Q5`), nhưng luôn ghi rõ giới hạn `CAT-5 = INSUFFICIENT_EVIDENCE` và tách rạch ròi giữa `purchase` event (đặt hàng) với `order_status == 'Đã giao'` khi tính doanh thu thực và `KPI-03` Session CVR.

---

### 3.4. B2.3.4 – Đối soát Orders (`orders`) và Order Items (`order_items`)

#### A. Evidence (Dữ liệu gốc vs. Mô phỏng loại `242` dòng trùng hoàn toàn)

1. **Đối chiếu sự tồn tại của khóa `order_id`:**
   - `65.165/65.165` đơn hàng duy nhất đều có ít nhất 1 dòng `order_items` (`100,00%` — `VERIFIED`).
   - `0` đơn hàng không có chi tiết sản phẩm; `0` dòng `order_items` mồ côi.
2. **Đối chiếu tài chính `SUM(qty × unit_price)` vs. `orders.subtotal` theo 2 kịch bản:**

| Kịch bản đối soát | Số dòng `order_items` | Số đơn duy nhất | Số đơn khớp `subtotal` | Số đơn lệch `subtotal` | Tổng `orders.subtotal` (VNĐ) | Tổng `SUM(qty × unit_price)` (VNĐ) | Tổng sai lệch tuyệt đối (VNĐ) | Nhãn kiểm định |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Kịch bản A – Dữ liệu gốc nguyên bản** | `122.968` | `65.165` | **`65.165`** (`100,00%`) | **`0`** | `41.801.579.000` | **`41.801.579.000`** | **`0`** | `VERIFIED` |
| **Kịch bản B – Mô phỏng loại `242` dòng trùng hoàn toàn** *(chỉ trong bộ nhớ)* | `122.726` | `65.165` | `64.925` (`99,6317%`) | **`240`** | `41.801.579.000` | `41.724.719.000` | **`76.860.000`** | **`NEEDS_INVESTIGATION`** |

3. **Phân tách hai hiện tượng trùng trong `order_items` và ngoại lệ `orders.total`:**
   - **Nhóm `242` dòng dư trùng hoàn toàn cả 5 cột (`241` nhóm trên `240` đơn):** Trên dữ liệu gốc, cả `240` đơn này đều khớp `100%` với `orders.subtotal`. Nếu xóa `242` dòng dư này, toàn bộ `240` đơn lập tức mất cân đối với `orders.subtotal`, tổng hụt đúng **`76.860.000 VNĐ`**.
   - **Nhóm `88` nhóm trùng `(order_id, sku, size)` nguyên bản nhưng khác `qty`** (`89` nhóm nếu dùng `UPPER(size)` trên `88` đơn): Trên dữ liệu gốc, **`0/88` đơn bị lệch `orders.subtotal`** (khớp `100%`).
   - **Ngoại lệ `orders.total` (tách biệt với `subtotal`):** `145` đơn duy nhất (`137` `Đã giao` + `8` `Hủy`) có `orders.total = 10 × (subtotal - discount + shipping_fee)`, gây chênh lệch **`+854.253.000 VNĐ`** (`+795.573.000 VNĐ` trên đơn Đã giao), trong khi `orders.subtotal` của chính `145` đơn này vẫn khớp `100%` với `SUM(order_items.qty × unit_price)`.

#### B. Interpretation & C. Recommendation

- **Interpretation:** Bằng chứng đối soát tài chính (`0 VNĐ` sai lệch ở bản gốc vs `76.860.000 VNĐ` sai lệch ở bản mô phỏng xóa) cho thấy **`242` dòng trùng hoàn toàn trong `order_items` KHÔNG THỂ bị kết luận là bản ghi lỗi cần xóa** khi chưa có xác minh nghiệp vụ. Rất có thể hệ thống giỏ hàng/OMS ghi tách các lần khách thêm cùng một `(sku, size, qty)` thành nhiều dòng độc lập và `orders.subtotal` được tính tổng từ toàn bộ các dòng đó. Tương tự, `orders.subtotal` là trường tài chính nhất quán tuyệt đối với `order_items`, còn lỗi nhân 10× chỉ khu trú tại cột `orders.total` của `145` đơn.
- **Recommendation:**
  1. **Tuyệt đối không tự động xóa `242` dòng trùng hoàn toàn** ở `order_items`. Xin xác nhận chính thức của IT/Nghiệp vụ trước BG3 giữa 2 phương án: (a) giữ nguyên `122.968` dòng và cấp `order_item_surrogate_id`, hoặc (b) gộp `SUM(qty)` theo `(order_id, sku, UPPER(size))` thành bảng chuẩn hóa có bảo toàn `SUM(qty × unit_price) = 41.801.579.000 VNĐ`.
  2. Xin phê duyệt cách ly và tái tính `total_validated = subtotal - discount + shipping_fee` cho `145` đơn lỗi hệ số 10× tại BG3.

---

### 3.5. B2.3.5 – Đối soát Returns (`returns`) với Orders và Order Items

#### A. Evidence (3 cấp khóa + chuẩn hóa tạm `UPPER(TRIM(size))` + kiểm tra độ trễ)

1. **Đối soát `returns.order_id ↔ orders.order_id`:**
   - Khớp **`5.845/5.845` (`100,00%`)** trên `5.660` distinct `order_id` — `VERIFIED`.
   - `100%` (`5.845/5.845`) bản ghi trả hàng thuộc đơn trạng thái **`Đã giao`** (`0` thuộc đơn `Hủy`).
   - Kiểm tra tài chính: **`0` đơn** có tổng `SUM(refund_amount) > orders.subtotal`.
   - Rủi ro fan-out: Nếu `JOIN` raw với `orders.csv` còn `150` dòng trùng `order_id` sẽ phát sinh **`+9` dòng nhân bản**.
2. **Đối soát `returns ↔ order_items` qua 4 cấp khóa (Counter exact arithmetic, không sửa dữ liệu gốc):**

| Cấp đối soát | Tổ hợp khóa | Unique Keys (`returns`) | Bản ghi khớp | Không khớp | Shared `M:N` Keys | Fan-out thêm nếu JOIN trực tiếp | Tỷ lệ khớp | Nhãn kiểm định |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **L1** | `order_id` | `5.660` | `5.845` | `0` | `181` | **`+7.611`** | `100,0000%` | `VERIFIED` |
| **L2** | `order_id + sku` | `5.838` | `5.845` | `0` | `7` | **`+105`** | `100,0000%` | `VERIFIED` |
| **L3 (Raw)** | `order_id + sku + size` | `5.842` | `5.826` | **`19`** | `3` | **`+23`** | `99,6749%` | **`NEEDS_INVESTIGATION`** |
| **L4 (Temp Norm)** | `order_id + sku + UPPER(TRIM(size))` | `5.842` | **`5.845`** | **`0`** | **`3`** | **`+23`** | `100,0000%` | **`NEEDS_INVESTIGATION`** |

3. **Chi tiết `3` khóa `shared M:N` còn tồn tại ngay cả sau `UPPER(TRIM(size))` (mỗi bên đều có 2 dòng → tích Descartes 2×2 = 4 dòng):**
   - `DH0004901 | CM002 | M` (`2` dòng `returns` × `2` dòng `order_items`)
   - `DH0042982 | CM036 | M` (`2` dòng `returns` × `2` dòng `order_items`)
   - `DH0052484 | CM030 | L` (`2` dòng `returns` × `2` dòng `order_items`)
   *(Ngoài 3 khóa M:N này, còn `17` khóa khác xuất hiện 1 lần ở `returns` nhưng ≥2 lần ở `order_items`, tạo tổng cộng `+23` dòng fan-out khi LEFT JOIN trực tiếp).*
4. **Kiểm tra tính hợp lý thời gian `return_date - DATE(order_ts)`:**
   - Khoảng trễ: `min = 0 ngày`, `median = 11,0 ngày`, `max = 19 ngày`.
   - `0` bản ghi trả trước ngày đặt (`lag < 0`); `0` bản ghi vượt chính sách 60 ngày (`lag > 60`).
   - Có **`15` bản ghi trả ngay cùng ngày đặt (`lag = 0`)**, và **cả `15/15` bản ghi này đều rơi đúng vào ngày `2025-12-31`** — nằm trong cụm **`156` bản ghi returns tụ điểm bất thường ngày `2025-12-31`** (`lag` từ `0` đến `19` ngày).

#### B. Interpretation & C. Recommendation

- **Interpretation:** Việc `19` bản ghi không khớp ở cấp L3 giảm tuyệt đối về `0` ở cấp L4 chứng minh `100%` sai lệch ghép khóa `size` là do `394` dòng `order_items.size` viết thường (`s/m/l/xl/xxl`), không phải trả sai sản phẩm. Tuy nhiên, ngay cả sau khi chuẩn hóa `size`, quan hệ `returns ↔ order_items` vẫn không phải 1:1 (còn `3` khóa `shared M:N`, `+23` fan-out và thiếu hoàn toàn cột `return_qty`). Ngoài ra, việc `15/15` bản ghi `lag = 0` tập trung 100% vào ngày `2025-12-31` là dấu hiệu mạnh cho thấy ngày trả hàng cuối kỳ có thể bị cắt/ghim trần tại ngày khóa sổ `2025-12-31` (right-censoring / date-capping artifact), cần xác minh kỹ trước khi phân tích `Q6`–`Q7`.
- **Recommendation:** Tại `BG3`, áp dụng chuẩn hóa `UPPER(TRIM(size))` trên bản cleaned, **bắt buộc pre-aggregate** (tổng hợp trước theo `(order_id, sku, size_clean)`) trước mọi phép nối giữa `returns` và `order_items`, giữ trạng thái `BLOCKED` cho `KPI-08B (Unit Return Rate)` do thiếu `return_qty`, và xác minh cơ chế ghi nhận cụm `156` returns ngày `2025-12-31`.

---

## 4. TỔNG HỢP CÁC VẤN ĐỀ CHẤT LƯỢNG DỮ LIỆU (DATA QUALITY EXCEPTIONS)

Toàn bộ `7` ngoại lệ được trích xuất đầy đủ tại [BG2_B2.3_data_quality_exceptions.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.3/BG2_B2.3_data_quality_exceptions.csv):

| Mã ngoại lệ | Nhiệm vụ | Bảng liên quan | Tóm tắt vấn đề & Bằng chứng định lượng | Mức độ | Nhãn | Xác nhận cần từ Con người / IT |
|---|---|---|---|---|---|---|
| **EXC-B23-01** | B2.3.1 | `ad_daily_spend ↔ sessions` | Clicks (`2.191.908`) vs Paid distinct sessions (`1.445.993`), `ratio = 0,6597`; `19` chiến dịch ngoài `[0,5; 1,2]` (Google Brand `0,11–0,20`; TikTok/FB Retargeting `1,21–1,57`); `272` cặp ngày-chiến dịch KOL/KOC chỉ có session (`11–15` ngày, `1.038` phiên sau `end_date`). | High | `NEEDS_INVESTIGATION` | Xác minh cơ chế ghi nhận click nền tảng vs session tracking và khung hạch toán KOL/KOC. |
| **EXC-B23-02** | B2.3.1 | `campaigns ↔ ad_daily_spend ↔ sessions` | `14` chiến dịch Email (`7.252` distinct sessions) không có bảng `ad_daily_spend`; `33` dòng `spend_vnd` NULL vẫn có `13.110` clicks & `11.074` sessions. | High | `INSUFFICIENT_EVIDENCE` | Xác nhận có bổ sung chi phí Email và `33` ngày `spend_vnd` thiếu hay giữ nguyên phạm vi phân tích độ nhạy. |
| **EXC-B23-03** | B2.3.2 | `sessions ↔ events` | `4.000` `session_id` trùng & `6.000` `event_id` trùng gây `+4.621` fan-out và `818` phiên giả `> 5` event ở raw (`0` sau dedup); `237.120` `session_start` định dạng `DD/MM/YYYY HH:MM` thiếu giây (`0` sự kiện `event_ts < session_start`). | Critical | `VERIFIED` | Phê duyệt quy tắc khử trùng `4.000` sessions & `6.000` events và chuẩn hóa timestamp tại BG3. |
| **EXC-B23-04** | B2.3.3 | `events ↔ orders` | `events.csv` chỉ có 4 cột, không có `order_id`; đối chiếu qua `session_id` khớp `100%` (`65.165/65.165`), nhưng `order_ts - event_ts` dao động `-705s..+1.403s` (`2` đơn `01/01/2026` có `purchase` vào `31/12/2025`). | Medium | `INSUFFICIENT_EVIDENCE` | Xác nhận chấp nhận đối chiếu gián tiếp qua `session_id` kèm ghi chú giới hạn không phải khóa giao dịch trực tiếp. |
| **EXC-B23-05** | B2.3.4 | `orders ↔ order_items` | `242` dòng trùng hoàn toàn (`241` nhóm / `240` đơn) & `88`/`89` nhóm trùng khóa khác `qty`. Dữ liệu thô khớp `100%` `orders.subtotal` (`0` VNĐ lệch); mô phỏng xóa `242` dòng làm `240` đơn lệch `76.860.000 VNĐ`. | Critical | `NEEDS_INVESTIGATION` | **BẮT BUỘC xác nhận IT/Nghiệp vụ:** giữ kèm surrogate key hay gộp `SUM(qty)`; tuyệt đối không xóa. |
| **EXC-B23-06** | B2.3.4 | `orders` | `145` đơn duy nhất (`137` Đã giao + `8` Hủy) có `orders.total = 10 × (subtotal - discount + shipping_fee)`, lệch `+854.253.000 VNĐ` (trong khi `subtotal` khớp `100%` `order_items`). | Critical | `NEEDS_INVESTIGATION` | Phê duyệt cách ly và dùng `total_validated = subtotal - discount + shipping_fee` tại BG3. |
| **EXC-B23-07** | B2.3.5 | `returns ↔ order_items` | `19` Composite Key Mismatch ở raw size (`0` sau `UPPER`), `3` khóa `shared M:N` (`+23` fan-out), thiếu cột `return_qty`, `15` bản ghi trả cùng ngày thuộc cụm `156` returns ngày `2025-12-31`. | Critical | `NEEDS_INVESTIGATION` | Phê duyệt `UPPER(TRIM(size))` + pre-aggregation trước JOIN; xác minh cụm `156` returns `31/12/2025` & quy tắc thiếu `return_qty`. |

---

## 5. GIỚI HẠN PHÂN TÍCH (ANALYTICAL LIMITATIONS)

1. **Không thể xác minh liên kết cấp giao dịch `event_id ↔ order_id`:** Do `events.csv` thiếu trường `order_id`, phép đối chiếu B2.3.3 chỉ chứng minh được sự khớp 100% ở cấp `session_id` (`CAT-5 = INSUFFICIENT_EVIDENCE`).
2. **Không thể đối soát số lượng sản phẩm hoàn trả (`Unit Return Reconciliation`):** Do `returns.csv` không có cột `return_qty` và không thể suy diễn chắc chắn từ `refund_amount / unit_price` (có thể chịu ảnh hưởng chiết khấu đơn hàng), không thể đối chiếu tỷ lệ sản phẩm trả ở cấp đơn vị cái/chiếc (`KPI-08B = BLOCKED`).
3. **Thiếu dữ liệu chi phí của 14 chiến dịch Email và 33 ngày `spend_vnd` NULL:** Làm giới hạn phạm vi đối soát chi phí – lưu lượng của kênh Email (`INSUFFICIENT_EVIDENCE`) và yêu cầu tách kịch bản phân tích độ nhạy khi tính ROAS/CPA ở các giai đoạn sau.
4. **Mất độ phân giải giây ở `237.120` dòng `session_start` (`DD/MM/YYYY HH:MM`):** Tuy không phát hiện `event_ts < session_start` (vì phút tròn `:00` luôn nhỏ hơn hoặc bằng giây thực tế trong cùng phút), độ chính xác của chỉ số thời gian từ lúc vào phiên đến sự kiện đầu tiên (`time-to-first-event`) có sai số tối đa `59 giây` trên `12%` tập phiên.
5. **Bản chất quan sát – không kết luận nhân quả:** Toàn bộ chênh lệch `clicks vs. sessions` hay tương quan giữa các bảng trong B2.3 phản ánh sự khác biệt cấu trúc đo lường/ghi nhận dữ liệu, không đủ căn cứ kết luận nguyên nhân gốc rễ kỹ thuật nếu chưa có xác minh từ hệ thống tracking/OMS.

---

## 6. KẾT LUẬN VÀ KIẾN NGHỊ ĐỂ CON NGƯỜI XEM XÉT

### 6.1. Kết luận tổng quát
- **Tính toàn vẹn liên kết khóa cơ bản đạt mức rất cao:** Sau khi khử trùng tạm trong bộ nhớ và chuẩn hóa tạm chữ hoa/thường (`size`, `traffic_channel`), toàn bộ 5 cặp đối soát đều đạt **`0` bản ghi mồ côi** (`0` unknown `campaign_id`, `0` orphan event sessions, `0` unmatched purchase/order sessions, `0` orders thiếu items, `0` returns thiếu order/SKU/size).
- **Rủi ro lớn nhất nằm ở 4 điểm bẫy làm sạch dữ liệu nếu xử lý máy móc:** (1) Xóa `242` dòng trùng `order_items` sẽ làm sai lệch `76.860.000 VNĐ` trên `240` đơn hàng; (2) `JOIN` trực tiếp trước khi khử trùng/tổng hợp sẽ tạo fan-out `+4.621` events, `+9` returns (từ `orders`) và `+23` đến `+7.611` dòng (từ `returns ↔ order_items`); (3) Sử dụng `orders.total` chưa hiệu chỉnh sẽ thổi phồng doanh thu `+854.253.000 VNĐ` trên `145` đơn; (4) Dùng `clicks` và `sessions` lẫn lộn hoặc đối chiếu KOL theo từng ngày riêng lẻ sẽ làm sai lệch nghiêm trọng phân tích hiệu quả marketing.

### 6.2. Danh sách 5 quyết định cần Con người / IT xác minh trước khi chuyển bước
1. **Xác nhận `EXC-B23-05` (`order_items`):** Chọn phương án bảo toàn `242` dòng trùng hoàn toàn (gắn surrogate key hay tổng hợp `SUM(qty)` theo `(order_id, sku, UPPER(size))`) để không phá vỡ cân đối `41.801.579.000 VNĐ` với `orders.subtotal`.
2. **Xác nhận `EXC-B23-01` & `EXC-B23-02` (Quảng cáo):** Làm rõ nguyên nhân `sessions/clicks` bất thường ở Google Brand (`0,11–0,20`) và Facebook/TikTok (`1,21–1,57`), đồng thời chốt quy tắc xử lý `14` chiến dịch Email không có `ad_daily_spend` và `33` ngày `spend_vnd` NULL.
3. **Xác nhận `EXC-B23-06` (`orders.total`):** Phê duyệt cách ly `145` đơn sai hệ số 10× và chuẩn hóa `total_validated = subtotal - discount + shipping_fee` tại BG3.
4. **Xác nhận `EXC-B23-07` (`returns`):** Phê duyệt quy tắc chuẩn hóa `UPPER(TRIM(size))`, pre-aggregation cho `3` khóa M:N (`DH0004901/CM002/M`, `DH0042982/CM036/M`, `DH0052484/CM030/L`), và kiểm tra hiện tượng tụ điểm `156` returns (gồm `15` đơn trả cùng ngày) vào ngày `2025-12-31`.
5. **Xác nhận `EXC-B23-04` (`events ↔ orders`):** Chấp thuận sử dụng `session_id` làm khóa đối chiếu gián tiếp do `events.csv` thiếu `order_id`.

---

**TRẠNG THÁI NGHIỆM THU B2.3:** **`READY_FOR_HUMAN_REVIEW`**  
*(Toàn bộ 10 tệp CSV gốc còn nguyên vẹn; chưa tự phê duyệt; chưa triển khai B2.4, BG3 hay các hạng mục tiếp theo).*
