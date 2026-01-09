#!/usr/bin/env python3
"""
AWS Decision Referee - Production Startup Script
Configures and starts the application in production mode.
"""

import os
import sys
import logging
from pathlib import Path

# Add backend to Python path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

def setup_production_environment():
    """Configure production environment variables."""
    
    # Flask configuration
    os.environ.setdefault('FLASK_ENV', 'production')
    os.environ.setdefault('FLASK_DEBUG', 'False')
    
    # Performance settings
    os.environ.setdefault('CACHE_SIZE', '2000')
    os.environ.setdefault('CACHE_TTL', '7200')
    
    # Logging configuration
    os.environ.setdefault('LOG_LEVEL', 'INFO')
    
    # Create logs directory
    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, os.environ.get('LOG_LEVEL', 'INFO')),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(logs_dir / 'app.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def validate_environment():
    """Validate production environment setup."""
    
    logger = logging.getLogger(__name__)
    
    # Check Python version
    if sys.version_info < (3, 11):
        logger.warning(f"Python {sys.version} detected. Python 3.11+ recommended for production.")
    
    # Check required directories
    required_dirs = ['backend', 'frontend', 'logs']
    for dir_name in required_dirs:
        dir_path = Path(__file__).parent / dir_name
        if not dir_path.exists():
            logger.error(f"Required directory missing: {dir_name}")
            return False
    
    # Check required files
    required_files = [
        'backend/app.py',
        'backend/requirements.txt',
        'frontend/index.html'
    ]
    for file_name in required_files:
        file_path = Path(__file__).parent / file_name
        if not file_path.exists():
            logger.error(f"Required file missing: {file_name}")
            return False
    
    logger.info("Environment validation passed")
    return True

def run_performance_validation():
    """Run performance validation before starting production."""
    
    logger = logging.getLogger(__name__)
    
    try:
        # Import and run performance validation
        from validate_performance import PerformanceValidator
        
        logger.info("Running performance validation...")
        validator = PerformanceValidator()
        results = validator.run_comprehensive_validation()
        
        # Check overall assessment
        assessment = results.get('assessment', {})
        overall_status = assessment.get('overall_status', 'fail')
        
        if overall_status == 'pass':
            logger.info("Performance validation passed")
            return True
        else:
            logger.warning("Performance validation failed")
            issues = assessment.get('issues', [])
            for issue in issues:
                logger.warning(f"Performance issue: {issue}")
            
            # Allow startup with warnings but log them
            return True
            
    except Exception as e:
        logger.error(f"Performance validation error: {str(e)}")
        logger.warning("Continuing startup without performance validation")
        return True

def start_application():
    """Start the Flask application."""
    
    logger = logging.getLogger(__name__)
    
    try:
        # Import Flask app
        from app import app
        
        # Get configuration from environment
        host = os.environ.get('HOST', '0.0.0.0')
        port = int(os.environ.get('PORT', 5000))
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        
        logger.info(f"Starting AWS Decision Referee on {host}:{port}")
        logger.info(f"Debug mode: {debug}")
        logger.info(f"Environment: {os.environ.get('FLASK_ENV', 'production')}")
        
        # Start the application
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
        
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        sys.exit(1)

def main():
    """Main startup function."""
    
    print("=" * 60)
    print("AWS Decision Referee - Production Startup")
    print("=" * 60)
    
    # Setup production environment
    setup_production_environment()
    
    logger = logging.getLogger(__name__)
    logger.info("Starting AWS Decision Referee in production mode")
    
    # Validate environment
    if not validate_environment():
        logger.error("Environment validation failed")
        sys.exit(1)
    
    # Run performance validation
    if not run_performance_validation():
        logger.error("Performance validation failed")
        # Continue anyway but with warning
    
    # Start application
    start_application()

if __name__ == "__main__":
    main()