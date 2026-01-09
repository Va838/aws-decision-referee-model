@echo off
echo Installing AWS Decision Referee as Windows Service...
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running with administrator privileges...
) else (
    echo ERROR: This script must be run as Administrator!
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

REM Install Python service wrapper if not already installed
echo Installing Python service dependencies...
pip install pywin32 >nul 2>&1

REM Create service script
echo Creating Windows service...

REM Get current directory
set "CURRENT_DIR=%~dp0"
set "CURRENT_DIR=%CURRENT_DIR:~0,-1%"

REM Create service installation script
(
echo import win32serviceutil
echo import win32service
echo import win32event
echo import servicemanager
echo import socket
echo import sys
echo import os
echo import time
echo import subprocess
echo from pathlib import Path
echo.
echo class AWSDecisionRefereeService^(win32serviceutil.ServiceFramework^):
echo     _svc_name_ = "AWSDecisionReferee"
echo     _svc_display_name_ = "AWS Decision Referee"
echo     _svc_description_ = "AWS Decision Referee Web Application Service"
echo.
echo     def __init__^(self, args^):
echo         win32serviceutil.ServiceFramework.__init__^(self, args^)
echo         self.hWaitStop = win32event.CreateEvent^(None, 0, 0, None^)
echo         socket.setdefaulttimeout^(60^)
echo         self.is_alive = True
echo         self.backend_process = None
echo         self.frontend_process = None
echo.
echo     def SvcStop^(self^):
echo         self.ReportServiceStatus^(win32service.SERVICE_STOP_PENDING^)
echo         win32event.SetEvent^(self.hWaitStop^)
echo         self.is_alive = False
echo         if self.backend_process:
echo             self.backend_process.terminate^(^)
echo         if self.frontend_process:
echo             self.frontend_process.terminate^(^)
echo.
echo     def SvcDoRun^(self^):
echo         servicemanager.LogMsg^(servicemanager.EVENTLOG_INFORMATION_TYPE,
echo                               servicemanager.PYS_SERVICE_STARTED,
echo                               ^(self._svc_name_, ''^^)^)
echo         self.main^(^)
echo.
echo     def main^(self^):
echo         base_dir = Path^(r"%CURRENT_DIR%"^)
echo         backend_dir = base_dir / "backend"
echo         frontend_dir = base_dir / "frontend"
echo.
echo         # Start backend
echo         self.backend_process = subprocess.Popen^(
echo             [sys.executable, "app.py"],
echo             cwd=backend_dir
echo         ^)
echo.
echo         # Start frontend
echo         self.frontend_process = subprocess.Popen^(
echo             [sys.executable, "-m", "http.server", "8080"],
echo             cwd=frontend_dir
echo         ^)
echo.
echo         # Keep running
echo         while self.is_alive:
echo             time.sleep^(1^)
echo.
echo if __name__ == '__main__':
echo     win32serviceutil.HandleCommandLine^(AWSDecisionRefereeService^)
) > aws_service.py

REM Install the service
echo Installing service...
python aws_service.py install

REM Start the service
echo Starting service...
python aws_service.py start

echo.
echo ========================================
echo  AWS Decision Referee Service Installed!
echo ========================================
echo  The service will start automatically on boot.
echo  Frontend: http://localhost:8080
echo  Backend API: http://localhost:5000
echo ========================================
echo.
pause