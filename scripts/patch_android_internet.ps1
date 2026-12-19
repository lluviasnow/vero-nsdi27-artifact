param(
    [Parameter(Mandatory = $true)][string]$OriginalApk,
    [Parameter(Mandatory = $true)][string]$OutputApk,
    [string]$ApktoolJar = '',
    [string]$Keystore = "$env:USERPROFILE\.android\debug.keystore"
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$original = (Resolve-Path -LiteralPath $OriginalApk).Path
$output = [IO.Path]::GetFullPath($OutputApk)
if ($original -eq $output) { throw 'OutputApk must differ from OriginalApk' }
$sdk = if ($env:ANDROID_SDK_ROOT) { $env:ANDROID_SDK_ROOT } else { Join-Path $env:LOCALAPPDATA 'Android\Sdk' }
$buildTools = Join-Path $sdk 'build-tools\35.0.0'
$zipalign = Join-Path $buildTools 'zipalign.exe'
$apksigner = Join-Path $buildTools 'apksigner.bat'
$aapt = Join-Path $buildTools 'aapt.exe'
foreach ($tool in @($zipalign, $apksigner, $aapt, $Keystore)) {
    if (!(Test-Path -LiteralPath $tool)) { throw "Required tool or debug keystore missing: $tool" }
}
if (!$ApktoolJar) { $ApktoolJar = Join-Path $repo 'runtime\tools\apktool_3.0.3.jar' }
if (!(Test-Path -LiteralPath $ApktoolJar)) {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $ApktoolJar) | Out-Null
    Invoke-WebRequest -Uri 'https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar' -OutFile $ApktoolJar
}
$apktoolHash = (Get-FileHash -LiteralPath $ApktoolJar -Algorithm SHA256).Hash.ToLowerInvariant()
if ($apktoolHash -ne 'dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423') {
    throw "Apktool 3.0.3 SHA-256 mismatch: $apktoolHash"
}

$staging = Join-Path $repo ('runtime\patch-build-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $staging | Out-Null
$decoded = Join-Path $staging 'decoded'
& java -jar $ApktoolJar d -o $decoded $original
if ($LASTEXITCODE -ne 0) { throw 'Apktool decode failed' }
$manifestPath = Join-Path $decoded 'AndroidManifest.xml'
$manifest = [IO.File]::ReadAllText($manifestPath)
if ($manifest.Contains('android.permission.INTERNET')) { throw 'Original APK already has INTERNET permission' }
$start = $manifest.IndexOf('<manifest')
$close = $manifest.IndexOf('>', $start)
if ($start -lt 0 -or $close -lt 0) { throw 'Manifest opening element not found' }
$manifest = $manifest.Insert($close + 1, [Environment]::NewLine + '    <uses-permission android:name="android.permission.INTERNET"/>')
[IO.File]::WriteAllText($manifestPath, $manifest, [Text.UTF8Encoding]::new($false))
$unsigned = Join-Path $staging 'unsigned.apk'
$aligned = Join-Path $staging 'aligned.apk'
& java -jar $ApktoolJar b $decoded -o $unsigned
if ($LASTEXITCODE -ne 0) { throw 'Apktool build failed' }
& $zipalign -f 4 $unsigned $aligned
if ($LASTEXITCODE -ne 0) { throw 'zipalign failed' }
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $output) | Out-Null
& $apksigner sign --ks $Keystore --ks-pass pass:android --ks-key-alias androiddebugkey --key-pass pass:android --out $output $aligned
if ($LASTEXITCODE -ne 0) { throw 'APK signing failed' }
& $apksigner verify $output 2>$null
if ($LASTEXITCODE -ne 0) { throw 'APK signature verification failed' }
$badging = & $aapt dump badging $output
if ($LASTEXITCODE -ne 0 -or !($badging | Select-String "uses-permission: name='android.permission.INTERNET'")) {
    throw 'Rebuilt APK does not declare INTERNET permission'
}
$hash = (Get-FileHash -LiteralPath $output -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "Patched APK: $output"
Write-Host "SHA-256: $hash"
Write-Host "Build staging: $staging"
Write-Host 'The rebuilt APK uses your debug key and is not signed by F-Droid.'
