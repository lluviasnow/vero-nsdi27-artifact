# Evaluation guide

Begin with an interactive scene, then collect measurements under controlled
device and network settings. The following procedures map to the paper's
experiments.

## Run and measure

| Evaluation | Procedure | Output |
|---|---|---|
| Rendering and touch input | [CAD and game scenes](HANDS_ON.md) | Scene observations, input sequences and captures |
| Frame timing, Figures 6–7 | [Per-client measurements](EXPERIMENTS.md) | Swap timestamps, average rate and P50/P95/P99 intervals |
| Network traffic, Figure 8 | [Traffic collection](EXPERIMENTS.md) | Server-interface RX/TX bytes and rates |
| Client devices, Figure 9 | Repeat the same [scene and measurement](EXPERIMENTS.md) on each device | Results with matched APK, scene, viewport and network |
| Bandwidth and packet loss, Figures 10–11 | [Network sweeps](EXPERIMENTS.md#experiments-45-bandwidth-and-packet-loss) | Per-condition samples, frame timing, traffic and tc counters |
| Video streaming | [Desktop runner](VIDEO_BASELINE.md) or [Android receiver](ANDROID_VIDEO.md) | Received stream, input response and frame timestamps |

For application performance, collect ten five-minute sessions per workload
with five-minute cooldowns. Enter the same scene before each session. Record
the application version, device, display mode and network profile with the
results. The [configuration guide](REPRODUCIBILITY.md) lists these fields.

## Additional experiments

| Experiment | Procedure |
|---|---|
| Fidelity, Table 3 | Capture aligned uncompressed reference and received frames, then compute PSNR/SSIM/VMAF with the same viewport and pixel format |
| Motion-to-photon latency | Film input and display together and retain per-trial frame annotations |
| Concurrent clients, Figure 12 | Provision 1–8 independent sessions, coordinate sampling and record aggregate host and network load |
| Components and devices, Table 4 and Figure 13 | Collect paired runs with matched settings and one changed component; record CPU, memory and power measurements |

[Advanced evaluation](ADVANCED.md) describes the setup and measurement steps.
Use the metric definitions in [Experiments](EXPERIMENTS.md) when comparing
results, and retain each run's raw records with its summary.
