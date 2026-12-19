# Encoded video on the Android client

`client/vero-video-debug.apk` provides a separate H.264 receiver based on the
ScrcpyForAndroid implementation. It renders the server Android screen
and returns touch input, so you can switch between Vero and encoded video on
one Android device. See [deployment configurations](REPRODUCIBILITY.md) for
the deployment options and commands.

This implementation uses its own paired server/protocol, included in the APK.
It is not compatible with the official scrcpy 5.1 server. It supports H.264,
requests 120 FPS, and offers 90/45/18 Mbps for the 100/50/20 Mbps conditions.

## Start the video-rendering server

Use the isolated video container described in [VIDEO_BASELINE.md](VIDEO_BASELINE.md).
After the desktop example finishes, that container can be reused. Or start it
directly on Linux:

```bash
sudo env VERO_CONTAINER_NAME=vero-video-ae \
  VERO_DATA_DIR=/var/lib/vero-ae/video-baseline-data \
  VERO_ADB_PORT=26556 VERO_COMMAND_PORT=28990 VERO_INPUT_PORT=28980 \
  bash scripts/wsl/start_server.sh
python3 scripts/start_workload.py --server 127.0.0.1:26556 --mode video
```

`cloud.app=none` is essential. Vero graphics forwarding must not be enabled
for this video workload. Run only one video receiver at a time.

## Reach the server from the phone

Keep Android container ADB on loopback. One LAN option is an SSH tunnel from
the phone itself, for example with OpenSSH in Termux (`pkg install openssh`):

```bash
# Run on the Android phone; leave the terminal session running.
ssh -N -L 26556:127.0.0.1:26556 user@SERVER_LAN_IP
```

This carries both encoded video and input over the phone's Wi-Fi connection.
Record the tunnel configuration with each run.

For an emulator whose host can reach container ADB on loopback, use:

```bash
adb -s emulator-5556 reverse tcp:26556 tcp:26556
```

ADB reverse carries the connection over ADB. Use the SSH tunnel above for
a phone Wi-Fi session.

## Install, view and interact

```bash
adb -s PHONE_SERIAL install -r client/vero-video-debug.apk
adb -s PHONE_SERIAL shell am start -n org.client.scrcpy/.MainActivity
```

Enter `127.0.0.1:26556` in the receiver when using either tunnel above. Select
**2160x1080** (maximum dimension; portrait capture remains 1080 × 2160),
**90 Mbps** for a 100 Mbps condition, and **100 ms** for delay control. Keep
the delay-control setting consistent across comparisons and record changes.
Leave **Viewing mode (no control)** off. Scroll down and tap **Start**.

Drag on CAD to rotate/zoom and long-press for automatic rotation.
To switch back, exit the video receiver, start the Vero client, and
connect it to the separate Vero container on port 28890. Both containers must
use the same CAD APK and matching scene/network conditions for comparisons.

For a controlled video network condition:

```bash
sudo env VERO_CONTAINER_NAME=vero-video-ae bash scripts/wsl/tc_network.sh apply 100 32 0
# Later:
sudo env VERO_CONTAINER_NAME=vero-video-ae bash scripts/wsl/tc_network.sh clear
```

Capture receiver diagnostics using
`adb -s PHONE_SERIAL logcat -s VeroVideo:I '*:S'`. The reported FPS counts
decoder output buffers released to the Android Surface. Use the desktop
recording runner to save the MP4 stream and frame timestamps.

## Source and build

Source and GPL notices are in `source/android-video/`. The receiver supports
the evaluation bitrate/resolution options, requests a 120 FPS capture rate,
and logs decoder output counts. Audio is disabled. APK identity is recorded
in `binary-manifest.json`.

With JDK 17 and Android SDK 31, use the repository's Gradle 8.13 wrapper:

```bash
# From the artifact root:
bash source/client/gradlew -p source/android-video --max-workers=2 assembleScrcpyDebug
```

On Windows use `source/client/gradlew.bat`. Output:
`source/android-video/app/build/outputs/apk/scrcpy/debug/scrcpy-scrcpy-debug.apk`.
Debug builds need no release signing key. First-time Gradle dependency download
is required unless cached. This receiver is distributed separately from Vero
and retains its upstream license.
