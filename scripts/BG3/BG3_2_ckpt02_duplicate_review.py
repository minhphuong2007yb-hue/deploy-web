# -*- coding: utf-8 -*-
"""
BG3.2 - CKPT-02 Duplicate Review (Read-Only Analysis & Register Builder)
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Baselines: BG3.1 v1.0 APPROVED & BG3.2 Phase 0-1 APPROVED (Run BG3_2_P0_P1_20261216_150808)
Strict Policy:
  - READ-ONLY on data/cleaned/phase1_auto_safe/*.parquet.
  - NEVER deletes rows, NEVER deduplicates, NEVER writes to data/quarantine/.
  - NEVER modifies Phase 0-1 working copies, 10 raw CSVs, or any APPROVED baseline.
  - Analyzes duplicates in sessions (4,000), events (6,000), orders (150).
  - Outputs:
      reports/BG3/BG3.2/BG3_2_CKPT02_DUPLICATE_REGISTER.csv
      reports/BG3/BG3.2/BG3_2_ckpt02_summary_metrics.json
      logs/BG3/BG3_2_ckpt02_execution_log.txt
"""

import csv
import datetime
import hashlib
import json
import os
import time
import numpy as np
import pandas as pd

BASE_DIR = r"c:\Users\cong chua sofia\Downloads\COOLMATE"
WORK_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase1_auto_safe")
OUT_DIR = os.path.join(BASE_DIR, "reports", "BG3", "BG3.2")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_ckpt02_execution_log.txt")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

TARGET_TABLES = [
    {
        "table": "sessions",
        "key_col": "session_id",
        "rule_id": "CR-01",
        "qt_id": "QT-01",
        "expected_extra": 4000,
        "raw_cols": ["session_id", "visitor_id", "customer_id", "session_start", "device", "site_version", "traffic_channel", "campaign_id", "landing_page", "pages_viewed"],
        "derived_cols": ["session_start_ts_std", "is_minute_precision_only", "session_date", "traffic_channel_normalized"],
    },
    {
        "table": "events",
        "key_col": "event_id",
        "rule_id": "CR-02",
        "qt_id": "QT-02",
        "expected_extra": 6000,
        "raw_cols": ["event_id", "session_id", "event_ts", "event_name"],
        "derived_cols": ["event_date"],
    },
    {
        "table": "orders",
        "key_col": "order_id",
        "rule_id": "CR-03",
        "qt_id": "QT-03",
        "expected_extra": 150,
        "raw_cols": ["order_id", "session_id", "customer_id", "order_ts", "subtotal", "discount", "shipping_fee", "total", "payment_method", "order_status"],
        "derived_cols": ["order_date", "freeship_eligible_value"],
    },
]


def canonical_row_hash(row_values):
    parts = []
    for v in row_values:
        if pd.isna(v):
            parts.append("<NULL>")
        elif isinstance(v, float):
            parts.append(f"{v:.6f}")
        else:
            parts.append(str(v))
    payload = "\x1f".join(parts).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main():
    t0 = time.time()
    logs = []

    def log(msg):
        print(msg)
        logs.append(msg)

    log("=" * 88)
    log("BG3.2 CKPT-02 DUPLICATE REVIEW - READ-ONLY ANALYSIS EXECUTION LOG")
    log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("Input: Approved Phase 0-1 working copies in data/cleaned/phase1_auto_safe/")
    log("Mode: READ-ONLY analysis (0 rows deleted, 0 Quarantine data written, 0 baselines modified)")
    log("=" * 88)

    with open(os.path.join(WORK_DIR, "BG3_2_phase1_run_manifest.json"), "r", encoding="utf-8") as f:
        p1_manifest = json.load(f)

    summary = {
        "timestamp_utc7": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_phase1_run_id": p1_manifest["run_id"],
        "tables": {},
        "cross_table_impact": {},
        "totals": {},
    }

    register_rows = []
    dup_key_sets = {}

    for spec in TARGET_TABLES:
        t_sub = time.time()
        tbl = spec["table"]
        kcol = spec["key_col"]
        raw_cols = spec["raw_cols"]
        derived_cols = spec["derived_cols"]
        all_content_cols = raw_cols + derived_cols

        pq_path = os.path.join(WORK_DIR, f"{tbl}.parquet")
        df = pd.read_parquet(pq_path, engine="pyarrow")
        total_rows = int(len(df))
        distinct_keys = int(df[kcol].nunique())
        extra_rows = total_rows - distinct_keys

        # Identify all rows belonging to duplicate key groups
        dup_mask = df.duplicated(subset=[kcol], keep=False)
        dup_df = df.loc[dup_mask].copy()
        dup_df.sort_values([kcol, "source_row_id"], inplace=True)

        group_sizes = dup_df.groupby(kcol, sort=False).size()
        n_groups = int(len(group_sizes))
        size_dist = {str(int(k)): int(v) for k, v in group_sizes.value_counts().sort_index().items()}
        dup_key_sets[tbl] = set(group_sizes.index.tolist())

        # Vectorized column-by-column comparison within each key group (first vs rest)
        # Since groups are sorted by (kcol, source_row_id), check nunique(dropna=False) per group
        nunique_df = dup_df.groupby(kcol, sort=False)[all_content_cols].nunique(dropna=False)
        raw_conflict_mask = (nunique_df[raw_cols] > 1).any(axis=1)
        derived_conflict_mask = (nunique_df[derived_cols] > 1).any(axis=1)
        any_conflict_mask = raw_conflict_mask | derived_conflict_mask

        n_exact_groups = int((~any_conflict_mask).sum())
        n_conflict_raw_groups = int(raw_conflict_mask.sum())
        n_conflict_derived_only_groups = int((~raw_conflict_mask & derived_conflict_mask).sum())

        # Per-column conflict counts
        per_col_conflicts = {c: int((nunique_df[c] > 1).sum()) for c in all_content_cols if int((nunique_df[c] > 1).sum()) > 0}

        # Analyze row positions & source_row_id gaps + build full duplicate register
        gaps = []
        min_dup_row_id = int(dup_df["source_row_id"].min())
        max_dup_row_id = int(dup_df["source_row_id"].max())
        kept_max_row_id = 0
        quar_min_row_id = 10**12

        # Compute deterministic SHA-256 hash on raw_cols for every row in dup_df
        # Fast iteration over dup_df (at most 20,300 rows across all 3 tables!)
        raw_tuples = list(dup_df[raw_cols].itertuples(index=False, name=None))
        row_hashes = [canonical_row_hash(t) for t in raw_tuples]
        dup_df["_raw_hash"] = row_hashes

        # Verify hash equality across each group & build register entries for each extra row
        hash_mismatch_groups = 0
        exact_extra_count = 0
        conflict_extra_count = 0

        # Also table-specific impact metrics on the duplicate extra rows
        extra_indices = []
        for k_val, grp in dup_df.groupby(kcol, sort=False):
            g_size = len(grp)
            kept_row = grp.iloc[0]
            kept_rid = int(kept_row["source_row_id"])
            kept_hash = kept_row["_raw_hash"]
            if kept_rid > kept_max_row_id:
                kept_max_row_id = kept_rid

            is_conflict = bool(any_conflict_mask.loc[k_val])
            diff_cols_list = [c for c in all_content_cols if int(nunique_df.loc[k_val, c]) > 1] if is_conflict else []

            for i in range(1, g_size):
                q_row = grp.iloc[i]
                q_rid = int(q_row["source_row_id"])
                q_hash = q_row["_raw_hash"]
                if q_rid < quar_min_row_id:
                    quar_min_row_id = q_rid
                gap = q_rid - kept_rid
                gaps.append(gap)
                extra_indices.append(q_row.name)

                hash_eq = (kept_hash == q_hash)
                if not hash_eq:
                    hash_mismatch_groups += 1

                if is_conflict or not hash_eq:
                    dup_type = "KEY_DUPLICATE_CONTENT_CONFLICT"
                    reason_code = "KEY_DUP_CONTENT_CONFLICT_MANUAL_REVIEW"
                    retention_crit = "DO_NOT_AUTO_SELECT_NEEDS_HITL"
                    conflict_extra_count += 1
                else:
                    dup_type = "EXACT_FULL_ROW_DUPLICATE"
                    reason_code = "EXACT_FULL_ROW_DUPLICATE"
                    retention_crit = "MIN_SOURCE_ROW_ID_CONTENT_INVARIANT"
                    exact_extra_count += 1

                register_rows.append({
                    "quarantine_target_id": spec["qt_id"],
                    "rule_id": spec["rule_id"],
                    "table_name": tbl,
                    "key_column": kcol,
                    "key_value": str(k_val),
                    "group_size": g_size,
                    "duplicate_type": dup_type,
                    "diff_columns": "|".join(diff_cols_list) if diff_cols_list else "NONE",
                    "kept_source_row_id": kept_rid,
                    "quarantine_source_row_id": q_rid,
                    "source_row_id_gap": gap,
                    "reason_code": reason_code,
                    "original_row_hash": q_hash,
                    "kept_row_hash": kept_hash,
                    "hash_match_exact": str(hash_eq),
                    "retention_criterion": retention_crit,
                    "restore_mapping_spec": f"UNION_ALL({tbl}.source_row_id={q_rid} <- {spec['qt_id']}, sibling_kept={kept_rid})",
                    "source_file_sha256": p1_manifest["raw_pre_sha256"][tbl],
                    "hitl_status": "PENDING_CKPT02_DECISION",
                })

        extra_df = dup_df.loc[extra_indices]
        extra_profile = {}
        if tbl == "sessions":
            extra_profile = {
                "extra_by_device": {str(k): int(v) for k, v in extra_df["device"].value_counts().items()},
                "extra_minute_precision_count": int(extra_df["is_minute_precision_only"].sum()),
                "extra_null_customer_id": int(extra_df["customer_id"].isna().sum()),
                "extra_null_campaign_id": int(extra_df["campaign_id"].isna().sum()),
            }
        elif tbl == "events":
            extra_profile = {
                "extra_by_event_name": {str(k): int(v) for k, v in extra_df["event_name"].value_counts().items()},
                "extra_2026_01_01": int((extra_df["event_date"] > "2025-12-31").sum()),
            }
        elif tbl == "orders":
            is_10x = extra_df["total"] == 10.0 * (extra_df["subtotal"] - extra_df["discount"] + extra_df["shipping_fee"])
            extra_profile = {
                "extra_by_order_status": {str(k): int(v) for k, v in extra_df["order_status"].value_counts().items()},
                "extra_subtotal_sum_vnd": float(extra_df["subtotal"].sum()),
                "extra_discount_sum_vnd": float(extra_df["discount"].sum()),
                "extra_shipping_fee_sum_vnd": float(extra_df["shipping_fee"].sum()),
                "extra_total_raw_sum_vnd": float(extra_df["total"].sum()),
                "extra_10x_anomaly_count": int(is_10x.sum()),
                "extra_2026_01_01": int((extra_df["order_date"] > "2025-12-31").sum()),
            }

        # Check whether duplicate extra rows appear appended at tail of file
        n_distinct_tail_boundary = distinct_keys
        extra_in_tail = int((extra_df["source_row_id"] > n_distinct_tail_boundary).sum())
        kept_within_head = int((dup_df.groupby(kcol)["source_row_id"].min() <= n_distinct_tail_boundary).sum())

        gap_arr = np.array(gaps, dtype=np.int64)
        summary["tables"][tbl] = {
            "rule_id": spec["rule_id"],
            "quarantine_target_id": spec["qt_id"],
            "key_column": kcol,
            "total_rows_phase1": total_rows,
            "distinct_keys": distinct_keys,
            "duplicate_extra_rows": extra_rows,
            "expected_extra_rows_bg2": spec["expected_extra"],
            "matches_bg2_count": (extra_rows == spec["expected_extra"]),
            "duplicate_groups": n_groups,
            "total_rows_in_dup_groups": int(len(dup_df)),
            "group_size_distribution": size_dist,
            "exact_full_row_dup_groups": n_exact_groups,
            "key_dup_raw_conflict_groups": n_conflict_raw_groups,
            "key_dup_derived_only_conflict_groups": n_conflict_derived_only_groups,
            "per_column_conflicts": per_col_conflicts,
            "hash_mismatch_count": hash_mismatch_groups,
            "exact_extra_rows": exact_extra_count,
            "conflict_extra_rows": conflict_extra_count,
            "row_position_analysis": {
                "distinct_head_boundary": n_distinct_tail_boundary,
                "kept_rows_within_head_1_to_distinct": kept_within_head,
                "extra_rows_in_tail_gt_distinct": extra_in_tail,
                "kept_max_source_row_id": kept_max_row_id,
                "quarantine_min_source_row_id": quar_min_row_id,
                "dup_min_source_row_id": min_dup_row_id,
                "dup_max_source_row_id": max_dup_row_id,
                "gap_min": int(gap_arr.min()),
                "gap_median": float(np.median(gap_arr)),
                "gap_max": int(gap_arr.max()),
            },
            "extra_rows_profile": extra_profile,
        }

        log(f"[{spec['rule_id']}/{spec['qt_id']}] {tbl:10s} | total={total_rows:9,d} | distinct={distinct_keys:9,d} | groups={n_groups:5,d} | extra={extra_rows:5,d} | exact_groups={n_exact_groups:5,d} | conflict_groups={n_conflict_raw_groups + n_conflict_derived_only_groups} | extra_in_tail={extra_in_tail}/{extra_rows} | {time.time()-t_sub:.2f}s")

    # Cross-table FK fan-out verification on Phase 1 working copies (read-only value_counts)
    ev_df = pd.read_parquet(os.path.join(WORK_DIR, "events.parquet"), columns=["session_id"])
    od_df = pd.read_parquet(os.path.join(WORK_DIR, "orders.parquet"), columns=["order_id", "session_id"])
    oi_df = pd.read_parquet(os.path.join(WORK_DIR, "order_items.parquet"), columns=["order_id"])
    rt_df = pd.read_parquet(os.path.join(WORK_DIR, "returns.parquet"), columns=["order_id"])

    ss_dup_set = dup_key_sets["sessions"]
    od_dup_set = dup_key_sets["orders"]

    ev_fanout = int(ev_df["session_id"].isin(ss_dup_set).sum())
    od_fanout = int(od_df["session_id"].isin(ss_dup_set).sum())
    oi_fanout = int(oi_df["order_id"].isin(od_dup_set).sum())
    rt_fanout = int(rt_df["order_id"].isin(od_dup_set).sum())

    # Check overlap between orders.session_id duplicated in sessions vs orders duplicated by order_id
    od_dup_session_ids = set(od_df.loc[od_df["order_id"].isin(od_dup_set), "session_id"].tolist())
    shared_ss_od_dup = len(ss_dup_set & od_dup_session_ids)

    summary["cross_table_impact"] = {
        "REL_FK_04_events_on_dup_sessions_extra_rows": ev_fanout,
        "REL_FK_05_orders_on_dup_sessions_extra_rows": od_fanout,
        "REL_FK_05_shared_m2n_keys_sessions_orders": shared_ss_od_dup,
        "REL_FK_07_order_items_on_dup_orders_extra_rows": oi_fanout,
        "REL_FK_09_returns_on_dup_orders_extra_rows": rt_fanout,
    }
    log(f"\n[CROSS-TABLE FANOUT] REL-FK-04 events=+{ev_fanout:,d} | REL-FK-05 orders=+{od_fanout:,d} (shared M:N={shared_ss_od_dup}) | REL-FK-07 order_items=+{oi_fanout:,d} | REL-FK-09 returns=+{rt_fanout:,d}")

    summary["totals"] = {
        "total_duplicate_groups": sum(v["duplicate_groups"] for v in summary["tables"].values()),
        "total_rows_in_duplicate_groups": sum(v["total_rows_in_dup_groups"] for v in summary["tables"].values()),
        "total_duplicate_extra_rows": len(register_rows),
        "total_exact_full_row_groups": sum(v["exact_full_row_dup_groups"] for v in summary["tables"].values()),
        "total_conflict_groups": sum(v["key_dup_raw_conflict_groups"] + v["key_dup_derived_only_conflict_groups"] for v in summary["tables"].values()),
    }

    # Write BG3_2_CKPT02_DUPLICATE_REGISTER.csv
    reg_path = os.path.join(OUT_DIR, "BG3_2_CKPT02_DUPLICATE_REGISTER.csv")
    fieldnames = [
        "quarantine_target_id", "rule_id", "table_name", "key_column", "key_value",
        "group_size", "duplicate_type", "diff_columns",
        "kept_source_row_id", "quarantine_source_row_id", "source_row_id_gap",
        "reason_code", "original_row_hash", "kept_row_hash", "hash_match_exact",
        "retention_criterion", "restore_mapping_spec", "source_file_sha256", "hitl_status",
    ]
    with open(reg_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(register_rows)

    metrics_path = os.path.join(OUT_DIR, "BG3_2_ckpt02_summary_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as mf:
        json.dump(summary, mf, indent=2, ensure_ascii=False)

    elapsed = time.time() - t0
    log("-" * 88)
    log(f"REGISTER GENERATED: {os.path.relpath(reg_path, BASE_DIR)} ({len(register_rows):,d} rows, {os.path.getsize(reg_path):,d} bytes)")
    log(f"TOTALS: {summary['totals']} | Elapsed: {elapsed:.2f}s")
    log("=" * 88)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")


if __name__ == "__main__":
    main()
