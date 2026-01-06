# Phase 1.0 MVP - Production Runbook

**Document Version**: 1.0  
**Last Updated**: January 2025  
**Target Audience**: DevOps, Site Reliability Engineers, Developers

---

## Table of Contents
1. [Quick Start](#quick-start)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Running Tests](#running-tests)
5. [Environment Configuration](#environment-configuration)
6. [Monitoring & Health Checks](#monitoring--health-checks)
7. [Troubleshooting](#troubleshooting)
8. [Emergency Procedures](#emergency-procedures)

---

## Quick Start

### Prerequisites
- Python 3.11 or higher
- Docker & Docker Compose (for containerized deployment)
- Active API keys:
  - NewsAPI.org (https://newsapi.org/register)
  - OpenAI Platform (https://platform.openai.com/api-keys)

### Installation (5 minutes)

```bash
# 1. Clone repository
git clone <repository-url>
cd verites

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp env_template.txt .env
# Edit .env with your API keys

# 5. Verify setup
python test_setup.py
```

---

## Local Development

### Start Development Server

```bash
# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Start server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Access Points:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Run Tests

```bash
# Run all tests with coverage
pytest

# Run specific test file
pytest tests/test_budget.py -v

# Run without slow tests
pytest -m "not slow"

# Run integration tests only
pytest -m integration
```

---

## Docker Deployment

### Build and Run

```bash
# Build image
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

### Production Configuration

**docker-compose.yml** should use production .env:

```yaml
environment:
  - LOG_LEVEL=WARNING
  - LOG_JSON=true
  - CORS_ORIGINS=https://yourdomain.com
  - RATE_LIMIT_DEFAULT=100/minute
  - RATE_LIMIT_AI=20/minute
```

---

## Running Tests

### Test Suite Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── test_rate_limit.py       # Rate limiting tests
├── test_budget.py           # OpenAI budget enforcement tests
├── test_news_service.py     # NewsAPI integration tests
├── test_ai_service.py       # OpenAI integration tests
└── test_endpoints.py        # API endpoint integration tests
```

### Test Commands

```bash
# Full test suite with coverage report
pytest --cov=app --cov-report=html

# Fast tests only (skip integration)
pytest -m "not integration"

# Specific module
pytest tests/test_budget.py::test_budget_check_exceeds_daily_limit -v

# Stop on first failure
pytest -x

# Re-run failed tests
pytest --lf
```

### Coverage Reports

After running tests with `--cov-report=html`, open `htmlcov/index.html` in a browser to view detailed coverage.

**Phase 1 Target**: >80% code coverage

---

## Environment Configuration

### Critical Phase 1 Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEWS_API_KEY` | ✅ Yes | - | NewsAPI.org API key |
| `OPENAI_API_KEY` | ✅ Yes | - | OpenAI Platform API key |
| `CORS_ORIGINS` | ✅ Yes | `*` | Allowed CORS origins (comma-separated) |
| `RATE_LIMIT_DEFAULT` | ✅ Yes | `100/minute` | Default rate limit for all endpoints |
| `RATE_LIMIT_AI` | ✅ Yes | `20/minute` | Rate limit for AI analysis endpoints |
| `OPENAI_DAILY_TOKEN_BUDGET` | ✅ Yes | `200000` | Daily OpenAI token budget |
| `OPENAI_MAX_TOKENS_PER_REQUEST` | ✅ Yes | `2000` | Max tokens per OpenAI request |
| `OPENAI_MAX_REQUESTS_PER_MINUTE` | ✅ Yes | `60` | Max OpenAI requests per minute |
| `LOG_LEVEL` | No | `INFO` | Logging level (DEBUG/INFO/WARNING/ERROR) |
| `LOG_JSON` | No | `false` | Enable JSON structured logging |

### Production Best Practices

1. **CORS**: Never use `CORS_ORIGINS=*` in production
   ```bash
   CORS_ORIGINS=https://yourdomain.com,https://api.yourdomain.com
   ```

2. **API Keys**: Use secrets management (Azure Key Vault, AWS Secrets Manager, etc.)

3. **Logging**: Enable JSON logging for production monitoring
   ```bash
   LOG_JSON=true
   LOG_LEVEL=WARNING
   ```

4. **Budget**: Set conservative budgets initially
   ```bash
   OPENAI_DAILY_TOKEN_BUDGET=50000
   OPENAI_MAX_REQUESTS_PER_MINUTE=30
   ```

---

## Monitoring & Health Checks

### Health Endpoints

#### 1. Platform Health
```bash
curl http://localhost:8000/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "Veritas AI News Platform",
  "timestamp": "2025-01-07T12:00:00Z",
  "checks": {
    "newsapi": "configured",
    "openai": "configured"
  }
}
```

#### 2. AI Service Health (with Budget Status)
```bash
curl http://localhost:8000/api/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "Veritas AI Analysis Service",
  "configuration": {
    "model": "gpt-4o",
    "max_tokens": 1000,
    "multilingual_enabled": true
  },
  "budget": {
    "daily_tokens_used": 15420,
    "daily_token_budget": 200000,
    "daily_tokens_remaining": 184580,
    "percentage_used": 7.71
  }
}
```

### Log Monitoring

**Log Files:**
- Application logs: `logs/app.log` (rotates at 10MB, keeps 5 backups)
- Impact events: `logs/impact_events.jsonl` (high-impact article analyses)
- Memory log: `logs/memory_log.jsonl` (AI analysis history)

**Watch logs in real-time:**
```bash
# All logs
tail -f logs/app.log

# Impact events only
tail -f logs/impact_events.jsonl | jq .
```

### Key Metrics to Monitor

1. **Rate Limit Violations**: Search logs for `429` status codes
2. **Budget Exhaustion**: Check `/api/health` for `percentage_used > 80%`
3. **API Failures**: Monitor OpenAI/NewsAPI retry attempts
4. **High-Impact Events**: Count entries in `impact_events.jsonl`

---

## Troubleshooting

### Common Issues

#### 1. Rate Limit Errors (429 Too Many Requests)

**Symptom:**
```json
{
  "error": "Rate limit exceeded: 100 per 1 minute",
  "code": "RATE_LIMIT_EXCEEDED"
}
```

**Solutions:**
- Increase rate limits in `.env`:
  ```bash
  RATE_LIMIT_DEFAULT=200/minute
  RATE_LIMIT_AI=50/minute
  ```
- Implement client-side backoff
- Consider caching responses

#### 2. OpenAI Budget Exhausted

**Symptom:**
```json
{
  "error": "OpenAI daily budget exhausted (200000 tokens)",
  "code": "BUDGET_EXCEEDED"
}
```

**Solutions:**
- Increase daily budget:
  ```bash
  OPENAI_DAILY_TOKEN_BUDGET=500000
  ```
- Check for unusual usage patterns in logs
- Budget resets at midnight UTC

#### 3. NewsAPI Rate Limiting

**Symptom:**
```json
{
  "error": "NewsAPI rate limit exceeded"
}
```

**Solutions:**
- Enable caching:
  ```bash
  NEWS_CACHE_TTL_SECONDS=300  # 5 minutes
  ```
- Upgrade NewsAPI plan
- Retry logic handles this automatically (3 attempts with backoff)

#### 4. Secret Appearing in Logs

**Symptom:** API key visible in log output

**Solution:**
- Secret redaction is automatic in Phase 1
- Check `app/core/security.py` is imported
- Verify `install_secret_redaction_filter()` is called in `main.py`

#### 5. Service Unhealthy

**Symptom:**
```json
{
  "status": "unhealthy",
  "reason": "OpenAI API not configured"
}
```

**Solutions:**
- Verify `.env` file exists and has valid API keys
- Check API keys are not placeholders (`your_key_here`)
- Restart service: `docker-compose restart app`

---

## Emergency Procedures

### 1. Disable AI Analysis (Cost Overrun)

```bash
# In .env, set extremely low budget
OPENAI_DAILY_TOKEN_BUDGET=0

# Restart service
docker-compose restart app
```

All AI analysis requests will return 429 immediately.

### 2. Throttle Traffic (DDoS/Abuse)

```bash
# Reduce rate limits aggressively
RATE_LIMIT_DEFAULT=10/minute
RATE_LIMIT_AI=2/minute

# Restart service
docker-compose restart app
```

### 3. Enable Debug Logging

```bash
# In .env
LOG_LEVEL=DEBUG
LOG_JSON=false

# Restart and tail logs
docker-compose restart app
docker-compose logs -f app
```

### 4. Rollback to Previous Version

```bash
# Stop current version
docker-compose down

# Check out previous tag
git checkout v0.9.0

# Rebuild and start
docker-compose up -d --build
```

### 5. Clear Log Files (Disk Full)

```bash
# Backup first
cp -r logs logs_backup_$(date +%Y%m%d)

# Clear old logs (keeps last 100 lines)
tail -n 100 logs/app.log > logs/app.log.tmp && mv logs/app.log.tmp logs/app.log
tail -n 100 logs/memory_log.jsonl > logs/memory_log.jsonl.tmp && mv logs/memory_log.jsonl.tmp logs/memory_log.jsonl
```

---

## Performance Baselines

### Expected Response Times (p95)

| Endpoint | No Cache | With Cache |
|----------|----------|------------|
| `/health` | <50ms | <10ms |
| `/api/analyze` | <3s | N/A |
| `/api/news/latest` | <2s | <100ms |

### Resource Usage (Single Container)

- **Memory**: ~300MB baseline, ~500MB under load
- **CPU**: <10% idle, <50% under moderate load
- **Disk**: ~100MB logs per day with default settings

---

## Support & Escalation

For issues not covered in this runbook:

1. Check application logs: `docker-compose logs -f app`
2. Review health endpoints for budget/configuration issues
3. Verify environment variables against `env_template.txt`
4. Run test suite to verify infrastructure: `pytest`
5. Consult Phase 1 Release Report: `PHASE1_RELEASE_REPORT.md`

---

**Document End**
