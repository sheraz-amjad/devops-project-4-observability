# Observability Stack — Monitoring, Logging, Tracing & Alerting

A complete observability platform implementing all three pillars — metrics, logs, and traces — with correlated views, SLI/SLO tracking, alerting, and incident runbooks. Runs entirely on Docker Compose with zero cloud cost.

## Architecture

```
App (Flask + OTel SDK) → OpenTelemetry Collector → Tempo (traces)
                                                 → Prometheus (metrics)
                                                 → Loki (logs)
                       → Promtail ──────────────→ Loki
                       → Prometheus scrape ──────→ Prometheus
                                                        ↓
                                                   Alertmanager → Slack
                                                        ↓
                                                     Grafana (unified view)
```

## Tech Stack

| Pillar | Technology | Purpose |
|--------|-----------|---------|
| Metrics | Prometheus + Node Exporter + cAdvisor | Collect app, host, and container metrics |
| Logging | Loki + Promtail | Aggregate and query container logs |
| Tracing | OpenTelemetry + Tempo | Distributed tracing with span metrics |
| Dashboards | Grafana | Unified visualization for all three pillars |
| Alerting | Alertmanager | Route alerts to Slack by severity |
| Collection | OpenTelemetry Collector | Vendor-neutral telemetry pipeline |

## Project Structure

```
├── app/                          # Instrumented Flask app
│   ├── app.py                    # Prometheus metrics + OTel tracing
│   ├── Dockerfile
│   └── requirements.txt
├── prometheus/
│   ├── prometheus.yml            # Scrape configs
│   └── rules/alerts.yml          # Alert rules + SLI recording rules
├── alertmanager/
│   └── alertmanager.yml          # Routing: critical → #critical, warning → #warning
├── grafana/
│   ├── dashboards/               # Pre-built JSON dashboards
│   │   ├── application-overview.json
│   │   └── infrastructure.json
│   └── provisioning/             # Auto-configured datasources
├── loki/                         # Log aggregation config
├── promtail/                     # Docker log collection
├── tempo/                        # Distributed tracing backend
├── otel-collector/               # OpenTelemetry pipeline config
├── scripts/
│   └── generate-traffic.sh       # Load generator for demo
├── docs/
│   ├── architecture.md
│   └── runbooks/
│       └── high-error-rate.md    # Incident response runbook
└── docker-compose.yml            # Full 10-service stack
```

## Quick Start

```bash
# Start the full observability stack (10 services)
docker compose up -d --build

# Access the services
# Grafana:      http://localhost:3000  (admin/admin)
# Prometheus:   http://localhost:9090
# Alertmanager: http://localhost:9093
# App:          http://localhost:5000
# Tempo:        http://localhost:3200

# Generate traffic to populate dashboards
chmod +x scripts/generate-traffic.sh
./scripts/generate-traffic.sh http://localhost:5000 120
```

## Dashboards

### Application Overview
- Request rate (total, 2xx, 5xx)
- Latency percentiles (P50, P95, P99)
- Error rate gauge with thresholds
- Availability SLI gauge (SLO: 99.5%)
- HTTP status code distribution
- Requests by endpoint table

### Infrastructure
- CPU usage per host
- Memory usage per host
- Disk usage gauges
- Network I/O
- Container CPU usage

## Alerts

| Alert | Threshold | Severity |
|-------|-----------|----------|
| HighErrorRate | >5% errors for 2m | Critical |
| HighLatency | P95 >1s for 3m | Warning |
| AppDown | Unreachable for 1m | Critical |
| HighCPU | >85% for 5m | Warning |
| HighMemory | >90% for 5m | Critical |
| DiskLow | >85% for 10m | Warning |
| SLO Breach | Availability <99.5% for 5m | Critical |

## Failure Simulation

The app has built-in endpoints for testing alerts:

```bash
# Trigger latency alerts
curl http://localhost:5000/api/slow

# Trigger error alerts
curl http://localhost:5000/api/error

# Kill a container and watch alerts fire
docker compose stop app
# → AppDown alert fires after 1 minute
# → Grafana dashboard shows the gap
# → Restart: docker compose start app
```

## SLI/SLO Tracking

| SLI | SLO | Recording Rule |
|-----|-----|----------------|
| Availability | 99.5% | `sli:http_request_availability:ratio_rate5m` |
| Latency (P95) | <500ms | `sli:http_request_latency:p95_5m` |

## Correlated Observability

Logs → Traces: Promtail extracts `trace_id` from log lines → click in Grafana → opens Tempo trace.
Traces → Logs: Tempo datasource configured with `tracesToLogs` → click span → see related logs in Loki.
Traces → Metrics: Tempo generates span metrics → service map in Grafana.

## License

MIT
