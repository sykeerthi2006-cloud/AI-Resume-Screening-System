# PowerShell launcher for TalentScreen AI (Backend + Frontend)
Write-Host "Starting TalentScreen AI..." -ForegroundColor Cyan

$root = Split-Path -Parent $MyInvocation.MyCommand.Path

# Start FastAPI backend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"

# Start Vite React frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev"

Write-Host "Backend API:  http://127.0.0.1:8000 (Docs: http://127.0.0.1:8000/docs)" -ForegroundColor Green
Write-Host "Frontend App: http://localhost:5173" -ForegroundColor Green
