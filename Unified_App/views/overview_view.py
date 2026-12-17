"""
Area A — TỔNG QUAN (System Overview, Data & Verification Status, Quick Navigation to F & G).
Reads strictly from APPROVED BG4/BG5/BG7 sources via F_Dashboard/data_loader.py & data_query_tools.py.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from G_AI_Agent.query_tools.data_query_tools import TOTAL_VALIDATED_DISCLAIMER
from G_AI_Agent.query_tools.growth_assistant import fmt_int, fmt_num, fmt_vnd


def render_common_header(title: str, subtitle: str, badge_label: str) -> None:
    st.markdown(
        f"""
        <div class="pro-header">
            <div>
                <div class="pro-title-row">
                    <h1 class="pro-title">🟣 {title}</h1>
                    <span class="pro-project-code">CM-GRW-DA-10</span>
                </div>
                <p class="pro-subtitle">{subtitle}</p>
            </div>
            <div class="pro-badges">
                <span class="pro-badge pro-badge-ro">🔒 Chỉ đọc (100% Read-Only)</span>
                <span class="pro-badge">🛡️ 132/132 SHA-256 Locked</span>
                <span class="pro-badge pro-badge-val">{badge_label}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_overview_page(dash_data: dict[str, Any], turn_count: int) -> None:
    render_common_header(
        title="COOLMATE ANALYTICS AGENT — Bàn làm việc Tổng quan",
        subtitle=(
            "Nền tảng Tích hợp Dashboard Trực quan (Hạng mục F) &amp; Trợ lý Tăng trưởng AI (Hạng mục G) • "
            "Kỳ phân tích chính thức: <b>01/01/2024 – 31/12/2025</b>"
        ),
        badge_label="Unified Port 8500 • v1.0",
    )

    kpis = dash_data["bg4_01"]["kpis"]
    bg4_04 = dash_data["bg4_04"]
    f_all = dash_data["funnel_sv"][dash_data["funnel_sv"]["group"] == "ALL"].iloc[0]

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Doanh thu thuần (KPI-05)</span>
                    <span class="kpi-tag">2024–2025</span>
                </div>
                <div class="kpi-value">{fmt_vnd(kpis['KPI-05_net_revenue_vnd'])}</div>
                <div class="kpi-meta">{fmt_int(kpis['KPI-04_delivered_orders'])} đơn giao • <code>total_validated</code></div>
            </div>
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Phiên &amp; Tỷ lệ chuyển đổi</span>
                    <span class="kpi-tag">KPI-01 / KPI-03</span>
                </div>
                <div class="kpi-value">{fmt_int(f_all['total_sessions'])} phiên</div>
                <div class="kpi-meta">Session CVR toàn kỳ: <b>{fmt_num(f_all['session_cvr_pct'], 2)}%</b></div>
            </div>
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Chi phí Quảng cáo (KPI-09)</span>
                    <span class="kpi-tag kpi-tag-rose">Giữ 33 NULL</span>
                </div>
                <div class="kpi-value">{fmt_vnd(kpis['KPI-09_spend_official_vnd'])}</div>
                <div class="kpi-meta">Độ nhạy CPC 33 ngày NULL: {fmt_vnd(kpis['KPI-09_spend_sensitivity_vnd'])}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Tỷ lệ Đơn hoàn trả (KPI-08A)</span>
                    <span class="kpi-tag kpi-tag-rose">CR-05 Pre-Agg</span>
                </div>
                <div class="kpi-value">{fmt_num(bg4_04['KPI-08A_order_return_rate_overall_pct'], 2)}%</div>
                <div class="kpi-meta">5.845 bản ghi trả • Hoàn {fmt_vnd(kpis['KPI-07_refund_delivered_vnd'])}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="gov-strip">
            <div class="gov-item gov-item-purple">
                <b>🛡️ Trạng thái Dữ liệu &amp; Kiểm chứng Hệ thống:</b> Toàn bộ <b>132/132</b> tệp baseline <code>BG1–BG9 APPROVED</code> được khóa mã băm SHA-256;
                dữ liệu sạch chuẩn lấy từ <code>data/cleaned/phase3_ckpt03/</code> (<code>BG3.2 = CONDITIONALLY_CLOSED</code>);
                lọc loại <code>2</code> đơn ngày <code>2026-01-01</code> tại tầng truy vấn (<code>CR-07</code>) và chống nhân bản <code>CR-05 Pre-Agg</code> (<code>0</code> fan-out).
            </div>
            <div class="gov-item gov-item-pink">
                <b>⚠️ Lưu ý bắt buộc về doanh thu:</b> {TOTAL_VALIDATED_DISCLAIMER}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### 🧭 Điều hướng Nhanh đến Các Phân hệ Chức năng")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            """
            <div class="module-card">
                <span class="module-card-tag">HẠNG MỤC F • TRANG 1</span>
                <h4>📣 Hiệu quả Kênh &amp; KOL</h4>
                <p>So sánh Last-click vs Position-based, cơ cấu Khách mới/cũ, độ nhạy 33 ngày thiếu chi phí, KOL 7 ngày &amp; mô phỏng Q8.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Mở Dashboard Kênh →", key="ov_go_f1", type="primary", use_container_width=True):
            st.session_state["uni_active_page"] = "F1_ATTRIBUTION"
            st.rerun()

    with c2:
        st.markdown(
            """
            <div class="module-card">
                <span class="module-card-tag">HẠNG MỤC F • TRANG 2</span>
                <h4>🛒 Phễu Chuyển đổi</h4>
                <p>Phễu 5 bước theo thiết bị &amp; phiên bản web/mobile, chẩn đoán điểm rơi thanh toán <code>mobile-3.2</code> và tách bạch <code>CR-16</code>.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Mở Dashboard Phễu →", key="ov_go_f2", use_container_width=True):
            st.session_state["uni_active_page"] = "F2_FUNNEL"
            st.rerun()

    with c3:
        st.markdown(
            """
            <div class="module-card">
                <span class="module-card-tag">HẠNG MỤC F • TRANG 3</span>
                <h4>📦 Trả hàng &amp; Cohort</h4>
                <p>7 nhóm lý do MECE do AI phân loại, danh mục sản phẩm, kiểm định DiD bảng size <code>v2</code> Quần jean &amp; ngưỡng Freeship 299k.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Mở Dashboard Trả hàng →", key="ov_go_f3", use_container_width=True):
            st.session_state["uni_active_page"] = "F3_RETURNS"
            st.rerun()

    with c4:
        st.markdown(
            f"""
            <div class="module-card">
                <span class="module-card-tag module-card-tag-pink">HẠNG MỤC G • AI AGENT</span>
                <h4>🤖 AI Growth Assistant</h4>
                <p>Hỏi đáp tiếng Việt trình bày 6 khối điều hành, 8 công cụ T-01..T-08, kiểm chứng số học tự động &amp; xuất .md/.json ({turn_count} lượt đang lưu).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Mở Trợ lý AI →", key="ov_go_g", type="primary", use_container_width=True):
            st.session_state["uni_active_page"] = "G_ASSISTANT"
            st.rerun()

    st.markdown("#### 📋 Bảng Tổng hợp Trạng thái Kiểm soát Dữ liệu & Nhãn Quản trị KPI")
    gov_df = pd.DataFrame(
        [
            {
                "Phân nhóm / Mã KPI": "KPI-01..07, KPI-08A, KPI-09..19",
                "Trạng thái": "READY (Đã kiểm chứng)",
                "Quy tắc áp dụng & Nguồn chuẩn": "Khớp 100% BG4 v1.0 & BG5 v1.0 APPROVED; lọc kỳ 2024–2025 (loại 2 đơn 2026-01-01 theo CR-07).",
            },
            {
                "Phân nhóm / Mã KPI": "KPI-08B (Unit Return Rate)",
                "Trạng thái": "BLOCKED (Khóa cứng)",
                "Quy tắc áp dụng & Nguồn chuẩn": "Bảng returns thiếu return_qty; cấm chia refund_amount / unit_price do 2.080/5.845 dòng có chiết khấu.",
            },
            {
                "Phân nhóm / Mã KPI": "KPI-21 (POAS / Lợi nhuận QC)",
                "Trạng thái": "BLOCKED (Khóa cứng)",
                "Quy tắc áp dụng & Nguồn chuẩn": "Thiếu giá vốn hàng bán (COGS), phí vận hành hoàn trả và chi phí 14 chiến dịch Email.",
            },
            {
                "Phân nhóm / Mã KPI": "KPI-08C (Return Record Rate)",
                "Trạng thái": "PROXY (Chỉ số đại diện)",
                "Quy tắc áp dụng & Nguồn chuẩn": "Tính ở cấp bản ghi trả trên bảng tiền tổng hợp CR-05 Pre-Aggregation Contract (0 fan-out).",
            },
            {
                "Phân nhóm / Mã KPI": "KPI-20 (KOL 7d Lift) & Mô phỏng Q8",
                "Trạng thái": "CONDITIONAL (Có điều kiện)",
                "Quy tắc áp dụng & Nguồn chuẩn": "Ước lượng bán thực nghiệm / mô phỏng Monte Carlo có điều kiện; bắt buộc chạy Geo-lift/Holdout trước khi mở rộng.",
            },
        ]
    )
    st.dataframe(gov_df, width="stretch", hide_index=True)
