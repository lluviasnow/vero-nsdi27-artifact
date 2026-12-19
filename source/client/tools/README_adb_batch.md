# ADB batch automation (low-overhead)

This folder contains a host-side script to automate:
1. Launch app
2. Input `IP:PORT`
3. Tap connect button
4. Optional random tap/swipe injection
5. Optional one-shot FPS-related summary via `dumpsys gfxinfo`

## Why this stack
- Uses only `adb shell input` + `uiautomator dump` on demand.
- No instrumentation test framework on devices.
- Default `--workers 1` keeps overhead low for FPS measurement.
- You can raise workers gradually if host and adb server can handle it.

## Prerequisites
- Python 3.9+
- `adb` in PATH
- Devices already visible in `adb devices` (USB or `adb connect` TCP)

## Prepare device list
Edit `devices.txt`, one serial per line.

## Basic run (sequential / low overhead)
```bash
python tools/adb_batch_runner.py \
  --devices-file tools/devices.txt \
  --ip SERVER_LAN_IP:28890 \
  --workers 1
```

## With random events injection
```bash
python tools/adb_batch_runner.py \
  --devices-file tools/devices.txt \
  --ip SERVER_LAN_IP:28890 \
  --workers 1 \
  --random-events-sec 8
```

## With one-shot gfxinfo collection
```bash
python tools/adb_batch_runner.py \
  --devices-file tools/devices.txt \
  --ip SERVER_LAN_IP:28890 \
  --workers 1 \
  --collect-fps
```

`dumpsys gfxinfo` describes the client Android UI. For remote-application swap
timing, use [measure.py](../../../scripts/measure.py) and the
[measurement definitions](../../../docs/EXPERIMENTS.md).

## Notes
- This project app identifiers default to:
  - package: `com.cloud.client_app`
  - activity: `.MainActivity`
  - ip field id: `com.cloud.client_app:id/ip_edit_text`
  - connect button id: `com.cloud.client_app:id/button_connect`
- If a device fails UI dump matching, script falls back to percentage-based tap coordinates.
- Result CSV defaults to `adb_batch_results.csv`.
