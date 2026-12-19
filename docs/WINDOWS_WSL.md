# Windows + WSL2 local evaluation

Use Windows 11, WSL2 Ubuntu, Docker Engine inside Ubuntu, Python 3.10–3.12, Android
SDK platform-tools/emulator, and one configured Android client. The example
configuration uses a GTX 1660 Ti host; see [deployment configurations](REPRODUCIBILITY.md)
when comparing hardware.

## Prepare the host

Install WSL2 Ubuntu and Docker inside that distribution. The WSL kernel needs
Android binder/binderfs and `sch_netem`. Follow the
[redroid WSL guide](https://github.com/remote-android/redroid-doc/blob/master/deploy/wsl.md)
for binder. Check in Ubuntu:

```bash
sudo docker info
uname -r
ls /dev/*binder
sudo modprobe sch_netem
```

If only `sch_netem` is missing, `scripts/wsl/ensure_netem.sh` can build it when
a prepared kernel source tree exactly matches the running kernel. Set
`VERO_KERNEL_TREE=/path/to/matching/kernel-source` before invoking it. It cannot
substitute for installing a suitable kernel. Install/authorize an Android
client using [EMULATORS.md](EMULATORS.md), then in repository-root PowerShell:

```powershell
python -m venv .venv-win
.\.venv-win\Scripts\python.exe -m pip install -r requirements.txt
python scripts/fetch_runtime.py --output-dir runtime/image
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_local.ps1 `
  -Python .\.venv-win\Scripts\python.exe -RttMs 0
```

The script loads the existing runtime, starts `vero-ae`, installs CAD and the
client, connects to `10.0.2.2:28890` and records screenshots and transport
checks. `-RttMs 0` leaves out artificial latency for this first experience;
the script's default experimental profile is 100 Mbps / 32 ms / 0% loss.
It still caps bandwidth at 100 Mbps. To remove shaping completely:

```powershell
$veroWslScript = wsl -d Ubuntu -- wslpath -a (Resolve-Path scripts/wsl/tc_network.sh).Path
wsl -d Ubuntu -u root -- bash $veroWslScript.Trim() clear
```

`-FreshContainer` restarts
Android when changing native workloads; `-FreshEmulator` restarts only the
specified Google AVD. The window stays visible unless `-Headless` is requested.
Use `-EmulatorSerial`, `-Avd`, or `-BlissLog` for another client configuration.
The script refuses to start another emulator while one is already connected.

## New measurements and video

With CAD connected and visible:

```powershell
python scripts/sweep.py --wsl Ubuntu --container vero-ae --client emulator-5556 `
  --scene cad-static --sweep bandwidth --points 100,50,20 --seconds 30
```

See [measurement definitions](EXPERIMENTS.md). For the separate encoded-video
path, install official scrcpy and FFmpeg/FFprobe and follow
[VIDEO_BASELINE.md](VIDEO_BASELINE.md).

The WSL loopback mapping used by local emulators does not automatically make
the server reachable by a physical Wi-Fi phone. For a phone, prefer a native
Linux LAN server. Windows/WSL NAT forwarding and firewall configuration are
additional environment-specific steps; verify both 28890 and 28880 through
the Windows LAN address before attempting the phone connection.

Finish with `wsl -d Ubuntu -u root -- docker stop vero-ae` and
`adb -s emulator-5556 emu kill` when those are the sessions you started.
