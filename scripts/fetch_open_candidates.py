#!/usr/bin/env python3
"""Fetch hash-pinned upstream F-Droid APKs used in local app screening."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen

APPS = {
    "open-golf-original": (
        "https://f-droid.org/repo/me.mgerdes.open_golf_1.apk",
        "open-golf-fdroid.apk", 76716335,
        "70cccce31cb2319d41389451b98bff3158a54ee628bf504a743ce642dda871bb"),
    "3d-model-viewer": (
        "https://f-droid.org/repo/org.andresoviedo.dddmodel2_36.apk",
        "3d-model-viewer-fdroid-4.1.1.apk", 12627975,
        "5bd321f86ca6b35366def6329ac50630886b03af53f0106ab53b7892ffdca6ec"),
    "lato-original": (
        "https://f-droid.org/repo/ardash.lato_1001006.apk",
        "lato-fdroid.apk", 9632467,
        "e3f952792b892d0a7a058d942c86fc82f6b7f25ffe347a210108da9264c16aee"),
    "godot-original": (
        "https://raw.githubusercontent.com/CristianoSimao/Godot-3D-Benchmark-for-Mobile-Phones/main/Exported/Godot%203D%20Benchmark%20for%20Mobile.apk",
        "godot-3d-benchmark.apk", 13066171,
        "4136dd73666a0a48b3fd360e5f26528d67484a0f27ce1aa6f1a39a4bf489330b"),
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slugs", default="3d-model-viewer,lato-original",
                        help="Comma-separated names; options: " + ", ".join(APPS))
    parser.add_argument("--output-dir", type=Path, default=Path("runtime/apps"))
    args = parser.parse_args()
    selected = args.slugs.split(",")
    unknown = set(selected) - set(APPS)
    if unknown:
        parser.error("Unknown slugs: " + ", ".join(sorted(unknown)))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for slug in selected:
        url, name, size, digest = APPS[slug]
        path = args.output_dir / name
        if path.is_file() and path.stat().st_size == size and sha256(path) == digest:
            print(f"Already verified {slug}: {path}", flush=True)
            continue
        temporary = path.with_suffix(".apk.download")
        request = Request(url, headers={"User-Agent": "vero-artifact-open-app-fetcher"})
        with urlopen(request, timeout=180) as source, temporary.open("wb") as target:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                target.write(chunk)
        if temporary.stat().st_size != size or sha256(temporary) != digest:
            temporary.unlink(missing_ok=True)
            raise SystemExit(f"Upstream size or SHA-256 mismatch: {slug}")
        temporary.replace(path)
        print(f"Downloaded and verified {slug}: {path}", flush=True)


if __name__ == "__main__":
    main()
