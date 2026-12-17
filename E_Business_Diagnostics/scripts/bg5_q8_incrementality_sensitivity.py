import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
BG4_DIR = BASE / "D_Advanced_Analytics"
STAT_DIR = BASE / "E_Business_Diagnostics" / "statistical_tests"
CHART_DIR = BASE / "E_Business_Diagnostics" / "charts"

roas_30d = pd.read_csv(BG4_DIR / "attribution" / "BG4_channel_roas_cpa_30d.csv")
pos = roas_30d[(roas_30d["model"] == "Position-based") & (roas_30d["spend_official_vnd"] > 0)].copy()

q_base = {}
q_attr_rev = {}
q_inc_rev = {}
# Incrementality factor assumptions (explicitly declared as ASSUMPTIONS, not RCT):
# Brand Search: 25% incremental (75% existing organic demand / selection bias)
# Retargeting: 35% incremental (65% returning/organic conversion)
# Generic Search, FB, TikTok: 85% incremental (high new-customer acquisition share)
# KOL/KOC: calibrated from BG4 clean 16-campaign quasi-experimental iROAS (~3.56x -> conservative 2.50x)
inc_factor = {
    "Google – từ khóa thương hiệu": 0.25,
    "Tiếp thị lại": 0.35,
    "Google – từ khóa chung": 0.85,
    "Facebook Ads": 0.85,
    "TikTok Ads": 0.85,
    "KOL/KOC": 1.00,
}

for _, r in pos.iterrows():
    ch = r["channel"]
    q_base[ch] = float(r["spend_official_vnd"]) / 8.0
    if ch == "KOL/KOC":
        q_attr_rev[ch] = q_base[ch] * 2.50
        q_inc_rev[ch] = q_base[ch] * 2.50
    else:
        q_attr_rev[ch] = float(r["attributed_net_rev"]) / 8.0
        q_inc_rev[ch] = q_attr_rev[ch] * inc_factor[ch]

gamma_spec = {
    "Google – từ khóa thương hiệu": (0.45, 0.10),
    "Tiếp thị lại": (0.50, 0.10),
    "Google – từ khóa chung": (0.72, 0.08),
    "Facebook Ads": (0.68, 0.08),
    "TikTok Ads": (0.70, 0.08),
    "KOL/KOC": (0.65, 0.15),
}

cut_s1 = 0.20 * q_base["Google – từ khóa thương hiệu"] + 0.20 * q_base["Tiếp thị lại"]
cut_s2 = 0.25 * q_base["Google – từ khóa thương hiệu"] + 0.25 * q_base["Tiếp thị lại"]
add_s3 = q_base["Google – từ khóa thương hiệu"] + q_base["Tiếp thị lại"]

scenarios = {
    "S0_Status_Quo": {ch: q_base[ch] for ch in q_base},
    "S1_Balanced_Reallocation": {
        "Google – từ khóa thương hiệu": q_base["Google – từ khóa thương hiệu"] * 0.80,
        "Tiếp thị lại": q_base["Tiếp thị lại"] * 0.80,
        "Google – từ khóa chung": q_base["Google – từ khóa chung"] + cut_s1 * 0.50,
        "KOL/KOC": q_base["KOL/KOC"] + cut_s1 * 0.30,
        "Facebook Ads": q_base["Facebook Ads"] + cut_s1 * 0.10,
        "TikTok Ads": q_base["TikTok Ads"] + cut_s1 * 0.10,
    },
    "S2_Acquisition_Push": {
        "Google – từ khóa thương hiệu": q_base["Google – từ khóa thương hiệu"] * 0.75,
        "Tiếp thị lại": q_base["Tiếp thị lại"] * 0.75,
        "Google – từ khóa chung": q_base["Google – từ khóa chung"] + cut_s2 * 0.55,
        "KOL/KOC": q_base["KOL/KOC"] + cut_s2 * 0.30,
        "Facebook Ads": q_base["Facebook Ads"] + cut_s2 * 0.075,
        "TikTok Ads": q_base["TikTok Ads"] + cut_s2 * 0.075,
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

rng = np.random.default_rng(42)
N_MC = 2000
rows = []
for cal_name, rev_dict in [("Incrementality_Adjusted_Assumption", q_inc_rev), ("Naive_Attributed_Calibrated", q_attr_rev)]:
    base_tot = sum(rev_dict.values())
    for sname, s_alloc in scenarios.items():
        deltas = []
        for _ in range(N_MC):
            tot_r = 0.0
            for ch, s_new in s_alloc.items():
                gm, gs = gamma_spec[ch]
                g = float(np.clip(rng.normal(gm, gs), 0.20, 0.95))
                ratio = s_new / q_base[ch] if q_base[ch] > 0 else 1.0
                tot_r += rev_dict[ch] * (ratio ** g)
            deltas.append(tot_r - base_tot)
        rows.append({
            "calibration_mode": cal_name,
            "scenario": sname,
            "quarterly_budget_vnd": round(sum(s_alloc.values()), 0),
            "base_quarterly_rev_vnd": round(base_tot, 0),
            "delta_rev_p10_vnd": round(float(np.percentile(deltas, 10)), 0),
            "delta_rev_p50_vnd": round(float(np.percentile(deltas, 50)), 0),
            "delta_rev_p90_vnd": round(float(np.percentile(deltas, 90)), 0),
            "delta_pct_p50": round(float(np.percentile(deltas, 50)) / base_tot * 100, 2),
        })

df = pd.DataFrame(rows)
df.to_csv(STAT_DIR / "bg5_q8_simulation_scenarios.csv", index=False, encoding="utf-8-sig")
print(df.to_string(index=False))

# Plot Incrementality-Adjusted scenarios
s_plot = df[(df["calibration_mode"] == "Incrementality_Adjusted_Assumption") & (df["scenario"] != "S0_Status_Quo")]
plt.figure(figsize=(9.5, 4.5))
y_pos = np.arange(len(s_plot))
p50 = s_plot["delta_rev_p50_vnd"] / 1e6
err_lo = (s_plot["delta_rev_p50_vnd"] - s_plot["delta_rev_p10_vnd"]) / 1e6
err_hi = (s_plot["delta_rev_p90_vnd"] - s_plot["delta_rev_p50_vnd"]) / 1e6
plt.axvline(0, color="black", linestyle="--", linewidth=1)
plt.errorbar(p50, y_pos, xerr=[err_lo, err_hi], fmt="o", capsize=6, color="#2ca02c", markersize=8)
plt.yticks(y_pos, s_plot["scenario"])
plt.xlabel("Simulated Quarterly Incremental Net Rev Delta vs. Status Quo (Million VND, P10-P50-P90)")
plt.title("Q8 Budget Reallocation Simulation (Incrementality-Adjusted Concave Model, Non-Causal)")
plt.tight_layout()
plt.savefig(CHART_DIR / "bg5_q8_budget_scenarios.png", dpi=150)
plt.close()
