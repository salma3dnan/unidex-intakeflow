# IntakeFlow local synthetic demo launcher — only changes files inside this project.
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
Set-Location $root
Write-Host 'IntakeFlow — local demo; synthetic data only; 127.0.0.1.'
if (-not (Test-Path '.venv\Scripts\python.exe')) {
  python -m venv .venv
  if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment creation failed.' }
}
$py = Join-Path $root '.venv\Scripts\python.exe'
& $py -m pip install -r backend\requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
$env:PYTHONPATH = (Join-Path $root 'backend')
& $py scripts\verify_existing_db.py
if ($LASTEXITCODE -ne 0) { throw 'Database preflight failed. Existing records were not modified.' }
# Only on versioned or fresh databases; never stamps an unrecognized existing schema.
& $py -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw 'Migration failed; application was not started. Check backup guidance.' }
Write-Host 'Open http://127.0.0.1:8008 after the server starts.'
& $py -m uvicorn intakeflow.main:app --host 127.0.0.1 --port 8008
