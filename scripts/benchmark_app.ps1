param(
    [Parameter(Mandatory = $true)][string]$Slug,
    [string]$Catalog = '',
    [string]$ApkDirectory = '',
    [string]$Python = 'python',
    [ValidateRange(1, 100)][int]$Trials = 10,
    [ValidateRange(5, 3600)][int]$DurationSeconds = 300,
    [ValidateRange(0, 3600)][int]$CooldownSeconds = 300,
    [int]$Mbps = 100,
    [int]$RttMs = 32,
    [double]$LossPercent = 0,
    [string]$EmulatorSerial = 'emulator-5556',
    [switch]$Headless
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not $Catalog) { $Catalog = Join-Path $repo 'apps\20-apps.json' }
if (-not $ApkDirectory) { $ApkDirectory = Join-Path $repo 'runtime\apps' }
$app = (Get-Content -LiteralPath $Catalog -Raw -Encoding utf8 | ConvertFrom-Json).apps |
    Where-Object { $_.slug -eq $Slug } | Select-Object -First 1
if (-not $app) { throw "Unknown app slug: $Slug" }
$apk = Join-Path $ApkDirectory $app.apk_filename
if (!(Test-Path -LiteralPath $apk)) { throw "Missing APK: $apk" }
if ((Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash.ToLowerInvariant() -ne $app.apk_sha256) {
    throw "APK checksum mismatch: $apk"
}
$startupTaps = if ($app.PSObject.Properties.Name -contains 'startup_taps') { [string]$app.startup_taps } else { '' }
$startupDelay = if ($app.PSObject.Properties.Name -contains 'startup_delay_seconds') { [int]$app.startup_delay_seconds } else { 0 }
$postRenderDelay = if ($app.PSObject.Properties.Name -contains 'post_render_delay_seconds') { [int]$app.post_render_delay_seconds } else { 0 }
$gesture = if ($app.PSObject.Properties.Name -contains 'gesture') { [string]$app.gesture } else { 'swipe' }
$rotateClient = if ($app.PSObject.Properties.Name -contains 'rotate_client') { [bool]$app.rotate_client } else { $false }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$out = Join-Path $repo "runs\benchmark-$Slug-$stamp"
New-Item -ItemType Directory -Path $out -Force | Out-Null
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
$rows = @()
for ($trial = 1; $trial -le $Trials; $trial++) {
    $trialDir = Join-Path $out ("trial-{0:d2}" -f $trial)
    $started = (Get-Date).ToUniversalTime().ToString('o')
    $status = 'failed'
    $median = $null
    try {
        & (Join-Path $PSScriptRoot 'run_local.ps1') -AppApk $apk -AppPackage $app.package `
            -AppActivity $app.launcher -StartupTaps $startupTaps -StartupDelaySeconds $startupDelay `
            -PostRenderDelaySeconds $postRenderDelay -Gesture $gesture -RotateClient:$rotateClient `
            -Python $Python -EmulatorSerial $EmulatorSerial -OutputDirectory $trialDir `
            -SampleSeconds $DurationSeconds -FreshContainer -Headless:$Headless `
            -Mbps $Mbps -RttMs $RttMs -LossPercent $LossPercent
        $result = Get-Content -LiteralPath (Join-Path $trialDir 'verification.json') -Raw -Encoding utf8 | ConvertFrom-Json
        $status = if ($result.passed) { 'functional_pass' } else { 'functional_fail' }
        $median = $result.median_render_counter_fps
    } catch {
        $status = "error: $($_.Exception.Message)"
    } finally {
        try { & $adb -s '127.0.0.1:26555' shell am force-stop $app.package 2>$null | Out-Null } catch {}
        try { & $adb -s $EmulatorSerial shell am force-stop com.cloud.client_app 2>$null | Out-Null } catch {}
    }
    $rows += [pscustomobject]@{
        trial = $trial; slug = $Slug; started_utc = $started; status = $status
        median_client_render_counter_fps = $median; mbps = $Mbps; rtt_ms = $RttMs
        loss_percent = $LossPercent; duration_seconds = $DurationSeconds
        cooldown_seconds = $CooldownSeconds; evidence_dir = $trialDir
    }
    $rows | Export-Csv -LiteralPath (Join-Path $out 'summary.csv') -NoTypeInformation -Encoding utf8
    if ($trial -lt $Trials -and $CooldownSeconds -gt 0) { Start-Sleep -Seconds $CooldownSeconds }
}
Write-Host "Benchmark diagnostics: $out"
