#!/usr/bin/env bash
# Build the current compiler and run the consolidated behavioral gate.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
cd "$ROOT"
SCRATCH=$(mktemp -d -t talma-gate-XXXXXX)
total_start=$SECONDS
trap 'rm -rf "$SCRATCH"' EXIT HUP INT TERM
export TALMA_GATE_SCRATCH="$SCRATCH"
: > "$SCRATCH/fault-counts"
: > "$SCRATCH/positive-counts"

section() {
  local name=$1
  shift
  local start=$SECONDS
  "$@"
  printf 'gate section %s: %s s\n' "$name" "$((SECONDS - start))"
}

section structural python3 tests/structural.py

if [ ! -x assembler/target/release/talma_assembler ]; then
  section assembler-build cargo build --release --locked --manifest-path assembler/Cargo.toml
fi
ASM=assembler/target/release/talma_assembler
mkdir -p assembler/target/release
section child-compiler-build bash -c '"$1" "$2/current/frozen.clif" "$3/child.o" && cc -o assembler/target/release/talma_compiler "$3/child.o"' _ "$ASM" "$ROOT" "$SCRATCH"
export TALMA_COMPILER="$ROOT/assembler/target/release/talma_compiler"

section parent python3 tests/parent.py
section legacy python3 tests/legacy.py
section behavior python3 tests/behavior.py
section restored python3 tests/restored.py
section strings-model bash -c '
  set -e
  out="$1/strings-model.out"
  bash arcs/strings/model/run.sh >"$out" 2>&1
  cat "$out"
  passes=$(grep -c " PASS$" "$out" || true)
  drops=$(grep -c "ok (caught by " "$out" || true)
  [ "$passes" -eq 6 ] && [ "$drops" -eq 3 ]
  printf "strings-model 3\n" >> "$1/fault-counts"
  printf "strings-model 6\n" >> "$1/positive-counts"
' _ "$SCRATCH"

total_faults=$(awk '{sum += $2} END {print sum + 0}' "$SCRATCH/fault-counts")
total_positive=$(awk '{sum += $2} END {print sum + 0}' "$SCRATCH/positive-counts")
printf 'positive arms run: %s\n' "$total_positive"
printf 'fault arms run: %s\n' "$total_faults"
for name in $(awk '{print $1}' "$SCRATCH/fault-counts" "$SCRATCH/positive-counts" | sort -u); do
  positive=$(awk -v name="$name" '$1 == name {sum += $2} END {print sum + 0}' "$SCRATCH/positive-counts")
  faults=$(awk -v name="$name" '$1 == name {sum += $2} END {print sum + 0}' "$SCRATCH/fault-counts")
  printf 'arm counts %s: positive=%s fault=%s\n' "$name" "$positive" "$faults"
done
printf 'gate total wall time: %s s\n' "$((SECONDS - total_start))"
printf 'gate: PASS\n'
