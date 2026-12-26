# ENIGMAVERSE one-step setup and start for Windows.
# Run from inside the enigmaverse_fixed folder:
#   powershell -ExecutionPolicy Bypass -File .\windows_setup.ps1
# It uses the venv's own Python directly, so activation problems can't break it.

$ErrorActionPreference = "Stop"

if (-not (Test-Path "services\scene_service.py")) {
    Write-Host "This does not look like the ENIGMAVERSE folder. Open the enigmaverse_fixed folder and run it again." -ForegroundColor Red
    exit 1
}

$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    py -3.11 -m venv .venv
}

Write-Host "Installing requirements..." -ForegroundColor Cyan
& $py -m pip install -q -r requirements.txt

Write-Host "Running tests..." -ForegroundColor Cyan
& $py -m pytest -q
if ($LASTEXITCODE -ne 0) {
    Write-Host "Some tests failed. Copy the output above and send it to me." -ForegroundColor Red
    exit 1
}

Write-Host "Starting ENIGMAVERSE at http://127.0.0.1:5000  (Ctrl+C to stop)" -ForegroundColor Green
& $py app.py
