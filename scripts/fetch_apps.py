#!/usr/bin/env python3
"""Fetch SHA-256 checked APKs from the public AE workload release."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from fetch_runtime import credential, request
from image_bundle import BUFFER_SIZE, sha256_file


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default="lluviasnow/vero-nsdi27-artifact")
    parser.add_argument("--tag", default="ae-workloads-2026-12-18")
    parser.add_argument("--catalog", type=Path,
                        default=Path(__file__).resolve().parent.parent / "apps" / "public-workloads.json")
    parser.add_argument("--output-dir", type=Path, default=Path("runtime/apps"))
    parser.add_argument("--slugs", help="Comma-separated subset; default is every catalogued app")
    parser.add_argument("--authenticated", action="store_true",
                        help="Opt in to GH_TOKEN/GITHUB_TOKEN or a local GitHub login")
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    selected = set(args.slugs.split(",")) if args.slugs else None
    entries = catalog.get("apps", catalog.get("workloads", []))
    apps = [app for app in entries if selected is None or app["slug"] in selected]
    if selected and selected != {app["slug"] for app in apps}:
        raise SystemExit(f"Unknown app slugs: {sorted(selected - {app['slug'] for app in apps})}")
    if not apps:
        raise SystemExit("No APKs selected")
    token = credential() if args.authenticated else None
    if args.authenticated and not token:
        parser.error("Authentication requested, but no GitHub credential is available")
    with request(f"https://api.github.com/repos/{args.repository}/releases/tags/{args.tag}", token) as response:
        release = json.load(response)
    assets = {asset["name"]: asset for asset in release["assets"]}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for app in apps:
        name = app["apk_filename"]
        if name not in assets:
            raise SystemExit(f"{name} is not distributed in this release. "
                             "Obtain commercial applications separately; "
                             "see apps/public-workloads.json for downloadable workloads.")
        path = args.output_dir / name
        if path.is_file() and path.stat().st_size == app["apk_size_bytes"] and sha256_file(path) == app["apk_sha256"]:
            print(f"Already verified {app['slug']}", flush=True)
            continue
        temporary = path.with_suffix(".apk.download")
        digest = hashlib.sha256()
        count = 0
        asset_url = assets[name]["url"] if token else assets[name]["browser_download_url"]
        with request(asset_url, token, binary=True) as source, temporary.open("wb") as target:
            while chunk := source.read(BUFFER_SIZE):
                target.write(chunk)
                digest.update(chunk)
                count += len(chunk)
        if count != app["apk_size_bytes"] or digest.hexdigest() != app["apk_sha256"]:
            temporary.unlink(missing_ok=True)
            raise SystemExit(f"Checksum or size mismatch: {name}")
        temporary.replace(path)
        print(f"Downloaded and verified {app['slug']}", flush=True)


if __name__ == "__main__":
    main()
