import time
import random
import logging

from flask import Flask, jsonify, request, g
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.sdk.resources import Resource

resource = Resource.create({"service.name": "taskflow-backend", "service.version": "1.0.0"})
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(endpoint="http://otel-collector:4317", insecure=True)
provider.add_span_processor(BatchSpanExporter(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [trace_id=%(otelTraceID)s] %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
)
ACTIVE_REQUESTS = Counter("http_requests_active", "Active HTTP requests")

TASKS = [
    {"id": 1, "title": "Set up Prometheus", "completed": True},
    {"id": 2, "title": "Configure Grafana dashboards", "completed": True},
    {"id": 3, "title": "Add OpenTelemetry tracing", "completed": False},
]


@app.before_request
def before_request():
    g.start_time = time.time()


@app.after_request
def after_request(response):
    latency = time.time() - g.start_time
    endpoint = request.path
    REQUEST_COUNT.labels(request.method, endpoint, response.status_code).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(latency)

    span = trace.get_current_span()
    trace_id = format(span.get_span_context().trace_id, "032x") if span.get_span_context().is_valid else "none"
    logger.info(
        "method=%s path=%s status=%s latency=%.3fs trace_id=%s",
        request.method, endpoint, response.status_code, latency, trace_id,
    )
    return response


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "version": "1.0.0"})


@app.route("/api/tasks")
def get_tasks():
    with tracer.start_as_current_span("get-tasks-db-query"):
        time.sleep(random.uniform(0.01, 0.05))
    return jsonify(TASKS)


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "title required"}), 400

    with tracer.start_as_current_span("create-task-db-insert"):
        time.sleep(random.uniform(0.02, 0.08))

    task = {"id": len(TASKS) + 1, "title": data["title"], "completed": False}
    TASKS.append(task)
    return jsonify(task), 201


@app.route("/api/slow")
def slow_endpoint():
    """Intentionally slow endpoint for testing latency alerts."""
    with tracer.start_as_current_span("slow-operation"):
        delay = random.uniform(0.5, 2.0)
        time.sleep(delay)
    return jsonify({"message": "slow response", "delay": delay})


@app.route("/api/error")
def error_endpoint():
    """Intentionally failing endpoint for testing error alerts."""
    if random.random() < 0.7:
        return jsonify({"error": "simulated failure"}), 500
    return jsonify({"message": "lucky success"})


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
