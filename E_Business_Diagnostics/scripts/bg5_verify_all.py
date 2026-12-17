import hashlib
import json
from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
E_DIR = BASE / "E_Business_Diagnostics"

BG5_DELIVERABLES = [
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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    # 1. Deliverables presence & SHA-256
    missing = []
    hashes = []
    for rp in BG5_DELIVERABLES:
        p = BASE / rp
        if not p.exists() or p.stat().st_size == 0:
            missing.append(rp)
        else:
            hashes.append((rp, p.stat().st_size, sha256_file(p)))
    print(f"[1] BG5 Deliverables: {len(hashes)}/{len(BG5_DELIVERABLES)} present (missing={len(missing)})")
    for rp, sz, h in hashes:
        print(f"  | `{rp}` | `{sz:,}` | `{h}` |")

    # 2. Cross-reconcile Q1 yearly totals vs BG4 APPROVED summary
    bg4_01 = json.loads((BASE / "D_Advanced_Analytics" / "attribution" / "bg4_01_summary.json").read_text(encoding="utf-8"))["kpis"]
    q1_yr = pd.read_csv(E_DIR / "statistical_tests" / "bg5_q1_yearly_summary.csv")
    reconcile_checks = {
        "sessions_match_bg4": int(q1_yr["sessions"].sum()) == bg4_01["KPI-01_sessions"],
        "orders_match_bg4": int(q1_yr["orders"].sum()) == bg4_01["KPI-04_delivered_orders"],
        "net_rev_match_bg4": abs(float(q1_yr["net_rev"].sum()) - bg4_01["KPI-05_net_revenue_vnd"]) < 1.0,
        "refund_match_bg4": abs(float(q1_yr["refund"].sum()) - bg4_01["KPI-07_refund_delivered_vnd"]) < 1.0,
        "spend_match_bg4": abs(float(q1_yr["spend_vnd"].sum()) - bg4_01["KPI-09_spend_official_vnd"]) < 1.0,
    }

    # 3. Check consistency of consolidated report vs Q1-Q8 key figures
    cons = (E_DIR / "BG5_BUSINESS_DIAGNOSTICS_REPORT.md").read_text(encoding="utf-8")
    cons_checks = {
        "cons_has_net_rev": "36.593.494.000" in cons,
        "cons_has_st01_chi2": "16.847,16" in cons,
        "cons_has_mobile32_drop": "34,63%" in cons,
        "cons_has_v2_spike": "23,86%" in cons,
        "cons_has_km_logrank": "307,40" in cons,
        "cons_has_q8_s1": "+61,15M" in cons,
        "cons_preserves_blocked_kpis": ("KPI-08B = BLOCKED" in cons and "KPI-21 = BLOCKED" in cons),
    }

    # 4. Check BG6 untouched (F_Dashboard)
    f_dir = BASE / "F_Dashboard"
    f_files = [str(p.relative_to(BASE)) for p in f_dir.rglob("*") if p.is_file() and p.name.upper() != "README.MD"] if f_dir.exists() else []
    bg6_untouched = (len(f_files) == 0)

    print("\n[2] Numeric Reconciliation vs BG4 APPROVED:")
    for k, v in reconcile_checks.items():
        print(f"  - {k}: {'PASS' if v else 'FAIL'}")

    print("\n[3] Consolidated Report Consistency Checks:")
    for k, v in cons_checks.items():
        print(f"  - {k}: {'PASS' if v else 'FAIL'}")

    print(f"\n[4] F_Dashboard (BG6) non-README files: {len(f_files)} (Expected 0)")

    all_ok = (len(missing) == 0 and all(reconcile_checks.values()) and all(cons_checks.values()) and bg6_untouched)
    print(f"\nBG5 VALIDATION: {'PASS' if all_ok else 'FAIL'}")
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
