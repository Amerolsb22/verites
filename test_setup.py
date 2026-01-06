#!/usr/bin/env python3
"""
Test script to verify Veritas AI News Platform setup
Run this to check if your environment is configured correctly
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    try:
        from app.core.config import settings
        from app.services.ai_service import analyze_article
        from app.services.news_service import fetch_latest_articles_by_region
        from app.main import app
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_configuration():
    """Test configuration and environment variables"""
    print("\n🔧 Testing configuration...")
    try:
        from app.core.config import settings
        
        checks = {
            "NEWS_API_KEY": bool(settings.NEWS_API_KEY and settings.NEWS_API_KEY != "your_newsapi_key_here"),
            "OPENAI_API_KEY": bool(settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key_here"),
            "MODEL_NAME": bool(settings.MODEL_NAME),
            "Logs directory": Path("logs").exists()
        }
        
        all_good = True
        for check, status in checks.items():
            if status:
                print(f"✅ {check}: Configured")
            else:
                print(f"❌ {check}: Missing or not configured")
                all_good = False
        
        return all_good
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

async def test_ai_service():
    """Test AI analysis service"""
    print("\n🤖 Testing AI service...")
    try:
        from app.services.ai_service import analyze_article
        
        test_content = "This is a test article about market developments and economic growth."
        result = await analyze_article(test_content)
        
        if result.get("error"):
            print(f"⚠️ AI service error: {result['error']}")
            return False
        else:
            print("✅ AI service working")
            print(f"   Language detected: {result.get('language', 'Unknown')}")
            print(f"   Certainty score: {result.get('certainty_score', 0)}")
            return True
    except Exception as e:
        print(f"❌ AI service error: {e}")
        return False

async def test_news_service():
    """Test news fetching service"""
    print("\n📰 Testing news service...")
    try:
        from app.services.news_service import fetch_latest_articles_by_region
        
        # Test with a small request
        articles = await fetch_latest_articles_by_region(
            region="global",
            include_ai_analysis=False,
            page_size=2
        )
        
        if articles and articles[0].get("error"):
            print(f"⚠️ News service error: {articles[0].get('message', 'Unknown error')}")
            return False
        elif articles:
            print(f"✅ News service working - fetched {len(articles)} articles")
            if articles[0].get("title"):
                print(f"   Sample title: {articles[0]['title'][:60]}...")
            return True
        else:
            print("⚠️ News service returned no articles")
            return False
    except Exception as e:
        print(f"❌ News service error: {e}")
        return False

def test_api_endpoints():
    """Test that FastAPI app can be created"""
    print("\n🌐 Testing API setup...")
    try:
        from app.main import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        # Test root endpoint
        response = client.get("/")
        if response.status_code == 200:
            print("✅ Root endpoint working")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
            return False
        
        # Test health endpoint
        response = client.get("/health")
        if response.status_code in [200, 503]:  # 503 is ok if APIs not configured
            print("✅ Health endpoint working")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
        
        print("✅ API endpoints working")
        return True
    except Exception as e:
        print(f"❌ API setup error: {e}")
        return False

async def main():
    """Run all tests"""
    print("🚀 Veritas AI News Platform - Setup Test\n")
    
    tests = [
        ("Imports", test_imports()),
        ("Configuration", test_configuration()),
        ("AI Service", await test_ai_service()),
        ("News Service", await test_news_service()),
        ("API Endpoints", test_api_endpoints())
    ]
    
    passed = sum(1 for _, result in tests if result)
    total = len(tests)
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\n🚀 To start the server, run:")
        print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        print("\n📖 API documentation will be available at:")
        print("   http://localhost:8000/docs")
    else:
        print("⚠️ Some tests failed. Please check the configuration:")
        print("   1. Ensure you have created a .env file with valid API keys")
        print("   2. Check that all dependencies are installed: pip install -r requirements.txt")
        print("   3. Verify your API keys are valid and active")
    
    return passed == total

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    Path("logs").mkdir(exist_ok=True)
    
    try:
        import uvloop
        asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
    except ImportError:
        pass  # uvloop not available, use default event loop
    
    success = asyncio.run(main())
    sys.exit(0 if success else 1)