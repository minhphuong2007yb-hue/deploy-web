import hashlib
import json
from datetime import datetime
from pathlib import Path

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")

DELIVERABLE_GROUPS = {
    "BG1_v1_1_2": [
        "A_Planning/v1.1.2/BG1_analysis_plan_v1.1.2.md",
        "A_Planning/v1.1.1/Q3_claims_reference.md",
        "A_Planning/v1.1.1/BG1_KPI_validation_summary.md",
        "A_Planning/v1.1.1/BG1_final_review_v1.1.1.md",
        "A_Planning/v1.1/BG1_KPI_dictionary_v1.1.csv",
        "A_Planning/v1.1/BG1_market_research_v1.1.md",
        "A_Planning/v1.1/BG1_return_reason_sample_analysis_v1.1.md",
        "A_Planning/v1.1/BG1_risk_and_assumption_register_v1.1.md",
        "A_Planning/v1.1/BG1_independent_audit_report_v1.1.md",
    ],
    "B1": [
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_data_profiling_report.md",
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_column_profile.csv",
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_missing_value_report.csv",
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_duplicate_report.csv",
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_identifier_profile.csv",
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_date_time_profile.csv",
        "deliverables/B_Data_Discovery/B1_Data_Profiling/BG2_B1_quality_assessment.csv",
    ],
    "B2_1": [
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.1_Primary_Key_Audit/BG2_B2.1_primary_key_audit_report.md",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.1_Primary_Key_Audit/BG2_B2.1_primary_key_summary.csv",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.1_Primary_Key_Audit/BG2_B2.1_duplicate_key_details.csv",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.1_Primary_Key_Audit/BG2_B2.1_composite_key_analysis.csv",
    ],
    "B2_2_v1_1": [
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_foreign_key_audit_report.md",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_final_audit_review.md",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_referential_integrity.csv",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_orphan_records.csv",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_cardinality_analysis.csv",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_join_fanout_risk.csv",
        "deliverables/B_Data_Discovery/B2_Key_Audit/B2.2_Foreign_Key_Audit/BG2_B2.2_returns_order_items_match.csv",
    ],
    "B2_3_v1_1": [
        "reports/BG2/B2.3/BG2_B2.3_data_reconciliation_report.md",
        "reports/BG2/B2.3/BG2_B2.3_clicks_sessions_reconciliation.csv",
        "reports/BG2/B2.3/BG2_B2.3_sessions_events_reconciliation.csv",
        "reports/BG2/B2.3/BG2_B2.3_purchase_orders_reconciliation.csv",
        "reports/BG2/B2.3/BG2_B2.3_orders_order_items_reconciliation.csv",
        "reports/BG2/B2.3/BG2_B2.3_returns_reconciliation.csv",
        "reports/BG2/B2.3/BG2_B2.3_data_quality_exceptions.csv",
    ],
    "B2_4_v1_1": [
        "reports/BG2/B2.4/BG2_B2.4_customer_journey_report.md",
        "reports/BG2/B2.4/BG2_B2.4_visitor_profile.csv",
        "reports/BG2/B2.4/BG2_B2.4_customer_journey_summary.csv",
        "reports/BG2/B2.4/BG2_B2.4_session_funnel.csv",
        "reports/BG2/B2.4/BG2_B2.4_visitor_funnel.csv",
        "reports/BG2/B2.4/BG2_B2.4_first_order_journey.csv",
        "reports/BG2/B2.4/BG2_B2.4_journey_exceptions.csv",
    ],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    snapshot = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "groups": {},
        "total_files": 0,
        "missing_files": [],
    }
    for grp, rel_paths in DELIVERABLE_GROUPS.items():
        items = []
        for rp in rel_paths:
            p = BASE / rp
            if not p.exists():
                snapshot["missing_files"].append(rp)
                continue
            items.append({
                "path": rp,
                "bytes": p.stat().st_size,
                "sha256": sha256_file(p),
            })
            snapshot["total_files"] += 1
        snapshot["groups"][grp] = items
        print(f"[{grp}] {len(items)}/{len(rel_paths)} files hashed")
        for it in items:
            print(f"  | {it['path']} | {it['bytes']:,} | {it['sha256']} |")

    out_path = BASE / "reports" / "aud07_baseline_hashes_snapshot.json"
    out_path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved snapshot: {out_path} (Total: {snapshot['total_files']}, Missing: {len(snapshot['missing_files'])})")


if __name__ == "__main__":
    main()
