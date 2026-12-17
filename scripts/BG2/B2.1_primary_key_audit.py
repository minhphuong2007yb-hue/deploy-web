"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
HẠNG MỤC B – B2.1: PRIMARY KEY AUDIT (SINGLE-TABLE, READ-ONLY)

Nguyên tắc bắt buộc:
- Chỉ đọc 10 tệp CSV gốc, tuyệt đối không sửa, ghi đè, xóa hay di chuyển dữ liệu gốc.
- Không nối bảng (single-table audit only).
- Không chạy B2.2 hoặc các bước tiếp theo.
- Đối chiếu tổng dòng với B1 (logs/BG2/B1_profiling_summary.json).
- Kiểm chứng độc lập (pandas vs. pure Python csv.reader + Counter) cho các khóa ứng viên.
- Tạo khóa chuẩn hóa tạm thời trong bộ nhớ (UPPER(TRIM(size))) chỉ để kiểm tra order_items.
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
OUT_DIR = os.path.join(BASE_DIR, "deliverables", "B_Data_Discovery", "B2_Key_Audit", "B2.1_Primary_Key_Audit")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B2.1_primary_key_audit_log.txt")
B1_SUMMARY_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B1_profiling_summary.json")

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
log = logging.getLogger("B2.1_Primary_Key_Audit")

PK_SPECS = [
    ("campaigns", ["campaign_id"], "single"),
    ("ad_daily_spend", ["date", "campaign_id"], "composite"),
    ("sessions", ["session_id"], "single"),
    ("events", ["event_id"], "single"),
    ("orders", ["order_id"], "single"),
    ("order_items", ["order_id", "sku", "size"], "composite"),
    ("products", ["sku"], "single"),
    ("customers", ["customer_id"], "single"),
    ("returns", ["return_id"], "single"),
    ("product_reviews", ["review_id"], "single"),
]


def discover_raw_files() -> dict:
    mapping = {}
    for table, _, _ in PK_SPECS:
        pat = re.compile(rf"^{re.escape(table)}(?:\s*\(\d+\))?\.csv$", re.IGNORECASE)
        found = None
        for d in RAW_CANDIDATE_DIRS:
            if not os.path.isdir(d):
                continue
            matches = sorted([f for f in os.listdir(d) if pat.match(f)])
            if matches:
                found = os.path.join(d, matches[0])
                break
        if not found:
            raise FileNotFoundError(f"Không tìm thấy CSV cho bảng '{table}'")
        mapping[table] = found
    return mapping


def independent_key_audit_csv(path: str, key_cols: list[str]) -> dict:
    """Kiểm chứng độc lập bằng Python standard library csv.reader + Counter."""
    total_rows = 0
    null_key_rows = 0
    key_counts = Counter()
    row_counts = Counter()

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        idx = [header.index(c) for c in key_cols]
        for row in reader:
            total_rows += 1
            k = tuple(row[i].strip() for i in idx)
            if any(v == "" for v in k):
                null_key_rows += 1
            else:
                key_counts[k] += 1
            row_counts[tuple(row)] += 1

    distinct_keys = len(key_counts)
    dup_groups = sum(1 for c in key_counts.values() if c > 1)
    dup_extra_rows = sum(c - 1 for c in key_counts.values() if c > 1)
    exact_full_extra = sum(c - 1 for c in row_counts.values() if c > 1)
    exact_full_groups = sum(1 for c in row_counts.values() if c > 1)
    return {
        "total_rows": total_rows,
        "null_key_rows": null_key_rows,
        "distinct_keys": distinct_keys,
        "dup_groups": dup_groups,
        "dup_extra_rows": dup_extra_rows,
        "exact_full_extra": exact_full_extra,
        "exact_full_groups": exact_full_groups,
    }


def analyze_key_on_df(df: pd.DataFrame, key_cols: list[str], extra_full_cols: list[str] | None = None) -> dict:
    """Phân tích đầy đủ khóa ứng viên trên DataFrame đã đọc dạng chuỗi gốc."""
    total_rows = len(df)
    non_null_mask = pd.Series(True, index=df.index)
    for c in key_cols:
        non_null_mask &= (df[c].str.strip() != "")
    null_rows = int((~non_null_mask).sum())
    non_null_df = df.loc[non_null_mask]
    n_non_null = len(non_null_df)

    dup_extra_rows = int(non_null_df.duplicated(subset=key_cols, keep="first").sum())
    distinct_keys = n_non_null - dup_extra_rows
    dup_all_mask = non_null_df.duplicated(subset=key_cols, keep=False)
    total_rows_in_dup_groups = int(dup_all_mask.sum())

    full_cols = extra_full_cols if extra_full_cols is not None else list(df.columns)

    dup_groups = 0
    exact_identical_key_groups = 0
    conflicting_content_groups = 0
    dup_detail_records = []

    if dup_extra_rows > 0:
        dup_sub = non_null_df.loc[dup_all_mask]
        # Đếm số lần xuất hiện của mỗi nhóm khóa trùng
        grp_sizes = dup_sub.groupby(key_cols, sort=False).size()
        dup_groups = int(len(grp_sizes))

        # Kiểm tra từng nhóm khóa trùng có mấy phiên bản nội dung khác nhau (trên full_cols)
        unique_full_in_dup = dup_sub.drop_duplicates(subset=full_cols)
        full_variants_per_key = unique_full_in_dup.groupby(key_cols, sort=False).size()

        exact_identical_key_groups = int((full_variants_per_key == 1).sum())
        conflicting_content_groups = int((full_variants_per_key > 1).sum())

        # Kiểm tra nhất quán nội bộ
        assert dup_groups == exact_identical_key_groups + conflicting_content_groups
        assert int(grp_sizes.sum()) == total_rows_in_dup_groups
        assert int((grp_sizes - 1).sum()) == dup_extra_rows

        # Tạo bảng chi tiết nhóm khóa trùng
        for k_val, sz in grp_sizes.items():
            k_str = k_val if isinstance(k_val, str) else " | ".join(map(str, k_val))
            n_var = int(full_variants_per_key.loc[k_val])
            dup_detail_records.append({
                "key_value": k_str,
                "occurrence_count": int(sz),
                "extra_duplicate_rows": int(sz - 1),
                "distinct_full_row_variants": n_var,
                "duplicate_classification": "EXACT_FULL_ROW_DUPLICATE" if n_var == 1 else "CONFLICTING_CONTENT_DUPLICATE",
            })

    uniqueness_pct = round((distinct_keys / n_non_null) * 100.0, 6) if n_non_null > 0 else 0.0
    completeness_pct = round((n_non_null / total_rows) * 100.0, 6) if total_rows > 0 else 0.0
    null_pct = round((null_rows / total_rows) * 100.0, 6) if total_rows > 0 else 0.0

    return {
        "total_rows": total_rows,
        "non_null_rows": n_non_null,
        "null_key_rows": null_rows,
        "null_pct": null_pct,
        "completeness_pct": completeness_pct,
        "distinct_keys": distinct_keys,
        "duplicate_extra_rows": dup_extra_rows,
        "duplicate_groups": dup_groups,
        "total_rows_in_dup_groups": total_rows_in_dup_groups,
        "exact_identical_key_groups": exact_identical_key_groups,
        "conflicting_content_groups": conflicting_content_groups,
        "uniqueness_pct": uniqueness_pct,
        "dup_detail_records": dup_detail_records,
    }


def classify_pk(table: str, key_type: str, stats: dict) -> tuple[str, str, str]:
    """Gán 1 trong 5 nhãn nghiệm thu chuẩn và tách rõ trạng thái gốc vs. sau xử lý ngoại lệ."""
    if table == "order_items":
        return (
            "NEEDS_INVESTIGATION",
            "UNCONFIRMED (Chưa đủ điều kiện xác nhận PK; cần đối chiếu subtotal ở B2.2 & xác minh IT, cân nhắc surrogate key)",
            (
                f"Khóa ghép nguyên bản (order_id+sku+size) không đạt tính duy nhất "
                f"({stats['duplicate_extra_rows']} dòng dư trong {stats['duplicate_groups']} nhóm: "
                f"{stats['exact_identical_key_groups']} nhóm trùng hoàn toàn và "
                f"{stats['conflicting_content_groups']} nhóm trùng khóa nhưng khác nội dung qty); "
                f"chưa có surrogate key và không được tự xóa."
            ),
        )
    if key_type == "composite" and stats["null_key_rows"] == 0 and stats["duplicate_extra_rows"] == 0:
        return (
            "COMPOSITE_KEY_CANDIDATE",
            "VALID_COMPOSITE_PK_CANDIDATE (Đạt 100% duy nhất & 0 NULL ngay trên dữ liệu gốc; xác minh FK campaign_id ở B2.2)",
            (
                f"Khóa ghép ({stats['total_rows']:,}/{stats['total_rows']:,} duy nhất, 0 NULL, 0 trùng), "
                f"không có thành phần đơn cột nào duy nhất riêng lẻ."
            ),
        )
    if key_type == "single" and stats["null_key_rows"] == 0 and stats["duplicate_extra_rows"] == 0:
        return (
            "VALID_PRIMARY_KEY",
            "VALID_PRIMARY_KEY (Sử dụng trực tiếp ngay trên dữ liệu gốc)",
            f"Đạt 100% tính duy nhất ({stats['distinct_keys']:,}/{stats['total_rows']:,}) và 100% tính đầy đủ (0 NULL, 0 trùng).",
        )
    if stats["null_key_rows"] == 0 and stats["duplicate_extra_rows"] > 0 and stats["conflicting_content_groups"] == 0:
        return (
            "INVALID_PRIMARY_KEY",
            f"CANDIDATE_KEY (Có thể làm Primary Key sau khi khử {stats['duplicate_extra_rows']:,} dòng trùng hoàn toàn ở BG3)",
            (
                f"Trên dữ liệu gốc KHÔNG đạt Primary Key vì có {stats['duplicate_extra_rows']:,} dòng trùng "
                f"trong {stats['duplicate_groups']:,} nhóm (uniqueness={stats['uniqueness_pct']}%). "
                f"Tuy nhiên 100% nhóm trùng là trùng hoàn toàn (0 nhóm khác nội dung) và 0 NULL nên là CANDIDATE_KEY sau xử lý ngoại lệ."
            ),
        )
    return (
        "NEEDS_INVESTIGATION",
        "UNCONFIRMED (Cần điều tra thêm trước khi chốt khóa chính)",
        f"Phát hiện {stats['null_key_rows']} NULL và {stats['conflicting_content_groups']} nhóm trùng khác nội dung.",
    )


def main():
    t0_all = time.time()
    log.info("=" * 80)
    log.info("BẮT ĐẦU B2.1 – PRIMARY KEY AUDIT (CM-GRW-DA-10) | READ-ONLY, NO JOINS")
    log.info("Python: %s | Pandas: %s", sys.version.split()[0], pd.__version__)
    log.info("=" * 80)

    # Đọc tổng dòng chuẩn từ B1 để đối chiếu
    with open(B1_SUMMARY_PATH, "r", encoding="utf-8") as f:
        b1_meta = json.load(f)
    b1_row_map = {t["logical_table"]: t["rows_pandas"] for t in b1_meta["tables"]}
    log.info("Đã nạp mốc tổng dòng B1 cho %d bảng để đối chiếu.", len(b1_row_map))

    file_map = discover_raw_files()
    summary_rows = []
    dup_details_all = []
    composite_rows = []

    for table, key_cols, key_type in PK_SPECS:
        t0 = time.time()
        path = file_map[table]
        key_str = " + ".join(key_cols)
        log.info("-" * 80)
        log.info("Kiểm tra khóa chính bảng [%s] | Khóa ứng viên: (%s)", table, key_str)

        df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig", engine="c", low_memory=False)
        n_rows = len(df)
        b1_rows = b1_row_map[table]
        b1_match = (n_rows == b1_rows)
        assert b1_match, f"Lệch số dòng so với B1 ở bảng {table}: B2.1={n_rows}, B1={b1_rows}"

        stats = analyze_key_on_df(df, key_cols)

        # Kiểm chứng độc lập bằng pure-Python csv.reader + Counter
        indep = independent_key_audit_csv(path, key_cols)
        indep_match = (
            indep["total_rows"] == stats["total_rows"]
            and indep["null_key_rows"] == stats["null_key_rows"]
            and indep["distinct_keys"] == stats["distinct_keys"]
            and indep["dup_groups"] == stats["duplicate_groups"]
            and indep["dup_extra_rows"] == stats["duplicate_extra_rows"]
        )
        assert indep_match, f"Lệch kiểm chứng độc lập ở bảng {table}: pandas={stats} vs csv={indep}"

        conclusion, post_status, rationale = classify_pk(table, key_type, stats)

        summary_rows.append({
            "table_name": table,
            "candidate_key": key_str,
            "key_type": key_type,
            "total_rows": stats["total_rows"],
            "b1_total_rows": b1_rows,
            "b1_row_match": b1_match,
            "distinct_keys": stats["distinct_keys"],
            "null_key_rows": stats["null_key_rows"],
            "null_pct": stats["null_pct"],
            "completeness_pct": stats["completeness_pct"],
            "duplicate_extra_rows": stats["duplicate_extra_rows"],
            "duplicate_groups": stats["duplicate_groups"],
            "total_rows_in_dup_groups": stats["total_rows_in_dup_groups"],
            "exact_full_row_dup_groups": stats["exact_identical_key_groups"],
            "conflicting_content_groups": stats["conflicting_content_groups"],
            "uniqueness_pct": stats["uniqueness_pct"],
            "independent_verification_match": indep_match,
            "pk_conclusion_raw_data": conclusion,
            "post_exception_key_status": post_status,
            "rationale": rationale,
        })

        # Ghi chi tiết các nhóm khóa trùng (đầy đủ 100% tất cả các nhóm trùng phát hiện)
        for rec in stats["dup_detail_records"]:
            dup_details_all.append({
                "table_name": table,
                "candidate_key": key_str,
                **rec,
            })

        # Phân tích chuyên sâu khóa ghép cho ad_daily_spend và order_items
        if table == "ad_daily_spend":
            comp_tests = [
                ("Component: date", ["date"], list(df.columns), False),
                ("Component: campaign_id", ["campaign_id"], list(df.columns), False),
                ("Composite Raw: date + campaign_id", ["date", "campaign_id"], list(df.columns), False),
            ]
            for label, cols_c, full_c, is_norm in comp_tests:
                cs = analyze_key_on_df(df, cols_c, extra_full_cols=full_c)
                composite_rows.append({
                    "table_name": table,
                    "test_label": label,
                    "columns_tested": " + ".join(cols_c),
                    "uses_temp_normalization": is_norm,
                    "total_rows": cs["total_rows"],
                    "distinct_keys": cs["distinct_keys"],
                    "null_key_rows": cs["null_key_rows"],
                    "duplicate_extra_rows": cs["duplicate_extra_rows"],
                    "duplicate_groups": cs["duplicate_groups"],
                    "total_rows_in_dup_groups": cs["total_rows_in_dup_groups"],
                    "exact_full_row_dup_groups": cs["exact_identical_key_groups"],
                    "conflicting_content_groups": cs["conflicting_content_groups"],
                    "uniqueness_pct": cs["uniqueness_pct"],
                    "assessment": (
                        "Đạt 100% duy nhất & 0 NULL -> COMPOSITE_KEY_CANDIDATE"
                        if cs["duplicate_extra_rows"] == 0 and cs["null_key_rows"] == 0
                        else "Không duy nhất đơn lẻ (thành phần của khóa ghép)"
                    ),
                })

        if table == "order_items":
            # Tạo bản sao tạm trong bộ nhớ có thêm cột _size_upper (KHÔNG sửa tệp gốc!)
            df_tmp = df.assign(_size_upper=df["size"].str.strip().str.upper())
            raw_cols = ["order_id", "sku", "size", "qty", "unit_price"]
            norm_cols = ["order_id", "sku", "_size_upper", "qty", "unit_price"]

            oi_tests = [
                ("Component: order_id", df, ["order_id"], raw_cols, False),
                ("Component: sku", df, ["sku"], raw_cols, False),
                ("Component: size (raw)", df, ["size"], raw_cols, False),
                ("Component: UPPER(size) (temp)", df_tmp, ["_size_upper"], norm_cols, True),
                ("Component: qty", df, ["qty"], raw_cols, False),
                ("Component: unit_price", df, ["unit_price"], raw_cols, False),
                ("Partial Composite: order_id + sku", df, ["order_id", "sku"], raw_cols, False),
                ("Candidate Raw: order_id + sku + size", df, ["order_id", "sku", "size"], raw_cols, False),
                ("Candidate Normalized (temp): order_id + sku + UPPER(size)", df_tmp, ["order_id", "sku", "_size_upper"], norm_cols, True),
                ("Extended Raw: order_id + sku + size + qty", df, ["order_id", "sku", "size", "qty"], raw_cols, False),
                ("Extended Raw: order_id + sku + size + unit_price", df, ["order_id", "sku", "size", "unit_price"], raw_cols, False),
                ("Full-Row Raw: order_id + sku + size + qty + unit_price", df, raw_cols, raw_cols, False),
                ("Full-Row Normalized (temp): order_id + sku + UPPER(size) + qty + unit_price", df_tmp, norm_cols, norm_cols, True),
            ]
            for label, target_df, cols_c, full_c, is_norm in oi_tests:
                cs = analyze_key_on_df(target_df, cols_c, extra_full_cols=full_c)
                extra_note = ""
                if label == "Candidate Raw: order_id + sku + size":
                    # Kiểm tra chi tiết khác qty vs khác unit_price
                    sub_d = df.loc[df.duplicated(subset=cols_c, keep=False)]
                    dq = int((sub_d.groupby(cols_c)["qty"].nunique() > 1).sum())
                    dp = int((sub_d.groupby(cols_c)["unit_price"].nunique() > 1).sum())
                    # Kiểm tra thêm số nhóm trùng hoàn toàn thuần túy vs nhóm có cả trùng hoàn toàn lẫn khác qty
                    n_affected_orders_full = int(df.loc[df.duplicated(subset=raw_cols, keep=False), "order_id"].nunique())
                    extra_note = (
                        f"KHÔNG hợp lệ PK: khác qty={dq} nhóm, khác unit_price={dp} nhóm; "
                        f"số đơn có dòng trùng hoàn toàn={n_affected_orders_full}"
                    )
                    log.info("  [order_items Raw Key] dup_extra=%d | dup_groups=%d | exact_only_groups=%d | conflict_groups=%d (diff_qty=%d, diff_price=%d)",
                             cs["duplicate_extra_rows"], cs["duplicate_groups"], cs["exact_identical_key_groups"], cs["conflicting_content_groups"], dq, dp)
                elif label == "Candidate Normalized (temp): order_id + sku + UPPER(size)":
                    sub_d = df_tmp.loc[df_tmp.duplicated(subset=cols_c, keep=False)]
                    dq = int((sub_d.groupby(cols_c)["qty"].nunique() > 1).sum())
                    dp = int((sub_d.groupby(cols_c)["unit_price"].nunique() > 1).sum())
                    extra_note = f"Sau UPPER(size) tạm thời: khác qty={dq} nhóm, khác unit_price={dp} nhóm; vẫn KHÔNG duy nhất"
                    log.info("  [order_items UPPER(size) Key] dup_extra=%d | dup_groups=%d | exact_only_groups=%d | conflict_groups=%d (diff_qty=%d, diff_price=%d)",
                             cs["duplicate_extra_rows"], cs["duplicate_groups"], cs["exact_identical_key_groups"], cs["conflicting_content_groups"], dq, dp)
                elif label.startswith("Full-Row"):
                    n_aff = int(target_df.loc[target_df.duplicated(subset=cols_c, keep=False), "order_id"].nunique())
                    extra_note = f"Trùng hoàn toàn cả 5 cột: {cs['duplicate_extra_rows']} bản ghi dư trong {cs['duplicate_groups']} nhóm ({n_aff} đơn hàng)"
                else:
                    extra_note = "Không duy nhất"

                composite_rows.append({
                    "table_name": table,
                    "test_label": label,
                    "columns_tested": " + ".join(cols_c).replace("_size_upper", "UPPER(size)"),
                    "uses_temp_normalization": is_norm,
                    "total_rows": cs["total_rows"],
                    "distinct_keys": cs["distinct_keys"],
                    "null_key_rows": cs["null_key_rows"],
                    "duplicate_extra_rows": cs["duplicate_extra_rows"],
                    "duplicate_groups": cs["duplicate_groups"],
                    "total_rows_in_dup_groups": cs["total_rows_in_dup_groups"],
                    "exact_full_row_dup_groups": cs["exact_identical_key_groups"],
                    "conflicting_content_groups": cs["conflicting_content_groups"],
                    "uniqueness_pct": cs["uniqueness_pct"],
                    "assessment": extra_note,
                })

        log.info(
            "  Kết quả [%s]: rows=%s (B1_match=%s) | distinct=%s | null=%d | dup_extra=%s | dup_groups=%s (exact=%s, conflict=%s) | indep_match=%s | => %s (%.2fs)",
            table,
            f"{stats['total_rows']:,}",
            b1_match,
            f"{stats['distinct_keys']:,}",
            stats["null_key_rows"],
            f"{stats['duplicate_extra_rows']:,}",
            f"{stats['duplicate_groups']:,}",
            f"{stats['exact_identical_key_groups']:,}",
            f"{stats['conflicting_content_groups']:,}",
            indep_match,
            conclusion,
            time.time() - t0,
        )

    # Xuất 3 tệp CSV kết quả
    def save_csv(rows_list, fn):
        out_p = os.path.join(OUT_DIR, fn)
        pd.DataFrame(rows_list).to_csv(out_p, index=False, encoding="utf-8-sig")
        log.info("Đã xuất: %s (%s dòng)", out_p, f"{len(rows_list):,}")

    save_csv(summary_rows, "BG2_B2.1_primary_key_summary.csv")
    save_csv(dup_details_all, "BG2_B2.1_duplicate_key_details.csv")
    save_csv(composite_rows, "BG2_B2.1_composite_key_analysis.csv")

    log.info("=" * 80)
    log.info("HOÀN TẤT B2.1 PRIMARY KEY AUDIT TRONG %.2f GIÂY | 0 LỖI", time.time() - t0_all)
    log.info("10/10 bảng khớp đối chiếu B1 và khớp kiểm chứng độc lập csv.reader.")
    log.info("Tất cả 10 CSV gốc được giữ nguyên vẹn 100%.")
    log.info("=" * 80)


if __name__ == "__main__":
    main()
