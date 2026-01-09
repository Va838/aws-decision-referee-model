#!/usr/bin/env python3
"""
AWS Decision Referee - Universal Startup Script
Starts both backend and frontend servers in a single command
"""

import subprocess
import sys
import time
import os
from pathlib import Path

def main():
    """Start all services."""
    project_root = Path(__file__).parent
    backend_dir = project_root / "backend"
    frontend_dir = project_root / "frontend"
    
    print("=" * 60)
    print("AWS Decision Referee - Starting All Services")
    print("=" * 60)
    print()
    
    # Start backend
    print("Starting backend server on port 5000...")
    print(f"Working directory: {backend_dir}")
    backend_process = subprocess.Popen(
        [sys.executable, "-u", "app.py"],
        cwd=str(backend_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Wait for backend to start
    time.sleep(2)
    
    # Start frontend
    print("Starting frontend server on port 8000...")
    print(f"Working directory: {frontend_dir}")
    frontend_process = subprocess.Popen(
        [sys.executable, "-m", "http.server", "8000"],
        cwd=str(frontend_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    print()
    print("=" * 60)
    print("Services started successfully!")
    print("=" * 60)
    print()
    print("Access the application at:")
    print("  Frontend:    http://localhost:8000")
    print("  API:         http://localhost:5000/api")
    print("  Health:      http://localhost:5000/api/health")
    print()
    print("Press Ctrl+C to stop all services")
    print()
    
    try:
        # Keep processes running
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\nShutting down services...")
        backend_process.terminate()
        frontend_process.terminate()
        backend_process.wait(timeout=5)
        frontend_process.wait(timeout=5)
        print("Services stopped.")
        sys.exit(0)

if __name__ == "__main__":
    main()
