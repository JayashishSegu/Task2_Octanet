<#
  Telugu 3D Reels - one-time Windows setup.

  Run in PowerShell from the "AI Video Editor" folder:
      powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1

  Installs only what is missing, then creates the folders, downloads the CC0
  assets and renders two proof images into 3_exports\.
  It never asks for passwords or API keys - you type those yourself.
#>

$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Line($status, $text) {
    $color = switch ($status) { "ok" { "Green" } "new" { "Cyan" } default { "Yellow" } }
    Write-Host ("[{0,-4}] {1}" -f $status, $text) -ForegroundColor $color
}

function Need($name, $check, $wingetId) {
    $found = $false
    try { $out = Invoke-Expression $check 2>$null; if ($LASTEXITCODE -eq 0 -or $out) { $found = $true } } catch {}
    if ($found) { Line "ok" "$name already installed"; return }
    Line "new" "$name missing - installing with winget ($wingetId)"
    winget install -e --id $wingetId --accept-source-agreements --accept-package-agreements
    if ($LASTEXITCODE -eq 0) { Line "new" "$name installed (this terminal may not see it until you restart the app)" }
    else { Line "warn" "$name install returned $LASTEXITCODE - install it by hand if the check below fails" }
}

Write-Host "`n=== 1. Tools ===" -ForegroundColor White
Need "Blender 4.5 LTS" 'blender --version'  "BlenderFoundation.Blender.LTS.4.5"
Need "Python 3.12"     'python --version'   "Python.Python.3.12"
Need "ffmpeg"          'ffmpeg -version'    "Gyan.FFmpeg"
Need "Node.js LTS"     'node --version'     "OpenJS.NodeJS.LTS"

# Blender is never on PATH on Windows - always call it by its full path.
$blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
if (Test-Path $blender) { Line "ok" "Blender found: $blender" }
else { Line "warn" "Blender not at $blender - find blender.exe and edit `$blender in this script" }

Write-Host "`n=== 2. Python libraries ===" -ForegroundColor White
python -c "import numpy, scipy, PIL, requests" 2>$null
if ($LASTEXITCODE -eq 0) { Line "ok" "numpy, scipy, pillow, requests already there" }
else {
    python -m pip install --quiet --upgrade numpy scipy pillow requests
    if ($LASTEXITCODE -eq 0) { Line "new" "numpy, scipy, pillow, requests installed" }
    else { Line "warn" "pip install failed - restart the app so python is on PATH, then re-run" }
}

Write-Host "`n=== 3. HyperFrames (captions/overlays) ===" -ForegroundColor White
$hf = (npx --yes hyperframes --version 2>$null)
if ($hf) { Line "ok" "HyperFrames $hf" } else { Line "warn" "HyperFrames did not answer - check Node is installed, then re-run" }

Write-Host "`n=== 4. Folders ===" -ForegroundColor White
foreach ($d in @("1_scripts","2_assets\fonts","2_assets\polyhaven\hdris","2_assets\polyhaven\textures",
                 "2_assets\polyhaven\models","2_assets\kenney","2_assets\voice","2_assets\music",
                 "3_exports","tools")) {
    if (Test-Path $d) { Line "ok" $d } else { New-Item -ItemType Directory -Force -Path $d | Out-Null; Line "new" $d }
}

Write-Host "`n=== 5. Free CC0 assets (font, HDRIs, textures, models) ===" -ForegroundColor White
python tools\fetch_assets.py
if ($LASTEXITCODE -ne 0) { Line "warn" "asset download had problems - re-run 'python tools\fetch_assets.py', it skips what it already has" }

Write-Host "`n=== 6. Proof render (GPU test) ===" -ForegroundColor White
if (Test-Path $blender) {
    & $blender -b --factory-startup --python tools\test_render.py
    if (Test-Path "3_exports\test.png") { Line "ok" "3_exports\test.png rendered with EEVEE - GPU works" }
    else {
        Line "warn" "EEVEE failed - trying the CPU/Cycles fallback"
        & $blender -b --factory-startup --python tools\test_render.py -- --engine cycles
        if (Test-Path "3_exports\test.png") { Line "ok" "3_exports\test.png rendered on CPU (Cycles). GPU rendering needs a look." }
        else { Line "warn" "both renders failed - send me the message above" }
    }
}

Write-Host "`n=== 7. Telugu caption test ===" -ForegroundColor White
if (-not (Test-Path "tools\caption_test\index.html")) {
    npx --yes hyperframes init tools\caption_test --skip-skills
    Line "new" "caption_test project created - the Telugu composition is in the repo"
} else { Line "ok" "caption_test project already there" }
New-Item -ItemType Directory -Force -Path "tools\caption_test\assets\fonts" | Out-Null
Copy-Item "2_assets\fonts\NotoSansTelugu.ttf" "tools\caption_test\assets\fonts\" -Force -ErrorAction SilentlyContinue
Push-Location tools\caption_test
npx --yes hyperframes snapshot --at 1
Pop-Location
Line "ok" "check the newest PNG under tools\caption_test\.hyperframes\artifacts\snapshots\"

Write-Host "`nSetup finished. Open 3_exports\test.png and the caption snapshot." -ForegroundColor White
Write-Host "Voice-over: if you use ElevenLabs, run this in YOUR terminal and restart the app:" -ForegroundColor White
Write-Host "    setx ELEVENLABS_API_KEY <your key>" -ForegroundColor White
