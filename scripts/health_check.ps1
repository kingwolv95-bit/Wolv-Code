# Simple health check that writes diagnostics to artifacts/iteration-1
# Usage: PowerShell -File scripts\health_check.ps1

New-Item -ItemType Directory -Force -Path artifacts/iteration-1 | Out-Null

try {
    $h = Invoke-RestMethod -Uri http://localhost:8000/health -Method Get -TimeoutSec 5
    $h | ConvertTo-Json -Depth 10 | Out-File artifacts/iteration-1/health.json -Encoding utf8
    Write-Output "Wrote artifacts/iteration-1/health.json"
} catch {
    $_ | Out-File artifacts/iteration-1/health_error.txt -Encoding utf8
    Write-Output "Health check failed; see artifacts/iteration-1/health_error.txt"
}

try {
    $d = Invoke-RestMethod -Uri http://localhost:8000/diagnostics/unified -Method Get -TimeoutSec 10
    $d | ConvertTo-Json -Depth 10 | Out-File artifacts/iteration-1/diagnostics_unified.json -Encoding utf8
    Write-Output "Wrote artifacts/iteration-1/diagnostics_unified.json"
} catch {
    $_ | Out-File artifacts/iteration-1/diagnostics_error.txt -Encoding utf8
    Write-Output "Diagnostics fetch failed; see artifacts/iteration-1/diagnostics_error.txt"
}
