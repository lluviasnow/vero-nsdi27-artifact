# Reproducible server-rendered video baseline

The application renders inside a separate Android server container. Scrcpy
captures the server display, encodes it with Android MediaCodec, and sends the
video to the receiver. Input travels back to server Android. The runner saves
the received stream and uses FFprobe/FFmpeg to extract frame timestamps.

```mermaid
flowchart LR
    A["Android app<br/>Server rendering"] --> B["MediaCodec<br/>Video encoding"]
    B -->|Encoded video over the configured link| C["Desktop or Android receiver<br/>Decode and display"]
    C -->|Touch / mouse input| A
```

| Receiver | Start here |
|---|---|
| Linux or Windows desktop | The commands below use official scrcpy and record the stream |
| Android phone or emulator | [Android receiver setup](ANDROID_VIDEO.md) uses the included APK and its paired capture server |

Use [the same network profile](NETWORK_SETUP.md#4-add-controlled-network-conditions)
for Vero and video. The server must have `cloud.app=none`, which the runner
sets before launching the app. Otherwise the application's graphics are sent
to Vero and will be absent from the captured server display.

Choose the codec and MediaCodec encoder for the experiment. The runner
defaults to H.264 at 1080 × 2160 with a requested 120 FPS cap and a bitrate
set to 90% of link capacity. Select an encoder with `--encoder NAME`. For
an H.265 MediaCodec encoder, use `--codec h265` on Linux or `-Codec h265` on
Windows. The runner records the renderer, encoder and stream configuration.

## Run from Linux

Install official [scrcpy](https://github.com/Genymobile/scrcpy), FFmpeg/FFprobe, ADB, Python 3, Docker and a binder/netem-capable kernel. Use a desktop session with access to the Linux server Docker instance. From the repository root:

```bash
bash scripts/run_video_baseline.sh --codec h264 --seconds 30
# Defaults: 100 Mbps link, 90 Mbps video target, 32 ms added RTT.
VERO_VIDEO_MBPS=50 VERO_VIDEO_OUTPUT=runs/video-50 bash scripts/run_video_baseline.sh --codec h264
VERO_VIDEO_MBPS=20 VERO_VIDEO_OUTPUT=runs/video-20 bash scripts/run_video_baseline.sh --codec h264
```

The wrapper uses the same dedicated container as the Windows path and clears its shaping on exit. Pass `--encoder NAME` to select an advertised encoder. `--codec h265` fails explicitly if no H.265 encoder is available. Both paths default to 90% of the configured bandwidth: 18, 45, 90, 180 and 450 Mbps video for 20, 50, 100, 200 and 500 Mbps links. An explicit bitrate overrides this rule and is recorded.

## Run from Windows PowerShell

Prerequisites: WSL Ubuntu with Docker and Android binder support; loaded [Vero Android image](PHYSICAL_ANDROID.md#prepare-linux); Android platform-tools, FFmpeg/FFprobe and Python on `PATH`; official [scrcpy Windows release](https://github.com/Genymobile/scrcpy/releases) (version 5.1). Put its executable at `runtime/tools/scrcpy-win64-v5.1/scrcpy.exe` or pass `-Scrcpy C:\path\to\scrcpy.exe`. The [scrcpy video options](https://github.com/Genymobile/scrcpy/blob/master/doc/video.md) define the codec, bitrate and FPS flags; [recording](https://github.com/Genymobile/scrcpy/blob/master/doc/recording.md) saves the incoming encoded stream.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_video_baseline.ps1 `
  -Python python -Codec h264 -BitrateMbps 90 -MaxFps 120 -Seconds 20
```

The wrapper creates/reuses **`vero-video-ae`**, a separate container and data directory with ADB on `127.0.0.1:26556`; it does not restart the Vero evaluation container on port 26555. It applies `tc` on this container's veth only: 100 Mbps per direction, 32 ms configured RTT, 0% loss. It launches the CAD APK in normal server-rendering mode, opens the `scrcpy` viewer for the requested duration, and saves:

- `config.json` and `metrics.csv`: requested settings and received-stream frame PTS/packet sizes.
- `summary.json`: actual codec, dimensions, counted frames, average captured FPS, frame-interval P50/P99, encoded bytes/rate and decoded-frame change count.
- `scrcpy.log` and `encoders.txt`: client display-FPS reports and actual MediaCodec availability.
- `stream-*.mp4`: original received encoded video stream; `tc-before.txt`/`tc-after.txt`: shaped-link counters.

Drag horizontally to rotate, vertically to zoom, double-click to reset, or press and hold to start automatic rotation. Move the CAD object with the mouse in the `scrcpy` window during capture. For scripted scene motion add `-ScriptedMotion`, which sends ADB swipes to the server; those swipes provide a repeatable input sequence. For a different licensed workload, provide `-AppApk`, `-AppPackage` and `-AppActivity`; for example, Subway Surfers 3.52.0 uses `com.kiloo.subwaysurf` and `com.sybogames.chili.multidex.ChiliMultidexSupportActivity`. Record the active scene with each sample.

If WSL container setup is already complete, the capture step can be run separately with `python scripts/video_baseline.py --mode external --server-serial 127.0.0.1:26556 --seconds 20`. The Python program uses a dedicated ADB server on port 5038 to keep the video session independent of other ADB sessions; pass `--adb-server-port` if this conflicts with another process. On an external Linux host, forward its Android ADB endpoint securely to a local serial and pass `--mode external --server-serial <serial>`; arrange network shaping there and save its profile separately.

## Results and comparison

Use `summary.json`, `metrics.csv` and the saved stream to inspect frame
intervals, stream rate and transmitted bytes. Keep the renderer, encoder
and network settings with each result.

FFprobe timestamps describe frames in the recorded stream. Receiver frame
counters and the application's own render rate measure different stages.
Motion-to-photon latency requires the synchronized input/display method in
[Advanced evaluation](ADVANCED.md).

For Vero/video comparisons, match the application version, scene, resolution,
viewing scale, network, receiver device and run duration. Record the actual
renderer and encoder identities. Keep original captures for quality measurements.

## Android receiver

Follow [Android receiver setup](ANDROID_VIDEO.md) to view the stream and
return touch input on an Android device. The APK uses its own paired H.264
capture server. See [evaluation configurations](REPRODUCIBILITY.md) for the
deployment commands and configuration fields.

## Repeatable CAD motion

Pass `--scene-mode rotate` to the Python/Linux runner or `-SceneMode rotate`
to PowerShell. Static is the default. Automatic rotation advances with elapsed
time, so the trajectory is independent of achieved frame rate. For pixel
quality metrics, align the reference and output captures as described in the
advanced guide.
