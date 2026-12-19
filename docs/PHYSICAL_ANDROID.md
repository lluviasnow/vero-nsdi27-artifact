# Linux server and physical Android phone

Use this route for interactive evaluation. The phone runs Vero's GPU client;
the application runs in the server Android container. USB ADB is only needed
for installation and optional measurements. Graphics and touch use the LAN.

## Equipment

| | Basic example / recommended experience | Paper Section 8.1 and 8.3 |
|---|---|---|
| Server | x86-64 Linux, Docker, Android binder support; allow 16 GB RAM and 15 GB free disk for one session. Ubuntu 22.04 is recommended. | Ubuntu 22.04 LTS, Xeon Gold 6326, 64 GB RAM, RTX 6000 Ada, 1 Gbps Ethernet |
| Client | Physical Android 8.0+ (APK minSdk 26), ARM64 and OpenGL ES 3 support, USB debugging for setup; a recent phone and high refresh display are recommended. | Sony Xperia 1 V, Snapdragon 8 Gen 2, 4K 120 Hz; also Dimensity 9300, Snapdragon 7+ Gen 2 and Snapdragon 888 |
| Network | Same stable LAN; wired server, Wi-Fi 6 phone, at least 100 Mbps available **in both directions**, low jitter/loss and stable low RTT | Controlled 100 Mbps symmetric bandwidth, 32 ms average RTT |

Vero forwards graphics operations to the phone GPU. The video streaming
baseline renders and encodes frames on the server; its renderer and encoder
settings are described in the [video guide](VIDEO_BASELINE.md).

The host scripts support Python 3.10–3.12, including Ubuntu 22.04's
default Python 3.10. Download and measurement commands use the standard library.

## Prepare Linux

Install Docker Engine using the [Docker Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/), then:

```bash
sudo apt-get update
sudo apt-get install git adb python3 python3-venv iproute2 iputils-ping iperf3
sudo modprobe binder_linux devices=binder,hwbinder,vndbinder
ls /dev/*binder
sudo docker info
```

The kernel must provide binder/binderfs. If `modprobe` fails or the devices are
absent, follow the [Android container kernel setup](https://github.com/remote-android/redroid-doc)
for your distribution before continuing. The image uses memfd. WSL requires
its own kernel setup; see [Windows and WSL2](WINDOWS_WSL.md).

From the repository root, retrieve the existing runtime distribution:

```bash
python3 scripts/fetch_runtime.py --output-dir runtime/image
sudo env VERO_IMAGE_TAR="$PWD/runtime/image/cloudroid.tar" \
  VERO_CONTAINER_NAME=vero-phone-ae VERO_DATA_DIR=/var/lib/vero-ae/phone-data \
  VERO_BIND_ADDRESS=0.0.0.0 bash scripts/wsl/start_server.sh
python3 scripts/start_workload.py
```

The download verifies the parts and reconstructed archive. The runtime is
publicly available without a GitHub account. An already loaded matching image
is reused. `start_server.sh` verifies its image ID and port bindings.

The dedicated `vero-phone-ae` name avoids reusing an older loopback-only
container. Stop another container using ports 26555/28890/28880 before starting
this one. For firewall rules, allow TCP **28890 and 28880** from your phone/LAN.
ADB **26555 stays bound to server loopback**. Do not use the container's private
172.x address in the phone UI: use the Linux server's LAN address.

## Install and connect the phone

Enable Developer options and USB debugging, attach USB and accept the device's
authorization prompt. On the machine connected to the phone:

```bash
adb devices -l
adb -s PHONE_SERIAL install -r client/vero-client-debug.apk
adb -s PHONE_SERIAL shell am start -n com.cloud.client_app/.MainActivity
```

Open Vero, enter `SERVER_LAN_IP:28890`, and tap **Connect**. The input port is
derived as command port minus 10. Wait for the orange CAD model on a blue
background, then follow the [hands-on gestures](HANDS_ON.md). Keep the screen
awake and the client in the foreground. USB can be removed after installation
if no measurements are being collected.

The shipped client uses a portrait surface and maps input to the default
1080 × 2160 server display; the rotation switch is for landscape workloads.

## Network preflight

Follow [Network setup](NETWORK_SETUP.md) before collecting performance data.
It includes the connection diagram, server address and port checks, phone-side
ping and bidirectional iperf3 tests, and controlled rate/delay/loss commands.
Use the natural LAN latency for the first interaction. Add the experimental
32 ms only when running the controlled comparison.

## Stop, reconnect, or change workload

Tap **Disconnect** before changing the application. Then on the server:

```bash
python3 scripts/start_workload.py --apk /path/to/app.apk \
  --package com.example.app --activity .MainActivity
```

This stops the previously selected process, installs the new APK, selects
`cloud.app`, and launches it. Reconnect the phone. If a native app switch leaves
a stale graphics channel, disconnect, `sudo docker restart vero-phone-ae`,
rerun `start_workload.py`, and reconnect. The data volume persists.

To finish:

```bash
adb -s 127.0.0.1:26555 shell am force-stop com.example.prismcad
sudo docker stop vero-phone-ae
```

## Connection checks

`adb -s 127.0.0.1:26555 shell getprop sys.boot_completed` should print `1`;
`getprop cloud.app` should match the selected package. A black surface after
an app switch warrants the restart above. A connection failure warrants checking
the LAN address, both ports, Wi-Fi client isolation and firewall rules. The
optional `connect_client.py --client PHONE_SERIAL --address SERVER_LAN_IP:28890`
automates UI connection on an ADB-visible phone; it requires Pillow and NumPy
from `requirements.txt`. Consult [deployment configurations](REPRODUCIBILITY.md)
for the available client and server configurations.
