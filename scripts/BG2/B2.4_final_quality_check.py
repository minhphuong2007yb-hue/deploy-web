"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
B2.4 – FINAL QUALITY CHECK (READ-ONLY, TARGETED VERIFICATION)

Kiểm tra độc lập 4 vấn đề trọng tâm trên dữ liệu gốc và CSV B2.4 hiện có:
1. Event timestamp: tái kiểm chứng 98.269 cặp đảo thứ tự, 16.939 session Strict Chronological,
   và số lượng event cùng loại trong 1 session (raw vs dedup event_id).
2. Funnel: kiểm tra công thức Presence vs Strict Chronological ở Session & Visitor và việc tách
   nhóm đối chiếu Orders độc lập khỏi cột Strict Chronological.
3. Customer ID: kiểm chứng quy luật quan sát được của sessions.customer_id trước/tại/sau đơn đầu tiên.
4. Thời gian chuyển đổi: kiểm chứng độc lập n, min, median, mean, tỷ lệ âm & quy tắc chọn timestamp.
"""

import csv
import json
import logging
import os
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

BASE_DIR = r"C:\Users\cong chua sofia\Downloads\COOLMATE"
B24_DIR = os.path.join(BASE_DIR, "reports", "BG2", "B2.4")
CHECK_LOG = os.path.join(BASE_DIR, "logs", "BG2", "B2.4_final_quality_check_log.txt")
MAIN_LOG = os.path.join(BASE_DIR, "logs", "BG2", "B2.4_execution_log.txt")
CHECK_JSON = os.path.join(BASE_DIR, "logs", "BG2", "B2.4_final_quality_check_results.json")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(CHECK_LOG, mode="w", encoding="utf-8"),
        logging.FileHandler(MAIN_LOG, mode="a", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("B2.4_Final_Quality_Check")

STEPS = ["view_product", "add_to_cart", "begin_checkout", "payment_submitted", "purchase"]


def main():
    t0 = time.time()
    log.info("=" * 88)
    log.info("BẮT ĐẦU B2.4 – FINAL QUALITY CHECK (READ-ONLY | 4 ĐIỂM KIỂM TRA)")
    log.info("=" * 88)

    # -------------------------------------------------------------------------
    # CHECK 1 & CHECK 4: TÁI KIỂM CHỨNG ĐỘC LẬP EVENTS BẰNG PURE-PYTHON csv.reader
    # -------------------------------------------------------------------------
    log.info("[CHECK 1 & 4] Đọc trực tiếp events.csv bằng csv.reader để kiểm chứng độc lập")
    seen_eids = set()
    raw_pair_cnt = Counter()
    dedup_pair_cnt = Counter()
    # Lưu event_ts (epoch int dùng datetime.fromisoformat) theo từng session_id & event_name
    from datetime import datetime

    sess_ev_ts = defaultdict(dict)  # sid -> {event_name: epoch_sec}
    multi_same_type_dedup = 0
    raw_rows = 0

    with open(os.path.join(BASE_DIR, "events.csv"), "r", encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        hdr = next(r)
        i_eid, i_sid, i_ts, i_en = hdr.index("event_id"), hdr.index("session_id"), hdr.index("event_ts"), hdr.index("event_name")
        for row in r:
            raw_rows += 1
            eid = row[i_eid].strip()
            sid = row[i_sid].strip()
            en = row[i_en].strip()
            raw_pair_cnt[(sid, en)] += 1
            if eid in seen_eids:
                continue
            seen_eids.add(eid)
            dedup_pair_cnt[(sid, en)] += 1
            if en in sess_ev_ts[sid]:
                multi_same_type_dedup += 1
            else:
                # Parse ISO YYYY-MM-DD HH:MM:SS
                sess_ev_ts[sid][en] = int(datetime.fromisoformat(row[i_ts].strip()).timestamp())

    raw_multi_same_type = sum(1 for c in raw_pair_cnt.values() if c > 1)
    dedup_max_same_type = max(dedup_pair_cnt.values())

    # Tái kiểm chứng 98.269 cặp đảo thứ tự & thống kê 4 khoảng thời gian bước phễu
    pair_diffs = {f"{a}->{b}": [] for a, b in zip(STEPS[:-1], STEPS[1:])}
    seq_counts = Counter()
    pres_counts = Counter()

    for sid, d in sess_ev_ts.items():
        for st in STEPS:
            if st in d:
                pres_counts[st] += 1
        # Tính chênh lệch từng cặp liên tiếp
        for a, b in zip(STEPS[:-1], STEPS[1:]):
            if a in d and b in d:
                pair_diffs[f"{a}->{b}"].append(d[b] - d[a])
        # Kiểm tra Strict Chronological từ bước 1 đến bước 5
        if "view_product" in d:
            seq_counts["view_product"] += 1
            if "add_to_cart" in d and d["add_to_cart"] >= d["view_product"]:
                seq_counts["add_to_cart"] += 1
                if "begin_checkout" in d and d["begin_checkout"] >= d["add_to_cart"]:
                    seq_counts["begin_checkout"] += 1
                    if "payment_submitted" in d and d["payment_submitted"] >= d["begin_checkout"]:
                        seq_counts["payment_submitted"] += 1
                        if "purchase" in d and d["purchase"] >= d["payment_submitted"]:
                            seq_counts["purchase"] += 1

    timing_verify = {}
    total_neg_pairs = 0
    for k, arr_list in pair_diffs.items():
        arr = np.array(arr_list, dtype=np.float64)
        neg_n = int(np.sum(arr < 0))
        total_neg_pairs += neg_n
        timing_verify[k] = {
            "n": int(len(arr)),
            "min": float(np.min(arr)),
            "median": float(np.median(arr)),
            "mean": round(float(np.mean(arr)), 2),
            "max": float(np.max(arr)),
            "neg_count": neg_n,
            "neg_rate_pct": round(neg_n / len(arr) * 100.0, 4),
        }

    assert total_neg_pairs == 98269, f"Expected 98269, got {total_neg_pairs}"
    assert seq_counts["purchase"] == 16939, f"Expected 16939, got {seq_counts['purchase']}"
    assert multi_same_type_dedup == 0 and dedup_max_same_type == 1

    log.info("  [C1] Independent csv.reader VERIFIED: total_neg_pairs=%d | seq_purchase=%d | dedup_max_same_type_per_session=%d (raw_multi_same_type=%d)",
             total_neg_pairs, seq_counts["purchase"], dedup_max_same_type, raw_multi_same_type)
    for k, v in timing_verify.items():
        log.info("  [C4] %-36s | n=%7d | min=%6.1fs | med=%5.1fs | mean=%6.2fs | neg=%5d (%.2f%%)",
                 k, v["n"], v["min"], v["median"], v["mean"], v["neg_count"], v["neg_rate_pct"])

    # -------------------------------------------------------------------------
    # CHECK 2: KIỂM TRA CÔNG THỨC & CẤU TRÚC SESSION/VISITOR FUNNEL CSV
    # -------------------------------------------------------------------------
    log.info("[CHECK 2] Kiểm tra công thức Presence & Strict Chronological trong 2 tệp CSV Funnel")
    sf = pd.read_csv(os.path.join(B24_DIR, "BG2_B2.4_session_funnel.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    vf = pd.read_csv(os.path.join(B24_DIR, "BG2_B2.4_visitor_funnel.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")

    # Kiểm tra các dòng orders (step 6, 7, 8) có đang bị đặt giá trị vào cột sequential_count không
    sf_ord_in_seq = sf[sf["step_order"].isin(["6", "7", "8"]) & (sf["sequential_count"] != "")].shape[0]
    vf_ord_in_seq = vf[vf["step_order"].isin(["6", "7", "8"]) & (vf["sequential_count"] != "")].shape[0]
    log.info("  [C2] Rows 6-8 (Orders) currently populated in sequential_count: session_funnel=%d, visitor_funnel=%d -> CẦN TÁCH RỜI",
             sf_ord_in_seq, vf_ord_in_seq)

    # -------------------------------------------------------------------------
    # CHECK 3: KIỂM CHỨNG QUY LUẬT QUAN SÁT ĐƯỢC CỦA sessions.customer_id
    # -------------------------------------------------------------------------
    log.info("[CHECK 3] Kiểm chứng quy luật quan sát được của sessions.customer_id trước / tại / sau đơn đầu tiên")
    sess = pd.read_csv(
        os.path.join(BASE_DIR, "sessions.csv"),
        usecols=["session_id", "visitor_id", "customer_id", "session_start"],
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    ).drop_duplicates(subset=["session_id"])
    ords = pd.read_csv(
        os.path.join(BASE_DIR, "orders.csv"),
        usecols=["order_id", "session_id", "customer_id", "order_ts", "order_status"],
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    ).drop_duplicates(subset=["order_id"])

    # Parse session_start & order_ts
    m_iso = sess["session_start"].str.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
    sess["sdt"] = pd.NaT
    sess.loc[m_iso, "sdt"] = pd.to_datetime(sess.loc[m_iso, "session_start"], format="%Y-%m-%d %H:%M:%S")
    sess.loc[~m_iso, "sdt"] = pd.to_datetime(sess.loc[~m_iso, "session_start"], format="%d/%m/%Y %H:%M")
    ords["odt"] = pd.to_datetime(ords["order_ts"], format="%Y-%m-%d %H:%M:%S")

    sid_to_vid = sess.set_index("session_id")["visitor_id"]
    sid_to_cid = sess.set_index("session_id")["customer_id"]
    ords["vid"] = ords["session_id"].map(sid_to_vid)
    ords["sess_cid"] = ords["session_id"].map(sid_to_cid)

    ords_sorted = ords.sort_values(["vid", "odt", "order_id"])
    ords_sorted["ord_rank"] = ords_sorted.groupby("vid").cumcount() + 1

    first_ords = ords_sorted[ords_sorted["ord_rank"] == 1]
    repeat_ords = ords_sorted[ords_sorted["ord_rank"] >= 2]

    fo_sess_cid_null = int((first_ords["sess_cid"] == "").sum())
    fo_sess_cid_nonnull = int((first_ords["sess_cid"] != "").sum())
    ro_sess_cid_null = int((repeat_ords["sess_cid"] == "").sum())
    ro_sess_cid_nonnull = int((repeat_ords["sess_cid"] != "").sum())

    # Kiểm tra toàn bộ 271.283 phiên có customer_id != NULL: có phiên nào xảy ra TRƯỚC đơn đầu tiên không?
    vid_to_fo_dt = first_ords.set_index("vid")["odt"]
    vid_to_fo_sid = first_ords.set_index("vid")["session_id"]
    sess_login = sess[sess["customer_id"] != ""].copy()
    sess_login["fo_dt"] = sess_login["visitor_id"].map(vid_to_fo_dt)
    sess_login["fo_sid"] = sess_login["visitor_id"].map(vid_to_fo_sid)

    login_no_order = int(sess_login["fo_dt"].isna().sum())
    login_before_fo = int((sess_login["sdt"] < sess_login["fo_dt"]).sum())
    login_at_fo_sid = int((sess_login["session_id"] == sess_login["fo_sid"]).sum())
    login_after_fo = int((sess_login["sdt"] > sess_login["fo_dt"]).sum())

    # Kiểm tra 4.863 khách không có customer_id trong sessions.csv: họ có bao nhiêu phiên sau đơn đầu tiên?
    buyers_no_login = set(first_ords["vid"]) - set(sess_login["visitor_id"])
    sess_of_no_login = sess[sess["visitor_id"].isin(buyers_no_login)].copy()
    sess_of_no_login["fo_dt"] = sess_of_no_login["visitor_id"].map(vid_to_fo_dt)
    no_login_sess_after_fo = int((sess_of_no_login["sdt"] > sess_of_no_login["fo_dt"]).sum())

    log.info("  [C3] First orders: sess_cid NULL=%d, NON-NULL=%d | Repeat orders: sess_cid NULL=%d, NON-NULL=%d",
             fo_sess_cid_null, fo_sess_cid_nonnull, ro_sess_cid_null, ro_sess_cid_nonnull)
    log.info("  [C3] All %d logged-in sessions: no_order=%d, before_1st_order=%d, at_1st_order_sid=%d, after_1st_order=%d",
             len(sess_login), login_no_order, login_before_fo, login_at_fo_sid, login_after_fo)
    log.info("  [C3] 4,863 buyers without any logged-in session: sessions strictly after 1st order_ts = %d",
             no_login_sess_after_fo)

    res = {
        "check_1_event_timestamp": {
            "raw_event_rows": raw_rows,
            "dedup_event_rows": len(seen_eids),
            "raw_session_event_type_gt1": raw_multi_same_type,
            "dedup_session_event_type_gt1": multi_same_type_dedup,
            "dedup_max_same_event_type_per_session": dedup_max_same_type,
            "total_out_of_order_pairs": total_neg_pairs,
            "session_presence_counts": dict(pres_counts),
            "session_strict_chronological_counts": dict(seq_counts),
        },
        "check_2_funnel_separation": {
            "session_funnel_orders_in_seq_col_before_fix": sf_ord_in_seq,
            "visitor_funnel_orders_in_seq_col_before_fix": vf_ord_in_seq,
        },
        "check_3_customer_id_observed_pattern": {
            "first_orders_sess_cid_null": fo_sess_cid_null,
            "first_orders_sess_cid_nonnull": fo_sess_cid_nonnull,
            "repeat_orders_sess_cid_null": ro_sess_cid_null,
            "repeat_orders_sess_cid_nonnull": ro_sess_cid_nonnull,
            "logged_in_sessions_total": len(sess_login),
            "logged_in_sessions_no_order": login_no_order,
            "logged_in_sessions_before_1st_order": login_before_fo,
            "logged_in_sessions_at_1st_order_sid": login_at_fo_sid,
            "logged_in_sessions_after_1st_order": login_after_fo,
            "buyers_without_logged_in_session": len(buyers_no_login),
            "sessions_after_1st_order_for_those_4863_buyers": no_login_sess_after_fo,
        },
        "check_4_step_timings": timing_verify,
        "duration_sec": round(time.time() - t0, 2),
    }
    with open(CHECK_JSON, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    log.info("=" * 88)
    log.info("HOÀN TẤT B2.4 FINAL QUALITY CHECK TRONG %.2f GIÂY | 0 LỖI", time.time() - t0)
    log.info("=" * 88)


if __name__ == "__main__":
    main()
