
#!/usr/bin/env bash

set -euo pipefail

echo "=================================="
echo " Agent Fabric - Environment Check"
echo "=================================="

check_command() {
    local command_name="$1"

    if command -v "$command_name" >/dev/null 2>&1; then
        echo "[OK] $command_name: $(command -v "$command_name")"
    else
        echo "[ERROR] $command_name is not installed"
        return 1
    fi
}

check_command docker
check_command uv
check_command pnpm
check_command git

echo
echo "Tool versions:"
docker --version
docker compose version
uv --version
pnpm --version
git --version

echo
if [[ -f .env ]]; then
    echo "[OK] Local .env file exists"
else
    echo "[WARNING] .env is missing. Run: make init-env"
fi

if [[ -f .env.example ]]; then
    echo "[OK] .env.example exists"
else
    echo "[ERROR] .env.example is missing"
    exit 1
fi

echo
echo "Environment check completed."

