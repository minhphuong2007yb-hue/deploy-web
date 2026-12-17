# BG4 – ĐÁNH GIÁ MÔ HÌNH PHÂN LOẠI TRẢ HÀNG & PHÂN TÍCH `ST-04` (`AI CLASSIFICATION EVAL`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục D – Advanced Analytics (`BG4` – Q6) | **Script:** [bg4_04_returns_classification.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/scripts/bg4_04_returns_classification.py)  
**Tuân thủ hợp đồng dữ liệu:** Áp dụng [BG3_2_CR05_PREAGGREGATION_CONTRACT.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md); giữ nguyên **`KPI-08B = BLOCKED`** (thiếu `return_qty`) và dùng **`KPI-08C`** (*Return Record Rate – Proxy*).

---

## 1. Kết quả Đánh giá trên Tập Kiểm thử Độc lập `150` Mẫu (`LOCKED_EVAL`)

Mô hình Multinomial Naive Bayes (unigram + bigram tiếng Việt chuẩn hóa) được huấn luyện **chỉ trên `150` mẫu `DEV`** và đánh giá một lần trên **`150` mẫu `LOCKED_EVAL`**:

| Nhãn MECE | Support (`LOCKED_EVAL`) | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| `L1_SIZE_SMALL` | `47` | `1,0000` | `1,0000` | `1,0000` |
| `L2_SIZE_LARGE` | `23` | `1,0000` | `1,0000` | `1,0000` |
| `L3_NOT_AS_DESCRIBED` | `24` | `1,0000` | `1,0000` | `1,0000` |
| `L4_QUALITY_DEFECT` | `27` | `1,0000` | `1,0000` | `1,0000` |
| `L5_FULFILLMENT_ERROR` | `12` | `1,0000` | `1,0000` | `1,0000` |
| `L6_CUSTOMER_REMORSE` | `17` | `1,0000` | `1,0000` | `1,0000` |
| `L7_OTHER_UNKNOWN` *(lớp hiếm)* | `0` | `0,0000` | `0,0000` | `0,0000` |

- **Accuracy (`LOCKED_EVAL`):** **`100,00%`** (`150/150`).
- **Macro-F1 (trên 6 lớp có support):** **`1,0000`**; **Macro-F1 (tính cả lớp 0 support `L7_OTHER_UNKNOWN`):** **`0,8571`**.
- **Nghiệm thu:** **`PASS`** (đạt yêu cầu bắt buộc $\ge 0,80$ và mục tiêu nội bộ $\ge 0,85$ ngay cả khi tính trung bình trên đủ 7 lớp).

---

## 2. Phân loại Toàn bộ `5.845` Lý do Trả hàng & Kiểm chứng `ST-04`

Tệp phân loại đầy đủ: [BG4_returns_classified_full.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/BG4_returns_classified_full.csv) | Bảng tổng hợp: [BG4_returns_7_group_summary.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv)

| Nhóm nguyên nhân MECE | Số bản ghi trả | Tỷ trọng bản ghi (%) | Giá trị hoàn tiền `KPI-07` (VNĐ) | Tỷ trọng hoàn tiền (%) |
|---|---:|---:|---:|---:|
| **`L1_SIZE_SMALL`** *(Chật / Form nhỏ)* | `2.025` | **`34,64%`** | `735.173.000` | **`40,06%`** |
| **`L3_NOT_AS_DESCRIBED`** *(Không giống mô tả/ảnh)* | `1.008` | `17,25%` | `297.903.000` | `16,23%` |
| **`L6_CUSTOMER_REMORSE`** *(Khách đổi ý / Đặt nhầm)* | `865` | **`14,80%`** | `242.918.000` | **`13,24%`** |
| **`L4_QUALITY_DEFECT`** *(Lỗi chất lượng / Gia công)* | `830` | `14,20%` | `237.313.000` | `12,93%` |
| **`L2_SIZE_LARGE`** *(Rộng / Form to)* | `681` | **`11,65%`** | `193.970.000` | **`10,57%`** |
| **`L5_FULFILLMENT_ERROR`** *(Lỗi kho vận / Giao sai)* | `436` | `7,46%` | `128.090.000` | `6,98%` |
| **Tổng cộng** | **`5.845`** | **`100,00%`** | **`1.835.367.000`** | **`100,00%`** |

- **Bác bỏ mạnh `ST-04`:** Nhóm khách đổi ý (`L6_CUSTOMER_REMORSE`) chỉ chiếm **`14,80%`** số bản ghi (`13,24%` giá trị hoàn tiền). Ngược lại, **nhóm lỗi kích cỡ (`L1 + L2`) chiếm `46,29%` bản ghi (`50,63%` giá trị hoàn tiền = `929,14 triệu VNĐ`)**, và nhóm lỗi sản phẩm/mô tả (`L3 + L4`) chiếm thêm **`31,45%`**. Tổng cộng **`77,74%`** bản ghi trả hàng liên quan trực tiếp đến kích cỡ và sản phẩm/mô tả.
- **Chỉ số trả hàng:** `KPI-08A` (Order Return Rate) = **`9,14%`** toàn kỳ (`8,95%` trên cohort đủ cửa sổ 60 ngày `order_date <= 01/11/2025`); `KPI-08C` (Return Record Rate – Proxy) = **`5,00%`**; **`KPI-08B`** giữ nguyên **`BLOCKED`**.

---

## 3. Kiểm định Bảng Size `v2` (`CM027–CM030`) vs `v1` (`CM031–CM032`) trên Quần jean (`60d Proxy`)

- Nối theo hợp đồng `CR-05` (`order_items_preagg_by_sku_size` ↔ `returns_preagg_by_sku_size`), lọc cohort `order_date <= 2025-11-01`:
  - **Nhóm đối chứng `v1` (`CM031–CM032`):** Trước `15/03/2025`: `1,32%` (`19/1.440`) → Sau `15/03/2025`: `1,15%` (`13/1.131`, `-0,17` điểm %).
  - **Nhóm cập nhật `v2` (`CM027–CM030`):** Trước `15/03/2025`: `1,63%` (`49/3.012`) → Sau `15/03/2025`: **`23,86%`** (`540/2.263`, **`+22,23` điểm %**).
- **Cảnh báo nghiệp vụ khẩn cấp:** Sau ngày cập nhật bảng size `v2` (`15/03/2025`), tỷ lệ bản ghi trả hàng do lỗi size (`KPI-08C` proxy) trên 4 mã Quần jean `v2` tăng vọt gấp **`14,6` lần** (`1,63% → 23,86%`).
- **Biểu đồ:** [bg4_returns_7_groups.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/charts/bg4_returns_7_groups.png) và [bg4_size_chart_did.png](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/charts/bg4_size_chart_did.png).
