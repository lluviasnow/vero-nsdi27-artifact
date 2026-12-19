"""Run a server-rendered scrcpy video baseline and save new frame evidence."""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args: list[str], *, timeout: int = 120) -> str:
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout, text=True, encoding="utf-8", errors="replace")
    if proc.returncode:
        raise RuntimeError(f"{' '.join(args)} returned {proc.returncode}: {proc.stderr[-1200:]}")
    return proc.stdout.strip()


def adb(serial: str, *args: str, timeout: int = 120) -> str:
    return run(["adb", "-s", serial, *args], timeout=timeout)


def wsl(*args: str, timeout: int = 120) -> str:
    command = ["wsl", "-d", "Ubuntu", "-u", "root", "--", *args]
    # This Windows host sporadically returns 0xffffffff before launching the
    # distro; retry that launcher failure, but do not retry a Linux error.
    for attempt in range(3):
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout, text=True, encoding="utf-8", errors="replace")
        if proc.returncode == 0:
            return proc.stdout.strip()
        if proc.returncode not in (-1, 4294967295) or attempt == 2:
            raise RuntimeError(f"{' '.join(command)} returned {proc.returncode}: "
                               f"{proc.stdout[-400:]} {ascii(proc.stderr[-400:])}")
        time.sleep(1)
    raise AssertionError("unreachable")


def wsl_path(path: Path) -> str:
    full = path.resolve().as_posix()
    if not re.match(r"^[A-Za-z]:/", full):
        raise RuntimeError("Local mode expects a Windows drive path")
    return f"/mnt/{full[0].lower()}/{full[3:]}"


def boot(serial: str) -> None:
    run(["adb", "connect", serial], timeout=15)
    for _ in range(90):
        if adb(serial, "shell", "getprop", "sys.boot_completed", timeout=10) == "1":
            return
        time.sleep(2)
    raise RuntimeError(f"Android did not boot: {serial}")


def analyze(record: Path, ffprobe: str, ffmpeg: str, log: str) -> dict:
    meta = json.loads(run([ffprobe, "-v", "error", "-show_entries",
                           "format=duration,size:stream=codec_name,width,height,nb_frames",
                           "-of", "json", str(record)]))
    frames = json.loads(run([ffprobe, "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "frame=best_effort_timestamp_time,pkt_size",
                            "-of", "json", str(record)]))["frames"]
    timestamps = [float(f["best_effort_timestamp_time"]) for f in frames
                  if "best_effort_timestamp_time" in f]
    intervals = [1000 * (b - a) for a, b in zip(timestamps, timestamps[1:]) if b > a]
    decoded = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-i",
                              str(record), "-an", "-vf", "fps=1", "-f", "framemd5", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=120, check=True).stdout
    hashes = [line.rsplit(",", 1)[-1].strip() for line in decoded.splitlines()
              if line and not line.startswith("#")]
    fps_lines = [int(x) for x in re.findall(r"(?m)^INFO: (\d+) fps", log)]
    video = next(s for s in meta["streams"] if s.get("codec_name"))
    duration = float(meta["format"]["duration"])
    return {
        "codec": video["codec_name"], "width": video["width"], "height": video["height"],
        "recorded_frames": len(frames), "recorded_duration_s": duration,
        "recorded_avg_fps": round(len(frames) / duration, 3) if duration else 0,
        "frame_interval_p50_ms": round(statistics.median(intervals), 3) if intervals else None,
        "frame_interval_p99_ms": round(sorted(intervals)[min(len(intervals)-1, int(.99*len(intervals)))], 3) if intervals else None,
        "scrcpy_display_fps_samples": fps_lines,
        "recorded_video_bytes": record.stat().st_size,
        "recorded_avg_mbps": round(8 * record.stat().st_size / duration / 1e6, 3) if duration else 0,
        "decoded_frames_checked": len(hashes), "unique_decoded_frame_hashes": len(set(hashes)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["local", "external"], default="local")
    parser.add_argument("--server-serial", default="127.0.0.1:26556")
    parser.add_argument("--adb-server-port", type=int, default=5038,
                        help="Use a dedicated ADB server so parallel AE runs cannot reset this transport")
    parser.add_argument("--apk", type=Path, default=ROOT / "apps/prismcad-demo.apk")
    parser.add_argument("--package", default="com.example.prismcad")
    parser.add_argument("--activity", default=".MainActivity")
    parser.add_argument("--scene-mode", choices=["static", "rotate"], default="static", help="CAD scene mode")
    parser.add_argument("--angle-degrees", type=float, default=0)
    parser.add_argument("--codec", choices=["h264", "h265"], default="h264")
    parser.add_argument("--bitrate-mbps", type=float, help="Defaults to 90%% of network-mbps")
    parser.add_argument("--encoder", help="Explicit MediaCodec name from --list-encoders")
    parser.add_argument("--network-configured", action="store_true", help="Caller has applied and saved the declared network profile")
    parser.add_argument("--max-fps", type=int, default=120)
    parser.add_argument("--seconds", type=int, default=20)
    parser.add_argument("--network-mbps", type=int, default=100)
    parser.add_argument("--rtt-ms", type=int, default=32)
    parser.add_argument("--loss-percent", type=float, default=0)
    parser.add_argument("--scripted-motion", action="store_true",
                        help="Send a repeatable sequence of ADB swipes to exercise the scene")
    parser.add_argument("--scrcpy", default="")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--output", type=Path, default=ROOT / "runs" / f"video-{datetime.now():%Y%m%d-%H%M%S}")
    args = parser.parse_args()
    if args.bitrate_mbps is None:
        args.bitrate_mbps = .9 * args.network_mbps
    os.environ["ADB_SERVER_PORT"] = str(args.adb_server_port)
    if args.seconds < 5 or args.bitrate_mbps < 1 or args.max_fps < 1:
        parser.error("seconds >= 5, bitrate-mbps >= 1 and max-fps >= 1 are required")
    if not args.apk.is_file():
        parser.error(f"APK not found: {args.apk}")
    scrcpy = args.scrcpy or shutil.which("scrcpy") or str(ROOT / "runtime/tools/scrcpy-win64-v5.1/scrcpy.exe")
    if not Path(scrcpy).is_file() and not shutil.which(scrcpy):
        parser.error("Install official scrcpy and pass --scrcpy path; see docs/VIDEO_BASELINE.md")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "summary.json").exists():
        parser.error("Output already contains a result; choose a new directory")
    config = {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()}
    (out / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    serial = args.server_serial
    if args.mode == "local":
        if serial != "127.0.0.1:26556":
            parser.error("local mode uses isolated container ADB port 26556")
        common = ["VERO_CONTAINER_NAME=vero-video-ae", "VERO_DATA_DIR=/var/lib/vero-ae/video-baseline-data",
                  "VERO_ADB_PORT=26556", "VERO_COMMAND_PORT=28990", "VERO_INPUT_PORT=28980"]
        wsl("env", *common, "bash", wsl_path(ROOT / "scripts/wsl/start_server.sh"), timeout=90)
        wsl("bash", wsl_path(ROOT / "scripts/wsl/ensure_netem.sh"), timeout=120)
        profile = wsl("env", "VERO_CONTAINER_NAME=vero-video-ae", "bash",
                      wsl_path(ROOT / "scripts/wsl/tc_network.sh"), "apply",
                      str(args.network_mbps), str(args.rtt_ms), str(args.loss_percent), timeout=30)
        (out / "tc-status.txt").write_text(profile + "\n", encoding="utf-8")
    boot(serial)
    adb(serial, "install", "-t", "-r", str(args.apk), timeout=180)
    # Vero's cloud.app injection suppresses local display rendering. The video
    # baseline must render in the server Android compositor before encoding.
    adb(serial, "shell", "setprop", "cloud.app", "none")
    adb(serial, "shell", "am", "force-stop", args.package)
    launch = ["shell", "am", "start", "-n", f"{args.package}/{args.activity}"]
    if args.package == "com.example.prismcad":
        launch += ["--es", "scene_mode", args.scene_mode, "--ef", "angle_degrees", str(args.angle_degrees)]
    adb(serial, *launch)
    time.sleep(3)
    encoders = run([scrcpy, "-s", serial, "--no-audio", "--list-encoders"], timeout=30)
    (out / "encoders.txt").write_text(encoders + "\n", encoding="utf-8")
    if f"--video-codec={args.codec}" not in encoders:
        raise RuntimeError(f"{args.codec} encoder unavailable on server Android; inspect {out / 'encoders.txt'}")
    record = out / f"stream-{args.codec}-{args.bitrate_mbps}M.mp4"
    command = [scrcpy, "-s", serial, f"--video-codec={args.codec}",
               f"--video-bit-rate={int(args.bitrate_mbps * 1000000)}", f"--max-fps={args.max_fps}",
               "--no-audio", "--print-fps", f"--time-limit={args.seconds}",
               f"--record={record}"]
    if args.encoder:
        command.append(f"--video-encoder={args.encoder}")
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
    if args.scripted_motion:
        time.sleep(3)
        for i in range(max(1, args.seconds - 4)):
            if proc.poll() is not None:
                break
            try:
                adb(serial, "shell", "input", "swipe", str(300 + (i % 5) * 40), "1400",
                    str(750 - (i % 5) * 35), "1050", "180", timeout=8)
            except Exception:
                break
            time.sleep(.65)
    log, _ = proc.communicate(timeout=args.seconds + 20)
    (out / "scrcpy.log").write_text(log, encoding="utf-8")
    if proc.returncode or not record.is_file():
        raise RuntimeError(f"scrcpy failed ({proc.returncode}); inspect {out / 'scrcpy.log'}")
    measurements = analyze(record, args.ffprobe, args.ffmpeg, log)
    pts = json.loads(run([args.ffprobe, "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "frame=best_effort_timestamp_time,pkt_size",
                          "-of", "json", str(record)]))["frames"]
    with (out / "metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["frame", "stream_pts_s", "packet_bytes"])
        writer.writerows((i, x.get("best_effort_timestamp_time"), x.get("pkt_size")) for i, x in enumerate(pts))
    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(), "mode": args.mode,
        "server_serial": serial, "adb_server_port": args.adb_server_port,
        "apk": args.apk.name, "package": args.package,
        "requested_codec": args.codec, "requested_video_mbps": args.bitrate_mbps,
        "requested_max_fps": args.max_fps, "configured_network_mbps_each_direction": args.network_mbps if args.mode == "local" or args.network_configured else None,
        "configured_rtt_ms": args.rtt_ms if args.mode == "local" or args.network_configured else None,
        "configured_loss_percent_each_direction": args.loss_percent if args.mode == "local" or args.network_configured else None,
        "scripted_motion_via_adb": args.scripted_motion, "scrcpy_command": command,
        "measurements": measurements,
        "method_note": "scrcpy display FPS and recorded-stream frame timestamps. Scripted motion uses ADB swipes."
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(out), "measurements": measurements}, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"video baseline: {exc}", file=sys.stderr)
        sys.exit(1)
