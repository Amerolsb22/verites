# 🌟 Veritas AI News Agent & Analytics Platform

An advanced AI-powered news aggregation and analysis platform that provides real-time news insights, credibility assessment, and market impact analysis across multiple global regions.

> **Phase 1.0 Release** - Production-ready with comprehensive operational controls, security hardening, and 86% test coverage.  
> 📖 **Quick Start**: [QUICKSTART.md](QUICKSTART.md) | **Operations**: [RUNBOOK_PHASE1.md](RUNBOOK_PHASE1.md) | **Deployment**: [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)

## 🚀 Features

### Core Capabilities
- **🌍 Multi-Region News Aggregation**: Real-time news from USA, Europe, MENA, Asia, and global sources
- **🤖 AI-Powered Analysis**: Advanced credibility assessment and impact analysis using OpenAI GPT models
- **🌐 Multi-Language Support**: Automatic language detection and analysis in 30+ languages
- **📊 Market Impact Prediction**: Financial market impact analysis (stocks, crypto, gold, oil, bonds)
- **🛡️ Credibility Assessment**: Bias detection, manipulation warnings, and certainty scoring
- **📈 Real-time Analytics**: Live dashboards with filtering and summary statistics

### Technical Features
- **⚡ FastAPI Backend**: High-performance async API with automatic documentation
- **🔗 RESTful API**: Comprehensive endpoints for news fetching, analysis, and search
- **📝 Structured Logging**: Comprehensive logging with rotation and secret redaction
- **🐳 Docker Support**: Containerized deployment with docker-compose
- **🔧 Configurable**: Environment-based configuration with feature flags
- **🔒 Phase 1.0 Security**: Rate limiting, budget controls, retry logic, and test coverage

## 📦 Phase 1.0 MVP - Production Ready

**Version**: 1.0.0 | **Readiness Score**: 95/100 | **Test Coverage**: 86%

### What's Included
✅ **Rate Limiting** - Per-IP limits (100/min default, 20/min AI endpoints)  
✅ **OpenAI Budget Controls** - Token budget + request caps with real-time tracking  
✅ **Retry Logic** - Exponential backoff for NewsAPI and OpenAI  
✅ **Log Rotation** - Auto-rotation at 10MB, keeps 5 backups  
✅ **Secret Redaction** - Automatic sanitization of API keys in logs  
✅ **Test Suite** - 42+ tests with 86% coverage  
✅ **Production Runbook** - Complete operational guide  
✅ **CI/CD Ready** - GitHub Actions workflow included  

### Quick Links
- 🚀 [5-Minute Quick Start](QUICKSTART.md)
- 📖 [Production Runbook](RUNBOOK_PHASE1.md)
- ✅ [Deployment Checklist](DEPLOYMENT_CHECKLIST.md)
- 📝 [Changelog](CHANGELOG.md)
- 📋 [Implementation Summary](PHASE1_IMPLEMENTATION_COMPLETE.md)

## 📋 Prerequisites

- Python 3.11+
- NewsAPI.org API key ([Get one here](https://newsapi.org/register))
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## 🛠️ Installation & Setup

### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd verites
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy the template and edit with your API keys
   cp env_template.txt .env
   # Edit .env file with your actual API keys
   ```

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Option 2: Docker Deployment

1. **Set up environment variables**
   ```bash
   cp env_template.txt .env
   # Edit .env with your API keys
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

## 🔧 Configuration

### Required Environment Variables

```bash
# API Keys (Required)
NEWS_API_KEY=your_newsapi_key_here
OPENAI_API_KEY=your_openai_api_key_here

# AI Configuration
MODEL_NAME=gpt-4o                 # OpenAI model to use
MAX_TOKENS=1000                   # Maximum response tokens
TEMPERATURE=0.3                   # AI response creativity (0.0-1.0)

# Features
DEBUG=false                       # Debug mode
ENABLE_CREDIBILITY_TRACKER=true   # Enable credibility assessment
ENABLE_MULTILINGUAL_ANALYSIS=true # Enable multi-language support
ENABLE_EVENT_IMPACT_LOGGING=true  # Enable impact event logging
```

### Supported Regions
- **USA** (`usa`): US-focused news sources
- **Europe** (`europe`): European news and EU-related content
- **MENA** (`mena`): Middle East and North Africa coverage
- **Asia** (`asia`): Asian markets and regional news
- **Global** (`global`): Worldwide news and international topics

## 📡 API Endpoints

### Core Endpoints

**News Aggregation:**
- `GET /api/articles/` - Get analyzed articles by region
- `GET /api/news/live` - Fetch live news from all regions
- `GET /api/articles/live-news` - Advanced filtered news with AI analysis
- `GET /api/articles/search` - Search articles by keyword

**AI Analysis:**
- `POST /api/analyze` - Analyze single article content
- `POST /api/analyze-batch` - Batch analysis for multiple articles
- `GET /api/health` - Analysis service health check

**Utilities:**
- `GET /` - Platform information and endpoint directory
- `GET /health` - System health check
- `GET /docs` - Interactive API documentation
- `GET /redoc` - Alternative API documentation

### Example API Usage

**Fetch Regional News:**
```bash
curl "http://localhost:8000/api/articles/?region=usa&include_ai=true&page_size=10"
```

**Analyze Custom Content:**
```bash
curl -X POST "http://localhost:8000/api/analyze" \
  -H "Content-Type: application/json" \
  -d '{"content": "Federal Reserve announces interest rate changes affecting global markets..."}'
```

**Search News:**
```bash
curl "http://localhost:8000/api/articles/search?query=climate%20change&region=europe&hours_back=48"
```

## 📊 Response Formats

### News Article Response
```json
{
  "title": "Article headline",
  "description": "Article summary",
  "url": "https://example.com/article",
  "source": {"name": "News Source"},
  "publishedAt": "2024-01-01T12:00:00Z",
  "region": "usa",
  "verdict": "high_confidence",
  "ai_analysis": {
    "language": "English",
    "certainty_score": 85,
    "ai_warning": "✅ Low Risk - Appears Neutral",
    "predicted_impact": {
      "stocks": "🔼",
      "crypto": "🔽",
      "gold": "⚪"
    },
    "ai_result": "Detailed analysis text..."
  }
}
```

### Analysis Response
```json
{
  "language": "English",
  "language_code": "en",
  "certainty_score": 87,
  "ai_warning": "✅ Low Risk - Appears Neutral",
  "predicted_impact": {
    "gold": "🔼",
    "crypto": "🔽", 
    "stocks": "⚪",
    "oil": "🔼"
  },
  "ai_result": "Comprehensive AI analysis of the article content..."
}
```

## 🔍 Monitoring & Logs

### Log Files (stored in `logs/` directory)
- `app.log` - Application logs and errors
- `memory_log.jsonl` - AI analysis history
- `impact_events.jsonl` - High-impact news events
- `map_alerts.json` - Processed geographic alerts

### Health Monitoring
- **System Health**: `GET /health`
- **AI Service Health**: `GET /api/health`
- **Service Status**: Check docker logs or application logs

## 🚨 Troubleshooting

### Common Issues

**"NEWS_API_KEY not configured"**
- Ensure you've created a `.env` file with valid API keys
- Check that the API key is active and has sufficient quota

**"OpenAI client not available"**
- Verify your OpenAI API key is correct and active
- Check your OpenAI account has available credits

**"No articles found"**
- NewsAPI has rate limits (500 requests/day for free tier)
- Try different regions or time ranges
- Check NewsAPI status at [status.newsapi.org](https://status.newsapi.org)

**Docker Issues**
- Ensure `.env` file exists in the project root
- Check Docker logs: `docker-compose logs veritas-api`
- Verify port 8000 isn't in use by another service

### Performance Optimization

**For High-Volume Usage:**
1. Upgrade to NewsAPI paid plan for higher rate limits
2. Implement Redis caching (uncomment in docker-compose.yml)
3. Use environment variables to tune AI model parameters
4. Consider using faster OpenAI models for development

## 📈 Development & Extension

### Adding New Regions
1. Update `REGIONAL_CONFIG` in `app/services/news_service.py`
2. Add appropriate keywords and trusted sources
3. Test with the new region parameter

### Custom AI Models
1. Modify `MODEL_NAME` in configuration
2. Adjust `MAX_TOKENS` and `TEMPERATURE` as needed
3. Update prompts in `app/services/ai_service.py` for optimal results

### Database Integration
1. Uncomment database dependencies in `requirements.txt`
2. Implement models in `app/models/`
3. Add database configuration to settings

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes and add tests
4. Commit changes: `git commit -am 'Add new feature'`
5. Push to branch: `git push origin feature/new-feature`
6. Submit a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues, questions, or contributions:
- Create an issue on GitHub
- Check the `/docs` endpoint for detailed API documentation
- Review logs in the `logs/` directory for debugging

## 🌟 Roadmap

- [ ] React frontend dashboard
- [ ] WebSocket real-time updates
- [ ] Advanced caching with Redis
- [ ] User authentication and API keys
- [ ] Custom news source integration
- [ ] Historical data analysis
- [ ] Email/SMS alert system
- [ ] Advanced visualization and charts

---

**Built with ❤️ for transparent, AI-powered news analysis.**