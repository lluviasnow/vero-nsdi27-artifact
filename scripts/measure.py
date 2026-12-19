"""Collect fresh Vero swap completions on any ADB-connected Android client.

Run after connecting the app and entering the intended scene. Python stdlib only.
The client instrumentation records remote-app swap completions.
Interface counters include all container traffic.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import re
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path


def command(argv, *, check=True, timeout=60, binary=False):
    p = subprocess.run(argv, capture_output=True, timeout=timeout,
                       text=not binary, encoding=None if binary else "utf-8",
                       errors=None if binary else "replace")
    if check and p.returncode:
        raise RuntimeError(f"{argv}: {p.stderr}")
    return p.stdout if binary else p.stdout.strip()


def adb(serial, *args, **kw):
    return command(["adb", "-s", serial, *args], **kw)


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def percentile(values, q):
    if not values:
        return None
    v = sorted(values)
    x = (len(v) - 1) * q
    lo = int(x)
    return v[lo] + (v[min(lo+1, len(v)-1)] - v[lo]) * (x-lo)


def parse_frames(log, token):
    active = False
    frames = []
    for line in log.splitlines():
        if f"BEGIN_{token}" in line:
            active = True
        if f"END_{token}" in line:
            break
        m = re.search(r"VERO_MEASURE surface=(\w+) completed_us=(\d+) ok=([01])", line)
        if active and m:
            frames.append({"surface": m[1], "completed_us": int(m[2]), "success": int(m[3])})
    return frames


def analyze(out):
    config = json.loads((out / "config.json").read_text(encoding="utf-8"))
    log = (out / "logs/client.log").read_text(encoding="utf-8", errors="replace")
    frames = parse_frames(log, config["token"])
    complete = f"BEGIN_{config['token']}" in log and f"END_{config['token']}" in log
    previous = {}
    with (out / "metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["surface", "completed_us", "success", "interval_ms"])
        writer.writeheader()
        for frame in frames:
            key = frame["surface"]
            frame["interval_ms"] = (frame["completed_us"] - previous[key])/1000 if key in previous and frame["success"] else None
            if frame["success"]:
                previous[key] = frame["completed_us"]
            writer.writerow(frame)
    groups = {}
    for key in sorted({f["surface"] for f in frames}):
        good = [f for f in frames if f["surface"] == key and f["success"]]
        intervals = [f["interval_ms"] for f in good if f["interval_ms"] is not None and f["interval_ms"] > 0]
        span = (good[-1]["completed_us"]-good[0]["completed_us"])/1e6 if len(good)>1 else 0
        groups[key] = {"successful_swaps": len(good), "observed_span_s": span,
                       "avg_swap_fps": (len(good)-1)/span if span else None,
                       "interval_p50_ms": percentile(intervals, .5),
                       "interval_p95_ms": percentile(intervals, .95),
                       "interval_p99_ms": percentile(intervals, .99),
                       "failed_swaps": sum(1 for f in frames if f["surface"] == key and not f["success"])}
    net = config.get("interface_measurement", {})
    network = {}
    for direction in ("rx", "tx"):
        before, after = net.get("before", {}).get(direction), net.get("after", {}).get(direction)
        duration = net.get("elapsed_s", 0)
        delta = after-before if before is not None and after is not None and after>=before else None
        network[direction + "_bytes"] = delta
        network[direction + "_mbps"] = delta*8/duration/1e6 if delta is not None and duration else None
    n = sum(g["successful_swaps"] for g in groups.values())
    network["tx_bytes_per_frame"] = None
    network["bytes_per_frame_unavailable_reason"] = "Server-interface counters and client frame timestamps use separate sampling windows."
    summary = {"schema": "vero.measure.v1", "status": ("measured" if n>1 else "no_frame_samples") if complete else "incomplete_log",
               "metric": "remote_app_client_swap_completion", "surfaces": groups,
               "configured_network": config.get("configured_network"), "network": network,
               "measured_rtt_ms": config.get("ping", {}).get("avg_ms"),
               "measured_ping_loss_percent": config.get("ping", {}).get("loss_percent"),
               "scene": config["scene"], "scene_validation": "manual_review_required",
               "network_scope": "all server Android eth0 traffic; includes control/ADB overhead; counters bracket collection",
               "display_fps": None, "motion_to_photon_ms": None}
    save(out / "summary.json", summary)
    return summary


DEVICE_PROPERTIES = (
    "ro.product.manufacturer", "ro.product.model", "ro.product.cpu.abilist",
    "ro.build.version.release", "ro.build.version.sdk", "ro.hardware",
    "ro.hardware.egl", "ro.opengles.version",
)


def device_info(serial):
    surface = adb(serial, "shell", "dumpsys", "SurfaceFlinger", check=False)
    refresh = adb(serial, "shell", "settings", "get", "system", "peak_refresh_rate", check=False)
    return {"properties": {key: adb(serial, "shell", "getprop", key, check=False)
                           for key in DEVICE_PROPERTIES},
            "display": adb(serial, "shell", "wm", "size"),
            "peak_refresh_rate_setting_hz": refresh,
            "kernel": adb(serial, "shell", "uname", "-r"),
            "renderer": [line.strip() for line in surface.splitlines() if line.startswith(("GLES:", "EGL implementation"))]}


def counters(serial):
    values = {}
    for d in ("rx", "tx"):
        text = adb(serial, "shell", "cat", f"/sys/class/net/eth0/statistics/{d}_bytes", check=False)
        values[d] = int(text) if text.isdecimal() else None
    return values


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--client", required=True)
    p.add_argument("--server", default="127.0.0.1:26555")
    p.add_argument("--package", default="com.example.prismcad")
    p.add_argument("--scene", required=True, help="Describe the actual foreground scene")
    p.add_argument("--seconds", type=int, default=30)
    p.add_argument("--mbps", type=int)
    p.add_argument("--rtt-ms", type=int)
    p.add_argument("--loss-percent", type=float)
    p.add_argument("--ping-host", help="Server LAN IP as reachable from Android; sampled before measurement")
    p.add_argument("--output", type=Path, default=Path("runs") / f"measure-{datetime.now():%Y%m%d-%H%M%S}")
    a = p.parse_args()
    if not 3 <= a.seconds <= 3600:
        p.error("--seconds must be 3..3600")
    if a.ping_host and not re.fullmatch(r"[\w.:-]+", a.ping_host):
        p.error("invalid ping host")
    out = a.output
    out.mkdir(parents=True, exist_ok=False)
    (out / "logs").mkdir()
    for serial in (a.client, a.server):
        if adb(serial, "shell", "getprop", "sys.boot_completed") != "1":
            raise RuntimeError(f"Android not ready: {serial}")
    if not adb(a.server, "shell", "pidof", a.package, check=False):
        raise RuntimeError("Workload is not running; connect and enter the scene first")
    if adb(a.server, "shell", "getprop", "cloud.app") != a.package:
        raise RuntimeError("Workload is not selected for Vero forwarding")
    config = {"schema": "vero.measure.v1", "utc": datetime.now(timezone.utc).isoformat(),
              "token": uuid.uuid4().hex, "scene": a.scene, "package": a.package,
              "seconds_requested": a.seconds,
              "host": {"system": platform.system(), "release": platform.release(),
                       "architecture": platform.machine()},
              "client": device_info(a.client), "server": device_info(a.server),
              "configured_network": {"mbps_each_direction": a.mbps, "added_rtt_ms": a.rtt_ms,
                                     "loss_percent_each_direction": a.loss_percent},
              "configured_network_source": "caller declaration; confirm against tc-status.txt"}
    if a.ping_host:
        ping = adb(a.client, "shell", "ping", "-c", "10", "-W", "2", a.ping_host, check=False)
        (out / "logs/ping.txt").write_text(ping, encoding="utf-8")
        avg = re.search(r"=\s*[\d.]+/([\d.]+)/", ping)
        loss = re.search(r"([\d.]+)% packet loss", ping)
        config["ping"] = {"target": a.ping_host, "avg_ms": float(avg[1]) if avg else None,
                          "loss_percent": float(loss[1]) if loss else None}
    (out / "scene-before.png").write_bytes(adb(a.client, "exec-out", "screencap", "-p", binary=True))
    old = adb(a.client, "shell", "getprop", "debug.vero.measure")
    config["interface_measurement"] = {"before": counters(a.server)}
    started = time.monotonic()
    save(out / "config.json", config)
    with (out / "logs/client.log").open("wb") as f, (out / "logs/adb-stderr.log").open("wb") as err:
        logger = subprocess.Popen(["adb", "-s", a.client, "logcat", "-T", "1", "-v", "threadtime",
                                   "-s", "EglGPU:E", "VeroMeasure:E", "*:S"], stdout=f, stderr=err)
        try:
            time.sleep(.5)
            adb(a.client, "shell", "setprop", "debug.vero.measure", "1")
            adb(a.client, "shell", "log", "-p", "e", "-t", "VeroMeasure", "BEGIN_"+config["token"])
            time.sleep(a.seconds)
            adb(a.client, "shell", "log", "-p", "e", "-t", "VeroMeasure", "END_"+config["token"])
            time.sleep(.3)
        finally:
            adb(a.client, "shell", "setprop", "debug.vero.measure", old or "0", check=False)
            logger.terminate()
            logger.wait(timeout=10)
    config["interface_measurement"]["after"] = counters(a.server)
    config["interface_measurement"]["elapsed_s"] = time.monotonic()-started
    config["client_apk_sha256"] = hashlib.sha256(Path("client/vero-client-debug.apk").read_bytes()).hexdigest() if Path("client/vero-client-debug.apk").is_file() else None
    config["client_apk_hash_scope"] = "local client APK file"
    save(out / "config.json", config)
    (out / "scene-after.png").write_bytes(adb(a.client, "exec-out", "screencap", "-p", binary=True))
    result = analyze(out)
    print(json.dumps({"output": str(out), **result}, indent=2))
    return 0 if result["status"] == "measured" else 2


if __name__ == "__main__":
    raise SystemExit(main())
