# Evaluation configuration

Record the device, application and network settings with each experiment.
Use a physical Android phone for device performance measurements and keep the
same scene and input sequence when comparing configurations.

## Deployment configurations

| Configuration | Client and server | Guide |
|---|---|---|
| Physical phone | Linux Android container and Android phone on the same LAN | [Phone setup](PHYSICAL_ANDROID.md) |
| Google emulator | Android 13 / API 33 x86_64 AVD with a Linux or Windows/WSL server | [Google emulator setup](EMULATORS.md#google-android-emulator) |
| Bliss/QEMU | Custom Android guest with the teleport graphics device | [Bliss/QEMU setup](EMULATORS.md#blissqemu-with-the-custom-graphics-device) |

The [equipment guide](PHYSICAL_ANDROID.md#equipment) lists the paper's testbed
and recommended resources. The [network guide](NETWORK_SETUP.md) covers LAN
checks, ports, bandwidth, delay and loss.

## Record your configuration

Keep the following with each result:

- Artifact revision, installed APK versions and hashes, server image ID.
- Client model, Android version, GPU backend, display size and refresh mode.
- Workload, model, scene, sample duration and initial pose or input sequence.
- Network topology, measured LAN quality and configured rate/delay/loss.
- Video codec, encoder, renderer, resolution and bitrate for video comparisons.
- Raw timestamps, traffic counters, screenshots and analysis output.

The collector saves Android properties, display settings, scene labels,
sample duration, traffic counters and swap timestamps. Record the physical
GPU, active display mode, LAN topology and external equipment alongside it.

## Repeated measurements

Use [Experiments](EXPERIMENTS.md) to collect and analyze results. Keep each run
in a separate directory. For the repeated workload protocol, collect ten
five-minute foreground sessions with five-minute cooldowns. Enter the same
scene before each session and control device temperature and competing load.

Use [Advanced evaluation](ADVANCED.md) for aligned image comparisons,
input-to-display measurements, concurrent sessions and component studies.
