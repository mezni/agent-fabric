
#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BACKEND_URL="${BACKEND_URL:-http://localhost:8000}"
FRONTEND_URL="${FRONTEND_URL:-http://localhost:5173}"
RUSTFS_URL="${RUSTFS_URL:-http://localhost:9000}"
RABBITMQ_URL="${RABBITMQ_URL:-http://localhost:15672}"

MAX_ATTEMPTS=30
SLEEP_SECONDS=2

echo "===================================="
echo " Agent Fabric - Local Validation"
echo "===================================="

fail() {
    echo "[FAIL] $1"
    exit 1
}

check_command() {
    command -v "$1" >/dev/null 2>&1 || fail "$1 is not installed"
}

wait_for_url() {
    local name="$1"
    local url="$2"

    echo "Waiting for $name..."

    for ((i = 1; i <= MAX_ATTEMPTS; i++)); do
        if curl --silent --fail --output /dev/null "$url"; then
            echo "[OK] $name is available"
            return 0
        fi
        sleep "$SLEEP_SECONDS"
    done

    fail "$name did not become available: $url"
}

check_command docker
check_command curl

[[ -f .env ]] || fail ".env is missing. Run make init-env first."

echo
echo "1. Validating Docker Compose configuration"
docker compose --env-file .env config --quiet

echo
echo "2. Starting the environment"
docker compose --env-file .env up -d --build

echo
echo "3. Checking backend liveness"
wait_for_url "Backend liveness" "$BACKEND_URL/health/live"

echo
echo "4. Checking frontend"
wait_for_url "Frontend" "$FRONTEND_URL"

echo
echo "5. Checking RustFS"
wait_for_url "RustFS" "$RUSTFS_URL/health"

echo
echo "6. Checking RabbitMQ Management"
wait_for_url "RabbitMQ Management" "$RABBITMQ_URL"

echo
echo "7. Checking backend readiness"

wait_for_url "Backend readiness" "$BACKEND_URL/health/ready"

echo
echo "8. Displaying Docker service status"
docker compose --env-file .env ps

echo
echo "===================================="
echo " Local validation completed"
echo "===================================="

