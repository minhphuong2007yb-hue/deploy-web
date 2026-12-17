import csv
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
import pyarrow.parquet as pq

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"
QT_DIR = BASE / "data" / "quarantine"
BG3_2_DIR = BASE / "reports" / "BG3" / "BG3.2"
BG4_REPORT_DIR = BASE / "reports" / "BG4"
LOG_DIR = BASE / "logs" / "BG4"

BG4_REPORT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_lines = [
        "======================================================================",
        "BG4 READINESS CHECK & BG3.2 CKPT-04 INTEGRITY VERIFICATION",
        f"Timestamp: {ts}",
        "Mode: READ-ONLY VERIFICATION (No BG4 analytics executed)",
        "======================================================================",
    ]

    # 1. Verify CKPT-04 deliverables exist & compute SHA-256
    ckpt04_files = [
        BG3_2_DIR / "BG3_2_CKPT04_FINAL_VALIDATION_REPORT.md",
        BG3_2_DIR / "BG3_2_CKPT04_EXCEPTION_CLOSURE_REGISTER.csv",
        BG3_2_DIR / "BG3_2_CKPT04_VALIDATION_METRICS.json",
        BASE / "logs" / "BG3" / "BG3_2_CKPT04_execution_log.txt",
        BG3_2_DIR / "BG3_2_CR05_PREAGGREGATION_CONTRACT.md",
    ]
    log_lines.append("\n[1] CKPT-04 Deliverables & Contract SHA-256:")
    ckpt04_hashes = {}
    for p in ckpt04_files:
        exists = p.exists()
        digest = sha256_file(p) if exists else "MISSING"
        size = p.stat().st_size if exists else 0
        ckpt04_hashes[p.name] = {"exists": exists, "size": size, "sha256": digest}
        log_lines.append(f"  - {p.name}: exists={exists}, size={size}, sha256={digest}")

    # 2. Verify Phase 3 Working Dataset against manifest
    p3_manifest_path = P3_DIR / "BG3_2_phase3_ckpt03_run_manifest.json"
    with open(p3_manifest_path, "r", encoding="utf-8") as f:
        p3_manifest = json.load(f)

    log_lines.append("\n[2] Phase 3 Official Working Dataset Verification (data/cleaned/phase3_ckpt03/):")
    p3_pass = 0
    p3_fail = 0
    p3_tables_summary = []

    # Check main tables + preagg tables in manifest
    manifest_groups = [
        ("modified_tables", p3_manifest.get("modified_tables", {})),
        ("passthrough_tables", p3_manifest.get("passthrough_tables", {})),
        ("preagg_contract_tables", p3_manifest.get("preagg_contract_tables", {})),
    ]
    for grp_name, grp_dict in manifest_groups:
        for tname, info in grp_dict.items():
            fname = info.get("output_file", f"{tname}.parquet")
            fpath = BASE / fname if not Path(fname).is_absolute() else Path(fname)
            if not fpath.exists():
                fpath = P3_DIR / Path(fname).name
            expected_sha = info.get("output_sha256") or info.get("sha256")
            actual_sha = sha256_file(fpath) if fpath.exists() else "MISSING"
            match = (actual_sha == expected_sha)
            if match:
                p3_pass += 1
            else:
                p3_fail += 1
            meta = pq.read_metadata(fpath)
            schema_cols = pq.read_schema(fpath).names
            p3_tables_summary.append({
                "table": tname,
                "group": grp_name,
                "file": fpath.name,
                "rows": meta.num_rows,
                "cols": len(schema_cols),
                "sha_match": match,
            })
            tag = " (PreAgg)" if grp_name == "preagg_contract_tables" else ""
            log_lines.append(
                f"  - {fpath.name}{tag}: rows={meta.num_rows:,}, cols={len(schema_cols)}, sha_match={match}"
            )

    # 3. Verify QT-01..06 presence
    qt_expected = [
        "QT01_sessions_exact_duplicates.parquet",
        "QT01_sessions_exact_duplicates.csv",
        "QT02_events_exact_duplicates.parquet",
        "QT02_events_exact_duplicates.csv",
        "QT03_orders_exact_duplicates.parquet",
        "QT03_orders_exact_duplicates.csv",
        "QT04_order_items_dup_and_qty_conflicts.parquet",
        "QT04_order_items_dup_and_qty_conflicts.csv",
        "QT05_returns_order_items_m2n_keys.parquet",
        "QT05_returns_order_items_m2n_keys.csv",
        "QT06_orders_total_10x_anomalies.parquet",
        "QT06_orders_total_10x_anomalies.csv",
    ]
    qt_ok = sum(1 for q in qt_expected if (QT_DIR / q).exists())
    log_lines.append(f"\n[3] Quarantine Files (QT-01..06): {qt_ok}/{len(qt_expected)} present")

    # 4. Read BG1 KPI Dictionary & summarize statuses
    kpi_path = BASE / "A_Planning" / "v1.1" / "BG1_KPI_dictionary_v1.1.csv"
    kpi_statuses = {}
    kpi_rows = []
    with open(kpi_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            st = row["trang_thai_tinh_toan"].strip()
            kpi_statuses[st] = kpi_statuses.get(st, 0) + 1
            kpi_rows.append((row["kpi_id"], row["ten_tieng_anh"], st))
    log_lines.append(f"\n[4] BG1 KPI Dictionary: {len(kpi_rows)} KPIs parsed")
    for st, cnt in kpi_statuses.items():
        log_lines.append(f"  - {st}: {cnt}")

    # 5. Check D_Advanced_Analytics directory (ensure no BG4 analytics executed)
    d_dir = BASE / "D_Advanced_Analytics"
    d_files = [
        str(p.relative_to(BASE))
        for p in d_dir.rglob("*")
        if p.is_file() and p.name.upper() != "README.MD"
    ] if d_dir.exists() else []
    log_lines.append(f"\n[5] D_Advanced_Analytics non-README analytical files count: {len(d_files)} (Expected 0)")

    # 6. Check 2026-01-01 boundary orders in Phase 3 orders.parquet (read-only metadata/column check)
    orders_tbl = pq.read_table(P3_DIR / "orders.parquet", columns=["order_id", "order_date", "order_status"])
    df_ord = orders_tbl.to_pandas()
    out_of_scope = df_ord[df_ord["order_date"].astype(str).str.startswith("2026-")]
    log_lines.append(
        f"\n[6] CR-07 Query-Layer Filter Check (orders 2026-01-01 preserved in Phase 3): {len(out_of_scope)} rows "
        f"({list(out_of_scope['order_id'])})"
    )

    overall_pass = (
        p3_pass == 13
        and p3_fail == 0
        and qt_ok == len(qt_expected)
        and len(kpi_rows) == 23
        and len(d_files) == 0
        and len(out_of_scope) == 2
    )
    log_lines.append("\n======================================================================")
    log_lines.append(f"BG4 READINESS TECHNICAL CHECK: {'PASS' if overall_pass else 'FAIL'} "
                     f"(Phase 3 SHA match: {p3_pass}/{p3_pass + p3_fail}, QT: {qt_ok}/{len(qt_expected)}, KPIs: {len(kpi_rows)})")
    log_lines.append("BG4 GATE STATUS: NOT_STARTED [LOCKED - Chờ lệnh triển khai & xử lý AUD-07]")
    log_lines.append("======================================================================")

    log_path = LOG_DIR / "BG4_readiness_check_log.txt"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("\n".join(log_lines))


if __name__ == "__main__":
    main()
