#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
exec python3 -B "$ROOT/talma_h1/test/docs_policy.py" --root "$ROOT" "$@"
