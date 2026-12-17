"""
Area B — F – MARKETING DASHBOARD (Unified Wrapper over APPROVED F_Dashboard data_loader & BG4/BG5 data).
Preserves 100% of all 3 BG6 Dashboard pages, charts, and 10/10 BG5 reconciliation metrics while:
- Harmonizing chart colors to the Purple / Pastel-Pink SaaS palette.
- Providing explicit Time Period filters (2024-2025 / 2024 / 2025 / Month Range) alongside dimension filters,
  using strictly APPROVED BG4/BG5 yearly/monthly/campaign tables (0 fabricated or re-interpolated numbers).
- Including empty-multiselect st.warning guards (resolving AUD-BG6-02) and a unified Data Reliability,
  Citations & KPI Status footer with orders.total_validated disclaimer on every page (resolving AUD-BG6-03).
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from F_Dashboard.data_loader import fmt_vnd, fmt_vnd_billion
from G_AI_Agent.query_tools.data_query_tools import TOTAL_VALIDATED_DISCLAIMER
from Unified_App.views.overview_view import render_common_header

STEPS = [
    ("view_product", "1. Xem sản phẩm"),
    ("add_to_cart", "2. Thêm vào giỏ"),
    ("begin_checkout", "3. Bắt đầu thanh toán"),
    ("payment_submitted", "4. Gửi thanh toán"),
    ("purchase", "5. Hoàn tất đặt hàng"),
]

MECE_VI = {
    "L1_SIZE_SMALL": "L1: Chật / Form nhỏ",
    "L2_SIZE_LARGE": "L2: Rộng / Form to",
    "L3_NOT_AS_DESCRIBED": "L3: Không giống mô tả/ảnh",
    "L4_QUALITY_DEFECT": "L4: Lỗi chất lượng/gia công",
    "L5_FULFILLMENT_ERROR": "L5: Lỗi kho vận/giao sai",
    "L6_CUSTOMER_REMORSE": "L6: Khách đổi ý/đặt nhầm",
    "L7_OTHER_UNKNOWN": "L7: Khác (0 mẫu)",
}


def render_trust_and_status_footer(page_sources: list[str], extra_note: str) -> None:
    src_chips = " • ".join(f"<code>{s}</code>" for s in page_sources)
    st.markdown(
        f"""
        <div class="trust-box">
            <b>🛡️ Độ tin cậy, Nguồn Dữ liệu Chuẩn &amp; Trạng thái KPI:</b><br/>
            • <b>Nguồn truy xuất trực tiếp (100% Read-Only):</b> {src_chips}<br/>
            • <b>Trạng thái nhãn quản trị:</b> <code>KPI-08B = BLOCKED</code> (thiếu <code>return_qty</code>) |
              <code>KPI-21 = BLOCKED</code> (thiếu <code>COGS</code>) | <code>KPI-08C = PROXY</code> (<code>CR-05 Pre-Agg</code>, <code>0</code> fan-out) |
              <code>KPI-20 &amp; Q8 = CONDITIONAL</code> (không cam kết doanh thu).<br/>
            • <b>Ghi chú phạm vi trang:</b> {extra_note}<br/>
            • <b>Lưu ý bắt buộc về doanh thu:</b> {TOTAL_VALIDATED_DISCLAIMER}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _filter_period_summary(q1_yearly: pd.DataFrame, q1_monthly: pd.DataFrame, period_choice: str) -> tuple[dict[str, Any], pd.DataFrame]:
    if period_choice == "Năm 2024":
        row = q1_yearly[q1_yearly["year"] == 2024].iloc[0]
        m_sub = q1_monthly[q1_monthly["year_month"].str.startswith("2024-")].copy()
        return (
            {
                "label": "Năm 2024",
                "net_rev": float(row["net_rev"]),
                "orders": int(row["orders"]),
                "sessions": int(row["sessions"]),
                "spend": float(row["spend_vnd"]),
                "refund": float(row["refund"]),
                "cvr_pct": float(row["cvr_pct"]),
            },
            m_sub,
        )
    if period_choice == "Năm 2025":
        row = q1_yearly[q1_yearly["year"] == 2025].iloc[0]
        m_sub = q1_monthly[q1_monthly["year_month"].str.startswith("2025-")].copy()
        return (
            {
                "label": "Năm 2025",
                "net_rev": float(row["net_rev"]),
                "orders": int(row["orders"]),
                "sessions": int(row["sessions"]),
                "spend": float(row["spend_vnd"]),
                "refund": float(row["refund"]),
                "cvr_pct": float(row["cvr_pct"]),
            },
            m_sub,
        )
    # Full 2024-2025 canonical period
    r24 = q1_yearly[q1_yearly["year"] == 2024].iloc[0]
    r25 = q1_yearly[q1_yearly["year"] == 2025].iloc[0]
    tot_sess = int(r24["sessions"] + r25["sessions"])
    tot_deliv = int(r24["deliv_sess"] + r25["deliv_sess"])
    return (
        {
            "label": "Toàn kỳ 2024–2025",
            "net_rev": float(r24["net_rev"] + r25["net_rev"]),
            "orders": int(r24["orders"] + r25["orders"]),
            "sessions": tot_sess,
            "spend": float(r24["spend_vnd"] + r25["spend_vnd"]),
            "refund": float(r24["refund"] + r25["refund"]),
            "cvr_pct": (tot_deliv / tot_sess * 100.0) if tot_sess else 0.0,
        },
        q1_monthly.copy(),
    )


# ==============================================================================
# F1: HIỆU QUẢ KÊNH, ĐA ĐIỂM CHẠM & KOL/KOC
# ==============================================================================
def render_f1_attribution_page(data: dict[str, Any]) -> None:
    render_common_header(
        title="F1 • Hiệu quả Kênh Marketing: Last-click vs Position-based & KOL/KOC",
        subtitle=(
            "Đối chiếu mô hình phân bổ đa chạm, cơ cấu Khách mới/Khách cũ, độ nhạy 33 ngày thiếu chi phí &amp; mô phỏng Q8 • "
            "Kỳ chuẩn: <b>01/01/2024 – 31/12/2025</b>"
        ),
        badge_label="Hạng mục F • Trang 1/3",
    )

    kpis = data["bg4_01"]["kpis"]
    kol_sum = data["bg4_02"]
    attr_df = data["attr_results"].copy()
    roas_df = data["roas_30d"].copy()
    kol_lag = data["kol_lag"].copy()
    kol_camp = data["kol_campaigns"].copy()
    q8_df = data["q8_scenarios"].copy()
    q1_yearly = data["q1_yearly"].copy()
    q1_monthly = data["q1_monthly"].copy()

    c_f0, c_f1, c_f2, c_f3, c_f4 = st.columns([1.15, 1.05, 0.95, 1.25, 1.4])
    with c_f0:
        sel_period = st.selectbox(
            "Kỳ thời gian (KPI tổng & KOL)",
            ["Toàn kỳ 2024–2025", "Năm 2024", "Năm 2025"],
            index=0,
            key="f1_period",
        )
    with c_f1:
        sel_model = st.selectbox(
            "Mô hình phân bổ chính",
            ["Position-based", "Last-click", "Linear"],
            index=0,
            key="f1_model",
        )
    with c_f2:
        sel_lookback = st.selectbox(
            "Cửa sổ Lookback",
            [30, 14, 7],
            format_func=lambda x: f"{x} ngày",
            index=0,
            key="f1_lookback",
        )
    with c_f3:
        sel_spend_mode = st.selectbox(
            "Chế độ chi phí (33 ngày NULL)",
            ["Chính thức (giữ 33 NULL)", "Độ nhạy CPC (33 NULL)"],
            index=0,
            key="f1_spend_mode",
        )
    with c_f4:
        all_channels = sorted(attr_df["channel"].unique().tolist())
        sel_channels = st.multiselect(
            "Chiều kênh Marketing",
            all_channels,
            default=all_channels,
            key="f1_channels",
        )

    if not sel_channels:
        st.warning("Vui lòng chọn ít nhất một kênh Marketing để hiển thị biểu đồ phân bổ và bảng đối chiếu.")
        render_trust_and_status_footer(
            [
                "D_Advanced_Analytics/attribution/BG4_attribution_results.csv",
                "D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv",
            ],
            "Bộ lọc kênh đang để trống; chọn lại ít nhất 1 kênh để xem dữ liệu.",
        )
        return

    per_sum, m_sub = _filter_period_summary(q1_yearly, q1_monthly, sel_period)
    use_sens = sel_spend_mode.startswith("Độ nhạy")
    if sel_period == "Toàn kỳ 2024–2025":
        rev_display = kpis["KPI-05_net_revenue_vnd"]
        ord_display = kpis["KPI-04_delivered_orders"]
        spend_display = kpis["KPI-09_spend_sensitivity_vnd"] if use_sens else kpis["KPI-09_spend_official_vnd"]
        spend_delta = "+0,64% độ nhạy" if use_sens else "Giữ 33 ngày NULL"
    else:
        rev_display = per_sum["net_rev"]
        ord_display = per_sum["orders"]
        spend_display = per_sum["spend"]
        spend_delta = f"{per_sum['label']} (Official)"

    roas_col = "roas_sensitivity" if use_sens else "roas_official"
    spend_col = "spend_sensitivity_vnd" if use_sens else "spend_official_vnd"

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(f"Doanh thu thuần ({per_sum['label']})", fmt_vnd_billion(rev_display), "total_validated*")
    m2.metric("Chi phí QC (KPI-09)", fmt_vnd_billion(spend_display), spend_delta)
    m3.metric("Đơn Đã giao (KPI-04)", f"{ord_display:,}", per_sum["label"])
    m4.metric(
        "KOL Lift/đợt (KPI-20) [CONDITIONAL]",
        f"+{kol_sum['clean_mean_7d_incremental_rev_vnd']/1e6:,.2f}M VNĐ",
        "16 KOL sạch (95% CI > 0)",
    )
    m5.metric("Lợi nhuận QC / POAS (KPI-21)", "BLOCKED", "Thiếu COGS & Ops Cost", delta_color="off")

    if sel_period != "Toàn kỳ 2024–2025":
        st.caption(
            f"📌 Đang lọc thẻ KPI tổng, xu hướng tháng và danh sách chiến dịch KOL theo **{sel_period}**. "
            "Các ma trận Multi-touch Attribution đa kênh hiển thị theo chuẩn khóa cứng **Toàn kỳ 2024–2025** (không tự chia nhỏ giả định)."
        )

    # Row 1: Multi-touch model comparison & New vs Returning customer split
    col_l, col_r = st.columns(2)
    with col_l:
        sub_lb = attr_df[(attr_df["lookback_days"] == sel_lookback) & (attr_df["channel"].isin(sel_channels))]
        piv_mod = sub_lb.groupby(["channel", "model"], as_index=False)["attributed_net_rev"].sum()
        piv_mod["rev_ty"] = piv_mod["attributed_net_rev"] / 1e9
        fig1 = px.bar(
            piv_mod,
            x="rev_ty",
            y="channel",
            color="model",
            barmode="group",
            orientation="h",
            color_discrete_map={"Last-click": "#94A3B8", "Linear": "#C084FC", "Position-based": "#6D28D9"},
            labels={"rev_ty": "Doanh thu thuần phân bổ (Tỷ VNĐ)", "channel": "Kênh", "model": "Mô hình"},
            title=f"Doanh thu Phân bổ: Last-click vs Linear vs Position-based ({sel_lookback}d • Toàn kỳ)",
        )
        fig1.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", legend_title_text="Mô hình")
        st.plotly_chart(fig1, width="stretch")

    with col_r:
        sub_seg = sub_lb[sub_lb["model"] == sel_model].copy()
        sub_seg["rev_ty"] = sub_seg["attributed_net_rev"] / 1e9
        sub_seg["Phân khúc"] = sub_seg["segment"].map({"New": "Khách mới", "Returning": "Khách cũ"})
        fig2 = px.bar(
            sub_seg,
            x="rev_ty",
            y="channel",
            color="Phân khúc",
            barmode="stack",
            orientation="h",
            color_discrete_map={"Khách mới": "#6D28D9", "Khách cũ": "#F472B6"},
            labels={"rev_ty": "Doanh thu thuần (Tỷ VNĐ)", "channel": "Kênh"},
            title=f"Cơ cấu Khách mới vs. Khách cũ — {sel_model} ({sel_lookback}d • Toàn kỳ)",
        )
        fig2.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig2, width="stretch")

    # Row 2: ROAS 33 NULL Sensitivity & Monthly Spend vs Net Revenue Trend (filtered by sel_period)
    col_l2, col_r2 = st.columns(2)
    with col_l2:
        paid_roas = roas_df[
            (roas_df["model"] == sel_model)
            & (roas_df["spend_official_vnd"].notna())
            & (roas_df["channel"].isin(sel_channels))
        ].copy()
        fig3 = go.Figure()
        fig3.add_trace(
            go.Bar(
                name="ROAS Chính thức (giữ 33 NULL)",
                x=paid_roas["channel"],
                y=paid_roas["roas_official"],
                marker_color="#6D28D9",
            )
        )
        fig3.add_trace(
            go.Bar(
                name="ROAS Độ nhạy CPC (33 NULL)",
                x=paid_roas["channel"],
                y=paid_roas["roas_sensitivity"],
                marker_color="#F9A8D4",
            )
        )
        fig3.update_layout(
            barmode="group",
            title=f"Độ nhạy Net ROAS với 33 ngày spend_vnd NULL ({sel_model}, 30d)",
            yaxis_title="Net ROAS (lần)",
            xaxis_title="Kênh trả phí",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig3, width="stretch")

    with col_r2:
        fig_tr = go.Figure()
        fig_tr.add_trace(
            go.Bar(
                name="Doanh thu thuần (Tỷ VNĐ)",
                x=m_sub["year_month"],
                y=m_sub["net_rev"] / 1e9,
                marker_color="#DDD6FE",
            )
        )
        fig_tr.add_trace(
            go.Scatter(
                name="Chi phí QC (Triệu VNĐ)",
                x=m_sub["year_month"],
                y=m_sub["spend_vnd"] / 1e6,
                yaxis="y2",
                mode="lines+markers",
                line=dict(color="#DB2777", width=2.4),
            )
        )
        fig_tr.update_layout(
            title=f"Xu hướng Doanh thu Thuần & Chi phí Quảng cáo Theo Tháng ({per_sum['label']})",
            yaxis=dict(title="Doanh thu thuần (Tỷ VNĐ)"),
            yaxis2=dict(title="Chi phí QC (Triệu VNĐ)", overlaying="y", side="right"),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            legend=dict(orientation="h", y=-0.22),
        )
        st.plotly_chart(fig_tr, width="stretch")

    # Row 3: KOL Lag Profile & Q8 Budget Simulation
    col_l3, col_r3 = st.columns(2)
    with col_l3:
        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(x=kol_lag["lag_day"], y=kol_lag["ci95_high"] / 1e6, mode="lines", line=dict(width=0), showlegend=False))
        fig4.add_trace(
            go.Scatter(
                x=kol_lag["lag_day"],
                y=kol_lag["ci95_low"] / 1e6,
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(124, 58, 237, 0.16)",
                name="95% CI (Total Lift)",
            )
        )
        fig4.add_trace(
            go.Scatter(
                x=kol_lag["lag_day"],
                y=kol_lag["mean_resid_total_rev"] / 1e6,
                mode="lines+markers",
                line=dict(color="#6D28D9", width=2.5),
                name="Tổng Lift phản thực (Triệu VNĐ/ngày)",
            )
        )
        fig4.add_trace(
            go.Scatter(
                x=kol_lag["lag_day"],
                y=kol_lag["mean_resid_untagged_rev"] / 1e6,
                mode="lines+markers",
                line=dict(color="#DB2777", dash="dash"),
                name="Untagged Lift (Triệu VNĐ/ngày)",
            )
        )
        fig4.add_vline(x=0, line_dash="dot", line_color="#BE185D")
        fig4.add_hline(y=0, line_dash="dash", line_color="#64748B")
        fig4.update_layout(
            title="Hồ sơ Độ trễ 16 Chiến dịch KOL/KOC Sạch (KPI-20 [CONDITIONAL])",
            xaxis_title="Ngày so với ngày đăng bài (t0)",
            yaxis_title="Doanh thu tăng thêm (Triệu VNĐ/ngày)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig4, width="stretch")

    with col_r3:
        q8_mode = st.radio(
            "Chế độ mô phỏng Q8 [CONDITIONAL — Ngân sách 568,69M/quý]:",
            ["Incrementality_Adjusted_Assumption", "Naive_Attributed_Calibrated"],
            horizontal=True,
            key="f1_q8_mode",
        )
        q8_sub = q8_df[(q8_df["calibration_mode"] == q8_mode) & (q8_df["scenario"] != "S0_Status_Quo")].copy()
        fig5 = go.Figure()
        fig5.add_trace(
            go.Bar(
                x=q8_sub["scenario"],
                y=q8_sub["delta_rev_p50_vnd"] / 1e6,
                error_y=dict(
                    type="data",
                    symmetric=False,
                    array=(q8_sub["delta_rev_p90_vnd"] - q8_sub["delta_rev_p50_vnd"]) / 1e6,
                    arrayminus=(q8_sub["delta_rev_p50_vnd"] - q8_sub["delta_rev_p10_vnd"]) / 1e6,
                ),
                marker_color=["#6D28D9" if v >= 0 else "#E11D48" for v in q8_sub["delta_rev_p50_vnd"]],
            )
        )
        fig5.add_hline(y=0, line_dash="dash", line_color="#334155")
        fig5.update_layout(
            title=f"Chênh lệch Doanh thu Quý P50 (P10–P90) — {q8_mode}",
            yaxis_title="Chênh lệch so với Status Quo (Triệu VNĐ/quý)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig5, width="stretch")

    with st.expander("Xem bảng đối chiếu chi tiết ROAS/CPA/CAC & Độ nhạy 33 ngày NULL (30 ngày)"):
        disp = roas_df[(roas_df["model"] == sel_model) & (roas_df["channel"].isin(sel_channels))][
            [
                "channel",
                "attributed_net_rev",
                "attributed_orders",
                "new_cust_orders",
                spend_col,
                "null_spend_days",
                roas_col,
                "cpa_official",
                "new_cac_official",
            ]
        ].copy()
        disp.columns = [
            "Kênh",
            "Doanh thu thuần phân bổ (VNĐ)",
            "Đơn phân bổ",
            "Đơn khách mới",
            "Chi phí QC (VNĐ)",
            "Số ngày NULL",
            "Net ROAS (x)",
            "Order CPA (VNĐ)",
            "New Cust CAC (VNĐ)",
        ]
        st.dataframe(disp, width="stretch", hide_index=True)

    with st.expander(f"Xem danh sách chiến dịch KOL/KOC ({per_sum['label']})"):
        if sel_period == "Năm 2024":
            kol_disp = kol_camp[kol_camp["start_date"].str.startswith("2024-")].copy()
        elif sel_period == "Năm 2025":
            kol_disp = kol_camp[kol_camp["start_date"].str.startswith("2025-")].copy()
        else:
            kol_disp = kol_camp
        st.dataframe(kol_disp, width="stretch", hide_index=True)

    render_trust_and_status_footer(
        [
            "D_Advanced_Analytics/attribution/BG4_attribution_results.csv",
            "D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv",
            "D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv",
            "E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv",
        ],
        "14 chiến dịch Email không có dữ liệu chi phí (ROAS = N/A); 33 ngày spend_vnd NULL được bảo toàn nguyên trạng.",
    )


# ==============================================================================
# F2: PHỄU CHUYỂN ĐỔI, THIẾT BỊ & PHIÊN BẢN GIAO DIỆN
# ==============================================================================
def render_f2_funnel_page(data: dict[str, Any]) -> None:
    render_common_header(
        title="F2 • Phễu Chuyển đổi 5 Bước: Thiết bị, Phiên bản & Sự cố Mobile Checkout",
        subtitle=(
            "Đối chiếu Presence vs Strict Chronological (CR-16), Thiết bị Desktop/Mobile và 5 phiên bản site_version • "
            "Kỳ chuẩn: <b>01/01/2024 – 31/12/2025</b>"
        ),
        badge_label="Hạng mục F • Trang 2/3",
    )

    f_df = data["funnel_sv"].copy()
    bg4_03 = data["bg4_03"]
    bg5_diag = data["bg5_diag"]
    q1_mon = data["q1_monthly"].copy()
    all_months = q1_mon["year_month"].tolist()

    c1, c2, c3, c4 = st.columns([1.25, 1.15, 1.35, 1.15])
    with c1:
        month_range = st.select_slider(
            "Khoảng thời gian xu hướng tháng",
            options=all_months,
            value=(all_months[0], all_months[-1]),
            key="f2_month_range",
        )
    with c2:
        funnel_mode = st.radio(
            "Chế độ tính phễu (CR-16)",
            ["Presence (Xuất hiện sự kiện)", "Strict Chronological (Đúng thứ tự ts)"],
            index=0,
            key="f2_mode",
        )
    with c3:
        sv_list = ["desktop", "mobile-3.0", "mobile-3.1", "mobile-3.2", "mobile-3.3"]
        sel_sv = st.multiselect(
            "Chiều phiên bản giao diện (site_version)",
            sv_list,
            default=sv_list,
            key="f2_sv_multi",
        )
    with c4:
        focus_options = [
            "ALL",
            "device:Desktop",
            "device:Mobile",
            "site_version:desktop",
            "site_version:mobile-3.0",
            "site_version:mobile-3.1",
            "site_version:mobile-3.2",
            "site_version:mobile-3.3",
        ]
        focus_sv = st.selectbox(
            "Chiều thiết bị / phiên bản xem phễu 5 bước",
            focus_options,
            index=6,
            key="f2_focus",
        )

    if not sel_sv:
        st.warning("Vui lòng chọn ít nhất một phiên bản giao diện (site_version) để hiển thị biểu đồ đối chiếu.")
        render_trust_and_status_footer(
            ["D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv"],
            "Bộ lọc site_version đang để trống; chọn lại ít nhất 1 phiên bản để xem biểu đồ.",
        )
        return

    prefix = "pres_" if funnel_mode.startswith("Presence") else "seq_"
    m_start, m_end = month_range
    mon_filtered = q1_mon[(q1_mon["year_month"] >= m_start) & (q1_mon["year_month"] <= m_end)].copy()

    all_row = f_df[f_df["group"] == "ALL"].iloc[0]
    m32_row = f_df[f_df["group"] == "site_version:mobile-3.2"].iloc[0]
    m31_row = f_df[f_df["group"] == "site_version:mobile-3.1"].iloc[0]

    sess_in_range = int(mon_filtered["sessions"].sum())
    deliv_in_range = int(mon_filtered["deliv_sess"].sum())
    cvr_in_range = (deliv_in_range / sess_in_range * 100.0) if sess_in_range else 0.0

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(f"Tổng phiên ({m_start} → {m_end})", f"{sess_in_range:,}", f"Toàn kỳ: {int(all_row['total_sessions']):,}")
    m2.metric(f"Session CVR ({m_start} → {m_end})", f"{cvr_in_range:.2f}%", f"{deliv_in_range:,} đơn giao")
    m3.metric(
        "Checkout → Payment (mobile-3.2)",
        f"{m32_row['pres_checkout_to_payment_pct']:.2f}%",
        f"{m32_row['pres_checkout_to_payment_pct'] - m31_row['pres_checkout_to_payment_pct']:.2f} pp vs 3.1",
        delta_color="inverse",
    )
    m4.metric(
        "Rơi rụng Checkout mobile-3.2 (KPI-18)",
        f"{100 - m32_row['pres_checkout_to_payment_pct']:.2f}%",
        "z = -42,56 (p < 0,0001)",
        delta_color="off",
    )
    m5.metric(
        "DiD Session CVR (vs Desktop)",
        f"{bg4_03['did_session_cvr_pp']:.2f} pp",
        f"CMH chi2 = {bg5_diag['st03_cmh_chi2']:.1f}",
        delta_color="off",
    )

    col_l, col_r = st.columns(2)
    with col_l:
        row_sel = f_df[f_df["group"] == focus_sv].iloc[0]
        step_names = [lbl for _, lbl in STEPS]
        step_vals = [int(row_sel[f"{prefix}{k}"]) for k, _ in STEPS]
        fig1 = go.Figure(
            go.Funnel(
                y=step_names,
                x=step_vals,
                textinfo="value+percent previous+percent initial",
                marker={"color": ["#4C1D95", "#6D28D9", "#7C3AED", "#A855F7", "#EC4899"]},
            )
        )
        fig1.update_layout(
            title=f"Phễu 5 Bước ({funnel_mode.split(' ')[0]}) — {focus_sv}",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig1, width="stretch")

    with col_r:
        sv_sub = f_df[f_df["group"].isin([f"site_version:{s}" for s in sel_sv])].copy()
        sv_sub["Phiên bản"] = sv_sub["group"].str.replace("site_version:", "", regex=False)
        chk_col = "pres_checkout_to_payment_pct" if prefix == "pres_" else "seq_checkout_to_payment_pct"
        colors = ["#DB2777" if s == "mobile-3.2" else "#6D28D9" for s in sv_sub["Phiên bản"]]

        fig2 = go.Figure()
        fig2.add_trace(
            go.Bar(
                name="Checkout → Payment CVR (%)",
                x=sv_sub["Phiên bản"],
                y=sv_sub[chk_col],
                marker_color=colors,
                text=sv_sub[chk_col].map(lambda v: f"{v:.2f}%"),
                textposition="outside",
            )
        )
        fig2.add_trace(
            go.Scatter(
                name="Session CVR (%)",
                x=sv_sub["Phiên bản"],
                y=sv_sub["session_cvr_pct"],
                yaxis="y2",
                mode="lines+markers+text",
                text=sv_sub["session_cvr_pct"].map(lambda v: f"{v:.2f}%"),
                textposition="top center",
                line=dict(color="#4C1D95", width=2.5),
            )
        )
        fig2.update_layout(
            title=f"Đối chiếu Checkout → Payment ({funnel_mode.split(' ')[0]}) & Session CVR theo Phiên bản",
            yaxis=dict(title="Checkout → Payment CVR (%)", range=[0, 70]),
            yaxis2=dict(title="Session CVR (%)", overlaying="y", side="right", range=[0, 5]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            legend=dict(orientation="h", y=-0.22),
        )
        st.plotly_chart(fig2, width="stretch")

    fig3 = go.Figure()
    fig3.add_trace(
        go.Bar(
            name="Doanh thu thuần (Tỷ VNĐ)",
            x=mon_filtered["year_month"],
            y=mon_filtered["net_rev"] / 1e9,
            marker_color="#E9D5FF",
        )
    )
    fig3.add_trace(
        go.Scatter(
            name="Session CVR (%)",
            x=mon_filtered["year_month"],
            y=mon_filtered["cvr_pct"],
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#6D28D9", width=2.5),
        )
    )
    if (mon_filtered["year_month"] >= "2025-06").any() and (mon_filtered["year_month"] <= "2025-08").any():
        v0 = max("2025-06", m_start)
        v1 = min("2025-08", m_end)
        if v0 <= v1:
            fig3.add_vrect(
                x0=v0,
                x1=v1,
                fillcolor="rgba(219, 39, 119, 0.14)",
                line_width=0,
                annotation_text="mobile-3.2 (10/06–20/08/2025)",
            )
    fig3.update_layout(
        title=f"Xu hướng Doanh thu Thuần & Session CVR Theo Tháng ({m_start} → {m_end})",
        yaxis=dict(title="Doanh thu thuần (Tỷ VNĐ)"),
        yaxis2=dict(title="Session CVR (%)", overlaying="y", side="right"),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig3, width="stretch")

    with st.expander("Xem bảng dữ liệu Phễu đầy đủ (Thiết bị Desktop/Mobile × site_version — Presence & Strict Chronological)"):
        st.dataframe(f_df, width="stretch", hide_index=True)

    render_trust_and_status_footer(
        [
            "D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv",
            "E_Business_Diagnostics/statistical_tests/bg5_q1_monthly_trend.csv",
            "E_Business_Diagnostics/BG5_Q4_funnel_and_mobile_checkout.md",
        ],
        "Bảo toàn quy tắc CR-16 (98.269 cặp event_ts đảo thứ tự không bị sửa; tách biệt rõ Presence vs Strict Chronological).",
    )


# ==============================================================================
# F3: TRẢ HÀNG (LÝ DO & SẢN PHẨM), BẢNG SIZE V2 & COHORT / FREESHIP 299K
# ==============================================================================
def render_f3_returns_page(data: dict[str, Any]) -> None:
    render_common_header(
        title="F3 • Phân tích Trả hàng (Lý do & Sản phẩm), Bảng Size v2 & Cohort",
        subtitle=(
            "7 nhóm lý do trả hàng MECE, danh mục sản phẩm (CR-05 Pre-Agg), DiD Bảng size v2 Quần jean &amp; Freeship 299k • "
            "Kỳ chuẩn: <b>01/01/2024 – 31/12/2025</b>"
        ),
        badge_label="Hạng mục F • Trang 3/3",
    )

    bg4_01 = data["bg4_01"]["kpis"]
    bg4_04 = data["bg4_04"]
    bg5_diag = data["bg5_diag"]
    ret_7 = data["returns_7grp"].copy()
    cat_df = data["q6_category"].copy()
    did_df = data["size_did"].copy()
    ai_df = data["ai_metrics"].copy()
    fs_bins = data["freeship_bins"].copy()
    q1_yearly = data["q1_yearly"].copy()

    c0, c1, c2, c3 = st.columns([1.1, 1.35, 1.35, 1.25])
    with c0:
        sel_ret_period = st.selectbox(
            "Kỳ thời gian (Hoàn tiền & DiD)",
            ["Toàn kỳ 2024–2025", "Năm 2024", "Năm 2025", "Trước 15/03/2025 (Size v1)", "Sau 15/03/2025 (Size v2)"],
            index=0,
            key="f3_period",
        )
    with c1:
        all_labels = ret_7["predicted_label"].tolist()
        sel_labels = st.multiselect(
            "Chiều lý do trả hàng (7 nhóm MECE)",
            all_labels,
            default=all_labels,
            format_func=lambda x: MECE_VI.get(x, x),
            key="f3_labels",
        )
    with c2:
        all_cats = cat_df["category"].tolist()
        sel_cats = st.multiselect(
            "Chiều danh mục sản phẩm",
            all_cats,
            default=all_cats,
            key="f3_cats",
        )
    with c3:
        cohort_win = st.radio(
            "Cửa sổ quan sát LTV (KPI-15)",
            ["Chuẩn 180 ngày (27.006 khách)", "240-day observation proxy (24.205 khách)"],
            index=0,
            key="f3_cohort_win",
        )

    if not sel_labels or not sel_cats:
        st.warning("Vui lòng chọn ít nhất một Nhóm lý do trả hàng (MECE) và một Danh mục sản phẩm để hiển thị biểu đồ.")
        render_trust_and_status_footer(
            [
                "D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv",
                "E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv",
            ],
            "Một trong hai bộ lọc đa chọn (Nhóm lý do / Danh mục sản phẩm) đang để trống.",
        )
        return

    if sel_ret_period == "Năm 2024":
        ref_val = float(q1_yearly[q1_yearly["year"] == 2024]["refund"].iloc[0])
        ref_sub = "Năm 2024"
    elif sel_ret_period == "Năm 2025":
        ref_val = float(q1_yearly[q1_yearly["year"] == 2025]["refund"].iloc[0])
        ref_sub = "Năm 2025 (+115,30% YoY)"
    else:
        ref_val = float(bg4_01["KPI-07_refund_delivered_vnd"])
        ref_sub = "5.845 bản ghi (2024–2025)"

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Giá trị hoàn tiền (KPI-07)", fmt_vnd_billion(ref_val), ref_sub)
    m2.metric(
        "Tỷ lệ đơn trả (KPI-08A)",
        f"{bg4_04['KPI-08A_order_return_rate_overall_pct']:.2f}%",
        f"60d: {bg4_04['KPI-08A_order_return_rate_60d_cohort_pct']:.2f}%",
    )
    m3.metric("Unit Return Rate (KPI-08B)", "BLOCKED", "Thiếu return_qty", delta_color="off")
    m4.metric(
        "Return Record Rate (KPI-08C) [PROXY]",
        f"{bg4_04['KPI-08C_return_record_rate_proxy_pct']:.2f}%",
        "CR-05 Pre-Agg",
    )
    m5.metric("RPR 180d (KPI-14)", f"{bg4_01['KPI-14_rpr_180d_pct']:.2f}%", "10.246 censored")
    ltv_val = (
        bg4_01["KPI-15_ltv_180d_vnd"]
        if cohort_win.startswith("Chuẩn 180")
        else bg4_01["KPI-15_ltv_240d_proxy_vnd"]
    )
    m6.metric("Net Revenue LTV (KPI-15)", fmt_vnd(ltv_val), "Không phải Profit LTV")

    col_l, col_r = st.columns(2)
    with col_l:
        r_sub = ret_7[ret_7["predicted_label"].isin(sel_labels)].copy()
        r_sub["Nhóm lý do"] = r_sub["predicted_label"].map(lambda x: MECE_VI.get(x, x))
        r_sub = r_sub.sort_values("return_records", ascending=True)
        bar_colors = [
            "#6D28D9" if x in ("L1_SIZE_SMALL", "L2_SIZE_LARGE") else "#C4B5FD"
            for x in r_sub["predicted_label"]
        ]
        fig1 = go.Figure(
            go.Bar(
                x=r_sub["return_records"],
                y=r_sub["Nhóm lý do"],
                orientation="h",
                marker_color=bar_colors,
                text=r_sub.apply(lambda r: f"{int(r['return_records']):,} ({r['record_share_pct']:.2f}%)", axis=1),
                textposition="outside",
            )
        )
        fig1.update_layout(
            title="Phân bổ 5.845 Bản ghi Trả hàng theo 7 Nhóm MECE (Lỗi Size = 46,29%)",
            xaxis_title="Số bản ghi trả hàng",
            xaxis=dict(range=[0, 2500]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig1, width="stretch")

    with col_r:
        c_sub = cat_df[cat_df["category"].isin(sel_cats)].sort_values(
            "return_record_rate_proxy_pct", ascending=True
        )
        cat_colors = ["#DB2777" if c == "Quần jean" else "#6D28D9" for c in c_sub["category"]]
        fig2 = go.Figure(
            go.Bar(
                x=c_sub["return_record_rate_proxy_pct"],
                y=c_sub["category"],
                orientation="h",
                marker_color=cat_colors,
                text=c_sub.apply(
                    lambda r: f"{r['return_record_rate_proxy_pct']:.2f}% (Size: {r['size_return_share_pct']:.1f}%)",
                    axis=1,
                ),
                textposition="outside",
            )
        )
        fig2.update_layout(
            title="KPI-08C [PROXY]: Tỷ lệ Bản ghi Trả hàng theo Danh mục Sản phẩm (CR-05)",
            xaxis_title="Return Record Rate Proxy (%)",
            xaxis=dict(range=[0, 16]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig2, width="stretch")

    col_l2, col_r2 = st.columns(2)
    with col_l2:
        d_plot = did_df.copy()
        if sel_ret_period.startswith("Trước 15/03"):
            d_plot = d_plot[d_plot["period"] == "Pre_2025_03_15"].copy()
        elif sel_ret_period.startswith("Sau 15/03"):
            d_plot = d_plot[d_plot["period"] == "Post_2025_03_15"].copy()
        d_plot["Giai đoạn"] = d_plot["period"].map(
            {
                "Pre_2025_03_15": "Trước 15/03/2025",
                "Post_2025_03_15": "Sau 15/03/2025 (<=01/11/2025)",
            }
        )
        d_plot["Nhóm SKU"] = d_plot["group"].map(
            {"v2_CM027_030": "Bảng size v2 (CM027–030)", "v1_CM031_032": "Đối chứng v1 (CM031–032)"}
        )
        fig3 = px.bar(
            d_plot,
            x="Giai đoạn",
            y="size_return_record_rate_proxy_pct",
            color="Nhóm SKU",
            barmode="group",
            text="size_return_record_rate_proxy_pct",
            category_orders={"Giai đoạn": ["Trước 15/03/2025", "Sau 15/03/2025 (<=01/11/2025)"]},
            color_discrete_map={"Bảng size v2 (CM027–030)": "#DB2777", "Đối chứng v1 (CM031–032)": "#6D28D9"},
            labels={"size_return_record_rate_proxy_pct": "Size-Return Record Rate Proxy (%)"},
            title="Kiểm định DiD Bảng Size v2 Quần jean (+22,24 pp, p < 0,0001)",
        )
        fig3.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig3.update_layout(yaxis=dict(range=[0, 29]), plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig3, width="stretch")

    with col_r2:
        is_180 = cohort_win.startswith("Chuẩn 180")
        ss_ltv = bg4_01["supersale_ltv_180d_vnd"] if is_180 else bg4_01["supersale_ltv_240d_proxy_vnd"]
        nm_ltv = bg4_01["normal_ltv_180d_vnd"] if is_180 else bg4_01["normal_ltv_240d_proxy_vnd"]
        coh_df = pd.DataFrame(
            {
                "Nhóm Cohort": ["Siêu sale", "Ngày thường"],
                "RPR 180 ngày (%)": [bg4_01["supersale_rpr_180d_pct"], bg4_01["normal_rpr_180d_pct"]],
                "Net Revenue LTV (VNĐ)": [ss_ltv, nm_ltv],
            }
        )
        fig4 = go.Figure()
        fig4.add_trace(
            go.Bar(
                name="Net Revenue LTV (Nghìn VNĐ)",
                x=coh_df["Nhóm Cohort"],
                y=coh_df["Net Revenue LTV (VNĐ)"] / 1000,
                marker_color=["#F9A8D4", "#6D28D9"],
                text=coh_df["Net Revenue LTV (VNĐ)"].map(lambda v: f"{v/1000:,.1f}k VNĐ"),
                textposition="outside",
            )
        )
        fig4.add_trace(
            go.Scatter(
                name="RPR 180d (%)",
                x=coh_df["Nhóm Cohort"],
                y=coh_df["RPR 180 ngày (%)"],
                yaxis="y2",
                mode="markers+text",
                marker=dict(size=14, color="#BE185D"),
                text=coh_df["RPR 180 ngày (%)"].map(lambda v: f"RPR: {v:.2f}%"),
                textposition="top center",
            )
        )
        fig4.update_layout(
            title=f"Cohort Siêu sale vs. Ngày thường (KM Log-Rank chi2 = {bg5_diag['st05_km_logrank_chi2']:.1f}, p < 0,0001)",
            yaxis=dict(title="Net Revenue LTV (Nghìn VNĐ)", range=[0, 1000]),
            yaxis2=dict(title="RPR 180d (%)", overlaying="y", side="right", range=[0, 40]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig4, width="stretch")

    fig5 = go.Figure(
        go.Bar(
            x=fs_bins["bin_label"],
            y=fs_bins["order_count"],
            marker_color=["#6D28D9" if x else "#E9D5FF" for x in fs_bins["is_above_299k"]],
            text=fs_bins["order_count"],
            textposition="outside",
        )
    )
    fig5.update_layout(
        title=(
            f"Tụ đám quanh Freeship 299k VNĐ (ST-06 — PHI NHÂN QUẢ): [299k–319k) = {bg5_diag['st06_above_20k']:,} đơn vs "
            f"[279k–299k) = {bg5_diag['st06_below_20k']:,} đơn (Tỷ số {bg5_diag['st06_excess_ratio']:.4f}x)"
        ),
        xaxis_title="Khoảng giá trị subtotal - discount (VNĐ)",
        yaxis_title="Số đơn hàng (2024–2025)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig5, width="stretch")

    with st.expander("Xem bảng chi tiết 7 nhóm MECE, Danh mục Sản phẩm (CR-05) & Đánh giá AI (Kappa = 0,9090)"):
        t1, t2, t3 = st.tabs(["7 Nhóm MECE", "Theo Danh mục (CR-05)", "Đánh giá AI (Locked Eval n=150)"])
        with t1:
            st.dataframe(ret_7, width="stretch", hide_index=True)
        with t2:
            st.dataframe(cat_df, width="stretch", hide_index=True)
        with t3:
            st.dataframe(ai_df, width="stretch", hide_index=True)

    render_trust_and_status_footer(
        [
            "D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv",
            "D_Advanced_Analytics/return_classification/BG4_size_chart_did.csv",
            "E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv",
            "F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv",
        ],
        f"Độ tin cậy AI Classification: Cohen's Kappa = {bg4_04['cohens_kappa']:.4f} (300 Gold Standard); Macro-F1 = {bg4_04['eval_macro_f1_present_classes']:.4f} (6 lớp có mẫu) / {bg4_04['eval_macro_f1_all_7_classes']:.4f} (7 lớp). Biểu đồ Freeship 299k chỉ mô tả hiện tượng gom đơn, không suy diễn nhân quả.",
    )
