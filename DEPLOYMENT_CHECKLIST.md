# Production Deployment Checklist

**Version**: 1.0.0  
**Last Updated**: January 2026  
**Target Environment**: Production

Use this checklist before deploying Veritas AI News Platform to production.

---

## Pre-Deployment Checklist

### ✅ Environment Configuration

#### Required Environment Variables
These variables **MUST** be set before deployment:

- [ ] `NEWS_API_KEY` - Valid NewsAPI.org production key (not placeholder)
- [ ] `OPENAI_API_KEY` - Valid OpenAI production key (not placeholder)
- [ ] `CORS_ORIGINS` - Actual domain(s), **NOT** `*` wildcard
- [ ] `MODEL_NAME` - OpenAI model (e.g., `gpt-4o`, `gpt-4-turbo`)

#### Critical Security & Cost Controls
These variables **MUST** be configured appropriately:

- [ ] `RATE_LIMIT_DEFAULT` - Set to `100/minute` or lower
- [ ] `RATE_LIMIT_AI` - Set to `20/minute` or lower
- [ ] `OPENAI_DAILY_TOKEN_BUDGET` - Set conservatively (start with `50000`)
- [ ] `OPENAI_MAX_TOKENS_PER_REQUEST` - Set to `2000` or lower
- [ ] `OPENAI_MAX_REQUESTS_PER_MINUTE` - Set to `60` or lower

#### Recommended Production Settings

- [ ] `LOG_LEVEL=WARNING` - Reduce log noise in production
- [ ] `LOG_JSON=true` - Enable structured logging for log aggregation
- [ ] `NEWS_CACHE_TTL_SECONDS=300` - Enable 5-minute caching
- [ ] `ENABLE_EVENT_IMPACT_LOGGING=true` - Track high-impact events

---

## Safe Production Defaults

Copy this template to your production `.env` file:

```bash
# ================================
# PRODUCTION ENVIRONMENT CONFIGURATION
# ================================

# REQUIRED: API Keys (replace with actual keys)
NEWS_API_KEY=<your_production_newsapi_key>
OPENAI_API_KEY=<your_production_openai_key>

# REQUIRED: Security
CORS_ORIGINS=https://yourdomain.com,https://api.yourdomain.com

# AI Configuration
MODEL_NAME=gpt-4o
MAX_TOKENS=1000
TEMPERATURE=0.3

# Rate Limiting (conservative defaults)
RATE_LIMIT_DEFAULT=100/minute
RATE_LIMIT_AI=20/minute

# OpenAI Budget Controls (conservative defaults)
OPENAI_DAILY_TOKEN_BUDGET=50000
OPENAI_MAX_TOKENS_PER_REQUEST=2000
OPENAI_MAX_REQUESTS_PER_MINUTE=60

# Caching (reduces API calls)
NEWS_CACHE_TTL_SECONDS=300

# Logging (production-optimized)
LOG_LEVEL=WARNING
LOG_JSON=true

# Feature Flags
ENABLE_MULTILINGUAL_ANALYSIS=true
ENABLE_CREDIBILITY_TRACKER=true
ENABLE_EVENT_IMPACT_LOGGING=true

# Paths (defaults are fine)
MEMORY_LOG_PATH=logs/memory_log.jsonl
CREDIBILITY_DB_PATH=logs/credibility_db.json
EVENT_LOG_PATH=logs/impact_events.jsonl
```

---

## Deployment Steps

### 1. Pre-Deployment Validation

```bash
# 1. Verify all tests pass
pytest --cov=app --cov-report=term-missing

# 2. Check for test coverage (should be >80%)
pytest --cov=app --cov-report=term-missing | grep "TOTAL"

# 3. Verify environment configuration
python test_setup.py

# 4. Check for secrets in code (should return nothing)
grep -r "sk-[a-zA-Z0-9]\{20,\}" app/ || echo "✅ No OpenAI keys found"
grep -r "[0-9a-f]\{32\}" app/ || echo "✅ No NewsAPI keys found"

# 5. Verify .env is not committed
git status | grep ".env" && echo "❌ WARNING: .env is tracked!" || echo "✅ .env is ignored"
```

### 2. Docker Build & Test

```bash
# Build production image
docker-compose build

# Test container starts
docker-compose up -d

# Wait for startup (5 seconds)
sleep 5

# Verify health
curl http://localhost:8000/health
# Expected: {"status":"healthy",...}

curl http://localhost:8000/api/health
# Expected: {"status":"healthy","budget":{...},...}

# Check logs for errors
docker-compose logs app | grep -i error

# Stop test container
docker-compose down
```

### 3. Production Deployment

```bash
# 1. Tag the release
git tag -a v1.0.0 -m "Phase 1.0 MVP - Production Ready"
git push origin v1.0.0

# 2. Deploy to production (adjust for your platform)
# Docker Compose:
docker-compose -f docker-compose.prod.yml up -d --build

# Or Kubernetes:
# kubectl apply -f k8s/deployment.yml

# Or Cloud Platform:
# Follow platform-specific deployment instructions
```

---

## Post-Deployment Verification

### Health Checks (Critical)

Run these checks **immediately** after deployment:

```bash
# 1. Platform health
curl https://your-domain.com/health
# Expected: {"status":"healthy"}

# 2. AI service health with budget
curl https://your-domain.com/api/health
# Expected: {"status":"healthy","budget":{...}}

# 3. API documentation accessible
curl https://your-domain.com/docs
# Expected: 200 OK with HTML

# 4. CORS configured correctly
curl -H "Origin: https://your-frontend-domain.com" \
     -H "Access-Control-Request-Method: POST" \
     -X OPTIONS https://your-domain.com/api/analyze
# Expected: Access-Control-Allow-Origin header present

# 5. Rate limiting active
for i in {1..5}; do curl https://your-domain.com/health; done
# Expected: Some requests may return 429 if limit exceeded
```

### Functional Tests

```bash
# 1. Test AI analysis endpoint (will consume budget)
curl -X POST https://your-domain.com/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"content":"Federal Reserve announces interest rate decision affecting markets"}'
# Expected: 200 OK with analysis results

# 2. Check budget consumption
curl https://your-domain.com/api/health | jq .budget
# Expected: daily_tokens_used > 0

# 3. Verify logs are being written
docker-compose exec app ls -lh logs/
# Expected: app.log exists and is growing
```

### Monitoring Setup

Set up alerts for these metrics:

- [ ] **Budget Alert**: `/api/health` → `budget.percentage_used > 80%`
- [ ] **Error Rate**: Log aggregation → `ERROR` or `CRITICAL` level logs
- [ ] **Rate Limit Violations**: Log aggregation → `429` status codes
- [ ] **API Failures**: Log aggregation → OpenAI/NewsAPI retry attempts
- [ ] **Disk Usage**: Server monitoring → `logs/` directory size
- [ ] **Response Time**: APM → P95 latency for `/api/analyze` > 3s

---

## Rollback Procedures

### Immediate Rollback (Emergency)

If critical issues are detected, rollback immediately:

```bash
# 1. Stop current version
docker-compose down

# 2. Switch to previous version
git checkout v0.9.0  # or previous stable tag

# 3. Rebuild and restart
docker-compose up -d --build

# 4. Verify rollback successful
curl http://localhost:8000/health
```

### Partial Rollback (Cost Overrun)

If OpenAI costs are too high but service is stable:

```bash
# 1. Stop AI analysis (set budget to 0)
# Edit .env:
OPENAI_DAILY_TOKEN_BUDGET=0

# 2. Restart service
docker-compose restart app

# 3. Verify budget enforcement
curl http://localhost:8000/api/health | jq .budget
# Expected: daily_token_budget = 0

# All /api/analyze requests will now return 429 immediately
```

### Throttle Traffic (DDoS/Abuse)

If experiencing abuse or DDoS:

```bash
# 1. Reduce rate limits aggressively
# Edit .env:
RATE_LIMIT_DEFAULT=10/minute
RATE_LIMIT_AI=2/minute

# 2. Restart service
docker-compose restart app

# 3. Verify new limits active
# Make several requests - should get 429 quickly
```

---

## Common Deployment Issues

### Issue 1: Service reports unhealthy

**Symptom:**
```json
{"status":"unhealthy","reason":"OpenAI API not configured"}
```

**Solutions:**
1. Verify `OPENAI_API_KEY` is set in `.env`
2. Check key is not placeholder (`your_key_here`)
3. Restart container: `docker-compose restart app`

---

### Issue 2: CORS errors in frontend

**Symptom:**
```
Access to fetch at 'https://api.yourdomain.com' from origin 'https://yourdomain.com' 
has been blocked by CORS policy
```

**Solutions:**
1. Verify `CORS_ORIGINS` includes frontend domain
2. Use exact protocol and domain (no wildcards)
3. Restart service after changing `.env`

---

### Issue 3: Budget exhausted quickly

**Symptom:**
```json
{"error":"OpenAI daily budget exhausted (50000 tokens)","code":"BUDGET_EXCEEDED"}
```

**Solutions:**
1. Check `/api/health` to see actual usage
2. Increase budget in `.env`: `OPENAI_DAILY_TOKEN_BUDGET=200000`
3. Review `logs/memory_log.jsonl` for unusual patterns
4. Budget resets at midnight UTC

---

### Issue 4: High rate limit violations

**Symptom:**
Many 429 responses in logs

**Solutions:**
1. Increase limits: `RATE_LIMIT_DEFAULT=200/minute`
2. Implement client-side backoff/retry
3. Enable caching: `NEWS_CACHE_TTL_SECONDS=300`
4. Consider distributed rate limiting (Phase 2)

---

### Issue 5: Disk full from logs

**Symptom:**
```
OSError: [Errno 28] No space left on device
```

**Solutions:**
1. Check log sizes: `du -sh logs/`
2. Logs auto-rotate at 10MB × 5 files = 50MB max
3. If disk full, manually archive:
   ```bash
   tar -czf logs-backup-$(date +%Y%m%d).tar.gz logs/
   rm logs/*.log.*  # Remove old rotated logs
   ```

---

## Security Checklist

Before going to production, verify:

- [ ] `.env` file is in `.gitignore`
- [ ] No API keys committed to repository
- [ ] `CORS_ORIGINS` does not use `*` wildcard
- [ ] HTTPS/TLS enabled on production domain
- [ ] Rate limiting configured and tested
- [ ] Budget controls configured and tested
- [ ] Log rotation enabled (automatic in Phase 1)
- [ ] Secret redaction enabled (automatic in Phase 1)
- [ ] Regular security updates planned
- [ ] Incident response plan documented

---

## Performance Baselines

Expected performance metrics for Phase 1.0:

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| `/health` response time | <50ms | >200ms |
| `/api/analyze` response time | <3s | >5s |
| Test coverage | >80% | <75% |
| Memory usage (container) | ~500MB | >1GB |
| CPU usage (idle) | <10% | >50% |
| Daily budget consumption | <80% | >90% |
| Rate limit violations | <1% | >5% |

---

## Success Criteria

Deployment is successful when:

- ✅ All health checks return 200 OK
- ✅ `/api/health` shows budget status correctly
- ✅ Rate limiting returns 429 after threshold
- ✅ Budget enforcement returns 429 when exhausted
- ✅ Logs are being written to `logs/app.log`
- ✅ Secrets are redacted in logs
- ✅ CORS allows frontend domain
- ✅ No errors in application logs for 15 minutes
- ✅ Test analysis request completes successfully
- ✅ Monitoring alerts are configured

---

## Post-Deployment Tasks

After successful deployment:

1. **Monitor for 24 hours**
   - Check budget consumption every 4 hours
   - Review error logs every 4 hours
   - Verify rate limits are appropriate

2. **Document actual usage**
   - Record peak request rates
   - Record actual token consumption
   - Record average response times

3. **Adjust limits as needed**
   - Increase rate limits if legitimate traffic is blocked
   - Increase budget if running out before midnight UTC
   - Enable more caching if NewsAPI limits are hit

4. **Plan Phase 2**
   - Review [PHASE1_IMPLEMENTATION_COMPLETE.md](PHASE1_IMPLEMENTATION_COMPLETE.md) for Phase 2 items
   - Prioritize based on production learnings

---

## Support Contacts

For deployment issues:

1. Check [RUNBOOK_PHASE1.md](RUNBOOK_PHASE1.md) troubleshooting section
2. Review [PHASE1_IMPLEMENTATION_COMPLETE.md](PHASE1_IMPLEMENTATION_COMPLETE.md)
3. Check application logs: `docker-compose logs app`
4. Verify environment: `python test_setup.py`

---

**Checklist Version**: 1.0  
**Compatible with**: Veritas Platform v1.0.0  
**Last Reviewed**: January 2026
