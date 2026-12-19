#!/usr/bin/env python3
"""Stream one release asset to GitHub without putting a token on the command line."""

import argparse
import http.client
import json
import os
from pathlib import Path
from urllib.parse import quote

CHUNK_SIZE = 8 * 1024 * 1024


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_id", type=int)
    parser.add_argument("file", type=Path)
    parser.add_argument("--repository", default="lluviasnow/vero-nsdi27-artifact")
    args = parser.parse_args()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GH_TOKEN or GITHUB_TOKEN in the process environment")
    size = args.file.stat().st_size
    path = f"/repos/{args.repository}/releases/{args.release_id}/assets?name={quote(args.file.name)}"
    conn = http.client.HTTPSConnection("uploads.github.com", timeout=1800)
    conn.putrequest("POST", path)
    conn.putheader("Authorization", f"Bearer {token}")
    conn.putheader("Accept", "application/vnd.github+json")
    conn.putheader("X-GitHub-Api-Version", "2022-11-28")
    conn.putheader("Content-Type", "application/octet-stream")
    conn.putheader("Content-Length", str(size))
    conn.endheaders()
    sent = 0
    next_report = 256 * 1024 * 1024
    with args.file.open("rb") as source:
        while chunk := source.read(CHUNK_SIZE):
            conn.send(chunk)
            sent += len(chunk)
            if sent >= next_report:
                print(f"{args.file.name}: sent {sent}/{size} bytes", flush=True)
                next_report += 256 * 1024 * 1024
    response = conn.getresponse()
    body = response.read().decode("utf-8", errors="replace")
    conn.close()
    if response.status != 201:
        raise SystemExit(f"GitHub upload returned HTTP {response.status}: {body[:500]}")
    asset = json.loads(body)
    print(f"uploaded {asset['name']} id={asset['id']} size={asset['size']} state={asset['state']}", flush=True)


if __name__ == "__main__":
    main()
