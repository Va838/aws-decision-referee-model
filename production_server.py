"""
AWS Decision Referee Production Server
Robust production deployment with error handling and auto-restart capabilities.
"""

import os
import sys
import time
import logging
import threading
import subprocess
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('aws_decision_referee.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class ProductionServer:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = False
        
    def start_backend(self):
        """Start the backend Flask server."""
        try:
            backend_dir = Path(__file__).parent / "backend"
            logger.info("Starting backend server...")
            
            self.backend_process = subprocess.Popen(
                [sys.executable, "app.py"],
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait a moment and check if it started successfully
            time.sleep(2)
            if self.backend_process.poll() is None:
                logger.info("Backend server started successfully on port 5000")
                return True
            else:
                stdout, stderr = self.backend_process.communicate()
                logger.error(f"Backend failed to start: {stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error starting backend: {e}")
            return False
    
    def start_frontend(self):
        """Start the frontend HTTP server."""
        try:
            frontend_dir = Path(__file__).parent / "frontend"
            logger.info("Starting frontend server...")
            
            self.frontend_process = subprocess.Popen(
                [sys.executable, "-m", "http.server", "8080"],
                cwd=frontend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait a moment and check if it started successfully
            time.sleep(2)
            if self.frontend_process.poll() is None:
                logger.info("Frontend server started successfully on port 8080")
                return True
            else:
                stdout, stderr = self.frontend_process.communicate()
                logger.error(f"Frontend failed to start: {stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error starting frontend: {e}")
            return False
    
    def check_health(self):
        """Check if both services are running."""
        backend_running = self.backend_process and self.backend_process.poll() is None
        frontend_running = self.frontend_process and self.frontend_process.poll() is None
        return backend_running and frontend_running
    
    def restart_services(self):
        """Restart both services if they're not running."""
        logger.info("Checking service health...")
        
        if not self.backend_process or self.backend_process.poll() is not None:
            logger.warning("Backend service is down, restarting...")
            self.start_backend()
        
        if not self.frontend_process or self.frontend_process.poll() is not None:
            logger.warning("Frontend service is down, restarting...")
            self.start_frontend()
    
    def monitor_services(self):
        """Monitor services and restart if needed."""
        while self.running:
            try:
                self.restart_services()
                time.sleep(30)  # Check every 30 seconds
            except Exception as e:
                logger.error(f"Error in monitoring: {e}")
                time.sleep(10)
    
    def start(self):
        """Start the production server."""
        logger.info("Starting AWS Decision Referee Production Server...")
        
        # Start services
        if not self.start_backend():
            logger.error("Failed to start backend service")
            return False
            
        if not self.start_frontend():
            logger.error("Failed to start frontend service")
            return False
        
        self.running = True
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_services, daemon=True)
        monitor_thread.start()
        
        logger.info("="*50)
        logger.info("AWS Decision Referee is now running!")
        logger.info("Frontend: http://localhost:8080")
        logger.info("Backend API: http://localhost:5000")
        logger.info("="*50)
        
        return True
    
    def stop(self):
        """Stop the production server."""
        logger.info("Stopping AWS Decision Referee...")
        self.running = False
        
        if self.backend_process:
            self.backend_process.terminate()
            logger.info("Backend server stopped")
        
        if self.frontend_process:
            self.frontend_process.terminate()
            logger.info("Frontend server stopped")

def main():
    server = ProductionServer()
    
    try:
        if server.start():
            # Keep running until interrupted
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    finally:
        server.stop()

if __name__ == "__main__":
    main()