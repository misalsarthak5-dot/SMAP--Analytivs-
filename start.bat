@echo off
cd /d "%~dp0"

echo Starting SMAP Backend (http://localhost:8000)...
start "SMAP Backend" cmd /k "cd /d "%~dp0backend" && venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"

echo Starting SMAP Frontend (http://localhost:5173)...
start "SMAP Frontend" cmd /k "cd /d "%~dp0" && npm run dev"
