# Evaluating Android applications

Choose an application from the [application guide](APP_SCREEN_RESULTS.md),
enter an interactive scene and collect its frame timing and traffic. The
paper evaluates 20 immersive applications and five GFXBench scenes with a
100 Mbps symmetric / 32 ms RTT default network. Its repeated protocol uses
ten five-minute foreground sessions per workload with five-minute cooldowns.

## Run an interactive scene

Set up a [physical Android phone](PHYSICAL_ANDROID.md) and check the
[network path](NETWORK_SETUP.md). The [hands-on guide](HANDS_ON.md) describes
CAD and game controls. For another application, disconnect Vero and run:

```bash
python3 scripts/start_workload.py --apk /path/to/app.apk \
  --package com.example.app --activity .MainActivity
```

Reconnect Vero and enter the scene before starting measurements. Use the
package and launcher from the application catalog or your APK.

## Open Golf

Download the evaluation APK from the workload release and start it on the
server. Run from the repository root:

```bash
python3 scripts/fetch_apps.py --catalog apps/local-release-workloads.json \
  --slugs open-golf-network
python3 scripts/start_workload.py --apk runtime/apps/open-golf-network.apk \
  --package me.mgerdes.open_golf --activity android.app.NativeActivity
```

Reconnect the Vero client and follow [the game controls](HANDS_ON.md#another-interactive-scene-open-golf).
The evaluation APK adds INTERNET permission to upstream Open Golf v1 and is
signed with an evaluation key. The [catalog](../apps/local-release-workloads.json) records its SHA-256,
and the [MIT notice](../third_party/open-golf/LICENSE) accompanies it.

## Measure a scene

With the intended scene visible, run:

```bash
python3 scripts/measure.py --client PHONE_SERIAL \
  --package com.example.app --scene gameplay --seconds 30 \
  --output runs/app-gameplay-01
python3 scripts/analyze_measurements.py runs/app-gameplay-01
```

Record the application version, scene, input sequence, viewport and network
condition. Keep loading and menu phases separate from gameplay. Use
[Experiments](EXPERIMENTS.md) for longer samples, network sweeps and CSV summaries.
The [application catalog](../apps/20-apps.json) records APK identities and
launchers. Results are written to the selected `runs/` directory.

## Automated emulator screening

For a Windows/WSL emulator configuration, the batch runner installs each APK,
starts a separate session and saves rendering, input, connection and timing
records. Obtain the application separately and place its APK under
`runtime/apps/` using the filename in the catalog, then select its slug:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/screen_apps.ps1 `
  -Only fast-racing-3d -Python C:\path\to\python.exe
```

The default profile is 100 Mbps / 32 ms / 0% loss. Each output directory has
screenshots, `verification.json`, device logs and `tc-status.txt`. For landscape
apps, set `"rotate_client": true` in the catalog to map the client surface and
touch coordinates accordingly.

`functional_path_passed` records transport, process, render and input checks.
Save screenshots to identify the active scene. Record the scene name and
input sequence with each sample.

For repeated emulator measurements, configure the application's startup taps
and run:

```powershell
.\scripts\benchmark_app.ps1 -Slug fast-racing-3d `
  -Python C:\path\to\python.exe -Trials 10 -DurationSeconds 300 -CooldownSeconds 300
```

This repeats the selected scene protocol and saves each session separately.
Use the same application version, scene and device settings across trials.
