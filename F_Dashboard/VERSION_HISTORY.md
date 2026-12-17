# LỊCH SỬ PHIÊN BẢN – HẠNG MỤC F: DASHBOARD (`BG6`)

**Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)  
**Công nghệ:** Streamlit (`1.68.0`) + Plotly (`7.2.0`), Single Entry Point (`F_Dashboard/app.py`), giao diện tiếng Việt nền sáng trắng/xanh lá.  
**Quy tắc quản trị:** Không tự phê duyệt `BG6`; dừng tại `READY_FOR_REVIEW` chờ `USER – HITL`; giữ nguyên toàn bộ baseline `BG1–BG5 APPROVED` (`96/96` SHA-256) và `BG7 = NOT_STARTED [LOCKED]`.

| Nhiệm vụ / Gói | Phiên bản | Ngày cập nhật | Thư mục lưu trữ | Lý do & Tóm tắt thực hiện | Trạng thái |
|---|---|---|---|---|---|
| **BG6 – Dashboard (`F_Dashboard`)** | `v1.0` *(HITL APPROVED `17/12/2026 00:02`)* | `17/12/2026 00:02` | `F_Dashboard/` | **Triển khai trọn gói `BG6` & ĐƯỢC NGƯỜI DÙNG PHÊ DUYỆT CHÍNH THỨC (`USER – HITL`, `17/12/2026 00:02 UTC+7`):** Phê duyệt `BG6 v1.0` và khóa SHA-256 `10/10` deliverables (Final Acceptance Audit `3 PASS`, `2 PASS_WITH_CAVEAT`, `0 FAIL`; `10/10` đối chiếu khớp `100%`; `96/96` baseline `BG1–BG5` bất biến; `AppTest` & Live HTTP Smoke Test `PASS`). Giữ nguyên `KPI-08B`/`KPI-21 = BLOCKED`, `KPI-08C = PROXY`, `KPI-20`/`Q8 = CONDITIONAL`. Không sửa tệp đã khóa; mọi cải tiến `3` caveat dưới đây phải lập phiên bản mới (`v1.1`/`v1.0.1`) và kiểm thử lại. Giữ `BG7–BG9 = NOT_STARTED [LOCKED]`. | **`APPROVED` (`USER – HITL`)** |

---

## Sổ Đăng ký Mã băm SHA-256 Deliverables `BG6 v1.0` (`APPROVED` – Locked HITL Baseline)

| Tệp bàn giao `BG6 v1.0` | Dung lượng (bytes) | SHA-256 |
|---|---:|---|
| `.streamlit/config.toml` | `181` | `003292d38db25d515a3739ed982d34bfd8df8321bad9aea2d4a6da96b830be15` |
| `F_Dashboard/app.py` | `2,476` | `7772f1dcce89aac4e31fb9f86cce924ac5123bde87f27d1341940b6b6c0fcc94` |
| `F_Dashboard/data_loader.py` | `3,005` | `3c201dfd00cffb8fd7cb324e79a6234455af8208f42a580fc38f0beb22fd38f8` |
| `F_Dashboard/attribution_dashboard/view.py` | `9,989` | `ec83db5303b2cd5bb51bfd9ba4be1d4127384040c8929fd50f73df5d1dea3229` |
| `F_Dashboard/funnel_dashboard/view.py` | `6,741` | `150ee16640376745d9fa52da303780923db057c65d1dae7311b1c8a1b5e75ad9` |
| `F_Dashboard/returns_dashboard/view.py` | `10,468` | `91b6be293c2015f70730c41665a1cf6fa6d181961f3af27de4a666d4b93ccedb` |
| `F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv` | `595` | `b084aea1006e7bdf5c3afba9f47481290bb1abadaa203c2fb3fc7bba157191d0` |
| `F_Dashboard/BG6_dashboard_user_guide.md` | `4,851` | `0305d45f1ff01bcd5e92ee20a0a4654ec07c50442d6f4042c4cfa0795be07938` |
| `F_Dashboard/reconciliation/BG6_reconciliation_report.md` | `3,339` | `2233f6abc195d81bc2685500a2bbc0934271aadc8fb66a76724dd5c88f12f8c9` |
| `F_Dashboard/reconciliation/bg6_test_and_reconcile.py` | `6,348` | `b81cfc872380cf2ff12fcbe89481353d6f0f4cdc792abe6d983eaf21fc6d2ff9` |

---

## Hồ sơ Theo dõi Cải tiến `3` Caveat Mức Thấp (Không sửa bản `v1.0` đã khóa)
- **`AUD-BG6-01`:** Chưa kiểm thử trực quan trên trình duyệt thực tế (chỉ `AppTest` & Live HTTP Smoke Test).
- **`AUD-BG6-02`:** Trang 2 (`Funnel`) và Trang 3 (`Returns`) chưa có `st.warning` khi `multiselect` rỗng.
- **`AUD-BG6-03`:** Disclaimer `orders.total_validated` đã hiện trên Sidebar nhưng chưa lặp lại trong thân Trang 3 (`Returns`).
*(Nếu thực hiện cải tiến sau này, bắt buộc phát hành phiên bản mới và chạy lại toàn bộ kiểm thử & đối chiếu.)*
