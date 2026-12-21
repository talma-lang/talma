#!/usr/bin/env bash
# Per-step bootstrap check for T20 (reconstruct inc-elision) implementation.
#
# Bootstraps from T16l/frozen.clif (the parent tier's frozen seed) since T20's
# frozen.clif isn't updated until freeze.
#
# Usage: talma_tier17/check-step.sh
#
# Steps:
#   (1) Build P (parent, T16l.A) from T16l/frozen.clif.
#   (2) P emits T20 source -> clif_A.
#   (3) Build A (child, T20.A) from clif_A.
#   (4) A emits T20 source -> clif_B.
#   (5) INFO: report whether clif_A == clif_B (see note below).
#   (6) Build B (child, T20.B) from clif_B.
#   (7) B emits T20 source -> clif_C.
#   (8) PASS if clif_B == clif_C (fixed-point — the hard gate).
#
# The hard gate is (8): the child compiler must be a fixed point on its own
# source (clif_B == clif_C). This is the per-step proxy for the freeze
# criterion — at freeze, frozen.clif := clif_B and freeze-gate.sh's
# seed-vs-self comparison passes precisely because clif_B == clif_C.
#
# (5) clif_A == clif_B is NOT a gate, only a signal. clif_A is the PARENT's
# (T16l.A's) emit of T20 source; clif_B is the CHILD's (T20.A's). T20's feature
# (the C1′ widening of the M2 accessor-inc elision to the non-tail reconstruct
# shape) changes the EMITTED program — it ELIDES incs the parent kept on the
# compiler's own non-tail accessor uses — so (5) DIFFERING is EXPECTED (and the
# clif shrinks: T16l 570822 -> T20 567108 bytes, the removed inc instructions).
# (5) matching would mean the elision left the self-emit untouched (a no-op).
#
# NOTE on inherited gates 13-18: each prior tier's feature gates are repurposed as
# REGRESSION guards (parent and child both carry them; the child must stay sound).
# T20's OWN feature is verified by gates (19a-d): the elision fires on the non-tail
# reconstruct (19a), C2 keeps the inc on owned g (19b), F2 suppresses the elided
# binding's drop (19c), and the F2 fire-on-fault backstop confirms F2 is the live
# boundary (19d, exit 134 when F2 is dropped).
#
# Run this after every saved edit to talma_tier21/src/compiler.talma during
# implementation. Mirrors freeze-gate.sh's logic without the seed-vs-self
# comparison (which doesn't apply until the frozen.clif seed is updated at
# freeze).

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SRC="$ROOT/talma_tier21/src/compiler.talma"
PARENT_FROZEN="$ROOT/talma_tier21/frozen.clif"

for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-t16i-step-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-50s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
info() { printf '\033[33m%s\033[0m\n' "$1"; }

echo "T21 step check (A4 value-rep; bootstrap from T20/frozen.clif via the A5->A4 migration)"

# ── (0) THE A5->A4 TRANSITION GATE — exercises the migration the cached-seed
# bootstrap used to MASK (the 170GB-OOM trap). The committed tier21 source is
# stage-3 (emit=A4,read=A4); building it directly from the A5 baseline produces
# A5-cells+A4-reads = a non-terminating compiler. The ONLY sound build is driving
# the skew sequence: A5-baseline -> stage1(A5/A5 no-op) -> stage2(emit A4/read A5,
# skew) -> stage3(A4/A4). This gate drives it from tier20-frozen and proves it
# converges, so a fresh build from the real baseline can never trap unnoticed.
A5BASE="$ROOT/talma_tier20/frozen.clif"
ST1="$ROOT/talma_tier21/migration/stage1_A5A5.talma"
ST2="$ROOT/talma_tier21/migration/stage2_skew_A4A5.talma"
MIGCAP=8000000   # hard 8GB vmem cap: a transition regression dies here, never 170GB
mrun(){ ( ulimit -v $MIGCAP; timeout 120 "$@"; ); }
for f in "$A5BASE" "$ST1" "$ST2"; do [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }; done

step "(0a) A5 baseline parent from tier20-frozen"
mrun "$ASM" "$A5BASE" "$SCRATCH/P0.o" >/dev/null 2>&1 || fail "assembler on tier20/frozen.clif"
cc -o "$SCRATCH/P0" "$SCRATCH/P0.o" >/dev/null 2>&1 || fail "cc P0"
ok
step "(0b) stage1 (A5/A5 no-op): P0 compiles, self-hosts fixed-point"
mrun bash -c "'$SCRATCH/P0' < '$ST1' > '$SCRATCH/s1.clif'" 2>/dev/null || fail "(0b) stage1 compile (CAGED-OOM = transition regression)"
mrun "$ASM" "$SCRATCH/s1.clif" "$SCRATCH/s1.o" >/dev/null 2>&1 && cc -o "$SCRATCH/s1bin" "$SCRATCH/s1.o" 2>/dev/null || fail "(0b) stage1 build"
mrun bash -c "'$SCRATCH/s1bin' < '$ST1' > '$SCRATCH/s1b.clif'" 2>/dev/null || fail "(0b) stage1 self-compile"
cmp -s "$SCRATCH/s1.clif" "$SCRATCH/s1b.clif" || fail "(0b) stage1 not a fixed point (no-op parameterization broken)"
ok
step "(0c) stage2 (emit A4/read A5 SKEW): s1 compiles it, skew binary runs trivial"
mrun bash -c "'$SCRATCH/s1bin' < '$ST2' > '$SCRATCH/s2.clif'" 2>/dev/null || fail "(0c) stage2 compile"
mrun "$ASM" "$SCRATCH/s2.clif" "$SCRATCH/s2.o" >/dev/null 2>&1 && cc -o "$SCRATCH/s2bin" "$SCRATCH/s2.o" 2>/dev/null || fail "(0c) stage2 build"
mrun bash -c "echo '(defn main () i32 42)' | '$SCRATCH/s2bin' > /dev/null" 2>/dev/null || fail "(0c) skew binary OOM/trap on trivial input"
ok
step "(0d) stage3 (A4/A4): skew emits it, A4 binary RUNS (the trap test) + converges"
mrun bash -c "'$SCRATCH/s2bin' < '$SRC' > '$SCRATCH/s3.clif'" 2>/dev/null || fail "(0d) stage3 compile"
mrun "$ASM" "$SCRATCH/s3.clif" "$SCRATCH/s3.o" >/dev/null 2>&1 && cc -o "$SCRATCH/s3bin" "$SCRATCH/s3.o" 2>/dev/null || fail "(0d) stage3 build"
mrun bash -c "echo '(defn main () i32 42)' | '$SCRATCH/s3bin' > /dev/null" 2>/dev/null || fail "(0d) THE TRAP: A4 binary non-terminates on trivial input"
mrun bash -c "'$SCRATCH/s3bin' < '$SRC' > '$SCRATCH/s4.clif'" 2>/dev/null || fail "(0d) stage3 self-compile"
cmp -s "$SCRATCH/s3.clif" "$SCRATCH/s4.clif" || fail "(0d) A4 not converged (s3 != s4)"
cmp -s "$SCRATCH/s4.clif" "$PARENT_FROZEN" || fail "(0d) driven A4 != committed tier21/frozen.clif seed (seed stale — re-drive)"
ok

echo "T21 step check (reuse/transmute; gates from the transition-verified A4 seed)"

step "(1) build P (T21.A) from the A4 seed (driven-and-verified in step 0)"
"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on tier21/frozen.clif"
cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
ok

step "(2) P emits T21 source -> clif_A"
"$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
ok

step "(3) build A (T21.A) from clif_A"
"$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
ok

step "(4) A emits T21 source -> clif_B"
"$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
ok

step "(5) clif_A == clif_B (signal, not a gate)"
if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
  info "same (RC injection unchanged vs parent)"
else
  info "differ (emit changed vs parent — expected once arg-inc lands)"
fi

step "(6) build B (T21.B) from clif_B"
"$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
ok

step "(7) B emits T21 source -> clif_C"
"$SCRATCH/B" < "$SRC" > "$SCRATCH/clif_C"
ok

step "(8) clif_B == clif_C (fixed-point — hard gate)"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "fixed-point differs"
ok

# (9) External-program gate. Fixed-point proves SELF-hosting, not general
# correctness — the compiler self-supplies anything the synthesizer
# references (RC-prelude support fns), so "emitted program depends on ambient
# support" bugs are invisible to (8). This gate compiles a minimal NON-compiler
# program with a (data ...) type via T16L.B and runs it: exercises data-decl ->
# RC-prelude-injection -> drop-walker in a program that does NOT self-supply
# the runtime support. Standing gate for every tier that synthesizes
# runtime-referencing output.
GOLDEN="$ROOT/talma_tier16i/test/golden"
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
# -> exit 135. Both via T16L.B. See test/sharing/README.md.
SHARING="$ROOT/talma_tier16i/test/sharing"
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
MT2="$ROOT/talma_tier21/test/mt2"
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
# dec past zero) -> exit 135. Both via T16L.B. See test/sharing/CLOSURE_README.md.
CSHARING="$ROOT/talma_tier16i/test/sharing"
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
DEADPATH="$ROOT/talma_tier16i/test/deadpath"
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

# (14) [T16D arg-inc, reframed as a STANDING regression check for T16F] The
# parent seed is now T16d, which ALREADY carries arg-inc — so the parent no
# longer fires the 170/177 fault (it resolves it, 7/14, like the child). The
# parent-fires-fault arm measured the T16c->T16d transition; against a T16d
# parent it is not meaningful. What remains valuable is that the child (whatever
# T16F's borrow-inference changes) keeps these arg-inc resolutions SOUND —
# borrow-inference must only REMOVE incs it can prove are borrow, never re-break
# the retain/ctor/aliased-param balance arg-inc established. So gate 14 asserts
# child-stays-sound. The fired-fault provenance lives in T16d's own check-step
# against its T16c seed (talma_tier16d/test/arginc/README.md).
ARGINC="$ROOT/talma_tier16i/test/arginc"
runprog() { # runprog <binary> <program> -> echoes exit code
  "$1" < "$2" > "$SCRATCH/ai.clif" 2>/dev/null
  [ -s "$SCRATCH/ai.clif" ] || { echo "COMPILEFAIL"; return; }
  "$ASM" "$SCRATCH/ai.clif" "$SCRATCH/ai.o" >/dev/null 2>&1 || { echo "ASMFAIL"; return; }
  cc -o "$SCRATCH/ai" "$SCRATCH/ai.o" >/dev/null 2>&1 || { echo "CCFAIL"; return; }
  set +e; "$SCRATCH/ai"; echo $?; set -e
}
if [ -f "$ARGINC/retain_balanced.talma" ]; then
  step "(14a) retain-balanced stays sound under child -> 7"
  be=$(runprog "$SCRATCH/B" "$ARGINC/retain_balanced.talma")
  [ "$be" -eq 7 ] || fail "retain_balanced under child exited $be, expected 7 (a T16F change re-broke arg-inc's retain balance)"
  ok

  step "(14b) ctor-retain stays sound under child -> 7"
  be=$(runprog "$SCRATCH/B" "$ARGINC/ctor_retain.talma")
  [ "$be" -eq 7 ] || fail "ctor_retain under child exited $be, expected 7 (a T16F change re-broke ctor-field-retention balance)"
  ok

  step "(14c) aliased param-drop precondition stays sound under child -> 14"
  be=$(runprog "$SCRATCH/B" "$ARGINC/alias_paramdrop.talma")
  [ "$be" -eq 14 ] || fail "alias_paramdrop under child exited $be, expected 14 (a T16F change re-broke arg-inc's aliased-param balance)"
  ok
fi

# (15) [T16F borrow-inference, reframed as STANDING regression for T16H] The
# parent seed is T16f, which already carries borrow-inference and already elides
# borrow incs — so the parent-incs arm of T16f's gate 15 (which measured the
# T16d->T16f transition) is meaningless against a T16f parent. What stays
# valuable: the CHILD (whatever T16H's fixpoint changes) keeps borrow-inference's
# results intact (borrow params elided, escaping params kept, reclamation holds).
# T16H's NEW reclamation (borrow-through-a-call) is gated separately at (16).
BORROW="$ROOT/talma_tier16i/test/borrow"
gincs() { # gincs <binary> <program> -> count of talmaIncRc in g()'s emit
  # grep -c exits 1 when count==0; under set -e that would abort, so guard it.
  "$1" < "$2" 2>/dev/null | sed -n '/function %g/,/^}/p' | grep -c talmaIncRc || true
}
if [ -f "$BORROW/be_elided.talma" ]; then
  # R2′ (A4): the STRUCTURAL point of 15a is inc-count=0 (borrow elision holds) — unchanged and
  # still asserted. The exit value changed 0→7 with the A4 layout: the fixture does (getField b 0)
  # on a Box(Mk(x i64)) built `mk 7`. Under A5 getField-b-0 read the TAG (=0); under A4 the ctor_id
  # moved to the header, so getField-b-0 reads field x (=7). This is A4-CORRECT, not a regression —
  # raw `getField N` on an ADT is layout-dependent (reaches under the accessor/match abstraction).
  # See FREEZE_READINESS user-contract note. Expected exit updated 0→7 for A4.
  step "(15a) borrow elision still holds under child: no inc, clean -> 7 (A4: getField b 0 = field x)"
  cinc=$(gincs "$SCRATCH/B" "$BORROW/be_elided.talma")
  [ "$cinc" -eq 0 ] || fail "be_elided: CHILD g() has $cinc talmaIncRc — a T16H change re-broke borrow elision"
  ce=$(runprog "$SCRATCH/B" "$BORROW/be_elided.talma")
  [ "$ce" -eq 7 ] || fail "be_elided under child exited $ce, expected 7 (A4: getField b 0 reads field x=7; was 0 under A5 when slot 0 was the tag)"
  ok

  step "(15b) escaping param NOT elided (soundness): child keeps inc, clean -> 7"
  cinc=$(gincs "$SCRATCH/B" "$BORROW/be_escape_kept.talma")
  [ "$cinc" -ge 1 ] || fail "be_escape_kept: CHILD g() has no talmaIncRc — a STORED (escaping) param was wrongly borrow-elided; this UAFs (the conservative invariant broke)"
  ce=$(runprog "$SCRATCH/B" "$BORROW/be_escape_kept.talma")
  [ "$ce" -eq 7 ] || fail "be_escape_kept under child exited $ce, expected 7 (170=0xAA means a retained param's inc was elided -> freed-while-held)"
  ok

  step "(15c) +1-leak reclamation holds under child: drop-only, no inc -> 42"
  cinc=$(gincs "$SCRATCH/B" "$BORROW/be_reclaim.talma")
  cdrop=$("$SCRATCH/B" < "$BORROW/be_reclaim.talma" 2>/dev/null | sed -n '/function %g/,/^}/p' | grep -c talmaDropBox || true)
  [ "$cinc" -eq 0 ] || fail "be_reclaim: CHILD g() incs ($cinc) — borrow elision regressed"
  [ "$cdrop" -ge 1 ] || fail "be_reclaim: CHILD g() lost its drop ($cdrop) — reclamation gone (would leak silently)"
  ce=$(runprog "$SCRATCH/B" "$BORROW/be_reclaim.talma")
  [ "$ce" -eq 42 ] || fail "be_reclaim under child exited $ce, expected 42 (reclaiming drop unsound)"
  ok
fi

# (16) [T16H fixpoint, reframed as STANDING regression for T16L] The parent seed
# is T16h, which already carries the fixpoint and already elides through-call —
# so 16a's parent-incs arm (which measured the T16f->T16h transition) is
# meaningless against a T16h parent. What stays valuable: the CHILD (whatever
# T16L's param-drop changes) keeps the fixpoint's borrow-through-a-call elision
# (16a) and convergence soundness (16b). T16L's NEW param reclamation is gated
# separately at (17).
FIXPOINT="$ROOT/talma_tier16i/test/fixpoint"
if [ -f "$FIXPOINT/fp_through_call.talma" ]; then
  step "(16a) borrow-through-a-call elision holds under child: no inc, clean -> 7"
  cinc=$(gincs "$SCRATCH/B" "$FIXPOINT/fp_through_call.talma")
  [ "$cinc" -eq 0 ] || fail "fp_through_call: CHILD g() has $cinc talmaIncRc — a T16L change re-broke the borrow-through-a-call elision"
  ce=$(runprog "$SCRATCH/B" "$FIXPOINT/fp_through_call.talma")
  [ "$ce" -eq 7 ] || fail "fp_through_call under child exited $ce, expected 7 (borrow-through elision unsound)"
  ok

  step "(16b) recursive escape stays escape (soundness): child keeps inc -> 7"
  cinc=$(gincs "$SCRATCH/B" "$FIXPOINT/fp_rec_escape.talma")
  [ "$cinc" -ge 1 ] || fail "fp_rec_escape: CHILD g() has no talmaIncRc — a recursive param that ESCAPES (returns on base case) was spuriously proven borrow by the cycle; this under-counts -> UAF risk"
  ce=$(runprog "$SCRATCH/B" "$FIXPOINT/fp_rec_escape.talma")
  [ "$ce" -eq 7 ] || fail "fp_rec_escape under child exited $ce, expected 7 (recursive-escape under-count)"
  ok
fi

# (17) [T16L] param-drop tests — FIRE-ON-FAULT, parent-vs-child.
#  (17a) param-drop FIRES: an OWNED (calleeParamEscapes==1) param, dead on a
#        value-emittable branch, is dropped there — reclaiming the owned ref.
#        Parent T16h emits NO drop in f(); child T16L does (STRUCTURAL). Clean.
#  (17b) borrow-classified param NOT dropped (the eighth-attempt UAF guard):
#        a borrow-through-a-call param (==0) is EXCLUDED — child loopB() has no
#        talmaDropBox; runs clean (170/177 would mean a caller-owned param was
#        dropped — the recurring UAF the prior seven attempts hit).
PARAMDROP="$ROOT/talma_tier16i/test/paramdrop"
gdrops() { # gdrops <binary> <program> <fn> -> count of talmaDrop* in fn's emit
  "$1" < "$2" 2>/dev/null | sed -n "/function %$3(/,/^}/p" | grep -c talmaDrop || true
}
if [ -f "$PARAMDROP/pd_owned_dropped.talma" ]; then
  step "(17a) param-drop INHERITED stays working: parent+child both drop -> 99"
  pdrop=$(gdrops "$SCRATCH/P" "$PARAMDROP/pd_owned_dropped.talma" "f")
  cdrop=$(gdrops "$SCRATCH/B" "$PARAMDROP/pd_owned_dropped.talma" "f")
  # param-drop is inherited from T16i: parent (T16i) ALSO drops. Regression guard:
  # the child must keep dropping (>=1) and stay sound (exit 99). (Was an
  # introduction gate vs T16h; repurposed — see header note.)
  [ "$cdrop" -ge 1 ] || fail "pd_owned_dropped: CHILD f() lost the inherited param-drop ($cdrop) — regression"
  [ "$cdrop" -eq "$pdrop" ] || fail "pd_owned_dropped: child drops ($cdrop) != parent ($pdrop) — T16L perturbed param-drop"
  ce=$(runprog "$SCRATCH/B" "$PARAMDROP/pd_owned_dropped.talma")
  [ "$ce" -eq 99 ] || fail "pd_owned_dropped under child exited $ce, expected 99 (param-drop regressed)"
  ok

  step "(17b) borrow param NOT dropped (UAF guard): child excludes it, clean -> 7"
  cdrop=$(gdrops "$SCRATCH/B" "$PARAMDROP/pd_borrow_not_dropped.talma" "loopB")
  [ "$cdrop" -eq 0 ] || fail "pd_borrow_not_dropped: CHILD loopB() dropped a BORROW-classified param ($cdrop) — the eighth-attempt UAF (caller owns it); the calleeParamEscapes==1 gate failed"
  ce=$(runprog "$SCRATCH/B" "$PARAMDROP/pd_borrow_not_dropped.talma")
  [ "$ce" -eq 7 ] || fail "pd_borrow_not_dropped under child exited $ce, expected 7 (170=0xAA means a borrowed param was dropped -> caller's value freed-while-held)"
  ok
fi

# (18) [T16L] Pre-tail drop-completion (sites 2+3). The tier's OWN feature gates.
#  (18a) pre-tail drop FIRES on a borrow-consumed dead value before a tail call
#        (STRUCTURAL: talmaDropBox present in loop) and runs clean (exit 7).
#  (18b) transfer guard: a value STORED into a structure is NOT dropped
#        (no-double-free) — NO talmaDropBox in f, clean exit 7.
#  (18c) stop-at-first-transfer: borrow-then-transfer — the descent stops AT the
#        transfer, NO talmaDropBox in f (the ninth-refutation guard), exit 14.
PTD="$ROOT/talma_tier16k/test/pretaildrop"
if [ -f "$PTD/ptd_borrow_drops.talma" ]; then
  step "(18a) pre-tail drop fires on borrow-consumed dead value -> 7"
  "$SCRATCH/B" < "$PTD/ptd_borrow_drops.talma" > "$SCRATCH/p18a.clif" 2>/dev/null
  [ -s "$SCRATCH/p18a.clif" ] || fail "ptd_borrow_drops produced no output"
  grep -q "talmaDropBox" "$SCRATCH/p18a.clif" || fail "ptd_borrow_drops: NO talmaDropBox — pre-tail drop did NOT fire (no reclamation)"
  "$ASM" "$SCRATCH/p18a.clif" "$SCRATCH/p18a.o" >/dev/null 2>&1 || fail "assembler on ptd_borrow_drops"
  cc -o "$SCRATCH/p18a" "$SCRATCH/p18a.o" >/dev/null 2>&1 || fail "cc ptd_borrow_drops"
  set +e; "$SCRATCH/p18a"; e18a=$?; set -e
  [ "$e18a" -eq 7 ] || fail "ptd_borrow_drops exited $e18a, expected 7 (pre-tail drop unsound)"
  ok

  step "(18b) transfer guard: stored value NOT dropped (no-double-free) -> 7"
  "$SCRATCH/B" < "$PTD/ptd_transfer_nodrop.talma" > "$SCRATCH/p18b.clif" 2>/dev/null
  [ -s "$SCRATCH/p18b.clif" ] || fail "ptd_transfer_nodrop produced no output"
  ndrop=$("$SCRATCH/B" < "$PTD/ptd_transfer_nodrop.talma" 2>/dev/null | sed -n '/function %f(/,/^}/p' | grep -c talmaDropBox || true)
  [ "$ndrop" -eq 0 ] || fail "ptd_transfer_nodrop: f drops the TRANSFERRED value ($ndrop) — transfer guard failed, double-free hazard"
  "$ASM" "$SCRATCH/p18b.clif" "$SCRATCH/p18b.o" >/dev/null 2>&1 || fail "assembler on ptd_transfer_nodrop"
  cc -o "$SCRATCH/p18b" "$SCRATCH/p18b.o" >/dev/null 2>&1 || fail "cc ptd_transfer_nodrop"
  set +e; "$SCRATCH/p18b"; e18b=$?; set -e
  [ "$e18b" -eq 7 ] || fail "ptd_transfer_nodrop exited $e18b, expected 7"
  ok

  step "(18c) stop-at-first-transfer: borrow-then-transfer, no drop -> 14"
  ndrop2=$("$SCRATCH/B" < "$PTD/ptd_borrow_then_transfer_nodrop.talma" 2>/dev/null | sed -n '/function %f(/,/^}/p' | grep -c talmaDropBox || true)
  [ "$ndrop2" -eq 0 ] || fail "ptd_borrow_then_transfer: f drops after walking past a transfer ($ndrop2) — STOP-AT-FIRST-TRANSFER violated (ninth refutation)"
  "$SCRATCH/B" < "$PTD/ptd_borrow_then_transfer_nodrop.talma" > "$SCRATCH/p18c.clif" 2>/dev/null
  "$ASM" "$SCRATCH/p18c.clif" "$SCRATCH/p18c.o" >/dev/null 2>&1 || fail "assembler on ptd_borrow_then_transfer"
  cc -o "$SCRATCH/p18c" "$SCRATCH/p18c.o" >/dev/null 2>&1 || fail "cc ptd_borrow_then_transfer"
  set +e; "$SCRATCH/p18c"; e18c=$?; set -e
  [ "$e18c" -eq 14 ] || fail "ptd_borrow_then_transfer exited $e18c, expected 14"
  ok
fi

# (19) [T20] Reconstruct inc-elision (C1′ = borrowConsumedOnly) — the tier's OWN
# feature gates. Two-arm, UAF-instrument on the elision.
#  (19a) Arm A — the elision FIRES on the non-tail reconstruct: mapId's recursive
#        arm has its consT accessor-inc elided to a raw getField (STRUCTURAL: zero
#        `consT` calls in mapId, ≥1 raw `load.i64 v?+16`), and the program runs
#        clean (exit 7 — if the elision UAF'd, the 0xAA poison would corrupt the
#        copied-then-summed elements and the exit would differ).
#  (19b) Arm B — C2 keeps the inc on OWNED g (the cex_owned alias hazard): f()
#        still CALLS consT (inc KEPT, ≥1 consT call), and runs clean (exit 4). The
#        elision must NOT fire where g is a frame-owned value whose drop cascades.
#  (19c) Arm B — the F2 worker case is FLAT-and-clean (t borrow-consumed non-tail
#        then dead before the tail call: the elided binding's drop is suppressed,
#        so g's spine is not double-dec'd). Runs clean (exit 243, was exit-134 UAF
#        before F2 suppression).
#  (19d) Arm B fire-on-fault BACKSTOP — drop F2 (force elided=0) and rebuild: the
#        worker case MUST UAF (exit 134, rc-guard dec-below-zero), proving F2's
#        drop-suppression is the live boundary, not decoration. (The C2 backstop is
#        cex_owned under a C2-dropped build → 134; F2 is the one mechanized here as
#        it is the T20-NEW guard.)
RECON="$ROOT/talma_tier17/test/reconstruct"
if [ -f "$RECON/recon_elide_clean.talma" ]; then
  step "(19a) reconstruct elision FIRES: mapId consT elided, clean -> 7"
  "$SCRATCH/B" < "$RECON/recon_elide_clean.talma" > "$SCRATCH/r19a.clif" 2>/dev/null
  [ -s "$SCRATCH/r19a.clif" ] || fail "recon_elide_clean produced no output"
  ncons=$(sed -n '/function %mapId(/,/^}/p' "$SCRATCH/r19a.clif" | grep -c "consT" || true)
  # R2′ (A4): the C1′ elision rewrites consT→a raw tail load. Under A5 the tail was payload slot 2
  # (load v?+16); under A4 the ctor_id moved to the header so the tail is slot 1 (load v?+8). Match
  # the raw i64 load of the tail field, offset-agnostic (any small +N), so the gate detects the
  # elision regardless of layout — the structural point is "consT replaced by a raw load," not the
  # specific offset (the runtime exit-7 check below is the soundness gate).
  nload=$(sed -n '/function %mapId(/,/^}/p' "$SCRATCH/r19a.clif" | grep -cE "load.i64 v[0-9]+\+(8|16)" || true)
  [ "$ncons" -eq 0 ] || fail "recon_elide_clean: mapId still CALLS consT ($ncons) — the C1′ elision did NOT fire (leak-½ not fixed)"
  [ "$nload" -ge 1 ] || fail "recon_elide_clean: mapId has no raw tail load ($nload) — elision rewrite missing"
  "$ASM" "$SCRATCH/r19a.clif" "$SCRATCH/r19a.o" >/dev/null 2>&1 || fail "assembler on recon_elide_clean"
  cc -o "$SCRATCH/r19a" "$SCRATCH/r19a.o" >/dev/null 2>&1 || fail "cc recon_elide_clean"
  set +e; "$SCRATCH/r19a"; e19a=$?; set -e
  [ "$e19a" -eq 7 ] || fail "recon_elide_clean exited $e19a, expected 7 (170/corrupt would mean the elision UAF'd the reconstructed cells)"
  ok

  step "(19b) C2 keeps inc on OWNED g: f() calls consT, clean -> 4"
  "$SCRATCH/B" < "$RECON/alias_cex_owned.talma" > "$SCRATCH/r19b.clif" 2>/dev/null
  [ -s "$SCRATCH/r19b.clif" ] || fail "alias_cex_owned produced no output"
  ncons=$(sed -n '/function %f(/,/^}/p' "$SCRATCH/r19b.clif" | grep -c "consT" || true)
  [ "$ncons" -ge 1 ] || fail "alias_cex_owned: f() ELIDED consT on an OWNED g ($ncons) — C2 (aliasSafe) failed; g's drop cascades and frees t's target -> UAF"
  "$ASM" "$SCRATCH/r19b.clif" "$SCRATCH/r19b.o" >/dev/null 2>&1 || fail "assembler on alias_cex_owned"
  cc -o "$SCRATCH/r19b" "$SCRATCH/r19b.o" >/dev/null 2>&1 || fail "cc alias_cex_owned"
  set +e; "$SCRATCH/r19b"; e19b=$?; set -e
  [ "$e19b" -eq 4 ] || fail "alias_cex_owned exited $e19b, expected 4 (134 = the owned-g alias UAF the C2 guard must exclude)"
  ok

  step "(19c) F2 worker (non-tail-consumed then dead): elided drop suppressed, clean -> 243"
  "$SCRATCH/B" < "$RECON/recon_worker_f2.talma" > "$SCRATCH/r19c.clif" 2>/dev/null
  [ -s "$SCRATCH/r19c.clif" ] || fail "recon_worker_f2 produced no output"
  "$ASM" "$SCRATCH/r19c.clif" "$SCRATCH/r19c.o" >/dev/null 2>&1 || fail "assembler on recon_worker_f2"
  cc -o "$SCRATCH/r19c" "$SCRATCH/r19c.o" >/dev/null 2>&1 || fail "cc recon_worker_f2"
  set +e; "$SCRATCH/r19c"; e19c=$?; set -e
  [ "$e19c" -eq 243 ] || fail "recon_worker_f2 exited $e19c, expected 243 (134 = F2 drop-suppression missing -> elided t's drop dec'd g's spine -> UAF)"
  ok

  # (19d) F2 fire-on-fault backstop: a build with F2 forced off MUST make worker UAF.
  step "(19d) F2 backstop: F2-dropped build -> worker UAFs (exit 134)"
  sed 's#(let elided (iand isSafe (icmpEq (icmpEq newVal2 newVal) 0))#(let elided 0#' \
      "$SRC" > "$SCRATCH/nof2.talma"
  if cmp -s "$SRC" "$SCRATCH/nof2.talma"; then fail "(19d) F2 sed matched nothing — the elided-binding marker changed; update the backstop"; fi
  "$SCRATCH/B" < "$SCRATCH/nof2.talma" > "$SCRATCH/nof2.clif" 2>/dev/null
  [ -s "$SCRATCH/nof2.clif" ] || fail "(19d) F2-dropped source did not compile"
  "$ASM" "$SCRATCH/nof2.clif" "$SCRATCH/nof2.o" >/dev/null 2>&1 || fail "(19d) assembler on F2-dropped compiler"
  cc -o "$SCRATCH/nof2c" "$SCRATCH/nof2.o" >/dev/null 2>&1 || fail "(19d) cc F2-dropped compiler"
  "$SCRATCH/nof2c" < "$RECON/recon_worker_f2.talma" > "$SCRATCH/wnf2.clif" 2>/dev/null
  [ -s "$SCRATCH/wnf2.clif" ] || fail "(19d) F2-dropped compiler produced no output for worker"
  "$ASM" "$SCRATCH/wnf2.clif" "$SCRATCH/wnf2.o" >/dev/null 2>&1 || fail "(19d) assembler on worker (F2-dropped)"
  cc -o "$SCRATCH/wnf2" "$SCRATCH/wnf2.o" >/dev/null 2>&1 || fail "(19d) cc worker (F2-dropped)"
  set +e; "$SCRATCH/wnf2"; e19d=$?; set -e
  [ "$e19d" -eq 134 ] || fail "(19d) worker under F2-dropped build exited $e19d, expected 134 — the F2 instrument did NOT fire on the induced fault (dead boundary)"
  ok
fi

# (20) [T21] Reuse / intercept-and-transmute — the tier's OWN feature gates. Two-arm,
# UAF-instrument on the reuse.
#  (20a) Arm A — the transmute FIRES: a consume-transfer mapId has its same-variant
#        reconstruct rewritten to IN-PLACE stores (STRUCTURAL: ≥2 store.i64 in mapId,
#        the head+tail overwrites), and the program runs clean (exit 7 — a UAF/stale
#        write would corrupt the summed result). The map allocates zero cells.
#  (20b) Arm B — GATE-B keeps a shared/read-after input from transmuting: mapInc in
#        the shared shape (xs read after the map) is NOT transmuted (0 store.i64 in
#        mapInc) and the program is correct (exit 5 = sum(ys)-sum(xs)).
#  (20c) Arm B fire-on-fault BACKSTOP — drop GATE-B (force gateBHolds→1) and rebuild:
#        the shared case MUST UAF (exit 134, rc-guard) — proving GATE-B is the live
#        boundary, not decoration (the consumed-into-output drop-suppression then
#        double-frees the still-read input).
REUSE="$ROOT/talma_tier18/test/reuse"
if [ -f "$REUSE/reuse_fires_clean.talma" ]; then
  step "(20a) transmute FIRES: mapId in-place stores, clean -> 7"
  "$SCRATCH/B" < "$REUSE/reuse_fires_clean.talma" > "$SCRATCH/r20a.clif" 2>/dev/null
  [ -s "$SCRATCH/r20a.clif" ] || fail "reuse_fires_clean produced no output"
  nst=$(sed -n '/function %mapId(/,/^}/p' "$SCRATCH/r20a.clif" | grep -c "store.i64" || true)
  [ "$nst" -ge 2 ] || fail "reuse_fires_clean: mapId has $nst store.i64 — the transmute did NOT fire (no in-place reuse)"
  "$ASM" "$SCRATCH/r20a.clif" "$SCRATCH/r20a.o" >/dev/null 2>&1 || fail "assembler on reuse_fires_clean"
  cc -o "$SCRATCH/r20a" "$SCRATCH/r20a.o" >/dev/null 2>&1 || fail "cc reuse_fires_clean"
  set +e; "$SCRATCH/r20a"; e20a=$?; set -e
  [ "$e20a" -eq 7 ] || fail "reuse_fires_clean exited $e20a, expected 7 (a corrupt sum would mean the transmute UAF'd/stale-wrote the reused cells)"
  ok

  step "(20b) GATE-B keeps shared/read-after from transmuting: mapInc untouched, clean -> 5"
  "$SCRATCH/B" < "$REUSE/reuse_shared_nofire.talma" > "$SCRATCH/r20b.clif" 2>/dev/null
  [ -s "$SCRATCH/r20b.clif" ] || fail "reuse_shared_nofire produced no output"
  nst=$(sed -n '/function %mapInc(/,/^}/p' "$SCRATCH/r20b.clif" | grep -c "store.i64" || true)
  [ "$nst" -eq 0 ] || fail "reuse_shared_nofire: mapInc has $nst store.i64 — TRANSMUTED a read-after-the-map input (GATE-B failed); the input is mutated then read -> stale/UAF"
  "$ASM" "$SCRATCH/r20b.clif" "$SCRATCH/r20b.o" >/dev/null 2>&1 || fail "assembler on reuse_shared_nofire"
  cc -o "$SCRATCH/r20b" "$SCRATCH/r20b.o" >/dev/null 2>&1 || fail "cc reuse_shared_nofire"
  set +e; "$SCRATCH/r20b"; e20b=$?; set -e
  [ "$e20b" -eq 5 ] || fail "reuse_shared_nofire exited $e20b, expected 5 (sum(ys)-sum(xs); a wrong value means the input was mutated by a wrongful transmute)"
  ok

  step "(20c) GATE-B backstop: GATE-B-dropped build -> shared case UAFs (exit 134)"
  sed 's#  (gateBHoldsGo defns 0 (listLen defns) cnp cnl))#  1)#' \
      "$SRC" > "$SCRATCH/nogb.talma"
  if cmp -s "$SRC" "$SCRATCH/nogb.talma"; then fail "(20c) GATE-B sed matched nothing — gateBHolds body changed; update the backstop"; fi
  "$SCRATCH/B" < "$SCRATCH/nogb.talma" > "$SCRATCH/nogb.clif" 2>/dev/null
  [ -s "$SCRATCH/nogb.clif" ] || fail "(20c) GATE-B-dropped source did not compile"
  "$ASM" "$SCRATCH/nogb.clif" "$SCRATCH/nogb.o" >/dev/null 2>&1 || fail "(20c) assembler on GATE-B-dropped compiler"
  cc -o "$SCRATCH/nogbc" "$SCRATCH/nogb.o" >/dev/null 2>&1 || fail "(20c) cc GATE-B-dropped compiler"
  "$SCRATCH/nogbc" < "$REUSE/reuse_shared_nofire.talma" > "$SCRATCH/shnogb.clif" 2>/dev/null
  [ -s "$SCRATCH/shnogb.clif" ] || fail "(20c) GATE-B-dropped compiler produced no output"
  "$ASM" "$SCRATCH/shnogb.clif" "$SCRATCH/shnogb.o" >/dev/null 2>&1 || fail "(20c) assembler on shared (GATE-B-dropped)"
  cc -o "$SCRATCH/shnogb" "$SCRATCH/shnogb.o" >/dev/null 2>&1 || fail "(20c) cc shared (GATE-B-dropped)"
  set +e; "$SCRATCH/shnogb"; e20c=$?; set -e
  [ "$e20c" -ne 5 ] || fail "(20c) shared under GATE-B-dropped exited 5 (correct) — GATE-B made no difference; the backstop did NOT fire (dead boundary)"
  ok
fi

# ── R1 (value-representation arc) feature gates ──────────────────────────────
# The fixed-point gate (8) is BLIND to R1's feature: no compiler type is
# immediate-eligible (CoreType/CallConv are non-recursive; the recursive types
# have no nullary variant — census Finding 1), so the immediate path NEVER fires
# on self-compile. 100% of R1's verification is on external fixtures here. Memory
# is measured with an inline malloc/free interposer (LIVE = malloc - free).
IMM="$ROOT/talma_tier21/test/immediate"
if [ -f "$IMM/churn_consume.talma" ]; then
  # build the interposer once
  cat > "$SCRATCH/mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
  cc -shared -fPIC -o "$SCRATCH/mc.so" "$SCRATCH/mc.c" -ldl >/dev/null 2>&1 || fail "(R1) interposer build failed"

  # SIGSEGV catcher that prints the faulting address (si_addr) and exits 139, so
  # (21d) can assert the crash is the IMMEDIATE-DEREF signature — p-8 where p is
  # the Nil immediate (0<<1)|1 = 1, i.e. address 1-8 = 0xfffffffffffffff9 — not an
  # incidental segfault elsewhere (which would pass a bare ">=128" check without
  # pinning the boundary).
  cat > "$SCRATCH/seg.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <signal.h>
#include <stdlib.h>
static void h(int sig, siginfo_t* si, void* u){ fprintf(stderr,"SEGADDR %p\n", si->si_addr); _exit(139); }
__attribute__((constructor)) static void init(){
  struct sigaction sa; sa.sa_sigaction=h; sa.sa_flags=SA_SIGINFO; sigemptyset(&sa.sa_mask);
  sigaction(SIGSEGV,&sa,0);
}
EOF
  cc -shared -fPIC -o "$SCRATCH/seg.so" "$SCRATCH/seg.c" >/dev/null 2>&1 || fail "(R1) segcatch build failed"

  # helper: compile a fixture with $SCRATCH/B, run under the interposer; sets EC and MFL[]
  r1run() { # $1=fixture  -> sets global EC, and MALLOC/FREE/LIVE
    "$SCRATCH/B" < "$1" > "$SCRATCH/r1.clif" 2>"$SCRATCH/r1e" || { EC=999; return; }
    [ -s "$SCRATCH/r1.clif" ] || { EC=998; return; }
    "$ASM" "$SCRATCH/r1.clif" "$SCRATCH/r1.o" >/dev/null 2>&1 || { EC=997; return; }
    cc -o "$SCRATCH/r1bin" "$SCRATCH/r1.o" >/dev/null 2>&1 || { EC=996; return; }
    set +e; LD_PRELOAD="$SCRATCH/mc.so" "$SCRATCH/r1bin" 2>"$SCRATCH/r1mem"; EC=$?; set -e
    read _ MALLOC FREE LIVE < <(grep '^MFL ' "$SCRATCH/r1mem"); :
  }

  step "(21a) immediate correctness+flat: list_consume -> exit 0, LIVE 0"
  r1run "$IMM/list_consume.talma"
  [ "$EC" -eq 0 ] || fail "(21a) list_consume exit $EC, expected 0 (immediate path miscompiles)"
  [ "${LIVE:-x}" = "0" ] || fail "(21a) list_consume LIVE=$LIVE, expected 0 (immediate/pointer RC leak)"
  ok

  step "(21b) alloc-count win: list_consume mallocs 50 (Nil cell killed, was 51)"
  [ "${MALLOC:-x}" = "50" ] || fail "(21b) list_consume MALLOC=$MALLOC, expected 50 (1 Nil cell should be an immediate, not malloc'd; tier18 = 51)"
  ok

  step "(21c) leak ARM (T16k site-3 under R1): churn_consume flat -> exit 0, LIVE 0"
  r1run "$IMM/churn_consume.talma"
  [ "$EC" -eq 0 ] || fail "(21c) churn_consume exit $EC, expected 0"
  [ "${LIVE:-x}" = "0" ] || fail "(21c) churn_consume LIVE=$LIVE, expected 0 — the scrutinee-drop stopped firing on match-over-recursive-type (§3c′ borrow-recognizers); leak regression on the T16L-flat shape"
  [ "${MALLOC:-x}" = "50000" ] || fail "(21c) churn_consume MALLOC=$MALLOC, expected 50000 (1000 Nil cells killed; tier18 = 51000)"
  ok

  step "(21d) UAF backstop: revert §4 LSB skip -> immediate deref crashes churn"
  python3 - "$SRC" "$SCRATCH/nolsb.talma" <<'PY'
import sys
src,out=sys.argv[1],sys.argv[2]
s=open(src).read()
g='(defn talmaDecRc ((p ptr)) i64 (if (icmpEq (iand p 1) 1) 1 (let _ (talmaRcGuard p) (let new (isub (loadI32 (isub p 16)) 1) (let _ (if (icmpLt new 0) (exit 135) 0) (let _ (storeI32 new (isub p 16)) new))))))'
u='(defn talmaDecRc ((p ptr)) i64 (let _ (talmaRcGuard p) (let new (isub (loadI32 (isub p 16)) 1) (let _ (if (icmpLt new 0) (exit 135) 0) (let _ (storeI32 new (isub p 16)) new)))))'
assert g in s, "guarded talmaDecRc not found verbatim — update the (21d) backstop"
open(out,'w').write(s.replace(g,u))
PY
  "$SCRATCH/B" < "$SCRATCH/nolsb.talma" > "$SCRATCH/nolsb.clif" 2>/dev/null
  [ -s "$SCRATCH/nolsb.clif" ] || fail "(21d) LSB-reverted source did not compile"
  "$ASM" "$SCRATCH/nolsb.clif" "$SCRATCH/nolsb.o" >/dev/null 2>&1 || fail "(21d) assembler on LSB-reverted"
  cc -o "$SCRATCH/nolsbc" "$SCRATCH/nolsb.o" >/dev/null 2>&1 || fail "(21d) cc LSB-reverted"
  "$SCRATCH/nolsbc" < "$IMM/churn_consume.talma" > "$SCRATCH/nolsbfx.clif" 2>/dev/null
  "$ASM" "$SCRATCH/nolsbfx.clif" "$SCRATCH/nolsbfx.o" >/dev/null 2>&1 || fail "(21d) assembler on churn (LSB-reverted)"
  cc -o "$SCRATCH/nolsbfx" "$SCRATCH/nolsbfx.o" >/dev/null 2>&1 || fail "(21d) cc churn (LSB-reverted)"
  # Run under the SIGSEGV catcher (in a child bash so the kernel job-control line
  # stays redirected there). The catcher prints SEGADDR <si_addr> and exits 139.
  # We assert BOTH: it crashed (139) AND the fault address is the Nil-immediate
  # deref 0xfffffffffffffff9 (= immediate 1, minus 8) — not an incidental segfault.
  set +e
  bash -c "LD_PRELOAD='$SCRATCH/seg.so' '$SCRATCH/nolsbfx'" >/dev/null 2>"$SCRATCH/segout"
  e21d=$?
  set -e
  segaddr=$(grep -o 'SEGADDR .*' "$SCRATCH/segout" | awk '{print $2}')
  [ "$e21d" -eq 139 ] || fail "(21d) churn under LSB-reverted exited $e21d (not SIGSEGV/139) — the immediate-skip made no difference; UAF backstop did NOT fire (dead boundary)"
  [ "$segaddr" = "0xfffffffffffffff1" ] || fail "(21d) crashed but at $segaddr, not 0xfffffffffffffff1 — NOT the Nil-immediate-deref signature (R2/A5: rc:u32 at p-16, so deref of immediate (0<<1)|1=1 faults at 1-16). An incidental segfault would pass a bare crash check without pinning this boundary"
  ok

  # §3c′ is TWO independent borrow-recognizers (paramEscapesFix's TSwitch skip AND
  # scrIsTagReadOnly). Gate each SEPARATELY (not the combined revert): if only the
  # combined revert leaked, one recognizer could be silently inert and never caught.
  # Verified independent: each revert alone leaks churn (audit re-fire 2026-06-08).
  # $1=python-edit-tag ("pef" | "scr"), $2=gate-id -> leaves churn binary; asserts LIVE>0
  leak_backstop() { # $1=which $2=gateid
    python3 - "$SRC" "$SCRATCH/lb.talma" "$1" <<'PY'
import sys
src,out,which=sys.argv[1],sys.argv[2],sys.argv[3]
s=open(src).read()
if which=="pef":
    g='(ior (if (isImmediateTagExpr scr np nl)\n                                          0\n                                          (paramEscapesFix scr np nl sigs))'
    u='(ior (paramEscapesFix scr np nl sigs)'
    assert g in s, "guarded paramEscapesFix TSwitch not found — update the backstop"
elif which=="scr":
    g='(defn scrIsTagReadOnly ((scr i64) (np i64) (nl i64)) i64\n  (if (isTagGetField scr np nl)\n      1\n      (isImmediateTagExpr scr np nl)))'
    u='(defn scrIsTagReadOnly ((scr i64) (np i64) (nl i64)) i64\n  (if (isTagGetField scr np nl) 1 0))'
    assert g in s, "guarded scrIsTagReadOnly not found — update the backstop"
else:
    sys.exit("unknown which "+which)
open(out,'w').write(s.replace(g,u))
PY
    "$SCRATCH/B" < "$SCRATCH/lb.talma" > "$SCRATCH/lb.clif" 2>/dev/null
    [ -s "$SCRATCH/lb.clif" ] || fail "($2) reverted source did not compile"
    "$ASM" "$SCRATCH/lb.clif" "$SCRATCH/lb.o" >/dev/null 2>&1 || fail "($2) assembler on reverted"
    cc -o "$SCRATCH/lbc" "$SCRATCH/lb.o" >/dev/null 2>&1 || fail "($2) cc reverted"
    "$SCRATCH/lbc" < "$IMM/churn_consume.talma" > "$SCRATCH/lbfx.clif" 2>/dev/null
    "$ASM" "$SCRATCH/lbfx.clif" "$SCRATCH/lbfx.o" >/dev/null 2>&1 || fail "($2) assembler on churn (reverted)"
    cc -o "$SCRATCH/lbfx" "$SCRATCH/lbfx.o" >/dev/null 2>&1 || fail "($2) cc churn (reverted)"
    set +e; LD_PRELOAD="$SCRATCH/mc.so" "$SCRATCH/lbfx" 2>"$SCRATCH/lbmem"; set -e
    read _ _ _ lblive < <(grep '^MFL ' "$SCRATCH/lbmem")
    echo "$lblive"
  }

  step "(21e) leak backstop A: revert paramEscapesFix TSwitch skip ALONE -> churn leaks"
  l21e=$(leak_backstop pef "21e")
  [ "${l21e:-0}" -gt 0 ] || fail "(21e) churn under paramEscapesFix-reverted stayed flat (LIVE=$l21e) — the borrow-CLASSIFICATION recognizer is silently inert; leak backstop did NOT fire (dead boundary)"
  ok

  step "(21f) leak backstop B: revert scrIsTagReadOnly ALONE -> churn leaks"
  l21f=$(leak_backstop scr "21f")
  [ "${l21f:-0}" -gt 0 ] || fail "(21f) churn under scrIsTagReadOnly-reverted stayed flat (LIVE=$l21f) — the drop-PLACEMENT recognizer is silently inert; leak backstop did NOT fire (dead boundary)"
  ok
fi

# ── R2 (A5) feature gates — the widened ObjectHeader ─────────────────────────
# A5: [rc:u32@0 | type_tag:u32@4 | size:u32@8 | reserved@12][ctor_id:i64@16 | fields@24+].
# Header (rc/type_tag/size) byte-exact Fungal; ctor_id stays payload slot 0 (consumer-free
# byte-position divergence). Verified by inspecting the emitted `cons` of an external Lst program.
if [ -f "$IMM/list_consume.talma" ]; then
  "$SCRATCH/B" < "$IMM/list_consume.talma" > "$SCRATCH/r2.clif" 2>/dev/null
  [ -s "$SCRATCH/r2.clif" ] || fail "(R2) list_consume produced no output"
  CONS=$(awk '/^function %cons\(/{p=1} p{print} /^}/{if(p)exit}' "$SCRATCH/r2.clif")

  step "(22a) A4 header: cons allocates 32B (16 hdr incl ctor_id + 16 fields) — byte-exact Fungal"
  echo "$CONS" | grep -q 'iconst.i64 32' || fail "(22a) cons alloc != 32B — A4 cell size wrong (16 header incl ctor_id@12 + 16 fields = byte-exact Fungal; A5 was 40B). Got: $(echo "$CONS" | grep -m1 'call.*malloc')"
  ok

  step "(22b) A4 header stores: rc:u32@0=1, type_tag:u32@4=100, size:u32@8=16, ctor_id:u32@12"
  # rc=1 stored as i32 at base+0
  echo "$CONS" | grep -qE 'store\.i32 v[0-9]+, v[0-9]+$' || fail "(22b) no u32 store at header base+0 (rc) — header not packed u32"
  # type_tag=100 (Lst, first user type) at base+4
  echo "$CONS" | grep -qE 'iconst\.i64 100' || fail "(22b) type_tag=100 (Lst, first user type) not stored — type_tag absent/miscomputed"
  echo "$CONS" | grep -qE 'store\.i32 v[0-9]+, v[0-9]+\+4$' || fail "(22b) no u32 store at base+4 (type_tag)"
  # size=16 (A4 payload bytes = 2 fields*8, ctor_id is in the header not the payload) at base+8
  echo "$CONS" | grep -qE 'iconst\.i64 16' || fail "(22b) size=16 (A4 payload = fields only) not stored — size field absent/miscomputed"
  echo "$CONS" | grep -qE 'store\.i32 v[0-9]+, v[0-9]+\+8$' || fail "(22b) no u32 store at base+8 (size)"
  # ctor_id (tag) as u32 in the HEADER at base+12 (A4: byte-exact Fungal, NOT a payload slot)
  echo "$CONS" | grep -qE 'store\.i32 v[0-9]+, v[0-9]+\+12$' || fail "(22b) no u32 ctor_id store at base+12 (header) — A4 invariant broken (ctor_id should be in the header, not payload slot 0)"
  # fields at base+16+ (payload), i64
  echo "$CONS" | grep -qE 'store\.i64 v[0-9]+, v[0-9]+\+16$' || fail "(22b) no i64 field store at base+16 (payload slot 0 = first field under A4)"
  ok
fi

clif_size=$(wc -c < "$SCRATCH/clif_B")
echo "all checks passed (.clif size: $clif_size bytes)"
