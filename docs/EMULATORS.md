# Alternative Android clients

Use a physical phone when available. Emulators are useful for functional
inspection, with performance depending on host GPU, virtualization, graphics
backend, display refresh and competing processes. Run one emulator at a time
on the host. Record the emulator configuration with each measurement.

## Performance and measurement

An emulator adds guest scheduling, graphics translation and a host compositor
to the client path. CPU/GPU load, thermal state, graphics backend and host
display refresh can all affect the result. Use an emulator to inspect rendering
and input when a phone is unavailable; use a physical device for the phone
performance experiments.

| Client | Display configuration | Timing records |
|---|---|---|
| Google Android Emulator, API 33 | The example application configuration has a single 60 Hz mode | Vero records remote-app swap completions; Android reports the display mode |
| Custom Bliss/QEMU | 720 × 1280 guest at 120 Hz; 540 × 960 host window | Measure remote-app swap completions and host-window presentation separately |
| Physical Android phone | Depends on the actual device and selected refresh mode | The paper used an Xperia 1 V at 120 Hz; compare devices using matched workload runs on each |

Record `adb shell wm size`, `adb shell dumpsys display`, the emulator's GPU
backend and host CPU/GPU with each result. Measure host display presentation
separately from the guest refresh setting. The [measurement guide](EXPERIMENTS.md)
defines the swap completion metric.

## Google Android Emulator

Install [Android Studio](https://developer.android.com/studio) and use SDK Manager to install Android SDK Platform
Tools, Android Emulator and an x86_64 Android 13 / API 33 Google APIs system
image. In Device Manager, create a Pixel 7 Pro AVD named `Pixel_7_Pro_API_33`,
select hardware/automatic graphics, and allocate 4 GB guest RAM. Pass a
different AVD name to `run_local.ps1` if needed.

Enable CPU virtualization in firmware. Use KVM on Linux or Windows Hypervisor
Platform on Windows; follow [Google's acceleration guide](https://developer.android.com/studio/run/emulator-acceleration).
Check before launching:

```bash
emulator -accel-check
emulator -list-avds
emulator -avd Pixel_7_Pro_API_33 -port 5556 -gpu host -memory 4096 -no-snapshot-load
```

Keep the window visible for interaction. If the host GPU backend fails, try
`-gpu auto` and record the selected backend; software rendering changes the
performance conditions. Once booted:

```bash
adb -s emulator-5556 shell getprop sys.boot_completed
adb -s emulator-5556 shell wm size
adb -s emulator-5556 install -r client/vero-client-debug.apk
adb -s emulator-5556 shell am start -n com.cloud.client_app/.MainActivity
```

Use `10.0.2.2:28890` for a server reachable on the emulator host's loopback,
or the Linux server's reachable LAN address. The Android container remains
1080 × 2160; the Vero surface is fitted to the client's display. To test a
particular logical client size, use `adb -s emulator-5556 shell wm size 720x1280`
and record it; `wm size reset` restores the AVD default. This changes logical
resolution, not the physical host monitor's refresh rate.

[Windows/WSL automation](WINDOWS_WSL.md) runs the server, installs both APKs,
connects the client and saves verification output. Stop this AVD with
`adb -s emulator-5556 emu kill` after the session.

## Bliss/QEMU with the custom graphics device

This option uses a **custom QEMU x86-64 build booting Bliss OS**.
Its launcher is `trinity.sh`, function `bliss-image` (alias `bi`). It uses
the custom `teleport` graphics device, WHPX, 8 vCPUs, 4 GB guest RAM, a
720 × 1280 / 120 Hz guest display and a 540 × 960 host window.

The required installation contains `bin/qemu-system-x86_64.exe`, companion
`lib/` files and `img/bliss/{kernel,initrd.img,system.img,userdata.qcow2}`.
This route requires a separately installed custom emulator package with the
`teleport` device. Use Google Android Emulator for a new emulator installation.

For an existing copy of that package:

1. Enable CPU virtualization and Windows Hypervisor Platform. Install MSYS2
   Bash and the host GPU driver. Keep the package's `bin`, `lib` and `img`
   directory layout intact; do not replace its QEMU executable with a stock one.
2. In MSYS2, change into the package root, `source trinity.sh`, then `bi`.
   This uses `system.img` as a raw virtio disk and `userdata.qcow2` as the
   writable data disk. Close the Google AVD first.
3. Dismiss the Android startup dialog. Find `bridge listening on localhost:PORT`
   in `log/qemu.log`. The bridge port can vary; do not assume 5555.
4. In PowerShell, connect/install:

```powershell
adb connect 127.0.0.1:PORT
adb -s 127.0.0.1:PORT install -r client/vero-client-debug.apk
adb -s 127.0.0.1:PORT shell am start -n com.cloud.client_app/.MainActivity
```

Enter `10.0.2.2:28890` for the local WSL setup. Alternatively pass
`-BlissLog D:\emu\log\qemu.log` to `scripts/run_local.ps1`; it reads the bridge
port and rejects a second emulator. Client touches are mapped to the server's
1080 × 2160 surface. Close the QEMU window to stop the guest; never modify its
disk image while it is running.

Interpret the guest refresh setting, Vero remote-app swap rate and host-window
FPS using the metric definitions above.
