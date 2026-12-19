"""Connect one Android emulator Vero client and record end-to-end evidence."""
from __future__ import annotations

import argparse
import io
import json
import re
import statistics
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


def run(*args: str, timeout: int = 30, binary: bool = False):
    proc = subprocess.run(args, capture_output=True, timeout=timeout,
                          text=not binary, encoding="utf-8" if not binary else None,
                          errors="replace" if not binary else None, check=False)
    if proc.returncode:
        detail = proc.stderr if not binary else proc.stderr.decode(errors="replace")
        raise RuntimeError(f"{' '.join(args)} failed: {detail}")
    return proc.stdout


def adb(serial: str, *args: str, timeout: int = 30, binary: bool = False):
    return run("adb", "-s", serial, *args, timeout=timeout, binary=binary)


def app_pid(serial: str, package: str) -> str:
    # Android's pidof exits 1 when the process has gone away. That is a
    # screening result, not an ADB transport failure.
    proc = subprocess.run(("adb", "-s", serial, "shell", "pidof", package),
                          capture_output=True, text=True, timeout=30, check=False)
    return proc.stdout.strip()


def save_server_logs(serial: str, out: Path) -> None:
    crash_log = adb(serial, "logcat", "-d", "-b", "crash", "-t", "300", timeout=40)
    (out / "server-crash-logcat.txt").write_text(crash_log, encoding="utf-8")
    server_log = adb(serial, "logcat", "-d", "-t", "1200", timeout=40)
    (out / "server-logcat.txt").write_text(server_log, encoding="utf-8")


def nodes(serial: str):
    adb(serial, "shell", "uiautomator", "dump", "/sdcard/vero-ae-ui.xml", timeout=40)
    xml = adb(serial, "exec-out", "cat", "/sdcard/vero-ae-ui.xml")
    return list(ET.fromstring(xml).iter("node")), xml


def tap_node(serial: str, node) -> None:
    bounds = node.attrib["bounds"]
    left, top, right, bottom = map(int, re.findall(r"\d+", bounds))
    adb(serial, "shell", "input", "tap", str((left + right) // 2), str((top + bottom) // 2))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", default="emulator-5556")
    parser.add_argument("--server", default="127.0.0.1:26555")
    parser.add_argument("--server-app", default="com.example.prismcad")
    parser.add_argument("--server-launcher", default=".MainActivity")
    parser.add_argument("--address", default="10.0.2.2:28890")
    parser.add_argument("--startup-taps", default="", help="Semicolon-separated x,y surface percentages after connection")
    parser.add_argument("--rotate-client", action="store_true",
                        help="Use the client rotation toggle for a landscape server app")
    parser.add_argument("--startup-delay-seconds", type=int, default=0,
                        help="Wait after the first nonblack frame before startup taps")
    parser.add_argument("--post-render-delay-seconds", type=int, default=0,
                        help="Wait past splash screens before checking gestures")
    parser.add_argument("--gesture", choices=("swipe", "tap", "none"), default="swipe")
    parser.add_argument("--gesture-settle-seconds", type=int, default=2)
    parser.add_argument("--render-timeout", type=int, default=120)
    parser.add_argument("--sample-seconds", type=int, default=10)
    parser.add_argument("--output", type=Path, default=Path("runs") / datetime.now().strftime("%Y%m%d-%H%M%S"))
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)

    assert adb(args.server, "shell", "getprop", "sys.boot_completed").strip() == "1", "Server Android not booted"
    assert adb(args.server, "shell", "getprop", "cloud.app").strip() == args.server_app, "Application not injected"
    assert adb(args.client, "shell", "getprop", "sys.boot_completed").strip() == "1", "Client emulator not booted"

    adb(args.client, "shell", "am", "force-stop", "com.cloud.client_app")
    adb(args.server, "logcat", "-c")
    # An existing server-side app process can keep stale GPU channels after
    # client disconnect. Start each smoke run with a clean app process.
    adb(args.server, "shell", "am", "force-stop", args.server_app)
    adb(args.server, "shell", "am", "start", "-n", f"{args.server_app}/{args.server_launcher}")
    for _ in range(20):
        if app_pid(args.server, args.server_app):
            break
        time.sleep(1)
    else:
        save_server_logs(args.server, out)
        raise RuntimeError("Server app did not start")
    adb(args.client, "logcat", "-c")
    adb(args.client, "shell", "am", "start", "-n", "com.cloud.client_app/.MainActivity")
    time.sleep(2)
    ui, _ = nodes(args.client)
    edits = [n for n in ui if n.attrib.get("class") == "android.widget.EditText"]
    assert len(edits) == 1, f"Expected one address field, found {len(edits)}"
    tap_node(args.client, edits[0])
    adb(args.client, "shell", "input", "keyevent", "123")  # MOVE_END
    adb(args.client, "shell", "input", "keyevent", *(["67"] * 40), timeout=60)
    adb(args.client, "shell", "input", "text", args.address)
    adb(args.client, "shell", "input", "keyevent", "4")  # BACK hides keyboard
    time.sleep(2)
    ui, xml = nodes(args.client)
    buttons = [n for n in ui if n.attrib.get("text", "").lower() == "connect"]
    assert len(buttons) == 1, "Connect button not visible"
    tap_node(args.client, buttons[0])

    connected = False
    for _ in range(15):
        time.sleep(1)
        ui, xml = nodes(args.client)
        if any(n.attrib.get("text", "").lower() == "disconnect" for n in ui):
            connected = True
            break
    rotation_nodes = [n for n in ui if n.attrib.get("resource-id", "").endswith("switch_rotation")]
    if len(rotation_nodes) == 1 and (rotation_nodes[0].attrib.get("checked") == "true") != args.rotate_client:
        tap_node(args.client, rotation_nodes[0])
        time.sleep(2)
        ui, xml = nodes(args.client)
    (out / "client-ui.xml").write_text(xml, encoding="utf-8")
    surface_nodes = [n for n in ui if n.attrib.get("resource-id", "").endswith("surface_view_cloud")]
    assert len(surface_nodes) == 1, "Client render surface missing"
    left, top, right, bottom = map(int, re.findall(r"\d+", surface_nodes[0].attrib["bounds"]))
    from PIL import Image, ImageChops, ImageStat
    image_has_content = False
    stddev = None
    png = b""
    started = time.monotonic()
    while time.monotonic() - started < args.render_timeout:
        png = adb(args.client, "exec-out", "screencap", "-p", binary=True, timeout=40)
        im = Image.open(io.BytesIO(png)).convert("RGB")
        # Restrict the check to the rendered SurfaceView. The app's purple
        # status/header bars must never turn a black surface into a pass.
        crop = im.crop((left + (right-left)//8, top + (bottom-top)//8,
                        right - (right-left)//8, bottom - (bottom-top)//8))
        stddev = ImageStat.Stat(crop).stddev
        image_has_content = max(stddev) > 10
        if image_has_content:
            break
        time.sleep(3)
    (out / "client-screen.png").write_bytes(png)
    if image_has_content and args.post_render_delay_seconds:
        time.sleep(args.post_render_delay_seconds)
        png = adb(args.client, "exec-out", "screencap", "-p", binary=True, timeout=40)
        (out / "client-ready.png").write_bytes(png)
        im = Image.open(io.BytesIO(png)).convert("RGB")
        crop = im.crop((left + (right-left)//8, top + (bottom-top)//8,
                        right - (right-left)//8, bottom - (bottom-top)//8))
        stddev = ImageStat.Stat(crop).stddev
        image_has_content = max(stddev) > 10
    if image_has_content and args.startup_taps:
        time.sleep(args.startup_delay_seconds)
        for pair in args.startup_taps.split(";"):
            x_percent, y_percent = (int(value) for value in pair.split(","))
            if not (0 <= x_percent <= 100 and 0 <= y_percent <= 100):
                raise ValueError(f"Invalid startup tap: {pair}")
            adb(args.client, "shell", "input", "tap",
                str(left + (right-left) * x_percent // 100),
                str(top + (bottom-top) * y_percent // 100))
            time.sleep(2)
        time.sleep(3)
        png = adb(args.client, "exec-out", "screencap", "-p", binary=True, timeout=40)
        (out / "client-gameplay.png").write_bytes(png)
        im = Image.open(io.BytesIO(png)).convert("RGB")
    gesture_changed_frame = False
    gesture_mean_rgb_change = None
    gesture_after_rgb_stddev = None
    if image_has_content and args.gesture != "none":
        width, height = right - left, bottom - top
        swipe_y = top + height // 2
        if args.gesture == "swipe":
            adb(args.client, "shell", "input", "swipe",
                str(left + width * 35 // 100), str(swipe_y),
                str(left + width * 65 // 100), str(swipe_y), "1000")
        else:
            adb(args.client, "shell", "input", "tap",
                str(left + width // 2), str(swipe_y))
        time.sleep(args.gesture_settle_seconds)
        after_png = adb(args.client, "exec-out", "screencap", "-p", binary=True, timeout=40)
        (out / "client-after-gesture.png").write_bytes(after_png)
        after = Image.open(io.BytesIO(after_png)).convert("RGB")
        center = (left + width // 4, top + height // 4,
                  right - width // 4, bottom - height // 4)
        diff = ImageChops.difference(im.crop(center), after.crop(center))
        gesture_mean_rgb_change = ImageStat.Stat(diff).mean
        after_crop = after.crop((left + width//8, top + height//8,
                                 right - width//8, bottom - height//8))
        gesture_after_rgb_stddev = ImageStat.Stat(after_crop).stddev
        # A transient black frame can differ greatly from a valid scene.
        gesture_changed_frame = (max(gesture_mean_rgb_change) > 2 and
                                 max(gesture_after_rgb_stddev) > 10)
    input_logcat = adb(args.client, "logcat", "-d", "-s", "InputServiceProxy:E", "*:S", timeout=40)
    (out / "client-input-logcat.txt").write_text(input_logcat, encoding="utf-8")
    input_events_sent = len(re.findall(r"Write input event action:", input_logcat))
    adb(args.client, "logcat", "-c")
    time.sleep(args.sample_seconds)
    logcat = adb(args.client, "logcat", "-d", "-s", "EglGPU:E", "MainRenderer:E", "*:S", timeout=40)
    (out / "client-logcat.txt").write_text(logcat, encoding="utf-8")
    fps = [float(x) for x in re.findall(r"FPS: ([0-9]+(?:\.[0-9]+)?)", logcat)]
    interval_avg = [float(x) for x in re.findall(r"Frame intervals\(ms\) - Avg: ([0-9]+(?:\.[0-9]+)?)", logcat)]
    tcp = adb(args.server, "shell", "cat", "/proc/net/tcp")
    tcp6 = adb(args.server, "shell", "cat", "/proc/net/tcp6")
    (out / "server-sockets.txt").write_text(tcp + "\n" + tcp6, encoding="utf-8")
    established_ports = set()
    for row in (tcp + "\n" + tcp6).splitlines():
        fields = row.split()
        if len(fields) >= 4 and fields[3] == "01":
            try:
                established_ports.add(int(fields[1].rsplit(":", 1)[1], 16))
            except (ValueError, IndexError):
                pass
    both_ports_connected = {8880, 8890}.issubset(established_ports)
    server_app_alive = bool(app_pid(args.server, args.server_app))
    save_server_logs(args.server, out)

    result = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "server_serial": args.server,
        "client_serial": args.client,
        "client_address": args.address,
        "client_rotated_for_landscape": args.rotate_client,
        "server_app": args.server_app,
        "server_launcher": args.server_launcher,
        "startup_taps": args.startup_taps,
        "startup_delay_seconds": args.startup_delay_seconds,
        "post_render_delay_seconds": args.post_render_delay_seconds,
        "gesture": args.gesture,
        "gesture_settle_seconds": args.gesture_settle_seconds,
        "client_button_disconnect": connected,
        "render_fps_samples": fps[-10:],
        "median_render_counter_fps": statistics.median(fps) if fps else None,
        "client_swap_fps_capped_120": min(120.0, statistics.median(fps)) if fps else None,
        "median_reported_frame_interval_ms": statistics.median(interval_avg) if interval_avg else None,
        "sample_seconds": args.sample_seconds,
        "surface_rgb_stddev": stddev,
        "surface_has_visible_content": image_has_content,
        "input_gesture_changed_frame": gesture_changed_frame,
        "client_input_events_sent": input_events_sent,
        "gesture_mean_rgb_change": gesture_mean_rgb_change,
        "gesture_after_rgb_stddev": gesture_after_rgb_stddev,
        "render_wait_seconds": round(time.monotonic() - started, 2),
        "server_command_and_input_connected": both_ports_connected,
        "server_app_alive": server_app_alive,
        "passed": bool(connected and fps and image_has_content and gesture_changed_frame and both_ports_connected and server_app_alive),
        "note": "EglGPU counts intercepted remote-app eglSwapBuffers completions per elapsed second; report capped at 120 FPS.",
    }
    (out / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
