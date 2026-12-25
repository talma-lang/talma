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
python3 -B "$REPO/current/test/k20_growth_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/k21_release_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/k22_valgrind_policy.py" --root "$REPO" "$@"
python3 -B "$REPO/current/test/k23_heap_classification.py" --root "$REPO" "$@"
python3 -B "$REPO/tools/root_hygiene.py" --root "$REPO" "$@"
