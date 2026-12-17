# BG4 – BÁO CÁO PHÂN TÍCH PHỄU CHUYỂN ĐỔI (`FUNNEL ANALYSIS`, `Q5`, `ST-03`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục D – Advanced Analytics (`BG4`) | **Script:** [bg4_03_funnel.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/scripts/bg4_03_funnel.py)  
**Nguyên tắc `CR-16`:** Bảo toàn nguyên trạng `98.269` cặp `event_ts` đảo thứ tự trong `events.parquet`; trình bày song song **Presence Funnel** và **Strict Chronological Funnel**.

---

## 1. Bảng Phễu 5 Bước Theo Thiết bị & `site_version` (`KPI-03`, `KPI-17`, `KPI-18`)

| Phân nhóm | Tổng phiên | Đơn Đã giao | `Session CVR` (`KPI-03`) | `view_product` (Presence) | `add_to_cart` (Presence) | `begin_checkout` (Presence) | `payment_submitted` (Presence) | `purchase` (Presence) | `Checkout → Payment` (Presence) | `Checkout → Payment` (Strict Seq) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **TOÀN BỘ (`ALL`)** | `1.973.412` | `61.919` | `3,14%` | `1.591.677` | `350.347` | `193.922` | `102.219` | `65.165` | `52,71%` | `33,46%` |
| **Desktop (`desktop`)** | `526.811` | `19.025` | `3,61%` | `425.441` | `96.416` | `54.227` | `30.265` | `20.036` | `55,81%` | `35,00%` |
| **Mobile (Tổng)** | `1.446.601` | `42.894` | `2,97%` | `1.166.236` | `253.931` | `139.695` | `71.954` | `45.129` | `51,51%` | `32,85%` |
| — `mobile-3.0` | `375.584` | `8.965` | `2,39%` | `302.757` | `60.840` | `32.303` | `16.351` | `9.439` | `50,62%` | `32,02%` |
| — `mobile-3.1` (`2024-09-01..2025-06-09`) | `586.745` | `18.626` | **`3,17%`** | `473.092` | `103.632` | `57.334` | `31.020` | `19.599` | **`54,10%`** | `34,74%` |
| — **`mobile-3.2`** (`2025-06-10..2025-08-20`) | `146.219` | `3.327` | **`2,28%`** | `117.833` | `27.088` | `15.077` | **`5.221`** | `3.501` | **`34,63%`** | **`22,26%`** |
| — `mobile-3.3` | `338.053` | `11.976` | **`3,54%`** | `272.554` | `62.371` | `34.981` | `19.362` | `12.590` | **`55,35%`** | `35,12%` |

*(Dữ liệu đầy đủ lưu tại [BG4_funnel_by_device_site_version.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv)).*

---

## 2. Kiểm định Thống kê & Đối chứng DiD (`ST-03`)

- **Bước `begin_checkout → payment_submitted` (`mobile-3.2` vs `mobile-3.1`):** Sụt giảm nghiêm trọng **`-19,47` điểm %** (`34,63%` so với `54,10%`; Two-proportion $z = -42,56$, $p < 0,0001$). Tỷ lệ rơi rụng (`KPI-18`) tại bước thanh toán của `mobile-3.2` vọt lên **`65,37%`** (mất `9.856/15.077` phiên đã vào checkout).
- **`Session CVR` (`KPI-03`):** `mobile-3.2` giảm xuống **`2,2754%`** so với `3,1745%` của `mobile-3.1` (`-0,90` điểm %, $z = -18,05$, $p < 0,0001$), sau đó phục hồi lên **`3,5426%`** ở `mobile-3.3`.
- **Đối chứng Difference-in-Differences (Desktop cùng khung ngày):** Trong cùng cửa sổ `2025-06-10..2025-08-20` so với `2024-09-01..2025-06-09`, `Session CVR` trên **Desktop** thực tế **tăng** từ `3,6758%` lên `4,0988%` (`+0,42` điểm %). Do đó **DiD `Session CVR` = `-1,3221` điểm %** trên Mobile.
- **Biểu đồ:** [bg4_funnel_site_version.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/funnel/charts/bg4_funnel_site_version.png)

**Kết luận & Giới hạn:**
- **Bác bỏ `ST-03`** (*"Bản cập nhật giao diện thanh toán giữa năm 2025 không ảnh hưởng gì đến chuyển đổi"*). Điểm nghẽn rơi rụng tập trung chính xác tại bước `begin_checkout → payment_submitted` trên phiên bản `mobile-3.2`, hoàn toàn không xảy ra trên Desktop cùng kỳ và đã phục hồi ở `mobile-3.3`.
- **Giới hạn:** Dữ liệu không có log kỹ thuật cấp trình duyệt/HĐH (iOS/Android), tốc độ tải trang hay mã lỗi cổng thanh toán, nên chưa chỉ ra được lỗi ở cấp dòng code cụ thể.
