"""
BG9 Phase 2 — Executive Presentation Builder (13 Slides = Exactly 15 Minutes / 900s).
Theme: Coolmate Light White & Green (#FFFFFF, #1E7E48, #145A32).
100% grounded in BG1-BG8 APPROVED & BG9 Phase 1 Report. Zero KPI recalculation.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
OUT_DIR = Path(__file__).resolve().parent

# Color Palette (Coolmate Light White / Green)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_GREEN = RGBColor(0x1E, 0x7E, 0x48)
C_GREEN_DARK = RGBColor(0x14, 0x5A, 0x32)
C_GREEN_SOFT = RGBColor(0xF1, 0xF8, 0xF4)
C_GREEN_BORDER = RGBColor(0xA9, 0xDF, 0xBF)
C_TEXT = RGBColor(0x1B, 0x2A, 0x22)
C_MUTED = RGBColor(0x52, 0x65, 0x5B)
C_AMBER_BG = RGBColor(0xFF, 0xF9, 0xEB)
C_AMBER_BORDER = RGBColor(0xD9, 0x82, 0x2B)
C_RED_BG = RGBColor(0xFD, 0xED, 0xEC)
C_RED_TEXT = RGBColor(0xA9, 0x32, 0x26)
C_GRAY_ROW = RGBColor(0xF7, 0xFB, 0xF8)


def _new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def _add_header_footer(
    slide,
    slide_num: int,
    title: str,
    headline: str,
    source_text: str,
    duration_str: str,
) -> None:
    # Top green accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_GREEN
    bar.line.fill.background()

    # Slide title
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(10.8), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Segoe UI"
    r.font.size = Pt(20)
    r.font.bold = True
    r.font.color.rgb = C_GREEN_DARK

    # Duration badge top-right
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.45), Inches(0.20), Inches(1.40), Inches(0.34))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_GREEN_SOFT
    badge.line.color.rgb = C_GREEN
    badge.line.width = Pt(1)
    btf = badge.text_frame
    btf.word_wrap = False
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = f"S{slide_num:02d} • {duration_str}"
    br.font.name = "Segoe UI"
    br.font.size = Pt(10)
    br.font.bold = True
    br.font.color.rgb = C_GREEN_DARK

    # Key headline strip
    hb = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.68), Inches(12.35), Inches(0.46))
    hb.fill.solid()
    hb.fill.fore_color.rgb = C_GREEN_SOFT
    hb.line.color.rgb = C_GREEN_BORDER
    hb.line.width = Pt(0.75)
    htf = hb.text_frame
    htf.word_wrap = True
    htf.vertical_anchor = MSO_ANCHOR.MIDDLE
    htf.margin_left = Inches(0.12)
    htf.margin_right = Inches(0.12)
    hp = htf.paragraphs[0]
    hr = hp.add_run()
    hr.text = headline
    hr.font.name = "Segoe UI"
    hr.font.size = Pt(11.5)
    hr.font.bold = True
    hr.font.color.rgb = C_TEXT

    # Footer line + source citation
    fb = slide.shapes.add_textbox(Inches(0.5), Inches(7.12), Inches(12.35), Inches(0.30))
    ftf = fb.text_frame
    ftf.word_wrap = True
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = f"Nguồn: {source_text}  |  Coolmate Analytics Agent (CM-GRW-DA-10) – Kỳ 2024–2025"
    fr.font.name = "Segoe UI"
    fr.font.size = Pt(8.5)
    fr.font.color.rgb = C_MUTED


def _add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    value: str,
    subtitle: str,
    bg_color: RGBColor = C_GREEN_SOFT,
    border_color: RGBColor = C_GREEN,
    val_color: RGBColor = C_GREEN_DARK,
) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = bg_color
    box.line.color.rgb = border_color
    box.line.width = Pt(1.2)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = "Segoe UI"
    r1.font.size = Pt(10)
    r1.font.bold = True
    r1.font.color.rgb = C_MUTED

    p2 = tf.add_paragraph()
    p2.space_before = Pt(4)
    r2 = p2.add_run()
    r2.text = value
    r2.font.name = "Segoe UI"
    r2.font.size = Pt(18)
    r2.font.bold = True
    r2.font.color.rgb = val_color

    p3 = tf.add_paragraph()
    p3.space_before = Pt(3)
    r3 = p3.add_run()
    r3.text = subtitle
    r3.font.name = "Segoe UI"
    r3.font.size = Pt(9.5)
    r3.font.color.rgb = C_TEXT


def _add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    box_title: str,
    items: list[tuple[str, str]],
    bg_color: RGBColor = C_WHITE,
    border_color: RGBColor = C_GREEN_BORDER,
    font_pt: float = 10.5,
) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = bg_color
    box.line.color.rgb = border_color
    box.line.width = Pt(1.0)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.15)
    tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = box_title
    r0.font.name = "Segoe UI"
    r0.font.size = Pt(11.5)
    r0.font.bold = True
    r0.font.color.rgb = C_GREEN_DARK

    for lead, body in items:
        p = tf.add_paragraph()
        p.space_before = Pt(5)
        r_b = p.add_run()
        r_b.text = f"• {lead}: " if lead else "• "
        r_b.font.name = "Segoe UI"
        r_b.font.size = Pt(font_pt)
        r_b.font.bold = True
        r_b.font.color.rgb = C_TEXT
        r_t = p.add_run()
        r_t.text = body
        r_t.font.name = "Segoe UI"
        r_t.font.size = Pt(font_pt)
        r_t.font.color.rgb = C_TEXT


def _add_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_pt: float = 9.5,
) -> None:
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_widths:
        for idx, cw in enumerate(col_widths):
            tbl.columns[idx].width = Inches(cw)

    for c_idx, hdr in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_GREEN
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = hdr
        r.font.name = "Segoe UI"
        r.font.size = Pt(font_pt)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(rows, 1):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_GRAY_ROW if r_idx % 2 == 0 else C_WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_pt)
            r.font.bold = (c_idx == 0)
            r.font.color.rgb = C_TEXT


def _fit_picture(slide, img_rel_path: str, left: float, top: float, max_w: float, max_h: float) -> None:
    img_path = ROOT_DIR / img_rel_path
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def _set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def build_deck() -> Path:
    prs = _new_prs()
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Cover & Scope (00:45)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    top_band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.22))
    top_band.fill.solid()
    top_band.fill.fore_color.rgb = C_GREEN
    top_band.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.7), Inches(0.75), Inches(11.9), Inches(1.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)"
    r.font.name = "Segoe UI"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = C_GREEN

    p2 = tf.add_paragraph()
    p2.space_before = Pt(6)
    r2 = p2.add_run()
    r2.text = "Giải pháp Phân tích Tăng trưởng, Phễu Chuyển đổi & Hàng Trả lại"
    r2.font.name = "Segoe UI"
    r2.font.size = Pt(28)
    r2.font.bold = True
    r2.font.color.rgb = C_GREEN_DARK

    p3 = tf.add_paragraph()
    p3.space_before = Pt(6)
    r3 = p3.add_run()
    r3.text = "Trả lời trực diện định hướng Giám đốc (ST-07): Quý tới cần sửa gì trước và phân bổ ngân sách marketing thế nào?"
    r3.font.name = "Segoe UI"
    r3.font.size = Pt(14)
    r3.font.color.rgb = C_TEXT

    # 3 architecture blocks
    _add_card(s1, 0.7, 2.55, 3.8, 1.75, "1. NỀN TẢNG DỮ LIỆU (BG1–BG3)", "4,52M dòng sạch", "10 CSV nguồn (4.534.646 dòng) → tách 10.150 trùng lặp; lọc 2024–2025 (CR-07); hợp đồng CR-05 0 fan-out.")
    _add_card(s1, 4.75, 2.55, 3.8, 1.75, "2. CHẨN ĐOÁN THỐNG KÊ (BG4–BG5)", "8 Câu hỏi Q1–Q8", "Attribution đa điểm chạm, KOL Event Study, Phễu DiD/CMH, AI Return (Kappa 0,9090), Cohort KM & Mô phỏng Q8.")
    _add_card(s1, 8.8, 2.55, 3.8, 1.75, "3. HỆ THỐNG BÀN GIAO (BG6–BG8)", "Dashboard + AI + 4 Luồng", "Streamlit Dashboard (10/10 đối soát), AI Agent (30/30 PASS), 4 Sơ đồ Quy trình & 5 Hành động ưu tiên.")

    # Disclaimer strip
    disc = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(4.65), Inches(11.9), Inches(1.55))
    disc.fill.solid()
    disc.fill.fore_color.rgb = C_AMBER_BG
    disc.line.color.rgb = C_AMBER_BORDER
    disc.line.width = Pt(1)
    dtf = disc.text_frame
    dtf.word_wrap = True
    dtf.margin_left = Inches(0.18)
    dtf.margin_right = Inches(0.18)
    dtf.margin_top = Inches(0.10)
    dp1 = dtf.paragraphs[0]
    dr1 = dp1.add_run()
    dr1.text = "NGUYÊN TẮC MINH BẠCH DỮ LIỆU XUYÊN SUỐT BÀI TRÌNH BÀY:"
    dr1.font.name = "Segoe UI"
    dr1.font.size = Pt(10.5)
    dr1.font.bold = True
    dr1.font.color.rgb = C_RED_TEXT
    for line in [
        "• Doanh thu tính trên orders.total_validated (công thức subtotal - discount + shipping_fee, đã xử lý 145 đơn 10x), chưa phải tiền thực thu COD/cổng TT.",
        "• Giữ cứng KPI-08B (thiếu return_qty) & KPI-21 POAS (thiếu COGS) = BLOCKED; KPI-08C = [PROXY]; KPI-20 & Q8 = [CONDITIONAL].",
        "• Phân biệt rạch ròi FACT (bằng chứng quá khứ As-Is) vs INFERENCE (suy luận/ước lượng) vs RECOMMENDATION (đề xuất To-Be).",
    ]:
        dp = dtf.add_paragraph()
        dp.space_before = Pt(3)
        dr = dp.add_run()
        dr.text = line
        dr.font.name = "Segoe UI"
        dr.font.size = Pt(9.5)
        dr.font.color.rgb = C_TEXT

    f1 = s1.shapes.add_textbox(Inches(0.7), Inches(6.95), Inches(11.9), Inches(0.35))
    fp1 = f1.text_frame.paragraphs[0]
    fr1 = fp1.add_run()
    fr1.text = "Báo cáo Ban Giám đốc • Thời lượng: 15 phút (13 Slides) • Dữ liệu 01/01/2024 – 31/12/2025 • Baseline 124/124 APPROVED"
    fr1.font.name = "Segoe UI"
    fr1.font.size = Pt(9.5)
    fr1.font.color.rgb = C_MUTED
    _set_notes(s1, "[00:45] Chào Ban Giám đốc. Trong 15 phút tới, chúng tôi trình bày kết quả dự án Coolmate Analytics Agent dựa trên hơn 4,5 triệu bản ghi sạch giai đoạn 2024–2025, trả lời thẳng câu hỏi ST-07: Quý tới cần sửa gì trước và phân bổ ngân sách marketing thế nào. Chuyển tiếp: Trước hết, mời xem bức tranh tổng quan ở Slide 2.")

    # =========================================================================
    # SLIDE 2: Executive Summary (01:15)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _add_header_footer(
        s2, 2,
        "Tóm tắt Điều hành: Sửa 2 Điểm Rò rỉ Trước Khi Dịch chuyển Ngân sách",
        "Thông điệp chính: Doanh thu thuần tăng +56,52% YoY nhưng hoàn tiền tăng gấp đôi (+115,30% YoY); cần bịt lỗi Size v2 & Mobile Checkout trước khi thí điểm S1.",
        "bg4_01_summary.json; BG5_EXECUTIVE_SUMMARY.md; BG8_recommendations_opex_and_risks.md",
        "01:15",
    )
    _add_card(s2, 0.5, 1.32, 2.9, 1.45, "DOANH THU THUẦN (KPI-05)", "36,59 tỷ VNĐ", "61.919 đơn giao (+56,52% YoY)\n[total_validated – FACT]")
    _add_card(s2, 3.65, 1.32, 2.9, 1.45, "HOÀN TIỀN (KPI-07)", "1,84 tỷ VNĐ", "+115,30% YoY (gấp đôi tốc độ DT)\n[FACT]", bg_color=C_RED_BG, border_color=C_RED_TEXT, val_color=C_RED_TEXT)
    _add_card(s2, 6.8, 1.32, 2.9, 1.45, "RÒ RỈ #1: SIZE v2 JEAN", "23,86%", "CM027–030 vọt từ 1,63% (sau 15/03)\n[KPI-08C PROXY – FACT]", bg_color=C_RED_BG, border_color=C_RED_TEXT, val_color=C_RED_TEXT)
    _add_card(s2, 9.95, 1.32, 2.9, 1.45, "RÒ RỈ #2: MOBILE-3.2", "-19,47 pp", "Checkout→Payment rơi xuống 34,63%\n[~1.315–1.933 đơn INFERENCE]", bg_color=C_AMBER_BG, border_color=C_AMBER_BORDER, val_color=C_RED_TEXT)

    _add_table(
        s2, 0.5, 3.00, 12.35, 3.90,
        ["Thứ tự", "Hành động Ưu tiên (To-Be)", "Bằng chứng Gốc (As-Is)", "Bộ phận Chủ trì", "Tác động / Kiểm soát"],
        [
            ["1 (Khẩn)", "ACT-01: Thu hồi / sửa bảng size v2 (CM027–030)", "Lỗi size 46,29% (929,14M); Jean v2 = 23,86%", "Sản phẩm / R&D", "Cắt nhóm hoàn tiền lớn nhất"],
            ["2 (Khẩn)", "ACT-02: Canary Rollout (10→50→100%) & Telemetry Mobile", "mobile-3.2 rơi -19,47 pp (DiD -1,32 pp)", "Sản phẩm số & KT", "Ngăn lặp lại tổn thất 72 ngày"],
            ["3 (Ngắn hạn)", "ACT-03: Position-based + Thí điểm S1 (15–20%) + Geo-lift", "Brand/Retarg 60–66% khách cũ; S1 +61,15M*", "Growth Marketing", "Δ Ngân sách = 0; đo iROAS thực"],
            ["4 (Trung hạn)", "ACT-04: CRM kích hoạt đơn thứ 2 (30–60d) khách Siêu sale", "RPR 180d Siêu sale 19,61% vs Thường 28,77%", "CRM / Retention", "Thu hẹp chênh lệch -9,16 pp"],
            ["5 (Nền tảng)", "ACT-05: Bổ sung return_qty, COGS, Email spend vào ERP", "KPI-08B & KPI-21 đang BLOCKED", "IT / Tài chính", "Mở khóa đo lợi nhuận POAS"],
        ],
        col_widths=[1.2, 3.85, 3.1, 1.8, 2.4],
        font_pt=9.5,
    )
    _set_notes(s2, "[01:15] Bức tranh 2024–2025 đạt 36,59 tỷ VNĐ doanh thu thuần (+56,52% YoY), nhưng tiền hoàn trả tăng tới 115,30% YoY. Hai điểm rò rỉ nghiêm trọng nhất nằm ở bảng size v2 quần jean (23,86%) và bản mobile-3.2 (-19,47 pp). Do đó thứ tự vàng là sửa hai lỗ hổng này trước, rồi mới thí điểm tái phân bổ S1 kèm Geo-lift (*lưu ý Q8 là mô phỏng CONDITIONAL). Chuyển tiếp: Các kết quả này dựa trên nền tảng dữ liệu nào? Mời xem Slide 3.")

    # =========================================================================
    # SLIDE 3: Data Foundation & Q3 Matrix (01:15)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _add_header_footer(
        s3, 3,
        "Nền tảng Dữ liệu Đáng tin cậy & Kết quả Kiểm định 6 Nhận định (Q3)",
        "Thông điệp chính: Làm sạch có kiểm soát (0 fan-out, 0 tự bịa số) và bác bỏ 5/6 giả định nội bộ bằng kiểm định thống kê.",
        "BG3_2_CLOSURE_CONFIRMATION_REPORT.md; Q3_claims_reference.md; BG5_Q3_hypothesis_testing.md; bg5_q1_monthly_trend.png",
        "01:15",
    )
    _add_table(
        s3, 0.5, 1.30, 7.25, 4.10,
        ["Mã", "Nhận định Nội bộ (Mục 3 CM-GRW-DA-10)", "Kết quả", "Bằng chứng Cốt lõi"],
        [
            ["ST-01", "Nhân đôi ngân sách Brand & Retarg", "BÁC BỎ", "66,17% & 60,07% Khách cũ (χ²=16.847)"],
            ["ST-02", "KOL ít đơn gắn mã nên kém hiệu quả", "BÁC BỎ*", "+112,21M/đợt (69% untagged) [COND]"],
            ["ST-03", "Cập nhật thanh toán 2025 không ảnh hưởng", "BÁC BỎ", "mobile-3.2 rơi -19,47 pp (z=-42,56)"],
            ["ST-04", "Trả hàng chủ yếu do khách đổi ý", "BÁC BỎ", "Đổi ý 14,80%; Size 46,29%; v2 23,86%"],
            ["ST-05", "Siêu sale tạo khách trung thành tốt nhất", "BÁC BỎ", "RPR 19,61% vs 28,77% (-9,16 pp)"],
            ["ST-06", "Ngưỡng freeship không ảnh hưởng hành vi", "BÁC BỎ MÔ TẢ", "Tụ đám 1,1301x (PHI NHÂN QUẢ CVR)"],
        ],
        col_widths=[0.75, 2.75, 1.25, 2.50],
        font_pt=9.2,
    )
    _add_bullets(
        s3, 0.5, 5.55, 7.25, 1.42,
        "Kỷ luật Dữ liệu BG3.2 (CONDITIONALLY_CLOSED)",
        [
            ("Tách trùng lặp 100% khôi phục", "10.150 dòng dư → QT-01..03; còn 4.524.496 dòng sạch."),
            ("Bảo toàn & Mirror", "QT-04 (661 dòng/329 đơn), QT-05 (CR-05 0 fan-out), QT-06 (145 đơn 10x)."),
            ("Khóa cứng", "Giữ 33 NULL spend_vnd; lọc 2 đơn 2026-01-01 (CR-07); KPI-08B/21 = BLOCKED."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.0,
    )
    _fit_picture(s3, "E_Business_Diagnostics/charts/bg5_q1_monthly_trend.png", 7.90, 1.35, 4.95, 3.35)
    _add_card(s3, 7.90, 4.85, 2.40, 1.20, "TẬP TRUNG ĐỊA LÝ", "64,14%", "TP.HCM 33,96% + HN 30,18%")
    _add_card(s3, 10.45, 4.85, 2.40, 1.20, "SIÊU SALE vs THƯỜNG", "1,96×", "91,60M vs 46,75M/ngày")
    _set_notes(s3, "[01:15] Nền tảng dữ liệu được làm sạch mà không xóa mù: tách 10.150 bản sao trùng sang Quarantine, giữ hợp đồng CR-05 không fan-out và khóa cứng các KPI thiếu dữ liệu như KPI-08B và KPI-21. Kết quả kiểm định 6 nhận định nội bộ cho thấy cả 5 giả định về ROAS, KOL, Mobile, lý do trả hàng và Siêu sale đều sai, còn freeship 299k chỉ có tụ đám mô tả. Chuyển tiếp: Hãy đi sâu vào điểm rò rỉ lớn nhất về tiền hoàn ở Slide 4.")

    # =========================================================================
    # SLIDE 4: Returns & Size Chart v2 (01:30)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _add_header_footer(
        s4, 4,
        "Điểm Rò rỉ #1 (Q6): Lỗi Kích cỡ 46,29% & Cú Sốc Bảng Size v2 Quần Jean",
        "Thông điệp chính: Khách đổi ý chỉ chiếm 14,80%; lỗi kích cỡ chiếm 46,29% (929,14M VNĐ), riêng Quần jean size v2 vọt lên 23,86%.",
        "bg4_04_summary.json; BG4_returns_7_group_summary.csv; BG4_size_chart_did.csv; bg4_returns_7_groups.png; bg4_size_chart_did.png",
        "01:30",
    )
    _fit_picture(s4, "D_Advanced_Analytics/return_classification/charts/bg4_returns_7_groups.png", 0.5, 1.28, 6.05, 3.65)
    _fit_picture(s4, "D_Advanced_Analytics/return_classification/charts/bg4_size_chart_did.png", 6.75, 1.28, 6.05, 3.65)

    _add_bullets(
        s4, 0.5, 5.05, 6.05, 1.92,
        "Phân loại AI 5.845 Bản ghi (Gold Standard 300 mẫu) [FACT]",
        [
            ("Độ tin cậy AI", "Cohen's Kappa = 0,9090; Locked Eval Macro-F1 = 1,0000 (6 lớp) / 0,8571 (7 lớp)."),
            ("Lỗi size (L1+L2)", "34,64% chật + 11,65% rộng = 46,29% số dòng (50,63% tiền hoàn = 929,14M)."),
            ("Đổi ý (L6)", "Chỉ 14,80% (865 dòng, CI [13,91%; 15,73%]) → Bác bỏ mạnh ST-04."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.5,
    )
    _add_bullets(
        s4, 6.75, 5.05, 6.05, 1.92,
        "Điểm nóng Quần jean & DiD Size v2 [KPI-08C PROXY – CR-05]",
        [
            ("Quần jean", "KPI-08C [PROXY] = 11,80% (hoàn 561,12M = 30,57% tổng hoàn; 75,38% do size)."),
            ("Size v2 (CM027–030)", "Sau 15/03/2025 vọt từ 1,63% → 23,86% (+22,24 pp, z=25,38); v1 ổn định 1,32% → 1,15%."),
            ("Lưu ý & Hành động", "KPI-08B = BLOCKED; cỡ mẫu 4 vs 2 SKU; As-Is kéo dài hết 2025 → To-Be: ACT-01."),
        ],
        bg_color=C_AMBER_BG,
        border_color=C_AMBER_BORDER,
        font_pt=9.5,
    )
    _set_notes(s4, "[01:30] Trái với nhận định khách hay đổi ý, nhóm đổi ý chỉ chiếm 14,80%. Hơn 46% số đơn trả và hơn nửa số tiền hoàn đến từ lỗi kích cỡ, được phân loại bằng bộ AI đạt Kappa 0,9090. Đặc biệt trên Quần jean, sau ngày 15/03/2025 khi áp dụng bảng size v2 cho 4 mã CM027–CM030, tỷ lệ bản ghi trả do size tăng vọt từ 1,63% lên 23,86% và kéo dài tới hết năm 2025, trong khi nhóm đối chứng v1 giữ ổn định 1,15%. Đây là ưu tiên số 1 cần thu hồi/sửa ngay. Chuyển tiếp: Song song với rò rỉ sau mua là điểm nghẽn ngay tại cửa thanh toán Mobile ở Slide 5.")

    # =========================================================================
    # SLIDE 5: Funnel & mobile-3.2 (01:15)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _add_header_footer(
        s5, 5,
        "Điểm Rò rỉ #2 (Q5): Sự cố mobile-3.2 Gây Sụt -19,47 pp Chuyển đổi Thanh toán",
        "Thông điệp chính: Mobile chiếm 73,30% traffic nhưng bản mobile-3.2 trong 72 ngày đã làm gãy bước Checkout → Payment xuống còn 34,63%.",
        "BG4_funnel_by_device_site_version.csv; bg4_03_summary.json; BG5_Q5_funnel_diagnostics.md; bg4_funnel_site_version.png",
        "01:15",
    )
    _fit_picture(s5, "D_Advanced_Analytics/funnel/charts/bg4_funnel_site_version.png", 0.5, 1.30, 7.35, 4.30)

    _add_card(s5, 8.05, 1.30, 2.30, 1.30, "MOBILE-3.2 (10/06–20/08)", "34,63%", "So với 54,10% ở 3.1\n(-19,47 pp, z=-42,56)", bg_color=C_RED_BG, border_color=C_RED_TEXT, val_color=C_RED_TEXT)
    _add_card(s5, 10.55, 1.30, 2.30, 1.30, "MOBILE-3.3 (TỪ 21/08)", "55,35%", "Phục hồi ngay sau cutover\n[As-Is Observation]")
    _add_bullets(
        s5, 8.05, 2.78, 4.80, 2.82,
        "Kiểm soát Nhiễu & Quy mô Cơ hội",
        [
            ("DiD vs Desktop [FACT]", "Desktop cùng kỳ tăng 3,68% → 4,10%; DiD Mobile = -1,3221 pp."),
            ("Phân tầng kênh CMH", "χ²_CMH = 432,92 (p < 0,0001) → Bác bỏ mạnh ST-03."),
            ("Tách CR-16 [FACT]", "Toàn kỳ Presence 52,71% vs Strict 33,46% (98.269 cặp đảo ts)."),
            ("Cơ hội mất [INFERENCE]", "Ước tính ~1.315–1.933 đơn (~0,78–1,14 tỷ VNĐ)."),
        ],
        bg_color=C_WHITE,
        font_pt=9.5,
    )
    _add_bullets(
        s5, 0.5, 5.72, 12.35, 1.25,
        "Bài học Quy trình & Giới hạn Kỹ thuật (GAP-BG8-02)",
        [
            ("Lịch sử vs Đề xuất", "Dữ liệu cho thấy ngày 21/08 chuyển tức thời 100% sang mobile-3.3 (không có bằng chứng Canary trong quá khứ) và thiếu log iOS/Android/mã lỗi cổng TT. Do đó ACT-02 [To-Be] yêu cầu Canary Rollout 10→50→100% + telemetry."),
        ],
        bg_color=C_AMBER_BG,
        border_color=C_AMBER_BORDER,
        font_pt=9.5,
    )
    _set_notes(s5, "[01:15] Trong 72 ngày chạy bản mobile-3.2, tỷ lệ hoàn tất thanh toán trên Mobile rơi tự do -19,47 điểm phần trăm xuống 34,63%, trong khi Desktop cùng kỳ vẫn tăng trưởng, cho mức DiD -1,3221 pp và CMH 432,92. Quy mô cơ hội mất đi ước tính khoảng 1.315 đến 1.933 đơn hàng. Ngày 21/08 khi hệ thống chuyển tức thời sang bản 3.3, tỷ lệ này hồi phục ngay về 55,35%. Để tránh lặp lại sự cố 72 ngày, quy trình To-Be bắt buộc áp dụng Canary Rollout và bổ sung telemetry cổng thanh toán. Chuyển tiếp: Sau hai lỗ hổng vận hành, Slide 6 xem xét vì sao không nên nhân đôi ngân sách Brand và Retargeting.")

    # =========================================================================
    # SLIDE 6: Attribution & 33 NULL Spend (01:20)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _add_header_footer(
        s6, 6,
        "Chẩn đoán Marketing Đa kênh (Q2): Bẫy Last-click & Thiên lệch Khách cũ",
        "Thông điệp chính: Brand & Tiếp thị lại có 60%–66% doanh thu từ Khách cũ; Google từ khóa chung dẫn đầu hiệu quả tạo khách mới (New CAC = 50.785 VNĐ).",
        "BG4_channel_roas_cpa_30d.csv; BG5_Q2_channel_diagnostics.md; bg4_attr_channel_comparison.png; bg4_attr_new_vs_returning.png",
        "01:20",
    )
    _fit_picture(s6, "D_Advanced_Analytics/attribution/charts/bg4_attr_channel_comparison.png", 0.5, 1.30, 6.05, 3.60)
    _fit_picture(s6, "D_Advanced_Analytics/attribution/charts/bg4_attr_new_vs_returning.png", 6.75, 1.30, 6.05, 3.60)

    _add_bullets(
        s6, 0.5, 5.02, 6.05, 1.95,
        "Chênh lệch Mô hình & Thiên lệch Khách cũ [FACT]",
        [
            ("Last-click → Position-based", "Brand giảm -14,90% (ROAS 16,67× → 14,18×); Retarg giảm -16,03% (10,69× → 8,98×)."),
            ("Thiên lệch Khách cũ (STAT-02)", "Brand 66,17% & Retarg 60,07% là Khách cũ (χ²=16.847,16, V=0,6686) → Bác bỏ nhân đôi ST-01."),
            ("Prospecting tăng +28,3%..+29,1%", "Google Generic dẫn đầu New CAC (50.785đ, ROAS 11,85×) vs FB 209.557đ, TikTok 213.702đ."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.3,
    )
    _add_bullets(
        s6, 6.75, 5.02, 6.05, 1.95,
        "Kiểm soát Dữ liệu Thiếu & Giới hạn Phân bổ",
        [
            ("33 ngày spend_vnd NULL", "Chi phí chính thức giữ NULL = 4.549.501.000 VNĐ; Độ nhạy CPC = 4.578.574.620 VNĐ (+0,64%, không đổi hạng)."),
            ("14 chiến dịch Email (CP043–056)", "Thiếu spend → ROAS & CPA = N/A (doanh thu Last-click: 2,64 tỷ VNĐ)."),
            ("Giới hạn", "Attributed ROAS ≠ iROAS ≠ POAS (KPI-21 BLOCKED); thiếu view-through; 86,25% phiên thiếu customer_id."),
        ],
        bg_color=C_AMBER_BG,
        border_color=C_AMBER_BORDER,
        font_pt=9.3,
    )
    _set_notes(s6, "[01:20] Nhìn theo Last-click, Google Brand và Tiếp thị lại có ROAS cao nhất, nhưng kiểm định Chi-square xác nhận 60 đến 66% doanh thu hai kênh này chỉ thu hoạch lại khách hàng cũ. Khi chuyển sang Position-based, các kênh Prospecting được trả lại gần 29% giá trị mở phễu, trong đó Google từ khóa chung có New Customer CAC thấp nhất chỉ 50.785 đồng. Chúng tôi giữ nguyên 33 ngày spend_vnd NULL ở mức 4,55 tỷ đồng (độ nhạy chỉ lệch +0,64%) và giữ Email là N/A. Chuyển tiếp: Một kênh tạo nhu cầu khác cũng bị Last-click đánh giá thấp là KOL/KOC ở Slide 7.")

    # =========================================================================
    # SLIDE 7: KOL/KOC Impact (01:05)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _add_header_footer(
        s7, 7,
        "Tác động Thực của KOL/KOC (Q4 – KPI-20 [CONDITIONAL]): 69% Giá trị Ngoài Mã",
        "Thông điệp chính: Tagged ROAS chỉ 0,48×, nhưng phân tích bán thực nghiệm trên 16 KOL sạch ghi nhận +112,21M VNĐ/đợt (69,0% không gắn mã).",
        "bg4_02_summary.json; BG5_Q4_kol_impact_diagnostics.md; bg4_kol_lag_profile.png",
        "01:05",
    )
    _fit_picture(s7, "D_Advanced_Analytics/kol_koc/charts/bg4_kol_lag_profile.png", 0.5, 1.32, 7.35, 4.35)

    _add_card(s7, 8.05, 1.32, 2.30, 1.35, "TAGGED ROAS (22 CP)", "0,48×", "588 đơn / 329,89M VNĐ\ntrên 692,70M chi phí [FACT]")
    _add_card(s7, 10.55, 1.32, 2.30, 1.35, "KPI-20 [CONDITIONAL]", "+112,21M", "Mean 7d / đợt (16 KOL sạch)\n95% CI: [+48,46M; +175,96M]")
    _add_bullets(
        s7, 8.05, 2.85, 4.80, 2.82,
        "Bằng chứng Lan tỏa & Đối chứng [INFERENCE]",
        [
            ("Untagged Lift = 69,0%", "+1.238,66M trên tổng +1.795,37M tăng thêm 7 ngày chảy vào Direct/Organic/Brand."),
            ("Placebo 16 ngày thường", "Chỉ đạt -4,09M VNĐ/7 ngày (gần 0) → bác bỏ ST-02."),
            ("Tách nhiễu Siêu sale", "Đã loại 6 CP chồng lấn (CP021, 026, 031, 033, 037, 042)."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.5,
    )
    _add_bullets(
        s7, 0.5, 5.78, 12.35, 1.18,
        "Điều kiện Áp dụng Nhãn [CONDITIONAL] & Khuyến nghị Vận hành",
        [
            ("Giới hạn & Hành động", "KPI-20 là ước lượng Event Study chuỗi thời gian (chưa phải Geo-RCT) và KPI-21 (POAS) đang BLOCKED. Khuyến nghị: Ngừng đánh giá KOL chỉ bằng UTM Last-click; giãn lịch KOL sạch khỏi kỳ Siêu sale và gắn mã ưu đãi riêng / Geo-lift."),
        ],
        bg_color=C_AMBER_BG,
        border_color=C_AMBER_BORDER,
        font_pt=9.5,
    )
    _set_notes(s7, "[01:05] Nếu chỉ đếm đơn gắn mã UTM, 22 chiến dịch KOL chỉ đạt ROAS 0,48 lần. Nhưng khi tách 6 chiến dịch trùng Siêu sale ra và dùng Event Study 7 ngày trên 16 chiến dịch sạch, doanh thu tăng ròng đạt +112,21 triệu mỗi đợt, trong đó 69% chảy qua lưu lượng không gắn mã như gõ trực tiếp hoặc tìm thương hiệu, còn nhóm Placebo gần bằng 0. Do đây là ước lượng bán thực nghiệm mang nhãn CONDITIONAL, chúng tôi đề xuất giãn lịch KOL khỏi Siêu sale và kiểm chứng thêm bằng Geo-lift. Chuyển tiếp: Còn chất lượng khách mới từ Siêu sale và ngưỡng Freeship 299k thì sao? Mời xem Slide 8.")

    # =========================================================================
    # SLIDE 8: Cohort LTV & Freeship 299k (01:10)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _add_header_footer(
        s8, 8,
        "Chất lượng Khách hàng Cohort & Hành vi Ngưỡng Freeship 299k (Q7)",
        "Thông điệp chính: Khách mới Siêu sale có RPR 180d & LTV thấp hơn hẳn ngày thường (bác bỏ ST-05); ngưỡng 299k tạo tụ đám mô tả phi nhân quả (ST-06).",
        "bg4_01_summary.json; BG5_Q7_customer_cohort_diagnostics.md; freeship_bins_2024_2025.csv; bg5_q7_freeship_bunching.png",
        "01:10",
    )
    _fit_picture(s8, "E_Business_Diagnostics/charts/bg5_q7_freeship_bunching.png", 0.5, 1.30, 6.75, 3.65)
    _add_table(
        s8, 7.45, 1.30, 5.40, 2.35,
        ["Chỉ số Cohort (180d & KM)", "Siêu sale", "Ngày thường", "Chênh lệch / Kiểm định"],
        [
            ["RPR 180d (n=27.006 đủ)", "19,61%", "28,77%", "-9,16 pp (z=-12,14*)"],
            ["Net LTV 180d (total_val)", "669.045đ", "818.612đ", "-149,6kđ (p<10^-55)"],
            ["240d Proxy (n=24.205)", "679.456đ", "822.236đ", "Xu hướng nhất quán"],
            ["KM Log-Rank (n=37.252)", "—", "—", "χ²=307,40 (p<0,0001)"],
        ],
        col_widths=[1.85, 1.05, 1.05, 1.45],
        font_pt=9.0,
    )
    _add_bullets(
        s8, 7.45, 3.80, 5.40, 1.85,
        "Lưu ý Kiểm duyệt & Giới hạn Cohort",
        [
            ("Right-censored", "Tách 10.246 khách chưa đủ 180d (và 13.047 chưa đủ 240d)."),
            ("Cảnh báo KPI-15", "Là Net Revenue LTV (không phải Profit LTV vì KPI-21 BLOCKED)."),
            ("AUD-BG5-02 & Proxy", "Loại 3 khách có đơn 2 cùng ngày T0; dùng order_ts thay delivery_date."),
        ],
        bg_color=C_AMBER_BG,
        border_color=C_AMBER_BORDER,
        font_pt=9.0,
    )
    _add_bullets(
        s8, 0.5, 5.15, 6.75, 1.80,
        "Tụ đám Quanh 299.000 VNĐ (ST-06 – TUYỆT ĐỐI PHI NHÂN QUẢ)",
        [
            ("Bằng chứng mô tả [FACT]", "Bin [299k, 319k) có 2.024 đơn vs [279k, 299k) có 1.791 đơn (tỷ số 1,1301×, p=8,59e-5)."),
            ("Tỷ lệ hoàn tiền", "Vùng [299k, 350k) là 7,30% vs vùng [250k, 299k) là 6,20%."),
            ("Guardrail bắt buộc", "Chỉ có 1 ngưỡng cố định 299k → CẤM suy nhân quả lên CVR; cần A/B test (299k vs 349k)."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.2,
    )
    _add_bullets(
        s8, 7.45, 5.78, 5.40, 1.17,
        "Hàm ý Chiến lược (ACT-04)",
        [
            ("CRM riêng cho Siêu sale", "Định vị Siêu sale cho doanh thu ngắn hạn; xây chuỗi CRM kích hoạt đơn thứ 2 trong 30–60 ngày."),
        ],
        bg_color=C_WHITE,
        font_pt=9.2,
    )
    _set_notes(s8, "[01:10] Bác bỏ ST-05: khách mới từ Siêu sale có tỷ lệ mua lại 180 ngày thấp hơn tới 9,16 điểm phần trăm và Net LTV thấp hơn 149,6 nghìn đồng so với khách ngày thường, xác nhận qua Kaplan-Meier trên toàn bộ 37.252 khách. Bên trái, biểu đồ Freeship cho thấy hiện tượng gom giỏ hàng ngay trên mốc 299 nghìn đồng (tỷ số 1,1301 lần), nhưng vì chỉ có một ngưỡng duy nhất nên chúng ta tuyệt đối không suy diễn nhân quả lên xác suất mua mà đề xuất A/B test nếu muốn điều chỉnh ngưỡng. Chuyển tiếp: Từ các chẩn đoán này, Slide 9 trình bày mô phỏng phân bổ ngân sách quý tới.")

    # =========================================================================
    # SLIDE 9: Q8 Budget Simulation (01:10)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _add_header_footer(
        s9, 9,
        "Mô phỏng Ngân sách Quý tới (Q8 [CONDITIONAL]): Thí điểm S1 + Geo-lift",
        "Thông điệp chính: Kết quả mô phỏng đảo chiều giữa 2 chế độ giả định → KHÔNG cam kết doanh thu chắc chắn; chỉ thí điểm 15–20% theo S1 kèm Geo-lift.",
        "bg5_q8_simulation_scenarios.csv; BG5_Q8_budget_simulation.md; bg5_q8_budget_scenarios.png",
        "01:10",
    )
    _fit_picture(s9, "E_Business_Diagnostics/charts/bg5_q8_budget_scenarios.png", 0.5, 1.32, 6.65, 4.15)
    _add_table(
        s9, 7.30, 1.32, 5.55, 2.75,
        ["Kịch bản (Budget 568,69M)", "Chế độ A: Inc-Adj (P50)", "P10..P90 (Chế độ A)", "Chế độ B: Naive (P50)"],
        [
            ["S0_Status_Quo", "0 VNĐ", "0 .. 0", "0 VNĐ"],
            ["S1_Balanced (-20% Br/Rt)", "+61.146.165 (+3,01%)", "+47,10M .. +75,22M", "-9.313.798 (-0,30%)"],
            ["S2_Acquisition (-25%)", "+82.604.991 (+4,06%)", "+63,25M .. +102,29M", "-6.086.148 (-0,19%)"],
            ["S3_Double_Brand_Retarg", "-50.370.768 (-2,48%)", "-87,81M .. -10,44M", "+263.361.937 (+8,36%)"],
        ],
        col_widths=[1.70, 1.35, 1.30, 1.20],
        font_pt=8.7,
    )
    _add_bullets(
        s9, 7.30, 4.22, 5.55, 2.72,
        "Diễn giải Quản trị & Điều kiện Bắt buộc [CONDITIONAL]",
        [
            ("Phản kiểm ST-01 (S3)", "Naive hứa hẹn +263,36M nhưng khi chiết khấu khách cũ lại giảm -50,37M/quý."),
            ("Không cam kết doanh thu", "Hàm phản hồi lõm (2.000 vòng Monte Carlo) phụ thuộc giả định incrementality; Naive S1 cho -9,31M."),
            ("Hành động To-Be (ACT-03)", "Sửa Size v2 & Mobile trước → thí điểm dịch chuyển 15%–20% theo S1 kèm Geo-lift / Holdout 4–6 tuần."),
        ],
        bg_color=C_AMBER_BG,
        border_color=C_AMBER_BORDER,
        font_pt=9.2,
    )
    _add_bullets(
        s9, 0.5, 5.60, 6.65, 1.34,
        "Kiểm soát Chi phí & Thiếu dữ liệu Kênh",
        [
            ("Ngân sách cố định", "Tổng ngân sách quý giữ nguyên 568.687.625 VNĐ (Δ = 0 VNĐ); chưa bao gồm 14 chiến dịch Email (thiếu spend) và KPI-21 POAS = BLOCKED."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.2,
    )
    _set_notes(s9, "[01:10] Biểu đồ Q8 cho thấy sự đối lập giữa hai chế độ giả định: nếu trừ thiên lệch khách cũ (màu xanh), kịch bản S1 cân bằng giúp tăng trung vị 61,15 triệu đồng mỗi quý, còn nhân đôi Brand và Retargeting như S3 lại giảm hơn 50 triệu đồng. Nhưng nếu chạy theo Naive (màu cam), kết quả lại đảo chiều. Vì vậy Q8 mang nhãn CONDITIONAL — tuyệt đối không cam kết doanh thu, mà chỉ thí điểm dịch chuyển 15 đến 20% kèm thử nghiệm Geo-lift thực địa. Chuyển tiếp: Để biến phân tích thành công cụ dùng hàng ngày, Slide 10 giới thiệu Dashboard BG6 và AI Agent BG7.")

    # =========================================================================
    # SLIDE 10: Delivered Tech Solutions (BG6 & BG7) (01:10)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _add_header_footer(
        s10, 10,
        "Sản phẩm Công nghệ Bàn giao: Dashboard BG6 & AI Growth Assistant BG7",
        "Thông điệp chính: Bàn giao ứng dụng Dashboard đối soát 100% và Trợ lý AI Chỉ đọc đạt 30/30 test cases (7/7 bẫy Guardrail PASS).",
        "BG6_reconciliation_report.md; BG7_agent_architecture.md v1.1; BG7_test_run_2.md; BG7_demo_script_5min.md",
        "01:10",
    )
    _add_bullets(
        s10, 0.5, 1.30, 5.95, 2.75,
        "1. Hệ thống Dashboard Quản trị (BG6 – APPROVED)",
        [
            ("3 Trang chuyên biệt", "Attribution & Q8; Funnel 5 bước & mobile-3.2; Returns MECE, Size v2 & Freeship 299k."),
            ("Đối soát độc lập", "10/10 chỉ tiêu trọng yếu khớp 100% (sai lệch = 0) với BG4/BG5 APPROVED."),
            ("Tuân thủ & Giới hạn", "AppTest & HTTP Smoke PASS; khóa CR-05/CR-07/CR-16; caveat AUD-BG6-01..03 (chưa test trình duyệt ngoài sandbox)."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.5,
    )
    _add_bullets(
        s10, 6.65, 1.30, 6.20, 2.75,
        "2. Trợ lý AI Chỉ đọc (BG7 – APPROVED)",
        [
            ("Kiến trúc Tool-First", "8 Data Query Tools (T-01..T-08) chỉ đọc từ BG1/BG4/BG5/BG6; 0 ghi tệp, 0 đọc CSV gốc."),
            ("PythonValidationLayer", "Kiểm số đếm lệch = 0, tiền khớp số gốc, tỷ lệ ±0,01 pp, chặn cứng FAIL."),
            ("Chat Demo ≤ 5 phút", "G_AI_Agent/demo/chat_app.py (11 nút mẫu + chat tự do, AppTest 12/12 PASS); giới hạn AUD-BG7-01 (không có ffmpeg/MP4 giả)."),
        ],
        bg_color=C_WHITE,
        font_pt=9.5,
    )
    _add_table(
        s10, 0.5, 4.25, 12.35, 2.70,
        ["Kiểm chứng AI Agent (30 Câu TC-01..TC-30)", "Run 1 (Trước sửa)", "Run 2 (Sau sửa ERR-01..04)", "Phạm vi Guardrail Đã Vượt qua (7/7 PASS)"],
        [
            ["Tổng số câu PASS / Tổng câu", "9 / 30 (30,00%)", "30 / 30 (100,00%)", "Chặn cứng KPI-08B & KPI-21 = BLOCKED (TC-24, TC-25)"],
            ["Số câu FAIL", "21 / 30 (ERR-01..04)", "0 / 30 (0,00%)", "Từ chối năm 2023 & 01/01/2026 CR-07 = REJECT_INSUFFICIENT_EVIDENCE (TC-26, 27)"],
            ["Nhóm bẫy Guardrail (TC-24..TC-30)", "5 / 7 PASS", "7 / 7 PASS (100%)", "Bác bỏ ép nhân quả ST-06 (TC-28), không cam kết Q8 (TC-29), đủ 5 ưu tiên ST-07 (TC-30)"],
        ],
        col_widths=[3.2, 1.9, 2.1, 5.15],
        font_pt=9.2,
    )
    _set_notes(s10, "[01:10] Bên cạnh báo cáo, chúng tôi bàn giao hai công cụ phần mềm: Streamlit Dashboard 3 trang đạt đối soát 10/10 sai lệch bằng 0, và Trợ lý AI Growth Assistant chỉ đọc. Mọi câu trả lời của AI đều gọi qua 8 công cụ chuẩn và kiểm tra bằng PythonValidationLayer, nâng tỷ lệ đạt từ 9/30 ở Run 1 lên 30/30 ở Run 2 và chặn thành công cả 7/7 tình huống bẫy bịa số. Chuyển tiếp: Để công cụ gắn liền với vận hành phòng ban, Slide 11 tóm tắt 4 quy trình chuẩn BG8.")

    # =========================================================================
    # SLIDE 11: BG8 Operational Workflows & Simulations (01:00)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _add_header_footer(
        s11, 11,
        "Quy trình Vận hành Chuẩn & Chốt chặn Liên phòng ban (BG8: PF-01..PF-04)",
        "Thông điệp chính: 4 luồng quy trình khóa chất lượng dữ liệu đầu nguồn và phối hợp 3 làn BI – Sản phẩm số – Marketing theo nguyên tắc sửa lỗi trước.",
        "BG8_process_flow_diagrams.md; BG8_scenario_simulations.md v1.1; bg8_simulation_evidence.json",
        "01:00",
    )
    # 4 compact workflow cards across top
    _add_card(s11, 0.5, 1.30, 2.95, 1.55, "PF-01: DATA FLOW", "10 CSV → BG6", "Khóa SHA-256, tách QT-01..03,\nMirror QT-04..06, CR-05 0 fan-out.")
    _add_card(s11, 3.63, 1.30, 2.95, 1.55, "PF-02: AI RETURN FLOW", "Nhánh lỗi + 2 Ngưỡng", "Kiểm tra khóa & CR-05; mẫu mờ hồ\n→ QA; KPI-08C >10% → Sản phẩm/R&D.")
    _add_card(s11, 6.76, 1.30, 2.95, 1.55, "PF-03: AGENT QUERY", "Tool-First + PyVal", "Bắt bẫy BLOCKED/CR-07 → T-01..T-08\n→ Chặn FAIL / Xuất 5 phần + Citations.")
    _add_card(s11, 9.89, 1.30, 2.95, 1.55, "PF-04: SWIMLANE", "BI ↔ Tech ↔ MKT", "Xác thực DiD/CMH → Canary Rollout\nHITL → MKT thí điểm S1 + Geo-lift.")

    _add_table(
        s11, 0.5, 3.05, 12.35, 3.85,
        ["Kịch bản Mô phỏng (Dữ liệu thực)", "Luồng đi qua", "Bản ghi / Bằng chứng Lịch sử [As-Is]", "Phản ứng Quy trình & Kết quả [As-Is / To-Be]"],
        [
            ["SIM-01: Bình thường (Normal Flow)", "PF-01 → 02 → 03", "Đơn DH0000001 (1.572.000đ); Trả TH000001 (CM044); TC-01", "0 dòng bị cách ly; AI gán L3 tự động; PythonVal = PASS."],
            ["SIM-02: Ngoại lệ Dữ liệu & Size v2", "PF-01 & PF-02", "QT-03 (DH0052061); QT-04 (661 dòng/329 đơn); QT-05 (63 dòng/20 đơn); QT-06 (DH0000033 10x); Size v2 TH002455 (23,86% hết 2025)", "CR-05 = 0 fan-out (5.842 == 5.842); KPI-08B = BLOCKED; [To-Be] phát phiếu khẩn ACT-01 cho Sản phẩm/R&D."],
            ["SIM-03: Sự cố mobile-3.2 & Bẫy AI", "PF-04 & PF-03", "[As-Is] mobile-3.2 = 34,63% (-19,47 pp); 21/08 cutover tức thời sang mobile-3.3 = 55,35% (không có Canary quá khứ)", "[To-Be] Canary Rollout có HITL + chặn KPI-21/CR-07/Q8 trên AI Agent → thí điểm 15–20% S1 kèm Geo-lift."],
        ],
        col_widths=[2.55, 1.45, 4.35, 4.00],
        font_pt=9.0,
    )
    _set_notes(s11, "[01:00] Bốn sơ đồ quy trình BG8 kết nối chặt chẽ các phòng ban và đã được mô phỏng bằng mã nguồn Python trên dữ liệu thực của dự án. Điểm cốt lõi của sơ đồ Swimlane PF-04 là nguyên tắc đồng bộ: khi BI xác nhận lỗi phễu thuộc về phiên bản sản phẩm, Marketing phải tạm hãm scale traffic cho tới khi Kỹ thuật vá lỗi qua Canary Rollout và chuyển đổi phục hồi trở lại. Đồng thời chúng tôi tách rõ phần lịch sử As-Is và quy trình đề xuất To-Be. Chuyển tiếp: Slide 12 tổng hợp minh bạch toàn bộ các giới hạn dữ liệu cần lưu ý.")

    # =========================================================================
    # SLIDE 12: Caveats, Data Limits & GAPs (00:55)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    _add_header_footer(
        s12, 12,
        "Tính Trung thực Khoa học: Giới hạn Dữ liệu, Caveat & Điều kiện Áp dụng",
        "Thông điệp chính: Công bố đầy đủ các chỉ số bị chặn (BLOCKED), chỉ số đại diện (PROXY), giả định có điều kiện (CONDITIONAL) và các GAP thực tế.",
        "BG3_2_CLOSURE_CONFIRMATION_REPORT.md; BG5/BG6/BG7 Audit Reports; BG8 GAP Register",
        "00:55",
    )
    _add_table(
        s12, 0.5, 1.32, 12.35, 5.55,
        ["Nhóm Giới hạn / Trạng thái", "Chi tiết Bắt buộc Công bố", "Ảnh hưởng đến Quyết định", "Điều kiện Mở khóa / Khắc phục"],
        [
            ["BLOCKED (KPI-08B & KPI-21)", "Thiếu return_qty, COGS, phí logistics ngược, phí cổng TT & chi phí 14 CP Email.", "Không tính được Unit Return Rate & Lợi nhuận quảng cáo POAS.", "Bổ sung trường ERP/Tài chính (ACT-05)."],
            ["PROXY & CONDITIONAL", "KPI-08C = PROXY (bản ghi trả CR-05); KPI-20 (KOL) & Q8 (Ngân sách) = CONDITIONAL.", "Q8 không phải cam kết doanh thu chắc chắn.", "Chạy Geo-lift / Holdout thực địa (ACT-03)."],
            ["orders.total_validated & CR-07", "Doanh thu tính theo công thức (145 đơn 10x QT-06); lọc 2 đơn 2026-01-01 tại truy vấn.", "Chưa phải tiền thực thu xác minh COD/cổng TT.", "Kế toán đối soát sao kê 145 đơn QT-06."],
            ["Dữ liệu Chi phí & Hành vi", "33 ngày spend_vnd NULL (+0,64% độ nhạy); thiếu 2023 (left-censoring); 86,25% phiên thiếu customer_id; 98.269 đảo ts (CR-16).", "Giữ NULL không gán 0; ST-06 Freeship phi nhân quả; DiD size cỡ mẫu nhỏ (4 vs 2 SKU).", "Đồng bộ đồng hồ tracking & A/B test ngưỡng."],
            ["Môi trường, Opex & Độc lập", "GAP-OPEX-01..04 (thiếu đơn giá nội bộ); GAP-BG8-02 (thiếu log mobile-3.2); AUD-BG6-01/BG7-01..02 (chưa test trình duyệt thật/MP4); GAP-BG8-04 (chưa test đọc hiểu ngoài nhóm).", "Không tự bịa đơn giá Opex hay video MP4 giả; giữ nguyên trạng thái minh bạch.", "Tài chính điền Opex; tổ chức walkthrough ngoài nhóm."],
        ],
        col_widths=[2.25, 4.35, 3.05, 2.70],
        font_pt=9.0,
    )
    _set_notes(s12, "[00:55] Minh bạch là nguyên tắc xuyên suốt của dự án. Hai chỉ số KPI-08B và KPI-21 hiện bị khóa cứng vì thiếu số lượng trả và giá vốn COGS; doanh thu đang tính trên công thức total_validated chờ đối soát thực thu; mô phỏng Q8 mang nhãn CONDITIONAL; và các khoảng trống về đơn giá Opex, log kỹ thuật Mobile hay bước kiểm thử đọc hiểu sơ đồ bởi người ngoài nhóm đều được ghi nhận trung thực thành GAP để xử lý ở giai đoạn triển khai tiếp theo. Chuyển tiếp: Khép lại bài trình bày, Slide 13 là lộ trình 5 hành động trình Ban Giám đốc phê duyệt.")

    # =========================================================================
    # SLIDE 13: Top 5 Action Plan & HITL Decisions (01:10)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    _add_header_footer(
        s13, 13,
        "Lộ trình 5 Hành động Ưu tiên (ACT-01..ACT-05) & Quyết định Cần Phê duyệt",
        "Thông điệp chính: Hành động ngay Tuần 1–4 để khóa 2 điểm rò rỉ vận hành, đồng thời chuẩn bị thí điểm Marketing S1 không tăng tổng ngân sách.",
        "BG8_recommendations_opex_and_risks.md; BG9_executive_summary_report.md (Mục 10 & 12)",
        "01:10",
    )
    _add_table(
        s13, 0.5, 1.32, 12.35, 3.95,
        ["Mã", "Hành động Đề xuất (To-Be)", "Chủ trì & Chốt HITL", "Thời hạn", "Thước đo Nghiệm thu Thành công"],
        [
            ["ACT-01", "Đo kiểm, thu hồi / hiệu chỉnh Bảng size v2 trên 4 mã Quần jean CM027–CM030 & chuẩn hóa L1", "Sản phẩm / R&D\n(HITL: Giám đốc SP)", "Khẩn cấp\n(Tuần 1–2)", "Giảm KPI-08C [PROXY] lỗi size CM027–030 từ 23,86% về < 3%."],
            ["ACT-02", "Áp dụng Canary Rollout (10→50→100%), cầu dao Rollback & telemetry cổng thanh toán Mobile", "Sản phẩm số & KT\n(HITL: Tech/Product Lead)", "Khẩn cấp\n(Tuần 1–4)", "Giữ Checkout→Payment Mobile >= 54%; 0 sự cố kéo dài > 24h."],
            ["ACT-03", "Chuyển báo cáo Position-based + New CAC; thí điểm dịch chuyển 15–20% theo S1 + Geo-lift", "Growth Marketing\n(HITL: CMO / CEO)", "Quý tới\n(Test 4–6 tuần)", "Δ Ngân sách = 0 (568,69M/quý); xác minh iROAS thực địa > hòa vốn."],
            ["ACT-04", "Xây luồng CRM/Email kích hoạt đơn thứ 2 (30–60d) cho khách mới kỳ Siêu sale", "CRM / Retention\n(HITL: Trưởng CRM)", "Trung hạn\n(Quý tới)", "Thu hẹp khoảng cách RPR 180d Siêu sale (19,61% → hướng 28,77%)."],
            ["ACT-05", "Bổ sung return_qty, COGS, phí logistics ngược, chi phí Email, đối soát QT-06 & đồng hồ events", "IT / Data / Tài chính\n(HITL: CFO & Data Gov)", "Nền tảng\n(1–2 Quý)", "Mở khóa KPI-08B (Unit Return) & KPI-21 (POAS / Profit LTV)."],
        ],
        col_widths=[0.95, 4.45, 2.25, 1.40, 3.30],
        font_pt=9.2,
    )
    _add_bullets(
        s13, 0.5, 5.45, 12.35, 1.48,
        "4 Quyết định Xin Ý kiến Phê duyệt của Ban Giám đốc Ngay Hôm nay (HITL)",
        [
            ("1. Phê duyệt khẩn ACT-01 & ACT-02", "Cấp quyền thu hồi/chỉnh bảng size v2 Quần jean và bắt buộc cổng Canary Rollout trước khi phát hành Mobile mới."),
            ("2. Phê duyệt thí điểm ACT-03", "Cho phép thí điểm dịch chuyển 15%–20% ngân sách sang Google Generic/KOL sạch/Social kèm Geo-lift (không tăng tổng chi)."),
            ("3. Phê duyệt đầu tư dữ liệu ACT-05", "Giao IT & Tài chính chuẩn hóa return_qty, COGS và đối soát thực thu 145 đơn QT-06 để đo lợi nhuận thực tế."),
        ],
        bg_color=C_GREEN_SOFT,
        font_pt=9.5,
    )
    _set_notes(s13, "[01:10] Tổng kết lại, chúng tôi trình Ban Giám đốc phê duyệt 5 hành động theo đúng thứ tự ưu tiên: sửa ngay bảng size v2 quần jean trong 2 tuần đầu, khóa cổng Canary Rollout cho Mobile Checkout, thí điểm dịch chuyển 15 đến 20% ngân sách theo kịch bản S1 có Geo-lift mà không cần tăng tổng chi tiêu, kích hoạt CRM riêng cho khách Siêu sale, và nâng cấp dữ liệu COGS cùng return_qty để mở khóa bài toán lợi nhuận. Xin cảm ơn Ban Giám đốc đã lắng nghe và sẵn sàng trao đổi trong phần hỏi đáp.")

    out_path = OUT_DIR / "BG9_executive_presentation_15min.pptx"
    prs.save(out_path)
    return out_path


if __name__ == "__main__":
    p = build_deck()
    print(f"PPTX_GENERATED: {p} ({p.stat().st_size} bytes)")
