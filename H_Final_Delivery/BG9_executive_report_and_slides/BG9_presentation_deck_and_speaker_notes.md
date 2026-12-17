# BỘ SLIDE THUYẾT TRÌNH 15 PHÚT & LỜI DẪN CHI TIẾT (`BG9 – D9-02 v1.0`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Hạng mục:** Hạng mục H – Final Delivery (`BG9 – Phase 2: 15-Minute Presentation Deck`)  
**Tệp trình chiếu PowerPoint:** `H_Final_Delivery/BG9_executive_report_and_slides/BG9_executive_presentation_15min.pptx` (`13` slides, `16:9`)  
**Tổng thời lượng thuyết trình:** **`15 phút 00 giây` (`900 giây`)**  
**Cơ sở dữ liệu:** `100%` kế thừa từ `BG1–BG8 APPROVED` & `BG9_executive_summary_report.md` (`APPROVED`) — không tính lại KPI.

---

## 1. Kiểm kê Thực tế Biểu đồ PNG Từ `BG4`, `BG5`, `BG6`

> **Kết quả kiểm kê thực tế:** Có đúng **`9/9` tệp PNG** tồn tại trong `D_Advanced_Analytics/` (`6` tệp) và `E_Business_Diagnostics/` (`3` tệp); `F_Dashboard/` (`BG6`) không chứa tệp PNG tĩnh vì là ứng dụng web tương tác `Streamlit + Plotly`. Toàn bộ `9/9` biểu đồ PNG đã duyệt đều được nhúng trực tiếp vào các slide tương ứng (`S03–S09`).

| STT | Tên tệp PNG thực tế | Nguồn BG | Đường dẫn thực tế | Kích thước | Nội dung biểu đồ | Slide sử dụng |
|---:|---|---|---|---|---|---|
| 1 | `bg5_q1_monthly_trend.png` | `BG5` | `E_Business_Diagnostics/charts/bg5_q1_monthly_trend.png` | `1650×675` (`85.577` B) | Xu hướng doanh thu thuần & hoàn tiền theo tháng `2024–2025` | **`S03`** |
| 2 | `bg4_returns_7_groups.png` | `BG4` | `D_Advanced_Analytics/return_classification/charts/bg4_returns_7_groups.png` | `1500×750` (`43.445` B) | Phân bố `7` nhóm lý do trả hàng MECE (`5.845` bản ghi) | **`S04`** |
| 3 | `bg4_size_chart_did.png` | `BG4` | `D_Advanced_Analytics/return_classification/charts/bg4_size_chart_did.png` | `1200×750` (`43.402` B) | DiD Bảng size `v2` (`CM027–030`) vs `v1` (`CM031–032`) trước/sau `15/03/2025` | **`S04`** |
| 4 | `bg4_funnel_site_version.png` | `BG4` | `D_Advanced_Analytics/funnel/charts/bg4_funnel_site_version.png` | `1500×750` (`45.825` B) | Chuyển đổi phễu theo `device × site_version` (`mobile-3.0..3.3` & Desktop) | **`S05`** |
| 5 | `bg4_attr_channel_comparison.png` | `BG4` | `D_Advanced_Analytics/attribution/charts/bg4_attr_channel_comparison.png` | `1500×900` (`60.677` B) | So sánh doanh thu & ROAS theo `3` mô hình Attribution (`30` ngày) | **`S06`** |
| 6 | `bg4_attr_new_vs_returning.png` | `BG4` | `D_Advanced_Analytics/attribution/charts/bg4_attr_new_vs_returning.png` | `1500×900` (`57.117` B) | Tỷ trọng Khách mới vs Khách cũ theo kênh & New Customer CAC | **`S06`** |
| 7 | `bg4_kol_lag_profile.png` | `BG4` | `D_Advanced_Analytics/kol_koc/charts/bg4_kol_lag_profile.png` | `1500×750` (`110.233` B) | Hồ sơ độ trễ `7` ngày & hiệu ứng lan tỏa không gắn mã của `16` KOL sạch | **`S07`** |
| 8 | `bg5_q7_freeship_bunching.png` | `BG5` | `E_Business_Diagnostics/charts/bg5_q7_freeship_bunching.png` | `1500×675` (`41.733` B) | Phân phối giá trị đơn quanh ngưỡng Freeship `299.000 VNĐ` | **`S08`** |
| 9 | `bg5_q8_budget_scenarios.png` | `BG5` | `E_Business_Diagnostics/charts/bg5_q8_budget_scenarios.png` | `1425×675` (`47.891` B) | Mô phỏng Q8 `4` kịch bản `S0–S3` đối chứng 2 chế độ hiệu chỉnh | **`S09`** |

---

## 2. Bảng Phân bổ Thời lượng `13` Slides (Tổng `900 giây = 15:00`)

| Slide | Tiêu đề | Thời lượng | Mốc tích lũy | Hình ảnh / Thành phần trực quan chính |
|---|---|---:|---:|---|
| **S01** | Bìa & Phạm vi Dự án (`ST-07`) | `00:45` (`45s`) | `00:45` | `3` khối kiến trúc + Hộp nguyên tắc minh bạch |
| **S02** | Tóm tắt Điều hành (`Executive Summary`) | `01:15` (`75s`) | `02:00` | `4` KPI Cards + Bảng Thứ tự ưu tiên `1 → 5` |
| **S03** | Nền tảng Dữ liệu & Kiểm định `ST-01..ST-06` | `01:15` (`75s`) | `03:15` | Bảng Đèn giao thông `Q3` + `bg5_q1_monthly_trend.png` |
| **S04** | Rò rỉ #1 (`Q6`): Lỗi Size & Bảng Size `v2` | `01:30` (`90s`) | `04:45` | `bg4_returns_7_groups.png` + `bg4_size_chart_did.png` |
| **S05** | Rò rỉ #2 (`Q5`): Sự cố `mobile-3.2` | `01:15` (`75s`) | `06:00` | `bg4_funnel_site_version.png` + Cards `3.2` vs `3.3` |
| **S06** | Marketing Đa kênh (`Q2`): Bẫy Last-click & `33` NULL | `01:20` (`80s`) | `07:20` | `bg4_attr_channel_comparison.png` + `bg4_attr_new_vs_returning.png` |
| **S07** | KOL/KOC (`Q4` – `KPI-20 [CONDITIONAL]`) | `01:05` (`65s`) | `08:25` | `bg4_kol_lag_profile.png` + Cards `0,48×` vs `+112,21M` |
| **S08** | Cohort Khách mới (`ST-05`) & Freeship `299k` (`ST-06`) | `01:10` (`70s`) | `09:35` | `bg5_q7_freeship_bunching.png` + Bảng Cohort `180d` & KM |
| **S09** | Mô phỏng Ngân sách `Q8 [CONDITIONAL]` | `01:10` (`70s`) | `10:45` | `bg5_q8_budget_scenarios.png` + Bảng `S0..S3` `Inc-Adj` vs `Naive` |
| **S10** | Giải pháp Công nghệ: Dashboard `BG6` & AI Agent `BG7` | `01:10` (`70s`) | `11:55` | `2` khối sản phẩm + Bảng `Run 1 (9/30) → Run 2 (30/30)` |
| **S11** | `4` Quy trình Vận hành & Mô phỏng `BG8` | `01:00` (`60s`) | `12:55` | `4` thẻ `PF-01..PF-04` + Bảng `SIM-01..SIM-03` (`As-Is`/`To-Be`) |
| **S12** | Giới hạn Dữ liệu, Caveat & Điều kiện Áp dụng | `00:55` (`55s`) | `13:50` | Bảng tổng hợp `BLOCKED` / `PROXY` / `CONDITIONAL` / `GAPs` |
| **S13** | Lộ trình `5` Hành động & Quyết định Xin Phê duyệt | `01:10` (`70s`) | **`15:00`** | Bảng `ACT-01..ACT-05` + `4` quyết định trình Ban Giám đốc |

---

## 3. Lời Thuyết trình Chi tiết & Câu Chuyển tiếp (`S01` đến `S13`)

### Slide 1 (`00:00 – 00:45` | `45 giây`) – Mở đầu & Phạm vi
- **Thông điệp chính:** Trả lời trực diện câu hỏi `ST-07` của Ban Giám đốc trên nền tảng `4,52` triệu bản ghi sạch kỳ `2024–2025`.
- **Lời thuyết trình:** Kính chào Ban Giám đốc và Hội đồng nghiệm thu. Trong đúng 15 phút tới, tôi xin trình bày kết quả toàn diện của dự án Coolmate Analytics Agent trên dữ liệu từ tháng 01/2024 đến tháng 12/2025. Dự án đi trọn từ nền tảng làm sạch dữ liệu có kiểm toán, chẩn đoán thống kê 8 bài toán kinh doanh, đến việc bàn giao Dashboard 3 trang, Trợ lý AI chỉ đọc và 4 quy trình vận hành chuẩn để trả lời thẳng câu hỏi cốt lõi của Giám đốc: Quý tới cần sửa gì trước và phân bổ ngân sách marketing thế nào. Xin lưu ý xuyên suốt bài trình bày, mọi chỉ số doanh thu đều tính trên `orders.total_validated` chờ đối soát thực thu, và các chỉ số thiếu dữ liệu gốc như lợi nhuận POAS hay tỷ lệ trả theo chiếc đều được khóa minh bạch.
- **Chuyển tiếp:** Trước hết, mời Ban Giám đốc nhìn vào bức tranh tổng quan và kết luận điều hành quan trọng nhất ở Slide 2.

### Slide 2 (`00:45 – 02:00` | `75 giây`) – Tóm tắt Điều hành (`Executive Summary`)
- **Thông điệp chính:** Sửa 2 điểm rò rỉ vận hành (Bảng size `v2` & Mobile Checkout) **TRƯỚC** khi thí điểm tái phân bổ ngân sách `S1`.
- **Lời thuyết trình:** Trong giai đoạn 2024–2025, Coolmate đạt 36,59 tỷ đồng doanh thu thuần trên 61.919 đơn giao thành công, tăng trưởng +56,52% trong năm 2025. Tuy nhiên, giá trị hoàn tiền lại tăng +115,30%, tức nhanh gấp đôi tốc độ tăng doanh thu. Phân tích định lượng chỉ ra hai lỗ hổng vận hành nghiêm trọng: thứ nhất là bảng size v2 trên quần jean làm tỷ lệ bản ghi trả hàng do size vọt lên 23,86%, và thứ hai là bản cập nhật mobile-3.2 làm rơi -19,47 điểm phần trăm tỷ lệ hoàn tất thanh toán. Vì vậy, thứ tự hành động đúng là bịt hai điểm rò rỉ này ngay trong tuần 1 đến tuần 4, sau đó mới thí điểm dịch chuyển 15 đến 20% ngân sách theo kịch bản S1 kèm thử nghiệm Geo-lift, đồng thời bổ sung dữ liệu COGS và số lượng trả để mở khóa bài toán lợi nhuận.
- **Chuyển tiếp:** Để khẳng định độ tin cậy của những kết luận này, Slide 3 tóm tắt nền tảng dữ liệu và kết quả kiểm định 6 giả định nội bộ.

### Slide 3 (`02:00 – 03:15` | `75 giây`) – Nền tảng Dữ liệu & Kiểm định `Q3` (`ST-01..ST-06`)
- **Thông điệp chính:** Dữ liệu làm sạch không phá hủy (`0` fan-out) và bác bỏ `5/6` nhận định nội bộ phổ biến.
- **Lời thuyết trình:** Chúng tôi không xóa mù dữ liệu gốc mà tách 10.150 bản sao trùng sang kho Quarantine có thể khôi phục 100%, giữ hợp đồng tiền tổng hợp CR-05 để tránh nhân bản dòng, và lọc 2 đơn ngày 01/01/2026 tại tầng truy vấn. Khi đặt 6 phát biểu nội bộ lên bàn cân thống kê: cả 5 nhận định về nhân đôi ngân sách Brand/Retargeting, KOL kém hiệu quả, bản cập nhật thanh toán không ảnh hưởng, trả hàng do khách đổi ý và Siêu sale tạo khách trung thành đều bị bác bỏ với độ tin cậy rất cao. Riêng nhận định về ngưỡng freeship 299 nghìn chỉ dừng ở kết luận tụ đám mô tả giỏ hàng, không suy diễn nhân quả lên xác suất mua.
- **Chuyển tiếp:** Hãy đi thẳng vào điểm rò rỉ gây thất thoát tiền hoàn trực tiếp lớn nhất tại Slide 4.

### Slide 4 (`03:15 – 04:45` | `90 giây`) – Điểm Rò rỉ #1 (`Q6`): Lỗi Size & Bảng Size `v2`
- **Thông điệp chính:** Khách đổi ý chỉ chiếm `14,80%`; lỗi kích cỡ chiếm `46,29%` (`929,14` triệu đồng), riêng Quần jean size `v2` tăng vọt lên `23,86%`.
- **Lời thuyết trình:** Trên 5.845 bản ghi trả hàng được phân loại bởi mô hình AI đã kiểm chứng trên bộ 300 mẫu chuẩn với độ đồng thuận Kappa đạt 0,9090: lý do khách đổi ý chỉ chiếm 14,80%. Ngược lại, lỗi kích cỡ chật hoặc rộng chiếm tới 46,29% số bản ghi và hơn nửa tổng tiền hoàn toàn công ty, tương đương 929,14 triệu đồng. Nghiêm trọng nhất là danh mục Quần jean với tỷ lệ bản ghi trả PROXY lên tới 11,80%, gấp gần 3 lần các danh mục khác. Biểu đồ DiD bên phải cho thấy rất rõ: từ ngày 15/03/2025 khi áp dụng bảng size v2 cho 4 mã CM027 đến CM030, tỷ lệ trả do size tăng vọt từ 1,63% lên 23,86% và kéo dài tới hết năm 2025, trong khi 2 mã đối chứng giữ bảng size v1 vẫn ổn định quanh 1,15%. Đây là hành động khẩn cấp số một cần thu hồi và hiệu chỉnh ngay.
- **Chuyển tiếp:** Song song với thất thoát sau mua là điểm nghẽn ngay tại cửa thanh toán trên thiết bị di động ở Slide 5.

### Slide 5 (`04:45 – 06:00` | `75 giây`) – Điểm Rò rỉ #2 (`Q5`): Sự cố `mobile-3.2`
- **Thông điệp chính:** Bản `mobile-3.2` trong `72` ngày giữa năm 2025 làm sụt `-19,47 pp` tỷ lệ `Checkout → Payment` xuống còn `34,63%`.
- **Lời thuyết trình:** Mobile mang về 73,30% tổng lưu lượng truy cập nhưng lại là nơi phát sinh sự cố nặng nề nhất. Từ 10/06 đến 20/08/2025 trên hơn 146 nghìn phiên chạy bản mobile-3.2, tỷ lệ từ bước bắt đầu thanh toán sang gửi lệnh thanh toán tụt từ 54,10% xuống chỉ còn 34,63%. Để loại trừ yếu tố mùa vụ hay thay đổi nguồn traffic, chúng tôi đối chứng với Desktop cùng thời điểm (Desktop tăng nhẹ nên DiD là -1,3221 điểm %) và chạy kiểm định phân tầng kênh CMH đạt 432,92. Quy mô cơ hội mất đi ước tính khoảng 1.315 đến 1.933 đơn hàng. Thực tế lịch sử cho thấy ngày 21/08 khi chuyển tức thời sang bản 3.3, tỷ lệ này lập tức phục hồi về 55,35%. Vì vậy quy trình đề xuất bắt buộc áp dụng Canary Rollout và bổ sung log lỗi cổng thanh toán.
- **Chuyển tiếp:** Sau khi thấy rõ hai lỗ hổng vận hành, Slide 6 lý giải vì sao không nên nhân đôi ngân sách Brand và Retargeting.

### Slide 6 (`06:00 – 07:20` | `80 giây`) – Chẩn đoán Marketing Đa kênh (`Q2`)
- **Thông điệp chính:** `60%–66%` doanh thu Last-click của Brand & Tiếp thị lại đến từ Khách cũ; `Google Generic` dẫn đầu hiệu quả tạo khách mới.
- **Lời thuyết trình:** Nếu chỉ nhìn báo cáo Last-click, Google thương hiệu và Tiếp thị lại có ROAS cao nhất là 16,67 và 10,69 lần. Nhưng kiểm định Chi-square khẳng định trên 60 đến 66% doanh thu hai kênh này chỉ thu hoạch lại tập khách hàng cũ đã biết đến Coolmate. Khi chuyển sang mô hình Position-based, hai kênh này giảm 15 đến 16% công trạng, trả lại gần 29% giá trị mở phễu cho nhóm Prospecting. Trong đó, Google từ khóa chung có chi phí thu hút khách mới thấp nhất là 50.785 đồng và ROAS đạt 11,85 lần. Về kỹ thuật, 33 ngày thiếu dữ liệu chi phí được giữ nguyên là NULL với tổng chi chính thức 4,55 tỷ đồng (độ nhạy nội suy CPC chỉ lệch +0,64% và không đổi thứ hạng kênh), còn 14 chiến dịch Email giữ trạng thái N/A do không có dữ liệu chi phí.
- **Chuyển tiếp:** Một kênh mở phễu khác cũng bị Last-click đánh giá oan là KOL/KOC tại Slide 7.

### Slide 7 (`07:20 – 08:25` | `65 giây`) – Tác động KOL/KOC (`Q4` – `KPI-20 [CONDITIONAL]`)
- **Thông điệp chính:** Tagged ROAS chỉ `0,48×`, nhưng `16` đợt KOL sạch tạo mức tăng ròng `+112,21` triệu đồng/đợt (`69,0%` không gắn mã).
- **Lời thuyết trình:** Nếu chỉ đếm 588 đơn gắn mã UTM trực tiếp, 22 chiến dịch KOL chỉ đạt ROAS 0,48 lần. Tuy nhiên, khách hàng xem review KOL thường tìm kiếm lại thương hiệu hoặc truy cập trực tiếp vài ngày sau đó. Sau khi tách riêng 6 chiến dịch trùng với kỳ Siêu sale, phân tích Event Study 7 ngày trên 16 đợt KOL sạch cho thấy mức tăng ròng trung bình đạt +112,21 triệu đồng mỗi đợt, với 69% nằm ở lưu lượng không gắn mã, trong khi kiểm định Placebo trên 16 ngày thường gần như bằng 0. Do đây là phương pháp bán thực nghiệm mang nhãn CONDITIONAL và chưa có POAS, chúng tôi đề xuất ngừng đo KOL bằng mỗi Last-click UTM và giãn lịch KOL sạch khỏi kỳ Siêu sale.
- **Chuyển tiếp:** Vậy hiệu quả dài hạn của khách mới từ Siêu sale và tác động của ngưỡng Freeship 299k như thế nào? Mời xem Slide 8.

### Slide 8 (`08:25 – 09:35` | `70 giây`) – Cohort Khách mới & Freeship `299k` (`Q7`)
- **Thông điệp chính:** Khách mới Siêu sale giữ chân kém hơn hẳn ngày thường (`ST-05`); ngưỡng `299k` tạo tụ đám mô tả phi nhân quả (`ST-06`).
- **Lời thuyết trình:** Theo dõi 27.006 khách hàng mới đủ 180 ngày quan sát và tách riêng 10.246 khách bị kiểm duyệt phải: nhóm mua lần đầu vào dịp Siêu sale có tỷ lệ quay lại 180 ngày chỉ đạt 19,61%, thấp hơn -9,16 điểm phần trăm so với khách ngày thường, kéo theo Net Revenue LTV thấp hơn gần 150 nghìn đồng mỗi khách; mô hình Kaplan-Meier trên toàn bộ 37.252 khách xác nhận chênh lệch rất rõ rệt. Vì vậy Siêu sale chỉ nên định vị cho mục tiêu doanh thu ngắn hạn và cần luồng CRM kích hoạt đơn thứ 2 trong 30 đến 60 ngày. Về ngưỡng Freeship 299 nghìn đồng, dữ liệu ghi nhận hiện tượng tụ đám giỏ hàng ngay trên ngưỡng với tỷ số 1,1301 lần và tỷ lệ đơn hoàn nhỉnh hơn ở vùng trên ngưỡng, nhưng vì chỉ có một mức ngưỡng cố định nên tuyệt đối không kết luận nhân quả lên xác suất mua mà cần A/B test nếu muốn điều chỉnh.
- **Chuyển tiếp:** Tổng hợp toàn bộ các chẩn đoán trên, Slide 9 trình bày mô phỏng phân bổ ngân sách quý tới.

### Slide 9 (`09:35 – 10:45` | `70 giây`) – Mô phỏng Ngân sách Quý tới (`Q8 [CONDITIONAL]`)
- **Thông điệp chính:** Kết quả mô phỏng phụ thuộc vào giả định incrementality → Thí điểm thận trọng `15%–20%` theo `S1` kèm Geo-lift.
- **Lời thuyết trình:** Trên tổng ngân sách quý cố định 568,69 triệu đồng cho 6 kênh trả phí, mô phỏng 2.000 vòng Monte Carlo với hàm phản hồi lõm cho thấy sự tương phản rõ rệt. Dưới chế độ có chiết khấu thiên lệch khách cũ (màu xanh), kịch bản S1 giảm 20% từ Brand và Retargeting sang Google Generic, KOL sạch và Social ước tính tăng trung vị +61,15 triệu đồng mỗi quý, còn kịch bản S3 nhân đôi Brand và Retargeting lại làm giảm -50,37 triệu đồng. Tuy nhiên dưới chế độ Naive không trừ khách cũ, chiều hướng lại đảo ngược. Do đó Q8 mang nhãn CONDITIONAL — chúng tôi không cam kết doanh thu chắc chắn mà khuyến nghị thí điểm 15 đến 20% theo S1 đi kèm Geo-lift thực địa trong 4 đến 6 tuần.
- **Chuyển tiếp:** Để đưa toàn bộ kết quả này vào vận hành hàng ngày, Slide 10 giới thiệu hai sản phẩm phần mềm đã bàn giao.

### Slide 10 (`10:45 – 11:55` | `70 giây`) – Giải pháp Công nghệ: Dashboard `BG6` & AI Agent `BG7`
- **Thông điệp chính:** Bàn giao Dashboard 3 trang đối soát `10/10` lệch `0` và Trợ lý AI Chỉ đọc đạt `30/30 PASS` (`7/7` bẫy Guardrail).
- **Lời thuyết trình:** Dự án bàn giao ứng dụng Streamlit Dashboard 3 trang cho phép lãnh đạo lọc tương tác toàn bộ dữ liệu Attribution, Phễu chuyển đổi và Trả hàng với 10/10 chỉ tiêu đối soát khớp tuyệt đối với BG4 và BG5. Song hành là Trợ lý AI Growth Assistant vận hành theo kiến trúc Tool-First chỉ đọc qua 8 công cụ chuẩn và lớp kiểm chứng PythonValidationLayer. Qua hai vòng kiểm thử 30 câu chuẩn, từ 9/30 ở lần 1 sau khi sửa 4 lỗi định tuyến và định dạng số Việt Nam đã đạt 30/30 PASS ở lần 2, vượt qua 100% các câu bẫy yêu cầu tính KPI bị chặn hoặc hỏi ngoài phạm vi 2024–2025.
- **Chuyển tiếp:** Để phần mềm gắn chặt với kỷ luật tổ chức, Slide 11 tóm tắt 4 quy trình vận hành chuẩn BG8.

### Slide 11 (`11:55 – 12:55` | `60 giây`) – Quy trình Vận hành Chuẩn & Mô phỏng (`BG8`)
- **Thông điệp chính:** `4` luồng quy trình (`PF-01..PF-04`) khóa chặt chất lượng dữ liệu và đồng bộ hành động giữa BI – Sản phẩm – Kỹ thuật – Marketing.
- **Lời thuyết trình:** Bốn sơ đồ quy trình BG8 chuẩn hóa toàn bộ vòng đời dữ liệu từ 10 bảng nguồn lên Dashboard, quy trình phân loại trả hàng có nhánh lỗi dữ liệu và ngưỡng cảnh báo gửi bộ phận Sản phẩm, quy trình truy vấn AI an toàn, và đặc biệt là sơ đồ phối hợp liên phòng ban Swimlane PF-04. Ba kịch bản mô phỏng chạy trên dữ liệu thật của Coolmate đều tách bạch rạch ròi đâu là bằng chứng lịch sử As-Is và đâu là cơ chế phản ứng đề xuất To-Be cho giai đoạn tới.
- **Chuyển tiếp:** Trước khi chốt các hành động ưu tiên, Slide 12 công bố đầy đủ các giới hạn dữ liệu cần lưu ý.

### Slide 12 (`12:55 – 13:50` | `55 giây`) – Tính Trung thực Khoa học: Caveat & GAP
- **Thông điệp chính:** Công bố minh bạch toàn bộ chỉ số `BLOCKED`, `PROXY`, `CONDITIONAL` và các khoảng trống dữ liệu/môi trường (`GAP`).
- **Lời thuyết trình:** Để tránh mọi quyết định sai lầm từ hiểu nhầm dữ liệu, báo cáo giữ nguyên trạng thái BLOCKED cho KPI-08B và KPI-21 vì thiếu return_qty và giá vốn COGS; gắn nhãn PROXY cho tỷ lệ trả cấp bản ghi CR-05; gắn nhãn CONDITIONAL cho KOL và Q8; lưu ý doanh thu đang tính trên total_validated chờ đối soát thực thu 145 đơn bất thường; và công bố rõ các khoảng trống về đơn giá Opex nội bộ, thiếu log kỹ thuật mobile-3.2, chưa kiểm thử trực quan trình duyệt ngoài sandbox cũng như chưa thực hiện kiểm thử đọc hiểu sơ đồ bởi người ngoài nhóm.
- **Chuyển tiếp:** Cuối cùng, Slide 13 tổng hợp 5 hành động ưu tiên và 4 quyết định cụ thể xin Ban Giám đốc phê duyệt hôm nay.

### Slide 13 (`13:50 – 15:00` | `70 giây`) – Lộ trình `5` Hành động & Chốt Quyết định `HITL`
- **Thông điệp chính:** Khóa rò rỉ vận hành ngay Tuần 1–4 (`ACT-01`, `ACT-02`), thí điểm `S1` có Geo-lift (`ACT-03`) và nâng cấp dữ liệu lợi nhuận (`ACT-05`).
- **Lời thuyết trình:** Kính trình Ban Giám đốc 5 hành động theo đúng thứ tự ưu tiên: một là kiểm tra và hiệu chỉnh ngay bảng size v2 cho 4 mã quần jean CM027–CM030 trong 2 tuần đầu để kéo tỷ lệ lỗi size về dưới 3%; hai là áp dụng cổng Canary Rollout và telemetry cho Mobile Checkout; ba là thí điểm dịch chuyển 15 đến 20% ngân sách theo kịch bản S1 kèm Geo-lift mà không cần tăng tổng ngân sách quý; bốn là triển khai chuỗi CRM kích hoạt đơn thứ 2 cho khách mới Siêu sale; và năm là giao IT cùng Tài chính bổ sung trường return_qty, COGS và đối soát thực thu 145 đơn QT-06 để mở khóa đo lường lợi nhuận thực sự trong quý tới. Xin trân trọng cảm ơn Ban Giám đốc đã lắng nghe và rất mong nhận được ý kiến phê duyệt cũng như giải đáp các câu hỏi của Hội đồng.
