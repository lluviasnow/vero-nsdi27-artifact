#!/usr/bin/env python3
"""Split or reassemble the Vero Docker image without loading it into memory."""

import argparse
import hashlib
import json
from pathlib import Path

BUFFER_SIZE = 8 * 1024 * 1024
DEFAULT_PART_SIZE = 1_000_000_000  # Every GitHub release asset must be < 2 GiB.


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(BUFFER_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def split_archive(archive: Path, output_dir: Path, expected_sha: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    whole_hash = hashlib.sha256()
    parts = []
    with archive.open("rb") as source:
        index = 1
        while True:
            name = f"{archive.name}.part{index:03d}"
            target = output_dir / name
            count = 0
            part_hash = hashlib.sha256()
            with target.open("wb") as destination:
                while count < DEFAULT_PART_SIZE:
                    chunk = source.read(min(BUFFER_SIZE, DEFAULT_PART_SIZE - count))
                    if not chunk:
                        break
                    destination.write(chunk)
                    whole_hash.update(chunk)
                    part_hash.update(chunk)
                    count += len(chunk)
            if count == 0:
                target.unlink()
                break
            parts.append({"name": name, "size_bytes": count, "sha256": part_hash.hexdigest()})
            print(f"{name}: {count} bytes, sha256 {part_hash.hexdigest()}", flush=True)
            index += 1
    actual = whole_hash.hexdigest()
    if actual != expected_sha.lower():
        raise SystemExit(f"Archive SHA-256 mismatch: expected {expected_sha}, got {actual}")
    manifest = {
        "archive_name": archive.name,
        "archive_size_bytes": archive.stat().st_size,
        "archive_sha256": actual,
        "part_size_bytes": DEFAULT_PART_SIZE,
        "parts": parts,
    }
    (output_dir / "image-parts.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def join_archive(manifest_path: Path, part_dir: Path, output: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for part in manifest["parts"]:
        path = part_dir / part["name"]
        if not path.is_file() or path.stat().st_size != part["size_bytes"]:
            raise SystemExit(f"Missing or wrong size: {path}")
        if sha256_file(path) != part["sha256"]:
            raise SystemExit(f"Part SHA-256 mismatch: {path}")
    output.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with output.open("wb") as destination:
        for part in manifest["parts"]:
            with (part_dir / part["name"]).open("rb") as source:
                while chunk := source.read(BUFFER_SIZE):
                    destination.write(chunk)
                    digest.update(chunk)
    if output.stat().st_size != manifest["archive_size_bytes"] or digest.hexdigest() != manifest["archive_sha256"]:
        output.unlink()
        raise SystemExit("Reassembled archive verification failed")
    print(f"Verified {output}: sha256 {digest.hexdigest()}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    split = commands.add_parser("split")
    split.add_argument("archive", type=Path)
    split.add_argument("output_dir", type=Path)
    split.add_argument("--expected-sha", required=True)
    join = commands.add_parser("join")
    join.add_argument("manifest", type=Path)
    join.add_argument("part_dir", type=Path)
    join.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "split":
        split_archive(args.archive, args.output_dir, args.expected_sha)
    else:
        join_archive(args.manifest, args.part_dir, args.output)


if __name__ == "__main__":
    main()
