# UNidex x IntakeFlow (M10) local launcher. Only changes files inside this project folder.
# Usage (PowerShell, from the project root):  powershell -ExecutionPolicy RemoteSigned -File .\scripts\start-local.ps1
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
Set-Location $root

# Load .env (KEY=VALUE lines) into this process only, without overriding variables already set.
if (Test-Path '.env') {
  Get-Content '.env' | Where-Object { $_ -match '^\s*[A-Za-z_][A-Za-z0-9_]*\s*=' } | ForEach-Object {
    $name, $value = $_ -split '=', 2
    $name = $name.Trim()
    if (-not [Environment]::GetEnvironmentVariable($name)) { [Environment]::SetEnvironmentVariable($name, $value.Trim(), 'Process') }
  }
}
# Local demonstration defaults (never used in production; production refuses DEMO_MODE).
if (-not $env:APP_ENV) { $env:APP_ENV = 'development' }
if (-not $env:DEMO_MODE) { $env:DEMO_MODE = 'true' }
if (-not $env:DATABASE_URL) { $env:DATABASE_URL = 'sqlite:///' + ((Join-Path $root 'backend\unidex_m10_demo.db') -replace '\\','/') }
if (-not $env:SESSION_SECRET) {
  $bytes = New-Object byte[] 36; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
  $env:SESSION_SECRET = [Convert]::ToBase64String($bytes)
  Write-Warning 'SESSION_SECRET not set: a temporary one was generated; sessions and invitation codes end when this window closes.'
}
$port = if ($env:PORT) { $env:PORT } else { '8008' }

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
& $py -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw 'Migration failed; application was not started. Restore from backup if needed.' }
Write-Host "UNidex local server: http://127.0.0.1:$port  (APP_ENV=$env:APP_ENV, DEMO_MODE=$env:DEMO_MODE)"
Write-Host 'If DEMO_*_PASSWORD values are not set, generated demo passwords are printed below on first start.'
& $py -m uvicorn intakeflow.main:app --host 127.0.0.1 --port $port
