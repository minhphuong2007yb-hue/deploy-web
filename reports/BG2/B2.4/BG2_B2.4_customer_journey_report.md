# BÁO CÁO PHÂN TÍCH HÀNH TRÌNH KHÁCH HÀNG (TASK B2.4 – CUSTOMER JOURNEY ANALYSIS)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục B – Khám phá, Tích hợp và Làm giàu Dữ liệu (`BG2`)  
**Nhiệm vụ:** B2.4 – Customer Journey Analysis (Phân tích hành trình khách hàng xuyên phiên)  
**Phiên bản:** `v1.1` *(Final Quality Check – lưu bản gốc `v1.0` tại `v1.0_archive/`)* | **Ngày lập:** `16/12/2026`  
**Phạm vi dữ liệu:** `01/01/2024 – 31/12/2025` (8 bảng CSV gốc, chế độ chỉ đọc – Read-Only)  
**Script thực thi:** [B2.4_customer_journey_analysis.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.4_customer_journey_analysis.py) & [B2.4_final_quality_check.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.4_final_quality_check.py)  
**Execution Log:** [B2.4_execution_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.4_execution_log.txt) (kèm [B2.4_final_quality_check_log.txt](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.4_final_quality_check_log.txt))  
**Trạng thái hiện tại:** **`READY_FOR_HUMAN_REVIEW`** *(Không tự ghi `APPROVED`; chưa triển khai BG3 hay các hạng mục tiếp theo)*

---

## 1. EXECUTIVE SUMMARY

Nhiệm vụ **B2.4** tái dựng hành trình khách hàng xuyên nhiều phiên truy cập trên website Coolmate thông qua định danh `visitor_id`, phân tích hành vi trước đơn hàng đầu tiên, đo lường phễu chuyển đổi theo cả cấp **Session** và **Visitor** (song song giữa đếm hiện diện *Event Presence* và thứ tự thời gian nghiêm ngặt *Strict Chronological*), so sánh các phân khúc quan sát được và kiểm toán chất lượng thời gian sự kiện.

### 5 Phát hiện Định lượng Trọng yếu (Python-Verified)

1. **Nhận diện Visitor rõ ràng; quy luật quan sát được trên `sessions.customer_id` cần IT xác minh:**
   - Tổng **`1.973.412` phiên duy nhất** (`1.977.412` raw, `4.000` trùng) thuộc **`1.215.938` `visitor_id` duy nhất** (`0` phiên thiếu `visitor_id`); trung bình `1,62` phiên/visitor (`65,37%` chỉ có 1 phiên, `34,63%` có ≥ 2 phiên).
   - Không có xung đột danh tính 1-nhiều (`0` visitor gắn >1 `customer_id`; `0` `customer_id` gắn >1 `visitor_id`). Quy luật quan sát được trong dữ liệu: **`100%` (`38.369 / 38.369`) đơn hàng đầu tiên xảy ra trong phiên có `sessions.customer_id` NULL**, trong khi **`100%` (`271.283 / 271.283`) phiên có `sessions.customer_id` NOT NULL** (thuộc `33.506` khách) và **`100%` (`26.796 / 26.796`) đơn lặp lại** đều xảy ra sau mốc đơn đầu tiên; còn **`4.863` khách (`12,67%`)** chưa từng có `customer_id` trong `sessions.csv` dù vẫn quan sát thấy `479` phiên sau `first_order_ts` (`EXC-B24-02`, chưa khẳng định cơ chế hệ thống khi chưa có xác nhận IT).
2. **Hành trình trước đơn hàng đầu tiên – 1/3 người mua cân nhắc xuyên nhiều phiên:**
   - Trong `38.369` visitor có đơn hàng quan sát được (`3,1555%` tổng visitor): **`25.963` (`67,67%`)** mua ngay trong phiên đầu tiên (trung vị `14,9 phút`), còn **`12.406` (`32,33%`)** quay lại website trước khi mua (trung vị `1` phiên trước mua, tối đa `4` phiên; trung vị thời gian `32,27 giờ` = `1,34 ngày`, `P95 = 5,85 ngày`).
   - `1.177.569` visitor (`96,8445%`) không có đơn hàng *quan sát được trong phạm vi dữ liệu 2024–2025* (không khẳng định chắc chắn họ không mua ngoài kỳ hoặc trên thiết bị khác).
3. **Phát hiện nghiêm trọng về chất lượng dữ liệu thời gian sự kiện (`EXC-B24-01`):**
   - Trong `events.csv` (sau khử `6.000` `event_id` trùng), có tới **`98.269` cặp bước phễu liên tiếp trong cùng phiên có `event_ts` bị đảo ngược thứ tự (`t_next < t_prev`)** (`3.848` cặp `view→cart`; `40.107` cặp `cart→checkout`; `31.239` cặp `checkout→payment`; `23.075` cặp `payment→purchase`).
   - Hệ quả: nếu áp dụng bộ lọc *Strict Chronological* (`t_view <= t_cart <= t_checkout <= t_pay <= t_purchase`), số phiên đạt `purchase` tụt từ **`65.165` xuống `16.939` (`-74,01%`)**, và số visitor tụt từ **`38.369` xuống `20.133` (`-47,53%`)**. Tuyệt đối không tự sửa `event_ts` gốc; cần báo cáo song song 2 góc nhìn và yêu cầu IT/Tracking xác minh trước BG3/BG4.
4. **Điểm rơi lớn nhất trong phễu & tách biệt `purchase` với đơn giao thành công (`KPI-03`):**
   - Theo **Event Presence** (khớp 100% với `orders.csv`): tỷ lệ rơi lớn nhất ở cấp Session nằm tại bước **`view_product → add_to_cart` (`drop-off = 77,99%`)**, kế tiếp là `begin_checkout → payment_submitted` (`47,29%`) và `add_to_cart → begin_checkout` (`44,65%`).
   - Toàn bộ `65.165` phiên có `purchase` (`3,3021%` tổng phiên) gồm **`61.921` đơn `Đã giao` (`3,1378%` = `KPI-03 Session CVR`)** và **`3.244` đơn `Hủy` (`4,9781%` tổng đơn)**. Tương tự, `38.369` visitor có `purchase` gồm `37.253` visitor có ≥1 đơn `Đã giao` (`3,0637%`) và `1.116` visitor chỉ có đơn `Hủy`.
5. **Chênh lệch chuyển đổi theo thiết bị và nguồn truy cập (mang tính quan sát):**
   - Phiên **Mobile** chiếm `73,30%` lưu lượng (`1.446.601` phiên) nhưng `KPI-03 Delivered CVR` chỉ đạt **`2,9652%`**, thấp hơn **Desktop** (`3,6115%`, `526.811` phiên) — chênh lệch `-0,65` điểm phần trăm (`-17,9%` tương đối).
   - Ở cấp phiên, các kênh có `Delivered CVR` cao nhất là `Google – từ khóa thương hiệu` (`5,69%`), `Email` (`5,48%`), `Tiếp thị lại` (`5,16%`), `Direct` (`5,01%`); tuy nhiên ở cấp **First-Touch Visitor**, nhóm kênh thu hút khách mới như `KOL/KOC` (`4,97%` visitor delivered, `34,77%` mua đa phiên) và `Google – từ khóa chung` (`4,95%`, `33,76%` mua đa phiên) lại vượt trội hơn `Google Brand` (`3,97%`) và `Tiếp thị lại` (`3,78%`).

---

## 2. PHẠM VI DỮ LIỆU VÀ PHƯƠNG PHÁP

### 2.1. Phân tách 4 thực thể định danh cốt lõi
Báo cáo tuyệt đối không đồng nhất 4 thực thể sau:
- **Visitor (`visitor_id`):** Định danh trình duyệt/thiết bị quan sát được trong `sessions.csv` (`1.215.938` giá trị duy nhất).
- **Session (`session_id`):** Một phiên truy cập trong `sessions.csv` (`1.977.412` dòng thô; `1.973.412` phiên duy nhất sau khử tạm `4.000` bản ghi trùng hoàn toàn).
- **Customer (`customer_id`):** Định danh khách hàng trong `customers.csv` (`38.369` khách) và `orders.csv` (`38.369` khách), chỉ xuất hiện trên một phần `sessions.csv` (`33.506` khách / `271.283` phiên duy nhất).
- **Order (`order_id`):** Đơn hàng trong `orders.csv` (`65.315` dòng thô; `65.165` đơn duy nhất gồm `61.921` `Đã giao` và `3.244` `Hủy`).

### 2.2. Dữ liệu đầu vào & Kiểm soát chất lượng kỹ thuật
- **8 bảng CSV gốc đọc trực tiếp (Read-Only):** `sessions.csv` (`1.977.412`), `events.csv` (`2.309.330`), `orders.csv` (`65.315`), `order_items.csv` (`122.968`), `customers.csv` (`38.369`), `products.csv` (`64`), `returns.csv` (`5.845`), `campaigns.csv` (`56`). Toàn bộ giữ nguyên tên tệp chuẩn (không có hậu tố `(1)`).
- **Xử lý trùng lặp tạm thời trong bộ nhớ:** Loại trùng tạm theo `session_id` (`-4.000`), `event_id` (`-6.000`), `order_id` (`-150`) trước khi nhóm hành trình; báo cáo song song cả số đếm `Raw` và `Dedup` để thấy rõ tác động trùng lặp. Không chỉnh sửa hay xóa bất kỳ bản ghi nào trong tệp gốc.
- **Parse đa định dạng thời gian:** `session_start` được parse song song theo `YYYY-MM-DD HH:MM:SS` và `DD/MM/YYYY HH:MM` (`236.629` phiên dedup thiếu phần giây, làm tròn `:00`), không tự suy diễn giây. Giá trị đơn hàng sử dụng `validated_total = subtotal - discount + shipping_fee` để tránh sai lệch từ `145` đơn lỗi hệ số 10× ở cột `orders.total` đã phát hiện ở B1/B2.3.
- **Kiểm chứng độc lập:** Toàn bộ chỉ tiêu B2.4.1 (tổng session, `visitor_id` duy nhất, `visitor_id` NULL, phân nhóm 1 phiên vs ≥2 phiên, liên kết `visitor ↔ customer`) được đối chiếu 100% khớp giữa pipeline `Pandas` và luồng đọc thuần `pure-Python csv.reader / Counter`.

---

## 3. KẾT QUẢ NHẬN DIỆN VISITOR (B2.4.1)

Chi tiết xuất tại [BG2_B2.4_visitor_profile.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.4/BG2_B2.4_visitor_profile.csv).

| Chỉ tiêu nhận diện Visitor | Giá trị | Mẫu số / Tham chiếu | Tỷ lệ (%) | Kiểm chứng độc lập | Nhãn |
|---|---:|---:|---:|---|---|
| Tổng số session (Raw) | `1.977.412` | `1.977.412` | `100,00%` | `csv.reader == pandas` | `VERIFIED` |
| Tổng số session duy nhất (Dedup `session_id`) | `1.973.412` | `1.977.412` | `99,7977%` | `csv.reader == pandas` | `VERIFIED` |
| Số session có `visitor_id` NULL (Raw & Dedup) | **`0`** | `1.973.412` | `0,0000%` | `raw=0, dedup=0` | `VERIFIED` |
| **Tổng số `visitor_id` khác nhau** | **`1.215.938`** | — | — | `csv.reader == pandas` | `VERIFIED` |
| Visitor có đúng `1` session | `794.829` | `1.215.938` | `65,3676%` | `csv.reader == pandas` | `VERIFIED` |
| Visitor có `>= 2` session (nhiều session) | `421.109` | `1.215.938` | `34,6324%` | `csv.reader == pandas` | `VERIFIED` |
| Visitor có ít nhất 1 phiên gắn `customer_id` | `33.506` | `1.215.938` | `2,7556%` | `csv.reader == pandas` | `VERIFIED` |
| Visitor hoàn toàn không có `customer_id` (ẩn danh) | `1.182.432` | `1.215.938` | `97,2444%` | `csv.reader == pandas` | `VERIFIED` |
| Visitor liên kết với `> 1` `customer_id` | **`0`** | `33.506` | `0,0000%` | `csv.reader == pandas` | `VERIFIED` |
| `customer_id` liên kết với `> 1` `visitor_id` (trong `sessions.csv` & qua `orders`) | **`0`** | `33.506` / `38.369` | `0,0000%` | `csv.reader == pandas` | `VERIFIED` |

- **Phân bố số phiên trên mỗi visitor (`mean = 1,62`, `median = 1`, `P75 = 2`, `P95 = 3`, `max = 128`):** `1 phiên` = `794.829`; `2 phiên` = `318.524`; `3 phiên` = `65.754`; `4–5 phiên` = `15.339`; `6–10 phiên` = `10.543`; `>10 phiên` = `10.949`.
- **Quy luật quan sát được về danh tính (`sessions.customer_id` vs `orders.customer_id` — chưa khẳng định cơ chế hệ thống khi chưa có xác nhận IT):**
  - **Evidence:** Có `0` visitor luôn đăng nhập (`always_login = 0`); toàn bộ `33.506` visitor có `customer_id` trong `sessions.csv` đều là nhóm **hỗn hợp** (vừa có phiên ẩn danh vừa có phiên có `customer_id`). Khi nối `orders.session_id → sessions.visitor_id`, toàn bộ `38.369` khách hàng trong `customers.csv` ánh xạ `1–1` với đúng `38.369` `visitor_id` (`0` xung đột). Quan sát thực nghiệm cho thấy: (a) **`38.369 / 38.369` (`100%`)** đơn hàng đầu tiên nằm ở phiên có `sessions.customer_id` NULL; (b) **`26.796 / 26.796` (`100%`)** đơn từ lần thứ 2 trở đi và toàn bộ **`271.283 / 271.283` (`100%`)** phiên có `sessions.customer_id` NOT NULL đều diễn ra sau mốc `first_order_ts` (`0` trước đơn đầu, `0` tại phiên đơn đầu); (c) ở nhóm **`4.863` khách hàng** chưa từng có `customer_id` trong `sessions.csv`, vẫn quan sát thấy **`479` phiên xảy ra sau `first_order_ts`**.
  - **Interpretation (giới hạn quan sát):** Dữ liệu thể hiện rõ quy luật phân bố lệch: `sessions.customer_id` chỉ xuất hiện ở một phần các phiên sau đơn đầu tiên và **không bao phủ `4.863` khách (`12,67%`)**; do đó không thể dùng `sessions.customer_id` để đếm tổng số khách mua hàng. Vì vẫn có `479` phiên hậu-đơn-đầu có `customer_id` NULL ở nhóm `4.863` khách này, **chưa thể kết luận cơ chế kỹ thuật gán `customer_id` của hệ thống** (ví dụ: trạng thái đăng nhập tài khoản, cookie hay ETL) khi chưa có xác nhận từ IT.

---

## 4. KẾT QUẢ TÁI DỰNG HÀNH TRÌNH (B2.4.2)

- Toàn bộ `1.973.412` phiên duy nhất (0 thiếu `visitor_id`) được gom nhóm theo `1.215.938` `visitor_id`, sắp xếp theo `(session_start, session_id)`, và ghép với `2.303.330` sự kiện duy nhất (`max 1` sự kiện cho mỗi cặp `(session_id, event_name)` sau khử trùng `event_id`).
- **Độ phủ hành vi cấp Visitor (Event Presence xuyên mọi phiên):**
  - Có ít nhất 1 hành vi `view_product`: `1.044.613` visitor (`85,9101%`); `171.325` visitor (`14,0899%`) không có bất kỳ event nào trong `events.csv`.
  - Đạt `add_to_cart`: `251.760` visitor (`20,7050%`).
  - Đạt `begin_checkout`: `136.539` visitor (`11,2291%`).
  - Đạt `payment_submitted`: `67.252` visitor (`5,5309%`).
  - Đạt `purchase`: **`38.369` visitor (`3,1555%`)** — trùng khớp 100% tập `visitor_id` liên kết từ `orders.csv` qua `session_id` (lưu ý giới hạn `events.csv` thiếu cột `order_id`, nên liên kết giao dịch là gián tiếp qua `session_id`).
- **Tái dựng mốc xuất hiện đầu tiên & mua lặp lại:** Trong `38.369` visitor mua hàng, có `15.790` visitor (`41,1530%`) phát sinh từ `2` đơn hàng trở lên trong giai đoạn 2024–2025 (tạo tổng `65.165` đơn duy nhất, bình quân `1,70` đơn/visitor mua hàng).

---

## 5. HÀNH TRÌNH TRƯỚC ĐƠN HÀNG ĐẦU TIÊN (B2.4.3)

Chi tiết xuất tại [BG2_B2.4_first_order_journey.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.4/BG2_B2.4_first_order_journey.csv).

| Mã nhóm | Phân loại hành trình trước đơn hàng đầu tiên | Số Visitor | % Tổng Visitor (`1.215.938`) | % Người mua (`38.369`) | Đơn đầu Đã giao / Hủy | Trung vị phiên trước mua (Mean / P95) | Trung vị event phiên trước / trước `purchase` | Trung vị thời gian tới đơn đầu (Mean / P95) | Giá trị TB đơn đầu (`validated_total`) | Tỷ lệ mua lại (`>=2` đơn) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **FOJ-01** | **Mua trong session đầu tiên** | **`25.963`** | `2,1352%` | **`67,6666%`** | `24.743` / `1.220` | `0` (`0,00` / `0`) | `0` / `4` | `0,248 giờ` (`14,9 phút`) (`0,249h` / `0,017d`) | `614.883 VNĐ` | `40,82%` |
| **FOJ-02** | **Mua sau nhiều session (quay lại trước khi mua)** | **`12.406`** | `1,0203%` | **`32,3334%`** | `11.737` / `669` | `1` (`1,25` / `2`, max `4`) | `1` / `5` | `32,27 giờ` (`1,34 ngày`) (`46,90h` / `5,85d`) | `620.963 VNĐ` | `41,85%` |
| **FOJ-03** | **Không xác định do thiếu `visitor_id`** | **`0`** | `0,0000%` | `0,0000%` | `0` / `0` | — | — | — | — | — |
| **FOJ-04** | **Có session nhưng không có đơn hàng quan sát được trong phạm vi dữ liệu** | **`1.177.569`** | `96,8445%` | — | — | — | — | — | — | — |
| **TỔNG** | **Toàn bộ Visitor (`FOJ-01` + `FOJ-02` + `FOJ-03` + `FOJ-04`)** | **`1.215.938`** | **`100,0000%`** | **`100,0000%`** | `36.480` / `1.889` | `0` (`0,41` / `2`) | `0` / `4` | `0,329 giờ` (`19,7 phút`) (`15,33h` / `3,67d`) | `616.849 VNĐ` | `41,15%` |

- **Kiểm soát chặt chẽ diễn giải:**
  - `FOJ-04` (`1.177.569` visitor) **chỉ** kết luận không có đơn hàng *quan sát được trong phạm vi dữ liệu `01/01/2024–31/12/2025`*, không khẳng định chắc chắn không mua hàng.
  - Tổng hợp người mua (`38.369`) có `36.480` đơn đầu `Đã giao` và `1.889` đơn đầu `Hủy` (`4,92%`); trong `1.889` visitor bị hủy đơn đầu có `773` visitor sau đó đặt lại và giao thành công, nên tổng visitor có ≥1 đơn `Đã giao` là `37.253` (`1.116` visitor chỉ có đơn `Hủy`).
  - Có **`0` trường hợp** `order_ts < first_session_start` (`min = 300 giây` = 5 phút cho cả nhóm mua ngay phiên đầu; `max = 18,91 ngày` cho nhóm mua đa phiên).

---

## 6. FUNNEL THEO SESSION VÀ VISITOR (B2.4.4)

Do phát hiện **`98.269` cặp bước phễu có `event_ts` đảo thứ tự trong cùng phiên (`EXC-B24-01`)**, báo cáo công bố **song song** hai thước đo: (a) **Event Presence** (đếm thực thể có sự kiện bước đó sau khử trùng `event_id`, khớp 100% với `orders.csv`) và (b) **Strict Chronological** (yêu cầu `t_step >= t_prev` theo đúng thứ tự thời gian).

### 6.1. Session Funnel (Đơn vị: `distinct_session_id` | Mẫu số gốc: `1.973.412` phiên | [BG2_B2.4_session_funnel.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.4/BG2_B2.4_session_funnel.csv))

**Phần A – Phễu sự kiện (`events.csv`, bước 0–5):**

| Bước | Tên bước phễu | Raw Events | **Presence Count** | Presence Step CVR (%) | Presence Drop-off (%) | Presence CVR từ All / View (%) | **Strict Chronological Count** | Seq Step CVR (%) | Seq Drop-off (%) | Chênh lệch (Presence - Seq) | Nhãn |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | `all_valid_sessions` | `1.977.412` | `1.973.412` | `100,00%` | `0,00%` | `100,00%` / — | `1.973.412` | `100,00%` | `0,00%` | `0` | `VERIFIED` |
| 1 | `view_product` | `1.595.845` | `1.591.677` | `80,66%` | `19,34%` | `80,66%` / `100,00%` | `1.591.677` | `80,66%` | `19,34%` | `0` | `VERIFIED` |
| 2 | `add_to_cart` | `351.241` | `350.347` | `22,01%` | **`77,99%`** | `17,75%` / `22,01%` | `346.499` | `21,77%` | `78,23%` | `3.848` | `NEEDS_INVESTIGATION` |
| 3 | `begin_checkout` | `194.445` | `193.922` | `55,35%` | `44,65%` | `9,83%` / `12,18%` | `151.683` | `43,78%` | `56,22%` | `42.239` | `NEEDS_INVESTIGATION` |
| 4 | `payment_submitted` | `102.474` | `102.219` | `52,71%` | `47,29%` | `5,18%` / `6,42%` | `50.747` | `33,46%` | `66,54%` | `51.472` | `NEEDS_INVESTIGATION` |
| 5 | `purchase` *(gồm đơn Hủy)* | `65.325` | **`65.165`** | `63,75%` | `36,25%` | `3,30%` / `4,09%` | **`16.939`** | `33,38%` | `66,62%` | **`48.226`** | `NEEDS_INVESTIGATION` |

**Phần B – Đối chiếu Orders độc lập qua `session_id` (`orders.csv` — tách rời khỏi chuỗi Strict Chronological):**

| Mã mục | Chỉ tiêu đối chiếu Orders (`distinct_session_id`) | Raw Rows | Số phiên duy nhất | Tỷ lệ trên `65.165` phiên `purchase` (Presence) | CVR trên `1.973.412` tổng phiên | CVR trên `1.591.677` phiên `view_product` | Nhãn |
|---:|---|---:|---:|---:|---:|---:|---|
| 6 | `orders_total_linked_by_session` *(gồm Đã giao + Hủy)* | `65.315` | `65.165` | `100,0000%` | `3,3021%` | `4,0941%` | `VERIFIED` |
| **7** | **`orders_delivered_KPI03_Session_CVR`** *(CHỈ ĐƠN ĐÃ GIAO)* | — | **`61.921`** | **`95,0219%`** | **`3,1378%`** | **`3,8903%`** | **`VERIFIED`** |
| 8 | `orders_cancelled` *(Đơn Hủy)* | — | **`3.244`** | `4,9781%` | `0,1644%` | `0,2038%` | `VERIFIED` |

### 6.2. Visitor Funnel (Đơn vị: `distinct_visitor_id` | Mẫu số gốc: `1.215.938` visitor | [BG2_B2.4_visitor_funnel.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.4/BG2_B2.4_visitor_funnel.csv))

**Phần A – Phễu sự kiện xuyên phiên (`events.csv`, bước 0–5; Strict Chronological chọn mốc sớm nhất thỏa `t_step >= t_prev`):**

| Bước | Tên bước phễu (Xuyên phiên) | **Presence Count** | Presence Step CVR (%) | Presence Drop-off (%) | Presence CVR từ All / View (%) | **Strict Chronological Count** | Seq Step CVR (%) | Seq Drop-off (%) | Chênh lệch (Presence - Seq) | Nhãn |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | `all_unique_visitors` | `1.215.938` | `100,00%` | `0,00%` | `100,00%` / — | `1.215.938` | `100,00%` | `0,00%` | `0` | `VERIFIED` |
| 1 | `view_product` | `1.044.613` | `85,91%` | `14,09%` | `85,91%` / `100,00%` | `1.044.613` | `85,91%` | `14,09%` | `0` | `VERIFIED` |
| 2 | `add_to_cart` | `251.760` | `24,10%` | **`75,90%`** | `20,71%` / `24,10%` | `249.941` | `23,93%` | `76,07%` | `1.819` | `NEEDS_INVESTIGATION` |
| 3 | `begin_checkout` | `136.539` | `54,23%` | `45,77%` | `11,23%` / `13,07%` | `113.007` | `45,21%` | `54,79%` | `23.532` | `NEEDS_INVESTIGATION` |
| 4 | `payment_submitted` | `67.252` | `49,25%` | `50,75%` | `5,53%` / `6,44%` | `42.879` | `37,94%` | `62,06%` | `24.373` | `NEEDS_INVESTIGATION` |
| 5 | `purchase` *(gồm chỉ Hủy)* | **`38.369`** | `57,05%` | `42,95%` | `3,16%` / `3,67%` | **`20.133`** | `46,95%` | `53,05%` | **`18.236`** | `NEEDS_INVESTIGATION` |

**Phần B – Đối chiếu Orders độc lập qua `session_id → visitor_id` (`orders.csv` — tách rời khỏi chuỗi Strict Chronological):**

| Mã mục | Chỉ tiêu đối chiếu Orders (`distinct_visitor_id`) | Số Visitor duy nhất | Tỷ lệ trên `38.369` visitor `purchase` (Presence) | CVR trên `1.215.938` tổng visitor | CVR trên `1.044.613` visitor `view_product` | Nhãn |
|---:|---|---:|---:|---:|---:|---|
| 6 | `visitors_with_any_order` *(Đã giao hoặc Hủy)* | `38.369` | `100,0000%` | `3,1555%` | `3,6730%` | `VERIFIED` |
| **7** | **`visitors_with_delivered_order`** *(>=1 đơn Đã giao)* | **`37.253`** | **`97,0914%`** | **`3,0637%`** | **`3,5662%`** | **`VERIFIED`** |
| 8 | `visitors_with_cancelled_orders_only` *(chỉ có đơn Hủy)* | **`1.116`** | `2,9086%` | `0,0918%` | `0,1068%` | `VERIFIED` |

*(Ghi chú: Tỷ lệ Visitor Chronological giữ được cao hơn Session Chronological [`20.133/38.369 = 52,5%` vs `16.939/65.165 = 26,0%`] vì visitor có nhiều phiên thường đã có `view_product`/`add_to_cart` ở các phiên trước đó có mốc thời gian sớm hơn hẳn phiên mua hàng).*

---

## 7. SO SÁNH HÀNH TRÌNH CÁC NHÓM KHÁCH (B2.4.5)

Toàn bộ 33 dòng phân khúc được xuất tại [BG2_B2.4_customer_journey_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.4/BG2_B2.4_customer_journey_summary.csv). Mọi so sánh chỉ dựa trên thuộc tính thực tế của dữ liệu và **không suy luận nhân quả**.

### 7.1. Khách mua ngay phiên đầu vs. Khách quay lại nhiều phiên trước khi mua
- `FOJ-01` (Mua phiên đầu, `25.963` visitor): AOV đơn đầu = `614.883 VNĐ`, tỷ lệ giao thành công đơn đầu = `95,30%`, tỷ lệ mua lại (`>=2` đơn) = `40,82%`.
- `FOJ-02` (Quay lại ≥1 phiên trước khi mua, `12.406` visitor): AOV đơn đầu = `620.963 VNĐ` (+`0,99%`), tỷ lệ giao thành công đơn đầu = `94,61%`, tỷ lệ mua lại = `41,85%` (+`1,03` điểm phần trăm). Hai nhóm có hành vi giá trị đơn đầu và khả năng mua lại khá gần nhau; khác biệt lớn nhất là chu kỳ quyết định (`14,9 phút` vs `32,27 giờ`).

### 7.2. Khách đã đăng nhập (`customer_id` NOT NULL) vs. Khách ẩn danh (`customer_id` NULL)
- **Cấp Session:** Phiên đã đăng nhập (`271.283` phiên) có `Delivered CVR = 9,3780%` (`25.441` đơn Đã giao), cao gấp `4,38×` so với phiên ẩn danh (`1.702.129` phiên, `Delivered CVR = 2,1432%`, `36.480` đơn Đã giao).
- **Cấp Visitor:** Nhóm `Hỗn hợp` (`33.506` visitor) có `100%` phát sinh mua (`97,42%` có đơn Đã giao, trung bình `9,61` phiên/visitor); nhóm `Hoàn toàn ẩn danh` (`1.182.432` visitor) có `0,3901%` có đơn Đã giao (`4.613` visitor — nằm trong `4.863` khách có đơn hàng nhưng chưa từng xuất hiện `customer_id` trên `sessions.csv`).
- **Cảnh báo chống ngụy biện nhân quả:** Mức `CVR 9,38%` của phiên có `customer_id` **KHÔNG chứng minh đăng nhập làm tăng chuyển đổi**, mà phản ánh quy luật quan sát được trong tập dữ liệu: `100%` (`271.283/271.283`) phiên có `sessions.customer_id` NOT NULL đều thuộc nhóm visitor đã từng phát sinh đơn hàng đầu tiên trước đó (chưa kết luận cơ chế hệ thống gán `customer_id` khi chưa có xác nhận IT).

### 7.3. Theo Nguồn truy cập (`traffic_channel`) & Thiết bị (`device`)

| Kênh truy cập (`traffic_channel` chuẩn hóa tạm) | Số Session duy nhất | Session `Delivered CVR` (%) | Số First-Touch Visitor | First-Touch Visitor `Delivered CVR` (%) | % Người mua đa phiên (First-Touch) |
|---|---:|---:|---:|---:|---:|
| **Google – từ khóa thương hiệu** | `164.944` | **`5,6916%`** | `18.706` | `3,9666%` | `20,18%` |
| **Email** | `81.214` | `5,4794%` | `9.412` | `3,8887%` | `20,16%` |
| **Tiếp thị lại** | `199.202` | `5,1576%` | `25.176` | `3,7814%` | `19,13%` |
| **Trực tiếp (Direct)** | `258.124` | `5,0053%` | `56.653` | `4,5346%` | `27,45%` |
| **Tự nhiên (Organic)** | `188.081` | `3,3342%` | `107.441` | `3,7863%` | `32,66%` |
| **Google – từ khóa chung** | `301.940` | `2,9761%` | `278.554` | **`4,9473%`** | `33,76%` |
| **KOL/KOC** | `20.044` | `2,9335%` | `18.522` | **`4,9671%`** | **`34,77%`** |
| **Facebook Ads** | `450.136` | `1,2903%` | `415.624` | `2,1512%` | `33,91%` |
| **TikTok Ads** | `309.727` | `1,0448%` | `285.850` | `1,7191%` | `32,57%` |

- **Thiết bị (cấp Session):** `Desktop` (`526.811` phiên) đạt `Delivered CVR = 3,6115%` (`19.026` đơn Đã giao), cao hơn `Mobile` (`1.446.601` phiên, `2,9652%`, `42.895` đơn Đã giao) mặc dù tỷ lệ vào `view_product` gần như tương đương (`80,76%` vs `80,62%`).
- **Có vs. Không có `campaign_id` (cấp Session):** Phiên không có `campaign_id` (`520.167` phiên: Direct/Organic/Email thường) có `Delivered CVR = 4,4538%`, cao hơn phiên có `campaign_id` (`1.453.245` phiên, `2,6667%`).

---

## 8. THỜI GIAN CHUYỂN ĐỔI VÀ ĐIỂM RƠI RỤNG (B2.4.6)

### 8.1. Phương pháp chọn mốc thời gian & Kết quả đo lường chuyển bước

- **Quy tắc chọn `event_ts` đã xác minh bằng Python (`B2.4_final_quality_check.py`):**
  1. **Trong cùng một phiên (Session-level step duration):** Ở dữ liệu thô có `6.000` cặp `(session_id, event_name)` lặp (`raw_multi_same_type = 6.000`), chính là `6.000` bản ghi trùng hoàn toàn `event_id`. **Sau khi khử trùng tạm `event_id`, mỗi cặp `(session_id, event_name)` xuất hiện tối đa `1` lần (`dedup_max = 1`, `0` phiên có ≥ 2 sự kiện cùng loại)**. Do đó trong cùng phiên, `first_event_ts == last_event_ts == min(event_ts) == max(event_ts)` (giá trị duy nhất, không có sai khác giữa `first` và `last`). Khoảng thời gian bước được tính bằng `t(step_k) - t(step_{k-1})` (đơn vị giây) trên các phiên có đủ cả 2 bước.
  2. **Xuyên nhiều phiên ở cấp Visitor (Visitor Strict Chronological Funnel):** Sử dụng mốc **sớm nhất hợp lệ (`earliest qualifying event`)**: `t_1 = min(event_ts của view_product)`, `t_k = min(event_ts của step_k sao cho event_ts >= t_{k-1})`.
  3. **Từ phiên đầu đến đơn đầu tiên (`first_session_start → first_order_ts`):** `first_session_start = min(session_start)` theo `(session_start, session_id)` và `first_order_ts = min(order_ts)` theo `(order_ts, order_id)` của từng `visitor_id`.

| Khoảng thời gian đo lường | Số quan sát (`n`) | Min | P25 | Median | Mean | P75 | P95 | Max | Số giá trị âm (`< 0`) | Tỷ lệ âm (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `view_product → add_to_cart` | `350.347` | `-34s` | `74s` | `129s` | `129,23s` | `184s` | `236s` | `292s` | **`3.848`** | `1,10%` |
| `add_to_cart → begin_checkout` | `193.922` | `-242s` | `20s` | `131s` | `130,44s` | `241s` | `365s` | `511s` | **`40.107`** | **`20,68%`** |
| `begin_checkout → payment_submitted` | `102.219` | `-450s` | `-42s` | `129s` | `128,90s` | `299s` | `508s` | `710s` | **`31.239`** | **`30,56%`** |
| `payment_submitted → purchase` | `65.165` | `-679s` | `-101s` | `127s` | `128,98s` | `359s` | `661s` | `930s` | **`23.075`** | **`35,41%`** |
| `first_session_start → first_order_ts` (Toàn bộ người mua) | `38.369` | `300s` | `740s` | `1.183s` (`19,7p`) | `15,33 giờ` | `12,05 giờ` | `3,67 ngày` | `18,91 ngày` | **`0`** | `0,00%` |
| `first_session_start → first_order_ts` (Mua ngay phiên đầu) | `25.963` | `300s` | `595s` | `893s` (`14,9p`) | `896,4s` | `1.197s` | `1.439s` | `1.554s` | **`0`** | `0,00%` |
| `first_session_start → first_order_ts` (Mua sau nhiều phiên) | `12.406` | `0,01d` | `0,57d` | `1,34d` | `1,95d` | `2,74d` | `5,85d` | `18,91d` | **`0`** | `0,00%` |

### 8.2. Kiểm tra bất thường thời gian và chồng lấn phiên
- **Timestamp không hợp lệ (`NaT`):** `0` ở cả 3 cột `session_start`, `event_ts`, `order_ts`.
- **Sự kiện trước `session_start` (`event_ts < session_start`):** `0` sự kiện trên toàn bộ `2.303.330` unique events.
- **Sự kiện đảo thứ tự phễu (`t_next < t_prev`):** Tái kiểm chứng độc lập bằng `pure-Python csv.reader` xác nhận đúng **`98.269` cặp** (`3.848 + 40.107 + 31.239 + 23.075`), tỷ lệ âm tăng dần từ `1,10%` lên `35,41%` và làm phễu Strict Chronological giảm xuống `16.939` phiên `purchase`. **Không suy đoán nguyên nhân kỹ thuật tracking khi chưa có bằng chứng hệ thống**; gắn nhãn `NEEDS_INVESTIGATION` chờ IT xác minh và tuyệt đối không tự sửa timestamp gốc.
- **Visitor có phiên trùng mốc hoặc chồng lấn thời gian:** Hợp không trùng lặp = **`514` cặp phiên trên `514` visitor**, gồm `11` cặp trùng chính xác `session_start` và `513` cặp có `next_session_start < prev_session_max_event_ts`. Ngoài ra, có `13.874` cặp phiên liên tiếp của cùng 1 visitor cách nhau `< 30 phút` (`1.800s`), cần xác minh quy tắc cắt phiên (`sessionization`) và tác động của `236.629` phiên thiếu phần giây.

---

## 9. CÁC VẤN ĐỀ CHẤT LƯỢNG DỮ LIỆU (B2.4 EXCEPTIONS)

Trích xuất đầy đủ `7` mã ngoại lệ tại [BG2_B2.4_journey_exceptions.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.4/BG2_B2.4_journey_exceptions.csv):

| Mã ngoại lệ | Nhóm vấn đề | Số lượng ảnh hưởng | Mức độ | Nhãn | Khuyến nghị xử lý |
|---|---|---:|---|---|---|
| **EXC-B24-01** | `OUT_OF_ORDER_FUNNEL_EVENTS` (`t_next < t_prev`) | `98.269` cặp | **Critical** | `NEEDS_INVESTIGATION` | Không tự sửa `event_ts`; báo cáo song song Presence & Strict Chronological; yêu cầu IT/Tracking kiểm tra cơ chế ghi `event_ts`. |
| **EXC-B24-02** | `CUSTOMERS_UNPOPULATED_IN_SESSIONS` | `4.863` khách | **High** | `NEEDS_INVESTIGATION` | Không dùng `sessions.customer_id` đếm tổng khách mua; nhận diện rõ `38.369/38.369` đơn đầu xảy ra trong phiên ẩn danh. |
| **EXC-B24-03** | `RAW_DUPLICATES_IMPACT` (`4k` sess / `6k` ev / `150` ord) | `10.150` dòng | **Critical** | `VERIFIED` | Khử trùng tạm trong bộ nhớ cho B2.4; chờ phê duyệt quy tắc khử trùng tại BG3. |
| **EXC-B24-04** | `TIMESTAMP_FORMAT_PRECISION` (`DD/MM/YYYY HH:MM`) | `236.629` phiên dedup | Medium | `NEEDS_INVESTIGATION` | Không tự suy diễn giây; ghi nhận sai số tối đa `59s` khi tính thời gian đầu phiên. |
| **EXC-B24-05** | `CONCURRENT_OR_OVERLAPPING_SESSIONS` | `514` cặp (`13.874` `<30p`) | Medium | `NEEDS_INVESTIGATION` | Xác minh quy tắc session timeout 30 phút và mở nhiều tab song song. |
| **EXC-B24-06** | `MISSING_DIRECT_ORDER_ID_IN_EVENTS` & đơn Hủy | `3.244` đơn Hủy | **High** | `INSUFFICIENT_EVIDENCE` | Luôn tách `purchase` event khỏi đơn `Đã giao` (`KPI-03`); ghi rõ thiếu `order_id` trong `events.csv`. |
| **EXC-B24-07** | `IDENTITY_CONFLICT_CHECK` (1-nhiều `vid↔cid`) | `0` xung đột | Low | `VERIFIED` | 0 xung đột; vẫn giữ nguyên tắc không gộp `visitor_id` và `customer_id`. |

---

## 10. GIỚI HẠN PHÂN TÍCH (ANALYTICAL LIMITATIONS)

1. **Độ tin cậy của phân tích thời gian giữa các bước phễu trong phiên:** Vì `98.269` cặp sự kiện bị đảo thứ tự `event_ts` (`t_next < t_prev`), các chỉ số thời gian giữa 2 bước phễu liên tiếp (`B2.4.6`) và phễu *Strict Chronological* không phản ánh hành vi thực tế của người dùng nếu chưa xác minh được cơ chế đồng bộ `event_ts` của hệ thống tracking.
2. **Thiếu khóa `order_id` trực tiếp trong `events.csv` (`INSUFFICIENT_EVIDENCE`):** Liên kết giữa sự kiện `purchase` và `orders.csv` chỉ thực hiện được gián tiếp qua `session_id`.
3. **Cắt cụt biên thời gian quan sát (`01/01/2024–31/12/2025`):** Các visitor xuất hiện cuối năm 2025 có thể hoàn tất mua hàng sang năm 2026 (ngoài phạm vi quan sát), tương tự các visitor đầu năm 2024 có thể đã có phiên trước 01/01/2024 (`left/right censoring`).
4. **Giới hạn định danh cookie (`visitor_id`):** Dù bộ dữ liệu cho thấy `0` xung đột `1–nhiều` giữa `visitor_id` và `customer_id`, trên thực tế người dùng chưa từng mua hàng có thể dùng nhiều thiết bị/trình duyệt khiến số `visitor_id` bị tách nhỏ hơn số người thực.
5. **Bản chất quan sát:** Mọi so sánh giữa phân khúc (đăng nhập vs ẩn danh, kênh truy cập, thiết bị, mua phiên đầu vs đa phiên) đều mang tính mô tả/tương quan, không chứng minh quan hệ nhân quả.

---

## 11. INSIGHT VÀ KHUYẾN NGHỊ KINH DOANH (EVIDENCE / INTERPRETATION / RECOMMENDATION)

### Insight 1 – Điểm nghẽn lớn nhất nằm ở bước `view_product → add_to_cart` và khu vực thanh toán trên Mobile
- **Evidence:** Theo phễu Event Presence (khớp `orders.csv`), `77,99%` phiên xem sản phẩm không thêm vào giỏ (`1.591.677 → 350.347`), và `47,29%` phiên vào `begin_checkout` rơi trước `payment_submitted` (`193.922 → 102.219`). Đồng thời, `Mobile` chiếm `73,30%` lưu lượng (`1.446.601` phiên) nhưng `Delivered CVR` (`2,9652%`) thấp hơn `Desktop` (`3,6115%`).
- **Interpretation:** Dù khả năng thu hút vào trang sản phẩm giữa Mobile và Desktop gần như ngang nhau (`80,62%` vs `80,76%`), điểm rơi chuyển đổi sâu hơn trên Mobile và tỷ lệ rơi lớn ở trang sản phẩm/thanh toán là trọng tâm cần mổ xẻ sâu theo `site_version` và thời điểm cập nhật giao diện giữa năm 2025 ở giai đoạn **Q5 (BG4/BG5)**.
- **Recommendation:** Ưu tiên chuẩn hóa kiểm định phễu `view_product → add_to_cart` và `begin_checkout → payment_submitted` tách riêng `Mobile/Desktop × site_version` trong BG4/BG5 (sau khi hoàn tất BG3) trước khi đề xuất thay đổi UI/UX.

### Insight 2 – Gần 1/3 khách mua lần đầu cần hành trình đa phiên (trung vị 1,34 ngày, P95 5,85 ngày)
- **Evidence:** `12.406 / 38.369` visitor mua hàng (`32,33%`) quay lại website từ `1` đến `4` phiên trước khi đặt đơn đầu tiên, với trung vị thời gian `32,27 giờ` (`P95 = 5,85 ngày`). Ở góc nhìn First-Touch Visitor, các kênh khám phá như `KOL/KOC` (`4,97%` visitor delivered, `34,77%` mua đa phiên) và `Google – từ khóa chung` (`4,95%`, `33,76%` mua đa phiên) có tỷ lệ chuyển đổi cấp visitor cao hơn rõ rệt so với góc nhìn Last-Click/Session đơn lẻ (`2,93%` và `2,98%`), trong khi `Google Brand` (`5,69%` session CVR) và `Tiếp thị lại` (`5,16%` session CVR) chủ yếu đón các phiên chốt đơn sau.
- **Interpretation:** Đánh giá hiệu quả kênh chỉ dựa trên tỷ lệ chuyển đổi từng phiên đơn lẻ (hoặc Last-Click) có nguy cơ **đánh giá thấp vai trò mở phễu** của `KOL/KOC`, `Google – từ khóa chung`, `Facebook Ads` và `TikTok Ads`, đồng thời **đánh giá quá cao** các kênh đón cuối phễu như `Google Brand` và `Tiếp thị lại`.
- **Recommendation:** Trong giai đoạn Attribution (`Q2`, BG4), bắt buộc sử dụng cửa sổ quy đổi tối thiểu `7 ngày` (bao phủ trên `P95 = 5,85 ngày` của nhóm mua đa phiên) và đối chiếu song song Last-Click với Multi-Touch Attribution (Linear / Position-based) tách riêng khách mới và khách cũ.

### Insight 3 – Bẫy diễn giải khi dùng `sessions.customer_id` và `event_ts` để dựng phễu / phân khúc
- **Evidence:** `100%` (`38.369/38.369`) đơn hàng đầu tiên xảy ra ở phiên `sessions.customer_id NULL`; `4.863` khách chưa từng có `customer_id` trong `sessions.csv`; đồng thời `98.269` cặp sự kiện phễu có `event_ts` đảo thứ tự khiến phễu Strict Chronological mất `74,01%` số phiên `purchase`.
- **Interpretation:** Nếu BG3/BG4 dùng máy móc `sessions.customer_id` để phân tách khách mới/cũ hoặc dùng lọc `t_next >= t_prev` trên `event_ts` chưa xác minh để dựng phễu thanh toán (`Q5`), toàn bộ số liệu phễu và phân khúc sẽ sai lệch nghiêm trọng.
- **Recommendation:** Xác nhận ngay với Con người/IT 2 quy tắc kỹ thuật trước khi bước vào BG3/BG4: (a) thống nhất phân biệt khách mới/cũ dựa trên lịch sử `orders.csv` (`first_order_date` / thứ tự đơn giao thành công) thay vì `sessions.customer_id`; (b) xác minh nguyên nhân kỹ thuật của `98.269` cặp `event_ts` đảo thứ tự để quyết định sử dụng phễu Event Presence (đã xác nhận 100% khớp tổ hợp tuần tự ở B2.3) làm chuẩn chính thức cho Q5 hay tách báo cáo lỗi tracking riêng.

---

### Các vấn đề cần Con người / IT xác minh trước khi phê duyệt B2.4
1. **`EXC-B24-01` (Critical):** Xác minh nguyên nhân `98.269` cặp bước phễu có `event_ts` đảo thứ tự trong cùng phiên và chốt quy chuẩn tính phễu cho BG4/Q5 (dùng Presence hay Strict Chronological).
2. **`EXC-B24-02` (High):** Xác nhận cơ chế ghi nhận `sessions.customer_id` (tại sao `100%` đơn đầu có `customer_id NULL` và `4.863` khách không có `customer_id` trong `sessions.csv`).
3. **`EXC-B24-05` & `EXC-B24-04` (Medium):** Xác nhận cơ chế cắt phiên đối với `514` cặp phiên trùng/chồng lấn (`13.874` cặp `<30 phút`) và quy tắc chấp nhận sai số tối đa `59 giây` ở `236.629` phiên định dạng `DD/MM/YYYY HH:MM`.
4. **`EXC-B24-06` (High):** Xác nhận quy tắc tách biệt `purchase` event (`65.165`) khỏi đơn `Đã giao` (`61.921`) và chấp nhận liên kết gián tiếp qua `session_id` do `events.csv` thiếu `order_id`.

---

**TRẠNG THÁI NGHIỆM THU B2.4:** **`READY_FOR_HUMAN_REVIEW`**  
*(Toàn bộ 10 tệp CSV gốc còn nguyên vẹn; không tự ghi `APPROVED`; chưa triển khai BG3 hay các hạng mục tiếp theo).*
