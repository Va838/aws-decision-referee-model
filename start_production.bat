@echo off
echo Starting AWS Decision Referee Production Server...
echo.

REM Kill any existing processes on ports 5000 and 8080
echo Stopping any existing services...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5000" ^| find "LISTENING"') do taskkill /f /pid %%a 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8080" ^| find "LISTENING"') do taskkill /f /pid %%a 2>nul

REM Wait a moment for processes to stop
timeout /t 2 /nobreak >nul

echo Starting Backend API Server on port 5000...
start "AWS Decision Referee Backend" /min cmd /c "cd /d %~dp0backend && python app.py"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

echo Starting Frontend Web Server on port 8080...
start "AWS Decision Referee Frontend" /min cmd /c "cd /d %~dp0frontend && python -m http.server 8080"

REM Wait for frontend to start
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo  AWS Decision Referee is now running!
echo ========================================
echo  Frontend: http://localhost:8080
echo  Backend API: http://localhost:5000
echo ========================================
echo.
echo Services are running in the background.
echo Close this window to keep them running.
echo.

REM Keep the window open to show status
pause