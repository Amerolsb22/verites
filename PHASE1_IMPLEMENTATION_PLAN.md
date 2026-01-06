# Phase 1 Implementation Plan
## Veritas AI News Platform - MVP Release

**Date:** January 7, 2026  
**Target:** Production-ready Phase 1.0 release

---

## Implementation Checklist

### P0 - Critical (Must Complete)

- [ ] **Rate Limiting**
  - [ ] Create `app/core/rate_limit.py` with slowapi
  - [ ] Apply 100/min default for all `/api/*`
  - [ ] Apply 20/min for AI endpoints
  - [ ] Add exception handler in `app/main.py`

- [ ] **OpenAI Cost Controls**
  - [ ] Create `app/core/budget.py`
  - [ ] Token budget enforcement (daily limit)
  - [ ] Request rate limiting (per minute)
  - [ ] Per-request token caps
  - [ ] Batch endpoint cumulative enforcement

- [ ] **Retry Logic**
  - [ ] Create `app/core/retry.py` with tenacity
  - [ ] Add retry to NewsAPI calls in `news_service.py`
  - [ ] Add retry to OpenAI calls in `ai_service.py`
  - [ ] Exponential backoff (3-5 attempts)

- [ ] **Log Rotation & Sanitization**
  - [ ] Create `app/core/logging.py` with RotatingFileHandler
  - [ ] Create `app/core/security.py` with secret redaction
  - [ ] Apply SecretRedactionFilter globally
  - [ ] Configure 10MB max, 5 backups

- [ ] **Test Suite**
  - [ ] Create `tests/conftest.py` with fixtures
  - [ ] Create `tests/test_rate_limit.py`
  - [ ] Create `tests/test_budget.py`
  - [ ] Create `tests/test_news_service.py`
  - [ ] Create `tests/test_ai_service.py`
  - [ ] Create `tests/test_endpoints.py`
  - [ ] Add `pytest.ini`
  - [ ] Update `requirements.txt` with test dependencies

### P1 - High Priority

- [ ] **Configuration**
  - [ ] Enforce `ENABLE_MULTILINGUAL_ANALYSIS` flag in `ai_service.py`
  - [ ] Add CORS_ORIGINS env var (restrict from `*`)
  - [ ] Add all new env vars to `env_template.txt`

- [ ] **Unused Log Files**
  - [ ] Implement minimal `log_impact_event()` for `impact_events.jsonl`
  - [ ] Remove or implement `map_alerts.json`

- [ ] **Code Quality**
  - [ ] Remove duplicate `/api/articles/analyze-batch` endpoint
  - [ ] Standardize error response format
  - [ ] Add consistent error codes

- [ ] **Documentation**
  - [ ] Create `RUNBOOK_PHASE1.md`
  - [ ] Update `env_template.txt`
  - [ ] Update README if needed

---

## Commands Reference

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -v

# Run quick smoke test
python test_setup.py

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Access API docs
# http://localhost:8000/docs
```

### Docker Deployment

```bash
# Build and start
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f veritas-api

# Stop services
docker-compose down

# Full cleanup
docker-compose down -v
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_endpoints.py -v

# Run tests in quiet mode
pytest -q
```

### Troubleshooting

```bash
# Check rate limit status
curl http://localhost:8000/api/health

# Test rate limiting (will get 429 after threshold)
for i in {1..150}; do curl http://localhost:8000/health; done

# Check log files
tail -f logs/app.log

# Check OpenAI budget status
curl http://localhost:8000/api/health
```

---

## Rollback Plan

If issues are encountered after deployment:

1. **Revert to previous Docker image:**
   ```bash
   docker-compose down
   git checkout main
   docker-compose up -d
   ```

2. **Disable new features via environment:**
   - Set `RATE_LIMIT_DEFAULT=10000/minute` (effectively disable)
   - Set `OPENAI_DAILY_TOKEN_BUDGET=999999999` (effectively disable)
   - Restart service

3. **Emergency fixes:**
   - All new features are in isolated modules (`app/core/`)
   - Can be disabled by removing imports in `app/main.py`
   - Service degrades gracefully without rate limiting/budget

4. **Data safety:**
   - Logs are in mounted volumes (persist across restarts)
   - No database changes in Phase 1
   - API endpoints unchanged

---

## Success Criteria

- [ ] All P0 items completed
- [ ] Test suite passes with >70% coverage
- [ ] `test_setup.py` still passes
- [ ] Docker build succeeds
- [ ] API responds to all README endpoints
- [ ] Rate limiting works (429 after threshold)
- [ ] OpenAI budget enforcement works
- [ ] Logs rotate properly
- [ ] No secrets in logs

---

## Timeline

- **Day 1:** Steps 0-2 (Infrastructure + Core Changes)
- **Day 2:** Step 3 (Test Suite)
- **Day 3:** Step 4-5 (Docs + Validation)

**Total Estimated Time:** 2-3 days
