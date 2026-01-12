# Quick Command Reference

## Start Everything

### 1. Backend
```powershell
cd "C:\Personal\VIT\StateVault Prober\project\backend"
.\run_backend.bat
```
Open: http://localhost:8000

### 2. Frontend  
```powershell
cd "C:\Personal\VIT\StateVault Prober\project\frontend"
npm install    # First time only
npm run dev
```
Open: http://localhost:5173

### 3. Docker (Optional)
```powershell
cd "C:\Personal\VIT\StateVault Prober\project"
docker compose up -d
```
Juice Shop: http://localhost:3000

## Test Commands

### Quick Health Check
```powershell
curl http://localhost:8000/
```

### Test Scan
```powershell
curl -X POST http://localhost:8000/scan `
  -H "Content-Type: application/json" `
  -d '{\"target\":\"http://example.com\"}'
```

### Run Test Suite
```powershell
cd "C:\Personal\VIT\StateVault Prober\project\backend"
& "C:\Personal\VIT\StateVault Prober\project\.venv\Scripts\python.exe" test_crawler.py
```

## Stop Everything

### Stop Backend
Press `Ctrl+C` in backend terminal

### Stop Frontend
Press `Ctrl+C` in frontend terminal  

### Stop Docker
```powershell
docker compose down
```

## Troubleshooting

### Reinstall Playwright Browsers
```powershell
& "C:\Personal\VIT\StateVault Prober\project\.venv\Scripts\python.exe" -m playwright install chromium
```

### Check Running Services
```powershell
# Backend
Test-NetConnection -ComputerName 127.0.0.1 -Port 8000

# Frontend
Test-NetConnection -ComputerName 127.0.0.1 -Port 5173

# Juice Shop
Test-NetConnection -ComputerName 127.0.0.1 -Port 3000

# PostgreSQL
Test-NetConnection -ComputerName 127.0.0.1 -Port 5432
```

### View Logs
```powershell
# Docker logs
docker compose logs -f

# Backend logs - check the terminal window
# Frontend logs - check the terminal window
```
