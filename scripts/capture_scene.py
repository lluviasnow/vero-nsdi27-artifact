"""Capture an already visible Vero client scene and its remote-app frame timing.

Use after entering the desired scene through the client. Scene classification
remains a manual step; this script only records timing and transport evidence.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


def adb(serial: str, *args: str, binary: bool = False) -> bytes | str:
    result = subprocess.run(("adb", "-s", serial, *args), capture_output=True,
                            text=not binary, check=True, timeout=90)
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", default="127.0.0.1:5555")
    parser.add_argument("--server", default="127.0.0.1:26555")
    parser.add_argument("--package", required=True)
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 3600:
        parser.error("--seconds must be between 1 and 3600")
    args.output.mkdir(parents=True, exist_ok=True)

    before = adb(args.client, "exec-out", "screencap", "-p", binary=True)
    (args.output / "scene-before.png").write_bytes(before)
    adb(args.client, "logcat", "-c")
    log_path = args.output / "client-frame-logcat.txt"
    with log_path.open("wb") as stream:
        logger = subprocess.Popen(("adb", "-s", args.client, "logcat", "-v", "threadtime",
                                   "-s", "EglGPU:E", "*:S"), stdout=stream,
                                  stderr=subprocess.PIPE)
        try:
            started = time.monotonic()
            time.sleep(args.seconds)
            elapsed = time.monotonic() - started
        finally:
            logger.terminate()
            logger.wait(timeout=15)
    after = adb(args.client, "exec-out", "screencap", "-p", binary=True)
    (args.output / "scene-after.png").write_bytes(after)
    log = log_path.read_text(encoding="utf-8", errors="replace")
    fps = [float(x) for x in re.findall(r"Surface [^\n]* FPS: ([0-9]+(?:\.[0-9]+)?)", log)]
    intervals = [float(x) for x in re.findall(r"Frame intervals\(ms\) - Avg: ([0-9]+(?:\.[0-9]+)?)", log)]
    sockets = adb(args.server, "shell", "cat", "/proc/net/tcp") + "\n" + adb(args.server, "shell", "cat", "/proc/net/tcp6")
    (args.output / "server-sockets.txt").write_text(sockets, encoding="utf-8")
    established = set()
    for line in sockets.splitlines():
        fields = line.split()
        if len(fields) >= 4 and fields[3] == "01":
            try:
                established.add(int(fields[1].rsplit(":", 1)[1], 16))
            except ValueError:
                pass
    pid = subprocess.run(("adb", "-s", args.server, "shell", "pidof", args.package),
                         capture_output=True, text=True, timeout=30).stdout.strip()
    result = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "package": args.package,
        "sample_seconds_requested": args.seconds,
        "sample_seconds_elapsed": round(elapsed, 3),
        "remote_app_swap_fps_samples": fps,
        "remote_app_swap_fps_median_capped_120": min(120, statistics.median(fps)) if fps else None,
        "remote_app_frame_interval_ms_median": statistics.median(intervals) if intervals else None,
        "server_command_and_input_connected": {8880, 8890}.issubset(established),
        "server_app_alive": bool(pid),
        "scene_classification": "manual_review_required",
    }
    (args.output / "scene-timing.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
