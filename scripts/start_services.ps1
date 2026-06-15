# Start backend and frontend minimally for instrumentation
# Usage: PowerShell -File scripts\start_services.ps1

New-Item -ItemType Directory -Force -Path artifacts/iteration-1 | Out-Null

Write-Output "Starting backend (uvicorn)..."
$backend = Start-Process -FilePath "python" -ArgumentList @("-m","uvicorn","backend.app.main:app","--reload","--port","8000") -NoNewWindow -PassThru
Start-Sleep -Seconds 2
Write-Output "Backend started (PID: $($backend.Id))"

if (Test-Path "./frontend") {
    Write-Output "Starting frontend (npm run dev)..."
    Push-Location ./frontend
    Start-Process -FilePath "npm" -ArgumentList @("run","dev") -NoNewWindow -PassThru
    Pop-Location
} else {
    Write-Output "No frontend folder found; skipping frontend start."
}
