@echo off
chcp 65001 > nul
cd /d "C:\Personal\VIT\StateVault Prober\project\backend"
"C:\Personal\VIT\StateVault Prober\project\.venv\Scripts\python.exe" -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
