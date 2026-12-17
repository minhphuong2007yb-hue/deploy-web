"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
HẠNG MỤC B – B2.2: FOREIGN KEY AUDIT & REFERENTIAL INTEGRITY (READ-ONLY)

Nguyên tắc bắt buộc:
- Chỉ đọc 10 tệp CSV gốc, tuyệt đối không sửa, xóa, ghi đè hay làm sạch dữ liệu gốc.
- Không tự động xóa duplicate.
- Kiểm tra bằng GROUP BY / Counter / EXISTS trước, KHÔNG tạo bảng JOIN lớn trong bộ nhớ.
- Đối chiếu tổng dòng với B1 và khóa chính với B2.1.
- Kiểm tra orphan bằng 2 phương pháp độc lập (pandas isin/set vs. pure-Python csv.reader Counter).
- Kiểm tra FK theo cả 2 chế độ: (A) Raw Parent và (B) Distinct Parent Key.
- Không chạy B2.3 hay BG3.
"""

import csv
import json
import logging
import os
import re
import sys
import time
from collections import Counter, defaultdict

import pandas as pd

# =============================================================================
# CẤU HÌNH ĐƯỜNG DẪN & LOGGING
# =============================================================================
BASE_DIR = r"C:\Users\cong chua sofia\Downloads\COOLMATE"
RAW_CANDIDATE_DIRS = [os.path.join(BASE_DIR, "data", "raw"), BASE_DIR]
OUT_DIR = os.path.join(BASE_DIR, "deliverables", "B_Data_Discovery", "B2_Key_Audit", "B2.2_Foreign_Key_Audit")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.2_foreign_key_audit_log.txt")
SUMMARY_JSON = os.path.join(BASE_DIR, "logs", "BG2", "B2.2_audit_summary.json")
B1_SUMMARY_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B1_profiling_summary.json")
B21_SUMMARY_PATH = os.path.join(
    BASE_DIR, "deliverables", "B_Data_Discovery", "B2_Key_Audit", "B2.1_Primary_Key_Audit",
    "BG2_B2.1_primary_key_summary.csv"
)

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("B2.2_Foreign_Key_Audit")

TABLES = [
    "campaigns", "ad_daily_spend", "sessions", "events", "orders",
    "order_items", "products", "customers", "returns", "product_reviews",
]

FK_SPECS = [
    ("FK-01", "ad_daily_spend", "campaign_id", "campaigns", "campaign_id", False),
    ("FK-02", "sessions", "campaign_id", "campaigns", "campaign_id", True),
    ("FK-03", "sessions", "customer_id", "customers", "customer_id", True),
    ("FK-04", "events", "session_id", "sessions", "session_id", False),
    ("FK-05", "orders", "session_id", "sessions", "session_id", False),
    ("FK-06", "orders", "customer_id", "customers", "customer_id", False),
    ("FK-07", "order_items", "order_id", "orders", "order_id", False),
    ("FK-08", "order_items", "sku", "products", "sku", False),
    ("FK-09", "returns", "order_id", "orders", "order_id", False),
    ("FK-10", "returns", "sku", "products", "sku", False),
    ("FK-11", "product_reviews", "sku", "products", "sku", False),
    ("FK-12", "product_reviews", "customer_id", "customers", "customer_id", False),
]


def discover_raw_files() -> dict:
    mapping = {}
    for t in TABLES:
        pat = re.compile(rf"^{re.escape(t)}(?:\s*\(\d+\))?\.csv$", re.IGNORECASE)
        found = None
        for d in RAW_CANDIDATE_DIRS:
            if not os.path.isdir(d):
                continue
            matches = sorted([f for f in os.listdir(d) if pat.match(f)])
            if matches:
                found = os.path.join(d, matches[0])
                break
        if not found:
            raise FileNotFoundError(f"Không tìm thấy CSV cho bảng '{t}'")
        mapping[t] = found
    return mapping


def independent_fk_orphan_count(child_path: str, child_col: str, parent_key_set: set) -> dict:
    """Phương pháp độc lập (pure Python csv.reader) đếm NULL, valid, orphan."""
    total = 0
    nulls = 0
    valid = 0
    orphans = 0
    orphan_keys = Counter()
    with open(child_path, "r", encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        hdr = next(r)
        ci = hdr.index(child_col)
        for row in r:
            total += 1
            v = row[ci].strip()
            if v == "":
                nulls += 1
            elif v in parent_key_set:
                valid += 1
            else:
                orphans += 1
                orphan_keys[v] += 1
    return {
        "total": total,
        "nulls": nulls,
        "valid": valid,
        "orphans": orphans,
        "orphan_keys": dict(orphan_keys),
    }


def compute_cardinality_and_fanout(
    rel_id: str,
    left_name: str,
    right_name: str,
    join_key_desc: str,
    left_counts: Counter,
    right_counts: Counter,
    left_total_rows: int,
    right_total_rows: int,
    left_null_rows: int = 0,
    right_null_rows: int = 0,
    mode_label: str = "RAW_TO_RAW",
) -> tuple[dict, dict]:
    """
    Tính chính xác Cardinality và Join Fan-out bằng GROUP BY Counter (KHÔNG vật chất hóa bảng JOIN lớn).
    Công thức toán học chính xác:
      - Inner join rows = SUM_{k in L ∩ R} left_counts[k] * right_counts[k]
      - Left join (L LEFT JOIN R) rows = left_null_rows + SUM_{k in L} left_counts[k] * max(right_counts[k], 1)
      - Right-driven (R LEFT JOIN L) rows = right_null_rows + SUM_{k in R} right_counts[k] * max(left_counts[k], 1)
    """
    common_keys = set(left_counts.keys()) & set(right_counts.keys())
    left_gt1_in_common = sum(1 for k in common_keys if left_counts[k] > 1)
    right_gt1_in_common = sum(1 for k in common_keys if right_counts[k] > 1)
    both_gt1 = sum(1 for k in common_keys if left_counts[k] > 1 and right_counts[k] > 1)

    left_gt1_all = sum(1 for c in left_counts.values() if c > 1)
    right_gt1_all = sum(1 for c in right_counts.values() if c > 1)

    inner_join_rows = sum(left_counts[k] * right_counts[k] for k in common_keys)
    left_matched_pre = sum(left_counts[k] for k in common_keys)
    right_matched_pre = sum(right_counts[k] for k in common_keys)

    left_join_rows = left_null_rows + sum(left_counts[k] * max(right_counts.get(k, 0), 1) for k in left_counts)
    right_left_join_rows = right_null_rows + sum(right_counts[k] * max(left_counts.get(k, 0), 1) for k in right_counts)

    # Xác định cardinality thực tế trên các khóa giao nhau
    if left_gt1_in_common == 0 and right_gt1_in_common == 0:
        card = "One-to-One (1:1)"
    elif left_gt1_in_common == 0 and right_gt1_in_common > 0:
        card = "One-to-Many (1:N)"
    elif left_gt1_in_common > 0 and right_gt1_in_common == 0:
        card = "Many-to-One (N:1)"
    else:
        card = "Many-to-Many (M:N)"

    # Fan-out khi lấy bảng con (right) làm gốc LEFT JOIN bảng cha (left)
    child_fanout_extra = right_left_join_rows - right_total_rows
    child_fanout_ratio = round(right_left_join_rows / right_total_rows, 6) if right_total_rows > 0 else 0.0

    # Fan-out khi lấy bảng cha (left) làm gốc LEFT JOIN bảng con (right)
    parent_fanout_extra = left_join_rows - left_total_rows
    parent_fanout_ratio = round(left_join_rows / left_total_rows, 6) if left_total_rows > 0 else 0.0

    # Risk level cho việc nối bảng con -> bảng cha (hoặc nối 2 bảng ngang hàng)
    if both_gt1 > 0:
        risk = "CRITICAL (Many-to-Many Cartesian Fan-out)"
    elif child_fanout_extra > 0:
        risk = "HIGH (Parent Duplicate Fan-out on Child Rows)"
    elif right_gt1_in_common > 0:
        risk = "MEDIUM (Natural 1:N Expansion if Aggregating at Parent Grain)"
    else:
        risk = "LOW (1:1 Safe Join)"

    card_rec = {
        "relation_id": rel_id,
        "parent_or_left_table": left_name,
        "child_or_right_table": right_name,
        "join_key": join_key_desc,
        "evaluation_mode": mode_label,
        "left_total_rows": left_total_rows,
        "left_distinct_non_null_keys": len(left_counts),
        "left_keys_with_multiple_rows": left_gt1_all,
        "right_total_rows": right_total_rows,
        "right_distinct_non_null_keys": len(right_counts),
        "right_keys_with_multiple_rows": right_gt1_all,
        "common_distinct_keys": len(common_keys),
        "common_keys_multi_left": left_gt1_in_common,
        "common_keys_multi_right": right_gt1_in_common,
        "common_keys_multi_both_M_to_N": both_gt1,
        "observed_cardinality": card,
    }

    fanout_rec = {
        "relation_id": rel_id,
        "parent_or_left_table": left_name,
        "child_or_right_table": right_name,
        "join_key": join_key_desc,
        "evaluation_mode": mode_label,
        "observed_cardinality": card,
        "pre_join_child_rows": right_total_rows,
        "post_child_left_join_parent_rows": right_left_join_rows,
        "child_rows_multiplied_extra": child_fanout_extra,
        "child_left_join_fanout_ratio": child_fanout_ratio,
        "pre_join_parent_rows": left_total_rows,
        "post_parent_left_join_child_rows": left_join_rows,
        "parent_left_join_extra_rows": parent_fanout_extra,
        "parent_left_join_fanout_ratio": parent_fanout_ratio,
        "inner_join_exact_rows": inner_join_rows,
        "many_to_many_collision_keys": both_gt1,
        "fanout_risk_level": risk,
    }
    return card_rec, fanout_rec


def main():
    t0_all = time.time()
    log.info("=" * 82)
    log.info("BẮT ĐẦU B2.2 – FOREIGN KEY AUDIT & REFERENTIAL INTEGRITY (READ-ONLY)")
    log.info("Python: %s | Pandas: %s", sys.version.split()[0], pd.__version__)
    log.info("=" * 82)

    # Nạp mốc kiểm chứng từ B1 và B2.1
    with open(B1_SUMMARY_PATH, "r", encoding="utf-8") as f:
        b1_rows = {t["logical_table"]: t["rows_pandas"] for t in json.load(f)["tables"]}
    b21_df = pd.read_csv(B21_SUMMARY_PATH, encoding="utf-8-sig")
    b21_distinct = dict(zip(b21_df["table_name"], b21_df["distinct_keys"]))
    log.info("Đã nạp mốc đối chiếu B1 (%d bảng) và B2.1 (%d bảng).", len(b1_rows), len(b21_distinct))

    file_map = discover_raw_files()

    # Đọc 10 bảng vào bộ nhớ ở chế độ chuỗi gốc (read-only) để thực hiện Counter / GROUP BY
    dfs = {}
    for t in TABLES:
        t0 = time.time()
        df = pd.read_csv(file_map[t], dtype=str, keep_default_na=False, encoding="utf-8-sig", engine="c", low_memory=False)
        assert len(df) == b1_rows[t], f"Lệch số dòng so với B1 ở bảng {t}: {len(df)} vs {b1_rows[t]}"
        dfs[t] = df
        log.info("  Loaded %-16s: %10s rows (B1_match=True | %.2fs)", t, f"{len(df):,}", time.time() - t0)

    # Đối chiếu lại số khóa duy nhất với B2.1
    pk_map = {
        "campaigns": ["campaign_id"],
        "ad_daily_spend": ["date", "campaign_id"],
        "sessions": ["session_id"],
        "events": ["event_id"],
        "orders": ["order_id"],
        "order_items": ["order_id", "sku", "size"],
        "products": ["sku"],
        "customers": ["customer_id"],
        "returns": ["return_id"],
        "product_reviews": ["review_id"],
    }
    for t, kcols in pk_map.items():
        dk = len(dfs[t].drop_duplicates(subset=kcols))
        assert dk == b21_distinct[t], f"Lệch distinct key B2.1 ở bảng {t}: {dk} vs {b21_distinct[t]}"
    log.info("PASS: 10/10 bảng khớp tuyệt đối tổng dòng B1 và số khóa duy nhất B2.1.")

    # =========================================================================
    # B2.2.1 & B2.2.2: KIỂM TRA 12 FOREIGN KEYS (RAW PARENT VS DISTINCT PARENT)
    # =========================================================================
    log.info("-" * 82)
    log.info("B2.2.1 & B2.2.2 – Kiểm tra 12 quan hệ Foreign Key (Raw Parent vs. Distinct Parent)")
    ri_rows = []
    orphan_rows = []

    # Cache Counter theo cột khóa để tái sử dụng nhanh
    col_counters = {}
    def get_counter(table, col):
        key = (table, col)
        if key not in col_counters:
            s = dfs[table][col].str.strip()
            vc = s[s != ""].value_counts()
            col_counters[key] = Counter(vc.to_dict())
        return col_counters[key]

    for fk_id, child_t, fk_col, parent_t, pk_col, is_optional in FK_SPECS:
        c_df = dfs[child_t]
        p_df = dfs[parent_t]

        c_total = len(c_df)
        c_ser = c_df[fk_col].str.strip()
        c_null_cnt = int((c_ser == "").sum())
        c_non_null = c_ser[c_ser != ""]
        c_non_null_cnt = int(len(c_non_null))

        p_counter_raw = get_counter(parent_t, pk_col)
        p_distinct_set = set(p_counter_raw.keys())
        c_counter = get_counter(child_t, fk_col)

        # Mode B: Distinct Parent Key (existence check)
        valid_mask = c_non_null.isin(p_distinct_set)
        valid_rows = int(valid_mask.sum())
        orphan_cnt = int((~valid_mask).sum())
        ri_rate = round((valid_rows / c_non_null_cnt) * 100.0, 6) if c_non_null_cnt > 0 else 0.0

        # Kiểm chứng độc lập bằng pure-Python csv.reader
        indep = independent_fk_orphan_count(file_map[child_t], fk_col, p_distinct_set)
        indep_ok = (
            indep["total"] == c_total
            and indep["nulls"] == c_null_cnt
            and indep["valid"] == valid_rows
            and indep["orphans"] == orphan_cnt
        )
        assert indep_ok, f"Lệch kiểm chứng độc lập {fk_id}: pandas vs csv"

        # Mode A: Raw Parent (giữ nguyên duplicate ở bảng cha khi kiểm tra kết quả JOIN)
        raw_parent_matched_rows = sum(c_counter[k] * p_counter_raw[k] for k in c_counter if k in p_counter_raw)
        raw_parent_inflation = raw_parent_matched_rows - valid_rows
        parent_dup_keys_hit = sum(1 for k in c_counter if p_counter_raw.get(k, 0) > 1)

        # Parent coverage (số khóa cha không được tham chiếu bởi bảng con)
        unused_parent_keys = len(p_distinct_set - set(c_counter.keys()))

        # Phân loại trạng thái RI
        if orphan_cnt > 0:
            ri_status = "ORPHAN_REFERENCE"
        elif raw_parent_inflation > 0:
            ri_status = "VALID_REFERENCE_WITH_PARENT_DUPLICATE_FANOUT"
        elif c_null_cnt > 0 and is_optional:
            ri_status = "VALID_REFERENCE (NULL_OPTIONAL)"
        elif c_null_cnt > 0 and not is_optional:
            ri_status = "NEEDS_INVESTIGATION"
        else:
            ri_status = "VALID_REFERENCE"

        orphan_examples = list(indep["orphan_keys"].keys())[:10]
        diff_explanation = (
            f"Raw Parent tạo {raw_parent_matched_rows:,} dòng khớp (nhân bản thêm +{raw_parent_inflation:,} dòng do "
            f"{parent_dup_keys_hit:,} khóa cha bị trùng ở {parent_t}); Distinct Parent Key giữ nguyên {valid_rows:,} dòng khớp."
            if raw_parent_inflation > 0
            else f"Raw Parent và Distinct Parent Key cho kết quả đồng nhất ({valid_rows:,} dòng khớp, 0 dòng nhân bản) vì {parent_t}.{pk_col} không có bản ghi trùng."
        )

        ri_rows.append({
            "fk_id": fk_id,
            "child_table": child_t,
            "fk_column": fk_col,
            "parent_table": parent_t,
            "parent_pk_column": pk_col,
            "fk_nullable_expected": is_optional,
            "child_total_rows": c_total,
            "fk_null_rows": c_null_cnt,
            "fk_null_pct": round((c_null_cnt / c_total) * 100.0, 4),
            "null_classification": "NULL_OPTIONAL" if (c_null_cnt > 0 and is_optional) else ("NONE" if c_null_cnt == 0 else "NEEDS_INVESTIGATION"),
            "fk_non_null_rows": c_non_null_cnt,
            "valid_reference_rows_distinct_parent": valid_rows,
            "orphan_rows": orphan_cnt,
            "distinct_fk_values": len(c_counter),
            "distinct_parent_keys": len(p_distinct_set),
            "unreferenced_parent_keys": unused_parent_keys,
            "referential_integrity_rate_pct": ri_rate,
            "raw_parent_join_matched_rows": raw_parent_matched_rows,
            "raw_parent_fanout_extra_rows": raw_parent_inflation,
            "duplicated_parent_keys_referenced": parent_dup_keys_hit,
            "independent_check_match": indep_ok,
            "ri_status": ri_status,
            "orphan_key_examples": "; ".join(orphan_examples) if orphan_examples else "NONE",
            "raw_vs_distinct_parent_explanation": diff_explanation,
        })

        # Ghi bảng orphan (nếu có khóa orphan thì ghi chi tiết, nếu 0 thì ghi 1 dòng chứng nhận 0 orphan)
        if orphan_cnt > 0:
            for ok, ocnt in sorted(indep["orphan_keys"].items(), key=lambda x: -x[1]):
                orphan_rows.append({
                    "fk_id": fk_id,
                    "child_table": child_t,
                    "fk_column": fk_col,
                    "parent_table": parent_t,
                    "orphan_key_value": ok,
                    "orphan_row_count": ocnt,
                    "classification": "ORPHAN_REFERENCE",
                    "notes": f"Khóa không tồn tại trong {parent_t}.{pk_col}",
                })
        else:
            orphan_rows.append({
                "fk_id": fk_id,
                "child_table": child_t,
                "fk_column": fk_col,
                "parent_table": parent_t,
                "orphan_key_value": "NONE (0_ORPHANS)",
                "orphan_row_count": 0,
                "classification": "VALID_REFERENCE" if c_null_cnt == 0 else "VALID_REFERENCE_AND_NULL_OPTIONAL",
                "notes": f"0 bản ghi orphan trên {c_non_null_cnt:,} dòng FK khác NULL (NULL={c_null_cnt:,}, indep_check=True).",
            })

        log.info(
            "  %s (%s.%s -> %s.%s): non_null=%s | valid=%s | orphan=%d | RI=%.4f%% | raw_fanout=+%s | indep=%s",
            fk_id, child_t, fk_col, parent_t, pk_col,
            f"{c_non_null_cnt:,}", f"{valid_rows:,}", orphan_cnt, ri_rate, f"{raw_parent_inflation:,}", indep_ok
        )

    # =========================================================================
    # B2.2.3: KIỂM TRA QUAN HỆ RETURNS VÀ ORDER_ITEMS (4 CẤP KHÓA)
    # =========================================================================
    log.info("-" * 82)
    log.info("B2.2.3 – Kiểm tra quan hệ returns <-> order_items theo 4 cấp khóa")
    ret_df = dfs["returns"]
    oi_df = dfs["order_items"]

    # Tạo cột UPPER(TRIM(size)) tạm thời chỉ trong bộ nhớ
    ret_tmp = ret_df.assign(_size_u=ret_df["size"].str.strip().str.upper())
    oi_tmp = oi_df.assign(_size_u=oi_df["size"].str.strip().str.upper())

    ret_oi_levels = [
        ("L1_order_id", ["order_id"], False, ret_df, oi_df),
        ("L2_order_id_sku", ["order_id", "sku"], False, ret_df, oi_df),
        ("L3_order_id_sku_size_raw", ["order_id", "sku", "size"], False, ret_df, oi_df),
        ("L4_order_id_sku_UPPER_size_temp", ["order_id", "sku", "_size_u"], True, ret_tmp, oi_tmp),
    ]

    ret_oi_rows = []
    ret_oi_counters = {}

    for lvl_name, cols, is_norm, rdf, odf in ret_oi_levels:
        r_keys = list(zip(*[rdf[c].str.strip() for c in cols]))
        o_keys = list(zip(*[odf[c].str.strip() for c in cols]))
        r_cnt = Counter(r_keys)
        o_cnt = Counter(o_keys)
        ret_oi_counters[lvl_name] = (r_cnt, o_cnt)

        o_set = set(o_cnt.keys())
        matched_ret_rows = sum(cnt for k, cnt in r_cnt.items() if k in o_set)
        unmatched_ret_rows = sum(cnt for k, cnt in r_cnt.items() if k not in o_set)
        matched_distinct_keys = sum(1 for k in r_cnt if k in o_set)
        unmatched_distinct_keys = sum(1 for k in r_cnt if k not in o_set)

        multi_ret_keys = sum(1 for k, c in r_cnt.items() if c > 1)
        multi_oi_keys_all = sum(1 for k, c in o_cnt.items() if c > 1)
        common_k = set(r_cnt.keys()) & o_set
        multi_ret_in_common = sum(1 for k in common_k if r_cnt[k] > 1)
        multi_oi_in_common = sum(1 for k in common_k if o_cnt[k] > 1)
        both_multi_m2m = sum(1 for k in common_k if r_cnt[k] > 1 and o_cnt[k] > 1)

        inner_rows = sum(r_cnt[k] * o_cnt[k] for k in common_k)
        ret_left_join_rows = sum(r_cnt[k] * max(o_cnt.get(k, 0), 1) for k in r_cnt)
        fanout_extra_on_ret = ret_left_join_rows - len(rdf)
        fanout_ratio = round(ret_left_join_rows / len(rdf), 6)

        unmatched_examples = [" | ".join(k) for k in list(k for k in r_cnt if k not in o_set)[:5]]

        # Ghi các bản ghi returns không khớp vào orphan_records.csv (riêng cấp L3/L4 để phục vụ điều tra size!)
        if lvl_name in {"L3_order_id_sku_size_raw", "L4_order_id_sku_UPPER_size_temp"} and unmatched_ret_rows > 0:
            for k, cnt in r_cnt.items():
                if k not in o_set:
                    orphan_rows.append({
                        "fk_id": f"COMPOSITE_{lvl_name}",
                        "child_table": "returns",
                        "fk_column": "+".join(cols).replace("_size_u", "UPPER(size)"),
                        "parent_table": "order_items",
                        "orphan_key_value": " | ".join(k),
                        "orphan_row_count": cnt,
                        "classification": "COMPOSITE_UNMATCHED_CASE_SENSITIVE" if lvl_name == "L3_order_id_sku_size_raw" else "COMPOSITE_UNMATCHED",
                        "notes": "Không khớp dòng hàng ở order_items tại cấp khóa ghép (kiểm tra lệch hoa/thường size).",
                    })

        ret_oi_rows.append({
            "match_level": lvl_name,
            "key_columns": " + ".join(cols).replace("_size_u", "UPPER(TRIM(size))"),
            "uses_temp_normalization": is_norm,
            "returns_total_rows": len(rdf),
            "returns_distinct_keys": len(r_cnt),
            "order_items_total_rows": len(odf),
            "order_items_distinct_keys": len(o_cnt),
            "returns_rows_matched": matched_ret_rows,
            "returns_rows_unmatched": unmatched_ret_rows,
            "returns_match_rate_pct": round((matched_ret_rows / len(rdf)) * 100.0, 4),
            "matched_distinct_keys": matched_distinct_keys,
            "unmatched_distinct_keys": unmatched_distinct_keys,
            "multi_occurrence_keys_in_returns_all": multi_ret_keys,
            "multi_occurrence_keys_in_order_items_all": multi_oi_keys_all,
            "common_keys_multi_in_returns": multi_ret_in_common,
            "common_keys_multi_in_order_items": multi_oi_in_common,
            "many_to_many_keys_both_sides_gt1": both_multi_m2m,
            "simulated_inner_join_rows": inner_rows,
            "simulated_returns_left_join_oi_rows": ret_left_join_rows,
            "returns_left_join_fanout_extra_rows": fanout_extra_on_ret,
            "returns_left_join_fanout_ratio": fanout_ratio,
            "m2m_risk_assessment": (
                "HIGH_M2M_RISK (Trùng cả hai phía)" if both_multi_m2m > 0
                else ("MEDIUM_FANOUT_RISK (Trùng phía order_items gây nhân bản returns)" if multi_oi_in_common > 0 else "LOW")
            ),
            "unmatched_key_examples": "; ".join(unmatched_examples) if unmatched_examples else "NONE",
        })
        log.info(
            "  [%s] matched=%d/%d (%.2f%%) | unmatched=%d | multi_ret_common=%d | multi_oi_common=%d | M:N_both=%d | ret_LJ_rows=%d (+%d)",
            lvl_name, matched_ret_rows, len(rdf), (matched_ret_rows / len(rdf)) * 100.0,
            unmatched_ret_rows, multi_ret_in_common, multi_oi_in_common, both_multi_m2m,
            ret_left_join_rows, fanout_extra_on_ret
        )

    # =========================================================================
    # B2.2.4: CARDINALITY & JOIN FAN-OUT RISK (10 CẶP BẮT BUỘC + 3 CẶP BỔ SUNG)
    # =========================================================================
    log.info("-" * 82)
    log.info("B2.2.4 – Đánh giá Cardinality & Join Fan-out Risk (Raw-to-Raw vs. Distinct-Parent)")
    card_rows = []
    fanout_rows = []

    pair_specs = [
        ("REL-01", "sessions", "events", "session_id", "session_id"),
        ("REL-02", "sessions", "orders", "session_id", "session_id"),
        ("REL-03", "orders", "order_items", "order_id", "order_id"),
        ("REL-04", "orders", "returns", "order_id", "order_id"),
        ("REL-06", "products", "order_items", "sku", "sku"),
        ("REL-07", "products", "returns", "sku", "sku"),
        ("REL-08", "customers", "sessions", "customer_id", "customer_id"),
        ("REL-09", "customers", "orders", "customer_id", "customer_id"),
        ("REL-10", "customers", "product_reviews", "customer_id", "customer_id"),
        ("REL-11", "campaigns", "ad_daily_spend", "campaign_id", "campaign_id"),
        ("REL-12", "campaigns", "sessions", "campaign_id", "campaign_id"),
        ("REL-13", "products", "product_reviews", "sku", "sku"),
    ]

    for rel_id, pt, ct, pcol, ccol in pair_specs:
        pc_raw = get_counter(pt, pcol)
        cc_raw = get_counter(ct, ccol)
        p_null = int((dfs[pt][pcol].str.strip() == "").sum())
        c_null = int((dfs[ct][ccol].str.strip() == "").sum())

        # Mode A: RAW_TO_RAW
        cr, fr = compute_cardinality_and_fanout(
            rel_id, pt, ct, pcol, pc_raw, cc_raw, len(dfs[pt]), len(dfs[ct]), p_null, c_null, "RAW_TO_RAW"
        )
        card_rows.append(cr)
        fanout_rows.append(fr)

        # Mode B: DISTINCT_PARENT_TO_RAW_CHILD (chỉ chạy thêm khi bảng cha có trùng khóa)
        if any(v > 1 for v in pc_raw.values()):
            pc_dist = Counter({k: 1 for k in pc_raw})
            cr2, fr2 = compute_cardinality_and_fanout(
                rel_id, pt, ct, pcol, pc_dist, cc_raw, len(pc_dist), len(dfs[ct]), 0, c_null, "DISTINCT_PARENT_KEY"
            )
            card_rows.append(cr2)
            fanout_rows.append(fr2)

    # Bổ sung REL-05: order_items <-> returns (cả Raw size lẫn UPPER(size) tạm thời)
    for sub_id, lvl_k, kdesc in [
        ("REL-05A", "L3_order_id_sku_size_raw", "order_id + sku + size (raw)"),
        ("REL-05B", "L4_order_id_sku_UPPER_size_temp", "order_id + sku + UPPER(TRIM(size)) (temp)"),
    ]:
        r_cnt, o_cnt = ret_oi_counters[lvl_k]
        cr, fr = compute_cardinality_and_fanout(
            sub_id, "order_items", "returns", kdesc, o_cnt, r_cnt, len(oi_df), len(ret_df), 0, 0,
            "RAW_TO_RAW" if sub_id == "REL-05A" else "TEMP_UPPER_SIZE"
        )
        card_rows.append(cr)
        fanout_rows.append(fr)

    # =========================================================================
    # B2.2.5: KIỂM TRA CÁC ĐIỂM NGHI VẤN (KHÔNG TỰ QUYẾT ĐỊNH XỬ LÝ)
    # =========================================================================
    log.info("-" * 82)
    log.info("B2.2.5 – Kiểm tra định lượng các điểm nghi vấn (Read-only)")
    suspicious = {}

    # 1. 4.000 session_id trùng ảnh hưởng bao nhiêu events và orders?
    sess_c = get_counter("sessions", "session_id")
    dup_sids = {k for k, v in sess_c.items() if v > 1}
    ev_c_sid = get_counter("events", "session_id")
    ord_c_sid = get_counter("orders", "session_id")
    suspicious["dup_4000_sessions_impact"] = {
        "duplicated_session_ids": len(dup_sids),
        "events_rows_referencing_dup_sessions": sum(ev_c_sid[k] for k in dup_sids if k in ev_c_sid),
        "orders_rows_referencing_dup_sessions": sum(ord_c_sid[k] for k in dup_sids if k in ord_c_sid),
    }

    # 2. 6.000 event_id trùng & đối chiếu purchase vs orders
    ev_df = dfs["events"]
    ev_dup_rows = ev_df[ev_df.duplicated(subset=["event_id"], keep="first")]
    ev_p_sids = set(ev_df.loc[ev_df["event_name"] == "purchase", "session_id"].str.strip())
    ord_sids = set(dfs["orders"]["session_id"].str.strip())
    suspicious["dup_6000_events_impact"] = {
        "dup_events_by_name": ev_dup_rows["event_name"].value_counts().to_dict(),
        "unique_purchase_sessions_in_events": len(ev_p_sids),
        "unique_order_sessions_in_orders": len(ord_sids),
        "purchase_sessions_matching_orders": len(ev_p_sids & ord_sids),
        "purchase_sessions_not_in_orders": len(ev_p_sids - ord_sids),
        "order_sessions_not_in_purchase_events": len(ord_sids - ev_p_sids),
    }

    # 3. 150 order_id trùng ảnh hưởng bao nhiêu order_items và returns?
    ord_c = get_counter("orders", "order_id")
    dup_oids = {k for k, v in ord_c.items() if v > 1}
    oi_c_oid = get_counter("order_items", "order_id")
    ret_c_oid = get_counter("returns", "order_id")
    suspicious["dup_150_orders_impact"] = {
        "duplicated_order_ids": len(dup_oids),
        "order_items_rows_referencing_dup_orders": sum(oi_c_oid[k] for k in dup_oids if k in oi_c_oid),
        "returns_rows_referencing_dup_orders": sum(ret_c_oid[k] for k in dup_oids if k in ret_c_oid),
    }

    # 4. 242 dòng dư & 88/89 nhóm khác qty trong order_items: đối chiếu orders.subtotal (chỉ kiểm tra, không xóa)
    oi_num = oi_df.assign(
        _line_val=pd.to_numeric(oi_df["qty"]) * pd.to_numeric(oi_df["unit_price"])
    )
    raw_oi_sum = oi_num.groupby("order_id")["_line_val"].sum()
    dedup_oi_sum = oi_num.drop_duplicates(subset=["order_id", "sku", "size", "qty", "unit_price"]).groupby("order_id")["_line_val"].sum()
    ord_u = dfs["orders"].drop_duplicates(subset=["order_id"]).set_index("order_id")
    ord_sub = pd.to_numeric(ord_u["subtotal"])

    diff_raw_sub = (raw_oi_sum.reindex(ord_sub.index).fillna(0) - ord_sub).abs()
    diff_dedup_sub = (dedup_oi_sum.reindex(ord_sub.index).fillna(0) - ord_sub).abs()

    exact_dup_oi_orders = set(oi_df.loc[oi_df.duplicated(keep=False), "order_id"])
    suspicious["order_items_242_and_88_check"] = {
        "orders_subtotal_mismatch_on_raw_oi": int((diff_raw_sub > 1e-6).sum()),
        "abs_diff_vnd_on_raw_oi": float(diff_raw_sub.sum()),
        "orders_subtotal_mismatch_if_drop_242_exact_dups": int((diff_dedup_sub > 1e-6).sum()),
        "abs_diff_vnd_if_drop_242_exact_dups": float(diff_dedup_sub.sum()),
        "exact_dup_oi_orders_also_in_returns": len(exact_dup_oi_orders & set(ret_c_oid.keys())),
    }

    # 5. 33 dòng spend_vnd NULL & 14 chiến dịch Email thiếu chi phí
    camp_df = dfs["campaigns"].set_index("campaign_id")
    sp_df = dfs["ad_daily_spend"]
    null_sp = sp_df[sp_df["spend_vnd"].str.strip() == ""]
    null_sp_by_ch = null_sp["campaign_id"].map(camp_df["channel"]).value_counts().to_dict()
    null_sp_by_obj = null_sp["campaign_id"].map(camp_df["objective"]).value_counts().to_dict()

    missing_spend_camps = sorted(set(camp_df.index) - set(sp_df["campaign_id"].unique()))
    sess_c_cid = get_counter("sessions", "campaign_id")
    suspicious["spend_nulls_and_email_campaigns"] = {
        "null_spend_rows": int(len(null_sp)),
        "null_spend_by_campaign_channel": null_sp_by_ch,
        "null_spend_by_campaign_objective": null_sp_by_obj,
        "campaigns_absent_from_ad_daily_spend": missing_spend_camps,
        "absent_campaigns_channels": camp_df.loc[missing_spend_camps, "channel"].value_counts().to_dict(),
        "sessions_referencing_14_email_campaigns": sum(sess_c_cid[c] for c in missing_spend_camps),
    }

    # 6. Bản ghi ngoài phạm vi thời gian (2026-01-01) & tụ điểm 2025-12-31 trên returns/reviews
    ev_after = ev_df[ev_df["event_ts"] > "2025-12-31 23:59:59"]
    ord_after = dfs["orders"][dfs["orders"]["order_ts"] > "2025-12-31 23:59:59"]
    cust_after = dfs["customers"][dfs["customers"]["first_order_date"] > "2025-12-31"]
    sess_lookup = dfs["sessions"].drop_duplicates(subset=["session_id"]).set_index("session_id")["session_start"]

    after_sessions_starts = {}
    for sid in set(ev_after["session_id"]).union(set(ord_after["session_id"])):
        after_sessions_starts[sid] = sess_lookup.get(sid, "NOT_FOUND")

    # Kiểm tra các bản ghi returns & reviews ngày 2025-12-31 có ngày đặt đơn gốc khi nào
    ret_dec31 = ret_df[ret_df["return_date"] == "2025-12-31"]
    ret_dec31_ord_dates = ret_dec31["order_id"].map(ord_u["order_ts"]).dropna()
    rev_dec31 = dfs["product_reviews"][dfs["product_reviews"]["review_date"] == "2025-12-31"]

    suspicious["out_of_scope_and_dec31_spike"] = {
        "events_after_2025_count": int(len(ev_after)),
        "events_after_2025_sessions": sorted(ev_after["session_id"].unique().tolist()),
        "orders_after_2025": ord_after[["order_id", "session_id", "customer_id", "order_ts", "order_status"]].to_dict("records"),
        "customers_after_2025": cust_after[["customer_id", "first_order_date"]].to_dict("records"),
        "parent_session_start_for_2026_records": after_sessions_starts,
        "returns_on_2025_12_31_count": int(len(ret_dec31)),
        "returns_on_2025_12_31_parent_order_ts_min_max": [str(ret_dec31_ord_dates.min()), str(ret_dec31_ord_dates.max())],
        "reviews_on_2025_12_31_count": int(len(rev_dec31)),
    }

    # 7. Kiểm tra sessions.campaign_id NULL phân bố theo traffic_channel & ánh xạ traffic_channel vs campaigns.channel
    s_df = dfs["sessions"]
    s_null_camp_by_ch = s_df.loc[s_df["campaign_id"].str.strip() == "", "traffic_channel"].str.lower().value_counts().to_dict()
    s_non_null = s_df[s_df["campaign_id"].str.strip() != ""]
    ch_cross = pd.crosstab(s_non_null["traffic_channel"].str.lower(), s_non_null["campaign_id"].map(camp_df["channel"]))
    suspicious["sessions_channel_vs_campaigns_channel"] = {
        "null_campaign_id_sessions_by_lower_traffic_channel": s_null_camp_by_ch,
        "non_null_campaign_cross_mapping": {idx: {k: int(v) for k, v in row.items() if v > 0} for idx, row in ch_cross.iterrows()},
    }

    log.info("  [Suspicious] dup_sessions->events=%s, orders=%s | dup_orders->oi=%s, ret=%s",
             f"{suspicious['dup_4000_sessions_impact']['events_rows_referencing_dup_sessions']:,}",
             f"{suspicious['dup_4000_sessions_impact']['orders_rows_referencing_dup_sessions']:,}",
             f"{suspicious['dup_150_orders_impact']['order_items_rows_referencing_dup_orders']:,}",
             f"{suspicious['dup_150_orders_impact']['returns_rows_referencing_dup_orders']:,}")
    log.info("  [Suspicious] 2026-01-01 parent session_start: %s", after_sessions_starts)
    log.info("  [Suspicious] 14 Email campaigns sessions=%s", f"{suspicious['spend_nulls_and_email_campaigns']['sessions_referencing_14_email_campaigns']:,}")

    # =========================================================================
    # XUẤT 5 TỆP CSV ĐẦU RA + JSON TÓM TẮT
    # =========================================================================
    def save_csv(rows_list, fn):
        p = os.path.join(OUT_DIR, fn)
        pd.DataFrame(rows_list).to_csv(p, index=False, encoding="utf-8-sig")
        log.info("Đã xuất: %s (%d dòng)", p, len(rows_list))

    save_csv(ri_rows, "BG2_B2.2_referential_integrity.csv")
    save_csv(orphan_rows, "BG2_B2.2_orphan_records.csv")
    save_csv(card_rows, "BG2_B2.2_cardinality_analysis.csv")
    save_csv(fanout_rows, "BG2_B2.2_join_fanout_risk.csv")
    save_csv(ret_oi_rows, "BG2_B2.2_returns_order_items_match.csv")

    with open(SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "duration_sec": round(time.time() - t0_all, 2),
            "suspicious_checks": suspicious,
            "counts": {
                "ri_rows": len(ri_rows),
                "orphan_rows": len(orphan_rows),
                "card_rows": len(card_rows),
                "fanout_rows": len(fanout_rows),
                "ret_oi_rows": len(ret_oi_rows),
            },
        }, f, ensure_ascii=False, indent=2)

    log.info("=" * 82)
    log.info("HOÀN TẤT B2.2 FOREIGN KEY AUDIT TRONG %.2f GIÂY | 0 LỖI", time.time() - t0_all)
    log.info("10/10 CSV gốc nguyên vẹn; chưa chạy B2.3 hoặc BG3.")
    log.info("=" * 82)


if __name__ == "__main__":
    main()
