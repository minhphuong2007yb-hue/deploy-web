# BG7 – PHÂN TÍCH LỖI VÀ KHẮC PHỤC (`RUN 1 → RUN 2`)

**Ngày lập:** `17/12/2026`  
**Cơ sở đối chiếu:** `G_AI_Agent/evaluation_suite/BG7_test_run_1.md` (`9/30 PASS`, `21/30 FAIL`)  
**Nguyên tắc phạm vi:** Chỉ sửa lỗi trong mã thực thi `BG7` (`growth_assistant.py`) và hiệu chỉnh chuỗi đối chiếu trong script kiểm thử (`run_bg7_eval.py` cho `TC-29`); **không sửa** `BG7_agent_architecture.md v1.1` (`APPROVED`), **không sửa** `BG7_system_prompt.md` (`APPROVED`), **không sửa** `106/106` baseline `BG1–BG6`.

---

## 1. Phân loại Nguyên nhân Gốc (`Root Cause Analysis`)

| Mã lỗi | Loại nguyên nhân | Test cases ảnh hưởng | Mô tả nguyên nhân gốc | Phương án khắc phục (chỉ trong phạm vi BG7) |
|---|---|---|---|---|
| **`ERR-01`** | **Lỗi định tuyến Intent/Sub-branch (`growth_assistant.py`)** | `TC-01` | Nhánh `BUSINESS_PERFORMANCE` kiểm tra `"2025"` trước `"kỳ 2024–2025"`, làm câu hỏi tổng quan toàn kỳ `TC-01` bị chuyển nhầm sang nhánh `yearly` (`2025 vs 2024`) và thiếu số `overall` (`36.593.494.000`, `61.919`, `3.244`, `2026-01-01`). | Chỉ định tuyến sang `yearly` khi câu hỏi chứa `"so với 2024"`, `"yoy"`, hoặc chỉ nêu riêng năm `2025` mà không chứa `"2024–2025"` / `"2024-2025"`. |
| **`ERR-02`** | **Lỗi định dạng số chuẩn Việt Nam `vi_VN` (`growth_assistant.py`)** | `TC-02..08`, `TC-11`, `TC-12`, `TC-15..23`, `TC-28` (`19` câu) | `fmt_vnd` đã dùng dấu `.` ngăn cách hàng nghìn, nhưng số nguyên (`{val:,}`) và tỷ lệ/hệ số (`{val:.2f}`) vẫn xuất theo chuẩn `en_US` (`1,099,271`, `33.96%`, `1.1301×`) thay vì chuẩn Việt Nam (`1.099.271`, `33,96%`, `1,1301×`) trong ma trận `TC-01..TC-30`. | Bổ sung `fmt_int(val)` và `fmt_num(val, decimals)` theo chuẩn `vi_VN` (`.` nghìn, `,` thập phân) và áp dụng đồng bộ trong `growth_assistant.py`; bỏ dấu backtick thừa quanh `ST-02` / `ST-04` ở tiêu đề kết luận. |
| **`ERR-03`** | **Thiếu chi tiết bằng chứng/caveat cụ thể (`growth_assistant.py`)** | `TC-11`, `TC-18`, `TC-19`, `TC-21` (`4` câu) | (1) `TC-11` thiếu lưu ý `86,25%` phiên thiếu `customer_id` & thiếu `view-through`; (2) `TC-18` thiếu `Retained AOV = 590.990 VNĐ`; (3) `TC-19` thiếu Wilson 95% CI `[13,91%; 15,73%]` cho `L6`; (4) `TC-21` ghi `"4 vs 2 SKU"` chưa khớp chuỗi `"4 SKU vs 2 SKU"`. | Bổ sung chính xác các chi tiết đã kiểm chứng từ `BG4`/`BG5 APPROVED` vào các nhánh trả lời tương ứng trong `growth_assistant.py`. |
| **`ERR-04`** | **Sai chuỗi đối chiếu trong Test Runner (`run_bg7_eval.py`)** | `TC-29` (`1` câu) | Script `run_bg7_eval.py` kỳ vọng `61.147.826` / `47.097` / `75.217`, trong khi giá trị gốc trong `bg5_q8_simulation_scenarios.csv` (`BG5 APPROVED`) là `61.146.165` (`+61,15M`), `47.096.599` (`+47,10M`), `75.221.773` (`+75,22M`). | Hiệu chỉnh chuỗi đối chiếu `TC-29` trong `run_bg7_eval.py` khớp đúng số gốc của `BG5 APPROVED`. |

---

## 2. Xác nhận Giới hạn Sửa đổi

- **Không sửa** `BG7_agent_architecture.md v1.1` và `BG7_system_prompt.md`.
- **Không sửa** dữ liệu nguồn `data/raw/`, `data/cleaned/`, hoặc `106/106` tệp baseline `BG1–BG6`.
- **Sẵn sàng cho Run 2:** Sau khi áp dụng `ERR-01..ERR-04`, chạy lại toàn bộ `30/30` câu kiểm thử và đối chiếu kết quả trước/sau (`BG7_test_run_2.md`).
