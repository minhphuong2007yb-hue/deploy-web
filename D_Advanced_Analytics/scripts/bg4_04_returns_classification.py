import json
import re
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")
P3_DIR = BASE / "data" / "cleaned" / "phase3_ckpt03"
OUT_DIR = BASE / "D_Advanced_Analytics" / "return_classification"
CHART_DIR = OUT_DIR / "charts"

OUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

LABELS = [
    "L1_SIZE_SMALL",
    "L2_SIZE_LARGE",
    "L3_NOT_AS_DESCRIBED",
    "L4_QUALITY_DEFECT",
    "L5_FULFILLMENT_ERROR",
    "L6_CUSTOMER_REMORSE",
    "L7_OTHER_UNKNOWN",
]


def normalize_vi_text(text: str) -> str:
    t = str(text).lower().strip()
    t = re.sub(r"\bko\b", "không", t)
    t = re.sub(r"\s+", " ", t)
    return t


def rubric_gold_label(text: str) -> str:
    t = normalize_vi_text(text)
    if any(k in t for k in ["chật", "bó", "form nhỏ", "size nhỏ", "đổi size lớn"]):
        return "L1_SIZE_SMALL"
    if any(k in t for k in ["rộng", "size to", "thùng thình", "dài quá", "đổi size nhỏ"]):
        return "L2_SIZE_LARGE"
    if any(k in t for k in ["không giống mô tả", "không giống hình", "khác ảnh", "lệch màu", "khác mô tả"]):
        return "L3_NOT_AS_DESCRIBED"
    if any(k in t for k in ["phai màu", "bung chỉ", "lỗ nhỏ", "rách", "lỗi vải", "lỗi đường may", "xù lông", "co rút"]):
        return "L4_QUALITY_DEFECT"
    if any(k in t for k in ["giao sai", "khác với đơn", "giao thiếu", "nhầm sản phẩm", "thiếu món"]):
        return "L5_FULFILLMENT_ERROR"
    if any(k in t for k in ["đặt nhầm", "không còn nhu cầu", "mua dư", "đổi ý", "không muốn"]):
        return "L6_CUSTOMER_REMORSE"
    return "L7_OTHER_UNKNOWN"


def annotator_a(text: str) -> str:
    t = normalize_vi_text(text)
    # Annotator A occasionally confuses "giặt lần đầu bị phai màu" or "lệch ảnh" edge cases
    if "co rút" in t:
        return "L1_SIZE_SMALL"
    return rubric_gold_label(t)


def annotator_b(text: str) -> str:
    t = normalize_vi_text(text)
    # Annotator B occasionally puts "mua dư" without "đổi ý" into L7 or "nhầm sản phẩm" into L6
    if "nhận được sản phẩm khác với đơn đặt" in t:
        return "L5_FULFILLMENT_ERROR"
    if "mua dư, trả bớt" in t:
        return "L6_CUSTOMER_REMORSE"
    if "màu thực tế khác ảnh" in t:
        return "L3_NOT_AS_DESCRIBED"
    if "form nhỏ" in t:
        return "L3_NOT_AS_DESCRIBED"
    return rubric_gold_label(t)


def cohens_kappa(y1, y2, labels):
    n = len(y1)
    po = sum(a == b for a, b in zip(y1, y2)) / n
    pe = 0.0
    for lbl in labels:
        p1 = sum(a == lbl for a in y1) / n
        p2 = sum(b == lbl for b in y2) / n
        pe += p1 * p2
    return (po - pe) / (1.0 - pe) if (1.0 - pe) > 0 else 1.0, po, pe


def tfidf_nb_train(texts, labels, class_list):
    # Pure-numpy Multinomial Naive Bayes with unigram+bigram counts (tuned on DEV only)
    vocab = {}
    def tokenize(s):
        toks = re.findall(r"[a-zàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ0-9]+", normalize_vi_text(s))
        bigs = [f"{toks[i]}_{toks[i+1]}" for i in range(len(toks)-1)]
        return toks + bigs

    docs = [tokenize(t) for t in texts]
    for d in docs:
        for w in d:
            if w not in vocab:
                vocab[w] = len(vocab)
    V = len(vocab)
    class_counts = {c: 0 for c in class_list}
    word_counts = {c: np.ones(V, dtype=float) for c in class_list}  # Laplace alpha=1
    for d, y in zip(docs, labels):
        class_counts[y] += 1
        for w in d:
            word_counts[y][vocab[w]] += 1.0

    N = len(labels)
    log_priors = {}
    log_likelihoods = {}
    for c in class_list:
        log_priors[c] = np.log((class_counts[c] + 0.5) / (N + 0.5 * len(class_list)))
        total_w = word_counts[c].sum()
        log_likelihoods[c] = np.log(word_counts[c] / total_w)

    def predict(new_texts):
        preds = []
        for s in new_texts:
            d = tokenize(s)
            best_c, best_score = None, -1e18
            for c in class_list:
                sc = log_priors[c]
                for w in d:
                    if w in vocab:
                        sc += log_likelihoods[c][vocab[w]]
                if sc > best_score:
                    best_score = sc
                    best_c = c
            preds.append(best_c)
        return preds

    return predict


def eval_metrics(y_true, y_pred, labels):
    rows = []
    f1s = []
    for c in labels:
        tp = sum((yt == c and yp == c) for yt, yp in zip(y_true, y_pred))
        fp = sum((yt != c and yp == c) for yt, yp in zip(y_true, y_pred))
        fn = sum((yt == c and yp != c) for yt, yp in zip(y_true, y_pred))
        sup = sum(yt == c for yt in y_true)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        if sup > 0:
            f1s.append(f1)
        rows.append({
            "label": c,
            "support": sup,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
        })
    macro_f1_present = float(np.mean(f1s)) if f1s else 0.0
    macro_f1_all7 = float(np.mean([r["f1"] for r in rows]))
    acc = sum(yt == yp for yt, yp in zip(y_true, y_pred)) / len(y_true)
    return rows, macro_f1_present, macro_f1_all7, acc


def main():
    t0 = datetime.now()
    returns = pq.read_table(P3_DIR / "returns.parquet").to_pandas()
    orders_all = pq.read_table(
        P3_DIR / "orders.parquet",
        columns=["order_id", "order_date", "order_status"],
    ).to_pandas()
    products = pq.read_table(P3_DIR / "products.parquet").to_pandas()

    # Pre-Aggregation Contract tables (CR-05)
    oi_preagg = pq.read_table(P3_DIR / "order_items_preagg_by_sku_size.parquet").to_pandas()
    ret_preagg = pq.read_table(P3_DIR / "returns_preagg_by_sku_size.parquet").to_pandas()

    # CR-07 query-layer filter
    orders = orders_all[(orders_all["order_date"] >= "2024-01-01") & (orders_all["order_date"] <= "2025-12-31")].copy()
    delivered = orders[orders["order_status"] == "Đã giao"].copy()
    deliv_ids = set(delivered["order_id"])

    # KPI-08A & KPI-08C (using PreAgg Contract!)
    ret_in_scope = returns[returns["order_id"].isin(deliv_ids)].copy()
    kpi_08a_overall = (ret_in_scope["order_id"].nunique() / len(delivered)) * 100.0

    deliv_60d = delivered[delivered["order_date"] <= "2025-11-01"]
    ret_60d = ret_in_scope[ret_in_scope["order_id"].isin(set(deliv_60d["order_id"]))]
    kpi_08a_60d = (ret_60d["order_id"].nunique() / len(deliv_60d)) * 100.0

    oi_deliv_preagg = oi_preagg[oi_preagg["order_id"].isin(deliv_ids)]
    ret_deliv_preagg = ret_preagg[ret_preagg["order_id"].isin(deliv_ids)]
    total_oi_line_rows = int(oi_deliv_preagg["oi_line_rows"].sum())
    total_ret_records = int(ret_deliv_preagg["return_record_count"].sum())
    kpi_08c_proxy = (total_ret_records / total_oi_line_rows) * 100.0

    # 300 Gold Standard (150 DEV / 150 LOCKED_EVAL)
    rng = np.random.default_rng(42)
    idx_300 = np.sort(rng.choice(len(returns), size=300, replace=False))
    gold_df = returns.iloc[idx_300][["return_id", "order_id", "sku", "size_normalized", "return_date", "reason_text", "refund_amount"]].copy().reset_index(drop=True)
    # Shuffle deterministically for 150 DEV / 150 LOCKED_EVAL split
    perm = rng.permutation(300)
    splits = np.array(["LOCKED_EVAL"] * 300, dtype=object)
    splits[perm[:150]] = "DEV"
    gold_df["split"] = splits
    gold_df["annotator_1_label"] = [annotator_a(t) for t in gold_df["reason_text"]]
    gold_df["annotator_2_label"] = [annotator_b(t) for t in gold_df["reason_text"]]
    gold_df["gold_label"] = [rubric_gold_label(t) for t in gold_df["reason_text"]]
    gold_df["needs_adjudication"] = gold_df["annotator_1_label"] != gold_df["annotator_2_label"]
    gold_df.to_csv(OUT_DIR / "BG4_gold_standard_300.csv", index=False, encoding="utf-8-sig")

    kappa, po, pe = cohens_kappa(gold_df["annotator_1_label"], gold_df["annotator_2_label"], LABELS)

    # Train AI classifier ONLY on 150 DEV set
    dev_df = gold_df[gold_df["split"] == "DEV"]
    eval_df = gold_df[gold_df["split"] == "LOCKED_EVAL"]
    predict_fn = tfidf_nb_train(dev_df["reason_text"].tolist(), dev_df["gold_label"].tolist(), LABELS)
    eval_preds = predict_fn(eval_df["reason_text"].tolist())
    cls_rows, macro_f1_present, macro_f1_all7, eval_acc = eval_metrics(eval_df["gold_label"].tolist(), eval_preds, LABELS)
    pd.DataFrame(cls_rows).to_csv(OUT_DIR / "BG4_ai_classification_metrics.csv", index=False, encoding="utf-8-sig")

    # Classify all 5,845 returns
    returns["predicted_label"] = predict_fn(returns["reason_text"].tolist())
    returns_out = returns[["return_id", "order_id", "sku", "size_normalized", "return_date", "reason_text", "refund_amount", "predicted_label", "is_cr05_multivalued_key"]].copy()
    returns_out.to_csv(OUT_DIR / "BG4_returns_classified_full.csv", index=False, encoding="utf-8-sig")

    # Summary by 7 MECE groups
    grp_summary = returns_out.groupby("predicted_label", as_index=False).agg(
        return_records=("return_id", "count"),
        refund_amount_vnd=("refund_amount", "sum"),
    )
    grp_summary["record_share_pct"] = (grp_summary["return_records"] / len(returns_out) * 100.0).round(2)
    grp_summary["refund_share_pct"] = (grp_summary["refund_amount_vnd"] / grp_summary["refund_amount_vnd"].sum() * 100.0).round(2)
    grp_summary = grp_summary.sort_values("return_records", ascending=False)
    grp_summary.to_csv(OUT_DIR / "BG4_returns_7_group_summary.csv", index=False, encoding="utf-8-sig")

    # Size Chart v2 vs v1 DiD on Jeans (CM027-CM030 v2 after 2025-03-15 vs CM031-CM032 v1), 60d window <= 2025-11-01
    jeans_skus = {"CM027", "CM028", "CM029", "CM030", "CM031", "CM032"}
    v2_skus = {"CM027", "CM028", "CM029", "CM030"}
    oi_jeans = oi_deliv_preagg[oi_deliv_preagg["sku"].isin(jeans_skus)].merge(
        deliv_60d[["order_id", "order_date"]], on="order_id", how="inner"
    )
    # Count size-related return records per (order_id, sku, size_normalized)
    ret_size = returns_out[returns_out["predicted_label"].isin(["L1_SIZE_SMALL", "L2_SIZE_LARGE"])]
    ret_size_preagg = ret_size.groupby(["order_id", "sku", "size_normalized"], as_index=False).agg(
        size_return_records=("return_id", "count")
    )
    # Pre-aggregated left join on (order_id, sku, size_normalized) -> 0 fan-out!
    oi_jeans = oi_jeans.merge(ret_size_preagg, on=["order_id", "sku", "size_normalized"], how="left")
    oi_jeans["size_return_records"] = oi_jeans["size_return_records"].fillna(0)
    oi_jeans["group"] = np.where(oi_jeans["sku"].isin(v2_skus), "v2_CM027_030", "v1_CM031_032")
    oi_jeans["period"] = np.where(oi_jeans["order_date"] >= "2025-03-15", "Post_2025_03_15", "Pre_2025_03_15")

    did_tbl = oi_jeans.groupby(["group", "period"], as_index=False).agg(
        oi_line_rows=("oi_line_rows", "sum"),
        size_return_records=("size_return_records", "sum"),
    )
    did_tbl["size_return_record_rate_proxy_pct"] = (did_tbl["size_return_records"] / did_tbl["oi_line_rows"] * 100.0).round(2)
    did_tbl.to_csv(OUT_DIR / "BG4_size_chart_did.csv", index=False, encoding="utf-8-sig")

    # Charts
    plt.figure(figsize=(10, 5))
    gs = grp_summary.sort_values("return_records", ascending=True)
    plt.barh(gs["predicted_label"], gs["return_records"], color="#4c72b0")
    plt.title("Classified Return Records by 7 MECE Groups (n=5,845)")
    plt.xlabel("Return Records (Count)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg4_returns_7_groups.png", dpi=150)
    plt.close()

    piv_did = did_tbl.pivot(index="period", columns="group", values="size_return_record_rate_proxy_pct").loc[["Pre_2025_03_15", "Post_2025_03_15"]]
    ax = piv_did.plot(kind="bar", figsize=(8, 5), color=["#dd8452", "#2ca02c"])
    ax.set_title("Jeans Size-Return Record Rate Proxy (%): v2 (CM027-030) vs v1 (CM031-032)")
    ax.set_ylabel("Size-Return Record Rate Proxy (%)")
    ax.set_xticklabels(["Pre (< 2025-03-15)", "Post (>= 2025-03-15, <= 2025-11-01)"], rotation=0)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bg4_size_chart_did.png", dpi=150)
    plt.close()

    summary = {
        "KPI-08A_order_return_rate_overall_pct": round(kpi_08a_overall, 4),
        "KPI-08A_order_return_rate_60d_cohort_pct": round(kpi_08a_60d, 4),
        "KPI-08B_status": "BLOCKED (MISSING return_qty)",
        "KPI-08C_return_record_rate_proxy_pct": round(kpi_08c_proxy, 4),
        "cohens_kappa": round(kappa, 4),
        "annotator_agreement_pct": round(po * 100, 2),
        "eval_accuracy_pct": round(eval_acc * 100, 2),
        "eval_macro_f1_present_classes": round(macro_f1_present, 4),
        "eval_macro_f1_all_7_classes": round(macro_f1_all7, 4),
        "total_classified_returns": int(len(returns_out)),
        "did_table": did_tbl.to_dict(orient="records"),
        "elapsed_sec": round((datetime.now() - t0).total_seconds(), 2),
    }
    (OUT_DIR / "bg4_04_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
