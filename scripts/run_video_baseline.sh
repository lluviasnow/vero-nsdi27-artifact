#!/usr/bin/env bash
# Native Linux orchestration. Pass extra video_baseline.py arguments after --.
set -euo pipefail
cd "$(dirname "$0")/.."
export VERO_CONTAINER_NAME=vero-video-ae
export VERO_DATA_DIR=/var/lib/vero-ae/video-baseline-data
export VERO_ADB_PORT=26556 VERO_COMMAND_PORT=28990 VERO_INPUT_PORT=28980
out="${VERO_VIDEO_OUTPUT:-runs/video-$(date +%Y%m%d-%H%M%S)}"
rate="${VERO_VIDEO_MBPS:-100}"
rtt="${VERO_VIDEO_RTT_MS:-32}"
loss="${VERO_VIDEO_LOSS:-0}"
mkdir -p "$out"
sudo --preserve-env=VERO_CONTAINER_NAME,VERO_DATA_DIR,VERO_ADB_PORT,VERO_COMMAND_PORT,VERO_INPUT_PORT,VERO_IMAGE_TAR bash scripts/wsl/start_server.sh > "$out/container.txt"
tc_video() { sudo env VERO_CONTAINER_NAME=vero-video-ae bash scripts/wsl/tc_network.sh "$@"; }
trap 'tc_video status > "$out/tc-after.txt"; tc_video clear > "$out/tc-cleared.txt"' EXIT
sudo modprobe sch_netem
tc_video apply "$rate" "$rtt" "$loss" > "$out/tc-before.txt"
python3 scripts/video_baseline.py --mode external --network-configured --network-mbps "$rate" \
    --rtt-ms "$rtt" --loss-percent "$loss" --output "$out" "$@"
