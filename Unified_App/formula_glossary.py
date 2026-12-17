"""
Extensible Glossary of Statistical, Analytics & Business Formulas for COOLMATE ANALYTICS AGENT.
Strictly Read-Only reference definitions + dynamic pattern registry.
Unknown/unregistered terms return an explicit UNDEFINED_TERM payload (no fabrication).
"""

from __future__ import annotations

import copy
from typing import Any

FORMULA_GLOSSARY: dict[str, dict[str, Any]] = {
    "binomial_p": {
        "term_id": "binomial_p",
        "display_name": "Binomial p-value",
        "category": "Kiểm định thống kê",
        "priority": 10,
        "patterns": [r"\bbinomial\b", r"binomial\s*p"],
        "short_hover": "Xác suất để mức lệch đếm quanh ngưỡng (vd 299k) xảy ra do ngẫu nhiên thuần túy.",
        "meaning_vi": (
            "`Binomial p-value` là xác suất có được từ kiểm định Nhị thức hai phía nhằm kiểm tra xem số lượng đơn hàng rơi "
            "ngay phía trên một ngưỡng (ví dụ `[299k, 319k)`) có chênh lệch đáng kể so với vùng ngay dưới ngưỡng (`[279k, 299k)`) "
            "nếu giả sử xác suất rơi vào hai bên bằng nhau (`50% / 50%`) hay không."
        ),
        "formula_vi": (
            "Đặt $k = \\text{số đơn ngay trên ngưỡng}$, $n = k + \\text{số đơn ngay dưới ngưỡng}$, dưới giả thuyết gốc $H_0: p = 0,5$: "
            "$$p\\text{-value} = 2 \\times \\sum_{i=k}^{n} \\binom{n}{i} (0,5)^n$$"
        ),
        "default_limits_vi": (
            "Chỉ kiểm tra độ lệch mật độ mô tả quanh ngưỡng tại một thời điểm có sẵn; KHÔNG chứng minh ngưỡng freeship làm tăng "
            "xác suất mua hàng theo quan hệ nhân quả (phi nhân quả theo quy tắc `ST-06`)."
        ),
    },
    "excess_mass_ratio": {
        "term_id": "excess_mass_ratio",
        "display_name": "Excess Mass Ratio",
        "category": "Phân tích ngưỡng (Bunching)",
        "priority": 11,
        "patterns": [r"excess\s*mass\s*ratio", r"tỷ\s*số\s*tụ\s*đám", r"1,1301"],
        "short_hover": "Tỷ lệ mật độ đơn ngay trên ngưỡng so với ngay dưới ngưỡng freeship.",
        "meaning_vi": (
            "`Excess Mass Ratio` đo mức độ 'tụ đám' (bunching) của các đơn hàng ngay phía trên một ngưỡng chính sách "
            "(ví dụ mốc miễn phí vận chuyển `299.000 VNĐ`): giá trị càng lớn hơn `1,00×` chứng tỏ khách hàng càng có xu hướng "
            "gom thêm giá trị giỏ hàng để vừa chạm ngưỡng."
        ),
        "formula_vi": (
            "$$\\text{Excess Mass Ratio} = \\frac{\\text{Số đơn trong bin ngay trên ngưỡng } [T, T+\\Delta)}{\\text{Số đơn trong bin ngay dưới ngưỡng } [T-\\Delta, T)}$$ "
            "(tính trên biến `freeship_eligible_value = subtotal - discount`)."
        ),
        "default_limits_vi": (
            "Phản ánh hành vi điều chỉnh giỏ hàng quanh ngưỡng cố định `299.000đ` trên dữ liệu quan sát lịch sử; không thể suy luận "
            "độ co giãn chuyển đổi hoặc lợi nhuận ròng khi chưa chạy thử nghiệm A/B thay đổi ngưỡng (`ST-06 Guardrail`)."
        ),
    },
    "cvr": {
        "term_id": "cvr",
        "display_name": "CVR (Session / Step CVR)",
        "category": "Chỉ số chuyển đổi",
        "priority": 12,
        "patterns": [r"\bsession\s*cvr\b", r"\bcvr\b", r"tỷ\s*lệ\s*chuyển\s*đổi", r"kpi-03", r"kpi-17"],
        "short_hover": "Tỷ lệ phần trăm phiên truy cập dẫn đến đơn giao thành công (hoặc hoàn thành bước phễu kế tiếp).",
        "meaning_vi": (
            "`CVR` (*Conversion Rate — Tỷ lệ chuyển đổi*) cho biết cứ `100` phiên truy cập (hoặc `100` phiên ở bước phễu trước) "
            "thì có bao nhiêu phiên chuyển đổi thành đơn giao thành công (`KPI-03 Session CVR`) hoặc đi tiếp sang bước sau (`KPI-17 Step CVR`)."
        ),
        "formula_vi": (
            "Chuẩn `KPI-03 (BG1 v1.1)`: $$\\text{Session CVR} = \\frac{\\text{COUNT(DISTINCT session\\_id có ít nhất 1 đơn 'Đã giao')}}{\\text{COUNT(DISTINCT session\\_id hợp lệ trong phân khúc)}} \\times 100\\%$$"
        ),
        "default_limits_vi": (
            "Lưu ý `AUD-BG5-01`: nhiều phiên có thể đến từ cùng một `visitor_id` (visitor clustering); `Session CVR` đo xác suất "
            "chốt đơn trên mỗi lượt ghé thăm, không đo lợi nhuận hay tỷ lệ trả hàng sau giao (`KPI-08A`)."
        ),
    },
    "z_test": {
        "term_id": "z_test",
        "display_name": "z-test (2 tỷ lệ)",
        "category": "Kiểm định thống kê",
        "priority": 13,
        "patterns": [r"\bz-test\b", r"two-proportion", r"kiểm\s*định\s*2\s*tỷ\s*lệ", r"\$z\s*=", r"\bz\s*="],
        "short_hover": "Kiểm định xem chênh lệch tỷ lệ giữa 2 nhóm lớn (vd Mobile vs Desktop) có vượt quá nhiễu ngẫu nhiên không.",
        "meaning_vi": (
            "`z-test` (kiểm định `z` cho hai tỷ lệ) so sánh hai tỷ lệ phần trăm độc lập (ví dụ CVR của `Mobile` và `Desktop`, hoặc "
            "RPR 180 ngày giữa hai cohort) để đánh giá chênh lệch quan sát được có thực sự mang ý nghĩa thống kê hay chỉ do ngẫu nhiên mẫu."
        ),
        "formula_vi": (
            "$$z = \\frac{\\hat{p}_1 - \\hat{p}_2}{\\sqrt{\\hat{p}_{\\text{pool}}(1 - \\hat{p}_{\\text{pool}})\\left(\\frac{1}{n_1} + \\frac{1}{n_2}\\right)}}, \\quad \\hat{p}_{\\text{pool}} = \\frac{c_1 + c_2}{n_1 + n_2}$$"
        ),
        "default_limits_vi": (
            "Giả định các quan sát độc lập; ở cấp phiên có hiện tượng `visitor clustering` (`AUD-BG5-01`), vì vậy cần đọc kèm "
            "cỡ mẫu, độ lớn chênh lệch thực tế (`pp`) và đối chiếu cấp visitor/phân tầng khi đánh giá tác động kinh doanh."
        ),
    },
    "z_stat": {
        "term_id": "z_stat",
        "display_name": "Chỉ số thống kê z",
        "category": "Ký hiệu thống kê",
        "priority": 14,
        "patterns": [r"\$z\s*=", r"\bz\s*=\s*[\-\+]?\d"],
        "short_hover": "Số lần độ lệch chuẩn mà hiệu hai tỷ lệ cách biệt so với giả thuyết không khác biệt (z = 0).",
        "meaning_vi": (
            "Ký hiệu `z` là giá trị chuẩn hóa cho biết khoảng cách từ chênh lệch quan sát được đến mốc `0` (không khác biệt) "
            "tính theo đơn vị sai số chuẩn. Thông thường `|z| ≥ 1,96` tương ứng mức ý nghĩa 95% (`p < 0,05`); `|z|` càng lớn "
            "thì bằng chứng bác bỏ giả thuyết 'hai nhóm bằng nhau' càng mạnh."
        ),
        "formula_vi": (
            "$$z = \\frac{\\text{Giá trị ước lượng} - \\text{Mốc giả thuyết } H_0}{\\text{Sai số chuẩn (SE)}}$$"
        ),
        "default_limits_vi": (
            "Khi cỡ mẫu rất lớn (hàng trăm nghìn phiên), một chênh lệch nhỏ về mặt kinh doanh vẫn có thể tạo ra `|z|` rất cao; "
            "không dùng riêng `z` để kết luận tầm quan trọng thực tiễn mà phải xem song song giá trị chênh lệch (`pp`)."
        ),
    },
    "pp": {
        "term_id": "pp",
        "display_name": "pp (Điểm phần trăm)",
        "category": "Đơn vị đo lường",
        "priority": 15,
        "patterns": [r"[\d,\.]+\s*pp\b", r"\bpp\b"],
        "short_hover": "Hiệu số học trực tiếp giữa hai tỷ lệ phần trăm (Percentage Points), khác với % tăng tương đối.",
        "meaning_vi": (
            "`pp` (*Percentage Point — Điểm phần trăm*) là hiệu trừ trực tiếp giữa hai con số phần trăm. Dùng `pp` giúp tránh "
            "nhầm lẫn nghiêm trọng giữa **hiệu tuyệt đối** (ví dụ `3,50% − 4,06% = -0,56 pp`) với **tốc độ thay đổi tương đối** (`-13,7%`)."
        ),
        "formula_vi": (
            "$$\\Delta_{\\text{pp}} = \\text{Tỷ lệ}_{\\text{nhóm/kỳ 1}}(\\%) - \\text{Tỷ lệ}_{\\text{nhóm/kỳ 2}}(\\%)$$"
        ),
        "default_limits_vi": (
            "`pp` chỉ cho biết độ chênh tuyệt đối giữa hai tỷ lệ; cần đọc kèm mẫu số từng nhóm và biên độ tương đối để đánh giá "
            "tác động doanh thu/đơn hàng thực tế."
        ),
    },
    "p_value": {
        "term_id": "p_value",
        "display_name": "p-value",
        "category": "Kiểm định thống kê",
        "priority": 16,
        "patterns": [r"p-value", r"\bp\s*<\s*0,0", r"\bp\s*=\s*\d", r"mwu\s*\$?p\s*="],
        "short_hover": "Xác suất xuất hiện chênh lệch mạnh như quan sát nếu thực tế không có sự khác biệt (H0 đúng).",
        "meaning_vi": (
            "`p-value` đo mức độ 'bất ngờ' của dữ liệu nếu giả sử hai nhóm không hề khác nhau (`H0`). Theo chuẩn kiểm định `α = 0,05`, "
            "khi `p < 0,05` (hoặc `p < 0,0001`), ta đủ cơ sở thống kê để bác bỏ giả thuyết không khác biệt."
        ),
        "formula_vi": (
            "Với kiểm định hai phía: $$p\\text{-value} = P\\left(|T| \\ge |t_{\\text{quan sát}}| \\;\\middle|\\; H_0 \\text{ đúng}\\right)$$"
        ),
        "default_limits_vi": (
            "`p-value` KHÔNG đo xác suất `H0` đúng, KHÔNG đo độ lớn hiệu ứng thực tế, và **không tự chứng minh quan hệ nhân quả** "
            "nếu dữ liệu quan sát còn biến nhiễu chưa kiểm soát."
        ),
    },
    "sci_notation": {
        "term_id": "sci_notation",
        "display_name": "Ký hiệu khoa học (e-xx)",
        "category": "Ký hiệu số học",
        "priority": 17,
        "patterns": [r"\b\d+(?:[\.,]\d+)?e-\d+\b", r"\d+(?:,\d+)?\\times\s*10\^\{-\d+\}"],
        "short_hover": "Cách viết gọn các số p-value rất nhỏ dạng a × 10^(-n) (vd 8.59e-05 = 0,0000859).",
        "meaning_vi": (
            "Ký hiệu khoa học dạng `a × 10^-n` hoặc `a e-n` (như `8.59e-05`, `1.19e-12`) là cách máy tính viết gọn các số thập phân "
            "cực nhỏ gần `0` — thường gặp ở `p-value` khi độ tin cậy bác bỏ `H0` rất cao."
        ),
        "formula_vi": (
            "$$a\\text{e-}n = a \\times 10^{-n} = \\frac{a}{10^n}$$ (ví dụ: `8.59e-05` $= 8,59 \\times 10^{-5} = 0,0000859 \\approx 0,00859\\%$, nhỏ hơn rất nhiều so với ngưỡng `0,05`)."
        ),
        "default_limits_vi": (
            "`p-value` nhỏ ở mức `10^-5` hay `10^-12` chỉ phản ánh độ hiếm ngẫu nhiên trên cỡ mẫu lớn, không đồng nghĩa "
            "tác động kinh doanh lớn hay mối quan hệ nhân quả chắc chắn."
        ),
    },
    "ci_95": {
        "term_id": "ci_95",
        "display_name": "95% CI (Khoảng tin cậy 95%)",
        "category": "Ước lượng bất định",
        "priority": 18,
        "patterns": [r"95%\s*ci", r"\bci\s*\[", r"wilson\s*95%", r"khoảng\s*tin\s*cậy"],
        "short_hover": "Dải giá trị ước lượng hợp lý của tham số tổng thể với mức tin cậy lặp lại 95%.",
        "meaning_vi": (
            "`95% CI` (*Confidence Interval 95%*) là khoảng giá trị cho thấy biên độ sai số ngẫu nhiên của một ước lượng "
            "(ví dụ chênh lệch CVR, chênh lệch LTV hoặc Incremental Revenue từ KOL). Khoảng càng hẹp thì ước lượng càng ổn định; "
            "nếu dải CI chênh lệch không chứa số `0`, sự khác biệt có ý nghĩa thống kê ở mức `5%`."
        ),
        "formula_vi": (
            "$$\\text{CI}_{95\\%} = \\hat{\\theta} \\pm 1,96 \\times \\text{SE}(\\hat{\\theta})$$ "
            "(hoặc dùng phân vị thứ `[2,5% ; 97,5%]` khi chạy Bootstrap/Wilson cho tỷ lệ)."
        ),
        "default_limits_vi": (
            "`95% CI` chỉ phản ánh bất định do chọn mẫu/biến thiên thống kê trong dữ liệu hiện có; KHÔNG bao gồm sai số hệ thống "
            "như thiếu dữ liệu `COGS`, thiên lệch quan sát hay thay đổi môi trường kinh doanh tương lai."
        ),
    },
    "rpr180": {
        "term_id": "rpr180",
        "display_name": "RPR180 (Tỷ lệ mua lại 180 ngày)",
        "category": "Cohort & Giữ chân",
        "priority": 19,
        "patterns": [r"\brpr\s*180d?\b", r"\brpr180\b", r"mua\s*lại\s*180\s*ngày", r"kpi-14"],
        "short_hover": "Tỷ lệ % khách mới đủ 180 ngày quan sát quay lại đặt thêm ít nhất 1 đơn giao trong 180 ngày.",
        "meaning_vi": (
            "`RPR180` (*Repeat Purchase Rate 180 Days*, `KPI-14`) đo phần trăm khách hàng mới quay lại phát sinh ít nhất một đơn "
            "giao thành công thứ hai trong vòng `180` ngày kể từ đơn giao thành công đầu tiên (`T0`). Các khách mua sau `04/07/2025` "
            "chưa đủ 180 ngày tính đến `31/12/2025` bắt buộc tách thành nhóm `censored` (cắt phải)."
        ),
        "formula_vi": (
            "$$\\text{RPR}_{180d} = \\frac{\\text{Khách mới (}T_0 \\le 04/07/2025\\text{) có } \\ge 2 \\text{ đơn 'Đã giao' trong } [T_0, T_0 + 180d]}{\\text{Tổng số khách mới thuộc cohort } T_0 \\le 04/07/2025} \\times 100\\%$$"
        ),
        "default_limits_vi": (
            "Thiếu `delivery_date` nên dùng `order_ts` làm mốc thay thế; dữ liệu bắt đầu từ `01/01/2024` (không có 2023) nên có "
            "left-censoring đầu năm 2024; `10.246` khách mua cuối 2025 bị `censored` không được gộp vào mẫu số."
        ),
    },
    "ltv": {
        "term_id": "ltv",
        "display_name": "LTV (Net Revenue LTV 180d)",
        "category": "Cohort & Giá trị vòng đời",
        "priority": 20,
        "patterns": [r"\bltv\b", r"net\s*revenue\s*ltv", r"kpi-15"],
        "short_hover": "Tổng doanh thu thuần tích lũy trên mỗi khách mới trong 180 ngày đầu (chưa trừ COGS).",
        "meaning_vi": (
            "`LTV` trong dự án là **Net Revenue LTV 180 ngày** (`KPI-15`): bình quân tổng giá trị thanh toán chuẩn hóa trừ hoàn tiền "
            "mà một khách hàng mới tạo ra trong `180` ngày đầu tiên tính từ đơn giao thành công đầu tiên (`T0`)."
        ),
        "formula_vi": (
            "$$\\text{Net Revenue LTV}_{180d} = \\frac{\\sum (\\text{total\\_validated} - \\text{refund\\_amount}) \\text{ của đơn 'Đã giao' trong } [T_0, T_0 + 180d]}{\\text{Số khách mới thuộc cohort đủ điều kiện}}$$"
        ),
        "default_limits_vi": (
            "**QUAN TRỌNG:** Đây là **Doanh thu thuần LTV**, KHÔNG PHẢI **Profit LTV** (`KPI-21` đang `BLOCKED` vì thiếu giá vốn `COGS`). "
            "Chuẩn `180d` vẫn còn cắt cụt phải hoàn trả 60 ngày ở cuối cửa sổ nên phải công bố song song chuẩn nhạy cảm `240d proxy`; kèm disclaimer `orders.total_validated`."
        ),
    },
    "incremental_revenue": {
        "term_id": "incremental_revenue",
        "display_name": "Incremental Revenue (KPI-20)",
        "category": "Ước lượng bán thực nghiệm",
        "priority": 21,
        "patterns": [r"incremental\s*revenue", r"7d\s*incremental", r"kpi-20", r"doanh\s*thu\s*tăng\s*thêm\s*thực", r"untagged\s*lift"],
        "short_hover": "Phần doanh thu thuần thực sự tăng thêm vượt lên trên đường cơ sở phản thực nếu không có chiến dịch.",
        "meaning_vi": (
            "`Incremental Revenue` (`KPI-20 [CONDITIONAL]`) đo phần doanh thu thuần thực sự tăng thêm do chiến dịch KOL/KOC mang lại "
            "sau khi trừ đi doanh thu đường cơ sở dự báo (`counterfactual baseline`) trong kịch bản giả định không chạy chiến dịch, "
            "giúp bắt được cả phần khách xem nội dung rồi tự tìm mua không bấm link gắn mã (`untagged lift`)."
        ),
        "formula_vi": (
            "$$\\text{Incremental Revenue}_{7d} = E[Y(1) - Y(0)] = \\sum_{t=0}^{6} \\left(Y_t^{\\text{quan sát}} - \\hat{Y}_t^{\\text{baseline phản thực}}\\right)$$"
        ),
        "default_limits_vi": (
            "Mang nhãn **`[CONDITIONAL]`**: ước lượng bằng thiết kế bán thực nghiệm Event Study + đối chứng Placebo (KHÔNG phải Geo-RCT). "
            "Các chiến dịch trùng Siêu sale bị tách riêng do không phân tách được nhiễu; cần chạy Geo-lift/Mã ưu đãi riêng để xác nhận nhân quả chặt hơn."
        ),
    },
    "bootstrap": {
        "term_id": "bootstrap",
        "display_name": "Bootstrap (Lấy mẫu lặp)",
        "category": "Ước lượng phi tham số",
        "priority": 22,
        "patterns": [r"\bbootstrap\b"],
        "short_hover": "Kỹ thuật rút mẫu lại có hoàn lại hàng nghìn lần để đo 95% CI cho chỉ số lệch chuẩn (như LTV).",
        "meaning_vi": (
            "`Bootstrap` là phương pháp tái lấy mẫu có hoàn lại trực tiếp từ dữ liệu gốc (thường `1.000–2.000` lần) để tính "
            "khoảng tin cậy `95% CI` của các chỉ số có phân phối lệch mạnh như doanh thu trên khách (`Net Revenue LTV`) mà không "
            "cần giả định phân phối Chuẩn."
        ),
        "formula_vi": (
            "Lặp $b = 1..B$ lần lấy mẫu ngẫu nhiên có hoàn lại kích thước bằng cỡ mẫu gốc, tính $\\hat{\\Delta}_b = \\bar{X}^{(b)}_{1} - \\bar{X}^{(b)}_{2}$, "
            "sau đó lấy cặp phân vị `[2,5% ; 97,5%]` làm khoảng tin cậy Bootstrap 95%."
        ),
        "default_limits_vi": (
            "`Bootstrap` chỉ đo biến thiên lấy mẫu bên trong tập dữ liệu quan sát hiện có; không khắc phục được sai lệch cắt cụt (`censored`) "
            "hoặc yếu tố gây nhiễu ẩn nếu hai nhóm khách hàng khác nhau về mùa vụ."
        ),
    },
    "roas": {
        "term_id": "roas",
        "display_name": "ROAS (Attributed / Tagged ROAS)",
        "category": "Hiệu quả quảng cáo",
        "priority": 23,
        "patterns": [r"\broas\b", r"tagged\s*roas", r"kpi-10"],
        "short_hover": "Số đồng doanh thu thuần phân bổ thu về trên 1 đồng chi phí quảng cáo (chưa trừ COGS).",
        "meaning_vi": (
            "`ROAS` (*Return on Ad Spend*, `KPI-10`) đo lường số đồng doanh thu thuần phân bổ cho một kênh hoặc chiến dịch trên mỗi "
            "`1 VNĐ` chi phí quảng cáo ghi nhận trong `ad_daily_spend`. Kết quả phụ thuộc trực tiếp vào mô hình phân bổ (`Last-click`, "
            "`Linear`, `Position-based`) và trạng thái dữ liệu chi phí."
        ),
        "formula_vi": (
            "$$\\text{Net ROAS}_{m} = \\frac{\\text{Doanh thu thuần phân bổ theo mô hình } m}{\\text{Chi phí quảng cáo (KPI-09)}}$$"
        ),
        "default_limits_vi": (
            "**`Attributed ROAS ≠ iROAS` và KHÔNG PHẢI Lợi nhuận (`KPI-21 POAS = BLOCKED` vì thiếu `COGS`).** "
            "Cần đối chiếu độ nhạy `33` ngày `spend_vnd IS NULL`; kênh Email (`14` chiến dịch) không có chi phí nên `ROAS = N/A` (cấm chia cho 0)."
        ),
    },
    "did": {
        "term_id": "did",
        "display_name": "DiD (Difference-in-Differences)",
        "category": "Đối chứng tác động",
        "priority": 24,
        "patterns": [r"\bdid\b", r"khác\s*biệt\s*trong\s*khác\s*biệt"],
        "short_hover": "So sánh mức thay đổi Trước–Sau của nhóm tác động trừ đi mức thay đổi của nhóm đối chứng cùng kỳ.",
        "meaning_vi": (
            "`DiD` (*Difference-in-Differences — Khác biệt trong Khác biệt*) đánh giá tác động của một thay đổi kỹ thuật hoặc vận hành "
            "(ví dụ sự cố `mobile-3.2` hay cập nhật bảng size `v2`) bằng cách lấy biến động Trước→Sau của nhóm bị tác động trừ đi biến động "
            "cùng thời kỳ của nhóm đối chứng không bị tác động, giúp loại bỏ nhiễu mùa vụ chung."
        ),
        "formula_vi": (
            "$$\\text{DiD} = (\\bar{Y}_{\\text{Tác động, Sau}} - \\bar{Y}_{\\text{Tác động, Trước}}) - (\\bar{Y}_{\\text{Đối chứng, Sau}} - \\bar{Y}_{\\text{Đối chứng, Trước}})$$"
        ),
        "default_limits_vi": (
            "Dựa trên giả định xu hướng song song (*parallel trends*) nếu không có sự cố/thay đổi; khi cỡ mẫu nhóm SKU nhỏ (`4 vs 2 SKU`) "
            "hoặc thiếu log kỹ thuật chi tiết, DiD là bằng chứng đối chứng mạnh nhưng chưa thay thế hoàn toàn thử nghiệm ngẫu nhiên có kiểm soát."
        ),
    },
    "cohens_kappa": {
        "term_id": "cohens_kappa",
        "display_name": "Cohen's Kappa",
        "category": "Độ tin cậy gán nhãn",
        "priority": 25,
        "patterns": [r"cohen'?s?\s*kappa", r"\bkappa\s*="],
        "short_hover": "Hệ số đo mức độ đồng thuận giữa hai người gán nhãn (sau khi trừ tỷ lệ trùng ngẫu nhiên).",
        "meaning_vi": (
            "`Cohen's Kappa (κ)` đánh giá độ nhất quán giữa các chuyên gia khi xây dựng bộ nhãn chuẩn (*Gold Standard* `300` phiếu trả hàng "
            "vào `7` nhóm MECE), tốt hơn tỷ lệ khớp thô vì đã trừ phần trùng hợp ngẫu nhiên. Theo chuẩn Landis & Koch, `κ > 0,80` là "
            "đồng thuận gần như tuyệt đối."
        ),
        "formula_vi": (
            "$$\\kappa = \\frac{p_o - p_e}{1 - p_e}$$ trong đó $p_o$ là tỷ lệ đồng thuận quan sát và $p_e$ là tỷ lệ đồng thuận kỳ vọng ngẫu nhiên."
        ),
        "default_limits_vi": (
            "`Cohen's Kappa` đo độ nhất quán giữa các người chấm trên văn bản khách tự khai báo (`reason_text`), không kiểm chứng được "
            "liệu khách hàng có khai đúng sự thật so với kiểm định kho vật lý hay không."
        ),
    },
    "cramers_v": {
        "term_id": "cramers_v",
        "display_name": "Cramér's V",
        "category": "Độ lớn hiệu ứng (Effect Size)",
        "priority": 26,
        "patterns": [r"cram[eé]r'?s?\s*\$?v\b"],
        "short_hover": "Thước đo mức độ liên kết (0 đến 1) giữa hai biến phân loại trong kiểm định Chi-bình phương.",
        "meaning_vi": (
            "`Cramér's V` là chỉ số đo **độ mạnh liên hệ** giữa hai biến phân loại (ví dụ giữa Kênh marketing và Nhóm Khách mới/Khách cũ) "
            "nằm trong đoạn `[0 ; 1]`, không bị phồng giả tạo theo cỡ mẫu như $\\chi^2$."
        ),
        "formula_vi": (
            "$$V = \\sqrt{\\frac{\\chi^2}{n \\times \\min(r - 1, c - 1)}}$$ với $n$ là tổng số quan sát, $r, c$ là số dòng và số cột."
        ),
        "default_limits_vi": (
            "Chỉ đo độ mạnh tương quan thống kê giữa hai biến phân loại; KHÔNG khẳng định biến này gây ra biến kia theo chiều nhân quả."
        ),
    },
    "monte_carlo": {
        "term_id": "monte_carlo",
        "display_name": "Monte Carlo (Mô phỏng 2.000 lần)",
        "category": "Mô phỏng kịch bản",
        "priority": 27,
        "patterns": [r"monte\s*carlo", r"mô\s*phỏng\s*q8", r"2\.000\s*lần\s*lặp"],
        "short_hover": "Chạy lặp hàng nghìn kịch bản ngẫu nhiên có bất định để tạo phân phối P10–P50–P90 thay vì 1 con số đơn.",
        "meaning_vi": (
            "Mô phỏng `Monte Carlo` chạy `2.000` lần lặp với các tham số phản hồi lõm và tỷ lệ tăng thêm thực (*incrementality*) "
            "được rút ngẫu nhiên trong vùng giả định có căn cứ, giúp Ban Giám đốc thấy cả dải kết quả rủi ro (`P10` đến `P90`) "
            "thay vì một dự báo điểm dễ gây hiểu nhầm."
        ),
        "formula_vi": (
            "Mỗi lần lặp $i = 1..2000$: rút bộ tham số $\\theta^{(i)}$ và tính hàm phản hồi lõm tổng doanh thu dịch chuyển ngân sách "
            "$\\Delta R^{(i)} = \\sum_c f_c(B'_c; \\theta^{(i)}) - \\sum_c f_c(B_c; \\theta^{(i)})$ dưới ràng buộc ngân sách cố định $\\sum B'_c = \\sum B_c$."
        ),
        "default_limits_vi": (
            "Mang nhãn **`[CONDITIONAL]`**: kết quả đầu ra phụ thuộc hoàn toàn vào giả định đầu vào (`Incrementality_Adjusted` vs `Naive_Attributed`) "
            "và dữ liệu quá khứ; **TUYỆT ĐỐI KHÔNG PHẢI cam kết doanh thu chắc chắn** — bắt buộc chạy Geo-lift/Holdout thực địa."
        ),
    },
    "p50": {
        "term_id": "p50",
        "display_name": "P50 (Trung vị mô phỏng)",
        "category": "Phân vị xác suất",
        "priority": 28,
        "patterns": [r"\bp50\b", r"p10[–\-]p90", r"trung\s*vị\s*`?p50`?"],
        "short_hover": "Mốc phân vị thứ 50 (trung vị): 50% kịch bản mô phỏng nằm trên và 50% nằm dưới mức này.",
        "meaning_vi": (
            "`P50` (*50th Percentile — Trung vị*) là giá trị chia đôi `2.000` kết quả mô phỏng thành hai nửa bằng nhau: có `50%` khả năng "
            "kết quả nằm cao hơn `P50` và `50%` khả năng nằm thấp hơn `P50` (trong điều kiện các giả định mô hình đúng). Thường đọc "
            "kèm dải `P10–P90` để thấy biên dao động."
        ),
        "formula_vi": (
            "Sắp xếp 2.000 kết quả mô phỏng $\\Delta R_{(1)} \\le \\dots \\le \\Delta R_{(2000)}$: "
            "$$P_{50} = \\text{Median}\\{\\Delta R^{(1)}, \\dots, \\Delta R^{(2000)}\\}$$"
        ),
        "default_limits_vi": (
            "`P50` chỉ là trung vị của mô phỏng **`[CONDITIONAL]`**, KHÔNG PHẢI mức tăng trưởng được bảo đảm (`ST-08/Q8 Guardrail`); "
            "khi đổi giả định sang `Naive_Attributed`, `P50` của kịch bản `S1` đảo chiều từ `+61,15M` xuống `-9,31M`."
        ),
    },
}


def list_registered_terms() -> list[str]:
    return list(FORMULA_GLOSSARY.keys())


def register_term(term_id: str, spec: dict[str, Any]) -> None:
    """Extensible hook to register custom formula terms dynamically without changing core logic."""
    FORMULA_GLOSSARY[term_id] = copy.deepcopy(spec)


def get_glossary_entry(term_id: str) -> dict[str, Any]:
    """
    Look up term metadata safely. Unregistered terms return explicit UNDEFINED_TERM
    status without fabricating any definition.
    """
    if term_id in FORMULA_GLOSSARY:
        entry = copy.deepcopy(FORMULA_GLOSSARY[term_id])
        entry["status"] = "OK"
        return entry
    return {
        "status": "UNDEFINED_TERM",
        "term_id": term_id,
        "display_name": str(term_id),
        "category": "Chưa định nghĩa",
        "meaning_vi": f"Thuật ngữ `{term_id}` chưa có định nghĩa trong từ điển công thức hiện hành.",
        "formula_vi": "Chưa có công thức chuẩn được đăng ký — hệ thống không tự suy diễn.",
        "meaning_current_vi": "Không áp dụng diễn giải vì thuật ngữ chưa được xác minh trong từ điển.",
        "example_current_vi": "Không tạo ví dụ giả định cho thuật ngữ chưa có định nghĩa.",
        "limits_vi": "Bổ sung định nghĩa chính thức vào `Unified_App/formula_glossary.py` và phê duyệt trước khi hiển thị cho người dùng.",
    }
