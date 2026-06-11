$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
$log = Join-Path $root "run_game.log"
"" | Set-Content $log -Encoding UTF8

function Log($msg) {
    Add-Content $log $msg -Encoding UTF8
}

Log "=== Astra Bank launcher ==="

# Prefer Python 3.12/3.13 (pygame has wheels); 3.14 often fails to build pygame.
$pyCandidates = @(
    @{ exe = "py"; args = @("-3.12") },
    @{ exe = "py"; args = @("-3.13") },
    @{ exe = "C:\Users\anhtu\AppData\Local\Programs\Python\Python313\python.exe"; args = @() },
    @{ exe = "C:\Users\anhtu\AppData\Local\Programs\Python\Python312\python.exe"; args = @() },
    @{ exe = Join-Path $root ".venv\Scripts\python.exe"; args = @() }
)

$python = $null
foreach ($c in $pyCandidates) {
    try {
        if ($c.exe -eq "py") {
            $ver = & py @($c.args + "-c" + "import sys; print(sys.version)") 2>> $log
            if ($LASTEXITCODE -ne 0) { continue }
            $python = @{ cmd = "py"; prefix = $c.args }
            Log "Found: py $($c.args -join ' ') -> $ver"
            break
        } elseif (Test-Path $c.exe) {
            $ver = & $c.exe -c "import sys; print(sys.version)" 2>> $log
            if ($LASTEXITCODE -ne 0) { continue }
            $python = @{ cmd = $c.exe; prefix = @() }
            Log "Found: $($c.exe) -> $ver"
            break
        }
    } catch {
        Log "Skip $($c.exe): $_"
    }
}

if (-not $python) {
    Log "ERROR: No suitable Python found."
    exit 1
}

function Invoke-Py($pyArgs) {
    if ($python.cmd -eq "py") {
        & py @($python.prefix + $pyArgs)
    } else {
        & $python.cmd @pyArgs
    }
}

Log "Installing pygame-ce and pillow..."
Invoke-Py @("-m", "pip", "install", "pygame-ce", "pillow", "-q") 2>> $log
if ($LASTEXITCODE -ne 0) {
    Log "pip install failed with exit $LASTEXITCODE"
    exit 1
}

$check = Invoke-Py @("-c", "import pygame; print(pygame.version.ver)")
Log "pygame: $check"
if ($LASTEXITCODE -ne 0) {
    Log "ERROR: pygame import failed"
    exit 1
}

Log "Starting main.py..."
Invoke-Py @("main.py") 2>> $log
Log "Game exited with code $LASTEXITCODE"
exit $LASTEXITCODE
