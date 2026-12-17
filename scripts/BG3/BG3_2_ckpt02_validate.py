# -*- coding: utf-8 -*-
"""
BG3.2 - CKPT-02 Duplicate Review Independent Validator
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Policy:
  - Independently verifies BG3_2_CKPT02_DUPLICATE_REGISTER.csv against Phase 0-1 Parquet copies.
  - Verifies 0 Quarantine files written, 0 deletions, and 100% SHA-256 immutability across:
      * 10/10 raw CSVs
      * 12/12 locked BG2 & BG3.1 APPROVED baselines
      * 11/11 Phase 0-1 Parquet working copies + 3/3 Phase 0-1 locked manifest/metrics/report
  - Writes execution log to logs/BG3/BG3_2_ckpt02_validation_log.txt.
"""

import csv
import datetime
import hashlib
import json
import os
import time
import pandas as pd

BASE_DIR = r"c:\Users\cong chua sofia\Downloads\COOLMATE"
WORK_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase1_auto_safe")
OUT_DIR = os.path.join(BASE_DIR, "reports", "BG3", "BG3.2")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_ckpt02_validation_log.txt")

LOCKED_BG2_BG31_SHA256 = {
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
}

LOCKED_PHASE1_META_SHA256 = {
    "data/cleaned/phase1_auto_safe/BG3_2_phase1_run_manifest.json": "50577ee84ab701a2d317a87cbdcf78ed554f47c83ca4872d2eccfb4c1cb970d8",
    "data/cleaned/phase1_auto_safe/BG3_2_phase1_validation_metrics.json": "3221477ff8eff2cde929249811680864b397c42267d3e10794d640ea39706e62",
    "reports/BG3/BG3.2/BG3_2_PHASE1_VALIDATION_REPORT.md": "9ef448c1703ce23e5e1e25eb42b5b5c2b4204e140b2753ab27956b1f0631fc6c",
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

    log("=" * 88)
    log("BG3.2 CKPT-02 DUPLICATE REVIEW - INDEPENDENT VALIDATION LOG")
    log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("=" * 88)

    reg_path = os.path.join(OUT_DIR, "BG3_2_CKPT02_DUPLICATE_REGISTER.csv")
    rev_path = os.path.join(OUT_DIR, "BG3_2_CKPT02_DUPLICATE_REVIEW.md")
    p1_manifest = json.load(open(os.path.join(WORK_DIR, "BG3_2_phase1_run_manifest.json"), encoding="utf-8"))

    reg_df = pd.read_csv(reg_path, dtype=str, keep_default_na=False)
    checks = []

    # CK2-01: Register structure, row counts, 0 empty cells, uniqueness
    tbl_counts = reg_df["table_name"].value_counts().to_dict()
    empty_cells = int((reg_df == "").sum().sum())
    uniq_key_pairs = len(reg_df.drop_duplicates(subset=["table_name", "key_value"])) == len(reg_df)
    uniq_qrid_pairs = len(reg_df.drop_duplicates(subset=["table_name", "quarantine_source_row_id"])) == len(reg_df)
    c1_ok = (
        len(reg_df) == 10150
        and len(reg_df.columns) == 19
        and tbl_counts == {"events": 6000, "sessions": 4000, "orders": 150}
        and empty_cells == 0
        and uniq_key_pairs
        and uniq_qrid_pairs
    )
    checks.append(("CK2-01", "Cấu trúc, số lượng & tính duy nhất của BG3_2_CKPT02_DUPLICATE_REGISTER.csv",
                   "PASS" if c1_ok else "FAIL",
                   f"rows={len(reg_df):,d}, cols={len(reg_df.columns)}, counts={tbl_counts}, empty={empty_cells}, uniq_key={uniq_key_pairs}, uniq_qrid={uniq_qrid_pairs}"))

    # CK2-02: Independent verification directly on Phase 0-1 Parquet (full-row equality of kept vs quarantine row)
    indep_details = {}
    indep_ok = True
    for tbl, kcol, exp_distinct, exp_extra in [
        ("sessions", "session_id", 1973412, 4000),
        ("events", "event_id", 2303330, 6000),
        ("orders", "order_id", 65165, 150),
    ]:
        df = pd.read_parquet(os.path.join(WORK_DIR, f"{tbl}.parquet"), engine="pyarrow")
        content_cols = [c for c in df.columns if c not in ("source_row_id", "source_file_sha256")]
        sub_reg = reg_df[reg_df["table_name"] == tbl]
        kept_rids = sub_reg["kept_source_row_id"].astype(int).to_numpy()
        quar_rids = sub_reg["quarantine_source_row_id"].astype(int).to_numpy()

        # Index directly by 0-based position = source_row_id - 1
        kept_slice = df.iloc[kept_rids - 1][content_cols].reset_index(drop=True)
        quar_slice = df.iloc[quar_rids - 1][content_cols].reset_index(drop=True)

        # Element-by-element exact equality including NaN == NaN
        exact_equal = kept_slice.equals(quar_slice)
        # Check head vs tail boundary
        head_ok = bool((kept_rids <= exp_distinct).all())
        tail_ok = bool(set(quar_rids.tolist()) == set(range(exp_distinct + 1, exp_distinct + exp_extra + 1)))
        # Check remaining head rows are 100% unique on key_col
        head_unique_ok = int(df.iloc[:exp_distinct][kcol].nunique()) == exp_distinct

        indep_details[tbl] = {
            "exact_df_equals": exact_equal,
            "all_kept_in_head": head_ok,
            "quar_is_exact_contiguous_tail": tail_ok,
            "head_100pct_unique_pk": head_unique_ok,
        }
        if not all(indep_details[tbl].values()):
            indep_ok = False

    checks.append(("CK2-02", "Kiểm chứng độc lập df.equals() cặp (kept vs quarantine) & khối đuôi liên tục trên 3 bảng",
                   "PASS" if indep_ok else "FAIL",
                   f"details={indep_details}"))

    # CK2-03: Quarantine copy design fields (source_row_id, reason_code, original_row_hash, restore_mapping) & 0 conflicts
    all_exact_type = bool((reg_df["duplicate_type"] == "EXACT_FULL_ROW_DUPLICATE").all())
    all_hash_match = bool((reg_df["hash_match_exact"] == "True").all())
    all_hash_len64 = bool((reg_df["original_row_hash"].str.len() == 64).all())
    all_reason_ok = bool((reg_df["reason_code"] == "EXACT_FULL_ROW_DUPLICATE").all())
    all_restore_ok = bool(reg_df["restore_mapping_spec"].str.startswith("UNION_ALL(").all())
    rev_txt = open(rev_path, encoding="utf-8").read()
    rev_has_req = all(k in rev_txt for k in ["source_row_id", "reason_code", "original_row_hash", "restore_mapping", "MIN_SOURCE_ROW_ID_CONTENT_INVARIANT", "READY_FOR_HUMAN_REVIEW"])
    c3_ok = all([all_exact_type, all_hash_match, all_hash_len64, all_reason_ok, all_restore_ok, rev_has_req])
    checks.append(("CK2-03", "Thiết kế Quarantine (source_row_id, reason_code, original_row_hash, restore_mapping) & 0 xung đột",
                   "PASS" if c3_ok else "FAIL",
                   f"exact_type=100%({all_exact_type}), hash_match=100%({all_hash_match}), sha256_len64={all_hash_len64}, restore_mapping={all_restore_ok}, review_doc_complete={rev_has_req}"))

    # CK2-04: Strict non-execution check (0 Quarantine data files, 0 Phase 2 outputs)
    qdir = os.path.join(BASE_DIR, "data", "quarantine")
    q_extra = [f for root, _, files in os.walk(qdir) for f in files if not f.startswith(".") and f.upper() != "README.MD"]
    cleaned_root_dirs = [d for d in os.listdir(os.path.join(BASE_DIR, "data", "cleaned")) if d.upper() != "README.MD"]
    c4_ok = (len(q_extra) == 0 and cleaned_root_dirs == ["phase1_auto_safe"])
    checks.append(("CK2-04", "Xác nhận CHƯA tạo dữ liệu Quarantine thực tế & CHƯA chạy Phase 2 deduplication",
                   "PASS" if c4_ok else "FAIL",
                   f"quarantine_data_files={len(q_extra)}, data/cleaned_entries={cleaned_root_dirs}"))

    # CK2-05: Full SHA-256 Immutability across 10 raw CSVs + 12 BG2/BG3.1 + 11 Phase 1 Parquets + 3 Phase 1 meta = 36 files
    raw_ok = 0
    for tbl, exp_sha in p1_manifest["raw_pre_sha256"].items():
        raw_file = p1_manifest["tables"][tbl]["raw_file"]
        if sha256_file(os.path.join(BASE_DIR, raw_file)) == exp_sha:
            raw_ok += 1
    pq_ok = 0
    for tbl, tmeta in p1_manifest["tables"].items():
        if sha256_file(os.path.join(BASE_DIR, tmeta["output_file"])) == tmeta["output_sha256"]:
            pq_ok += 1
    p1_meta_ok = sum(1 for rel, h in LOCKED_PHASE1_META_SHA256.items() if sha256_file(os.path.join(BASE_DIR, rel)) == h)
    bg231_ok = sum(1 for rel, h in LOCKED_BG2_BG31_SHA256.items() if sha256_file(os.path.join(BASE_DIR, rel)) == h)
    c5_ok = (raw_ok == 10 and pq_ok == 11 and p1_meta_ok == 3 and bg231_ok == 12)
    checks.append(("CK2-05", "Xác minh bất biến SHA-256 trên toàn bộ 36 tệp nguồn & baseline APPROVED",
                   "PASS" if c5_ok else "FAIL",
                   f"raw_10={raw_ok}/10; phase1_parquet={pq_ok}/11; phase1_meta={p1_meta_ok}/3; bg2_bg31_locked={bg231_ok}/12"))

    pass_cnt = 0
    for cid, title, status, detail in checks:
        if status == "PASS":
            pass_cnt += 1
        log(f"[{cid}] {status:4s} | {title}")
        log(f"         Evidence: {detail}")

    log("-" * 88)
    log("CKPT-02 ARTIFACT CHECKSUMS (SHA-256):")
    for p in [rev_path, reg_path]:
        log(f"  {os.path.relpath(p, BASE_DIR)} | {os.path.getsize(p):,d} bytes | {sha256_file(p)}")

    elapsed = time.time() - t0
    log("-" * 88)
    log(f"CKPT-02 VALIDATION SUMMARY: {pass_cnt}/{len(checks)} PASSED | Elapsed: {elapsed:.2f}s | Exit: {'ALL_PASS' if pass_cnt == len(checks) else 'FAIL'}")
    log("=" * 88)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")

    if pass_cnt != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
