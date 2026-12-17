# PHÂN TÍCH SƠ BỘ MẪU LÝ DO TRẢ HÀNG – PHIÊN BẢN v1.1 (A5)
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Giai đoạn:** BG1 – Lập kế hoạch phân tích (Audit & Correction v1.1; giữ nguyên bản v1.0 để đối chiếu lịch sử)  
**Nguồn dữ liệu:** `returns.csv` (chỉ đọc – không chỉnh sửa dữ liệu gốc; chỉ trích xuất duy nhất trường `reason_text`)  
**Cỡ mẫu:** `n = 100` bản ghi ngẫu nhiên không hoàn lại trên tổng số `5.845` bản ghi (tương ứng `5.845` `return_id` duy nhất và `5.660` `order_id` duy nhất)  
**Random Seed tái lập:** `random.seed(42)` (Python `random.sample(range(5845), 100)`)  

> **Thay đổi trọng yếu so với v1.0 (Audit Change Log):**  
> 1. **Hiệu chỉnh ngưỡng chấp nhận Q6 (Mục 6):** Làm rõ yêu cầu đề bài đặt ngưỡng chấp nhận chính là **Macro-F1 $\ge 0,80$** (ngưỡng nội bộ mục tiêu nâng cao $\ge 0,85$), tránh nhầm lẫn yêu cầu tối thiểu với mục tiêu nội bộ.  
> 2. **Bổ sung cảnh báo thiếu trường `return_qty`:** Ghi rõ `returns.csv` không có cột số lượng sản phẩm trả lại (`return_qty`), do đó không dùng `refund_amount / unit_price` để suy ra số chiếc trả lại khi tổng hợp theo nhóm lý do ở Q6; dùng **Return Record Count / Return Record Rate** (chỉ số proxy cấp dòng trả) và **Refund Amount** thay thế.  
> 3. **Cảnh báo cỡ mẫu nhóm DiD bảng size `v2` vs. `v1`:** Nhấn mạnh giới hạn thống kê khi nhóm cập nhật `v2` chỉ có 4 SKU Quần jean (`CM027–CM030`) và nhóm đối chứng `v1` chỉ có 2 SKU (`CM031–CM032`).

---

## 1. Quy trình Lấy mẫu Tái lập (Reproducible Sampling Protocol)

Đoạn mã Python chỉ đọc được sử dụng (tái lập 100% mẫu của v1.0, ẩn toàn bộ PII `return_id`, `order_id`, `sku`, `customer_id`):

```python
import csv, random
with open('returns.csv', 'r', encoding='utf-8-sig') as f:
    reasons = [row['reason_text'] for row in csv.DictReader(f)]
random.seed(42)
sample_idx = sorted(random.sample(range(len(reasons)), 100))
sample_reasons = [reasons[i] for i in sample_idx]
```

**Đặc điểm sơ bộ của văn bản `reason_text` (`n = 100`):**
- Không có giá trị NULL hoặc chuỗi rỗng trong mẫu (và toàn tập 5.845 bản ghi).
- Văn bản ngắn gọn, bán cấu trúc, có biến thể viết tắt tiếng Việt (`"ko"` thay `"không"`) và viết thường đầu câu (`"chật bụng, đổi size lớn hơn"`). Cần chuẩn hóa chữ thường và từ viết tắt trước khi huấn luyện/áp dụng bộ phân loại ở Q6.
- **Không tự động phân loại toàn bộ 5.845 dòng trong BG1.**

---

## 2. Thống kê Tần suất các Cụm Lý do trong Mẫu (`n = 100`)

Trong 100 bản ghi trích mẫu có **22 chuỗi văn bản nguyên bản khác nhau**:

| STT | Nội dung `reason_text` nguyên bản (`n = 100`) | Tần suất | Nhóm nhãn đề xuất sơ bộ |
|---:|---|---:|---|
| 1 | `Áo rộng quá so với bảng size.` | 12 | `L2_SIZE_LARGE` |
| 2 | `Size to, mặc bị thùng thình.` | 11 | `L2_SIZE_LARGE` |
| 3 | `Chất vải không giống mô tả.` | 8 | `L3_NOT_AS_DESCRIBED` |
| 4 | `chật bụng, đổi size lớn hơn` | 8 | `L1_SIZE_SMALL` |
| 5 | `Giặt lần đầu bị phai màu.` | 7 | `L4_QUALITY_DEFECT` |
| 6 | `Quần bị chật so với size thường mặc.` | 7 | `L1_SIZE_SMALL` |
| 7 | `Bó quá, không cài được nút.` | 6 | `L1_SIZE_SMALL` |
| 8 | `Size chật quá, bảng size không đúng.` | 6 | `L1_SIZE_SMALL` |
| 9 | `Giao sai màu.` | 5 | `L5_FULFILLMENT_ERROR` |
| 10 | `Nhận được sản phẩm khác với đơn đặt.` | 4 | `L5_FULFILLMENT_ERROR` |
| 11 | `Rộng vai, muốn đổi size nhỏ hơn.` | 3 | `L2_SIZE_LARGE` |
| 12 | `Đường may bị bung chỉ.` | 3 | `L4_QUALITY_DEFECT` |
| 13 | `Vải bị lỗi, có lỗ nhỏ.` | 3 | `L4_QUALITY_DEFECT` |
| 14 | `Form nhỏ, mặc size L mà như M.` | 3 | `L1_SIZE_SMALL` |
| 15 | `Sản phẩm nhìn không giống hình.` | 3 | `L3_NOT_AS_DESCRIBED` |
| 16 | `Màu thực tế khác ảnh trên web.` | 2 | `L3_NOT_AS_DESCRIBED` |
| 17 | `Chất vải ko giống mô tả.` | 2 | `L3_NOT_AS_DESCRIBED` |
| 18 | `Đặt nhầm, muốn trả lại.` | 2 | `L6_CUSTOMER_REMORSE` |
| 19 | `Không còn nhu cầu.` | 2 | `L6_CUSTOMER_REMORSE` |
| 20 | `Sản phẩm nhìn ko giống hình.` | 1 | `L3_NOT_AS_DESCRIBED` |
| 21 | `Giao thiếu một món.` | 1 | `L5_FULFILLMENT_ERROR` |
| 22 | `Mua dư, trả bớt.` | 1 | `L6_CUSTOMER_REMORSE` |
| | **Tổng cộng (Bằng chứng trên mẫu `n = 100`)** | **100** | |

---

## 3. Phân tích Chủ đề Thường gặp & Bộ Nhãn Đề xuất Ban đầu (7 Nhóm MECE)

*Lưu ý thống kê:* Tỷ lệ trong bảng dưới là **bằng chứng trực tiếp trên mẫu `n = 100`** (sai số chọn mẫu khoảng $\pm 10\%$ ở độ tin cậy 95%), chưa phải tỷ lệ chính thức của toàn bộ 5.845 dòng.

| Mã nhãn | Tên nhóm tiếng Việt | Định nghĩa & Phạm vi áp dụng | Bộ phận phụ trách cải tiến | Tần suất mẫu (`n=100`) |
|---|---|---|---|---:|
| `L1_SIZE_SMALL` | **Chật / Form nhỏ hơn kỳ vọng** | Chật bụng, quần chật, bó không cài được nút, form nhỏ hơn bảng size, cần đổi size lớn hơn | Đội Sản phẩm & Bảng size (Sizing/R&D) | 30 |
| `L2_SIZE_LARGE` | **Rộng / Form to hơn kỳ vọng** | Áo rộng so với bảng size, mặc thùng thình, rộng vai, cần đổi size nhỏ hơn | Đội Sản phẩm & Bảng size (Sizing/R&D) | 26 |
| `L3_NOT_AS_DESCRIBED` | **Không giống mô tả / Hình ảnh** | Chất vải cảm nhận khác mô tả, sản phẩm nhìn không giống ảnh, màu thực tế lệch ảnh web (không rách/lỗi kỹ thuật, giao đúng mã) | Đội Content, Studio & Merchandising | 16 |
| `L4_QUALITY_DEFECT` | **Lỗi chất lượng / Gia công** | Lỗi kỹ thuật vật lý: phai màu lần giặt đầu, bung chỉ, vải có lỗ nhỏ/lỗi dệt | Đội QC Nhà máy & Quản lý chất lượng | 13 |
| `L5_FULFILLMENT_ERROR` | **Lỗi kho vận / Giao sai – thiếu** | Giao sai màu, nhận sản phẩm khác đơn đặt, giao thiếu món | Đội Kho vận (Fulfillment) | 10 |
| `L6_CUSTOMER_REMORSE` | **Đổi ý / Đặt nhầm / Mua dư** | Khách tự đặt nhầm, không còn nhu cầu, mua dư trả bớt (không có lỗi sản phẩm/kho) | Đội CSKH & Chính sách khuyến mãi | 5 |
| `L7_OTHER_UNKNOWN` | **Khác / Giao trễ / Không đủ thông tin** | Nhóm dự phòng cho các chủ đề mới ngoài mẫu 100 dòng (ví dụ giao chậm, hư hại đóng gói, văn bản mơ hồ) | Rà soát thủ công | 0 *(dự phòng)* |

---

## 4. Các Trường hợp Ranh giới Dễ Nhầm lẫn (Annotation Edge Cases)

1. **`L5_FULFILLMENT_ERROR` vs. `L3_NOT_AS_DESCRIBED` (Màu sắc):** `"Giao sai màu"` (kho gửi nhầm mã màu $\rightarrow$ `L5`) vs. `"Màu thực tế khác ảnh trên web"` (đúng mã màu nhưng lệch ánh sáng ảnh chụp $\rightarrow$ `L3`).
2. **`L4_QUALITY_DEFECT` vs. `L3_NOT_AS_DESCRIBED` (Chất vải):** `"Vải bị lỗi, có lỗ nhỏ"` / `"Giặt lần đầu bị phai màu"` (khiếm khuyết vật lý/bền màu $\rightarrow$ `L4`) vs. `"Chất vải không giống mô tả"` (khác cảm nhận kỳ vọng, không hỏng $\rightarrow$ `L3`).
3. **`L1_SIZE_SMALL` / `L2_SIZE_LARGE` vs. `L3_NOT_AS_DESCRIBED` (Bảng size):** Câu có nhắc *"bảng size"* (`"Size chật quá, bảng size không đúng"`, `"Áo rộng quá so với bảng size"`) ưu tiên gán vào `L1`/`L2` vì bản chất nguyên nhân là không vừa kích cỡ.
4. **`L6_CUSTOMER_REMORSE` vs. `L5_FULFILLMENT_ERROR` (Nhầm lẫn):** `"Đặt nhầm"` (lỗi phía khách $\rightarrow$ `L6`) vs. `"Nhận được sản phẩm khác với đơn đặt"` (lỗi phía kho/giao hàng $\rightarrow$ `L5`).
5. **Văn bản đa nguyên nhân tiềm ẩn:** Nếu phát hiện câu ghép 2 lý do ngoài mẫu 100 dòng, áp dụng quy tắc ưu tiên nhãn chính (`L4` > `L5` > `L1/L2` > `L3` > `L6` > `L7`) và theo dõi cờ đa nhãn.

---

## 5. Quy trình Chuẩn bị Giai đoạn Q6 (Hiệu chỉnh v1.1)

1. **Xây dựng tập 300 nhãn chuẩn (Gold Standard):** Lấy mẫu phân tầng theo danh mục sản phẩm và thời gian; gán nhãn độc lập đôi theo bộ quy tắc 7 nhãn; đo độ đồng thuận **Cohen's Kappa** (ngưỡng chấp nhận $\kappa \ge 0,80$), hòa giải bất đồng để chốt tập chuẩn.
2. **Đánh giá mô hình phân loại:** Đo **Precision**, **Recall** từng lớp và lấy **Macro-F1** làm chỉ tiêu nghiệm thu chính:
   - **Ngưỡng bắt buộc theo yêu cầu đề bài:** **Macro-F1 $\ge 0,80$**.
   - **Mục tiêu chất lượng nội bộ nâng cao:** **Macro-F1 $\ge 0,85$** (và theo dõi F1 riêng cho từng lớp chính để không che lấp lỗi ở lớp hiếm như `L6`).
3. **Đo lường hậu phân loại (tránh lỗi `return_qty` & DiD):**
   - Do `returns.csv` **không có cột `return_qty`**, không dùng `refund_amount / unit_price` để quy đổi ra số chiếc trả lại (`KPI-08B` bị đánh dấu `BLOCKED`); Q6 sẽ đo quy mô nguyên nhân bằng **Số lượt trả (`return_id`)**, **Return Record Rate (proxy)**, **Order Return Rate (`KPI-08A`)** và **Refund Amount (`KPI-07`)**.
   - Khi đánh giá tác động bảng size `v2 (từ 15/03/2025)` bằng DiD, phải ghi rõ **giới hạn cỡ mẫu SKU** (chỉ 4 SKU Quần jean thuộc nhóm `v2`: `CM027–CM030` và 2 SKU đối chứng `v1`: `CM031–CM032`), nên kết quả chỉ mang tính bằng chứng định hướng cấp dòng sản phẩm chứ không khái quát hóa tuyệt đối.
