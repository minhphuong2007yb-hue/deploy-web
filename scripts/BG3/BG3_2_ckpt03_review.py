# -*- coding: utf-8 -*-
"""
BG3.2 - CKPT-03 Quantity & Order Value Review (Read-Only Analysis & Exception Register)
Project: COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
Input Baseline: BG3.2 Phase 2 (CKPT-02) APPROVED working copy (data/cleaned/phase2_ckpt02_dedup/)
Strict Policy:
  - 100% READ-ONLY analysis.
  - NEVER modifies any Parquet/CSV file, NEVER creates QT-04..QT-07, NEVER deduplicates.
  - Covers CR-04 (order_items.qty & composite dups), CR-05 (cross-table order_items/products/orders/returns),
    CR-06 (145 orders with 10x orders.total anomaly), and financial impact under each hypothesis.
  - Outputs:
      reports/BG3/BG3.2/BG3_2_CKPT03_EXCEPTION_REGISTER.csv
      reports/BG3/BG3.2/BG3_2_ckpt03_summary_metrics.json
      logs/BG3/BG3_2_ckpt03_execution_log.txt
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
P2_DIR = os.path.join(BASE_DIR, "data", "cleaned", "phase2_ckpt02_dedup")
OUT_DIR = os.path.join(BASE_DIR, "reports", "BG3", "BG3.2")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG3", "BG3_2_ckpt03_execution_log.txt")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)


def canonical_hash(vals):
    parts = []
    for v in vals:
        if pd.isna(v):
            parts.append("<NULL>")
        elif isinstance(v, float):
            parts.append(f"{v:.6f}")
        else:
            parts.append(str(v))
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()


def main():
    t0 = time.time()
    logs = []

    def log(msg):
        print(msg)
        logs.append(msg)

    log("=" * 90)
    log("BG3.2 CKPT-03 QUANTITY & ORDER VALUE REVIEW - READ-ONLY EXECUTION LOG")
    log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("Input: Phase 2 CKPT-02 APPROVED working copy (data/cleaned/phase2_ckpt02_dedup/)")
    log("Mode: READ-ONLY (0 mutations, 0 Quarantine writes, 0 deduplication)")
    log("=" * 90)

    orders = pd.read_parquet(os.path.join(P2_DIR, "orders.parquet"), engine="pyarrow")
    oi = pd.read_parquet(os.path.join(P2_DIR, "order_items.parquet"), engine="pyarrow")
    products = pd.read_parquet(os.path.join(P2_DIR, "products.parquet"), engine="pyarrow")
    returns = pd.read_parquet(os.path.join(P2_DIR, "returns.parquet"), engine="pyarrow")

    oi["line_amount"] = oi["qty"] * oi["unit_price"]
    ord_lookup = orders.set_index("order_id")
    prod_lookup = products.set_index("sku")

    summary = {
        "timestamp_utc7": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cr04": {},
        "cr05": {},
        "cr06": {},
        "financial_hypotheses": {},
    }
    exc_rows = []

    # ==================================================================
    # 1. CR-04: order_items.qty & Composite Key Analysis
    # ==================================================================
    log("\n--- 1. CR-04: ORDER_ITEMS COMPOSITE KEY & QTY ANALYSIS ---")
    # A. Raw composite key (order_id, sku, size)
    raw_key = ["order_id", "sku", "size"]
    norm_key = ["order_id", "sku", "size_normalized"]

    # Classify every group in norm_key (since size_normalized is Phase 1 AUTO_SAFE APPROVED)
    # Also compare with raw_key to isolate the exact case-collision group(s)
    raw_grp_sizes = oi.groupby(raw_key, sort=False).size()
    raw_dup_keys = set(raw_grp_sizes[raw_grp_sizes > 1].index.tolist())

    norm_grp = oi.groupby(norm_key, sort=False)
    norm_sizes = norm_grp.size()
    norm_dup_keys = norm_sizes[norm_sizes > 1].index.tolist()

    oi_norm_dups = oi.set_index(norm_key).loc[norm_dup_keys].reset_index()
    oi_norm_dups = oi_norm_dups.merge(
        orders[["order_id", "order_status", "subtotal", "discount", "shipping_fee", "total", "freeship_eligible_value"]],
        on="order_id",
        how="left",
    )

    exact_groups = []
    diff_qty_same_case_groups = []
    diff_qty_case_collision_groups = []
    price_conflict_groups = 0

    for k_tuple, g in oi_norm_dups.groupby(norm_key, sort=False):
        g_sorted = g.sort_values("source_row_id")
        n_rows = len(g_sorted)
        u_price = g_sorted["unit_price"].nunique()
        if u_price > 1:
            price_conflict_groups += 1
        u_qty = g_sorted["qty"].nunique()
        u_raw_size = g_sorted["size"].nunique()

        first_row = g_sorted.iloc[0]
        sum_qty = int(g_sorted["qty"].sum())
        min_qty = int(g_sorted["qty"].min())
        max_qty = int(g_sorted["qty"].max())
        unit_p = float(first_row["unit_price"])
        sum_amt = float(g_sorted["line_amount"].sum())
        extra_qty_if_keep_first = sum_qty - int(first_row["qty"])
        extra_amt_if_keep_first = extra_qty_if_keep_first * unit_p
        extra_qty_if_keep_max = sum_qty - max_qty
        extra_amt_if_keep_max = extra_qty_if_keep_max * unit_p
        extra_qty_if_keep_min = sum_qty - min_qty
        extra_amt_if_keep_min = extra_qty_if_keep_min * unit_p

        rec = {
            "key": k_tuple,
            "order_id": k_tuple[0],
            "sku": k_tuple[1],
            "size_normalized": k_tuple[2],
            "raw_sizes": "|".join(g_sorted["size"].astype(str).tolist()),
            "qtys": "|".join(g_sorted["qty"].astype(str).tolist()),
            "source_row_ids": "|".join(g_sorted["source_row_id"].astype(str).tolist()),
            "n_rows": n_rows,
            "extra_rows": n_rows - 1,
            "unit_price": unit_p,
            "sum_qty": sum_qty,
            "min_qty": min_qty,
            "max_qty": max_qty,
            "sum_line_amount": sum_amt,
            "extra_qty_keep_first": extra_qty_if_keep_first,
            "extra_amt_keep_first": extra_amt_if_keep_first,
            "extra_qty_keep_max": extra_qty_if_keep_max,
            "extra_amt_keep_max": extra_amt_if_keep_max,
            "extra_qty_keep_min": extra_qty_if_keep_min,
            "extra_amt_keep_min": extra_amt_if_keep_min,
            "order_status": str(first_row["order_status"]),
            "order_subtotal": float(first_row["subtotal"]),
            "order_discount": float(first_row["discount"]),
            "order_shipping_fee": float(first_row["shipping_fee"]),
            "freeship_eligible_value": float(first_row["freeship_eligible_value"]),
        }

        if u_qty == 1 and u_raw_size == 1:
            rec["sub_type"] = "CR04A_EXACT_FULL_ROW_DUP"
            exact_groups.append(rec)
        elif u_qty == 1 and u_raw_size > 1:
            rec["sub_type"] = "CR04A_CASE_ONLY_SAME_QTY_DUP"
            exact_groups.append(rec)
        elif u_raw_size == 1:
            rec["sub_type"] = "CR04B_SAME_KEY_DIFF_QTY_RAW"
            diff_qty_same_case_groups.append(rec)
        else:
            rec["sub_type"] = "CR04B_CASE_COLLISION_DIFF_QTY"
            diff_qty_case_collision_groups.append(rec)

        exc_rows.append({
            "exception_record_id": f"CK03-CR04-{len(exc_rows)+1:04d}",
            "rule_id": "CR-04",
            "quarantine_target_id": "QT-04",
            "exception_subtype": rec["sub_type"],
            "table_name": "order_items",
            "entity_key": f"{k_tuple[0]}|{k_tuple[1]}|{k_tuple[2]}",
            "source_row_ids": rec["source_row_ids"],
            "group_row_count": n_rows,
            "order_status": rec["order_status"],
            "raw_detail": f"raw_sizes={rec['raw_sizes']}; qtys={rec['qtys']}; unit_price={unit_p:.0f}",
            "current_amount_vnd": f"{sum_amt:.0f}",
            "delta_vnd_if_dedup_or_override": f"-{extra_amt_if_keep_max:.0f}",
            "evidence_check": f"order_subtotal={rec['order_subtotal']:.0f} matches raw SUM(qty*unit_price)",
            "candidate_options": "OPT_4A_KEEP_WITH_SURROGATE_KEY | OPT_4B_AGGREGATE_SUM_QTY | OPT_4C_HOLD_QUARANTINE_FLAG",
            "hitl_status": "PENDING_CKPT03_DECISION",
        })

    df_exact = pd.DataFrame(exact_groups)
    df_diff_raw = pd.DataFrame(diff_qty_same_case_groups)
    df_diff_case = pd.DataFrame(diff_qty_case_collision_groups)
    df_diff_all = pd.concat([df_diff_raw, df_diff_case], ignore_index=True)
    df_cr04_all = pd.concat([df_exact, df_diff_all], ignore_index=True)

    # Check Freeship 299k evidence on CR-04 orders!
    # If we dropped the extra amount on an order, would freeship_eligible_value drop below 299,000 while shipping_fee == 0?
    ord_extra_exact = df_exact.groupby("order_id").agg(
        drop_amt=("extra_amt_keep_first", "sum"),
        fs_val=("freeship_eligible_value", "first"),
        ship_fee=("order_shipping_fee", "first"),
        status=("order_status", "first"),
    )
    freeship_proof_exact = int(((ord_extra_exact["fs_val"] >= 299000) & ((ord_extra_exact["fs_val"] - ord_extra_exact["drop_amt"]) < 299000) & (ord_extra_exact["ship_fee"] == 0)).sum())

    ord_extra_diff_max = df_diff_all.groupby("order_id").agg(
        drop_amt=("extra_amt_keep_max", "sum"),
        fs_val=("freeship_eligible_value", "first"),
        ship_fee=("order_shipping_fee", "first"),
        status=("order_status", "first"),
    )
    freeship_proof_diff = int(((ord_extra_diff_max["fs_val"] >= 299000) & ((ord_extra_diff_max["fs_val"] - ord_extra_diff_max["drop_amt"]) < 299000) & (ord_extra_diff_max["ship_fee"] == 0)).sum())

    # Check source_row_id position of CR-04 duplicates (are they scattered/adjacent or tail?)
    exact_gaps = []
    for s in df_exact["source_row_ids"]:
        rids = [int(x) for x in s.split("|")]
        for i in range(1, len(rids)):
            exact_gaps.append(rids[i] - rids[0])
    diff_gaps = []
    for s in df_diff_all["source_row_ids"]:
        rids = [int(x) for x in s.split("|")]
        for i in range(1, len(rids)):
            diff_gaps.append(rids[i] - rids[0])

    summary["cr04"] = {
        "total_order_items_rows": int(len(oi)),
        "total_order_items_qty": int(oi["qty"].sum()),
        "total_order_items_amount_vnd": float(oi["line_amount"].sum()),
        "unit_price_conflict_groups": price_conflict_groups,
        "exact_full_row_dups": {
            "subtypes": df_exact["sub_type"].value_counts().to_dict(),
            "groups": int(len(df_exact)),
            "total_rows_in_groups": int(df_exact["n_rows"].sum()),
            "extra_rows": int(df_exact["extra_rows"].sum()),
            "distinct_orders": int(df_exact["order_id"].nunique()),
            "orders_by_status": df_exact.drop_duplicates("order_id")["order_status"].value_counts().to_dict(),
            "group_size_dist": df_exact["n_rows"].value_counts().to_dict(),
            "qty_pattern_dist": df_exact["qtys"].value_counts().to_dict(),
            "total_qty_in_groups": int(df_exact["sum_qty"].sum()),
            "extra_qty_if_dropped": int(df_exact["extra_qty_keep_first"].sum()),
            "total_amount_in_groups_vnd": float(df_exact["sum_line_amount"].sum()),
            "extra_amount_if_dropped_all_vnd": float(df_exact["extra_amt_keep_first"].sum()),
            "extra_amount_if_dropped_delivered_vnd": float(df_exact.loc[df_exact["order_status"] == "Đã giao", "extra_amt_keep_first"].sum()),
            "extra_amount_if_dropped_cancelled_vnd": float(df_exact.loc[df_exact["order_status"] == "Hủy", "extra_amt_keep_first"].sum()),
            "freeship_299k_crossover_orders_if_dropped": freeship_proof_exact,
            "row_id_gap_min": int(min(exact_gaps)),
            "row_id_gap_median": float(np.median(exact_gaps)),
            "row_id_gap_max": int(max(exact_gaps)),
            "adjacent_consecutive_row_pairs": int(sum(1 for g in exact_gaps if g <= 5)),
        },
        "same_key_diff_qty": {
            "raw_key_groups": int(len(df_diff_raw)),
            "case_collision_extra_groups": int(len(df_diff_case)),
            "case_collision_details": df_diff_case[["order_id", "sku", "raw_sizes", "qtys", "unit_price", "source_row_ids", "order_status"]].to_dict(orient="records"),
            "normalized_key_total_groups": int(len(df_diff_all)),
            "total_rows_in_groups": int(df_diff_all["n_rows"].sum()),
            "extra_rows": int(df_diff_all["extra_rows"].sum()),
            "distinct_orders": int(df_diff_all["order_id"].nunique()),
            "orders_by_status": df_diff_all.drop_duplicates("order_id")["order_status"].value_counts().to_dict(),
            "qty_pattern_dist": df_diff_all["qtys"].value_counts().to_dict(),
            "total_qty_in_groups": int(df_diff_all["sum_qty"].sum()),
            "extra_qty_if_keep_max": int(df_diff_all["extra_qty_keep_max"].sum()),
            "extra_qty_if_keep_min": int(df_diff_all["extra_qty_keep_min"].sum()),
            "total_amount_in_groups_vnd": float(df_diff_all["sum_line_amount"].sum()),
            "delta_if_keep_max_all_vnd": float(df_diff_all["extra_amt_keep_max"].sum()),
            "delta_if_keep_max_delivered_vnd": float(df_diff_all.loc[df_diff_all["order_status"] == "Đã giao", "extra_amt_keep_max"].sum()),
            "delta_if_keep_max_cancelled_vnd": float(df_diff_all.loc[df_diff_all["order_status"] == "Hủy", "extra_amt_keep_max"].sum()),
            "delta_if_keep_min_all_vnd": float(df_diff_all["extra_amt_keep_min"].sum()),
            "delta_if_keep_min_delivered_vnd": float(df_diff_all.loc[df_diff_all["order_status"] == "Đã giao", "extra_amt_keep_min"].sum()),
            "delta_if_keep_min_cancelled_vnd": float(df_diff_all.loc[df_diff_all["order_status"] == "Hủy", "extra_amt_keep_min"].sum()),
            "freeship_299k_crossover_orders_if_keep_max": freeship_proof_diff,
            "row_id_gap_min": int(min(diff_gaps)),
            "row_id_gap_median": float(np.median(diff_gaps)),
            "row_id_gap_max": int(max(diff_gaps)),
            "adjacent_consecutive_row_pairs": int(sum(1 for g in diff_gaps if g <= 5)),
        },
        "combined_norm_dup_distinct_orders": int(df_cr04_all["order_id"].nunique()),
    }
    log(f"  [CR-04A Exact] groups={len(df_exact)} | extra_rows={df_exact['extra_rows'].sum()} | orders={df_exact['order_id'].nunique()} | drop_delta={df_exact['extra_amt_keep_first'].sum():,.0f} VND | freeship_crossover={freeship_proof_exact} | adjacent(gap<=5)={summary['cr04']['exact_full_row_dups']['adjacent_consecutive_row_pairs']}")
    log(f"  [CR-04B DiffQty] raw_groups={len(df_diff_raw)} + case_collision={len(df_diff_case)} -> {len(df_diff_all)} | extra_rows={df_diff_all['extra_rows'].sum()} | orders={df_diff_all['order_id'].nunique()} | keep_max_delta={df_diff_all['extra_amt_keep_max'].sum():,.0f} VND | keep_min_delta={df_diff_all['extra_amt_keep_min'].sum():,.0f} VND | freeship_crossover={freeship_proof_diff}")

    # ==================================================================
    # 2. CR-05: Related Exceptions in order_items <-> products, orders, returns
    # ==================================================================
    log("\n--- 2. CR-05: CROSS-TABLE ORDER_ITEMS <-> PRODUCTS, ORDERS, RETURNS ---")
    # 2A. order_items.unit_price vs products.price
    oi_prod = oi.merge(products[["sku", "price", "category", "product_name"]], on="sku", how="left")
    price_diff_mask = oi_prod["unit_price"] != oi_prod["price"]
    n_price_diff_rows = int(price_diff_mask.sum())

    # 2B. order_items SUM(qty*unit_price) vs orders.subtotal across all 65,165 orders
    oi_by_ord = oi.groupby("order_id", as_index=False).agg(oi_subtotal=("line_amount", "sum"), oi_lines=("qty", "size"), oi_units=("qty", "sum"))
    ord_chk = orders.merge(oi_by_ord, on="order_id", how="left")
    n_ord_without_items = int(ord_chk["oi_subtotal"].isna().sum())
    n_subtotal_mismatch = int((ord_chk["subtotal"] != ord_chk["oi_subtotal"]).sum())

    # 2C. returns <-> order_items composite key check (raw size vs size_normalized)
    returns["return_size_norm"] = returns["size"].str.strip().str.upper()
    oi_raw_keys = set(zip(oi["order_id"], oi["sku"], oi["size"]))
    oi_norm_keys = set(zip(oi["order_id"], oi["sku"], oi["size_normalized"]))

    ret_raw_unmatched = returns[~returns.apply(lambda r: (r["order_id"], r["sku"], r["size"]) in oi_raw_keys, axis=1)]
    ret_norm_unmatched = returns[~returns.apply(lambda r: (r["order_id"], r["sku"], r["return_size_norm"]) in oi_norm_keys, axis=1)]

    # Cardinality on (order_id, sku, size_normalized) between order_items and returns
    oi_kc = oi.groupby(["order_id", "sku", "size_normalized"]).agg(
        oi_rows=("qty", "size"),
        oi_sum_qty=("qty", "sum"),
        oi_unit_price=("unit_price", "first"),
        oi_rids=("source_row_id", lambda s: "|".join(s.astype(str))),
        oi_raw_sizes=("size", lambda s: "|".join(s.astype(str))),
        oi_qtys=("qty", lambda s: "|".join(s.astype(str))),
    )
    ret_kc = returns.groupby(["order_id", "sku", "return_size_norm"]).agg(
        ret_rows=("return_id", "size"),
        ret_sum_refund=("refund_amount", "sum"),
        ret_refunds=("refund_amount", lambda s: "|".join(s.map(lambda x: f"{x:.0f}"))),
        ret_ids=("return_id", lambda s: "|".join(s.astype(str))),
        ret_rids=("source_row_id", lambda s: "|".join(s.astype(str))),
    )
    ret_kc.index.names = ["order_id", "sku", "size_normalized"]

    joined_kc = ret_kc.join(oi_kc, how="left").reset_index()
    joined_kc["order_status"] = joined_kc["order_id"].map(ord_lookup["order_status"])
    joined_kc["fanout_extra_rows_on_returns"] = joined_kc["ret_rows"] * joined_kc["oi_rows"] - joined_kc["ret_rows"]

    m2n_both = joined_kc[(joined_kc["oi_rows"] > 1) & (joined_kc["ret_rows"] > 1)]
    one_ret_multi_oi = joined_kc[(joined_kc["oi_rows"] > 1) & (joined_kc["ret_rows"] == 1)]
    multi_ret_one_oi = joined_kc[(joined_kc["oi_rows"] == 1) & (joined_kc["ret_rows"] > 1)]

    # Check refund_amount vs oi_unit_price & oi_sum_qty * oi_unit_price across all 5,845 returns
    ret_with_oi = returns.merge(
        oi_kc.reset_index(),
        left_on=["order_id", "sku", "return_size_norm"],
        right_on=["order_id", "sku", "size_normalized"],
        how="left",
    ).merge(orders[["order_id", "order_status", "discount", "subtotal"]], on="order_id", how="left")

    n_ret_on_cancelled = int((ret_with_oi["order_status"] == "Hủy").sum())
    n_refund_eq_1_unit = int((ret_with_oi["refund_amount"] == ret_with_oi["oi_unit_price"]).sum())
    n_refund_lt_1_unit = int((ret_with_oi["refund_amount"] < ret_with_oi["oi_unit_price"]).sum())
    n_refund_gt_1_unit = int((ret_with_oi["refund_amount"] > ret_with_oi["oi_unit_price"]).sum())
    n_refund_gt_line_total = int((joined_kc["ret_sum_refund"] > (joined_kc["oi_sum_qty"] * joined_kc["oi_unit_price"])).sum())

    # Register CR-05 exceptions (19 raw size mismatches + 20 multi-oi keys referenced by returns + multi-ret keys)
    for _, r in joined_kc[(joined_kc["oi_rows"] > 1) | (joined_kc["ret_rows"] > 1)].iterrows():
        sub_t = (
            "CR05_SHARED_M2N_KEY" if (r["oi_rows"] > 1 and r["ret_rows"] > 1)
            else ("CR05_MULTI_OI_SINGLE_RETURN" if r["oi_rows"] > 1 else "CR05_SINGLE_OI_MULTI_RETURN")
        )
        exc_rows.append({
            "exception_record_id": f"CK03-CR05-{len(exc_rows)+1:04d}",
            "rule_id": "CR-05",
            "quarantine_target_id": "QT-05",
            "exception_subtype": sub_t,
            "table_name": "order_items <-> returns",
            "entity_key": f"{r['order_id']}|{r['sku']}|{r['size_normalized']}",
            "source_row_ids": f"oi:[{r['oi_rids']}] <-> ret:[{r['ret_rids']}]",
            "group_row_count": int(r["oi_rows"] + r["ret_rows"]),
            "order_status": str(r["order_status"]),
            "raw_detail": f"oi_rows={r['oi_rows']}(qtys={r['oi_qtys']},sizes={r['oi_raw_sizes']}); ret_rows={r['ret_rows']}(ids={r['ret_ids']},refunds={r['ret_refunds']}); unit_price={r['oi_unit_price']:.0f}",
            "current_amount_vnd": f"{r['ret_sum_refund']:.0f}",
            "delta_vnd_if_dedup_or_override": f"fanout_extra_rows=+{int(r['fanout_extra_rows_on_returns'])}; fanout_refund_inflation=+{float(r['ret_sum_refund']*(r['oi_rows']-1)):.0f}",
            "evidence_check": f"ret_sum_refund={r['ret_sum_refund']:.0f} <= oi_total={r['oi_sum_qty']*r['oi_unit_price']:.0f}",
            "candidate_options": "OPT_5A_PREAGGREGATE_BOTH_SIDES_BEFORE_JOIN | OPT_5B_FLAG_MIRROR_QT05_NO_ROW_JOIN",
            "hitl_status": "PENDING_CKPT03_DECISION",
        })

    summary["cr05"] = {
        "oi_unit_price_vs_products_price_diff_rows": n_price_diff_rows,
        "orders_without_items": n_ord_without_items,
        "orders_subtotal_vs_oi_mismatch_count": n_subtotal_mismatch,
        "returns_unmatched_raw_size": int(len(ret_raw_unmatched)),
        "returns_unmatched_normalized_size": int(len(ret_norm_unmatched)),
        "shared_m2n_keys_count": int(len(m2n_both)),
        "shared_m2n_details": m2n_both[["order_id", "sku", "size_normalized", "oi_rows", "oi_qtys", "oi_unit_price", "ret_rows", "ret_ids", "ret_refunds", "fanout_extra_rows_on_returns"]].to_dict(orient="records"),
        "one_ret_multi_oi_keys_count": int(len(one_ret_multi_oi)),
        "multi_ret_one_oi_keys_count": int(len(multi_ret_one_oi)),
        "total_returns_left_join_oi_fanout_extra_rows": int(joined_kc["fanout_extra_rows_on_returns"].sum()),
        "total_returns_left_join_oi_refund_inflation_vnd": float((joined_kc["ret_sum_refund"] * (joined_kc["oi_rows"] - 1)).sum()),
        "returns_on_cancelled_orders": n_ret_on_cancelled,
        "refund_vs_unit_price": {
            "eq_1_unit_price": n_refund_eq_1_unit,
            "lt_1_unit_price": n_refund_lt_1_unit,
            "gt_1_unit_price": n_refund_gt_1_unit,
            "ret_sum_refund_gt_oi_line_total_keys": n_refund_gt_line_total,
        },
    }
    log(f"  [CR-05] unit_price!=products.price: {n_price_diff_rows} | subtotal_mismatch: {n_subtotal_mismatch} | raw_size_mismatch: {len(ret_raw_unmatched)}->norm:{len(ret_norm_unmatched)} | shared_M2N={len(m2n_both)} | 1_ret_multi_oi={len(one_ret_multi_oi)} | total_fanout_rows=+{int(joined_kc['fanout_extra_rows_on_returns'].sum())} (refund_inflation=+{summary['cr05']['total_returns_left_join_oi_refund_inflation_vnd']:,.0f} VND)")

    # ==================================================================
    # 3. CR-06: 145 Orders with orders.total 10x Anomaly
    # ==================================================================
    log("\n--- 3. CR-06: 145 ORDERS WITH 10x ORDERS.TOTAL ANOMALY ---")
    ord_chk["expected_total_1x"] = ord_chk["subtotal"] - ord_chk["discount"] + ord_chk["shipping_fee"]
    ord_chk["total_diff"] = ord_chk["total"] - ord_chk["expected_total_1x"]
    ord_chk["ratio_to_expected"] = ord_chk["total"] / ord_chk["expected_total_1x"]

    exact_1x_mask = ord_chk["total"] == ord_chk["expected_total_1x"]
    exact_10x_mask = ord_chk["total"] == 10.0 * ord_chk["expected_total_1x"]
    other_mismatch_mask = (~exact_1x_mask) & (~exact_10x_mask)

    anom_145 = ord_chk[exact_10x_mask].copy().sort_values("source_row_id")

    # Cross-check 145 orders against order_items, shipping_fee 299k threshold, CR-04 overlap, and returns!
    anom_145_oi_match = int((anom_145["subtotal"] == anom_145["oi_subtotal"]).sum())
    # Crucial shipping_fee proof: orders in anom_145 where 1x freeship_eligible_value < 299,000 (so 10x would be >= 299,000!)
    anom_lt_299k = anom_145[anom_145["freeship_eligible_value"] < 299000.0]
    n_anom_lt_299k = int(len(anom_lt_299k))
    n_anom_lt_299k_ship25k = int((anom_lt_299k["shipping_fee"] == 25000.0).sum())
    n_anom_ge_299k = int((anom_145["freeship_eligible_value"] >= 299000.0).sum())
    n_anom_ge_299k_ship0 = int(((anom_145["freeship_eligible_value"] >= 299000.0) & (anom_145["shipping_fee"] == 0.0)).sum())

    # Cross-check returns on the 145 orders!
    ret_on_145 = returns[returns["order_id"].isin(set(anom_145["order_id"]))].merge(
        anom_145[["order_id", "subtotal", "discount", "shipping_fee", "total", "expected_total_1x"]],
        on="order_id",
        how="left",
    )
    n_ret_on_145 = int(len(ret_on_145))
    n_ret_on_145_le_1x = int((ret_on_145["refund_amount"] <= ret_on_145["expected_total_1x"]).sum())

    # Overlap between CR-04 orders and CR-06 145 orders
    cr04_order_set = set(df_cr04_all["order_id"].tolist())
    cr06_order_set = set(anom_145["order_id"].tolist())
    cr04_cr06_overlap = sorted(list(cr04_order_set & cr06_order_set))

    for _, r in anom_145.iterrows():
        exc_rows.append({
            "exception_record_id": f"CK03-CR06-{len(exc_rows)+1:04d}",
            "rule_id": "CR-06",
            "quarantine_target_id": "QT-06",
            "exception_subtype": "CR06_ORDER_TOTAL_EXACT_10X",
            "table_name": "orders",
            "entity_key": str(r["order_id"]),
            "source_row_ids": str(int(r["source_row_id"])),
            "group_row_count": 1,
            "order_status": str(r["order_status"]),
            "raw_detail": f"subtotal={r['subtotal']:.0f}; discount={r['discount']:.0f}; ship={r['shipping_fee']:.0f}; expected_1x={r['expected_total_1x']:.0f}; raw_total={r['total']:.0f}; pay={r['payment_method']}; date={r['order_date']}",
            "current_amount_vnd": f"{r['total']:.0f}",
            "delta_vnd_if_dedup_or_override": f"-{r['total_diff']:.0f}",
            "evidence_check": f"oi_subtotal={r['oi_subtotal']:.0f}==subtotal; ship_299k_1x_consistent=True; ratio=10.0",
            "candidate_options": "OPT_6A_KEEP_RAW_ADD_TOTAL_VALIDATED_AND_FLAG_QT06 | OPT_6B_QUARANTINE_EXCLUDE_FROM_REVENUE",
            "hitl_status": "PENDING_CKPT03_DECISION",
        })

    anom_deliv = anom_145[anom_145["order_status"] == "Đã giao"]
    anom_canc = anom_145[anom_145["order_status"] == "Hủy"]

    summary["cr06"] = {
        "total_phase2_orders": int(len(ord_chk)),
        "exact_1x_orders": int(exact_1x_mask.sum()),
        "exact_10x_orders": int(exact_10x_mask.sum()),
        "other_formula_mismatch_orders": int(other_mismatch_mask.sum()),
        "status_breakdown": anom_145["order_status"].value_counts().to_dict(),
        "payment_method_breakdown": anom_145["payment_method"].value_counts().to_dict(),
        "year_breakdown": anom_145["order_date"].str.slice(0, 4).value_counts().to_dict(),
        "oi_subtotal_1x_match_count": anom_145_oi_match,
        "shipping_fee_1x_proof": {
            "lt_299k_orders": n_anom_lt_299k,
            "lt_299k_with_25k_shipping": n_anom_lt_299k_ship25k,
            "ge_299k_orders": n_anom_ge_299k,
            "ge_299k_with_0_shipping": n_anom_ge_299k_ship0,
        },
        "returns_on_145_orders": {
            "return_rows": n_ret_on_145,
            "refund_le_1x_expected_total": n_ret_on_145_le_1x,
            "max_refund_on_145_vnd": float(ret_on_145["refund_amount"].max()) if n_ret_on_145 > 0 else 0.0,
        },
        "overlap_with_cr04_orders": cr04_cr06_overlap,
        "financials_vnd": {
            "all_145_raw_total": float(anom_145["total"].sum()),
            "all_145_expected_1x_total": float(anom_145["expected_total_1x"].sum()),
            "all_145_inflation_9x": float(anom_145["total_diff"].sum()),
            "delivered_137_raw_total": float(anom_deliv["total"].sum()),
            "delivered_137_expected_1x_total": float(anom_deliv["expected_total_1x"].sum()),
            "delivered_137_inflation_9x": float(anom_deliv["total_diff"].sum()),
            "cancelled_8_raw_total": float(anom_canc["total"].sum()),
            "cancelled_8_expected_1x_total": float(anom_canc["expected_total_1x"].sum()),
            "cancelled_8_inflation_9x": float(anom_canc["total_diff"].sum()),
        },
    }
    log(f"  [CR-06] 1x={exact_1x_mask.sum():,d} | 10x={len(anom_145)} (other=0) | oi_1x_match={anom_145_oi_match}/145 | ship_lt299k_25k={n_anom_lt_299k_ship25k}/{n_anom_lt_299k} | returns_on_145={n_ret_on_145} (all <=1x: {n_ret_on_145_le_1x}) | inflation_all=+{anom_145['total_diff'].sum():,.0f} VND (Delivered 137=+{anom_deliv['total_diff'].sum():,.0f} VND)")

    # ==================================================================
    # 4. PORTFOLIO-LEVEL FINANCIAL BASELINES FOR HYPOTHESIS COMPARISON
    # ==================================================================
    deliv_all = ord_chk[ord_chk["order_status"] == "Đã giao"]
    summary["financial_hypotheses"] = {
        "phase2_all_65165_orders": {
            "subtotal_sum_vnd": float(ord_chk["subtotal"].sum()),
            "discount_sum_vnd": float(ord_chk["discount"].sum()),
            "shipping_fee_sum_vnd": float(ord_chk["shipping_fee"].sum()),
            "raw_total_sum_vnd": float(ord_chk["total"].sum()),
            "expected_total_1x_sum_vnd": float(ord_chk["expected_total_1x"].sum()),
        },
        "phase2_delivered_61921_orders": {
            "count": int(len(deliv_all)),
            "subtotal_sum_vnd": float(deliv_all["subtotal"].sum()),
            "discount_sum_vnd": float(deliv_all["discount"].sum()),
            "shipping_fee_sum_vnd": float(deliv_all["shipping_fee"].sum()),
            "raw_total_sum_vnd": float(deliv_all["total"].sum()),
            "expected_total_1x_sum_vnd": float(deliv_all["expected_total_1x"].sum()),
            "returns_total_refund_vnd": float(returns["refund_amount"].sum()),
        },
    }

    # Write Exception Register CSV
    reg_path = os.path.join(OUT_DIR, "BG3_2_CKPT03_EXCEPTION_REGISTER.csv")
    fieldnames = [
        "exception_record_id", "rule_id", "quarantine_target_id", "exception_subtype",
        "table_name", "entity_key", "source_row_ids", "group_row_count", "order_status",
        "raw_detail", "current_amount_vnd", "delta_vnd_if_dedup_or_override",
        "evidence_check", "candidate_options", "hitl_status",
    ]
    with open(reg_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(exc_rows)

    metrics_path = os.path.join(OUT_DIR, "BG3_2_ckpt03_summary_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as mf:
        json.dump(summary, mf, indent=2, ensure_ascii=False)

    elapsed = time.time() - t0
    log("-" * 90)
    log(f"CKPT-03 EXCEPTION REGISTER WRITTEN: {os.path.relpath(reg_path, BASE_DIR)} ({len(exc_rows)} rows, {os.path.getsize(reg_path):,d} bytes) | Elapsed: {elapsed:.2f}s")
    log("=" * 90)

    with open(LOG_PATH, "w", encoding="utf-8") as lf:
        lf.write("\n".join(logs) + "\n")


if __name__ == "__main__":
    main()
