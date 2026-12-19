param(
    [string]$Catalog = '',
    [string]$ApkDirectory = '',
    [string[]]$Only = @(),
    [string]$Python = 'python',
    [int]$SampleSeconds = 30,
    [int]$RenderTimeout = 45,
    [int]$Mbps = 100,
    [int]$RttMs = 32,
    [double]$LossPercent = 0,
    [switch]$Headless
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not $Catalog) { $Catalog = Join-Path $repo 'apps\20-apps.json' }
if (-not $ApkDirectory) { $ApkDirectory = Join-Path $repo 'runtime\apps' }
$apps = (Get-Content -LiteralPath $Catalog -Raw -Encoding utf8 | ConvertFrom-Json).apps
$selected = @($Only | ForEach-Object { $_.Split(',') } | Where-Object { $_ })
if ($selected.Count -gt 0) {
    $known = @($apps | ForEach-Object { $_.slug })
    $unknown = @($selected | Where-Object { $known -notcontains $_ })
    if ($unknown.Count -gt 0) { throw "Unknown app slug(s): $($unknown -join ', ')" }
}
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$runDir = Join-Path $repo "runs\app-screen-$stamp"
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$summary = @()
foreach ($app in $apps) {
    if ($selected.Count -gt 0 -and $selected -notcontains $app.slug) { continue }
    $apk = Join-Path $ApkDirectory $app.apk_filename
    $out = Join-Path $runDir $app.slug
    $row = [ordered]@{
        slug = $app.slug
        package = $app.package
        version_name = $app.version_name
        apk_sha256 = $app.apk_sha256
        mbps = $Mbps
        rtt_ms = $RttMs
        loss_percent = $LossPercent
        median_client_render_counter_fps = $null
        functional_path_passed = $false
        minimum_30fps_counter = $false
        status = 'not_run'
        evidence_dir = $out
    }
    try {
        if (!(Test-Path -LiteralPath $apk)) { throw "Missing APK: $apk" }
        $actual = (Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actual -ne $app.apk_sha256) { throw "APK checksum mismatch: $apk" }
        $startupTaps = if ($app.PSObject.Properties.Name -contains 'startup_taps') { [string]$app.startup_taps } else { '' }
        $startupDelay = if ($app.PSObject.Properties.Name -contains 'startup_delay_seconds') { [int]$app.startup_delay_seconds } else { 0 }
        $postRenderDelay = if ($app.PSObject.Properties.Name -contains 'post_render_delay_seconds') { [int]$app.post_render_delay_seconds } else { 0 }
        $gesture = if ($app.PSObject.Properties.Name -contains 'gesture') { [string]$app.gesture } else { 'swipe' }
        $rotateClient = if ($app.PSObject.Properties.Name -contains 'rotate_client') { [bool]$app.rotate_client } else { $false }
        & (Join-Path $PSScriptRoot 'run_local.ps1') -AppApk $apk -AppPackage $app.package `
            -AppActivity $app.launcher -Python $Python -OutputDirectory $out `
            -StartupTaps $startupTaps -StartupDelaySeconds $startupDelay -PostRenderDelaySeconds $postRenderDelay `
            -Gesture $gesture -RotateClient:$rotateClient -SampleSeconds $SampleSeconds `
            -RenderTimeout $RenderTimeout -Mbps $Mbps -RttMs $RttMs -LossPercent $LossPercent -FreshContainer -Headless:$Headless
        $result = Get-Content -LiteralPath (Join-Path $out 'verification.json') -Raw -Encoding utf8 | ConvertFrom-Json
        $row.median_client_render_counter_fps = $result.median_render_counter_fps
        $row.functional_path_passed = [bool]$result.passed
        $row.minimum_30fps_counter = [bool]($result.passed -and $result.median_render_counter_fps -ge 30)
        $row.status = if ($result.passed) { 'functional_screening_pass' } else { 'functional_screening_fail' }
    } catch {
        $verification = Join-Path $out 'verification.json'
        if (Test-Path -LiteralPath $verification) {
            $result = Get-Content -LiteralPath $verification -Raw -Encoding utf8 | ConvertFrom-Json
            $row.median_client_render_counter_fps = $result.median_render_counter_fps
            $row.functional_path_passed = [bool]$result.passed
            $row.minimum_30fps_counter = [bool]($result.passed -and $result.median_render_counter_fps -ge 30)
            $row.status = 'functional_screening_fail'
        } else {
            $row.status = "error: $($_.Exception.Message)"
        }
    }
    $summary += [pscustomobject]$row
    $summary | Export-Csv -LiteralPath (Join-Path $runDir 'summary.csv') -NoTypeInformation -Encoding utf8
    Write-Host "$($row.slug): $($row.status), median counter $($row.median_client_render_counter_fps)"
}
Write-Host "Screening evidence: $runDir"
