# BG2 – B2.6: BÁO CÁO KIỂM CHỨNG ĐỘC LẬP ERD & DATA DICTIONARY

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** B – Data Discovery (`BG2`) | **Nhiệm vụ:** `B2.6 – ERD & Data Dictionary`  
**Phiên bản:** `v1.0` | **Ngày kiểm chứng:** `16/12/2026 14:33 (UTC+7)`  
**Script kiểm chứng độc lập:** [B2.6_validate_erd_dictionary.py](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/scripts/BG2/B2.6_validate_erd_dictionary.py)  
**Nhật ký thực thi (Execution Log):** [B2.6_execution_log.txt](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/logs/BG2/B2.6_execution_log.txt)  
**Trạng thái hiện tại:** **`APPROVED` (HITL – Người dùng `USER – HITL`, `16/12/2026 14:40 UTC+7`)** *(khóa phiên bản `v1.0`; mở khóa cổng `BG3` – chờ lệnh triển khai)*  

---

## 1. Phương pháp Kiểm chứng

Script kiểm chứng độc lập thực thi ở chế độ **chỉ đọc metadata và dòng tiêu đề (header-only)** trên `10` tệp CSV gốc (tuyệt đối **không nạp toàn bộ `events.csv` hay `sessions.csv` vào RAM**, tổng thời gian chạy **`0,06 giây`**), đối chiếu chéo toàn bộ tệp đầu ra B2.6 với các kết quả kiểm toán đã xác nhận tại `B1`, `B2.1`, `B2.2 v1.1`, `B2.3 v1.1`, `B2.4 v1.1` và `B2.5 v1.1.1 (APPROVED)`.

---

## 2. Kết quả 8 Hạng mục Kiểm chứng Bắt buộc (`8/8 PASS`)

| Mã kiểm tra | Tiêu chí kiểm chứng | Trạng thái | Bằng chứng định lượng từ Python |
|---|---|---|---|
| **CHK-01** | Đủ `10` bảng nguồn và số cột khớp `B1` | **`PASS`** | `10/10` bảng nguồn; `64` cột đọc trực tiếp từ header CSV gốc khớp 100% tên và thứ tự với `BG2_B1_column_profile.csv` (`64` cột). |
| **CHK-02** | Tất cả cột nguồn & bảng lịch đều xuất hiện trong Data Dictionary; phân tách rõ `RAW`/`EXTERNAL`/`DERIVED`/`PROPOSED`; `0` ô trống | **`PASS`** | Tổng `95` dòng × `16` cột, `0` ô trống: `64/64` `RAW_SOURCE` (`exists=True`), `15` `EXTERNAL_ENRICHMENT` + `4` `DERIVED_FIELD` (`19/19` cột bảng lịch `BG2_B2.5_vn_calendar_2024_2025`, `exists=True`), `12` `PROPOSED_NOT_YET_CREATED` (`100% exists=False`). |
| **CHK-03** | Khóa chính (`PK`), khóa ngoại (`FK`) và Cardinality khớp `B2.1–B2.2 v1.1` | **`PASS`** | Khớp `10/10` kết luận PK từ `B2.1` (`5` `VALID_PK`, `1` `COMPOSITE_KEY_CANDIDATE`, `3` `INVALID_PK` raw, `1` `NEEDS_INVESTIGATION` `order_items`); khớp `12/12` FK từ `B2.2 v1.1` (`0` single-col orphan, `8` đủ điều kiện vs `4` bị chặn do parent dup, đúng `+4.621`/`+126`/`+272`/`+9` fan-out) và khớp `REL-COMP-01` (`19` raw mismatch, `3` shared M:N keys, `+23` fan-out). |
| **CHK-04** | Không tạo quan hệ JOIN gây fan-out mà thiếu cảnh báo/quy tắc an toàn | **`PASS`** | Audit toàn bộ `21/21` quan hệ trong `BG2_B2.6_relationship_register.csv`; toàn bộ `6` quan hệ có fan-out / M:N / lệch grain (`REL-FK-04`, `REL-FK-05`, `REL-FK-07`, `REL-FK-09`, `REL-COMP-01`, `REL-AGG-01`) đều có `join_safety_rule` cấm JOIN thô và **không** được gắn `ELIGIBLE_FOR_FK_CONSTRAINT` (`0` vi phạm). |
| **CHK-05** | Phân biệt rạch ròi `raw key` với `logical key` (DD & Mermaid ERD) | **`PASS`** | `BG2_B2.6_data_dictionary.csv` tách 2 cột `key_role_raw` và `key_role_logical_post_bg3`; kiểm tra AST/regex trên Mermaid ERD Sơ đồ 1 xác nhận `0` nhãn `PK` giả trên `sessions`, `events`, `orders`, `order_items` và đủ `PK` trên `7` thực thể đạt chuẩn (`6` đơn cột + `ad_daily_spend` khóa ghép 2 cột). |
| **CHK-06** | Bảng bổ sung có lineage & khóa tích hợp rõ ràng; loại trừ các nguồn không nối bảng | **`PASS`** | `BG2_B2.5_vn_calendar_2024_2025.csv` đủ `731/731` ngày duy nhất, `black_friday_flag` gắn đúng `['2024-11-29', '2025-11-28']` kèm chú thích **lịch tham chiếu Hoa Kỳ**; `5/5` nhóm `CONTEXT_ONLY_NO_DIRECT_JOIN` / `METHODOLOGY_REFERENCE_READY` / `BLOCKED_NOT_COLLECTED` (`INT-03`–`INT-07`) được loại trừ hoàn toàn khỏi ERD & Relationship Register (`0` rò rỉ). |
| **CHK-07** | ERD không có bảng, cột hoặc quan hệ tự bịa | **`PASS`** | Parser kiểm chứng Sơ đồ 1 có đúng `11/11` thực thể (`10` nguồn + `vn_calendar_2024_2025`), đúng `83/83` cột vật lý đang tồn tại (`0` cột đề xuất hay tự bịa), đúng `21/21` cạnh khớp `BG2_B2.6_relationship_register.csv`; Sơ đồ 2 là tập con hợp lệ 100% (`0` lỗi). |
| **CHK-08** | Tệp đầu ra mở được, Mermaid hợp lệ cú pháp & bất biến dữ liệu gốc / bản đã duyệt | **`PASS`** | `2/2` khối Mermaid `erDiagram` có `0` lỗi cú pháp; `10/10` CSV nguồn khớp nguyên vẹn kích thước byte gốc; `4/4` tệp `B2.5 v1.1.1 (APPROVED)` khớp 100% mã băm SHA-256 đã khóa lúc `16/12/2026 14:21`. |

---

## 3. Thống kê Tổng hợp Mô hình Dữ liệu B2.6

| Nhóm chỉ tiêu | Số lượng | Chi tiết phân rã |
|---|---:|---|
| **Thực thể trong ERD** | **`11`** | `10` bảng CSV nguồn (`RAW_SOURCE`) + `1` bảng lịch bổ sung đã duyệt (`vn_calendar_2024_2025`). Loại trừ `5` nhóm tham chiếu/chưa thu thập (`INT-03`–`INT-07`). |
| **Tổng dòng Data Dictionary** | **`95`** | `64` `RAW_SOURCE` (`exists=True`) + `15` `EXTERNAL_ENRICHMENT` (`exists=True`) + `4` `DERIVED_FIELD` (`exists=True`) + `12` `PROPOSED_NOT_YET_CREATED` (`exists=False`, KHÔNG có trong ERD). |
| **Tổng quan hệ đã đăng ký** | **`21`** | `12` Direct FK (`8` đủ điều kiện FK constraint, `4` bị chặn bởi duplicate bảng cha) + `1` Composite M:N (`order_items ↔ returns`) + `1` Indirect Session Link (`events ⤑ orders`) + `1` Aggregated Grain Link (`ad_daily_spend ↔ sessions`) + `6` External Calendar & Lineage Links (`vn_calendar_2024_2025`). |
| **Lỗi kiểm chứng phát hiện** | **`0`** | `8/8` kiểm tra tự động đạt `PASS` (`0,06s`, exit code `0`). |

---

## 4. Danh mục Ngoại lệ & Các Trường Ghi nhận `UNKNOWN / NEEDS_CONFIRMATION` (Chuyển tiếp IT / BG3)

Các ngoại lệ kế thừa từ B1–B2.5 được bảo toàn nguyên trạng trong B2.6 (không tự ý xóa duplicate hay suy diễn cơ chế hệ thống) và yêu cầu xác nhận trước cổng **BG3**:

1. **Khử trùng khóa chính 3 bảng lớn (`EXC-B24-03`):** Phê duyệt khử `4.000` dòng `sessions`, `6.000` dòng `events`, `150` dòng `orders` để mở khóa `4/12` FK constraint (`REL-FK-04`, `05`, `07`, `09`).
2. **Ngoại lệ khóa chính `order_items` (`EXC-B23-05` – `UNKNOWN / NEEDS_CONFIRMATION`):** IT xác nhận nguyên nhân `242` dòng trùng hoàn toàn (`241` nhóm / `240` đơn) và `88/89` nhóm khác `qty` (khớp `orders.subtotal` ở raw, lệch `76.860.000 VNĐ` nếu xóa) → chọn cấp `order_item_surrogate_id` hay tổng hợp `SUM(qty)`.
3. **Lỗi hệ số 10× trên `orders.total` (`EXC-B23-06` – `UNKNOWN / NEEDS_CONFIRMATION`):** Phê duyệt cách ly `145` đơn (`137` Đã giao + `8` Hủy, lệch `+854.253.000 VNĐ`) và tạo cột `total_validated`.
4. **Đảo ngược thứ tự `events.event_ts` (`EXC-B24-01` – `UNKNOWN / NEEDS_CONFIRMATION`):** IT xác minh nguyên nhân `98.269` cặp `t_next < t_prev`; không tự sửa timestamp gốc.
5. **Cơ chế `sessions.customer_id` (`EXC-B24-02` – `UNKNOWN / NEEDS_CONFIRMATION`):** IT xác minh cơ chế hệ thống khiến `4.863` khách mua không có `customer_id` trong `sessions.csv` (gồm `479` phiên hậu-đơn-đầu).
6. **Thiếu cột schema nguồn (`SCHEMA_ABSENT_PROPOSED`):** Thiếu `returns.return_qty` (chặn `KPI-08B Unit Return Rate`), thiếu `orders.delivery_date` (buộc dùng `order_ts` làm proxy cho cửa sổ trả hàng 60 ngày / 240 ngày), thiếu `events.order_id` (`CAT-5 = INSUFFICIENT_EVIDENCE`).
7. **Các điểm cần xác minh nghiệp vụ khác:** Nguyên nhân tụ điểm `2025-12-31` trên `returns.return_date` (`156` dòng, gồm `15/15` lag=0) và `product_reviews.review_date` (`354` dòng); lịch sử phát hành `sessions.site_version` (`mobile-3.0..3.3`) & `products.size_chart_version`; quy tắc ETL `customers.first_order_date` (`773` khách lệch ngày đơn giao đầu); `33` dòng `spend_vnd NULL` và `14` chiến dịch Email thiếu chi phí (`EXC-B23-02`).

---

## 5. Dấu vân tay Kiểm toán (SHA-256) Các Tệp Bàn giao B2.6

| Tệp bàn giao B2.6 | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| [BG2_B2.6_erd.md](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_erd.md) | `20,854` | `18908c69f3c3ad536fa39c6c17605e7e07197bbacaef61d7b6e0451875f22139` |
| [BG2_B2.6_data_dictionary.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_data_dictionary.csv) | `64,216` | `31b74ec73a7aba93ca7fb7972e6531cd5ae4f6655c76d69a1696c6697e583ba0` |
| [BG2_B2.6_relationship_register.csv](file:///c:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG2/B2.6/BG2_B2.6_relationship_register.csv) | `13,049` | `bddea8fa01d1bfddd0e42ac277dd400741f90f541297020d713f5cb83e71ae5b` |

---

**TRẠNG THÁI CUỐI CÙNG: `B2.6 v1.0 = APPROVED` (Người dùng `USER – HITL`, `16/12/2026 14:40 UTC+7`).**  
*Phiên bản `B2.6 v1.0` đã được khóa chính thức; giữ nguyên toàn bộ ngoại lệ `UNKNOWN / NEEDS_CONFIRMATION`, không coi quan hệ dự kiến sau BG3 là quan hệ đã xác nhận trên dữ liệu thô; mở khóa cổng `BG3` nhưng chưa khởi chạy `BG3` trong lượt ghi nhận phê duyệt này.*
