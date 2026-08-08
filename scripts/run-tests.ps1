# Run pytest with UTF-8 (required when the project path contains non-ASCII characters)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
Set-Location -LiteralPath $Root
& (Join-Path $Root ".venv\Scripts\python.exe") -m pytest -q --tb=short @args
