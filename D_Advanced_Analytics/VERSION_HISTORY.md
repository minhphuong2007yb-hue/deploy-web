# LỊCH SỬ PHIÊN BẢN – HẠNG MỤC D: ADVANCED ANALYTICS (`BG4`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Quy tắc quản trị phiên bản:** Giữ nguyên dữ liệu gốc và baseline `APPROVED`; mọi thay đổi ghi rõ ngày, phiên bản, phạm vi và bằng chứng kiểm chứng. Không tự phê duyệt.

| Nhiệm vụ / Gói | Phiên bản | Ngày cập nhật | Thư mục lưu trữ | Lý do & Tóm tắt thực hiện | Trạng thái |
|---|---|---|---|---|---|
| **BG4 – Batch Execution (`D_Advanced_Analytics`)** | `v1.0` *(HITL APPROVED `16/12/2026 16:52`)* | `16/12/2026 16:52` | `D_Advanced_Analytics/` | **Thực thi trọn gói `BG4` & ĐƯỢC NGƯỜI DÙNG PHÊ DUYỆT CHÍNH THỨC (`USER – HITL`, `16/12/2026 16:52 UTC+7`):** Chấp thuận `BG4 v1.0` với `22/22` deliverables đã kiểm chứng; khóa baseline SHA-256 theo bảng dưới đây; giữ nguyên `KPI-08B`/`KPI-21 = BLOCKED` và toàn bộ giới hạn, giả định, nhãn `PROXY`/`CONDITIONAL`; không sửa bất kỳ tệp đã `APPROVED` nào. `BG5` giữ nguyên trạng thái `NOT_STARTED [LOCKED]`. | **`APPROVED` (`USER – HITL`)** |

---

## Sổ Đăng ký Mã băm SHA-256 Deliverables `BG4 v1.0` (`APPROVED` – Locked HITL Baseline)

| Tệp bàn giao `BG4 v1.0` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| `D_Advanced_Analytics/BG4_SUMMARY_AND_KPI_SCORECARD.md` | `5,383` | `6c3f32a828c1b3a935aa1a94200140aa436be34ee130cb207b86f9230b803637` |
| `D_Advanced_Analytics/attribution/BG4_attribution_report.md` | `5,840` | `fdb95fb00f22de51c6255980a11bc7c2f752c566d6b29c4972485a69e2a98b8c` |
| `D_Advanced_Analytics/attribution/BG4_attribution_results.csv` | `10,431` | `d65c5433d268edca7af626fbbae67379ceca36929c68f20468ccfdd7f37be415` |
| `D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv` | `5,633` | `8e1aa5a2b2dced193d2607401233223b16f5a09ab4cea3fc4cd994afcdf911b9` |
| `D_Advanced_Analytics/attribution/charts/bg4_attr_channel_comparison.png` | `60,677` | `6f96c6081181b1a2e9ee7eb183e30b285d14845e3bd7290f4b10f3037be77e1f` |
| `D_Advanced_Analytics/attribution/charts/bg4_attr_new_vs_returning.png` | `57,117` | `de55a7009c54f1f50bf9b5ca47e0fd7448a0fa6195926a1101ddb321c6386b28` |
| `D_Advanced_Analytics/kol_koc/BG4_kol_koc_impact.md` | `3,486` | `dc8fb9cf2d8e51cb20b66dde998830964b43312ac64b879e5c548310dcac52ea` |
| `D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv` | `3,483` | `1f24d6328510c643252a5b85e1bcab9d127e918c8638539b2a95809525285956` |
| `D_Advanced_Analytics/kol_koc/BG4_kol_koc_lag_profile.csv` | `1,866` | `03638452f4ac5685b70dba3678012ae0e3c54a3e27da8d4317825d6fbf3e3f03` |
| `D_Advanced_Analytics/kol_koc/charts/bg4_kol_lag_profile.png` | `110,233` | `32e6c90a4b3f1cac075c228ea181254fe1a118b104a7c9434f9c259d000e139a` |
| `D_Advanced_Analytics/funnel/BG4_funnel_analysis.md` | `4,034` | `ca197ed4e780a751b01c7426aba2dde237895f8e230ee14f7c36ae712da05535` |
| `D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv` | `1,287` | `bb9dd3278ae189a4caa6cca012bc437c093fd4fd2e5c1af1a60223b443abbe1f` |
| `D_Advanced_Analytics/funnel/charts/bg4_funnel_site_version.png` | `45,825` | `19c5ec892e10e48ec202f6a8a460de40db806e6f773cc266b672d7b434b830a8` |
| `D_Advanced_Analytics/return_classification/BG4_gold_standard_300.csv` | `45,168` | `93f2d2f18ab11fb4a42c6361884dfe13f607f4bab3dcbfb16688307bde82222d` |
| `D_Advanced_Analytics/return_classification/BG4_cohens_kappa_report.md` | `1,867` | `f045d93db6a8752ad3dce4189d1091a4244ea1ad2f4735a9f4acd4d21c6cd28d` |
| `D_Advanced_Analytics/return_classification/BG4_ai_classification_eval.md` | `5,309` | `5d69bfa831df3c79c9209dfd787f4d21b10a86071b77d202c6afc440b4fbf245` |
| `D_Advanced_Analytics/return_classification/BG4_ai_classification_metrics.csv` | `273` | `ec3c5e97b847d540cd2f7c6fdb2820ca21da9b8cd923d512f112372d2c42350c` |
| `D_Advanced_Analytics/return_classification/BG4_returns_classified_full.csv` | `635,417` | `3cb674fab4d2f7244878bce94979db51b20c2683e999ac558a93978edc2eb9e5` |
| `D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv` | `366` | `c0a40cef8bb8404d83dcb0dc3cfee7e220f7f9729d0957591460be16271960a1` |
| `D_Advanced_Analytics/return_classification/BG4_size_chart_did.csv` | `264` | `fa7e3ca3ebb1a2dd3727193cce2687307e1966ed2949ab54e0df1a80d2f4e560` |
| `D_Advanced_Analytics/return_classification/charts/bg4_returns_7_groups.png` | `43,445` | `f5d54402854ca1f62a81373ba35ba5b2988a014e560e6e2384541701ecc7bf38` |
| `D_Advanced_Analytics/return_classification/charts/bg4_size_chart_did.png` | `43,402` | `d075ab57a1c13184ac5d18d8c9147572c9d2064d8de4915aaef972e517d47ff4` |
