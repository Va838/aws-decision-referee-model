@echo off
echo Stopping AWS Decision Referee Production Server...
echo.

REM Kill processes on ports 5000 and 8080
echo Stopping Backend API Server (port 5000)...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5000" ^| find "LISTENING"') do (
    echo Killing process %%a
    taskkill /f /pid %%a 2>nul
)

echo Stopping Frontend Web Server (port 8080)...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8080" ^| find "LISTENING"') do (
    echo Killing process %%a
    taskkill /f /pid %%a 2>nul
)

echo.
echo AWS Decision Referee has been stopped.
echo.
pause