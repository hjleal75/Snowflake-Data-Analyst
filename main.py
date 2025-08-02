"""
Snowflake Data Analyst Agent - Main Application Entry Point
A comprehensive AI-powered data analysis system using natural language queries
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        "fastapi", "uvicorn", "streamlit", "langchain-groq", "langgraph",
        "snowflake-connector-python", "plotly", "pandas", "pydantic", "yaml"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == "snowflake-connector-python":
                __import__("snowflake.connector")
            elif package == "langchain-groq":
                __import__("langchain_groq")
            elif package == "yaml":
                __import__("yaml")
            else:
                __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing required packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -e .")
        return False
    
    print("✅ All dependencies are installed")
    return True

def check_environment():
    """Check if environment variables are set"""
    required_vars = [
        "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD", "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE", "SNOWFLAKE_SCHEMA",
        "GROQ_API_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please copy env.example to .env and fill in your values")
        return False
    
    print("✅ Environment variables are configured")
    return True

def start_api_server():
    """Start the FastAPI backend server"""
    print("🚀 Starting FastAPI backend server...")
    
    api_path = Path(__file__).parent / "api" / "server.py"
    if not api_path.exists():
        print(f"❌ API file not found: {api_path}")
        return None
    
    try:
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "api.server:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], cwd=Path(__file__).parent)
        
        # Wait for server to start
        time.sleep(3)
        
        # Check if server is running
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ FastAPI server is running on http://localhost:8000")
                return process
        except:
            pass
        
        print("❌ Failed to start FastAPI server")
        return None
        
    except Exception as e:
        print(f"❌ Error starting API server: {e}")
        return None

def start_streamlit_app():
    """Start the Streamlit frontend"""
    print("🚀 Starting Streamlit frontend...")
    
    frontend_path = Path(__file__).parent / "frontend" / "app.py"
    if not frontend_path.exists():
        print(f"❌ Frontend file not found: {frontend_path}")
        return None
    
    try:
        process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", 
            str(frontend_path),
            "--server.port", "8501",
            "--server.address", "localhost"
        ], cwd=Path(__file__).parent)
        
        print("✅ Streamlit app is starting on http://localhost:8501")
        return process
        
    except Exception as e:
        print(f"❌ Error starting Streamlit app: {e}")
        return None

def main():
    """Main application function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Snowflake Data Analyst Agent")
    parser.add_argument("--backend-only", action="store_true", help="Run only the FastAPI backend")
    parser.add_argument("--frontend-only", action="store_true", help="Run only the Streamlit frontend")
    parser.add_argument("--check-only", action="store_true", help="Only check dependencies and environment")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("📊 Snowflake Data Analyst Agent")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check environment
    if not check_environment():
        return
    
    if args.check_only:
        print("✅ All checks passed!")
        return
    
    if args.backend_only:
        print("\n🎯 Starting FastAPI backend only...")
        api_process = start_api_server()
        if api_process:
            print("\n🎉 FastAPI backend is running!")
            print("🔧 API Docs: http://localhost:8000/docs")
            print("🔧 API Health: http://localhost:8000/health")
            print("\nPress Ctrl+C to stop...")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Shutting down API server...")
                api_process.terminate()
                print("✅ API server stopped")
        return
    
    if args.frontend_only:
        print("\n🎯 Starting Streamlit frontend only...")
        streamlit_process = start_streamlit_app()
        if streamlit_process:
            print("\n🎉 Streamlit frontend is running!")
            print("📊 Frontend: http://localhost:8501")
            print("\nPress Ctrl+C to stop...")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Shutting down Streamlit app...")
                streamlit_process.terminate()
                print("✅ Streamlit app stopped")
        return
    
    # Run both components
    print("\n🎯 Starting application components...")
    
    # Start API server
    api_process = start_api_server()
    if not api_process:
        return
    
    # Start Streamlit app
    streamlit_process = start_streamlit_app()
    if not streamlit_process:
        api_process.terminate()
        return
    
    print("\n🎉 Application is running!")
    print("📊 Frontend: http://localhost:8501")
    print("🔧 API Docs: http://localhost:8000/docs")
    print("🔧 API Health: http://localhost:8000/health")
    print("\nPress Ctrl+C to stop all services...")
    
    try:
        # Keep the main process running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        
        if api_process:
            api_process.terminate()
            print("✅ API server stopped")
        
        if streamlit_process:
            streamlit_process.terminate()
            print("✅ Streamlit app stopped")
        
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()
