"""
BG8 v1.2 Visual Diagram Generator — Reference-Matched Flat Flowchart Style.
Generates 4 high-clarity Vietnamese process flow diagrams in:
  1. Editable vector SVG (svg/PF01..PF04_*.svg)
  2. Multi-page editable draw.io XML (drawio/BG8_process_flows_v1_2.drawio)
  3. Styled Mermaid sources (mermaid/PF01..PF04_*.mmd)

Design Palette (strictly matching user reference image):
  - Canvas background: Pure white (#FFFFFF)
  - Start / End: Coral-Red pill / stadium (#F0444D, white bold text)
  - Process step: Solid Blue rectangle (#1868A8, white bold text)
  - Decision gate: Solid Emerald Green diamond (#27A86E, white bold text)
  - Data I/O / Store: Skewed Parallelogram (#EBF5FF fill, #1868A8 2.2px stroke, #0F2942 bold text)
  - Connectors: Crisp orthogonal blue arrows (#1D6FA5) with white-halo Vietnamese labels (CÓ/KHÔNG, ĐẠT/KHÔNG ĐẠT)

Strictly Read-Only with respect to all 132/132 locked BG1-BG9 APPROVED files.
"""

from __future__ import annotations

import html
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Optional

OUT_ROOT = Path(__file__).resolve().parent
SVG_DIR = OUT_ROOT / "svg"
PNG_DIR = OUT_ROOT / "png"
DRAWIO_DIR = OUT_ROOT / "drawio"
MMD_DIR = OUT_ROOT / "mermaid"

for d in (SVG_DIR, PNG_DIR, DRAWIO_DIR, MMD_DIR):
    d.mkdir(parents=True, exist_ok=True)

# Exact Reference Color Palette
COLOR_BG = "#FFFFFF"
COLOR_START_END = "#F0444D"
COLOR_START_END_STROKE = "#D9323B"
COLOR_PROCESS = "#1868A8"
COLOR_PROCESS_STROKE = "#125388"
COLOR_DECISION = "#27A86E"
COLOR_DECISION_STROKE = "#1E8A59"
COLOR_DATA_FILL = "#EBF5FF"
COLOR_DATA_STROKE = "#1868A8"
COLOR_DATA_TEXT = "#0F2942"
COLOR_ARROW = "#1D6FA5"
COLOR_TITLE = "#0F172A"
COLOR_SUBTITLE = "#475569"
COLOR_LABEL_TEXT = "#0F172A"

NodeKind = Literal["start_end", "process", "decision", "data"]
PortSide = Literal["top", "bottom", "left", "right"]


@dataclass
class FlowNode:
    node_id: str
    kind: NodeKind
    cx: float
    cy: float
    w: float
    h: float
    lines: list[str]
    font_size: int = 14


@dataclass
class FlowEdge:
    src: str
    src_port: PortSide
    dst: str
    dst_port: PortSide
    label: str = ""
    waypoints: list[tuple[float, float]] = field(default_factory=list)
    label_pos: Optional[tuple[float, float]] = None


@dataclass
class SwimlaneBand:
    lane_id: str
    title: str
    owner: str
    y_top: float
    y_bottom: float
    bg_tint: str
    accent: str


@dataclass
class DiagramSpec:
    code: str
    filename_stem: str
    title: str
    subtitle: str
    width: int
    height: int
    nodes: list[FlowNode]
    edges: list[FlowEdge]
    swimlanes: list[SwimlaneBand] = field(default_factory=list)
    mermaid_source: str = ""


def get_port_xy(node: FlowNode, side: PortSide) -> tuple[float, float]:
    if node.kind == "data":
        # Parallelogram top/bottom edges are normal; left/right midpoints sit at cx -/+ (w/2 - skew/2)
        skew = 18.0
        half_eff = node.w / 2.0 - skew / 2.0
        if side == "left":
            return (node.cx - half_eff, node.cy)
        if side == "right":
            return (node.cx + half_eff, node.cy)
    if side == "top":
        return (node.cx, node.cy - node.h / 2.0)
    if side == "bottom":
        return (node.cx, node.cy + node.h / 2.0)
    if side == "left":
        return (node.cx - node.w / 2.0, node.cy)
    return (node.cx + node.w / 2.0, node.cy)


def verify_no_node_collisions(spec: DiagramSpec) -> None:
    """Mathematically verify zero bounding-box overlap among all nodes in a diagram."""
    pad = 12.0
    for i, a in enumerate(spec.nodes):
        if a.cx - a.w / 2 < 10 or a.cx + a.w / 2 > spec.width - 10:
            raise ValueError(f"[{spec.code}] Node {a.node_id} exceeds horizontal canvas bounds.")
        if a.cy - a.h / 2 < 95 or a.cy + a.h / 2 > spec.height - 82:
            raise ValueError(f"[{spec.code}] Node {a.node_id} overlaps header or legend area.")
        for b in spec.nodes[i + 1 :]:
            dx = abs(a.cx - b.cx)
            dy = abs(a.cy - b.cy)
            if dx < (a.w + b.w) / 2.0 + pad and dy < (a.h + b.h) / 2.0 + pad:
                raise ValueError(f"[{spec.code}] Collision detected between {a.node_id} and {b.node_id}!")


def _render_multiline_svg_text(
    cx: float,
    cy: float,
    lines: list[str],
    fill: str,
    font_size: int = 14,
    font_weight: int = 700,
    line_height: float = 19.0,
) -> str:
    n = len(lines)
    start_y = cy - ((n - 1) * line_height) / 2.0
    tspans = []
    for idx, ln in enumerate(lines):
        y_val = start_y + idx * line_height
        weight = font_weight if idx == 0 else (600 if n > 1 else font_weight)
        tspans.append(
            f'<tspan x="{cx:.1f}" y="{y_val:.1f}" font-weight="{weight}" dominant-baseline="central">{html.escape(ln)}</tspan>'
        )
    return (
        f'<text text-anchor="middle" fill="{fill}" font-size="{font_size}px" '
        f'font-family="Inter, Segoe UI, Roboto, Arial, sans-serif">'
        + "".join(tspans)
        + "</text>"
    )


def render_diagram_svg(spec: DiagramSpec) -> str:
    verify_no_node_collisions(spec)
    node_map = {n.node_id: n for n in spec.nodes}
    W, H = spec.width, spec.height

    parts: list[str] = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs>",
        '  <filter id="softShadow" x="-8%" y="-8%" width="116%" height="120%">',
        '    <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0F172A" flood-opacity="0.08"/>',
        "  </filter>",
        f'  <marker id="arrowBlue" viewBox="0 0 12 12" refX="10.2" refY="6" markerWidth="8.5" markerHeight="8.5" orient="auto-start-reverse">',
        f'    <path d="M 1 1.5 L 10.5 6 L 1 10.5 z" fill="{COLOR_ARROW}"/>',
        "  </marker>",
        "</defs>",
        # Pure White Canvas
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{COLOR_BG}"/>',
        f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" rx="12" fill="{COLOR_BG}" stroke="#E2E8F0" stroke-width="1.5"/>',
        # Header Block
        f'<rect x="15" y="15" width="{W - 30}" height="76" rx="11" fill="#F8FAFC"/>',
        f'<line x1="15" y1="91" x2="{W - 15}" y2="91" stroke="#CBD5E1" stroke-width="1.5"/>',
        f'<rect x="34" y="29" width="6" height="48" rx="3" fill="{COLOR_PROCESS}"/>',
        f'<text x="52" y="49" fill="{COLOR_TITLE}" font-size="22px" font-weight="800" font-family="Inter, Segoe UI, Arial, sans-serif">{html.escape(spec.title)}</text>',
        f'<text x="52" y="73" fill="{COLOR_SUBTITLE}" font-size="13.5px" font-weight="500" font-family="Inter, Segoe UI, Arial, sans-serif">{html.escape(spec.subtitle)}</text>',
        f'<rect x="{W - 258}" y="33" width="224" height="36" rx="18" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.2"/>',
        f'<text x="{W - 146}" y="51" text-anchor="middle" dominant-baseline="central" fill="{COLOR_PROCESS}" font-size="12.5px" font-weight="700" font-family="Inter, Segoe UI, Arial, sans-serif">CM-GRW-DA-10 • BG8 v1.2</text>',
    ]

    # Optional Swimlane Bands (for PF-04)
    if spec.swimlanes:
        parts.append('<g id="swimlanes">')
        for lane in spec.swimlanes:
            lh = lane.y_bottom - lane.y_top
            parts.append(
                f'<rect x="28" y="{lane.y_top:.1f}" width="{W - 56}" height="{lh:.1f}" '
                f'fill="{lane.bg_tint}" stroke="#CBD5E1" stroke-width="1.3"/>'
            )
            parts.append(
                f'<rect x="28" y="{lane.y_top:.1f}" width="252" height="{lh:.1f}" '
                f'fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.3"/>'
            )
            parts.append(
                f'<rect x="28" y="{lane.y_top:.1f}" width="7" height="{lh:.1f}" fill="{lane.accent}"/>'
            )
            cy_lane = (lane.y_top + lane.y_bottom) / 2.0
            parts.append(
                f'<text x="158" y="{cy_lane - 11:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'fill="{COLOR_TITLE}" font-size="12.5px" font-weight="800" font-family="Inter, Segoe UI, Arial, sans-serif">{html.escape(lane.title)}</text>'
            )
            parts.append(
                f'<text x="158" y="{cy_lane + 13:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'fill="{COLOR_SUBTITLE}" font-size="10.8px" font-weight="600" font-family="Inter, Segoe UI, Arial, sans-serif">{html.escape(lane.owner)}</text>'
            )
        parts.append("</g>")

    # Connectors (drawn before nodes so arrowheads land crisply on node borders)
    parts.append('<g id="connectors">')
    edge_labels_svg: list[str] = []
    for idx, edge in enumerate(spec.edges):
        s_node = node_map[edge.src]
        d_node = node_map[edge.dst]
        sx, sy = get_port_xy(s_node, edge.src_port)
        dx, dy = get_port_xy(d_node, edge.dst_port)

        pts = [(sx, sy)] + list(edge.waypoints) + [(dx, dy)]
        d_attr = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        parts.append(
            f'<path id="edge_{idx}" d="{d_attr}" fill="none" stroke="{COLOR_ARROW}" '
            f'stroke-width="2.35" stroke-linejoin="round" stroke-linecap="round" marker-end="url(#arrowBlue)"/>'
        )

        if edge.label:
            if edge.label_pos is not None:
                lx, ly = edge.label_pos
            else:
                # Midpoint of first segment or middle segment
                if len(pts) == 2:
                    lx = (pts[0][0] + pts[1][0]) / 2.0
                    ly = (pts[0][1] + pts[1][1]) / 2.0
                else:
                    lx = (pts[0][0] + pts[1][0]) / 2.0
                    ly = (pts[0][1] + pts[1][1]) / 2.0

            lbl_w = max(48.0, len(edge.label) * 8.2 + 18.0)
            lbl_h = 23.0
            is_neg = any(k in edge.label.upper() for k in ["KHÔNG", "LỖI", "FAIL"])
            b_stroke = "#FCA5A5" if is_neg else "#86EFAC"
            t_color = "#B91C1C" if is_neg else "#166534"
            edge_labels_svg.append(
                f'<g id="edge_lbl_{idx}">'
                f'<rect x="{lx - lbl_w / 2:.1f}" y="{ly - lbl_h / 2:.1f}" width="{lbl_w:.1f}" height="{lbl_h:.1f}" '
                f'rx="11" fill="#FFFFFF" stroke="{b_stroke}" stroke-width="1.35"/>'
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'fill="{t_color}" font-size="11.8px" font-weight="800" font-family="Inter, Segoe UI, Arial, sans-serif">'
                f"{html.escape(edge.label)}</text></g>"
            )
    parts.append("</g>")

    # Nodes
    parts.append('<g id="nodes">')
    for node in spec.nodes:
        x0 = node.cx - node.w / 2.0
        y0 = node.cy - node.h / 2.0
        parts.append(f'<g id="node_{html.escape(node.node_id)}" filter="url(#softShadow)">')

        if node.kind == "start_end":
            rx = node.h / 2.0
            parts.append(
                f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{node.w:.1f}" height="{node.h:.1f}" '
                f'rx="{rx:.1f}" ry="{rx:.1f}" fill="{COLOR_START_END}" stroke="{COLOR_START_END_STROKE}" stroke-width="1.5"/>'
            )
            parts.append(_render_multiline_svg_text(node.cx, node.cy, node.lines, "#FFFFFF", node.font_size, 800, 18.0))

        elif node.kind == "process":
            parts.append(
                f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{node.w:.1f}" height="{node.h:.1f}" '
                f'rx="3.5" ry="3.5" fill="{COLOR_PROCESS}" stroke="{COLOR_PROCESS_STROKE}" stroke-width="1.5"/>'
            )
            parts.append(_render_multiline_svg_text(node.cx, node.cy, node.lines, "#FFFFFF", node.font_size, 700, 18.5))

        elif node.kind == "decision":
            p_top = f"{node.cx:.1f},{y0:.1f}"
            p_right = f"{x0 + node.w:.1f},{node.cy:.1f}"
            p_bot = f"{node.cx:.1f},{y0 + node.h:.1f}"
            p_left = f"{x0:.1f},{node.cy:.1f}"
            parts.append(
                f'<polygon points="{p_top} {p_right} {p_bot} {p_left}" '
                f'fill="{COLOR_DECISION}" stroke="{COLOR_DECISION_STROKE}" stroke-width="1.6" stroke-linejoin="round"/>'
            )
            parts.append(_render_multiline_svg_text(node.cx, node.cy, node.lines, "#FFFFFF", node.font_size - 1, 700, 17.0))

        elif node.kind == "data":
            skew = 18.0
            p1 = f"{x0 + skew:.1f},{y0:.1f}"
            p2 = f"{x0 + node.w:.1f},{y0:.1f}"
            p3 = f"{x0 + node.w - skew:.1f},{y0 + node.h:.1f}"
            p4 = f"{x0:.1f},{y0 + node.h:.1f}"
            parts.append(
                f'<polygon points="{p1} {p2} {p3} {p4}" '
                f'fill="{COLOR_DATA_FILL}" stroke="{COLOR_DATA_STROKE}" stroke-width="2.1" stroke-linejoin="round"/>'
            )
            parts.append(_render_multiline_svg_text(node.cx, node.cy, node.lines, COLOR_DATA_TEXT, node.font_size - 1, 700, 18.0))

        parts.append("</g>")
    parts.append("</g>")

    # Render edge labels above connectors and away from nodes
    parts.append('<g id="edge_labels">' + "".join(edge_labels_svg) + "</g>")

    # Legend Footer Bar ("CHÚ GIẢI KÝ HIỆU")
    leg_y = H - 72
    parts.extend(
        [
            f'<g id="legend">',
            f'  <rect x="28" y="{leg_y}" width="{W - 56}" height="46" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.3"/>',
            f'  <text x="48" y="{leg_y + 23}" dominant-baseline="central" fill="{COLOR_TITLE}" font-size="12.5px" font-weight="800" font-family="Inter, Segoe UI, Arial, sans-serif">CHÚ GIẢI KÝ HIỆU:</text>',
            # 1. Start/End Red Pill
            f'  <rect x="195" y="{leg_y + 10}" width="74" height="26" rx="13" fill="{COLOR_START_END}"/>',
            f'  <text x="232" y="{leg_y + 23}" text-anchor="middle" dominant-baseline="central" fill="#FFFFFF" font-size="11px" font-weight="700" font-family="Inter, Segoe UI, Arial, sans-serif">Bắt đầu</text>',
            f'  <text x="279" y="{leg_y + 23}" dominant-baseline="central" fill="{COLOR_SUBTITLE}" font-size="12px" font-weight="600" font-family="Inter, Segoe UI, Arial, sans-serif">Bắt đầu / Kết thúc</text>',
            # 2. Process Blue Rect
            f'  <rect x="425" y="{leg_y + 10}" width="76" height="26" rx="3" fill="{COLOR_PROCESS}"/>',
            f'  <text x="463" y="{leg_y + 23}" text-anchor="middle" dominant-baseline="central" fill="#FFFFFF" font-size="11px" font-weight="700" font-family="Inter, Segoe UI, Arial, sans-serif">Xử lý</text>',
            f'  <text x="511" y="{leg_y + 23}" dominant-baseline="central" fill="{COLOR_SUBTITLE}" font-size="12px" font-weight="600" font-family="Inter, Segoe UI, Arial, sans-serif">Quy trình xử lý</text>',
            # 3. Decision Green Diamond
            f'  <polygon points="665,{leg_y + 8} 707,{leg_y + 23} 665,{leg_y + 38} 623,{leg_y + 23}" fill="{COLOR_DECISION}"/>',
            f'  <text x="717" y="{leg_y + 23}" dominant-baseline="central" fill="{COLOR_SUBTITLE}" font-size="12px" font-weight="600" font-family="Inter, Segoe UI, Arial, sans-serif">Điều kiện quyết định</text>',
            # 4. Data Parallelogram
            f'  <polygon points="884,{leg_y + 10} 958,{leg_y + 10} 946,{leg_y + 36} 872,{leg_y + 36}" fill="{COLOR_DATA_FILL}" stroke="{COLOR_DATA_STROKE}" stroke-width="1.9"/>',
            f'  <text x="915" y="{leg_y + 23}" text-anchor="middle" dominant-baseline="central" fill="{COLOR_DATA_TEXT}" font-size="10.5px" font-weight="700" font-family="Inter, Segoe UI, Arial, sans-serif">Dữ liệu</text>',
            f'  <text x="968" y="{leg_y + 23}" dominant-baseline="central" fill="{COLOR_SUBTITLE}" font-size="12px" font-weight="600" font-family="Inter, Segoe UI, Arial, sans-serif">Dữ liệu vào / ra / lưu trữ</text>',
            # 5. Arrow + Branch Labels
            f'  <line x1="1150" y1="{leg_y + 23}" x2="1225" y2="{leg_y + 23}" stroke="{COLOR_ARROW}" stroke-width="2.3" marker-end="url(#arrowBlue)"/>',
            f'  <rect x="1238" y="{leg_y + 12}" width="46" height="22" rx="11" fill="#FFFFFF" stroke="#86EFAC" stroke-width="1.3"/>',
            f'  <text x="1261" y="{leg_y + 23}" text-anchor="middle" dominant-baseline="central" fill="#166534" font-size="11px" font-weight="800" font-family="Inter, Segoe UI, Arial, sans-serif">ĐẠT</text>',
            f'  <rect x="1290" y="{leg_y + 12}" width="84" height="22" rx="11" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1.3"/>',
            f'  <text x="1332" y="{leg_y + 23}" text-anchor="middle" dominant-baseline="central" fill="#B91C1C" font-size="11px" font-weight="800" font-family="Inter, Segoe UI, Arial, sans-serif">KHÔNG ĐẠT</text>',
            f'  <text x="1386" y="{leg_y + 23}" dominant-baseline="central" fill="{COLOR_SUBTITLE}" font-size="12px" font-weight="600" font-family="Inter, Segoe UI, Arial, sans-serif">Luồng điều hướng &amp; Nhánh rẽ (CÓ / KHÔNG)</text>',
            "</g>",
            "</svg>",
        ]
    )
    return "\n".join(parts)


def build_drawio_xml(specs: list[DiagramSpec]) -> str:
    """Build multi-tab editable draw.io (.drawio) file preserving exact colors, shapes, and labels."""
    mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device", version="24.7.0")
    port_constraints = {
        "top": (0.5, 0.0),
        "bottom": (0.5, 1.0),
        "left": (0.0, 0.5),
        "right": (1.0, 0.5),
    }

    for spec in specs:
        diag_el = ET.SubElement(mxfile, "diagram", id=spec.code, name=f"{spec.code} - {spec.filename_stem}")
        model = ET.SubElement(
            diag_el,
            "mxGraphModel",
            dx="1420",
            dy="860",
            grid="1",
            gridSize="10",
            guides="1",
            tooltips="1",
            connect="1",
            arrows="1",
            fold="1",
            page="1",
            pageScale="1",
            pageWidth=str(spec.width),
            pageHeight=str(spec.height),
            background="#FFFFFF",
        )
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")

        # Title cell
        title_cell = ET.SubElement(
            root,
            "mxCell",
            id=f"{spec.code}_title",
            value=f"<b>{html.escape(spec.title)}</b><br/><font style='font-size:12px;color:#475569'>{html.escape(spec.subtitle)}</font>",
            style="text;html=1;align=left;verticalAlign=middle;fillColor=#F8FAFC;strokeColor=#CBD5E1;spacingLeft=14;fontFamily=Inter;",
            vertex="1",
            parent="1",
        )
        ET.SubElement(title_cell, "mxGeometry", x="20", y="16", width=str(spec.width - 40), height="72", attrib={"as": "geometry"})

        for idx_l, lane in enumerate(spec.swimlanes):
            l_cell = ET.SubElement(
                root,
                "mxCell",
                id=f"{spec.code}_lane_{idx_l}",
                value=f"{lane.title}\n({lane.owner})",
                style=f"swimlane;horizontal=0;startSize=252;fillColor={lane.bg_tint};strokeColor=#CBD5E1;fontStyle=1;fontSize=12;",
                vertex="1",
                parent="1",
            )
            ET.SubElement(
                l_cell,
                "mxGeometry",
                x="28",
                y=str(int(lane.y_top)),
                width=str(spec.width - 56),
                height=str(int(lane.y_bottom - lane.y_top)),
                attrib={"as": "geometry"},
            )

        for node in spec.nodes:
            val_html = "<br/>".join(html.escape(ln) for ln in node.lines)
            if node.kind == "start_end":
                st_str = "rounded=1;arcSize=50;whiteSpace=wrap;html=1;fillColor=#F0444D;strokeColor=#D9323B;fontColor=#FFFFFF;fontStyle=1;fontSize=13;"
            elif node.kind == "process":
                st_str = "rounded=0;whiteSpace=wrap;html=1;fillColor=#1868A8;strokeColor=#125388;fontColor=#FFFFFF;fontStyle=1;fontSize=13;"
            elif node.kind == "decision":
                st_str = "rhombus;whiteSpace=wrap;html=1;fillColor=#27A86E;strokeColor=#1E8A59;fontColor=#FFFFFF;fontStyle=1;fontSize=12;"
            else:
                st_str = "shape=parallelogram;perimeter=parallelogramPerimeter;fixedSize=1;size=18;whiteSpace=wrap;html=1;fillColor=#EBF5FF;strokeColor=#1868A8;strokeWidth=2;fontColor=#0F2942;fontStyle=1;fontSize=12;"

            cell = ET.SubElement(
                root,
                "mxCell",
                id=f"{spec.code}_{node.node_id}",
                value=val_html,
                style=st_str,
                vertex="1",
                parent="1",
            )
            ET.SubElement(
                cell,
                "mxGeometry",
                x=str(round(node.cx - node.w / 2.0, 1)),
                y=str(round(node.cy - node.h / 2.0, 1)),
                width=str(round(node.w, 1)),
                height=str(round(node.h, 1)),
                attrib={"as": "geometry"},
            )

        for idx_e, edge in enumerate(spec.edges):
            ex, ey = port_constraints[edge.src_port]
            nx, ny = port_constraints[edge.dst_port]
            st_e = (
                f"edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
                f"strokeColor=#1D6FA5;strokeWidth=2.2;endArrow=block;endFill=1;"
                f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;entryX={nx};entryY={ny};entryDx=0;entryDy=0;"
                f"labelBackgroundColor=#FFFFFF;fontStyle=1;fontSize=11;"
            )
            ec = ET.SubElement(
                root,
                "mxCell",
                id=f"{spec.code}_e_{idx_e}",
                value=edge.label,
                style=st_e,
                edge="1",
                parent="1",
                source=f"{spec.code}_{edge.src}",
                target=f"{spec.code}_{edge.dst}",
            )
            geom = ET.SubElement(ec, "mxGeometry", relative="1", attrib={"as": "geometry"})
            if edge.waypoints:
                arr = ET.SubElement(geom, "Array", attrib={"as": "points"})
                for wx, wy in edge.waypoints:
                    ET.SubElement(arr, "mxPoint", x=str(round(wx, 1)), y=str(round(wy, 1)))

    return ET.tostring(mxfile, encoding="unicode")


def build_all_4_specs() -> list[DiagramSpec]:
    # Common 6-column x-grid for PF-01..PF-03 (Canvas: 1960 x 1180)
    C1, C2, C3, C4, C5, C6 = 165, 470, 785, 1105, 1425, 1750
    R1, R2, R3, R4 = 205, 455, 725, 975

    # ==========================================================================
    # DIAGRAM 1: PF-01 — END-TO-END DATA FLOW
    # ==========================================================================
    pf01_mmd = """flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    START(["Bắt đầu Pipeline"]):::startEnd
    RAW[/"Hệ thống Nguồn: 10 CSV gốc (4,53M dòng) + Lịch VN (731 ngày)"/]:::dataNode
    INGEST["Tiếp nhận Dữ liệu: Đọc Read-Only & Khóa SHA-256"]:::proc
    CHK_DQ{"Kiểm tra Schema, PK/FK & Đối soát B1–B2.3?"}:::dec
    ERR_SCHEMA["Ghi Sổ Ngoại lệ & Báo Data Steward (HITL)"]:::proc
    END_HALT(["Dừng Pipeline (Chờ xử lý HITL)"]):::startEnd
    CLEAN["Làm sạch AUTO_SAFE: Chuẩn hóa CR-08..CR-14"]:::proc
    CHK_ANOM{"Có bản sao trùng / ngoại lệ CR-01..06?"}:::dec
    QT_STORE[/"Kho Quarantine QT-01..06 (Tách 10.150 dòng & Mirror)"/]:::dataNode
    PROCESS["Xử lý & Tổng hợp: OPT-4A/5A/6A, Pre-Agg CR-05 & Lọc CR-07"]:::proc
    PARQUET[/"Dữ liệu Phân tích: 13 Bảng Parquet Phase 3 & BG4–BG5"/]:::dataNode
    CHK_RECON{"Đối soát 10/10 chỉ tiêu khớp BG5 (lệch = 0)?"}:::dec
    ERR_RECON["Chặn xuất bản & Truy vết sai số"]:::proc
    END_BLOCK(["Tạm dừng Xuất bản"]):::startEnd
    DASH["Kết xuất Dashboard F (3 Trang + Nhãn KPI & Disclaimer)"]:::proc
    END_OK(["Kết thúc: Dashboard Sẵn sàng (Port 8500)"]):::startEnd

    START --> RAW --> INGEST --> CHK_DQ
    CHK_DQ -- "KHÔNG ĐẠT" --> ERR_SCHEMA --> END_HALT
    CHK_DQ -- "ĐẠT" --> CLEAN --> CHK_ANOM
    CHK_ANOM -- "CÓ" --> QT_STORE --> PROCESS
    CHK_ANOM -- "KHÔNG" --> PROCESS
    PROCESS --> PARQUET --> CHK_RECON
    CHK_RECON -- "KHÔNG ĐẠT" --> ERR_RECON --> END_BLOCK
    CHK_RECON -- "ĐẠT" --> DASH --> END_OK
"""
    pf01 = DiagramSpec(
        code="PF-01",
        filename_stem="PF01_data_flow",
        title="SƠ ĐỒ 1 (PF-01): LUỒNG DỮ LIỆU TỪ HỆ THỐNG NGUỒN ĐẾN DASHBOARD",
        subtitle="Hệ thống nguồn → Tiếp nhận → Kiểm tra → Làm sạch → Xử lý → Dữ liệu phân tích → Dashboard (Bảo toàn 100% CSV gốc & hợp đồng CR-05/CR-07)",
        width=1960,
        height=1180,
        nodes=[
            FlowNode("START", "start_end", C1, R1, 200, 62, ["Bắt đầu Pipeline"]),
            FlowNode("RAW", "data", C1, R2, 238, 88, ["Hệ thống Nguồn", "10 CSV raw (4,53M dòng)", "+ Lịch VN (731 ngày)"]),
            FlowNode("INGEST", "process", C2, R2, 220, 86, ["Tiếp nhận Dữ liệu", "Đọc chỉ đọc (Read-Only)", "& Khóa mã băm SHA-256"]),
            FlowNode("CHK_DQ", "decision", C3, R2, 236, 138, ["Kiểm tra Schema,", "PK/FK & Đối soát", "B1–B2.3?"]),
            FlowNode("ERR_SCHEMA", "process", C3, R1, 224, 80, ["Ghi Sổ Ngoại lệ", "& Báo Data Steward"]),
            FlowNode("END_HALT", "start_end", C4, R1, 210, 64, ["Dừng Pipeline", "(Chờ HITL)"]),
            FlowNode("CLEAN", "process", C4, R2, 224, 86, ["Làm sạch Dữ liệu", "AUTO_SAFE (CR-08..14)", "(Giữ nguyên cột gốc)"]),
            FlowNode("CHK_ANOM", "decision", C5, R2, 236, 138, ["Có bản sao trùng", "hoặc ngoại lệ", "CR-01..CR-06?"]),
            FlowNode("QT_STORE", "data", C5, R1, 244, 84, ["Kho Cách ly QT-01..06", "Tách 10.150 dòng trùng", "& Mirror ngoại lệ"]),
            FlowNode("PROCESS", "process", C6, R2, 232, 88, ["Xử lý & Tổng hợp", "Dedup, OPT-4A/5A/6A,", "Pre-Agg CR-05 & CR-07"]),
            FlowNode("PARQUET", "data", C6, R3, 246, 88, ["Dữ liệu Phân tích", "13 Bảng Parquet Phase 3", "& Chỉ tiêu BG4–BG5"]),
            FlowNode("CHK_RECON", "decision", C5, R3, 238, 138, ["Đối soát 10/10", "chỉ tiêu khớp BG5", "(sai lệch = 0)?"]),
            FlowNode("ERR_RECON", "process", C5, R4, 224, 80, ["Chặn Xuất bản", "& Truy vết Sai số"]),
            FlowNode("END_BLOCK", "start_end", C6, R4, 212, 64, ["Tạm dừng Xuất bản"]),
            FlowNode("DASH", "process", C3, R3, 240, 88, ["Hiển thị Dashboard F", "3 Trang (Kênh, Phễu, Trả)", "& Nhãn Quản trị KPI"]),
            FlowNode("END_OK", "start_end", C1, R3, 218, 66, ["Kết thúc: Dashboard", "Sẵn sàng (Port 8500)"]),
        ],
        edges=[
            FlowEdge("START", "bottom", "RAW", "top"),
            FlowEdge("RAW", "right", "INGEST", "left"),
            FlowEdge("INGEST", "right", "CHK_DQ", "left"),
            FlowEdge("CHK_DQ", "top", "ERR_SCHEMA", "bottom", label="KHÔNG ĐẠT", label_pos=(C3, 315)),
            FlowEdge("ERR_SCHEMA", "right", "END_HALT", "left"),
            FlowEdge("CHK_DQ", "right", "CLEAN", "left", label="ĐẠT", label_pos=((C3 + C4) / 2, R2)),
            FlowEdge("CLEAN", "right", "CHK_ANOM", "left"),
            FlowEdge("CHK_ANOM", "top", "QT_STORE", "bottom", label="CÓ", label_pos=(C5, 315)),
            FlowEdge("QT_STORE", "right", "PROCESS", "top", waypoints=[(C6, R1)]),
            FlowEdge("CHK_ANOM", "right", "PROCESS", "left", label="KHÔNG", label_pos=((C5 + C6) / 2, R2)),
            FlowEdge("PROCESS", "bottom", "PARQUET", "top"),
            FlowEdge("PARQUET", "left", "CHK_RECON", "right"),
            FlowEdge("CHK_RECON", "bottom", "ERR_RECON", "top", label="KHÔNG ĐẠT", label_pos=(C5, 862)),
            FlowEdge("ERR_RECON", "right", "END_BLOCK", "left"),
            FlowEdge("CHK_RECON", "left", "DASH", "right", label="ĐẠT", label_pos=((C3 + C5) / 2, R3)),
            FlowEdge("DASH", "left", "END_OK", "right"),
        ],
        mermaid_source=pf01_mmd,
    )

    # ==========================================================================
    # DIAGRAM 2: PF-02 — AI RETURN CLASSIFICATION FLOW
    # ==========================================================================
    pf02_mmd = """flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    START(["Bắt đầu Tiếp nhận"]):::startEnd
    RET_DATA[/"Yêu cầu Trả hàng OMS/CSKH (5.845 phiếu: order_id, sku, size, lý do)"/]:::dataNode
    INGEST["Tiếp nhận & Chuẩn hóa UPPER(TRIM(size))"]:::proc
    CHK_VALID{"Kiểm tra Dữ liệu: Đủ khóa, khớp đơn & lý do hợp lệ?"}:::dec
    DQ_ERR["Nhánh Lỗi Dữ liệu: Cách ly & Chuyển CSKH bổ sung"]:::proc
    END_ERR(["Dừng: Chờ Bổ sung Dữ liệu"]):::startEnd
    CHK_CR05{"Ngoại lệ Khóa đa trị M:N (CR-05)?"}:::dec
    QT05[/"Ngoại lệ QT-05 (20 khóa): Gắn cờ & Nối Pre-Agg (KPI-08B BLOCKED)"/]:::dataNode
    AI_CLS["Phân loại AI: Gán nhãn 7 nhóm MECE (Kappa = 0,9090)"]:::proc
    CHK_CONF{"Đánh giá Độ tin cậy: Nhãn L1..L6 rõ ràng?"}:::dec
    HUMAN["Chuyển Người Kiểm tra (QA/CSKH duyệt nhãn L7/xung đột)"]:::proc
    END_QA(["Kết thúc: Hoàn tất Kiểm duyệt QA"]):::startEnd
    AGG_KPI["Tổng hợp KPI-08A & KPI-08C [PROXY] theo SKU"]:::proc
    CHK_ALERT{"Vượt ngưỡng KPI-08C > 10% hoặc tăng DiD?"}:::dec
    ESC_PROD["Chuyển Bộ phận Sản phẩm / R&D (vd Size v2 = 23,86%)"]:::proc
    END_PROD(["Kết thúc: Cảnh báo Khẩn Sản phẩm"]):::startEnd
    STD_DATA[/"Dữ liệu Báo cáo 7 Nhóm MECE & Hoàn tiền chuẩn"/]:::dataNode
    END_STD(["Kết thúc: Luồng Đổi trả Tiêu chuẩn"]):::startEnd

    START --> RET_DATA --> INGEST --> CHK_VALID
    CHK_VALID -- "KHÔNG ĐẠT" --> DQ_ERR --> END_ERR
    CHK_VALID -- "ĐẠT" --> CHK_CR05
    CHK_CR05 -- "CÓ" --> QT05 --> AI_CLS
    CHK_CR05 -- "KHÔNG" --> AI_CLS
    AI_CLS --> CHK_CONF
    CHK_CONF -- "KHÔNG ĐẠT" --> HUMAN --> END_QA
    CHK_CONF -- "ĐẠT" --> AGG_KPI --> CHK_ALERT
    CHK_ALERT -- "CÓ" --> ESC_PROD --> END_PROD
    CHK_ALERT -- "KHÔNG" --> STD_DATA --> END_STD
"""
    pf02 = DiagramSpec(
        code="PF-02",
        filename_stem="PF02_ai_return_classification",
        title="SƠ ĐỒ 2 (PF-02): QUY TRÌNH PHÂN LOẠI LÝ DO TRẢ HÀNG BẰNG AI",
        subtitle="Tiếp nhận yêu cầu trả hàng → Kiểm tra dữ liệu → Phân loại AI → Đánh giá độ tin cậy/ngưỡng → Chuyển Bộ phận Sản phẩm hoặc Người kiểm tra",
        width=1960,
        height=1180,
        nodes=[
            FlowNode("START", "start_end", C1, R1, 200, 62, ["Bắt đầu Tiếp nhận"]),
            FlowNode("RET_DATA", "data", C1, R2, 240, 88, ["Yêu cầu Trả hàng", "OMS/CSKH (5.845 phiếu:", "order, sku, size, lý do)"]),
            FlowNode("INGEST", "process", C2, R2, 222, 86, ["Tiếp nhận Yêu cầu", "Chuẩn hóa UPPER(size)", "& Đối chiếu đơn giao"]),
            FlowNode("CHK_VALID", "decision", C3, R2, 238, 138, ["Kiểm tra Dữ liệu:", "Đủ khóa, khớp đơn &", "reason_text hợp lệ?"]),
            FlowNode("DQ_ERR", "process", C3, R1, 228, 82, ["Nhánh Lỗi Dữ liệu", "Cách ly & báo CSKH /", "Data Steward bổ sung"]),
            FlowNode("END_ERR", "start_end", C2, R1, 212, 64, ["Dừng: Chờ Bổ sung", "Dữ liệu Gốc"]),
            FlowNode("CHK_CR05", "decision", C4, R2, 236, 138, ["Thuộc ngoại lệ", "khóa đa trị M:N", "(CR-05)?"]),
            FlowNode("QT05", "data", C4, R1, 244, 84, ["Ngoại lệ QT-05 (20 khóa)", "Gắn cờ & Nối Pre-Agg", "(KPI-08B = BLOCKED)"]),
            FlowNode("AI_CLS", "process", C5, R2, 232, 88, ["Phân loại AI (MECE)", "Gán nhãn 7 nhóm L1..L7", "(Kappa = 0,9090)"]),
            FlowNode("CHK_CONF", "decision", C5, R3, 240, 140, ["Đánh giá Độ tin cậy:", "Nhãn L1..L6 rõ ràng", "(không mơ hồ L7)?"]),
            FlowNode("HUMAN", "process", C6, R3, 228, 88, ["Chuyển Người Kiểm tra", "QA/CSKH duyệt thủ công", "& cập nhật nhãn chuẩn"]),
            FlowNode("END_QA", "start_end", C6, R4, 216, 64, ["Kết thúc: Hoàn tất", "Kiểm duyệt QA"]),
            FlowNode("AGG_KPI", "process", C4, R3, 226, 88, ["Tổng hợp Chỉ số SKU", "Tính KPI-08A & KPI-08C", "[PROXY] (0 fan-out)"]),
            FlowNode("CHK_ALERT", "decision", C3, R3, 238, 140, ["Vượt ngưỡng Cảnh báo", "KPI-08C > 10% hoặc", "tăng đột biến DiD?"]),
            FlowNode("ESC_PROD", "process", C3, R4, 232, 86, ["Chuyển Bộ phận Sản phẩm", "Phiếu khẩn R&D rà soát", "Bảng size v2 (23,86%)"]),
            FlowNode("END_PROD", "start_end", C2, R4, 216, 64, ["Kết thúc: Cảnh báo", "Bộ phận Sản phẩm"]),
            FlowNode("STD_DATA", "data", C2, R3, 236, 86, ["Dữ liệu Báo cáo Chuẩn", "Lưu thống kê 7 nhóm", "& hoàn tiền định kỳ"]),
            FlowNode("END_STD", "start_end", C1, R3, 210, 64, ["Kết thúc: Đổi trả", "Tiêu chuẩn"]),
        ],
        edges=[
            FlowEdge("START", "bottom", "RET_DATA", "top"),
            FlowEdge("RET_DATA", "right", "INGEST", "left"),
            FlowEdge("INGEST", "right", "CHK_VALID", "left"),
            FlowEdge("CHK_VALID", "top", "DQ_ERR", "bottom", label="KHÔNG ĐẠT", label_pos=(C3, 315)),
            FlowEdge("DQ_ERR", "left", "END_ERR", "right"),
            FlowEdge("CHK_VALID", "right", "CHK_CR05", "left", label="ĐẠT", label_pos=((C3 + C4) / 2, R2)),
            FlowEdge("CHK_CR05", "top", "QT05", "bottom", label="CÓ", label_pos=(C4, 315)),
            FlowEdge("QT05", "right", "AI_CLS", "top", waypoints=[(C5, R1)]),
            FlowEdge("CHK_CR05", "right", "AI_CLS", "left", label="KHÔNG", label_pos=((C4 + C5) / 2, R2)),
            FlowEdge("AI_CLS", "bottom", "CHK_CONF", "top"),
            FlowEdge("CHK_CONF", "right", "HUMAN", "left", label="KHÔNG ĐẠT", label_pos=((C5 + C6) / 2, R3)),
            FlowEdge("HUMAN", "bottom", "END_QA", "top"),
            FlowEdge("CHK_CONF", "left", "AGG_KPI", "right", label="ĐẠT", label_pos=((C4 + C5) / 2, R3)),
            FlowEdge("AGG_KPI", "left", "CHK_ALERT", "right"),
            FlowEdge("CHK_ALERT", "bottom", "ESC_PROD", "top", label="CÓ", label_pos=(C3, 862)),
            FlowEdge("ESC_PROD", "left", "END_PROD", "right"),
            FlowEdge("CHK_ALERT", "left", "STD_DATA", "right", label="KHÔNG", label_pos=((C2 + C3) / 2, R3)),
            FlowEdge("STD_DATA", "left", "END_STD", "right"),
        ],
        mermaid_source=pf02_mmd,
    )

    # ==========================================================================
    # DIAGRAM 3: PF-03 — AI AGENT QUERY FLOW
    # ==========================================================================
    pf03_mmd = """flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    START(["Bắt đầu Truy vấn"]):::startEnd
    USER_Q[/"Câu hỏi Người dùng (Tiếng Việt + Execution ID riêng)"/]:::dataNode
    GUARD{"Input Guardrail: Chỉ đọc & trong kỳ 2024–2025?"}:::dec
    REJ_GUARD["Từ chối Thao tác Ghi / Ngoài kỳ (CR-07: 2023, 2026)"]:::proc
    END_REJ(["Kết thúc: Từ chối An toàn"]):::startEnd
    INTENT["Intent Classifier: Chuẩn hóa & Phân loại Ý định"]:::proc
    CHK_DATA{"Có đủ dữ liệu & KPI không bị BLOCKED?"}:::dec
    MISS_DATA["Thông báo Thiếu Dữ liệu / KPI BLOCKED + Gợi ý Top-3"]:::proc
    END_MISS(["Kết thúc: Báo Thiếu Dữ liệu / BLOCKED"]):::startEnd
    PLANNER["Query Planner: Bóc tách Kỳ lọc, Chiều & Công thức"]:::proc
    TOOLS["Data Query Tools (T-01..T-09 Read-Only + Cache SHA-256)"]:::proc
    RAW_RES[/"Dữ liệu Kết quả Truy vấn: raw_metrics & row_counts"/]:::dataNode
    PY_VAL{"Python Validation: Khớp số gốc, nhãn & disclaimer?"}:::dec
    BLK_FAIL["Chặn Xuất Đầu ra (FAIL) & Ghi log kiểm toán"]:::proc
    END_FAIL(["Kết thúc: Chặn Lỗi Validation"]):::startEnd
    ANSWER["Tổng hợp Trả lời Có Bằng chứng (6 khối + Citations)"]:::proc
    TRACE_OUT[/"Hồ sơ Phản hồi & Execution Trace (.md / .json)"/]:::dataNode
    END_PASS(["Kết thúc: Trả lời Đạt Kiểm chứng"]):::startEnd

    START --> USER_Q --> GUARD
    GUARD -- "KHÔNG ĐẠT" --> REJ_GUARD --> END_REJ
    GUARD -- "ĐẠT" --> INTENT --> CHK_DATA
    CHK_DATA -- "KHÔNG" --> MISS_DATA --> END_MISS
    CHK_DATA -- "CÓ" --> PLANNER --> TOOLS --> RAW_RES --> PY_VAL
    PY_VAL -- "KHÔNG ĐẠT" --> BLK_FAIL --> END_FAIL
    PY_VAL -- "ĐẠT" --> ANSWER --> TRACE_OUT --> END_PASS
"""
    pf03 = DiagramSpec(
        code="PF-03",
        filename_stem="PF03_ai_agent_query_flow",
        title="SƠ ĐỒ 3 (PF-03): LUỒNG XỬ LÝ TRUY VẤN CỦA AI GROWTH ASSISTANT",
        subtitle="Câu hỏi người dùng → Guardrail → Intent → Query Planner → Data Query Tools → Python Validation → Trả lời có bằng chứng",
        width=1960,
        height=1180,
        nodes=[
            FlowNode("START", "start_end", C1, R1, 200, 62, ["Bắt đầu Truy vấn"]),
            FlowNode("USER_Q", "data", C1, R2, 238, 88, ["Câu hỏi Người dùng", "Tiếng Việt tự nhiên", "+ Cấp mã Execution ID"]),
            FlowNode("GUARD", "decision", C2, R2, 236, 138, ["Input Guardrail:", "Thao tác chỉ đọc &", "trong kỳ 2024–2025?"]),
            FlowNode("REJ_GUARD", "process", C2, R1, 226, 82, ["Nhánh Từ chối Guardrail", "Chặn ghi sửa / ngoài kỳ", "CR-07 (2023, 2026)"]),
            FlowNode("END_REJ", "start_end", C3, R1, 208, 64, ["Kết thúc: Từ chối", "Ngoài Phạm vi"]),
            FlowNode("INTENT", "process", C3, R2, 220, 86, ["Phân loại Intent", "Chuẩn hóa câu hỏi &", "xác định miền phân tích"]),
            FlowNode("CHK_DATA", "decision", C4, R2, 238, 138, ["Đủ dữ liệu nguồn", "& KPI không thuộc", "nhóm BLOCKED?"]),
            FlowNode("MISS_DATA", "process", C4, R1, 232, 82, ["Nhánh Thiếu Dữ liệu", "Báo KPI-08B/21 BLOCKED", "hoặc Gợi ý Top-3 câu"]),
            FlowNode("END_MISS", "start_end", C5, R1, 214, 64, ["Kết thúc: Báo Thiếu", "Dữ liệu / BLOCKED"]),
            FlowNode("PLANNER", "process", C5, R2, 224, 86, ["Query Planner", "Bóc tách bộ lọc ngày,", "chiều dữ liệu & metric"]),
            FlowNode("TOOLS", "process", C6, R2, 232, 88, ["Data Query Tools", "Chạy T-01..T-09 chỉ đọc", "(Cache tham số SHA-256)"]),
            FlowNode("RAW_RES", "data", C6, R3, 244, 88, ["Dữ liệu Kết quả Thô", "raw_metrics, row_counts", "& danh mục tệp nguồn"]),
            FlowNode("PY_VAL", "decision", C5, R3, 240, 140, ["Python Validation:", "Khớp số gốc, đủ nhãn", "& disclaimer?"]),
            FlowNode("BLK_FAIL", "process", C5, R4, 228, 82, ["Chặn Đầu ra (FAIL)", "Ngăn hiển thị số sai", "& ghi log kiểm toán"]),
            FlowNode("END_FAIL", "start_end", C6, R4, 212, 64, ["Kết thúc: Chặn Lỗi", "Kiểm chứng (FAIL)"]),
            FlowNode("ANSWER", "process", C3, R3, 242, 88, ["Trả lời Có Bằng chứng", "6 khối điều hành + Nguồn", "+ Giải thích Công thức"]),
            FlowNode("TRACE_OUT", "data", C2, R3, 236, 86, ["Dữ liệu Phản hồi & Trace", "Lưu Execution Trace", "(Xuất .md / .json)"]),
            FlowNode("END_PASS", "start_end", C1, R3, 208, 64, ["Kết thúc: Hiển thị", "Kết quả Đạt Chuẩn"]),
        ],
        edges=[
            FlowEdge("START", "bottom", "USER_Q", "top"),
            FlowEdge("USER_Q", "right", "GUARD", "left"),
            FlowEdge("GUARD", "top", "REJ_GUARD", "bottom", label="KHÔNG ĐẠT", label_pos=(C2, 315)),
            FlowEdge("REJ_GUARD", "right", "END_REJ", "left"),
            FlowEdge("GUARD", "right", "INTENT", "left", label="ĐẠT", label_pos=((C2 + C3) / 2, R2)),
            FlowEdge("INTENT", "right", "CHK_DATA", "left"),
            FlowEdge("CHK_DATA", "top", "MISS_DATA", "bottom", label="KHÔNG", label_pos=(C4, 315)),
            FlowEdge("MISS_DATA", "right", "END_MISS", "left"),
            FlowEdge("CHK_DATA", "right", "PLANNER", "left", label="CÓ", label_pos=((C4 + C5) / 2, R2)),
            FlowEdge("PLANNER", "right", "TOOLS", "left"),
            FlowEdge("TOOLS", "bottom", "RAW_RES", "top"),
            FlowEdge("RAW_RES", "left", "PY_VAL", "right"),
            FlowEdge("PY_VAL", "bottom", "BLK_FAIL", "top", label="KHÔNG ĐẠT", label_pos=(C5, 862)),
            FlowEdge("BLK_FAIL", "right", "END_FAIL", "left"),
            FlowEdge("PY_VAL", "left", "ANSWER", "right", label="ĐẠT", label_pos=((C3 + C5) / 2, R3)),
            FlowEdge("ANSWER", "left", "TRACE_OUT", "right"),
            FlowEdge("TRACE_OUT", "left", "END_PASS", "right"),
        ],
        mermaid_source=pf03_mmd,
    )

    # ==========================================================================
    # DIAGRAM 4: PF-04 — SWIMLANE OPERATIONS (4 HORIZONTAL DEPARTMENT LANES)
    # ==========================================================================
    # Canvas: 1960 x 1220; Left Swimlane Header = 28..280; Columns inside lanes:
    SC1, SC2, SC3, SC4, SC5, SC6 = 396, 644, 904, 1168, 1482, 1780
    # 4 Lanes:
    # Lane 1 (BI): 108..358 (cy = 233)
    # Lane 2 (Product): 358..608 (cy = 483)
    # Lane 3 (IT / QA): 608..858 (cy = 733)
    # Lane 4 (Marketing / HITL): 858..1108 (cy = 983)
    LY1, LY2, LY3, LY4 = 233, 483, 733, 983

    pf04_mmd = """flowchart LR
    classDef startEnd fill:#F0444D,stroke:#D9323B,color:#FFFFFF,font-weight:bold;
    classDef proc fill:#1868A8,stroke:#125388,color:#FFFFFF,font-weight:bold;
    classDef dec fill:#27A86E,stroke:#1E8A59,color:#FFFFFF,font-weight:bold;
    classDef dataNode fill:#EBF5FF,stroke:#1868A8,stroke-width:2px,color:#0F2942,font-weight:bold;

    subgraph L1["Làn 1: BI & Phân tích Dữ liệu (BI Lead / Data Analyst)"]
        S_ALERT(["Bắt đầu: Phát hiện Cảnh báo Phễu Giảm"]):::startEnd
        D_ALERT[/"Dữ liệu Cảnh báo: Checkout → Payment giảm (-19,47 pp ở mobile-3.2)"/]:::dataNode
        CHK_NOISE{"Kiểm định DiD & CMH: Lỗi do phiên bản (không phải mùa vụ)?"}:::dec
        END_NOISE(["Kết thúc: Ghi nhận Biến động Mùa vụ"]):::startEnd
        REMEASURE["Đo lại Chuyển đổi: Presence & Strict (CR-16; mobile-3.3 = 55,35%)"]:::proc
    end

    subgraph L2["Làn 2: Bộ phận Sản phẩm Số (Digital Product Manager)"]
        PROD_CHK["Product Kiểm tra: Khoanh vùng bản mobile-3.2 & bước rơi thanh toán"]:::proc
        PROD_ROLL["Phối hợp Rollback Khẩn & Bổ sung Đặc tả Log Cổng TT"]:::proc
        CHK_RECOV{"CVR phục hồi đạt ngưỡng chuẩn (>= 54,10%)?"}:::dec
    end

    subgraph L3["Làn 3: Bộ phận Công nghệ / IT & QA (Engineering Lead & QA)"]
        IT_FIX["IT Sửa lỗi: Vá luồng thanh toán, thêm telemetry & Canary"]:::proc
        CHK_QA{"QA Staging & Canary 10%→50% đạt chuẩn?"}:::dec
        IT_REOPEN["IT Kích hoạt Rollback Bản ổn định & Mở phiếu vá lại"]:::proc
        D_SIGN[/"Hồ sơ Nghiệm thu Phục hồi CVR & Hiệu quả Kịch bản"/]:::dataNode
    end

    subgraph L4["Làn 4: Bộ phận Marketing & Ban Giám đốc (Growth Lead & HITL)"]
        MKT_ADJ["Marketing Điều chỉnh Ngân sách: Hãm khi lỗi; sau vá thí điểm S1 (15–20%) + Geo-lift"]:::proc
        END_ROLL(["Dừng Thí điểm: Giữ Bản Ổn định"]):::startEnd
        END_DONE(["Kết thúc: Hoàn tất Khắc phục & Tối ưu"]):::startEnd
    end

    S_ALERT --> D_ALERT --> CHK_NOISE
    CHK_NOISE -- "KHÔNG" --> END_NOISE
    CHK_NOISE -- "CÓ" --> PROD_CHK --> IT_FIX --> CHK_QA
    CHK_QA -- "KHÔNG ĐẠT" --> PROD_ROLL --> PROD_CHK
    CHK_QA -- "ĐẠT" --> MKT_ADJ --> REMEASURE --> CHK_RECOV
    CHK_RECOV -- "KHÔNG ĐẠT" --> IT_REOPEN --> END_ROLL
    CHK_RECOV -- "ĐẠT" --> D_SIGN --> END_DONE
"""
    pf04 = DiagramSpec(
        code="PF-04",
        filename_stem="PF04_swimlane_operations",
        title="SƠ ĐỒ 4 (PF-04): SƠ ĐỒ PHỐI HỢP LIÊN PHÒNG BAN XỬ LÝ SỤT GIẢM PHỄU (SWIMLANE)",
        subtitle="Cảnh báo phễu giảm → Product kiểm tra → IT sửa lỗi → Marketing điều chỉnh ngân sách → Đo lại chuyển đổi (Phân làn rõ bộ phận & người chịu trách nhiệm)",
        width=1960,
        height=1220,
        swimlanes=[
            SwimlaneBand("L1", "LÀN 1: BI & ANALYTICS", "Chịu trách nhiệm: BI Lead / Data Analyst", 108, 358, "#FFFFFF", "#1868A8"),
            SwimlaneBand("L2", "LÀN 2: SẢN PHẨM SỐ (PRODUCT)", "Chịu trách nhiệm: Digital Product Manager", 358, 608, "#FAFCFF", "#27A86E"),
            SwimlaneBand("L3", "LÀN 3: CÔNG NGHỆ / IT & QA", "Chịu trách nhiệm: Engineering Lead & QA", 608, 858, "#FFFFFF", "#1868A8"),
            SwimlaneBand("L4", "LÀN 4: MARKETING & HITL", "Chịu trách nhiệm: Growth Lead & Giám đốc", 858, 1108, "#FAFCFF", "#F0444D"),
        ],
        nodes=[
            # Lane 1: BI & Analytics
            FlowNode("S_ALERT", "start_end", SC1, LY1, 202, 66, ["Bắt đầu: Phát hiện", "Cảnh báo Phễu Giảm"]),
            FlowNode("D_ALERT", "data", SC2, LY1, 230, 86, ["Dữ liệu Cảnh báo Phễu", "Checkout→Payment giảm", "(mobile-3.2: -19,47 pp)"]),
            FlowNode("CHK_NOISE", "decision", SC3, LY1, 232, 136, ["Kiểm định DiD & CMH:", "Lỗi do phiên bản", "(không phải mùa vụ)?"]),
            FlowNode("END_NOISE", "start_end", SC4, LY1, 210, 66, ["Kết thúc: Ghi nhận", "Biến động Mùa vụ"]),
            FlowNode("REMEASURE", "process", SC5, LY1, 232, 88, ["Đo lại Chuyển đổi (BI)", "Đo Presence & Strict", "(CR-16; 3.3 = 55,35%)"]),
            # Lane 2: Product
            FlowNode("PROD_CHK", "process", SC3, LY2, 228, 88, ["Product Kiểm tra", "Khoanh vùng mobile-3.2", "& báo hãm scale traffic"]),
            FlowNode("PROD_ROLL", "process", SC4, LY2, 226, 86, ["Rà soát Lại & Rollback", "Bổ sung đặc tả lỗi cổng", "thanh toán (GAP-BG8-02)"]),
            FlowNode("CHK_RECOV", "decision", SC5, LY2, 236, 138, ["CVR Đã Phục hồi", "về ngưỡng nền", "(≥ 54,10%)?"]),
            # Lane 3: IT & QA
            FlowNode("IT_FIX", "process", SC3, LY3, 228, 88, ["IT Sửa lỗi Kỹ thuật", "Vá luồng thanh toán,", "thêm telemetry & Canary"]),
            FlowNode("CHK_QA", "decision", SC4, LY3, 232, 138, ["QA Staging & Canary", "10% → 50% → 100%", "đạt chuẩn kỹ thuật?"]),
            FlowNode("IT_REOPEN", "process", SC5, LY3, 228, 86, ["Kích hoạt Rollback Khẩn", "Quay về bản ổn định", "& mở phiếu sửa lại"]),
            FlowNode("D_SIGN", "data", SC6, LY3, 234, 86, ["Hồ sơ Nghiệm thu CVR", "Lưu kết quả phục hồi", "& hiệu quả ngân sách"]),
            # Lane 4: Marketing & HITL
            FlowNode("MKT_ADJ", "process", SC4, LY4, 236, 90, ["Marketing Chỉnh Ngân sách", "Hãm khi lỗi; sau vá chạy", "thí điểm S1 + Geo-lift"]),
            FlowNode("END_ROLL", "start_end", SC5, LY4, 214, 66, ["Kết thúc: Giữ Bản", "Ổn định & Vá lại"]),
            FlowNode("END_DONE", "start_end", SC6, LY4, 216, 66, ["Kết thúc: Hoàn tất", "Khắc phục & Tối ưu"]),
        ],
        edges=[
            FlowEdge("S_ALERT", "right", "D_ALERT", "left"),
            FlowEdge("D_ALERT", "right", "CHK_NOISE", "left"),
            FlowEdge("CHK_NOISE", "right", "END_NOISE", "left", label="KHÔNG", label_pos=((SC3 + SC4) / 2, LY1)),
            FlowEdge("CHK_NOISE", "bottom", "PROD_CHK", "top", label="CÓ", label_pos=(SC3, 358)),
            FlowEdge("PROD_CHK", "bottom", "IT_FIX", "top"),
            FlowEdge("IT_FIX", "right", "CHK_QA", "left"),
            FlowEdge("CHK_QA", "top", "PROD_ROLL", "bottom", label="KHÔNG ĐẠT", label_pos=(SC4, 608)),
            FlowEdge("PROD_ROLL", "left", "PROD_CHK", "right"),
            FlowEdge("CHK_QA", "bottom", "MKT_ADJ", "top", label="ĐẠT", label_pos=(SC4, 858)),
            # Clean vertical corridor at x = 1325 between Col 4 (1168+118=1286) and Col 5 (1482-118=1364)
            FlowEdge(
                "MKT_ADJ",
                "right",
                "REMEASURE",
                "left",
                waypoints=[(1325, LY4), (1325, LY1)],
            ),
            FlowEdge("REMEASURE", "bottom", "CHK_RECOV", "top"),
            FlowEdge("CHK_RECOV", "bottom", "IT_REOPEN", "top", label="KHÔNG ĐẠT", label_pos=(SC5, 608)),
            FlowEdge("IT_REOPEN", "bottom", "END_ROLL", "top"),
            FlowEdge(
                "CHK_RECOV",
                "right",
                "D_SIGN",
                "top",
                label="ĐẠT",
                waypoints=[(SC6, LY2)],
                label_pos=(1670, LY2),
            ),
            FlowEdge("D_SIGN", "bottom", "END_DONE", "top"),
        ],
        mermaid_source=pf04_mmd,
    )

    return [pf01, pf02, pf03, pf04]


def main() -> None:
    specs = build_all_4_specs()
    generated = []

    for sp in specs:
        svg_str = render_diagram_svg(sp)
        svg_path = SVG_DIR / f"{sp.filename_stem}.svg"
        svg_path.write_text(svg_str, encoding="utf-8")

        mmd_path = MMD_DIR / f"{sp.filename_stem}.mmd"
        mmd_path.write_text(sp.mermaid_source, encoding="utf-8")

        generated.append(
            {
                "code": sp.code,
                "svg": str(svg_path.relative_to(OUT_ROOT)),
                "mmd": str(mmd_path.relative_to(OUT_ROOT)),
                "nodes": len(sp.nodes),
                "edges": len(sp.edges),
                "swimlanes": len(sp.swimlanes),
            }
        )

    drawio_xml = build_drawio_xml(specs)
    drawio_path = DRAWIO_DIR / "BG8_process_flows_v1_2.drawio"
    drawio_path.write_text(drawio_xml, encoding="utf-8")

    print(json.dumps({"ok": True, "diagrams": generated, "drawio": str(drawio_path.relative_to(OUT_ROOT))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
