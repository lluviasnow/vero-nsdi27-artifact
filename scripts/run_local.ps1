param(
    [ValidateRange(1, 100000)][int]$Mbps = 100,
    [ValidateRange(0, 10000)][int]$RttMs = 32,
    [ValidateRange(0, 100)][double]$LossPercent = 0,
    [string]$Distro = 'Ubuntu',
    [string]$Avd = 'Pixel_7_Pro_API_33',
    [string]$EmulatorSerial = 'emulator-5556',
    [string]$BlissLog = '',
    [ValidateRange(512, 32768)][int]$EmulatorMemoryMb = 4096,
    [string]$Python = 'python',
    [string]$ImageTar = '',
    [string]$AppApk = '',
    [string]$AppPackage = 'com.example.prismcad',
    [string]$AppActivity = '.MainActivity',
    [string]$StartupTaps = '',
    [switch]$RotateClient,
    [ValidateRange(0, 600)][int]$StartupDelaySeconds = 0,
    [ValidateRange(0, 600)][int]$PostRenderDelaySeconds = 0,
    [ValidateSet('swipe', 'tap', 'none')][string]$Gesture = 'swipe',
    [ValidateRange(1, 120)][int]$GestureSettleSeconds = 2,
    [string]$OutputDirectory = '',
    [ValidateRange(1, 3600)][int]$SampleSeconds = 10,
    [ValidateRange(5, 600)][int]$RenderTimeout = 120,
    [switch]$FreshContainer,
    [switch]$FreshEmulator,
    [switch]$ReuseInstalledClient,
    [switch]$Headless
)
# PowerShell 5.1 promotes WSL's harmless localhost NAT warning on stderr to
# NativeCommandError when this is Stop; explicit exit checks below handle failures.
$ErrorActionPreference = 'Continue'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$apk = if ($AppApk) { (Resolve-Path -LiteralPath $AppApk).Path } else { Join-Path $repo 'apps\prismcad-demo.apk' }
$sdk = if ($env:ANDROID_SDK_ROOT) { $env:ANDROID_SDK_ROOT } else { Join-Path $env:LOCALAPPDATA 'Android\Sdk' }
$adb = Join-Path $sdk 'platform-tools\adb.exe'
$emulator = Join-Path $sdk 'emulator\emulator.exe'
if (!(Test-Path $adb) -or !(Test-Path $emulator)) { throw "Android SDK missing under $sdk" }

if ($BlissLog) {
    if (!(Test-Path -LiteralPath $BlissLog)) { throw "Bliss log not found: $BlissLog" }
    # The bridge line appears at boot; long sessions can put it far beyond
    # the tail of the continuously growing QEMU log.
    $bridge = Select-String -LiteralPath $BlissLog -Pattern 'bridge listening on localhost:([0-9]+)' |
        Select-Object -Last 1
    if (!$bridge) { throw "No bridge port in Bliss log: $BlissLog" }
    $EmulatorSerial = '127.0.0.1:' + $bridge.Matches[0].Groups[1].Value
    & $adb connect $EmulatorSerial | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "Bliss ADB connect failed: $EmulatorSerial" }
}

# Fail before touching the server if this run would launch a second emulator.
$deviceLines = @(& $adb devices)
if ($LASTEXITCODE -ne 0) { throw 'ADB device discovery failed' }
$clientSerials = @($deviceLines | ForEach-Object {
    if ($_ -match '^(emulator-[0-9]+|127\.0\.0\.1:[0-9]+)\s+device(?:\s|$)' -and
        $Matches[1] -ne '127.0.0.1:26555') { $Matches[1] }
})
$otherClients = @($clientSerials | Where-Object { $_ -ne $EmulatorSerial })
if ($otherClients.Count -gt 0) {
    throw "Another emulator is already connected ($($otherClients -join ', ')); use -EmulatorSerial $($otherClients[0]) or stop it first"
}
if ($FreshEmulator -and $EmulatorSerial -notmatch '^emulator-[0-9]+$') {
    throw '-FreshEmulator is only supported for a Google Android AVD'
}
if ($clientSerials -notcontains $EmulatorSerial -and
    @(Get-Process qemu-system-x86_64, emulator -ErrorAction SilentlyContinue).Count -gt 0) {
    throw "An emulator process is already running while $EmulatorSerial is unavailable; check its bridge port before starting another"
}

function Convert-ToWslPath([string]$winPath) {
    $full = [System.IO.Path]::GetFullPath($winPath)
    if ($full -notmatch '^([A-Za-z]):\\(.*)$') { throw "Expected Windows drive path: $full" }
    return '/mnt/' + $Matches[1].ToLowerInvariant() + '/' + $Matches[2].Replace('\', '/')
}
function Assert-Exit([string]$step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed with exit code $LASTEXITCODE" }
}
function Wait-Boot([string]$serial, [int]$seconds) {
    $deadline = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $state = (& $adb -s $serial shell getprop sys.boot_completed 2>$null | Out-String).Trim()
        } catch {
            $state = ''  # A newly launched emulator may not appear in ADB yet.
        }
        if ($state -eq '1') { return }
        Start-Sleep -Seconds 2
    }
    throw "Android boot timed out: $serial"
}

$start = Convert-ToWslPath (Join-Path $PSScriptRoot 'wsl\start_server.sh')
$netem = Convert-ToWslPath (Join-Path $PSScriptRoot 'wsl\ensure_netem.sh')
$tc = Convert-ToWslPath (Join-Path $PSScriptRoot 'wsl\tc_network.sh')
$defaultImageTar = Join-Path $repo 'runtime\image\cloudroid.tar'
if (-not $ImageTar -and (Test-Path -LiteralPath $defaultImageTar)) { $ImageTar = $defaultImageTar }
if ($ImageTar) {
    $wslImageTar = Convert-ToWslPath (Resolve-Path -LiteralPath $ImageTar).Path
    & wsl.exe -d $Distro -u root -- env "VERO_IMAGE_TAR=$wslImageTar" bash $start 2>$null
} else {
    & wsl.exe -d $Distro -u root -- bash $start 2>$null
}
Assert-Exit 'WSL server start'
if ($FreshContainer) {
    # Native games can leave the injected graphics service in a stale state.
    # A full Android container restart gave the CAD baseline a clean render path.
    & wsl.exe -d $Distro -u root -- bash -lc 'docker restart vero-ae >/dev/null' 2>$null
    Assert-Exit 'Android container restart'
}
& wsl.exe -d $Distro -u root -- bash $netem 2>$null
Assert-Exit 'netem module preparation'
& wsl.exe -d $Distro -u root -- bash $tc apply $Mbps $RttMs $LossPercent 2>$null
Assert-Exit 'tc network profile'

& $adb connect '127.0.0.1:26555' | Out-Host
Assert-Exit 'server ADB connect'
Wait-Boot '127.0.0.1:26555' 180
& $adb -s '127.0.0.1:26555' shell settings put secure immersive_mode_confirmations confirmed
Assert-Exit 'fullscreen confirmation setup'
& $adb -s '127.0.0.1:26555' install -t -r -g $apk | Out-Host
Assert-Exit 'demo APK installation'
& $adb -s '127.0.0.1:26555' shell setprop cloud.app $AppPackage
Assert-Exit 'app injection'
& $adb -s '127.0.0.1:26555' shell am force-stop $AppPackage
& $adb -s '127.0.0.1:26555' shell am start -n "$AppPackage/$AppActivity" | Out-Host
Assert-Exit 'server app launch'

$devices = & $adb devices
if ($FreshEmulator -and ($devices | Select-String "^$([regex]::Escape($EmulatorSerial))\s+device$")) {
    & $adb -s $EmulatorSerial emu kill | Out-Null
    Start-Sleep -Seconds 5
    $devices = & $adb devices
}
if (-not ($devices | Select-String "^$([regex]::Escape($EmulatorSerial))\s+device$")) {
    $port = [int]($EmulatorSerial -replace '^emulator-', '')
    if ($EmulatorSerial -notmatch '^emulator-[0-9]+$') { throw 'EmulatorSerial must look like emulator-5556' }
    $args = @('-avd', $Avd, '-port', "$port", '-memory', "$EmulatorMemoryMb", '-no-audio', '-no-boot-anim', '-no-snapshot-load', '-no-snapshot-save', '-gpu', 'host')
    if ($Headless) { $args += '-no-window' }
    $windowStyle = if ($Headless) { 'Hidden' } else { 'Normal' }
    Start-Process -FilePath $emulator -ArgumentList $args -WindowStyle $windowStyle
}
Wait-Boot $EmulatorSerial 240
if ($ReuseInstalledClient) {
    $installedClient = & $adb -s $EmulatorSerial shell pm path com.cloud.client_app
    Assert-Exit 'Installed Vero client lookup'
    if (-not ($installedClient | Select-String '^package:')) {
        throw '-ReuseInstalledClient requires an already installed Vero client'
    }
} else {
    & $adb -s $EmulatorSerial install -r (Join-Path $repo 'client\vero-client-debug.apk') | Out-Host
    if ($LASTEXITCODE -ne 0) {
        # Some Bliss builds restart PackageManager during streamed install.
        # Direct package-manager installation avoids the streaming installer failure.
        $stagedApk = '/data/local/tmp/vero-client-debug.apk'
        Start-Sleep -Seconds 3
        & $adb -s $EmulatorSerial push (Join-Path $repo 'client\vero-client-debug.apk') $stagedApk | Out-Host
        Assert-Exit 'Vero client APK staging'
        & $adb -s $EmulatorSerial shell pm install -r $stagedApk | Out-Host
        Assert-Exit 'Vero client installation retry'
    }
}

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$out = if ($OutputDirectory) { [System.IO.Path]::GetFullPath($OutputDirectory) } else { Join-Path $repo "runs\local-$stamp" }
$connectArgs = @('--client', $EmulatorSerial, '--server', '127.0.0.1:26555',
    '--server-app', $AppPackage, '--server-launcher', $AppActivity,
    '--address', '10.0.2.2:28890', '--gesture', $Gesture,
    '--gesture-settle-seconds', "$GestureSettleSeconds",
    '--sample-seconds', "$SampleSeconds", '--render-timeout', "$RenderTimeout", '--output', $out)
if ($StartupTaps) { $connectArgs += @('--startup-taps', $StartupTaps) }
if ($RotateClient) { $connectArgs += '--rotate-client' }
if ($StartupDelaySeconds -gt 0) { $connectArgs += @('--startup-delay-seconds', "$StartupDelaySeconds") }
if ($PostRenderDelaySeconds -gt 0) { $connectArgs += @('--post-render-delay-seconds', "$PostRenderDelaySeconds") }
& $Python (Join-Path $PSScriptRoot 'connect_client.py') @connectArgs
$verificationExit = $LASTEXITCODE
& wsl.exe -d $Distro -u root -- bash $tc status 2>$null | Out-File -LiteralPath (Join-Path $out 'tc-status.txt') -Encoding utf8
Assert-Exit 'tc status'
if ($verificationExit -ne 0) { throw "end-to-end visual verification failed with exit code $verificationExit" }
Write-Host "PASS. Evidence: $out"
