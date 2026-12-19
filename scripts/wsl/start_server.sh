#!/usr/bin/env bash
set -euo pipefail

# Run as root inside Ubuntu/WSL or a Linux server. No ports other than the
# Vero command/input ports need to be exposed to the client.
[[ $(id -u) -eq 0 ]] || { echo 'Run as root' >&2; exit 1; }

name=${VERO_CONTAINER_NAME:-vero-ae}
image=${VERO_IMAGE:-yoda117/cloudroid-11-hdn:latest}
expected_id=${VERO_IMAGE_ID:-sha256:413e857dea7f3eb23f66a928fa5a374b6b85bffaa65871a98f169f8314a28759}
expected_tar_sha256=c493e2bdd9e1e5a88a3ab5ff4fe7441219c2a28a4385effdf2c795f7afc7ce03
data_dir=${VERO_DATA_DIR:-/var/lib/vero-ae/android-data}
bind_address=${VERO_BIND_ADDRESS:-127.0.0.1}
adb_port=${VERO_ADB_PORT:-26555}
command_port=${VERO_COMMAND_PORT:-28890}
input_port=${VERO_INPUT_PORT:-28880}

[[ $name =~ ^[a-zA-Z0-9][a-zA-Z0-9_.-]*$ ]] || { echo 'Invalid container name' >&2; exit 1; }
[[ $bind_address == 127.0.0.1 || $bind_address == 0.0.0.0 ]] || { echo 'Invalid bind address' >&2; exit 1; }
for port in "$adb_port" "$command_port" "$input_port"; do
    [[ $port =~ ^[0-9]{2,5}$ ]] && ((port >= 1024 && port <= 65535)) || { echo "Invalid port: $port" >&2; exit 1; }
done
((command_port - input_port == 10)) || { echo 'Vero client requires command port = input port + 10' >&2; exit 1; }

if ! docker info >/dev/null 2>&1; then
    if command -v service >/dev/null; then service docker start >/dev/null; fi
    for _ in {1..20}; do docker info >/dev/null 2>&1 && break; sleep 1; done
    docker info >/dev/null
fi

mkdir -p /dev/binderfs
mountpoint -q /dev/binderfs || mount -t binder binder /dev/binderfs

if ! docker image inspect "$image" >/dev/null 2>&1; then
    [[ -n ${VERO_IMAGE_TAR:-} && -r $VERO_IMAGE_TAR ]] || {
        echo "Missing $image. Set VERO_IMAGE_TAR to the Vero Android image tar." >&2
        exit 1
    }
    actual_tar_sha256=$(sha256sum "$VERO_IMAGE_TAR" | cut -d ' ' -f 1)
    [[ $actual_tar_sha256 == "$expected_tar_sha256" ]] || {
        echo "Image archive SHA-256 mismatch: $actual_tar_sha256" >&2; exit 1;
    }
    docker load -i "$VERO_IMAGE_TAR"
    docker image inspect "$image" >/dev/null
fi
actual_id=$(docker image inspect -f '{{.Id}}' "$image")
[[ $actual_id == "$expected_id" ]] || { echo "Wrong image ID: $actual_id" >&2; exit 1; }

if docker container inspect "$name" >/dev/null 2>&1; then
    existing_id=$(docker inspect -f '{{.Image}}' "$name")
    [[ $existing_id == "$actual_id" ]] || { echo "Existing $name uses another image" >&2; exit 1; }
    docker start "$name" >/dev/null
else
    mkdir -p "$data_dir"
    docker run -d --privileged --name "$name" \
        -v "$data_dir:/data" \
        -p "127.0.0.1:$adb_port:5555" \
        -p "$bind_address:$command_port:8890" \
        -p "$bind_address:$input_port:8880" \
        "$image" \
        androidboot.redroid_width=1080 \
        androidboot.redroid_height=2160 \
        androidboot.use_memfd=1 \
        androidboot.redroid_fps=120 \
        androidboot.redroid_gpu_mode=auto >/dev/null
fi

for spec in "5555/tcp|127.0.0.1:$adb_port" "8890/tcp|$bind_address:$command_port" "8880/tcp|$bind_address:$input_port"; do
    container_port=${spec%%|*}
    host_binding=${spec#*|}
    docker port "$name" "$container_port" | grep -Fxq "$host_binding" || {
        echo "Existing $name has wrong $container_port mapping (expected $host_binding)" >&2; exit 1;
    }
done

docker inspect -f 'name={{.Name}} id={{.Id}} running={{.State.Running}} ports={{json .NetworkSettings.Ports}}' "$name"
