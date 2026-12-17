import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from data_loader import fmt_vnd, fmt_vnd_billion

MECE_VI = {
    "L1_SIZE_SMALL": "L1: Chật / Form nhỏ",
    "L2_SIZE_LARGE": "L2: Rộng / Form to",
    "L3_NOT_AS_DESCRIBED": "L3: Không giống mô tả/ảnh",
    "L4_QUALITY_DEFECT": "L4: Lỗi chất lượng/gia công",
    "L5_FULFILLMENT_ERROR": "L5: Lỗi kho vận/giao sai",
    "L6_CUSTOMER_REMORSE": "L6: Khách đổi ý/đặt nhầm",
    "L7_OTHER_UNKNOWN": "L7: Khác (0 mẫu)",
}


def render_returns_dashboard(data: dict) -> None:
    st.header("Dashboard 3: Chẩn đoán Trả hàng, Bảng Size v2 & Cohort / Freeship 299k")
    st.caption(
        "Nguồn: BG4 v1.0 APPROVED & BG5 v1.0 APPROVED | Tuân thủ CR-05 Pre-Aggregation Contract "
        "(0 fan-out). KPI-08B = BLOCKED; KPI-08C = PROXY."
    )

    bg4_01 = data["bg4_01"]["kpis"]
    bg4_04 = data["bg4_04"]
    bg5_diag = data["bg5_diag"]
    ret_7 = data["returns_7grp"].copy()
    cat_df = data["q6_category"].copy()
    did_df = data["size_did"].copy()
    ai_df = data["ai_metrics"].copy()
    fs_bins = data["freeship_bins"].copy()

    # Filters
    st.subheader("Bộ lọc Trả hàng & Cohort")
    c1, c2, c3 = st.columns(3)
    with c1:
        all_labels = ret_7["predicted_label"].tolist()
        sel_labels = st.multiselect(
            "Nhóm lý do trả hàng (7 nhóm MECE)",
            all_labels,
            default=all_labels,
            format_func=lambda x: MECE_VI.get(x, x),
        )
    with c2:
        all_cats = cat_df["category"].tolist()
        sel_cats = st.multiselect("Danh mục sản phẩm", all_cats, default=all_cats)
    with c3:
        cohort_win = st.radio(
            "Cửa sổ quan sát LTV (KPI-15)",
            ["Chuẩn 180 ngày (27.006 khách)", "240-day observation proxy (24.205 khách)"],
            index=0,
        )

    # KPI Cards
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Giá trị hoàn tiền (KPI-07)", fmt_vnd_billion(bg4_01["KPI-07_refund_delivered_vnd"]), "5.845 bản ghi")
    m2.metric("Tỷ lệ đơn trả (KPI-08A)", f"{bg4_04['KPI-08A_order_return_rate_overall_pct']:.2f}%", f"60d: {bg4_04['KPI-08A_order_return_rate_60d_cohort_pct']:.2f}%")
    m3.metric("Unit Return Rate (KPI-08B)", "BLOCKED", "Thiếu return_qty", delta_color="off")
    m4.metric("Return Record Rate (KPI-08C) [PROXY]", f"{bg4_04['KPI-08C_return_record_rate_proxy_pct']:.2f}%", "CR-05 Pre-Agg")
    m5.metric("RPR 180d (KPI-14)", f"{bg4_01['KPI-14_rpr_180d_pct']:.2f}%", "10.246 censored")
    ltv_val = bg4_01["KPI-15_ltv_180d_vnd"] if cohort_win.startswith("Chuẩn 180") else bg4_01["KPI-15_ltv_240d_proxy_vnd"]
    m6.metric("Net Revenue LTV (KPI-15)", fmt_vnd(ltv_val), "Không phải Profit LTV")

    st.info(
        "**Quy tắc dữ liệu & Chất lượng phân loại AI:** (1) `KPI-08B` giữ **BLOCKED** (cấm suy `return_qty` từ `refund_amount / unit_price`); "
        "(2) `KPI-08C` là **PROXY cấp bản ghi trả** tính trên bảng tiền tổng hợp `CR-05`; "
        f"(3) Mô hình AI đạt **Cohen's Kappa = {bg4_04['cohens_kappa']:.4f}** (300 Gold Standard 150/150) và **Macro-F1 = {bg4_04['eval_macro_f1_present_classes']:.4f}** "
        f"(6 lớp có mẫu) / **{bg4_04['eval_macro_f1_all_7_classes']:.4f}** (đủ 7 lớp)."
    )

    # Row 1 Charts: 7 MECE Groups & Category Return Record Rate Proxy
    col_l, col_r = st.columns(2)
    with col_l:
        r_sub = ret_7[ret_7["predicted_label"].isin(sel_labels)].copy()
        r_sub["Nhóm lý do"] = r_sub["predicted_label"].map(lambda x: MECE_VI.get(x, x))
        r_sub = r_sub.sort_values("return_records", ascending=True)
        bar_colors = ["#15803D" if x in ("L1_SIZE_SMALL", "L2_SIZE_LARGE") else "#86EFAC" for x in r_sub["predicted_label"]]
        fig1 = go.Figure(go.Bar(
            x=r_sub["return_records"],
            y=r_sub["Nhóm lý do"],
            orientation="h",
            marker_color=bar_colors,
            text=r_sub.apply(lambda r: f"{int(r['return_records']):,} ({r['record_share_pct']:.2f}%)", axis=1),
            textposition="outside",
        ))
        fig1.update_layout(
            title="Phân bổ 5.845 Bản ghi Trả hàng theo 7 Nhóm MECE (Lỗi Size = 46,29%)",
            xaxis_title="Số bản ghi trả hàng",
            xaxis=dict(range=[0, 2500]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig1, width="stretch")

    with col_r:
        c_sub = cat_df[cat_df["category"].isin(sel_cats)].sort_values("return_record_rate_proxy_pct", ascending=True)
        cat_colors = ["#DC2626" if c == "Quần jean" else "#15803D" for c in c_sub["category"]]
        fig2 = go.Figure(go.Bar(
            x=c_sub["return_record_rate_proxy_pct"],
            y=c_sub["category"],
            orientation="h",
            marker_color=cat_colors,
            text=c_sub.apply(lambda r: f"{r['return_record_rate_proxy_pct']:.2f}% (Size: {r['size_return_share_pct']:.1f}%)", axis=1),
            textposition="outside",
        ))
        fig2.update_layout(
            title="KPI-08C [PROXY]: Tỷ lệ Bản ghi Trả hàng theo Danh mục (CR-05 Pre-Agg)",
            xaxis_title="Return Record Rate Proxy (%)",
            xaxis=dict(range=[0, 16]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig2, width="stretch")

    # Row 2 Charts: Size Chart v2 DiD & Cohort Super Sale vs Normal + Freeship 299k
    col_l2, col_r2 = st.columns(2)
    with col_l2:
        d_plot = did_df.copy()
        d_plot["Giai đoạn"] = d_plot["period"].map({"Pre_2025_03_15": "Trước 15/03/2025", "Post_2025_03_15": "Sau 15/03/2025 (<=01/11/2025)"})
        d_plot["Nhóm SKU"] = d_plot["group"].map({"v2_CM027_030": "Bảng size v2 (CM027–030)", "v1_CM031_032": "Đối chứng v1 (CM031–032)"})
        fig3 = px.bar(
            d_plot,
            x="Giai đoạn",
            y="size_return_record_rate_proxy_pct",
            color="Nhóm SKU",
            barmode="group",
            text="size_return_record_rate_proxy_pct",
            category_orders={"Giai đoạn": ["Trước 15/03/2025", "Sau 15/03/2025 (<=01/11/2025)"]},
            color_discrete_map={"Bảng size v2 (CM027–030)": "#DC2626", "Đối chứng v1 (CM031–032)": "#15803D"},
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
        coh_df = pd.DataFrame({
            "Nhóm Cohort": ["Siêu sale", "Ngày thường"],
            "RPR 180 ngày (%)": [bg4_01["supersale_rpr_180d_pct"], bg4_01["normal_rpr_180d_pct"]],
            "Net Revenue LTV (VNĐ)": [ss_ltv, nm_ltv],
        })
        fig4 = go.Figure()
        fig4.add_trace(go.Bar(
            name="Net Revenue LTV (Nghìn VNĐ)",
            x=coh_df["Nhóm Cohort"],
            y=coh_df["Net Revenue LTV (VNĐ)"] / 1000,
            marker_color=["#86EFAC", "#15803D"],
            text=coh_df["Net Revenue LTV (VNĐ)"].map(lambda v: f"{v/1000:,.1f}k VNĐ"),
            textposition="outside",
        ))
        fig4.add_trace(go.Scatter(
            name="RPR 180d (%)",
            x=coh_df["Nhóm Cohort"],
            y=coh_df["RPR 180 ngày (%)"],
            yaxis="y2",
            mode="markers+text",
            marker=dict(size=14, color="#0F766E"),
            text=coh_df["RPR 180 ngày (%)"].map(lambda v: f"RPR: {v:.2f}%"),
            textposition="top center",
        ))
        fig4.update_layout(
            title=f"Cohort Siêu sale vs. Ngày thường (KM Log-Rank chi2 = {bg5_diag['st05_km_logrank_chi2']:.1f}, p < 0,0001)",
            yaxis=dict(title="Net Revenue LTV (Nghìn VNĐ)", range=[0, 1000]),
            yaxis2=dict(title="RPR 180d (%)", overlaying="y", side="right", range=[0, 40]),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig4, width="stretch")

    # Row 3: Freeship 299k Bunching (Non-causal)
    st.subheader("Phân phối Giá trị Xét Freeship (subtotal - discount) quanh ngưỡng 299.000 VNĐ (ST-06 — PHI NHÂN QUẢ)")
    fig5 = go.Figure(go.Bar(
        x=fs_bins["bin_label"],
        y=fs_bins["order_count"],
        marker_color=["#15803D" if x else "#86EFAC" for x in fs_bins["is_above_299k"]],
        text=fs_bins["order_count"],
        textposition="outside",
    ))
    fig5.update_layout(
        title=(
            f"Tụ đám quanh 299k VNĐ: [299k–319k) = {bg5_diag['st06_above_20k']:,} đơn vs "
            f"[279k–299k) = {bg5_diag['st06_below_20k']:,} đơn (Tỷ số {bg5_diag['st06_excess_ratio']:.4f}x, p = 8,59e-5 — CHỈ MÔ TẢ)"
        ),
        xaxis_title="Khoảng giá trị subtotal - discount (VNĐ)",
        yaxis_title="Số đơn hàng (2024–2025)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig5, width="stretch")
    st.caption(
        f"**Lưu ý ST-06:** Không suy luận nhân quả lên xác suất chuyển đổi từ biểu đồ tụ đám. "
        f"Tỷ lệ đơn hoàn tiền ngay trên ngưỡng [299k–350k) là {bg5_diag['st06_rr_above_pct']:.2f}% "
        f"so với ngay dưới ngưỡng [250k–299k) là {bg5_diag['st06_rr_below_pct']:.2f}%."
    )

    with st.expander("Xem bảng chi tiết 7 nhóm MECE, Danh mục & Đánh giá AI Classification (Locked Eval n=150)"):
        t1, t2, t3 = st.tabs(["7 Nhóm MECE", "Theo Danh mục (CR-05)", "Đánh giá AI (Locked Eval)"])
        with t1:
            st.dataframe(ret_7, width="stretch", hide_index=True)
        with t2:
            st.dataframe(cat_df, width="stretch", hide_index=True)
        with t3:
            st.dataframe(ai_df, width="stretch", hide_index=True)
