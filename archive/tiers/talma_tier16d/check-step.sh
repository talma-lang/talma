#!/usr/bin/env bash
# Per-step bootstrap check for T16D (arg-inc) implementation.
#
# Bootstraps from T16c/frozen.clif (the parent tier's frozen seed) since T16D's
# frozen.clif isn't updated until freeze.
#
# Usage: talma_tier16d/check-step.sh
#
# Steps:
#   (1) Build P (parent, T16c.A) from T16c/frozen.clif.
#   (2) P emits T16D source -> clif_A.
#   (3) Build A (child, T16D.A) from clif_A.
#   (4) A emits T16D source -> clif_B.
#   (5) INFO: report whether clif_A == clif_B (see note below).
#   (6) Build B (child, T16D.B) from clif_B.
#   (7) B emits T16D source -> clif_C.
#   (8) PASS if clif_B == clif_C (fixed-point — the hard gate).
#
# The hard gate is (8): the child compiler must be a fixed point on its own
# source (clif_B == clif_C). This is the per-step proxy for the freeze
# criterion — at freeze, frozen.clif := clif_B and freeze-gate.sh's
# seed-vs-self comparison passes precisely because clif_B == clif_C.
#
# (5) clif_A == clif_B is NOT a gate, only a signal. clif_A is the PARENT's
# (T16c.A's) emit of T16D source; clif_B is the CHILD's (T16D.A's). Any step
# that changes emit *behavior* makes clif_A != clif_B by construction: the
# parent emits the old shape, the child the new. T16D's feature is a crwTerm
# rewrite (arg-pass ownership accounting) — it changes the EMITTED program, so
# (5) differing is EXPECTED once arg-inc / transfer-aware drop changes land;
# (5) matching means the step left injection untouched. It's reported so an
# *unexpected* emit change stays visible, but it does not fail the check.
#
# Run this after every saved edit to talma_tier16d/src/compiler.talma during
# implementation. Mirrors freeze-gate.sh's logic without the seed-vs-self
# comparison (which doesn't apply until the frozen.clif seed is updated at
# freeze).

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SRC="$ROOT/talma_tier16d/src/compiler.talma"
PARENT_FROZEN="$ROOT/talma_tier16c/frozen.clif"

for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-t16d-step-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-50s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
info() { printf '\033[33m%s\033[0m\n' "$1"; }

echo "T16D step check (bootstrap from T16c/frozen.clif)"

step "(1) build P (T16c.A) from T16c/frozen.clif"
"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on T16c/frozen.clif"
cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
ok

step "(2) P emits T16D source -> clif_A"
"$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
ok

step "(3) build A (T16D.A) from clif_A"
"$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
ok

step "(4) A emits T16D source -> clif_B"
"$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
ok

step "(5) clif_A == clif_B (signal, not a gate)"
if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
  info "same (RC injection unchanged vs parent)"
else
  info "differ (emit changed vs parent — expected once arg-inc lands)"
fi

step "(6) build B (T16D.B) from clif_B"
"$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
ok

step "(7) B emits T16D source -> clif_C"
"$SCRATCH/B" < "$SRC" > "$SCRATCH/clif_C"
ok

step "(8) clif_B == clif_C (fixed-point — hard gate)"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "fixed-point differs"
ok

# (9) External-program gate. Fixed-point proves SELF-hosting, not general
# correctness — the compiler self-supplies anything the synthesizer
# references (RC-prelude support fns), so "emitted program depends on ambient
# support" bugs are invisible to (8). This gate compiles a minimal NON-compiler
# program with a (data ...) type via T16D.B and runs it: exercises data-decl ->
# RC-prelude-injection -> drop-walker in a program that does NOT self-supply
# the runtime support. Standing gate for every tier that synthesizes
# runtime-referencing output.
GOLDEN="$ROOT/talma_tier16d/test/golden"
if [ -f "$GOLDEN/rc_extern_box.talma" ]; then
  step "(9) external-program gate: rc_extern_box -> exit 5"
  "$SCRATCH/B" < "$GOLDEN/rc_extern_box.talma" > "$SCRATCH/box.clif" 2>"$SCRATCH/boxerr"
  [ -s "$SCRATCH/box.clif" ] || fail "rc_extern_box compile produced no output: $(head -3 "$SCRATCH/boxerr")"
  "$ASM" "$SCRATCH/box.clif" "$SCRATCH/box.o" >/dev/null 2>&1 || fail "assembler on rc_extern_box.clif"
  cc -o "$SCRATCH/box" "$SCRATCH/box.o" >/dev/null 2>&1 || fail "cc rc_extern_box"
  set +e; "$SCRATCH/box"; bec=$?; set -e
  [ "$bec" -eq 5 ] || fail "rc_extern_box exited $bec, expected 5"
  ok
fi

# (9b) [T16A] External-program CLOSURE->RC gate. The FnType analog of (9):
# a non-compiler program that constructs a closure, binds it in non-tail
# position, calls it indirectly, and drops it at scope-end via the injected
# talmaDropClosure — in a program that does NOT self-supply the RC runtime.
# Surfaces "talmaDropClosure not injected / undefined" bugs the fixed-point
# check is blind to. See test/golden/rc_closure.talma.
if [ -f "$GOLDEN/rc_closure.talma" ]; then
  step "(9b) external-program closure gate: rc_closure -> exit 9"
  "$SCRATCH/B" < "$GOLDEN/rc_closure.talma" > "$SCRATCH/clo.clif" 2>"$SCRATCH/cloerr"
  [ -s "$SCRATCH/clo.clif" ] || fail "rc_closure compile produced no output: $(head -3 "$SCRATCH/cloerr")"
  "$ASM" "$SCRATCH/clo.clif" "$SCRATCH/clo.o" >/dev/null 2>&1 || fail "assembler on rc_closure.clif"
  cc -o "$SCRATCH/clo" "$SCRATCH/clo.o" >/dev/null 2>&1 || fail "cc rc_closure"
  set +e; "$SCRATCH/clo"; cec=$?; set -e
  [ "$cec" -eq 9 ] || fail "rc_closure exited $cec, expected 9 (closure construct/call/drop path)"
  ok
fi

# (10) Sharing test — dec-below-zero, the load-bearing instrument for the
# missed-inc failure mode (the net-balance blind spot MT-2 can't see). Standard:
# the instrument must FIRE on an induced fault, not merely pass when balanced.
# balanced arm (inc present) -> exit 0; fault arm (inc removed -> dec past zero)
# -> exit 135. Both via T16D.B. See test/sharing/README.md.
SHARING="$ROOT/talma_tier16d/test/sharing"
if [ -f "$SHARING/share_fault.talma" ]; then
  step "(10) sharing: balanced -> 0, fault -> 135 (dec-below-zero fires)"
  "$SCRATCH/B" < "$SHARING/share_balanced.talma" > "$SCRATCH/sb.clif" 2>/dev/null
  [ -s "$SCRATCH/sb.clif" ] || fail "share_balanced produced no output"
  "$ASM" "$SCRATCH/sb.clif" "$SCRATCH/sb.o" >/dev/null 2>&1 || fail "assembler on share_balanced"
  cc -o "$SCRATCH/sb" "$SCRATCH/sb.o" >/dev/null 2>&1 || fail "cc share_balanced"
  set +e; "$SCRATCH/sb"; sbec=$?; set -e
  [ "$sbec" -eq 0 ] || fail "share_balanced exited $sbec, expected 0 (dec-below-zero false-fired?)"
  "$SCRATCH/B" < "$SHARING/share_fault.talma" > "$SCRATCH/sf.clif" 2>/dev/null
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
MT2="$ROOT/talma_tier16d/test/mt2"
if [ -f "$MT2/mt2_fault.talma" ]; then
  step "(11) MT-2: balanced -> 0, fault -> nonzero (imbalance observed)"
  "$SCRATCH/B" < "$MT2/mt2_balanced.talma" > "$SCRATCH/m.clif" 2>/dev/null
  [ -s "$SCRATCH/m.clif" ] || fail "mt2_balanced produced no output"
  "$ASM" "$SCRATCH/m.clif" "$SCRATCH/m.o" >/dev/null 2>&1 || fail "assembler on mt2_balanced"
  cc -o "$SCRATCH/m" "$SCRATCH/m.o" >/dev/null 2>&1 || fail "cc mt2_balanced"
  set +e; "$SCRATCH/m"; mec=$?; set -e
  [ "$mec" -eq 0 ] || fail "mt2_balanced exited $mec, expected 0 (tracked-set balance broken)"
  "$SCRATCH/B" < "$MT2/mt2_fault.talma" > "$SCRATCH/mf.clif" 2>/dev/null
  [ -s "$SCRATCH/mf.clif" ] || fail "mt2_fault produced no output"
  "$ASM" "$SCRATCH/mf.clif" "$SCRATCH/mf.o" >/dev/null 2>&1 || fail "assembler on mt2_fault"
  cc -o "$SCRATCH/mf" "$SCRATCH/mf.o" >/dev/null 2>&1 || fail "cc mt2_fault"
  set +e; "$SCRATCH/mf"; mfec=$?; set -e
  [ "$mfec" -ne 0 ] || fail "mt2_fault exited 0, expected nonzero (MT-2 did NOT observe the induced imbalance — dead)"
  ok
fi

# (12) [T16A] Closure sharing test — dec-below-zero on a CLOSURE record. The
# closure analog of (10): T16A adds FnType to the tracked set, so this is the
# adversarial check that dec-below-zero discriminates on a closure value.
# balanced arm (share inc present) -> exit 0; fault arm (closure-inc removed ->
# dec past zero) -> exit 135. Both via T16D.B. See test/sharing/CLOSURE_README.md.
CSHARING="$ROOT/talma_tier16d/test/sharing"
if [ -f "$CSHARING/closure_share_fault.talma" ]; then
  step "(12) closure sharing: balanced -> 0, fault -> 135 (dec-below-zero fires)"
  "$SCRATCH/B" < "$CSHARING/closure_share_balanced.talma" > "$SCRATCH/csb.clif" 2>/dev/null
  [ -s "$SCRATCH/csb.clif" ] || fail "closure_share_balanced produced no output"
  "$ASM" "$SCRATCH/csb.clif" "$SCRATCH/csb.o" >/dev/null 2>&1 || fail "assembler on closure_share_balanced"
  cc -o "$SCRATCH/csb" "$SCRATCH/csb.o" >/dev/null 2>&1 || fail "cc closure_share_balanced"
  set +e; "$SCRATCH/csb"; csbec=$?; set -e
  [ "$csbec" -eq 0 ] || fail "closure_share_balanced exited $csbec, expected 0 (dec-below-zero false-fired on a closure?)"
  "$SCRATCH/B" < "$CSHARING/closure_share_fault.talma" > "$SCRATCH/csf.clif" 2>/dev/null
  [ -s "$SCRATCH/csf.clif" ] || fail "closure_share_fault produced no output"
  "$ASM" "$SCRATCH/csf.clif" "$SCRATCH/csf.o" >/dev/null 2>&1 || fail "assembler on closure_share_fault"
  cc -o "$SCRATCH/csf" "$SCRATCH/csf.o" >/dev/null 2>&1 || fail "cc closure_share_fault"
  set +e; "$SCRATCH/csf"; csfec=$?; set -e
  [ "$csfec" -eq 135 ] || fail "closure_share_fault exited $csfec, expected 135 (dec-below-zero did NOT fire on induced missed-closure-inc — dead instrument)"
  ok
fi

# (13) [T16C] Caller-side dead-path drop tests. See test/deadpath/README.md.
#  (13a) placement-moved: the dead branch gains a talmaDropBox T15 didn't emit
#        (STRUCTURAL grep of the CLIF), and the program runs clean (exit 42).
#  (13b) retain-not-dropped: a retained-into-cell value absent on both arms is
#        NOT dropped (finding-5 no-double-free) — poison silent, exit 7 not 170.
#  (13c) capture-not-dropped: a lambda-captured value is NOT dropped on the
#        capturing arm (usedBelow scans lambda bodies) — exit 7.
DEADPATH="$ROOT/talma_tier16d/test/deadpath"
if [ -f "$DEADPATH/dp_placement_moved.talma" ]; then
  step "(13a) dead-path placement moved: dead branch drops, runs clean -> 42"
  "$SCRATCH/B" < "$DEADPATH/dp_placement_moved.talma" > "$SCRATCH/dpm.clif" 2>/dev/null
  [ -s "$SCRATCH/dpm.clif" ] || fail "dp_placement_moved produced no output"
  grep -q "talmaDropBox" "$SCRATCH/dpm.clif" || fail "dp_placement_moved: NO talmaDropBox in CLIF — placement did NOT move (no-op, scope-end-in-disguise)"
  "$ASM" "$SCRATCH/dpm.clif" "$SCRATCH/dpm.o" >/dev/null 2>&1 || fail "assembler on dp_placement_moved"
  cc -o "$SCRATCH/dpm" "$SCRATCH/dpm.o" >/dev/null 2>&1 || fail "cc dp_placement_moved"
  set +e; "$SCRATCH/dpm"; dpmec=$?; set -e
  [ "$dpmec" -eq 42 ] || fail "dp_placement_moved exited $dpmec, expected 42 (dead-branch drop unsound?)"
  ok

  step "(13b) retain-not-dropped: poison silent (no-double-free) -> 7"
  "$SCRATCH/B" < "$DEADPATH/dp_retain_not_dropped.talma" > "$SCRATCH/dpr.clif" 2>/dev/null
  [ -s "$SCRATCH/dpr.clif" ] || fail "dp_retain_not_dropped produced no output"
  "$ASM" "$SCRATCH/dpr.clif" "$SCRATCH/dpr.o" >/dev/null 2>&1 || fail "assembler on dp_retain_not_dropped"
  cc -o "$SCRATCH/dpr" "$SCRATCH/dpr.o" >/dev/null 2>&1 || fail "cc dp_retain_not_dropped"
  set +e; "$SCRATCH/dpr"; dprec=$?; set -e
  [ "$dprec" -eq 7 ] || fail "dp_retain_not_dropped exited $dprec, expected 7 (170=0xAA means a RETAINED value was dropped — no-double-free guarantee broken)"
  ok

  step "(13c) capture-not-dropped: lambda-captured value not dropped -> 7"
  "$SCRATCH/B" < "$DEADPATH/dp_capture_not_dropped.talma" > "$SCRATCH/dpc.clif" 2>/dev/null
  [ -s "$SCRATCH/dpc.clif" ] || fail "dp_capture_not_dropped produced no output"
  "$ASM" "$SCRATCH/dpc.clif" "$SCRATCH/dpc.o" >/dev/null 2>&1 || fail "assembler on dp_capture_not_dropped"
  cc -o "$SCRATCH/dpc" "$SCRATCH/dpc.o" >/dev/null 2>&1 || fail "cc dp_capture_not_dropped"
  set +e; "$SCRATCH/dpc"; dpcec=$?; set -e
  [ "$dpcec" -eq 7 ] || fail "dp_capture_not_dropped exited $dpcec, expected 7 (a lambda-captured value was dropped — usedBelow missed the lambda body)"
  ok
fi

# (14) [T16D] Arg-pass ownership accounting (arg-inc) tests — the FIRE-ON-FAULT
# standard. Each program exercises a UAF/double-free that frozen T16c EXHIBITS
# (verified) and arg-inc RESOLVES. Both arms are checked against actual binaries:
#   P (parent, T16c.A built in step 1) must FIRE the fault (170/177 poison).
#   B (child, T16D.B) must be SOUND (clean exit).
# This proves the tier MOVED (the fault is real, not hypothetical) and that
# arg-inc resolves it (not scope-end-in-disguise). See test/arginc/README.md.
ARGINC="$ROOT/talma_tier16d/test/arginc"
runprog() { # runprog <binary> <program> -> echoes exit code
  "$1" < "$2" > "$SCRATCH/ai.clif" 2>/dev/null
  [ -s "$SCRATCH/ai.clif" ] || { echo "COMPILEFAIL"; return; }
  "$ASM" "$SCRATCH/ai.clif" "$SCRATCH/ai.o" >/dev/null 2>&1 || { echo "ASMFAIL"; return; }
  cc -o "$SCRATCH/ai" "$SCRATCH/ai.o" >/dev/null 2>&1 || { echo "CCFAIL"; return; }
  set +e; "$SCRATCH/ai"; echo $?; set -e
}
if [ -f "$ARGINC/retain_balanced.talma" ]; then
  step "(14a) retain-balanced: T16c UAFs (170), T16D sound (7)"
  pe=$(runprog "$SCRATCH/P" "$ARGINC/retain_balanced.talma")
  [ "$pe" -eq 170 ] || fail "retain_balanced under PARENT T16c exited $pe, expected 170 (the retain-UAF this tier resolves did NOT fire — fault not real / instrument dead)"
  be=$(runprog "$SCRATCH/B" "$ARGINC/retain_balanced.talma")
  [ "$be" -eq 7 ] || fail "retain_balanced under T16D exited $be, expected 7 (arg-inc did NOT balance the scope-end drop — retain still UAFs)"
  ok

  step "(14b) ctor-retain: T16c UAFs (170), T16D sound (7)"
  pe=$(runprog "$SCRATCH/P" "$ARGINC/ctor_retain.talma")
  [ "$pe" -eq 170 ] || fail "ctor_retain under PARENT T16c exited $pe, expected 170 (ctor-field-retention UAF did NOT fire)"
  be=$(runprog "$SCRATCH/B" "$ARGINC/ctor_retain.talma")
  [ "$be" -eq 7 ] || fail "ctor_retain under T16D exited $be, expected 7 (ctor arg not inc'd — field-retention still UAFs)"
  ok

  step "(14c) param-drop precondition: T16c double-frees (177), T16D sound (14)"
  pe=$(runprog "$SCRATCH/P" "$ARGINC/alias_paramdrop.talma")
  [ "$pe" -eq 177 ] || fail "alias_paramdrop under PARENT T16c exited $pe, expected 177 (the no-arg-inc param-drop double-free did NOT fire)"
  be=$(runprog "$SCRATCH/B" "$ARGINC/alias_paramdrop.talma")
  [ "$be" -eq 14 ] || fail "alias_paramdrop under T16D exited $be, expected 14 (arg-inc did NOT make aliased param-drop sound)"
  ok
fi

clif_size=$(wc -c < "$SCRATCH/clif_B")
echo "all checks passed (.clif size: $clif_size bytes)"
