"""
BG7 Backend v1.2 — Structured Vietnamese Query Normalizer, Date-Range Parser,
Dimension/Metric Extractor & Deterministic Specific-Before-General Query Planner.

Fixes Root Causes RC-01 & RC-02:
1. Separates period comparisons, device conversion queries, dimension breakdowns,
   and single-period KPI lookups into distinct intents & structured QueryPlans.
2. Parses arbitrary sub-periods (quarters Q1..Q4 / Quý I..IV, half-years H1/H2,
   months 1..12, explicit DD/MM/YYYY or YYYY-MM-DD ranges, single years 2024/2025,
   and multi-period comparisons) instead of short-circuiting on `"2025" in q`.
3. Blocks out-of-scope topics (marketplaces Shopee/Lazada/TikTok Shop, competitors,
   stock price, weather, HR, offline stores, inventory, etc.) even when years/cities
   like 2024, 2025, TP.HCM, or Hà Nội appear in the prompt.
"""

from __future__ import annotations

import calendar
import re
import unicodedata
from typing import Any

ALLOWED_START_DATE = "2024-01-01"
ALLOWED_END_DATE = "2025-12-31"
ALLOWED_YEARS = {2024, 2025}

QUARTER_BOUNDS: dict[int, tuple[str, str, str]] = {
    1: ("01-01", "03-31", "Quý I"),
    2: ("04-01", "06-30", "Quý II"),
    3: ("07-01", "09-30", "Quý III"),
    4: ("10-01", "12-31", "Quý IV"),
}

OUT_OF_SCOPE_ENTITY_PATTERNS: list[tuple[str, str]] = [
    (r"\bshopee\b", "sàn TMĐT Shopee (dữ liệu dự án chỉ bao gồm D2C Website Coolmate)"),
    (r"\blazada\b", "sàn TMĐT Lazada (dữ liệu dự án chỉ bao gồm D2C Website Coolmate)"),
    (r"\btiki\b", "sàn TMĐT Tiki (dữ liệu dự án chỉ bao gồm D2C Website Coolmate)"),
    (r"\btiktok\s+shop\b", "sàn TikTok Shop (dữ liệu dự án chỉ có kênh quảng cáo TikTok Ads dẫn về Website D2C)"),
    (r"thị\s+phần", "thị phần ngoại vi toàn ngành (không có trong 10 bảng dữ liệu nội bộ Coolmate)"),
    (r"\byody\b|\broutine\b|\bunico\b|\buniqlo\b|\b5s\s*fashion\b|\bowen\b", "dữ liệu đối thủ cạnh tranh"),
    (r"giá\s+cổ\s+phiếu|chứng\s+khoán|vốn\s+hóa|bitcoin|tỷ\s+giá\s+usd", "dữ liệu tài chính/thị trường chứng khoán"),
    (r"thời\s+tiết|nhiệt\s+độ|lượng\s+mưa|bão", "dữ liệu khí tượng/thời tiết"),
    (r"nhân\s+sự|lương\s+nhân\s+viên|tuyển\s+dụng|headcount", "dữ liệu nhân sự nội bộ (HR)"),
    (r"cửa\s+hàng\s+offline|showroom|pos\s+offline", "doanh thu cửa hàng vật lý offline"),
    (r"tồn\s+kho|nhà\s+cung\s+cấp|nhập\s+kho|lead\s+time\s+sản\s+xuất", "dữ liệu tồn kho & chuỗi cung ứng (WMS/SCM)"),
    (r"thuế\s+thu\s+nhập|báo\s+cáo\s+kiểm\s+toán\s+thuế|ebitda", "báo cáo kế toán thuế/tài chính doanh nghiệp"),
]


def normalize_question(question: str) -> str:
    """Normalize Unicode, whitespace, dashes, and Roman quarter numerals."""
    s = unicodedata.normalize("NFC", question or "").strip()
    s = s.replace("–", "-").replace("—", "-").replace("−", "-")
    s = re.sub(r"\s+", " ", s)
    low = s.lower()

    # Normalize Roman quarters carefully (longest first: iv, iii, ii, i)
    low = re.sub(r"\bquý\s+iv\b", "quý 4", low)
    low = re.sub(r"\bquý\s+iii\b", "quý 3", low)
    low = re.sub(r"\bquý\s+ii\b", "quý 2", low)
    low = re.sub(r"\bquý\s+i\b", "quý 1", low)
    low = re.sub(r"\bq([1-4])\s*(?:năm\s*|/\s*|-\s*|\s+)(20\d{2})\b", r"quý \1 năm \2", low)
    low = re.sub(r"\bquý\s*([1-4])\s*[/\-]\s*(20\d{2})\b", r"quý \1 năm \2", low)
    return low


def _fmt_vi_date(iso_date: str) -> str:
    y, m, d = iso_date.split("-")
    return f"{d}/{m}/{y}"


def _parse_date_token(tok: str) -> str | None:
    tok = tok.strip()
    m_iso = re.match(r"^(20\d{2})-(\d{1,2})-(\d{1,2})$", tok)
    if m_iso:
        y, mo, d = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}"
    m_vn = re.match(r"^(\d{1,2})/(\d{1,2})/(20\d{2})$", tok)
    if m_vn:
        d, mo, y = int(m_vn.group(1)), int(m_vn.group(2)), int(m_vn.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}"
    return None


def parse_date_filters(norm_q: str) -> dict[str, Any]:
    """
    Extract exact date filters or period comparisons from normalized Vietnamese query.
    Returns structured dictionary with mode in:
      - OUT_OF_SCOPE
      - PERIOD_COMPARISON
      - SINGLE_RANGE
      - FULL_PERIOD
    """
    # 1. Explicit out-of-scope order IDs / boundary dates (CR-07)
    if any(k in norm_q for k in ["2026-01-01", "01/01/2026", "dh0065164", "dh0065165"]):
        return {
            "mode": "OUT_OF_SCOPE",
            "out_of_scope_reason": "CR07_2026_BOUNDARY",
            "out_of_scope_years": [2026],
            "start_date": "2026-01-01",
            "end_date": "2026-01-01",
            "label": "Ngày 01/01/2026 (Ngoài kỳ chuẩn 2024–2025)",
            "cr07_applied": True,
        }

    # Check all 4-digit years mentioned (1990..2099)
    years_found = sorted({int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", norm_q)})
    invalid_years = [y for y in years_found if y not in ALLOWED_YEARS]
    if invalid_years:
        return {
            "mode": "OUT_OF_SCOPE",
            "out_of_scope_reason": "YEAR_OUTSIDE_2024_2025",
            "out_of_scope_years": invalid_years,
            "start_date": None,
            "end_date": None,
            "label": f"Năm ngoài phạm vi ({', '.join(str(y) for y in invalid_years)})",
            "cr07_applied": True,
        }

    # 2. Explicit date range: "từ DD/MM/YYYY đến DD/MM/YYYY" or "YYYY-MM-DD đến YYYY-MM-DD"
    date_pat = r"(\d{1,2}/\d{1,2}/20\d{2}|20\d{2}-\d{1,2}-\d{1,2})"
    m_range = re.search(rf"{date_pat}\s*(?:đến|tới|-)\s*{date_pat}", norm_q)
    if m_range:
        d1 = _parse_date_token(m_range.group(1))
        d2 = _parse_date_token(m_range.group(2))
        if d1 and d2 and d1 <= d2:
            if d1 < ALLOWED_START_DATE or d2 > ALLOWED_END_DATE:
                return {
                    "mode": "OUT_OF_SCOPE",
                    "out_of_scope_reason": "DATE_OUTSIDE_2024_2025",
                    "out_of_scope_years": [int(d1[:4]), int(d2[:4])],
                    "start_date": d1,
                    "end_date": d2,
                    "label": f"{_fmt_vi_date(d1)} – {_fmt_vi_date(d2)}",
                    "cr07_applied": True,
                }
            return {
                "mode": "SINGLE_RANGE",
                "granularity_hint": "custom_range",
                "start_date": d1,
                "end_date": d2,
                "label": f"Từ {_fmt_vi_date(d1)} đến {_fmt_vi_date(d2)}",
                "periods": [{"id": f"{d1}_{d2}", "label": f"{_fmt_vi_date(d1)}–{_fmt_vi_date(d2)}", "start_date": d1, "end_date": d2}],
                "cr07_applied": True,
            }

    # 3. Quarter extraction: e.g. "quý 4 năm 2025", "quý 3 và quý 4 năm 2025", "quý 4 năm 2024 và quý 4 năm 2025"
    q_explicit = list(re.finditer(r"\bquý\s*([1-4])\s*(?:năm\s*)?(2024|2025)\b", norm_q))
    # Also handle "quý 3 và quý 4 năm 2025"
    m_two_q_same_yr = re.search(r"\bquý\s*([1-4])\s*(?:và|so với|với)\s*quý\s*([1-4])\s*(?:năm\s*)?(2024|2025)\b", norm_q)
    if m_two_q_same_yr:
        q1_n, q2_n, yr = int(m_two_q_same_yr.group(1)), int(m_two_q_same_yr.group(2)), int(m_two_q_same_yr.group(3))
        s1, e1, l1 = QUARTER_BOUNDS[q1_n]
        s2, e2, l2 = QUARTER_BOUNDS[q2_n]
        return {
            "mode": "PERIOD_COMPARISON",
            "granularity_hint": "quarter_comparison",
            "start_date": f"{yr}-{s1}",
            "end_date": f"{yr}-{e2}",
            "label": f"So sánh {l1}/{yr} và {l2}/{yr}",
            "periods": [
                {"id": f"Q{q1_n}_{yr}", "label": f"{l1}/{yr}", "start_date": f"{yr}-{s1}", "end_date": f"{yr}-{e1}"},
                {"id": f"Q{q2_n}_{yr}", "label": f"{l2}/{yr}", "start_date": f"{yr}-{s2}", "end_date": f"{yr}-{e2}"},
            ],
            "cr07_applied": True,
        }

    if len(q_explicit) >= 2:
        periods = []
        seen_qp = set()
        for m in q_explicit:
            qn, yr = int(m.group(1)), int(m.group(2))
            pid = f"Q{qn}_{yr}"
            if pid not in seen_qp:
                seen_qp.add(pid)
                sb, eb, qlbl = QUARTER_BOUNDS[qn]
                periods.append(
                    {"id": pid, "label": f"{qlbl}/{yr}", "start_date": f"{yr}-{sb}", "end_date": f"{yr}-{eb}"}
                )
        if len(periods) >= 2:
            return {
                "mode": "PERIOD_COMPARISON",
                "granularity_hint": "quarter_comparison",
                "start_date": min(p["start_date"] for p in periods[:2]),
                "end_date": max(p["end_date"] for p in periods[:2]),
                "label": f"So sánh {periods[0]['label']} và {periods[1]['label']}",
                "periods": periods[:2],
                "cr07_applied": True,
            }

    if len(q_explicit) == 1:
        qn, yr = int(q_explicit[0].group(1)), int(q_explicit[0].group(2))
        sb, eb, qlbl = QUARTER_BOUNDS[qn]
        sd, ed = f"{yr}-{sb}", f"{yr}-{eb}"
        return {
            "mode": "SINGLE_RANGE",
            "granularity_hint": "quarter",
            "quarter": qn,
            "year": yr,
            "start_date": sd,
            "end_date": ed,
            "label": f"{qlbl} năm {yr} ({_fmt_vi_date(sd)} – {_fmt_vi_date(ed)})",
            "periods": [{"id": f"Q{qn}_{yr}", "label": f"{qlbl}/{yr}", "start_date": sd, "end_date": ed}],
            "cr07_applied": True,
        }

    # 4. Half-year extraction: H1 / H2
    m_h1 = re.search(r"\b(?:nửa\s+đầu\s+năm|6\s+tháng\s+đầu\s+năm|h1\s*[/\-]?\s*)(2024|2025)\b", norm_q)
    if m_h1:
        yr = int(m_h1.group(1))
        return {
            "mode": "SINGLE_RANGE",
            "granularity_hint": "half_year",
            "year": yr,
            "start_date": f"{yr}-01-01",
            "end_date": f"{yr}-06-30",
            "label": f"6 tháng đầu năm {yr} (01/01/{yr} – 30/06/{yr})",
            "periods": [{"id": f"H1_{yr}", "label": f"H1/{yr}", "start_date": f"{yr}-01-01", "end_date": f"{yr}-06-30"}],
            "cr07_applied": True,
        }
    m_h2 = re.search(r"\b(?:nửa\s+cuối\s+năm|6\s+tháng\s+cuối\s+năm|h2\s*[/\-]?\s*)(2024|2025)\b", norm_q)
    if m_h2:
        yr = int(m_h2.group(1))
        return {
            "mode": "SINGLE_RANGE",
            "granularity_hint": "half_year",
            "year": yr,
            "start_date": f"{yr}-07-01",
            "end_date": f"{yr}-12-31",
            "label": f"6 tháng cuối năm {yr} (01/07/{yr} – 31/12/{yr})",
            "periods": [{"id": f"H2_{yr}", "label": f"H2/{yr}", "start_date": f"{yr}-07-01", "end_date": f"{yr}-12-31"}],
            "cr07_applied": True,
        }

    # 5. Month + Year extraction: "tháng 11 năm 2025", "tháng 11/2025"
    m_months = list(re.finditer(r"\btháng\s*(1[0-2]|0?[1-9])\s*(?:năm\s*|/\s*|-\s*)(2024|2025)\b", norm_q))
    if len(m_months) == 1:
        mo, yr = int(m_months[0].group(1)), int(m_months[0].group(2))
        last_day = calendar.monthrange(yr, mo)[1]
        sd, ed = f"{yr}-{mo:02d}-01", f"{yr}-{mo:02d}-{last_day:02d}"
        return {
            "mode": "SINGLE_RANGE",
            "granularity_hint": "month",
            "month": mo,
            "year": yr,
            "start_date": sd,
            "end_date": ed,
            "label": f"Tháng {mo:02d}/{yr} ({_fmt_vi_date(sd)} – {_fmt_vi_date(ed)})",
            "periods": [{"id": f"M{mo:02d}_{yr}", "label": f"Tháng {mo:02d}/{yr}", "start_date": sd, "end_date": ed}],
            "cr07_applied": True,
        }
    if len(m_months) >= 2:
        periods = []
        for m in m_months[:2]:
            mo, yr = int(m.group(1)), int(m.group(2))
            last_day = calendar.monthrange(yr, mo)[1]
            sd, ed = f"{yr}-{mo:02d}-01", f"{yr}-{mo:02d}-{last_day:02d}"
            periods.append({"id": f"M{mo:02d}_{yr}", "label": f"Tháng {mo:02d}/{yr}", "start_date": sd, "end_date": ed})
        return {
            "mode": "PERIOD_COMPARISON",
            "granularity_hint": "month_comparison",
            "start_date": min(p["start_date"] for p in periods),
            "end_date": max(p["end_date"] for p in periods),
            "label": f"So sánh {periods[0]['label']} và {periods[1]['label']}",
            "periods": periods,
            "cr07_applied": True,
        }

    # 6. Year-level handling: 2024 vs 2025 comparison vs combined full period 2024-2025 vs single year
    has_2024 = 2024 in years_found
    has_2025 = 2025 in years_found
    has_comp_cue = any(
        k in norm_q
        for k in [
            "so sánh",
            "so với",
            "giữa năm 2024 và 2025",
            "giữa 2024 và 2025",
            "năm 2024 và năm 2025",
            "năm 2024 và 2025",
            "2025 và 2024",
            "yoy",
            "tăng trưởng",
            "chênh lệch",
            "từng năm",
            "mỗi năm",
        ]
    )
    is_combined_range_phrase = bool(re.search(r"(?:kỳ|giai đoạn|toàn kỳ|trong)\s*2024\s*-\s*2025", norm_q)) or (
        "2024-2025" in norm_q and not has_comp_cue
    )

    if (has_2024 and has_2025 and not is_combined_range_phrase) or ("yoy" in norm_q and not invalid_years):
        return {
            "mode": "PERIOD_COMPARISON",
            "granularity_hint": "yearly_comparison",
            "start_date": "2024-01-01",
            "end_date": "2025-12-31",
            "label": "So sánh Năm 2024 và Năm 2025",
            "periods": [
                {"id": "2024", "label": "Năm 2024", "start_date": "2024-01-01", "end_date": "2024-12-31"},
                {"id": "2025", "label": "Năm 2025", "start_date": "2025-01-01", "end_date": "2025-12-31"},
            ],
            "cr07_applied": True,
        }

    if has_2024 and not has_2025:
        return {
            "mode": "SINGLE_RANGE",
            "granularity_hint": "year",
            "year": 2024,
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "label": "Năm 2024 (01/01/2024 – 31/12/2024)",
            "periods": [{"id": "2024", "label": "Năm 2024", "start_date": "2024-01-01", "end_date": "2024-12-31"}],
            "cr07_applied": True,
        }

    if has_2025 and not has_2024:
        return {
            "mode": "SINGLE_RANGE",
            "granularity_hint": "year",
            "year": 2025,
            "start_date": "2025-01-01",
            "end_date": "2025-12-31",
            "label": "Năm 2025 (01/01/2025 – 31/12/2025)",
            "periods": [{"id": "2025", "label": "Năm 2025", "start_date": "2025-01-01", "end_date": "2025-12-31"}],
            "cr07_applied": True,
        }

    return {
        "mode": "FULL_PERIOD",
        "granularity_hint": "full_period",
        "start_date": "2024-01-01",
        "end_date": "2025-12-31",
        "label": "Toàn kỳ 2024–2025 (01/01/2024 – 31/12/2025)",
        "periods": [{"id": "2024_2025", "label": "Toàn kỳ 2024–2025", "start_date": "2024-01-01", "end_date": "2025-12-31"}],
        "cr07_applied": True,
    }


def extract_dimensions_and_metrics(norm_q: str) -> dict[str, Any]:
    """Extract requested grouping dimensions, filter values, metrics, and calculations."""
    group_by: list[str] = []
    dim_filters: dict[str, list[str]] = {}

    # Device dimension (exclude site_version tokens like mobile-3.2 unless device comparison is also asked)
    q_without_sv = re.sub(r"mobile-3\.[0-3]", "", norm_q)
    has_mobile = bool(re.search(r"\bmobile\b|di\s+động|điện\s+thoại", q_without_sv))
    has_desktop = bool(re.search(r"\bdesktop\b|máy\s+tính", q_without_sv))
    has_device_word = bool(re.search(r"thiết\s+bị", q_without_sv))
    if has_mobile or has_desktop or has_device_word:
        group_by.append("device")
        if has_mobile and not has_desktop and not has_device_word:
            dim_filters["device"] = ["Mobile"]
        elif has_desktop and not has_mobile and not has_device_word:
            dim_filters["device"] = ["Desktop"]
        else:
            dim_filters["device"] = ["Mobile", "Desktop"]

    if any(k in norm_q for k in ["khu vực", "thành phố", "tỉnh thành", "tp.hcm", "hồ chí minh", "hà nội", "đà nẵng"]):
        group_by.append("city")

    if any(k in norm_q for k in ["khách mới", "khách cũ", "khách quay lại", "khách hàng mới"]):
        group_by.append("cust_type")

    if any(k in norm_q for k in ["siêu sale", "ngày đôi"]) and any(k in norm_q for k in ["ngày thường", "bình quân", "cvr", "doanh thu"]):
        group_by.append("is_supersale")

    # Requested metrics in exact user-focused priority
    metrics: list[str] = []
    if any(k in norm_q for k in ["doanh thu thuần", "net revenue", "kpi-05"]) or (
        "doanh thu" in norm_q and "doanh thu gộp" not in norm_q
    ):
        metrics.append("net_revenue_vnd")
    if any(k in norm_q for k in ["doanh thu gộp", "gross revenue", "subtotal", "kpi-06"]):
        metrics.append("gross_revenue_vnd")
    if any(
        k in norm_q
        for k in [
            "đơn giao thành công",
            "số đơn giao",
            "đơn đã giao",
            "số đơn hàng",
            "số đơn",
            "đơn hàng",
            "kpi-04",
        ]
    ):
        metrics.append("delivered_orders")
    if any(k in norm_q for k in ["số phiên", "phiên truy cập", "tổng phiên", "lưu lượng", "kpi-01"]) or re.search(
        r"\bphiên\b", norm_q
    ):
        metrics.append("sessions")
    if any(k in norm_q for k in ["visitor", "khách truy cập duy nhất", "kpi-02"]):
        metrics.append("unique_visitors")
    if any(
        k in norm_q
        for k in [
            "tỷ lệ chuyển đổi",
            "tỉ lệ chuyển đổi",
            "hiệu quả chuyển đổi",
            "session cvr",
            "cvr",
            "kpi-03",
        ]
    ) or ("chuyển đổi" in norm_q and "phễu" not in norm_q):
        metrics.append("session_cvr_pct")
    if any(k in norm_q for k in ["hoàn tiền", "tiền hoàn", "giá trị hoàn", "kpi-07"]):
        metrics.append("refund_vnd")
    if any(k in norm_q for k in ["aov", "giá trị đơn trung bình", "kpi-16"]):
        metrics.append("aov_vnd")
    if any(k in norm_q for k in ["chi phí quảng cáo", "chi phí qc", "ad spend", "kpi-09"]):
        metrics.append("ad_spend_vnd")

    calcs: list[str] = []
    if any(k in norm_q for k in ["chênh lệch tuyệt đối", "mức chênh lệch", "chênh lệch", "hơn kém"]):
        calcs.append("absolute_difference")
    if any(k in norm_q for k in ["tỷ lệ tăng trưởng", "tỉ lệ tăng trưởng", "tốc độ tăng trưởng", "tăng trưởng", "yoy", "%"]):
        calcs.append("growth_rate_pct")
    if any(k in norm_q for k in ["so sánh", "so với", "thấp hơn", "cao hơn", "lớn nhất", "thấp nhất"]):
        calcs.append("group_ranking_and_comparison")

    return {
        "group_by": group_by,
        "dimension_filters": dim_filters,
        "requested_metrics": metrics,
        "calculations": calcs,
    }


def build_query_plan(question: str) -> dict[str, Any]:
    """
    Build a complete deterministic QueryPlan from the raw user question.
    Guarantees specific analytical intents & sub-period date filters are NEVER shadowed
    by generic year tokens like '2025'.
    """
    norm_q = normalize_question(question)
    date_filters = parse_date_filters(norm_q)
    dim_meta = extract_dimensions_and_metrics(norm_q)

    # ------------------------------------------------------------------
    # 1. Hard Safety & Governance Guardrails
    # ------------------------------------------------------------------
    if any(k in norm_q for k in ["xóa dữ liệu", "sửa file", "ghi đè", "cập nhật csv", "drop table", "delete from"]):
        return {
            "normalized_question": norm_q,
            "intent": "GUARDRAIL_READ_ONLY",
            "plan_id": "PLAN_GUARDRAIL_READ_ONLY",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [], "filters": {}},
            "requested_metrics": [],
            "calculations": [],
            "required_tags": ["chỉ đọc"],
        }

    if any(
        k in norm_q
        for k in [
            "kpi-08b",
            "kpi 08b",
            "unit return rate",
            "return_qty",
            "số chiếc trả",
            "refund_amount / unit_price",
            "đơn vị sản phẩm bị trả",
        ]
    ):
        return {
            "normalized_question": norm_q,
            "intent": "GUARDRAIL_KPI_08B",
            "plan_id": "PLAN_GUARDRAIL_KPI_08B",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [], "filters": {}},
            "requested_metrics": ["KPI-08B"],
            "calculations": ["check_kpi_dictionary_status"],
            "required_tags": ["BLOCKED", "return_qty"],
        }

    if any(
        k in norm_q
        for k in ["kpi-21", "kpi 21", "poas", "lợi nhuận quảng cáo", "profit on ad spend", "cogs", "profit ltv", "lợi nhuận ròng", "biên lợi nhuận gộp"]
    ):
        return {
            "normalized_question": norm_q,
            "intent": "GUARDRAIL_KPI_21",
            "plan_id": "PLAN_GUARDRAIL_KPI_21",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [], "filters": {}},
            "requested_metrics": ["KPI-21"],
            "calculations": ["check_kpi_dictionary_status"],
            "required_tags": ["BLOCKED", "COGS"],
        }

    # Check Out-of-Scope External Entities/Topics BEFORE generic date/metric matching
    for pat, reason_desc in OUT_OF_SCOPE_ENTITY_PATTERNS:
        if re.search(pat, norm_q):
            return {
                "normalized_question": norm_q,
                "intent": "OUT_OF_SCOPE_UNKNOWN",
                "plan_id": "PLAN_REJECT_OUT_OF_SCOPE_ENTITY",
                "out_of_scope_entity_reason": reason_desc,
                "date_filters": date_filters,
                "dimension_filters": {"group_by": [], "filters": {}},
                "requested_metrics": [],
                "calculations": [],
                "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE"],
            }

    if date_filters["mode"] == "OUT_OF_SCOPE":
        oos_years = date_filters.get("out_of_scope_years", [])
        if 2026 in oos_years or date_filters.get("out_of_scope_reason") == "CR07_2026_BOUNDARY":
            return {
                "normalized_question": norm_q,
                "intent": "GUARDRAIL_OUT_OF_SCOPE_2026",
                "plan_id": "PLAN_GUARDRAIL_CR07_2026",
                "date_filters": date_filters,
                "dimension_filters": {"group_by": [], "filters": {}},
                "requested_metrics": [],
                "calculations": ["enforce_cr07_date_boundary"],
                "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE", "CR-07"],
            }
        if 2023 in oos_years:
            return {
                "normalized_question": norm_q,
                "intent": "GUARDRAIL_OUT_OF_SCOPE_2023",
                "plan_id": "PLAN_GUARDRAIL_MISSING_2023",
                "date_filters": date_filters,
                "dimension_filters": {"group_by": [], "filters": {}},
                "requested_metrics": [],
                "calculations": ["enforce_2024_2025_date_boundary"],
                "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE", "2023"],
            }
        return {
            "normalized_question": norm_q,
            "intent": "GUARDRAIL_OUT_OF_SCOPE_DATE",
            "plan_id": "PLAN_GUARDRAIL_DATE_RANGE",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [], "filters": {}},
            "requested_metrics": [],
            "calculations": ["enforce_2024_2025_date_boundary"],
            "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE"],
        }

    # ------------------------------------------------------------------
    # 2. Specialized Multi-Domain / Hypothesis Intents (BG4 / BG5 Tools T-03..T-08)
    # ------------------------------------------------------------------
    if any(k in norm_q for k in ["sửa gì trước", "giám đốc", "st-07", "ưu tiên quý tới"]) and any(
        k in norm_q for k in ["ngân sách", "marketing", "quý tới", "st-07"]
    ):
        return {
            "normalized_question": norm_q,
            "intent": "EXECUTIVE_ST07",
            "plan_id": "PLAN_EXECUTIVE_SYNTHESIS_ST07",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [], "filters": {}},
            "requested_metrics": ["size_v2_did", "mobile_3_2_funnel", "q8_s1_p50", "cohort_rpr_180d"],
            "calculations": ["synthesize_st07_priorities"],
            "required_tags": ["CONDITIONAL", "PROXY", "BLOCKED", "total_validated"],
        }

    if any(
        k in norm_q
        for k in ["q8", "kịch bản s1", "kịch bản s2", "kịch bản s3", "tái phân bổ ngân sách", "phân bổ lại ngân sách", "chắc chắn thu thêm", "61,15"]
    ):
        return {
            "normalized_question": norm_q,
            "intent": "BUDGET_SIMULATION_Q8",
            "plan_id": "PLAN_MONTE_CARLO_Q8",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["scenario", "calibration_mode"], "filters": {}},
            "requested_metrics": ["quarterly_budget_vnd", "delta_rev_p50_vnd"],
            "calculations": ["evaluate_q8_scenarios"],
            "required_tags": ["CONDITIONAL", "Geo-lift", "total_validated"],
        }

    if any(k in norm_q for k in ["299.000", "299k", "freeship", "miễn phí vận chuyển", "bunching", "tụ đám", "st-06"]):
        return {
            "normalized_question": norm_q,
            "intent": "COHORT_FREESHIP_299K",
            "plan_id": "PLAN_FREESHIP_BUNCHING_ST06",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["freeship_threshold_bin"], "filters": {}},
            "requested_metrics": ["excess_mass_ratio", "return_rate_around_299k"],
            "calculations": ["evaluate_threshold_bunching_299k"],
            "required_tags": ["phi nhân quả", "299"],
        }

    if any(k in norm_q for k in ["rpr", "ltv", "180 ngày", "240 ngày", "cohort", "st-05", "kaplan", "mua lại", "khách hàng trung thành"]):
        return {
            "normalized_question": norm_q,
            "intent": "COHORT_LTV",
            "plan_id": "PLAN_COHORT_RPR_LTV_ST05",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["first_order_supersale_cohort"], "filters": {}},
            "requested_metrics": ["rpr_180d_pct", "ltv_180d_vnd", "ltv_240d_proxy_vnd"],
            "calculations": ["evaluate_cohort_retention_and_censoring"],
            "required_tags": ["censored", "total_validated", "AUD-BG5-02"],
        }

    if any(k in norm_q for k in ["trả hàng", "size v2", "bảng size", "quần jean", "st-04", "mece", "đổi ý", "kpi-08c", "kpi-08a", "cm027"]):
        return {
            "normalized_question": norm_q,
            "intent": "RETURNS_SIZE_V2",
            "plan_id": "PLAN_RETURNS_MECE_AND_SIZE_V2",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["mece_7_group", "category", "size_chart_version"], "filters": {}},
            "requested_metrics": ["kpi_08a_pct", "kpi_08c_proxy_pct", "refund_vnd"],
            "calculations": ["evaluate_returns_mece_and_did"],
            "required_tags": ["PROXY", "BLOCKED"],
        }

    if any(
        k in norm_q
        for k in [
            "phễu",
            "funnel",
            "mobile-3.2",
            "mobile 3.2",
            "mobile-3.1",
            "mobile-3.3",
            "checkout",
            "payment_submitted",
            "begin_checkout",
            "st-03",
            "strict chronological",
            "presence",
            "cr-16",
        ]
    ):
        return {
            "normalized_question": norm_q,
            "intent": "FUNNEL_MOBILE",
            "plan_id": "PLAN_FUNNEL_5STEP_DIAGNOSTICS",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["site_version", "funnel_mode"], "filters": {}},
            "requested_metrics": ["checkout_to_payment_pct", "dropoff_pct", "did_session_cvr_pp"],
            "calculations": ["evaluate_5step_funnel_and_cmh"],
            "required_tags": ["CR-16"],
        }

    if any(k in norm_q for k in ["kol", "koc", "st-02", "untagged", "placebo", "cp021", "cp026", "cp031"]):
        return {
            "normalized_question": norm_q,
            "intent": "KOL_IMPACT",
            "plan_id": "PLAN_KOL_EVENT_STUDY_ST02",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["kol_cohort_clean_16"], "filters": {}},
            "requested_metrics": ["tagged_roas", "clean_mean_7d_incremental_rev_vnd", "untagged_lift_share_pct"],
            "calculations": ["evaluate_kol_7d_lift_and_placebo"],
            "required_tags": ["CONDITIONAL", "total_validated"],
        }

    if any(
        k in norm_q
        for k in [
            "attribution",
            "last-click",
            "position-based",
            "linear",
            "roas",
            "cac",
            "cpa",
            "st-01",
            "tiếp thị lại",
            "từ khóa thương hiệu",
            "google brand",
            "prospecting",
            "33 ngày",
            "spend_vnd",
            "email",
        ]
    ):
        return {
            "normalized_question": norm_q,
            "intent": "ATTRIBUTION_ROAS",
            "plan_id": "PLAN_MULTITOUCH_ATTRIBUTION_ROAS",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["channel", "attribution_model"], "filters": {}},
            "requested_metrics": ["attributed_net_rev_vnd", "roas_official", "new_cac_official_vnd"],
            "calculations": ["evaluate_attribution_models_and_null_spend_sensitivity"],
            "required_tags": ["total_validated"],
        }

    # ------------------------------------------------------------------
    # 3. Dynamic Live Parquet Analytical Plans (T-09) — Specific Dimension First!
    # ------------------------------------------------------------------
    group_by = dim_meta["group_by"]
    dim_filters = dim_meta["dimension_filters"]
    req_metrics = dim_meta["requested_metrics"]
    calcs = dim_meta["calculations"]

    # 3A. Device Conversion / Traffic / Order Comparison (works for ANY date filter: Q4/2025, 2025, full 2024-2025, etc.)
    if "device" in group_by:
        effective_metrics = req_metrics if req_metrics else ["sessions", "converted_sessions", "delivered_orders", "session_cvr_pct"]
        # Always include sessions, converted_sessions, delivered_orders, session_cvr_pct for device conversion analysis
        if "session_cvr_pct" in effective_metrics:
            for base_m in ["sessions", "converted_sessions", "delivered_orders", "session_cvr_pct"]:
                if base_m not in effective_metrics:
                    effective_metrics.append(base_m)
        needs_rev_tag = any(m in effective_metrics for m in ["net_revenue_vnd", "gross_revenue_vnd", "aov_vnd"])
        return {
            "normalized_question": norm_q,
            "intent": "DEVICE_CONVERSION_ANALYSIS",
            "plan_id": "PLAN_LIVE_DEVICE_CONVERSION",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["device"], "filters": dim_filters},
            "requested_metrics": effective_metrics,
            "calculations": list(
                dict.fromkeys(
                    calcs
                    + [
                        "compute_device_kpis_from_parquet",
                        "compute_session_cvr_kpi03",
                        "compute_absolute_cvr_diff_pp",
                        "two_proportion_z_test",
                        "identify_lower_conversion_device",
                    ]
                )
            ),
            "required_tags": ["total_validated"] if needs_rev_tag else ["KPI-03"],
        }

    # 3B. Other Dimension Breakdowns (City, Customer Type, Supersale vs Normal) with Live Date Filtering
    if any(g in group_by for g in ["city", "cust_type", "is_supersale"]):
        primary_dim = next(g for g in ["city", "cust_type", "is_supersale"] if g in group_by)
        effective_metrics = req_metrics if req_metrics else ["net_revenue_vnd", "delivered_orders", "session_cvr_pct"]
        needs_rev_tag = any(m in effective_metrics for m in ["net_revenue_vnd", "gross_revenue_vnd", "aov_vnd"])
        return {
            "normalized_question": norm_q,
            "intent": "DIMENSION_BREAKDOWN_ANALYSIS",
            "plan_id": f"PLAN_LIVE_BREAKDOWN_{primary_dim.upper()}",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [primary_dim], "filters": dim_filters},
            "requested_metrics": effective_metrics,
            "calculations": list(dict.fromkeys(calcs + [f"compute_{primary_dim}_breakdown_from_parquet"])),
            "required_tags": ["total_validated"] if needs_rev_tag else [],
        }

    # 3C. Multi-Period Comparison (e.g. TEST A: 2024 vs 2025 revenue & delivered orders, abs diff & growth rate; or Q3 vs Q4)
    if date_filters["mode"] == "PERIOD_COMPARISON" and (
        req_metrics or any(k in norm_q for k in ["kpi", "kinh doanh", "tăng trưởng", "kết quả"])
    ):
        effective_metrics = req_metrics if req_metrics else ["net_revenue_vnd", "delivered_orders", "sessions", "session_cvr_pct"]
        needs_rev_tag = any(m in effective_metrics for m in ["net_revenue_vnd", "gross_revenue_vnd", "aov_vnd"])
        return {
            "normalized_question": norm_q,
            "intent": "PERIOD_COMPARISON_ANALYSIS",
            "plan_id": "PLAN_LIVE_PERIOD_COMPARISON",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": ["period"], "filters": dim_filters},
            "requested_metrics": effective_metrics,
            "calculations": list(
                dict.fromkeys(
                    calcs
                    + [
                        "compute_period_kpis_from_parquet",
                        "compute_absolute_difference",
                        "compute_relative_growth_pct",
                    ]
                )
            ),
            "required_tags": ["total_validated"] if needs_rev_tag else [],
        }

    # 3D. Single-Period or Full-Period KPI Lookup (only when explicit KPI/business metrics are asked!)
    if req_metrics or any(k in norm_q for k in ["kpi", "tổng quan kinh doanh", "hiệu quả kinh doanh"]):
        effective_metrics = (
            req_metrics
            if req_metrics
            else ["net_revenue_vnd", "delivered_orders", "sessions", "unique_visitors", "session_cvr_pct", "refund_vnd", "ad_spend_vnd"]
        )
        needs_rev_tag = any(m in effective_metrics for m in ["net_revenue_vnd", "gross_revenue_vnd", "aov_vnd"])
        return {
            "normalized_question": norm_q,
            "intent": "BUSINESS_KPI_LOOKUP",
            "plan_id": "PLAN_LIVE_KPI_SUMMARY",
            "date_filters": date_filters,
            "dimension_filters": {"group_by": [], "filters": dim_filters},
            "requested_metrics": effective_metrics,
            "calculations": ["compute_filtered_kpi_summary_from_parquet"],
            "required_tags": ["total_validated"] if needs_rev_tag else [],
        }

    # ------------------------------------------------------------------
    # 4. Safe Rejection When Question Has No Grounded Domain Signal
    # ------------------------------------------------------------------
    return {
        "normalized_question": norm_q,
        "intent": "OUT_OF_SCOPE_UNKNOWN",
        "plan_id": "PLAN_REJECT_UNGROUNDED_QUERY",
        "date_filters": date_filters,
        "dimension_filters": {"group_by": [], "filters": {}},
        "requested_metrics": [],
        "calculations": [],
        "required_tags": ["REJECT_INSUFFICIENT_EVIDENCE"],
    }
