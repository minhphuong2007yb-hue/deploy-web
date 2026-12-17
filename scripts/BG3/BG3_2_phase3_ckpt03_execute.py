# -*- coding: utf-8 -*-
"""
BG3.2 - Phase 3 (CKPT-03) Atomic Execution Pipeline (CR-04 OPT-4A, CR-05 OPT-5A, CR-06 OPT-6A)
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Authorization: USER - HITL CONDITIONAL APPROVAL CKPT-03 (16/12/2026 15:41 UTC+7)
Approved Options:
  - CR-04 (OPT-4A): Keep all 122,968 order_items rows; add unique stable order_item_surrogate_id,
                    is_oi_dup_key_review, oi_dup_subtype; Flag-and-Mirror 661 rows (330 groups) -> QT-04.
  - CR-05 (OPT-5A): Flag-and-Mirror all 64 rows (41 order_items + 23 returns) across the 20 multi-valued
                    (order_id, sku, size_normalized) keys -> QT-05; add is_cr05_multivalued_key flag;
                    verify Pre-Aggregation Contract (0 fan-out, 0 refund_amount inflation).
  - CR-06 (OPT-6A): Keep orders.total raw untouched; add total_validated = subtotal - discount + shipping_fee,
                    is_total_10x_anomaly, total_validation_note (explicitly computed, not verified settlement);
                    Flag-and-Mirror 145 orders -> QT-06.
Strict Preservation:
  - Writes Phase 3 working copies to data/cleaned/phase3_ckpt03/ (leaving phase1 & phase2 100% untouched).
  - Writes QT04, QT05, QT06 + BG3_quarantine_manifest_ckpt03.csv to data/quarantine/ (leaving QT01..03 & BG3_quarantine_manifest.csv 100% untouched).
  - Atomic staging with rollback on ANY invariant failure.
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
P3_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase3_ckpt03")
Q_DIR = os.path.join(BASE_DIR, "data", "quarantine")
STAGE_P3 = os.path.join(BASE_DIR, "data", "cleaned", "_tmp_stage_phase3_ckpt03")
STAGE_Q3 = os.path.join(BASE_DIR, "data", "quarantine", "_tmp_stage_qt_ckpt03")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_phase3_ckpt03_execution_log.txt")
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

LOCKED_23_SHA256 = {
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
    "data/cleaned/phase2_ckpt02_dedup/BG3_2_phase2_ckpt02_run_manifest.json": "0ea0b3d0211c38125864c6726631ef0cbc4f1c3f22e9cefae72ddddecbc21615",
    "data/cleaned/phase2_ckpt02_dedup/BG3_2_phase2_ckpt02_validation_metrics.json": "454e4dae1dc2342ef0a2c0dc336ea0cb0e8d1fdfe26fe8eed3514c19660846f4",
    "reports/BG3/BG3.2/BG3_2_PHASE2_CKPT02_EXECUTION_REPORT.md": "4bfcdc24fcfd2c5a371a18c3ecf521508b2d736b0ee0b7432061e3d918e45660",
    "data/quarantine/BG3_quarantine_manifest.csv": "1e93add7f1cc7c3a5c9775dbaa1e64c7fa431ea8a146e114365488535430d1f7",
    "reports/BG3/BG3.2/BG3_2_CKPT03_QUANTITY_ORDER_VALUE_REVIEW.md": "99f2ae09b791fe767978c4ad02f041e6825b368ddb022a9e0fc306963e2f77a3",
    "reports/BG3/BG3.2/BG3_2_CKPT03_EXCEPTION_REGISTER.csv": "b84502dbea0523044010fafdf65245de55cb81cca321dc772cf559a20b934d41",
}

OI_RAW_COLS = ["order_id", "sku", "size", "qty", "unit_price"]
ORD_RAW_COLS = ["order_id", "session_id", "customer_id", "order_ts", "subtotal", "discount", "shipping_fee", "total", "payment_method", "order_status"]
RET_RAW_COLS = ["return_id", "order_id", "sku", "size", "return_date", "reason_text", "refund_amount"]

PASSTHROUGH_8 = [
    "campaigns", "ad_daily_spend", "sessions", "events",
    "products", "customers", "product_reviews", "vn_calendar_2024_2025",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_row_hash(vals):
    parts = []
    for v in vals:
        if pd.isna(v):
            parts.append("<NULL>")
        elif isinstance(v, float):
            parts.append(f"{v:.6f}")
        else:
            parts.append(str(v))
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


def cleanup_staging():
    for d in (STAGE_P3, STAGE_Q3):
        if os.path.isdir(d):
            shutil.rmtree(d)


def build_flag_mirror_qt(df_sub, qt_id, rule_id, src_tbl, src_sha, key_series, reason_code_series, reason_detail_series, raw_cols, now_str, run_id, hitl_ref):
    n = len(df_sub)
    rids = df_sub["source_row_id"].astype(np.int64).tolist()
    hashes = [canonical_row_hash(t) for t in df_sub[raw_cols].itertuples(index=False, name=None)]
    meta = pd.DataFrame({
        "quarantine_record_id": pd.Series([f"{qt_id}-{i:06d}" for i in range(1, n + 1)], dtype="string"),
        "quarantine_table_id": pd.Series([qt_id] * n, dtype="string"),
        "rule_id": pd.Series([rule_id] * n, dtype="string"),
        "source_table": pd.Series([src_tbl] * n, dtype="string"),
        "source_file_sha256": pd.Series([src_sha] * n, dtype="string"),
        "source_row_id": pd.Series(rids, dtype="int64"),
        "entity_key_value": pd.Series(list(key_series), dtype="string"),
        "quarantine_mode": pd.Series(["FLAG_AND_MIRROR_NO_DELETE"] * n, dtype="string"),
        "quarantine_reason_code": pd.Series(list(reason_code_series), dtype="string"),
        "quarantine_reason_detail": pd.Series(list(reason_detail_series), dtype="string"),
        "original_row_hash": pd.Series(hashes, dtype="string"),
        "quarantined_at_utc7": pd.Series([now_str] * n, dtype="string"),
        "pipeline_run_id": pd.Series([run_id] * n, dtype="string"),
        "restorable_flag": pd.Series([True] * n, dtype="bool"),
        "restore_instruction": pd.Series(
            [f"NO_DELETE_MIRROR: row remains in {src_tbl} at source_row_id={r}; drop Phase 3 derived/flag columns to revert to Phase 2" for r in rids],
            dtype="string",
        ),
        "restore_mapping_spec": pd.Series(
            [f"IN_PLACE_RETAINED({src_tbl}.source_row_id={r}, mirror={qt_id})" for r in rids],
            dtype="string",
        ),
        "hitl_resolution_status": pd.Series(["APPROVED_FLAG_AND_MIRROR"] * n, dtype="string"),
        "hitl_decision_ref": pd.Series([hitl_ref] * n, dtype="string"),
    })
    payload_cols = [c for c in df_sub.columns if c not in ("source_row_id", "source_file_sha256")]
    return pd.concat([meta, df_sub[payload_cols].reset_index(drop=True)], axis=1)


def main():
    t0 = time.time()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_id = f"BG3_2_P3_CKPT03_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    hitl_ref = "LOG-29 (USER - HITL CONDITIONAL APPROVAL CKPT-03: OPT-4A, OPT-5A, OPT-6A | 2026-12-16 15:41 UTC+7)"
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

    log("=" * 92)
    log(f"BG3.2 PHASE 3 (CKPT-03) ATOMIC EXECUTION LOG | Run ID: {run_id}")
    log(f"Timestamp: {now_str}")
    log(f"Authorization: {hitl_ref}")
    log("=" * 92)

    # ------------------------------------------------------------------
    # STEP 1: PRE-FLIGHT IMMUTABILITY CHECK ON ALL 61 LOCKED FILES
    # ------------------------------------------------------------------
    log("\n--- STEP 1: PRE-FLIGHT VERIFICATION (61 LOCKED ASSETS) ---")
    p1_man = json.load(open(os.path.join(P1_DIR, "BG3_2_phase1_run_manifest.json"), encoding="utf-8"))
    p2_man = json.load(open(os.path.join(P2_DIR, "BG3_2_phase2_ckpt02_run_manifest.json"), encoding="utf-8"))

    for rel, exp_h in LOCKED_23_SHA256.items():
        fp = os.path.join(BASE_DIR, rel)
        if not os.path.exists(fp) or sha256_file(fp) != exp_h:
            rollback_and_halt(f"Locked doc/manifest SHA-256 mismatch: {rel}")
    for tbl, h in p1_man["raw_pre_sha256"].items():
        rf = p1_man["tables"][tbl]["raw_file"]
        if sha256_file(os.path.join(BASE_DIR, rf)) != h:
            rollback_and_halt(f"Raw CSV altered: {rf}")
    for tbl, m in p1_man["tables"].items():
        if sha256_file(os.path.join(BASE_DIR, m["output_file"])) != m["output_sha256"]:
            rollback_and_halt(f"Phase 1 Parquet altered: {m['output_file']}")
    for grp in ("deduplicated_tables", "passthrough_tables"):
        for tbl, m in p2_man[grp].items():
            if sha256_file(os.path.join(BASE_DIR, m["output_file"])) != m["output_sha256"]:
                rollback_and_halt(f"Phase 2 Parquet altered: {m['output_file']}")
    for tbl, m in p2_man["deduplicated_tables"].items():
        if sha256_file(os.path.join(BASE_DIR, m["quarantine_parquet"])) != m["quarantine_parquet_sha256"]:
            rollback_and_halt(f"QT01..03 Parquet altered: {m['quarantine_parquet']}")
        if sha256_file(os.path.join(BASE_DIR, m["quarantine_csv"])) != m["quarantine_csv_sha256"]:
            rollback_and_halt(f"QT01..03 CSV altered: {m['quarantine_csv']}")
    if os.path.exists(P3_DIR):
        rollback_and_halt(f"Target Phase 3 directory already exists: {P3_DIR}")
    log("[PRE-01] PASS: 61/61 pre-existing files verified 100% SHA-256 intact (10 raw + 11 P1 + 11 P2 + 6 QT01..03 + 23 baselines)")

    cleanup_staging()
    os.makedirs(STAGE_P3, exist_ok=True)
    os.makedirs(STAGE_Q3, exist_ok=True)

    # Load Phase 2 tables needed for CR-04, CR-05, CR-06
    oi_p2 = pd.read_parquet(os.path.join(P2_DIR, "order_items.parquet"), engine="pyarrow")
    od_p2 = pd.read_parquet(os.path.join(P2_DIR, "orders.parquet"), engine="pyarrow")
    rt_p2 = pd.read_parquet(os.path.join(P2_DIR, "returns.parquet"), engine="pyarrow")

    oi_p2_cols = list(oi_p2.columns)
    od_p2_cols = list(od_p2.columns)
    rt_p2_cols = list(rt_p2.columns)

    oi = oi_p2.copy()
    od = od_p2.copy()
    rt = rt_p2.copy()

    # ------------------------------------------------------------------
    # STEP 2: CR-04 (OPT-4A) & CR-05 (OPT-5A) ON ORDER_ITEMS & RETURNS
    # ------------------------------------------------------------------
    log("\n--- STEP 2: EXECUTING CR-04 (OPT-4A) & CR-05 (OPT-5A) ---")
    if len(oi) != 122968:
        rollback_and_halt(f"order_items row count {len(oi)} != 122968")

    # CR-04 (OPT-4A): Stable, deterministic surrogate key matching 1-based source_row_id
    if not bool((oi["source_row_id"].to_numpy() == np.arange(1, len(oi) + 1, dtype=np.int64)).all()):
        rollback_and_halt("order_items source_row_id is not 1..122968!")
    oi["order_item_surrogate_id"] = oi["source_row_id"].astype("int64")

    # Classify duplicate (order_id, sku, size_normalized) groups in order_items
    norm_key = ["order_id", "sku", "size_normalized"]
    g_stats = oi.groupby(norm_key, sort=False).agg(
        g_rows=("qty", "size"),
        u_qty=("qty", "nunique"),
        u_raw_size=("size", "nunique"),
    )
    dup_g = g_stats[g_stats["g_rows"] > 1].copy()
    if len(dup_g) != 330:
        rollback_and_halt(f"Expected 330 CR-04 duplicate groups, got {len(dup_g)}")

    def classify_cr04(row):
        if row["u_qty"] == 1:
            return "CR04A_EXACT_FULL_ROW_DUP"
        elif row["u_raw_size"] == 1:
            return "CR04B_SAME_KEY_DIFF_QTY_RAW"
        else:
            return "CR04B_CASE_COLLISION_DIFF_QTY"

    dup_g["subtype"] = dup_g.apply(classify_cr04, axis=1)
    subtype_map = dup_g["subtype"].to_dict()

    oi_keys_series = list(zip(oi["order_id"], oi["sku"], oi["size_normalized"]))
    oi_subtypes = [subtype_map.get(k, "NONE") for k in oi_keys_series]
    oi["is_oi_dup_key_review"] = pd.Series([st != "NONE" for st in oi_subtypes], dtype="bool")
    oi["oi_dup_subtype"] = pd.Series(oi_subtypes, dtype="string")

    if int(oi["is_oi_dup_key_review"].sum()) != 661:
        rollback_and_halt(f"Expected 661 flagged CR-04 rows, got {int(oi['is_oi_dup_key_review'].sum())}")

    # CR-05 (OPT-5A): Identify 20 multi-valued keys between order_items & returns
    rt["size_normalized"] = rt["size"].str.strip().str.upper().astype("string")
    oi_k_cnt = oi.groupby(norm_key).size()
    rt_k_cnt = rt.groupby(norm_key).size()
    common_kc = rt_k_cnt.to_frame("ret_rows").join(oi_k_cnt.to_frame("oi_rows"), how="left")
    if int(common_kc["oi_rows"].isna().sum()) != 0:
        rollback_and_halt("Unmatched return composite key after size_normalized!")

    multival_kc = common_kc[(common_kc["oi_rows"] > 1) | (common_kc["ret_rows"] > 1)].copy()
    if len(multival_kc) != 20:
        rollback_and_halt(f"Expected 20 CR-05 multi-valued keys, got {len(multival_kc)}")

    def classify_cr05(row):
        if row["oi_rows"] > 1 and row["ret_rows"] > 1:
            return "CR05_SHARED_M2N_KEY"
        elif row["oi_rows"] > 1:
            return "CR05_MULTI_OI_SINGLE_RETURN"
        else:
            return "CR05_SINGLE_OI_MULTI_RETURN"

    multival_kc["cr05_type"] = multival_kc.apply(classify_cr05, axis=1)
    cr05_map = multival_kc["cr05_type"].to_dict()

    oi_cr05_types = [cr05_map.get(k, "NONE") for k in oi_keys_series]
    rt_keys_series = list(zip(rt["order_id"], rt["sku"], rt["size_normalized"]))
    rt_cr05_types = [cr05_map.get(k, "NONE") for k in rt_keys_series]

    oi["is_cr05_multivalued_key"] = pd.Series([t != "NONE" for t in oi_cr05_types], dtype="bool")
    rt["is_cr05_multivalued_key"] = pd.Series([t != "NONE" for t in rt_cr05_types], dtype="bool")

    # Build QT-04 (661 order_items rows across 330 CR-04 groups, FLAG_AND_MIRROR_NO_DELETE)
    oi_qt04_sub = oi.loc[oi["is_oi_dup_key_review"]].sort_values("source_row_id").reset_index(drop=True)
    qt04_keys = oi_qt04_sub["order_id"] + "|" + oi_qt04_sub["sku"] + "|" + oi_qt04_sub["size_normalized"]
    qt04_reasons = oi_qt04_sub["oi_dup_subtype"]
    qt04_details = [
        f"OPT-4A Flag-and-Mirror: {st} on ({oid},{sku},raw_size={rsz},norm={nsz},qty={q},price={up:.0f}); surrogate_id={sid}"
        for st, oid, sku, rsz, nsz, q, up, sid in zip(
            oi_qt04_sub["oi_dup_subtype"], oi_qt04_sub["order_id"], oi_qt04_sub["sku"],
            oi_qt04_sub["size"], oi_qt04_sub["size_normalized"], oi_qt04_sub["qty"],
            oi_qt04_sub["unit_price"], oi_qt04_sub["order_item_surrogate_id"]
        )
    ]
    qt04_df = build_flag_mirror_qt(
        oi_qt04_sub, "QT-04", "CR-04", "order_items", p1_man["raw_pre_sha256"]["order_items"],
        qt04_keys, qt04_reasons, qt04_details, OI_RAW_COLS, now_str, run_id, hitl_ref
    )

    # Build QT-05 (all order_items & returns rows belonging to the 20 multi-valued keys, FLAG_AND_MIRROR_NO_DELETE)
    oi_qt05_sub = oi.loc[oi["is_cr05_multivalued_key"]].sort_values("source_row_id").reset_index(drop=True)
    rt_qt05_sub = rt.loc[rt["is_cr05_multivalued_key"]].sort_values("source_row_id").reset_index(drop=True)

    qt05_oi_part = build_flag_mirror_qt(
        oi_qt05_sub, "QT-05", "CR-05", "order_items", p1_man["raw_pre_sha256"]["order_items"],
        oi_qt05_sub["order_id"] + "|" + oi_qt05_sub["sku"] + "|" + oi_qt05_sub["size_normalized"],
        [cr05_map[(o, s, z)] for o, s, z in zip(oi_qt05_sub["order_id"], oi_qt05_sub["sku"], oi_qt05_sub["size_normalized"])],
        [f"OPT-5A order_items side of multi-valued return key; must pre-aggregate before JOIN returns (qty={q}, price={p:.0f})" for q, p in zip(oi_qt05_sub["qty"], oi_qt05_sub["unit_price"])],
        OI_RAW_COLS, now_str, run_id, hitl_ref
    )
    qt05_rt_part = build_flag_mirror_qt(
        rt_qt05_sub, "QT-05", "CR-05", "returns", p1_man["raw_pre_sha256"]["returns"],
        rt_qt05_sub["order_id"] + "|" + rt_qt05_sub["sku"] + "|" + rt_qt05_sub["size_normalized"],
        [cr05_map[(o, s, z)] for o, s, z in zip(rt_qt05_sub["order_id"], rt_qt05_sub["sku"], rt_qt05_sub["size_normalized"])],
        [f"OPT-5A returns side of multi-valued key (return_id={rid}, refund={rf:.0f}); must pre-aggregate before JOIN order_items" for rid, rf in zip(rt_qt05_sub["return_id"], rt_qt05_sub["refund_amount"])],
        RET_RAW_COLS, now_str, run_id, hitl_ref
    )
    # Harmonize QT-05 combined mirror table with explicit side_payload_json + common audit columns
    common_audit_cols = [
        "quarantine_record_id", "quarantine_table_id", "rule_id", "source_table",
        "source_file_sha256", "source_row_id", "entity_key_value", "quarantine_mode",
        "quarantine_reason_code", "quarantine_reason_detail", "original_row_hash",
        "quarantined_at_utc7", "pipeline_run_id", "restorable_flag", "restore_instruction",
        "restore_mapping_spec", "hitl_resolution_status", "hitl_decision_ref",
        "order_id", "sku", "size", "size_normalized",
    ]
    qt05_oi_std = qt05_oi_part[common_audit_cols].copy()
    qt05_oi_std["order_item_qty"] = oi_qt05_sub["qty"].astype("Int64")
    qt05_oi_std["order_item_unit_price"] = oi_qt05_sub["unit_price"].astype("float64")
    qt05_oi_std["return_id"] = pd.Series([pd.NA] * len(qt05_oi_std), dtype="string")
    qt05_oi_std["refund_amount"] = pd.Series([np.nan] * len(qt05_oi_std), dtype="float64")

    qt05_rt_std = qt05_rt_part[common_audit_cols].copy()
    qt05_rt_std["order_item_qty"] = pd.Series([pd.NA] * len(qt05_rt_std), dtype="Int64")
    qt05_rt_std["order_item_unit_price"] = pd.Series([np.nan] * len(qt05_rt_std), dtype="float64")
    qt05_rt_std["return_id"] = rt_qt05_sub["return_id"].astype("string")
    qt05_rt_std["refund_amount"] = rt_qt05_sub["refund_amount"].astype("float64")

    qt05_df = pd.concat([qt05_oi_std, qt05_rt_std], ignore_index=True)
    qt05_df["quarantine_record_id"] = pd.Series([f"QT-05-{i:06d}" for i in range(1, len(qt05_df) + 1)], dtype="string")

    # Verify Pre-Aggregation Contract in-memory right now!
    oi_preagg = oi.groupby(norm_key, as_index=False).agg(
        oi_line_rows=("order_item_surrogate_id", "size"),
        oi_total_qty=("qty", "sum"),
        oi_unit_price=("unit_price", "first"),
        oi_gross_item_amount=("qty", lambda s: 0.0),  # replaced below
        oi_surrogate_ids=("order_item_surrogate_id", lambda s: "|".join(s.astype(str))),
    )
    oi_preagg["oi_gross_item_amount"] = oi_preagg["oi_total_qty"] * oi_preagg["oi_unit_price"]

    rt_preagg = rt.groupby(norm_key, as_index=False).agg(
        return_record_count=("return_id", "size"),
        total_refund_amount=("refund_amount", "sum"),
        return_ids=("return_id", lambda s: "|".join(s.astype(str))),
    )
    contract_join = rt_preagg.merge(oi_preagg, on=norm_key, how="left")
    if len(contract_join) != len(rt_preagg) or float(contract_join["total_refund_amount"].sum()) != float(rt["refund_amount"].sum()):
        rollback_and_halt("CR-05 Pre-Aggregation Contract verification FAILED (fan-out or refund drift)!")

    log(f"  [CR-04 OPT-4A] order_items rows={len(oi):,d} (0 deleted) | surrogate_id=1..{len(oi):,d} unique | QT-04 mirrored={len(qt04_df)} rows (330 groups)")
    log(f"  [CR-05 OPT-5A] multi-valued keys=20 | QT-05 mirrored={len(qt05_df)} rows ({len(qt05_oi_std)} oi + {len(qt05_rt_std)} ret) | Pre-Agg Contract: {len(contract_join):,d} keys, fanout=0, refund={contract_join['total_refund_amount'].sum():,.0f} VND (inflation=0)")

    # ------------------------------------------------------------------
    # STEP 3: CR-06 (OPT-6A) ON ORDERS
    # ------------------------------------------------------------------
    log("\n--- STEP 3: EXECUTING CR-06 (OPT-6A) ON ORDERS ---")
    if len(od) != 65165:
        rollback_and_halt(f"orders row count {len(od)} != 65165")

    expected_1x = (od["subtotal"] - od["discount"] + od["shipping_fee"]).astype("float64")
    is_10x = (od["total"] == 10.0 * expected_1x)
    is_1x = (od["total"] == expected_1x)
    if int(is_10x.sum()) != 145 or int(is_1x.sum()) != 65020:
        rollback_and_halt(f"Unexpected CR-06 formula split: 1x={int(is_1x.sum())}, 10x={int(is_10x.sum())}")

    # Keep orders.total 100% untouched! Add total_validated, is_total_10x_anomaly, total_validation_note
    od["total_validated"] = expected_1x
    od["is_total_10x_anomaly"] = is_10x.astype("bool")
    od["total_validation_note"] = pd.Series(
        np.where(
            is_10x,
            "COMPUTED_FORMULA_1X_NOT_VERIFIED_CASH_SETTLEMENT (raw total = 10x formula)",
            "EXACT_1X_FORMULA_MATCH (raw total == subtotal - discount + shipping_fee)",
        ),
        dtype="string",
    )

    od_qt06_sub = od.loc[od["is_total_10x_anomaly"]].sort_values("source_row_id").reset_index(drop=True)
    qt06_details = [
        f"OPT-6A Flag-and-Mirror: raw_total={rtot:.0f} == 10 * total_validated({tv:.0f}); delta=-{rtot-tv:.0f} VND; total_validated is computed formula value, NOT verified gateway/COD cash settlement"
        for rtot, tv in zip(od_qt06_sub["total"], od_qt06_sub["total_validated"])
    ]
    qt06_df = build_flag_mirror_qt(
        od_qt06_sub, "QT-06", "CR-06", "orders", p1_man["raw_pre_sha256"]["orders"],
        od_qt06_sub["order_id"], ["ORDER_TOTAL_10X_ANOMALY"] * len(od_qt06_sub),
        qt06_details, ORD_RAW_COLS, now_str, run_id, hitl_ref
    )
    log(f"  [CR-06 OPT-6A] orders rows={len(od):,d} (raw total untouched) | 10x flagged={len(qt06_df)} -> QT-06 | SUM(total_validated)={od['total_validated'].sum():,.0f} VND")

    # ------------------------------------------------------------------
    # STEP 4: STAGE ALL FILES & VERIFY IN-PLACE REVERSIBILITY BEFORE COMMIT
    # ------------------------------------------------------------------
    log("\n--- STEP 4: STAGING & PRE-COMMIT REVERSIBILITY VERIFICATION ---")
    # Verify dropping new Phase 3 columns reproduces Phase 2 DataFrames 100% bit-for-bit!
    if not oi[oi_p2_cols].equals(oi_p2):
        rollback_and_halt("order_items base Phase 2 columns altered!")
    if not od[od_p2_cols].equals(od_p2):
        rollback_and_halt("orders base Phase 2 columns altered!")
    if not rt[rt_p2_cols].equals(rt_p2):
        rollback_and_halt("returns base Phase 2 columns altered!")

    # Write modified Phase 3 tables + Pre-Aggregated Contract reference Parquet tables
    oi_out = os.path.join(STAGE_P3, "order_items.parquet")
    od_out = os.path.join(STAGE_P3, "orders.parquet")
    rt_out = os.path.join(STAGE_P3, "returns.parquet")
    oi_pre_out = os.path.join(STAGE_P3, "order_items_preagg_by_sku_size.parquet")
    rt_pre_out = os.path.join(STAGE_P3, "returns_preagg_by_sku_size.parquet")

    oi.to_parquet(oi_out, engine="pyarrow", index=False)
    od.to_parquet(od_out, engine="pyarrow", index=False)
    rt.to_parquet(rt_out, engine="pyarrow", index=False)
    oi_preagg.to_parquet(oi_pre_out, engine="pyarrow", index=False)
    rt_preagg.to_parquet(rt_pre_out, engine="pyarrow", index=False)

    # Copy 8 passthrough tables bit-for-bit from Phase 2
    pt_meta = {}
    for tbl in PASSTHROUGH_8:
        src = os.path.join(P2_DIR, f"{tbl}.parquet")
        dst = os.path.join(STAGE_P3, f"{tbl}.parquet")
        shutil.copy2(src, dst)
        exp_sha = (
            p2_man["deduplicated_tables"][tbl]["output_sha256"]
            if tbl in p2_man["deduplicated_tables"]
            else p2_man["passthrough_tables"][tbl]["output_sha256"]
        )
        act_sha = sha256_file(dst)
        if act_sha != exp_sha:
            rollback_and_halt(f"Passthrough SHA-256 drift on {tbl}")
        pt_meta[tbl] = {
            "rows": int(pd.read_parquet(dst, columns=["source_row_id"]).shape[0]),
            "identical_to_phase2_sha256": True,
            "output_file": f"data/cleaned/phase3_ckpt03/{tbl}.parquet",
            "output_bytes": os.path.getsize(dst),
            "output_sha256": act_sha,
        }

    # Write QT-04, QT-05, QT-06 Parquet & CSV + non-destructive BG3_quarantine_manifest_ckpt03.csv
    qt_specs = [
        ("QT-04", "CR-04", "order_items", "QT04_order_items_dup_and_qty_conflicts", qt04_df, len(oi), "0 (all 122,968 rows retained; -76,860,000 avoided)"),
        ("QT-05", "CR-05", "order_items,returns", "QT05_returns_order_items_m2n_keys", qt05_df, len(oi) + len(rt), "0 (Pre-Agg Contract prevents +6,668,000 fan-out)"),
        ("QT-06", "CR-06", "orders", "QT06_orders_total_10x_anomalies", qt06_df, len(od), "raw_total_145=949,170,000; total_validated_145=94,917,000; computed_delta=-854,253,000"),
    ]
    qt_man_rows = []
    qt_meta_dict = {}
    for qtid, rid, stbl, stem, qdf, base_n, fin_note in qt_specs:
        qpq = os.path.join(STAGE_Q3, f"{stem}.parquet")
        qcsv = os.path.join(STAGE_Q3, f"{stem}.csv")
        qdf.to_parquet(qpq, engine="pyarrow", index=False)
        qdf.to_csv(qcsv, index=False, encoding="utf-8-sig")
        pq_sha = sha256_file(qpq)
        csv_sha = sha256_file(qcsv)
        qt_meta_dict[qtid] = {
            "rule_id": rid,
            "source_table": stbl,
            "mode": "FLAG_AND_MIRROR_NO_DELETE",
            "mirrored_rows": int(len(qdf)),
            "deleted_from_main_rows": 0,
            "parquet_file": f"data/quarantine/{stem}.parquet",
            "parquet_sha256": pq_sha,
            "csv_file": f"data/quarantine/{stem}.csv",
            "csv_sha256": csv_sha,
        }
        qt_man_rows.append({
            "pipeline_run_id": run_id,
            "quarantine_table_id": qtid,
            "rule_id": rid,
            "source_table": stbl,
            "quarantine_mode": "FLAG_AND_MIRROR_NO_DELETE",
            "phase2_input_rows": base_n,
            "phase3_retained_rows": base_n,
            "extracted_deleted_rows": 0,
            "mirrored_quarantine_rows": int(len(qdf)),
            "row_conservation_equation_ok": "True",
            "in_place_reversible_verified": "True",
            "financial_note_vnd": fin_note,
            "quarantine_parquet_file": f"data/quarantine/{stem}.parquet",
            "quarantine_parquet_sha256": pq_sha,
            "quarantine_csv_file": f"data/quarantine/{stem}.csv",
            "quarantine_csv_sha256": csv_sha,
            "hitl_decision_ref": hitl_ref,
        })

    q3_man_path = os.path.join(STAGE_Q3, "BG3_quarantine_manifest_ckpt03.csv")
    with open(q3_man_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qt_man_rows[0].keys()))
        w.writeheader()
        w.writerows(qt_man_rows)

    run_manifest = {
        "run_id": run_id,
        "timestamp_utc7": now_str,
        "hitl_authorization": hitl_ref,
        "approved_options": {"CR-04": "OPT-4A", "CR-05": "OPT-5A", "CR-06": "OPT-6A"},
        "rules_executed": ["CR-04", "CR-05", "CR-06"],
        "rules_not_executed": ["CR-07"] + [f"CR-{i:02d}" for i in range(15, 23)],
        "source_phase2_run_id": p2_man["run_id"],
        "modified_tables": {
            "order_items": {
                "rows_before": 122968,
                "rows_after": int(len(oi)),
                "added_cols": ["order_item_surrogate_id", "is_oi_dup_key_review", "oi_dup_subtype", "is_cr05_multivalued_key"],
                "output_file": "data/cleaned/phase3_ckpt03/order_items.parquet",
                "output_bytes": os.path.getsize(oi_out),
                "output_sha256": sha256_file(oi_out),
            },
            "orders": {
                "rows_before": 65165,
                "rows_after": int(len(od)),
                "added_cols": ["total_validated", "is_total_10x_anomaly", "total_validation_note"],
                "total_validated_disclaimer": "COMPUTED_FORMULA_VALUE_ONLY (subtotal - discount + shipping_fee); NOT verified cash settlement from payment gateway/COD.",
                "output_file": "data/cleaned/phase3_ckpt03/orders.parquet",
                "output_bytes": os.path.getsize(od_out),
                "output_sha256": sha256_file(od_out),
            },
            "returns": {
                "rows_before": 5845,
                "rows_after": int(len(rt)),
                "added_cols": ["size_normalized", "is_cr05_multivalued_key"],
                "output_file": "data/cleaned/phase3_ckpt03/returns.parquet",
                "output_bytes": os.path.getsize(rt_out),
                "output_sha256": sha256_file(rt_out),
            },
        },
        "preagg_contract_tables": {
            "order_items_preagg_by_sku_size": {
                "rows": int(len(oi_preagg)),
                "grain": "(order_id, sku, size_normalized)",
                "total_qty": int(oi_preagg["oi_total_qty"].sum()),
                "total_gross_amount_vnd": float(oi_preagg["oi_gross_item_amount"].sum()),
                "output_file": "data/cleaned/phase3_ckpt03/order_items_preagg_by_sku_size.parquet",
                "output_sha256": sha256_file(oi_pre_out),
            },
            "returns_preagg_by_sku_size": {
                "rows": int(len(rt_preagg)),
                "grain": "(order_id, sku, size_normalized)",
                "total_return_records": int(rt_preagg["return_record_count"].sum()),
                "total_refund_amount_vnd": float(rt_preagg["total_refund_amount"].sum()),
                "output_file": "data/cleaned/phase3_ckpt03/returns_preagg_by_sku_size.parquet",
                "output_sha256": sha256_file(rt_pre_out),
            },
        },
        "passthrough_tables": pt_meta,
        "quarantine_mirrors": qt_meta_dict,
        "quarantine_manifest_ckpt03_csv": "data/quarantine/BG3_quarantine_manifest_ckpt03.csv",
        "quarantine_manifest_ckpt03_sha256": sha256_file(q3_man_path),
    }

    with open(os.path.join(STAGE_P3, "BG3_2_phase3_ckpt03_run_manifest.json"), "w", encoding="utf-8") as mf:
        json.dump(run_manifest, mf, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # STEP 5: ATOMIC COMMIT
    # ------------------------------------------------------------------
    log("\n--- STEP 5: ATOMIC COMMIT TO TARGET DIRECTORIES ---")
    os.rename(STAGE_P3, P3_DIR)
    for fn in os.listdir(STAGE_Q3):
        shutil.move(os.path.join(STAGE_Q3, fn), os.path.join(Q_DIR, fn))
    os.rmdir(STAGE_Q3)

    elapsed = time.time() - t0
    log(f"  [COMMIT] Phase 3 working copy committed: data\\cleaned\\phase3_ckpt03 (11 tables + 2 Pre-Agg Contract views + manifest)")
    log(f"  [COMMIT] Quarantine mirrors committed:   data\\quarantine (QT04, QT05, QT06 Parquet+CSV + BG3_quarantine_manifest_ckpt03.csv)")
    log("-" * 92)
    log(f"BG3.2 PHASE 3 (CKPT-03) COMPLETED SUCCESSFULLY | 0 rows deleted | Elapsed: {elapsed:.2f}s")
    log("=" * 92)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")


if __name__ == "__main__":
    main()
