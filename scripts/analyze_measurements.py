"""Analyze collected measurements and write a CSV summary within runs/."""
import argparse
import csv
import json
from pathlib import Path
from measure import analyze


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    a=p.parse_args()
    rows=[]
    for config in sorted(a.directory.rglob("config.json")):
        c=json.loads(config.read_text(encoding="utf-8"))
        if c.get("schema")!="vero.measure.v1":
            continue
        s=analyze(config.parent)
        if s["status"] != "measured":
            print(f"Skipping {config.parent}: {s['status']}")
            continue
        for surface,g in s["surfaces"].items():
            rows.append({"run":str(config.parent),"scene":s["scene"],"surface":surface,
                         **(s["configured_network"] or {}),**g,**s["network"]})
    if not rows:
        raise SystemExit("No fresh frame samples found")
    with (a.directory/"measurements.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(a.directory/"measurements.csv")


if __name__=="__main__": main()
