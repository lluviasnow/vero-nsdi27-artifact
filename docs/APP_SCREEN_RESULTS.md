# Application scenes

Start with CAD to inspect geometry and input, then try Subway Surfers or Open
Golf. Use the same application version and scene across repeated measurements.

| Application | Start and interact | Setup |
|---|---|---|
| CAD | Drag horizontally to rotate and vertically to zoom; double-tap to reset; long-press for automatic rotation | [CAD controls](HANDS_ON.md#cad-inspect-rotate-and-zoom) |
| Subway Surfers 3.52.0 | Complete onboarding, enter the running track, switch lanes, jump, roll and pause/resume | [Game setup](HANDS_ON.md#mobile-game-subway-surfers) |
| Open Golf v1 | Enter level 1, aim with drag/release, complete the level and continue | [Installation](APP_EVALUATION.md#open-golf) and [controls](HANDS_ON.md#another-interactive-scene-open-golf) |
| Point-cloud workload | Open the model and inspect its geometry while collecting frame timing and traffic | [Workload catalog](../apps/public-workloads.json) |

## Point-cloud workload

Disconnect the Vero client, then download and start the workload on the server:

```bash
python3 scripts/fetch_apps.py --slugs prism-holo
python3 scripts/start_workload.py --apk runtime/apps/prismholo-demo.apk \
  --package com.example.prismholo --activity .MainActivity
```

Reconnect the client and wait for the model to load before starting a sample.
Keep the model, viewport and device settings fixed across comparisons.

## Other applications

The [application catalog](../apps/20-apps.json) identifies packages, versions,
launchers and APK checksums. Obtain applications and required assets from their
publishers. Start a workload using [the application procedure](APP_EVALUATION.md).

Enter the intended scene before collecting results. Keep loading and menu
phases separate from active rendering or gameplay. Save the APK identity,
scene name, input sequence and device configuration with each run.

## Measure a scene

Use [the experiment protocol](EXPERIMENTS.md) for frame timing, network traffic
and repeated network sweeps. On an emulator, record the guest display mode,
graphics backend and host resources described in [Emulator setup](EMULATORS.md).
