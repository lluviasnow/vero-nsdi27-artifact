"""Sweep network conditions on a connected Vero client (Linux or WSL host).

Requires a dedicated evaluation container; clears shaping on completion/failure.
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--client", required=True)
    p.add_argument("--server", default="127.0.0.1:26555")
    p.add_argument("--container", default="vero-ae")
    p.add_argument("--wsl", help="WSL distribution when running Python on Windows")
    p.add_argument("--package", default="com.example.prismcad")
    p.add_argument("--scene", required=True)
    p.add_argument("--sweep", choices=["bandwidth", "loss"], default="bandwidth")
    p.add_argument("--points", default="", help="Comma-separated bandwidths or loss percentages")
    p.add_argument("--seconds", type=int, default=30)
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--cooldown", type=int, default=5)
    p.add_argument("--rtt-ms", type=int, default=32)
    p.add_argument("--output", type=Path, default=Path("runs")/f"sweep-{datetime.now():%Y%m%d-%H%M%S}")
    a = p.parse_args()
    import re
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", a.container):
        p.error("invalid container")
    points = [float(x) for x in (a.points or ("100,50,20" if a.sweep=="bandwidth" else "0,0.1,1")).split(",")]
    if a.repeats<1 or a.cooldown<0 or a.rtt_ms<0 or not 3<=a.seconds<=3600:
        p.error("invalid duration/repeat settings")
    if any(not (1<=x<=100000 and x.is_integer() if a.sweep=="bandwidth" else 0<=x<=100) for x in points):
        p.error("invalid network points")
    a.output.mkdir(parents=True, exist_ok=False)
    script = (ROOT / "scripts/wsl/tc_network.sh").as_posix()
    if a.wsl:
        script = "/mnt/"+script[0].lower()+script[2:]
        prefix = ["wsl.exe", "-d", a.wsl, "-u", "root", "--", "env"]
    else:
        prefix = ["sudo", "env"]
    def tc(*args):
        r = subprocess.run(prefix+["VERO_CONTAINER_NAME="+a.container, "bash", script, *map(str,args)],
                           capture_output=True, timeout=60)
        if r.returncode:
            raise RuntimeError(r.stderr.decode("utf-8", errors="replace"))
        return r.stdout.decode("utf-8", errors="replace")
    results = []
    try:
        for point in points:
            mbps, loss = (int(point),0) if a.sweep=="bandwidth" else (100,point)
            for repeat in range(a.repeats):
                name = f"{a.sweep}-{point:g}-r{repeat+1}"
                profile = tc("apply",mbps,a.rtt_ms,loss)
                time.sleep(a.cooldown)
                out = a.output/name
                code = subprocess.call([sys.executable,str(ROOT/"scripts/measure.py"),"--client",a.client,
                    "--server",a.server,"--package",a.package,"--scene",a.scene,"--seconds",str(a.seconds),
                    "--mbps",str(mbps),"--rtt-ms",str(a.rtt_ms),"--loss-percent",str(loss),"--output",str(out)])
                out.mkdir(exist_ok=True)
                (out/"tc-before.txt").write_text(profile,encoding="utf-8")
                (out/"tc-after.txt").write_text(tc("status"),encoding="utf-8")
                results.append({"run":name,"exit_code":code})
                if code:
                    raise RuntimeError(f"Measurement failed with exit code {code}. Output directory: {out}")
    finally:
        (a.output/"sweep.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
        (a.output/"tc-cleared.txt").write_text(tc("clear"),encoding="utf-8")


if __name__=="__main__":
    main()
