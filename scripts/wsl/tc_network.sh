#!/usr/bin/env bash
set -euo pipefail

# Shape only the two sides of the Vero Docker veth pair. This leaves the WSL
# host interface and unrelated containers untouched.
[[ $(id -u) -eq 0 ]] || { echo 'Run as root' >&2; exit 1; }
action=${1:-status}
name=${VERO_CONTAINER_NAME:-vero-ae}
[[ $name =~ ^[a-zA-Z0-9][a-zA-Z0-9_.-]*$ ]] || exit 1
state="/run/vero-ae-${name}.tc"

container_pid=$(docker inspect -f '{{.State.Pid}}' "$name")
[[ $container_pid =~ ^[0-9]+$ && $container_pid -gt 0 ]] || { echo 'Container not running' >&2; exit 1; }
link_info=$(nsenter -t "$container_pid" -n ip -o link show eth0)
[[ $link_info =~ ^([0-9]+):[[:space:]]+eth0@if([0-9]+): ]] || {
    echo "Unexpected container eth0 link: $link_info" >&2; exit 1;
}
container_index=${BASH_REMATCH[1]}
peer_index=${BASH_REMATCH[2]}
host_dev=''
for path in /sys/class/net/*; do
    [[ $(cat "$path/ifindex") == "$peer_index" ]] && host_dev=${path##*/} && break
done
[[ $host_dev == veth* ]] || { echo "Refusing non-veth interface: $host_dev" >&2; exit 1; }
host_link=$(ip -o link show "$host_dev")
[[ $host_link == *"@if$container_index:"* ]] || {
    echo "Docker veth peer mismatch: $host_link" >&2; exit 1;
}

show() {
    echo "container=$name host_veth=$host_dev"
    tc -s qdisc show dev "$host_dev"
    nsenter -t "$container_pid" -n tc -s qdisc show dev eth0
}

clear_owned() {
    # /run is cleared when WSL restarts, while Docker can retain the veth
    # qdiscs. The pair and our reserved handles are checked before removal.
    if [[ $(tc qdisc show dev "$host_dev") == qdisc\ netem\ 2:* ]]; then tc qdisc del dev "$host_dev" root; fi
    if [[ $(nsenter -t "$container_pid" -n tc qdisc show dev eth0) == qdisc\ netem\ 3:* ]]; then
        nsenter -t "$container_pid" -n tc qdisc del dev eth0 root
    fi
    rm -f "$state"
}

case "$action" in
    status) show ;;
    clear) clear_owned; show ;;
    apply)
        rate=${2:-100}; rtt=${3:-32}; loss=${4:-0}
        [[ $rate =~ ^[0-9]+$ ]] && ((rate >= 1 && rate <= 100000)) || { echo 'rate must be integer Mbps' >&2; exit 1; }
        [[ $rtt =~ ^[0-9]+$ ]] && ((rtt >= 0 && rtt <= 10000)) || { echo 'RTT must be integer ms' >&2; exit 1; }
        [[ $loss =~ ^([0-9]+)(\.[0-9]+)?$ ]] || { echo 'loss must be a percentage number' >&2; exit 1; }
        awk -v x="$loss" 'BEGIN { exit (x >= 0 && x <= 100) ? 0 : 1 }' || exit 1
        clear_owned
        # Refuse to overwrite a qdisc installed by someone else.
        for spec in "$host_dev" eth0; do
            if [[ $spec == eth0 ]]; then qdisc=$(nsenter -t "$container_pid" -n tc qdisc show dev eth0); else qdisc=$(tc qdisc show dev "$spec"); fi
            [[ $qdisc == qdisc\ noqueue* || $qdisc == qdisc\ fq_codel* ]] || {
                echo "Existing qdisc on $spec: $qdisc" >&2; exit 1;
            }
        done
        half=$(awk -v x="$rtt" 'BEGIN { printf "%.1f", x/2 }')
        tc qdisc add dev "$host_dev" root handle 2: netem rate "${rate}mbit" delay "${half}ms" loss "${loss}%"
        if ! nsenter -t "$container_pid" -n tc qdisc add dev eth0 root handle 3: netem rate "${rate}mbit" delay "${half}ms" loss "${loss}%"; then
            tc qdisc del dev "$host_dev" root
            exit 1
        fi
        printf '%s %s\n' "$host_dev" "$container_pid" > "$state"
        show
        ;;
    *) echo 'usage: tc_network.sh {status|apply Mbps RTTms LossPercent|clear}' >&2; exit 2 ;;
esac
