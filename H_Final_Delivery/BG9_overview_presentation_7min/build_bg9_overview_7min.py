"""
BG9 Executive Overview Presentation Builder — 7-Minute Board Edition (9 Slides = 420 Seconds).
Target Audience: Board of Directors & Non-Technical Stakeholders.
Visual Design System:
  - 16:9 Widescreen (13.333" x 7.500"), pure white canvas (#FFFFFF), zero gradients, zero clutter.
  - Primary Navy: #142D4E | Accent Teal: #18A999 | Warning Soft Orange: #F2A65A.
  - Font: Arial (natively installed on Windows/Office), large boardroom-readable sizes.
  - Strictly reuses BG4-BG9 APPROVED metrics & real charts/diagrams/UI screenshots (zero analytics rerun, zero baseline edits).
Outputs:
  1. BG9_executive_overview_7min.pptx (with full 7-minute Vietnamese speaker notes embedded)
  2. BG9_overview_7min_script_and_notes.md (standalone presentation script & speaker notes)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT_DIR = Path(__file__).resolve().parent
ROOT_DIR = OUT_DIR.parent.parent

FONT_FAMILY = "Arial"

# Mandatory Executive Palette
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_NAVY = RGBColor(0x14, 0x2D, 0x4E)       # Primary #142D4E
C_TEAL = RGBColor(0x18, 0xA9, 0x99)       # Accent #18A999
C_WARN = RGBColor(0xF2, 0xA6, 0x5A)       # Warning #F2A65A

# Supporting Flat Neutral Tints (No Gradients)
C_NAVY_TINT = RGBColor(0xF4, 0xF7, 0xFA)
C_NAVY_BORDER = RGBColor(0xD3, 0xDF, 0xEC)
C_TEAL_TINT = RGBColor(0xEE, 0xF9, 0xF8)
C_TEAL_DARK = RGBColor(0x0E, 0x74, 0x69)
C_WARN_TINT = RGBColor(0xFF, 0xF7, 0xEF)
C_WARN_DARK = RGBColor(0x9A, 0x4E, 0x08)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x52, 0x62, 0x7A)
C_RULE = RGBColor(0xE2, 0xE8, 0xF0)


# Exact 9-Slide Timing & Vietnamese Speaker Notes (Sum = 420 seconds = 07:00; ~1,000 syllables = ~143 syllables/min)
SLIDE_SPECS = [
    {
        "num": 1,
        "title": "Giới thiệu Dự án",
        "duration_sec": 35,
        "window": "00:00 – 00:35",
        "headline": "Hệ thống phân tích dữ liệu và trợ lý AI khép kín giúp Coolmate ra quyết định tăng trưởng dựa trên bằng chứng kỳ 2024–2025.",
        "source": "BG1–BG9 APPROVED Baseline (132/132 tệp khóa SHA-256)",
        "notes": (
            "[00:35] Kính chào Ban Giám đốc. Trong 7 phút tới, tôi xin trình bày tổng quan dự án Coolmate Analytics Agent trên dữ liệu hai năm 2024–2025. "
            "Dự án xây dựng trọn gói từ kho dữ liệu sạch 4,52 triệu dòng, bảng điều khiển trực quan đến Trợ lý AI tiếng Việt, nhằm trả lời câu hỏi cốt lõi: "
            "Quý tới cần sửa lỗ hổng nào trước và phân bổ ngân sách quảng cáo ra sao. Lưu ý rằng doanh thu đang tính theo công thức đơn hàng chờ đối soát thực thu, "
            "và các chỉ số thiếu giá vốn được khóa minh bạch."
        ),
        "transition": "Mời Ban Giám đốc điểm lại bốn bài toán thực tế của Coolmate ở Slide 2.",
    },
    {
        "num": 2,
        "title": "Bài toán Kinh doanh",
        "duration_sec": 45,
        "window": "00:35 – 01:20",
        "headline": "Doanh thu năm 2025 tăng nhanh (+56,52%), nhưng tiền hoàn trả tăng gấp đôi tốc độ doanh thu (+115,30%) và cách đo quảng cáo cũ gây lệch ưu tiên.",
        "source": "BG1 Analysis Plan (Q3: ST-01..ST-07) & BG5 Executive Summary",
        "notes": (
            "[00:45] Khi mở rộng nhanh trong năm 2025, Coolmate đối mặt bốn thách thức lớn. Một là tiền hoàn trả tăng tới 115,30%, nhanh gấp đôi đà tăng doanh thu, "
            "cần làm rõ do khách đổi ý hay lỗi kích cỡ. Hai là điện thoại chiếm hơn 73% lượt xem nhưng tỷ lệ mua lại thấp hơn máy tính và từng sụt mạnh giữa năm 2025. "
            "Ba là cách chấm điểm quảng cáo theo cú nhấp cuối đang thiên vị các kênh nhắm vào khách quen, làm lu mờ vai trò mở khách mới của KOL. "
            "Bốn là khách mới từ dịp Siêu sale ít quay lại mua lần hai."
        ),
        "transition": "Slide 3 tóm tắt cách chúng tôi chuẩn hóa dữ liệu để giải quyết các câu hỏi này.",
    },
    {
        "num": 3,
        "title": "Dữ liệu và Giải pháp",
        "duration_sec": 45,
        "window": "01:20 – 02:05",
        "headline": "Làm sạch 4,53 triệu dòng dữ liệu không phá hủy bản gốc (0 nhân bản dòng) trước khi đưa lên Dashboard và Trợ lý AI chỉ đọc.",
        "source": "BG2 Data Discovery, BG3.2 Closure Report & BG8 v1.2 (PF-01)",
        "notes": (
            "[00:45] Chúng tôi tiếp nhận 10 bảng dữ liệu gốc cùng lịch sự kiện Việt Nam 731 ngày theo nguyên tắc làm sạch không xóa gốc. "
            "Hơn 10 nghìn dòng trùng hoàn toàn được tách riêng vào kho cách ly, giữ lại 4,52 triệu dòng sạch; đồng thời dùng bảng tổng hợp trung gian "
            "để khi ghép đơn hàng với phiếu trả không bị nhân đôi tiền hoàn. Những chỉ số thiếu dữ liệu gốc — như tỷ lệ trả theo chiếc KPI-08B hay lợi nhuận quảng cáo KPI-21 — "
            "đều được khóa cứng ở trạng thái BLOCKED, tuyệt đối không đoán mò trước khi đưa lên Dashboard và AI."
        ),
        "transition": "Trên nền dữ liệu sạch đó, kết quả kinh doanh hai năm hiện ra rõ ở Slide 4.",
    },
    {
        "num": 4,
        "title": "Kết quả Kinh doanh",
        "duration_sec": 45,
        "window": "02:05 – 02:50",
        "headline": "Coolmate đạt 36,59 tỷ VNĐ doanh thu thuần trên 61.919 đơn giao, nhưng cần kiểm soát đà tăng hoàn tiền và chất lượng khách mới dịp Siêu sale.",
        "source": "BG5 Q1 Business Performance & Q7 Cohort Retention (APPROVED)",
        "notes": (
            "[00:45] Giai đoạn 2024–2025, Coolmate giao thành công 61.919 đơn, đạt 36,59 tỷ đồng doanh thu thuần; riêng năm 2025 tăng trưởng 56,52%. "
            "Thành phố Hồ Chí Minh và Hà Nội chiếm hơn 64% doanh thu. Tuy nhiên có ba điểm cần lưu ý: tổng tiền hoàn trả đã lên tới 1,84 tỷ đồng; "
            "tỷ lệ chốt đơn trên điện thoại mới đạt 2,97% so với 3,61% trên máy tính; và dù ngày Siêu sale giúp doanh thu tăng gần gấp đôi, "
            "tỷ lệ khách mới quay lại sau 6 tháng chỉ đạt 19,61%, thấp hơn hẳn mức 28,77% của khách ngày thường."
        ),
        "transition": "Slide 5 lý giải cách nhìn đúng hiệu quả các kênh quảng cáo.",
    },
    {
        "num": 5,
        "title": "Hiệu quả Marketing",
        "duration_sec": 55,
        "window": "02:50 – 03:45",
        "headline": "Không nên nhân đôi ngân sách kênh Thương hiệu & Tiếp thị lại vì hơn 60% là khách cũ; Google từ khóa chung mở khách mới rẻ nhất (50.785 VNĐ).",
        "source": "BG4 Attribution & KOL Report, BG5 Q2 & Q4 (APPROVED)",
        "notes": (
            "[00:55] Nếu tính toàn bộ công bán hàng cho cú nhấp chuột cuối cùng — gọi là mô hình chạm cuối — thì Google thương hiệu và Tiếp thị lại trông hiệu quả nhất. "
            "Nhưng thực tế hơn 60% đến 66% doanh thu hai kênh này chỉ là khách quen mua lại. Khi chia đều công cho kênh dẫn khách lúc đầu và kênh chốt lúc cuối, "
            "Google từ khóa chung mới là kênh tìm khách mới rẻ nhất với chi phí gần 51 nghìn đồng một khách. Với kênh KOL, đơn gắn mã trực tiếp tuy thấp, "
            "nhưng trong 7 ngày sau 16 đợt lên bài không trùng Siêu sale, doanh thu tăng thêm trung bình 112,21 triệu đồng mỗi đợt — đây là ước lượng có điều kiện vì khách thường xem đánh giá rồi tự tìm mua. "
            "Lưu ý chúng ta chưa tính lợi nhuận ròng do thiếu giá vốn."
        ),
        "transition": "Trước khi chỉnh ngân sách, Slide 6 chỉ ra hai lỗ hổng nội bộ đang gây thất thoát trực tiếp.",
    },
    {
        "num": 6,
        "title": "Phễu Chuyển đổi và Trả hàng",
        "duration_sec": 55,
        "window": "03:45 – 04:40",
        "headline": "Hai điểm rò rỉ lớn nhất nằm ở nội bộ: bản cập nhật mobile-3.2 làm rơi -19,47 điểm % bước thanh toán và Bảng size v2 Quần jean làm trả hàng vọt lên 23,86%.",
        "source": "BG4 Funnel & AI Return Classification, BG5 Q5, Q6 & Q7 (APPROVED)",
        "notes": (
            "[00:55] Hai phát hiện quan trọng nhất đều nằm ở khâu vận hành nội bộ. Bên trái là phễu thanh toán: trong 72 ngày hè năm 2025, bản cập nhật điện thoại mobile-3.2 "
            "làm tỷ lệ hoàn tất thanh toán rơi từ 54,10% xuống 34,63%, ước tính lỡ cơ hội khoảng 1.300 đến 1.900 đơn, rồi phục hồi ngay về 55,35% khi lên bản 3.3. "
            "Bên phải là trả hàng: AI phân loại gần 5.850 phiếu trả cho thấy khách đổi ý chỉ chiếm gần 15%, còn lỗi chật rộng chiếm tới 46,29%, gây hoàn 929 triệu đồng. "
            "Đặc biệt từ giữa tháng 3/2025, 4 mã Quần jean dùng Bảng size v2 có tỷ lệ dòng hàng bị trả đại diện vọt từ 1,63% lên 23,86%, trong khi nhóm giữ size cũ chỉ hơn 1%."
        ),
        "transition": "Để giám sát các chỉ số này hàng ngày, Slide 7 giới thiệu hai công cụ phần mềm đã bàn giao.",
    },
    {
        "num": 7,
        "title": "Dashboard và AI Agent",
        "duration_sec": 45,
        "window": "04:40 – 05:25",
        "headline": "Bàn giao Dashboard điều hành 3 trang khớp 100% số liệu gốc và Trợ lý AI tiếng Việt đạt 30/30 bài kiểm thử chống bịa số.",
        "source": "BG6 Dashboard Audit, BG7 AI Agent Phase 3–4 & Unified App (APPROVED)",
        "notes": (
            "[00:45] Chúng tôi bàn giao hai công cụ chạy trực tiếp cho Ban Giám đốc. Bên trái là Dashboard điều hành 3 trang theo dõi Quảng cáo, Phễu mua hàng và Trả hàng, "
            "đã đối soát 10 trên 10 chỉ tiêu khớp tuyệt đối với báo cáo gốc. Bên phải là Trợ lý Tăng trưởng AI trả lời câu hỏi tiếng Việt. "
            "Khác với chatbot thông thường dễ đoán mò số liệu, trợ lý này chỉ lấy số từ công cụ truy vấn chuẩn và kiểm tra lại bằng lớp đối chiếu Python, "
            "đạt 30 trên 30 bài kiểm thử, tự động chặn câu hỏi thiếu dữ liệu và giải thích rõ các thuật ngữ thống kê."
        ),
        "transition": "Từ các bằng chứng trên, Slide 8 đề xuất 5 hành động ưu tiên cho quý tới.",
    },
    {
        "num": 8,
        "title": "Đề xuất Hành động",
        "duration_sec": 55,
        "window": "05:25 – 06:20",
        "headline": "Bịt 2 điểm rò rỉ vận hành ngay trong 4 tuần đầu, sau đó thí điểm dịch chuyển 15%–20% ngân sách quảng cáo có đối chứng thực tế (Δ ngân sách = 0).",
        "source": "BG5 Q8 Budget Simulation & BG8 v1.1 Top 5 Actions (APPROVED)",
        "notes": (
            "[00:55] Lộ trình 5 bước tuân thủ nguyên tắc sửa chỗ rò trước khi đổ thêm tiền. Bước 1 trong 2 tuần đầu: chỉnh lại ngay Bảng size v2 trên 4 mã Quần jean "
            "để kéo tỷ lệ trả do size từ gần 24% về dưới 3%. Bước 2 trong 4 tuần đầu: khi cập nhật giao diện điện thoại phải mở thử từng nhóm nhỏ 10% trước và gắn cảnh báo lỗi thanh toán. "
            "Bước 3 trong quý tới: giữ nguyên tổng chi quảng cáo 568,7 triệu đồng mỗi quý, thí điểm chuyển 15% đến 20% từ kênh Thương hiệu và Tiếp thị lại sang Google từ khóa chung, "
            "KOL lịch sạch và mạng xã hội, đi kèm thử nghiệm so sánh theo khu vực vì mức tăng mô phỏng 61 triệu đồng mỗi quý vẫn là ước lượng có điều kiện. "
            "Bước 4 chăm sóc khách mới dịp Siêu sale và bước 5 bổ sung dữ liệu giá vốn, số chiếc trả."
        ),
        "transition": "Cuối cùng, Slide 9 tóm lược kết luận và ba quyết định xin phê duyệt.",
    },
    {
        "num": 9,
        "title": "Kết luận",
        "duration_sec": 40,
        "window": "06:20 – 07:00",
        "headline": "Chuyển từ tăng trưởng doanh thu bề nổi sang tăng trưởng chất lượng: sửa lỗi kích cỡ & thanh toán trước, đo đúng khách mới và ra quyết định minh bạch.",
        "source": "BG9 Executive Summary Report & BG8 Process Governance (APPROVED)",
        "notes": (
            "[00:40] Tóm lại, đòn bẩy cải thiện hiệu quả nhanh nhất của Coolmate lúc này không tốn thêm chi phí quảng cáo, mà nằm ở việc sửa ngay Bảng size v2 Quần jean "
            "và khóa rủi ro thanh toán trên điện thoại. Tiếp đó, đo đúng chi phí tìm khách mới và thí điểm dịch chuyển 15% đến 20% ngân sách có đối chứng sẽ giúp tăng trưởng bền vững hơn. "
            "Kính trình Ban Giám đốc phê duyệt ba quyết định ở khung bên trái, trong khuôn khổ các giới hạn dữ liệu minh bạch bên phải. Xin trân trọng cảm ơn Ban Giám đốc!"
        ),
        "transition": "Kết thúc phần trình bày 7 phút — Mở phiên thảo luận & quyết định của Ban Giám đốc.",
    },
]


def _new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.500)
    return prs


def _set_white_bg(slide) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = C_WHITE


def _add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_rgb: RGBColor,
    border_rgb: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if border_rgb is not None:
        shp.line.color.rgb = border_rgb
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size_pt: float = 12.0,
    bold: bool = False,
    color: RGBColor = C_TEXT,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.18,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    lines = text.split("\n")
    for idx, ln in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        if idx > 0:
            p.space_before = Pt(4)
        r = p.add_run()
        r.text = ln
        r.font.name = FONT_FAMILY
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def _add_chrome(slide, spec: dict) -> None:
    """Consistent flat executive header, takeaway strip, and source footer (Slides 2..9)."""
    _set_white_bg(slide)
    # Flat 2-segment top bar (Navy + Teal, no gradient)
    _add_rect(slide, 0.0, 0.0, 10.60, 0.08, C_NAVY)
    _add_rect(slide, 10.60, 0.0, 2.733, 0.08, C_TEAL)

    # Kicker + Slide Title
    _add_text(
        slide, 0.55, 0.16, 8.50, 0.22,
        f"COOLMATE ANALYTICS AGENT  •  PHẦN {spec['num']:02d}/09",
        size_pt=9.5, bold=True, color=C_TEAL,
    )
    _add_text(
        slide, 0.55, 0.36, 10.10, 0.42,
        spec["title"],
        size_pt=23.0, bold=True, color=C_NAVY,
    )

    # Top-right duration pill
    pill = _add_rect(slide, 10.95, 0.24, 1.83, 0.38, C_NAVY_TINT, C_NAVY_BORDER, 1.0, rounded=True)
    ptf = pill.text_frame
    ptf.word_wrap = False
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run()
    pr.text = f"Slide {spec['num']}/9  •  {spec['duration_sec']} giây"
    pr.font.name = FONT_FAMILY
    pr.font.size = Pt(10.5)
    pr.font.bold = True
    pr.font.color.rgb = C_NAVY

    # Single Main Message Banner
    _add_rect(slide, 0.55, 0.84, 12.233, 0.50, C_NAVY_TINT, C_NAVY_BORDER, 0.8)
    _add_rect(slide, 0.55, 0.84, 0.08, 0.50, C_TEAL)
    _add_text(
        slide, 0.75, 0.86, 11.90, 0.46,
        spec["headline"],
        size_pt=12.5, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE,
    )

    # Footer separator & metadata
    _add_rect(slide, 0.55, 7.04, 12.233, 0.015, C_RULE)
    _add_text(
        slide, 0.55, 7.11, 10.50, 0.26,
        f"Nguồn: {spec['source']}  |  Kỳ phân tích: 01/01/2024 – 31/12/2025",
        size_pt=9.5, bold=False, color=C_MUTED,
    )
    _add_text(
        slide, 11.30, 7.11, 1.483, 0.26,
        f"Trang {spec['num']} / 9",
        size_pt=9.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT,
    )


def _add_kpi_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    label: str,
    value: str,
    sub: str,
    accent: RGBColor = C_NAVY,
    bg: RGBColor = C_WHITE,
    border: RGBColor = C_NAVY_BORDER,
) -> None:
    _add_rect(slide, left, top, width, height, bg, border, 1.1, rounded=True)
    _add_rect(slide, left, top, width, 0.07, accent)
    _add_text(slide, left + 0.16, top + 0.16, width - 0.32, 0.24, label, size_pt=10.0, bold=True, color=C_MUTED)
    val_color = C_WARN_DARK if accent == C_WARN else (C_TEAL_DARK if accent == C_TEAL else C_NAVY)
    _add_text(slide, left + 0.16, top + 0.42, width - 0.32, 0.46, value, size_pt=22.0, bold=True, color=val_color)
    _add_text(slide, left + 0.16, top + 0.90, width - 0.32, height - 0.96, sub, size_pt=10.5, bold=False, color=C_TEXT)


def _add_info_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    body: str,
    accent: RGBColor = C_NAVY,
    bg: RGBColor = C_WHITE,
    border: RGBColor = C_NAVY_BORDER,
    title_size: float = 13.0,
    body_size: float = 11.5,
) -> None:
    _add_rect(slide, left, top, width, height, bg, border, 1.1, rounded=True)
    _add_rect(slide, left, top, 0.08, height, accent)
    title_color = C_WARN_DARK if accent == C_WARN else (C_TEAL_DARK if accent == C_TEAL else C_NAVY)
    _add_text(slide, left + 0.20, top + 0.12, width - 0.32, 0.30, title, size_pt=title_size, bold=True, color=title_color)
    _add_text(slide, left + 0.20, top + 0.46, width - 0.32, height - 0.56, body, size_pt=body_size, bold=False, color=C_TEXT, line_spacing=1.20)


def _add_warning_banner(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 10.8,
) -> None:
    _add_rect(slide, left, top, width, height, C_WARN_TINT, C_WARN, 1.3, rounded=True)
    _add_rect(slide, left, top, 0.09, height, C_WARN)
    _add_text(
        slide, left + 0.20, top + 0.06, width - 0.32, height - 0.12,
        text, size_pt=font_size, bold=False, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15,
    )


def _add_picture_contained(
    slide,
    img_path: Path,
    box_left: float,
    box_top: float,
    box_w: float,
    box_h: float,
    pad: float = 0.08,
) -> None:
    """Embed image centered inside bounding box preserving exact native aspect ratio (zero distortion)."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    avail_w = box_w - 2 * pad
    avail_h = box_h - 2 * pad
    aspect = iw / ih
    if avail_w / avail_h > aspect:
        draw_h = avail_h
        draw_w = draw_h * aspect
    else:
        draw_w = avail_w
        draw_h = draw_w / aspect
    x = box_left + (box_w - draw_w) / 2.0
    y = box_top + (box_h - draw_h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))


def _set_notes(slide, spec: dict) -> None:
    notes_tf = slide.notes_slide.notes_text_frame
    notes_tf.text = f"{spec['notes']}\n\n[Chuyển tiếp]: {spec['transition']}"


def build_deck() -> Path:
    prs = _new_prs()
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: GIỚI THIỆU DỰ ÁN (35s)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    sp1 = SLIDE_SPECS[0]
    _set_white_bg(s1)
    _add_rect(s1, 0.0, 0.0, 0.18, 7.50, C_NAVY)
    _add_rect(s1, 0.18, 0.0, 0.06, 7.50, C_TEAL)

    # Top Header Row
    _add_text(
        s1, 0.65, 0.42, 8.80, 0.28,
        "BÁO CÁO TỔNG QUAN DÀNH CHO BAN GIÁM ĐỐC  •  THỜI LƯỢNG: 07 PHÚT",
        size_pt=11.0, bold=True, color=C_TEAL,
    )
    pill1 = _add_rect(s1, 10.65, 0.36, 2.13, 0.40, C_NAVY, None, rounded=True)
    p1_tf = pill1.text_frame
    p1_tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1_p = p1_tf.paragraphs[0]
    p1_p.alignment = PP_ALIGN.CENTER
    p1_r = p1_p.add_run()
    p1_r.text = "Slide 1/9  •  35 giây"
    p1_r.font.name = FONT_FAMILY
    p1_r.font.size = Pt(11.0)
    p1_r.font.bold = True
    p1_r.font.color.rgb = C_WHITE

    _add_text(
        s1, 0.65, 0.82, 12.00, 0.62,
        "COOLMATE ANALYTICS AGENT",
        size_pt=32.0, bold=True, color=C_NAVY,
    )
    _add_text(
        s1, 0.65, 1.48, 11.90, 0.42,
        "Hệ thống Chẩn đoán Dữ liệu, Dashboard Điều hành & Trợ lý AI Hỗ trợ Quyết định Tăng trưởng",
        size_pt=16.0, bold=False, color=C_TEXT,
    )
    _add_rect(s1, 0.65, 2.02, 12.13, 0.46, C_NAVY_TINT, C_NAVY_BORDER, 0.8)
    _add_rect(s1, 0.65, 2.02, 0.08, 0.46, C_TEAL)
    _add_text(
        s1, 0.85, 2.04, 11.80, 0.42,
        sp1["headline"],
        size_pt=12.5, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE,
    )

    # 4 Hero KPI Cards
    s1_cards = [
        ("KỲ DỮ LIỆU PHÂN TÍCH", "2024 – 2025", "24 tháng chuẩn (lọc 2 đơn 01/01/2026)", C_NAVY),
        ("QUY MÔ DỮ LIỆU SẠCH", "4,52 triệu dòng", "10 bảng nghiệp vụ + Lịch VN 731 ngày", C_TEAL),
        ("ĐƠN GIAO THÀNH CÔNG", "61.919 đơn", "Doanh thu thuần: 36,59 tỷ VNĐ*", C_NAVY),
        ("ĐỘ TIN CẬY KIỂM TOÁN", "132 / 132 tệp", "Khóa mã băm SHA-256 bất biến 100%", C_TEAL),
    ]
    for i, (lbl, val, sub, acc) in enumerate(s1_cards):
        _add_kpi_card(s1, 0.65 + i * 3.08, 2.70, 2.90, 1.32, lbl, val, sub, accent=acc)

    # 3 Connected Deliverables Pillars
    pillars = [
        (
            "01 • Nền tảng Dữ liệu Đáng tin cậy",
            "Làm sạch không xóa dữ liệu gốc; tách bản sao trùng vào kho cách ly và chặn lỗi nhân đôi tiền hoàn.",
            C_NAVY,
        ),
        (
            "02 • Chẩn đoán 8 Câu hỏi Cốt lõi",
            "Kiểm chứng các giả định nội bộ về Quảng cáo, KOL, sự cố thanh toán Mobile, lỗi bảng size và Siêu sale.",
            C_TEAL,
        ),
        (
            "03 • Công cụ Vận hành Hàng ngày",
            "Bàn giao Dashboard 3 trang trực quan, Trợ lý AI hỏi–đáp tiếng Việt chỉ đọc và 4 quy trình phối hợp chuẩn.",
            C_NAVY,
        ),
    ]
    for i, (pt, pb, acc) in enumerate(pillars):
        _add_info_card(s1, 0.65 + i * 4.11, 4.24, 3.91, 1.54, pt, pb, accent=acc, bg=C_NAVY_TINT if acc == C_NAVY else C_TEAL_TINT)

    # Transparency & Governance Warning Banner
    _add_warning_banner(
        s1, 0.65, 6.00, 12.13, 0.80,
        "Nguyên tắc minh bạch quản trị (*): Toàn bộ doanh thu tính theo công thức đơn hàng (orders.total_validated), chưa phải sao kê tiền thực thu. "
        "Hai chỉ số thiếu dữ liệu gốc là KPI-08B (tỷ lệ trả theo chiếc) và KPI-21 (lợi nhuận quảng cáo POAS) được khóa cứng [BLOCKED] — tuyệt đối không suy đoán.",
        font_size=10.8,
    )
    _add_text(
        s1, 0.65, 7.06, 12.13, 0.26,
        "Mã dự án: CM-GRW-DA-10  |  Đối tượng: Ban Giám đốc & Lãnh đạo các Khối Nghiệp vụ  |  Trang 1 / 9",
        size_pt=9.5, color=C_MUTED,
    )
    _set_notes(s1, sp1)

    # =========================================================================
    # SLIDE 2: BÀI TOÁN KINH DOANH (45s)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    sp2 = SLIDE_SPECS[1]
    _add_chrome(s2, sp2)

    problems = [
        (
            "1. Hoàn trả tăng nhanh gấp đôi doanh thu",
            "+115,30% YoY  (0,58 tỷ → 1,25 tỷ VNĐ)",
            "Tiền hoàn năm 2025 tăng vọt làm xói mòn doanh thu. Ban Giám đốc cần biết nguyên nhân thực sự do khách đổi ý hay do lỗi kích cỡ sản phẩm.",
            C_WARN, C_WARN_TINT, C_WARN,
        ),
        (
            "2. Rơi khách ở bước thanh toán trên Điện thoại",
            "73,30% lượt truy cập đến từ Mobile",
            "Điện thoại chiếm gần 3/4 lượng khách nhưng tỷ lệ mua thành công lại thấp hơn máy tính và xuất hiện đợt sụt giảm bất thường giữa năm 2025.",
            C_WARN, C_WARN_TINT, C_WARN,
        ),
        (
            "3. Bẫy đo lường quảng cáo 'nhấp chuột cuối'",
            "60% – 66% doanh thu Brand/Retargeting là khách cũ",
            "Cách ghi 100% công cho cú nhấp sát lúc mua khiến kênh nhắm vào khách quen trông rất hiệu quả, còn kênh KOL mở khách mới bị đánh giá thấp.",
            C_NAVY, C_WHITE, C_NAVY_BORDER,
        ),
        (
            "4. Khách mới dịp Siêu sale ít quay lại mua tiếp",
            "19,61% quay lại  vs  28,77% ngày thường",
            "Các ngày Siêu sale đẩy doanh thu tăng gấp 1,96 lần, nhưng tỷ lệ khách mới mua lại sau 6 tháng thấp hơn rõ rệt so với khách ngày thường.",
            C_TEAL, C_WHITE, C_NAVY_BORDER,
        ),
    ]
    coords_2x2 = [(0.55, 1.50), (6.78, 1.50), (0.55, 3.48), (6.78, 3.48)]
    for (x, y), (ptitle, pmetric, pdesc, acc, bg_c, brd_c) in zip(coords_2x2, problems):
        _add_rect(s2, x, y, 6.00, 1.80, bg_c, brd_c, 1.2, rounded=True)
        _add_rect(s2, x, y, 0.09, 1.80, acc)
        t_col = C_WARN_DARK if acc == C_WARN else (C_TEAL_DARK if acc == C_TEAL else C_NAVY)
        _add_text(s2, x + 0.22, y + 0.12, 5.64, 0.28, ptitle, size_pt=13.0, bold=True, color=C_NAVY)
        _add_text(s2, x + 0.22, y + 0.44, 5.64, 0.34, pmetric, size_pt=15.0, bold=True, color=t_col)
        _add_text(s2, x + 0.22, y + 0.84, 5.64, 0.86, pdesc, size_pt=11.2, bold=False, color=C_TEXT, line_spacing=1.18)

    # Bottom Executive Question Box (ST-07)
    _add_rect(s2, 0.55, 5.52, 12.233, 1.30, C_NAVY, None, rounded=True)
    _add_rect(s2, 0.55, 5.52, 0.12, 1.30, C_TEAL)
    _add_text(
        s2, 0.85, 5.64, 11.70, 0.28,
        "CÂU HỎI TRỌNG TÂM CỦA BAN GIÁM ĐỐC (MỤC TIÊU DỰ ÁN – ST-07):",
        size_pt=11.0, bold=True, color=C_TEAL,
    )
    _add_text(
        s2, 0.85, 5.98, 11.70, 0.72,
        "“Quý tới Coolmate cần ưu tiên sửa lỗ hổng nào trước để giữ doanh thu thực chất, và nên phân bổ lại ngân sách Marketing thế nào khi không tăng tổng chi?”",
        size_pt=14.0, bold=True, color=C_WHITE, line_spacing=1.22,
    )
    _set_notes(s2, sp2)

    # =========================================================================
    # SLIDE 3: DỮ LIỆU VÀ GIẢI PHÁP (45s)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    sp3 = SLIDE_SPECS[2]
    _add_chrome(s3, sp3)

    _add_info_card(
        s3, 0.55, 1.50, 4.45, 1.66,
        "1. Làm sạch không phá hủy bản gốc",
        "• Tiếp nhận 10 bảng CSV gốc (4,53 triệu dòng) + Lịch sự kiện VN 731 ngày.\n"
        "• Tách 10.150 dòng trùng hoàn toàn sang kho cách ly (khôi phục 100%), giữ 4,52 triệu dòng sạch.",
        accent=C_NAVY, bg=C_NAVY_TINT, body_size=11.0,
    )
    _add_info_card(
        s3, 0.55, 3.32, 4.45, 1.66,
        "2. Chặn lỗi nhân đôi & sai số đơn hàng",
        "• Ghép nối trả hàng qua bảng tổng hợp trung gian (CR-05) giúp sai số nhân bản = 0.\n"
        "• Tính lại công thức chuẩn cho 145 đơn sai lệch gấp 10×; lọc 2 đơn ngày 01/01/2026 khi truy vấn.",
        accent=C_TEAL, bg=C_TEAL_TINT, body_size=11.0,
    )
    _add_info_card(
        s3, 0.55, 5.14, 4.45, 1.70,
        "3. Khóa minh bạch chỉ số thiếu dữ liệu",
        "• KPI-08B (trả theo chiếc) & KPI-21 (lợi nhuận POAS) = BLOCKED do thiếu số lượng trả và giá vốn.\n"
        "• Giữ nguyên 33 ngày thiếu chi phí quảng cáo, tuyệt đối không tự điền số 0.",
        accent=C_WARN, bg=C_WARN_TINT, border=C_WARN, body_size=11.0,
    )

    # Right Container with Real PF-01 Data Flow PNG
    _add_rect(s3, 5.20, 1.50, 7.583, 5.34, C_WHITE, C_NAVY_BORDER, 1.2, rounded=True)
    _add_text(
        s3, 5.38, 1.60, 7.22, 0.30,
        "Sơ đồ Quy trình Dữ liệu Chuẩn hóa (PF-01: Từ Nguồn Gốc → Kho Sạch → Dashboard)",
        size_pt=12.0, bold=True, color=C_NAVY,
    )
    pf01_img = ROOT_DIR / "H_Final_Delivery/BG8_Process_Flows_v1_2/png/PF01_data_flow.png"
    _add_picture_contained(s3, pf01_img, 5.26, 1.94, 7.46, 4.82, pad=0.06)
    _set_notes(s3, sp3)

    # =========================================================================
    # SLIDE 4: KẾT QUẢ KINH DOANH (45s)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    sp4 = SLIDE_SPECS[3]
    _add_chrome(s4, sp4)

    s4_kpis = [
        ("DOANH THU THUẦN (KPI-05)", "36,59 tỷ VNĐ*", "2025 đạt 22,33 tỷ (+56,52% YoY)", C_NAVY, C_WHITE, C_NAVY_BORDER),
        ("ĐƠN GIAO THÀNH CÔNG", "61.919 đơn", "2025 đạt 37.905 đơn (+57,85% YoY)", C_TEAL, C_WHITE, C_NAVY_BORDER),
        ("TỶ LỆ CHUYỂN ĐỔI PHIÊN", "3,14%", "Trên 1,97 triệu phiên (+0,70 điểm %)", C_NAVY, C_WHITE, C_NAVY_BORDER),
        ("TỔNG TIỀN HOÀN TRẢ", "1,84 tỷ VNĐ", "Tăng +115,30% YoY — Cần xử lý ngay", C_WARN, C_WARN_TINT, C_WARN),
    ]
    for i, (lbl, val, sub, acc, bg_c, brd_c) in enumerate(s4_kpis):
        _add_kpi_card(s4, 0.55 + i * 3.11, 1.48, 2.91, 1.30, lbl, val, sub, accent=acc, bg=bg_c, border=brd_c)

    # Bottom Left: Real Monthly Revenue & CVR Chart
    _add_rect(s4, 0.55, 2.96, 7.80, 3.88, C_WHITE, C_NAVY_BORDER, 1.1, rounded=True)
    _add_text(
        s4, 0.75, 3.06, 7.40, 0.28,
        "Xu hướng Doanh thu thuần (tỷ VNĐ) & Tỷ lệ chuyển đổi phiên (%) theo tháng",
        size_pt=12.0, bold=True, color=C_NAVY,
    )
    q1_chart = ROOT_DIR / "E_Business_Diagnostics/charts/bg5_q1_monthly_trend.png"
    _add_picture_contained(s4, q1_chart, 0.65, 3.36, 7.60, 3.38, pad=0.04)

    # Bottom Right: 3 Plain-Language Key Takeaways
    _add_info_card(
        s4, 8.55, 2.96, 4.233, 3.88,
        "3 Điểm nhấn Kinh doanh Cốt lõi",
        "1. Thị trường chủ lực:\n"
        "TP.HCM (33,96%) và Hà Nội (30,18%) chiếm 64,14% doanh thu. Khách mới đóng góp 59,87%.\n\n"
        "2. Chênh lệch Điện thoại vs Máy tính:\n"
        "Điện thoại chiếm 73,30% lượt xem nhưng tỷ lệ mua (2,97%) thấp hơn máy tính (3,61%).\n\n"
        "3. Hiệu ứng Siêu sale hai mặt:\n"
        "Doanh thu ngày Siêu sale gấp 1,96× ngày thường, nhưng khách mới mua lại sau 6 tháng chỉ đạt 19,61% (ngày thường: 28,77%).",
        accent=C_TEAL, bg=C_NAVY_TINT, title_size=13.0, body_size=10.8,
    )
    _set_notes(s4, sp4)

    # =========================================================================
    # SLIDE 5: HIỆU QUẢ MARKETING (55s)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    sp5 = SLIDE_SPECS[4]
    _add_chrome(s5, sp5)

    # Left: Real Attribution Comparison Chart
    _add_rect(s5, 0.55, 1.48, 6.45, 5.36, C_WHITE, C_NAVY_BORDER, 1.1, rounded=True)
    _add_text(
        s5, 0.75, 1.58, 6.05, 0.30,
        "Doanh thu theo kênh khi đổi từ 'Chạm cuối' sang 'Đầu–Cuối' (tỷ VNĐ)",
        size_pt=12.0, bold=True, color=C_NAVY,
    )
    attr_chart = ROOT_DIR / "D_Advanced_Analytics/attribution/charts/bg4_attr_channel_comparison.png"
    _add_picture_contained(s5, attr_chart, 0.63, 1.92, 6.29, 4.82, pad=0.04)

    # Right: 3 Executive Marketing Cards
    _add_info_card(
        s5, 7.20, 1.48, 5.583, 1.72,
        "1. Vì sao 'Chạm cuối' (Last-click) dễ đánh lừa?",
        "Mô hình chạm cuối dồn 100% công cho quảng cáo khách bấm sát lúc thanh toán. Thực tế 66,17% doanh thu Google Thương hiệu và 60,07% Tiếp thị lại là khách cũ. Khi tính đều công mở đầu & chốt cuối (Position-based), hai kênh này giảm 15%–16%.",
        accent=C_NAVY, bg=C_NAVY_TINT, title_size=12.5, body_size=10.8,
    )
    _add_info_card(
        s5, 7.20, 3.34, 5.583, 1.82,
        "2. Kênh mở khách mới thật sự: Google Chung & KOL",
        "• Google từ khóa chung: Chi phí tìm 1 khách mới thấp nhất (50.785 VNĐ), doanh thu gấp 11,85 lần chi phí.\n"
        "• KOL/KOC [KPI-20 CONDITIONAL]: Đơn gắn mã chỉ đạt 0,48×, nhưng 16 đợt KOL không trùng Siêu sale tạo mức tăng lan tỏa +112,21 triệu VNĐ/đợt (69% khách tự tìm mua sau khi xem).",
        accent=C_TEAL, bg=C_TEAL_TINT, title_size=12.5, body_size=10.8,
    )
    _add_info_card(
        s5, 7.20, 5.30, 5.583, 1.54,
        "3. Giới hạn chi phí & Lợi nhuận quảng cáo [CẢNH BÁO]",
        "• Chi quảng cáo 6 kênh: 4,55 tỷ VNĐ (giữ 33 ngày thiếu số liệu, kiểm tra độ nhạy chỉ lệch +0,64%; 14 chiến dịch Email chưa có chi phí).\n"
        "• KPI-21 (Lợi nhuận quảng cáo POAS) = BLOCKED do thiếu giá vốn COGS.",
        accent=C_WARN, bg=C_WARN_TINT, border=C_WARN, title_size=12.5, body_size=10.6,
    )
    _set_notes(s5, sp5)

    # =========================================================================
    # SLIDE 6: PHỄU CHUYỂN ĐỔI VÀ TRẢ HÀNG (55s)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    sp6 = SLIDE_SPECS[5]
    _add_chrome(s6, sp6)

    # Left Panel: Mobile-3.2 Funnel Drop
    _add_rect(s6, 0.55, 1.48, 5.98, 4.62, C_WHITE, C_NAVY_BORDER, 1.1, rounded=True)
    _add_rect(s6, 0.55, 1.48, 5.98, 0.08, C_NAVY)
    _add_text(
        s6, 0.75, 1.62, 5.58, 0.28,
        "Rò rỉ #1: Sự cố bước thanh toán trên bản mobile-3.2",
        size_pt=13.0, bold=True, color=C_NAVY,
    )
    _add_text(
        s6, 0.75, 1.92, 5.58, 0.30,
        "54,10%  →  34,63% (-19,47 điểm %)  •  Phục hồi 55,35% ở bản 3.3",
        size_pt=12.0, bold=True, color=C_TEAL_DARK,
    )
    funnel_chart = ROOT_DIR / "D_Advanced_Analytics/funnel/charts/bg4_funnel_site_version.png"
    _add_picture_contained(s6, funnel_chart, 0.65, 2.26, 5.78, 3.00, pad=0.03)
    _add_text(
        s6, 0.75, 5.32, 5.58, 0.68,
        "Xảy ra trong 72 ngày (10/06–20/08/2025) trên 146.219 phiên điện thoại; máy tính cùng kỳ vẫn tăng nhẹ → ước tính lỡ cơ hội ~1.315–1.933 đơn hàng.",
        size_pt=10.6, color=C_TEXT, line_spacing=1.16,
    )

    # Right Panel: Returns & Jeans Size Chart v2
    _add_rect(s6, 6.80, 1.48, 5.983, 4.62, C_WHITE, C_WARN, 1.2, rounded=True)
    _add_rect(s6, 6.80, 1.48, 5.983, 0.08, C_WARN)
    _add_text(
        s6, 7.00, 1.62, 5.58, 0.28,
        "Rò rỉ #2: Lỗi kích cỡ (46,29% phiếu) & Bảng size v2 Jeans",
        size_pt=12.4, bold=True, color=C_NAVY,
    )
    _add_text(
        s6, 7.00, 1.94, 5.58, 0.30,
        "CM027–030 (Size v2): 1,63%  →  23,86%  •  Khách đổi ý chỉ 14,80%",
        size_pt=11.8, bold=True, color=C_WARN_DARK,
    )
    size_chart = ROOT_DIR / "D_Advanced_Analytics/return_classification/charts/bg4_size_chart_did.png"
    _add_picture_contained(s6, size_chart, 6.90, 2.26, 5.78, 3.00, pad=0.03)
    _add_text(
        s6, 7.00, 5.32, 5.58, 0.68,
        "AI phân loại 5.845 phiếu trả (độ đồng thuận Kappa = 0,91): lỗi chật/rộng gây hoàn 929 triệu VNĐ. Nhóm đối chứng giữ Bảng size v1 vẫn ổn định ở 1,15%.",
        size_pt=10.6, color=C_TEXT, line_spacing=1.16,
    )

    # Bottom Governance Warning Strip
    _add_warning_banner(
        s6, 0.55, 6.22, 12.233, 0.66,
        "Lưu ý chỉ số [PROXY / BLOCKED]: Tỷ lệ trả hàng Quần jean (KPI-08C [PROXY]) đo trên số phiếu trả/dòng hàng vì KPI-08B (theo số chiếc) đang BLOCKED do thiếu cột return_qty. "
        "Ngoài ra, ngưỡng Freeship 299k chỉ ghi nhận hành vi gom giỏ hàng mô tả (1,13×), không kết luận nhân quả lên quyết định mua.",
        font_size=10.4,
    )
    _set_notes(s6, sp6)

    # =========================================================================
    # SLIDE 7: DASHBOARD VÀ AI AGENT (45s)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    sp7 = SLIDE_SPECS[6]
    _add_chrome(s7, sp7)

    # Top 3 Value Badges
    s7_badges = [
        ("ĐỐI SOÁT SỐ LIỆU DASHBOARD", "10 / 10 khớp 100%", "Sai lệch = 0 so với báo cáo kiểm toán BG4–BG5", C_NAVY),
        ("KIỂM THỬ TRỢ LÝ AI CHỐNG BỊA SỐ", "30 / 30 Đạt (100%)", "Chặn 7/7 câu hỏi bẫy & chỉ số thiếu dữ liệu", C_TEAL),
        ("NGÔN NGỮ KINH DOANH DỄ HIỂU", "100% Tiếng Việt", "Kèm thẻ giải thích công thức & trích dẫn nguồn", C_NAVY),
    ]
    for i, (bl, bv, bs, acc) in enumerate(s7_badges):
        _add_kpi_card(s7, 0.55 + i * 4.16, 1.46, 3.91, 1.18, bl, bv, bs, accent=acc, bg=C_NAVY_TINT if acc == C_NAVY else C_TEAL_TINT)

    # Left UI Screenshot: Dashboard F
    _add_rect(s7, 0.55, 2.80, 5.98, 4.06, C_WHITE, C_NAVY_BORDER, 1.1, rounded=True)
    _add_text(
        s7, 0.75, 2.90, 5.58, 0.28,
        "Dashboard Điều hành 3 Trang (Quảng cáo • Phễu • Trả hàng)",
        size_pt=12.0, bold=True, color=C_NAVY,
    )
    ui_dash = ROOT_DIR / "Unified_App/screenshots/02_unified_f1_attribution_port8500.png"
    _add_picture_contained(s7, ui_dash, 0.65, 3.24, 5.78, 3.52, pad=0.03)

    # Right UI Screenshot: AI Growth Assistant G
    _add_rect(s7, 6.80, 2.80, 5.983, 4.06, C_WHITE, C_TEAL, 1.2, rounded=True)
    _add_text(
        s7, 7.00, 2.90, 5.58, 0.28,
        "Trợ lý Tăng trưởng AI Chỉ đọc & Lớp Kiểm chứng Python",
        size_pt=12.0, bold=True, color=C_TEAL_DARK,
    )
    ui_ai = ROOT_DIR / "Unified_App/screenshots/05_unified_g_assistant_port8500.png"
    _add_picture_contained(s7, ui_ai, 6.90, 3.24, 5.78, 3.52, pad=0.03)
    _set_notes(s7, sp7)

    # =========================================================================
    # SLIDE 8: ĐỀ XUẤT HÀNH ĐỘNG (55s)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    sp8 = SLIDE_SPECS[7]
    _add_chrome(s8, sp8)

    actions = [
        (
            "01", "Tuần 1–2\n(Khẩn cấp)", "Sản phẩm /\nR&D",
            "Đo kiểm & hiệu chỉnh ngay Bảng size v2 trên 4 mã Quần jean (CM027–CM030), cập nhật hướng dẫn chọn cỡ.",
            "Kéo tỷ lệ trả do size [PROXY]\ntừ 23,86% về < 3%",
            C_NAVY,
        ),
        (
            "02", "Tuần 1–4\n(Khẩn cấp)", "Sản phẩm số\n& Kỹ thuật",
            "Áp dụng phát hành từng phần (Canary 10%→50%→100%), cầu dao quay lui tự động & gắn log lỗi thanh toán Mobile.",
            "Giữ bước thanh toán Mobile\nổn định >= 54%",
            C_TEAL,
        ),
        (
            "03", "Quý tới\n(Test 4–6 tuần)", "Marketing /\nGrowth",
            "Giữ nguyên tổng ngân sách (568,69 triệu/quý), thí điểm chuyển 15%–20% từ Brand/Retargeting sang Google chung, KOL sạch & Social (S1).",
            "Đối chứng thực địa (Geo-lift);\nmô phỏng P50: +61,15M/quý*",
            C_NAVY,
        ),
        (
            "04", "Quý tới", "CRM /\nCSKH",
            "Triển khai chuỗi chăm sóc tự động 30–60 ngày sau đơn đầu để kích hoạt mua lần 2 riêng cho khách mới dịp Siêu sale.",
            "Thu hẹp khoảng cách mua lại\n6 tháng (19,61% → 28,77%)",
            C_TEAL,
        ),
        (
            "05", "1–2 Quý\n(Nền tảng)", "IT, Dữ liệu &\nTài chính",
            "Bổ sung cột số chiếc trả (return_qty), giá vốn (COGS), chi phí Email và đối soát tiền thực thu 145 đơn bất thường.",
            "Chính thức mở khóa KPI-08B\nvà lợi nhuận ròng KPI-21",
            C_NAVY,
        ),
    ]

    # Table Header Strip
    _add_rect(s8, 0.55, 1.48, 12.233, 0.42, C_NAVY)
    _add_text(s8, 0.65, 1.56, 0.70, 0.26, "ƯU TIÊN", size_pt=10.0, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    _add_text(s8, 1.45, 1.56, 1.40, 0.26, "THỜI GIAN", size_pt=10.0, bold=True, color=C_WHITE)
    _add_text(s8, 2.95, 1.56, 1.45, 0.26, "ĐƠN VỊ CHỦ TRÌ", size_pt=10.0, bold=True, color=C_WHITE)
    _add_text(s8, 4.50, 1.56, 5.45, 0.26, "HÀNH ĐỘNG CỤ THỂ (KHÔNG TĂNG TỔNG NGÂN SÁCH QUÝ)", size_pt=10.0, bold=True, color=C_WHITE)
    _add_text(s8, 10.05, 1.56, 2.65, 0.26, "CHỈ TIÊU NGHIỆM THU", size_pt=10.0, bold=True, color=C_WHITE)

    for idx, (step_no, tline, owner, act_desc, target, acc) in enumerate(actions):
        ry = 1.96 + idx * 0.82
        row_bg = C_WHITE if idx % 2 == 0 else C_NAVY_TINT
        _add_rect(s8, 0.55, ry, 12.233, 0.76, row_bg, C_NAVY_BORDER, 0.8, rounded=True)
        badge = _add_rect(s8, 0.68, ry + 0.14, 0.48, 0.48, acc, None, rounded=True)
        btf = badge.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = step_no
        br.font.name = FONT_FAMILY
        br.font.size = Pt(12.0)
        br.font.bold = True
        br.font.color.rgb = C_WHITE

        _add_text(s8, 1.45, ry + 0.12, 1.40, 0.54, tline, size_pt=10.5, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
        _add_text(s8, 2.95, ry + 0.12, 1.45, 0.54, owner, size_pt=10.5, bold=True, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE)
        _add_text(s8, 4.50, ry + 0.08, 5.42, 0.60, act_desc, size_pt=10.8, bold=False, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
        t_col = C_TEAL_DARK if acc == C_TEAL else C_NAVY
        _add_text(s8, 10.05, ry + 0.10, 2.62, 0.56, target, size_pt=10.5, bold=True, color=t_col, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15)

    _add_warning_banner(
        s8, 0.55, 6.14, 12.233, 0.74,
        "Điều kiện áp dụng mô phỏng ngân sách (*Q8 CONDITIONAL): Ước tính +61,15 triệu VNĐ/quý của Kịch bản S1 (và mức giảm -50,37 triệu/quý nếu nhân đôi Brand/Retargeting ở S3) "
        "dựa trên giả định trừ thiên lệch khách cũ — đây không phải cam kết doanh thu chắc chắn, cần kiểm chứng thực địa 4–6 tuần trước khi mở rộng.",
        font_size=10.4,
    )
    _set_notes(s8, sp8)

    # =========================================================================
    # SLIDE 9: KẾT LUẬN (40s)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    sp9 = SLIDE_SPECS[8]
    _add_chrome(s9, sp9)

    conclusions = [
        (
            "1. Giữ tiền trước khi tiêu thêm tiền",
            "Khắc phục Bảng size v2 Quần jean (23,86%) và khóa rủi ro thanh toán Mobile (-19,47 điểm %) giúp chặn thất thoát ngay mà tốn 0 đồng chi phí quảng cáo tăng thêm.",
            C_NAVY, C_NAVY_TINT,
        ),
        (
            "2. Đo đúng kênh mang về khách mới",
            "Chuyển từ báo cáo 'chạm cuối' sang đo chi phí thu hút khách mới (Google chung 50.785 VNĐ/khách) và tách lịch KOL ra khỏi các đợt Siêu sale để tận dụng hiệu ứng lan tỏa.",
            C_TEAL, C_TEAL_TINT,
        ),
        (
            "3. Điều hành bằng công cụ kiểm chứng",
            "Sử dụng đồng bộ Dashboard 3 trang, Trợ lý AI chỉ đọc và 4 quy trình liên phòng ban để phát hiện sớm biến động phễu/trả hàng trong vòng 24 giờ.",
            C_NAVY, C_NAVY_TINT,
        ),
    ]
    for i, (ct, cb, acc, bg_c) in enumerate(conclusions):
        _add_info_card(s9, 0.55 + i * 4.16, 1.50, 3.91, 2.24, ct, cb, accent=acc, bg=bg_c, title_size=13.0, body_size=11.2)

    # Bottom Left: 3 Decisions Requested from Board (Navy Box)
    _add_rect(s9, 0.55, 3.98, 6.45, 2.88, C_NAVY, None, rounded=True)
    _add_rect(s9, 0.55, 3.98, 0.11, 2.88, C_TEAL)
    _add_text(
        s9, 0.82, 4.14, 6.00, 0.30,
        "3 QUYẾT ĐỊNH KÍNH TRÌNH BAN GIÁM ĐỐC PHÊ DUYỆT",
        size_pt=12.5, bold=True, color=C_TEAL,
    )
    _add_text(
        s9, 0.82, 4.54, 5.98, 2.20,
        "1. Phê duyệt sửa ngay Bảng size v2 Quần jean (CM027–030) và áp dụng quy trình phát hành an toàn trên Mobile trong Tuần 1–4.\n"
        "2. Phê duyệt thí điểm dịch chuyển 15%–20% ngân sách theo Kịch bản S1 (không tăng tổng chi quý) kèm đối chứng khu vực.\n"
        "3. Giao IT & Tài chính bổ sung dữ liệu giá vốn COGS, số chiếc trả và đối soát thực thu 145 đơn bất thường.",
        size_pt=11.3, bold=False, color=C_WHITE, line_spacing=1.22,
    )

    # Bottom Right: Mandatory Caveats Summary (Soft Orange Warning Box)
    _add_rect(s9, 7.20, 3.98, 5.583, 2.88, C_WARN_TINT, C_WARN, 1.4, rounded=True)
    _add_rect(s9, 7.20, 3.98, 0.11, 2.88, C_WARN)
    _add_text(
        s9, 7.45, 4.14, 5.15, 0.30,
        "TÓM TẮT GIỚI HẠN MINH BẠCH KHI SỬ DỤNG BÁO CÁO",
        size_pt=12.5, bold=True, color=C_WARN_DARK,
    )
    _add_text(
        s9, 7.45, 4.54, 5.15, 2.20,
        "• Doanh thu tính theo công thức đơn hàng (orders.total_validated), chưa phải sao kê tiền thực thu ngân hàng/COD.\n"
        "• KPI-08B (trả theo chiếc) & KPI-21 (lợi nhuận POAS) giữ trạng thái BLOCKED do chưa có dữ liệu gốc.\n"
        "• KPI-08C là chỉ số đại diện [PROXY]; mức tăng KOL (KPI-20) và mô phỏng ngân sách (Q8) mang nhãn có điều kiện [CONDITIONAL].",
        size_pt=11.0, bold=False, color=C_TEXT, line_spacing=1.20,
    )
    _set_notes(s9, sp9)

    out_pptx = OUT_DIR / "BG9_executive_overview_7min.pptx"
    prs.save(out_pptx)
    return out_pptx


def build_standalone_script_md() -> Path:
    total_sec = sum(s["duration_sec"] for s in SLIDE_SPECS)
    assert total_sec == 420, f"Expected 420s, got {total_sec}s"

    lines = [
        "# KỊCH BẢN THUYẾT TRÌNH TỔNG QUAN DỰ ÁN 7 PHÚT & SPEAKER NOTES (`BG9 – 7-MIN OVERVIEW v1.0`)",
        "",
        "- **Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)",
        "- **Đối tượng người nghe:** Ban Giám đốc & Lãnh đạo các Khối Nghiệp vụ (ngôn ngữ kinh doanh đơn giản, giải thích rõ thuật ngữ)",
        "- **Tệp trình chiếu:** `H_Final_Delivery/BG9_overview_presentation_7min/BG9_executive_overview_7min.pptx` & `BG9_executive_overview_7min.pdf` (`9` slides, tỷ lệ `16:9`)",
        "- **Tổng thời lượng chính xác:** **`07 phút 00 giây` (`420 giây`)**",
        "- **Hệ màu thiết kế:** Nền trắng `#FFFFFF` • Navy chủ đạo `#142D4E` • Teal điểm nhấn `#18A999` • Cam cảnh báo `#F2A65A` • Font `Arial`",
        "- **Nguồn dữ liệu:** Kế thừa `100%` từ `BG4–BG9 APPROVED` (bảo toàn nguyên vẹn `132/132` tệp baseline khóa SHA-256, không chạy lại phân tích, không ghi đè bộ slide 15 phút đã duyệt).",
        "",
        "---",
        "",
        "## 1. Bảng Phân bổ Thời lượng 9 Slide (`Tổng = 420 giây = 07:00`)",
        "",
        "| Slide | Tiêu đề Slide | Thời lượng | Khung giờ tích lũy | Thông điệp chính duy nhất trên Slide | Thành phần trực quan |",
        "|---:|---|---:|---:|---|---|",
    ]
    for sp in SLIDE_SPECS:
        visuals_map = {
            1: "4 thẻ KPI quy mô dự án + 3 trụ cột giải pháp + Hộp cảnh báo minh bạch `#F2A65A`",
            2: "Lưới 2×2 thẻ bài toán kinh doanh + Hộp câu hỏi trọng tâm của Ban Giám đốc (`ST-07`)",
            3: "3 thẻ quy tắc làm sạch dữ liệu + Sơ đồ thực tế `PF01_data_flow.png`",
            4: "4 thẻ KPI kết quả 2024–2025 + Biểu đồ `bg5_q1_monthly_trend.png` + 3 điểm nhấn",
            5: "Biểu đồ `bg4_attr_channel_comparison.png` + 3 thẻ giải thích Chạm cuối, Khách mới & Giới hạn POAS",
            6: "2 biểu đồ đối xứng `bg4_funnel_site_version.png` & `bg4_size_chart_did.png` + Cảnh báo `PROXY`/`BLOCKED`",
            7: "3 thẻ kiểm chứng (`10/10` & `30/30`) + 2 ảnh chụp giao diện thực tế Dashboard & AI Agent",
            8: "Bảng lộ trình 5 hành động ưu tiên (`01 → 05`) + Cảnh báo điều kiện mô phỏng `Q8 [CONDITIONAL]`",
            9: "3 trụ cột kết luận + Hộp 3 quyết định trình duyệt + Hộp tóm tắt giới hạn minh bạch `#F2A65A`",
        }
        lines.append(
            f"| **S0{sp['num']}** | **{sp['title']}** | `{sp['duration_sec']}s` | `{sp['window']}` | {sp['headline']} | {visuals_map[sp['num']]} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Bảng Giải thích Nhanh Thuật ngữ Dành cho Người Nghe Không Chuyên",
        "",
        "| Thuật ngữ trong dự án | Cách giải thích ngắn gọn bằng ngôn ngữ kinh doanh khi thuyết trình |",
        "|---|---|",
        "| **Mô hình Chạm cuối (`Last-click`)** | Cách tính `100%` công bán hàng cho quảng cáo cuối cùng mà khách nhấp vào ngay trước lúc thanh toán (dễ thiên vị kênh nhắm vào khách quen). |",
        "| **Mô hình Đầu–Cuối (`Position-based`)** | Cách chia công bằng hơn: ghi nhận giá trị cho cả kênh giới thiệu khách biết đến Coolmate lúc đầu và kênh chốt đơn lúc cuối (`40% – 20% – 40%`). |",
        "| **Phát hành từng phần (`Canary Rollout`)** | Khi ra bản cập nhật web/app mới, chỉ mở thử cho `10%` khách dùng trước để kiểm tra an toàn rồi mới mở rộng lên `50%` và `100%`. |",
        "| **Thử nghiệm khu vực (`Geo-lift Test`)** | Thử thay đổi ngân sách quảng cáo ở một số tỉnh/thành phố và so sánh với khu vực giữ nguyên để đo chính xác doanh thu tăng thêm thực tế. |",
        "| **Chỉ số bị khóa (`BLOCKED`)** | Chỉ số tạm thời không tính (`KPI-08B` tỷ lệ trả theo chiếc, `KPI-21` lợi nhuận quảng cáo `POAS`) vì hệ thống gốc chưa có số chiếc trả và giá vốn — tuyệt đối không đoán mò. |",
        "| **Chỉ số đại diện (`PROXY`) & Có điều kiện (`CONDITIONAL`)** | `KPI-08C [PROXY]` đo tỷ lệ dòng hàng có phát sinh phiếu trả để thay thế khi thiếu số chiếc; `KPI-20` (KOL) & `Q8` (mô phỏng ngân sách) là ước lượng dựa trên mô hình thống kê, cần thử nghiệm thực tế kiểm chứng. |",
        "",
        "---",
        "",
        "## 3. Lời Thoại Thuyết trình Chi tiết Từng Slide (`00:00 – 07:00`)",
        "",
    ])

    for sp in SLIDE_SPECS:
        clean_speech = sp["notes"].split("] ", 1)[1] if "] " in sp["notes"] else sp["notes"]
        word_cnt = len(clean_speech.split())
        lines.extend([
            f"### Slide {sp['num']} (`{sp['window']}` | `{sp['duration_sec']} giây` | `~{word_cnt} từ`) — {sp['title']}",
            f"- **Thông điệp chính:** {sp['headline']}",
            f"- **Lời thoại trình bày:**",
            f"  > {clean_speech}",
            f"- **Câu chuyển slide:** *{sp['transition']}*",
            f"- **Nguồn truy xuất:** `{sp['source']}`",
            "",
        ])

    out_md = OUT_DIR / "BG9_overview_7min_script_and_notes.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    return out_md


if __name__ == "__main__":
    pptx_file = build_deck()
    md_file = build_standalone_script_md()
    print(json.dumps({
        "ok": True,
        "pptx": str(pptx_file),
        "pptx_bytes": pptx_file.stat().st_size,
        "script_md": str(md_file),
        "script_md_bytes": md_file.stat().st_size,
        "slides": len(SLIDE_SPECS),
        "total_duration_seconds": sum(s["duration_sec"] for s in SLIDE_SPECS),
    }, ensure_ascii=False, indent=2))
