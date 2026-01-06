#!/usr/bin/env python3
"""
Quick start script for Veritas AI News Platform
This script handles common startup tasks and validation
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_env_file():
    """Check if .env file exists"""
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found")
        print("   Please copy env_template.txt to .env and configure your API keys")
        print("   cp env_template.txt .env")
        return False
    print("✅ .env file found")
    return True

def check_dependencies():
    """Check if key dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import openai
        import requests
        import langdetect
        print("✅ Core dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("   Please install dependencies: pip install -r requirements.txt")
        return False

def create_logs_directory():
    """Ensure logs directory exists"""
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    print("✅ Logs directory ready")

def validate_api_keys():
    """Basic validation of API keys in .env"""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        news_api_key = os.getenv("NEWS_API_KEY", "")
        openai_api_key = os.getenv("OPENAI_API_KEY", "")
        
        if not news_api_key or news_api_key == "your_newsapi_key_here":
            print("⚠️ NEWS_API_KEY not configured in .env")
            return False
        
        if not openai_api_key or openai_api_key == "your_openai_api_key_here":
            print("⚠️ OPENAI_API_KEY not configured in .env")
            return False
        
        print("✅ API keys configured")
        return True
    except Exception as e:
        print(f"⚠️ Error checking API keys: {e}")
        return False

def start_server(host="0.0.0.0", port=8000, reload=True):
    """Start the uvicorn server"""
    print(f"\n🚀 Starting Veritas AI News Platform on {host}:{port}")
    print(f"📖 API Documentation: http://localhost:{port}/docs")
    print(f"🔍 Alternative Docs: http://localhost:{port}/redoc")
    print("Press Ctrl+C to stop the server\n")
    
    cmd = [
        "uvicorn", 
        "app.main:app",
        "--host", host,
        "--port", str(port)
    ]
    
    if reload:
        cmd.append("--reload")
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
    except FileNotFoundError:
        print("❌ uvicorn not found. Please install it: pip install uvicorn[standard]")

def main():
    """Main startup routine"""
    print("🌟 Veritas AI News Platform - Quick Start\n")
    
    # Pre-flight checks
    checks = [
        ("Python Version", check_python_version()),
        ("Environment File", check_env_file()),
        ("Dependencies", check_dependencies()),
    ]
    
    # Create logs directory
    create_logs_directory()
    
    # Validate API keys
    api_keys_ok = validate_api_keys()
    
    # Summary
    passed_checks = sum(1 for _, result in checks if result)
    total_checks = len(checks)
    
    print(f"\n📋 Pre-flight Check: {passed_checks}/{total_checks} passed")
    
    if passed_checks < total_checks:
        print("❌ Some checks failed. Please fix the issues above before starting.")
        return False
    
    if not api_keys_ok:
        print("⚠️ API keys not configured. The server will start but some features may not work.")
        response = input("Continue anyway? (y/N): ").lower()
        if response != 'y':
            print("👋 Setup your API keys in .env and try again")
            return False
    
    # Start server
    try:
        port = int(os.getenv("PORT", "8000"))
        host = os.getenv("HOST", "0.0.0.0")
        debug = os.getenv("DEBUG", "false").lower() == "true"
        
        start_server(host=host, port=port, reload=debug)
        return True
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)