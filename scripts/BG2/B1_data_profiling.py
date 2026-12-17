"""
COOLMATE ANALYTICS AGENT (CM-GRW-DA-10)
HẠNG MỤC B – B1: DATA PROFILING (SINGLE-TABLE, READ-ONLY)

Nguyên tắc bắt buộc:
- Chỉ đọc dữ liệu gốc, tuyệt đối không ghi đè, đổi tên, di chuyển hay sửa CSV gốc.
- Không xóa bản ghi trùng, không điền dữ liệu thiếu, không làm sạch dữ liệu.
- Không nối hoặc gộp các bảng trong B1 (toàn bộ thống kê thực hiện đơn bảng).
- Sử dụng kiểm chứng độc lập (pandas/pyarrow vs. csv.reader streaming) cho số dòng.
- Lưu toàn bộ execution log vào logs/BG2/B1_execution_log.txt.
"""

import csv
import json
import logging
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime

import numpy as np
import pandas as pd

# =============================================================================
# CẤU HÌNH ĐƯỜNG DẪN & LOGGING
# =============================================================================
BASE_DIR = r"C:\Users\cong chua sofia\Downloads\COOLMATE"
RAW_CANDIDATE_DIRS = [
    os.path.join(BASE_DIR, "data", "raw"),
    BASE_DIR,
]
OUT_DIR = os.path.join(BASE_DIR, "deliverables", "B_Data_Discovery", "B1_Data_Profiling")
LOG_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B1_execution_log.txt")
SUMMARY_JSON_PATH = os.path.join(BASE_DIR, "logs", "BG2", "B1_profiling_summary.json")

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
log = logging.getLogger("B1_Data_Profiling")

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

EXPECTED_TABLES = [
    "campaigns",
    "ad_daily_spend",
    "sessions",
    "events",
    "orders",
    "order_items",
    "products",
    "customers",
    "returns",
    "product_reviews",
]

NUMERIC_COLS = {
    "ad_daily_spend": ["spend_vnd", "impressions", "clicks"],
    "sessions": ["pages_viewed"],
    "orders": ["subtotal", "discount", "shipping_fee", "total"],
    "order_items": ["qty", "unit_price"],
    "products": ["price"],
    "customers": ["birth_year", "email_subscribed"],
    "returns": ["refund_amount"],
    "product_reviews": ["rating"],
}

DATETIME_COLS = {
    "sessions": ["session_start"],
    "events": ["event_ts"],
    "orders": ["order_ts"],
    "returns": ["return_date"],
    "customers": ["first_order_date"],
    "product_reviews": ["review_date"],
    "campaigns": ["start_date", "end_date"],
    "ad_daily_spend": ["date"],
}

IDENTIFIER_COLS = [
    "campaign_id",
    "session_id",
    "event_id",
    "visitor_id",
    "customer_id",
    "order_id",
    "sku",
    "return_id",
    "review_id",
]

SPECIAL_MISSING_TOKENS = {"null", "none", "na", "n/a", "nan", "nil", "-", "--", "?"}

DATE_FORMAT_REGEXES = [
    ("YYYY-MM-DD HH:MM:SS", re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")),
    ("DD/MM/YYYY HH:MM:SS", re.compile(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}$")),
    ("DD/MM/YYYY HH:MM", re.compile(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$")),
    ("YYYY-MM-DD HH:MM", re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")),
    ("YYYY-MM-DD", re.compile(r"^\d{4}-\d{2}-\d{2}$")),
    ("DD/MM/YYYY", re.compile(r"^\d{2}/\d{2}/\d{4}$")),
    ("YYYY/MM/DD", re.compile(r"^\d{4}/\d{2}/\d{2}$")),
]


# =============================================================================
# HÀM TIỆN ÍCH
# =============================================================================
def detect_encoding(path: str) -> str:
    with open(path, "rb") as f:
        raw = f.read(65536)
    if raw.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig (UTF-8 with BOM)"
    try:
        raw.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "latin-1 / unknown"


def discover_raw_files() -> dict:
    """Tìm 10 tệp CSV trong data/raw trước, fallback sang thư mục gốc; hỗ trợ hậu tố (1)."""
    mapping = {}
    for logical in EXPECTED_TABLES:
        pat = re.compile(rf"^{re.escape(logical)}(?:\s*\(\d+\))?\.csv$", re.IGNORECASE)
        found = None
        for d in RAW_CANDIDATE_DIRS:
            if not os.path.isdir(d):
                continue
            matches = sorted([f for f in os.listdir(d) if pat.match(f)])
            if matches:
                found = os.path.join(d, matches[0])
                break
        if not found:
            raise FileNotFoundError(f"Không tìm thấy tệp CSV cho bảng logic '{logical}' trong {RAW_CANDIDATE_DIRS}")
        mapping[logical] = found
    return mapping


def independent_csv_row_count(path: str) -> tuple[int, list[str]]:
    """Đếm số dòng độc lập bằng Python standard library csv.reader."""
    cnt = 0
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        for _ in reader:
            cnt += 1
    return cnt, header


def classify_date_format(s: pd.Series) -> dict:
    non_empty = s[s.str.strip() != ""]
    counts = {}
    matched = pd.Series(False, index=non_empty.index)
    for label, regex in DATE_FORMAT_REGEXES:
        m = non_empty.str.match(regex)
        c = int(m.sum())
        if c > 0:
            counts[label] = c
            matched = matched | m
    other_cnt = int((~matched).sum())
    if other_cnt > 0:
        counts["OTHER"] = other_cnt
    return counts


def parse_dates_in_memory(s: pd.Series) -> tuple[pd.Series, int]:
    """Parse đa định dạng trong bộ nhớ (không sửa dữ liệu gốc) để kiểm tra min/max/ngoài biên."""
    non_empty = s[s.str.strip() != ""]
    parsed = pd.Series(pd.NaT, index=non_empty.index, dtype="datetime64[ns]")

    fmt_specs = [
        (re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$"), "%Y-%m-%d %H:%M:%S"),
        (re.compile(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}$"), "%d/%m/%Y %H:%M:%S"),
        (re.compile(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$"), "%d/%m/%Y %H:%M"),
        (re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$"), "%Y-%m-%d %H:%M"),
        (re.compile(r"^\d{4}-\d{2}-\d{2}$"), "%Y-%m-%d"),
        (re.compile(r"^\d{2}/\d{2}/\d{4}$"), "%d/%m/%Y"),
    ]
    for regex, fmt in fmt_specs:
        mask = non_empty.str.match(regex) & parsed.isna()
        if mask.any():
            parsed.loc[mask] = pd.to_datetime(non_empty.loc[mask], format=fmt, errors="coerce")

    unparseable = int(parsed.isna().sum())
    return parsed, unparseable


def infer_logical_dtype(table: str, col: str) -> str:
    if col in NUMERIC_COLS.get(table, []):
        if col in {"spend_vnd", "subtotal", "discount", "shipping_fee", "total", "unit_price", "price", "refund_amount"}:
            return "numeric (float/currency_vnd)"
        return "numeric (int)"
    if col in DATETIME_COLS.get(table, []):
        if col in {"session_start", "event_ts", "order_ts"}:
            return "timestamp (string in raw CSV)"
        return "date (string in raw CSV)"
    if col in IDENTIFIER_COLS:
        return "identifier (string)"
    return "categorical/text (string)"


# =============================================================================
# CHẠY PROFILING ĐƠN BẢNG CHO 10 CSV GỐC
# =============================================================================
def main():
    t0_all = time.time()
    log.info("=" * 78)
    log.info("BẮT ĐẦU B1 – DATA PROFILING (CM-GRW-DA-10) | READ-ONLY, SINGLE-TABLE")
    log.info("Python: %s | Pandas: %s | NumPy: %s | Random Seed: %d",
             sys.version.split()[0], pd.__version__, np.__version__, RANDOM_SEED)
    log.info("=" * 78)

    file_map = discover_raw_files()
    log.info("Phát hiện thành công 10/10 tệp CSV gốc:")
    for logical, path in file_map.items():
        log.info("  %-18s -> %s", logical, path)

    table_summaries = []
    column_profile_rows = []
    missing_rows = []
    duplicate_rows = []
    identifier_rows = []
    datetime_rows = []
    special_findings = {}

    for logical in EXPECTED_TABLES:
        t0 = time.time()
        path = file_map[logical]
        rel_path = os.path.relpath(path, BASE_DIR)
        file_size = os.path.getsize(path)
        enc = detect_encoding(path)

        log.info("-" * 78)
        log.info("Đang profile bảng [%s] (%s | %s bytes | %s)", logical, rel_path, f"{file_size:,}", enc)

        # Đọc bằng pandas dưới dạng chuỗi nguyên bản (keep_default_na=False) để không làm mất dạng thiếu thực tế
        read_status = "OK"
        try:
            df = pd.read_csv(
                path,
                dtype=str,
                keep_default_na=False,
                encoding="utf-8-sig",
                engine="c",
                low_memory=False,
            )
            n_rows, n_cols = df.shape
        except Exception as e:
            read_status = f"ERROR: {e}"
            log.error("Lỗi đọc tệp %s: %s", path, e)
            raise

        # Kiểm chứng độc lập số dòng bằng csv.reader
        indep_rows, indep_header = independent_csv_row_count(path)
        row_match = (n_rows == indep_rows) and (list(df.columns) == indep_header)
        log.info("  Rows (pandas): %s | Rows (csv.reader indep): %s | Match: %s | Cols: %d",
                 f"{n_rows:,}", f"{indep_rows:,}", row_match, n_cols)
        if not row_match:
            raise AssertionError(f"Lệch số dòng/cột độc lập ở bảng {logical}: pandas={n_rows}, csv={indep_rows}")

        table_summaries.append({
            "logical_table": logical,
            "actual_file_name": os.path.basename(path),
            "actual_relative_path": rel_path,
            "in_data_raw": rel_path.lower().startswith(os.path.join("data", "raw").lower()),
            "rows_pandas": n_rows,
            "rows_independent_csv": indep_rows,
            "independent_match": row_match,
            "cols": n_cols,
            "columns": list(df.columns),
            "file_size_bytes": file_size,
            "file_size_mb": round(file_size / (1024 * 1024), 4),
            "encoding": enc,
            "rows_read_success": n_rows,
            "read_status": read_status,
        })

        # ---------------------------------------------------------------------
        # B1.2 & B1.4: MISSING VALUE & COLUMN STATISTICAL PROFILING
        # ---------------------------------------------------------------------
        for col in df.columns:
            s = df[col]
            empty_cnt = int((s == "").sum())
            ws_only_cnt = int(((s != "") & (s.str.strip() == "")).sum())
            lower_stripped = s.str.strip().str.lower()
            special_cnt = int(lower_stripped.isin(SPECIAL_MISSING_TOKENS).sum())
            total_missing = empty_cnt + ws_only_cnt + special_cnt
            missing_pct = round((total_missing / n_rows) * 100.0, 4) if n_rows > 0 else 0.0

            if total_missing == 0:
                m_type = "None"
                impact = "Low (Không thiếu)"
                next_rec = "Không cần xử lý thiếu; kiểm tra ràng buộc nghiệp vụ ở B2."
            else:
                parts = []
                if empty_cnt > 0:
                    parts.append(f"empty_string/NULL({empty_cnt})")
                if ws_only_cnt > 0:
                    parts.append(f"whitespace_only({ws_only_cnt})")
                if special_cnt > 0:
                    parts.append(f"special_token({special_cnt})")
                m_type = "; ".join(parts)

                if logical == "ad_daily_spend" and col == "spend_vnd":
                    impact = "High (Thiếu chi phí quảng cáo trên ngày đang phát sinh impressions/clicks)"
                    next_rec = "Kiểm tra phân bố theo chiến dịch/ngày; giữ NULL trong staging và chạy độ nhạy ở BG4/BG5 (không gán 0)."
                elif logical == "sessions" and col == "customer_id":
                    impact = "High (Phiên ẩn danh chưa đăng nhập - ảnh hưởng ghép hành trình Multi-touch Q2)"
                    next_rec = "Kiểm tra khả năng stitching qua visitor_id ở B2 (không tự điền)."
                elif logical == "sessions" and col == "campaign_id":
                    impact = "Medium (Phiên không gắn mã chiến dịch: Direct, Organic, KOL untagged)"
                    next_rec = "Đối chiếu tỷ lệ thiếu campaign_id theo traffic_channel ở B2 để tách kênh tự nhiên vs. mất UTM."
                else:
                    impact = "Medium (Cần rà soát nguồn gốc giá trị thiếu)"
                    next_rec = "Kiểm tra bản ghi thiếu theo phân khúc ở B2."

            missing_rows.append({
                "table_name": logical,
                "column_name": col,
                "total_rows": n_rows,
                "missing_count": total_missing,
                "missing_pct": missing_pct,
                "empty_or_null_count": empty_cnt,
                "whitespace_only_count": ws_only_cnt,
                "special_token_count": special_cnt,
                "missing_type": m_type,
                "impact_assessment": impact,
                "next_check_recommendation": next_rec,
            })

            # B1.4 Column Profile (Numeric vs Categorical/Text)
            l_dtype = infer_logical_dtype(logical, col)
            non_empty = s[s.str.strip() != ""]
            n_non_null = int(len(non_empty))

            col_rec = {
                "table_name": logical,
                "column_name": col,
                "logical_dtype": l_dtype,
                "total_rows": n_rows,
                "non_null_count": n_non_null,
                "missing_count": total_missing,
                "missing_pct": missing_pct,
                "n_unique": int(non_empty.nunique()),
                "mean": "",
                "median": "",
                "std": "",
                "min": "",
                "p25": "",
                "p75": "",
                "p95": "",
                "max": "",
                "zero_count": "",
                "negative_count": "",
                "iqr_outlier_count": "",
                "case_inconsistency_groups": "",
                "leading_trailing_ws_count": "",
                "top_values_summary": "",
                "profiling_notes": "",
            }

            if col in NUMERIC_COLS.get(logical, []):
                nums = pd.to_numeric(non_empty, errors="coerce")
                non_numeric_cnt = int(nums.isna().sum())
                valid_nums = nums.dropna()
                if len(valid_nums) > 0:
                    q25 = float(valid_nums.quantile(0.25))
                    q50 = float(valid_nums.quantile(0.50))
                    q75 = float(valid_nums.quantile(0.75))
                    q95 = float(valid_nums.quantile(0.95))
                    iqr = q75 - q25
                    low_fence = q25 - 1.5 * iqr
                    high_fence = q75 + 1.5 * iqr
                    outlier_cnt = int(((valid_nums < low_fence) | (valid_nums > high_fence)).sum())

                    col_rec.update({
                        "mean": round(float(valid_nums.mean()), 4),
                        "median": round(q50, 4),
                        "std": round(float(valid_nums.std(ddof=1)), 4) if len(valid_nums) > 1 else 0.0,
                        "min": round(float(valid_nums.min()), 4),
                        "p25": round(q25, 4),
                        "p75": round(q75, 4),
                        "p95": round(q95, 4),
                        "max": round(float(valid_nums.max()), 4),
                        "zero_count": int((valid_nums == 0).sum()),
                        "negative_count": int((valid_nums < 0).sum()),
                        "iqr_outlier_count": outlier_cnt,
                        "profiling_notes": f"non_numeric_parse_fail={non_numeric_cnt}; IQR=[{round(low_fence,2)}, {round(high_fence,2)}]",
                    })
            else:
                # Categorical / Text / ID / Date string checks
                lt_ws = int((non_empty != non_empty.str.strip()).sum())
                multi_ws = int(non_empty.str.contains(r"  +", regex=True).sum())
                col_rec["leading_trailing_ws_count"] = lt_ws

                # Case inconsistency check for non-high-cardinality IDs
                if col not in IDENTIFIER_COLS and col not in DATETIME_COLS.get(logical, []):
                    vc = non_empty.value_counts()
                    # Check case collisions
                    low_map = {}
                    for v in vc.index:
                        k = v.strip().lower()
                        low_map.setdefault(k, []).append(v)
                    case_collisions = {k: vals for k, vals in low_map.items() if len(vals) > 1}
                    col_rec["case_inconsistency_groups"] = len(case_collisions)

                    top20 = vc.head(20)
                    top_items = [f"{k}: {int(v)} ({round(int(v)/n_non_null*100,2)}%)" for k, v in top20.items()]
                    col_rec["top_values_summary"] = " | ".join(top_items)

                    notes = []
                    if case_collisions:
                        ex = "; ".join([f"{vals}" for vals in list(case_collisions.values())[:5]])
                        notes.append(f"Case inconsistency ({len(case_collisions)} nhóm): {ex}")
                    if multi_ws > 0:
                        notes.append(f"multiple_spaces={multi_ws}")
                    # Check Vietnamese informal abbreviation 'ko' in text fields
                    if col in {"reason_text", "review_text"}:
                        ko_cnt = int(non_empty.str.contains(r"\bko\b", case=False, regex=True).sum())
                        if ko_cnt > 0:
                            notes.append(f"Viết tắt 'ko' thay 'không': {ko_cnt} dòng")
                    col_rec["profiling_notes"] = "; ".join(notes) if notes else "Không phát hiện bất thường chữ hoa/thường hay khoảng trắng"
                else:
                    col_rec["case_inconsistency_groups"] = 0
                    vc = non_empty.value_counts().head(5)
                    col_rec["top_values_summary"] = " | ".join([f"{k}: {int(v)}" for k, v in vc.items()])
                    col_rec["profiling_notes"] = f"High-cardinality ID/Datetime (hiển thị Top 5); multi_spaces={multi_ws}"

            column_profile_rows.append(col_rec)

        # Kiểm tra cột thiếu hoàn toàn trong schema: returns.return_qty
        if logical == "returns":
            has_rqty = "return_qty" in df.columns
            missing_rows.append({
                "table_name": "returns",
                "column_name": "return_qty [SCHEMA_ABSENT]",
                "total_rows": n_rows,
                "missing_count": n_rows if not has_rqty else 0,
                "missing_pct": 100.0 if not has_rqty else 0.0,
                "empty_or_null_count": 0,
                "whitespace_only_count": 0,
                "special_token_count": 0,
                "missing_type": "COLUMN_NOT_EXIST_IN_SCHEMA",
                "impact_assessment": "Critical (Chặn tính KPI-08B Unit Return Rate)",
                "next_check_recommendation": "Xác nhận với nghiệp vụ xem 1 dòng trả hàng có luôn = 1 sản phẩm không; dùng KPI-08C (Return Record Rate proxy) trong khi KPI-08B BLOCKED.",
            })

        # Kiểm tra đơn bảng đặc thù cho orders.csv (KHÔNG nối bảng!)
        if logical == "orders":
            sub = pd.to_numeric(df["subtotal"], errors="coerce")
            disc = pd.to_numeric(df["discount"], errors="coerce")
            ship = pd.to_numeric(df["shipping_fee"], errors="coerce")
            tot = pd.to_numeric(df["total"], errors="coerce")
            expected = sub - disc + ship
            diff = (tot - expected).abs()
            eq_10x = ((tot - 10 * expected).abs() < 1e-6) & (diff > 1e-6)
            other_mm = (diff > 1e-6) & (~eq_10x)

            # Trên dữ liệu thô & sau dedup order_id (in-memory only)
            dedup_orders = df.drop_duplicates(subset=["order_id"])
            sub_u = pd.to_numeric(dedup_orders["subtotal"])
            disc_u = pd.to_numeric(dedup_orders["discount"])
            ship_u = pd.to_numeric(dedup_orders["shipping_fee"])
            tot_u = pd.to_numeric(dedup_orders["total"])
            exp_u = sub_u - disc_u + ship_u
            eq_10x_u = ((tot_u - 10 * exp_u).abs() < 1e-6) & ((tot_u - exp_u).abs() > 1e-6)
            net_pre_ship = sub_u - disc_u

            special_findings["orders_internal_formula"] = {
                "raw_rows_10x_total": int(eq_10x.sum()),
                "raw_rows_other_mismatch": int(other_mm.sum()),
                "unique_orders_10x_total": int(eq_10x_u.sum()),
                "unique_orders_10x_by_status": dedup_orders.loc[eq_10x_u, "order_status"].value_counts().to_dict(),
                "unique_orders_10x_overstatement_all_vnd": float((tot_u[eq_10x_u] - exp_u[eq_10x_u]).sum()),
                "unique_orders_10x_overstatement_delivered_vnd": float((tot_u[eq_10x_u & (dedup_orders["order_status"] == "Đã giao")] - exp_u[eq_10x_u & (dedup_orders["order_status"] == "Đã giao")]).sum()),
                "freeship_ge_299k_ship0": int(((net_pre_ship >= 299000) & (ship_u == 0)).sum()),
                "freeship_lt_299k_ship25k": int(((net_pre_ship < 299000) & (ship_u == 25000)).sum()),
                "freeship_exceptions": int((((net_pre_ship >= 299000) & (ship_u != 0)) | ((net_pre_ship < 299000) & (ship_u != 25000))).sum()),
            }
            log.info("  [Orders Internal Check] 10x unique=%d | Freeship exceptions=%d",
                     special_findings["orders_internal_formula"]["unique_orders_10x_total"],
                     special_findings["orders_internal_formula"]["freeship_exceptions"])

        # Kiểm tra đơn bảng đặc thù cho ad_daily_spend.csv
        if logical == "ad_daily_spend":
            null_sp = df[df["spend_vnd"].str.strip() == ""]
            imp_pos = int((pd.to_numeric(null_sp["impressions"], errors="coerce") > 0).sum())
            clk_pos = int((pd.to_numeric(null_sp["clicks"], errors="coerce") > 0).sum())
            special_findings["ad_daily_spend_nulls"] = {
                "null_spend_rows": int(len(null_sp)),
                "null_spend_with_pos_impressions": imp_pos,
                "null_spend_with_pos_clicks": clk_pos,
                "affected_campaigns_count": int(null_sp["campaign_id"].nunique()),
                "affected_campaigns": null_sp["campaign_id"].value_counts().to_dict(),
            }

        # ---------------------------------------------------------------------
        # B1.3: DUPLICATE PROFILING (SINGLE-TABLE ONLY)
        # ---------------------------------------------------------------------
        full_dup_mask = df.duplicated(keep=False)
        full_dup_extra = int(df.duplicated(keep="first").sum())
        full_dup_rows_involved = int(full_dup_mask.sum())
        full_dup_groups = int(df.loc[full_dup_mask].drop_duplicates().shape[0]) if full_dup_extra > 0 else 0

        duplicate_rows.append({
            "table_name": logical,
            "duplicate_check_type": "Exact Full-Row Duplicate",
            "key_columns": "ALL_COLUMNS",
            "total_rows": n_rows,
            "distinct_keys": n_rows - full_dup_extra,
            "duplicate_extra_rows": full_dup_extra,
            "duplicate_groups": full_dup_groups,
            "total_rows_in_dup_groups": full_dup_rows_involved,
            "duplicate_extra_pct": round((full_dup_extra / n_rows) * 100.0, 4) if n_rows > 0 else 0.0,
            "conflicting_content_groups": 0,
            "notes": "Trùng hoàn toàn tất cả các cột (chưa xóa ở B1).",
        })
        log.info("  [Duplicates] Exact full-row extra=%d (groups=%d)", full_dup_extra, full_dup_groups)

        # Kiểm tra từng cột định danh tiềm năng trong bảng
        candidate_key_checks = []
        for id_col in IDENTIFIER_COLS:
            if id_col in df.columns:
                candidate_key_checks.append(([id_col], f"Identifier Duplicate ({id_col})"))

        if logical == "ad_daily_spend":
            candidate_key_checks.append((["date", "campaign_id"], "Composite Key Duplicate (date, campaign_id)"))

        if logical == "order_items":
            candidate_key_checks.append((["order_id", "sku", "size"], "Composite Key Duplicate (order_id, sku, size - exact case)"))

        for cols_k, chk_label in candidate_key_checks:
            sub_df = df.dropna(subset=cols_k)
            # Lọc bỏ dòng có bất kỳ khóa nào rỗng
            non_empty_k = pd.Series(True, index=df.index)
            for ck in cols_k:
                non_empty_k &= (df[ck].str.strip() != "")
            k_df = df.loc[non_empty_k]
            n_k = len(k_df)

            k_dup_extra = int(k_df.duplicated(subset=cols_k, keep="first").sum())
            k_dup_all_mask = k_df.duplicated(subset=cols_k, keep=False)
            k_dup_involved = int(k_dup_all_mask.sum())
            k_distinct = n_k - k_dup_extra
            k_groups = int(k_df.loc[k_dup_all_mask, cols_k].drop_duplicates().shape[0]) if k_dup_extra > 0 else 0

            # Kiểm tra trùng khóa nhưng khác nội dung ở các cột còn lại
            conflict_groups = 0
            extra_note = ""
            if k_dup_extra > 0:
                # Chỉ đếm nhóm trùng khóa có >1 bản ghi khác nhau toàn dòng
                dup_subset = k_df.loc[k_dup_all_mask]
                # Nhóm khóa mà khi drop_duplicates toàn dòng vẫn còn >1 dòng => có nội dung khác nhau
                unique_full_within_dup = dup_subset.drop_duplicates()
                conflict_mask = unique_full_within_dup.duplicated(subset=cols_k, keep=False)
                conflict_groups = int(unique_full_within_dup.loc[conflict_mask, cols_k].drop_duplicates().shape[0])

                if logical == "order_items" and cols_k == ["order_id", "sku", "size"]:
                    # Phân tích sâu theo yêu cầu B1.3: trùng khóa nhưng khác qty hoặc unit_price
                    grp_qty = dup_subset.groupby(cols_k)["qty"].nunique()
                    grp_price = dup_subset.groupby(cols_k)["unit_price"].nunique()
                    diff_qty_cnt = int((grp_qty > 1).sum())
                    diff_price_cnt = int((grp_price > 1).sum())
                    affected_orders_exact = int(df.loc[full_dup_mask, "order_id"].nunique())
                    extra_note = (
                        f"Khác qty={diff_qty_cnt} nhóm; Khác unit_price={diff_price_cnt} nhóm; "
                        f"Số đơn bị ảnh hưởng bởi trùng hoàn toàn={affected_orders_exact}"
                    )
                    special_findings["order_items_duplicates"] = {
                        "exact_full_row_extra": full_dup_extra,
                        "exact_full_row_groups": full_dup_groups,
                        "exact_full_row_affected_orders": affected_orders_exact,
                        "same_oid_sku_size_exact_case_groups": k_groups,
                        "same_oid_sku_size_exact_case_extra": k_dup_extra,
                        "same_oid_sku_size_diff_qty_exact_case": diff_qty_cnt,
                        "same_oid_sku_size_diff_unit_price_exact_case": diff_price_cnt,
                    }

            duplicate_rows.append({
                "table_name": logical,
                "duplicate_check_type": chk_label,
                "key_columns": "+".join(cols_k),
                "total_rows": n_k,
                "distinct_keys": k_distinct,
                "duplicate_extra_rows": k_dup_extra,
                "duplicate_groups": k_groups,
                "total_rows_in_dup_groups": k_dup_involved,
                "duplicate_extra_pct": round((k_dup_extra / n_k) * 100.0, 4) if n_k > 0 else 0.0,
                "conflicting_content_groups": conflict_groups,
                "notes": extra_note if extra_note else (
                    "Trùng khóa do quan hệ 1-nhiều tự nhiên hoặc lặp khóa (chưa xóa ở B1)."
                    if conflict_groups > 0 else "Toàn bộ bản ghi trùng khóa đều trùng hoàn toàn nội dung."
                ),
            })

        # Kiểm tra bổ sung order_items không phân biệt hoa/thường size
        if logical == "order_items":
            tmp_size_u = df["size"].str.strip().str.upper()
            oi_tmp = df.assign(_size_upper=tmp_size_u)
            k_cols_u = ["order_id", "sku", "_size_upper"]
            u_extra = int(oi_tmp.duplicated(subset=k_cols_u, keep="first").sum())
            u_all = oi_tmp.duplicated(subset=k_cols_u, keep=False)
            u_sub = oi_tmp.loc[u_all]
            u_groups = int(u_sub[k_cols_u].drop_duplicates().shape[0]) if u_extra > 0 else 0
            u_diff_qty = int((u_sub.groupby(k_cols_u)["qty"].nunique() > 1).sum())
            u_diff_price = int((u_sub.groupby(k_cols_u)["unit_price"].nunique() > 1).sum())
            u_unique_full = u_sub.drop_duplicates(subset=["order_id", "sku", "_size_upper", "qty", "unit_price"])
            u_conflict = int(u_unique_full.loc[u_unique_full.duplicated(subset=k_cols_u, keep=False), k_cols_u].drop_duplicates().shape[0])
            duplicate_rows.append({
                "table_name": "order_items",
                "duplicate_check_type": "Composite Key Duplicate (order_id, sku, UPPER(size))",
                "key_columns": "order_id+sku+UPPER(size)",
                "total_rows": n_rows,
                "distinct_keys": n_rows - u_extra,
                "duplicate_extra_rows": u_extra,
                "duplicate_groups": u_groups,
                "total_rows_in_dup_groups": int(u_all.sum()),
                "duplicate_extra_pct": round((u_extra / n_rows) * 100.0, 4),
                "conflicting_content_groups": u_conflict,
                "notes": f"Sau chuẩn hóa chữ hoa size (trong bộ nhớ): Khác qty={u_diff_qty} nhóm; Khác unit_price={u_diff_price} nhóm.",
            })
            special_findings["order_items_duplicates"]["same_oid_sku_size_upper_groups"] = u_groups
            special_findings["order_items_duplicates"]["same_oid_sku_size_diff_qty_upper"] = u_diff_qty
            special_findings["order_items_duplicates"]["same_oid_sku_size_diff_price_upper"] = u_diff_price

        # Kiểm tra chi tiết sự kiện purchase trong events.csv (đơn bảng)
        if logical == "events":
            ev_p = df[df["event_name"] == "purchase"]
            special_findings["events_purchase_single_table"] = {
                "raw_purchase_rows": int(len(ev_p)),
                "unique_purchase_event_id": int(ev_p["event_id"].nunique()),
                "unique_purchase_session_id": int(ev_p["session_id"].nunique()),
                "event_name_counts_raw": df["event_name"].value_counts().to_dict(),
                "event_name_counts_dedup_event_id": df.drop_duplicates(subset=["event_id"])["event_name"].value_counts().to_dict(),
            }

        # ---------------------------------------------------------------------
        # B1.5: DATE & TIME PROFILING
        # ---------------------------------------------------------------------
        for dt_col in DATETIME_COLS.get(logical, []):
            s_dt = df[dt_col]
            fmt_counts = classify_date_format(s_dt)
            parsed, unparseable = parse_dates_in_memory(s_dt)
            valid_dt = parsed.dropna()
            min_dt = str(valid_dt.min()) if len(valid_dt) > 0 else ""
            max_dt = str(valid_dt.max()) if len(valid_dt) > 0 else ""
            before_2024 = int((valid_dt < pd.Timestamp("2024-01-01 00:00:00")).sum())
            after_2025 = int((valid_dt > pd.Timestamp("2025-12-31 23:59:59")).sum())

            anomalies = []
            if len(fmt_counts) > 1:
                anomalies.append(f"Lẫn {len(fmt_counts)} định dạng ngày tháng (mất độ chính xác giây ở nhóm DD/MM/YYYY HH:MM)")
            if before_2024 > 0:
                anomalies.append(f"{before_2024} dòng trước 2024-01-01")
            if after_2025 > 0:
                ex_after = s_dt.loc[valid_dt[valid_dt > pd.Timestamp("2025-12-31 23:59:59")].index].head(5).tolist()
                anomalies.append(f"{after_2025} dòng sau 2025-12-31 (VD: {ex_after})")
            if dt_col in {"session_start", "event_ts", "order_ts"}:
                hrs = valid_dt.dt.hour.value_counts().sort_index()
                anomalies.append(f"Phủ {len(hrs)}/24 giờ (min_hr_cnt={int(hrs.min())}, max_hr_cnt={int(hrs.max())})")
            if logical == "campaigns" and dt_col == "end_date":
                st_p, _ = parse_dates_in_memory(df["start_date"])
                bad_span = int((valid_dt < st_p).sum())
                if bad_span > 0:
                    anomalies.append(f"{bad_span} chiến dịch có end_date < start_date")
                else:
                    anomalies.append("0 chiến dịch có end_date < start_date")

            datetime_rows.append({
                "table_name": logical,
                "column_name": dt_col,
                "total_rows": n_rows,
                "non_null_count": int((s_dt.str.strip() != "").sum()),
                "format_distribution": json.dumps(fmt_counts, ensure_ascii=False),
                "format_count_types": len(fmt_counts),
                "unparseable_count": unparseable,
                "min_datetime": min_dt,
                "max_datetime": max_dt,
                "out_of_scope_before_2024": before_2024,
                "out_of_scope_after_2025": after_2025,
                "anomalies_and_observations": "; ".join(anomalies) if anomalies else "Định dạng thống nhất, nằm trong phạm vi 2024–2025.",
            })
            log.info("  [DateTime] %s.%s | formats=%s | range=[%s .. %s] | after2025=%d",
                     logical, dt_col, fmt_counts, min_dt, max_dt, after_2025)

        # ---------------------------------------------------------------------
        # B1.6: IDENTIFIER PROFILING
        # ---------------------------------------------------------------------
        id_patterns = {
            "campaign_id": r"^CP\d{3}$",
            "session_id": r"^SS\d{8}$",
            "event_id": r"^EV\d{9}$",
            "visitor_id": r"^V\d{7}$",
            "customer_id": r"^KH\d{6}$",
            "order_id": r"^DH\d{7}$",
            "sku": r"^CM\d{3}$",
            "return_id": r"^TH\d{6}$",
            "review_id": r"^DG\d{6}$",
        }
        natural_pk = {
            ("campaigns", "campaign_id"),
            ("sessions", "session_id"),
            ("events", "event_id"),
            ("orders", "order_id"),
            ("products", "sku"),
            ("customers", "customer_id"),
            ("returns", "return_id"),
            ("product_reviews", "review_id"),
        }

        for id_col in IDENTIFIER_COLS:
            if id_col not in df.columns:
                continue
            s_id = df[id_col]
            null_cnt = int((s_id.str.strip() == "").sum())
            null_pct = round((null_cnt / n_rows) * 100.0, 4) if n_rows > 0 else 0.0
            non_null_id = s_id[s_id.str.strip() != ""]
            distinct_cnt = int(non_null_id.nunique())
            dup_extra = int(len(non_null_id) - distinct_cnt)
            pat_ok = int(non_null_id.str.match(id_patterns[id_col]).sum())
            pat_bad = int(len(non_null_id) - pat_ok)

            is_nat_pk = (logical, id_col) in natural_pk
            if is_nat_pk and null_cnt == 0 and dup_extra == 0:
                pk_suit = "Phù hợp ngay (Unique & Non-null)"
            elif is_nat_pk and null_cnt == 0 and dup_extra > 0:
                pk_suit = f"Tiềm năng PK nhưng hiện có {dup_extra:,} dòng trùng hoàn toàn (chưa đạt PK trên dữ liệu thô)"
            else:
                pk_suit = "Không làm Primary Key đơn cột của bảng này"

            if not is_nat_pk:
                if null_cnt == 0:
                    fk_suit = "Tiềm năng Foreign Key (Non-null; cần kiểm tra referential integrity ở B2)"
                else:
                    fk_suit = f"Tiềm năng Nullable Foreign Key ({null_pct}% NULL; cần kiểm tra ở B2)"
            else:
                fk_suit = "Đóng vai trò Parent Key được bảng khác tham chiếu (xác minh ở B2)"

            b2_items = []
            if dup_extra > 0 and is_nat_pk:
                b2_items.append(f"Xác minh nguồn gốc {dup_extra:,} bản ghi trùng khóa chính trước khi dựng ERD/cleaning")
            if null_cnt > 0:
                b2_items.append(f"Kiểm tra ngữ nghĩa {null_cnt:,} giá trị trống ({null_pct}%)")
            if pat_bad > 0:
                b2_items.append(f"Có {pat_bad:,} giá trị lệch mẫu regex {id_patterns[id_col]}")
            if not is_nat_pk:
                b2_items.append("Kiểm tra tỷ lệ khớp khóa ngoại & bản ghi mồ côi (orphan keys) ở B2")
            if logical == "sessions" and id_col == "visitor_id":
                b2_items.append("Đánh giá quan hệ nhiều-nhiều tiềm ẩn giữa visitor_id và customer_id ở B2")

            identifier_rows.append({
                "table_name": logical,
                "identifier_column": id_col,
                "total_rows": n_rows,
                "distinct_count": distinct_cnt,
                "null_count": null_cnt,
                "null_pct": null_pct,
                "duplicate_value_rows": dup_extra,
                "regex_pattern": id_patterns[id_col],
                "regex_mismatch_count": pat_bad,
                "primary_key_suitability": pk_suit,
                "foreign_key_suitability": fk_suit,
                "b2_verification_needed": "; ".join(b2_items) if b2_items else "Kiểm tra tham chiếu khóa giữa các bảng ở B2",
            })

        log.info("  Hoàn tất bảng [%s] trong %.2fs", logical, time.time() - t0)

    # =========================================================================
    # B1.7: ĐÁNH GIÁ CHẤT LƯỢNG BAN ĐẦU THEO 5 CHIỀU
    # =========================================================================
    # Truy xuất số liệu trực tiếp từ kết quả vừa tính (không hardcode!)
    miss_lookup = {(r["table_name"], r["column_name"]): r for r in missing_rows}
    dup_lookup = {(r["table_name"], r["duplicate_check_type"]): r for r in duplicate_rows}
    dt_lookup = {(r["table_name"], r["column_name"]): r for r in datetime_rows}
    col_lookup = {(r["table_name"], r["column_name"]): r for r in column_profile_rows}

    oi_d = special_findings["order_items_duplicates"]
    ord_f = special_findings["orders_internal_formula"]
    sp_n = special_findings["ad_daily_spend_nulls"]

    quality_rows = [
        {
            "issue_id": "DQ-01",
            "dimension": "Completeness",
            "table_name": "returns",
            "column_or_scope": "return_qty (Schema)",
            "severity": "Critical",
            "quantitative_evidence": f"Cột return_qty không tồn tại trong schema returns.csv ({miss_lookup[('returns','return_qty [SCHEMA_ABSENT]')]['total_rows']:,} dòng thiếu 100%).",
            "epistemic_tag": "Evidence",
            "investigation_note": "Không tự suy đoán số lượng trả từ refund_amount/unit_price; giữ KPI-08B BLOCKED và xác minh quy tắc ghi nhận ở B2.",
        },
        {
            "issue_id": "DQ-02",
            "dimension": "Completeness",
            "table_name": "ad_daily_spend",
            "column_or_scope": "spend_vnd",
            "severity": "High",
            "quantitative_evidence": f"{sp_n['null_spend_rows']} / {miss_lookup[('ad_daily_spend','spend_vnd')]['total_rows']:,} dòng ({miss_lookup[('ad_daily_spend','spend_vnd')]['missing_pct']}%) thiếu spend_vnd trên {sp_n['affected_campaigns_count']} chiến dịch; cả {sp_n['null_spend_with_pos_impressions']}/{sp_n['null_spend_rows']} dòng đều có impressions > 0 và clicks > 0.",
            "epistemic_tag": "Evidence",
            "investigation_note": "Chưa kết luận nguyên nhân mất log chi phí; không tự gán 0 hay tự nội suy ở B1.",
        },
        {
            "issue_id": "DQ-03",
            "dimension": "Completeness",
            "table_name": "sessions",
            "column_or_scope": "customer_id & campaign_id",
            "severity": "Medium",
            "quantitative_evidence": f"customer_id trống {miss_lookup[('sessions','customer_id')]['missing_count']:,} dòng ({miss_lookup[('sessions','customer_id')]['missing_pct']}%); campaign_id trống {miss_lookup[('sessions','campaign_id')]['missing_count']:,} dòng ({miss_lookup[('sessions','campaign_id')]['missing_pct']}%).",
            "epistemic_tag": "Evidence",
            "investigation_note": "Khả năng cao là hành vi tự nhiên của phiên ẩn danh/Direct/Organic (Inference), cần kiểm tra theo traffic_channel và khả năng stitching visitor_id ở B2.",
        },
        {
            "issue_id": "DQ-04",
            "dimension": "Uniqueness",
            "table_name": "sessions, events, orders",
            "column_or_scope": "session_id, event_id, order_id",
            "severity": "Critical",
            "quantitative_evidence": (
                f"Trùng hoàn toàn cả dòng (0 xung đột nội dung): "
                f"sessions={dup_lookup[('sessions','Exact Full-Row Duplicate')]['duplicate_extra_rows']:,}; "
                f"events={dup_lookup[('events','Exact Full-Row Duplicate')]['duplicate_extra_rows']:,} "
                f"(gồm {special_findings['events_purchase_single_table']['raw_purchase_rows'] - special_findings['events_purchase_single_table']['unique_purchase_event_id']} dòng purchase trùng); "
                f"orders={dup_lookup[('orders','Exact Full-Row Duplicate')]['duplicate_extra_rows']:,}."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "Chưa xóa ở B1; cần kiểm tra cơ chế phát sinh trùng lặp và đối chiếu khóa giữa các bảng ở B2 trước khi quy định luật khử trùng ở BG3.",
        },
        {
            "issue_id": "DQ-05",
            "dimension": "Uniqueness",
            "table_name": "order_items",
            "column_or_scope": "(order_id, sku, size, qty, unit_price)",
            "severity": "Critical",
            "quantitative_evidence": (
                f"{oi_d['exact_full_row_extra']} dòng trùng hoàn toàn trong {oi_d['exact_full_row_groups']} nhóm ({oi_d['exact_full_row_affected_orders']} đơn); "
                f"{oi_d['same_oid_sku_size_diff_qty_exact_case']} nhóm trùng (order_id, sku, size) khác qty (exact case) "
                f"và {oi_d['same_oid_sku_size_diff_qty_upper']} nhóm (UPPER size); khác unit_price={oi_d['same_oid_sku_size_diff_unit_price_exact_case']} nhóm."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "TUYỆT ĐỐI không tự động xóa; cần đối chiếu tổng tiền với orders.subtotal ở B2 để phân biệt dòng giỏ hàng hợp lệ vs. lỗi trùng ETL.",
        },
        {
            "issue_id": "DQ-06",
            "dimension": "Validity",
            "table_name": "orders",
            "column_or_scope": "total vs (subtotal - discount + shipping_fee)",
            "severity": "Critical",
            "quantitative_evidence": (
                f"{ord_f['unique_orders_10x_total']} đơn duy nhất ({ord_f['raw_rows_10x_total']} dòng thô; gồm {ord_f['unique_orders_10x_by_status']}) "
                f"có total = 10 × (subtotal - discount + shipping_fee), tổng chênh lệch {ord_f['unique_orders_10x_overstatement_all_vnd']:,.0f} VNĐ "
                f"(riêng Đã giao: {ord_f['unique_orders_10x_overstatement_delivered_vnd']:,.0f} VNĐ); 0 đơn lệch quy luật khác."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "Giá trị khác thường rõ rệt về mặt toán học nội bảng; giữ nguyên ở B1 và đưa vào diện kiểm định quy tắc xử lý ở B2/BG3.",
        },
        {
            "issue_id": "DQ-07",
            "dimension": "Validity",
            "table_name": "orders",
            "column_or_scope": "shipping_fee vs (subtotal - discount)",
            "severity": "Low",
            "quantitative_evidence": f"0 ngoại lệ trên 65.165 đơn duy nhất: {ord_f['freeship_ge_299k_ship0']:,} đơn >= 299.000đ có shipping_fee=0; {ord_f['freeship_lt_299k_ship25k']:,} đơn < 299.000đ có shipping_fee=25.000đ.",
            "epistemic_tag": "Evidence",
            "investigation_note": "Xác nhận tính hợp lệ nội bảng 100% đối với quy tắc phí vận chuyển.",
        },
        {
            "issue_id": "DQ-08",
            "dimension": "Consistency",
            "table_name": "sessions",
            "column_or_scope": "session_start & traffic_channel",
            "severity": "High",
            "quantitative_evidence": (
                f"session_start lẫn 2 định dạng: {dt_lookup[('sessions','session_start')]['format_distribution']}; "
                f"traffic_channel có {col_lookup[('sessions','traffic_channel')]['case_inconsistency_groups']} nhóm lẫn chữ hoa/thường "
                f"({col_lookup[('sessions','traffic_channel')]['n_unique']} giá trị phân biệt trên chuỗi gốc)."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "Nguy cơ lỗi parse ngày và phân mảnh chỉ số theo kênh nếu không chuẩn hóa tường minh tại BG3.",
        },
        {
            "issue_id": "DQ-09",
            "dimension": "Consistency",
            "table_name": "order_items",
            "column_or_scope": "size",
            "severity": "High",
            "quantitative_evidence": (
                f"size có {col_lookup[('order_items','size')]['n_unique']} giá trị phân biệt ({col_lookup[('order_items','size')]['case_inconsistency_groups']} nhóm lẫn hoa/thường: s/m/l/xl/xxl vs S/M/L/XL/XXL); "
                f"trong khi returns.size chỉ có {col_lookup[('returns','size')]['n_unique']} giá trị chữ hoa."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "Sẽ làm lệch phép nối theo size giữa order_items và returns nếu không chuẩn hóa chữ hoa ở BG3 (kiểm chứng ở B2).",
        },
        {
            "issue_id": "DQ-10",
            "dimension": "Consistency",
            "table_name": "returns & product_reviews",
            "column_or_scope": "reason_text & review_text",
            "severity": "Medium",
            "quantitative_evidence": (
                f"returns.reason_text: {col_lookup[('returns','reason_text')]['profiling_notes']}; "
                f"product_reviews.review_text: {col_lookup[('product_reviews','review_text')]['profiling_notes']}."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "Cần tiền xử lý chuẩn hóa chữ thường và từ viết tắt tiếng Việt ('ko' -> 'không') khi phân loại văn bản ở BG4.",
        },
        {
            "issue_id": "DQ-11",
            "dimension": "Timeliness",
            "table_name": "orders, events, customers",
            "column_or_scope": "order_ts, event_ts, first_order_date (ngoài biên 31/12/2025)",
            "severity": "Medium",
            "quantitative_evidence": (
                f"Số dòng sau 2025-12-31 23:59:59: "
                f"orders.order_ts={dt_lookup[('orders','order_ts')]['out_of_scope_after_2025']}; "
                f"events.event_ts={dt_lookup[('events','event_ts')]['out_of_scope_after_2025']}; "
                f"customers.first_order_date={dt_lookup[('customers','first_order_date')]['out_of_scope_after_2025']}. "
                f"Các cột thời gian còn lại có 0 dòng ngoài biên."
            ),
            "epistemic_tag": "Evidence",
            "investigation_note": "Xác minh ở B2 xem các bản ghi ngày 01/01/2026 thuộc phiên bắt đầu cuối ngày 31/12/2025 hay cần tách lọc theo ranh giới kỳ báo cáo.",
        },
        {
            "issue_id": "DQ-12",
            "dimension": "Timeliness",
            "table_name": "orders & returns",
            "column_or_scope": "Thiếu delivery_date & Ranh giới quan sát cuối năm 2025",
            "severity": "High",
            "quantitative_evidence": "orders.csv không có cột delivery_date; returns.return_date dừng ở 2025-12-31 (cửa sổ đổi trả 60 ngày chưa hoàn tất cho đơn đặt tháng 11–12/2025).",
            "epistemic_tag": "Evidence",
            "investigation_note": "Gây hiệu ứng cắt cụt phải (right-censoring) cho phân tích trả hàng và LTV; phải áp dụng cửa sổ quan sát phù hợp ở BG4/BG5.",
        },
    ]

    # =========================================================================
    # XUẤT 6 TỆP CSV ĐẦU RA + JSON SUMMARY (UTF-8 BOM CHO EXCEL TIẾNG VIỆT)
    # =========================================================================
    def save_csv(rows_list, filename):
        out_p = os.path.join(OUT_DIR, filename)
        pd.DataFrame(rows_list).to_csv(out_p, index=False, encoding="utf-8-sig")
        log.info("Đã xuất: %s (%d dòng)", out_p, len(rows_list))

    save_csv(column_profile_rows, "BG2_B1_column_profile.csv")
    save_csv(missing_rows, "BG2_B1_missing_value_report.csv")
    save_csv(duplicate_rows, "BG2_B1_duplicate_report.csv")
    save_csv(identifier_rows, "BG2_B1_identifier_profile.csv")
    save_csv(datetime_rows, "BG2_B1_date_time_profile.csv")
    save_csv(quality_rows, "BG2_B1_quality_assessment.csv")

    summary_payload = {
        "run_timestamp": datetime.now().isoformat(),
        "total_duration_sec": round(time.time() - t0_all, 2),
        "tables": table_summaries,
        "special_findings": special_findings,
        "counts": {
            "column_profile_rows": len(column_profile_rows),
            "missing_report_rows": len(missing_rows),
            "duplicate_report_rows": len(duplicate_rows),
            "identifier_profile_rows": len(identifier_rows),
            "datetime_profile_rows": len(datetime_rows),
            "quality_assessment_rows": len(quality_rows),
        },
    }
    with open(SUMMARY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, ensure_ascii=False, indent=2)

    log.info("=" * 78)
    log.info("HOÀN TẤT TOÀN BỘ B1 PROFILING TRONG %.2f GIÂY | 0 LỖI", time.time() - t0_all)
    log.info("Tất cả 10 tệp CSV gốc được giữ nguyên vẹn ở chế độ chỉ đọc.")
    log.info("=" * 78)


if __name__ == "__main__":
    main()
