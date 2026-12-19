# Building Vero

Use the prebuilt client and Android image for evaluation, or build the Android
client to change its graphics execution and measurement code.

## Components

| Component | Location | Distribution |
|---|---|---|
| Android client | `source/client/` | Java UI, native graphics library and bundled dependencies |
| Android runtime | Runtime release | Complete prebuilt Android container image |
| CAD workload | `apps/prismcad-demo.apk` | APK with rotation, zoom and automatic motion |
| Android video receiver | `source/android-video/` | H.264 receiver and paired capture server; [build instructions](ANDROID_VIDEO.md#source-and-build) |

APK hashes are in [binary-manifest.json](../binary-manifest.json). The Android
image ID and archive checksum are in [image-manifest.json](../image-manifest.json).
Use the Android image to run the server.

## Android client

Install JDK 17 or 21, Android SDK platform 34, NDK **25.1.8937393**, and
CMake **3.22.1**. These NDK and CMake versions are pinned in Gradle. Set `JAVA_HOME` and `ANDROID_HOME` to those installations.
The project includes Gradle 8.13 and Android Gradle Plugin 8.3.1.

On Linux, from the repository root:

```bash
cd source/client
bash gradlew --max-workers=2 assembleDebug
```

On Windows PowerShell:

```powershell
Set-Location source/client
.\gradlew.bat --max-workers=2 assembleDebug
```

The APK is written to `app/build/outputs/apk/debug/app-debug.apk`. Gradle
retrieves dependencies on the first build. Use `--offline` only when those
dependencies are already cached. Native dependencies are included under
`app/src/main/cpp/`.

Install the resulting APK on the client and reconnect to the server. Keep
its SHA-256 with any measurements collected using that build. APK identities
are listed in [binary-manifest.json](../binary-manifest.json).

## Measurement instrumentation

The client can log monotonic timestamps after remote-app swap completion.
`scripts/measure.py` enables this instrumentation during a sample and restores
the previous setting afterward. See [measurement definitions](EXPERIMENTS.md)
for the metric, per-surface analysis and output format.

Keep the artifact revision and build toolchain with the APK checksum for each build.
