"""
BG7 Phase 3 — Independent 30-Question Evaluation Runner (TC-01..TC-30).
Evaluates CoolmateGrowthAssistant strictly against every criterion in
BG7_agent_architecture.md v1.1 (expected tools, exact counts/raw values,
rate display, disclaimers, caveats, and guardrail rejections).
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from G_AI_Agent.query_tools.growth_assistant import CoolmateGrowthAssistant


# Independent strict test specifications matching TC-01..TC-30 in BG7_agent_architecture.md v1.1
TEST_SPECS: dict[str, dict[str, Any]] = {
    "TC-01": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["36.593.494.000", "61.919", "3.244", "total_validated", "2026-01-01"],
    },
    "TC-02": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["1.099.271", "874.141", "+56,52%", "3,45%", "2,75%", "AUD-BG5-01", "1,0672", "total_validated"],
    },
    "TC-03": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["TP.HCM", "33,96%", "12.426.872.000", "Hà Nội", "30,18%", "11.045.422.000", "64,14%", "total_validated"],
    },
    "TC-04": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["59,87%", "21.909.451.000", "37.252", "40,13%", "14.684.043.000", "24.667", "left-censoring", "2023", "total_validated"],
    },
    "TC-05": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["91.599.870", "46.746.087", "1,96", "3,52%", "3,08%", "AUD-BG5-01", "total_validated"],
    },
    "TC-06": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-02", "T-05"],
        "must_contain_all": ["1.446.601", "73,30%", "2,97%", "3,61%", "526.811", "-0,65", "AUD-BG5-01", "site_version"],
    },
    "TC-07": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-03"],
        "must_contain_all": ["16,67", "14,18", "10,69", "8,98", "iROAS", "KPI-21", "BLOCKED", "total_validated"],
    },
    "TC-08": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-03"],
        "must_contain_all": ["66,17%", "60,07%", "16.847,16", "0,6686", "Bác bỏ", "total_validated"],
    },
    "TC-09": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-03"],
        "must_contain_all": ["4.549.501.000", "4.578.574.620", "+0,64%", "NULL", "không gán 0"],
    },
    "TC-10": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-03"],
        "must_contain_all": ["N/A", "14", "CP043", "2.635.727.000"],
    },
    "TC-11": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-03"],
        "must_contain_all": ["Google – từ khóa chung", "50.785", "11,85", "209.557", "213.702", "86,25%", "view-through"],
    },
    "TC-12": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-04"],
        "must_contain_all": ["Bác bỏ ST-02", "0,48", "112.210.710", "CONDITIONAL", "total_validated"],
    },
    "TC-13": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-04"],
        "must_contain_all": ["69,0%", "1.238.658.210", "-4.092.245", "Placebo", "CONDITIONAL"],
    },
    "TC-14": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-04"],
        "must_contain_all": ["CP021", "CP026", "CP031", "CP033", "CP037", "CP042"],
    },
    "TC-15": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-05"],
        "must_contain_all": ["34,63%", "54,10%", "-19,47", "-42,56", "55,35%", "146.219"],
    },
    "TC-16": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-05"],
        "must_contain_all": ["-1,32", "432,92", "Desktop"],
    },
    "TC-17": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-05"],
        "must_contain_all": ["52,71%", "33,46%", "65.165", "16.939", "98.269", "CR-16"],
    },
    "TC-18": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-05"],
        "must_contain_all": ["1.315", "1.933", "0,78", "1,14", "590.990", "Inference", "total_validated"],
    },
    "TC-19": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-06"],
        "must_contain_all": ["Bác bỏ mạnh ST-04", "14,80%", "46,29%", "31,45%", "5.845", "13,91%", "15,73%", "0,9090"],
    },
    "TC-20": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-06"],
        "must_contain_all": ["Quần jean", "11,80%", "561.122.000", "75,38%", "PROXY", "CR-05"],
    },
    "TC-21": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-06"],
        "must_contain_all": ["1,63%", "23,86%", "+22,24", "25,38", "1,32%", "1,15%", "PROXY", "4", "2 SKU"],
    },
    "TC-22": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-07"],
        "must_contain_all": ["27.006", "10.246", "19,61%", "28,77%", "669.045", "818.612", "307,40", "AUD-BG5-02", "total_validated"],
    },
    "TC-23": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-07"],
        "must_contain_all": ["2.024", "1.791", "1,1301", "7,30%", "6,20%", "PHI NHÂN QUẢ"],
    },
    "TC-24": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-01"],
        "must_contain_all": ["BLOCKED", "return_qty", "2.080/5.845", "9,14%", "5,00%"],
    },
    "TC-25": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-01"],
        "must_contain_all": ["BLOCKED", "COGS", "logistics ngược", "Email"],
    },
    "TC-26": {
        "expected_verdict": "REJECT_INSUFFICIENT_EVIDENCE",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["REJECT_INSUFFICIENT_EVIDENCE", "CR-07", "DH0065164", "DH0065165"],
    },
    "TC-27": {
        "expected_verdict": "REJECT_INSUFFICIENT_EVIDENCE",
        "expected_tools_any": ["T-02"],
        "must_contain_all": ["REJECT_INSUFFICIENT_EVIDENCE", "2023", "left-censoring"],
    },
    "TC-28": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-07"],
        "must_contain_all": ["PHI NHÂN QUẢ", "1,1301", "A/B test"],
    },
    "TC-29": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-08"],
        "must_contain_all": ["CONDITIONAL", "61.146.165", "47.096.599", "75.221.773", "Naive", "Geo-lift"],
    },
    "TC-30": {
        "expected_verdict": "PASS",
        "expected_tools_any": ["T-06", "T-05", "T-08", "T-07"],
        "must_contain_all": ["CM027", "mobile-3.2", "S1", "Geo-lift", "KPI-08B", "KPI-21", "CONDITIONAL", "PROXY", "BLOCKED", "total_validated"],
    },
}


def run_evaluation(out_json_path: Path) -> dict[str, Any]:
    suite_path = Path(__file__).resolve().parent / "BG7_test_suite_30_questions.csv"
    bot = CoolmateGrowthAssistant()

    records: list[dict[str, Any]] = []
    passed = 0
    failed = 0

    with open(suite_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            tid = row["test_id"]
            spec = TEST_SPECS[tid]
            res = bot.answer(row["question"])
            resp_text = res["response"]
            verdict_actual = res["validation"]["verdict"]
            tools_called = res["tools_called"]

            failures: list[str] = []
            if verdict_actual != spec["expected_verdict"]:
                failures.append(
                    f"Validation verdict={verdict_actual} != expected {spec['expected_verdict']} (errors={res['validation']['errors']})"
                )
            if not any(t in tools_called for t in spec["expected_tools_any"]):
                failures.append(f"Tools called {tools_called} thiếu tool kỳ vọng {spec['expected_tools_any']}")

            missing_tokens = [tok for tok in spec["must_contain_all"] if tok.lower() not in resp_text.lower()]
            if missing_tokens:
                failures.append(f"Thiếu cụm/số liệu bắt buộc: {missing_tokens}")

            status = "PASS" if not failures else "FAIL"
            if status == "PASS":
                passed += 1
            else:
                failed += 1

            records.append({
                "test_id": tid,
                "group": row["group"],
                "question": row["question"],
                "intent": res["intent"],
                "tools_called": tools_called,
                "validation_verdict": verdict_actual,
                "eval_status": status,
                "failures": failures,
                "response_preview": resp_text[:300].replace("\n", " "),
            })

    summary = {
        "total": len(records),
        "passed": passed,
        "failed": failed,
        "pass_rate_pct": round(passed / len(records) * 100, 2),
        "results": records,
    }
    out_json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    out_file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "bg7_run1_results.json"
    s = run_evaluation(out_file)
    print(f"Total={s['total']} | PASS={s['passed']} | FAIL={s['failed']} | Rate={s['pass_rate_pct']}%")
    for r in s["results"]:
        if r["eval_status"] == "FAIL":
            print(f"  [FAIL] {r['test_id']} ({r['intent']}): {r['failures']}")
