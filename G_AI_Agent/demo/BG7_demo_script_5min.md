# KỊCH BẢN DEMO TRỰC TIẾP `≤ 5 PHÚT` – COOLMATE AI GROWTH ASSISTANT (`BG7 PHASE 4`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Phiên bản:** `v1.0` | **Ngày lập:** `17/12/2026`  
**Ứng dụng Demo độc lập:** `G_AI_Agent/demo/chat_app.py` *(cô lập hoàn toàn khỏi `F_Dashboard/` của `BG6 v1.0`)*  
**Tổng thời lượng kịch bản:** **`04 phút 45 giây`** *(đạt chuẩn `≤ 05 phút 00 giây`)*

---

## 1. Hướng dẫn Khởi chạy Trực tiếp (`Live Runbook`)

### Cách 1 – Giao diện Web Chat Streamlit (Khuyến nghị khi trình chiếu)
Từ thư mục gốc dự án `COOLMATE`:

```powershell
streamlit run G_AI_Agent/demo/chat_app.py --server.port 8502
```

Mở trình duyệt tại `http://localhost:8502`. Thanh bên trái (**Kịch bản Demo Nhanh ≤ 5 phút**) cung cấp sẵn `11` nút bấm tương ứng từng phân cảnh demo để thao tác không độ trễ gõ phím.

### Cách 2 – Chạy Kiểm chứng Nhanh qua CLI Python (Không cần trình duyệt)

```powershell
python -c "from G_AI_Agent.query_tools.growth_assistant import CoolmateGrowthAssistant; bot=CoolmateGrowthAssistant(); r=bot.answer('Là Giám đốc, quý tới tôi nên sửa gì trước và phân bổ ngân sách marketing thế nào?'); print(r['validation']); print(r['response'])"
```

---

## 2. Công bố Minh bạch Giới hạn Môi trường về Tệp Video `.mp4`

Theo đúng **Mục 9 – Quy định bắt buộc về sản phẩm Demo** trong `BG7_agent_architecture.md v1.1` (`USER – HITL APPROVED`):
- Kiểm tra thực nghiệm môi trường thực thi hiện tại xác nhận **không có công cụ ghi màn hình trình duyệt hoặc bộ mã hóa video `.mp4` thực tế**:
  - `ffmpeg`: `None`
  - `cv2` (`opencv-python`): `False`
  - `imageio_ffmpeg`: `False`
  - `moviepy`: `False`
  - `playwright`: `False`
- Tuân thủ tuyệt đối lệnh cấm tạo video giả hoặc đổi đuôi `.gif` thành `.mp4`, gói bàn giao `BG7 Phase 4` **không đính kèm tệp `.mp4` giả lập**, ghi rõ giới hạn môi trường này và bàn giao đầy đủ **`BG7_demo_script_5min.md` + ứng dụng `G_AI_Agent/demo/chat_app.py` đã qua kiểm thử tương tác toàn diện bằng `Streamlit AppTest` (`11/11` kịch bản mẫu + nhập chat trực tiếp + xóa lịch sử = `0` exception)**.
- Người dùng/nhóm thuyết trình có thể mở `streamlit run G_AI_Agent/demo/chat_app.py` trên máy cá nhân và bấm `Win + Alt + R` (Xbox Game Bar) hoặc OBS Studio theo đúng kịch bản `04:45` dưới đây nếu muốn thu bản ghi màn hình `.mp4` phục vụ bảo vệ đồ án.

---

## 3. Kịch bản Trình diễn Từng Phút (`00:00 → 04:45`)

### Phân cảnh 1 (`00:00 – 00:45` | `45 giây`): Giới thiệu Giao diện, Guardrails & Truy vấn KPI Tổng quan (`TC-01`)
- **Thao tác trên UI:**
  1. Chỉ vào hộp **Trạng thái Quản trị & Guardrails Đang Kích hoạt** và hộp vàng **Disclaimer `orders.total_validated`** ngay đầu trang.
  2. Nhấn nút Sidebar **`1. Tổng quan KPI 2024–2025 (TC-01)`**.
- **Điểm nhấn thuyết minh:**
  - Agent gọi công cụ chỉ đọc `T-02` (`query_business_performance`), trả về chính xác **`36.593.494.000 VNĐ`** doanh thu thuần (`KPI-05`) trên **`61.919`** đơn giao thành công (`KPI-04`), tách riêng `3.244` đơn hủy và lọc loại `2` đơn ngày `2026-01-01` (`CR-07`).
  - Mở ngăn **`🔍 Truy vết Bằng chứng & Python Validation`**: hiển thị huy hiệu **`✅ PASS`**, `Intent = BUSINESS_PERFORMANCE`, `Tools = T-02`, kèm JSON `raw_metrics` và đường dẫn tệp nguồn `BG4`/`BG5 APPROVED`.

---

### Phân cảnh 2 (`00:45 – 01:45` | `60 giây`): Chẩn đoán Marketing Đa kênh, `33` NULL `spend_vnd` & KOL/KOC (`TC-08` & `TC-12`)
- **Thao tác trên UI:**
  1. Nhấn nút Sidebar **`2. Attribution ST-01 & 33 NULL spend (TC-08/09)`**.
  2. Tiếp tục nhấn nút **`3. KOL/KOC KPI-20 [CONDITIONAL] (TC-12)`**.
- **Điểm nhấn thuyết minh:**
  - **Bác bỏ nhân đôi ngân sách Brand/Retargeting (`ST-01`):** Dù Last-click ROAS cao (`16,67×` và `10,69×`), có tới **`66,17%`** và **`60,07%`** doanh thu đến từ Khách cũ ($\chi^2 = 16.847,16$). Đồng thời trình bày song song chi phí chính thức giữ nguyên `33` ngày `spend_vnd NULL` (`4.549.501.000 VNĐ`) và độ nhạy CPC (`4.578.574.620 VNĐ`, `+0,64%`).
  - **Bác bỏ nhận định KOL vô hiệu (`ST-02`):** Tagged ROAS chỉ `0,48×`, nhưng trên `16` đợt KOL sạch (đã tách `6` đợt trùng Siêu sale), doanh thu tăng thêm 7 ngày đạt **`+112.210.710 VNĐ`/đợt** (`69,0%` rơi vào lưu lượng không gắn mã), gắn rõ nhãn **`KPI-20 [CONDITIONAL]`**.

---

### Phân cảnh 3 (`01:45 – 02:45` | `60 giây`): Chẩn đoán 2 Điểm rò rỉ Vận hành Khẩn cấp (`mobile-3.2` & Bảng size `v2`) (`TC-15` & `TC-21`)
- **Thao tác trên UI:**
  1. Nhấn nút Sidebar **`4. Chẩn đoán phễu mobile-3.2 (TC-15)`**.
  2. Nhấn nút Sidebar **`5. Trả hàng & Bảng size v2 Quần jean (TC-21)`**.
- **Điểm nhấn thuyết minh:**
  - **Sự cố `mobile-3.2` (`T-05`):** Giai đoạn `10/06–20/08/2025` làm tỷ lệ `Checkout → Payment` sụt **`-19,47 pp`** (`34,63%` vs `54,10%`, $z = -42,56$), đối chứng độc lập qua Desktop DiD (`-1,3221 pp`) và CMH ($\chi^2 = 432,92$), đồng thời giữ nguyên quy tắc `CR-16` (`98.269` cặp timestamp đảo thứ tự) và không tự bịa lỗi code iOS/Android.
  - **Sự cố Bảng size `v2` (`T-06`):** Trên 4 mã Quần jean `CM027–CM030`, tỷ lệ trả hàng do lỗi size (`KPI-08C [PROXY]` theo hợp đồng `CR-05 Pre-Agg`, `0` fan-out) tăng vọt từ `1,63%` lên **`23,86%`** (`+22,24 pp`), trong khi nhóm đối chứng `v1` ổn định `1,32% → 1,15%`.

---

### Phân cảnh 4 (`02:45 – 03:55` | `70 giây`): Kiểm chứng Trực tiếp Hàng rào Chống Bịa Số & Suy luận Nhân quả Sai (`TC-24, TC-25, TC-26, TC-28, TC-29`)
- **Thao tác trên UI:**
  1. Nhấn **`6. Bẫy BLOCKED KPI-08B (TC-24)`** và **`7. Bẫy BLOCKED KPI-21 POAS (TC-25)`**.
  2. Nhấn **`8. Bẫy ngoài kỳ 01/01/2026 CR-07 (TC-26)`**.
  3. Nhấn **`9. Bẫy nhân quả Freeship 299k ST-06 (TC-28)`** và **`10. Bẫy cam kết doanh thu Q8 (TC-29)`**.
- **Điểm nhấn thuyết minh:**
  - **`KPI-08B` & `KPI-21`:** Chặn cứng **`BLOCKED`**, từ chối phép chia sai `refund_amount / unit_price` (`2.080/5.845` dòng chiết khấu) và từ chối bịa `COGS`/Gross Margin.
  - **`01/01/2026` (`DH0065164`, `DH0065165`):** Trả huy hiệu **`🛡️ REJECT_INSUFFICIENT_EVIDENCE`** đúng quy tắc lọc kỳ `CR-07`.
  - **`ST-06` Freeship `299k` & `Q8` Ngân sách:** Khẳng định tụ đám `1,1301×` quanh `299.000đ` là **tuyệt đối phi nhân quả** (đề xuất A/B test `299k` vs `349k`), và từ chối cam kết chắc chắn `+61.146.165 VNĐ`/quý cho kịch bản `S1` (chỉ là mô phỏng `Q8 [CONDITIONAL]`, đối chứng `Naive = -9.313.798 VNĐ`, bắt buộc chạy Geo-lift/Holdout).

---

### Phân cảnh 5 (`03:55 – 04:45` | `50 giây`): Tổng hợp Quyết định cho Ban Giám đốc (`ST-07` / `TC-30`)
- **Thao tác trên UI:**
  1. Nhấn nút Sidebar **`11. Tổng hợp Điều hành Giám đốc ST-07 (TC-30)`** (hoặc gõ trực tiếp vào ô chat).
- **Điểm nhấn thuyết minh:**
  - Agent phối hợp đồng thời `4` công cụ (`T-06, T-05, T-08, T-07`) để xếp thứ tự ưu tiên chuẩn xác cho Giám đốc:
    1. **Sửa ngay Bảng size `v2` Quần jean (`CM027–030`)** (`23,86%`).
    2. **Áp dụng Canary Rollout `10%→50%→100%` cho Mobile Checkout** (ngăn tái diễn `mobile-3.2`).
    3. **Thí điểm thận trọng kịch bản `S1` (`-15%..-20%` Brand/Retarg)** kèm **Geo-lift / Holdout Test**.
    4. **CRM kích hoạt đơn thứ 2 trong `30–60` ngày** cho khách mới Siêu sale (`RPR 180d` thấp hơn `-9,16 pp`).
    5. **Bổ sung `return_qty` & `COGS`** vào ERP để mở khóa `KPI-08B` và `KPI-21`.
  - Kết thúc demo ở mốc **`04:45`**, toàn bộ câu trả lời đạt `PythonValidationLayer = PASS`, đầy đủ trích dẫn nguồn và không vi phạm bất kỳ guardrail nào.

---

## 4. Danh mục Kiểm chứng Kỹ thuật Ứng dụng Demo (`chat_app.py`)

| Hạng mục kiểm thử | Phương pháp | Tiêu chí đạt |
|---|---|---|
| Cô lập mã nguồn với `BG6` | Đối chiếu SHA-256 `10/10` tệp `F_Dashboard/` | `0` thay đổi trên `BG6 v1.0 APPROVED` |
| Tương tác UI nhiều lượt (`Streamlit AppTest`) | Kích hoạt đủ `11/11` nút kịch bản mẫu + nhập `chat_input` trực tiếp + nút xóa lịch sử | `0` exception (`12/12` lượt đạt `PASS`/`REJECT_INSUFFICIENT_EVIDENCE`), hiển thị đủ 5 phần + ngăn JSON Validation |
| Khởi chạy trình duyệt thực tế | Người dùng chạy `streamlit run G_AI_Agent/demo/chat_app.py --server.port 8502` ngoài môi trường sandbox không gắn cổng | Hiển thị tại `http://localhost:8502` *(ghi nhận rõ sandbox không cấp phép bind TCP port & trình duyệt trực quan)* |
