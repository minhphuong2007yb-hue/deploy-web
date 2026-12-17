import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from data_loader import fmt_vnd_billion, fmt_vnd_million

GREEN_PALETTE = ["#15803D", "#22C55E", "#86EFAC", "#0F766E", "#64748B"]


def render_attribution_dashboard(data: dict) -> None:
    st.header("Dashboard 1: Phân bổ Đa kênh, Độ nhạy Chi phí & KOL/KOC")
    st.caption(
        "Nguồn: BG4 v1.0 APPROVED & BG5 v1.0 APPROVED | Kỳ dữ liệu: 01/01/2024 – 31/12/2025 "
        "(đã lọc 2 đơn 2026-01-01 tại tầng truy vấn)."
    )

    kpis = data["bg4_01"]["kpis"]
    kol_sum = data["bg4_02"]
    attr_df = data["attr_results"].copy()
    roas_df = data["roas_30d"].copy()
    kol_lag = data["kol_lag"].copy()
    kol_camp = data["kol_campaigns"].copy()
    q8_df = data["q8_scenarios"].copy()

    # Filters
    st.subheader("Bộ lọc Phân tích")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        sel_model = st.selectbox("Mô hình phân bổ chính", ["Position-based", "Last-click", "Linear"], index=0)
    with c2:
        sel_lookback = st.selectbox("Cửa sổ nhìn lại (Lookback)", [30, 14, 7], format_func=lambda x: f"{x} ngày", index=0)
    with c3:
        sel_spend_mode = st.selectbox(
            "Chế độ chi phí (KPI-09 — 33 ngày NULL)",
            ["Chính thức (giữ 33 NULL)", "Độ nhạy CPC (33 NULL)"],
            index=0,
        )
    with c4:
        all_channels = sorted(attr_df["channel"].unique().tolist())
        sel_channels = st.multiselect("Chọn kênh hiển thị", all_channels, default=all_channels)

    if not sel_channels:
        st.warning("Vui lòng chọn ít nhất một kênh để hiển thị biểu đồ.")
        return

    # KPI Cards
    use_sens = sel_spend_mode.startswith("Độ nhạy")
    spend_val = kpis["KPI-09_spend_sensitivity_vnd"] if use_sens else kpis["KPI-09_spend_official_vnd"]
    roas_col = "roas_sensitivity" if use_sens else "roas_official"
    spend_col = "spend_sensitivity_vnd" if use_sens else "spend_official_vnd"

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Doanh thu thuần (KPI-05)", fmt_vnd_billion(kpis["KPI-05_net_revenue_vnd"]), "total_validated*")
    m2.metric(
        "Chi phí QC (KPI-09)",
        fmt_vnd_billion(spend_val),
        "+0,64% độ nhạy" if use_sens else "Giữ 33 ngày NULL",
    )
    m3.metric("Đơn Đã giao (KPI-04)", f"{kpis['KPI-04_delivered_orders']:,}", "Kỳ 2024–2025")
    m4.metric(
        "KOL Lift/đợt (KPI-20) [CONDITIONAL]",
        f"+{kol_sum['clean_mean_7d_incremental_rev_vnd']/1e6:,.2f}M VNĐ",
        "16 KOL sạch (95% CI > 0)",
    )
    m5.metric("Lợi nhuận QC / POAS (KPI-21)", "BLOCKED", "Thiếu COGS & Ops Cost", delta_color="off")

    st.info(
        "**Lưu ý bắt buộc:** (1) `orders.total_validated` là giá trị tính theo công thức `subtotal - discount + shipping_fee`, "
        "chưa xác minh thực thu COD/cổng thanh toán; (2) `KPI-21 (POAS)` đang **BLOCKED**; (3) `KPI-20` & `Q8` mang nhãn **CONDITIONAL** "
        "(bán thực nghiệm / mô phỏng có điều kiện, không phải RCT hay cam kết doanh thu); (4) `14` chiến dịch Email không có dữ liệu chi phí (`ROAS = N/A`)."
    )

    # Row 1 Charts: Multi-touch comparison & New vs Returning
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
            color_discrete_map={"Last-click": "#64748B", "Linear": "#22C55E", "Position-based": "#15803D"},
            labels={"rev_ty": "Doanh thu thuần phân bổ (Tỷ VNĐ)", "channel": "Kênh", "model": "Mô hình"},
            title=f"So sánh Doanh thu Phân bổ theo 3 Mô hình (Lookback {sel_lookback} ngày)",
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
            color_discrete_map={"Khách mới": "#15803D", "Khách cũ": "#86EFAC"},
            labels={"rev_ty": "Doanh thu thuần (Tỷ VNĐ)", "channel": "Kênh"},
            title=f"Cơ cấu Khách mới vs. Khách cũ — Mô hình {sel_model} ({sel_lookback} ngày)",
        )
        fig2.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig2, width="stretch")

    # Row 2 Charts: ROAS Sensitivity (33 NULL) & KOL Lag Profile
    col_l2, col_r2 = st.columns(2)
    with col_l2:
        paid_roas = roas_df[(roas_df["model"] == sel_model) & (roas_df["spend_official_vnd"].notna()) & (roas_df["channel"].isin(sel_channels))].copy()
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            name="ROAS Chính thức (giữ 33 NULL)",
            x=paid_roas["channel"],
            y=paid_roas["roas_official"],
            marker_color="#15803D",
        ))
        fig3.add_trace(go.Bar(
            name="ROAS Độ nhạy CPC (33 NULL)",
            x=paid_roas["channel"],
            y=paid_roas["roas_sensitivity"],
            marker_color="#86EFAC",
        ))
        fig3.update_layout(
            barmode="group",
            title=f"Độ nhạy Net ROAS theo 33 ngày spend_vnd NULL ({sel_model}, 30 ngày)",
            yaxis_title="Net ROAS (lần)",
            xaxis_title="Kênh trả phí",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig3, width="stretch")

    with col_r2:
        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(
            x=kol_lag["lag_day"], y=kol_lag["ci95_high"] / 1e6,
            mode="lines", line=dict(width=0), showlegend=False,
        ))
        fig4.add_trace(go.Scatter(
            x=kol_lag["lag_day"], y=kol_lag["ci95_low"] / 1e6,
            mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(34, 197, 94, 0.2)",
            name="95% CI (Total Lift)",
        ))
        fig4.add_trace(go.Scatter(
            x=kol_lag["lag_day"], y=kol_lag["mean_resid_total_rev"] / 1e6,
            mode="lines+markers", line=dict(color="#15803D", width=2.5),
            name="Tổng Lift phản thực (Triệu VNĐ/ngày)",
        ))
        fig4.add_trace(go.Scatter(
            x=kol_lag["lag_day"], y=kol_lag["mean_resid_untagged_rev"] / 1e6,
            mode="lines+markers", line=dict(color="#0F766E", dash="dash"),
            name="Untagged Organic Lift (Triệu VNĐ/ngày)",
        ))
        fig4.add_vline(x=0, line_dash="dot", line_color="#DC2626")
        fig4.add_hline(y=0, line_dash="dash", line_color="#475569")
        fig4.update_layout(
            title="Hồ sơ Độ trễ 16 Chiến dịch KOL/KOC Sạch (KPI-20 [CONDITIONAL])",
            xaxis_title="Ngày so với thời điểm đăng bài (t0)",
            yaxis_title="Doanh thu tăng thêm bình quân (Triệu VNĐ/ngày)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig4, width="stretch")

    # Row 3: Q8 Conditional Budget Simulation
    st.subheader("Mô phỏng Tái phân bổ Ngân sách Quý (Q8 [CONDITIONAL — Không cam kết doanh thu])")
    q8_mode = st.radio(
        "Chế độ hiệu chỉnh Q8 (Ngân sách cố định 568,69 triệu VNĐ/quý):",
        ["Incrementality_Adjusted_Assumption", "Naive_Attributed_Calibrated"],
        horizontal=True,
    )
    q8_sub = q8_df[(q8_df["calibration_mode"] == q8_mode) & (q8_df["scenario"] != "S0_Status_Quo")].copy()
    fig5 = go.Figure()
    fig5.add_trace(go.Bar(
        x=q8_sub["scenario"],
        y=q8_sub["delta_rev_p50_vnd"] / 1e6,
        error_y=dict(
            type="data",
            symmetric=False,
            array=(q8_sub["delta_rev_p90_vnd"] - q8_sub["delta_rev_p50_vnd"]) / 1e6,
            arrayminus=(q8_sub["delta_rev_p50_vnd"] - q8_sub["delta_rev_p10_vnd"]) / 1e6,
        ),
        marker_color=["#15803D" if v >= 0 else "#DC2626" for v in q8_sub["delta_rev_p50_vnd"]],
    ))
    fig5.add_hline(y=0, line_dash="dash", line_color="#334155")
    fig5.update_layout(
        title=f"Chênh lệch Doanh thu Quý P50 (kèm dải P10–P90) — {q8_mode}",
        yaxis_title="Chênh lệch so với Status Quo (Triệu VNĐ/quý)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig5, width="stretch")

    # Data Tables
    with st.expander("Xem bảng số liệu chi tiết Phân bổ, ROAS/CPA & Độ nhạy 33 ngày NULL (30 ngày)"):
        disp = roas_df[roas_df["model"] == sel_model][
            ["channel", "attributed_net_rev", "attributed_orders", "new_cust_orders", spend_col, "null_spend_days", roas_col, "cpa_official", "new_cac_official"]
        ].copy()
        disp.columns = [
            "Kênh", "Doanh thu thuần phân bổ (VNĐ)", "Đơn phân bổ", "Đơn khách mới",
            "Chi phí QC (VNĐ)", "Số ngày NULL", "Net ROAS (x)", "Order CPA (VNĐ)", "New Cust CAC (VNĐ)",
        ]
        st.dataframe(disp, width="stretch", hide_index=True)

    with st.expander("Xem bảng chi tiết 22 chiến dịch KOL/KOC (CP021–CP042)"):
        st.dataframe(kol_camp, width="stretch", hide_index=True)
