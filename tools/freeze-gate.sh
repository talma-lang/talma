#!/usr/bin/env bash
# tools/freeze-gate.sh <tier-number>
#
# Run the post-dogfood freeze gate for tier N (DESIGN.md section 3 step 4).
#
# Bootstrap is from talma_tierN/frozen.clif itself, not from the previous
# tier. This is what self-hosting means: a tier's frozen.clif compiles
# its own source byte-identically. For introducer tiers (T3, T5+),
# T_(N-1) cannot parse T_N's source by definition (T_N uses a feature
# T_(N-1) doesn't know), so a "T_(N-1).A -> T_N/src" check would fail
# even on a correct freeze.
#
# Steps:
#
#   1. Build T_N.A from talma_tierN/frozen.clif.
#   2. T_N.A self-emit on its own source. Result must equal frozen.clif.
#   3. Build T_N.B from T_N.A's clif (or equivalently from frozen.clif
#      again -- both should be byte-equal).
#   4. T_N.B self-emit must equal T_N.A self-emit (fixed-point).
#   5. Smoke tests: factorial -> exit 120; hello prints "hello, world".
#
# Each step prints a short status line. On any failure we exit nonzero
# and name the failed step. Designed to be the only command needed for
# tier verification, replacing the multi-command sequence we kept retyping.

set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: $0 <tier-number>" >&2
  exit 2
fi

N=$1

ROOT=$(cd "$(dirname "$0")/.." && pwd)
FROZEN="$ROOT/talma_tier$N/frozen.clif"
SRC="$ROOT/talma_tier$N/src/compiler.talma"
ASSEMBLER="$ROOT/assembler/target/release/talma_assembler"

for f in "$FROZEN" "$SRC" "$ASSEMBLER"; do
  if [[ ! -f "$f" ]]; then
    echo "freeze-gate: missing $f" >&2
    exit 2
  fi
done

# Use a per-tier scratch dir so concurrent runs don't collide.
SCRATCH=$(mktemp -d -t "talma-fg-t${N}-XXXXXX")
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-50s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "freeze-gate: $1" >&2; exit 1; }

echo "freeze-gate: T${N} (bootstrap from T${N}/frozen.clif)"

step "build T${N}.A from frozen.clif"
"$ASSEMBLER" "$FROZEN" "$SCRATCH/tN.A.o" >/dev/null 2>&1 || fail "assembler failed on T${N}/frozen.clif"
cc -o "$SCRATCH/tN.A" "$SCRATCH/tN.A.o" >/dev/null 2>&1 || fail "cc failed linking T${N}.A"
ok

step "T${N}.A self-emit equals T${N}/frozen.clif"
"$SCRATCH/tN.A" < "$SRC" > "$SCRATCH/tN.A.self.clif" 2>"$SCRATCH/err"
[[ -s "$SCRATCH/tN.A.self.clif" ]] || fail "T${N}.A produced empty output: $(cat "$SCRATCH/err")"
cmp -s "$FROZEN" "$SCRATCH/tN.A.self.clif" || fail "T${N}.A self-emit differs from frozen.clif"
ok

step "build T${N}.B from T${N}.A's self-emit"
"$ASSEMBLER" "$SCRATCH/tN.A.self.clif" "$SCRATCH/tN.B.o" >/dev/null 2>&1 || fail "assembler failed on T${N}.A self-emit"
cc -o "$SCRATCH/tN.B" "$SCRATCH/tN.B.o" >/dev/null 2>&1 || fail "cc failed linking T${N}.B"
ok

step "T${N}.B self-emit equals T${N}.A's self-emit"
"$SCRATCH/tN.B" < "$SRC" > "$SCRATCH/tN.B.self.clif"
cmp -s "$SCRATCH/tN.A.self.clif" "$SCRATCH/tN.B.self.clif" || fail "stronger fixed-point broken (T${N}.A and T${N}.B disagree)"
ok

# Smoke tests if golden inputs exist.
GOLDEN="$ROOT/talma_tier$N/test/golden"
if [[ -d "$GOLDEN" ]]; then
  if [[ -f "$GOLDEN/factorial.talma" ]]; then
    step "smoke: factorial -> exit 120"
    "$SCRATCH/tN.A" < "$GOLDEN/factorial.talma" > "$SCRATCH/fact.clif"
    "$ASSEMBLER" "$SCRATCH/fact.clif" "$SCRATCH/fact.o" >/dev/null 2>&1 || fail "assembler failed on factorial.clif"
    cc -o "$SCRATCH/fact" "$SCRATCH/fact.o" >/dev/null 2>&1 || fail "cc failed linking factorial"
    set +e
    "$SCRATCH/fact"
    ec=$?
    set -e
    [[ $ec -eq 120 ]] || fail "factorial exited $ec, expected 120"
    ok
  fi
  if [[ -f "$GOLDEN/hello.talma" ]]; then
    step "smoke: hello -> 'hello, world' + exit 0"
    "$SCRATCH/tN.A" < "$GOLDEN/hello.talma" > "$SCRATCH/hello.clif"
    "$ASSEMBLER" "$SCRATCH/hello.clif" "$SCRATCH/hello.o" >/dev/null 2>&1 || fail "assembler failed on hello.clif"
    cc -o "$SCRATCH/hello" "$SCRATCH/hello.o" >/dev/null 2>&1 || fail "cc failed linking hello"
    set +e
    "$SCRATCH/hello" > "$SCRATCH/hello.out"
    ec=$?
    set -e
    expected=$'hello, world'
    actual=$(cat "$SCRATCH/hello.out")
    if [[ "$actual" != "$expected" ]] || [[ $ec -ne 0 ]]; then
      fail "hello produced unexpected output (exit=$ec):"$'\n'"$actual"
    fi
    ok
  fi
fi

clif_size=$(wc -c < "$SCRATCH/tN.A.self.clif")
echo "freeze-gate: T${N} all checks pass (.clif size: $clif_size bytes)"
