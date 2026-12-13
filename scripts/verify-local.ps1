# Safe, non-mutating regression tests. Run from a separate PowerShell window.
# Browser acceptance modifies fictional data: opt in ONLY on a disposable demo DB.
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
Set-Location $root
$py = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { throw 'Run scripts\start-local.ps1 first to create the isolated .venv.' }
& $py -m pip install -r backend\requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Test dependency installation failed' }
$env:PYTHONPATH = Join-Path $root 'backend'
& $py -m pytest backend\tests -q
if ($LASTEXITCODE -ne 0) { throw 'Backend regression failed.' }
if (Get-Command node -ErrorAction SilentlyContinue) {
  foreach ($script in @('locale_smoke.cjs','render_locale_smoke.cjs','student_locale_smoke.cjs','publication_locale_smoke.cjs')) {
    & node (Join-Path $root "scripts\$script")
    if ($LASTEXITCODE -ne 0) { throw "Localization regression failed: $script" }
  }
  foreach ($script in @('preview_guard_m06.cjs','student_truthfulness_m06.cjs')) {
    & node (Join-Path $root "scripts\$script")
    if ($LASTEXITCODE -ne 0) { throw "M06 behavioral regression failed: $script" }
  }
  foreach ($script in @('app.js','student.js','student-view.js','publication-desk.js','publication-preview.js','staff-inbox.js','unidex.js','site\site.js')) {
    & node --check (Join-Path $root "frontend\$script")
    if ($LASTEXITCODE -ne 0) { throw "JavaScript syntax failed: $script" }
  }
} else { Write-Warning 'Node.js unavailable; manual localization/browser acceptance remains required.' }
if ($env:INTAKEFLOW_DISPOSABLE_BROWSER_DB -eq '1') {
  Write-Warning 'Explicit opt-in: browser verification will MODIFY CASE 1 in the RUNNING SYNTHETIC DATABASE.'
  & $py -m playwright install chromium
  if (-not $env:DEMO_PASSWORD -or -not $env:DEMO_STUDENT_PASSWORD) { throw 'Set DEMO_PASSWORD and DEMO_STUDENT_PASSWORD to the values used by the running demo server.' }
  if ($LASTEXITCODE -ne 0) { throw 'Chromium installation failed.' }
  & $py scripts\m10_browser_acceptance.py
  if ($LASTEXITCODE -ne 0) { throw 'Real browser acceptance FAILED or was blocked. Do not claim screenshots.' }
} else {
  Write-Warning 'Browser test NOT RUN. On a fresh disposable demo DB only, set INTAKEFLOW_DISPOSABLE_BROWSER_DB=1 and repeat.'
}
Write-Host 'Verification completed. Read the warnings to distinguish tests run from tests skipped.'
