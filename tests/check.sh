#!/usr/bin/env bash
# Build the current compiler and run the consolidated behavioral gate.
set -euo pipefail

ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
cd "$ROOT"
SCRATCH=$(mktemp -d -t talma-gate-XXXXXX)
total_start=$SECONDS
trap 'rm -rf "$SCRATCH"' EXIT HUP INT TERM
export TALMA_GATE_SCRATCH="$SCRATCH"
: > "$SCRATCH/fault-counts"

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
section behavior python3 tests/behavior.py
section strings-model bash arcs/strings/model/run.sh
printf 'strings-model 3\n' >> "$SCRATCH/fault-counts"

total=$(awk '{sum += $2} END {print sum + 0}' "$SCRATCH/fault-counts")
printf 'fault arms run: %s\n' "$total"
printf 'gate total wall time: %s s\n' "$((SECONDS - total_start))"
printf 'gate: PASS\n'
