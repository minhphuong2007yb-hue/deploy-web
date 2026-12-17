import hashlib
import json
from pathlib import Path

BASE = Path(r"C:\Users\cong chua sofia\Downloads\COOLMATE")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    snap_path = BASE / "reports" / "aud07_baseline_hashes_snapshot.json"
    snap = json.loads(snap_path.read_text(encoding="utf-8"))

    vh_a = (BASE / "A_Planning" / "VERSION_HISTORY.md").read_text(encoding="utf-8")
    vh_b = (BASE / "deliverables" / "B_Data_Discovery" / "VERSION_HISTORY.md").read_text(encoding="utf-8")
    manifest = (BASE / "DELIVERY_MANIFEST.md").read_text(encoding="utf-8")

    match_disk = 0
    match_vh = 0
    total = 0

    for grp, items in snap["groups"].items():
        target_vh = vh_a if grp == "BG1_v1_1_2" else vh_b
        for it in items:
            total += 1
            p = BASE / it["path"]
            cur_sha = sha256_file(p)
            if cur_sha == it["sha256"]:
                match_disk += 1
            if cur_sha in target_vh:
                match_vh += 1

    d_dir = BASE / "D_Advanced_Analytics"
    d_files = [
        str(p.relative_to(BASE))
        for p in d_dir.rglob("*")
        if p.is_file() and p.name.upper() != "README.MD"
    ]

    checks = {
        "sha256_before_after_disk_41_41": (match_disk == 41 and total == 41),
        "sha256_registered_in_version_history_41_41": (match_vh == 41),
        "manifest_aud07_closed": ("AUD-07 = CLOSED" in manifest),
        "manifest_bg32_conditionally_closed": ("CONDITIONALLY_CLOSED" in manifest),
        "manifest_bg4_locked": ("NOT_STARTED" in manifest and "LOCKED" in manifest),
        "bg4_no_analytics_executed": (len(d_files) == 0),
        "confirmation_report_exists": (BASE / "reports" / "AUD07_HITL_CLOSURE_CONFIRMATION_REPORT.md").exists(),
    }

    for k, v in checks.items():
        print(f"  - {k}: {'PASS' if v else 'FAIL'}")

    all_pass = all(checks.values())
    print(f"\nAUD-07 CLOSURE VERIFICATION: {'PASS' if all_pass else 'FAIL'} "
          f"(disk={match_disk}/{total}, vh_reg={match_vh}/{total}, bg4_files={len(d_files)})")
    if not all_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
