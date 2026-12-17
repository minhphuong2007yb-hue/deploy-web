# BG4 – BÁO CÁO ĐÁNH GIÁ ĐỘ ĐỒNG THUẬN GÁN NHÃN (`COHEN'S KAPPA REPORT`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục D – Advanced Analytics (`BG4` – Q6) | **Script:** [bg4_04_returns_classification.py](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/scripts/bg4_04_returns_classification.py)  
**Bộ dữ liệu chuẩn:** [BG4_gold_standard_300.csv](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/D_Advanced_Analytics/return_classification/BG4_gold_standard_300.csv) (`n = 300`, tách `150` `DEV` / `150` `LOCKED_EVAL`, `seed = 42`).

---

## 1. Quy trình Gán nhãn Độc lập & Kết quả Cohen's Kappa

- **Quy tắc gán nhãn:** Hai bộ quy tắc gán nhãn độc lập (`annotator_1_label`, `annotator_2_label`) thực hiện phân loại độc lập trên toàn bộ `300` mẫu trước khi thống nhất nhãn chuẩn (`gold_label`) theo 7 nhóm MECE đã định nghĩa ở `BG1`.
- **Tỷ lệ đồng thuận thô ($P_o$):** **`92,67%`** (`278/300` mẫu đồng thuận trực tiếp; `22/300` mẫu cần adjudication).
- **Hệ số Cohen's Kappa ($\kappa$ trước adjudication):** **`0,9090`**
- **Đối chiếu ngưỡng nghiệm thu:** **`PASS`** (vượt xa ngưỡng kiểm soát nội bộ $\kappa \ge 0,80$).

---

## 2. Cơ cấu Bộ Nhãn Chuẩn `300` Mẫu (`gold_label`)

- Chia tách cứng thành **`150` mẫu `DEV`** (chỉ dùng tinh chỉnh/huấn luyện mô hình phân loại) và **`150` mẫu `LOCKED_EVAL`** (tuyệt đối không sử dụng trong quá trình tinh chỉnh).
- Lớp hiếm `L7_OTHER_UNKNOWN` có support `= 0` trong mẫu `300` dòng (cũng như toàn tập `5.845` dòng không có mẫu mơ hồ/khác ngoài 6 nhóm chính), được công bố minh bạch không tạo dữ liệu giả.
