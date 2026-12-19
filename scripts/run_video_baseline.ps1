param(
    [string]$Distro = 'Ubuntu',
    [string]$Python = 'python',
    [string]$Scrcpy = '',
    [ValidateSet('h264', 'h265')][string]$Codec = 'h264',
    [ValidateRange(0, 90000)][double]$BitrateMbps = 0,
    [ValidateRange(1, 240)][int]$MaxFps = 120,
    [ValidateRange(5, 3600)][int]$Seconds = 20,
    [ValidateRange(1, 100000)][int]$NetworkMbps = 100,
    [ValidateRange(0, 10000)][int]$RttMs = 32,
    [ValidateRange(0, 100)][double]$LossPercent = 0,
    [string]$AppApk = '',
    [string]$AppPackage = 'com.example.prismcad',
    [string]$AppActivity = '.MainActivity',
    [ValidateSet('static', 'rotate')][string]$SceneMode = 'static',
    [string]$OutputDirectory = '',
    [switch]$ScriptedMotion
)

$ErrorActionPreference = 'Continue'
if ($BitrateMbps -eq 0) { $BitrateMbps = 0.9 * $NetworkMbps }
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (!$OutputDirectory) { $OutputDirectory = Join-Path $repo ('runs\video-' + (Get-Date -Format 'yyyyMMdd-HHmmss')) }
$output = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Force -Path $output | Out-Null
if (!$AppApk) { $AppApk = Join-Path $repo 'apps\prismcad-demo.apk' }
$AppApk = (Resolve-Path -LiteralPath $AppApk).Path

function To-Wsl([string]$path) {
    $full = [System.IO.Path]::GetFullPath($path)
    if ($full -notmatch '^([A-Za-z]):\\(.*)$') { throw "Expected a Windows drive path: $full" }
    return '/mnt/' + $Matches[1].ToLowerInvariant() + '/' + $Matches[2].Replace('\', '/')
}
function Assert-Last([string]$step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed with exit code $LASTEXITCODE" }
}

$start = To-Wsl (Join-Path $PSScriptRoot 'wsl\start_server.sh')
$netem = To-Wsl (Join-Path $PSScriptRoot 'wsl\ensure_netem.sh')
$tc = To-Wsl (Join-Path $PSScriptRoot 'wsl\tc_network.sh')
$common = @('VERO_CONTAINER_NAME=vero-video-ae', 'VERO_DATA_DIR=/var/lib/vero-ae/video-baseline-data',
            'VERO_ADB_PORT=26556', 'VERO_COMMAND_PORT=28990', 'VERO_INPUT_PORT=28980')
$image = Join-Path $repo 'runtime\image\cloudroid.tar'
if (Test-Path -LiteralPath $image) { $common += 'VERO_IMAGE_TAR=' + (To-Wsl $image) }

& wsl.exe -d $Distro -u root -- env @common bash $start 2>$null | Out-File -FilePath (Join-Path $output 'container.txt') -Encoding utf8
Assert-Last 'Video container start'
& wsl.exe -d $Distro -u root -- bash $netem 2>$null
Assert-Last 'netem preparation'
& wsl.exe -d $Distro -u root -- env 'VERO_CONTAINER_NAME=vero-video-ae' bash $tc apply $NetworkMbps $RttMs $LossPercent 2>$null |
    Out-File -FilePath (Join-Path $output 'tc-before.txt') -Encoding utf8
Assert-Last 'video network profile'

$params = @((Join-Path $PSScriptRoot 'video_baseline.py'), '--mode', 'external', '--output', $output,
            '--apk', $AppApk, '--package', $AppPackage, '--activity', $AppActivity,
            '--codec', $Codec, '--bitrate-mbps', "$BitrateMbps", '--max-fps', "$MaxFps",
            '--seconds', "$Seconds", '--network-mbps', "$NetworkMbps", '--rtt-ms', "$RttMs",
            '--loss-percent', "$LossPercent", '--network-configured', '--scene-mode', $SceneMode)
if ($ScriptedMotion) { $params += '--scripted-motion' }
if ($Scrcpy) { $params += @('--scrcpy', $Scrcpy) }
& $Python @params
$baselineExit = $LASTEXITCODE
& wsl.exe -d $Distro -u root -- env 'VERO_CONTAINER_NAME=vero-video-ae' bash $tc status 2>$null |
    Out-File -FilePath (Join-Path $output 'tc-after.txt') -Encoding utf8
Assert-Last 'video network profile status'
if ($baselineExit -ne 0) { throw "Video baseline failed; inspect $output\scrcpy.log" }
Write-Host "Video baseline output: $output"
