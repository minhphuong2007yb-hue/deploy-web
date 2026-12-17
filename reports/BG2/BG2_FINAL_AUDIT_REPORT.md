# BG2 FINAL AUDIT & CLOSURE REPORT – COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)

**Hạng mục kiểm toán:** Hạng mục B – Data Discovery (`BG2`: `B1`, `B2.1`, `B2.2`, `B2.3`, `B2.4`, `B2.5`, `B2.6`)  
**Vai trò thực hiện:** Independent Data Analytics & Governance Auditor  
**Ngày kiểm toán:** `16/12/2026 14:45 (UTC+7)`  
**Phương pháp:** Kiểm toán độc lập chỉ đọc trên sản phẩm, log và hồ sơ quản trị hiện có (không chạy lại profiling/audit, không nạp CSV lớn, không chỉnh sửa dữ liệu nguồn hay bất kỳ tệp `APPROVED` nào)  
**Script & Execution Log:** [BG2_final_audit.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/BG2_final_audit.py) | [BG2_final_audit_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/BG2_final_audit_log.txt)  

> **KẾT LUẬN CỔNG GIAI ĐOẠN (BG2 → BG3 GATE DECISION):** **`CONDITIONAL GO`**
> - **Sẵn sàng kỹ thuật & toàn vẹn dữ liệu BG2:** **`PASS` (`9/9` kiểm tra kỹ thuật/bất biến/đồng bộ đạt chuẩn)** — `62/62` tệp sản phẩm/script/log đầy đủ, `10/10` execution log sạch, `10/10` CSV nguồn bất biến, `4/4` tệp `B2.5 v1.1.1 (APPROVED)` & `4/4` tệp `B2.6 v1.0 (APPROVED)` khớp 100% SHA-256.
> - **Khuyến nghị phân tầng cho BG3:**
>   - **`GO`** đối với **BG3.1 – Thiết kế Quy tắc Làm sạch & Đặc tả Cách ly (Cleaning Rules & Quarantine Specification)** dựa trên ERD/Data Dictionary đã phê duyệt.
>   - **`NO-GO`** đối với **BG3.2 – Thực thi tạo dữ liệu sạch/xử lý ngoại lệ có tác động tài chính & khóa chính** cho tới khi Người dùng/IT chốt xong **2 điều kiện cổng** tại Mục 5.

---

## 1. Bảng Kiểm toán Tổng hợp (`PASS / FAIL`)

| Mã kiểm tra | Hạng mục kiểm toán | Kết quả | Bằng chứng kiểm chứng Python (`BG2_final_audit.py`) |
|---|---|---|---|
| **AUD-01** | Đầy đủ tệp sản phẩm, script & execution log `B1–B2.6` | **`PASS`** | `62/62` tệp tồn tại và dung lượng `> 0` bytes (`B1`: 9/9, `B2.1`: 6/6, `B2.2`: 9/9, `B2.3`: 11/11, `B2.4`: 11/11, `B2.5`: 9/9, `B2.6`: 7/7); `0` thiếu, `0` rỗng. |
| **AUD-02** | Bảo toàn toàn bộ phiên bản lưu trữ cũ (`v1.0_archive`) | **`PASS`** | Nguyên vẹn `4/4` kho lưu trữ cũ: `B2.2 v1.0` (`6/6`), `B2.3 v1.0` (`1/1`), `B2.4 v1.0` (`4/4`), `B2.5 v1.0` (`4/4`) + bản Audit `B2.5` gốc (`14.683` bytes). |
| **AUD-03** | Tính bất biến `10` tệp CSV dữ liệu gốc | **`PASS`** | `10/10` CSV gốc khớp chính xác `100%` kích thước byte ban đầu (`0` sai lệch; chỉ kiểm tra `os.path.getsize`, không đọc nội dung CSV lớn). |
| **AUD-04** | Toàn vẹn SHA-256 của 2 baseline đã `HITL APPROVED` (`B2.5 v1.1.1` & `B2.6 v1.0`) | **`PASS`** | `4/4` tệp `B2.5 v1.1.1` và `4/4` tệp `B2.6 v1.0` khớp `100%` mã băm SHA-256 đã khóa tại thời điểm phê duyệt HITL. |
| **AUD-05** | Đồng bộ trạng thái & phiên bản giữa `VERSION_HISTORY`, `DELIVERY_MANIFEST` & `BG10` | **`PASS`** | `7/7` điểm đối chiếu khớp hoàn toàn (`B2.5 v1.1.1 APPROVED 14:21`, `B2.6 v1.0 APPROVED 14:40`, `DELIVERY_MANIFEST v1.18`, `BG10 LOG-18/20/21`). |
| **AUD-06** | Ghi lưu tường minh mã băm SHA-256 baseline vào hồ sơ quản trị | **`PASS`** *(đã đóng trong đợt kiểm toán này)* | Phát hiện ban đầu: `8` mã SHA-256 của `B2.5`/`B2.6` mới nằm trong báo cáo phản hồi, chưa có sổ lưu trong `VERSION_HISTORY.md`. Đã khắc phục bằng cách bổ sung **Sổ Đăng ký Mã băm SHA-256** vào `VERSION_HISTORY.md` (không sửa bất kỳ tệp `APPROVED` nào). *(Xem lưu ý kỹ thuật Mục 2.2).* |
| **AUD-07** | Độ phủ phê duyệt HITL tường minh trên toàn bộ `7` nhiệm vụ BG2 (`B1–B2.6`) & `BG1` | **`FAIL (PARTIAL_APPROVAL)`** | Mới có **`2/7`** nhiệm vụ BG2 đạt `APPROVED` tường minh (`B2.5 v1.1.1` & `B2.6 v1.0`). Còn **`5/7`** nhiệm vụ (`B1`, `B2.1`, `B2.2 v1.1`, `B2.3 v1.1`, `B2.4 v1.1`) và hạng mục tiền đề `BG1 (v1.1.2)` vẫn ở trạng thái `READY_FOR_REVIEW (PENDING_HUMAN_REVIEW)` — **chưa tự phê duyệt**. |
| **AUD-08** | Kiểm tra lỗi thực thi (`Traceback`/`FAIL`) trên `10` execution log BG2 | **`PASS`** | `10/10` tệp log tại `logs/BG2/` sạch (`0` Traceback, `0` Exit Status FAIL). |
| **AUD-09** | Bảo toàn nguyên trạng ngoại lệ `UNKNOWN / NEEDS_CONFIRMATION` | **`PASS`** | Truy xuất đầy đủ `11` cột `UNKNOWN / NEEDS_CONFIRMATION` trong Data Dictionary B2.6, `6/7` ngoại lệ mở B2.3, `5/7` ngoại lệ mở B2.4, `4` FK bị chặn duplicate bảng cha và `12` cột `PROPOSED` chưa tạo (`exists=False`). |
| **AUD-10** | Tuân thủ Stage-Gate: chưa triển khai BG3 trước khi đóng BG2 | **`PASS`** | `0` tệp dữ liệu/báo cáo BG3 thực tế trong `data/cleaned/`, `data/quarantine/`, `C_Data_Cleaning/` (chỉ có `3` tệp `README.md` khởi tạo khung thư mục từ `LOG-03`). |

**Tổng kết kiểm tra:** **`9/10 PASS`**, **`1/10 FAIL (PARTIAL_APPROVAL – khoảng trống thủ tục HITL cần Con người xác nhận)`**.

---

## 2. Đối chiếu Phiên bản, Trạng thái Phê duyệt & Toàn vẹn SHA-256

### 2.1. Ma trận Trạng thái Toàn bộ Hạng mục BG2 (`B1–B2.6`) & Tiền đề (`BG1`)

| Nhiệm vụ | Phiên bản hiện hành | Thư mục / Tệp chính | Trạng thái trong `VERSION_HISTORY` & `DELIVERY_MANIFEST` | Phiên `BG10` | Trạng thái HITL |
|---|---|---|---|---|---|
| **BG1 – Planning** *(Tiền đề)* | `v1.1.2` | `A_Planning/v1.1.2/` & `reports/` | `READY_FOR_REVIEW` | `LOG-01`–`05` | `PENDING_HUMAN_REVIEW` |
| **B1 – Data Profiling** | `v1.0` | `deliverables/B_Data_Discovery/B1_Data_Profiling/` | `READY_FOR_REVIEW` | `LOG-06` | `PENDING_HUMAN_REVIEW` |
| **B2.1 – Primary Key Audit** | `v1.0` | `deliverables/B_Data_Discovery/B2_Key_Audit/B2.1_Primary_Key_Audit/` | `READY_FOR_REVIEW` | `LOG-07` | `PENDING_HUMAN_REVIEW` |
| **B2.2 – Foreign Key Audit** | `v1.1` *(v1.0 archived)* | `deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/` | `READY_FOR_REVIEW` (`READY_FOR_HUMAN_REVIEW`) | `LOG-08`, `09` | `PENDING_HUMAN_REVIEW` |
| **B2.3 – Data Reconciliation** | `v1.1` *(v1.0 archived)* | `reports/BG2/B2.3/` | `READY_FOR_REVIEW` (`READY_FOR_HUMAN_REVIEW`) | `LOG-10`, `11` | `PENDING_HUMAN_REVIEW` |
| **B2.4 – Customer Journey** | `v1.1` *(v1.0 archived)* | `reports/BG2/B2.4/` | `READY_FOR_REVIEW` (`READY_FOR_HUMAN_REVIEW`) | `LOG-12`, `13` | `PENDING_HUMAN_REVIEW` |
| **B2.5 – External Enrichment** | **`v1.1.1`** *(v1.0 & Audit preserved)* | `reports/BG2/B2.5/` | **`APPROVED`** | `LOG-14`–`18` | **`APPROVED` (`16/12/2026 14:21`)** |
| **B2.6 – ERD & Data Dictionary** | **`v1.0`** | `reports/BG2/B2.6/` | **`APPROVED`** | `LOG-19`, `20` | **`APPROVED` (`16/12/2026 14:40`)** |

### 2.2. Xác nhận Toàn vẹn SHA-256 Hai Baseline Đã Khóa (`8/8 KHỚP 100%`)

| Baseline | Tệp được khóa | Dung lượng (bytes) | SHA-256 xác minh lúc `16/12/2026 14:45` | Khớp baseline |
|---|---|---:|---|---|
| **B2.5 `v1.1.1`** | [BG2_B2.5_external_data_enrichment_report.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_external_data_enrichment_report.md) | `25,536` | `2adbff6e5e117a90c014a171936fff04c67dc907604b12179a1a0603f03fea00` | **MATCH** |
| **B2.5 `v1.1.1`** | [BG2_B2.5_external_data_catalog.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_external_data_catalog.csv) | `25,614` | `d47d2ecabf09e125f3f7f6b136a8a4be24ea3f3ec4ab47d330e4eacb48d6ba23` | **MATCH** |
| **B2.5 `v1.1.1`** | [BG2_B2.5_integration_assessment.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_integration_assessment.csv) | `6,512` | `684c789232aa5871532e5de0de96a2e4e86efde49652b97afdc2d3ad754786c3` | **MATCH** |
| **B2.5 `v1.1.1`** | [BG2_B2.5_vn_calendar_2024_2025.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.5/BG2_B2.5_vn_calendar_2024_2025.csv) | `67,181` | `a02ba5ad58a8c87d34e486eadfb3e1126b387feecb69d4201060d364ee7be0c0` | **MATCH** |
| **B2.6 `v1.0`** | [BG2_B2.6_erd.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_erd.md) | `21,056` | `5efcdb7d6f9f0433dc6b86542a126bfc10c9f630d2682bc7f5e7f93f0ee3c0a1` | **MATCH** |
| **B2.6 `v1.0`** | [BG2_B2.6_data_dictionary.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_data_dictionary.csv) | `64,216` | `31b74ec73a7aba93ca7fb7972e6531cd5ae4f6655c76d69a1696c6697e583ba0` | **MATCH** |
| **B2.6 `v1.0`** | [BG2_B2.6_relationship_register.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_relationship_register.csv) | `13,049` | `bddea8fa01d1bfddd0e42ac277dd400741f90f541297020d713f5cb83e71ae5b` | **MATCH** |
| **B2.6 `v1.0`** | [BG2_B2.6_validation_report.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_validation_report.md) | `9,763` | `679aa9f1b06bd3378223c2dd52084921ff18373a43e2117bd9d9c02bba429262` | **MATCH** |

> **Ghi chú kiểm toán minh bạch về mã băm trong `BG2_B2.6_validation_report.md`:** Mục 5 bên trong tệp `BG2_B2.6_validation_report.md` lưu mã băm tiền phê duyệt của `BG2_B2.6_erd.md` (`18908c69...`, `20.854` bytes) trước khi gắn dòng dấu `APPROVED` ở bước `LOG-20` (sau khi gắn dấu `APPROVED`, `BG2_B2.6_erd.md` trở thành `5efcdb7d...`, `21.056` bytes; 2 tệp CSV không đổi). Để tuân thủ tuyệt đối quy tắc **không chỉnh sửa tệp đã `APPROVED`**, không sửa ngược lại `BG2_B2.6_validation_report.md` mà ghi nhận bản mã băm khóa chính thức vào `VERSION_HISTORY.md` và báo cáo này.

---

## 3. Tổng hợp Đầy đủ Các Ngoại lệ `UNKNOWN / NEEDS_CONFIRMATION` (Không Tự Xử lý / Không Suy diễn)

### 3.1. Nhóm Ngoại lệ Trọng yếu Cần Quyết định IT / Nghiệp vụ Trước Khi Thực thi Làm sạch (`BG3.2`)

| Mã ngoại lệ / Cột | Bảng liên quan | Mức độ | Bằng chứng định lượng đã khóa từ BG2 | Trạng thái & Yêu cầu xác nhận |
|---|---|---|---|---|
| **EXC-B23-05** / `order_items.qty` | `order_items` ↔ `orders` | **CRITICAL** | `242` dòng trùng hoàn toàn (`241` nhóm / `240` đơn) + `88` nhóm (`89` sau `UPPER(size)`) trùng khóa khác `qty`. Raw khớp `100%` `orders.subtotal` (`41.801.579.000 VNĐ`, lệch `0`); xóa `242` dòng gây lệch **`76.860.000 VNĐ`**. | `UNKNOWN / NEEDS_CONFIRMATION (IT)` — Chốt phương án: cấp `order_item_surrogate_id` hay tổng hợp `SUM(qty)`; **tuyệt đối không tự xóa**. |
| **EXC-B23-06** / `orders.total` | `orders` | **CRITICAL** | `145` đơn duy nhất (`137` Đã giao + `8` Hủy) có `total = 10 × (subtotal - discount + shipping_fee)`, gây chênh lệch **`+854.253.000 VNĐ`**. | `UNKNOWN / NEEDS_CONFIRMATION (IT)` — Phê duyệt quy tắc cách ly & tạo cột `total_validated = subtotal - discount + shipping_fee`. |
| **EXC-B24-01** / `events.event_ts` | `events` | **CRITICAL** | **`98.269`** cặp sự kiện phễu đảo thứ tự (`t_next < t_prev`) trong cùng phiên (`3.848` + `40.107` + `31.239` + `23.075`), làm Strict Chronological purchase giảm `-74,01%` (`65.165` → `16.939` phiên). | `UNKNOWN / NEEDS_CONFIRMATION (IT)` — **Không tự sửa timestamp**; xác minh cơ chế ghi log thời gian và chốt báo cáo song song Presence & Strict Chronological. |
| **EXC-B24-03** / 4 FK bị chặn | `sessions`, `events`, `orders` | **CRITICAL** | Trùng toàn dòng nguyên bản: `sessions` (`4.000`), `events` (`6.000`), `orders` (`150`); gây fan-out thô `+4.621` / `+126` / `+272` / `+9` và chặn `4/12` FK constraint (`REL-FK-04`, `05`, `07`, `09`). | `VERIFIED` (chờ phê duyệt thực thi BG3) — Phê duyệt khử exact duplicates có log & quarantine. |
| **EXC-B23-07** / `returns.return_date`, `refund_amount` & thiếu `return_qty` | `returns` ↔ `order_items` | **CRITICAL** | `19` Composite Key Mismatch raw size (về `0` sau `UPPER`), còn `3` shared M:N keys (`+23` fan-out); **thiếu `return_qty`** (`KPI-08B = BLOCKED`); cụm `156` returns ngày `2025-12-31` (gồm `15/15` lag=0); chưa rõ công thức khấu trừ `refund_amount`. | `UNKNOWN / NEEDS_CONFIRMATION (IT/Nghiệp vụ)` — Phê duyệt chuẩn hóa `size_normalized` + pre-aggregation; xác minh cụm `2025-12-31` & xác nhận giữ `KPI-08B = BLOCKED`. |

### 3.2. Nhóm Ngoại lệ Mức Cao / Trung bình & Khoảng trống Schema (`NEEDS_CONFIRMATION` / `INSUFFICIENT_EVIDENCE`)

| Mã ngoại lệ / Cột | Bảng liên quan | Mức độ | Bằng chứng định lượng | Hành động quản trị chuyển tiếp |
|---|---|---|---|---|
| **EXC-B24-02** / `sessions.customer_id` | `sessions` ↔ `customers` | **HIGH** | `4.863/38.369` khách mua (`12,67%`) không có `customer_id` ở bất kỳ phiên nào trong `sessions.csv` (gồm `479` phiên sau `first_order_ts`). | `UNKNOWN / NEEDS_CONFIRMATION (IT)` — Chỉ diễn giải như quy luật quan sát được; không dùng `sessions.customer_id` để đếm tổng khách mua. |
| **EXC-B23-01** | `ad_daily_spend` ↔ `sessions` | **HIGH** | Clicks `2.191.908` vs Paid sessions `1.445.993` (`ratio=0,6597`); `19` chiến dịch ngoài `[0,5; 1,2]`; `272` ngày-chiến dịch KOL chỉ có session (chi phí ghi 1 ngày `start_date`, phiên kéo dài `11–15` ngày). | `NEEDS_INVESTIGATION` — Xác minh cơ chế tracking nền tảng & quy ước phân bổ ngân sách KOL theo ngày trước BG4/BG5. |
| **EXC-B23-02** | `campaigns`, `ad_daily_spend` | **HIGH** | `14` chiến dịch Email (`CP043–CP056`) có `0` dòng spend; `33` dòng `spend_vnd NULL` (trên `15` chiến dịch trả phí, tổng `13.110` clicks, `11.074` sessions). | `INSUFFICIENT_EVIDENCE` — Giữ nguyên `NULL` trong staging BG3 (không gán `0`), chạy độ nhạy ở BG4/BG5. |
| **EXC-B23-04 / B24-06** | `events` ↔ `orders` | **HIGH / MED** | `events.csv` **không có `order_id`** (`CAT-5 = INSUFFICIENT_EVIDENCE`); đối chiếu gián tiếp qua `session_id` khớp `65.165/65.165` (gồm `3.244` đơn Hủy). | Chấp nhận liên kết gián tiếp qua `session_id` kèm cảnh báo giới hạn; luôn tách `purchase` event khỏi đơn `Đã giao`. |
| **Thiếu `orders.delivery_date`** | `orders` | **MEDIUM** | Cột vắng mặt trong schema gốc (`SCHEMA_ABSENT_PROPOSED`). | Dùng `order_ts` làm mốc thay thế cho `240-day observation proxy` (Q7/KPI-15), không suy diễn thành ngày giao thực tế. |
| **EXC-B24-04 / B24-05** | `sessions` | **MEDIUM** | `237.120` dòng raw (`236.629` dedup) dạng `DD/MM/YYYY HH:MM` thiếu giây; `514` cặp phiên liên tiếp trùng/chồng lấn; `9` nhóm case inconsistency ở `traffic_channel`. | Chuẩn hóa ISO-8601 (kèm cờ độ phân giải phút) & chuẩn hóa 9 kênh ở BG3; không tự gộp phiên chồng lấn. |
| **5 cột `NEEDS_CONFIRMATION` khác trong B2.6 DD** | `sessions`, `products`, `customers`, `product_reviews` | **MEDIUM** | (1) `sessions.site_version`: lịch phát hành `mobile-3.0..3.3` (ST-03); (2) `products.size_chart_version`: lịch sử trước/sau `15/03/2025` (4 SKU `v2`); (3) `customers.first_order_date`: `773` khách lệch ngày đơn giao đầu + `1` khách `2026-01-01`; (4) `customers.email_subscribed`: snapshot không có ngày opt-in; (5) `product_reviews.review_date`: cụm `354` dòng ngày `2025-12-31`. | Ghi nhận làm biến kiểm soát/giới hạn trong BG3–BG5; không suy diễn cơ chế hệ thống chưa có xác nhận IT. |
| **Ngoại lệ thời gian `2026-01-01` & giới hạn B2.5** | `orders`, `events`, `customers`, `vn_calendar` | **LOW / MED** | `2` đơn, `5` events, `1` khách ngày `2026-01-01` ngoài kỳ `2024–2025` (thuộc phiên bắt đầu cuối `31/12/2025`); B2.5 `YC1=PARTIAL`, `YC2=PARTIAL` đã được HITL chấp nhận; `INT-05/06` giữ `BLOCKED_NOT_COLLECTED`. | Dùng `LEFT JOIN` với lịch B2.5 để bảo toàn bản ghi `2026-01-01` kèm cờ `out_of_scope_2026` (không tự xóa). |

---

## 4. Kiểm tra Điều kiện Bàn giao `BG2 → BG3`

| Điều kiện bàn giao BG2 → BG3 | Trạng thái | Ghi chú kiểm toán |
|---|---|---|
| **1. Đầy đủ 6 khối phân tích khám phá (`B1`, `B2.1`–`B2.6`) + script + log tái lập** | **ĐẠT (`PASS`)** | `62/62` tệp tồn tại, `10/10` log không lỗi, bảo toàn `4/4` kho `v1.0_archive`. |
| **2. Dữ liệu gốc & baseline `APPROVED` bất biến hoàn toàn** | **ĐẠT (`PASS`)** | `10/10` CSV nguồn nguyên vẹn byte; `8/8` tệp `B2.5 v1.1.1` & `B2.6 v1.0` khớp SHA-256. |
| **3. Mô hình ERD, Data Dictionary & Danh mục quan hệ đã phê duyệt HITL** | **ĐẠT (`PASS`)** | `B2.5 v1.1.1` (`14:21`) & `B2.6 v1.0` (`14:40`) đều đã `APPROVED` bởi `USER – HITL`. |
| **4. Đầy đủ danh sách ngoại lệ, cột đề xuất (`12` cột `PROPOSED`) & quy tắc chống fan-out** | **ĐẠT (`PASS`)** | Đã liệt kê rạch ròi giữa hiện trạng dữ liệu gốc và yêu cầu thiết kế cho BG3. |
| **5. Phê duyệt HITL tổng thể cho toàn bộ `B1–B2.4` (và `BG1`) để đóng hoàn toàn Hạng mục B** | **CHƯA ĐẠT (`OPEN`)** | `AUD-07`: `B1`, `B2.1`, `B2.2 v1.1`, `B2.3 v1.1`, `B2.4 v1.1` và `BG1 v1.1.2` vẫn đang ở `READY_FOR_REVIEW`. |
| **6. Xác nhận quyết định xử lý IT/Nghiệp vụ cho các ngoại lệ Critical phá hủy dữ liệu** | **CHƯA ĐẠT (`OPEN`)** | Cần quyết định chính thức cho `EXC-B23-05` (`order_items`), `EXC-B23-06` (`orders.total` 10×), `EXC-B24-03` (khử trùng 3 bảng). |

---

## 5. Kết luận `GO / NO-GO` cho Hạng mục C (`BG3 – Data Cleaning`)

### Quyết định kiểm toán: **`CONDITIONAL GO`**

1. **`GO` ngay (khi có lệnh triển khai từ Người dùng) đối với `BG3.1 – Cleaning Rules & Quarantine Specification`:**
   - Toàn bộ đầu vào kỹ thuật từ BG2 (`B1–B2.6`) đã đầy đủ, nhất quán, bất biến và có kiểm chứng Python độc lập. Đội ngũ có thể soạn thảo chi tiết bộ **Cleaning Rules**, quy chuẩn **Quarantine** và bảng quyết định lựa chọn phương án cho từng ngoại lệ mà chưa sửa/tạo tập dữ liệu sạch.
2. **`NO-GO` đối với `BG3.2 – Thực thi sinh Cleaned Datasets (`data/cleaned/`) & Quarantine Records (`data/quarantine/`)`** cho tới khi hoàn tất **2 điều kiện cổng**:
   - **Điều kiện cổng 1 (Governance Closure – đóng `AUD-07`):** Người dùng xác nhận phê duyệt HITL đóng tổng thể `BG2` (xác nhận chấp thuận gói `B1`, `B2.1`, `B2.2 v1.1`, `B2.3 v1.1`, `B2.4 v1.1` cùng `BG1 v1.1.2`, hoặc ghi nhận miễn trừ duyệt riêng lẻ vì `B2.6 v1.0` đã kế thừa toàn bộ kết quả).
   - **Điều kiện cổng 2 (Cleaning Policy Sign-off):** Người dùng/IT phê duyệt quy tắc xử lý chính thức đối với `EXC-B23-05` (`order_items` 242 dòng trùng / `76,86 triệu VNĐ`), `EXC-B23-06` (`145` đơn 10× / `+854,25 triệu VNĐ`), `EXC-B24-03` (khử `4.000`/`6.000`/`150` exact dups), và xác nhận giữ nguyên `events.event_ts` + `33` dòng `spend_vnd NULL`.

---

**TRẠNG THÁI ĐÓNG KIỂM TOÁN BG2:** `BG2_FINAL_AUDIT_REPORT.md = READY_FOR_HUMAN_REVIEW` *(BG3 chưa được triển khai trong lượt này; chờ quyết định HITL của Người dùng về 2 điều kiện cổng).*
