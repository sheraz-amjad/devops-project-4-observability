# Architecture

## Three Pillars of Observability

```
┌────────────────────────────────────────────────────────────────┐
│                      Grafana (Dashboards)                       │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│   │ Prometheus   │  │  Loki       │  │  Tempo              │  │
│   │ (Metrics)    │  │  (Logs)     │  │  (Traces)           │  │
│   └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘  │
│          │                │                      │             │
│          └────────────────┼──────────────────────┘             │
│                           │                                    │
│                 ┌─────────▼─────────┐                         │
│                 │ OpenTelemetry     │                         │
│                 │ Collector         │                         │
│                 └─────────┬─────────┘                         │
│                           │                                    │
│              ┌────────────┼────────────┐                      │
│              ▼            ▼            ▼                       │
│         ┌────────┐  ┌──────────┐  ┌──────────┐              │
│         │  App   │  │  Node    │  │ cAdvisor │              │
│         │(Flask) │  │ Exporter │  │(Containers)│             │
│         └────────┘  └──────────┘  └──────────┘              │
└────────────────────────────────────────────────────────────────┘

Alertmanager ← Prometheus (fires alerts → Slack)
```

## Data Flow

| Pillar | Source | Collector | Storage | Visualization |
|--------|--------|-----------|---------|--------------|
| Metrics | App `/metrics` + Node Exporter + cAdvisor | Prometheus scrape | Prometheus TSDB | Grafana |
| Logs | Docker containers | Promtail → Loki | Loki | Grafana |
| Traces | App (OpenTelemetry SDK) | OTel Collector → Tempo | Tempo | Grafana |

## Correlation

Logs contain `trace_id` → click in Grafana Loki → jumps to Tempo trace view.
Traces link back to Loki logs via `traceToLogs` datasource config.
Tempo generates span metrics → stored in Prometheus → visible in service map.

## Alert Strategy

| Alert | Condition | Severity | Action |
|-------|-----------|----------|--------|
| HighErrorRate | >5% 5xx for 2m | Critical | Slack #critical |
| HighLatency | P95 >1s for 3m | Warning | Slack #warning |
| AppDown | Target unreachable 1m | Critical | Slack #critical |
| HighCPU | >85% for 5m | Warning | Slack #warning |
| HighMemory | >90% for 5m | Critical | Slack #critical |
| DiskLow | >85% for 10m | Warning | Slack #warning |
| SLO Breach | Availability <99.5% for 5m | Critical | Slack #critical |

## SLI/SLO

| SLI | SLO Target | Measurement |
|-----|-----------|-------------|
| Availability | 99.5% | 1 - (5xx / total requests) |
| Latency | P95 < 500ms | histogram_quantile(0.95, ...) |

## Trade-offs

| Decision | Why | Alternative |
|----------|-----|-------------|
| Loki over EFK | Lightweight, same query in Grafana | Elasticsearch — heavier, separate UI |
| Tempo over Jaeger | Native Grafana integration, exemplars | Jaeger — more mature, separate UI |
| OTel Collector as hub | Vendor-neutral, routes all signals | Direct export — simpler but less flexible |
| Promtail over Fluentd | Purpose-built for Loki, low overhead | Fluentd — more plugins, more config |
| Docker Compose (no cloud) | Zero cost, runs anywhere | Cloud-managed — costly for a demo |
