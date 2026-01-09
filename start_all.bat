@echo off
REM AWS Decision Referee - Start All Services
REM This batch file starts both the backend Flask server and the frontend HTTP server

echo ================================================
echo AWS Decision Referee - Starting Services
echo ================================================

REM Start backend in a new window
echo Starting backend server on port 5000...
start "AWS Decision Referee - Backend" cmd /k "cd /d %~dp0backend && python -u app.py"

REM Wait a moment for backend to start
timeout /t 2 /nobreak

REM Start frontend in a new window
echo Starting frontend server on port 8000...
start "AWS Decision Referee - Frontend" cmd /k "cd /d %~dp0frontend && python -m http.server 8000"

echo.
echo ================================================
echo Services started:
echo - Frontend: http://localhost:8000
echo - Backend API: http://localhost:5000/api
echo ================================================
echo.
echo Press any key to continue...
pause > nul
