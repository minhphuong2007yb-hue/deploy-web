import json
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"
OUT_DIR = BASE / "D_Advanced_Analytics" / "attribution"
CHART_DIR = OUT_DIR / "charts"
LOG_DIR = BASE / "D_Advanced_Analytics" / "logs"

OUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


def main():
    t0 = datetime.now()
    print(f"[{t0.strftime('%H:%M:%S')}] Loading Phase 3 Parquet tables (Attribution & KPIs)...")

    sessions = pq.read_table(
        P3_DIR / "sessions.parquet",
        columns=[
            "session_id", "visitor_id", "customer_id", "session_start_ts_std",
            "session_date", "device", "traffic_channel_normalized", "campaign_id"
        ],
    ).to_pandas()

    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=[
            "order_id", "session_id", "customer_id", "order_ts", "order_date",
            "subtotal", "discount", "shipping_fee", "total", "total_validated",
            "is_total_10x_anomaly", "freeship_eligible_value", "order_status"
        ],
    ).to_pandas()

    returns = pq.read_table(
        P3_DIR / "returns.parquet",
        columns=["return_id", "order_id", "return_date", "refund_amount"],
    ).to_pandas()

    campaigns = pq.read_table(
        P3_DIR / "campaigns.parquet",
        columns=["campaign_id", "channel", "campaign_name", "objective", "start_date", "end_date"],
    ).to_pandas()

    spend = pq.read_table(
        P3_DIR / "ad_daily_spend.parquet",
        columns=["date", "campaign_id", "spend_vnd", "impressions", "clicks"],
    ).to_pandas()

    cal = pq.read_table(
        P3_DIR / "vn_calendar_2024_2025.parquet",
        columns=["date", "double_day_flag", "internal_supersale_campaign_flag"],
    ).to_pandas()

    # CR-07 Query-layer filter: 2024-01-01 to 2025-12-31
    orders = orders_all[(orders_all["order_date"] >= "2024-01-01") & (orders_all["order_date"] <= "2025-12-31")].copy()
    excluded_2026 = orders_all[orders_all["order_date"] > "2025-12-31"]
    assert len(excluded_2026) == 2, f"Expected 2 boundary orders, got {len(excluded_2026)}"

    # Aggregate returns by order_id
    ret_by_order = returns.groupby("order_id", as_index=False).agg(
        refund_amount=("refund_amount", "sum"),
        return_records=("return_id", "count"),
    )
    orders = orders.merge(ret_by_order, on="order_id", how="left")
    orders["refund_amount"] = orders["refund_amount"].fillna(0.0)
    orders["return_records"] = orders["return_records"].fillna(0).astype(int)
    orders["net_revenue_validated"] = orders["total_validated"] - orders["refund_amount"]

    delivered = orders[orders["order_status"] == "Đã giao"].copy()
    cancelled = orders[orders["order_status"] == "Hủy"].copy()

    # Core KPIs
    kpi_01_sessions = sessions["session_id"].nunique()
    kpi_02_visitors = sessions["visitor_id"].nunique()
    deliv_session_ids = set(delivered["session_id"])
    kpi_03_session_cvr = (len(deliv_session_ids) / kpi_01_sessions) * 100.0
    kpi_04_orders = len(delivered)
    kpi_05_net_rev = float(delivered["net_revenue_validated"].sum())
    kpi_06_gross_deliv_rev = float(delivered["subtotal"].sum())
    kpi_06_gross_booked_gmv = float(orders["subtotal"].sum())
    kpi_07_refund = float(delivered["refund_amount"].sum())
    kpi_16_net_paid_aov = float(delivered["total_validated"].sum()) / kpi_04_orders
    kpi_16_net_retained_aov = kpi_05_net_rev / kpi_04_orders

    # Cohort / LTV (KPI-12..15)
    delivered["order_dt"] = pd.to_datetime(delivered["order_date"])
    delivered = delivered.sort_values(["customer_id", "order_dt", "order_id"])
    first_deliv = delivered.groupby("customer_id", as_index=False).first()[
        ["customer_id", "order_id", "order_dt", "order_date", "session_id", "net_revenue_validated", "refund_amount", "subtotal", "discount"]
    ].rename(columns={
        "order_id": "first_order_id",
        "order_dt": "T0",
        "order_date": "T0_date",
        "session_id": "first_session_id",
        "net_revenue_validated": "first_net_rev",
        "refund_amount": "first_refund",
    })
    kpi_12_new_customers = len(first_deliv)
    cust_order_counts = delivered.groupby("customer_id")["order_id"].count()
    kpi_13_returning_customers = int((cust_order_counts >= 2).sum())

    deliv_with_t0 = delivered.merge(first_deliv[["customer_id", "T0", "T0_date"]], on="customer_id", how="left")
    deliv_with_t0["days_from_t0"] = (deliv_with_t0["order_dt"] - deliv_with_t0["T0"]).dt.days
    within_180 = deliv_with_t0[(deliv_with_t0["days_from_t0"] >= 0) & (deliv_with_t0["days_from_t0"] <= 180)]
    cust_180 = within_180.groupby("customer_id", as_index=False).agg(
        orders_180=("order_id", "count"),
        net_rev_180=("net_revenue_validated", "sum"),
        gross_rev_180=("total_validated", "sum"),
    )
    first_deliv = first_deliv.merge(cust_180, on="customer_id", how="left")
    first_deliv = first_deliv.merge(cal, left_on="T0_date", right_on="date", how="left")
    first_deliv["is_supersale_cohort"] = (first_deliv["internal_supersale_campaign_flag"] == 1) | (first_deliv["double_day_flag"] == 1)

    elig_180 = first_deliv[first_deliv["T0"] <= pd.Timestamp("2025-07-04")].copy()
    cens_180 = first_deliv[first_deliv["T0"] > pd.Timestamp("2025-07-04")].copy()
    elig_240 = first_deliv[first_deliv["T0"] <= pd.Timestamp("2025-05-05")].copy()
    cens_240 = first_deliv[first_deliv["T0"] > pd.Timestamp("2025-05-05")].copy()

    rpr_180 = float((elig_180["orders_180"] >= 2).mean() * 100.0)
    ltv_180 = float(elig_180["net_rev_180"].mean())
    ltv_240_proxy = float(elig_240["net_rev_180"].mean())

    # Super sale vs Normal day cohort comparison (180d & 240d proxy)
    ss_180 = elig_180[elig_180["is_supersale_cohort"]]
    nm_180 = elig_180[~elig_180["is_supersale_cohort"]]
    ss_240 = elig_240[elig_240["is_supersale_cohort"]]
    nm_240 = elig_240[~elig_240["is_supersale_cohort"]]

    # Freeship bunching around 299,000 VND (KPI-16 / ST-06)
    fs_vals = orders["freeship_eligible_value"]
    bin_below = int(((fs_vals >= 279000) & (fs_vals < 299000)).sum())
    bin_above = int(((fs_vals >= 299000) & (fs_vals < 319000)).sum())

    # Multi-Touch Attribution (KPI-19) - 30d standard + 7d/14d sensitivity
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Running Multi-Touch Attribution (30d/14d/7d)...")
    # Map order -> is_new_customer
    first_order_set = set(first_deliv["first_order_id"])
    delivered["customer_segment"] = np.where(delivered["order_id"].isin(first_order_set), "New", "Returning")

    # Parse session timestamp cleanly
    sessions["sess_ts"] = pd.to_datetime(sessions["session_start_ts_std"])
    delivered["ord_ts"] = pd.to_datetime(delivered["order_ts"])

    # Join order's own session to get exact session timestamp & channel as anchor
    sess_lookup = sessions[["session_id", "visitor_id", "customer_id", "sess_ts", "traffic_channel_normalized"]].copy()
    deliv_anchor = delivered[["order_id", "session_id", "customer_id", "ord_ts", "net_revenue_validated", "customer_segment"]].merge(
        sess_lookup.rename(columns={
            "visitor_id": "ord_visitor_id",
            "customer_id": "sess_customer_id",
            "sess_ts": "ord_sess_ts",
            "traffic_channel_normalized": "ord_channel",
        }),
        on="session_id",
        how="left",
    )

    # Stitching key: use visitor_id (always non-null, 0 conflicts with customer_id per B2.4)
    # Build visitor -> sorted (sess_ts, channel) arrays for fast binary-search lookback!
    sessions_sorted = sessions.sort_values(["visitor_id", "sess_ts", "session_id"])
    vis_groups = {}
    vis_ids = sessions_sorted["visitor_id"].to_numpy()
    vis_ts = sessions_sorted["sess_ts"].values.astype("datetime64[s]").astype(np.int64)
    vis_ch = sessions_sorted["traffic_channel_normalized"].to_numpy()

    # Fast grouping via numpy unique boundaries
    _, idx_starts, counts = np.unique(vis_ids, return_index=True, return_counts=True)
    # Since sessions_sorted is sorted by visitor_id, we can use np.flatnonzero
    change_idx = np.flatnonzero(vis_ids[1:] != vis_ids[:-1]) + 1
    starts = np.concatenate(([0], change_idx))
    ends = np.concatenate((change_idx, [len(vis_ids)]))
    for s, e in zip(starts, ends):
        vis_groups[vis_ids[s]] = (vis_ts[s:e], vis_ch[s:e])

    def run_attribution(lookback_days: int):
        lb_sec = lookback_days * 86400
        rows = []
        ord_v = deliv_anchor["ord_visitor_id"].to_numpy()
        ord_t = deliv_anchor["ord_sess_ts"].values.astype("datetime64[s]").astype(np.int64)
        ord_rev = deliv_anchor["net_revenue_validated"].to_numpy()
        ord_seg = deliv_anchor["customer_segment"].to_numpy()
        ord_ch_fb = deliv_anchor["ord_channel"].to_numpy()

        for v, t_end, rev, seg, ch_fb in zip(ord_v, ord_t, ord_rev, ord_seg, ord_ch_fb):
            ts_arr, ch_arr = vis_groups.get(v, (None, None))
            if ts_arr is None:
                touch_chs = [ch_fb]
            else:
                t_start = t_end - lb_sec
                lo = int(np.searchsorted(ts_arr, t_start, side="left"))
                hi = int(np.searchsorted(ts_arr, t_end, side="right"))
                touch_chs = ch_arr[lo:hi]
                if len(touch_chs) == 0:
                    touch_chs = [ch_fb]

            n = len(touch_chs)
            # Last-click
            rows.append((seg, "Last-click", touch_chs[-1], rev, 1.0))
            # Linear
            w_lin = 1.0 / n
            for c in touch_chs:
                rows.append((seg, "Linear", c, rev * w_lin, w_lin))
            # Position-based (40-20-40)
            if n == 1:
                rows.append((seg, "Position-based", touch_chs[0], rev, 1.0))
            elif n == 2:
                rows.append((seg, "Position-based", touch_chs[0], rev * 0.5, 0.5))
                rows.append((seg, "Position-based", touch_chs[1], rev * 0.5, 0.5))
            else:
                w_mid = 0.20 / (n - 2)
                for idx_c, c in enumerate(touch_chs):
                    w = 0.40 if (idx_c == 0 or idx_c == n - 1) else w_mid
                    rows.append((seg, "Position-based", c, rev * w, w))

        df_attr = pd.DataFrame(rows, columns=["segment", "model", "channel", "attributed_net_rev", "attributed_orders"])
        agg = df_attr.groupby(["model", "segment", "channel"], as_index=False).sum()
        agg["lookback_days"] = lookback_days
        return agg

    attr_30 = run_attribution(30)
    attr_14 = run_attribution(14)
    attr_7 = run_attribution(7)
    attr_all = pd.concat([attr_30, attr_14, attr_7], ignore_index=True)
    attr_all.to_csv(OUT_DIR / "BG4_attribution_results.csv", index=False, encoding="utf-8-sig")

    # Ad Spend & Sensitivity (KPI-09, KPI-10, KPI-11)
    # Map campaigns.channel to sessions traffic_channel_normalized
    # Check unique campaigns.channel values
    camp_spend = spend.merge(campaigns[["campaign_id", "channel", "objective"]], on="campaign_id", how="left")
    # Map channel names to normalized session channel
    ch_map = {
        "Facebook": "facebook",
        "Google": "google_brand",  # Let's check exact mapping by campaign_id -> sessions!
    }
    # Better: map each campaign_id directly to its observed traffic_channel_normalized in sessions!
    sess_camp_ch = (
        sessions[sessions["campaign_id"].notna()]
        .groupby(["campaign_id", "traffic_channel_normalized"], as_index=False)
        .size()
        .sort_values("size", ascending=False)
        .drop_duplicates("campaign_id")
    )
    camp_spend = camp_spend.merge(sess_camp_ch[["campaign_id", "traffic_channel_normalized"]], on="campaign_id", how="left")

    # Sensitivity: campaign-level mean CPC on non-null days
    non_null_sp = camp_spend[camp_spend["spend_vnd"].notna() & (camp_spend["clicks"] > 0)].copy()
    camp_cpc = non_null_sp.groupby("campaign_id", as_index=False).apply(
        lambda g: pd.Series({"mean_cpc": g["spend_vnd"].sum() / g["clicks"].sum()}),
        include_groups=False,
    )
    camp_spend = camp_spend.merge(camp_cpc, on="campaign_id", how="left")
    camp_spend["spend_imputed_sens"] = np.where(
        camp_spend["spend_vnd"].isna(),
        camp_spend["clicks"] * camp_spend["mean_cpc"],
        camp_spend["spend_vnd"],
    )

    spend_by_ch = camp_spend.groupby("traffic_channel_normalized", as_index=False).agg(
        spend_official_vnd=("spend_vnd", "sum"),
        spend_sensitivity_vnd=("spend_imputed_sens", "sum"),
        null_spend_days=("spend_vnd", lambda s: int(s.isna().sum())),
        null_clicks=("clicks", lambda s: int(s[camp_spend.loc[s.index, "spend_vnd"].isna()].sum())),
        null_impressions=("impressions", lambda s: int(s[camp_spend.loc[s.index, "spend_vnd"].isna()].sum())),
        total_days=("date", "count"),
        total_clicks=("clicks", "sum"),
    )

    # Combine 30d attribution (All segments) with spend_by_ch for ROAS & CPA
    attr_30_tot = attr_30.groupby(["model", "channel"], as_index=False)[["attributed_net_rev", "attributed_orders"]].sum()
    attr_30_new = attr_30[attr_30["segment"] == "New"].groupby(["model", "channel"], as_index=False)[["attributed_net_rev", "attributed_orders"]].sum().rename(
        columns={"attributed_net_rev": "new_cust_net_rev", "attributed_orders": "new_cust_orders"}
    )
    roas_df = attr_30_tot.merge(attr_30_new, on=["model", "channel"], how="left").merge(
        spend_by_ch, left_on="channel", right_on="traffic_channel_normalized", how="left"
    )
    roas_df["roas_official"] = np.where(
        roas_df["spend_official_vnd"] > 0, roas_df["attributed_net_rev"] / roas_df["spend_official_vnd"], np.nan
    )
    roas_df["roas_sensitivity"] = np.where(
        roas_df["spend_sensitivity_vnd"] > 0, roas_df["attributed_net_rev"] / roas_df["spend_sensitivity_vnd"], np.nan
    )
    roas_df["cpa_official"] = np.where(
        (roas_df["spend_official_vnd"] > 0) & (roas_df["attributed_orders"] > 0),
        roas_df["spend_official_vnd"] / roas_df["attributed_orders"],
        np.nan,
    )
    roas_df["new_cac_official"] = np.where(
        (roas_df["spend_official_vnd"] > 0) & (roas_df["new_cust_orders"] > 0),
        roas_df["spend_official_vnd"] / roas_df["new_cust_orders"],
        np.nan,
    )
    roas_df.to_csv(OUT_DIR / "BG4_channel_roas_cpa_30d.csv", index=False, encoding="utf-8-sig")

    # Charts
    # 1) Channel Attributed Net Revenue across 3 models
    piv = attr_30_tot.pivot(index="channel", columns="model", values="attributed_net_rev").fillna(0) / 1e9
    piv = piv.sort_values("Last-click", ascending=True)
    ax = piv[["Last-click", "Linear", "Position-based"]].plot(kind="barh", figsize=(10, 6), color=["#1f77b4", "#ff7f0e", "#2ca02c"])
    ax.set_title("Attributed Net Revenue by Channel & Model (30d Lookback, Billion VND)", fontsize=12)
    ax.set_xlabel("Attributed Net Revenue (Billion VND)")
    ax.set_ylabel("Traffic Channel")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg4_attr_channel_comparison.png", dpi=150)
    plt.close()

    # 2) New vs Returning share in Last-click
    lc_seg = attr_30[attr_30["model"] == "Last-click"].pivot(index="channel", columns="segment", values="attributed_net_rev").fillna(0) / 1e9
    lc_seg["Total"] = lc_seg.sum(axis=1)
    lc_seg = lc_seg.sort_values("Total", ascending=True).drop(columns=["Total"])
    ax = lc_seg[["New", "Returning"]].plot(kind="barh", stacked=True, figsize=(10, 6), color=["#4c72b0", "#dd8452"])
    ax.set_title("Last-Click Net Revenue: New vs. Returning Customers (Billion VND)", fontsize=12)
    ax.set_xlabel("Net Revenue (Billion VND)")
    ax.set_ylabel("Traffic Channel")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg4_attr_new_vs_returning.png", dpi=150)
    plt.close()

    summary = {
        "kpis": {
            "KPI-01_sessions": int(kpi_01_sessions),
            "KPI-02_unique_visitors": int(kpi_02_visitors),
            "KPI-03_session_cvr_pct": round(kpi_03_session_cvr, 4),
            "KPI-04_delivered_orders": int(kpi_04_orders),
            "cancelled_orders_2024_2025": int(len(cancelled)),
            "excluded_2026_orders": int(len(excluded_2026)),
            "KPI-05_net_revenue_vnd": float(kpi_05_net_rev),
            "KPI-06_gross_delivered_revenue_vnd": float(kpi_06_gross_deliv_rev),
            "KPI-06_gross_booked_gmv_vnd": float(kpi_06_gross_booked_gmv),
            "KPI-07_refund_delivered_vnd": float(kpi_07_refund),
            "KPI-09_spend_official_vnd": float(spend["spend_vnd"].sum()),
            "KPI-09_spend_sensitivity_vnd": float(camp_spend["spend_imputed_sens"].sum()),
            "KPI-09_null_rows": int(spend["spend_vnd"].isna().sum()),
            "KPI-12_new_customers": int(kpi_12_new_customers),
            "KPI-13_returning_customers": int(kpi_13_returning_customers),
            "KPI-14_rpr_180d_pct": round(rpr_180, 4),
            "KPI-14_eligible_180d": int(len(elig_180)),
            "KPI-14_censored_180d": int(len(cens_180)),
            "KPI-15_ltv_180d_vnd": round(ltv_180, 2),
            "KPI-15_ltv_240d_proxy_vnd": round(ltv_240_proxy, 2),
            "KPI-15_eligible_240d_proxy": int(len(elig_240)),
            "KPI-15_censored_240d_proxy": int(len(cens_240)),
            "KPI-16_net_paid_aov_vnd": round(kpi_16_net_paid_aov, 2),
            "KPI-16_net_retained_aov_vnd": round(kpi_16_net_retained_aov, 2),
            "freeship_bin_279k_299k": bin_below,
            "freeship_bin_299k_319k": bin_above,
            "supersale_rpr_180d_pct": round(float((ss_180["orders_180"] >= 2).mean() * 100.0), 4),
            "normal_rpr_180d_pct": round(float((nm_180["orders_180"] >= 2).mean() * 100.0), 4),
            "supersale_ltv_180d_vnd": round(float(ss_180["net_rev_180"].mean()), 2),
            "normal_ltv_180d_vnd": round(float(nm_180["net_rev_180"].mean()), 2),
            "supersale_ltv_240d_proxy_vnd": round(float(ss_240["net_rev_180"].mean()), 2),
            "normal_ltv_240d_proxy_vnd": round(float(nm_240["net_rev_180"].mean()), 2),
        },
        "elapsed_sec": round((datetime.now() - t0).total_seconds(), 2),
    }
    (OUT_DIR / "bg4_01_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
