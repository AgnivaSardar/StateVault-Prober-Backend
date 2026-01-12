# Backend Quick Start

## Prerequisites
- Python 3.12 in virtualenv at `.venv`

## Install dependencies
```
"C:/Personal/VIT/StateVault Prober/project/.venv/Scripts/python.exe" -m pip install -r requirements.txt
```

## Run the API
```
"C:/Personal/VIT/StateVault Prober/project/.venv/Scripts/python.exe" -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000 and http://localhost:8000/docs

## Playwright browsers (optional)
After installing `playwright`, download browsers:
```
"C:/Personal/VIT/StateVault Prober/project/.venv/Scripts/python.exe" -m playwright install
```
