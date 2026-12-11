#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:5000}"
DURATION="${2:-60}"

echo "==> Generating traffic to $BASE_URL for ${DURATION}s"
echo "    Watch dashboards at http://localhost:3000 (admin/admin)"
echo ""

END=$((SECONDS + DURATION))

while [ $SECONDS -lt $END ]; do
    # Normal traffic
    curl -sf "$BASE_URL/api/tasks" > /dev/null &
    curl -sf "$BASE_URL/api/health" > /dev/null &

    # Create tasks
    curl -sf -X POST "$BASE_URL/api/tasks" \
        -H "Content-Type: application/json" \
        -d '{"title":"Auto-generated task"}' > /dev/null &

    # Some slow requests
    if (( RANDOM % 5 == 0 )); then
        curl -sf "$BASE_URL/api/slow" > /dev/null &
    fi

    # Some error requests
    if (( RANDOM % 3 == 0 )); then
        curl -sf "$BASE_URL/api/error" > /dev/null 2>&1 &
    fi

    sleep 0.5
done

wait
echo "==> Traffic generation complete"
