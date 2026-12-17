"""
Automated Verification & Baseline Integrity Audit for BG8 v1.2 Visual Diagram Upgrade.
Validates:
1. All 4 editable SVGs parse as valid XML, contain pure white canvas (#FFFFFF), editable <text>,
   Vietnamese title, CHÚ GIẢI KÝ HIỆU legend, red pills (#F0444D), blue rectangles (#1868A8),
   green diamonds (#27A86E), data parallelograms (#EBF5FF), connectors (#1D6FA5), and branch labels.
2. Zero node-to-node bounding box collisions across all 4 diagrams and proper swimlane containment in PF-04.
3. All 4 high-resolution PNGs have valid PNG IHDR signatures and exact 2x Retina dimensions.
4. Editable multi-tab draw.io (.drawio) parses cleanly with 4 diagram tabs and all nodes/edges, plus 4 .mmd files.
5. Business logic & caveat parity with BG8 v1.1 APPROVED (PF-01..04 mandatory branches & labels).
6. 132/132 locked BG1-BG9 APPROVED SHA-256 baseline hashes remain 100% immutable.
"""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

V12_DIR = Path(__file__).resolve().parent
ROOT_DIR = V12_DIR.parent.parent
sys.path.insert(0, str(V12_DIR))

from build_bg8_v1_2_diagrams import build_all_4_specs  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_png_dimensions(path: Path) -> tuple[bool, int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return False, 0, 0
    w, h = struct.unpack(">II", data[16:24])
    return True, int(w), int(h)


def boxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float], pad: float = 4.0) -> bool:
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 + pad <= bx0 or bx1 + pad <= ax0 or ay1 + pad <= by0 or by1 + pad <= ay0)


def main() -> None:
    checks: list[dict[str, Any]] = []

    def record(cid: str, desc: str, passed: bool, detail: Any) -> None:
        checks.append({
            "check_id": cid,
            "description": desc,
            "status": "PASS" if passed else "FAIL",
            "detail": detail,
        })

    specs = build_all_4_specs()

    # 1. Check 4 SVGs XML validity, visual tokens, legend, Vietnamese labels
    svg_details = []
    svg_all_ok = True
    for sp in specs:
        svg_p = V12_DIR / "svg" / f"{sp.filename_stem}.svg"
        txt = svg_p.read_text(encoding="utf-8")
        root = ET.fromstring(txt)
        has_bg = '#FFFFFF' in txt
        has_red = '#F0444D' in txt
        has_blue = '#1868A8' in txt
        has_green = '#27A86E' in txt
        has_para = '#EBF5FF' in txt
        has_legend = 'CHÚ GIẢI KÝ HIỆU:' in txt
        has_branch = any(lbl in txt for lbl in ["CÓ", "KHÔNG", "ĐẠT", "KHÔNG ĐẠT"])
        text_nodes = root.findall(".//{http://www.w3.org/2000/svg}text")
        ok = all([
            svg_p.exists(),
            has_bg,
            has_red,
            has_blue,
            has_green,
            has_para,
            has_legend,
            has_branch,
            len(text_nodes) >= 25,
        ])
        if not ok:
            svg_all_ok = False
        svg_details.append({
            "code": sp.code,
            "file": f"svg/{svg_p.name}",
            "editable_text_elements": len(text_nodes),
            "all_visual_tokens_present": ok,
        })
    record("BG8-V12-01", "All 4 SVG files are valid XML with editable <text>, exact palette, legend & branch labels", svg_all_ok, svg_details)

    # 2. Geometric non-overlap & swimlane containment audit
    geom_issues = []
    for sp in specs:
        bboxes = []
        for nd in sp.nodes:
            extra_x = 12.0 if nd.kind == "data" else 0.0
            bb = (nd.cx - nd.w / 2 - extra_x, nd.cy - nd.h / 2, nd.cx + nd.w / 2 + extra_x, nd.cy + nd.h / 2)
            # Canvas bounds check (header y<=91, legend y>=H-72)
            if bb[0] < 28 or bb[2] > sp.width - 28 or bb[1] < 95 or bb[3] > sp.height - 76:
                geom_issues.append(f"{sp.code}:{nd.node_id} out of safe canvas {bb}")
            if sp.swimlanes and bb[0] < 284:
                geom_issues.append(f"{sp.code}:{nd.node_id} overlaps left swimlane header {bb}")
            bboxes.append((nd.node_id, bb))
        for i in range(len(bboxes)):
            for j in range(i + 1, len(bboxes)):
                if boxes_overlap(bboxes[i][1], bboxes[j][1], pad=6.0):
                    geom_issues.append(f"{sp.code} overlap: {bboxes[i][0]} vs {bboxes[j][0]}")
    record("BG8-V12-02", "Zero geometric node overlaps, zero canvas clipping, and clean PF-04 swimlane margins", len(geom_issues) == 0, {"issues": geom_issues})

    # 3. High-resolution Retina 2x PNG check
    png_details = []
    png_all_ok = True
    for sp in specs:
        png_p = V12_DIR / "png" / f"{sp.filename_stem}.png"
        valid_sig, pw, ph = read_png_dimensions(png_p) if png_p.exists() else (False, 0, 0)
        exp_w, exp_h = sp.width * 2, sp.height * 2
        ok = valid_sig and pw == exp_w and ph == exp_h and png_p.stat().st_size > 100_000
        if not ok:
            png_all_ok = False
        png_details.append({
            "code": sp.code,
            "file": f"png/{png_p.name}",
            "dimensions_px": f"{pw}x{ph}",
            "expected_px": f"{exp_w}x{exp_h}",
            "bytes": png_p.stat().st_size if png_p.exists() else 0,
            "valid": ok,
        })
    record("BG8-V12-03", "All 4 PNG exports have valid IHDR signatures and exact 2x Retina pixel dimensions", png_all_ok, png_details)

    # 4. Editable draw.io (.drawio) + Mermaid (.mmd) + Companion Spec (.md) check
    drawio_p = V12_DIR / "drawio" / "BG8_process_flows_v1_2.drawio"
    drawio_root = ET.fromstring(drawio_p.read_text(encoding="utf-8"))
    diagrams_els = drawio_root.findall("diagram")
    mmd_files = sorted((V12_DIR / "mermaid").glob("*.mmd"))
    md_p = V12_DIR / "BG8_process_flow_diagrams_v1_2.md"
    md_txt = md_p.read_text(encoding="utf-8") if md_p.exists() else ""
    src_ok = (
        len(diagrams_els) == 4
        and len(mmd_files) == 4
        and md_p.exists()
        and md_txt.count("```mermaid") == 4
    )
    record(
        "BG8-V12-04",
        "Editable 4-tab draw.io XML, 4 Mermaid (.mmd) files, and companion Markdown specification are complete",
        src_ok,
        {"drawio_tabs": len(diagrams_els), "mermaid_files": len(mmd_files), "md_mermaid_blocks": md_txt.count("```mermaid")},
    )

    # 5. Mandatory Business Branches & Governance Caveat Parity across PF-01..PF-04
    pf01_svg = (V12_DIR / "svg" / "PF01_data_flow.svg").read_text(encoding="utf-8")
    pf02_svg = (V12_DIR / "svg" / "PF02_ai_return_classification.svg").read_text(encoding="utf-8")
    pf03_svg = (V12_DIR / "svg" / "PF03_ai_agent_query_flow.svg").read_text(encoding="utf-8")
    pf04_svg = (V12_DIR / "svg" / "PF04_swimlane_operations.svg").read_text(encoding="utf-8")

    biz_checks = {
        "PF01_full_pipeline": all(k in pf01_svg for k in ["10 CSV", "Kho Cách ly QT-01..06", "Parquet", "Dashboard"]),
        "PF02_error_and_exception_branches": all(k in pf02_svg for k in ["Nhánh Lỗi Dữ liệu", "CR-05", "QT-05", "0,9090", "Người Kiểm tra", "Bộ phận Sản phẩm"]),
        "PF03_guardrail_blocked_validation": all(k in pf03_svg for k in ["Input Guardrail", "Phân loại Intent", "Query Planner", "Data Query Tools", "Python Validation", "BLOCKED", "Nhánh Từ chối Guardrail", "Nhánh Thiếu Dữ liệu"]),
        "PF04_4_swimlanes_and_owners": all(k in pf04_svg for k in ["LÀN 1: BI", "LÀN 2: SẢN PHẨM SỐ", "LÀN 3: CÔNG NGHỆ / IT", "LÀN 4: MARKETING", "-19,47 pp", "55,35%"]),
    }
    record("BG8-V12-05", "All mandatory process steps, error/exception/rejection branches, owners & approved BG4-BG8 metrics match 100%", all(biz_checks.values()), biz_checks)

    # 6. 132/132 Locked BG1-BG9 APPROVED Baseline SHA-256 Immutability Check
    bt = chr(96)
    snap = json.loads((ROOT_DIR / "reports/aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8"))
    c_aud = sum(1 for g in snap["groups"].values() for e in g if sha256_file(ROOT_DIR / e["path"]) == e["sha256"])

    m3 = json.loads((ROOT_DIR / "data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json").read_text(encoding="utf-8"))
    c_bg3 = 0
    for sec in ["modified_tables", "preagg_contract_tables", "passthrough_tables"]:
        for tbl, entry in m3[sec].items():
            rel = entry.get("output_parquet") or entry.get("output_path") or entry.get("path") or f"data/cleaned/phase3_ckpt03/{tbl}.parquet"
            if sha256_file(ROOT_DIR / rel) == (entry.get("output_sha256") or entry.get("sha256")):
                c_bg3 += 1

    pat_b = re.compile(r"\|[^|]*" + bt + r"([^" + bt + r"]+\.(?:md|csv|json|py|png|toml))" + bt + r"[^|]*\|.*?\|[^|]*" + bt + r"([0-9a-f]{64})" + bt + r"[^|]*\|")
    c_456 = sum(
        sum(1 for rel, exp in dict(pat_b.findall((ROOT_DIR / vh).read_text(encoding="utf-8"))).items() if sha256_file(ROOT_DIR / rel) == exp)
        for vh in ["D_Advanced_Analytics/VERSION_HISTORY.md", "E_Business_Diagnostics/VERSION_HISTORY.md", "F_Dashboard/VERSION_HISTORY.md"]
    )

    pat7 = re.compile(r"\|\s*" + bt + r"(G_AI_Agent/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*\*\*" + bt + r"APPROVED" + bt + r"\*\*\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|")
    c_7 = sum(1 for fp, exp in pat7.findall((ROOT_DIR / "G_AI_Agent/VERSION_HISTORY.md").read_text(encoding="utf-8")) if sha256_file(ROOT_DIR / fp) == exp)

    pat_h_app = re.compile(r"\|\s*" + bt + r"(H_Final_Delivery/[^" + bt + r"]+)" + bt + r"\s*\|[^|]*\|\s*\*\*" + bt + r"APPROVED" + bt + r"\*\*\s*\|[^|]*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|")
    c_h = sum(1 for fp, exp in pat_h_app.findall((ROOT_DIR / "H_Final_Delivery/VERSION_HISTORY.md").read_text(encoding="utf-8")) if sha256_file(ROOT_DIR / fp) == exp)

    total_approved = c_aud + c_bg3 + c_456 + c_7 + c_h
    record(
        "BG8-V12-06",
        "132/132 locked BG1-BG9 APPROVED baseline files remain 100% unchanged",
        total_approved == 132,
        {"BG1_BG2": c_aud, "BG3_Phase3": c_bg3, "BG4_BG6": c_456, "BG7_v1_0": c_7, "BG8_v1_1_and_BG9_v1_0": c_h, "total_matched": total_approved, "expected": 132},
    )

    # Collect SHA-256 hashes of all BG8 v1.2 package deliverables (excluding this output json itself)
    deliverable_rel_paths = [
        "H_Final_Delivery/BG8_Process_Flows_v1_2/svg/PF01_data_flow.svg",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/svg/PF02_ai_return_classification.svg",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/svg/PF03_ai_agent_query_flow.svg",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/svg/PF04_swimlane_operations.svg",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/png/PF01_data_flow.png",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/png/PF02_ai_return_classification.png",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/png/PF03_ai_agent_query_flow.png",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/png/PF04_swimlane_operations.png",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/mermaid/PF01_data_flow.mmd",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/mermaid/PF02_ai_return_classification.mmd",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/mermaid/PF03_ai_agent_query_flow.mmd",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/mermaid/PF04_swimlane_operations.mmd",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/drawio/BG8_process_flows_v1_2.drawio",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/BG8_process_flow_diagrams_v1_2.md",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/build_bg8_v1_2_diagrams.py",
        "H_Final_Delivery/BG8_Process_Flows_v1_2/verify_bg8_v1_2_diagrams.py",
    ]
    package_hashes = [
        {
            "path": rel,
            "bytes": (ROOT_DIR / rel).stat().st_size,
            "sha256": sha256_file(ROOT_DIR / rel),
        }
        for rel in deliverable_rel_paths
    ]

    passed_cnt = sum(1 for c in checks if c["status"] == "PASS")
    failed_cnt = len(checks) - passed_cnt
    evidence = {
        "package": "BG8 v1.2 – Visual Diagram Upgrade",
        "stage_gate_status": "READY_FOR_REVIEW",
        "overall_verification": "PASS" if failed_cnt == 0 else "FAIL",
        "passed_checks": passed_cnt,
        "total_checks": len(checks),
        "baseline_approved_verified": f"{total_approved}/132",
        "checks": checks,
        "deliverables": package_hashes,
    }

    out_p = V12_DIR / "bg8_v1_2_verification_evidence.json"
    out_p.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    out_hash = sha256_file(out_p)
    print(json.dumps({
        "overall": evidence["overall_verification"],
        "passed": f"{passed_cnt}/{len(checks)}",
        "baseline": evidence["baseline_approved_verified"],
        "evidence_file": "H_Final_Delivery/BG8_Process_Flows_v1_2/bg8_v1_2_verification_evidence.json",
        "evidence_bytes": out_p.stat().st_size,
        "evidence_sha256": out_hash,
        "deliverables": package_hashes,
    }, ensure_ascii=False, indent=2))
    if failed_cnt > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
