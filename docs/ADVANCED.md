# Advanced evaluation

## Matched fidelity and latency

The visual guide provides a qualitative comparison. Table 3 reproduction needs
the same renderer configuration, model, viewport, pixel format and deterministic
pose in an uncompressed reference capture and in each received frame. Save a
manifest mapping every source frame to its output frame. Dynamic streams need
timestamps or frame IDs for alignment. Match scaling, crops and letterboxing,
then use FFmpeg's PSNR/SSIM filters or libvmaf with the
exact reference/output mapping. Collect and retain these aligned captures
alongside the metric output.

For motion-to-photon latency, film the input and display together, identify the
input onset and first corresponding visible response, and preserve per-trial
frame annotations. Use a 2000 FPS camera and record its frame period with
the latency calculation.

## Multiple sessions

Provision one independently addressed container per application session, one
client per session, distinct data volumes, and nonconflicting ports. For example,
after the default session, the existing launcher accepts:

```bash
sudo env VERO_CONTAINER_NAME=vero-session2 \
  VERO_DATA_DIR=/var/lib/vero-ae/session2 \
  VERO_ADB_PORT=26655 VERO_COMMAND_PORT=29090 VERO_INPUT_PORT=29080 \
  VERO_BIND_ADDRESS=0.0.0.0 bash scripts/wsl/start_server.sh
python3 scripts/start_workload.py --server 127.0.0.1:26655
```

Connect the second phone to `SERVER_LAN_IP:29090`; its input port is 29080.
Run `measure.py` per client/server serial into distinct directories, with
overlapping collection windows. Save host CPU/GPU/memory utilization and the
exact number of active clients. Use `VERO_CONTAINER_NAME` when applying `tc`
to each session. Independent per-container 100 Mbps limits are not a shared
100 Mbps bottleneck; record the topology and aggregate link capacity.

Figure 12 concerns 1–8 concurrent clients. The three-server experiment with
30 virtual clients is a separate extension in Section 8.4. Both need matched
video baselines and coordinated sampling. Use independently collected session
records to evaluate scaling.

## Component and device studies

Client/device changes can reuse the measurement collector. CPU and memory can
be recorded with platform tools alongside it. Power needs an appropriate phone
measurement setup. Rebuilding the client is documented in
[SOURCE_SNAPSHOT.md](SOURCE_SNAPSHOT.md).

Component experiments require separately built variants that disable one
mechanism at a time while keeping the other settings identical. Collect paired
runs for each variant.
