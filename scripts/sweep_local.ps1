param(
    [ValidateSet('bandwidth', 'loss')][string]$Sweep = 'bandwidth',
    [string]$Python = 'python',
    [string]$Distro = 'Ubuntu',
    [string]$Avd = 'Pixel_7_Pro_API_33',
    [int[]]$Points = @(),
    [ValidateRange(1, 3600)][int]$SampleSeconds = 30
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$sweepDir = Join-Path $repo "runs\sweep-$Sweep-$stamp"
New-Item -ItemType Directory -Force $sweepDir | Out-Null
if ($Points.Count -eq 0) {
    $Points = if ($Sweep -eq 'bandwidth') { @(20, 40, 60, 100, 200, 500) } else { @(0, 1, 2, 5, 10, 20) }
}
$summary = @()
foreach ($point in $Points) {
    $mbps = if ($Sweep -eq 'bandwidth') { $point } else { 100 }
    $loss = if ($Sweep -eq 'loss') { $point } else { 0 }
    $condition = if ($Sweep -eq 'bandwidth') { "${point}mbps" } else { "${point}pct" }
    $out = Join-Path $sweepDir $condition
    & (Join-Path $PSScriptRoot 'run_local.ps1') -Mbps $mbps -RttMs 32 -LossPercent $loss -Python $Python -Distro $Distro -Avd $Avd -OutputDirectory $out -SampleSeconds $SampleSeconds -Headless
    $result = Get-Content -LiteralPath (Join-Path $out 'verification.json') -Raw -Encoding utf8 | ConvertFrom-Json
    $summary += [pscustomobject]@{
        condition = $condition
        mbps = $mbps
        rtt_ms = 32
        loss_percent_per_direction = $loss
        passed = $result.passed
        median_render_counter_fps = $result.median_render_counter_fps
        sample_seconds = $result.sample_seconds
        evidence = $out
    }
}
$summary | Export-Csv -LiteralPath (Join-Path $sweepDir 'fresh-local-summary.csv') -NoTypeInformation -Encoding utf8
Write-Host "Sweep evidence: $sweepDir"
