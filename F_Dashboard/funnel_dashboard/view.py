import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

STEPS = [
    ("view_product", "1. Xem sản phẩm"),
    ("add_to_cart", "2. Thêm vào giỏ"),
    ("begin_checkout", "3. Bắt đầu thanh toán"),
    ("payment_submitted", "4. Gửi thanh toán"),
    ("purchase", "5. Hoàn tất đặt hàng"),
]


def render_funnel_dashboard(data: dict) -> None:
    st.header("Dashboard 2: Chẩn đoán Phễu Chuyển đổi & Sự cố Mobile Checkout")
    st.caption(
        "Nguồn: BG4 v1.0 APPROVED & BG5 v1.0 APPROVED | Bảo toàn CR-16 (98.269 cặp event_ts đảo thứ tự không bị sửa; "
        "hiển thị song song Presence vs Strict Chronological)."
    )

    f_df = data["funnel_sv"].copy()
    bg4_03 = data["bg4_03"]
    bg5_diag = data["bg5_diag"]
    q1_mon = data["q1_monthly"].copy()

    # Filters
    st.subheader("Bộ lọc Phễu Chuyển đổi")
    c1, c2, c3 = st.columns(3)
    with c1:
        funnel_mode = st.radio(
            "Chế độ tính phễu (CR-16)",
            ["Presence (Xuất hiện sự kiện)", "Strict Chronological (Đúng thứ tự ts)"],
            index=0,
        )
    with c2:
        sv_list = ["desktop", "mobile-3.0", "mobile-3.1", "mobile-3.2", "mobile-3.3"]
        sel_sv = st.multiselect("Chọn phiên bản giao diện (site_version)", sv_list, default=sv_list)
    with c3:
        focus_sv = st.selectbox("Phiên bản xem phễu 5 bước chi tiết", ["ALL"] + [f"site_version:{s}" for s in sv_list], index=4)

    prefix = "pres_" if funnel_mode.startswith("Presence") else "seq_"

    # KPI Cards
    all_row = f_df[f_df["group"] == "ALL"].iloc[0]
    m32_row = f_df[f_df["group"] == "site_version:mobile-3.2"].iloc[0]
    m31_row = f_df[f_df["group"] == "site_version:mobile-3.1"].iloc[0]

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Tổng phiên (KPI-01)", f"{int(all_row['total_sessions']):,}", "2024–2025")
    m2.metric("Session CVR toàn hệ thống (KPI-03)", f"{all_row['session_cvr_pct']:.2f}%", f"{int(all_row['delivered_orders_sessions']):,} đơn giao")
    m3.metric(
        "Checkout → Payment (mobile-3.2)",
        f"{m32_row['pres_checkout_to_payment_pct']:.2f}%",
        f"{m32_row['pres_checkout_to_payment_pct'] - m31_row['pres_checkout_to_payment_pct']:.2f} pp vs 3.1",
        delta_color="inverse",
    )
    m4.metric("Rơi rụng Checkout mobile-3.2 (KPI-18)", f"{100 - m32_row['pres_checkout_to_payment_pct']:.2f}%", "z = -42,56 (p < 0,0001)", delta_color="off")
    m5.metric("DiD Session CVR (vs Desktop)", f"{bg4_03['did_session_cvr_pp']:.2f} pp", f"CMH chi2 = {bg5_diag['st03_cmh_chi2']:.1f}", delta_color="off")

    st.warning(
        "**Phát hiện trọng điểm (`ST-03` bị bác bỏ mạnh):** Phiên bản **`mobile-3.2`** (`10/06/2025 – 20/08/2025`) "
        "sụt giảm **`-19,47 điểm %`** tại bước `begin_checkout → payment_submitted` (`34,63%` vs `54,10%` của `mobile-3.1`), "
        "trong khi Desktop cùng thời kỳ tăng (`3,68% → 4,10%`). Sau khi chuyển sang `mobile-3.3`, tỷ lệ phục hồi về `55,35%`."
    )

    # Row 1 Charts: 5-step funnel & site_version comparison
    col_l, col_r = st.columns(2)
    with col_l:
        row_sel = f_df[f_df["group"] == focus_sv].iloc[0]
        step_names = [lbl for _, lbl in STEPS]
        step_vals = [int(row_sel[f"{prefix}{k}"]) for k, _ in STEPS]
        fig1 = go.Figure(go.Funnel(
            y=step_names,
            x=step_vals,
            textinfo="value+percent previous+percent initial",
            marker={"color": ["#14532D", "#15803D", "#16A34A", "#22C55E", "#4ADE80"]},
        ))
        fig1.update_layout(
            title=f"Phễu 5 Bước ({funnel_mode.split(' ')[0]}) — {focus_sv.replace('site_version:', '')}",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig1, width="stretch")

    with col_r:
        sv_sub = f_df[f_df["group"].isin([f"site_version:{s}" for s in sel_sv])].copy()
        sv_sub["Phiên bản"] = sv_sub["group"].str.replace("site_version:", "", regex=False)
        chk_col = "pres_checkout_to_payment_pct" if prefix == "pres_" else "seq_checkout_to_payment_pct"
        colors = ["#DC2626" if s == "mobile-3.2" else "#15803D" for s in sv_sub["Phiên bản"]]

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            name="Checkout → Payment CVR (%)",
            x=sv_sub["Phiên bản"],
            y=sv_sub[chk_col],
            marker_color=colors,
            text=sv_sub[chk_col].map(lambda v: f"{v:.2f}%"),
            textposition="outside",
        ))
        fig2.add_trace(go.Scatter(
            name="Session CVR (%)",
            x=sv_sub["Phiên bản"],
            y=sv_sub["session_cvr_pct"],
            yaxis="y2",
            mode="lines+markers+text",
            text=sv_sub["session_cvr_pct"].map(lambda v: f"{v:.2f}%"),
            textposition="top center",
            line=dict(color="#0F766E", width=2.5),
        ))
        fig2.update_layout(
            title=f"So sánh Checkout → Payment ({funnel_mode.split(' ')[0]}) & Session CVR theo site_version",
            yaxis=dict(title="Checkout → Payment CVR (%)", range=[0, 70]),
            yaxis2=dict(title="Session CVR (%)", overlaying="y", side="right", range=[0, 5]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            legend=dict(orientation="h", y=-0.2),
        )
        st.plotly_chart(fig2, width="stretch")

    # Row 2: Monthly Session CVR & Revenue Trend showing Jun-Aug 2025 dip
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        name="Doanh thu thuần (Tỷ VNĐ)",
        x=q1_mon["year_month"],
        y=q1_mon["net_rev"] / 1e9,
        marker_color="#86EFAC",
    ))
    fig3.add_trace(go.Scatter(
        name="Session CVR (%)",
        x=q1_mon["year_month"],
        y=q1_mon["cvr_pct"],
        yaxis="y2",
        mode="lines+markers",
        line=dict(color="#15803D", width=2.5),
    ))
    fig3.add_vrect(x0="2025-06", x1="2025-08", fillcolor="rgba(220,38,38,0.12)", line_width=0, annotation_text="mobile-3.2")
    fig3.update_layout(
        title="Xu hướng Doanh thu Thuần & Session CVR Theo Tháng (2024–2025)",
        yaxis=dict(title="Doanh thu thuần (Tỷ VNĐ)"),
        yaxis2=dict(title="Session CVR (%)", overlaying="y", side="right"),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig3, width="stretch")

    with st.expander("Xem bảng dữ liệu Phễu đầy đủ (Device × site_version — Presence & Strict Chronological)"):
        st.dataframe(f_df, width="stretch", hide_index=True)
