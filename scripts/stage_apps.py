#!/usr/bin/env python3
"""Copy identified local APKs to a reviewer-style runtime directory."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(8 * 1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local_plan", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    apps = json.loads(args.local_plan.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for app in apps:
        source = Path(app["local_apk_path"])
        target = args.output_dir / app["apk_filename"]
        if not target.is_file() or sha256(target) != app["apk_sha256"]:
            shutil.copyfile(source, target)
        if sha256(target) != app["apk_sha256"]:
            raise SystemExit(f"APK verification failed: {target}")
        print(f"{app['slug']}: verified {target}", flush=True)


if __name__ == "__main__":
    main()
