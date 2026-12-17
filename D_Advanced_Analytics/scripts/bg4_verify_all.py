import hashlib
import json
from pathlib import Path

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"

BG4_DELIVERABLES = [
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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    # 1. Verify BG4 deliverables
    missing = []
    hashes = []
    for rp in BG4_DELIVERABLES:
        p = BASE / rp
        if not p.exists() or p.stat().st_size == 0:
            missing.append(rp)
        else:
            hashes.append((rp, p.stat().st_size, sha256_file(p)))
    print(f"[1] BG4 Deliverables: {len(hashes)}/{len(BG4_DELIVERABLES)} present & non-empty (missing={len(missing)})")
    for rp, sz, h in hashes:
        print(f"  | `{rp}` | `{sz:,}` | `{h}` |")

    # 2. Verify Phase 3 working dataset untouched (13/13)
    p3_manifest = json.loads((P3_DIR / "BG3_2_phase3_ckpt03_run_manifest.json").read_text(encoding="utf-8"))
    p3_ok = 0
    p3_tot = 0
    for grp in ["modified_tables", "passthrough_tables", "preagg_contract_tables"]:
        for _, info in p3_manifest.get(grp, {}).items():
            p3_tot += 1
            fp = BASE / info["output_file"]
            if sha256_file(fp) == info["output_sha256"]:
                p3_ok += 1
    print(f"\n[2] Phase 3 Dataset Immutability: {p3_ok}/{p3_tot} SHA-256 match")

    # 3. Verify E_Business_Diagnostics untouched (BG5 not started)
    e_dir = BASE / "E_Business_Diagnostics"
    e_files = [str(p.relative_to(BASE)) for p in e_dir.rglob("*") if p.is_file() and p.name.upper() != "README.MD"] if e_dir.exists() else []
    print(f"[3] E_Business_Diagnostics (BG5) non-README files: {len(e_files)} (Expected 0)")

    ok = (len(missing) == 0 and p3_ok == p3_tot and len(e_files) == 0)
    print(f"\nBG4 VERIFICATION: {'PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
