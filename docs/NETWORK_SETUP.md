# Network setup

Use one LAN for the Linux server and Android phone. Connect the server by
Ethernet and the phone to a nearby Wi-Fi 6 access point. Both directions should
have at least 100 Mbps available, with low jitter, low packet loss and stable
RTT. These are starting conditions for a smooth interactive session; the
actual result also depends on the workload and client GPU.

## 1. Connect the devices

```mermaid
flowchart LR
    S["Linux server<br/>Android container"] <-->|Ethernet| R["LAN router / access point"]
    R <-->|Wi-Fi 6| P["Android phone<br/>Vero client"]
    H["Setup computer<br/>ADB installation and logging"] -.->|USB| P
```

The setup computer can be the Linux server. Graphics and touch travel over
the LAN; USB is used for installation and optional logging. Put the phone on
the same LAN as the server, with guest-network/client isolation disabled for
these devices. Pause large downloads and other competing traffic during a run.

On the **Linux server**, find its Ethernet address:

```bash
ip -br -4 address
```

Use the Ethernet interface's LAN address, for example `192.168.1.20`. In Vero
on the **phone**, enter `192.168.1.20:28890`. Replace that example with your
server's address. `127.0.0.1` refers to the phone itself; a Docker `172.x`
address is normally unreachable from it. Google's emulator uses `10.0.2.2`
to reach its host, as explained in the [emulator guide](EMULATORS.md).

## 2. Start the server and check ports

Start `vero-phone-ae` with `VERO_BIND_ADDRESS=0.0.0.0` using the
[deployment commands](PHYSICAL_ANDROID.md#prepare-linux). The default local
WSL container binds only to loopback and cannot accept a phone over Wi-Fi.

| Port | Direction / purpose | Exposure |
|---|---|---|
| TCP 28890 | Phone connects to server; graphics commands and resource updates | Reachable from the phone LAN |
| TCP 28880 | Phone connects to server; touch input | Reachable from the phone LAN |
| TCP 26555 | ADB to server Android | Server loopback only; use SSH forwarding for remote administration |
| TCP/UDP 5201 | Temporary iperf3 probes | Reachable from the phone only while testing |

If a host firewall is active, allow the first two ports from the phone/LAN.
Docker publishes container ports through its own forwarding rules, so also
check the [Docker firewall behavior](https://docs.docker.com/engine/network/packet-filtering-firewalls/)
for your host. Inspect the published addresses on the server:

```bash
sudo docker port vero-phone-ae
adb connect 127.0.0.1:26555
adb -s 127.0.0.1:26555 shell getprop sys.boot_completed
```

Expect `1` from the last command and `0.0.0.0` bindings for ports 28890 and
28880. ADB port 26555 should remain `127.0.0.1`. If a port is already occupied
by an older evaluation container, stop that container before starting this one.

## 3. Measure the phone-to-server path

First check RTT and packet loss from the **computer attached to the phone**:

```bash
python3 scripts/network_preflight.py --client PHONE_SERIAL --host SERVER_LAN_IP
```

The script runs ping on the phone and saves the results under `runs/network-*/`.
An Internet speed test or a ping from the server to itself does not measure
this path.

To check both throughput directions and UDP jitter, install iperf3 on each
endpoint. On the **Linux server**:

```bash
sudo apt-get install iperf3
iperf3 -s
```

Allow TCP and UDP 5201 from the phone through any active firewall. On the
**phone**, use an Android iperf3 CLI, such as [Termux](https://github.com/termux/termux-app#installation).
In the phone's Termux terminal:

```bash
pkg install iperf3
iperf3 -c SERVER_LAN_IP -t 20 -J > upload.json
iperf3 -c SERVER_LAN_IP -R -t 20 -J > download.json
iperf3 -c SERVER_LAN_IP -u -b 10M -t 20 -J --get-server-output > udp-upload.json
iperf3 -c SERVER_LAN_IP -u -b 10M -R -t 20 -J --get-server-output > udp-download.json
```

| Result | What to inspect |
|---|---|
| `upload.json` | Phone → server TCP throughput; aim for at least 100 Mbps |
| `download.json` | Server → phone TCP throughput; aim for at least 100 Mbps |
| UDP receiver reports | Jitter and loss in each direction; prefer low, stable jitter and near-zero loss |
| Ping records | RTT distribution and outliers; large or repeated spikes can interrupt interaction |

Use the TCP reports to check capacity and the 10 Mbps UDP probes to inspect
jitter and loss. Evaluate smoothness with the interactive workload alongside
these network measurements. If readings are unstable, move closer to the
access point, use Ethernet on the server, remove competing transfers and
repeat. Save all four reports with the experiment. Stop iperf3 with Ctrl+C
before collecting application measurements.

A standalone Android iperf3 executable accessible to ADB shell can be passed
to `network_preflight.py --iperf /data/local/tmp/iperf3`; that option saves the
four probes automatically. A Termux executable is normally used inside Termux,
not from ADB shell. See the [iperf3 manual](https://software.es.net/iperf/invoking.html)
for the JSON fields and reverse/UDP options.

## 4. Add controlled network conditions

Use the natural LAN latency for the first interaction. For controlled trials,
the supplied script shapes the two ends of the evaluation container's veth
pair. Run on the **Linux server**, from the repository root:

```bash
sudo modprobe sch_netem
sudo env VERO_CONTAINER_NAME=vero-phone-ae \
  bash scripts/wsl/tc_network.sh apply 100 32 0
sudo env VERO_CONTAINER_NAME=vero-phone-ae \
  bash scripts/wsl/tc_network.sh status
```

The arguments are **Mbps per direction, added RTT in ms, and loss percent per
direction**. This example limits each direction to 100 Mbps and adds 16 ms
one-way delay at each end. The path's total RTT also includes the existing
LAN delay. The phone-to-host ping above bypasses the container veth and will
not report this added delay. Retain `tc` status with each run.

Use the same rate, added delay and loss for Vero and video. For video, set
its encoder target to 90% of the link rate: 90, 45 and 18 Mbps for 100, 50 and
20 Mbps links. A software encoder may emit less than its requested bitrate;
save the actual stream statistics. The [video guide](VIDEO_BASELINE.md)
provides the commands for its separate container.

After a manual trial, remove the script's shaping:

```bash
sudo env VERO_CONTAINER_NAME=vero-phone-ae \
  bash scripts/wsl/tc_network.sh clear
```

The [automated sweeps](EXPERIMENTS.md#experiments-45-bandwidth-and-packet-loss)
apply, record and clear these conditions for each experiment. The script
changes the selected container's veth pair; it does not shape the router or
other clients on the LAN.
