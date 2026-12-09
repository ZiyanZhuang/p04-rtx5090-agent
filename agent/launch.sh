#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
export OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-4}
export P04_AGENT_MAX_TOKENS=${P04_AGENT_MAX_TOKENS:-5200}
python="${P04_AGENT_PYTHON:-python3}"
if [[ -x "$root/.venv/bin/python" ]]; then python="$root/.venv/bin/python"; fi
exec "$python" -u "$root/agent.py" "$@"
