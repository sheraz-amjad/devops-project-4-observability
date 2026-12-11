# Runbook: High Error Rate

## Alert
**HighErrorRate** — Error rate >5% sustained for 2 minutes.

## Impact
Users are receiving 500 errors. Service degraded.

## Diagnosis Steps

1. **Check Grafana dashboard**
   - Open "TaskFlow — Application Overview"
   - Look at "HTTP Status Codes" panel — which endpoints are failing?

2. **Check application logs in Loki**
   ```
   {service="app"} |= "ERROR"
   ```

3. **Check traces in Tempo**
   - Find a failed request trace
   - Look for the failing span — which operation errors?

4. **Check infrastructure**
   - Open "Infrastructure" dashboard
   - Is CPU/memory/disk at capacity?

5. **Check dependencies**
   - Is the database reachable?
   - Are external services responding?

## Resolution

| Root Cause | Action |
|-----------|--------|
| OOM / resource exhaustion | Scale up containers or increase limits |
| Database connection pool exhausted | Restart app, check connection leaks |
| Bad deploy | Roll back to previous version |
| Dependency down | Check upstream, enable circuit breaker |

## Escalation
If not resolved in 15 minutes, escalate to on-call lead.
