"""
BG9 Executive Consulting Presentation Builder — 7 Slides / 7 Minutes (v2.0 Storyline Edition).
Overarching Story:
  "Coolmate tăng trưởng, nhưng cần tối ưu chất lượng tăng trưởng và hiệu quả vận hành."
Design Mandates:
  - 7 Slides = 7 Distinct Executive Consulting Layouts (zero layout repetition).
  - Strict Word Budget: <= 20-25 main body words per slide (excluding slide title & footer source).
  - Palette: Navy #142D4E, Teal #18A999, White #FFFFFF / Ultra-light Gray #F5F7FA, Warning Orange #F2A65A.
  - High-resolution D2C menswear photography, 300-DPI custom Vietnamese charts, 5-stage vector pipeline,
    and real Dashboard / AI Growth Assistant UI screenshots in clean browser mockups.
  - Full 7-minute (420s) plain-language Vietnamese storytelling speaker notes embedded in PPTX + standalone .md.
  - 100% grounded in BG4-BG9 APPROVED baselines (zero analytics rerun, zero baseline modifications).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageOps

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = OUT_DIR / "assets"
ROOT_DIR = OUT_DIR.parent.parent

FONT_MAIN = "Arial"

# Executive Consulting Color System
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BG_SOFT = RGBColor(0xF5, 0xF7, 0xFA)      # Very light cool gray canvas
C_NAVY = RGBColor(0x14, 0x2D, 0x4E)         # Primary #142D4E
C_NAVY_CARD = RGBColor(0x1D, 0x3E, 0x68)    # Subtle elevated card on dark Navy
C_TEAL = RGBColor(0x18, 0xA9, 0x99)         # Accent #18A999
C_TEAL_DARK = RGBColor(0x0F, 0x7A, 0x6E)
C_TEAL_TINT = RGBColor(0xEC, 0xFA, 0xF8)
C_WARN = RGBColor(0xF2, 0xA6, 0x5A)         # Warning #F2A65A
C_WARN_DARK = RGBColor(0xB8, 0x62, 0x14)
C_WARN_TINT = RGBColor(0xFF, 0xF7, 0xEE)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_LIGHT_TEXT = RGBColor(0xCB, 0xD5, 0xE1)
C_BORDER = RGBColor(0xE2, 0xE8, 0xF0)


# 7-Slide / 7-Minute (420s) Storytelling Script & Speaker Notes (~1,020 syllables = ~145 syllables/min)
SLIDES_META = [
    {
        "num": 1,
        "title": "COOLMATE – Tăng trưởng có thực sự hiệu quả?",
        "duration_sec": 50,
        "window": "00:00 – 00:50",
        "layout_name": "Split Hero Editorial Cover",
        "source": "Coolmate Analytics Agent (CM-GRW-DA-10) • Kỳ dữ liệu 2024–2025 | *Doanh thu hệ thống (orders.total_validated)",
        "notes": (
            "[00:50] Kính chào Ban Giám đốc. Là thương hiệu thời trang nam bán trực tiếp trên nền tảng số, "
            "Coolmate đã tăng trưởng rất ấn tượng trong giai đoạn 2024–2025 với 61.919 đơn giao thành công và 36,59 tỷ đồng doanh thu thuần. "
            "Tuy nhiên, câu hỏi chiến lược hôm nay là: Đằng sau tốc độ đó, đồng vốn quảng cáo và quy trình vận hành đã thực sự tối ưu chưa? "
            "Thông điệp xuyên suốt của chúng tôi rất rõ ràng: Coolmate tăng trưởng, nhưng cần tối ưu chất lượng tăng trưởng và hiệu quả vận hành. "
            "Lưu ý doanh thu tính theo công thức đặt hàng, chờ đối soát thực thu."
        ),
        "transition": "Mời Ban Giám đốc xem bối cảnh và bốn tín hiệu nổi bật từ dữ liệu dự án ở Slide 2.",
    },
    {
        "num": 2,
        "title": "Bối cảnh D2C 2024–2025: Bốn tín hiệu kinh doanh từ dữ liệu dự án",
        "duration_sec": 65,
        "window": "00:50 – 01:55",
        "layout_name": "Editorial Product Visual + 2x2 Big-Number Quadrants",
        "source": "Nguồn: BG4–BG5 APPROVED (Phạm vi dữ liệu phân tích 2024–2025) | *KPI-08C [PROXY]; KPI-08B & KPI-21 [BLOCKED]",
        "notes": (
            "[01:05] Trong phạm vi dữ liệu 2024–2025 — không khẳng định là toàn bộ vấn đề của doanh nghiệp — nổi lên bốn tín hiệu cốt lõi. "
            "Một là cầu thị trường tích cực: năm 2025 doanh thu thuần tăng +56,52%, tập trung 64% tại Thành phố Hồ Chí Minh và Hà Nội, nhưng tiền hoàn trả lại tăng nhanh gấp đôi doanh thu. "
            "Hai là về Marketing: các kênh có ROAS cao nhất theo cách đo chạm cuối thực chất có tới 60%–66% doanh thu đến từ khách quen mua lại, chưa hẳn thu hút khách mới. "
            "Ba là kênh điện thoại chiếm hơn 73% lượt xem nhưng từng bị sụt -19,47 điểm phần trăm ở bước thanh toán bản mobile-3.2. "
            "Bốn là nhóm quần jean CM027–030 vọt tỷ lệ dòng hàng trả lên 23,86% ngay sau khi đổi sang bảng size v2."
        ),
        "transition": "Để chuyển từ chẩn đoán sang điều hành chủ động, Slide 3 giới thiệu kiến trúc giải pháp khép kín.",
    },
    {
        "num": 3,
        "title": "Giải pháp: Luồng khép kín từ dữ liệu sạch đến quyết định điều hành",
        "duration_sec": 55,
        "window": "01:55 – 02:50",
        "layout_name": "5-Stage Horizontal Pipeline Infographic + Guardrail Strip",
        "source": "Nguồn: BG2–BG8 APPROVED (132/132 tệp khóa SHA-256 • Hợp đồng CR-05 chống nhân bản dòng = 0)",
        "notes": (
            "[00:55] Giải pháp kết nối liền mạch năm mắt xích. Đầu tiên, 10 nguồn dữ liệu gốc cùng lịch Việt Nam được làm sạch không xóa gốc, "
            "giữ 4,52 triệu dòng sạch và chống nhân đôi tiền hoàn khi ghép bảng. "
            "Thứ hai, tầng phân tích kiểm định tám bài toán kinh doanh để tách rõ lỗi kỹ thuật với hiệu quả quảng cáo. "
            "Thứ ba và thứ tư, kết quả đưa thẳng lên Dashboard 3 trang và Trợ lý AI tiếng Việt chỉ đọc để lãnh đạo tra cứu tức thì. "
            "Thanh màu cam bên dưới thể hiện kỷ luật trung thực: các chỉ số thiếu giá vốn như KPI-21 hay thiếu số chiếc trả như KPI-08B đều bị khóa BLOCKED, không đoán mò."
        ),
        "transition": "Từ hệ thống đó, Slide 4 đi vào ba phát hiện quan trọng nhất giúp xoay trục ưu tiên.",
    },
    {
        "num": 4,
        "title": "Ba phát hiện trọng tâm định hình lại ưu tiên vận hành và Marketing",
        "duration_sec": 75,
        "window": "02:50 – 04:05",
        "layout_name": "3-Column Big-Number + Bespoke 300-DPI Consulting Charts",
        "source": "Nguồn: BG4–BG5 APPROVED | KPI-08C [PROXY] • KOL KPI-20 [CONDITIONAL] • KPI-08B & KPI-21 [BLOCKED]",
        "notes": (
            "[01:15] Ba biểu đồ tóm gọn ba đòn bẩy lớn nhất. Cột một về sản phẩm: khách đổi ý chỉ chiếm gần 15%, còn lỗi kích cỡ chiếm hơn 46%, gây hoàn 929 triệu đồng. "
            "Bốn mã quần jean đổi sang bảng size v2 từ tháng 3/2025 có tỷ lệ trả đại diện KPI-08C PROXY tăng từ 1,63% lên 23,86%, trong khi nhóm giữ size v1 chỉ 1,15%. "
            "Cột hai về thanh toán di động: trong 72 ngày hè 2025, bản mobile-3.2 làm bước thanh toán rơi từ 54,10% xuống 34,63%, ước tính lỡ khoảng 1.300 đến 1.900 đơn trước khi phục hồi 55,35% ở bản 3.3. "
            "Cột ba về Marketing: hơn 60% doanh thu Thương hiệu và Tiếp thị lại là khách cũ; ngược lại Google từ khóa chung có 93,7% khách mới với chi phí tìm khách mới rẻ nhất 50.785 đồng, "
            "cùng hiệu ứng lan tỏa có điều kiện +112,21 triệu đồng mỗi đợt KOL sạch."
        ),
        "transition": "Mời Ban Giám đốc xem giao diện hai công cụ vận hành thực tế ở Slide 5.",
    },
    {
        "num": 5,
        "title": "Công cụ vận hành: Dashboard đối soát 100% và Trợ lý AI chống bịa số",
        "duration_sec": 55,
        "window": "04:05 – 05:00",
        "layout_name": "Soft-Gray Dual Browser Mockup Live UI Showcase",
        "source": "Nguồn: BG6 Dashboard & BG7 AI Growth Assistant (APPROVED) | Tự động chặn KPI bị khóa [BLOCKED]",
        "notes": (
            "[00:55] Đây là giao diện thực tế của hai sản phẩm bàn giao. Bên trái là Dashboard điều hành 3 trang cho Quảng cáo, Phễu thanh toán và Trả hàng, "
            "đã đối soát 10/10 chỉ tiêu khớp tuyệt đối với báo cáo gốc. "
            "Bên phải là Trợ lý Tăng trưởng AI tiếng Việt. Khác với chatbot thông thường dễ đoán số, mọi câu trả lời đều chạy qua công cụ truy vấn chuẩn và lớp kiểm tra số học Python, "
            "đạt 30/30 bài kiểm thử, tự động từ chối chỉ số đang bị khóa và giải thích các thuật ngữ thống kê bằng ngôn ngữ kinh doanh dễ hiểu."
        ),
        "transition": "Dựa trên bằng chứng đó, Slide 6 đề xuất năm hành động ưu tiên theo hai tầng thực thi.",
    },
    {
        "num": 6,
        "title": "Năm hành động ưu tiên: Sửa rò rỉ vận hành trước khi chỉnh ngân sách",
        "duration_sec": 65,
        "window": "05:00 – 06:05",
        "layout_name": "2-Tier Staggered Priority Action Cards (2 Urgent + 3 Strategic)",
        "source": "Nguồn: BG5 Q8 & BG8 v1.1 APPROVED | *Kịch bản S1 (+61,15M/quý P50) mang nhãn [CONDITIONAL], cần thử nghiệm Geo-lift",
        "notes": (
            "[01:05] Năm hành động tuân thủ nguyên tắc vá chỗ rò trước khi bơm thêm tiền. "
            "Tầng khẩn cấp trong 4 tuần đầu gồm hai việc: Số 1 là chỉnh lại ngay bảng size v2 của bốn mã quần jean để kéo tỷ lệ trả do size về dưới 3%. "
            "Số 2 là mở thử từng phần 10% khi cập nhật giao diện điện thoại kèm cảnh báo lỗi thanh toán để giữ tỷ lệ trên 54%. "
            "Tầng tối ưu quý tới gồm ba việc: Số 3 giữ nguyên tổng ngân sách 568,7 triệu đồng mỗi quý, thí điểm chuyển 15%–20% sang Google từ khóa chung, KOL sạch và mạng xã hội theo kịch bản S1 — "
            "vì mức tăng +61,15 triệu đồng mỗi quý là ước lượng CONDITIONAL nên cần thử nghiệm khu vực 4 đến 6 tuần. "
            "Số 4 chăm sóc khách mới Siêu sale nâng mua lại lên 28,8%, và số 5 bổ sung dữ liệu giá vốn COGS để mở khóa lợi nhuận POAS."
        ),
        "transition": "Cuối cùng, Slide 7 đúc kết thông điệp chiến lược và giá trị bền vững của giải pháp.",
    },
    {
        "num": 7,
        "title": "Giá trị giải pháp: Tăng trưởng chất lượng dựa trên bằng chứng",
        "duration_sec": 55,
        "window": "06:05 – 07:00",
        "layout_name": "Deep-Navy Keynote Closing Statement + Value Tiles + Editorial Inset",
        "source": "Coolmate Analytics Agent (CM-GRW-DA-10) | total_validated* • KPI-08B/21 [BLOCKED] • KPI-08C [PROXY] • Q8 [CONDITIONAL]",
        "notes": (
            "[00:55] Khép lại bài trình bày, câu trả lời cho câu hỏi ở trang bìa là: Tăng trưởng của Coolmate sẽ thực sự hiệu quả khi chúng ta khóa chặt rò rỉ ở bảng size "
            "và thanh toán di động trước, rồi mở rộng khách mới bằng dữ liệu kiểm chứng. "
            "Giá trị giải pháp gói gọn trong ba con số: 0 đồng tăng chi quảng cáo quý để bắt đầu tối ưu; 100% số liệu trên Dashboard và AI khớp dữ liệu gốc kèm minh bạch giới hạn; "
            "và phát hiện sự cố vận hành trong 24 giờ thay vì kéo dài hàng tháng. Kính mong Ban Giám đốc phê duyệt hai hành động khẩn cấp ngay tuần tới. Xin trân trọng cảm ơn!"
        ),
        "transition": "Kết thúc phần trình bày 7 phút — Kính mời Ban Giám đốc trao đổi & ra quyết định.",
    },
]


def _crop_to_aspect(src_path: Path, dst_path: Path, target_w: int, target_h: int) -> Path:
    """Create high-res center-cropped image matching exact target box aspect ratio (zero stretching)."""
    with Image.open(src_path) as im:
        rgb = im.convert("RGB")
        fitted = ImageOps.fit(rgb, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        fitted.save(dst_path, quality=95)
    return dst_path


def _new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.500)
    return prs


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_rgb: RGBColor,
    border_rgb: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
    radius_adj: float = 0.04,
):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = radius_adj
    if border_rgb is not None:
        shp.line.color.rgb = border_rgb
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _oval(slide, left: float, top: float, size: float, fill_rgb: RGBColor):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(size), Inches(size))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _chevron_arrow(slide, left: float, top: float, width: float, height: float, fill_rgb: RGBColor):
    shp = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _txt(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size_pt: float = 14.0,
    bold: bool = False,
    color: RGBColor = C_TEXT,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.18,
    is_meta: bool = False,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tb.name = ("META_" if is_meta else "BODY_") + str(len(slide.shapes))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, ln in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        if idx > 0:
            p.space_before = Pt(3)
        r = p.add_run()
        r.text = ln
        r.font.name = FONT_MAIN
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def _add_consulting_header_footer(slide, meta: dict, dark_mode: bool = False) -> None:
    """Minimalist McKinsey/Bain executive header & subtle footer (marked META_ for word budget audit)."""
    if not dark_mode:
        _rect(slide, 0.0, 0.0, 11.10, 0.07, C_NAVY)
        _rect(slide, 11.10, 0.0, 2.233, 0.07, C_TEAL)

    kicker_col = C_TEAL
    title_col = C_WHITE if dark_mode else C_NAVY
    foot_col = C_LIGHT_TEXT if dark_mode else C_MUTED
    rule_col = C_NAVY_CARD if dark_mode else C_BORDER

    _txt(
        slide, 0.65, 0.24, 9.50, 0.24,
        f"COOLMATE ANALYTICS AGENT   |   0{meta['num']} / 07",
        size_pt=10.0, bold=True, color=kicker_col, is_meta=True,
    )
    _txt(
        slide, 0.65, 0.50, 12.03, 0.56,
        meta["title"],
        size_pt=23.5, bold=True, color=title_col, is_meta=True,
    )
    _rect(slide, 0.65, 1.14, 0.85, 0.05, C_TEAL)

    # Footer
    _rect(slide, 0.65, 7.02, 12.033, 0.015, rule_col)
    _txt(
        slide, 0.65, 7.10, 10.60, 0.26,
        meta["source"],
        size_pt=9.0, bold=False, color=foot_col, is_meta=True,
    )
    _txt(
        slide, 11.35, 7.10, 1.333, 0.26,
        f"{meta['num']} / 7",
        size_pt=9.5, bold=True, color=title_col, align=PP_ALIGN.RIGHT, is_meta=True,
    )


def _pic_contain(slide, img_path: Path, x: float, y: float, w: float, h: float, pad: float = 0.0) -> None:
    with Image.open(img_path) as im:
        iw, ih = im.size
    aw, ah = w - 2 * pad, h - 2 * pad
    asp = iw / ih
    if aw / ah > asp:
        dh = ah
        dw = dh * asp
    else:
        dw = aw
        dh = dw / asp
    px = x + (w - dw) / 2.0
    py = y + (h - dh) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(dw), height=Inches(dh))


def _set_notes(slide, meta: dict) -> None:
    slide.notes_slide.notes_text_frame.text = f"{meta['notes']}\n\n[Chuyển slide]: {meta['transition']}"


def build_deck_v2() -> Path:
    prs = _new_prs()
    blank = prs.slide_layouts[6]

    hero_src = ASSETS_DIR / "hero_menswear_d2c.jpg"
    ctx_src = ASSETS_DIR / "context_denim_ecommerce.jpg"

    # Pre-crop exact aspect-ratio photos so they fill frames cleanly without distortion
    hero_cover_crop = _crop_to_aspect(hero_src, ASSETS_DIR / "crop_s1_cover.jpg", 1220, 1500)
    ctx_s2_crop = _crop_to_aspect(ctx_src, ASSETS_DIR / "crop_s2_context.jpg", 1050, 1220)
    hero_s7_crop = _crop_to_aspect(hero_src, ASSETS_DIR / "crop_s7_closing.jpg", 960, 1160)

    # =========================================================================
    # SLIDE 1 — COVER (Layout A: Split Hero Navy Keynote + Full-Bleed Photo)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    m1 = SLIDES_META[0]
    _set_bg(s1, C_NAVY)

    # Right full-bleed editorial menswear photo (x = 7.35..13.333, y = 0..7.50)
    s1.shapes.add_picture(str(hero_cover_crop), Inches(7.35), Inches(0.0), width=Inches(5.983), height=Inches(7.50))
    # Crisp Teal vertical accent divider
    _rect(s1, 7.26, 0.0, 0.09, 7.50, C_TEAL)

    # Top tag (meta)
    _txt(
        s1, 0.72, 0.62, 6.10, 0.28,
        "EXECUTIVE BRIEFING  •  07 PHÚT",
        size_pt=11.0, bold=True, color=C_TEAL, is_meta=True,
    )

    # Cover Title (meta)
    _txt(
        s1, 0.72, 1.28, 6.15, 1.95,
        "COOLMATE –\nTăng trưởng có thực sự\nhiệu quả?",
        size_pt=33.0, bold=True, color=C_WHITE, line_spacing=1.15, is_meta=True,
    )
    _rect(s1, 0.72, 3.48, 1.15, 0.07, C_TEAL)

    # Core Overarching Story Message (16 words)
    _txt(
        s1, 0.72, 3.80, 6.05, 1.05,
        "Coolmate tăng trưởng, nhưng cần tối ưu chất lượng tăng trưởng và hiệu quả vận hành.",
        size_pt=16.5, bold=False, color=C_LIGHT_TEXT, line_spacing=1.30,
    )

    # 3 Minimalist Stat Pills (5 tokens: "2024–2025", "61.919 đơn", "36,59 tỷ*")
    pills_s1 = [
        ("2024–2025", C_NAVY_CARD, C_TEAL),
        ("61.919 đơn", C_NAVY_CARD, C_WHITE),
        ("36,59 tỷ*", C_NAVY_CARD, C_TEAL),
    ]
    for idx, (ptxt, pbg, pcol) in enumerate(pills_s1):
        px = 0.72 + idx * 2.04
        _rect(s1, px, 5.28, 1.88, 0.68, pbg, C_TEAL if idx == 0 else None, 1.0, rounded=True, radius_adj=0.18)
        _txt(s1, px, 5.28, 1.88, 0.68, ptxt, size_pt=15.5, bold=True, color=pcol, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Cover Footer (meta)
    _txt(
        s1, 0.72, 6.88, 6.20, 0.36,
        m1["source"],
        size_pt=9.0, color=C_LIGHT_TEXT, is_meta=True,
    )
    _set_notes(s1, m1)

    # =========================================================================
    # SLIDE 2 — BUSINESS CONTEXT (Layout B: Left Editorial Photo + 2x2 Big-Number Grid)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    m2 = SLIDES_META[1]
    _set_bg(s2, C_WHITE)
    _add_consulting_header_footer(s2, m2)

    # Left Product Photo Frame
    _rect(s2, 0.65, 1.44, 4.42, 5.26, C_BG_SOFT, C_BORDER, 1.0, rounded=True)
    s2.shapes.add_picture(str(ctx_s2_crop), Inches(0.75), Inches(1.54), width=Inches(4.22), height=Inches(5.06))

    # Right 2x2 Quadrant Cards (23 total body tokens!)
    quads = [
        ("+56,52%", "Tăng doanh thu & đơn", C_TEAL, C_TEAL_TINT, C_TEAL),
        ("60%–66%", "ROAS cao nghiêng khách cũ", C_NAVY, C_BG_SOFT, C_BORDER),
        ("-19,47 đ%", "Sụt thanh toán mobile-3.2", C_WARN, C_WARN_TINT, C_WARN),
        ("23,86%*", "Trả Jeans CM027–030 size v2", C_WARN, C_WARN_TINT, C_WARN),
    ]
    q_coords = [(5.38, 1.44), (9.14, 1.44), (5.38, 4.18), (9.14, 4.18)]
    for (qx, qy), (big_num, qlbl, acc, qbg, qbrd) in zip(q_coords, quads):
        _rect(s2, qx, qy, 3.54, 2.52, qbg, qbrd, 1.2, rounded=True)
        _rect(s2, qx, qy, 3.54, 0.09, acc)
        ncol = C_WARN_DARK if acc == C_WARN else (C_TEAL_DARK if acc == C_TEAL else C_NAVY)
        _txt(s2, qx + 0.26, qy + 0.48, 3.02, 0.86, big_num, size_pt=36.0, bold=True, color=ncol)
        _txt(s2, qx + 0.26, qy + 1.50, 3.02, 0.72, qlbl, size_pt=15.0, bold=True, color=C_NAVY)

    _set_notes(s2, m2)

    # =========================================================================
    # SLIDE 3 — SOLUTION (Layout C: 5-Stage Horizontal Pipeline Infographic)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    m3 = SLIDES_META[2]
    _set_bg(s3, C_WHITE)
    _add_consulting_header_footer(s3, m3)

    stages = [
        ("01", "Dữ liệu", "4,52M dòng", C_NAVY, C_BG_SOFT),
        ("02", "Phân tích", "8 chẩn đoán", C_TEAL, C_TEAL_TINT),
        ("03", "Dashboard", "3 trang", C_NAVY, C_BG_SOFT),
        ("04", "AI Agent", "30/30 PASS", C_TEAL, C_TEAL_TINT),
        ("05", "Quyết định", "5 ưu tiên", C_NAVY, C_NAVY),
    ]
    # 5 cards across x = 0.65 .. 12.68 (card w = 2.12, gap = 0.36 with chevron arrow)
    for idx, (sno, stitle, ssub, scol, sbg) in enumerate(stages):
        sx = 0.65 + idx * 2.48
        sy = 1.88
        sw, sh = 2.12, 3.35
        is_last = idx == 4
        brd = C_TEAL if scol == C_TEAL else C_BORDER
        _rect(s3, sx, sy, sw, sh, sbg, None if is_last else brd, 1.3, rounded=True)
        if not is_last:
            _rect(s3, sx, sy, sw, 0.09, scol)

        # Number circle
        circ_bg = C_TEAL if is_last else scol
        _oval(s3, sx + (sw - 0.74) / 2, sy + 0.42, 0.74, circ_bg)
        _txt(
            s3, sx + (sw - 0.74) / 2, sy + 0.42, 0.74, 0.74,
            sno, size_pt=16.0, bold=True, color=C_WHITE,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, is_meta=True,
        )

        t_col = C_WHITE if is_last else C_NAVY
        sub_col = C_TEAL if is_last else (C_TEAL_DARK if scol == C_TEAL else C_MUTED)
        _txt(s3, sx + 0.12, sy + 1.46, sw - 0.24, 0.55, stitle, size_pt=18.0, bold=True, color=t_col, align=PP_ALIGN.CENTER)
        _txt(s3, sx + 0.12, sy + 2.18, sw - 0.24, 0.55, ssub, size_pt=15.0, bold=True, color=sub_col, align=PP_ALIGN.CENTER)

        if idx < 4:
            _chevron_arrow(s3, sx + sw + 0.08, sy + 1.48, 0.20, 0.38, C_TEAL)

    # Bottom Orange Governance Guardrail Ribbon (3 tokens: "KPI-08B, KPI-21 [BLOCKED]")
    _rect(s3, 0.65, 5.66, 12.033, 0.92, C_WARN_TINT, C_WARN, 1.5, rounded=True)
    _rect(s3, 0.65, 5.66, 0.12, 0.92, C_WARN)
    _txt(
        s3, 1.00, 5.66, 11.40, 0.92,
        "KPI-08B, KPI-21 [BLOCKED]",
        size_pt=17.0, bold=True, color=C_WARN_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    )
    _set_notes(s3, m3)

    # =========================================================================
    # SLIDE 4 — KEY FINDINGS (Layout D: 3 Big-Number + Bespoke 300-DPI Chart Columns)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    m4 = SLIDES_META[3]
    _set_bg(s4, C_WHITE)
    _add_consulting_header_footer(s4, m4)

    cols_s4 = [
        ("23,86%", "Trả Jeans size v2 [PROXY]", ASSETS_DIR / "chart_f1_jeans_size.png", C_WARN, C_WARN_DARK),
        ("-19,47 đ%", "Rơi thanh toán mobile-3.2", ASSETS_DIR / "chart_f2_mobile_funnel.png", C_WARN, C_WARN_DARK),
        ("50.785 đ", "CAC mới Google chung", ASSETS_DIR / "chart_f3_marketing_mix.png", C_TEAL, C_TEAL_DARK),
    ]
    for idx, (bnum, blbl, cpath, bar_c, num_c) in enumerate(cols_s4):
        cx = 0.65 + idx * 4.11
        cy = 1.42
        cw, ch = 3.81, 5.32
        _rect(s4, cx, cy, cw, ch, C_WHITE, C_BORDER, 1.2, rounded=True)
        _rect(s4, cx, cy, cw, 0.09, bar_c)
        _txt(s4, cx + 0.22, cy + 0.22, cw - 0.44, 0.72, bnum, size_pt=34.0, bold=True, color=num_c)
        _txt(s4, cx + 0.22, cy + 0.96, cw - 0.44, 0.42, blbl, size_pt=14.0, bold=True, color=C_NAVY)
        _rect(s4, cx + 0.22, cy + 1.46, cw - 0.44, 0.015, C_BORDER)
        _pic_contain(s4, cpath, cx + 0.10, cy + 1.58, cw - 0.20, 3.60, pad=0.04)

    _set_notes(s4, m4)

    # =========================================================================
    # SLIDE 5 — PRODUCT DEMO (Layout E: Soft-Gray Dual Browser Mockup Showcase)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    m5 = SLIDES_META[4]
    _set_bg(s5, C_BG_SOFT)
    _add_consulting_header_footer(s5, m5)

    mockups = [
        (
            0.65, "Dashboard 3 Trang", "10/10 khớp gốc",
            ROOT_DIR / "Unified_App/screenshots/02_unified_f1_attribution_port8500.png",
            C_NAVY,
        ),
        (
            6.80, "AI Growth Assistant", "30/30 kiểm thử",
            ROOT_DIR / "Unified_App/screenshots/05_unified_g_assistant_port8500.png",
            C_TEAL_DARK,
        ),
    ]
    for mx, mtitle, mbadge, mimg, mcol in mockups:
        my, mw, mh = 1.42, 5.88, 5.32
        # Outer white browser window card
        _rect(s5, mx, my, mw, mh, C_WHITE, C_BORDER, 1.3, rounded=True, radius_adj=0.03)
        # Top browser bar
        _rect(s5, mx, my, mw, 0.56, C_NAVY)
        # 3 minimalist traffic-light dots
        _oval(s5, mx + 0.20, my + 0.21, 0.13, C_WARN)
        _oval(s5, mx + 0.40, my + 0.21, 0.13, C_TEAL)
        _oval(s5, mx + 0.60, my + 0.21, 0.13, C_LIGHT_TEXT)

        _txt(s5, mx + 0.88, my + 0.08, 3.10, 0.40, mtitle, size_pt=14.0, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)

        # Right status pill inside browser bar
        _rect(s5, mx + mw - 1.92, my + 0.11, 1.74, 0.34, C_TEAL if mcol != C_NAVY else C_WHITE, None, rounded=True, radius_adj=0.35)
        p_txt_col = C_WHITE if mcol != C_NAVY else C_NAVY
        _txt(
            s5, mx + mw - 1.92, my + 0.11, 1.74, 0.34,
            mbadge, size_pt=11.0, bold=True, color=p_txt_col,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
        )

        # Live UI Screenshot
        _pic_contain(s5, mimg, mx + 0.10, my + 0.64, mw - 0.20, mh - 0.74, pad=0.02)

    _set_notes(s5, m5)

    # =========================================================================
    # SLIDE 6 — RECOMMENDATIONS (Layout F: 2-Tier Staggered Action Cards)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    m6 = SLIDES_META[5]
    _set_bg(s6, C_WHITE)
    _add_consulting_header_footer(s6, m6)

    # Top Tier: 2 Urgent Operational Cards (w = 5.86, h = 2.42)
    top_cards = [
        ("01", "Chỉnh size v2 Jeans", "< 3%", C_WARN, C_WARN_TINT, C_WARN_DARK),
        ("02", "Kiểm soát bản Mobile", "≥ 54%", C_TEAL, C_TEAL_TINT, C_TEAL_DARK),
    ]
    for idx, (ano, atitle, akpi, acc, abg, kcol) in enumerate(top_cards):
        ax = 0.65 + idx * 6.17
        ay, aw, ah = 1.46, 5.86, 2.44
        _rect(s6, ax, ay, aw, ah, abg, acc, 1.4, rounded=True)
        _rect(s6, ax, ay, 0.12, ah, acc)
        # Step badge (meta)
        _oval(s6, ax + 0.32, ay + 0.34, 0.64, acc)
        _txt(s6, ax + 0.32, ay + 0.34, 0.64, 0.64, ano, size_pt=15.0, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, is_meta=True)
        # Big KPI Target on top-right
        _txt(s6, ax + 3.55, ay + 0.28, 2.05, 0.76, akpi, size_pt=32.0, bold=True, color=kcol, align=PP_ALIGN.RIGHT)
        # Concise Action Title
        _txt(s6, ax + 0.32, ay + 1.38, 5.25, 0.72, atitle, size_pt=20.0, bold=True, color=C_NAVY)

    # Bottom Tier: 3 Growth & Foundation Cards (w = 3.81, h = 2.50)
    bot_cards = [
        ("03", "Thí điểm S1*", "15–20%", C_NAVY, C_BG_SOFT, C_NAVY),
        ("04", "CRM Siêu sale", "28,8%", C_TEAL, C_BG_SOFT, C_TEAL_DARK),
        ("05", "Bổ sung COGS", "POAS", C_NAVY, C_BG_SOFT, C_NAVY),
    ]
    for idx, (ano, atitle, akpi, acc, abg, kcol) in enumerate(bot_cards):
        bx = 0.65 + idx * 4.11
        by, bw, bh = 4.20, 3.81, 2.52
        _rect(s6, bx, by, bw, bh, abg, C_BORDER, 1.2, rounded=True)
        _rect(s6, bx, by, bw, 0.09, acc)
        _oval(s6, bx + 0.26, by + 0.34, 0.58, acc)
        _txt(s6, bx + 0.26, by + 0.34, 0.58, 0.58, ano, size_pt=14.0, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, is_meta=True)
        _txt(s6, bx + 1.65, by + 0.30, 1.90, 0.68, akpi, size_pt=26.0, bold=True, color=kcol, align=PP_ALIGN.RIGHT)
        _txt(s6, bx + 0.26, by + 1.42, bw - 0.52, 0.72, atitle, size_pt=17.5, bold=True, color=C_NAVY)

    _set_notes(s6, m6)

    # =========================================================================
    # SLIDE 7 — CLOSING (Layout G: Deep-Navy Keynote Canvas + Value Tiles + Photo Inset)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    m7 = SLIDES_META[6]
    _set_bg(s7, C_NAVY)
    _add_consulting_header_footer(s7, m7, dark_mode=True)

    # Left Hero Closing Statement (14 words)
    _rect(s7, 0.65, 1.60, 0.10, 1.55, C_TEAL)
    _txt(
        s7, 0.96, 1.62, 7.15, 1.50,
        "Khóa rò rỉ vận hành trước, mở rộng khách mới bằng dữ liệu kiểm chứng.",
        size_pt=24.0, bold=True, color=C_WHITE, line_spacing=1.25, valign=MSO_ANCHOR.MIDDLE,
    )

    # 3 Value Tiles (9 tokens total: "0 đ / Tăng chi", "100% / Khớp gốc", "24h / Cảnh báo")
    val_tiles = [
        ("0 đ", "Tăng chi", C_TEAL),
        ("100%", "Khớp gốc", C_WHITE),
        ("24h", "Cảnh báo", C_TEAL),
    ]
    for idx, (vbig, vlbl, vcol) in enumerate(val_tiles):
        vx = 0.65 + idx * 2.56
        vy, vw, vh = 3.78, 2.34, 2.68
        _rect(s7, vx, vy, vw, vh, C_NAVY_CARD, C_TEAL if idx == 0 else None, 1.1, rounded=True)
        _txt(s7, vx + 0.16, vy + 0.46, vw - 0.32, 0.90, vbig, size_pt=34.0, bold=True, color=vcol, align=PP_ALIGN.CENTER)
        _txt(s7, vx + 0.16, vy + 1.56, vw - 0.32, 0.60, vlbl, size_pt=16.0, bold=True, color=C_LIGHT_TEXT, align=PP_ALIGN.CENTER)

    # Right Editorial Photo Inset framed in Teal
    _rect(s7, 8.52, 1.56, 4.16, 4.92, C_NAVY_CARD, C_TEAL, 1.6, rounded=True)
    s7.shapes.add_picture(str(hero_s7_crop), Inches(8.64), Inches(1.68), width=Inches(3.92), height=Inches(4.68))

    _set_notes(s7, m7)

    out_pptx = OUT_DIR / "BG9_executive_overview_7min_v2.pptx"
    prs.save(out_pptx)
    return out_pptx


def build_script_v2_md() -> Path:
    total_sec = sum(s["duration_sec"] for s in SLIDES_META)
    assert total_sec == 420, f"Expected 420s, got {total_sec}s"

    lines = [
        "# KỊCH BẢN & SPEAKER NOTES THUYẾT TRÌNH 7 PHÚT — EXECUTIVE CONSULTING EDITION (`v2.0`)",
        "",
        "- **Dự án:** COOLMATE ANALYTICS AGENT (`CM-GRW-DA-10`)",
        "- **Thông điệp xuyên suốt:** *“Coolmate tăng trưởng, nhưng cần tối ưu chất lượng tăng trưởng và hiệu quả vận hành.”*",
        "- **Cấu trúc:** Đúng **`7` slides / `7` phút (`420 giây`)** — `7` bố cục tư vấn chiến lược khác nhau hoàn toàn, tối đa `≤ 25` từ nội dung hiển thị chính trên mỗi slide.",
        "- **Tệp bàn giao:** `BG9_executive_overview_7min_v2.pptx` & `BG9_executive_overview_7min_v2.pdf`",
        "- **Hệ màu & Thẩm mỹ:** Navy `#142D4E` • Teal `#18A999` • Trắng `#FFFFFF` / Ghi sáng `#F5F7FA` • Cam cảnh báo `#F2A65A` • Font `Arial`",
        "- **Bảo toàn dự án:** Kế thừa `100%` số liệu `BG4–BG9 APPROVED`, không ghi đè bản 15 phút `APPROVED`, không chạy lại phân tích (`132/132` SHA-256 bất biến).",
        "",
        "---",
        "",
        "## 1. Cấu trúc 7 Slide, Bố cục & Phân bổ Thời lượng (`Tổng = 420 giây = 07:00`)",
        "",
        "| Slide | Tiêu đề Slide | Bố cục Trực quan (7 Layouts riêng) | Thời lượng | Khung giờ |",
        "| :---: | :--- | :--- | ---: | :---: |",
    ]
    for m in SLIDES_META:
        lines.append(
            f"| **0{m['num']}** | **{m['title']}** | {m['layout_name']} | `{m['duration_sec']}s` | `{m['window']}` |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Speaker Notes Chi tiết Đủ 7 Phút (Ngôn ngữ Kinh doanh Phổ thông)",
        "",
    ])

    for m in SLIDES_META:
        speech = m["notes"].split("] ", 1)[1] if "] " in m["notes"] else m["notes"]
        words = len(speech.split())
        lines.extend([
            f"### Slide {m['num']} (`{m['window']}` | `{m['duration_sec']} giây` | `~{words} âm tiết`) — {m['title']}",
            f"- **Lời thuyết trình (Speaker Notes):**",
            f"  > {speech}",
            f"- **Câu chuyển tiếp:** *{m['transition']}*",
            f"- **Nguồn & Cảnh báo chân trang:** `{m['source']}`",
            "",
        ])

    out_md = OUT_DIR / "BG9_overview_7min_v2_script_and_notes.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    return out_md


if __name__ == "__main__":
    pptx_p = build_deck_v2()
    md_p = build_script_v2_md()
    print(json.dumps({
        "ok": True,
        "pptx": str(pptx_p),
        "pptx_bytes": pptx_p.stat().st_size,
        "script_md": str(md_p),
        "script_md_bytes": md_p.stat().st_size,
        "slides": len(SLIDES_META),
        "total_duration_seconds": sum(s["duration_sec"] for s in SLIDES_META),
    }, ensure_ascii=False, indent=2))
