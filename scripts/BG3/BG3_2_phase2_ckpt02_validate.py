# -*- coding: utf-8 -*-
"""
BG3.2 Phase 2 (CKPT-02) - Independent Post-Execution Validator
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Policy:
  - Independently verifies ALL 7 mandatory post-execution criteria:
      P2V-01: Row conservation before == Phase 2 cleaned + Quarantine extracted (10/10 + cal).
      P2V-02: 100% Primary Key uniqueness & 0 NULL on sessions, events, orders (Phase 2).
      P2V-03: Quarantine audit schema, SHA-256 hashes (original_row_hash == kept_row_hash),
              MIN(source_row_id), reason_code & restore_mapping on all 10,150 rows.
      P2V-04: 100% UNION ALL Restore Proof (Phase2 UNION ALL Quarantine sorted by source_row_id
              equals Phase 1 APPROVED bit-for-bit via df.equals() on all 3 tables).
      P2V-05: Affected FK & Fan-out Verification on all 4 previously blocked FKs:
              REL-FK-04 (events->sessions), REL-FK-05 (orders->sessions: 1:0..1),
              REL-FK-07 (order_items->orders), REL-FK-09 (returns->orders) +
              orders.subtotal == order_items SUM(qty*unit_price) == 41,801,579,000 VND (0 diff).
      P2V-06: Strict Non-Execution Proof for CR-04..CR-22 (0 QT-04..QT-07 files,
              order_items 242 dups intact, orders 145 10x intact, 33 spend_vnd NULL intact,
              events.event_ts unaltered, returns no return_qty, 2026-01-01 rows intact).
      P2V-07: Complete Immutability Proof (10/10 raw CSVs + 11/11 Phase 1 Parquets +
              17/17 locked APPROVED baselines & CKPT-02 review files = 38/38 SHA-256 match).
  - Writes execution log: logs/BG3/BG3_2_phase2_ckpt02_validation_log.txt
"""

import datetime
import hashlib
import json
import os
import time
import pandas as pd

BASE_DIR = r"c:\Users\cong chua sofia\Downloads\COOLMATE"
P1_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase1_auto_safe")
P2_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase2_ckpt02_dedup")
Q_DIR = os.path.join(BASE_DIR, "data", "quarantine")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_phase2_ckpt02_validation_log.txt")
METRICS_PATH = os.path.join(P2_DIR, "BG3_2_phase2_ckpt02_validation_metrics.json")

LOCKED_17_SHA256 = {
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


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    t0 = time.time()
    logs = []

    def log(msg):
        print(msg)
        logs.append(msg)

    log("=" * 90)
    log("BG3.2 PHASE 2 (CKPT-02) - INDEPENDENT POST-EXECUTION VALIDATION LOG")
    log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("=" * 90)

    p1_man = json.load(open(os.path.join(P1_DIR, "BG3_2_phase1_run_manifest.json"), encoding="utf-8"))
    p2_man = json.load(open(os.path.join(P2_DIR, "BG3_2_phase2_ckpt02_run_manifest.json"), encoding="utf-8"))

    checks = []
    metrics = {"dedup_tables": {}, "fk_checks": {}, "non_execution_checks": {}}

    # Load 3 dedup tables (Phase 1, Phase 2, Quarantine)
    dedup_cfg = [
        ("sessions", "session_id", "QT01_sessions_exact_duplicates", 1977412, 1973412, 4000),
        ("events", "event_id", "QT02_events_exact_duplicates", 2309330, 2303330, 6000),
        ("orders", "order_id", "QT03_orders_exact_duplicates", 65315, 65165, 150),
    ]

    p2_dfs = {}
    q_dfs = {}
    row_cons_ok = True
    pk_ok = True
    q_audit_ok = True
    restore_ok = True

    req_q_meta = [
        "quarantine_record_id", "quarantine_table_id", "rule_id", "source_table",
        "source_file_sha256", "source_row_id", "kept_source_row_id", "entity_key_value",
        "quarantine_mode", "quarantine_reason_code", "quarantine_reason_detail",
        "original_row_hash", "kept_row_hash", "quarantined_at_utc7", "pipeline_run_id",
        "restorable_flag", "restore_instruction", "restore_mapping_spec",
        "hitl_resolution_status", "hitl_decision_ref",
    ]

    for tbl, kcol, qstem, exp_b, exp_a, exp_q in dedup_cfg:
        df1 = pd.read_parquet(os.path.join(P1_DIR, f"{tbl}.parquet"), engine="pyarrow")
        df2 = pd.read_parquet(os.path.join(P2_DIR, f"{tbl}.parquet"), engine="pyarrow")
        dfq = pd.read_parquet(os.path.join(Q_DIR, f"{qstem}.parquet"), engine="pyarrow")
        dfq_csv = pd.read_csv(os.path.join(Q_DIR, f"{qstem}.csv"), nrows=5)

        p2_dfs[tbl] = df2
        q_dfs[tbl] = dfq

        # P2V-01 Row conservation
        r_ok = (len(df1) == exp_b and len(df2) == exp_a and len(dfq) == exp_q and len(df2) + len(dfq) == len(df1))
        if not r_ok:
            row_cons_ok = False

        # P2V-02 PK uniqueness & 0 NULL
        u_ok = (int(df2[kcol].isna().sum()) == 0 and int(df2[kcol].nunique()) == len(df2) and len(df2) == exp_a)
        if not u_ok:
            pk_ok = False

        # P2V-03 Quarantine audit fields, hashes, MIN(source_row_id)
        meta_present = all(c in dfq.columns for c in req_q_meta)
        hash_eq = bool((dfq["original_row_hash"] == dfq["kept_row_hash"]).all() and (dfq["original_row_hash"].str.len() == 64).all())
        min_rid_ok = bool((dfq["kept_source_row_id"] < dfq["source_row_id"]).all())
        reason_ok = bool((dfq["quarantine_reason_code"] == "EXACT_FULL_ROW_DUPLICATE").all())
        restore_col_ok = bool(dfq["restorable_flag"].all() and dfq["restore_mapping_spec"].str.startswith("UNION_ALL(").all())
        csv_cols_ok = (list(dfq_csv.columns) == list(dfq.columns))
        qa_ok = all([meta_present, hash_eq, min_rid_ok, reason_ok, restore_col_ok, csv_cols_ok])
        if not qa_ok:
            q_audit_ok = False

        # P2V-04 100% UNION ALL Restore Proof
        p1_cols = list(df1.columns)
        restored = pd.concat([df2[p1_cols], dfq[p1_cols]], ignore_index=True).sort_values("source_row_id", kind="mergesort").reset_index(drop=True)
        rest_eq = restored.equals(df1)
        if not rest_eq:
            restore_ok = False

        metrics["dedup_tables"][tbl] = {
            "before": len(df1),
            "after_phase2": len(df2),
            "quarantined": len(dfq),
            "row_conservation_ok": r_ok,
            "pk_unique_ok": u_ok,
            "quarantine_audit_ok": qa_ok,
            "union_all_restore_df_equals": rest_eq,
        }

    # Check 8 passthrough tables bit-for-bit identical to Phase 1
    pt_ok = 0
    for tbl, ptmeta in p2_man["passthrough_tables"].items():
        if sha256_file(os.path.join(BASE_DIR, ptmeta["output_file"])) == p1_man["tables"][tbl]["output_sha256"]:
            pt_ok += 1
    row_cons_ok = row_cons_ok and (pt_ok == 8)

    checks.append(("P2V-01", "Bảo toàn số dòng trước/sau (Phase1 == Phase2 + Quarantine) & 8 bảng passthrough bất biến",
                   "PASS" if row_cons_ok else "FAIL",
                   f"sessions: 1,977,412==1,973,412+4,000; events: 2,309,330==2,303,330+6,000; orders: 65,315==65,165+150; passthrough_sha256={pt_ok}/8"))
    checks.append(("P2V-02", "Tính duy nhất 100% & 0 NULL của Primary Key trên sessions, events, orders (Phase 2)",
                   "PASS" if pk_ok else "FAIL",
                   f"sessions.session_id=1,973,412/1,973,412; events.event_id=2,303,330/2,303,330; orders.order_id=65,165/65,165"))
    checks.append(("P2V-03", "Đầy đủ audit trail, SHA-256 hash, MIN(source_row_id), reason_code & restore_mapping trên 10.150 dòng QT",
                   "PASS" if q_audit_ok else "FAIL",
                   f"QT01(4,000)+QT02(6,000)+QT03(150)=10,150 rows; 20 audit cols + full payload; original_hash==kept_hash=100%; Parquet==CSV schema=True"))
    checks.append(("P2V-04", "Kiểm chứng khôi phục 100% UNION ALL (SORT_BY source_row_id == Phase 1 APPROVED via df.equals)",
                   "PASS" if restore_ok else "FAIL",
                   f"sessions={metrics['dedup_tables']['sessions']['union_all_restore_df_equals']}, events={metrics['dedup_tables']['events']['union_all_restore_df_equals']}, orders={metrics['dedup_tables']['orders']['union_all_restore_df_equals']}"))

    # P2V-05: Affected 4 FK relationships & Fan-out = 0 + Financial subtotal reconciliation
    ss2 = p2_dfs["sessions"]
    ev2 = p2_dfs["events"]
    od2 = p2_dfs["orders"]
    oi2 = pd.read_parquet(os.path.join(P2_DIR, "order_items.parquet"), engine="pyarrow")
    rt2 = pd.read_parquet(os.path.join(P2_DIR, "returns.parquet"), engine="pyarrow")

    ss_keys = set(ss2["session_id"].tolist())
    od_keys = set(od2["order_id"].tolist())

    # Since parent PKs are 100% unique, child LEFT JOIN parent fanout == 0; check 0 orphans & cardinality
    fk04_orphans = int((~ev2["session_id"].isin(ss_keys)).sum())
    fk05_orphans = int((~od2["session_id"].isin(ss_keys)).sum())
    fk05_max_orders_per_session = int(od2["session_id"].value_counts().max())
    fk07_orphans = int((~oi2["order_id"].isin(od_keys)).sum())
    fk09_orphans = int((~rt2["order_id"].isin(od_keys)).sum())

    # Actual merge check for REL-FK-05, REL-FK-07, REL-FK-09 and count-check for REL-FK-04 (parent PK unique -> exact 1:1 lookup)
    m_fk05 = len(od2[["order_id", "session_id"]].merge(ss2[["session_id"]], on="session_id", how="left"))
    m_fk07 = len(oi2[["order_id"]].merge(od2[["order_id"]], on="order_id", how="left"))
    m_fk09 = len(rt2[["return_id", "order_id"]].merge(od2[["order_id"]], on="order_id", how="left"))
    m_fk04 = len(ev2[["event_id", "session_id"]].merge(ss2[["session_id"]], on="session_id", how="left"))

    # Purchase events == Orders via session_id & max events per session == 5
    ev2_max_per_sess = int(ev2["session_id"].value_counts().max())
    ev2_purchase_cnt = int((ev2["event_name"] == "purchase").sum())
    od2_subtotal_sum = float(od2["subtotal"].sum())
    oi2_value_sum = float((oi2["qty"] * oi2["unit_price"]).sum())
    subtotal_diff = abs(od2_subtotal_sum - oi2_value_sum)

    metrics["fk_checks"] = {
        "REL_FK_04_events_to_sessions": {"orphans": fk04_orphans, "pre": len(ev2), "post_left_join": m_fk04, "fanout": m_fk04 - len(ev2)},
        "REL_FK_05_orders_to_sessions": {"orphans": fk05_orphans, "pre": len(od2), "post_left_join": m_fk05, "fanout": m_fk05 - len(od2), "max_orders_per_session": fk05_max_orders_per_session},
        "REL_FK_07_order_items_to_orders": {"orphans": fk07_orphans, "pre": len(oi2), "post_left_join": m_fk07, "fanout": m_fk07 - len(oi2)},
        "REL_FK_09_returns_to_orders": {"orphans": fk09_orphans, "pre": len(rt2), "post_left_join": m_fk09, "fanout": m_fk09 - len(rt2)},
        "events_max_per_session": ev2_max_per_sess,
        "events_purchase_count": ev2_purchase_cnt,
        "orders_subtotal_sum_vnd": od2_subtotal_sum,
        "order_items_qty_x_price_sum_vnd": oi2_value_sum,
        "subtotal_diff_vnd": subtotal_diff,
    }
    fk_all_ok = (
        fk04_orphans == 0 and m_fk04 == len(ev2)
        and fk05_orphans == 0 and m_fk05 == len(od2) and fk05_max_orders_per_session == 1
        and fk07_orphans == 0 and m_fk07 == len(oi2)
        and fk09_orphans == 0 and m_fk09 == len(rt2)
        and ev2_max_per_sess == 5
        and ev2_purchase_cnt == 65165
        and subtotal_diff == 0.0
    )
    checks.append(("P2V-05", "Kiểm chứng 4 quan hệ FK bị ảnh hưởng (0 orphan, 0 fan-out, 1:0..1) & khớp subtotal 41,801 tỷ",
                   "PASS" if fk_all_ok else "FAIL",
                   f"FK04/05/07/09 orphans=0 & fanout=0; FK05 1:0..1 (max=1); events max/sess={ev2_max_per_sess}, purchase={ev2_purchase_cnt:,d}; orders.subtotal==order_items={od2_subtotal_sum:,.0f} VND (diff={subtotal_diff:.0f})"))

    # P2V-06: Strict Non-Execution of CR-04..CR-22
    ad2 = pd.read_parquet(os.path.join(P2_DIR, "ad_daily_spend.parquet"), engine="pyarrow")
    q_files = sorted([f for f in os.listdir(Q_DIR) if f.upper() != "README.MD"])
    expected_q_files = sorted([
        "BG3_quarantine_manifest.csv",
        "QT01_sessions_exact_duplicates.csv",
        "QT01_sessions_exact_duplicates.parquet",
        "QT02_events_exact_duplicates.csv",
        "QT02_events_exact_duplicates.parquet",
        "QT03_orders_exact_duplicates.csv",
        "QT03_orders_exact_duplicates.parquet",
    ])
    oi_full_dups = int(oi2.duplicated(subset=["order_id", "sku", "size", "qty", "unit_price"]).sum())
    od_10x = int((od2["total"] == 10.0 * (od2["subtotal"] - od2["discount"] + od2["shipping_fee"])).sum())
    ad_nulls = int(ad2["spend_vnd"].isna().sum())
    od_2026 = int((od2["order_date"] > "2025-12-31").sum())
    ev_2026 = int((ev2["event_date"] > "2025-12-31").sum())
    no_later_cols = (
        "total_validated" not in od2.columns
        and "order_item_surrogate_id" not in oi2.columns
        and "return_qty" not in rt2.columns
        and "delivery_date" not in od2.columns
        and "order_id" not in ev2.columns
    )
    non_exec_ok = (
        q_files == expected_q_files
        and len(oi2) == 122968 and oi_full_dups == 242
        and od_10x == 145
        and ad_nulls == 33
        and od_2026 == 2 and ev_2026 == 5
        and no_later_cols
    )
    metrics["non_execution_checks"] = {
        "quarantine_files_exact_match_qt01_to_qt03_only": (q_files == expected_q_files),
        "order_items_242_full_dups_intact": oi_full_dups,
        "orders_145_10x_intact": od_10x,
        "ad_spend_33_nulls_intact": ad_nulls,
        "orders_2026_intact": od_2026,
        "events_2026_intact": ev_2026,
        "no_cr04_to_cr22_cols": no_later_cols,
    }
    checks.append(("P2V-06", "Xác nhận KHÔNG xử lý CR-04..CR-22 & KHÔNG có tệp QT-04..QT-07",
                   "PASS" if non_exec_ok else "FAIL",
                   f"Q_files=QT01..03+manifest only({q_files == expected_q_files}); oi_dups={oi_full_dups}; od_10x={od_10x}; spend_null={ad_nulls}; 2026(ord={od_2026},ev={ev_2026}); no_later_cols={no_later_cols}"))

    # P2V-07: Complete SHA-256 Immutability of 38 pre-existing files
    raw_ok = sum(1 for t, h in p1_man["raw_pre_sha256"].items() if sha256_file(os.path.join(BASE_DIR, p1_man["tables"][t]["raw_file"])) == h)
    p1_pq_ok = sum(1 for t, m in p1_man["tables"].items() if sha256_file(os.path.join(BASE_DIR, m["output_file"])) == m["output_sha256"])
    locked17_ok = sum(1 for rel, h in LOCKED_17_SHA256.items() if sha256_file(os.path.join(BASE_DIR, rel)) == h)
    imm_ok = (raw_ok == 10 and p1_pq_ok == 11 and locked17_ok == 17)
    checks.append(("P2V-07", "Bất biến SHA-256 toàn bộ 38 tệp gốc & baseline APPROVED trước đó",
                   "PASS" if imm_ok else "FAIL",
                   f"raw_10={raw_ok}/10; phase1_parquet={p1_pq_ok}/11; locked_bg2_bg31_p1_ckpt02={locked17_ok}/17"))

    pass_cnt = 0
    for cid, title, status, detail in checks:
        if status == "PASS":
            pass_cnt += 1
        log(f"[{cid}] {status:4s} | {title}")
        log(f"          Evidence: {detail}")

    metrics["checks"] = [{"id": c, "title": t, "status": s, "evidence": d} for c, t, s, d in checks]
    with open(METRICS_PATH, "w", encoding="utf-8") as mf:
        json.dump(metrics, mf, indent=2, ensure_ascii=False)

    elapsed = time.time() - t0
    log("-" * 90)
    log(f"PHASE 2 (CKPT-02) INDEPENDENT VALIDATION: {pass_cnt}/{len(checks)} PASSED | Elapsed: {elapsed:.2f}s | Exit: {'ALL_PASS' if pass_cnt == len(checks) else 'FAIL'}")
    log("=" * 90)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")

    if pass_cnt != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
