# StateVault Prober - Complete Setup Guide

## 🚀 Quick Start (Windows)

### 1. Setup Backend

```powershell
# Activate virtual environment
cd "C:\Personal\VIT\StateVault Prober\project"
.\.venv\Scripts\Activate.ps1

# Install dependencies  
cd backend
pip install -r requirements.txt

# Install Playwright browsers
python -m playwright install chromium

# Start backend server
.\run_backend.bat
```

Backend will be available at: http://localhost:8000

### 2. Setup Frontend

```powershell
# In a new terminal
cd "C:\Personal\VIT\StateVault Prober\project\frontend"

# Install dependencies
npm install

# Start frontend dev server
npm run dev
```

Frontend will be available at: http://localhost:5173

### 3. Optional: Start Docker Services

```powershell
# Requires Docker Desktop installed
cd "C:\Personal\VIT\StateVault Prober\project"
docker compose up -d
```

This starts:
- **Juice Shop**: http://localhost:3000
- **PostgreSQL**: localhost:5432

## ✅ Test the Setup

1. Open http://localhost:5173 in your browser
2. Click **"Scan Juice Shop"** button
3. View discovered HTTP endpoints

## 📁 Project Structure

```
project/
├── backend/              # FastAPI backend
│   ├── main.py          # Main application with crawler endpoint
│   ├── requirements.txt # Python dependencies
│   ├── run_backend.bat  # Start script
│   └── test_crawler.py  # Test script
├── frontend/            # React frontend
│   ├── src/
│   │   ├── App.jsx      # Main component with scan button
│   │   ├── main.jsx     # Entry point
│   │   └── index.css    # Styles
│   ├── package.json     # Node dependencies
│   └── vite.config.js   # Vite configuration
├── docker-compose.yml   # Docker services
├── .env                 # Environment variables
└── .venv/              # Python virtual environment
```

## 🔧 API Endpoints

### Backend (http://localhost:8000)

- `GET /` - Health check
- `POST /scan` - Crawl target website
  ```json
  {"target": "http://localhost:3000"}
  ```
- `GET /endpoints` - Get saved endpoints from database

### Test with cURL

```powershell
# Health check
curl http://localhost:8000/

# Scan a website
curl -X POST http://localhost:8000/scan `
  -H "Content-Type: application/json" `
  -d '{\"target\":\"http://example.com\"}'
```

## 🐛 Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Ensure `.venv` is activated
- Install Chromium: `python -m playwright install chromium`

### Frontend won't start
- Check if port 5173 is available
- Run `npm install` in frontend folder
- Check Node.js version (16+ required)

### Database connection errors
- Database is **optional** - backend runs without it
- To enable: Start Docker with `docker compose up -d`
- Check PostgreSQL is running on port 5432

### Playwright browser errors
- Run: `python -m playwright install chromium`
- Ensure enough disk space for browsers (~300MB)

## 📊 Features

- **Headless crawling** with Playwright
- **HTTP endpoint discovery** (captures all requests)
- **Database persistence** (PostgreSQL, optional)
- **Real-time scanning** via React frontend
- **RESTful API** with FastAPI
- **Docker support** for Juice Shop + PostgreSQL

## 🔐 Environment Variables

Edit `.env` in project root:

```env
DATABASE_URL=postgresql://statevault:statevault_secret@localhost:5432/statevault_db
JUICESHOP_URL=http://localhost:3000
```

## 🎯 Next Steps

1. Add authentication detection
2. Implement state transition analysis with NetworkX
3. Add vulnerability scanning
4. Export results to CSV/JSON
5. Add WebSocket for real-time progress updates

## 📝 Notes

- Backend runs with or without database
- First 10 endpoints shown in UI, first 50 saved to DB
- Chromium headless browser used for crawling
- CORS enabled for localhost:5173 and localhost:3000
