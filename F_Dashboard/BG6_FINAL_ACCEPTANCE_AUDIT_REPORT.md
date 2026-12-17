# BG6 – BÁO CÁO KIỂM TOÁN NGHIỆM THU CUỐI CÙNG (`FINAL ACCEPTANCE AUDIT REPORT`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Đối tượng kiểm toán:** Hạng mục F – Dashboard (`BG6 v1.0`)  
**Chế độ kiểm toán:** **READ-ONLY** *(không chỉnh sửa `10` deliverables `BG6`, không sửa baseline `BG1–BG5`, không tự sửa lỗi, không khóa hash mới, không tự phê duyệt `BG6`, không mở khóa `BG7`)*  
**Ngày kiểm toán:** `16/12/2026 23:58 UTC+7`  
**Kết luận nghiệm thu:** **`READY_FOR_HITL`** *(3 `PASS`, 2 `PASS_WITH_CAVEAT`, 0 `FAIL`)*

---

## 1. Bảng Kết quả Kiểm toán theo 5 Nhóm

| Nhóm kiểm toán | Kết quả | Bằng chứng kiểm tra thực tế |
|---|---|---|
| **1. Deliverables** | **`PASS`** | Khớp **`10/10`** tệp & SHA-256 giữa đĩa, `F_Dashboard/VERSION_HISTORY.md` và `DELIVERY_MANIFEST.md` (`v1.35`). Entry point duy nhất: `F_Dashboard/app.py`. Các tệp ngoài `10` deliverables trong `F_Dashboard/` chỉ có `README.md` (`LOG-03`) và `VERSION_HISTORY.md` (hồ sơ quản trị) — **`0` thiếu, `0` thừa không hợp lệ, `0` sai hash**. |
| **2. Dashboard** | **`PASS_WITH_CAVEAT`** | - `Streamlit AppTest`: `3/3` trang (`Attribution`, `Funnel`, `Returns`) chạy sạch **`0` exception** ở trạng thái mặc định, khi đổi toàn bộ bộ lọc (`Last-click`, `7d`, `Độ nhạy CPC`, `Naive`, `Strict Chronological`, `240d proxy`) và khi bỏ chọn rỗng multiselect.<br>- **Live HTTP Smoke Test (`127.0.0.1:8519`):** `PASS` (`/_stcore/health` → `HTTP 200: ok`; `/` → `HTTP 200`, `7.863` bytes).<br>- **Lưu ý minh bạch:** Chưa chạy kiểm thử trình duyệt trực quan thực tế (chỉ `AppTest` + `HTTP 200` headless); Trang 2 & Trang 3 chưa hiện `st.warning` khi multiselect bị bỏ trống (chỉ hiện biểu đồ trống, không crash). |
| **3. Data & KPI** | **`PASS_WITH_CAVEAT`** | - Xác minh độc lập `orders.parquet`: `65.165` dòng → lọc kỳ `2024–2025` còn `65.163` đơn, loại đúng `2` đơn `2026-01-01` ở tầng truy vấn.<br>- `CR-05 Pre-Agg`: `0` phép JOIN cấp dòng trong `F_Dashboard/`, toàn bộ đọc từ bảng tổng hợp `BG4`/`BG5 APPROVED` (`0` fan-out).<br>- `33` ngày `spend_vnd NULL`: giữ mặc định (`4,55 tỷ VNĐ`) & tách riêng tùy chọn độ nhạy CPC (`4,58 tỷ`, `+0,64%`).<br>- Nhãn `KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL` và disclaimer `orders.total_validated` hiển thị cố định trên Sidebar của cả 3 trang *(Trang 3 chỉ hiển thị disclaimer `total_validated` ở Sidebar, chưa lặp lại trong thân trang)*. |
| **4. Reconciliation** | **`PASS`** | Đối chiếu độc lập **`10/10`** chỉ tiêu trọng yếu với `BG4 v1.0 APPROVED`, `BG5 v1.0 APPROVED` và `orders.parquet`: **sai lệch `= 0` trên toàn bộ `10/10` chỉ tiêu** (bảng chi tiết Mục 2). |
| **5. Governance** | **`PASS`** | - Baseline `BG1–BG5`: **`96/96` SHA-256 khớp `100%`** (`41/41` BG1+B1–B2.4, `13/13` Phase 3, `22/22` BG4, `20/20` BG5).<br>- `BG7–BG9`: giữ nguyên `NOT_STARTED [LOCKED]` (`0` tệp triển khai tại `G_AI_Agent/` và `H_Final_Delivery/`).<br>- Đồng bộ `100%` giữa `F_Dashboard/VERSION_HISTORY.md`, `DELIVERY_MANIFEST.md` (`v1.35`) và `BG10_AI_usage_log.md` (`LOG-38`). |

---

## 2. Bảng Đối chiếu Độc lập `10/10` Chỉ tiêu Trọng yếu (Sai lệch = `0`)

| STT | Chỉ tiêu & Công thức | Nguồn chuẩn (`BG4`/`BG5`/`Phase 3`) | Giá trị chuẩn | Giá trị Dashboard | Sai lệch | Kết quả |
|---:|---|---|---:|---:|---:|:---:|
| 1 | `KPI-01` `COUNT(DISTINCT session_id)` | `bg4_01_summary.json` | `1.973.412` | `1.973.412` | `0` | **`PASS`** |
| 2 | `KPI-04` `COUNT(DISTINCT order_id)` (`Đã giao`, `2024–2025`) | `bg4_01_summary.json` | `61.919` | `61.919` | `0` | **`PASS`** |
| 3 | `KPI-05` `SUM(total_validated - refund)` (`== SUM(Attributed 30d)`) | `BG4_attribution_results.csv` | `36.593.494.000` | `36.593.494.000` | `0` | **`PASS`** |
| 4 | `KPI-09` `SUM(spend_vnd)` chính thức (giữ `33` `NULL`) | `bg4_01_summary.json` | `4.549.501.000` | `4.549.501.000` | `0` | **`PASS`** |
| 5 | `KPI-20` Mean 7d Incremental (`16` KOL sạch) `[CONDITIONAL]` | `bg4_02_summary.json` | `112.210.710,11` | `112.210.710,11` | `0` | **`PASS`** |
| 6 | `KPI-17` `Checkout → Payment` trên `mobile-3.2` (Presence) | `BG4_funnel_by_device_site_version.csv` | `34,63%` | `34,63%` | `0,00 pp` | **`PASS`** |
| 7 | `KPI-07` `SUM(refund_amount)` (`5.845` bản ghi) | `bg4_01_summary.json` | `1.835.367.000` | `1.835.367.000` | `0` | **`PASS`** |
| 8 | `KPI-08C` Quần jean `Return Record Rate` `[PROXY]` (`CR-05`) | `bg5_q6_category_returns_proxy.csv` | `11,80%` | `11,80%` | `0,00 pp` | **`PASS`** |
| 9 | DiD Bảng size `v2` (`CM027–030`) Sau `15/03/2025` (`<=01/11/2025`) | `BG4_size_chart_did.csv` | `23,86%` | `23,86%` | `0,00 pp` | **`PASS`** |
| 10 | Freeship Bunching `[299k,319k)` vs `[279k,299k)` (`subtotal-discount`) | `orders.parquet` (`2024–2025`) | `2.024` / `1.791` | `2.024` / `1.791` | `0` / `0` | **`PASS`** |

---

## 3. Danh sách Lỗi & Lưu ý Còn Tồn tại (Không tự sửa theo chế độ Read-Only)

| Mã | Mức độ ảnh hưởng | Mô tả vấn đề | Ảnh hưởng tới tính chính xác số liệu |
|---|---|---|---|
| **AUD-BG6-01** | **Thấp (Verification Scope)** | Chưa có kiểm thử trực quan bằng trình duyệt thực tế (chỉ có `Streamlit AppTest` 3/3 trang + `HTTP 200` headless smoke test trên `127.0.0.1:8519`). | Không ảnh hưởng số liệu; khuyến nghị Người dùng mở nhanh `streamlit run F_Dashboard/app.py` để duyệt trực quan. |
| **AUD-BG6-02** | **Thấp (UX Minor)** | Khi người dùng bỏ chọn toàn bộ `multiselect` trên Trang 2 (`site_version`) hoặc Trang 3 (`MECE labels`, `category`), ứng dụng không crash (`0` exception) nhưng chỉ hiển thị biểu đồ trống, chưa có `st.warning` như Trang 1. | Không ảnh hưởng số liệu hoặc tính ổn định ứng dụng. |
| **AUD-BG6-03** | **Thấp (Disclosure Minor)** | Disclaimer `orders.total_validated` đã hiện cố định trên Sidebar ở cả 3 trang và trong thân Trang 1, nhưng chưa lặp lại nội tuyến cạnh thẻ `KPI-15 Net Revenue LTV` trong thân Trang 3. | Không sai lệch nghĩa vì Sidebar luôn hiển thị song song. |

---

## 4. Kết luận Nghiệm thu

- **Kết luận:** **`READY_FOR_HITL`** (`0` lỗi Nghiêm trọng/Cao/Trung bình; `10/10` SHA-256 deliverables khớp; `10/10` đối chiếu số liệu sai lệch `= 0`; `96/96` baseline `BG1–BG5` bất biến; `BG7–BG9` giữ nguyên `NOT_STARTED [LOCKED]`).
- **Trạng thái cổng duyệt:** Giữ nguyên **`BG6 = READY_FOR_REVIEW`** và **`BG7 = NOT_STARTED [LOCKED]`**. Chờ quyết định **`USER – HITL`** (phê duyệt `BG6 v1.0` kèm ghi nhận 3 lưu ý mức Thấp, hoặc yêu cầu chỉnh UX `v1.0.1` trước khi khóa).
