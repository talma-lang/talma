#!/usr/bin/env bash
# Per-step bootstrap check for T15 implementation.
#
# Bootstraps from T14b/frozen.clif (the parent tier's frozen seed) since T15's
# frozen.clif isn't updated until freeze.
#
# Usage: talma_tier15/check-step.sh
#
# Steps:
#   (1) Build T14b.A from T14b/frozen.clif.
#   (2) T14b.A emits T15 source -> clif_A.
#   (3) Build T15.A binary from clif_A.
#   (4) T15.A emits T15 source -> clif_B.
#   (5) INFO: report whether clif_A == clif_B (see note below).
#   (6) Build T15.B binary from clif_B.
#   (7) T15.B emits T15 source -> clif_C.
#   (8) PASS if clif_B == clif_C (fixed-point — the hard gate).
#
# The hard gate is (8): the child compiler must be a fixed point on its own
# source (clif_B == clif_C). This is the per-step proxy for the freeze
# criterion — at freeze, frozen.clif := clif_B and freeze-gate.sh's
# seed-vs-self comparison passes precisely because clif_B == clif_C.
#
# (5) clif_A == clif_B is NOT a gate, only a signal. clif_A is the PARENT's
# (T14b.A's) emit of T15 source; clif_B is the CHILD's (T15.A's). Any step
# that changes emit *behavior* (the whole point of T15 — emitTuple installs
# refcount headers) makes clif_A != clif_B by construction: the parent emits
# the old shape, the child the new. So (5) differing is EXPECTED once emit
# changes; (5) matching means the step left emit untouched (true for step 1,
# which only added defns). It's reported so an *unexpected* emit change stays
# visible, but it does not fail the check.
#
# Run this after every saved edit to talma_tier15/src/compiler.talma during
# implementation. Mirrors freeze-gate.sh's logic without the seed-vs-self
# comparison (which doesn't apply until the frozen.clif seed is updated at
# freeze).

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SRC="$ROOT/talma_tier15/src/compiler.talma"
PARENT_FROZEN="$ROOT/talma_tier14b/frozen.clif"

for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-t15-step-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-50s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
info() { printf '\033[33m%s\033[0m\n' "$1"; }

echo "T15 step check (bootstrap from T14b/frozen.clif)"

step "(1) build T14b.A from T14b/frozen.clif"
"$ASM" "$PARENT_FROZEN" "$SCRATCH/t14b.A.o" >/dev/null 2>&1 || fail "assembler on T14b/frozen.clif"
cc -o "$SCRATCH/t14b.A" "$SCRATCH/t14b.A.o" >/dev/null 2>&1 || fail "cc T14b.A"
ok

step "(2) T14b.A emits T15 source -> clif_A"
"$SCRATCH/t14b.A" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
ok

step "(3) build T15.A from clif_A"
"$ASM" "$SCRATCH/clif_A" "$SCRATCH/t15.A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
cc -o "$SCRATCH/t15.A" "$SCRATCH/t15.A.o" >/dev/null 2>&1 || fail "cc T15.A"
ok

step "(4) T15.A emits T15 source -> clif_B"
"$SCRATCH/t15.A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
ok

step "(5) clif_A == clif_B (signal, not a gate)"
if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
  info "same (emit unchanged vs parent)"
else
  info "differ (emit changed vs parent — expected once emitTuple/etc. change)"
fi

step "(6) build T15.B from clif_B"
"$ASM" "$SCRATCH/clif_B" "$SCRATCH/t15.B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
cc -o "$SCRATCH/t15.B" "$SCRATCH/t15.B.o" >/dev/null 2>&1 || fail "cc T15.B"
ok

step "(7) T15.B emits T15 source -> clif_C"
"$SCRATCH/t15.B" < "$SRC" > "$SCRATCH/clif_C"
ok

step "(8) clif_B == clif_C (fixed-point — hard gate)"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "fixed-point differs"
ok

# (9) External-program gate. Fixed-point proves SELF-hosting, not general
# correctness — the compiler self-supplies anything the synthesizer
# references (RC-prelude support fns), so "emitted program depends on ambient
# support" bugs are invisible to (8). This gate compiles a minimal NON-compiler
# program with a (data ...) type via T15.B and runs it: exercises data-decl ->
# RC-prelude-injection -> drop-walker in a program that does NOT self-supply
# the runtime support. Standing gate for every tier that synthesizes
# runtime-referencing output.
GOLDEN="$ROOT/talma_tier15/test/golden"
if [ -f "$GOLDEN/rc_extern_box.talma" ]; then
  step "(9) external-program gate: rc_extern_box -> exit 5"
  "$SCRATCH/t15.B" < "$GOLDEN/rc_extern_box.talma" > "$SCRATCH/box.clif" 2>"$SCRATCH/boxerr"
  [ -s "$SCRATCH/box.clif" ] || fail "rc_extern_box compile produced no output: $(head -3 "$SCRATCH/boxerr")"
  "$ASM" "$SCRATCH/box.clif" "$SCRATCH/box.o" >/dev/null 2>&1 || fail "assembler on rc_extern_box.clif"
  cc -o "$SCRATCH/box" "$SCRATCH/box.o" >/dev/null 2>&1 || fail "cc rc_extern_box"
  set +e; "$SCRATCH/box"; bec=$?; set -e
  [ "$bec" -eq 5 ] || fail "rc_extern_box exited $bec, expected 5"
  ok
fi

# (10) Sharing test — dec-below-zero, the load-bearing instrument for the
# missed-inc failure mode (the net-balance blind spot MT-2 can't see). Standard:
# the instrument must FIRE on an induced fault, not merely pass when balanced.
# balanced arm (inc present) -> exit 0; fault arm (inc removed -> dec past zero)
# -> exit 135. Both via T15.B. See test/sharing/README.md.
SHARING="$ROOT/talma_tier15/test/sharing"
if [ -f "$SHARING/share_fault.talma" ]; then
  step "(10) sharing: balanced -> 0, fault -> 135 (dec-below-zero fires)"
  # balanced arm
  "$SCRATCH/t15.B" < "$SHARING/share_balanced.talma" > "$SCRATCH/sb.clif" 2>/dev/null
  [ -s "$SCRATCH/sb.clif" ] || fail "share_balanced produced no output"
  "$ASM" "$SCRATCH/sb.clif" "$SCRATCH/sb.o" >/dev/null 2>&1 || fail "assembler on share_balanced"
  cc -o "$SCRATCH/sb" "$SCRATCH/sb.o" >/dev/null 2>&1 || fail "cc share_balanced"
  set +e; "$SCRATCH/sb"; sbec=$?; set -e
  [ "$sbec" -eq 0 ] || fail "share_balanced exited $sbec, expected 0 (dec-below-zero false-fired?)"
  # fault arm — instrument MUST fire
  "$SCRATCH/t15.B" < "$SHARING/share_fault.talma" > "$SCRATCH/sf.clif" 2>/dev/null
  [ -s "$SCRATCH/sf.clif" ] || fail "share_fault produced no output"
  "$ASM" "$SCRATCH/sf.clif" "$SCRATCH/sf.o" >/dev/null 2>&1 || fail "assembler on share_fault"
  cc -o "$SCRATCH/sf" "$SCRATCH/sf.o" >/dev/null 2>&1 || fail "cc share_fault"
  set +e; "$SCRATCH/sf"; sfec=$?; set -e
  [ "$sfec" -eq 135 ] || fail "share_fault exited $sfec, expected 135 (dec-below-zero did NOT fire on induced fault — dead instrument)"
  ok
fi

# (11) MT-2 — refcount balance over the fully-tracked-lifecycle set. A
# purpose-built tracked-only program (NOT a prelude counter, which would
# measure the wrong set — see test/mt2/README.md), observing balance directly
# via the refcount slot. balanced arm -> exit 0; fault arm (one dec removed ->
# imbalance) -> exit 1 (nonzero). Fire-on-fault standard.
MT2="$ROOT/talma_tier15/test/mt2"
if [ -f "$MT2/mt2_fault.talma" ]; then
  step "(11) MT-2: balanced -> 0, fault -> nonzero (imbalance observed)"
  "$SCRATCH/t15.B" < "$MT2/mt2_balanced.talma" > "$SCRATCH/m.clif" 2>/dev/null
  [ -s "$SCRATCH/m.clif" ] || fail "mt2_balanced produced no output"
  "$ASM" "$SCRATCH/m.clif" "$SCRATCH/m.o" >/dev/null 2>&1 || fail "assembler on mt2_balanced"
  cc -o "$SCRATCH/m" "$SCRATCH/m.o" >/dev/null 2>&1 || fail "cc mt2_balanced"
  set +e; "$SCRATCH/m"; mec=$?; set -e
  [ "$mec" -eq 0 ] || fail "mt2_balanced exited $mec, expected 0 (tracked-set balance broken)"
  "$SCRATCH/t15.B" < "$MT2/mt2_fault.talma" > "$SCRATCH/mf.clif" 2>/dev/null
  [ -s "$SCRATCH/mf.clif" ] || fail "mt2_fault produced no output"
  "$ASM" "$SCRATCH/mf.clif" "$SCRATCH/mf.o" >/dev/null 2>&1 || fail "assembler on mt2_fault"
  cc -o "$SCRATCH/mf" "$SCRATCH/mf.o" >/dev/null 2>&1 || fail "cc mt2_fault"
  set +e; "$SCRATCH/mf"; mfec=$?; set -e
  [ "$mfec" -ne 0 ] || fail "mt2_fault exited 0, expected nonzero (MT-2 did NOT observe the induced imbalance — dead)"
  ok
fi

clif_size=$(wc -c < "$SCRATCH/clif_B")
echo "all checks passed (.clif size: $clif_size bytes)"
