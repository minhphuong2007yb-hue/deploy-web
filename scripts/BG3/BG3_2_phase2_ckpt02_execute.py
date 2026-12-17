# -*- coding: utf-8 -*-
"""
BG3.2 - Phase 2 (CKPT-02) Exact Duplicate Extraction Pipeline (CR-01, CR-02, CR-03)
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Authorization: USER - HITL APPROVED CKPT-02 (16/12/2026 15:25 UTC+7)
Criterion: MIN_SOURCE_ROW_ID_CONTENT_INVARIANT
Scope:
  - Extracts ONLY verified EXACT_FULL_ROW_DUPLICATE extra rows:
      * sessions: 4,000 rows -> QT-01
      * events:   6,000 rows -> QT-02
      * orders:     150 rows -> QT-03
  - Writes Phase 2 working copies to data/cleaned/phase2_ckpt02_dedup/ (leaving phase1_auto_safe 100% untouched).
  - Writes Quarantine files to data/quarantine/ (QT01, QT02, QT03 in Parquet + CSV, plus BG3_quarantine_manifest.csv).
  - Atomic staging: verifies all pre-flight & post-staging invariants (including 100% UNION ALL restore)
    BEFORE committing files; automatically cleans staging and preserves pre-execution state if ANY check fails.
  - Strictly DOES NOT touch CR-04..CR-22, 10 raw CSVs, Phase 0-1 APPROVED, or any locked baseline.
"""

import csv
import datetime
import hashlib
import json
import os
import shutil
import time
import numpy as np
import pandas as pd

BASE_DIR = r"c:\Users\cong chua sofia\Downloads\COOLMATE"
P1_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase1_auto_safe")
P2_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase2_ckpt02_dedup")
Q_DIR = os.path.join(BASE_DIR, "data", "quarantine")
STAGE_P2 = os.path.join(BASE_DIR, "data", "cleaned", "_tmp_stage_phase2_ckpt02")
STAGE_Q = os.path.join(BASE_DIR, "data", "quarantine", "_tmp_stage_qt_ckpt02")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_phase2_ckpt02_execution_log.txt")
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

LOCKED_BASELINES_SHA256 = {
    "reports/BG2/B2.5/BG2_B2.5_external_data_enrichment_report.md": "2adbff6e5e117a90c014a171936fff04c67dc907604b12179a1a0603f03fea00",
    "reports/BG2/B2.5/BG2_B2.5_external_data_catalog.csv": "d47d2ecabf09e125f3f7f6b136a8a4be24ea3f3ec4ab47d330e4eacb48d6ba23",
    "reports/BG2/B2.5/BG2_B2.5_integration_assessment.csv": "684c789232aa5871532e5de0de96a2e4e86efde49652b97afdc2d3ad754786c3",
    "reports/BG2/B2.5/BG2_B2.5_vn_calendar_2024_2025.csv": "a02ba5ad58a8c87d34e486eadfb3e1126b387feecb69d4201060d364ee7be0c0",
    "reports/BG2/B2.6/BG2_B2.6_erd.md": "5efcdb7d6f9f0433dc6b86542a126bfc10c9f630d2682bc7f5e7f93f0ee3c0a1",
    "reports/BG2/B2.6/BG2_B2.6_data_dictionary.csv": "31b74ec73a7aba93ca7fb7972e6531cd5ae4f6655c76d69a1696c6697e583ba0",
    "reports/BG2/B2.6/BG2_B2.6_relationship_register.csv": "bddea8fa01d1bfddd0e42ac277dd400741f90f541297020d713f5cb83e71ae5b",
    "reports/BG2/B2.6/BG2_B2.6_validation_report.md": "679aa9f1b06bd3378223c2dd52084921ff18373a43e2117bd9d9c02bba429262",
    "reports/BG3/BG3.1/BG3_1_CLEANING_RULES_REGISTER.csv": "68b0d336b494692b5bb48bf65cb8f024538c1bfde7a67e0f2f915b660512f9d7",
    "reports/BG3/BG3.1/BG3_1_QUARANTINE_SPEC.md": "71da3bd3234338ffd66237dfe7653ce1ac156a8da7a7f334979d62feef595744",
    "reports/BG3/BG3.1/BG3_1_CLEANING_PLAN.md": "7ed9e62ceb97e6df4992c30d5af695c98f12e12c829188934e9daefa9b41ae5b",
    "reports/BG3/BG3.1/BG3_1_VALIDATION_REPORT.md": "fd738ef7756cc941618b54a0391c84ab3c8b9f6bc5df3b64c75fe743ea188bdc",
    "data/cleaned/phase1_auto_safe/BG3_2_phase1_run_manifest.json": "50577ee84ab701a2d317a87cbdcf78ed554f47c83ca4872d2eccfb4c1cb970d8",
    "data/cleaned/phase1_auto_safe/BG3_2_phase1_validation_metrics.json": "3221477ff8eff2cde929249811680864b397c42267d3e10794d640ea39706e62",
    "reports/BG3/BG3.2/BG3_2_PHASE1_VALIDATION_REPORT.md": "9ef448c1703ce23e5e1e25eb42b5b5c2b4204e140b2753ab27956b1f0631fc6c",
    "reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REVIEW.md": "554301d7a91715c61b8d1cbc42a402e1b5a02bad7d31ea11bfb1c1ecb2dbd1ac",
    "reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REGISTER.csv": "b636b5cdd68662363cbb0ffb0e5af963b06bbf0ff1a97293c21de96141304e91",
}

DEDUP_SPECS = [
    {
        "table": "sessions",
        "key_col": "session_id",
        "rule_id": "CR-01",
        "qt_id": "QT-01",
        "qt_stem": "QT01_sessions_exact_duplicates",
        "exp_before": 1977412,
        "exp_after": 1973412,
        "exp_quar": 4000,
        "raw_cols": ["session_id", "visitor_id", "customer_id", "session_start", "device", "site_version", "traffic_channel", "campaign_id", "landing_page", "pages_viewed"],
    },
    {
        "table": "events",
        "key_col": "event_id",
        "rule_id": "CR-02",
        "qt_id": "QT-02",
        "qt_stem": "QT02_events_exact_duplicates",
        "exp_before": 2309330,
        "exp_after": 2303330,
        "exp_quar": 6000,
        "raw_cols": ["event_id", "session_id", "event_ts", "event_name"],
    },
    {
        "table": "orders",
        "key_col": "order_id",
        "rule_id": "CR-03",
        "qt_id": "QT-03",
        "qt_stem": "QT03_orders_exact_duplicates",
        "exp_before": 65315,
        "exp_after": 65165,
        "exp_quar": 150,
        "raw_cols": ["order_id", "session_id", "customer_id", "order_ts", "subtotal", "discount", "shipping_fee", "total", "payment_method", "order_status"],
    },
]

PASSTHROUGH_TABLES = [
    "campaigns", "ad_daily_spend", "order_items", "products",
    "customers", "returns", "product_reviews", "vn_calendar_2024_2025",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_row_hash(row_values):
    parts = []
    for v in row_values:
        if pd.isna(v):
            parts.append("<NULL>")
        elif isinstance(v, float):
            parts.append(f"{v:.6f}")
        else:
            parts.append(str(v))
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


def cleanup_staging():
    for d in (STAGE_P2, STAGE_Q):
        if os.path.isdir(d):
            shutil.rmtree(d)


def main():
    t0 = time.time()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_id = f"BG3_2_P2_CKPT02_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    hitl_ref = "LOG-27 (USER - HITL APPROVED CKPT-02 2026-12-16 15:25 UTC+7)"
    logs = []

    def log(msg):
        print(msg)
        logs.append(msg)

    def rollback_and_halt(reason):
        cleanup_staging()
        log(f"[FATAL HALT & ROLLBACK] {reason}")
        with open(LOG_PATH, "w", encoding="utf-8") as lf:
            lf.write("\n".join(logs) + "\n")
        raise SystemExit(1)

    log("=" * 90)
    log(f"BG3.2 PHASE 2 (CKPT-02) EXACT DUPLICATE EXTRACTION LOG | Run ID: {run_id}")
    log(f"Timestamp: {now_str} | Authorization: {hitl_ref}")
    log("Criterion: MIN_SOURCE_ROW_ID_CONTENT_INVARIANT | Scope: CR-01/QT-01, CR-02/QT-02, CR-03/QT-03 ONLY")
    log("=" * 90)

    # ------------------------------------------------------------------
    # STEP 1: PRE-FLIGHT BASELINE & INPUT INTEGRITY
    # ------------------------------------------------------------------
    log("\n--- STEP 1: PRE-FLIGHT VERIFICATION ---")
    for rel, exp_h in LOCKED_BASELINES_SHA256.items():
        fp = os.path.join(BASE_DIR, rel)
        if not os.path.exists(fp) or sha256_file(fp) != exp_h:
            rollback_and_halt(f"Locked baseline SHA-256 mismatch: {rel}")
    log(f"[PRE-01] PASS: 17/17 locked baselines verified (BG2 8/8, BG3.1 4/4, Phase1 meta 3/3, CKPT-02 review 2/2)")

    p1_manifest = json.load(open(os.path.join(P1_DIR, "BG3_2_phase1_run_manifest.json"), encoding="utf-8"))
    for tbl, exp_sha in p1_manifest["raw_pre_sha256"].items():
        rf = p1_manifest["tables"][tbl]["raw_file"]
        if sha256_file(os.path.join(BASE_DIR, rf)) != exp_sha:
            rollback_and_halt(f"Raw CSV altered before run: {rf}")
    for tbl, tmeta in p1_manifest["tables"].items():
        if sha256_file(os.path.join(BASE_DIR, tmeta["output_file"])) != tmeta["output_sha256"]:
            rollback_and_halt(f"Phase 1 Parquet altered before run: {tmeta['output_file']}")
    log("[PRE-02] PASS: 10/10 raw CSVs & 11/11 Phase 0-1 Parquet copies verified 100% intact")

    # Verify quarantine has no existing data files
    q_existing = [f for f in os.listdir(Q_DIR) if f.upper() != "README.MD"]
    if q_existing:
        rollback_and_halt(f"data/quarantine/ not empty before CKPT-02 execution: {q_existing}")
    if os.path.exists(P2_DIR):
        rollback_and_halt(f"Target Phase 2 directory already exists: {P2_DIR}")
    log("[PRE-03] PASS: Clean pre-execution state confirmed (0 Quarantine files, no existing Phase 2 dir)")

    # Prepare atomic staging dirs
    cleanup_staging()
    os.makedirs(STAGE_P2, exist_ok=True)
    os.makedirs(STAGE_Q, exist_ok=True)

    # Load CKPT-02 Register for cross-verification
    reg_df = pd.read_csv(os.path.join(BASE_DIR, "reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REGISTER.csv"), dtype=str)

    run_manifest = {
        "run_id": run_id,
        "timestamp_utc7": now_str,
        "hitl_authorization": hitl_ref,
        "retention_criterion": "MIN_SOURCE_ROW_ID_CONTENT_INVARIANT",
        "rules_executed": ["CR-01", "CR-02", "CR-03"],
        "rules_not_executed": [f"CR-{i:02d}" for i in range(4, 8)] + [f"CR-{i:02d}" for i in range(15, 23)],
        "source_phase1_run_id": p1_manifest["run_id"],
        "deduplicated_tables": {},
        "passthrough_tables": {},
        "quarantine_files": [],
    }
    q_manifest_rows = []

    # ------------------------------------------------------------------
    # STEP 2: EXECUTE CR-01, CR-02, CR-03 INTO ATOMIC STAGING
    # ------------------------------------------------------------------
    log("\n--- STEP 2: ATOMIC STAGING EXECUTION (CR-01, CR-02, CR-03) ---")
    for spec in DEDUP_SPECS:
        t_sub = time.time()
        tbl = spec["table"]
        kcol = spec["key_col"]
        raw_cols = spec["raw_cols"]

        src_pq = os.path.join(P1_DIR, f"{tbl}.parquet")
        df = pd.read_parquet(src_pq, engine="pyarrow")
        orig_cols = list(df.columns)
        content_cols = [c for c in orig_cols if c not in ("source_row_id", "source_file_sha256")]

        if len(df) != spec["exp_before"]:
            rollback_and_halt(f"{tbl}: input rows {len(df)} != {spec['exp_before']}")

        # Deterministic sort by (key_col, source_row_id) to guarantee MIN(source_row_id) is first
        # Keep original order preserved in cleaned copy by sorting cleaned back by source_row_id ASC
        df_sorted_key = df.sort_values([kcol, "source_row_id"], kind="mergesort")
        is_extra_sorted = df_sorted_key.duplicated(subset=[kcol], keep="first")

        kept_df = df_sorted_key.loc[~is_extra_sorted].sort_values("source_row_id", kind="mergesort").reset_index(drop=True)
        quar_core_df = df_sorted_key.loc[is_extra_sorted].sort_values("source_row_id", kind="mergesort").reset_index(drop=True)

        if len(kept_df) != spec["exp_after"] or len(quar_core_df) != spec["exp_quar"]:
            rollback_and_halt(f"{tbl}: split counts mismatch kept={len(kept_df)}, quar={len(quar_core_df)}")
        if len(kept_df) + len(quar_core_df) != len(df):
            rollback_and_halt(f"{tbl}: row conservation failed")

        # Verify PK uniqueness & 0 NULL on kept_df
        if int(kept_df[kcol].isna().sum()) != 0 or int(kept_df[kcol].nunique()) != len(kept_df):
            rollback_and_halt(f"{tbl}: Phase 2 kept_df PK not 100% unique/non-null")

        # Build sibling lookup: key -> kept row (for exact content & hash verification)
        kept_idx = kept_df.set_index(kcol)
        sibling_rows = kept_idx.loc[quar_core_df[kcol]].reset_index()

        # STRICT SAFETY CHECK: Every quarantined row MUST be 100% EXACT_FULL_ROW_DUPLICATE across ALL content_cols!
        if not quar_core_df[content_cols].reset_index(drop=True).equals(sibling_rows[content_cols].reset_index(drop=True)):
            rollback_and_halt(f"{tbl}: Content conflict detected between quarantined row and kept sibling! Aborting.")

        # Verify MIN(source_row_id) invariant
        kept_rids = sibling_rows["source_row_id"].astype(np.int64).to_numpy()
        quar_rids = quar_core_df["source_row_id"].astype(np.int64).to_numpy()
        if not bool((kept_rids < quar_rids).all()):
            rollback_and_halt(f"{tbl}: MIN(source_row_id) violated!")

        # Compute canonical SHA-256 original_row_hash for every quarantined row & kept sibling
        q_hashes = [canonical_row_hash(t) for t in quar_core_df[raw_cols].itertuples(index=False, name=None)]
        k_hashes = [canonical_row_hash(t) for t in sibling_rows[raw_cols].itertuples(index=False, name=None)]
        if q_hashes != k_hashes:
            rollback_and_halt(f"{tbl}: SHA-256 original_row_hash != kept_row_hash!")

        # Cross-check exact match against CKPT-02 Register approved by USER
        sub_reg = reg_df[reg_df["table_name"] == tbl].sort_values("quarantine_source_row_id", key=lambda s: s.astype(int)).reset_index(drop=True)
        if not (sub_reg["quarantine_source_row_id"].astype(int).to_numpy() == quar_rids).all():
            rollback_and_halt(f"{tbl}: Quarantined source_row_id set does not match approved CKPT-02 Register!")
        if not (sub_reg["original_row_hash"].to_numpy() == np.array(q_hashes)).all():
            rollback_and_halt(f"{tbl}: Quarantined row hashes do not match approved CKPT-02 Register!")

        # Build Quarantine DataFrame with full 16 BG3.1 audit columns + hash/restore mapping + all Phase 1 columns
        n_q = len(quar_core_df)
        src_sha = p1_manifest["raw_pre_sha256"][tbl]
        key_vals = quar_core_df[kcol].astype(str).tolist()

        meta_df = pd.DataFrame({
            "quarantine_record_id": pd.Series([f"{spec['qt_id']}-{i:06d}" for i in range(1, n_q + 1)], dtype="string"),
            "quarantine_table_id": pd.Series([spec["qt_id"]] * n_q, dtype="string"),
            "rule_id": pd.Series([spec["rule_id"]] * n_q, dtype="string"),
            "source_table": pd.Series([tbl] * n_q, dtype="string"),
            "source_file_sha256": pd.Series([src_sha] * n_q, dtype="string"),
            "source_row_id": pd.Series(quar_rids, dtype="int64"),
            "kept_source_row_id": pd.Series(kept_rids, dtype="int64"),
            "entity_key_value": pd.Series(key_vals, dtype="string"),
            "quarantine_mode": pd.Series(["EXTRACT_DUPLICATE_TO_QUARANTINE"] * n_q, dtype="string"),
            "quarantine_reason_code": pd.Series(["EXACT_FULL_ROW_DUPLICATE"] * n_q, dtype="string"),
            "quarantine_reason_detail": pd.Series(
                [f"Exact 100% full-row duplicate of kept_source_row_id={kr} (criterion=MIN_SOURCE_ROW_ID_CONTENT_INVARIANT)" for kr in kept_rids],
                dtype="string",
            ),
            "original_row_hash": pd.Series(q_hashes, dtype="string"),
            "kept_row_hash": pd.Series(k_hashes, dtype="string"),
            "quarantined_at_utc7": pd.Series([now_str] * n_q, dtype="string"),
            "pipeline_run_id": pd.Series([run_id] * n_q, dtype="string"),
            "restorable_flag": pd.Series([True] * n_q, dtype="bool"),
            "restore_instruction": pd.Series(
                [f"UNION ALL into {tbl} at source_row_id={qr} and sort by source_row_id ASC" for qr in quar_rids],
                dtype="string",
            ),
            "restore_mapping_spec": pd.Series(
                [f"UNION_ALL({tbl}.source_row_id={qr} <- {spec['qt_id']}, sibling_kept={kr})" for qr, kr in zip(quar_rids, kept_rids)],
                dtype="string",
            ),
            "hitl_resolution_status": pd.Series(["APPROVED_KEEP_QUARANTINED"] * n_q, dtype="string"),
            "hitl_decision_ref": pd.Series([hitl_ref] * n_q, dtype="string"),
        })

        # Keep all data columns (excluding duplicate source_row_id/source_file_sha256 already in meta_df)
        data_payload_df = quar_core_df[content_cols].reset_index(drop=True)
        quar_full_df = pd.concat([meta_df, data_payload_df], axis=1)

        # Write staged Phase 2 cleaned Parquet & staged Quarantine Parquet + CSV
        st_p2_pq = os.path.join(STAGE_P2, f"{tbl}.parquet")
        st_q_pq = os.path.join(STAGE_Q, f"{spec['qt_stem']}.parquet")
        st_q_csv = os.path.join(STAGE_Q, f"{spec['qt_stem']}.csv")

        kept_df.to_parquet(st_p2_pq, engine="pyarrow", index=False)
        quar_full_df.to_parquet(st_q_pq, engine="pyarrow", index=False)
        quar_full_df.to_csv(st_q_csv, index=False, encoding="utf-8-sig")

        # IMMEDIATE PRE-COMMIT UNION ALL RESTORE TEST FROM STAGED FILES ON DISK!
        r_kept = pd.read_parquet(st_p2_pq, engine="pyarrow")
        r_quar = pd.read_parquet(st_q_pq, engine="pyarrow")[orig_cols]
        restored = pd.concat([r_kept, r_quar], ignore_index=True).sort_values("source_row_id", kind="mergesort").reset_index(drop=True)
        if not restored.equals(df):
            rollback_and_halt(f"{tbl}: Pre-commit UNION ALL restore test FAILED (restored != Phase 1)!")

        p2_sha = sha256_file(st_p2_pq)
        q_pq_sha = sha256_file(st_q_pq)
        q_csv_sha = sha256_file(st_q_csv)

        fin_vnd = ""
        if tbl == "orders":
            fin_vnd = f"subtotal={float(quar_core_df['subtotal'].sum()):.0f}; total={float(quar_core_df['total'].sum()):.0f}"

        run_manifest["deduplicated_tables"][tbl] = {
            "rule_id": spec["rule_id"],
            "quarantine_target_id": spec["qt_id"],
            "rows_before_phase1": int(len(df)),
            "rows_after_phase2": int(len(kept_df)),
            "rows_quarantined": int(n_q),
            "row_conservation_ok": True,
            "pk_100pct_unique_ok": True,
            "union_all_restore_100pct_ok": True,
            "output_file": f"data/cleaned/phase2_ckpt02_dedup/{tbl}.parquet",
            "output_bytes": os.path.getsize(st_p2_pq),
            "output_sha256": p2_sha,
            "quarantine_parquet": f"data/quarantine/{spec['qt_stem']}.parquet",
            "quarantine_parquet_sha256": q_pq_sha,
            "quarantine_csv": f"data/quarantine/{spec['qt_stem']}.csv",
            "quarantine_csv_sha256": q_csv_sha,
        }
        q_manifest_rows.append({
            "pipeline_run_id": run_id,
            "quarantine_table_id": spec["qt_id"],
            "rule_id": spec["rule_id"],
            "source_table": tbl,
            "quarantine_mode": "EXTRACT_DUPLICATE_TO_QUARANTINE",
            "raw_rows": int(len(df)),
            "cleaned_rows": int(len(kept_df)),
            "extracted_quarantine_rows": int(n_q),
            "row_conservation_equation_ok": "True",
            "union_all_restore_verified": "True",
            "affected_financial_vnd": fin_vnd if fin_vnd else "N/A",
            "source_file_sha256": src_sha,
            "quarantine_parquet_file": f"data/quarantine/{spec['qt_stem']}.parquet",
            "quarantine_parquet_sha256": q_pq_sha,
            "quarantine_csv_file": f"data/quarantine/{spec['qt_stem']}.csv",
            "quarantine_csv_sha256": q_csv_sha,
            "hitl_decision_ref": hitl_ref,
        })
        log(f"  [OK] {tbl:10s} | before={len(df):9,d} -> cleaned={len(kept_df):9,d} + {spec['qt_id']}={n_q:5,d} | PK_unique=True | UNION_ALL_restore=100% | {time.time()-t_sub:.2f}s")

    # ------------------------------------------------------------------
    # STEP 3: COPY 8 UNTOUCHED PASSTHROUGH TABLES (BIT-FOR-BIT IDENTICAL TO PHASE 1)
    # ------------------------------------------------------------------
    log("\n--- STEP 3: PASSTHROUGH COPY OF 8 UNCHANGED TABLES (0 MODIFICATIONS) ---")
    for tbl in PASSTHROUGH_TABLES:
        src = os.path.join(P1_DIR, f"{tbl}.parquet")
        dst = os.path.join(STAGE_P2, f"{tbl}.parquet")
        shutil.copy2(src, dst)
        src_sha = p1_manifest["tables"][tbl]["output_sha256"]
        dst_sha = sha256_file(dst)
        if dst_sha != src_sha:
            rollback_and_halt(f"Passthrough SHA-256 mismatch for {tbl}")
        run_manifest["passthrough_tables"][tbl] = {
            "rows": p1_manifest["tables"][tbl]["working_rows"],
            "identical_to_phase1_sha256": True,
            "output_file": f"data/cleaned/phase2_ckpt02_dedup/{tbl}.parquet",
            "output_bytes": os.path.getsize(dst),
            "output_sha256": dst_sha,
        }
    log(f"  [OK] 8/8 passthrough tables copied bit-for-bit identically to Phase 1 (SHA-256 matched 8/8)")

    # Write BG3_quarantine_manifest.csv & Phase 2 run manifest into staging
    st_q_man = os.path.join(STAGE_Q, "BG3_quarantine_manifest.csv")
    with open(st_q_man, "w", encoding="utf-8-sig", newline="") as qmf:
        w = csv.DictWriter(qmf, fieldnames=list(q_manifest_rows[0].keys()))
        w.writeheader()
        w.writerows(q_manifest_rows)
    run_manifest["quarantine_manifest_csv"] = "data/quarantine/BG3_quarantine_manifest.csv"
    run_manifest["quarantine_manifest_sha256"] = sha256_file(st_q_man)

    st_p2_man = os.path.join(STAGE_P2, "BG3_2_phase2_ckpt02_run_manifest.json")
    with open(st_p2_man, "w", encoding="utf-8") as pmf:
        json.dump(run_manifest, pmf, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # STEP 4: ATOMIC COMMIT (ONLY AFTER ALL STAGED CHECKS PASSED)
    # ------------------------------------------------------------------
    log("\n--- STEP 4: ATOMIC COMMIT TO TARGET DIRECTORIES ---")
    os.rename(STAGE_P2, P2_DIR)
    for fn in os.listdir(STAGE_Q):
        shutil.move(os.path.join(STAGE_Q, fn), os.path.join(Q_DIR, fn))
    os.rmdir(STAGE_Q)
    log(f"  [COMMIT] Phase 2 working copy committed: {os.path.relpath(P2_DIR, BASE_DIR)} (11 Parquet + run manifest)")
    log(f"  [COMMIT] Quarantine files committed:     {os.path.relpath(Q_DIR, BASE_DIR)} (QT01..QT03 Parquet+CSV + BG3_quarantine_manifest.csv)")

    elapsed = time.time() - t0
    log("-" * 90)
    log(f"BG3.2 PHASE 2 (CKPT-02) EXTRACTION COMPLETED | Extracted: 10,150 exact duplicates (4,000 + 6,000 + 150) | Elapsed: {elapsed:.2f}s")
    log("=" * 90)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")


if __name__ == "__main__":
    main()
