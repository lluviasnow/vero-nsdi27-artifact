#!/usr/bin/env bash
set -euo pipefail

# WSL custom kernels often omit CONFIG_NET_SCH_NETEM. Build only its module
# against the *running* kernel's already configured source tree.
[[ $(id -u) -eq 0 ]] || { echo 'Run as root' >&2; exit 1; }
if [[ -r /proc/config.gz ]] && zcat /proc/config.gz | grep -q '^CONFIG_NET_SCH_NETEM=y$'; then exit 0; fi
if modprobe sch_netem 2>/dev/null; then exit 0; fi

tree=${VERO_KERNEL_TREE:?Set VERO_KERNEL_TREE to the prepared source tree for the running WSL kernel}
[[ -f $tree/.config && -f $tree/Module.symvers && -f $tree/net/sched/sch_netem.c ]] || {
    echo 'Matching prepared kernel tree required (set VERO_KERNEL_TREE)' >&2; exit 1;
}
expected=$(make -s -C "$tree" kernelrelease)
actual=$(uname -r)
if [[ $expected != "$actual" ]]; then
    local_suffix=${actual#"$expected"}
    [[ $local_suffix == + ]] || { echo "Kernel mismatch: source=$expected running=$actual" >&2; exit 1; }
    expected=$(make -s -C "$tree" LOCALVERSION=+ kernelrelease)
    build_flags=(LOCALVERSION=+)
else
    build_flags=()
fi
[[ $expected == "$actual" ]] || { echo "Kernel mismatch: source=$expected running=$actual" >&2; exit 1; }

build=/var/tmp/vero-ae-sch-netem-$actual
mkdir -p "$build"
cp "$tree/net/sched/sch_netem.c" "$build/sch_netem.c"
printf 'obj-m += sch_netem.o\n' > "$build/Makefile"
make -C "$tree" "${build_flags[@]}" M="$build" modules -j2
install -D -m 0644 "$build/sch_netem.ko" "/lib/modules/$actual/extra/sch_netem.ko"
depmod -a "$actual"
modprobe sch_netem
modinfo sch_netem | grep -E 'filename:|vermagic:'
