# PHÂN TÍCH SƠ BỘ MẪU LÝ DO TRẢ HÀNG (A5)
**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Giai đoạn:** BG1 – Lập kế hoạch phân tích  
**Nguồn dữ liệu:** `returns.csv` (chỉ đọc – không chỉnh sửa dữ liệu gốc; chỉ trích xuất duy nhất trường `reason_text`)  
**Cỡ mẫu:** `n = 100` bản ghi ngẫu nhiên không hoàn lại trên tổng số `5.845` bản ghi trong `returns.csv`  
**Random Seed tái lập:** `random.seed(42)` (Python standard library `random.sample(range(5845), 100)`)  

> **Tuân thủ nguyên tắc bảo mật & phạm vi BG1:**  
> - **Không tiết lộ PII:** Toàn bộ các mã định danh (`return_id`, `order_id`, `sku`, `customer_id`, ngày trả, số tiền hoàn) đều bị loại bỏ khi trích mẫu; chỉ sử dụng trường văn bản `reason_text` và chỉ số thứ tự dòng (`row_idx`, đếm từ 0 sau dòng tiêu đề) để đảm bảo khả năng kiểm toán và tái lập.  
> - **Không phân loại tự động toàn bộ dữ liệu:** Phân tích dưới đây chỉ dừng ở mẫu `n = 100` để khám phá chủ đề, đề xuất bộ nhãn sơ bộ và nhận diện các trường hợp dễ nhầm lẫn. Việc gán nhãn chuẩn 300 dòng (Gold Standard), đo Cohen's Kappa và phân loại toàn bộ 5.845 bản ghi sẽ chỉ triển khai sau khi BG1 được phê duyệt (ở giai đoạn Q6).  
> - **Bằng chứng (Evidence) vs. Suy luận (Inference):** Tần suất trong bảng dưới là *bằng chứng trực tiếp trên mẫu n = 100*, **không suy diễn trực tiếp thành tỷ trọng chính xác của toàn tổng thể 5.845 dòng** (sai số chọn mẫu ~±10% ở mức tin cậy 95%).

---

## 1. Quy trình Lấy mẫu Tái lập (Reproducible Sampling Protocol)

Đoạn mã Python chỉ đọc được sử dụng để trích xuất mẫu ngẫu nhiên:

```python
import csv, random
with open('returns.csv', 'r', encoding='utf-8-sig') as f:
    reasons = [row['reason_text'] for row in csv.DictReader(f)]
random.seed(42)
sample_idx = sorted(random.sample(range(len(reasons)), 100))
sample_reasons = [reasons[i] for i in sample_idx]
```

**Đặc điểm sơ bộ của văn bản `reason_text` trong mẫu (`n = 100`):**
- Không có giá trị trống (`null`/chuỗi rỗng = 0 trong mẫu và toàn tệp `returns.csv`).
- Văn bản ngắn gọn, mang tính chuẩn hóa bán cấu trúc, có xuất hiện viết tắt không dấu/từ viết tắt tiếng Việt (ví dụ: `"ko"` thay cho `"không"` trong `"Chất vải ko giống mô tả."`, `"Sản phẩm nhìn ko giống hình."`) và sự khác biệt viết hoa/viết thường (`"chật bụng, đổi size lớn hơn"`). Điều này cho thấy khi xây dựng bộ phân loại ở Q6 cần có bước chuẩn hóa văn bản (lowercase, chuẩn hóa từ viết tắt `"ko"` → `"không"`).

---

## 2. Thống kê Tần suất các Cụm Lý do trong Mẫu (`n = 100`)

Trong 100 bản ghi trích mẫu, xuất hiện **22 câu văn bản khác nhau** (gộp theo chuỗi nguyên bản, chưa chuẩn hóa viết hoa/từ viết tắt):

| STT | Nội dung `reason_text` nguyên bản (trong mẫu `n = 100`) | Tần suất (`n=100`) | Nhóm nhãn đề xuất sơ bộ |
|---:|---|---:|---|
| 1 | `Áo rộng quá so với bảng size.` | 12 | `SIZE_TOO_LARGE` |
| 2 | `Size to, mặc bị thùng thình.` | 11 | `SIZE_TOO_LARGE` |
| 3 | `Chất vải không giống mô tả.` | 8 | `NOT_AS_DESCRIBED` |
| 4 | `chật bụng, đổi size lớn hơn` | 8 | `SIZE_TOO_SMALL` |
| 5 | `Giặt lần đầu bị phai màu.` | 7 | `QUALITY_DEFECT` |
| 6 | `Quần bị chật so với size thường mặc.` | 7 | `SIZE_TOO_SMALL` |
| 7 | `Bó quá, không cài được nút.` | 6 | `SIZE_TOO_SMALL` |
| 8 | `Size chật quá, bảng size không đúng.` | 6 | `SIZE_TOO_SMALL` |
| 9 | `Giao sai màu.` | 5 | `FULFILLMENT_ERROR` |
| 10 | `Nhận được sản phẩm khác với đơn đặt.` | 4 | `FULFILLMENT_ERROR` |
| 11 | `Rộng vai, muốn đổi size nhỏ hơn.` | 3 | `SIZE_TOO_LARGE` |
| 12 | `Đường may bị bung chỉ.` | 3 | `QUALITY_DEFECT` |
| 13 | `Vải bị lỗi, có lỗ nhỏ.` | 3 | `QUALITY_DEFECT` |
| 14 | `Form nhỏ, mặc size L mà như M.` | 3 | `SIZE_TOO_SMALL` |
| 15 | `Sản phẩm nhìn không giống hình.` | 3 | `NOT_AS_DESCRIBED` |
| 16 | `Màu thực tế khác ảnh trên web.` | 2 | `NOT_AS_DESCRIBED` |
| 17 | `Chất vải ko giống mô tả.` | 2 | `NOT_AS_DESCRIBED` |
| 18 | `Đặt nhầm, muốn trả lại.` | 2 | `CUSTOMER_REMORSE` |
| 19 | `Không còn nhu cầu.` | 2 | `CUSTOMER_REMORSE` |
| 20 | `Sản phẩm nhìn ko giống hình.` | 1 | `NOT_AS_DESCRIBED` |
| 21 | `Giao thiếu một món.` | 1 | `FULFILLMENT_ERROR` |
| 22 | `Mua dư, trả bớt.` | 1 | `CUSTOMER_REMORSE` |
| | **Tổng cộng** | **100** | |

---

## 3. Phân tích các Chủ đề Thường gặp (Thematic Analysis)

Dựa trên bằng chứng từ mẫu `n = 100`, các lý do trả hàng tập trung thành **5 chủ đề lớn** (trong đó chủ đề kích cỡ tách thành 2 hướng trái ngược có hàm ý hành động hoàn toàn khác nhau cho đội Sản phẩm):

1. **Vấn đề kích cỡ & phom dáng (56/100 dòng trong mẫu – nhóm áp đảo nhất):**
   - **Quá chật / Form nhỏ (30/100):** Khách hàng phản ánh chật bụng, quần bị chật, bó không cài được nút, bảng size không đúng hoặc form nhỏ hơn chuẩn (`"size L mà như M"`). Lưu ý: các câu đề cập rõ *"Quần bị chật"*, *"chật bụng"*, *"không cài được nút"* là tín hiệu gợi mở rất mạnh để Q6 kiểm tra sâu theo nhóm sản phẩm (đặc biệt **Quần jean** và bản cập nhật `size_chart_version = v2 (từ 15/03/2025)` trong `products.csv`).
   - **Quá rộng / Form to (26/100):** Khách hàng phản ánh áo rộng quá so với bảng size, mặc bị thùng thình, rộng vai. Tách riêng *chật* và *rộng* giúp tránh việc hiệu chỉnh bảng size sai hướng.
2. **Sản phẩm không giống mô tả / hình ảnh trên web (16/100):** Bao gồm chất vải không đúng như mô tả (`10/100`, gộp cả biến thể viết tắt `"ko"`), sản phẩm nhìn không giống hình (`4/100`), và màu thực tế lệch so với ảnh chụp web (`2/100`). Đây là vấn đề thuộc về **Nội dung sản phẩm / Hình ảnh / Studio & PDP (Product Detail Page)**, không phải lỗi gia công.
3. **Lỗi chất lượng vải & gia công sản xuất (13/100):** Gồm phai màu khi giặt lần đầu (`7/100`), đường may bung chỉ (`3/100`), vải bị lỗi có lỗ nhỏ (`3/100`). Đây là vấn đề thuộc về **QC nhà máy / Chuỗi cung ứng**.
4. **Lỗi vận hành kho & giao hàng (10/100):** Giao sai màu (`5/100`), giao nhầm sản phẩm khác đơn đặt (`4/100`), giao thiếu món (`1/100`). Đây là lỗi thuộc về **Fulfillment / Đóng gói kho vận**.
5. **Nguyên nhân chủ quan từ khách hàng (5/100):** Đặt nhầm (`2/100`), không còn nhu cầu (`2/100`), mua dư trả bớt (`1/100` — có thể liên quan đến hành vi mua thêm để đạt ngưỡng miễn phí vận chuyển 299.000đ hoặc săn sale, cần đối chiếu ở Q6 & Q7).

---

## 4. Đề xuất Bộ Nhãn Ban đầu (7 Nhóm – Đạt chuẩn tối thiểu ≥ 6 Nhóm)

Để phục vụ trực tiếp việc quy trách nhiệm hành động (Sản phẩm/Bảng size vs. Nội dung PDP vs. QC Nhà máy vs. Kho vận vs. Chính sách khách hàng), đề xuất bộ phân loại **7 nhóm loại trừ lẫn nhau (MECE – Mutually Exclusive, Collectively Exhaustive)**:

| Mã nhãn | Tên nhóm tiếng Việt | Định nghĩa & Phạm vi áp dụng | Chủ sở hữu nghiệp vụ (Action Owner) | Tần suất sơ bộ trong mẫu (`n=100`) |
|---|---|---|---|---:|
| `L1_SIZE_SMALL` | **Chật / Form nhỏ hơn kỳ vọng** | Khách phản ánh quần/áo bị chật, bó, không cài được nút, form nhỏ hơn size chuẩn, cần đổi size lớn hơn | Đội Sản phẩm & Bảng size (Sizing/R&D) | 30 |
| `L2_SIZE_LARGE` | **Rộng / Form to hơn kỳ vọng** | Khách phản ánh áo/quần quá rộng, thùng thình, rộng vai/dài quá, cần đổi size nhỏ hơn | Đội Sản phẩm & Bảng size (Sizing/R&D) | 26 |
| `L3_NOT_AS_DESCRIBED` | **Không giống mô tả / Hình ảnh** | Chất liệu cảm nhận khác mô tả, kiểu dáng hoặc màu sắc thực tế lệch ảnh trên web (nhưng sản phẩm không bị rách/hỏng và giao đúng SKU) | Đội Content, Studio & E-commerce Merchandising | 16 |
| `L4_QUALITY_DEFECT` | **Lỗi chất lượng / Gia công** | Lỗi kỹ thuật vật lý của sản phẩm: bung chỉ, rách/lỗ nhỏ, lỗi vải, phai màu ngay lần giặt đầu, hỏng khóa/nút | Đội QC Nhà máy & Quản lý chất lượng | 13 |
| `L5_FULFILLMENT_ERROR` | **Lỗi kho vận / Giao sai – thiếu** | Kho đóng nhầm màu, nhầm sản phẩm/SKU khác đơn đặt, giao thiếu số lượng | Đội Vận hành Kho (Fulfillment/Warehouse) | 10 |
| `L6_CUSTOMER_REMORSE` | **Đổi ý / Đặt nhầm / Mua dư** | Khách tự đặt nhầm, không còn nhu cầu, mua dư trả bớt (không có lỗi từ sản phẩm hay vận hành) | Đội CSKH, Chính sách đổi trả & Khuyến mãi | 5 |
| `L7_OTHER_UNKNOWN` | **Khác / Giao hàng trễ / Không đủ thông tin** | Dự phòng cho các lý do ngoài 6 nhóm trên có thể xuất hiện ở phần còn lại của tập 5.845 dòng (ví dụ: giao hàng chậm, bao bì móp, văn bản mơ hồ/quá ngắn không thể quy loại) | Cần rà soát thủ công | 0 *(dự phòng)* |

---

## 5. Các Trường hợp Ranh giới Dễ Nhầm lẫn (Ambiguous / Edge Cases)

Khi xây dựng tài liệu hướng dẫn gán nhãn (Annotation Guideline) cho 300 mẫu chuẩn ở Q6, cần quy định quy tắc ưu tiên rõ ràng cho **5 cặp ranh giới dễ nhầm lẫn sau**:

1. **`L5_FULFILLMENT_ERROR` vs. `L3_NOT_AS_DESCRIBED` (Màu sắc):**
   - *Ví dụ dễ nhầm:* `"Giao sai màu."` (đặt màu Đen nhưng kho gửi màu Xanh → lỗi kho vận `L5`) vs. `"Màu thực tế khác ảnh trên web."` (đúng mã màu đã đặt nhưng ánh sáng chụp ảnh làm sai lệch tông màu → lỗi hiển thị `L3`).
   - *Quy tắc phân định:* Có từ khóa chỉ hành động giao nhầm (*"giao sai"*, *"nhầm màu"*, *"khác đơn đặt"*) → `L5`; phản ánh độ chênh giữa ảnh web và thực tế → `L3`.

2. **`L4_QUALITY_DEFECT` vs. `L3_NOT_AS_DESCRIBED` (Chất vải):**
   - *Ví dụ dễ nhầm:* `"Vải bị lỗi, có lỗ nhỏ."` hoặc `"Giặt lần đầu bị phai màu."` (hư hại/lỗi kỹ thuật vật lý → `L4`) vs. `"Chất vải không giống mô tả."` (vải không hỏng nhưng mỏng/nóng/cứng hơn kỳ vọng từ mô tả → `L3`).
   - *Quy tắc phân định:* Có khiếm khuyết vật lý hoặc suy giảm chất lượng rõ rệt (rách, lỗ, bung chỉ, xù lông, phai màu) → ưu tiên `L4`; chỉ khác kỳ vọng/mô tả mà không hỏng → `L3`.

3. **`L1_SIZE_SMALL` / `L2_SIZE_LARGE` vs. `L3_NOT_AS_DESCRIBED` (Bảng size không đúng):**
   - *Ví dụ dễ nhầm:* `"Size chật quá, bảng size không đúng."` hoặc `"Áo rộng quá so với bảng size."` vừa đề cập kích cỡ vừa nhắc *"bảng size"* (mô tả trên web).
   - *Quy tắc phân định:* Mọi lý do xuất phát từ việc **không vừa kích cỡ/phom dáng** đều gán vào `L1_SIZE_SMALL` hoặc `L2_SIZE_LARGE` (tách hướng chật/rộng), tránh pha loãng tỷ lệ lỗi size sang `L3`.

4. **`L6_CUSTOMER_REMORSE` vs. `L5_FULFILLMENT_ERROR` (Nhầm sản phẩm/size):**
   - *Ví dụ dễ nhầm:* `"Đặt nhầm, muốn trả lại."` (khách tự đặt nhầm → `L6`) vs. `"Nhận được sản phẩm khác với đơn đặt."` (kho giao nhầm → `L5`).
   - *Quy tắc phân định:* Xác định chủ thể gây nhầm lẫn: lỗi phía khách đặt → `L6`; lỗi phía người giao/kho → `L5`.

5. **Trường hợp đa nguyên nhân (Multi-label text) tiềm ẩn ngoài mẫu 100 dòng:**
   - Trong phần còn lại của 5.845 dòng có thể tồn tại câu ghép hai lý do (ví dụ: *"Áo hơi chật với đường may bung chỉ"*).
   - *Quy tắc phân định cho Q6:* Xây dựng thứ tự ưu tiên nhãn chính (Primary Label Priority: `L4_QUALITY_DEFECT` > `L5_FULFILLMENT_ERROR` > `L1/L2_SIZE` > `L3_NOT_AS_DESCRIBED` > `L6_CUSTOMER_REMORSE` > `L7_OTHER_UNKNOWN`), đồng thời ghi nhận cờ phụ nếu tỷ lệ câu đa nguyên nhân trong mẫu 300 dòng vượt 5%.

---

## 6. Bước Tiếp theo cho Giai đoạn Q6 (Sau khi BG1 được phê duyệt)

1. Kiểm tra tính bao phủ của toàn bộ câu chữ duy nhất (vocabulary coverage) trong `returns.csv` sau bước chuẩn hóa văn bản, cập nhật `L7_OTHER_UNKNOWN` nếu phát sinh chủ đề mới (như giao hàng trễ/hư hỏng khi vận chuyển).
2. Lấy mẫu phân tầng (stratified sampling theo danh mục sản phẩm và thời gian) **300 bản ghi chuẩn (Gold Standard)**, gán nhãn độc lập bởi 2 người/bộ quy tắc độc lập, tính **Cohen's Kappa** (ngưỡng chấp nhận $\kappa \ge 0,80$), hòa giải các ca bất đồng để chốt tập chuẩn.
3. Đánh giá mô hình/bộ quy tắc phân loại bằng **Precision, Recall và Macro/Weighted F1** trên tập kiểm thử (ngưỡng chấp nhận $F_1 \ge 0,85$ cho 6 nhóm chính) trước khi áp dụng cho toàn bộ 5.845 dòng.
