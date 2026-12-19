# Collect and analyze your own measurements

Run Vero under a chosen workload and network condition, then collect frame
timing and traffic. Each experiment saves its configuration, raw records and
analysis under `runs/`.

## Before collecting

Complete [physical-phone setup](PHYSICAL_ANDROID.md), including the
[LAN checks and network profile](NETWORK_SETUP.md), or an
[emulator setup](EMULATORS.md), install the packaged measurement client, and
enter the intended scene. ADB must reach both Android endpoints from the
machine running the collector. USB ADB is recommended for phone logging so
log traffic does not share Wi-Fi with the experiment. For a remote Linux
server, keep its Android ADB loopback-only and use an SSH tunnel:

```bash
ssh -N -L 26555:127.0.0.1:26555 user@SERVER_LAN_IP
# In another terminal:
adb connect 127.0.0.1:26555
```

Run shaping on the Linux server itself. The native Linux sweep can use the
phone attached to that server by USB; Windows can use `--wsl Ubuntu` for a
local WSL server.

## Experiments 1–3: throughput, intervals, traffic and client devices

For Figure 6/7-related throughput and intervals, Figure 8-related traffic,
and Figure 9-related cross-device exploration:

```bash
python3 scripts/measure.py --client PHONE_SERIAL --scene cad-static \
  --package com.example.prismcad --seconds 30 --ping-host SERVER_LAN_IP \
  --output runs/cad-phone-01
python3 scripts/analyze_measurements.py runs/cad-phone-01
```

Use `--scene` to name the scene and retain before/after screenshots. Repeat on
another phone using the same APK, pose/trajectory, resolution, thermal state
and network. Record the display refresh, Android version and GPU.

Collection and CSV analysis use only the Python standard library. Each run
has `config.json`, `metrics.csv`, `summary.json`, `logs/client.log`, and
before/after PNGs. Analysis writes `measurements.csv` within the supplied
runs directory.

| Metric | Definition |
|---|---|
| Average swap FPS | `(successful swaps - 1) / (last completion - first completion)`, separately per surface |
| P50/P95/P99 interval | Differences between successive successful swap completions, monotonic clock, percentile statistics |
| RX/TX bytes and Mbps | Server Android `eth0` counter difference over the measured counter window; RX is toward server, TX toward client |
| Configured rate, added RTT and loss | Caller declarations; sweeps also save actual `tc` status. Loss is independently applied in each direction |
| Measured RTT and ping loss | Optional phone → host ICMP probe before sampling |

Frame timing measures completion of the client's intercepted remote-app swap
operation, with each surface recorded separately. Logging is enabled through
`debug.vero.measure`; the collector restores the previous setting afterward.
Use the same instrumentation across comparisons. The per-frame percentiles
use successive swap completion timestamps.

Interface counters include all container traffic, TCP headers/retransmissions,
input and ADB overhead. Install APKs and take server screenshots before
sampling so these operations finish before the measurement window.

## Experiments 4–5: bandwidth and packet loss

Use a dedicated evaluation container; the sweep changes its two veth qdiscs
and clears them afterward, including on failure. It does not restore an older
profile. On Linux, prepare `sudo modprobe sch_netem`, then:

```bash
python3 scripts/sweep.py --client PHONE_SERIAL --container vero-phone-ae \
  --scene cad-static --sweep bandwidth --points 100,50,20 \
  --seconds 30 --rtt-ms 32 --output runs/bandwidth-phone
python3 scripts/sweep.py --client PHONE_SERIAL --container vero-phone-ae \
  --scene cad-static --sweep loss --points 0,0.1,1 \
  --seconds 30 --rtt-ms 32 --output runs/loss-phone
python3 scripts/analyze_measurements.py runs/bandwidth-phone
python3 scripts/analyze_measurements.py runs/loss-phone
```

On Windows, use `python` and add `--wsl Ubuntu --container vero-ae` with the
actual emulator/phone serial. The sweep retains an existing app connection and
does not reset game state. Use the CAD static pose or repeatable rotation for
a controlled small experiment; a game needs a verified scene reset per trial.

Each point creates an independent directory. `tc-before.txt`/`tc-after.txt`
record qdiscs and counters. `sweep.json` records exit status. No frames gives
an error, not a zero-FPS success. The default quick sweep requests three
30-second samples plus three 5-second settling periods: at least 105 seconds
plus ADB/screenshot/setup overhead.

For the paper-duration protocol, add `--seconds 300 --repeats 10 --cooldown 300`.
This script waits before every run, including the first: three conditions
request 5 hours of sampling/cooldown, plus overhead. Control phone temperature
and randomize/order trials externally when studying long-term effects.

## Experiment 6: visual comparison

Use [the hands-on comparison](HANDS_ON.md#compare-with-encoded-video) and
[video runner](VIDEO_BASELINE.md). Video `metrics.csv` contains recorded stream
PTS and packet sizes. Compare a static pose and a repeatable rotation.
To calculate PSNR, SSIM or
VMAF, pair each received frame with its uncompressed reference, as described
in [advanced evaluation](ADVANCED.md).

## Experiment 7: multiple clients and components

See [advanced evaluation](ADVANCED.md). The single-client collectors can be
run against independently provisioned sessions.
