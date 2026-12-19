#!/usr/bin/env python3
"""Record local APK identities before selecting evaluation workloads."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(8 * 1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def metadata(aapt: Path, apk: Path) -> dict:
    staged = None
    if not str(apk).isascii():
        # Some Windows aapt builds cannot open paths containing CJK characters.
        staged = tempfile.TemporaryDirectory(prefix="vero-apk-")
        safe_path = Path(staged.name) / "app.apk"
        shutil.copyfile(apk, safe_path)
    else:
        safe_path = apk
    try:
        result = subprocess.run([str(aapt), "dump", "badging", str(safe_path)], capture_output=True,
                                text=True, errors="replace", timeout=120, check=False)
    finally:
        if staged:
            staged.cleanup()
    if result.returncode:
        return {"error": result.stderr[:300]}
    text = result.stdout
    package = re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'", text, re.M)
    launcher = re.search(r"^launchable-activity: name='([^']+)'", text, re.M)
    native = re.search(r"^native-code: (.+)$", text, re.M)
    return {
        "package": package.group(1) if package else None,
        "version_code": package.group(2) if package else None,
        "version_name": package.group(3) if package else None,
        "launcher": launcher.group(1) if launcher else None,
        "native_code": native.group(1) if native else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aapt", type=Path, required=True)
    parser.add_argument("--root", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    apks = sorted({path.resolve() for root in args.root for path in root.rglob("*.apk")})
    rows = []
    for path in apks:
        row = {"path": str(path), "size_bytes": path.stat().st_size, "sha256": sha256(path)}
        row.update(metadata(args.aapt, path))
        rows.append(row)
        print(f"{path.name}: {row.get('package')} {row.get('version_name')} {row.get('native_code')}", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
