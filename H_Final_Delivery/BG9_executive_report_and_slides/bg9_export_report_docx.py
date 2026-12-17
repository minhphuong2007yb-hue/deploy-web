"""
BG9 Phase 1 — Deterministic Markdown-to-DOCX Exporter for BG9_executive_summary_report.md.
Produces a clean, executive-ready Word document (.docx) with 100% numeric & content fidelity
to BG9_executive_summary_report.md (no recalculation, no modification of BG1-BG8 baselines).
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


def _clean_latex_to_unicode(text: str) -> str:
    """Convert inline LaTeX math snippets in markdown into crisp Unicode for Word."""
    replacements = [
        (r"$\chi^2_{\text{CMH}} = 432,92$", "χ²_CMH = 432,92"),
        (r"$\chi^2 = 16.847,16, p < 0,0001$", "χ² = 16.847,16, p < 0,0001"),
        (r"$\chi^2 = 16.847,16$", "χ² = 16.847,16"),
        (r"$\chi^2 = 432,92, p < 0,0001$", "χ² = 432,92, p < 0,0001"),
        (r"$\chi^2 = 432,92$", "χ² = 432,92"),
        (r"$\chi^2 = 307,40, p < 0,0001$", "χ² = 307,40, p < 0,0001"),
        (r"$\chi^2 = 307,40$", "χ² = 307,40"),
        (r"$\kappa = 0,9090$", "κ = 0,9090"),
        (r"$H_0/H_1$", "H0/H1"),
        (r"$\Rightarrow$", "⇒"),
        (r"\times", "×"),
        (r"<br/>", "\n"),
    ]
    out = text
    for src, dst in replacements:
        out = out.replace(src, dst)
    # Strip remaining single-$ math wrappers while keeping inner text intact
    out = re.sub(r"\$([^$]+)\$", lambda m: m.group(1).replace("^", "^"), out)
    return out


def _add_formatted_runs(paragraph, text: str, base_size_pt: float = 10.5) -> None:
    text = _clean_latex_to_unicode(text)
    token_pat = re.compile(r"(\*\*`[^`]+`\*\*|\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")
    pos = 0
    for m in token_pat.finditer(text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos:m.start()])
            r.font.name = "Segoe UI"
            r.font.size = Pt(base_size_pt)
        tok = m.group(0)
        if tok.startswith("**`") and tok.endswith("`**"):
            r = paragraph.add_run(tok[3:-3])
            r.bold = True
            r.font.name = "Consolas"
            r.font.size = Pt(base_size_pt - 0.5)
            r.font.color.rgb = RGBColor(0x14, 0x5A, 0x32)
        elif tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            r.bold = True
            r.font.name = "Segoe UI"
            r.font.size = Pt(base_size_pt)
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(base_size_pt - 0.5)
            r.font.color.rgb = RGBColor(0x1B, 0x4F, 0x72)
        elif tok.startswith("*") and tok.endswith("*"):
            r = paragraph.add_run(tok[1:-1])
            r.italic = True
            r.font.name = "Segoe UI"
            r.font.size = Pt(base_size_pt)
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        r.font.name = "Segoe UI"
        r.font.size = Pt(base_size_pt)


def _set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="1E7E48"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def convert_md_to_docx(md_path: Path, docx_path: Path) -> dict[str, int]:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Segoe UI"
    normal_style.font.size = Pt(10.5)

    h1_count = 0
    h2_count = 0
    table_count = 0
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Markdown Table block
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|\s*[:\-]+", lines[i + 1].strip()):
            tbl_rows = []
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            tbl_rows.append(header_cells)
            i += 2  # skip separator
            while i < n and lines[i].strip().startswith("|"):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if len(row_cells) < len(header_cells):
                    row_cells += [""] * (len(header_cells) - len(row_cells))
                tbl_rows.append(row_cells[: len(header_cells)])
                i += 1

            table = doc.add_table(rows=len(tbl_rows), cols=len(header_cells))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            _set_table_borders(table)
            for r_idx, r_data in enumerate(tbl_rows):
                for c_idx, val in enumerate(r_data):
                    cell = table.cell(r_idx, c_idx)
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    if r_idx == 0:
                        _set_cell_shading(cell, "1E7E48")
                        clean_hdr = re.sub(r"[*`]", "", _clean_latex_to_unicode(val))
                        run = p.add_run(clean_hdr)
                        run.bold = True
                        run.font.name = "Segoe UI"
                        run.font.size = Pt(9.5)
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    else:
                        if r_idx % 2 == 0:
                            _set_cell_shading(cell, "F7FBF8")
                        _add_formatted_runs(p, val, base_size_pt=9.0)
            spacer = doc.add_paragraph()
            spacer.paragraph_format.space_before = Pt(0)
            spacer.paragraph_format.space_after = Pt(4)
            table_count += 1
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_heading(level=1)
            run = p.add_run(re.sub(r"[`]", "", stripped[2:].strip()))
            run.font.name = "Segoe UI"
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(0x14, 0x5A, 0x32)
            h1_count += 1
            i += 1
            continue

        if stripped.startswith("## "):
            p = doc.add_heading(level=2)
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(re.sub(r"[`]", "", stripped[3:].strip()))
            run.font.name = "Segoe UI"
            run.font.size = Pt(13)
            run.font.color.rgb = RGBColor(0x1E, 0x7E, 0x48)
            h2_count += 1
            i += 1
            continue

        if stripped.startswith("### "):
            p = doc.add_heading(level=3)
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(re.sub(r"[`]", "", stripped[4:].strip()))
            run.font.name = "Segoe UI"
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(0x1B, 0x4F, 0x72)
            i += 1
            continue

        # Blockquote callout
        if stripped.startswith(">"):
            quote_text = stripped.lstrip(">").strip()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            pBdr = parse_xml(
                f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="18" w:space="8" w:color="D9822B"/></w:pBdr>'
            )
            pPr.append(pBdr)
            _add_formatted_runs(p, quote_text, base_size_pt=9.8)
            i += 1
            continue

        # Bullet or numbered list
        m_num = re.match(r"^(\s*)(\d+)\.\s+(.*)$", raw)
        m_bul = re.match(r"^(\s*)-\s+(.*)$", raw)
        if m_num:
            indent_lvl = len(m_num.group(1)) // 2
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.22 * (indent_lvl + 1))
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(2.5)
            _add_formatted_runs(p, f"{m_num.group(2)}. {m_num.group(3)}", base_size_pt=10.2)
            i += 1
            continue
        if m_bul:
            indent_lvl = len(m_bul.group(1)) // 2
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.22 * (indent_lvl + 1))
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(2.5)
            bullet_char = "• " if indent_lvl == 0 else "◦ "
            _add_formatted_runs(p, f"{bullet_char}{m_bul.group(2)}", base_size_pt=10.2)
            i += 1
            continue

        # Standard paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        _add_formatted_runs(p, stripped, base_size_pt=10.5)
        i += 1

    doc.save(docx_path)
    return {"h1": h1_count, "h2": h2_count, "tables": table_count, "paragraphs": len(doc.paragraphs)}


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    stats = convert_md_to_docx(
        here / "BG9_executive_summary_report.md",
        here / "BG9_executive_summary_report.docx",
    )
    print("DOCX_EXPORT_OK:", stats)
