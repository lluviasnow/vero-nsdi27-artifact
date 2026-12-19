"""Ping from the actual Android client. Optional iperf3 must run on that phone."""
import argparse
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--client",required=True)
    p.add_argument("--host",required=True,help="Server LAN IP")
    p.add_argument("--iperf",help="Executable path of a user-installed Android iperf3")
    p.add_argument("--output",type=Path,default=Path("runs")/f"network-{datetime.now():%Y%m%d-%H%M%S}")
    a=p.parse_args()
    if not re.fullmatch(r"[\w.:-]+",a.host): p.error("invalid host")
    if a.iperf and not re.fullmatch(r"[/\w.-]+",a.iperf): p.error("invalid executable path")
    a.output.mkdir(parents=True,exist_ok=False)
    def run(name,args):
        r=subprocess.run(["adb","-s",a.client,"shell",*args],capture_output=True,text=True,timeout=90)
        (a.output/name).write_text(r.stdout+r.stderr,encoding="utf-8")
        return r
    r=run("ping.txt",["ping","-c","20","-W","2",a.host])
    stats=re.search(r"=\s*([\d.]+)/([\d.]+)/([\d.]+)(?:/([\d.]+))?",r.stdout)
    loss=re.search(r"([\d.]+)% packet loss",r.stdout)
    result={"target":a.host,"client":a.client,"ping_loss_percent":float(loss[1]) if loss else None,
            "rtt_min_avg_max_mdev_ms":[float(v) if v else None for v in stats.groups()] if stats else None,
            "tcp_upload_mbps":None,"tcp_download_mbps":None,
            "udp_scope":"10 Mbps UDP probes; receiver jitter and loss are recorded in the probe JSON."}
    if a.iperf:
        for direction,flags in [("upload",[]),("download",["-R"])]:
            r=run("tcp-"+direction+".json",[a.iperf,"-c",a.host,"-t","10","-J",*flags])
            try:
                data=json.loads(r.stdout)
                result["tcp_"+direction+"_mbps"]=data["end"]["sum_received"]["bits_per_second"]/1e6
            except (ValueError,KeyError): pass
            run("udp-"+direction+".json",[a.iperf,"-c",a.host,"-u","-b","10M","-t","10","-J","--get-server-output",*flags])
    (a.output/"summary.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__": main()
