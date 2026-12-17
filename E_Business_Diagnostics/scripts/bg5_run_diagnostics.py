import json
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"
BG4_DIR = BASE / "D_Advanced_Analytics"
E_DIR = BASE / "E_Business_Diagnostics"
STAT_DIR = E_DIR / "statistical_tests"
CHART_DIR = E_DIR / "charts"

STAT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)


def two_prop_z(c1, n1, c2, n2):
    p1 = c1 / n1
    p2 = c2 / n2
    p_pool = (c1 + c2) / (n1 + n2)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se if se > 0 else 0.0
    pval = float(2 * (1 - stats.norm.cdf(abs(z))))
    # Cohen's h
    h = float(2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2)))
    se_diff = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    diff = p1 - p2
    ci_lo = (diff - 1.96 * se_diff) * 100
    ci_hi = (diff + 1.96 * se_diff) * 100
    return {
        "p1_pct": round(p1 * 100, 4),
        "p2_pct": round(p2 * 100, 4),
        "diff_pp": round(diff * 100, 4),
        "ci95_pp": [round(ci_lo, 4), round(ci_hi, 4)],
        "z": round(float(z), 4),
        "p_value": pval,
        "cohens_h": round(h, 4),
    }


def wilson_ci(k, n, z=1.96):
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denom
    return round((center - half) * 100, 2), round((center + half) * 100, 2)


def logrank_test(t1, e1, t2, e2):
    # Standard Mantel-Haenszel log-rank test (exact numpy)
    times = np.unique(np.concatenate([t1[e1 == 1], t2[e2 == 1]]))
    O1, E1, V = 0.0, 0.0, 0.0
    for t in times:
        n1 = int(np.sum(t1 >= t))
        n2 = int(np.sum(t2 >= t))
        n = n1 + n2
        if n <= 1:
            continue
        d1 = int(np.sum((t1 == t) & (e1 == 1)))
        d2 = int(np.sum((t2 == t) & (e2 == 1)))
        d = d1 + d2
        if d == 0:
            continue
        e1_t = n1 * d / n
        v_t = (n1 * n2 * d * (n - d)) / (n**2 * (n - 1))
        O1 += d1
        E1 += e1_t
        V += v_t
    chi2 = ((O1 - E1) ** 2) / V if V > 0 else 0.0
    pval = float(1 - stats.chi2.cdf(chi2, df=1))
    return round(float(chi2), 4), pval


def main():
    t0 = datetime.now()
    print(f"[{t0.strftime('%H:%M:%S')}] Loading Phase 3 Parquet & BG4 APPROVED summaries...")

    # Load BG4 approved summaries
    bg4_01 = json.loads((BG4_DIR / "attribution" / "bg4_01_summary.json").read_text(encoding="utf-8"))
    bg4_02 = json.loads((BG4_DIR / "kol_koc" / "bg4_02_summary.json").read_text(encoding="utf-8"))
    bg4_03 = json.loads((BG4_DIR / "funnel" / "bg4_03_summary.json").read_text(encoding="utf-8"))
    bg4_04 = json.loads((BG4_DIR / "return_classification" / "bg4_04_summary.json").read_text(encoding="utf-8"))
    roas_30d = pd.read_csv(BG4_DIR / "attribution" / "BG4_channel_roas_cpa_30d.csv")
    ret_full = pd.read_csv(BG4_DIR / "return_classification" / "BG4_returns_classified_full.csv")

    # Load minimal columns from Phase 3 (CR-07 query-layer filter)
    sessions = pq.read_table(
        P3_DIR / "sessions.parquet",
        columns=["session_id", "session_date", "device", "site_version", "traffic_channel_normalized"],
    ).to_pandas()
    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=["order_id", "session_id", "customer_id", "order_date", "subtotal", "discount",
                 "shipping_fee", "total_validated", "freeship_eligible_value", "order_status"],
    ).to_pandas()
    returns = pq.read_table(
        P3_DIR / "returns.parquet",
        columns=["return_id", "order_id", "sku", "size_normalized", "return_date", "refund_amount"],
    ).to_pandas()
    customers = pq.read_table(
        P3_DIR / "customers.parquet",
        columns=["customer_id", "city", "gender"],
    ).to_pandas()
    products = pq.read_table(
        P3_DIR / "products.parquet",
        columns=["sku", "category", "product_name", "price", "size_chart_version"],
    ).to_pandas()
    oi_preagg = pq.read_table(P3_DIR / "order_items_preagg_by_sku_size.parquet").to_pandas()
    spend = pq.read_table(P3_DIR / "ad_daily_spend.parquet", columns=["date", "campaign_id", "spend_vnd"]).to_pandas()
    campaigns = pq.read_table(P3_DIR / "campaigns.parquet", columns=["campaign_id", "channel", "objective"]).to_pandas()
    cal = pq.read_table(
        P3_DIR / "vn_calendar_2024_2025.parquet",
        columns=["date", "year", "month", "year_month", "quarter", "double_day_flag", "internal_supersale_campaign_flag"],
    ).to_pandas()

    orders = orders_all[(orders_all["order_date"] >= "2024-01-01") & (orders_all["order_date"] <= "2025-12-31")].copy()
    ret_ord = returns.groupby("order_id", as_index=False)["refund_amount"].sum()
    orders = orders.merge(ret_ord, on="order_id", how="left")
    orders["refund_amount"] = orders["refund_amount"].fillna(0.0)
    orders["net_rev"] = orders["total_validated"] - orders["refund_amount"]
    deliv = orders[orders["order_status"] == "Đã giao"].copy()
    deliv["order_dt"] = pd.to_datetime(deliv["order_date"])
    deliv = deliv.sort_values(["customer_id", "order_dt", "order_id"])

    # New vs Returning flag per delivered order
    first_ord_ids = set(deliv.groupby("customer_id", as_index=False).first()["order_id"])
    deliv["cust_type"] = np.where(deliv["order_id"].isin(first_ord_ids), "New", "Returning")
    deliv = deliv.merge(cal, left_on="order_date", right_on="date", how="left")
    deliv["is_supersale"] = (deliv["internal_supersale_campaign_flag"] == 1) | (deliv["double_day_flag"] == 1)
    deliv = deliv.merge(customers, on="customer_id", how="left")

    sessions = sessions.merge(cal[["date", "year", "year_month", "double_day_flag", "internal_supersale_campaign_flag"]], left_on="session_date", right_on="date", how="left")
    sessions["is_supersale"] = (sessions["internal_supersale_campaign_flag"] == 1) | (sessions["double_day_flag"] == 1)
    deliv_sess_set = set(deliv["session_id"])
    sessions["has_deliv_order"] = sessions["session_id"].isin(deliv_sess_set)

    # ========================
    # Q1: Business Performance
    # ========================
    # 2024 vs 2025
    s_yr = sessions.groupby("year", as_index=False).agg(sessions=("session_id", "count"), deliv_sess=("has_deliv_order", "sum"))
    o_yr = deliv.groupby("year", as_index=False).agg(orders=("order_id", "count"), net_rev=("net_rev", "sum"), gross_rev=("subtotal", "sum"), refund=("refund_amount", "sum"))
    sp_yr = spend.merge(cal[["date", "year"]], on="date", how="left").groupby("year", as_index=False)["spend_vnd"].sum()
    q1_yr = s_yr.merge(o_yr, on="year").merge(sp_yr, on="year")
    q1_yr["cvr_pct"] = (q1_yr["deliv_sess"] / q1_yr["sessions"] * 100).round(4)
    q1_yr.to_csv(STAT_DIR / "bg5_q1_yearly_summary.csv", index=False, encoding="utf-8-sig")

    # Monthly trend for chart
    m_ord = deliv.groupby("year_month", as_index=False).agg(orders=("order_id", "count"), net_rev=("net_rev", "sum"))
    m_ses = sessions.groupby("year_month", as_index=False).agg(sessions=("session_id", "count"), deliv_sess=("has_deliv_order", "sum"))
    m_sp = spend.merge(cal[["date", "year_month"]], on="date", how="left").groupby("year_month", as_index=False)["spend_vnd"].sum()
    q1_mon = m_ses.merge(m_ord, on="year_month").merge(m_sp, on="year_month", how="left").fillna(0)
    q1_mon["cvr_pct"] = (q1_mon["deliv_sess"] / q1_mon["sessions"] * 100).round(3)
    q1_mon.to_csv(STAT_DIR / "bg5_q1_monthly_trend.csv", index=False, encoding="utf-8-sig")

    # Regional (city) & New vs Returning
    q1_city = deliv.groupby("city", as_index=False).agg(
        orders=("order_id", "count"),
        customers=("customer_id", "nunique"),
        net_rev=("net_rev", "sum"),
        aov=("total_validated", "mean"),
    ).sort_values("net_rev", ascending=False)
    q1_city["rev_share_pct"] = (q1_city["net_rev"] / q1_city["net_rev"].sum() * 100).round(2)
    q1_city.to_csv(STAT_DIR / "bg5_q1_city_summary.csv", index=False, encoding="utf-8-sig")

    q1_cust_type = deliv.groupby("cust_type", as_index=False).agg(
        orders=("order_id", "count"),
        net_rev=("net_rev", "sum"),
        aov=("total_validated", "mean"),
    )
    q1_cust_type["rev_share_pct"] = (q1_cust_type["net_rev"] / q1_cust_type["net_rev"].sum() * 100).round(2)

    # Q1 Statistical Tests: H0a (2024 vs 2025), H0b (Super Sale vs Normal), H0c (Mobile vs Desktop)
    r24 = q1_yr[q1_yr["year"] == 2024].iloc[0]
    r25 = q1_yr[q1_yr["year"] == 2025].iloc[0]
    test_q1_h0a_cvr = two_prop_z(int(r25["deliv_sess"]), int(r25["sessions"]), int(r24["deliv_sess"]), int(r24["sessions"]))

    daily_rev = deliv.groupby(["order_date", "year", "is_supersale"], as_index=False).agg(net_rev=("net_rev", "sum"), orders=("order_id", "count"))
    u_yr, p_yr_rev = stats.mannwhitneyu(daily_rev[daily_rev["year"] == 2025]["net_rev"], daily_rev[daily_rev["year"] == 2024]["net_rev"], alternative="two-sided")

    s_ss = sessions[sessions["is_supersale"]]
    s_nm = sessions[~sessions["is_supersale"]]
    test_q1_h0b_cvr = two_prop_z(int(s_ss["has_deliv_order"].sum()), len(s_ss), int(s_nm["has_deliv_order"].sum()), len(s_nm))
    ss_d_rev = daily_rev[daily_rev["is_supersale"]]["net_rev"]
    nm_d_rev = daily_rev[~daily_rev["is_supersale"]]["net_rev"]
    u_ss, p_ss_rev = stats.mannwhitneyu(ss_d_rev, nm_d_rev, alternative="two-sided")

    s_mob = sessions[sessions["device"] == "Mobile"]
    s_dsk = sessions[sessions["device"] == "Desktop"]
    test_q1_h0c_cvr = two_prop_z(int(s_mob["has_deliv_order"].sum()), len(s_mob), int(s_dsk["has_deliv_order"].sum()), len(s_dsk))

    # Chart Q1 Monthly Trend
    fig, ax1 = plt.subplots(figsize=(11, 4.5))
    x = np.arange(len(q1_mon))
    ax1.bar(x, q1_mon["net_rev"] / 1e9, color="#4c72b0", alpha=0.85, label="Net Revenue (Billion VND)")
    ax1.set_ylabel("Net Revenue (Billion VND)", color="#4c72b0")
    ax2 = ax1.twinx()
    ax2.plot(x, q1_mon["cvr_pct"], color="#dd8452", marker="o", linewidth=2, label="Session CVR (%)")
    ax2.set_ylabel("Session CVR (%)", color="#dd8452")
    ax1.set_xticks(x[::2])
    ax1.set_xticklabels(q1_mon["year_month"].iloc[::2], rotation=45, ha="right")
    plt.title("Coolmate Monthly Net Revenue & Session CVR (2024-2025)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg5_q1_monthly_trend.png", dpi=150)
    plt.close()

    # ========================
    # Q2 / ST-01: Chi-square Returning share Brand+Retarg vs Prospecting
    # ========================
    lc = roas_30d[roas_30d["model"] == "Last-click"].copy()
    br_ret = lc[lc["channel"].isin(["Google – từ khóa thương hiệu", "Tiếp thị lại"])]
    prosp = lc[lc["channel"].isin(["Google – từ khóa chung", "Facebook Ads", "TikTok Ads"])]
    br_new = int(round(br_ret["new_cust_orders"].sum()))
    br_old = int(round(br_ret["attributed_orders"].sum() - br_new))
    pr_new = int(round(prosp["new_cust_orders"].sum()))
    pr_old = int(round(prosp["attributed_orders"].sum() - pr_new))
    cont_st01 = np.array([[br_old, br_new], [pr_old, pr_new]])
    chi2_st01, p_st01, _, _ = stats.chi2_contingency(cont_st01)
    cramers_v_st01 = float(np.sqrt(chi2_st01 / cont_st01.sum()))

    # ========================
    # Q5 / ST-03: Cochran-Mantel-Haenszel (CMH) stratified by traffic_channel_normalized
    # ========================
    m31_32 = sessions[sessions["site_version"].isin(["mobile-3.1", "mobile-3.2"])].copy()
    num_cmh, den_cmh = 0.0, 0.0
    for ch, g in m31_32.groupby("traffic_channel_normalized"):
        a = int(((g["site_version"] == "mobile-3.2") & g["has_deliv_order"]).sum())
        b = int(((g["site_version"] == "mobile-3.2") & (~g["has_deliv_order"])).sum())
        c = int(((g["site_version"] == "mobile-3.1") & g["has_deliv_order"]).sum())
        d = int(((g["site_version"] == "mobile-3.1") & (~g["has_deliv_order"])).sum())
        n = a + b + c + d
        if n > 1 and (a + b) > 0 and (c + d) > 0:
            num_cmh += a - (a + b) * (a + c) / n
            den_cmh += (a + b) * (c + d) * (a + c) * (b + d) / (n**2 * (n - 1))
    cmh_chi2 = (abs(num_cmh) - 0.5) ** 2 / den_cmh if den_cmh > 0 else 0.0
    cmh_pval = float(1 - stats.chi2.cdf(cmh_chi2, df=1))

    # ========================
    # Q6 / ST-04: Category & Size Return Record Rate Proxy (CR-05 Pre-Agg) + Proportion Test
    # ========================
    deliv_ids = set(deliv["order_id"])
    oi_deliv = oi_preagg[oi_preagg["order_id"].isin(deliv_ids)].merge(products[["sku", "category", "size_chart_version"]], on="sku", how="left")
    ret_in_scope = ret_full[ret_full["order_id"].isin(deliv_ids)].merge(products[["sku", "category"]], on="sku", how="left")

    cat_oi = oi_deliv.groupby("category", as_index=False)["oi_line_rows"].sum()
    cat_ret = ret_in_scope.groupby("category", as_index=False).agg(
        return_records=("return_id", "count"),
        size_returns=("predicted_label", lambda s: int(s.isin(["L1_SIZE_SMALL", "L2_SIZE_LARGE"]).sum())),
        refund_vnd=("refund_amount", "sum"),
    )
    q6_cat = cat_oi.merge(cat_ret, on="category", how="left").fillna(0)
    q6_cat["return_record_rate_proxy_pct"] = (q6_cat["return_records"] / q6_cat["oi_line_rows"] * 100).round(2)
    q6_cat["size_return_share_pct"] = np.where(q6_cat["return_records"] > 0, (q6_cat["size_returns"] / q6_cat["return_records"] * 100).round(2), 0.0)
    q6_cat = q6_cat.sort_values("return_record_rate_proxy_pct", ascending=False)
    q6_cat.to_csv(STAT_DIR / "bg5_q6_category_returns_proxy.csv", index=False, encoding="utf-8-sig")

    # ST-04 proportion test: L6 (865/5845) vs 50% and L1+L2 (2706/5845) vs L6 (865/5845)
    n_ret = len(ret_full)
    n_l6 = int((ret_full["predicted_label"] == "L6_CUSTOMER_REMORSE").sum())
    n_size = int(ret_full["predicted_label"].isin(["L1_SIZE_SMALL", "L2_SIZE_LARGE"]).sum())
    l6_ci = wilson_ci(n_l6, n_ret)
    size_ci = wilson_ci(n_size, n_ret)
    z_l6_vs_50 = (n_l6 / n_ret - 0.5) / np.sqrt(0.25 / n_ret)
    p_l6_vs_50 = float(stats.norm.cdf(z_l6_vs_50))  # one-sided < 50%

    # DiD Jeans v2 vs v1 z-test (Post vs Pre on v2)
    test_v2_pre_post = two_prop_z(540, 2263, 49, 3012)

    # ========================
    # Q7 / ST-05 & ST-06: Cohort RPR/LTV Tests, Kaplan-Meier Log-Rank, Freeship Bunching
    # ========================
    first_deliv = deliv.groupby("customer_id", as_index=False).first()[["customer_id", "order_dt", "is_supersale"]].rename(columns={"order_dt": "T0"})
    deliv_t0 = deliv.merge(first_deliv, on="customer_id", how="left", suffixes=("", "_first"))
    deliv_t0["days_from_t0"] = (deliv_t0["order_dt"] - deliv_t0["T0"]).dt.days

    # Time to 2nd order for Kaplan-Meier (all 37,252 customers)
    second_ord = deliv_t0[deliv_t0["days_from_t0"] > 0].groupby("customer_id", as_index=False)["days_from_t0"].min().rename(columns={"days_from_t0": "time_to_2nd"})
    km_df = first_deliv.merge(second_ord, on="customer_id", how="left")
    max_obs = (pd.Timestamp("2025-12-31") - km_df["T0"]).dt.days
    km_df["event"] = km_df["time_to_2nd"].notna().astype(int)
    km_df["duration"] = np.where(km_df["event"] == 1, km_df["time_to_2nd"], max_obs)
    km_ss = km_df[km_df["is_supersale"]]
    km_nm = km_df[~km_df["is_supersale"]]
    lr_chi2, lr_pval = logrank_test(km_ss["duration"].to_numpy(), km_ss["event"].to_numpy(), km_nm["duration"].to_numpy(), km_nm["event"].to_numpy())

    # 180d eligible RPR z-test & LTV Mann-Whitney + Bootstrap 95% CI
    within_180 = deliv_t0[(deliv_t0["days_from_t0"] >= 0) & (deliv_t0["days_from_t0"] <= 180)]
    c180 = within_180.groupby("customer_id", as_index=False).agg(orders_180=("order_id", "count"), net_rev_180=("net_rev", "sum"))
    elig_180 = first_deliv[first_deliv["T0"] <= pd.Timestamp("2025-07-04")].merge(c180, on="customer_id", how="left")
    ss180 = elig_180[elig_180["is_supersale"]]
    nm180 = elig_180[~elig_180["is_supersale"]]
    test_q7_rpr = two_prop_z(int((ss180["orders_180"] >= 2).sum()), len(ss180), int((nm180["orders_180"] >= 2).sum()), len(nm180))
    u_ltv, p_ltv = stats.mannwhitneyu(ss180["net_rev_180"], nm180["net_rev_180"], alternative="two-sided")
    # Bootstrap 95% CI for mean LTV difference (Super Sale - Normal)
    rng = np.random.default_rng(42)
    ss_v = ss180["net_rev_180"].to_numpy()
    nm_v = nm180["net_rev_180"].to_numpy()
    boot_diffs = [
        rng.choice(ss_v, len(ss_v), replace=True).mean() - rng.choice(nm_v, len(nm_v), replace=True).mean()
        for _ in range(500)
    ]
    ltv_diff_ci = [round(float(np.percentile(boot_diffs, 2.5)), 0), round(float(np.percentile(boot_diffs, 97.5)), 0)]

    # ST-06 Freeship Bunching around 299,000 VND (non-causal)
    fs = orders["freeship_eligible_value"]
    b_below_20k = int(((fs >= 279000) & (fs < 299000)).sum())
    b_above_20k = int(((fs >= 299000) & (fs < 319000)).sum())
    binom_p_fs = float(stats.binomtest(b_above_20k, b_below_20k + b_above_20k, 0.5, alternative="greater").pvalue)
    excess_mass_ratio = round(b_above_20k / b_below_20k, 4) if b_below_20k > 0 else 0.0

    # Return rate just below vs just above 299k
    deliv_below = deliv[(deliv["freeship_eligible_value"] >= 250000) & (deliv["freeship_eligible_value"] < 299000)]
    deliv_above = deliv[(deliv["freeship_eligible_value"] >= 299000) & (deliv["freeship_eligible_value"] < 350000)]
    rr_below = float((deliv_below["refund_amount"] > 0).mean() * 100)
    rr_above = float((deliv_above["refund_amount"] > 0).mean() * 100)

    # Chart Q7 Freeship Bunching
    bins = np.arange(159000, 459001, 20000)
    plt.figure(figsize=(10, 4.5))
    plt.hist(fs[(fs >= 159000) & (fs <= 459000)] / 1000, bins=bins / 1000, color="#4c72b0", edgecolor="white")
    plt.axvline(299, color="red", linestyle="--", linewidth=1.8, label="Freeship Threshold (299k VND)")
    plt.title("Distribution of Freeship-Eligible Order Value (subtotal - discount) Around 299k VND")
    plt.xlabel("subtotal - discount (Thousand VND)")
    plt.ylabel("Order Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg5_q7_freeship_bunching.png", dpi=150)
    plt.close()

    # ========================
    # Q8: Conditional Budget Reallocation Simulation (Concave Diminishing Returns + Monte Carlo)
    # ========================
    # Calibrate on Position-based Net Revenue & Official Spend for the 6 paid channels (annualized = total / 2 years -> quarterly = total / 8)
    pos = roas_30d[(roas_30d["model"] == "Position-based") & (roas_30d["spend_official_vnd"] > 0)].copy()
    # For KOL/KOC, use quasi-experimental 16-clean-campaign iROAS proxy = 1795.37M / (16/22 * 692.7M) = ~3.56x (with wide uncertainty!)
    # Check daily spend CV (identifiability)
    sess_camp_ch = pq.read_table(P3_DIR / "sessions.parquet", columns=["campaign_id", "traffic_channel_normalized"]).to_pandas()
    sess_camp_ch = sess_camp_ch[sess_camp_ch["campaign_id"].notna()].groupby(["campaign_id", "traffic_channel_normalized"]).size().reset_index(name="n").sort_values("n", ascending=False).drop_duplicates("campaign_id")
    sp_ch = spend.merge(sess_camp_ch[["campaign_id", "traffic_channel_normalized"]], on="campaign_id", how="left")
    sp_daily_cv = sp_ch.groupby("traffic_channel_normalized")["spend_vnd"].agg(lambda s: round(float(s.std() / s.mean()), 3) if s.mean() > 0 else 0.0).to_dict()

    # Quarterly baseline spend (total 2-year official spend / 8)
    q_base = {}
    q_rev_base = {}
    for _, r in pos.iterrows():
        ch = r["channel"]
        q_base[ch] = float(r["spend_official_vnd"]) / 8.0
        if ch == "KOL/KOC":
            # Use conservative midpoint between tagged (0.64x) and clean quasi-exp (~3.56x) -> ~2.50x with high uncertainty
            q_rev_base[ch] = q_base[ch] * 2.50
        else:
            q_rev_base[ch] = float(r["attributed_net_rev"]) / 8.0

    # Concavity elasticities gamma (mean, sd) reflecting saturation: Brand & Retargeting more saturated (0.45), Generic/KOL/FB/TikTok (0.65-0.75)
    gamma_spec = {
        "Google – từ khóa thương hiệu": (0.45, 0.10),
        "Tiếp thị lại": (0.50, 0.10),
        "Google – từ khóa chung": (0.72, 0.08),
        "Facebook Ads": (0.68, 0.08),
        "TikTok Ads": (0.70, 0.08),
        "KOL/KOC": (0.65, 0.15),
    }

    # Scenarios (budget-neutral quarterly reallocation):
    # S0: Status Quo
    # S1: Balanced Growth (-20% Brand, -20% Retargeting -> +Google Generic 40%, +KOL/KOC 35%, +TikTok/FB 25%)
    # S2: Acquisition & Discovery Push (-25% Brand, -25% Retargeting -> +Google Generic 45%, +KOL/KOC 35%, +Facebook 10%, +TikTok 10%)
    # S3: Counter-test ST-01 (+100% Brand & +100% Retargeting funded by cutting FB/TikTok/KOL)
    cut_s1 = 0.20 * q_base["Google – từ khóa thương hiệu"] + 0.20 * q_base["Tiếp thị lại"]
    cut_s2 = 0.25 * q_base["Google – từ khóa thương hiệu"] + 0.25 * q_base["Tiếp thị lại"]
    add_s3 = q_base["Google – từ khóa thương hiệu"] + q_base["Tiếp thị lại"]

    scenarios = {
        "S0_Status_Quo": {ch: q_base[ch] for ch in q_base},
        "S1_Balanced_Reallocation": {
            "Google – từ khóa thương hiệu": q_base["Google – từ khóa thương hiệu"] * 0.80,
            "Tiếp thị lại": q_base["Tiếp thị lại"] * 0.80,
            "Google – từ khóa chung": q_base["Google – từ khóa chung"] + cut_s1 * 0.40,
            "KOL/KOC": q_base["KOL/KOC"] + cut_s1 * 0.35,
            "Facebook Ads": q_base["Facebook Ads"] + cut_s1 * 0.125,
            "TikTok Ads": q_base["TikTok Ads"] + cut_s1 * 0.125,
        },
        "S2_Acquisition_Push": {
            "Google – từ khóa thương hiệu": q_base["Google – từ khóa thương hiệu"] * 0.75,
            "Tiếp thị lại": q_base["Tiếp thị lại"] * 0.75,
            "Google – từ khóa chung": q_base["Google – từ khóa chung"] + cut_s2 * 0.45,
            "KOL/KOC": q_base["KOL/KOC"] + cut_s2 * 0.35,
            "Facebook Ads": q_base["Facebook Ads"] + cut_s2 * 0.10,
            "TikTok Ads": q_base["TikTok Ads"] + cut_s2 * 0.10,
        },
        "S3_Countertest_ST01_Double_Brand_Retarg": {
            "Google – từ khóa thương hiệu": q_base["Google – từ khóa thương hiệu"] * 2.0,
            "Tiếp thị lại": q_base["Tiếp thị lại"] * 2.0,
            "Google – từ khóa chung": q_base["Google – từ khóa chung"],
            "KOL/KOC": max(0.0, q_base["KOL/KOC"] - add_s3 * 0.25),
            "Facebook Ads": max(0.0, q_base["Facebook Ads"] - add_s3 * 0.50),
            "TikTok Ads": max(0.0, q_base["TikTok Ads"] - add_s3 * 0.25),
        },
    }

    sim_rows = []
    N_MC = 2000
    base_tot_rev = sum(q_rev_base.values())
    for sname, s_alloc in scenarios.items():
        deltas = []
        for _ in range(N_MC):
            tot_r = 0.0
            for ch, s_new in s_alloc.items():
                g_mean, g_sd = gamma_spec[ch]
                gamma = float(np.clip(rng.normal(g_mean, g_sd), 0.20, 0.95))
                ratio = s_new / q_base[ch] if q_base[ch] > 0 else 1.0
                # R_new = R_base * (S_new / S_base)^gamma
                tot_r += q_rev_base[ch] * (ratio ** gamma)
            deltas.append(tot_r - base_tot_rev)
        sim_rows.append({
            "scenario": sname,
            "quarterly_budget_vnd": round(sum(s_alloc.values()), 0),
            "delta_rev_p10_vnd": round(float(np.percentile(deltas, 10)), 0),
            "delta_rev_p50_vnd": round(float(np.percentile(deltas, 50)), 0),
            "delta_rev_p90_vnd": round(float(np.percentile(deltas, 90)), 0),
            "delta_pct_p50": round(float(np.percentile(deltas, 50)) / base_tot_rev * 100, 2),
        })
    sim_df = pd.DataFrame(sim_rows)
    sim_df.to_csv(STAT_DIR / "bg5_q8_simulation_scenarios.csv", index=False, encoding="utf-8-sig")

    # Chart Q8 Simulation
    s_plot = sim_df[sim_df["scenario"] != "S0_Status_Quo"].copy()
    plt.figure(figsize=(9, 4.5))
    y_pos = np.arange(len(s_plot))
    p50 = s_plot["delta_rev_p50_vnd"] / 1e6
    err_lo = (s_plot["delta_rev_p50_vnd"] - s_plot["delta_rev_p10_vnd"]) / 1e6
    err_hi = (s_plot["delta_rev_p90_vnd"] - s_plot["delta_rev_p50_vnd"]) / 1e6
    plt.axvline(0, color="black", linestyle="--", linewidth=1)
    plt.errorbar(p50, y_pos, xerr=[err_lo, err_hi], fmt="o", capsize=6, color="#1f77b4", markersize=8)
    plt.yticks(y_pos, s_plot["scenario"])
    plt.xlabel("Simulated Quarterly Net Revenue Delta vs. Status Quo (Million VND, P10-P50-P90)")
    plt.title("Q8 Conditional Budget Reallocation Scenarios (Concave Response, Non-Causal)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg5_q8_budget_scenarios.png", dpi=150)
    plt.close()

    # Consolidated Statistical Tests Table
    stat_summary = [
        {"test_id": "STAT-01A", "question": "Q1 (H0a)", "test": "Two-proportion z-test (Session CVR 2025 vs 2024)", "stat": f"z={test_q1_h0a_cvr['z']}", "p_value": test_q1_h0a_cvr["p_value"], "effect_size": f"diff={test_q1_h0a_cvr['diff_pp']} pp, h={test_q1_h0a_cvr['cohens_h']}", "ci_95": str(test_q1_h0a_cvr["ci95_pp"])},
        {"test_id": "STAT-01B", "question": "Q1 (H0b)", "test": "Two-proportion z-test & Mann-Whitney U (Super Sale vs Normal)", "stat": f"z={test_q1_h0b_cvr['z']}; U={int(u_ss)}", "p_value": test_q1_h0b_cvr["p_value"], "effect_size": f"CVR diff={test_q1_h0b_cvr['diff_pp']} pp; Rev_SS/Rev_NM={round(float(ss_d_rev.mean()/nm_d_rev.mean()),2)}x", "ci_95": str(test_q1_h0b_cvr["ci95_pp"])},
        {"test_id": "STAT-01C", "question": "Q1 (H0c)", "test": "Two-proportion z-test (Mobile vs Desktop Session CVR)", "stat": f"z={test_q1_h0c_cvr['z']}", "p_value": test_q1_h0c_cvr["p_value"], "effect_size": f"diff={test_q1_h0c_cvr['diff_pp']} pp, h={test_q1_h0c_cvr['cohens_h']}", "ci_95": str(test_q1_h0c_cvr["ci95_pp"])},
        {"test_id": "STAT-02", "question": "Q2/Q3 (ST-01)", "test": "Chi-square Independence (Returning share: Brand+Retarg vs Prospecting)", "stat": f"chi2={round(float(chi2_st01),2)}", "p_value": float(p_st01), "effect_size": f"Cramer's V={round(cramers_v_st01,4)}", "ci_95": "N/A"},
        {"test_id": "STAT-03", "question": "Q5/Q3 (ST-03)", "test": "CMH Stratified Test & DiD (mobile-3.2 vs mobile-3.1 | traffic_channel)", "stat": f"CMH_chi2={round(float(cmh_chi2),2)}; DiD={bg4_03['did_session_cvr_pp']} pp", "p_value": cmh_pval, "effect_size": f"Checkout->Pay diff=-19.47 pp", "ci_95": "p < 0.0001"},
        {"test_id": "STAT-04", "question": "Q6/Q3 (ST-04)", "test": "Proportion z-test (L6 Remorse < 50%) & v2 Jeans Size Return z-test", "stat": f"z_L6={round(float(z_l6_vs_50),2)}; z_v2={test_v2_pre_post['z']}", "p_value": test_v2_pre_post["p_value"], "effect_size": f"L6={round(n_l6/n_ret*100,2)}% (CI {l6_ci}); v2 +{test_v2_pre_post['diff_pp']} pp", "ci_95": str(test_v2_pre_post["ci95_pp"])},
        {"test_id": "STAT-05", "question": "Q7/Q3 (ST-05)", "test": "Two-prop z (RPR 180d), Mann-Whitney U (LTV), Kaplan-Meier Log-Rank", "stat": f"z_RPR={test_q7_rpr['z']}; LR_chi2={lr_chi2}", "p_value": lr_pval, "effect_size": f"RPR diff={test_q7_rpr['diff_pp']} pp; LTV diff={ltv_diff_ci} VND", "ci_95": str(ltv_diff_ci)},
        {"test_id": "STAT-06", "question": "Q7/Q3 (ST-06)", "test": "Binomial Bunching Asymmetry Test ([299k,319k) vs [279k,299k))", "stat": f"above={b_above_20k}, below={b_below_20k}", "p_value": binom_p_fs, "effect_size": f"Excess ratio={excess_mass_ratio}x", "ci_95": "Non-causal bunching only"},
    ]
    pd.DataFrame(stat_summary).to_csv(STAT_DIR / "bg5_statistical_tests_summary.csv", index=False, encoding="utf-8-sig")

    out_json = {
        "q1_h0a_cvr": test_q1_h0a_cvr,
        "q1_h0a_daily_rev_mwu_p": float(p_yr_rev),
        "q1_h0b_cvr": test_q1_h0b_cvr,
        "q1_h0b_daily_rev_ss_mean": round(float(ss_d_rev.mean()), 0),
        "q1_h0b_daily_rev_nm_mean": round(float(nm_d_rev.mean()), 0),
        "q1_h0b_daily_rev_mwu_p": float(p_ss_rev),
        "q1_h0c_cvr": test_q1_h0c_cvr,
        "q1_cust_type": q1_cust_type.to_dict(orient="records"),
        "q1_top_cities": q1_city.head(5).to_dict(orient="records"),
        "st01_chi2": round(float(chi2_st01), 2),
        "st01_p": float(p_st01),
        "st01_cramers_v": round(cramers_v_st01, 4),
        "st03_cmh_chi2": round(float(cmh_chi2), 2),
        "st03_cmh_p": cmh_pval,
        "st04_l6_ci": l6_ci,
        "st04_size_ci": size_ci,
        "st04_v2_test": test_v2_pre_post,
        "st05_rpr_test": test_q7_rpr,
        "st05_ltv_mwu_p": float(p_ltv),
        "st05_ltv_diff_boot_ci": ltv_diff_ci,
        "st05_km_logrank_chi2": lr_chi2,
        "st05_km_logrank_p": lr_pval,
        "st06_below_20k": b_below_20k,
        "st06_above_20k": b_above_20k,
        "st06_binom_p": binom_p_fs,
        "st06_excess_ratio": excess_mass_ratio,
        "st06_rr_below_pct": round(rr_below, 2),
        "st06_rr_above_pct": round(rr_above, 2),
        "q8_spend_daily_cv": sp_daily_cv,
        "q8_quarterly_base_rev_vnd": round(base_tot_rev, 0),
        "q8_scenarios": sim_rows,
        "elapsed_sec": round((datetime.now() - t0).total_seconds(), 2),
    }
    (STAT_DIR / "bg5_diagnostics_summary.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out_json, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
