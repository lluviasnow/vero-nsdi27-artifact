#!/usr/bin/env python3
"""Verify local candidate APKs and upload missing ones to an AE prerelease."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from fetch_runtime import request
from image_bundle import sha256_file


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_id", type=int)
    parser.add_argument("--catalog", type=Path, default=Path("apps/public-workloads.json"))
    parser.add_argument("--apk-dir", type=Path, default=Path("runtime/apps"))
    parser.add_argument("--repository", default="lluviasnow/vero-nsdi27-artifact")
    args = parser.parse_args()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GH_TOKEN or GITHUB_TOKEN in the process environment")
    with request(f"https://api.github.com/repos/{args.repository}/releases/{args.release_id}", token) as response:
        release = json.load(response)
    assets = {asset["name"]: asset for asset in release["assets"]}
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    for app in catalog.get("apps", catalog.get("workloads", [])):
        name = app["apk_filename"]
        path = args.apk_dir / name
        if not path.is_file() or path.stat().st_size != app["apk_size_bytes"] or sha256_file(path) != app["apk_sha256"]:
            raise SystemExit(f"APK missing or checksum mismatch: {path}")
        asset = assets.get(name)
        if asset:
            if asset["size"] != app["apk_size_bytes"] or (
                    asset.get("digest") and asset["digest"] != f"sha256:{app['apk_sha256']}"):
                raise SystemExit(f"Existing asset has different content: {name}")
            print(f"Already uploaded {name}", flush=True)
            continue
        subprocess.run((sys.executable, str(Path(__file__).with_name("upload_release_asset.py")),
                        str(args.release_id), str(path), "--repository", args.repository), check=True)


if __name__ == "__main__":
    main()
