# LỊCH SỬ PHIÊN BẢN – HẠNG MỤC E: BUSINESS DIAGNOSTICS (`BG5`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Quy tắc quản trị phiên bản:** Giữ nguyên dữ liệu gốc và các baseline BG1–BG4 `APPROVED`; không tự phê duyệt `BG5`, không tự mở khóa `BG6`.

| Nhiệm vụ / Gói | Phiên bản | Ngày cập nhật | Thư mục lưu trữ | Lý do & Tóm tắt thực hiện | Trạng thái |
|---|---|---|---|---|---|
| **BG5 – Business Diagnostics (`Q1–Q8`)** | `v1.0` *(HITL APPROVED `16/12/2026 17:13`)* | `16/12/2026 17:13` | `E_Business_Diagnostics/` | **Thực thi trọn gói `BG5` & ĐƯỢC NGƯỜI DÙNG PHÊ DUYỆT CHÍNH THỨC (`USER – HITL`, `16/12/2026 17:13 UTC+7`):** Phê duyệt `BG5 v1.0` (`8/8` báo cáo `Q1–Q8`, `20/20` deliverables khóa SHA-256, Final Review Audit `6 PASS` + `2 PASS_WITH_CAVEAT` + `0 FAIL`, `5/5` đối soát `BG4`, `76/76` baseline `BG1–BG4` bất biến). **Ghi nhận 2 caveat:** (1) Q1: clustering theo visitor (`34,63%` >1 phiên), chưa dùng cluster-robust SE, giữ kiểm chứng cấp visitor (`+1,0672 pp`) làm bằng chứng đối chiếu; (2) Q7: loại `3/37.252` khách có đơn thứ 2 cùng ngày `T0`, ảnh hưởng không đáng kể. Giữ `KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`. `BG6` giữ `NOT_STARTED [LOCKED]`. | **`APPROVED` (`USER – HITL`)** |

---

## Sổ Đăng ký Mã băm SHA-256 Deliverables `BG5 v1.0` (`APPROVED` – Locked HITL Baseline)

| Tệp bàn giao `BG5 v1.0` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| `E_Business_Diagnostics/BG5_Q1_business_performance.md` | `4,914` | `d188d8c2d8a8847744f7fe80da45ae9894894872c10fcc5ff9648d77ae2f871b` |
| `E_Business_Diagnostics/BG5_Q2_channel_diagnostics.md` | `3,881` | `893b806e09821396c390beb6a12aebfa10bff59ce607a948c1daf11995e5cfbc` |
| `E_Business_Diagnostics/BG5_Q3_hypothesis_testing.md` | `5,431` | `a8d8d11ca301ece25ec9c22ddf06610359a57c2668c8d78f4b3cbb07b61d20d9` |
| `E_Business_Diagnostics/BG5_Q4_kol_impact_diagnostics.md` | `4,824` | `29e0ba16d69e6c1409cd27e4639bd963bc4de50e04cb9caaf064dc6511da83e1` |
| `E_Business_Diagnostics/BG5_Q5_funnel_diagnostics.md` | `4,023` | `e6ae9e84415937c53afafaf260a93cdf980eb6c51dc2f34a7c7bb12ca740fd9e` |
| `E_Business_Diagnostics/BG5_Q6_returns_diagnostics.md` | `4,768` | `1b939560118016f5adeb51748672dcfdde2af33f1c3693d64a02ed21f7b80041` |
| `E_Business_Diagnostics/BG5_Q7_customer_cohort_diagnostics.md` | `4,171` | `c83670699232ef96be48b242bf0fb5c9c15559ddd542fd1805962dd3ac7854d1` |
| `E_Business_Diagnostics/BG5_Q8_budget_simulation.md` | `5,987` | `6df8132ad2368157b6500b1a5b9ae1309b7653086f4428f8defc63b63daa015e` |
| `E_Business_Diagnostics/BG5_BUSINESS_DIAGNOSTICS_REPORT.md` | `10,593` | `7a67771dbe1818d8622f0ae3e75ef67c864b6268eaebb426d94122064e694a9f` |
| `E_Business_Diagnostics/BG5_METHODS_APPENDIX.md` | `5,357` | `e1c5baa20840e9f7d371b623a6d45f28adf649070e256743a56a9450efa2cd51` |
| `E_Business_Diagnostics/BG5_EXECUTIVE_SUMMARY.md` | `4,514` | `a4991c99845888fbc55c095c038a4f891f0501eede88695659fd76a51481eceb` |
| `E_Business_Diagnostics/statistical_tests/bg5_statistical_tests_summary.csv` | `1,489` | `76e783071e3d32bcf8e29b29cc722dd06e7da90c3215769fa2aae08c4f8cb2cd` |
| `E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv` | `1,071` | `e46b68eca92fc67526b44be5ea85286a90353b2d02d104be86cb58f6fc547927` |
| `E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv` | `251` | `da9107ba076b9afde825664ed70f375972f59e9a1e5736a09e9d5b6292215baf` |
| `E_Business_Diagnostics/statistical_tests/bg5_q1_monthly_trend.csv` | `1,407` | `3592a767c3923da286741b353b640b701f9359a2e34b4b851af7bb15339c7993` |
| `E_Business_Diagnostics/statistical_tests/bg5_q1_city_summary.csv` | `410` | `eb617d8e12096205d3f4c3db76399f3d789ad669b75de11ca8d096f272a27ae8` |
| `E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv` | `564` | `86e8920fdc69a6c1f49f84838717e58d6d85d7a784a692ed3d6da0179661c688` |
| `E_Business_Diagnostics/charts/bg5_q1_monthly_trend.png` | `85,577` | `ac5aa445b7a89edb59d16e06e445ded14be04cac0485f9619b42c5467a62605e` |
| `E_Business_Diagnostics/charts/bg5_q7_freeship_bunching.png` | `41,733` | `85c0c4c526b573e8211219852a54e02e5c14e7f74007428844b230eb85a498a7` |
| `E_Business_Diagnostics/charts/bg5_q8_budget_scenarios.png` | `47,891` | `c7d942a203f391955e8ebf1e7dbf799d4bfa6be28ed21935dcb73cd384586c90` |
