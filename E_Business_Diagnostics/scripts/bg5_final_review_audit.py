import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import stats

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"
E_DIR = BASE / "E_Business_Diagnostics"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("=== BG5 FINAL REVIEW AUDIT (READ-ONLY) ===")

    # ---------------------------------------------------------
    # 1. Q1 Audit: Clustering / repeated observations by visitor_id
    # ---------------------------------------------------------
    sessions = pq.read_table(
        P3_DIR / "sessions.parquet",
        columns=["session_id", "visitor_id", "session_date", "device"],
    ).to_pandas()
    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=["order_id", "session_id", "customer_id", "order_date", "order_status"],
    ).to_pandas()
    orders = orders_all[(orders_all["order_date"] >= "2024-01-01") & (orders_all["order_date"] <= "2025-12-31")].copy()
    deliv = orders[orders["order_status"] == "Đã giao"].copy()

    n_sess = len(sessions)
    n_vis = sessions["visitor_id"].nunique()
    avg_sess_per_vis = n_sess / n_vis
    multi_sess_vis = int((sessions.groupby("visitor_id").size() > 1).sum())
    pct_multi_vis = multi_sess_vis / n_vis * 100

    # Check visitor-level 2025 vs 2024 CVR robustness (to verify conclusion holds under clustering)
    deliv_sess = set(deliv["session_id"])
    sessions["has_deliv"] = sessions["session_id"].isin(deliv_sess)
    sessions["year"] = sessions["session_date"].str[:4]
    vis_yr = sessions.groupby(["year", "visitor_id"], as_index=False)["has_deliv"].max()
    v24 = vis_yr[vis_yr["year"] == "2024"]
    v25 = vis_yr[vis_yr["year"] == "2025"]
    p24_v = v24["has_deliv"].mean() * 100
    p25_v = v25["has_deliv"].mean() * 100

    print(f"\n[AUDIT-1 Q1 Independence & Clustering]")
    print(f"  - Sessions: {n_sess:,}, Unique Visitors: {n_vis:,}, Mean sessions/visitor: {avg_sess_per_vis:.4f}")
    print(f"  - Visitors with >1 session: {multi_sess_vis:,} ({pct_multi_vis:.2f}%) -> strict i.i.d. violated at session level")
    print(f"  - Visitor-level CVR robustness: 2024={p24_v:.4f}% (n={len(v24):,}), 2025={p25_v:.4f}% (n={len(v25):,}), diff=+{p25_v-p24_v:.4f} pp")

    # ---------------------------------------------------------
    # 2. Q7 Audit: KM event, time origin, same-day 2nd orders, right-censoring
    # ---------------------------------------------------------
    deliv["order_dt"] = pd.to_datetime(deliv["order_date"])
    deliv = deliv.sort_values(["customer_id", "order_dt", "order_id"])
    deliv["ord_rank"] = deliv.groupby("customer_id").cumcount() + 1
    first_ord = deliv[deliv["ord_rank"] == 1][["customer_id", "order_dt"]].rename(columns={"order_dt": "T0"})
    second_ord_rank = deliv[deliv["ord_rank"] == 2][["customer_id", "order_dt"]].rename(columns={"order_dt": "T2"})
    m_km = first_ord.merge(second_ord_rank, on="customer_id", how="left")
    m_km["days_to_2nd"] = (m_km["T2"] - m_km["T0"]).dt.days
    same_day_2nd = int((m_km["days_to_2nd"] == 0).sum())
    total_2nd = int(m_km["T2"].notna().sum())
    censored_tot = int(m_km["T2"].isna().sum())
    print(f"\n[AUDIT-2 Q7 Kaplan-Meier / Log-Rank]")
    print(f"  - Total unique customers (T0 in 2024-2025): {len(m_km):,}")
    print(f"  - Customers with >=2 delivered orders: {total_2nd:,} (Right-censored: {censored_tot:,})")
    print(f"  - Same-day 2nd delivered orders (days_to_2nd == 0): {same_day_2nd:,} (excluded by `days_from_t0 > 0` in bg5_run_diagnostics.py)")

    # ---------------------------------------------------------
    # 3. Q8 Audit: Exact reproduction of budget constraint & P50
    # ---------------------------------------------------------
    sim_df = pd.read_csv(E_DIR / "statistical_tests" / "bg5_q8_simulation_scenarios.csv")
    budgets_unique = sim_df["quarterly_budget_vnd"].unique()
    inc_s1 = sim_df[(sim_df["calibration_mode"] == "Incrementality_Adjusted_Assumption") & (sim_df["scenario"] == "S1_Balanced_Reallocation")].iloc[0]
    inc_s3 = sim_df[(sim_df["calibration_mode"] == "Incrementality_Adjusted_Assumption") & (sim_df["scenario"] == "S3_Countertest_ST01_Double_Brand_Retarg")].iloc[0]
    print(f"\n[AUDIT-3 Q8 Simulation Verification]")
    print(f"  - Budget neutrality across all 8 rows: unique budgets = {budgets_unique} (exact match={len(budgets_unique)==1})")
    print(f"  - Incrementality-Adjusted S1 P50={inc_s1['delta_rev_p50_vnd']:,.0f} (P10={inc_s1['delta_rev_p10_vnd']:,.0f}, P90={inc_s1['delta_rev_p90_vnd']:,.0f})")
    print(f"  - Incrementality-Adjusted S3 P50={inc_s3['delta_rev_p50_vnd']:,.0f} (P10={inc_s3['delta_rev_p10_vnd']:,.0f}, P90={inc_s3['delta_rev_p90_vnd']:,.0f})")

    # ---------------------------------------------------------
    # 4. SHA-256 of BG5 (20/20) vs E_Business_Diagnostics/VERSION_HISTORY.md
    # ---------------------------------------------------------
    vh_bg5 = (E_DIR / "VERSION_HISTORY.md").read_text(encoding="utf-8")
    bg5_files = [
        "E_Business_Diagnostics/BG5_Q1_business_performance.md",
        "E_Business_Diagnostics/BG5_Q2_channel_diagnostics.md",
        "E_Business_Diagnostics/BG5_Q3_hypothesis_testing.md",
        "E_Business_Diagnostics/BG5_Q4_kol_impact_diagnostics.md",
        "E_Business_Diagnostics/BG5_Q5_funnel_diagnostics.md",
        "E_Business_Diagnostics/BG5_Q6_returns_diagnostics.md",
        "E_Business_Diagnostics/BG5_Q7_customer_cohort_diagnostics.md",
        "E_Business_Diagnostics/BG5_Q8_budget_simulation.md",
        "E_Business_Diagnostics/BG5_BUSINESS_DIAGNOSTICS_REPORT.md",
        "E_Business_Diagnostics/BG5_METHODS_APPENDIX.md",
        "E_Business_Diagnostics/BG5_EXECUTIVE_SUMMARY.md",
        "E_Business_Diagnostics/statistical_tests/bg5_statistical_tests_summary.csv",
        "E_Business_Diagnostics/statistical_tests/bg5_q8_simulation_scenarios.csv",
        "E_Business_Diagnostics/statistical_tests/bg5_q1_yearly_summary.csv",
        "E_Business_Diagnostics/statistical_tests/bg5_q1_monthly_trend.csv",
        "E_Business_Diagnostics/statistical_tests/bg5_q1_city_summary.csv",
        "E_Business_Diagnostics/statistical_tests/bg5_q6_category_returns_proxy.csv",
        "E_Business_Diagnostics/charts/bg5_q1_monthly_trend.png",
        "E_Business_Diagnostics/charts/bg5_q7_freeship_bunching.png",
        "E_Business_Diagnostics/charts/bg5_q8_budget_scenarios.png",
    ]
    bg5_sha_ok = sum(1 for rp in bg5_files if sha256_file(BASE / rp) in vh_bg5)

    # ---------------------------------------------------------
    # 5. BG1-BG4 APPROVED Baselines Immutability Check
    # ---------------------------------------------------------
    # AUD-07 snapshot (41 files: BG1 v1.1.2 + B1-B2.4)
    aud07_snap = json.loads((BASE / "reports" / "aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8"))
    aud07_ok, aud07_tot = 0, 0
    for grp, items in aud07_snap["groups"].items():
        for it in items:
            aud07_tot += 1
            if sha256_file(BASE / it["path"]) == it["sha256"]:
                aud07_ok += 1

    # Phase 3 working dataset (13 files)
    p3_man = json.loads((P3_DIR / "BG3_2_phase3_ckpt03_run_manifest.json").read_text(encoding="utf-8"))
    p3_ok, p3_tot = 0, 0
    for grp in ["modified_tables", "passthrough_tables", "preagg_contract_tables"]:
        for _, info in p3_man.get(grp, {}).items():
            p3_tot += 1
            if sha256_file(BASE / info["output_file"]) == info["output_sha256"]:
                p3_ok += 1

    # BG4 v1.0 APPROVED (22 files vs D_Advanced_Analytics/VERSION_HISTORY.md)
    vh_bg4 = (BASE / "D_Advanced_Analytics" / "VERSION_HISTORY.md").read_text(encoding="utf-8")
    bg4_paths = [
        "D_Advanced_Analytics/BG4_SUMMARY_AND_KPI_SCORECARD.md",
        "D_Advanced_Analytics/attribution/BG4_attribution_report.md",
        "D_Advanced_Analytics/attribution/BG4_attribution_results.csv",
        "D_Advanced_Analytics/attribution/BG4_channel_roas_cpa_30d.csv",
        "D_Advanced_Analytics/attribution/charts/bg4_attr_channel_comparison.png",
        "D_Advanced_Analytics/attribution/charts/bg4_attr_new_vs_returning.png",
        "D_Advanced_Analytics/kol_koc/BG4_kol_koc_impact.md",
        "D_Advanced_Analytics/kol_koc/BG4_kol_koc_campaign_summary.csv",
        "D_Advanced_Analytics/kol_koc/BG4_kol_koc_lag_profile.csv",
        "D_Advanced_Analytics/kol_koc/charts/bg4_kol_lag_profile.png",
        "D_Advanced_Analytics/funnel/BG4_funnel_analysis.md",
        "D_Advanced_Analytics/funnel/BG4_funnel_by_device_site_version.csv",
        "D_Advanced_Analytics/funnel/charts/bg4_funnel_site_version.png",
        "D_Advanced_Analytics/return_classification/BG4_gold_standard_300.csv",
        "D_Advanced_Analytics/return_classification/BG4_cohens_kappa_report.md",
        "D_Advanced_Analytics/return_classification/BG4_ai_classification_eval.md",
        "D_Advanced_Analytics/return_classification/BG4_ai_classification_metrics.csv",
        "D_Advanced_Analytics/return_classification/BG4_returns_classified_full.csv",
        "D_Advanced_Analytics/return_classification/BG4_returns_7_group_summary.csv",
        "D_Advanced_Analytics/return_classification/BG4_size_chart_did.csv",
        "D_Advanced_Analytics/return_classification/charts/bg4_returns_7_groups.png",
        "D_Advanced_Analytics/return_classification/charts/bg4_size_chart_did.png",
    ]
    bg4_ok = sum(1 for rp in bg4_paths if sha256_file(BASE / rp) in vh_bg4)

    print(f"\n[AUDIT-4 & 5 Integrity Checks]")
    print(f"  - BG5 deliverables SHA-256 vs VERSION_HISTORY: {bg5_sha_ok}/{len(bg5_files)}")
    print(f"  - BG1 + B1-B2.4 APPROVED immutability: {aud07_ok}/{aud07_tot}")
    print(f"  - BG3.2 Phase 3 Parquet immutability: {p3_ok}/{p3_tot}")
    print(f"  - BG4 v1.0 APPROVED immutability: {bg4_ok}/{len(bg4_paths)}")


if __name__ == "__main__":
    main()
