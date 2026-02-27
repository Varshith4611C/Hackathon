@echo off
echo Starting Backend Server...
start cmd /k ".\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"

echo Starting Frontend Server...
start cmd /k ".\venv\Scripts\streamlit.exe run frontend\app.py"

echo Both servers are starting...
echo UI will be available at http://localhost:8501
pause
