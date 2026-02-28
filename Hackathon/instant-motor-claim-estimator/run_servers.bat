@echo off
echo Stopping any existing servers on ports 8000 and 8501...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8000 " ^| find "LISTENING"') do taskkill /PID %%a /F 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8501 " ^| find "LISTENING"') do taskkill /PID %%a /F 2>nul
timeout /t 2 /nobreak >nul

echo Starting Backend Server...
start cmd /k ".\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"

echo Starting Frontend Server...
start cmd /k ".\venv\Scripts\streamlit.exe run frontend\app.py"

echo Both servers are starting...
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:8501
pause
