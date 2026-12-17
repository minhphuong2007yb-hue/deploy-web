import hashlib
import json
import re
import sys
from pathlib import Path
from streamlit.testing.v1 import AppTest

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
F_DIR = BASE / "F_Dashboard"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("=== BG6 AUTOMATED TEST, RECONCILIATION & INTEGRITY CHECK ===")

    # 1. Streamlit AppTest headless render of all 3 dashboards!
    print("\n[1] Testing Streamlit App Render (All 3 Dashboards via AppTest)...")
    at = AppTest.from_file(str(F_DIR / "app.py"), default_timeout=30)
    at.run()
    assert not at.exception, f"Dashboard 1 (Attribution) raised exception: {at.exception}"
    print("  - Page 1 (Attribution & KOL/KOC): PASS (0 exceptions)")

    # Switch sidebar radio to Dashboard 2
    at.sidebar.radio[0].set_value("2. Funnel & Mobile Checkout").run()
    assert not at.exception, f"Dashboard 2 (Funnel) raised exception: {at.exception}"
    print("  - Page 2 (Funnel & Mobile Checkout): PASS (0 exceptions)")

    # Switch sidebar radio to Dashboard 3
    at.sidebar.radio[0].set_value("3. Returns, Size v2 & Cohort").run()
    assert not at.exception, f"Dashboard 3 (Returns) raised exception: {at.exception}"
    print("  - Page 3 (Returns, Size v2 & Cohort): PASS (0 exceptions)")

    # 2. Data Layer 10-Metric Exact Reconciliation vs BG4/BG5 APPROVED
    print("\n[2] Reconciling 10 Key Metrics vs BG4 & BG5 APPROVED...")
    sys.path.insert(0, str(F_DIR))
    from data_loader import load_all_dashboard_data
    data = load_all_dashboard_data()

    k = data["bg4_01"]["kpis"]
    kol = data["bg4_02"]
    f_sv = data["funnel_sv"]
    cat = data["q6_category"]
    did = data["size_did"]
    fs = data["freeship_bins"]
    attr_30_sum = float(
        data["attr_results"][(data["attr_results"]["lookback_days"] == 30) & (data["attr_results"]["model"] == "Last-click")]["attributed_net_rev"].sum()
    )
    m32_chk = float(f_sv[f_sv["group"] == "site_version:mobile-3.2"]["pres_checkout_to_payment_pct"].iloc[0])
    jean_rate = float(cat[cat["category"] == "Quần jean"]["return_record_rate_proxy_pct"].iloc[0])
    v2_post = float(did[(did["group"] == "v2_CM027_030") & (did["period"] == "Post_2025_03_15")]["size_return_record_rate_proxy_pct"].iloc[0])
    fs_below = int(fs[fs["bin_label"] == "279k-299k"]["order_count"].iloc[0])
    fs_above = int(fs[fs["bin_label"] == "299k-319k"]["order_count"].iloc[0])

    reconcile = [
        ("KPI-01 Sessions", k["KPI-01_sessions"], 1973412),
        ("KPI-04 Delivered Orders", k["KPI-04_delivered_orders"], 61919),
        ("KPI-05 Net Revenue == Attributed Sum", round(attr_30_sum, 0), 36593494000.0),
        ("KPI-09 Official Spend", round(k["KPI-09_spend_official_vnd"], 0), 4549501000.0),
        ("KPI-20 KOL Clean 7d Mean", round(kol["clean_mean_7d_incremental_rev_vnd"], 2), 112210710.11),
        ("KPI-17 mobile-3.2 Checkout->Payment %", round(m32_chk, 2), 34.63),
        ("KPI-07 Total Refund VND", round(k["KPI-07_refund_delivered_vnd"], 0), 1835367000.0),
        ("KPI-08C Jeans Proxy %", round(jean_rate, 2), 11.80),
        ("Jeans v2 Post Size Return %", round(v2_post, 2), 23.86),
        ("Freeship Bunching [299k,319k) vs [279k,299k)", (fs_above, fs_below), (2024, 1791)),
    ]
    rec_pass = 0
    for name, actual, expected in reconcile:
        ok = (actual == expected)
        if ok:
            rec_pass += 1
        print(f"  - {name}: actual={actual} vs expected={expected} -> {'PASS' if ok else 'FAIL'}")
    assert rec_pass == 10, f"Reconciliation failed: {rec_pass}/10"

    # 3. Verify BG1-BG5 APPROVED Baselines Unchanged (96/96)
    print("\n[3] Verifying BG1-BG5 Baseline Immutability (96/96)...")
    snap = json.loads((BASE / "reports/aud07_baseline_hashes_snapshot.json").read_text(encoding="utf-8"))
    c1 = sum(sha256_file(BASE / it["path"]) == it["sha256"] for g in snap["groups"].values() for it in g)
    p3m = json.loads((BASE / "data/cleaned/phase3_ckpt03/BG3_2_phase3_ckpt03_run_manifest.json").read_text(encoding="utf-8"))
    p3_items = [info for grp in ["modified_tables", "passthrough_tables", "preagg_contract_tables"] for info in p3m.get(grp, {}).values()]
    c2 = sum(sha256_file(BASE / i["output_file"]) == i["output_sha256"] for i in p3_items)

    bt = chr(96)
    pat = re.compile(r"\|\s*" + bt + r"([^" + bt + r"]+)" + bt + r"\s*\|\s*" + bt + r"[0-9,]+" + bt + r"\s*\|\s*" + bt + r"([0-9a-f]{64})" + bt + r"\s*\|")
    p4 = pat.findall((BASE / "D_Advanced_Analytics/VERSION_HISTORY.md").read_text(encoding="utf-8"))
    c3 = sum(sha256_file(BASE / p) == h for p, h in p4)
    p5 = pat.findall((BASE / "E_Business_Diagnostics/VERSION_HISTORY.md").read_text(encoding="utf-8"))
    c4 = sum(sha256_file(BASE / p) == h for p, h in p5)
    tot_base = c1 + c2 + c3 + c4
    print(f"  - BG1+B1-B2.4: {c1}/41 | Phase3: {c2}/13 | BG4: {c3}/22 | BG5: {c4}/20 | TOTAL: {tot_base}/96")
    assert tot_base == 96, f"Baseline mismatch: {tot_base}/96"

    # 4. Compute SHA-256 for all BG6 Deliverables
    print("\n[4] BG6 Deliverables SHA-256:")
    bg6_files = [
        ".streamlit/config.toml",
        "F_Dashboard/app.py",
        "F_Dashboard/data_loader.py",
        "F_Dashboard/attribution_dashboard/view.py",
        "F_Dashboard/funnel_dashboard/view.py",
        "F_Dashboard/returns_dashboard/view.py",
        "F_Dashboard/returns_dashboard/freeship_bins_2024_2025.csv",
        "F_Dashboard/BG6_dashboard_user_guide.md",
        "F_Dashboard/reconciliation/BG6_reconciliation_report.md",
        "F_Dashboard/reconciliation/bg6_test_and_reconcile.py",
    ]
    for rp in bg6_files:
        p = BASE / rp
        assert p.exists() and p.stat().st_size > 0, f"Missing BG6 file: {rp}"
        print(f"  | `{rp}` | `{p.stat().st_size:,}` | `{sha256_file(p)}` |")

    # 5. Verify G_AI_Agent (BG7) untouched
    g_dir = BASE / "G_AI_Agent"
    g_files = [p for p in g_dir.rglob("*") if p.is_file() and p.name.upper() != "README.MD"] if g_dir.exists() else []
    print(f"\n[5] G_AI_Agent (BG7) non-README files: {len(g_files)} (Expected 0)")
    assert len(g_files) == 0

    print("\nBG6 TEST, RECONCILIATION & INTEGRITY CHECK: PASS")


if __name__ == "__main__":
    main()
