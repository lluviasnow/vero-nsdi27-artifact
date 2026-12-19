# Vero: Lossless Immersive Computing over Consumer Networks with Semantic GPU Disaggregation

### Overview

Remote execution allows immersive applications to keep computation and large
source data on a server. Preserving fine visual details over a consumer network
is harder: encoding rendered frames as video can blur thin structures and
small edges, particularly during motion.

Vero runs the Android application on the server and executes its graphics
operations on the client GPU. It uses graphics semantics to compress commands
and resource updates, preserve dependencies across rendering threads,
and regulate transmission as the client processes the stream. Touch input
travels back to the application. This is the semantic GPU disaggregation
architecture described in our paper.

This artifact provides the Android server image, Vero client, interactive
workloads, and tools for evaluating rendering performance and network behavior.
Follow the guides below to run applications, compare Vero with video streaming,
measure frame timing and traffic, and examine how bandwidth and packet loss
affect a session. The [experiment guide](docs/EXPERIMENTS.md) describes how to
collect and analyze measurements on your own setup.

<a href="media/vero-demo.mp4">
  <picture>
    <source srcset="media/vero-demo-preview.webp" type="image/webp">
    <img src="media/vero-demo-preview.gif" width="960" alt="Complete Vero demonstration, including the client and server terminals">
  </picture>
</a>

*Vero in operation: the Android client and server terminals. Click for the
full-resolution video.*

```mermaid
flowchart LR
    S["Android application<br/>Linux server"] -->|Graphics commands and resources| C["Vero client<br/>Android GPU"]
    C -->|Touch input| S
```

**Contents**

- [Getting Started Instructions](#getting-started-instructions):
  [evaluation tasks](#0-what-you-can-evaluate), [requirements](#1-getting-started-with-vero),
  [installation and first run](#2-installation)
- [Detailed Instructions](#detailed-instructions):
  [reproducing results](#3-reproducing-results), [building](#4-building),
  [developing Vero](#5-developing-vero), [licensing](#6-licensing)

## Getting Started Instructions

### 0. What You Can Evaluate

- **Evaluation.** Measure frame timing and server traffic, vary bandwidth and
  packet loss, and compare streaming paths.
  The [evaluation guide](docs/EXPERIMENT_COVERAGE.md) maps each task to its
  commands, outputs and equipment requirements.
- **Compatibility.** We recommend a Linux server and a physical Android phone.
  Google Android Emulator and an existing Bliss/QEMU installation are
  alternatives. Consult the [deployment configurations](docs/REPRODUCIBILITY.md)
  and [emulator performance notes](docs/EMULATORS.md#performance-and-measurement)
  when interpreting results on a different device.
- **Applications.** Start with CAD, then try the game scenes in the hands-on
  guide. The [application guide](docs/APP_SCREEN_RESULTS.md)
  lists versions, scenes and controls. Restart the Android
  container if graphics state persists after changing applications.
- **Effort.** Allow about 30 minutes for the first CAD session once the host
  dependencies and 2.74 GB image are ready. Kernel setup and download time are
  additional. A three-point network sweep takes at least two minutes plus
  setup; the longer repeated protocol takes several hours.

### 1. Getting Started with Vero

#### 1.1. Hardware Requirements

| Component | Recommended starting setup |
|---|---|
| Server | x86-64 Linux; allow 16 GB RAM and 15 GB free disk for one session |
| Client | Physical ARM64 Android 8.0+ phone with OpenGL ES 3; a recent GPU and high refresh display are preferable |
| Network | Server and phone on the **same LAN**; wired server and Wi-Fi 6 phone; **at least 100 Mbps available in each direction**, low jitter and packet loss |

Use these resource allowances for the basic session. The paper's main
testbed uses a Xeon Gold 6326, 64 GB RAM, RTX 6000 Ada and Sony Xperia 1 V
(Snapdragon 8 Gen 2, 4K 120 Hz). See the
[hardware and deployment guide](docs/PHYSICAL_ANDROID.md#equipment) for details.

#### 1.2. Software Prerequisites

On the server, prepare Ubuntu 22.04 or another supported x86-64 Linux,
[Docker Engine](https://docs.docker.com/engine/install/ubuntu/), an Android
binder-capable kernel, Git, Python 3.10–3.12 and ADB. The
[Linux preparation steps](docs/PHYSICAL_ANDROID.md#prepare-linux) include the
package commands and kernel checks. On the phone, enable USB debugging for
installation and measurement.

Without a phone, follow [Google Android Emulator setup](docs/EMULATORS.md#google-android-emulator).
[Windows/WSL setup](docs/WINDOWS_WSL.md) is also available. The custom
Bliss/QEMU option requires an existing installation; use Google Android
Emulator if you need to install an emulator from scratch.

### 2. Installation

#### 2.1. Download Vero

Clone the artifact and download the Android runtime:

```bash
git clone https://github.com/lluviasnow/vero-nsdi27-artifact.git
cd vero-nsdi27-artifact
python3 scripts/fetch_runtime.py --output-dir runtime/image
```

The script downloads and verifies the image parts from the
[GitHub Releases](https://github.com/lluviasnow/vero-nsdi27-artifact/releases).
The download script uses anonymous access. Install the Vero client from
`client/vero-client-debug.apk` and use `apps/prismcad-demo.apk` for CAD; their hashes are
in [binary-manifest.json](binary-manifest.json).

#### 2.2. Run Vero

On the Linux server, from the repository root:

```bash
sudo env VERO_IMAGE_TAR="$PWD/runtime/image/cloudroid.tar" \
  VERO_CONTAINER_NAME=vero-phone-ae VERO_DATA_DIR=/var/lib/vero-ae/phone-data \
  VERO_BIND_ADDRESS=0.0.0.0 bash scripts/wsl/start_server.sh
python3 scripts/start_workload.py
```

On the computer attached to the phone by USB, with this checkout available
there as well:

```bash
adb devices -l
adb -s PHONE_SERIAL install -r client/vero-client-debug.apk
adb -s PHONE_SERIAL shell am start -n com.cloud.client_app/.MainActivity
```

Replace `PHONE_SERIAL` with the identifier from `adb devices`. Enter the Linux
server's **LAN address followed by `:28890`** in Vero, then tap **Connect**.
The [network setup](docs/NETWORK_SETUP.md) shows the topology, required ports
and phone-side throughput/jitter checks. Start with the natural LAN latency.

An orange CAD model should appear on a blue background. Drag horizontally to
rotate and vertically to zoom. Release to hold the pose, double-tap to reset,
or long-press to start automatic rotation. The
[hands-on guide](docs/HANDS_ON.md) illustrates these actions and explains how
to try Subway Surfers and Open Golf.

<p align="center">
  <img src="media/subway-gameplay.png" width="220" alt="Subway Surfers running through Vero, score 26">
  <img src="media/subway-pause.png" width="220" alt="Subway Surfers paused through client input, score 44">
  <img src="media/subway-score-summary.png" width="220" alt="Subway Surfers score summary after the short run">
</p>

*Subway Surfers 3.52.0 through Vero: running, pausing and viewing the score
on the Bliss client.*

#### 2.3. Advanced Usage and Troubleshooting

Use the [deployment guide](docs/PHYSICAL_ANDROID.md#stop-reconnect-or-change-workload)
to change apps, reconnect or stop the server. For a failed connection, check
the server LAN address, TCP ports 28890/28880 and Wi-Fi client isolation.
For a black surface after switching apps, disconnect and restart the dedicated
container before relaunching the app. Emulator-specific settings are in the
[emulator guide](docs/EMULATORS.md).

## Detailed Instructions

### 3. Reproducing Results

Start with an interactive session, then collect measurements:

| Task | Instructions | Output |
|---|---|---|
| Operate Vero and compare video streaming | [Hands-on scenes](docs/HANDS_ON.md), [video setup](docs/VIDEO_BASELINE.md) | Interactive CAD/game scenes, original captures and video logs |
| Collect new measurements | [Experiments](docs/EXPERIMENTS.md) | Per-run configuration, raw swap timestamps, traffic counters and CSV summaries |

For example, with CAD visible on the connected client:

```bash
python3 scripts/measure.py --client PHONE_SERIAL --scene cad-static \
  --seconds 30 --output runs/my-cad
python3 scripts/analyze_measurements.py runs/my-cad
```

The measurement guide defines the counters and longer run protocols.
Use the [configuration guide](docs/REPRODUCIBILITY.md) to record the device,
workload and network settings for each run.

Measurements and CSV summaries are saved under `runs/`. For aligned fidelity captures,
high-speed camera measurements or multiple sessions, see
[advanced evaluation](docs/ADVANCED.md) and the
[experiment index](docs/EXPERIMENT_COVERAGE.md).

### 4. Building

Prebuilt binaries are sufficient for the steps above. The
[source and build guide](docs/SOURCE_SNAPSHOT.md) describes the Android client
build and toolchain versions. The
[Android video receiver guide](docs/ANDROID_VIDEO.md) includes its build steps.
Use the CAD APK for the model workload and the Android image for the server.

### 5. Developing Vero

| Directory | Contents |
|---|---|
| [source/client](source/client/) | Android client, graphics execution and touch forwarding |
| [source/android-video](source/android-video/) | H.264 Android receiver and paired capture server |
| [scripts](scripts/) | Deployment, network control, measurement and analysis |
| [apps](apps/) | Workload versions, launchers and checksums |

Start with the [measurement definitions](docs/EXPERIMENTS.md) when changing
instrumentation. Keep each run's configuration and logs with its results.

### 6. Licensing

Retain the license notices supplied with each component and dependency.
The Android video receiver includes its [GPLv3 license](source/android-video/LICENSE)
and inherited source notices.
Commercial applications must be obtained separately through appropriate
distribution channels. The workload catalogs record the builds used in the
evaluation.
