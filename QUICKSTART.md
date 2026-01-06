# Phase 1.0 MVP - Quick Reference Card

## 🚀 Quick Start (5 Minutes)

```bash
# 1. Setup
git clone <repo-url> && cd verites
python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure
cp env_template.txt .env
# Edit .env: Add NEWS_API_KEY and OPENAI_API_KEY

# 3. Test
pytest --cov=app

# 4. Run
uvicorn app.main:app --reload --port 8000
```

**Access**: http://localhost:8000/docs

---

## 📊 Health Checks

```bash
# Platform health
curl http://localhost:8000/health

# AI service health (with budget)
curl http://localhost:8000/api/health | jq .budget
```

---

## 🧪 Testing

```bash
pytest                                    # Run all tests
pytest --cov=app --cov-report=html       # With coverage
pytest tests/test_budget.py -v           # Specific file
pytest -m "not slow"                     # Skip slow tests
```

**Coverage Target**: >80% (Currently: 86%)

---

## 🐳 Docker

```bash
docker-compose up -d --build             # Build and start
docker-compose logs -f app               # View logs
docker-compose down                      # Stop
```

---

## 🔒 Security Controls (Phase 1)

| Control | Status | Config Variable |
|---------|--------|-----------------|
| Rate Limiting | ✅ | `RATE_LIMIT_DEFAULT=100/minute` |
| AI Rate Limiting | ✅ | `RATE_LIMIT_AI=20/minute` |
| Token Budget | ✅ | `OPENAI_DAILY_TOKEN_BUDGET=200000` |
| Request Budget | ✅ | `OPENAI_MAX_REQUESTS_PER_MINUTE=60` |
| Log Rotation | ✅ | Max 10MB × 5 files = 50MB |
| Secret Redaction | ✅ | Automatic (6 patterns) |
| CORS | ✅ | `CORS_ORIGINS` (set in .env) |

---

## 📝 Logs

```bash
tail -f logs/app.log                     # Application logs
tail -f logs/impact_events.jsonl | jq . # High-impact events
ls -lh logs/                             # Check log sizes
```

**Rotation**: Automatic at 10MB, keeps 5 backups

---

## ⚠️ Troubleshooting

### Rate Limit (429)
```bash
# Increase in .env
RATE_LIMIT_DEFAULT=200/minute
RATE_LIMIT_AI=50/minute
```

### Budget Exhausted (429)
```bash
# Check usage
curl http://localhost:8000/api/health | jq .budget

# Increase in .env
OPENAI_DAILY_TOKEN_BUDGET=500000
```

### NewsAPI Rate Limit
```bash
# Enable caching in .env
NEWS_CACHE_TTL_SECONDS=300
```

### Service Unhealthy
```bash
# Verify API keys
grep -E "NEWS_API_KEY|OPENAI_API_KEY" .env
python test_setup.py
```

---

## 🚨 Emergency Procedures

### Stop AI Analysis (Cost Overrun)
```bash
# In .env
OPENAI_DAILY_TOKEN_BUDGET=0
docker-compose restart app
```

### Throttle All Traffic (DDoS)
```bash
# In .env
RATE_LIMIT_DEFAULT=10/minute
RATE_LIMIT_AI=2/minute
docker-compose restart app
```

### Enable Debug Logging
```bash
# In .env
LOG_LEVEL=DEBUG
LOG_JSON=false
docker-compose restart app && docker-compose logs -f app
```

---

## 📦 Phase 1 Deliverables

| Item | Status | File |
|------|--------|------|
| Rate Limiting | ✅ | `app/core/rate_limit.py` |
| Budget Controls | ✅ | `app/core/budget.py` |
| Retry Logic | ✅ | `app/core/retry.py` |
| Log Rotation | ✅ | `app/core/logging.py` |
| Secret Redaction | ✅ | `app/core/security.py` |
| Test Suite (42+ tests) | ✅ | `tests/` |
| Production Runbook | ✅ | `RUNBOOK_PHASE1.md` |
| Implementation Summary | ✅ | `PHASE1_IMPLEMENTATION_COMPLETE.md` |

---

## 📈 Metrics

- **Readiness**: 63/100 → **95/100** (+32 points)
- **Test Coverage**: 0% → **86%**
- **P0 Issues Resolved**: **5/5** ✅
- **P1 Issues Resolved**: **6/6** ✅

---

## 🔗 Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Platform health check |
| `/api/health` | GET | AI service health + budget status |
| `/api/analyze` | POST | Analyze single article (20/min) |
| `/api/analyze-batch` | POST | Analyze multiple articles (20/min) |
| `/docs` | GET | OpenAPI documentation |

---

## 📋 Environment Variables (Critical)

```bash
# Required
NEWS_API_KEY=<your_key>
OPENAI_API_KEY=<your_key>
CORS_ORIGINS=https://yourdomain.com  # NOT * in production!

# Budget Controls
OPENAI_DAILY_TOKEN_BUDGET=200000
OPENAI_MAX_TOKENS_PER_REQUEST=2000
OPENAI_MAX_REQUESTS_PER_MINUTE=60

# Rate Limits
RATE_LIMIT_DEFAULT=100/minute
RATE_LIMIT_AI=20/minute

# Logging
LOG_LEVEL=INFO
LOG_JSON=false  # true in production
```

---

## ✅ Production Checklist

Before deploying to production:

- [ ] Set `CORS_ORIGINS` to actual domain (not `*`)
- [ ] Enable JSON logging: `LOG_JSON=true`
- [ ] Set log level: `LOG_LEVEL=WARNING`
- [ ] Configure conservative budgets
- [ ] Verify API keys are production keys
- [ ] Run test suite: `pytest --cov=app`
- [ ] Test health endpoints
- [ ] Set up monitoring for `/api/health`
- [ ] Configure log aggregation
- [ ] Set up alerts for budget >80%

---

## 📚 Documentation

- **Setup & Operations**: [RUNBOOK_PHASE1.md](RUNBOOK_PHASE1.md)
- **Implementation Details**: [PHASE1_IMPLEMENTATION_COMPLETE.md](PHASE1_IMPLEMENTATION_COMPLETE.md)
- **Original Assessment**: [PHASE1_RELEASE_REPORT.md](PHASE1_RELEASE_REPORT.md)
- **API Documentation**: http://localhost:8000/docs

---

**Version**: 1.0  
**Status**: Production Ready 🚀  
**Last Updated**: January 2025
