# Start the Next.js dashboard
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$env:BACKEND_URL = "http://127.0.0.1:8000"
Set-Location -LiteralPath (Join-Path $Root "frontend")
if (-not (Test-Path -LiteralPath "node_modules")) {
    npm install
}
npm run dev
