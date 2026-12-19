#!/usr/bin/env python3
"""Summarize a screening directory without treating automated checks as gameplay."""

import argparse
import csv
import json
from pathlib import Path
import re


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()
    with (args.run_dir / "summary.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    print("slug\tstatus\tmedian_counter_fps\tvisible\tgesture\tapp_alive\tcrash")
    for row in rows:
        path = args.run_dir / row["slug"]
        verification = path / "verification.json"
        result = json.loads(verification.read_text(encoding="utf-8")) if verification.is_file() else {}
        crash_file = path / "server-crash-logcat.txt"
        crash = crash_file.read_text(encoding="utf-8", errors="replace") if crash_file.is_file() else ""
        abort = re.search(r"Abort message: (.+)", crash)
        print("\t".join(str(value) for value in (
            row["slug"], row["status"].split(":")[0], result.get("median_render_counter_fps"),
            result.get("surface_has_visible_content"), result.get("input_gesture_changed_frame"),
            result.get("server_app_alive"), abort.group(1)[:100] if abort else "")))


if __name__ == "__main__":
    main()
