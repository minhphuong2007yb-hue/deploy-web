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
OUT_DIR = BASE / "D_Advanced_Analytics" / "kol_koc"
CHART_DIR = OUT_DIR / "charts"

OUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)


def main():
    t0 = datetime.now()
    campaigns = pq.read_table(P3_DIR / "campaigns.parquet").to_pandas()
    spend = pq.read_table(P3_DIR / "ad_daily_spend.parquet").to_pandas()
    sessions = pq.read_table(
        P3_DIR / "sessions.parquet",
        columns=["session_id", "session_date", "traffic_channel_normalized", "campaign_id"],
    ).to_pandas()
    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=["order_id", "session_id", "order_date", "total_validated", "order_status"],
    ).to_pandas()
    returns = pq.read_table(P3_DIR / "returns.parquet", columns=["order_id", "refund_amount"]).to_pandas()
    cal = pq.read_table(
        P3_DIR / "vn_calendar_2024_2025.parquet",
        columns=["date", "month", "day_of_week_iso", "double_day_flag", "vn_public_holiday_flag", "internal_supersale_campaign_flag"],
    ).to_pandas()

    # CR-07 filter 2024-2025
    orders = orders_all[(orders_all["order_date"] >= "2024-01-01") & (orders_all["order_date"] <= "2025-12-31")].copy()
    ret_ord = returns.groupby("order_id", as_index=False)["refund_amount"].sum()
    orders = orders.merge(ret_ord, on="order_id", how="left")
    orders["refund_amount"] = orders["refund_amount"].fillna(0.0)
    orders["net_rev"] = orders["total_validated"] - orders["refund_amount"]
    deliv = orders[orders["order_status"] == "Đã giao"].copy()

    # Join session info to delivered orders
    deliv = deliv.merge(
        sessions[["session_id", "traffic_channel_normalized", "campaign_id"]],
        on="session_id",
        how="left",
    )

    kol_camps = campaigns[campaigns["campaign_id"].between("CP021", "CP042")].copy().sort_values("start_date")
    kol_ids = set(kol_camps["campaign_id"])

    # Daily aggregates
    deliv["is_kol_tagged"] = deliv["campaign_id"].isin(kol_ids) | (deliv["traffic_channel_normalized"] == "kol_koc")
    deliv["is_untagged_organic"] = deliv["campaign_id"].isna() | deliv["traffic_channel_normalized"].isin(["direct", "organic_search", "google_brand"])

    daily_ord = deliv.groupby("order_date", as_index=False).agg(
        total_orders=("order_id", "count"),
        total_net_rev=("net_rev", "sum"),
        kol_tagged_orders=("is_kol_tagged", "sum"),
        kol_tagged_rev=("net_rev", lambda s: float(s[deliv.loc[s.index, "is_kol_tagged"]].sum())),
        untagged_orders=("is_untagged_organic", "sum"),
        untagged_rev=("net_rev", lambda s: float(s[deliv.loc[s.index, "is_untagged_organic"]].sum())),
    )

    sessions["is_kol_sess"] = sessions["campaign_id"].isin(kol_ids) | (sessions["traffic_channel_normalized"] == "kol_koc")
    daily_sess = sessions.groupby("session_date", as_index=False).agg(
        total_sessions=("session_id", "count"),
        kol_sessions=("is_kol_sess", "sum"),
    )

    non_kol_spend = spend[~spend["campaign_id"].isin(kol_ids)].groupby("date", as_index=False)["spend_vnd"].sum().rename(columns={"spend_vnd": "non_kol_spend"})
    kol_spend = spend[spend["campaign_id"].isin(kol_ids)].groupby("campaign_id", as_index=False)["spend_vnd"].sum()

    df = cal.merge(daily_ord, left_on="date", right_on="order_date", how="left")
    df = df.merge(daily_sess, left_on="date", right_on="session_date", how="left")
    df = df.merge(non_kol_spend, on="date", how="left")
    for c in ["total_orders", "total_net_rev", "kol_tagged_orders", "kol_tagged_rev", "untagged_orders", "untagged_rev", "total_sessions", "kol_sessions", "non_kol_spend"]:
        df[c] = df[c].fillna(0.0)
    df["dt"] = pd.to_datetime(df["date"])
    df = df.sort_values("dt").reset_index(drop=True)

    # Mark days inside any [start_date, start_date + 7] KOL window
    df["in_kol_window"] = False
    ss_dates = set(df.loc[(df["internal_supersale_campaign_flag"] == 1) | (df["double_day_flag"] == 1), "date"])

    camp_rows = []
    for _, r in kol_camps.iterrows():
        s_dt = pd.to_datetime(r["start_date"])
        e_dt = pd.to_datetime(r["end_date"])
        win_mask = (df["dt"] >= s_dt) & (df["dt"] <= s_dt + pd.Timedelta(days=7))
        df.loc[win_mask, "in_kol_window"] = True
        win_dates = set(df.loc[win_mask, "date"])
        overlaps_ss = len(win_dates & ss_dates) > 0
        camp_rows.append({
            "campaign_id": r["campaign_id"],
            "campaign_name": r["campaign_name"],
            "start_date": r["start_date"],
            "end_date": r["end_date"],
            "overlaps_supersale": overlaps_ss,
        })

    # Fit counterfactual OLS on days OUTSIDE [start_date, start_date+7]
    train_df = df[~df["in_kol_window"]].copy()
    def make_X(sub: pd.DataFrame) -> np.ndarray:
        dow = pd.get_dummies(sub["day_of_week_iso"], prefix="dow", drop_first=True, dtype=float)
        mon = pd.get_dummies(sub["month"], prefix="m", drop_first=True, dtype=float)
        # Ensure all 6 dow & 11 month cols exist
        for d in range(2, 8):
            if f"dow_{d}" not in dow.columns:
                dow[f"dow_{d}"] = 0.0
        for m in range(2, 13):
            if f"m_{m}" not in mon.columns:
                mon[f"m_{m}"] = 0.0
        dow = dow[[f"dow_{d}" for d in range(2, 8)]]
        mon = mon[[f"m_{m}" for m in range(2, 13)]]
        base_cols = np.column_stack([
            np.ones(len(sub)),
            sub["internal_supersale_campaign_flag"].to_numpy(dtype=float),
            sub["double_day_flag"].to_numpy(dtype=float),
            sub["vn_public_holiday_flag"].to_numpy(dtype=float),
            sub["non_kol_spend"].to_numpy(dtype=float) / 1e6,
        ])
        return np.hstack([base_cols, dow.to_numpy(), mon.to_numpy()])

    X_tr = make_X(train_df)
    X_all = make_X(df)
    y_tr_untag = train_df["untagged_rev"].to_numpy()
    y_tr_tot = train_df["total_net_rev"].to_numpy()

    beta_untag, _, _, _ = np.linalg.lstsq(X_tr, y_tr_untag, rcond=None)
    beta_tot, _, _, _ = np.linalg.lstsq(X_tr, y_tr_tot, rcond=None)

    df["pred_untagged_rev"] = X_all @ beta_untag
    df["pred_total_rev"] = X_all @ beta_tot
    df["resid_untagged_rev"] = df["untagged_rev"] - df["pred_untagged_rev"]
    df["resid_total_rev"] = df["total_net_rev"] - df["pred_total_rev"]

    # Per-campaign evaluation [0, +7] and [0, +14]
    camp_df = pd.DataFrame(camp_rows).merge(kol_spend, on="campaign_id", how="left")
    tagged_by_camp = deliv[deliv["campaign_id"].isin(kol_ids)].groupby("campaign_id", as_index=False).agg(
        tagged_orders=("order_id", "count"),
        tagged_net_rev=("net_rev", "sum"),
    )
    sess_by_camp = sessions[sessions["campaign_id"].isin(kol_ids)].groupby("campaign_id", as_index=False)["session_id"].count().rename(columns={"session_id": "tagged_sessions"})
    camp_df = camp_df.merge(tagged_by_camp, on="campaign_id", how="left").merge(sess_by_camp, on="campaign_id", how="left")
    camp_df[["tagged_orders", "tagged_net_rev", "tagged_sessions"]] = camp_df[["tagged_orders", "tagged_net_rev", "tagged_sessions"]].fillna(0)

    lifts_7d, lifts_14d, untagged_7d = [], [], []
    for _, r in camp_df.iterrows():
        s_dt = pd.to_datetime(r["start_date"])
        w7 = df[(df["dt"] >= s_dt) & (df["dt"] <= s_dt + pd.Timedelta(days=7))]
        w14 = df[(df["dt"] >= s_dt) & (df["dt"] <= s_dt + pd.Timedelta(days=14))]
        lifts_7d.append(float(w7["resid_total_rev"].sum()))
        lifts_14d.append(float(w14["resid_total_rev"].sum()))
        untagged_7d.append(float(w7["resid_untagged_rev"].sum()))
    camp_df["incremental_total_rev_7d"] = lifts_7d
    camp_df["incremental_total_rev_14d"] = lifts_14d
    camp_df["incremental_untagged_rev_7d"] = untagged_7d
    camp_df.to_csv(OUT_DIR / "BG4_kol_koc_campaign_summary.csv", index=False, encoding="utf-8-sig")

    # Lag profile t0..t14 for CLEAN KOLs
    clean_camps = camp_df[~camp_df["overlaps_supersale"]]
    lag_records = []
    for lag in range(-7, 15):
        vals_tot, vals_untag = [], []
        for _, r in clean_camps.iterrows():
            target_dt = pd.to_datetime(r["start_date"]) + pd.Timedelta(days=lag)
            sub = df[df["dt"] == target_dt]
            if len(sub) == 1:
                vals_tot.append(float(sub["resid_total_rev"].iloc[0]))
                vals_untag.append(float(sub["resid_untagged_rev"].iloc[0]))
        mean_tot = float(np.mean(vals_tot))
        se_tot = float(np.std(vals_tot, ddof=1) / np.sqrt(len(vals_tot))) if len(vals_tot) > 1 else 0.0
        lag_records.append({
            "lag_day": lag,
            "n_campaigns": len(vals_tot),
            "mean_resid_total_rev": mean_tot,
            "ci95_low": mean_tot - 1.96 * se_tot,
            "ci95_high": mean_tot + 1.96 * se_tot,
            "mean_resid_untagged_rev": float(np.mean(vals_untag)),
        })
    lag_df = pd.DataFrame(lag_records)
    lag_df.to_csv(OUT_DIR / "BG4_kol_koc_lag_profile.csv", index=False, encoding="utf-8-sig")

    # Placebo test on 18 random non-KOL, non-supersale dates
    rng = np.random.default_rng(42)
    placebo_pool = train_df[(train_df["internal_supersale_campaign_flag"] == 0) & (train_df["double_day_flag"] == 0)]["dt"].to_numpy()
    placebo_dates = rng.choice(placebo_pool, size=min(len(clean_camps), len(placebo_pool)), replace=False)
    placebo_7d = []
    for pdt in placebo_dates:
        w7 = df[(df["dt"] >= pd.Timestamp(pdt)) & (df["dt"] <= pd.Timestamp(pdt) + pd.Timedelta(days=7))]
        placebo_7d.append(float(w7["resid_total_rev"].sum()))

    # Chart
    plt.figure(figsize=(10, 5))
    plt.axhline(0, color="black", linestyle="--", linewidth=1)
    plt.axvline(0, color="red", linestyle=":", linewidth=1.2, label="KOL Launch (t0)")
    plt.plot(lag_df["lag_day"], lag_df["mean_resid_total_rev"] / 1e6, marker="o", label="Mean Incremental Total Net Rev (M VND)")
    plt.fill_between(lag_df["lag_day"], lag_df["ci95_low"] / 1e6, lag_df["ci95_high"] / 1e6, alpha=0.2)
    plt.plot(lag_df["lag_day"], lag_df["mean_resid_untagged_rev"] / 1e6, marker="s", linestyle="--", label="Mean Untagged Organic Lift (M VND)")
    plt.title("Clean KOL/KOC Event Study Lag Profile (t-7 to t+14)")
    plt.xlabel("Days from KOL Post (t0)")
    plt.ylabel("Residual Lift vs. Counterfactual (Million VND/day)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg4_kol_lag_profile.png", dpi=150)
    plt.close()

    clean_7d_arr = clean_camps["incremental_total_rev_7d"].to_numpy()
    mean_c7 = float(np.mean(clean_7d_arr))
    se_c7 = float(np.std(clean_7d_arr, ddof=1) / np.sqrt(len(clean_7d_arr)))
    summary = {
        "total_kol_campaigns": int(len(camp_df)),
        "clean_kol_campaigns": int(len(clean_camps)),
        "supersale_overlapping_kol_campaigns": list(camp_df[camp_df["overlaps_supersale"]]["campaign_id"]),
        "total_kol_spend_vnd": float(camp_df["spend_vnd"].sum()),
        "total_tagged_sessions": int(camp_df["tagged_sessions"].sum()),
        "total_tagged_orders": int(camp_df["tagged_orders"].sum()),
        "total_tagged_net_rev_vnd": float(camp_df["tagged_net_rev"].sum()),
        "clean_mean_7d_incremental_rev_vnd": round(mean_c7, 2),
        "clean_mean_7d_ci95_low_vnd": round(mean_c7 - 1.96 * se_c7, 2),
        "clean_mean_7d_ci95_high_vnd": round(mean_c7 + 1.96 * se_c7, 2),
        "clean_sum_7d_incremental_rev_vnd": round(float(np.sum(clean_7d_arr)), 2),
        "clean_sum_7d_untagged_lift_vnd": round(float(clean_camps["incremental_untagged_rev_7d"].sum()), 2),
        "placebo_mean_7d_rev_vnd": round(float(np.mean(placebo_7d)), 2),
        "elapsed_sec": round((datetime.now() - t0).total_seconds(), 2),
    }
    (OUT_DIR / "bg4_02_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
