#!/usr/bin/env python3
"""
TCPA Compliance API - Application Entry Point

This script starts the FastAPI server and optionally the Streamlit dashboard.
"""

import sys
import os
import argparse
import subprocess
import threading
import time
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))


def start_api_server(host="0.0.0.0", port=8000, reload=False):
    """Start the FastAPI server"""
    import uvicorn
    from app.main import app
    
    print(f"🚀 Starting API server on http://{host}:{port}")
    print(f"📚 API Documentation: http://{host}:{port}/docs")
    print(f"🔍 Health Check: http://{host}:{port}/api/v1/health")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


def start_dashboard():
    """Start the Streamlit dashboard"""
    dashboard_path = Path(__file__).parent / "dashboard" / "streamlit_app.py"
    
    print(f"📊 Starting Streamlit dashboard...")
    print(f"🔗 Dashboard URL: http://localhost:8501")
    
    # Run streamlit in subprocess
    subprocess.run([
        "streamlit", "run", 
        str(dashboard_path),
        "--server.port=8501",
        "--server.address=0.0.0.0",
        "--server.headless=true"
    ])


def run_both_servers():
    """Run both API server and dashboard concurrently"""
    def run_api():
        start_api_server(reload=False)
    
    def run_dashboard():
        time.sleep(2)  # Give API server time to start
        start_dashboard()
    
    # Create threads for both services
    api_thread = threading.Thread(target=run_api, daemon=True)
    dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
    
    # Start both threads
    api_thread.start()
    dashboard_thread.start()
    
    print("🎯 Both services started!")
    print("📚 API: http://localhost:8000/docs")
    print("📊 Dashboard: http://localhost:8501")
    print("Press Ctrl+C to stop both services")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")


def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "slowapi",
        "streamlit",
        "plotly",
        "pandas",
        "requests"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing required packages: {', '.join(missing_packages)}")
        print("📦 Install with: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies are installed")
    return True


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="TCPA Compliance API Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py                          # Start API server only
  python run.py --dashboard              # Start dashboard only
  python run.py --both                   # Start both API and dashboard
  python run.py --host 127.0.0.1 --port 8080  # Custom host/port
  python run.py --reload                 # Development mode with auto-reload
        """
    )
    
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind the API server (default: 0.0.0.0)"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for the API server (default: 8000)"
    )
    
    parser.add_argument(
        "--dashboard",
        action="store_true",
        help="Start only the Streamlit dashboard"
    )
    
    parser.add_argument(
        "--both",
        action="store_true",
        help="Start both API server and dashboard"
    )
    
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )
    
    parser.add_argument(
        "--check-deps",
        action="store_true",
        help="Check if dependencies are installed"
    )
    
    args = parser.parse_args()
    
    # Check dependencies if requested
    if args.check_deps:
        check_dependencies()
        return
    
    # Print banner
    print("🎯 TCPA Compliance API")
    print("=" * 50)
    
    # Quick dependency check
    if not check_dependencies():
        sys.exit(1)
    
    # Start appropriate service
    if args.dashboard:
        start_dashboard()
    elif args.both:
        run_both_servers()
    else:
        start_api_server(host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
