#!/usr/bin/env python3
"""Download, verify, and join the Vero Android image from GitHub Releases."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from urllib.request import Request, urlopen

from image_bundle import BUFFER_SIZE, join_archive, sha256_file

DEFAULT_REPO = "lluviasnow/vero-nsdi27-artifact"
DEFAULT_TAG = "ae-runtime-2026-12-18"


def credential() -> str | None:
    for key in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(key):
            return os.environ[key]
    for command, input_text in ((["gh", "auth", "token"], None),
                                (["git", "-c", "credential.interactive=never", "credential", "fill"],
                                 "protocol=https\nhost=github.com\n\n")):
        try:
            result = subprocess.run(command, input=input_text, text=True, capture_output=True,
                                    timeout=15, check=False)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
        if result.returncode:
            continue
        if command[0] == "gh":
            return result.stdout.strip()
        for line in result.stdout.splitlines():
            if line.startswith("password="):
                return line.removeprefix("password=")
    return None


def request(url: str, token: str | None, binary: bool = False):
    headers = {
        "User-Agent": "vero-artifact-fetch-runtime",
        "Accept": "application/octet-stream" if binary else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urlopen(Request(url, headers=headers), timeout=180)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", default=DEFAULT_REPO)
    parser.add_argument("--tag", default=DEFAULT_TAG)
    parser.add_argument("--manifest", type=Path,
                        default=Path(__file__).resolve().parent.parent / "image-parts.json")
    parser.add_argument("--output-dir", type=Path, default=Path("runtime"))
    parser.add_argument("--no-join", action="store_true", help="Only fetch the checked parts")
    parser.add_argument("--authenticated", action="store_true",
                        help="Opt in to GH_TOKEN/GITHUB_TOKEN or a local GitHub login")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    token = credential() if args.authenticated else None
    if args.authenticated and not token:
        parser.error("Authentication requested, but no GitHub credential is available")
    url = f"https://api.github.com/repos/{args.repository}/releases/tags/{args.tag}"
    with request(url, token) as response:
        release = json.load(response)
    assets = {asset["name"]: asset for asset in release["assets"]}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for part in manifest["parts"]:
        name = part["name"]
        if name not in assets:
            raise SystemExit(f"Release is missing {name}")
        path = args.output_dir / name
        if path.is_file() and path.stat().st_size == part["size_bytes"] and sha256_file(path) == part["sha256"]:
            print(f"Already verified {name}", flush=True)
            continue
        temporary = path.with_suffix(path.suffix + ".download")
        digest = hashlib.sha256()
        count = 0
        asset_url = assets[name]["url"] if token else assets[name]["browser_download_url"]
        with request(asset_url, token, binary=True) as source, temporary.open("wb") as target:
            while chunk := source.read(BUFFER_SIZE):
                target.write(chunk)
                digest.update(chunk)
                count += len(chunk)
        if count != part["size_bytes"] or digest.hexdigest() != part["sha256"]:
            temporary.unlink()
            raise SystemExit(f"Downloaded part verification failed: {name}")
        temporary.replace(path)
        print(f"Downloaded and verified {name}", flush=True)
    if not args.no_join:
        archive = args.output_dir / manifest["archive_name"]
        if archive.is_file() and archive.stat().st_size == manifest["archive_size_bytes"] and sha256_file(archive) == manifest["archive_sha256"]:
            print(f"Already verified {archive}")
        else:
            join_archive(args.manifest, args.output_dir, archive)
        print(f"Set VERO_IMAGE_TAR={archive.resolve()} before starting the server.")


if __name__ == "__main__":
    main()
