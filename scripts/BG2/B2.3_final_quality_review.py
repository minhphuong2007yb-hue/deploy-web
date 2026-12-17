"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
B2.3 – FINAL RECONCILIATION QUALITY REVIEW (READ-ONLY)

Mục tiêu: Kiểm chứng độc lập 4 hạng mục rà soát chất lượng cuối cùng đối với B2.3:
1. Rà soát kết luận UTM (campaign_id vs. traffic_channel vs. campaigns.channel & objective).
2. Phân rã loại trừ lẫn nhau 3.991 dòng CAMPAIGN_DAILY trong BG2_B2.3_clicks_sessions_reconciliation.csv.
3. Xác minh độc lập 10 chỉ tiêu purchase events vs. orders (raw & sau khử trùng tạm).
4. Kiểm chứng phân phối event/session và thành phần event_name thực tế của từng nhóm 0..5 và >5,
   đối chiếu tập 65.165 phiên có 5 event với tập phiên có purchase và đơn Đã giao / Hủy.

Nguyên tắc:
- Tuyệt đối chỉ đọc 10 CSV gốc (không sửa/xóa dữ liệu).
- Không chạy B2.4 hoặc BG3.
- Không tự phê duyệt.
"""

import csv
import json
import logging
import os
import sys
import time
from collections import Counter, defaultdict

import pandas as pd

BASE_DIR = r"C:\Users\cong chua sofia\Downloads\COOLMATE"
B23_DIR = os.path.join(BASE_DIR, "reports", "BG2", "B2.3")
REVIEW_LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.3_final_quality_review_log.txt")
MAIN_LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.3_execution_log.txt")
REVIEW_JSON_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.3_final_quality_review_results.json")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(REVIEW_LOG_PATH, mode="w", encoding="utf-8"),
        logging.FileHandler(MAIN_LOG_PATH, mode="a", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("B2.3_Final_Quality_Review")


def main():
    t0 = time.time()
    log.info("=" * 88)
    log.info("BẮT ĐẦU B2.3 – FINAL RECONCILIATION QUALITY REVIEW (READ-ONLY)")
    log.info("=" * 88)

    results = {}

    # -------------------------------------------------------------------------
    # CHECK 1: RÀ SOÁT KẾT LUẬN UTM (campaigns <-> sessions)
    # -------------------------------------------------------------------------
    log.info("[CHECK 1] Rà soát đối chiếu campaign_id, traffic_channel và campaigns.(channel, objective)")
    camp = pd.read_csv(os.path.join(BASE_DIR, "campaigns.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    sess = pd.read_csv(
        os.path.join(BASE_DIR, "sessions.csv"),
        usecols=["session_id", "traffic_channel", "campaign_id"],
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    sess_dedup = sess.drop_duplicates(subset=["session_id"]).copy()
    sess_dedup["cid"] = sess_dedup["campaign_id"].str.strip()
    sess_dedup["tc_raw"] = sess_dedup["traffic_channel"].str.strip()
    sess_dedup["tc_low"] = sess_dedup["tc_raw"].str.lower()

    camp_idx = camp.set_index("campaign_id")
    sess_has_cid = sess_dedup[sess_dedup["cid"] != ""].copy()
    sess_no_cid = sess_dedup[sess_dedup["cid"] == ""].copy()

    cid_in_camp = int(sess_has_cid["cid"].isin(camp_idx.index).sum())
    cid_not_in_camp = len(sess_has_cid) - cid_in_camp

    sess_has_cid["camp_channel"] = sess_has_cid["cid"].map(camp_idx["channel"])
    sess_has_cid["camp_objective"] = sess_has_cid["cid"].map(camp_idx["objective"])

    # 1a. So sánh trực tiếp sessions.traffic_channel với campaigns.channel (KHÔNG dùng objective)
    direct_ch_exact_match = int((sess_has_cid["tc_raw"] == sess_has_cid["camp_channel"]).sum())
    direct_ch_lower_match = int((sess_has_cid["tc_low"] == sess_has_cid["camp_channel"].str.lower()).sum())
    direct_ch_lower_mismatch = len(sess_has_cid) - direct_ch_lower_match

    # 1b. Kiểm tra ánh xạ trên TẬP CÓ campaign_id vs. TOÀN BỘ sessions (bao gồm campaign_id NULL)
    # Kênh Email xuất hiện ở CẢ nhóm có campaign_id (7,252) VÀ nhóm không có campaign_id (73,962)
    email_with_cid = int((sess_has_cid["tc_low"] == "email").sum())
    email_without_cid = int((sess_no_cid["tc_low"] == "email").sum())

    # Kiểm tra bảng chéo (camp_channel, camp_objective) x tc_low trên nhóm có campaign_id
    ct_pairs = sess_has_cid.groupby(["camp_channel", "camp_objective", "tc_low"]).size().reset_index(name="distinct_sessions")
    # Kiểm tra trong campaigns.csv: channel và objective có song ánh với nhau không?
    camp_ch_to_obj = camp.groupby("channel")["objective"].nunique().to_dict()
    camp_obj_to_ch = camp.groupby("objective")["channel"].nunique().to_dict()
    # Số cặp (channel, objective) duy nhất trong campaigns
    distinct_camp_pairs = int(camp[["channel", "objective"]].drop_duplicates().shape[0])
    # Số giá trị tc_low duy nhất trong nhóm có campaign_id vs toàn bộ sessions
    distinct_tc_low_with_cid = int(sess_has_cid["tc_low"].nunique())
    distinct_tc_low_all = int(sess_dedup["tc_low"].nunique())
    # Có bất kỳ tc_low nào ở nhóm có campaign_id ánh xạ tới >1 cặp (channel, objective)?
    tc_to_pair_cnt = ct_pairs.groupby("tc_low").size().to_dict()
    pair_to_tc_cnt = ct_pairs.groupby(["camp_channel", "camp_objective"]).size().to_dict()

    # Kiểm tra cột của sessions.csv để khẳng định sessions không có cột objective
    with open(os.path.join(BASE_DIR, "sessions.csv"), "r", encoding="utf-8-sig") as f:
        sess_all_cols = next(csv.reader(f))

    results["check_1_utm"] = {
        "sessions_columns": sess_all_cols,
        "sessions_has_objective_col": "objective" in sess_all_cols,
        "distinct_sessions_total": len(sess_dedup),
        "distinct_sessions_with_campaign_id": len(sess_has_cid),
        "distinct_sessions_without_campaign_id": len(sess_no_cid),
        "campaign_id_matched_in_campaigns": cid_in_camp,
        "campaign_id_unknown": cid_not_in_camp,
        "direct_traffic_channel_eq_camp_channel_exact": direct_ch_exact_match,
        "direct_traffic_channel_eq_camp_channel_lower": direct_ch_lower_match,
        "direct_traffic_channel_neq_camp_channel_lower": direct_ch_lower_mismatch,
        "direct_lower_match_rate_pct": round(direct_ch_lower_match / len(sess_has_cid) * 100.0, 4),
        "campaigns_channel_to_objective_nunique": camp_ch_to_obj,
        "campaigns_objective_to_channel_nunique": camp_obj_to_ch,
        "distinct_camp_channel_objective_pairs": distinct_camp_pairs,
        "distinct_tc_low_with_campaign_id": distinct_tc_low_with_cid,
        "distinct_tc_low_all_sessions": distinct_tc_low_all,
        "email_sessions_with_campaign_id": email_with_cid,
        "email_sessions_without_campaign_id": email_without_cid,
        "cross_tab_with_campaign_id": ct_pairs.to_dict(orient="records"),
        "tc_low_to_camp_pair_counts": tc_to_pair_cnt,
        "camp_pair_to_tc_low_counts": {f"{k[0]} | {k[1]}": int(v) for k, v in pair_to_tc_cnt.items()},
    }
    log.info("  [C1] sessions has 'objective' col: %s", "objective" in sess_all_cols)
    log.info("  [C1] Direct LOWER(traffic_channel) == LOWER(campaigns.channel): %s / %s (%.2f%%) | mismatch=%s",
             f"{direct_ch_lower_match:,}", f"{len(sess_has_cid):,}",
             direct_ch_lower_match / len(sess_has_cid) * 100.0, f"{direct_ch_lower_mismatch:,}")
    log.info("  [C1] campaigns channel->objective nunique=%s | objective->channel nunique=%s", camp_ch_to_obj, camp_obj_to_ch)
    log.info("  [C1] Email sessions: with_cid=%s, without_cid=%s (tc_low='email' NOT unique to campaign-tagged subset)",
             f"{email_with_cid:,}", f"{email_without_cid:,}")

    # -------------------------------------------------------------------------
    # CHECK 2: PHÂN LOẠI LOẠI TRỪ LẪN NHAU 3.991 DÒNG CAMPAIGN_DAILY
    # -------------------------------------------------------------------------
    log.info("[CHECK 2] Kiểm tra phân rã 3.991 dòng CAMPAIGN_DAILY trong BG2_B2.3_clicks_sessions_reconciliation.csv")
    cs_csv = pd.read_csv(
        os.path.join(B23_DIR, "BG2_B2.3_clicks_sessions_reconciliation.csv"),
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    daily = cs_csv[cs_csv["reconciliation_level"] == "CAMPAIGN_DAILY"].copy()
    daily["sp"] = daily["spend_days_recorded"].astype(int)
    daily["se"] = daily["session_days_recorded"].astype(int)

    # Phân loại loại trừ lẫn nhau
    def classify_daily(r):
        if r["sp"] == 1 and r["se"] == 1:
            return "BOTH_SPEND_AND_SESSION"
        if r["sp"] == 1 and r["se"] == 0:
            return "SPEND_ONLY"
        if r["sp"] == 0 and r["se"] == 1:
            if r["channel"] == "Email":
                return "SESSION_ONLY_EMAIL_NO_SPEND_TABLE"
            return "SESSION_ONLY_PAID_CAMPAIGN"
        return "OTHER"

    daily["mece_group"] = daily.apply(classify_daily, axis=1)
    mece_counts = daily["mece_group"].value_counts().to_dict()
    mece_by_channel = daily.groupby(["mece_group", "channel"]).size().reset_index(name="row_count").to_dict(orient="records")

    # Kiểm tra trùng khóa (campaign_id, date) trong CAMPAIGN_DAILY
    daily_unique_keys = int(daily[["campaign_id", "date"]].drop_duplicates().shape[0])
    total_daily = len(daily)
    sum_mece = sum(mece_counts.values())
    assert total_daily == 3991 and sum_mece == 3991 and daily_unique_keys == 3991

    # Kiểm tra đối chiếu với ad_daily_spend gốc (3.677 dòng) và số ngày null spend_vnd (33 dòng nằm trong BOTH)
    spend_raw = pd.read_csv(os.path.join(BASE_DIR, "ad_daily_spend.csv"), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    null_spend_keys = set(zip(spend_raw.loc[spend_raw["spend_vnd"].str.strip() == "", "campaign_id"], spend_raw.loc[spend_raw["spend_vnd"].str.strip() == "", "date"]))
    daily_keys_both = set(zip(daily.loc[daily["mece_group"] == "BOTH_SPEND_AND_SESSION", "campaign_id"], daily.loc[daily["mece_group"] == "BOTH_SPEND_AND_SESSION", "date"]))
    null_spend_in_both = len(null_spend_keys & daily_keys_both)

    results["check_2_campaign_daily"] = {
        "total_campaign_daily_rows": total_daily,
        "unique_campaign_date_keys": daily_unique_keys,
        "mece_counts": mece_counts,
        "mece_sum_equals_3991": (sum_mece == 3991),
        "spend_only_count": mece_counts.get("SPEND_ONLY", 0),
        "session_only_total": mece_counts.get("SESSION_ONLY_PAID_CAMPAIGN", 0) + mece_counts.get("SESSION_ONLY_EMAIL_NO_SPEND_TABLE", 0),
        "session_only_paid_kol": mece_counts.get("SESSION_ONLY_PAID_CAMPAIGN", 0),
        "session_only_email": mece_counts.get("SESSION_ONLY_EMAIL_NO_SPEND_TABLE", 0),
        "both_spend_and_session": mece_counts.get("BOTH_SPEND_AND_SESSION", 0),
        "both_with_null_spend_vnd_rows": null_spend_in_both,
        "other_count": mece_counts.get("OTHER", 0),
        "paid_subtotal_3677_plus_272": mece_counts.get("BOTH_SPEND_AND_SESSION", 0) + mece_counts.get("SESSION_ONLY_PAID_CAMPAIGN", 0),
        "gap_to_3991_explained_by_email_42": total_daily - (mece_counts.get("BOTH_SPEND_AND_SESSION", 0) + mece_counts.get("SESSION_ONLY_PAID_CAMPAIGN", 0)),
        "mece_by_channel": mece_by_channel,
    }
    log.info("  [C2] Total CAMPAIGN_DAILY=%d | BOTH=%d (incl. %d spend_vnd NULL) | SPEND_ONLY=%d | SESSION_ONLY=%d (Paid/KOL=%d + Email=%d) | OTHER=%d | SUM=%d",
             total_daily, mece_counts.get("BOTH_SPEND_AND_SESSION", 0), null_spend_in_both,
             mece_counts.get("SPEND_ONLY", 0),
             mece_counts.get("SESSION_ONLY_PAID_CAMPAIGN", 0) + mece_counts.get("SESSION_ONLY_EMAIL_NO_SPEND_TABLE", 0),
             mece_counts.get("SESSION_ONLY_PAID_CAMPAIGN", 0),
             mece_counts.get("SESSION_ONLY_EMAIL_NO_SPEND_TABLE", 0),
             mece_counts.get("OTHER", 0), sum_mece)

    # -------------------------------------------------------------------------
    # CHECK 3: XÁC MINH ĐỘC LẬP 10 CHỈ TIÊU PURCHASE EVENTS VS. ORDERS
    # -------------------------------------------------------------------------
    log.info("[CHECK 3] Xác minh độc lập 10 chỉ tiêu purchase events vs. orders (pure-Python csv.reader + pandas)")
    # Luồng độc lập 1: pure-Python csv.reader trực tiếp từ đĩa
    p_raw_cnt = 0
    p_eid_to_sid = {}
    p_sid_raw_cnt = Counter()
    p_sid_dedup_eids = defaultdict(set)
    ev_cols = None
    with open(os.path.join(BASE_DIR, "events.csv"), "r", encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        ev_cols = next(r)
        i_eid, i_sid, i_en = ev_cols.index("event_id"), ev_cols.index("session_id"), ev_cols.index("event_name")
        for row in r:
            if row[i_en].strip() == "purchase":
                p_raw_cnt += 1
                eid = row[i_eid].strip()
                sid = row[i_sid].strip()
                p_sid_raw_cnt[sid] += 1
                p_eid_to_sid[eid] = sid
                p_sid_dedup_eids[sid].add(eid)

    o_raw_cnt = 0
    o_oid_to_sid = {}
    o_oid_to_status = {}
    o_sid_raw_cnt = Counter()
    o_sid_dedup_oids = defaultdict(set)
    with open(os.path.join(BASE_DIR, "orders.csv"), "r", encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        ohdr = next(r)
        i_oid, i_sid, i_st = ohdr.index("order_id"), ohdr.index("session_id"), ohdr.index("order_status")
        for row in r:
            o_raw_cnt += 1
            oid = row[i_oid].strip()
            sid = row[i_sid].strip()
            o_sid_raw_cnt[sid] += 1
            o_oid_to_sid[oid] = sid
            o_oid_to_status[oid] = row[i_st].strip()
            o_sid_dedup_oids[sid].add(oid)

    p_sids_dedup = set(p_sid_dedup_eids.keys())
    o_sids_dedup = set(o_sid_dedup_oids.keys())

    sess_multi_p_raw = sum(1 for sid, c in p_sid_raw_cnt.items() if c > 1)
    sess_multi_p_dedup = sum(1 for sid, s in p_sid_dedup_eids.items() if len(s) > 1)
    sess_multi_o_raw = sum(1 for sid, c in o_sid_raw_cnt.items() if c > 1)
    sess_multi_o_dedup = sum(1 for sid, s in o_sid_dedup_oids.items() if len(s) > 1)

    matched_sids = p_sids_dedup & o_sids_dedup
    p_without_o = p_sids_dedup - o_sids_dedup
    o_without_p = o_sids_dedup - p_sids_dedup

    # Đếm đơn Đã giao vs Hủy theo distinct session
    delivered_sids = {o_oid_to_sid[oid] for oid, st in o_oid_to_status.items() if st == "Đã giao"}
    cancelled_sids = {o_oid_to_sid[oid] for oid, st in o_oid_to_status.items() if st == "Hủy"}

    results["check_3_purchase_orders"] = {
        "events_columns": ev_cols,
        "events_has_order_id": ("order_id" in ev_cols),
        "1_purchase_event_raw": p_raw_cnt,
        "2_purchase_event_id_unique": len(p_eid_to_sid),
        "3_sessions_with_purchase_after_dedup": len(p_sids_dedup),
        "4_order_id_unique": len(o_oid_to_sid),
        "5_sessions_with_order_after_dedup": len(o_sids_dedup),
        "6a_sessions_with_multi_purchase_raw": sess_multi_p_raw,
        "6b_sessions_with_multi_purchase_after_dedup": sess_multi_p_dedup,
        "7a_sessions_with_multi_order_raw": sess_multi_o_raw,
        "7b_sessions_with_multi_order_after_dedup": sess_multi_o_dedup,
        "8_unique_matched_sessions_both_sides": len(matched_sids),
        "9_purchase_without_order_same_session": len(p_without_o),
        "10_order_without_purchase_same_session": len(o_without_p),
        "orders_raw_count": o_raw_cnt,
        "delivered_order_sessions": len(delivered_sids),
        "cancelled_order_sessions": len(cancelled_sids),
    }
    log.info("  [C3] p_raw=%d | p_eid_uniq=%d | p_sid=%d | o_oid_uniq=%d | o_sid=%d",
             p_raw_cnt, len(p_eid_to_sid), len(p_sids_dedup), len(o_oid_to_sid), len(o_sids_dedup))
    log.info("  [C3] multi_p (raw=%d, dedup=%d) | multi_o (raw=%d, dedup=%d) | matched=%d | p_only=%d | o_only=%d",
             sess_multi_p_raw, sess_multi_p_dedup, sess_multi_o_raw, sess_multi_o_dedup,
             len(matched_sids), len(p_without_o), len(o_without_p))

    # -------------------------------------------------------------------------
    # CHECK 4: PHÂN PHỐI EVENT/SESSION & THÀNH PHẦN THỰC TẾ CỦA TỪNG NHÓM 0..5, >5
    # -------------------------------------------------------------------------
    log.info("[CHECK 4] Kiểm chứng phân phối event/session và tổ hợp event_name thực tế sau khử trùng event_id")
    ev = pd.read_csv(
        os.path.join(BASE_DIR, "events.csv"),
        usecols=["event_id", "session_id", "event_name"],
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    ev_dedup = ev.drop_duplicates(subset=["event_id"]).copy()
    all_sess_set = set(sess_dedup["session_id"])

    # Gom danh sách event_name theo từng session_id trên bản đã khử trùng event_id
    # Dùng groupby nhanh bằng dict để kiểm tra chính xác tổ hợp sự kiện cho từng nhóm k = 1..max
    sess_ev_list = defaultdict(list)
    for sid, ename in zip(ev_dedup["session_id"].values, ev_dedup["event_name"].values):
        sess_ev_list[sid].append(ename)

    bucket_counts = Counter()
    bucket_combos = defaultdict(Counter)
    sids_eq5 = set()
    sids_gt5 = set()

    for sid in all_sess_set:
        evs = sess_ev_list.get(sid)
        if not evs:
            bucket_counts[0] += 1
        else:
            k = len(evs)
            bucket_counts[k] += 1
            combo_key = " + ".join(sorted(evs))
            bucket_combos[k][combo_key] += 1
            if k == 5:
                sids_eq5.add(sid)
            elif k > 5:
                sids_gt5.add(sid)

    # Đối chiếu tập 65.165 phiên có đúng 5 event với tập phiên có purchase event & đơn Đã giao / Hủy
    eq5_and_purchase = len(sids_eq5 & p_sids_dedup)
    eq5_without_purchase = len(sids_eq5 - p_sids_dedup)
    purchase_not_eq5 = len(p_sids_dedup - sids_eq5)
    eq5_and_delivered = len(sids_eq5 & delivered_sids)
    eq5_and_cancelled = len(sids_eq5 & cancelled_sids)

    # Kiểm tra tổng số sessions & tổng số unique events từ phân phối
    dist_sess_sum = sum(bucket_counts.values())
    dist_ev_weighted_sum = sum(k * c for k, c in bucket_counts.items())
    assert dist_sess_sum == len(all_sess_set) == 1973412
    assert dist_ev_weighted_sum == len(ev_dedup) == 2303330

    results["check_4_event_distribution"] = {
        "distinct_sessions_total": dist_sess_sum,
        "unique_events_total": dist_ev_weighted_sum,
        "distribution_k_0_to_gt5": {
            "0": bucket_counts.get(0, 0),
            "1": bucket_counts.get(1, 0),
            "2": bucket_counts.get(2, 0),
            "3": bucket_counts.get(3, 0),
            "4": bucket_counts.get(4, 0),
            "5": bucket_counts.get(5, 0),
            "gt_5": sum(c for k, c in bucket_counts.items() if k > 5),
        },
        "exact_event_combinations_by_k": {
            str(k): dict(bucket_combos[k]) for k in sorted(bucket_combos.keys())
        },
        "sessions_with_exact_5_events": len(sids_eq5),
        "eq5_and_has_purchase_event": eq5_and_purchase,
        "eq5_without_purchase_event": eq5_without_purchase,
        "purchase_event_not_in_eq5": purchase_not_eq5,
        "set_eq5_equals_set_purchase": (sids_eq5 == p_sids_dedup),
        "eq5_with_delivered_order": eq5_and_delivered,
        "eq5_with_cancelled_order": eq5_and_cancelled,
    }
    log.info("  [C4] Dist (0..5, >5): %s | sum_sess=%s | sum_ev=%s",
             results["check_4_event_distribution"]["distribution_k_0_to_gt5"],
             f"{dist_sess_sum:,}", f"{dist_ev_weighted_sum:,}")
    for k in sorted(bucket_combos.keys()):
        log.info("  [C4] k=%d combinations: %s", k, dict(bucket_combos[k]))
    log.info("  [C4] eq5 (%d) vs purchase (%d): both=%d, eq5_only=%d, purchase_only=%d | delivered=%d, cancelled=%d",
             len(sids_eq5), len(p_sids_dedup), eq5_and_purchase, eq5_without_purchase, purchase_not_eq5,
             eq5_and_delivered, eq5_and_cancelled)

    with open(REVIEW_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    log.info("=" * 88)
    log.info("HOÀN TẤT B2.3 FINAL QUALITY REVIEW CHECKS TRONG %.2f GIÂY | 0 LỖI", time.time() - t0)
    log.info("=" * 88)


if __name__ == "__main__":
    main()
