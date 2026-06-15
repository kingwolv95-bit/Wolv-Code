# Run basic scenarios: health, and a synchronous workflow state_run (smoke test)
# Usage: PowerShell -File scripts\run_scenarios.ps1

New-Item -ItemType Directory -Force -Path artifacts/iteration-1 | Out-Null

# Run health checks first
powershell -File scripts\health_check.ps1

# Run a simple synchronous workflow state_run
$body = @{ intent = "smoke"; task = "smoke test" } | ConvertTo-Json
try {
    $res = Invoke-RestMethod -Uri http://localhost:8000/workflow/state_run -Method Post -Body $body -ContentType 'application/json' -TimeoutSec 60
    $res | ConvertTo-Json -Depth 10 | Out-File artifacts/iteration-1/workflow_state_run.json -Encoding utf8
    Write-Output "Wrote artifacts/iteration-1/workflow_state_run.json"
} catch {
    $_ | Out-File artifacts/iteration-1/workflow_error.txt -Encoding utf8
    Write-Output "Workflow run failed; see artifacts/iteration-1/workflow_error.txt"
}
