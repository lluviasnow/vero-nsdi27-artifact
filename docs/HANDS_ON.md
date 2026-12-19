# Hands-on experience

Start with a [Linux server and physical phone](PHYSICAL_ANDROID.md). Keep the
natural LAN latency for the first session. Allow a few minutes to explore each
scene after installation.

## CAD: inspect, rotate and zoom

The CAD application displays an orange model on a blue background. The model
stays still until you interact:

1. Observe thin geometry, contours and small structures while stationary.
2. Drag horizontally to rotate about the model's vertical axis. Change direction
   and drag rapidly to explore continuous input response.
3. Drag vertically to change viewing distance (single-finger zoom).
4. Release: the model stays at the selected pose. Look again at the same edges.
5. Double-tap to reset to the initial static pose and distance.
6. Long-press to start a repeatable rotation at 0.8 radians/second. Drag again
   to stop automatic motion and take control.

The model has flat shaded surfaces for geometry and edge inspection. Use
single-finger gestures for rotation and zoom. The APK identity is recorded
in `binary-manifest.json`.

For repeatable setup, disconnect Vero, restart the server app with one of these
commands, then reconnect:

```bash
adb -s 127.0.0.1:26555 shell am force-stop com.example.prismcad
adb -s 127.0.0.1:26555 shell am start -n com.example.prismcad/.MainActivity \
  --es scene_mode static --ef angle_degrees 45
# Replace static with rotate for a wall-clock-driven trajectory.
```

`angle_degrees` sets the starting pose. Automatic rotation depends on elapsed
time. For pixel metrics, align the start timestamps and captured frames
using the procedure in [advanced evaluation](ADVANCED.md).

## Mobile game: Subway Surfers

Use a legitimately obtained Subway Surfers APK. The example below uses ARM
version 3.52.0.
Commercial game APKs and assets are obtained separately. Disconnect CAD, then:

```bash
python3 scripts/start_workload.py --apk /path/to/your/subway.apk \
  --package com.kiloo.subwaysurf \
  --activity com.sybogames.chili.multidex.ChiliMultidexSupportActivity
```

Reconnect Vero. Complete onboarding yourself and enter the running track.
Swipe left/right to switch lanes, up to jump and down to roll. Try successive
gestures, pause/resume, and inspect track edges and moving background objects.
Treat menus and splash screens separately from gameplay when recording FPS.

Consult [application scenes](APP_SCREEN_RESULTS.md) for setup and controls.
For a repeatable motion sequence, use CAD's automatic rotation.

## Another interactive scene: Open Golf

The [Open Golf project](https://github.com/mgerdes/Open-Golf) provides a small
3D game. Use the evaluation v1 APK with the INTERNET permission required for
the graphics connection. [Application setup](APP_EVALUATION.md#open-golf)
provides the download and installation commands.

After installing the APK as the server workload, reconnect Vero, tap
**Play**, enter level 1, and use the game's drag/release control to take a shot.
Complete the level and tap **Next** to continue.

## Compare with encoded video

Follow [Video Streaming Baseline](VIDEO_BASELINE.md), or install the
[Android video receiver](ANDROID_VIDEO.md) to switch applications on one device. Use the same CAD APK,
pose or rotation, server display size, viewing scale and network condition.
Start at 100 Mbps/90 Mbps video, then try 50/45 and 20/18. Use the same
configured added RTT and loss on both paths. Record actual encoder, codec,
frame rate and stream dimensions.

Compare a static pose, rapid movement, then a return to stillness. Look for
fine detail, edge clarity, compression artifacts, texture changes where the
workload has textures, and temporal variation. Save observations together with
the codec, encoder and device configuration. See the
[baseline configuration guide](VIDEO_BASELINE.md) for codec and bitrate options.

Save original-resolution screenshots and align source/output frames for
PSNR/SSIM/VMAF measurements; see [advanced evaluation](ADVANCED.md).
