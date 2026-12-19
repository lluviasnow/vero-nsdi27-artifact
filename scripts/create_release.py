#!/usr/bin/env python3
"""Create a GitHub prerelease using GH_TOKEN."""

import argparse
import json
import os
from urllib.request import Request, urlopen


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("title")
    parser.add_argument("body")
    parser.add_argument("--repository", default="lluviasnow/vero-nsdi27-artifact")
    args = parser.parse_args()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GH_TOKEN or GITHUB_TOKEN in the process environment")
    payload = json.dumps({"tag_name": args.tag, "name": args.title, "body": args.body,
                          "draft": False, "prerelease": True}).encode("utf-8")
    req = Request(f"https://api.github.com/repos/{args.repository}/releases", data=payload,
                  headers={"Authorization": f"Bearer {token}",
                           "Accept": "application/vnd.github+json",
                           "X-GitHub-Api-Version": "2022-11-28",
                           "Content-Type": "application/json",
                           "User-Agent": "vero-artifact-release"}, method="POST")
    with urlopen(req, timeout=60) as response:
        release = json.load(response)
    print(f"release id={release['id']} url={release['html_url']}")


if __name__ == "__main__":
    main()
