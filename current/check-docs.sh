#!/usr/bin/env bash
set -euo pipefail
REPO=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
python3 -B "$REPO/current/test/docs_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/compiler_benchmark_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/workload_benchmark_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/findings_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/closure_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/bottleneck_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/milestone_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/license_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/instruction_cost_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/buffer_release_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/multi_compile_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/gate_architecture_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/current_tier_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/frozen_history_audit.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/gate_policy_suite.py" --root "$REPO" "$@"
python3 -B "$REPO/tools/root_hygiene.py" --root "$REPO" "$@"
