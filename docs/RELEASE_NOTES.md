# Downloads

Use [GitHub Releases](https://github.com/lluviasnow/vero-nsdi27-artifact/releases)
for the Android runtime and interactive workloads.

## Android runtime

```bash
python3 scripts/fetch_runtime.py --output-dir runtime/image
```

The downloader verifies each image part, reconstructs `cloudroid.tar` and
checks the complete archive against [image-parts.json](../image-parts.json).
Follow [Linux setup](PHYSICAL_ANDROID.md) or [Windows/WSL setup](WINDOWS_WSL.md)
to start the server.

## Workloads

```bash
python3 scripts/fetch_apps.py
```

The [workload catalog](../apps/public-workloads.json) lists package names,
launchers and APK checksums. Use `--slugs` to select an application. Obtain
commercial applications and their assets through their publishers.

Retain the license notices supplied with each component. See the
[build guide](SOURCE_SNAPSHOT.md) for the client and the
[evaluation guide](EXPERIMENT_COVERAGE.md) for measurement procedures.
