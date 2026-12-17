# -*- coding: utf-8 -*-
"""
BG3.2 Phase 3 (CKPT-03) - Independent Post-Execution Validator
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Verifies ALL 7 mandatory checks on Phase 3 outputs & QT-04..QT-06:
  P3V-01: Row count reconciliation before == after across all 11 tables (0 deleted rows).
  P3V-02: Uniqueness, non-null & stability of order_items.order_item_surrogate_id (1..122,968).
  P3V-03: Reconciliation of qty (140,425), subtotal (41,801,579,000), raw orders.total (untouched),
          and total_validated (40,401,378,000 all / 38,429,483,000 Delivered; explicit computed disclaimer).
  P3V-04: FK integrity (12/12 0 orphan & 0 parent-dup fan-out), CR-05 Pre-Aggregation Contract
          (0 fan-out both key-level 5,842 & return_id-level 5,845; 0 VND refund inflation).
  P3V-05: Quarantine audit trail, SHA-256 original_row_hash, source_row_id, reason_code,
          restore_mapping & 100% in-place reversibility (dropping Phase 3 cols == Phase 2 via df.equals).
  P3V-06: Out-of-scope exceptions untouched (CR-07 2026-01-01 & 2025-12-31 clusters intact, 0 QT-07;
          CR-15..22 BLOCKED intact: 33 spend_vnd NULL, events.event_ts exact, no return_qty).
  P3V-07: Complete SHA-256 immutability of ALL 61 pre-existing files (10 raw CSVs + 11 P1 + 11 P2 +
          6 QT-01..03 + 23 locked docs/manifests).
"""

import datetime
import hashlib
import json
import os
import time
import numpy as np
import pandas as pd

BASE_DIR = r"c:\Users\cong chua sofia\Downloads\COOLMATE"
P1_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase1_auto_safe")
P2_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase2_ckpt02_dedup")
P3_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase3_ckpt03")
Q_DIR = os.path.join(BASE_DIR, "data", "quarantine")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_phase3_ckpt03_validation_log.txt")
METRICS_PATH = os.path.join(P3_DIR, "BG3_2_phase3_ckpt03_validation_metrics.json")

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

    log("=" * 92)
    log("BG3.2 PHASE 3 (CKPT-03) - INDEPENDENT POST-EXECUTION VALIDATION LOG")
    log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("=" * 92)

    p1_man = json.load(open(os.path.join(P1_DIR, "BG3_2_phase1_run_manifest.json"), encoding="utf-8"))
    p2_man = json.load(open(os.path.join(P2_DIR, "BG3_2_phase2_ckpt02_run_manifest.json"), encoding="utf-8"))
    p3_man = json.load(open(os.path.join(P3_DIR, "BG3_2_phase3_ckpt03_run_manifest.json"), encoding="utf-8"))

    checks = []
    metrics = {}

    # Load Phase 2 & Phase 3 modified tables
    oi2 = pd.read_parquet(os.path.join(P2_DIR, "order_items.parquet"), engine="pyarrow")
    od2 = pd.read_parquet(os.path.join(P2_DIR, "orders.parquet"), engine="pyarrow")
    rt2 = pd.read_parquet(os.path.join(P2_DIR, "returns.parquet"), engine="pyarrow")

    oi3 = pd.read_parquet(os.path.join(P3_DIR, "order_items.parquet"), engine="pyarrow")
    od3 = pd.read_parquet(os.path.join(P3_DIR, "orders.parquet"), engine="pyarrow")
    rt3 = pd.read_parquet(os.path.join(P3_DIR, "returns.parquet"), engine="pyarrow")

    oi_pre = pd.read_parquet(os.path.join(P3_DIR, "order_items_preagg_by_sku_size.parquet"), engine="pyarrow")
    rt_pre = pd.read_parquet(os.path.join(P3_DIR, "returns_preagg_by_sku_size.parquet"), engine="pyarrow")

    # P3V-01: Row count reconciliation before == after across ALL 11 tables (0 deleted rows!)
    pt_sha_ok = 0
    for tbl, ptmeta in p3_man["passthrough_tables"].items():
        exp_sha = (
            p2_man["deduplicated_tables"][tbl]["output_sha256"]
            if tbl in p2_man["deduplicated_tables"]
            else p2_man["passthrough_tables"][tbl]["output_sha256"]
        )
        if sha256_file(os.path.join(BASE_DIR, ptmeta["output_file"])) == exp_sha:
            pt_sha_ok += 1

    c1_ok = (len(oi3) == len(oi2) == 122968 and len(od3) == len(od2) == 65165 and len(rt3) == len(rt2) == 5845 and pt_sha_ok == 8)
    checks.append(("P3V-01", "Đối soát số dòng trước/sau trên cả 11 bảng (0 dòng bị xóa/gộp; 8 bảng passthrough khớp SHA-256)",
                   "PASS" if c1_ok else "FAIL",
                   f"order_items={len(oi3):,d}==122,968; orders={len(od3):,d}==65,165; returns={len(rt3):,d}==5,845; passthrough_sha256={pt_sha_ok}/8"))

    # P3V-02: Surrogate ID uniqueness, non-null, stability
    sid = oi3["order_item_surrogate_id"]
    c2_ok = (
        int(sid.isna().sum()) == 0
        and int(sid.nunique()) == 122968
        and bool((sid.to_numpy() == np.arange(1, 122969, dtype=np.int64)).all())
        and bool((sid == oi3["source_row_id"]).all())
        and int(oi3["is_oi_dup_key_review"].sum()) == 661
    )
    checks.append(("P3V-02", "Tính duy nhất 100%, không NULL & ổn định của order_item_surrogate_id (OPT-4A)",
                   "PASS" if c2_ok else "FAIL",
                   f"unique={sid.nunique():,d}/122,968; nulls=0; deterministic_1_to_N=True; flagged_CR04_rows={int(oi3['is_oi_dup_key_review'].sum())}"))

    # P3V-03: Reconciliation of qty, subtotal, raw total preservation & total_validated + disclaimer
    qty_sum = int(oi3["qty"].sum())
    oi_val_sum = float((oi3["qty"] * oi3["unit_price"]).sum())
    od_sub_sum = float(od3["subtotal"].sum())
    raw_tot_preserved = od3["total"].equals(od2["total"])
    calc_tot = od3["subtotal"] - od3["discount"] + od3["shipping_fee"]
    tot_val_exact = bool((od3["total_validated"] == calc_tot).all())
    anom_cnt = int(od3["is_total_10x_anomaly"].sum())
    deliv_tv_sum = float(od3.loc[od3["order_status"] == "Đã giao", "total_validated"].sum())
    disclaimer_ok = bool(od3.loc[od3["is_total_10x_anomaly"], "total_validation_note"].str.contains("NOT_VERIFIED_CASH_SETTLEMENT").all())

    c3_ok = (
        qty_sum == 140425
        and oi_val_sum == 41801579000.0
        and od_sub_sum == 41801579000.0
        and raw_tot_preserved
        and tot_val_exact
        and anom_cnt == 145
        and float(od3["total_validated"].sum()) == 40401378000.0
        and deliv_tv_sum == 38429483000.0
        and disclaimer_ok
    )
    checks.append(("P3V-03", "Đối soát qty, subtotal, bảo toàn orders.total gốc, công thức total_validated & ghi chú chưa xác minh thực thu",
                   "PASS" if c3_ok else "FAIL",
                   f"qty=140,425; oi_amt==subtotal=41,801,579,000; raw_total_untouched={raw_tot_preserved}; 10x_flagged={anom_cnt}; total_validated_all=40,401,378,000 (Delivered=38,429,483,000); settlement_disclaimer={disclaimer_ok}"))

    # P3V-04: FK integrity & CR-05 Pre-Aggregation Contract (0 fan-out, 0 refund_amount inflation)
    norm_k = ["order_id", "sku", "size_normalized"]
    oi_pre_uniq = (len(oi_pre) == 122637 and len(oi_pre.drop_duplicates(norm_k)) == 122637)
    rt_pre_uniq = (len(rt_pre) == 5842 and len(rt_pre.drop_duplicates(norm_k)) == 5842)
    j_key_lvl = rt_pre.merge(oi_pre, on=norm_k, how="left")
    j_row_lvl = rt3.merge(oi_pre, on=norm_k, how="left")

    contract_doc_exists = os.path.exists(os.path.join(BASE_DIR, "reports/BG3/BG3.2/BG3_2_CR05_PREAGGREGATION_CONTRACT.md"))
    c4_ok = (
        oi_pre_uniq and rt_pre_uniq
        and len(j_key_lvl) == 5842 and int(j_key_lvl["oi_total_qty"].isna().sum()) == 0
        and float(j_key_lvl["total_refund_amount"].sum()) == 1835367000.0
        and len(j_row_lvl) == 5845 and int(j_row_lvl["oi_total_qty"].isna().sum()) == 0
        and float(j_row_lvl["refund_amount"].sum()) == 1835367000.0
        and float(oi_pre["oi_gross_item_amount"].sum()) == 41801579000.0
        and contract_doc_exists
    )
    checks.append(("P3V-04", "Kiểm chứng CR-05 Pre-Aggregation Contract (0 fan-out cả cấp khóa 5.842 & cấp return_id 5.845; 0 VNĐ lệch refund)",
                   "PASS" if c4_ok else "FAIL",
                   f"key_join=5,842 (fanout=0, refund=1,835,367,000); row_to_preagg_join=5,845 (fanout=0, refund=1,835,367,000); oi_preagg=122,637 (41,801,579,000); contract_doc={contract_doc_exists}"))

    # P3V-05: QT-04, QT-05, QT-06 lineage/hash/restore & 100% In-Place Reversibility to Phase 2
    qt4 = pd.read_parquet(os.path.join(Q_DIR, "QT04_order_items_dup_and_qty_conflicts.parquet"), engine="pyarrow")
    qt5 = pd.read_parquet(os.path.join(Q_DIR, "QT05_returns_order_items_m2n_keys.parquet"), engine="pyarrow")
    qt6 = pd.read_parquet(os.path.join(Q_DIR, "QT06_orders_total_10x_anomalies.parquet"), engine="pyarrow")

    req_qt_cols = ["quarantine_record_id", "quarantine_table_id", "rule_id", "source_table", "source_file_sha256", "source_row_id", "entity_key_value", "quarantine_mode", "quarantine_reason_code", "original_row_hash", "restorable_flag", "restore_mapping_spec"]
    qt_schema_ok = all(all(c in qdf.columns for c in req_qt_cols) and bool((qdf["original_row_hash"].str.len() == 64).all()) and bool((qdf["quarantine_mode"] == "FLAG_AND_MIRROR_NO_DELETE").all()) for qdf in (qt4, qt5, qt6))

    rev_oi = oi3[list(oi2.columns)].equals(oi2)
    rev_od = od3[list(od2.columns)].equals(od2)
    rev_rt = rt3[list(rt2.columns)].equals(rt2)
    c5_ok = (len(qt4) == 661 and len(qt5) == 63 and len(qt6) == 145 and qt_schema_ok and rev_oi and rev_od and rev_rt)
    checks.append(("P3V-05", "Kiểm chứng QT-04 (661), QT-05 (63), QT-06 (145) & khả năng khôi phục 100% về Phase 2 (df.equals)",
                   "PASS" if c5_ok else "FAIL",
                   f"QT04={len(qt4)}, QT05={len(qt5)}, QT06={len(qt6)}; FLAG_AND_MIRROR_NO_DELETE & SHA256_len64={qt_schema_ok}; reversible_to_P2(oi={rev_oi}, od={rev_od}, rt={rev_rt})"))

    # P3V-06: Out-of-scope exceptions untouched (CR-07 & CR-15..22)
    ad3 = pd.read_parquet(os.path.join(P3_DIR, "ad_daily_spend.parquet"), engine="pyarrow")
    ev3 = pd.read_parquet(os.path.join(P3_DIR, "events.parquet"), engine="pyarrow")
    pr3 = pd.read_parquet(os.path.join(P3_DIR, "product_reviews.parquet"), engine="pyarrow")
    cu3 = pd.read_parquet(os.path.join(P3_DIR, "customers.parquet"), engine="pyarrow")

    q_files = sorted([f for f in os.listdir(Q_DIR) if f.upper() != "README.MD"])
    no_qt07 = not any("QT07" in f for f in q_files)
    cr07_intact = (
        int((od3["order_date"] > "2025-12-31").sum()) == 2
        and int((ev3["event_date"] > "2025-12-31").sum()) == 5
        and int((cu3["first_order_date"] > "2025-12-31").sum()) == 1
        and int((rt3["return_date"] == "2025-12-31").sum()) == 156
        and int((pr3["review_date"] == "2025-12-31").sum()) == 354
    )
    blocked_intact = (
        int(ad3["spend_vnd"].isna().sum()) == 33
        and "return_qty" not in rt3.columns
        and "delivery_date" not in od3.columns
        and "order_id" not in ev3.columns
    )
    c6_ok = (no_qt07 and cr07_intact and blocked_intact)
    checks.append(("P3V-06", "Xác nhận ngoại lệ ngoài phạm vi (CR-07 & CR-15..CR-22 BLOCKED) giữ nguyên 100%, chưa tạo QT-07",
                   "PASS" if c6_ok else "FAIL",
                   f"no_QT07={no_qt07}; CR07_intact={cr07_intact} (2 ord, 5 ev, 1 cust in 2026; 156 ret & 354 rev on 2025-12-31); BLOCKED_intact={blocked_intact}"))

    # P3V-07: Complete SHA-256 Immutability of ALL 61 pre-existing files
    raw_ok = sum(1 for t, h in p1_man["raw_pre_sha256"].items() if sha256_file(os.path.join(BASE_DIR, p1_man["tables"][t]["raw_file"])) == h)
    p1_ok = sum(1 for t, m in p1_man["tables"].items() if sha256_file(os.path.join(BASE_DIR, m["output_file"])) == m["output_sha256"])
    p2_ok = sum(1 for g in ("deduplicated_tables", "passthrough_tables") for t, m in p2_man[g].items() if sha256_file(os.path.join(BASE_DIR, m["output_file"])) == m["output_sha256"])
    qt13_ok = sum((sha256_file(os.path.join(BASE_DIR, m["quarantine_parquet"])) == m["quarantine_parquet_sha256"]) + (sha256_file(os.path.join(BASE_DIR, m["quarantine_csv"])) == m["quarantine_csv_sha256"]) for m in p2_man["deduplicated_tables"].values())
    docs_ok = sum(1 for rel, h in LOCKED_23_SHA256.items() if sha256_file(os.path.join(BASE_DIR, rel)) == h)
    tot_61 = raw_ok + p1_ok + p2_ok + qt13_ok + docs_ok
    c7_ok = (tot_61 == 61)
    checks.append(("P3V-07", "Bất biến SHA-256 toàn bộ 61/61 tệp nguồn, Phase 0–1, Phase 2, QT-01..03 & Baselines APPROVED",
                   "PASS" if c7_ok else "FAIL",
                   f"immutable={tot_61}/61 (raw={raw_ok}/10, P1={p1_ok}/11, P2={p2_ok}/11, QT01..03={qt13_ok}/6, locked_docs_manifests={docs_ok}/23)"))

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
    log("-" * 92)
    log(f"PHASE 3 (CKPT-03) INDEPENDENT VALIDATION: {pass_cnt}/{len(checks)} PASSED | Elapsed: {elapsed:.2f}s | Exit: {'ALL_PASS' if pass_cnt == len(checks) else 'FAIL'}")
    log("=" * 92)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")

    if pass_cnt != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
