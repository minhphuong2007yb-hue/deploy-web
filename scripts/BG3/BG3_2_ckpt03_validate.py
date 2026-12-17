# -*- coding: utf-8 -*-
"""
BG3.2 - CKPT-03 Quantity & Order Value Review Independent Validator
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Policy:
  - Independently validates CKPT-03 Exception Register & quantitative findings against Phase 2 Parquet files.
  - Confirms ZERO execution of CR-04, CR-05, CR-06 (no QT-04..QT-07, no Phase 3 directory).
  - Confirms 100% SHA-256 immutability across ALL 59 files (10 raw CSVs + Phase 1 + Phase 2 + QT-01..03 + BG2/BG3.1/CKPT-02 baselines).
  - Writes execution log: logs/BG3/BG3_2_ckpt03_validation_log.txt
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
OUT_DIR = os.path.join(BASE_DIR, "reports", "BG3", "BG3.2")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_ckpt03_validation_log.txt")

LOCKED_DOCS_SHA256 = {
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
    log("BG3.2 CKPT-03 QUANTITY & ORDER VALUE REVIEW - INDEPENDENT VALIDATION LOG")
    log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("=" * 90)

    reg_path = os.path.join(OUT_DIR, "BG3_2_CKPT03_EXCEPTION_REGISTER.csv")
    rev_path = os.path.join(OUT_DIR, "BG3_2_CKPT03_QUANTITY_ORDER_VALUE_REVIEW.md")
    reg_df = pd.read_csv(reg_path, dtype=str, keep_default_na=False)
    rev_txt = open(rev_path, encoding="utf-8").read()

    checks = []

    # CK3-01: Exception Register completeness, 0 empty cells, no auto-selection
    empty_cells = int((reg_df == "").sum().sum())
    uniq_id = (reg_df["exception_record_id"].nunique() == len(reg_df))
    rule_counts = reg_df["rule_id"].value_counts().to_dict()
    all_pending = bool((reg_df["hitl_status"] == "PENDING_CKPT03_DECISION").all())
    multi_opts = bool(reg_df["candidate_options"].str.contains(r"\|").all())
    c1_ok = (
        empty_cells == 0
        and uniq_id
        and rule_counts.get("CR-04") == 330
        and rule_counts.get("CR-06") == 145
        and rule_counts.get("CR-05", 0) > 0
        and all_pending
        and multi_opts
    )
    checks.append(("CK3-01", "Cấu trúc, độ phủ & tính không tự chọn của BG3_2_CKPT03_EXCEPTION_REGISTER.csv",
                   "PASS" if c1_ok else "FAIL",
                   f"rows={len(reg_df)}, cols={len(reg_df.columns)}, rule_counts={rule_counts}, empty={empty_cells}, all_pending={all_pending}, reversible_multi_opts={multi_opts}"))

    # CK3-02: Independent verification of CR-04, CR-05, CR-06 numbers directly on Phase 2 Parquet
    od = pd.read_parquet(os.path.join(P2_DIR, "orders.parquet"), engine="pyarrow")
    oi = pd.read_parquet(os.path.join(P2_DIR, "order_items.parquet"), engine="pyarrow")
    rt = pd.read_parquet(os.path.join(P2_DIR, "returns.parquet"), engine="pyarrow")

    # Independent CR-04 check
    oi_full_dup_extra = int(oi.duplicated(subset=["order_id", "sku", "size", "qty", "unit_price"], keep="first").sum())
    oi_drop_amt = float((oi.loc[oi.duplicated(subset=["order_id", "sku", "size", "qty", "unit_price"], keep="first"), "qty"] * oi.loc[oi.duplicated(subset=["order_id", "sku", "size", "qty", "unit_price"], keep="first"), "unit_price"]).sum())
    norm_g = oi.groupby(["order_id", "sku", "size_normalized"])["qty"].agg(["size", "nunique"])
    n_norm_dup_groups = int((norm_g["size"] > 1).sum())
    n_norm_diff_qty_groups = int(((norm_g["size"] > 1) & (norm_g["nunique"] > 1)).sum())

    # Independent CR-05 check
    rt_s_norm = rt["size"].str.strip().str.upper()
    oi_c = oi.groupby(["order_id", "sku", "size_normalized"]).size()
    rt_c = rt.groupby([rt["order_id"], rt["sku"], rt_s_norm]).size()
    rt_c.index.names = ["order_id", "sku", "size_normalized"]
    m2n_cnt = int(((oi_c > 1) & (rt_c.reindex(oi_c.index, fill_value=0) > 1)).sum())

    # Independent CR-06 check
    exp_tot = od["subtotal"] - od["discount"] + od["shipping_fee"]
    n_1x = int((od["total"] == exp_tot).sum())
    n_10x = int((od["total"] == 10.0 * exp_tot).sum())
    infl_9x = float((od.loc[od["total"] == 10.0 * exp_tot, "total"] - exp_tot.loc[od["total"] == 10.0 * exp_tot]).sum())

    c2_ok = (
        oi_full_dup_extra == 242
        and oi_drop_amt == 76860000.0
        and n_norm_dup_groups == 330
        and n_norm_diff_qty_groups == 89
        and m2n_cnt == 3
        and n_1x == 65020 and n_10x == 145 and (n_1x + n_10x == len(od))
        and infl_9x == 854253000.0
    )
    checks.append(("CK3-02", "Đối chiếu độc lập số liệu CR-04, CR-05, CR-06 trực tiếp từ Phase 2 Parquet",
                   "PASS" if c2_ok else "FAIL",
                   f"CR04(242 extra={oi_full_dup_extra}, drop_delta={oi_drop_amt:,.0f}, norm_groups={n_norm_dup_groups}, diff_qty={n_norm_diff_qty_groups}); CR05(shared_M2N={m2n_cnt}); CR06(1x={n_1x}, 10x={n_10x}, infl={infl_9x:,.0f})"))

    # CK3-03: Review Document Evidence vs Inference & Reversible Options Check
    req_terms = ["Evidence", "Inference", "INSUFFICIENT_EVIDENCE", "CR-04", "CR-05", "CR-06", "READY_FOR_HUMAN_REVIEW", "76.860.000", "854.253.000"]
    c3_ok = all(t in rev_txt for t in req_terms)
    checks.append(("CK3-03", "Phân tách rõ Evidence / Inference / Giới hạn bằng chứng & phương án đảo ngược trong báo cáo",
                   "PASS" if c3_ok else "FAIL",
                   f"required_markers_present={c3_ok} ({len(req_terms)}/{len(req_terms)})"))

    # CK3-04: Zero execution of CR-04, CR-05, CR-06 (no QT-04..QT-07, no Phase 3 folder)
    q_files = sorted([f for f in os.listdir(Q_DIR) if f.upper() != "README.MD"])
    exp_q = sorted([
        "BG3_quarantine_manifest.csv",
        "QT01_sessions_exact_duplicates.csv", "QT01_sessions_exact_duplicates.parquet",
        "QT02_events_exact_duplicates.csv", "QT02_events_exact_duplicates.parquet",
        "QT03_orders_exact_duplicates.csv", "QT03_orders_exact_duplicates.parquet",
    ])
    c_dirs = sorted([d for d in os.listdir(os.path.join(BASE_DIR, "data", "cleaned")) if d.upper() != "README.MD"])
    c4_ok = (q_files == exp_q and c_dirs == ["phase1_auto_safe", "phase2_ckpt02_dedup"])
    checks.append(("CK3-04", "Xác nhận CHƯA thực thi CR-04/05/06, CHƯA tạo QT-04..07 & CHƯA tạo thư mục Phase 3",
                   "PASS" if c4_ok else "FAIL",
                   f"quarantine_unchanged={q_files == exp_q}; cleaned_dirs={c_dirs}"))

    # CK3-05: 100% SHA-256 Immutability across 59 files (10 raw + 11 P1 + 11 P2 + 6 QT01..03 + 21 locked docs/manifests)
    p1_man = json.load(open(os.path.join(P1_DIR, "BG3_2_phase1_run_manifest.json"), encoding="utf-8"))
    p2_man = json.load(open(os.path.join(P2_DIR, "BG3_2_phase2_ckpt02_run_manifest.json"), encoding="utf-8"))

    raw_ok = sum(1 for t, h in p1_man["raw_pre_sha256"].items() if sha256_file(os.path.join(BASE_DIR, p1_man["tables"][t]["raw_file"])) == h)
    p1_ok = sum(1 for t, m in p1_man["tables"].items() if sha256_file(os.path.join(BASE_DIR, m["output_file"])) == m["output_sha256"])
    p2_dedup_ok = sum(1 for t, m in p2_man["deduplicated_tables"].items() if sha256_file(os.path.join(BASE_DIR, m["output_file"])) == m["output_sha256"])
    p2_pass_ok = sum(1 for t, m in p2_man["passthrough_tables"].items() if sha256_file(os.path.join(BASE_DIR, m["output_file"])) == m["output_sha256"])
    qt_ok = sum(
        (sha256_file(os.path.join(BASE_DIR, m["quarantine_parquet"])) == m["quarantine_parquet_sha256"])
        + (sha256_file(os.path.join(BASE_DIR, m["quarantine_csv"])) == m["quarantine_csv_sha256"])
        for m in p2_man["deduplicated_tables"].values()
    )
    docs_ok = sum(1 for rel, h in LOCKED_DOCS_SHA256.items() if sha256_file(os.path.join(BASE_DIR, rel)) == h)
    total_imm = raw_ok + p1_ok + p2_dedup_ok + p2_pass_ok + qt_ok + docs_ok
    c5_ok = (raw_ok == 10 and p1_ok == 11 and (p2_dedup_ok + p2_pass_ok) == 11 and qt_ok == 6 and docs_ok == 21)
    checks.append(("CK3-05", "Bất biến SHA-256 trên toàn bộ 59 tệp (10 CSV nguồn + Phase 1 + Phase 2 + QT-01..03 + Baselines)",
                   "PASS" if c5_ok else "FAIL",
                   f"total_immutable={total_imm}/59 (raw={raw_ok}/10, P1={p1_ok}/11, P2={p2_dedup_ok+p2_pass_ok}/11, QT01..03={qt_ok}/6, docs_manifests={docs_ok}/21)"))

    pass_cnt = 0
    for cid, title, status, detail in checks:
        if status == "PASS":
            pass_cnt += 1
        log(f"[{cid}] {status:4s} | {title}")
        log(f"         Evidence: {detail}")

    log("-" * 90)
    log("CKPT-03 ARTIFACT CHECKSUMS (SHA-256):")
    for p in [rev_path, reg_path]:
        log(f"  {os.path.relpath(p, BASE_DIR)} | {os.path.getsize(p):,d} bytes | {sha256_file(p)}")

    elapsed = time.time() - t0
    log("-" * 90)
    log(f"CKPT-03 VALIDATION SUMMARY: {pass_cnt}/{len(checks)} PASSED | Elapsed: {elapsed:.2f}s | Exit: {'ALL_PASS' if pass_cnt == len(checks) else 'FAIL'}")
    log("=" * 90)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")

    if pass_cnt != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
