#!/usr/bin/env python3
import argparse
import concurrent.futures
import csv
import random
import re
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple
import xml.etree.ElementTree as ET


@dataclass
class RunResult:
    serial: str
    ok: bool
    message: str
    fps_total_frames: Optional[int] = None
    fps_janky_frames: Optional[int] = None


print_lock = threading.Lock()


def log(msg: str) -> None:
    with print_lock:
        print(msg, flush=True)


def run_cmd(cmd: List[str], timeout: int = 20) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def adb(serial: str, args: List[str], timeout: int = 20, check: bool = True) -> str:
    cmd = ["adb", "-s", serial] + args
    code, out, err = run_cmd(cmd, timeout=timeout)
    if check and code != 0:
        raise RuntimeError(f"ADB failed: {' '.join(cmd)}\n{err.strip()}")
    return out.strip()


def connected_devices() -> List[str]:
    code, out, err = run_cmd(["adb", "devices"], timeout=10)
    if code != 0:
        raise RuntimeError(f"adb devices failed: {err.strip()}")
    serials = []
    for line in out.splitlines()[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            serials.append(parts[0])
    return serials


def load_serials(path: Optional[str]) -> List[str]:
    if not path:
        return connected_devices()
    serials = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            serials.append(s)
    return serials


def start_app(serial: str, package: str, activity: str, launch_wait: float) -> None:
    adb(serial, ["wait-for-device"], timeout=30)
    adb(serial, ["shell", "input", "keyevent", "224"], timeout=5, check=False)  # WAKEUP
    adb(serial, ["shell", "wm", "dismiss-keyguard"], timeout=5, check=False)
    adb(serial, ["shell", "am", "start", "-n", f"{package}/{activity}"], timeout=20)
    time.sleep(launch_wait)


def escape_input_text(text: str) -> str:
    # Escape special characters for `adb shell input text`.
    special = r"([\\\"'()<>|;&*~`$!?#\[\]{}])"
    return re.sub(special, r"\\\1", text).replace(" ", "%s")


def dump_ui_xml(serial: str) -> str:
    adb(serial, ["shell", "uiautomator", "dump", "/sdcard/uidump.xml"], timeout=20, check=False)
    xml_text = adb(serial, ["shell", "cat", "/sdcard/uidump.xml"], timeout=20)
    if not xml_text.strip().startswith("<?xml"):
        raise RuntimeError("uiautomator dump failed or empty")
    return xml_text


def bounds_center(bounds: str) -> Tuple[int, int]:
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
    if not m:
        raise ValueError(f"invalid bounds: {bounds}")
    x1, y1, x2, y2 = map(int, m.groups())
    return (x1 + x2) // 2, (y1 + y2) // 2


def find_center_by_res_id(xml_text: str, res_id: str) -> Optional[Tuple[int, int]]:
    root = ET.fromstring(xml_text)
    for node in root.iter("node"):
        if node.attrib.get("resource-id") == res_id:
            b = node.attrib.get("bounds", "")
            return bounds_center(b)
    return None


def screen_size(serial: str) -> Tuple[int, int]:
    out = adb(serial, ["shell", "wm", "size"], timeout=10)
    m = re.search(r"(\d+)x(\d+)", out)
    if not m:
        return 1080, 1920
    return int(m.group(1)), int(m.group(2))


def tap(serial: str, x: int, y: int) -> None:
    adb(serial, ["shell", "input", "tap", str(x), str(y)], timeout=8)


def clear_input(serial: str, max_del: int = 64) -> None:
    adb(serial, ["shell", "input", "keyevent", "123"], timeout=5, check=False)  # MOVE_END
    for _ in range(max_del):
        adb(serial, ["shell", "input", "keyevent", "67"], timeout=5, check=False)  # DEL


def input_ip_and_connect(
    serial: str,
    package: str,
    ip_field_id: str,
    connect_btn_id: str,
    ip_port: str,
    post_tap_wait: float,
) -> None:
    xml_text = dump_ui_xml(serial)
    field_center = find_center_by_res_id(xml_text, ip_field_id)
    btn_center = find_center_by_res_id(xml_text, connect_btn_id)

    width, height = screen_size(serial)
    if field_center is None:
        field_center = (int(width * 0.35), int(height * 0.86))
    if btn_center is None:
        btn_center = (int(width * 0.82), int(height * 0.86))

    tap(serial, field_center[0], field_center[1])
    time.sleep(0.15)
    clear_input(serial)
    text = escape_input_text(ip_port)
    adb(serial, ["shell", "input", "text", text], timeout=10)
    time.sleep(0.1)
    tap(serial, btn_center[0], btn_center[1])
    time.sleep(post_tap_wait)


def random_events(serial: str, duration_sec: int, min_delay_ms: int, max_delay_ms: int) -> int:
    width, height = screen_size(serial)
    end_ts = time.time() + duration_sec
    count = 0
    while time.time() < end_ts:
        if random.random() < 0.6:
            x = random.randint(int(width * 0.1), int(width * 0.9))
            y = random.randint(int(height * 0.15), int(height * 0.9))
            adb(serial, ["shell", "input", "tap", str(x), str(y)], timeout=8, check=False)
        else:
            x1 = random.randint(int(width * 0.2), int(width * 0.8))
            x2 = random.randint(int(width * 0.2), int(width * 0.8))
            y = random.randint(int(height * 0.3), int(height * 0.85))
            dur = random.randint(120, 450)
            adb(
                serial,
                ["shell", "input", "swipe", str(x1), str(y), str(x2), str(y), str(dur)],
                timeout=8,
                check=False,
            )
        count += 1
        time.sleep(random.uniform(min_delay_ms, max_delay_ms) / 1000.0)
    return count


def parse_gfxinfo_summary(text: str) -> Tuple[Optional[int], Optional[int]]:
    total_frames = None
    janky_frames = None
    m1 = re.search(r"Total frames rendered:\s*(\d+)", text)
    if m1:
        total_frames = int(m1.group(1))
    m2 = re.search(r"Janky frames:\s*(\d+)", text)
    if m2:
        janky_frames = int(m2.group(1))
    return total_frames, janky_frames


def collect_fps(serial: str, package: str) -> Tuple[Optional[int], Optional[int]]:
    out = adb(serial, ["shell", "dumpsys", "gfxinfo", package], timeout=20, check=False)
    return parse_gfxinfo_summary(out)


def run_one(serial: str, args: argparse.Namespace) -> RunResult:
    try:
        start_app(serial, args.package, args.activity, args.launch_wait)
        input_ip_and_connect(
            serial,
            args.package,
            args.ip_field_id,
            args.connect_btn_id,
            args.ip,
            args.post_tap_wait,
        )

        if args.random_events_sec > 0:
            n = random_events(serial, args.random_events_sec, args.random_min_delay_ms, args.random_max_delay_ms)
            log(f"[{serial}] random events injected: {n}")

        total, janky = (None, None)
        if args.collect_fps:
            total, janky = collect_fps(serial, args.package)

        return RunResult(serial=serial, ok=True, message="ok", fps_total_frames=total, fps_janky_frames=janky)
    except Exception as e:
        return RunResult(serial=serial, ok=False, message=str(e))


def write_csv(results: List[RunResult], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["serial", "ok", "message", "fps_total_frames", "fps_janky_frames"])
        for r in results:
            w.writerow([r.serial, r.ok, r.message, r.fps_total_frames, r.fps_janky_frames])


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Batch ADB runner: launch app, input IP, click connect, optional random events/FPS")
    p.add_argument("--ip", required=True, help="IP:PORT text to input, e.g. SERVER_LAN_IP:28890")
    p.add_argument("--devices-file", default="", help="Text file with one adb serial per line")
    p.add_argument("--workers", type=int, default=1, help="Concurrent device workers (default: 1 for low overhead)")
    p.add_argument("--package", default="com.cloud.client_app")
    p.add_argument("--activity", default=".MainActivity")
    p.add_argument("--ip-field-id", default="com.cloud.client_app:id/ip_edit_text")
    p.add_argument("--connect-btn-id", default="com.cloud.client_app:id/button_connect")
    p.add_argument("--launch-wait", type=float, default=1.5)
    p.add_argument("--post-tap-wait", type=float, default=1.0)
    p.add_argument("--random-events-sec", type=int, default=0, help="If >0, inject random taps/swipes for N seconds")
    p.add_argument("--random-min-delay-ms", type=int, default=250)
    p.add_argument("--random-max-delay-ms", type=int, default=900)
    p.add_argument("--collect-fps", action="store_true", help="Collect gfxinfo summary once after operations")
    p.add_argument("--csv-out", default="adb_batch_results.csv")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    serials = load_serials(args.devices_file if args.devices_file else None)
    if not serials:
        print("No device serials found.")
        return 2

    log(f"Running on {len(serials)} devices with workers={args.workers}")
    results: List[RunResult] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = {ex.submit(run_one, s, args): s for s in serials}
        for fut in concurrent.futures.as_completed(futs):
            r = fut.result()
            results.append(r)
            status = "OK" if r.ok else "FAIL"
            log(f"[{r.serial}] {status} {r.message}")

    results.sort(key=lambda x: x.serial)
    write_csv(results, args.csv_out)
    ok_count = sum(1 for r in results if r.ok)
    log(f"Done: {ok_count}/{len(results)} succeeded. CSV: {args.csv_out}")
    return 0 if ok_count == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
