# BÁO CÁO TỔ CHỨC DỰ ÁN – COOLMATE ANALYTICS AGENT

**Hồ sơ yêu cầu:** `CM-GRW-DA-10`  
**Ngày thực hiện:** `15/12/2026`  
**Vai trò thực hiện:** Project Manager & Data Analytics Architect  
**Trạng thái:** `PROJECT_STRUCTURE_READY_FOR_REVIEW`  

---

## 1. Mục tiêu và Phạm vi Bước Tổ chức Hiện tại

Thực hiện đúng 8 yêu cầu tại Mục 6 của kế hoạch tổ chức tổng thể:
1. Kiểm tra lại sự hiện diện của hồ sơ gốc `CM-GRW-DA-10` trong workspace.
2. Kiểm kê toàn bộ thư mục và tệp hiện có.
3. Khởi tạo cấu trúc thư mục chuẩn theo đúng **8 hạng mục A–H (`BG1`–`BG9`)**, quản trị xuyên suốt **`BG10`** và phân tầng dữ liệu **`data/`**.
4. Thiết lập [DELIVERY_MANIFEST.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/DELIVERY_MANIFEST.md) với đầy đủ 7 cột chuẩn và đúng 5 trạng thái kiểm soát.
5. Đối chiếu toàn bộ 11 tệp BG1 hiện có (5 tệp v1.0 + 6 tệp v1.1) và sao chép đồng bộ vào `A_Planning/v1.0/` và `A_Planning/v1.1/`, bảo toàn 100% phiên bản cũ (kiểm chứng mã băm SHA-256).
6. **Không chạy bất kỳ phân tích mới nào.**
7. **Không chỉnh sửa, ghi đè hoặc di chuyển 10 tệp CSV gốc.**
8. **Không triển khai Hạng mục B (BG2) khi Hạng mục A (BG1) chưa được Con người phê duyệt (`APPROVED`).**

---

## 2. Kết quả Kiểm tra Hồ sơ `CM-GRW-DA-10` và Hiện trạng Tệp

- **Kiểm tra hồ sơ gốc `CM-GRW-DA-10` (Evidence):** Quét toàn bộ thư mục làm việc `C:\Users\cong chua sofia\Downloads\COOLMATE` xác nhận **hiện vẫn chưa có tệp văn bản gốc của Hồ sơ `CM-GRW-DA-10`** trong workspace (do đó đã khởi tạo thư mục `docs/` làm nơi tiếp nhận chính thức và giữ nguyên **BLOCKER `R01`** cho riêng mục Q3 trong `DELIVERY_MANIFEST.md` để không tự bịa phát biểu).
- **10 tệp dữ liệu gốc (`.csv`) tại thư mục gốc dự án:** Nguyên vẹn 100%, không chỉnh sửa, không di chuyển (tổng dung lượng ~342,8 MB: `ad_daily_spend.csv`, `campaigns.csv`, `customers.csv`, `events.csv`, `order_items.csv`, `orders.csv`, `product_reviews.csv`, `products.csv`, `returns.csv`, `sessions.csv`).
- **Ghi chú về `data/raw/` (Assumption / Decision needed):** Đã khởi tạo phân tầng `data/raw/`, `data/cleaned/`, `data/quarantine/`. Tuy nhiên, để tuân thủ tuyệt đối quy tắc *"Không chỉnh sửa CSV gốc"* và không tự ý di chuyển hay nhân đôi ~343 MB dữ liệu gốc khi chưa có quyết định của Con người, 10 tệp CSV gốc hiện vẫn nằm nguyên tại thư mục gốc dự án (được ghi chú rõ trong [data/raw/README.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/data/raw/README.md)). Nếu Con người phê duyệt chuyển 10 tệp gốc vào `data/raw/` trước BG2, việc di chuyển sẽ được thực hiện có log kiểm toán SHA-256.

---

## 3. Cấu trúc Thư mục Dự án Đã Thiết lập (A–H, BG10 & Data Layers)

```text
COOLMATE/
├── DELIVERY_MANIFEST.md                      # Ma trận theo dõi 8 hạng mục A–H & BG10 (7 cột chuẩn)
├── A_Planning/                               # Hạng mục A – Planning (BG1)
│   ├── README.md
│   ├── VERSION_HISTORY.md                    # Nhật ký phiên bản v1.0 -> v1.1
│   ├── v1.0/                                 # 5 tệp BG1 v1.0 (bảo toàn lịch sử, SHA-256 khớp 100%)
│   └── v1.1/                                 # 6 tệp BG1 v1.1 (ứng viên nghiệm thu, SHA-256 khớp 100%)
├── B_Data_Discovery/                         # Hạng mục B – Data Discovery (BG2) [NOT_STARTED]
│   ├── README.md | scripts/ | logs/ | external_data/
├── C_Data_Cleaning/                          # Hạng mục C – Data Cleaning (BG3) [NOT_STARTED]
│   ├── README.md | scripts/ | logs/ | validation_logs/
├── D_Advanced_Analytics/                     # Hạng mục D – Advanced Analytics (BG4) [NOT_STARTED]
│   ├── README.md | attribution/ | kol_koc/ | funnel/ | return_classification/ | scripts/ | logs/
├── E_Business_Diagnostics/                   # Hạng mục E – Business Diagnostics (BG5) [NOT_STARTED]
│   ├── README.md | q1_to_q8_reports/ | statistical_tests/ | scripts/ | logs/
├── F_Dashboard/                              # Hạng mục F – Dashboard (BG6) [NOT_STARTED]
│   ├── README.md | attribution_dashboard/ | funnel_dashboard/ | returns_dashboard/ | reconciliation/
├── G_AI_Agent/                               # Hạng mục G – AI Agent (BG7) [NOT_STARTED]
│   ├── README.md | design_and_prompts/ | query_tools/ | evaluation_suite/ | demo/
├── H_Final_Delivery/                         # Hạng mục H – Final Delivery (BG8, BG9) [NOT_STARTED]
│   ├── README.md | BG8_workflows_and_recommendations/ | BG9_executive_report_and_slides/
├── BG10_Governance_and_Logs/                 # BG10 – Quản trị xuyên suốt [IN_PROGRESS]
│   ├── README.md
│   ├── BG10_AI_usage_log.md
│   └── BG10_team_allocation_and_contributions.md
├── data/                                     # Phân tầng dữ liệu
│   ├── raw/README.md                         # Chỉ dẫn bảo vệ 10 CSV gốc (read-only)
│   ├── cleaned/README.md                     # Dành cho BG3
│   └── quarantine/README.md                  # Dành cho BG3
├── docs/README.md                            # Nơi đặt hồ sơ yêu cầu gốc CM-GRW-DA-10
└── reports/
    ├── PROJECT_ORGANIZATION_REPORT.md        # Báo cáo này
    └── (giữ nguyên toàn bộ 11 tệp BG1 gốc ban đầu để không gãy tham chiếu lịch sử)
```

---

## 4. Đối chiếu & Bảo toàn Tệp BG1 trong `A_Planning/` (SHA-256 Verified)

Toàn bộ 11 tệp BG1 hiện có đã được sao chép vào `A_Planning/` theo phân tầng phiên bản rõ ràng và **đối chiếu toàn vẹn 100% từng byte bằng SHA-256**, đồng thời giữ nguyên bản lưu tại `reports/`:

| Phiên bản | Tên tệp | Đường dẫn chuẩn trong `A_Planning/` | Kích thước (bytes) | SHA-256 (12 ký tự đầu) | Vai trò |
|---|---|---|---:|---|---|
| `v1.0` | `BG1_analysis_plan.md` | `A_Planning/v1.0/BG1_analysis_plan.md` | `39.172` | `12f6216850a4` | Lưu trữ lịch sử |
| `v1.0` | `BG1_KPI_dictionary.csv` | `A_Planning/v1.0/BG1_KPI_dictionary.csv` | `39.393` | `16e85b780472` | Lưu trữ lịch sử |
| `v1.0` | `BG1_market_research.md` | `A_Planning/v1.0/BG1_market_research.md` | `23.793` | `b61b94d7b5e1` | Lưu trữ lịch sử |
| `v1.0` | `BG1_return_reason_sample_analysis.md` | `A_Planning/v1.0/BG1_return_reason_sample_analysis.md` | `13.901` | `03046399622b` | Lưu trữ lịch sử |
| `v1.0` | `BG1_risk_and_assumption_register.md` | `A_Planning/v1.0/BG1_risk_and_assumption_register.md` | `19.935` | `c3ec31310cf3` | Lưu trữ lịch sử |
| `v1.1` | `BG1_analysis_plan_v1.1.md` | `A_Planning/v1.1/BG1_analysis_plan_v1.1.md` | `30.434` | `c967b5f13b28` | Ứng viên nghiệm thu BG1 |
| `v1.1` | `BG1_KPI_dictionary_v1.1.csv` | `A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv` | `37.297` | `aa23f794badc` | Ứng viên nghiệm thu BG1 |
| `v1.1` | `BG1_market_research_v1.1.md` | `A_Planning/v1.1/BG1_market_research_v1.1.md` | `20.662` | `7f9122e5feec` | Ứng viên nghiệm thu BG1 |
| `v1.1` | `BG1_return_reason_sample_analysis_v1.1.md` | `A_Planning/v1.1/BG1_return_reason_sample_analysis_v1.1.md` | `10.009` | `e2fef7f98046` | Ứng viên nghiệm thu BG1 |
| `v1.1` | `BG1_risk_and_assumption_register_v1.1.md` | `A_Planning/v1.1/BG1_risk_and_assumption_register_v1.1.md` | `22.026` | `2fe322cec817` | Ứng viên nghiệm thu BG1 |
| `v1.1` | `BG1_independent_audit_report_v1.1.md` | `A_Planning/v1.1/BG1_independent_audit_report_v1.1.md` | `15.160` | `35945eddab3d` | Bằng chứng kiểm định độc lập BG1 |

**Đảm bảo tách bạch ranh giới giữa các hạng mục:**
- Không có bất kỳ tệp BG1 nào xuất hiện trong `B_Data_Discovery/`..`H_Final_Delivery/`.
- Mọi hạng mục từ **B (`BG2`) đến H (`BG8`, `BG9`)** đều đang ở trạng thái **`NOT_STARTED`**.

---

## 5. Kiểm tra Tuân thủ Nguyên tắc & Nội dung Cần Con người Phê duyệt

### 5.1. Kiểm tra tuân thủ 8 yêu cầu thực hiện hiện tại
- [x] Kiểm tra hồ sơ `CM-GRW-DA-10` và kiểm kê đầy đủ tệp hiện có.
- [x] Tạo cấu trúc thư mục đầy đủ 8 hạng mục `A–H` + `BG10_Governance_and_Logs/` + `data/` + `docs/`.
- [x] Tạo [DELIVERY_MANIFEST.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/DELIVERY_MANIFEST.md) đủ 7 cột và đúng 5 trạng thái quy ước.
- [x] Đưa toàn bộ tệp BG1 v1.0 & v1.1 vào `A_Planning/` kèm `VERSION_HISTORY.md`, bảo toàn 100% phiên bản cũ (SHA-256 verified).
- [x] Khởi tạo `BG10_AI_usage_log.md` và `BG10_team_allocation_and_contributions.md`.
- [x] Không chạy phân tích mới; không chỉnh sửa 10 CSV gốc; không triển khai BG2 khi BG1 chưa được duyệt.

### 5.2. Đề xuất Con người Xem xét & Quyết định Tiếp theo
1. **Phê duyệt cấu trúc thư mục A–H và `DELIVERY_MANIFEST.md`.**
2. **Đặt tệp hồ sơ yêu cầu gốc `CM-GRW-DA-10` vào thư mục `docs/`** (hoặc dán nguyên văn Mục 3 gồm 7 phát biểu) để đóng BLOCKER `R01` của Q3 và nâng Hạng mục A (`BG1`) lên trạng thái hoàn thiện trước khi phê duyệt `BG1 = APPROVED`.
3. **Xác nhận quy tắc vị trí 10 tệp CSV gốc:** Giữ nguyên ở thư mục gốc dự án hay phê duyệt di chuyển (kèm log SHA-256) vào `data/raw/` trước khi khởi động BG2?
4. **Điền danh sách thành viên thực tế** vào [BG10_team_allocation_and_contributions.md](file:///C:/Users/cong%20chua%20sofia/Downloads/COOLMATE/BG10_Governance_and_Logs/BG10_team_allocation_and_contributions.md).

---

**TRẠNG THÁI: `PROJECT_STRUCTURE_READY_FOR_REVIEW`** *(Không tự phê duyệt; BG1 vẫn giữ trạng thái `PENDING HUMAN REVIEW` và BG2 chưa triển khai).*
