# VERSION HISTORY — UNIFIED LOCALHOST INTEGRATION (`F_Dashboard + G_AI_Agent`, Port `8500`)

**Dự án:** `COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)`  
**Gói tích hợp độc lập:** `Unified_App/` (`http://localhost:8500`)  
**Trạng thái hiện tại:** **`READY_FOR_REVIEW`** *(không tự phê duyệt; bảo toàn nguyên vẹn `BG6 v1.0 = APPROVED`, `BG7 v1.0 = APPROVED`, `BG7 UI v1.1..v1.2.2`, `BG7 Backend v1.2` và toàn bộ `132/132` baseline `BG1–BG9 APPROVED`)*

---

## 1. Lịch sử Phiên bản

| Phiên bản | Ngày giờ (`UTC+7`) | Phạm vi & Nội dung | Bằng chứng kiểm chứng | Trạng thái | Người phê duyệt |
|---|---|---|---|---|---|
| **`v1.0`** | `17/12/2026 13:55` | Tích hợp **BG6 Marketing Dashboard** (`F1`, `F2`, `F3`) và **BG7 AI Growth Assistant** (`6` khối điều hành `v1.2.1/v1.2.2` + `T-01..T-08`) cùng trang **TỔNG QUAN** vào một tiến trình Streamlit thống nhất (`0` iframe) tại `http://localhost:8500`. | `U-TEST-01..08` = **`8/8 PASS`**, `10/10` đối soát `BG5` (`sai lệch = 0`), `5` ảnh chụp tại `127.0.0.1:8500`. | **SUPERSEDED (Lịch sử)** | `PENDING_HUMAN_REVIEW` |
| **`v1.1`** | `17/12/2026 15:00` | Nâng cấp module AI Assistant trong Unified App (`assistant_view.py`) kết nối **`BG7 Backend v1.2`** (`query_planner.py`, công cụ Live Parquet `T-09`, `ParameterizedQueryCache`, `PythonValidationLayerV12`, `Execution ID` & `ExecutionTrace`). | `U-TEST-01..08` = **`8/8 PASS`**, `AC-01..AC-08` = **`8/8 PASS`**, `30/30 TC` không hồi quy; `132/132` SHA-256 `BG1–BG9 APPROVED` bất biến `100%`. | **SUPERSEDED (Lịch sử)** | `PENDING_HUMAN_REVIEW` |
| **`v1.2`** | `17/12/2026 15:52` | Bổ sung tính năng **Contextual Formula Explanation** (`formula_glossary.py` `19` thuật ngữ/ký hiệu có thể mở rộng + `formula_explainer.py` sinh `5` mục tiếng Việt gắn đúng `Execution ID` & số liệu thực của lượt hiện tại + chip hover/click/tap & panel cuộn `height=240px` có nút `✕ Đóng` / `✕ Đóng tất cả`). Không chạm vào Query Planner, Data Query Tools, KPI hay `Dashboard F`. | `F-TEST-01..07` = **`7/7 PASS`**, `U-TEST-01..08` = **`8/8 PASS`**, kiểm chứng Chrome thật Desktop `1440×1080` (`scrollWidth == 1440`) & Mobile `390×844` (`scrollWidth == 390`), **`132/132`** SHA-256 `BG1–BG9 APPROVED` + `4/4` `query_tools_v1_2` bất biến. | **`READY_FOR_REVIEW`** | `PENDING_HUMAN_REVIEW` |

---

## 2. Danh mục Tệp Bàn giao & Sổ đăng ký SHA-256 (`26/26` tệp thuộc `Unified_App v1.2`)

| STT | Đường dẫn tệp | Kích thước (Bytes) | Mã băm SHA-256 | Trạng thái |
|---:|---|---:|---|---|
| 1 | `Unified_App/__init__.py` | `107` | `3b16640c81c51d6999428bf052716353df72f4ee340197423ea805a14b10975b` | `READY_FOR_REVIEW` |
| 2 | `Unified_App/unified_app.py` | `13.712` | `77c1e86eea323db08c42476e4be8617a41f40ec01ea8d66e4ff6eeb561656223` | `READY_FOR_REVIEW` |
| 3 | `Unified_App/styles.py` | `41.617` | `e8014d38e98d5da56def0b6bc40abae9bb37d38f26c108ebbee666e569cabb60` | `READY_FOR_REVIEW` |
| 4 | `Unified_App/formula_glossary.py` | `28.420` | `c51cbde4dc7745a4fb79a7b73d1773634c7dfbb22ef0ffd9f6e58ce8456b7c21` | `READY_FOR_REVIEW` |
| 5 | `Unified_App/formula_explainer.py` | `35.772` | `56efe462bd9781a271e45f0fd607625e06ce937ccdda3e4ebb6626fc11f9b2b0` | `READY_FOR_REVIEW` |
| 6 | `Unified_App/views/__init__.py` | `36` | `8e49d58a8c2a226f4a78a3b8f8767576b86850aff912b70c49a11490f496f1d7` | `READY_FOR_REVIEW` |
| 7 | `Unified_App/views/overview_view.py` | `9.697` | `18870f0d13801e021646947c1f8c3fc664439df18d03faa70e0f8b2a0aa080ab` | `READY_FOR_REVIEW` |
| 8 | `Unified_App/views/dashboard_views.py` | `39.552` | `ddbac52524aa231b9ac07f95614bd74aad3512410229cdebde885d7d0e95ffe4` | `READY_FOR_REVIEW` |
| 9 | `Unified_App/views/assistant_view.py` | `60.894` | `37cf2b209eb4adb46c5fa7f2b6ebf3a484ce9f7c174a66995275c0de07c3bc43` | `READY_FOR_REVIEW` |
| 10 | `Unified_App/LOCALHOST_LAUNCH_GUIDE.md` | `2.557` | `b11f6396cacd39b184ee25b2c64e1e97364c47e86d2dcabbd4b0157c36b08a58` | `READY_FOR_REVIEW` |
| 11 | `Unified_App/UNIFIED_USER_GUIDE.md` | `6.430` | `004ac0d3de6a3ea086561be4c6aecc8f91bbb511df9a60d8f0149023c3d6e4e3` | `READY_FOR_REVIEW` |
| 12 | `Unified_App/UNIFIED_ARCHITECTURE_AND_UX_STUDY.md` | `18.909` | `b83e00cd7e0c209635f92a5f22a4fd17cf55701c81e46d04e0ad3eb8c4dccfb6` | `READY_FOR_REVIEW` |
| 13 | `Unified_App/UNIFIED_ACCEPTANCE_AND_RECONCILIATION_REPORT.md` | `10.000` | `c93de258069a7122219e26adff42141f7fe3aec40be72b124850234224347e23` | `READY_FOR_REVIEW` |
| 14 | `Unified_App/UNIFIED_FORMULA_EXPLANATION_REPORT.md` | `6.162` | `711e3d0aac4d140d4345f9d3e2484aed2aaf167f0bbf4064ee34a24c23374aa3` | `READY_FOR_REVIEW` |
| 15 | `Unified_App/test_unified_app.py` | `23.933` | `42ee0ee23d7ce71e7c8331bbcd710f5475929ed649a77db529c1f38123b35633` | `READY_FOR_REVIEW` |
| 16 | `Unified_App/unified_acceptance_evidence.json` | `6.170` | `c61afb0d212f11278e7930a7988b0db53e5400c8125c5cc552b6c8592bda9e46` | `READY_FOR_REVIEW` |
| 17 | `Unified_App/test_formula_explanation.py` | `18.705` | `b4165d447e33ab7e5028b293e0d2bd5e46328268abaeddf55f2cee39fdccc5e6` | `READY_FOR_REVIEW` |
| 18 | `Unified_App/formula_explanation_test_evidence.json` | `4.956` | `a346354ef254bc2583d5e6f086e057f15a591f38fb40e55169c9aeed8e585a41` | `READY_FOR_REVIEW` |
| 19 | `Unified_App/screenshots/01_unified_overview_port8500.png` | `664.503` | `8770f4777baf310c26eb8b1864a2f0ccfb22b0f4e3498b563e221a4043999031` | `READY_FOR_REVIEW` |
| 20 | `Unified_App/screenshots/02_unified_f1_attribution_port8500.png` | `530.760` | `15a76f272df899abf7d8044a94f5cd2a9a487d6b8e33ddc64cb7b0664d479915` | `READY_FOR_REVIEW` |
| 21 | `Unified_App/screenshots/03_unified_f2_funnel_port8500.png` | `544.572` | `13111376e7deb817781f2fdaa03eff7753ef6a7df694e50e237687c5beb6be6b` | `READY_FOR_REVIEW` |
| 22 | `Unified_App/screenshots/04_unified_f3_returns_port8500.png` | `555.267` | `a5a0dfc3fad2687e9230e8cfcf64402af71079e1bf4b9cc83d6cf0bbacf281be` | `READY_FOR_REVIEW` |
| 23 | `Unified_App/screenshots/05_unified_g_assistant_port8500.png` | `669.242` | `b72ff0998e43df16ab8bf2364ff06515f448bdf035128546fb4a07e3419603f9` | `READY_FOR_REVIEW` |
| 24 | `Unified_App/screenshots/06_formula_panels_desktop_freeship.png` | `590.819` | `bcc8e8a4de831c3cf3987f2d0c689ddefe50043ec4497cd1b01834bf0159301c` | `READY_FOR_REVIEW` |
| 25 | `Unified_App/screenshots/07_formula_panels_desktop_q4_cvr.png` | `599.351` | `df7545d4a73ea08d2017ac982c7daa6aebce5dc4b97c3b10a366702f42bf6945` | `READY_FOR_REVIEW` |
| 26 | `Unified_App/screenshots/08_formula_panel_mobile_390x844.png` | `184.425` | `e49e580a6a5458719071b8d4f974545bbf8369e2de63cf3170559ead73f0dc2c` | `READY_FOR_REVIEW` |
