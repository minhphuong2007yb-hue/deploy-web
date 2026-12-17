import json
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import norm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"
OUT_DIR = BASE / "D_Advanced_Analytics" / "funnel"
CHART_DIR = OUT_DIR / "charts"

OUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

STEPS = ["view_product", "add_to_cart", "begin_checkout", "payment_submitted", "purchase"]


def two_prop_z(c1, n1, c2, n2):
    p1 = c1 / n1
    p2 = c2 / n2
    p_pool = (c1 + c2) / (n1 + n2)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se if se > 0 else 0.0
    p_val = 2 * (1 - norm.cdf(abs(z)))
    return float(p1 * 100), float(p2 * 100), float(z), float(p_val)


def main():
    t0 = datetime.now()
    sessions = pq.read_table(
        P3_DIR / "sessions.parquet",
        columns=["session_id", "session_date", "device", "site_version"],
    ).to_pandas()
    events = pq.read_table(
        P3_DIR / "events.parquet",
        columns=["session_id", "event_ts", "event_name"],
    ).to_pandas()
    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=["order_id", "session_id", "order_date", "order_status"],
    ).to_pandas()
    orders = orders_all[(orders_all["order_date"] >= "2024-01-01") & (orders_all["order_date"] <= "2025-12-31")].copy()
    deliv_sess = set(orders[orders["order_status"] == "Đã giao"]["session_id"])

    # Pivot min(event_ts) per session x event_name (fast vectorized)
    ev_min = events.groupby(["session_id", "event_name"], as_index=False)["event_ts"].min()
    piv = ev_min.pivot(index="session_id", columns="event_name", values="event_ts")
    for s in STEPS:
        if s not in piv.columns:
            piv[s] = np.nan
    piv = piv[STEPS].reset_index()

    df = sessions.merge(piv, on="session_id", how="left")
    df["has_delivered_order"] = df["session_id"].isin(deliv_sess)

    # Presence flags
    for s in STEPS:
        df[f"pres_{s}"] = df[s].notna()

    # Strict Chronological flags (CR-16 preserved: no timestamp modification!)
    df["seq_view_product"] = df["pres_view_product"]
    df["seq_add_to_cart"] = df["seq_view_product"] & df["pres_add_to_cart"] & (df["view_product"] <= df["add_to_cart"])
    df["seq_begin_checkout"] = df["seq_add_to_cart"] & df["pres_begin_checkout"] & (df["add_to_cart"] <= df["begin_checkout"])
    df["seq_payment_submitted"] = df["seq_begin_checkout"] & df["pres_payment_submitted"] & (df["begin_checkout"] <= df["payment_submitted"])
    df["seq_purchase"] = df["seq_payment_submitted"] & df["pres_purchase"] & (df["payment_submitted"] <= df["purchase"])

    def summarize_funnel(sub: pd.DataFrame, group_name: str):
        n_sess = len(sub)
        n_deliv = int(sub["has_delivered_order"].sum())
        row = {"group": group_name, "total_sessions": n_sess, "delivered_orders_sessions": n_deliv, "session_cvr_pct": round(n_deliv / n_sess * 100, 4) if n_sess else 0.0}
        for s in STEPS:
            row[f"pres_{s}"] = int(sub[f"pres_{s}"].sum())
            row[f"seq_{s}"] = int(sub[f"seq_{s}"].sum())
        # Key step CVR (Presence)
        row["pres_checkout_to_payment_pct"] = round(row["pres_payment_submitted"] / row["pres_begin_checkout"] * 100, 2) if row["pres_begin_checkout"] else 0.0
        row["pres_payment_to_purchase_pct"] = round(row["pres_purchase"] / row["pres_payment_submitted"] * 100, 2) if row["pres_payment_submitted"] else 0.0
        row["seq_checkout_to_payment_pct"] = round(row["seq_payment_submitted"] / row["seq_begin_checkout"] * 100, 2) if row["seq_begin_checkout"] else 0.0
        return row

    rows = [summarize_funnel(df, "ALL")]
    for dev, g in df.groupby("device"):
        rows.append(summarize_funnel(g, f"device:{dev}"))
    for sv, g in df.groupby("site_version"):
        rows.append(summarize_funnel(g, f"site_version:{sv}"))

    res_df = pd.DataFrame(rows)
    res_df.to_csv(OUT_DIR / "BG4_funnel_by_device_site_version.csv", index=False, encoding="utf-8-sig")

    # Mobile-3.2 vs Mobile-3.1/3.3 statistical test & DiD vs Desktop
    m31 = df[df["site_version"] == "mobile-3.1"]
    m32 = df[df["site_version"] == "mobile-3.2"]
    m33 = df[df["site_version"] == "mobile-3.3"]

    p32_cvr, p31_cvr, z_cvr_32_31, pval_cvr_32_31 = two_prop_z(
        int(m32["has_delivered_order"].sum()), len(m32),
        int(m31["has_delivered_order"].sum()), len(m31),
    )
    p32_chk, p31_chk, z_chk_32_31, pval_chk_32_31 = two_prop_z(
        int(m32["pres_payment_submitted"].sum()), int(m32["pres_begin_checkout"].sum()),
        int(m31["pres_payment_submitted"].sum()), int(m31["pres_begin_checkout"].sum()),
    )

    # DiD: compare mobile-3.2 date window vs mobile-3.1 date window on Desktop
    m32_min, m32_max = m32["session_date"].min(), m32["session_date"].max()
    m31_min, m31_max = m31["session_date"].min(), m31["session_date"].max()
    desk_w32 = df[(df["device"] == "Desktop") & (df["session_date"] >= m32_min) & (df["session_date"] <= m32_max)]
    desk_w31 = df[(df["device"] == "Desktop") & (df["session_date"] >= m31_min) & (df["session_date"] <= m31_max)]
    d_cvr_32 = desk_w32["has_delivered_order"].mean() * 100
    d_cvr_31 = desk_w31["has_delivered_order"].mean() * 100
    did_cvr = (p32_cvr - p31_cvr) - (d_cvr_32 - d_cvr_31)

    # Chart: site_version checkout->payment CVR & Session CVR
    sv_df = res_df[res_df["group"].str.startswith("site_version:")].copy()
    sv_df["sv"] = sv_df["group"].str.replace("site_version:", "", regex=False)
    sv_df = sv_df.sort_values("sv")
    fig, ax1 = plt.subplots(figsize=(10, 5))
    x = np.arange(len(sv_df))
    w = 0.35
    ax1.bar(x - w/2, sv_df["pres_checkout_to_payment_pct"], width=w, label="Checkout -> Payment CVR (%)", color="#4c72b0")
    ax1.set_ylabel("Checkout -> Payment CVR (%)", color="#4c72b0")
    ax2 = ax1.twinx()
    ax2.bar(x + w/2, sv_df["session_cvr_pct"], width=w, label="Session CVR (%)", color="#dd8452")
    ax2.set_ylabel("Session CVR (%)", color="#dd8452")
    ax1.set_xticks(x)
    ax1.set_xticklabels(sv_df["sv"])
    plt.title("Funnel Checkout->Payment CVR & Session CVR by Site Version")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg4_funnel_site_version.png", dpi=150)
    plt.close()

    summary = {
        "mobile_3_1_dates": [m31_min, m31_max],
        "mobile_3_2_dates": [m32_min, m32_max],
        "mobile_3_2_vs_3_1_session_cvr": {
            "m32_pct": round(p32_cvr, 4),
            "m31_pct": round(p31_cvr, 4),
            "z": round(z_cvr_32_31, 4),
            "p_val": pval_cvr_32_31,
        },
        "mobile_3_2_vs_3_1_checkout_to_payment": {
            "m32_pct": round(p32_chk, 2),
            "m31_pct": round(p31_chk, 2),
            "z": round(z_chk_32_31, 4),
            "p_val": pval_chk_32_31,
        },
        "desktop_control_session_cvr_w31_pct": round(float(d_cvr_31), 4),
        "desktop_control_session_cvr_w32_pct": round(float(d_cvr_32), 4),
        "did_session_cvr_pp": round(float(did_cvr), 4),
        "elapsed_sec": round((datetime.now() - t0).total_seconds(), 2),
    }
    (OUT_DIR / "bg4_03_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
