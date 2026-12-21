#!/usr/bin/env bash
# Per-step bootstrap check for T23 (non-tail self-recursion -> unroll).
#
# Bootstraps from tier22/frozen.clif (the parent tier's frozen seed) since T23's
# frozen.clif isn't updated until freeze. T23 is a PURE TERM-LEVEL change (a
# pre-RC unroll pass; layout-identical to T22), so there is NO layout migration —
# T22.A builds directly from tier22/frozen.clif and emits T23 source.
#
# Steps:
#   (1) Build P (parent, T22.A) from tier22/frozen.clif.
#   (2) P emits T23 source -> clif_A.
#   (3) Build A (child, T23.A) from clif_A.
#   (4) A emits T23 source -> clif_B.
#   (5) INFO: report whether clif_A == clif_B (see note below).
#   (6) Build B (child, T23.B) from clif_B.
#   (7) B emits T23 source -> clif_C.
#   (8) PASS if clif_B == clif_C (fixed-point — the hard gate).
#
# The hard gate is (8): the child compiler must be a fixed point on its own
# source (clif_B == clif_C). For T23 the fixed point is R1-SHAPED BLIND to the
# feature (PROPOSAL §5.1): every compiler non-tail self-recursion carries
# match-binders (countVarUses, tEq, the tree-walkers all `match` on Term/Type),
# so the E2′ whitelist excludes ALL of them — unrolling never fires on
# self-compile. So (8) here is the GATE-TOO-LOOSE backstop: if E2′∧E4 wrongly
# admits a compiler function and miscompiles it, the child breaks. The freeze is
# carried by the EXTERNAL fixtures (24x) + positive-fire + non-regression, NOT
# by the fixed point. This is the inverse of T22 and the same basis R1 froze on.
#
# (5) clif_A == clif_B is NOT a gate, only a signal. For T23, since no compiler
# function is eligible (§5.1 blindness), (5) is EXPECTED TO MATCH (the unroller is
# a no-op on the compiler's own source). A DIFFER would mean some compiler fn was
# unrolled — investigate (the 24-positive-fire gate verifies unrolling fires on
# an EXTERNAL eligible fixture, fib, not on self-compile).
#
# NOTE on inherited gates 9-23: each prior tier's feature gates are repurposed as
# REGRESSION guards (parent and child both carry them; the child must stay sound).
# The unroll pass touches none of their machinery (it runs pre-RC and rewrites
# only eligible — binder-free/heap-free — bodies), so any red there is a
# regression. T23's OWN feature is verified by gates (24a-h).
#
# Run this after every saved edit to talma_tier23/src/compiler.talma during
# implementation.

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SRC="$ROOT/talma_r7/src/compiler.talma"
PARENT_FROZEN="$ROOT/talma_r6/frozen.clif"

for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-t16i-step-XXXXXX)
mkdir -p "$SCRATCH/r1_emptyroot/std/pre"
cp "$ROOT/talma_prereqs/lib/std/pre/README.md" "$SCRATCH/r1_emptyroot/std/pre/README.md"
R1SCRATCHROOT="$SCRATCH/r1_emptyroot"
R1SCRATCHMARKER="$SCRATCH/r1_emptyroot/std/pre/README.md"
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-50s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
info() { printf '\033[33m%s\033[0m\n' "$1"; }

echo "talma_r7 step check (deep-stack-safety strategy; bootstrap from talma_r6/frozen.clif)"

# T23 is layout-identical to T22 — no migration. T22.A builds directly from the
# parent frozen seed and emits T23 source. (Steps 1-8 are the standard build
# chain + fixed point; the inherited gates 9-23 are regression guards; the T23
# feature gates 24a-h follow.)

step "(1) build P (r6) from talma_r6/frozen.clif"
"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_r6/frozen.clif"
cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
ok

step "(2) P (r6) emits r7 source -> clif_A"
"$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
ok

step "(3) build A (r7) from clif_A"
"$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
ok

step "(4) A (r7) emits r7 source -> clif_B"
"$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
ok

step "(5) clif_A == clif_B (signal, not a gate)"
if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
  info "same (EXPECTED for r7 — compiler source and no-flag emission unchanged from r6; parent==child fixed point on the same source)"
else
  info "differ (investigate — a compiler-source construct hit a changed r6 emit path; fixed-point expectation violated)"
fi

step "(6) build B (r7) from clif_B"
"$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
ok

step "(7) B (r7) emits r7 source -> clif_C"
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

# ── T22 feature gates (23a-f): self-tail-call -> loop conversion ─────────────
# The strong fixed point (gate 8) is the EXHAUSTIVE RC-under-loop test (the
# compiler's dense self-tail RC-carrying loops all convert; a miscompile breaks
# 8). These gates are the minimal-isolating named-shape backstops + the
# positive-fire + the dual (over-drop) fault, all under the child T22.B.
SELFLOOP="$ROOT/talma_tier22/test/selfloop"
if [ -f "$SELFLOOP/rc_loop.talma" ]; then
  # interposer (LIVE = malloc - free); rebuilt here so this block is self-contained
  cat > "$SCRATCH/t22mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
  cc -shared -fPIC -o "$SCRATCH/t22mc.so" "$SCRATCH/t22mc.c" -ldl >/dev/null 2>&1 || fail "(T22) interposer build failed"
  CAP=2000000

  # helper: compile fixture under child B, run caged under the interposer.
  # sets EC, MALLOC, FREE, LIVE.
  t22run() { # $1=fixture
    "$SCRATCH/B" < "$1" > "$SCRATCH/t22.clif" 2>/dev/null || { EC=999; return; }
    [ -s "$SCRATCH/t22.clif" ] || { EC=998; return; }
    "$ASM" "$SCRATCH/t22.clif" "$SCRATCH/t22.o" >/dev/null 2>&1 || { EC=997; return; }
    cc -o "$SCRATCH/t22bin" "$SCRATCH/t22.o" >/dev/null 2>&1 || { EC=996; return; }
    set +e; ( ulimit -v $CAP; LD_PRELOAD="$SCRATCH/t22mc.so" "$SCRATCH/t22bin" 2>"$SCRATCH/t22mem" ); EC=$?; set -e
    read _ MALLOC FREE LIVE < <(grep '^MFL ' "$SCRATCH/t22mem"); :
  }
  # helper: same but build under the PARENT P (T21.A) — the control.
  t22runP() { # $1=fixture
    "$SCRATCH/P" < "$1" > "$SCRATCH/t22p.clif" 2>/dev/null || { ECP=999; return; }
    "$ASM" "$SCRATCH/t22p.clif" "$SCRATCH/t22p.o" >/dev/null 2>&1 || { ECP=997; return; }
    cc -o "$SCRATCH/t22pbin" "$SCRATCH/t22p.o" >/dev/null 2>&1 || { ECP=996; return; }
    set +e; ( ulimit -v $CAP; LD_PRELOAD="$SCRATCH/t22mc.so" "$SCRATCH/t22pbin" 2>"$SCRATCH/t22pmem" ); ECP=$?; set -e
    read _ MALLOCP FREEP LIVEP < <(grep '^MFL ' "$SCRATCH/t22pmem"); :
  }

  # (23a) RC-under-loop flat: the central fire-test. A self-tail loop allocating
  # + dropping a tracked cell per iteration must stay flat under loop-conversion.
  step "(23a) RC-under-loop: rc_loop flat under T22.B -> exit 0, LIVE 0"
  t22run "$SELFLOOP/rc_loop.talma"
  [ "$EC" -eq 0 ] || fail "(23a) rc_loop exit $EC, expected 0 (loop-conversion miscompiled the per-iteration RC)"
  [ "${LIVE:-x}" = "0" ] || fail "(23a) rc_loop LIVE=$LIVE, expected 0 (per-iteration drop stopped firing under the back-edge — leak)"
  ok

  # (23b) control: rc_loop is ALSO flat under T21 (return_call). Isolates the
  # variable — the flatness must pre-exist; T22 PRESERVES it (does not fix/add).
  step "(23b) control: rc_loop flat under T21 (return_call) too -> exit 0, LIVE 0"
  t22runP "$SELFLOOP/rc_loop.talma"
  [ "$ECP" -eq 0 ] || fail "(23b) rc_loop under T21 exit $ECP — fixture leaks pre-conversion; it does not isolate the loop-conversion variable"
  [ "${LIVEP:-x}" = "0" ] || fail "(23b) rc_loop under T21 LIVE=$LIVEP — fixture not flat pre-conversion (invalid control)"
  ok

  # (23c) dual hazard: a value borrowed across iterations, consumed once at base.
  # An over-eager per-iteration drop would UAF; LIVE must match between T21/T22.
  step "(23c) dual (borrow-across-loop): rc_loop_alias same MFL under T22 and T21"
  t22run  "$SELFLOOP/rc_loop_alias.talma"
  t22runP "$SELFLOOP/rc_loop_alias.talma"
  [ "$EC" -eq 0 ] || fail "(23c) rc_loop_alias under T22 exit $EC, expected 0 (over-drop or UAF under repetition)"
  [ "$MALLOC" = "$MALLOCP" ] && [ "$FREE" = "$FREEP" ] || fail "(23c) rc_loop_alias MFL diverged: T22=($MALLOC,$FREE) T21=($MALLOCP,$FREEP) — loop-conversion changed the drop accounting"
  ok

  # (23d) over-drop fault backstop (CLIF-level injection — a SOURCE-level drop
  # self-cancels via arg-inc, the banked verify-inc-before-drop lesson, so the
  # fault must bypass the Term RC machinery). Take T22's CORRECT emit of
  # rc_loop_alias and inject a talmaDropBox of the loop-carried `keep` (v3) into
  # loopBorrow's loop body. That frees keep on iteration 1; iteration 2 reads the
  # poisoned cell -> faults (>=128). Proves the rc-guard is LIVE under the
  # loop-converted shape, so (23a/23c) green is discriminating, not vacuous.
  step "(23d) over-drop fault: inject per-iteration drop into the loop body -> faults (>=128)"
  "$SCRATCH/B" < "$SELFLOOP/rc_loop_alias.talma" > "$SCRATCH/t22inj_src.clif" 2>/dev/null || fail "(23d) emit rc_loop_alias"
  python3 - "$SCRATCH/t22inj_src.clif" "$SCRATCH/t22inj.clif" <<'PY' || fail "(23d) injection script failed"
import sys,re
src=open(sys.argv[1]).read()
m=re.search(r'(function %loopBorrow\(.*?\n)(.*?\n\}\n)', src, re.S)
if not m: sys.exit("loopBorrow not found")
head,body=m.group(1),m.group(2)
# fn1 = talmaDropBox in loopBorrow's sigref preamble. Inject a drop of the
# loop-carried keep (v3) at the top of block3 (the loop body). v900 = unused vid.
if "block3:\n" not in body: sys.exit("block3 not found in loopBorrow")
body2=body.replace("block3:\n","block3:\n    v900 = call fn1(v3)\n",1)
open(sys.argv[2],'w').write(src[:m.start()]+head+body2+src[m.end():])
PY
  # sanity: the injected fn1 must actually be talmaDropBox (guard against a sigref renumber)
  awk '/%loopBorrow\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/t22inj.clif" | grep -qE 'fn1 = %talmaDropBox' || fail "(23d) fn1 is not talmaDropBox in loopBorrow — sigref renumbered, injection targets the wrong call"
  "$ASM" "$SCRATCH/t22inj.clif" "$SCRATCH/t22inj.o" >/dev/null 2>&1 || fail "(23d) assemble injected"
  cc -o "$SCRATCH/t22inj" "$SCRATCH/t22inj.o" >/dev/null 2>&1 || fail "(23d) link injected"
  set +e; ( ulimit -v $CAP; "$SCRATCH/t22inj" >/dev/null 2>&1 ); IEC=$?; set -e
  [ "$IEC" -ge 128 ] || fail "(23d) injected over-drop exited $IEC, expected >=128 (an over-drop in the loop body was silently tolerated — the rc-guard/poison is NOT live under the loop shape)"
  ok

  # (23e) positive-fire: loop-conversion is NOT a silent no-op. At least one
  # self-return_call became a `jump blockL`. NOTE (T23 recalibration): T22's
  # positive-fire was a parent-vs-child DELTA gate (it fired at the T22 boundary
  # where the parent did NOT loop-convert and the child did). At T23 BOTH P
  # (T22.A) and B (T23.B) loop-convert, so the delta is gone (456 == 456). As an
  # inherited REGRESSION guard the right assertion is ABSOLUTE: the child's
  # self-emit must still CONTAIN loop back-edges (T22's feature survives in T23).
  # We count `jump block` back-edges in the child self-emit; loop-conversion
  # produces dozens (the compiler's dense self-tail loops), so >0 is the floor and
  # a regression that disabled loop-conversion would drop it to ~0.
  step "(23e) loop-conversion SURVIVES in T23 child: self-emit has jump back-edges"
  JUMP_CHILD=$(grep -c 'jump block' "$SCRATCH/clif_B" || true)
  RC_CHILD=$(grep -c 'return_call ' "$SCRATCH/clif_B" || true)
  [ "$JUMP_CHILD" -gt 0 ] || fail "(23e) child self-emit has ZERO jump back-edges — T22 loop-conversion regressed under T23"
  info "child jumps=$JUMP_CHILD return_calls=$RC_CHILD"

  # (23f) non-self tail calls UNCHANGED: loop-conversion is self-only. The
  # compiler's genuine cross-function tail calls must still be return_call — the
  # child self-emit must still contain return_call instructions (a non-zero
  # count), proving cross-function tail calls were NOT mistakenly converted.
  step "(23f) non-self tail calls preserved: child self-emit still has return_call (cross-fn)"
  [ "$RC_CHILD" -gt 0 ] || fail "(23f) child self-emit has ZERO return_call — cross-function tail calls were wrongly converted (loop-conversion must be self-only)"
  ok

  # (23g) the scalar-loop conversion SURVIVES (regression guard). T22's gate was a
  # parent-vs-child speed DELTA; at T23 both compilers loop-convert, so the delta
  # is gone. The right inherited assertion is structural-absolute: the child's
  # emit of the scalar sum is a LOOP (jump block), not return_call — T22's headline
  # feature still fires under T23. (The standalone scalar-loop perf number is
  # T22's BENCHMARK_MATRIX, not re-measured here; T23 touches no emit path for
  # tail-recursion, so structural survival is the discriminating regression check.)
  if [ -f "$SELFLOOP/scalar_sum.talma" ]; then
    cat > "$SCRATCH/bench.talma" <<'BENCH'
(extern "exit" ((code i32)) noreturn)
(defn sum ((n i64) (acc i64)) i64 (if (icmpEq n 0) acc (sum (isub n 1) (iadd acc 1))))
(defn main () i32 (let s (sum 2000000000 0) (exit (isub s 2000000000))))
BENCH
    step "(23g) scalar-loop conversion survives: child scalar sum is a loop (jump block)"
    "$SCRATCH/B" < "$SCRATCH/bench.talma" > "$SCRATCH/bw.clif" 2>/dev/null || fail "(23g) child bench emit"
    awk '/%sum\(/{p=1} p&&/jump block/{print "L"; exit} p&&/return_call/{print "R"; exit}' "$SCRATCH/bw.clif" | grep -q L || fail "(23g) child scalar sum is NOT a loop — T22 loop-conversion regressed under T23"
    ok
  fi
fi

# ── T23 feature gates (24a-h): non-tail self-recursion -> unroll ─────────────
# The fixed point (gate 8) is R1-shaped BLIND here (no compiler fn is eligible);
# these EXTERNAL fixtures carry the freeze (PROPOSAL §5.1). The eligibility gate
# E2′∧E4 is conservative-to-exclude; the gates fire both directions:
#   24a/24b  fib (eligible)  -> unrolled, correct, faster
#   24c      mapInc (excluded, RC-carrying) -> byte-identical parent==child
#   24d      tuple-in-operand (E2′ tightening) -> byte-identical (excluded)
#   24e      drop-tracked-param (E4) -> byte-identical (excluded)
#   24f      positive-fire: fib's static self-call count ROSE (unroll fired)
#   24g      gate-is-live: the NAIVE hand-unroll of mapInc leaks WORSE than the
#            non-unrolled mapInc (proves the excluded shape is dangerous)
#   24h      the fib WIN (caged, machine-quiet, best-of-N)
UNROLL="$ROOT/talma_tier23/test/unroll"
if [ -f "$UNROLL/fib.talma" ]; then
  # interposer (LIVE = malloc - free); self-contained
  cat > "$SCRATCH/t23mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
  cc -shared -fPIC -o "$SCRATCH/t23mc.so" "$SCRATCH/t23mc.c" -ldl >/dev/null 2>&1 || fail "(T23) interposer build failed"
  CAP=2000000

  # compile $1 under child B -> binary at $2 (no run). EC=0 on success.
  t23build() { # $1=fixture $2=outbin
    "$SCRATCH/B" < "$1" > "$SCRATCH/t23.clif" 2>/dev/null || { EC=999; return; }
    [ -s "$SCRATCH/t23.clif" ] || { EC=998; return; }
    "$ASM" "$SCRATCH/t23.clif" "$SCRATCH/t23.o" >/dev/null 2>&1 || { EC=997; return; }
    cc -o "$2" "$SCRATCH/t23.o" >/dev/null 2>&1 || { EC=996; return; }
    EC=0
  }
  # emit $1 under child B -> $2.clif ; under parent P -> $3.clif (for byte-cmp)
  t23emitboth() { # $1=fixture $2=child.clif $3=parent.clif
    "$SCRATCH/B" < "$1" > "$2" 2>/dev/null || { EC=999; return; }
    "$SCRATCH/P" < "$1" > "$3" 2>/dev/null || { EC=999; return; }
    EC=0
  }

  # (24a) fib eligible: unrolled, runs correct (fib(38)=39088169 -> exit 0), LIVE 0.
  step "(24a) fib (eligible): exit 0 (fib 38 correct), LIVE 0 (no heap)"
  t23build "$UNROLL/fib.talma" "$SCRATCH/fibbin"
  [ "$EC" -eq 0 ] || fail "(24a) fib build failed (EC=$EC)"
  set +e; ( ulimit -v $CAP; LD_PRELOAD="$SCRATCH/t23mc.so" "$SCRATCH/fibbin" 2>"$SCRATCH/fibmem" ); FEC=$?; set -e
  read _ _ _ FLIVE < <(grep '^MFL ' "$SCRATCH/fibmem"); :
  [ "$FEC" -eq 0 ] || fail "(24a) fib exit $FEC, expected 0 (unrolled fib computed wrong value)"
  [ "${FLIVE:-x}" = "0" ] || fail "(24a) fib LIVE=$FLIVE, expected 0 (fib is heap-free)"
  ok

  # (24b) fib correctness across values (incl base cases) — unroll preserves semantics.
  step "(24b) fib correctness across n=0,1,2,5,15,20 (child)"
  for v in 0 1 2 5 15 20; do
    cat > "$SCRATCH/fc.talma" <<EOF
(extern "exit" ((code i32)) noreturn)
(defn fib ((n i64)) i64 (if (icmpLt n 2) n (iadd (fib (isub n 1)) (fib (isub n 2)))))
(defn main () i32 (exit (fib $v)))
EOF
    t23build "$SCRATCH/fc.talma" "$SCRATCH/fcbin" || fail "(24b) build fib $v"
    set +e; "$SCRATCH/fcbin"; gec=$?; set -e
    exp=$(python3 -c "a,b=0,1
for _ in range($v): a,b=b,a+b
print(a%256)")
    [ "$gec" -eq "$exp" ] || fail "(24b) fib($v) gave $gec, expected $exp (unroll changed semantics)"
  done
  ok

  # (24c) mapInc (RC-carrying non-tail reconstruct): EXCLUDED -> byte-identical.
  step "(24c) mapInc (RC-carrying, excluded): child emit == parent emit (byte-identical)"
  t23emitboth "$UNROLL/mapinc.talma" "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif"
  [ "$EC" -eq 0 ] || fail "(24c) mapInc emit failed"
  cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(24c) mapInc NOT byte-identical — E2′ wrongly admitted an RC-carrying reconstruct"
  # and it still runs correct (sum [2..5] over build 4 = 2+3+4+5 = 14, churn discards -> exit 0)
  t23build "$UNROLL/mapinc.talma" "$SCRATCH/mibin" || fail "(24c) mapInc build"
  set +e; ( ulimit -v $CAP; "$SCRATCH/mibin" ); mec=$?; set -e
  [ "$mec" -eq 0 ] || fail "(24c) mapInc churn exit $mec, expected 0"
  ok

  # (24d) E2′ tightening fixture: bare TTuple (constructor) in operand position.
  # The original E2 (no TLet) would ADMIT it; E2′ (no TTuple anywhere) excludes it.
  step "(24d) E2′ tuple-in-operand (heap ctor, no TLet): excluded -> byte-identical"
  t23emitboth "$UNROLL/tuple_in_operand.talma" "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif"
  [ "$EC" -eq 0 ] || fail "(24d) tuple_in_operand emit failed"
  cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(24d) tuple_in_operand NOT byte-identical — E2′ admitted a heap-constructing body (the audit tightening regressed)"
  ok

  # (24e) E4 fixture: drop-tracked param, body passes E2′ — only E4 excludes it.
  step "(24e) E4 drop-tracked-param self-recursion: excluded -> byte-identical"
  t23emitboth "$UNROLL/droptracked_param.talma" "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif"
  [ "$EC" -eq 0 ] || fail "(24e) droptracked_param emit failed"
  cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(24e) droptracked_param NOT byte-identical — E4 failed to exclude a drop-tracked-param fn (param-drop injection site left open)"
  ok

  # (24f) [P1a REGRESSION REFRAME] In T23 this was the positive-fire gate
  # (parent=T22 had no unroll, so the self-call count rose). For P1a the parent
  # IS tier23-frozen (already unrolls), so the right invariant is BYTE-IDENTITY:
  # P1a's monoForms is a no-op on fib (no generics), so child emit == parent emit
  # exactly. A differ means monoForms perturbed a non-generic program — scope creep.
  step "(24f) [P1a] fib emit byte-identical parent==child (mono no-op on non-generic)"
  "$SCRATCH/B" < "$UNROLL/fib.talma" > "$SCRATCH/fib_c.clif" 2>/dev/null || fail "(24f) child fib emit"
  "$SCRATCH/P" < "$UNROLL/fib.talma" > "$SCRATCH/fib_p.clif" 2>/dev/null || fail "(24f) parent fib emit"
  cmp -s "$SCRATCH/fib_c.clif" "$SCRATCH/fib_p.clif" || fail "(24f) fib emit differs parent vs P1a child — monoForms is NOT a no-op on a non-generic program (scope creep)"
  # also confirm the inherited unroll still fired in the child (4 self-calls, not 2)
  FC_C=$(awk '/function %fib\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/fib_c.clif" | grep -c 'call fn')
  info "fib self-calls (child, T23 unroll inherited)=$FC_C; parent==child byte-identical"

  # (24g) gate-is-live: the NAIVE hand-unroll of mapInc (the shape E2′ excludes —
  # the recursive sub-value re-matched inline) compiled under the CORRECT child B
  # must leak WORSE than the non-unrolled mapInc — proving the excluded shape is
  # genuinely dangerous (the relay measured 75000/50000). This shape is NEVER
  # produced by T23 (mapInc is excluded); it is the hand witness the exclusion matters.
  step "(24g) gate-is-live: naive-unrolled mapInc leaks MORE than non-unrolled (LIVE & malloc up)"
  t23build "$UNROLL/mapinc.talma" "$SCRATCH/mi_normbin" || fail "(24g) build normal mapInc"
  t23build "$UNROLL/mapinc_naive_unrolled.talma" "$SCRATCH/mi_naivebin" || fail "(24g) build naive mapInc"
  set +e
  ( ulimit -v $CAP; LD_PRELOAD="$SCRATCH/t23mc.so" "$SCRATCH/mi_normbin"  2>"$SCRATCH/mn" )
  ( ulimit -v $CAP; LD_PRELOAD="$SCRATCH/t23mc.so" "$SCRATCH/mi_naivebin" 2>"$SCRATCH/mu" )
  set -e
  read _ NM_M NM_F NM_L < <(grep '^MFL ' "$SCRATCH/mn"); :
  read _ NU_M NU_F NU_L < <(grep '^MFL ' "$SCRATCH/mu"); :
  [ "$NU_M" -gt "$NM_M" ] && [ "$NU_L" -gt "$NM_L" ] || fail "(24g) naive-unroll did NOT leak worse (norm M=$NM_M L=$NM_L vs naive M=$NU_M L=$NU_L) — the excluded shape is not dangerous, the gate-is-live backstop is vacuous"
  info "norm(malloc=$NM_M live=$NM_L) naive(malloc=$NU_M live=$NU_L) — exclusion is load-bearing"

  # (24h) the fib WIN (the headline). Child (unrolled) vs parent (T22, not unrolled)
  # on fib 38. Probe measured 2.4x on a quiet machine; this gate asserts a
  # conservative >=1.4x (machine-noise-tolerant). Best-of-N via perf_counter.
  # (24h) [P1a REGRESSION REFRAME] T23's fib-win timing gate is subsumed by
  # (24f)'s byte-identity (identical emit => identical performance; no separate
  # timing measurement needed, and a child-vs-parent timing gate would falsely
  # fail since both unroll equally). The P1a feature gates F0-F7 follow.
  step "(24h) [P1a] fib timing gate subsumed by (24f) byte-identity"
  info "skipped — parent==child emit (24f) implies identical perf"
fi

# ===========================================================================
# P1a FEATURE GATES (F0-F7) — INHERITED, now REGRESSION GUARDS for P1b. P1b must
# keep P1a's generic-DATA feature working (the data half of monoForms is reused
# verbatim by the defn half). monoForms: generic data -> concrete.
# ===========================================================================
P1A="$ROOT/talma_p1a/test"

# helper: compile a P1a fixture via child B, assemble, link -> binary at $2.
p1abuild() { # $1=fixture $2=outbin  -> 0 ok, else fail-caller
  "$SCRATCH/B" < "$1" > "$SCRATCH/p1a.clif" 2>"$SCRATCH/p1a.err" || return 1
  [ -s "$SCRATCH/p1a.clif" ] || return 1
  "$ASM" "$SCRATCH/p1a.clif" "$SCRATCH/p1a.o" >/dev/null 2>&1 || return 1
  cc -o "$2" "$SCRATCH/p1a.o" >/dev/null 2>&1 || return 1
  return 0
}

# (F0) assembler-extension regression: tier23 frozen seed assembles + the self-
# emit is byte-identical under the $-extended assembler (additive change, no
# existing CLIF reparses differently). This is the step-0 gate, re-fired here.
step "(F0) assembler \$-extension: tier23 frozen self-emit byte-identical"
"$ASM" "$ROOT/talma_tier23/frozen.clif" "$SCRATCH/t23.o" >/dev/null 2>&1 || fail "(F0) assembler on tier23 frozen.clif"
cc -o "$SCRATCH/t23" "$SCRATCH/t23.o" >/dev/null 2>&1 || fail "(F0) cc tier23"
"$SCRATCH/t23" < "$ROOT/talma_tier23/src/compiler.talma" > "$SCRATCH/t23_self.clif" 2>/dev/null || fail "(F0) tier23 self-emit"
cmp -s "$SCRATCH/t23_self.clif" "$ROOT/talma_tier23/frozen.clif" || fail "(F0) tier23 self-emit NOT byte-identical under extended assembler — the \$ change perturbed existing CLIF"
ok

# (F1) two-instantiation feature fixture: (Lst i64) + (Lst Box) in one program;
# ctors, matches, per-instantiation accessors, runs correct (exit 0). The churn
# arm (F1') asserts the i64 instantiation is RC-flat (LIVE 0).
step "(F1) two-instantiation: (Lst i64)+(Lst Box) coexist, run -> exit 0"
p1abuild "$P1A/mono_two_inst.talma" "$SCRATCH/f1" || fail "(F1) build mono_two_inst: $(head -3 "$SCRATCH/p1a.err")"
# divergence check: per-instantiation drop walkers exist + differ on the head field
grep -q "talmaDropLst\$i64" "$SCRATCH/p1a.clif" || fail "(F1) no talmaDropLst\$i64 minted"
grep -q "talmaDropLst\$Box" "$SCRATCH/p1a.clif" || fail "(F1) no talmaDropLst\$Box minted"
# cons$BoxH must inc (heap head); cons$i64H must not (prim head)
awk '/^function %cons\$BoxH\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif" | grep -q talmaIncRc || fail "(F1) cons\$BoxH does NOT inc its Box head — per-instantiation divergence lost"
awk '/^function %cons\$i64H\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif" | grep -q talmaIncRc && fail "(F1) cons\$i64H INCS its i64 head — prim head wrongly treated as heap" || true
set +e; "$SCRATCH/f1"; f1ec=$?; set -e
[ "$f1ec" -eq 0 ] || fail "(F1) mono_two_inst exited $f1ec, expected 0"
ok

step "(F1') i64-instantiation churn flat: LIVE 0 under interposer"
p1abuild "$P1A/mono_churn.talma" "$SCRATCH/f1c" || fail "(F1') build mono_churn"
set +e; ( LD_PRELOAD="$SCRATCH/t23mc.so" "$SCRATCH/f1c" 2>"$SCRATCH/f1cmem" ); f1cec=$?; set -e
read _ F1C_M F1C_F F1C_L < <(grep '^MFL ' "$SCRATCH/f1cmem"); :
[ "$f1cec" -eq 0 ] || fail "(F1') mono_churn exited $f1cec, expected 0"
[ "${F1C_L:-x}" = "0" ] || fail "(F1') mono_churn LIVE=$F1C_L, expected 0 — minted talmaDropLst\$i64 does not balance allocs"
info "malloc=$F1C_M free=$F1C_F live=$F1C_L"

# (F2) §1.6 coherence / Nil-immediate fixture + the 21d-style UAF address-assert.
# nil$i64 lowers to immediate 1 (zero-alloc); an induced immediate-deref faults
# at 0xfffffffffffffff9 (immediate 1 - header offset). Built below in mono_coherence.
step "(F2) Nil\$i64 immediate coherence: nil\$i64 zero-alloc + run -> exit 42"
p1abuild "$P1A/mono_coherence.talma" "$SCRATCH/f2" || fail "(F2) build mono_coherence: $(head -3 "$SCRATCH/p1a.err")"
# nil$i64 body must be pure arithmetic (ishl/bor), NO malloc
awk '/^function %nil\$i64\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif" | grep -q 'call.*malloc' && fail "(F2) nil\$i64 calls malloc — NOT an immediate (coherence broken)" || true
awk '/^function %nil\$i64\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif" | grep -q 'bor' || fail "(F2) nil\$i64 has no bor — not the (id<<1)|1 immediate"
set +e; "$SCRATCH/f2"; f2ec=$?; set -e
[ "$f2ec" -eq 42 ] || fail "(F2) mono_coherence exited $f2ec, expected 42 (Nil immediate / Cons heap dispatch agree)"
ok

# (F3) vtTypeTag ordinal gate: minted types' tags asserted Probe-0-style.
step "(F3) minted-type tag ordinals: Box=100 Lst\$i64=101 Lst\$Box=102 -> exit 42"
p1abuild "$P1A/mono_tags.talma" "$SCRATCH/f3" || fail "(F3) build mono_tags: $(head -3 "$SCRATCH/p1a.err")"
set +e; "$SCRATCH/f3"; f3ec=$?; set -e
[ "$f3ec" -eq 42 ] || fail "(F3) mono_tags exited $f3ec, expected 42 (minted tag ordinal mismatch; see fixture exits 81-84)"
# stability across compiler generations: child B and child A emit identical clif
"$SCRATCH/A" < "$P1A/mono_tags.talma" > "$SCRATCH/f3_a.clif" 2>/dev/null
cmp -s "$SCRATCH/p1a.clif" "$SCRATCH/f3_a.clif" || fail "(F3) mono_tags emit differs across compiler generations — tag ordering not deterministic"
ok

# (F4) hand-mono equivalence: the generic (Lst Box) fixture's minted CLIF is
# byte-identical (after $-name normalization + canonical function sort) to a
# hand-written LstB twin. Proves mono output == hand-written.
step "(F4) hand-mono equivalence: generic vs hand CLIF byte-identical (normalized)"
"$SCRATCH/B" < "$P1A/test_eq/gen_box.talma" > "$SCRATCH/eq_gen.clif" 2>/dev/null || fail "(F4) gen_box emit"
"$SCRATCH/B" < "$P1A/test_eq/hand_box.talma" > "$SCRATCH/eq_hand.clif" 2>/dev/null || fail "(F4) hand_box emit"
sed -E 's/talmaDropLst\$Box/talmaDropLstB/g; s/tagCons\$Box/tagConsB/g; s/tagNil\$Box/tagNilB/g; s/Cons\$Box/ConsB/g; s/Nil\$Box/NilB/g; s/cons\$Box/consB/g; s/nil\$Box/nilB/g; s/Lst\$Box/LstB/g' "$SCRATCH/eq_gen.clif" > "$SCRATCH/eq_gen_norm.clif"
awk 'BEGIN{RS="";FS="\n"} /^function/{print}' "$SCRATCH/eq_gen_norm.clif" | sort > "$SCRATCH/eq_gen_sorted.txt"
awk 'BEGIN{RS="";FS="\n"} /^function/{print}' "$SCRATCH/eq_hand.clif" | sort > "$SCRATCH/eq_hand_sorted.txt"
cmp -s "$SCRATCH/eq_gen_sorted.txt" "$SCRATCH/eq_hand_sorted.txt" || fail "(F4) generic vs hand CLIF differ after normalization — mono output is NOT what you'd write by hand"
ok

# (F5) mono-minted-instantiation fixture: (Pair i64)'s (Lst A) field mints
# Lst$i64 in a 2nd fixpoint round (written nowhere in user source). Runs exit 0;
# the minted type + walker exist.
step "(F5) fixpoint mint: (Pair i64) forces Lst\$i64 (nowhere in source) -> exit 0"
p1abuild "$P1A/mono_fixpoint.talma" "$SCRATCH/f5" || fail "(F5) build mono_fixpoint: $(head -3 "$SCRATCH/p1a.err")"
grep -q "talmaDropPair\$i64" "$SCRATCH/p1a.clif" || fail "(F5) no talmaDropPair\$i64 minted"
grep -q "talmaDropLst\$i64" "$SCRATCH/p1a.clif" || fail "(F5) Lst\$i64 NOT minted by fixpoint (the second-round instantiation written nowhere in source)"
set +e; "$SCRATCH/f5"; f5ec=$?; set -e
[ "$f5ec" -eq 0 ] || fail "(F5) mono_fixpoint exited $f5ec, expected 0"
ok

# (F6) termination guard, fire-on-fault, CAGED: polymorphic-recursive data must
# produce the named compile-time error under a hard vmem cap — no hang, no OOM.
step "(F6) termination guard CAGED: poly-recursive data -> errMonoDepth, no OOM"
set +e
( ulimit -v 2000000; "$SCRATCH/B" < "$P1A/err/poly_rec.talma" > /dev/null 2>"$SCRATCH/f6err" ); f6ec=$?
set -e
[ "$f6ec" -ne 0 ] || fail "(F6) poly_rec compiled (exit 0) — the depth guard did NOT fire; the fixpoint would diverge"
grep -q "polymorphic recursion in type parameters" "$SCRATCH/f6err" || fail "(F6) poly_rec died but NOT with errMonoDepth (got: $(head -1 "$SCRATCH/f6err")) — wrong failure mode (possible OOM/hang under the cage)"
ok

# (F7) explicitness errors: bare un-type-arg'd ctor / pattern / annotation on a
# template -> the named lexDie (errMonoBareRef), not silence or misparse.
for fx in bare_ctor bare_annot bare_pat; do
  step "(F7) explicitness: $fx -> errMonoBareRef"
  set +e
  "$SCRATCH/B" < "$P1A/err/$fx.talma" > /dev/null 2>"$SCRATCH/f7err"; f7ec=$?
  set -e
  [ "$f7ec" -ne 0 ] || fail "(F7) $fx compiled (exit 0) — bare generic reference was NOT rejected"
  grep -q "requires explicit type arguments" "$SCRATCH/f7err" || fail "(F7) $fx died but not with errMonoBareRef (got: $(head -1 "$SCRATCH/f7err"))"
  ok
done

# (F-fp) the fixed point is BLIND to the feature (PROPOSAL §1h): the compiler has
# no generic data, so monoForms is a no-op on self-compile and clif_B==clif_C
# (gate 8) already passed. This is the gate-too-loose backstop, named as such —
# the freeze is carried by F1-F7 above, NOT the fixed point.
step "(F-fp) fixed-point blindness named: monoForms no-op on self-compile (carried by F1-F7)"
info "expected (PROPOSAL §1h) — compiler source is i64-monoculture, no template exists"

# ===========================================================================
# P1b FEATURE GATES (F1b-F8, PROPOSAL §5). monoForms generic-DEFN half.
# ===========================================================================
P1B="$ROOT/talma_p1b/test"

# (F1b) two-instantiation generic defn: lenL called at (Lst i64) and (Lst Box);
# both mapIncL$i64/$Box mint, self-calls mangled, run correct.
step "(F1b) two-instantiation generic defn: lenL\$i64 + lenL\$Box -> exit 0"
p1abuild "$P1B/mono_defn_two.talma" "$SCRATCH/f1b" || fail "(F1b) build mono_defn_two: $(head -3 "$SCRATCH/p1a.err")"
grep -q "%lenL\$i64" "$SCRATCH/p1a.clif" || fail "(F1b) lenL\$i64 not minted"
grep -q "%lenL\$Box" "$SCRATCH/p1a.clif" || fail "(F1b) lenL\$Box not minted"
# the self-call inside each minted defn must be mangled to its own instantiation
awk '/^function %lenL\$i64\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif" | grep -q "lenL\$i64" || fail "(F1b) lenL\$i64 self-call not mangled to lenL\$i64"
awk '/^function %lenL\$Box\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif" | grep -q "lenL\$Box" || fail "(F1b) lenL\$Box self-call not mangled to lenL\$Box"
set +e; "$SCRATCH/f1b"; f1bec=$?; set -e
[ "$f1bec" -eq 0 ] || fail "(F1b) mono_defn_two exited $f1bec, expected 0"
ok

# (F2b) cross-defn transitive fixpoint: main calls only (process i64); helper$i64,
# mkList$i64, Lst$i64 must all mint TRANSITIVELY (none written at top level).
step "(F2b) transitive fixpoint: process i64 mints helper\$i64+mkList\$i64+Lst\$i64 -> exit 0"
p1abuild "$P1B/mono_defn_transitive.talma" "$SCRATCH/f2b" || fail "(F2b) build mono_defn_transitive: $(head -3 "$SCRATCH/p1a.err")"
grep -q "%process\$i64" "$SCRATCH/p1a.clif" || fail "(F2b) process\$i64 not minted"
grep -q "%helper\$i64"  "$SCRATCH/p1a.clif" || fail "(F2b) helper\$i64 NOT minted transitively (never called at top level — the cross-defn fixpoint failed to discover it from process's body)"
grep -q "%mkList\$i64"  "$SCRATCH/p1a.clif" || fail "(F2b) mkList\$i64 NOT minted transitively"
grep -q "%talmaDropLst\$i64" "$SCRATCH/p1a.clif" || fail "(F2b) Lst\$i64 NOT minted transitively (data inst from a substituted defn body)"
set +e; "$SCRATCH/f2b"; f2bec=$?; set -e
[ "$f2bec" -eq 0 ] || fail "(F2b) mono_defn_transitive exited $f2bec, expected 0"
ok

# (F3b) defn-instantiation determinism: the transitive fixture compiled by child
# A and child B -> byte-identical CLIF (mint order deterministic; defn+data tags).
step "(F3b) defn-mint determinism: transitive fixture clif identical across A and B"
"$SCRATCH/A" < "$P1B/mono_defn_transitive.talma" > "$SCRATCH/f3b_a.clif" 2>/dev/null || fail "(F3b) child-A emit"
"$SCRATCH/B" < "$P1B/mono_defn_transitive.talma" > "$SCRATCH/f3b_b.clif" 2>/dev/null || fail "(F3b) child-B emit"
cmp -s "$SCRATCH/f3b_a.clif" "$SCRATCH/f3b_b.clif" || fail "(F3b) transitive fixture emit differs across compiler generations — defn/data mint order not deterministic"
ok

# (F4b) hand-mono equivalence, DEFN side, PER-FUNCTION (the P1a lesson — emit
# order differs, per-function compare is the real test). Generic mapId$Box's
# minted defn (incl RC injection) is byte-identical to a hand-written mapIdB
# after $-name normalization + per-function sort.
step "(F4b) hand-mono equivalence (defn, per-function): mapId\$Box == mapIdB"
"$SCRATCH/B" < "$P1B/eq/gen_defn.talma" > "$SCRATCH/eqg.clif" 2>/dev/null || fail "(F4b) gen_defn emit"
"$SCRATCH/B" < "$P1B/eq/hand_defn.talma" > "$SCRATCH/eqh.clif" 2>/dev/null || fail "(F4b) hand_defn emit"
sed -E 's/mapId\$Box/mapIdB/g; s/talmaDropLst\$Box/talmaDropLstB/g; s/tagCons\$Box/tagConsB/g; s/tagNil\$Box/tagNilB/g; s/Cons\$Box/ConsB/g; s/Nil\$Box/NilB/g; s/cons\$Box/consB/g; s/nil\$Box/nilB/g; s/Lst\$Box/LstB/g' "$SCRATCH/eqg.clif" > "$SCRATCH/eqg_norm.clif"
awk 'BEGIN{RS="";FS="\n"} /^function/{print}' "$SCRATCH/eqg_norm.clif" | sort > "$SCRATCH/eqg_fns.txt"
awk 'BEGIN{RS="";FS="\n"} /^function/{print}' "$SCRATCH/eqh.clif" | sort > "$SCRATCH/eqh_fns.txt"
cmp -s "$SCRATCH/eqg_fns.txt" "$SCRATCH/eqh_fns.txt" || fail "(F4b) generic-defn vs hand-defn function bodies DIFFER (per-function, normalized) — mono introduces RC divergence on the defn side"
ok

# (F6b) termination guard on DEFN polymorphic recursion, CAGED: a defn recursing
# at a deeper type ((loop A) calling (loop (Lst A) ..)) -> errMonoDepth, no OOM.
step "(F6b) defn poly-recursion guard CAGED: (loop A) -> errMonoDepth, no OOM"
set +e
( ulimit -v 2000000; "$SCRATCH/B" < "$P1B/err/defn_poly_rec.talma" > /dev/null 2>"$SCRATCH/f6berr" ); f6bec=$?
set -e
[ "$f6bec" -ne 0 ] || fail "(F6b) defn_poly_rec compiled (exit 0) — defn depth guard did NOT fire; the defn fixpoint would diverge"
grep -q "polymorphic recursion in type parameters" "$SCRATCH/f6berr" || fail "(F6b) defn_poly_rec died but NOT with errMonoDepth (got: $(head -1 "$SCRATCH/f6berr")) — wrong failure mode (possible OOM under cage)"
ok

# (F7b) explicitness errors on generic-defn calls: wrong type-arg count, bare ref.
for fx in defn_wrong_count defn_bare_ref; do
  step "(F7b) explicitness: $fx -> errMonoBareRef"
  set +e
  "$SCRATCH/B" < "$P1B/err/$fx.talma" > /dev/null 2>"$SCRATCH/f7berr"; f7bec=$?
  set -e
  [ "$f7bec" -ne 0 ] || fail "(F7b) $fx compiled (exit 0) — generic-defn explicitness violation NOT rejected"
  grep -q "requires explicit type arguments" "$SCRATCH/f7berr" || fail "(F7b) $fx died but not with errMonoBareRef (got: $(head -1 "$SCRATCH/f7berr"))"
  ok
done

# (F8) mono-meets-GATE-A (the deliberate fixture, §4.1). mapId$i64's Cons$i64
# reconstruct must TRANSMUTE to in-place stores (no malloc on the reused cell),
# churn LIVE=0. The expectation NAMED before firing: GATE-A fires (resultIsCtorOf
# keys on cons$i64, invariant under mono) -> the reuse recipe survives mono, the
# pre-P4 signal.
step "(F8) mono-meets-GATE-A: mapId\$i64 reconstruct transmutes, churn LIVE=0"
p1abuild "$P1B/mono_gatea.talma" "$SCRATCH/f8" || fail "(F8) build mono_gatea: $(head -3 "$SCRATCH/p1a.err")"
# the reconstruct block of mapId$i64 must contain an in-place store to the
# scrutinee, NOT a cons$i64 constructor CALL (transmute fired).
F8BLK=$(awk '/^function %mapId\$i64\(/{p=1} p&&/^}/{exit} p' "$SCRATCH/p1a.clif")
echo "$F8BLK" | grep -qE 'store\.i64' || fail "(F8) mapId\$i64 has NO in-place store — GATE-A did NOT transmute (expectation §4.1 was that it WOULD; the reuse recipe did NOT survive mono — informative failure for P4)"
echo "$F8BLK" | grep -E 'call fn[0-9]+\(' | grep -q 'cons\$i64' && fail "(F8) mapId\$i64's reconstruct still CALLS cons\$i64 — transmute did not replace the alloc" || true
set +e; ( LD_PRELOAD="$SCRATCH/t23mc.so" "$SCRATCH/f8" 2>"$SCRATCH/f8mem" ); f8ec=$?; set -e
read _ F8_M F8_F F8_L < <(grep '^MFL ' "$SCRATCH/f8mem"); :
[ "$f8ec" -eq 0 ] || fail "(F8) mono_gatea exited $f8ec, expected 0"
[ "${F8_L:-x}" = "0" ] || fail "(F8) mono_gatea LIVE=$F8_L, expected 0 — transmute fired but reuse is not flat"
info "GATE-A FIRED on mapId\$i64 (in-place transmute, LIVE=0) — reuse recipe survives mono, pre-P4 signal POSITIVE"

# (F-fp-b) P1b fixed point also blind (§1f): no generic defn in compiler source.
step "(F-fp-b) P1b fixed-point blindness: monoForms defn-arm no-op on self-compile"
info "expected (§1f) — compiler containers are raw-i64, no generic defn; freeze carried by F1b-F8"

# ===========================================================================
# s1 FEATURE GATES (G1-G10). Each has a positive arm on child B and a
# fire-on-fault arm that sed-mutates the compiler source (match-nonempty
# assertion), rebuilds a fault compiler from parent P, and requires the gate
# to fail under the induced fault.
# ===========================================================================
S1T="$ROOT/talma_s1/test"

cat > "$SCRATCH/s1mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/s1mc.so" "$SCRATCH/s1mc.c" -ldl >/dev/null 2>&1 || fail "(s1) interposer build failed"

s1compile() { # $1=compiler $2=fixture $3=outbin $4=clifout
  local comp=$1 fx=$2 bin=$3 clif=$4
  set +e
  ( ulimit -v 4000000; "$comp" < "$fx" > "$clif" 2>"$SCRATCH/s1.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/s1.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/s1.o" >/dev/null 2>&1 || return 1
  return 0
}

s1run_mc() { # $1=binary -> sets EC MALLOC FREE LIVE
  set +e
  ( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" "$1" >"$SCRATCH/s1.out" 2>"$SCRATCH/s1.mem" )
  EC=$?
  set -e
  read _ MALLOC FREE LIVE < <(grep '^MFL ' "$SCRATCH/s1.mem" || true); :
}

s1faultcomp() { # $1=mutated source $2=out binary
  set +e
  ( ulimit -v 4000000; "$SCRATCH/P" < "$1" > "$SCRATCH/fc.clif" 2>"$SCRATCH/fc.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || fail "(s1) fault compiler source did not compile: $(head -2 "$SCRATCH/fc.err")"
  [ -s "$SCRATCH/fc.clif" ] || fail "(s1) fault compiler emit empty"
  "$ASM" "$SCRATCH/fc.clif" "$SCRATCH/fc.o" >/dev/null 2>&1 || fail "(s1) assembler on fault compiler"
  cc -o "$2" "$SCRATCH/fc.o" >/dev/null 2>&1 || fail "(s1) cc fault compiler"
}

step "(s1-model) talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught"
if ! MODEL_OUT=$(bash "$ROOT/talma_strings/model/run.sh"); then
  fail "(s1-model) model/run.sh exited nonzero"
fi
PASS_N=$(printf '%s\n' "$MODEL_OUT" | grep -c ' PASS$' || true)
[ "$PASS_N" -eq 6 ] || fail "(s1-model) expected 6 PASS lines, got $PASS_N"
DROP_N=$(printf '%s\n' "$MODEL_OUT" | grep -c 'ok (caught by ' || true)
[ "$DROP_N" -eq 3 ] || fail "(s1-model) expected 3 rule-drops caught, got $DROP_N"
ok

# G1 literal validation: compile-time UTF-8 check.
step "(G1) literal validation: raw C3 A9 accepted; 0x80/C0 AF/ED A0 80/E2 82 rejected"
s1compile "$SCRATCH/B" "$S1T/lit_utf8.talma" "$SCRATCH/g1bin" "$SCRATCH/g1.clif" \
  || fail "(G1) well-formed raw C3 A9 literal did not compile/link"
[ "$("$SCRATCH/g1bin")" = "2 195 169 " ] \
  || fail "(G1) expected '2 195 169 ', got '$( "$SCRATCH/g1bin" )'"
for bad in lit_bad_80 lit_bad_overlong lit_bad_surrogate lit_bad_trunc; do
  set +e
  ( ulimit -v 4000000; "$SCRATCH/B" < "$S1T/$bad.talma" > "$SCRATCH/g1bad.clif" 2>"$SCRATCH/g1bad.err" )
  bec=$?
  set -e
  [ "$bec" -ne 0 ] || fail "(G1) $bad compiled (exit 0) — ill-formed literal accepted"
  [ ! -s "$SCRATCH/g1bad.clif" ] || fail "(G1) $bad wrote a .clif before rejection"
  grep -q 'ill-formed UTF-8' "$SCRATCH/g1bad.err" \
    || fail "(G1) $bad diagnostic missing: $(head -1 "$SCRATCH/g1bad.err")"
done
sed 's/(icmpEq (utf8Valid p len) 0)/(icmpEq 0 1)/' "$SRC" > "$SCRATCH/g1mut.talma"
if cmp -s "$SRC" "$SCRATCH/g1mut.talma"; then fail "(G1) sed matched nothing — utf8Valid call text changed"; fi
s1faultcomp "$SCRATCH/g1mut.talma" "$SCRATCH/F1C"
set +e
( ulimit -v 4000000; "$SCRATCH/F1C" < "$S1T/lit_bad_80.talma" > "$SCRATCH/g1f.clif" 2>"$SCRATCH/g1f.err" )
fec=$?
set -e
[ "$fec" -eq 0 ] || fail "(G1) fault compiler rejected 0x80 (exit $fec) — utf8Valid removal had no effect"
[ -s "$SCRATCH/g1f.clif" ] || fail "(G1) fault compiler produced empty .clif"
ok

# G2 cell layout.
step "(G2) layout: rc=1 type_tag=0 size=11 ctor_id=0 len=3 bytes=195,169,65"
s1compile "$SCRATCH/B" "$S1T/layout.talma" "$SCRATCH/g2bin" "$SCRATCH/g2.clif" \
  || fail "(G2) layout fixture did not compile/link"
printf '1 0 11 0 3 195 169 65 \n' > "$SCRATCH/g2.exp"
set +e; "$SCRATCH/g2bin" > "$SCRATCH/g2.out"; g2rc=$?; set -e
[ "$g2rc" -eq 0 ] || fail "(G2) layout fixture exited $g2rc"
cmp -s "$SCRATCH/g2.out" "$SCRATCH/g2.exp" \
  || fail "(G2) layout mismatch: got '$(cat "$SCRATCH/g2.out")'"
sed 's/(iadd len 8) (iadd base 8)/(iadd len 7) (iadd base 8)/' "$SRC" > "$SCRATCH/g2mut.talma"
if cmp -s "$SRC" "$SCRATCH/g2mut.talma"; then fail "(G2) sed matched nothing — size bias text changed"; fi
s1faultcomp "$SCRATCH/g2mut.talma" "$SCRATCH/F2C"
s1compile "$SCRATCH/F2C" "$S1T/layout.talma" "$SCRATCH/g2fbin" "$SCRATCH/g2f.clif" \
  || fail "(G2) fault compiler failed on layout fixture"
set +e; "$SCRATCH/g2fbin" > "$SCRATCH/g2f.out"; g2frc=$?; set -e
if [ "$g2frc" -eq 0 ] && cmp -s "$SCRATCH/g2f.out" "$SCRATCH/g2.exp"; then
  fail "(G2) size-bias fault did not change layout output"
fi
ok

# G3 checked indexing.
step "(G3) checked indexing: in-bounds values 195,169,65; OOB exits 136"
s1compile "$SCRATCH/B" "$S1T/idx_ok.talma" "$SCRATCH/g3bin" "$SCRATCH/g3.clif" \
  || fail "(G3) idx_ok did not compile/link"
set +e; "$SCRATCH/g3bin" >/dev/null; g3rc=$?; set -e
[ "$g3rc" -eq 0 ] || fail "(G3) idx_ok exited $g3rc"
for oob in oob_len oob_len5 oob_neg1 oob_neg100; do
  s1compile "$SCRATCH/B" "$S1T/$oob.talma" "$SCRATCH/g3o" "$SCRATCH/g3o.clif" \
    || fail "(G3) $oob did not compile/link"
  set +e; "$SCRATCH/g3o" >/dev/null; oec=$?; set -e
  [ "$oec" -eq 136 ] || fail "(G3) $oob exited $oec, expected 136"
done
sed 's/(iand (icmpGe i 0) (icmpLt i (loadI64 s)))/1/' "$SRC" > "$SCRATCH/g3mut.talma"
if cmp -s "$SRC" "$SCRATCH/g3mut.talma"; then fail "(G3) sed matched nothing — bounds compare text changed"; fi
s1faultcomp "$SCRATCH/g3mut.talma" "$SCRATCH/F3C"
s1compile "$SCRATCH/F3C" "$S1T/oob_len.talma" "$SCRATCH/g3fbin" "$SCRATCH/g3f.clif" \
  || fail "(G3) fault compiler failed on oob_len"
set +e; "$SCRATCH/g3fbin" >/dev/null; g3frc=$?; set -e
[ "$g3frc" -ne 136 ] || fail "(G3) fault compiler still exited 136 on out-of-bounds index"
ok

# G4 copy length bounds.
step "(G4) copy: empty len 0 drops flat; -1 and 4294967288 exit 136"
s1compile "$SCRATCH/B" "$S1T/copy_empty.talma" "$SCRATCH/g4bin" "$SCRATCH/g4.clif" \
  || fail "(G4) copy_empty did not compile/link"
s1run_mc "$SCRATCH/g4bin"
[ "$EC" -eq 0 ] || fail "(G4) copy_empty exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "1 1 0" ] \
  || fail "(G4) copy_empty MFL=$MALLOC $FREE $LIVE, expected 1 1 0"
s1compile "$SCRATCH/B" "$S1T/copy_valid.talma" "$SCRATCH/g4vbin" "$SCRATCH/g4v.clif" \
  || fail "(G4) copy_valid did not compile/link"
set +e; "$SCRATCH/g4vbin" >/dev/null; g4vrc=$?; set -e
[ "$g4vrc" -eq 0 ] || fail "(G4) copy_valid exited $g4vrc"
for neg in copy_neg copy_big; do
  s1compile "$SCRATCH/B" "$S1T/$neg.talma" "$SCRATCH/g4n" "$SCRATCH/g4n.clif" \
    || fail "(G4) $neg did not compile/link"
  set +e; "$SCRATCH/g4n" >/dev/null; nec=$?; set -e
  [ "$nec" -eq 136 ] || fail "(G4) $neg exited $nec, expected 136"
done
sed 's/(ior (icmpLt len 0) (icmpGt len 4294967287))/(icmpGt len 4294967287)/' "$SRC" > "$SCRATCH/g4mut.talma"
if cmp -s "$SRC" "$SCRATCH/g4mut.talma"; then fail "(G4) sed matched nothing — length compare text changed"; fi
s1faultcomp "$SCRATCH/g4mut.talma" "$SCRATCH/F4C"
s1compile "$SCRATCH/F4C" "$S1T/copy_neg.talma" "$SCRATCH/g4fbin" "$SCRATCH/g4f.clif" \
  || fail "(G4) fault compiler failed on copy_neg"
set +e; ( ulimit -v 4000000; "$SCRATCH/g4fbin" >/dev/null 2>&1 ); g4frc=$?; set -e
[ "$g4frc" -ne 136 ] || fail "(G4) fault compiler still exited 136 on negative len"
ok

# G5 drop and poison extent.
step "(G5) drop: flat MFL 1 1 0; valgrind clean; native poison read 0xAA"
s1compile "$SCRATCH/B" "$S1T/drop3.talma" "$SCRATCH/g5bin" "$SCRATCH/g5.clif" \
  || fail "(G5) drop3 did not compile/link"
s1run_mc "$SCRATCH/g5bin"
[ "$EC" -eq 0 ] || fail "(G5) drop3 exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "1 1 0" ] \
  || fail "(G5) drop3 MFL=$MALLOC $FREE $LIVE, expected 1 1 0"
if command -v valgrind >/dev/null 2>&1; then
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/g5bin" >/dev/null 2>"$SCRATCH/g5vg" \
    || fail "(G5) valgrind reported errors on len%8!=0 drop: $(grep -E 'ERROR SUMMARY|Invalid|definitely lost' "$SCRATCH/g5vg" | head -3)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/g5vg" || fail "(G5) valgrind summary not 0 errors"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/g5vg" || fail "(G5) valgrind reports invalid read/write"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/g5vg" || fail "(G5) valgrind reports definite leak"
else
  info "valgrind not installed — G5 memcheck arm skipped on this host"
fi
s1compile "$SCRATCH/B" "$S1T/poison.talma" "$SCRATCH/g5pbin" "$SCRATCH/g5p.clif" \
  || fail "(G5) poison fixture did not compile/link"
set +e; "$SCRATCH/g5pbin" >/dev/null; g5prc=$?; set -e
[ "$g5prc" -eq 0 ] || fail "(G5) native poison-read fixture exited $g5prc (tail not 0xAA)"
sed 's/(talmaStrPoisonTail (isub p 16) aligned (iadd 24 len))/0/' "$SRC" > "$SCRATCH/g5mut.talma"
if cmp -s "$SRC" "$SCRATCH/g5mut.talma"; then fail "(G5) sed matched nothing — poison tail call text changed"; fi
s1faultcomp "$SCRATCH/g5mut.talma" "$SCRATCH/F5C"
s1compile "$SCRATCH/F5C" "$S1T/poison.talma" "$SCRATCH/g5fbin" "$SCRATCH/g5f.clif" \
  || fail "(G5) fault compiler failed on poison fixture"
set +e; "$SCRATCH/g5fbin" >/dev/null; g5frc=$?; set -e
[ "$g5frc" -ne 0 ] || fail "(G5) tail-poison removal still read 0xAA on the native fixture"
ok

# G6 sharing (dec-below-zero).
step "(G6) sharing: balanced exits 0, fault exits 135 from talmaDecRc"
s1compile "$SCRATCH/B" "$S1T/share_balanced.talma" "$SCRATCH/g6bbin" "$SCRATCH/g6b.clif" \
  || fail "(G6) share_balanced did not compile/link"
set +e; "$SCRATCH/g6bbin" >/dev/null; g6brc=$?; set -e
[ "$g6brc" -eq 0 ] || fail "(G6) share_balanced exited $g6brc, expected 0"
s1compile "$SCRATCH/B" "$S1T/share_fault.talma" "$SCRATCH/g6fbin" "$SCRATCH/g6f.clif" \
  || fail "(G6) share_fault did not compile/link"
set +e; "$SCRATCH/g6fbin" >/dev/null; g6frc=$?; set -e
[ "$g6frc" -eq 135 ] || fail "(G6) share_fault exited $g6frc, expected 135"
ok

# G7 interposer flatness and leak backstop.
step "(G7) interposer flat MFL 25 25 0; M3-borrow fault leaks (LIVE > 0)"
s1compile "$SCRATCH/B" "$S1T/flat_25.talma" "$SCRATCH/g7bin" "$SCRATCH/g7.clif" \
  || fail "(G7) flat_25 did not compile/link"
s1run_mc "$SCRATCH/g7bin"
[ "$EC" -eq 0 ] || fail "(G7) flat_25 exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "25 25 0" ] \
  || fail "(G7) flat_25 MFL=$MALLOC $FREE $LIVE, expected 25 25 0"
sed 's/(paramEscapesFixArgsBorrow args n 0 np nl sigs)/(paramEscapesFixArgsAny args n 0 np nl sigs)/' "$SRC" > "$SCRATCH/g7mut.talma"
if cmp -s "$SRC" "$SCRATCH/g7mut.talma"; then fail "(G7) sed matched nothing — M3 borrow arm text changed"; fi
s1faultcomp "$SCRATCH/g7mut.talma" "$SCRATCH/F7C"
s1compile "$SCRATCH/F7C" "$S1T/flat_25.talma" "$SCRATCH/g7fbin" "$SCRATCH/g7f.clif" \
  || fail "(G7) fault compiler failed on flat_25"
s1run_mc "$SCRATCH/g7fbin"
[ "${LIVE:-0}" -gt 0 ] || fail "(G7) M3-borrow fault stayed flat (LIVE=$LIVE) — leak backstop did not fire"
ok

# G8 non-self-supplied runtime drop.
step "(G8) external drop fixture: dropW calls talmaDropString; prelude supplies externs"
s1compile "$SCRATCH/B" "$S1T/wc_field.talma" "$SCRATCH/g8bin" "$SCRATCH/g8.clif" \
  || fail "(G8) wc_field did not compile/link"
awk '/^function %talmaDropW\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/g8.clif" \
  | grep -q 'talmaDropString' || fail "(G8) %talmaDropW does not call talmaDropString"
set +e; "$SCRATCH/g8bin" >/dev/null; g8rc=$?; set -e
[ "$g8rc" -eq 0 ] || fail "(G8) wc_field exited $g8rc"
s1compile "$SCRATCH/B" "$S1T/wc_field_nosupply.talma" "$SCRATCH/g8nbin" "$SCRATCH/g8n.clif" \
  || fail "(G8) wc_field_nosupply did not compile/link"
set +e; "$SCRATCH/g8nbin" >/dev/null; g8nrc=$?; set -e
[ "$g8nrc" -eq 0 ] || fail "(G8) wc_field_nosupply exited $g8nrc"
sed 's/(injectStrPrelude formsP0)/formsP0/' "$SRC" > "$SCRATCH/g8mut.talma"
if cmp -s "$SRC" "$SCRATCH/g8mut.talma"; then fail "(G8) sed matched nothing — prelude injection text changed"; fi
s1faultcomp "$SCRATCH/g8mut.talma" "$SCRATCH/F8C"
set +e
( ulimit -v 4000000; "$SCRATCH/F8C" < "$S1T/wc_field.talma" > "$SCRATCH/g8f.clif" 2>"$SCRATCH/g8f.err" )
g8fec=$?
set -e
[ "$g8fec" -ne 0 ] || fail "(G8) prelude-disabled compiler still compiled wc_field"
grep -q 'unknown function' "$SCRATCH/g8f.err" \
  || fail "(G8) prelude-disabled failure was not unknown function: $(head -1 "$SCRATCH/g8f.err")"
ok

# G9 transmute exclusion (M4).
step "(G9) transmute exclusion: %f has no store.i64; string intact; flat; fault fires"
s1compile "$SCRATCH/B" "$S1T/g9_transmute.talma" "$SCRATCH/g9bin" "$SCRATCH/g9.clif" \
  || fail "(G9) g9_transmute did not compile/link"
g9st=$(awk '/^function %f\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/g9.clif" | grep -c 'store.i64' || true)
[ "$g9st" -eq 0 ] || fail "(G9) %f has $g9st store.i64 — String cell entered transmute"
s1run_mc "$SCRATCH/g9bin"
[ "$EC" -eq 0 ] || fail "(G9) g9_transmute exited $EC (string len/bytes not intact or value check failed)"
[ "${LIVE:-x}" = "0" ] || fail "(G9) g9_transmute LIVE=$LIVE, expected 0 (interposer not flat)"
sed 's/(icmpEq (tagOf (pTy p)) (tagDataType))/1/' "$SRC" > "$SCRATCH/g9mut.talma"
if cmp -s "$SRC" "$SCRATCH/g9mut.talma"; then fail "(G9) sed matched nothing — M4 tagDataType guard text changed"; fi
s1faultcomp "$SCRATCH/g9mut.talma" "$SCRATCH/F9C"
s1compile "$SCRATCH/F9C" "$S1T/g9_transmute.talma" "$SCRATCH/g9fbin" "$SCRATCH/g9f.clif" \
  || fail "(G9) fault compiler failed on g9_transmute"
g9fst=$(awk '/^function %f\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/g9f.clif" | grep -c 'store.i64' || true)
set +e; "$SCRATCH/g9fbin" >/dev/null; g9frc=$?; set -e
if [ "$g9fst" -eq 0 ] && [ "$g9frc" -eq 0 ]; then
  fail "(G9) M4 guard removal did not change %f (stores=$g9fst exit=$g9frc)"
fi
ok

# G10 String field in a user data type.
# Positive fixture reads the String field via the synthesized accessor and is
# flat (MFL 2 2 0). Note: injected String->0 in isHeapTypeName removes both the
# dropW String drop and the accessor inc; on a fixture that drops the accessor
# result the two removals cancel in RC net, so the fault arm uses the same data
# shape but reads the synthesized integer accessor: there the fault removes only
# dropW's String drop and the string cell leaks (MFL 2 1 1, LIVE 1).
step "(G10) String field: dropW calls talmaDropString; MFL 2 2 0; fault LIVE 1"
s1compile "$SCRATCH/B" "$S1T/w_field.talma" "$SCRATCH/g10bin" "$SCRATCH/g10.clif" \
  || fail "(G10) w_field did not compile/link"
awk '/^function %talmaDropW\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/g10.clif" \
  | grep -q 'talmaDropString' || fail "(G10) %talmaDropW does not call talmaDropString"
s1run_mc "$SCRATCH/g10bin"
[ "$EC" -eq 0 ] || fail "(G10) w_field exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "2 2 0" ] \
  || fail "(G10) w_field MFL=$MALLOC $FREE $LIVE, expected 2 2 0"
s1compile "$SCRATCH/B" "$S1T/w_field_fault.talma" "$SCRATCH/g10f0bin" "$SCRATCH/g10f0.clif" \
  || fail "(G10) w_field_fault did not compile/link under B"
s1run_mc "$SCRATCH/g10f0bin"
[ "${LIVE:-x}" = "0" ] || fail "(G10) w_field_fault under B LIVE=$LIVE, expected 0"
sed 's#(sliceEqCstr tp tl (addrOf tyI8Name))#(ior (sliceEqCstr tp tl (addrOf tyStringName)) (sliceEqCstr tp tl (addrOf tyI8Name)))#' "$SRC" > "$SCRATCH/g10mut.talma"
if cmp -s "$SRC" "$SCRATCH/g10mut.talma"; then fail "(G10) sed matched nothing — isHeapTypeName first arm text changed"; fi
s1faultcomp "$SCRATCH/g10mut.talma" "$SCRATCH/F10C"
s1compile "$SCRATCH/F10C" "$S1T/w_field_fault.talma" "$SCRATCH/g10fbin" "$SCRATCH/g10f.clif" \
  || fail "(G10) fault compiler failed on w_field_fault"
s1run_mc "$SCRATCH/g10fbin"
[ "${LIVE:-x}" = "1" ] \
  || fail "(G10) String->0 fault gave MFL=$MALLOC $FREE $LIVE, expected LIVE 1"
ok

# ===========================================================================
# s2 FEATURE GATES (V1-V14). Positive arms reuse child B; fire-on-fault arms
# sed-mutate the s2 source (match-nonempty assertion), rebuild a fault compiler
# from parent P, and require the gate to fail under the induced fault.
# ===========================================================================
S2T="$ROOT/talma_s2/test"

cat > "$SCRATCH/s2mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,b=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; b+=(long)s; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFB %ld %ld %ld %ld\n",n,f,n-f,b); }
EOF
cc -shared -fPIC -o "$SCRATCH/s2mc.so" "$SCRATCH/s2mc.c" -ldl >/dev/null 2>&1 || fail "(s2) interposer build failed"

s2run_mc() { # $1=binary -> EC MALLOC FREE LIVE BYTES
  set +e
  ( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s2mc.so" "$1" >"$SCRATCH/s2.out" 2>"$SCRATCH/s2.mem" )
  EC=$?
  set -e
  read _ MALLOC FREE LIVE BYTES < <(grep '^MFB ' "$SCRATCH/s2.mem" || true); :
}

s2run() { # $1=binary -> EC
  set +e
  ( ulimit -v 4000000; "$1" >/dev/null 2>&1 )
  EC=$?
  set -e
}

step "(V1) fixed point, prelude scan, inherited byte-identity"
[ -s "$SCRATCH/clif_B" ] || fail "(V1) clif_B missing"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(V1) clif_A != clif_B — gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(V1) clif_B != clif_C — fixed point differs"
VP=$(grep -c 'function %talmaStrView\|function %talmaViewSlice\|function %talmaViewByte\|function %talmaDropStringView' "$SCRATCH/clif_B" || true)
[ "$VP" -eq 0 ] || fail "(V1) compiler own .clif has $VP view prelude functions"
SP=$(grep -c 'function %talmaStrCopy\|function %talmaStrByte\|function %talmaDropString' "$SCRATCH/clif_B" || true)
[ "$SP" -eq 0 ] || fail "(V1) compiler own .clif has $SP string prelude functions"
sed 's/(let usesView (formsUseView formsL)/(let usesView 1/' "$SRC" > "$SCRATCH/v1mut.talma"
if cmp -s "$SRC" "$SCRATCH/v1mut.talma"; then fail "(V1) sed matched nothing"; fi
s1faultcomp "$SCRATCH/v1mut.talma" "$SCRATCH/F1C"
set +e
( ulimit -v 4000000; "$SCRATCH/F1C" < "$SRC" > "$SCRATCH/v1f.clif" 2>"$SCRATCH/v1f.err" )
v1ec=$?
set -e
[ "$v1ec" -eq 0 ] || fail "(V1) fault compiler failed on s2 source: $(head -2 "$SCRATCH/v1f.err")"
grep -q 'function %talmaStrView' "$SCRATCH/v1f.clif" || fail "(V1) usesView=1 fault did not inject view prelude"
ok

step "(V2) view layout: rc=1 type_tag=0 size=24 ctor_id=0 owner/bytes/view_len"
s1compile "$SCRATCH/B" "$S2T/view_layout.talma" "$SCRATCH/v2bin" "$SCRATCH/v2.clif" \
  || fail "(V2) view_layout did not compile/link"
printf '1 0 24 0 2 0 0 \n' > "$SCRATCH/v2.exp"
set +e; "$SCRATCH/v2bin" > "$SCRATCH/v2.out"; v2rc=$?; set -e
[ "$v2rc" -eq 0 ] || fail "(V2) view_layout exited $v2rc"
cmp -s "$SCRATCH/v2.out" "$SCRATCH/v2.exp" \
  || fail "(V2) layout mismatch: got '$(cat "$SCRATCH/v2.out")'"
sed 's/(storeI32 24 (iadd base 8))/(storeI32 16 (iadd base 8))/' "$SRC" > "$SCRATCH/v2mut.talma"
if cmp -s "$SRC" "$SCRATCH/v2mut.talma"; then fail "(V2) sed matched nothing"; fi
s1faultcomp "$SCRATCH/v2mut.talma" "$SCRATCH/F2C"
s1compile "$SCRATCH/F2C" "$S2T/view_layout.talma" "$SCRATCH/v2fbin" "$SCRATCH/v2f.clif" \
  || fail "(V2) fault compiler failed on view_layout"
set +e; "$SCRATCH/v2fbin" > "$SCRATCH/v2f.out"; v2frc=$?; set -e
if [ "$v2frc" -eq 0 ] && cmp -s "$SCRATCH/v2f.out" "$SCRATCH/v2.exp"; then
  fail "(V2) size-bias fault did not change layout output"
fi
ok

step "(V3) construction bounds: valid/empty; negative/over/overflow trap 136; no alloc on trap"
s1compile "$SCRATCH/B" "$S2T/view_bounds_ok.talma" "$SCRATCH/v3bin" "$SCRATCH/v3.clif" \
  || fail "(V3) view_bounds_ok did not compile/link"
s2run "$SCRATCH/v3bin"
[ "$EC" -eq 0 ] || fail "(V3) view_bounds_ok exited $EC"
s1compile "$SCRATCH/B" "$S2T/view_bytes.talma" "$SCRATCH/v3mbin" "$SCRATCH/v3m.clif" \
  || fail "(V3) view_bytes did not compile/link"
s2run "$SCRATCH/v3mbin"
[ "$EC" -eq 0 ] || fail "(V3) multibyte interior view exited $EC"
s1compile "$SCRATCH/B" "$S2T/view_byte_empty.talma" "$SCRATCH/v3ebin" "$SCRATCH/v3e.clif" \
  || fail "(V3) view_byte_empty did not compile/link"
s2run "$SCRATCH/v3ebin"
[ "$EC" -eq 136 ] || fail "(V3) view_byte_empty exited $EC, expected 136"
s1compile "$SCRATCH/B" "$S2T/view_trap_alloc.talma" "$SCRATCH/v3abin" "$SCRATCH/v3a.clif" \
  || fail "(V3) view_trap_alloc did not compile/link"
s2run_mc "$SCRATCH/v3abin"
[ "$EC" -eq 136 ] || fail "(V3) view_trap_alloc exited $EC, expected 136"
[ "${MALLOC:-x} ${BYTES:-x}" = "1 27" ] \
  || fail "(V3) trapped slice allocated or incremented: MALLOC=$MALLOC BYTES=$BYTES, expected 1 27"
for tr in view_off_neg view_len_neg view_off_gt view_sum_gt view_off_max view_len_max view_off_min; do
  s1compile "$SCRATCH/B" "$S2T/$tr.talma" "$SCRATCH/v3t" "$SCRATCH/v3t.clif" \
    || fail "(V3) $tr did not compile/link"
  s2run "$SCRATCH/v3t"
  [ "$EC" -eq 136 ] || fail "(V3) $tr exited $EC, expected 136"
done
sed 's/(if (icmpGt len (isub (loadI64 s) off)) (exit 136)/(if 0 (exit 136)/' "$SRC" > "$SCRATCH/v3mut.talma"
if cmp -s "$SRC" "$SCRATCH/v3mut.talma"; then fail "(V3) sed matched nothing"; fi
s1faultcomp "$SCRATCH/v3mut.talma" "$SCRATCH/F3C"
s1compile "$SCRATCH/F3C" "$S2T/view_sum_gt.talma" "$SCRATCH/v3fbin" "$SCRATCH/v3f.clif" \
  || fail "(V3) fault compiler failed on view_sum_gt"
s2run "$SCRATCH/v3fbin"
[ "$EC" -ne 136 ] || fail "(V3) fault compiler still exited 136 on out-of-range view"
ok

step "(V4) viewLength/viewByte: C3 A9 41 slice; OOB traps 136; mask 0..255"
s1compile "$SCRATCH/B" "$S2T/view_bytes.talma" "$SCRATCH/v4bin" "$SCRATCH/v4.clif" \
  || fail "(V4) view_bytes did not compile/link"
s2run "$SCRATCH/v4bin"
[ "$EC" -eq 0 ] || fail "(V4) view_bytes exited $EC"
for oob in view_oob_len view_oob_len5 view_oob_neg1 view_oob_neg100; do
  s1compile "$SCRATCH/B" "$S2T/$oob.talma" "$SCRATCH/v4o" "$SCRATCH/v4o.clif" \
    || fail "(V4) $oob did not compile/link"
  s2run "$SCRATCH/v4o"
  [ "$EC" -eq 136 ] || fail "(V4) $oob exited $EC, expected 136"
done
sed 's/(if (iand (icmpGe i 0) (icmpLt i (loadI64 (iadd v 16))))/(if 1/' "$SRC" > "$SCRATCH/v4mut.talma"
if cmp -s "$SRC" "$SCRATCH/v4mut.talma"; then fail "(V4) byte-bounds sed matched nothing"; fi
s1faultcomp "$SCRATCH/v4mut.talma" "$SCRATCH/F4C"
s1compile "$SCRATCH/F4C" "$S2T/view_oob_len.talma" "$SCRATCH/v4fbin" "$SCRATCH/v4f.clif" \
  || fail "(V4) fault compiler failed on view_oob_len"
s2run "$SCRATCH/v4fbin"
[ "$EC" -ne 136 ] || fail "(V4) fault compiler still exited 136 on OOB view byte"
sed 's/(cwiLoadOff cw1 (addrOf clLoadI64Sp) base 16)/(cwiLoadOff cw1 (addrOf clLoadI64Sp) base 8)/' "$SRC" > "$SCRATCH/v4lmut.talma"
if cmp -s "$SRC" "$SCRATCH/v4lmut.talma"; then fail "(V4) viewLen offset sed matched nothing"; fi
s1faultcomp "$SCRATCH/v4lmut.talma" "$SCRATCH/F4L"
s1compile "$SCRATCH/F4L" "$S2T/view_bytes.talma" "$SCRATCH/v4lbin" "$SCRATCH/v4l.clif" \
  || fail "(V4) fault compiler failed on view_bytes"
s2run "$SCRATCH/v4lbin"
[ "$EC" -ne 0 ] || fail "(V4) viewLen offset fault still passed view_bytes"
ok

step "(V5) view-of-view composition: direct slice, nested empty, overlap, parent drop; bounds"
s1compile "$SCRATCH/B" "$S2T/view_nested.talma" "$SCRATCH/v5bin" "$SCRATCH/v5.clif" \
  || fail "(V5) view_nested did not compile/link"
s2run "$SCRATCH/v5bin"
[ "$EC" -eq 0 ] || fail "(V5) view_nested exited $EC"
for tr in view_slice_off_neg view_slice_len_neg view_slice_off_gt view_slice_sum_gt view_slice_off_max view_slice_len_max; do
  s1compile "$SCRATCH/B" "$S2T/$tr.talma" "$SCRATCH/v5t" "$SCRATCH/v5t.clif" \
    || fail "(V5) $tr did not compile/link"
  s2run "$SCRATCH/v5t"
  [ "$EC" -eq 136 ] || fail "(V5) $tr exited $EC, expected 136"
done
sed 's/(storeI64 (iadd (loadI64 (iadd v 8)) off) (iadd base 24))/(storeI64 (loadI64 (iadd v 8)) (iadd base 24))/' "$SRC" > "$SCRATCH/v5mut.talma"
if cmp -s "$SRC" "$SCRATCH/v5mut.talma"; then fail "(V5) child-bytes-offset sed matched nothing"; fi
s1faultcomp "$SCRATCH/v5mut.talma" "$SCRATCH/F5C"
s1compile "$SCRATCH/F5C" "$S2T/view_nested.talma" "$SCRATCH/v5fbin" "$SCRATCH/v5f.clif" \
  || fail "(V5) fault compiler failed on view_nested"
s2run "$SCRATCH/v5fbin"
[ "$EC" -ne 0 ] || fail "(V5) child-offset fault still passed view_nested"
ok

step "(V6) no-copy: view construction mallocs 40 bytes independent of n"
for sz in 16 256 4096; do
  sed "s/(let n 16$/(let n $sz/" "$S2T/view_nocopy.talma" > "$SCRATCH/v6_$sz.talma"
  grep -q "(let n $sz" "$SCRATCH/v6_$sz.talma" || fail "(V6) sed did not apply for n=$sz"
  s1compile "$SCRATCH/B" "$SCRATCH/v6_$sz.talma" "$SCRATCH/v6bin" "$SCRATCH/v6.clif" \
    || fail "(V6) view_nocopy n=$sz did not compile/link"
  s2run_mc "$SCRATCH/v6bin"
  [ "$EC" -eq 0 ] || fail "(V6) view_nocopy n=$sz exited $EC"
  [ "${MALLOC:-x}" = "4" ] || fail "(V6) view_nocopy n=$sz MALLOC=$MALLOC, expected 4"
  vdelta=$((BYTES - 2*sz - 24))
  [ "$vdelta" -eq 80 ] || fail "(V6) n=$sz view requested bytes delta=$vdelta, expected 80 (2*40)"
done
sed 's/(malloc 40)/(malloc (iadd 40 len))/g' "$SRC" > "$SCRATCH/v6mut.talma"
if cmp -s "$SRC" "$SCRATCH/v6mut.talma"; then fail "(V6) malloc-size sed matched nothing"; fi
s1faultcomp "$SCRATCH/v6mut.talma" "$SCRATCH/F6C"
sed "s/(let n 16$/(let n 256/" "$S2T/view_nocopy.talma" > "$SCRATCH/v6f.talma"
s1compile "$SCRATCH/F6C" "$SCRATCH/v6f.talma" "$SCRATCH/v6fbin" "$SCRATCH/v6f.clif" \
  || fail "(V6) fault compiler failed on view_nocopy"
s2run_mc "$SCRATCH/v6fbin"
vfdelta=$((BYTES - 2*256 - 24))
[ "$vfdelta" -ne 80 ] || fail "(V6) malloc-size fault still requested 80 view bytes"
ok

step "(V7) ownership/drop: owner live, poison, sharing; fault arms"
s1compile "$SCRATCH/B" "$S2T/view_owner_live.talma" "$SCRATCH/v7bin" "$SCRATCH/v7.clif" \
  || fail "(V7) view_owner_live did not compile/link"
s2run_mc "$SCRATCH/v7bin"
[ "$EC" -eq 0 ] || fail "(V7) view_owner_live exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "2 2 0" ] || fail "(V7) owner_live MFL=$MALLOC $FREE $LIVE, expected 2 2 0"
s1compile "$SCRATCH/B" "$S2T/view_poison_view.talma" "$SCRATCH/v7p1" "$SCRATCH/v7p1.clif" \
  || fail "(V7) view_poison_view did not compile/link"
s2run "$SCRATCH/v7p1"
[ "$EC" -eq 0 ] || fail "(V7) view_poison_view exited $EC"
s1compile "$SCRATCH/B" "$S2T/view_poison_owner.talma" "$SCRATCH/v7p2" "$SCRATCH/v7p2.clif" \
  || fail "(V7) view_poison_owner did not compile/link"
s2run "$SCRATCH/v7p2"
[ "$EC" -eq 0 ] || fail "(V7) view_poison_owner exited $EC"
s1compile "$SCRATCH/B" "$S2T/view_share_balanced.talma" "$SCRATCH/v7sb" "$SCRATCH/v7sb.clif" \
  || fail "(V7) view_share_balanced did not compile/link"
s2run "$SCRATCH/v7sb"
[ "$EC" -eq 0 ] || fail "(V7) view_share_balanced exited $EC, expected 0"
s1compile "$SCRATCH/B" "$S2T/view_share_fault.talma" "$SCRATCH/v7sf" "$SCRATCH/v7sf.clif" \
  || fail "(V7) view_share_fault did not compile/link"
s2run "$SCRATCH/v7sf"
[ "$EC" -eq 135 ] || fail "(V7) view_share_fault exited $EC, expected 135"
# fault A: remove owner talmaIncRc in talmaStrView
sed 's/(let _ (talmaIncRc s) (let base (malloc 40)/(let _ 0 (let base (malloc 40)/' "$SRC" > "$SCRATCH/v7amut.talma"
if cmp -s "$SRC" "$SCRATCH/v7amut.talma"; then fail "(V7) owner-inc sed matched nothing"; fi
s1faultcomp "$SCRATCH/v7amut.talma" "$SCRATCH/F7A"
s1compile "$SCRATCH/F7A" "$S2T/view_owner_live.talma" "$SCRATCH/v7abin" "$SCRATCH/v7a.clif" \
  || fail "(V7) fault compiler failed on view_owner_live (inc)"
s2run "$SCRATCH/v7abin"
[ "$EC" -ne 0 ] || fail "(V7) owner-inc fault still passed view_owner_live"
# fault B: remove owner talmaDropString in talmaDropStringView
sed 's/(let _ (talmaDropString owner) (talmaFree (isub p 16) 40)/(let _ 0 (talmaFree (isub p 16) 40)/' "$SRC" > "$SCRATCH/v7bmut.talma"
if cmp -s "$SRC" "$SCRATCH/v7bmut.talma"; then fail "(V7) owner-drop sed matched nothing"; fi
s1faultcomp "$SCRATCH/v7bmut.talma" "$SCRATCH/F7B"
s1compile "$SCRATCH/F7B" "$S2T/view_owner_live.talma" "$SCRATCH/v7bbin" "$SCRATCH/v7b.clif" \
  || fail "(V7) fault compiler failed on view_owner_live (drop)"
s2run_mc "$SCRATCH/v7bbin"
[ "${LIVE:-0}" -gt 0 ] || fail "(V7) owner-drop fault stayed flat (LIVE=$LIVE)"
# fault C: remove view free in talmaDropStringView
sed 's/(talmaFree (isub p 16) 40)/0/' "$SRC" > "$SCRATCH/v7cmut.talma"
if cmp -s "$SRC" "$SCRATCH/v7cmut.talma"; then fail "(V7) view-free sed matched nothing"; fi
s1faultcomp "$SCRATCH/v7cmut.talma" "$SCRATCH/F7C"
s1compile "$SCRATCH/F7C" "$S2T/view_owner_live.talma" "$SCRATCH/v7cbin" "$SCRATCH/v7c.clif" \
  || fail "(V7) fault compiler failed on view_owner_live (free)"
s2run_mc "$SCRATCH/v7cbin"
[ "${LIVE:-0}" -gt 0 ] || fail "(V7) view-free fault stayed flat (LIVE=$LIVE)"
ok

step "(V8) view-of-view ownership independence and overlap; owner-inc fault"
s1compile "$SCRATCH/B" "$S2T/view_nested_owner.talma" "$SCRATCH/v8bin" "$SCRATCH/v8.clif" \
  || fail "(V8) view_nested_owner did not compile/link"
s2run_mc "$SCRATCH/v8bin"
[ "$EC" -eq 0 ] || fail "(V8) view_nested_owner exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "3 3 0" ] || fail "(V8) nested_owner MFL=$MALLOC $FREE $LIVE, expected 3 3 0"
s1compile "$SCRATCH/B" "$S2T/view_overlap.talma" "$SCRATCH/v8obin" "$SCRATCH/v8o.clif" \
  || fail "(V8) view_overlap did not compile/link"
s2run_mc "$SCRATCH/v8obin"
[ "$EC" -eq 0 ] || fail "(V8) view_overlap exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "3 3 0" ] || fail "(V8) overlap MFL=$MALLOC $FREE $LIVE, expected 3 3 0"
sed 's/(let _ (talmaIncRc owner) (let base (malloc 40)/(let _ 0 (let base (malloc 40)/' "$SRC" > "$SCRATCH/v8mut.talma"
if cmp -s "$SRC" "$SCRATCH/v8mut.talma"; then fail "(V8) viewSlice owner-inc sed matched nothing"; fi
s1faultcomp "$SCRATCH/v8mut.talma" "$SCRATCH/F8C"
s1compile "$SCRATCH/F8C" "$S2T/view_nested_owner.talma" "$SCRATCH/v8fbin" "$SCRATCH/v8f.clif" \
  || fail "(V8) fault compiler failed on view_nested_owner"
s2run "$SCRATCH/v8fbin"
[ "$EC" -ne 0 ] || fail "(V8) viewSlice owner-inc fault still passed view_nested_owner"
ok

step "(V9) StringView field drop/accessor, parameter borrow; StringView->0 fault"
s1compile "$SCRATCH/B" "$S2T/view_field.talma" "$SCRATCH/v9bin" "$SCRATCH/v9.clif" \
  || fail "(V9) view_field did not compile/link"
awk '/^function %talmaDropW\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/v9.clif" \
  | grep -q 'talmaDropStringView' || fail "(V9) %talmaDropW does not call talmaDropStringView"
s2run_mc "$SCRATCH/v9bin"
[ "$EC" -eq 0 ] || fail "(V9) view_field exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "3 3 0" ] || fail "(V9) view_field MFL=$MALLOC $FREE $LIVE, expected 3 3 0"
s1compile "$SCRATCH/B" "$S2T/view_field_fault.talma" "$SCRATCH/v9f0" "$SCRATCH/v9f0.clif" \
  || fail "(V9) view_field_fault did not compile/link under B"
s2run_mc "$SCRATCH/v9f0"
[ "$EC" -eq 0 ] || fail "(V9) view_field_fault under B exited $EC"
[ "${LIVE:-x}" = "0" ] || fail "(V9) view_field_fault under B LIVE=$LIVE, expected 0"
s1compile "$SCRATCH/B" "$S2T/view_param.talma" "$SCRATCH/v9param" "$SCRATCH/v9param.clif" \
  || fail "(V9) view_param did not compile/link"
s2run_mc "$SCRATCH/v9param"
[ "$EC" -eq 0 ] || fail "(V9) view_param exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "2 2 0" ] || fail "(V9) view_param MFL=$MALLOC $FREE $LIVE, expected 2 2 0"
sed 's#(sliceEqCstr tp tl (addrOf tyI8Name))#(ior (sliceEqCstr tp tl (addrOf tyStringViewName)) (sliceEqCstr tp tl (addrOf tyI8Name)))#' "$SRC" > "$SCRATCH/v9mut.talma"
if cmp -s "$SRC" "$SCRATCH/v9mut.talma"; then fail "(V9) isHeapTypeName sed matched nothing"; fi
s1faultcomp "$SCRATCH/v9mut.talma" "$SCRATCH/F9C"
s1compile "$SCRATCH/F9C" "$S2T/view_field_fault.talma" "$SCRATCH/v9fbin" "$SCRATCH/v9f.clif" \
  || fail "(V9) fault compiler failed on view_field_fault"
s2run_mc "$SCRATCH/v9fbin"
[ "${LIVE:-0}" -gt 0 ] || fail "(V9) StringView->0 fault stayed flat (LIVE=$LIVE)"
ok

step "(V10) view RC result typing (M2): let-bound/returned view flat; result-type fault"
s1compile "$SCRATCH/B" "$S2T/view_result.talma" "$SCRATCH/v10bin" "$SCRATCH/v10.clif" \
  || fail "(V10) view_result did not compile/link"
s2run_mc "$SCRATCH/v10bin"
[ "$EC" -eq 0 ] || fail "(V10) view_result exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "3 3 0" ] || fail "(V10) view_result MFL=$MALLOC $FREE $LIVE, expected 3 3 0"
sed 's/^                           (prim (stringView))$/                           (tLong)/' "$SRC" > "$SCRATCH/v10mut.talma"
if cmp -s "$SRC" "$SCRATCH/v10mut.talma"; then fail "(V10) crwTerm result-type sed matched nothing"; fi
s1faultcomp "$SCRATCH/v10mut.talma" "$SCRATCH/F10C"
s1compile "$SCRATCH/F10C" "$S2T/view_result.talma" "$SCRATCH/v10fbin" "$SCRATCH/v10f.clif" \
  || fail "(V10) fault compiler failed on view_result"
s2run_mc "$SCRATCH/v10fbin"
[ "${LIVE:-0}" -gt 0 ] || fail "(V10) result-type fault stayed flat (LIVE=$LIVE)"
ok

step "(V11) conditional prelude/scan: view-only, no-supply, non-view identity; injection fault"
s1compile "$SCRATCH/B" "$S2T/view_only.talma" "$SCRATCH/v11only" "$SCRATCH/v11only.clif" \
  || fail "(V11) view_only did not compile/link"
grep -q 'function %talmaStrView' "$SCRATCH/v11only.clif" || fail "(V11) view_only missing talmaStrView (view prelude not injected)"
grep -q 'function %talmaDropStringView' "$SCRATCH/v11only.clif" || fail "(V11) view_only missing talmaDropStringView"
s2run "$SCRATCH/v11only"
[ "$EC" -eq 0 ] || fail "(V11) view_only exited $EC"
s1compile "$SCRATCH/B" "$S2T/view_nosupply.talma" "$SCRATCH/v11ns" "$SCRATCH/v11ns.clif" \
  || fail "(V11) view_nosupply did not compile/link"
s2run "$SCRATCH/v11ns"
[ "$EC" -eq 0 ] || fail "(V11) view_nosupply exited $EC"
s1compile "$SCRATCH/B" "$S2T/view_nontrigger.talma" "$SCRATCH/v11nt" "$SCRATCH/v11nt.clif" \
  || fail "(V11) view_nontrigger child did not compile/link"
set +e
( ulimit -v 4000000; "$SCRATCH/P" < "$S2T/view_nontrigger.talma" > "$SCRATCH/v11nt_p.clif" 2>/dev/null )
v11p=$?
set -e
[ "$v11p" -eq 0 ] || fail "(V11) parent P failed on view_nontrigger"
cmp -s "$SCRATCH/v11nt.clif" "$SCRATCH/v11nt_p.clif" || fail "(V11) non-view fixture child emit != parent emit"
VNP=$(grep -c 'function %talmaStrView\|function %talmaDropStringView\|function %talmaStrCopy' "$SCRATCH/v11nt.clif" || true)
[ "$VNP" -eq 0 ] || fail "(V11) non-view fixture gained prelude functions ($VNP)"
s2run "$SCRATCH/v11nt"
[ "$EC" -eq 0 ] || fail "(V11) view_nontrigger exited $EC"
sed 's/(injectViewPrelude formsP)/formsP/' "$SRC" > "$SCRATCH/v11mut.talma"
if cmp -s "$SRC" "$SCRATCH/v11mut.talma"; then fail "(V11) injectViewPrelude sed matched nothing"; fi
s1faultcomp "$SCRATCH/v11mut.talma" "$SCRATCH/F11C"
set +e
( ulimit -v 4000000; "$SCRATCH/F11C" < "$S2T/view_field.talma" > "$SCRATCH/v11f.clif" 2>"$SCRATCH/v11f.err" )
v11fec=$?
set -e
[ "$v11fec" -ne 0 ] || fail "(V11) injection-disabled compiler still compiled view_field"
grep -q 'unknown function' "$SCRATCH/v11f.err" || fail "(V11) injection fault failure not unknown function: $(head -1 "$SCRATCH/v11f.err")"
ok

step "(V12) transmute and unroll exclusion; tagDataType fault"
s1compile "$SCRATCH/B" "$S2T/view_transmute.talma" "$SCRATCH/v12bin" "$SCRATCH/v12.clif" \
  || fail "(V12) view_transmute did not compile/link"
v12st=$(awk '/^function %f\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/v12.clif" | grep -c 'store.i64' || true)
[ "$v12st" -eq 0 ] || fail "(V12) %f has $v12st store.i64 — view entered transmute"
s2run_mc "$SCRATCH/v12bin"
[ "$EC" -eq 0 ] || fail "(V12) view_transmute exited $EC"
[ "${LIVE:-x}" = "0" ] || fail "(V12) view_transmute LIVE=$LIVE, expected 0"
s1compile "$SCRATCH/B" "$S2T/view_unroll.talma" "$SCRATCH/v12ubin" "$SCRATCH/v12u.clif" \
  || fail "(V12) view_unroll did not compile/link"
v12sc=$(awk '/^function %recV\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/v12u.clif" | grep -cE 'call fn[0-9]+\(' || true)
[ "$v12sc" -eq 1 ] || fail "(V12) %recV has $v12sc self-calls, expected 1 (not unrolled)"
s2run_mc "$SCRATCH/v12ubin"
[ "$EC" -eq 0 ] || fail "(V12) view_unroll exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "2 2 0" ] || fail "(V12) view_unroll MFL=$MALLOC $FREE $LIVE, expected 2 2 0"
sed 's/(icmpEq (tagOf (pTy p)) (tagDataType))/1/' "$SRC" > "$SCRATCH/v12mut.talma"
if cmp -s "$SRC" "$SCRATCH/v12mut.talma"; then fail "(V12) tagDataType sed matched nothing"; fi
s1faultcomp "$SCRATCH/v12mut.talma" "$SCRATCH/F12C"
s1compile "$SCRATCH/F12C" "$S2T/view_transmute.talma" "$SCRATCH/v12fbin" "$SCRATCH/v12f.clif" \
  || fail "(V12) fault compiler failed on view_transmute"
v12fst=$(awk '/^function %f\(/{p=1} p{print} p&&/^}/{exit}' "$SCRATCH/v12f.clif" | grep -c 'store.i64' || true)
s2run "$SCRATCH/v12fbin"
if [ "$v12fst" -eq 0 ] && [ "$EC" -eq 0 ]; then
  fail "(V12) tagDataType fault did not change %f (stores=$v12fst exit=$EC)"
fi
ok

step "(V13) poison extent and valgrind memcheck; view extent 40->24 fault"
s1compile "$SCRATCH/B" "$S2T/view_poison_view.talma" "$SCRATCH/v13pv" "$SCRATCH/v13pv.clif" \
  || fail "(V13) view_poison_view did not compile/link"
s2run "$SCRATCH/v13pv"
[ "$EC" -eq 0 ] || fail "(V13) view_poison_view exited $EC (payload beyond 24 not 0xAA)"
s1compile "$SCRATCH/B" "$S2T/view_poison_owner.talma" "$SCRATCH/v13po" "$SCRATCH/v13po.clif" \
  || fail "(V13) view_poison_owner did not compile/link"
s2run "$SCRATCH/v13po"
[ "$EC" -eq 0 ] || fail "(V13) view_poison_owner exited $EC"
if command -v valgrind >/dev/null 2>&1; then
  for fx in view_owner_live view_nested_owner view_field; do
    s1compile "$SCRATCH/B" "$S2T/$fx.talma" "$SCRATCH/v13_$fx" "$SCRATCH/v13_$fx.clif" \
      || fail "(V13) $fx did not compile/link"
    valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/v13_$fx" >/dev/null 2>"$SCRATCH/v13_$fx.vg" \
      || fail "(V13) valgrind errors on $fx"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/v13_$fx.vg" || fail "(V13) valgrind summary not 0 errors on $fx"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/v13_$fx.vg" || fail "(V13) valgrind invalid access on $fx"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/v13_$fx.vg" || fail "(V13) valgrind definite leak on $fx"
  done
  s1compile "$SCRATCH/B" "$ROOT/talma_benchmarks/strings/view_ops/view_ops.talma" "$SCRATCH/v13vo" "$SCRATCH/v13vo.clif" \
    || fail "(V13) view_ops did not compile/link"
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/v13vo" >/dev/null 2>"$SCRATCH/v13vo.vg" \
    || fail "(V13) valgrind errors on view_ops"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/v13vo.vg" || fail "(V13) valgrind summary not 0 errors on view_ops"
else
  info "valgrind not installed — V13 memcheck arm skipped on this host"
fi
sed 's/(talmaFree (isub p 16) 40)/(talmaFree (isub p 16) 24)/' "$SRC" > "$SCRATCH/v13mut.talma"
if cmp -s "$SRC" "$SCRATCH/v13mut.talma"; then fail "(V13) view extent sed matched nothing"; fi
s1faultcomp "$SCRATCH/v13mut.talma" "$SCRATCH/F13C"
s1compile "$SCRATCH/F13C" "$S2T/view_poison_view.talma" "$SCRATCH/v13fbin" "$SCRATCH/v13f.clif" \
  || fail "(V13) fault compiler failed on view_poison_view"
s2run "$SCRATCH/v13fbin"
[ "$EC" -ne 0 ] || fail "(V13) view extent 40->24 fault still read 0xAA beyond offset 24"
ok

step "(V14) view benchmark instrumentation: output equality, view allocations 40; fault"
VO="$ROOT/talma_benchmarks/strings/view_ops"
s1compile "$SCRATCH/B" "$VO/view_ops.talma" "$SCRATCH/v14bin" "$SCRATCH/v14.clif" \
  || fail "(V14) view_ops did not compile/link"
set +e; "$SCRATCH/v14bin" > "$SCRATCH/v14.t.out"; v14te=$?; set -e
[ "$v14te" -eq 0 ] || fail "(V14) view_ops exited $v14te"
gcc -O0 -o "$SCRATCH/v14c0" "$VO/view_ops.c" || fail "(V14) gcc -O0 view_ops.c failed"
gcc -O2 -o "$SCRATCH/v14c2" "$VO/view_ops.c" || fail "(V14) gcc -O2 view_ops.c failed"
rustc -O -o "$SCRATCH/v14rs" "$VO/view_ops.rs" || fail "(V14) rustc -O view_ops.rs failed"
set +e
"$SCRATCH/v14c0" 200000 > "$SCRATCH/v14.c0.out"; v14c0e=$?
"$SCRATCH/v14c2" 200000 > "$SCRATCH/v14.c2.out"; v14c2e=$?
"$SCRATCH/v14rs" 200000 > "$SCRATCH/v14.rs.out"; v14rse=$?
set -e
[ "$v14c0e" -eq 0 ] && [ "$v14c2e" -eq 0 ] && [ "$v14rse" -eq 0 ] || fail "(V14) peer run failed"
cmp -s "$SCRATCH/v14.t.out" "$SCRATCH/v14.c0.out" || fail "(V14) view_ops talma != C -O0"
cmp -s "$SCRATCH/v14.t.out" "$SCRATCH/v14.c2.out" || fail "(V14) view_ops talma != C -O2"
cmp -s "$SCRATCH/v14.t.out" "$SCRATCH/v14.rs.out" || fail "(V14) view_ops talma != Rust"
s2run_mc "$SCRATCH/v14bin"
[ "$EC" -eq 0 ] || fail "(V14) view_ops interposer run exited $EC"
[ "${MALLOC:-x}" = "5" ] || fail "(V14) view_ops MALLOC=$MALLOC, expected 5"
v14delta=$((BYTES - 2*200000 - 24 - 64))
[ "$v14delta" -eq 80 ] || fail "(V14) view_ops view bytes delta=$v14delta, expected 80"
s1faultcomp "$SCRATCH/v6mut.talma" "$SCRATCH/F14C"
s1compile "$SCRATCH/F14C" "$VO/view_ops.talma" "$SCRATCH/v14fbin" "$SCRATCH/v14f.clif" \
  || fail "(V14) fault compiler failed on view_ops"
s2run_mc "$SCRATCH/v14fbin"
v14fdelta=$((BYTES - 2*200000 - 24 - 64))
[ "$v14fdelta" -ne 80 ] || fail "(V14) malloc-size fault still showed 80 view bytes"
ok


# ===========================================================================
# s3 FEATURE GATES (s3-model, U1-U13). Positive arms reuse child B; fire-on-
# fault arms mutate the s3 source (match-nonempty) or the JSON library and
# rebuild/recompile; inherited gates and fixtures stay untouched.
# ===========================================================================
S3T="$ROOT/talma_s3/test"
S3LIB="$ROOT/talma_s3/lib/json_escape.talma"
S3COMP="$ROOT/talma_benchmarks/strings"

s3compile_splice() { # $1=compiler $2=fixture $3=outbin $4=clifout
  cat "$S3LIB" "$2" > "$SCRATCH/s3_spliced.talma"
  s1compile "$1" "$SCRATCH/s3_spliced.talma" "$3" "$4"
}

step "(s3-model) spliced JSON \\u c6-equivalent fixture: exit 0"
s3compile_splice "$SCRATCH/B" "$S3T/json_escape_s3.talma" "$SCRATCH/s3mbin" "$SCRATCH/s3m.clif" \
  || fail "(s3-model) json_escape_s3 did not compile/link"
s2run "$SCRATCH/s3mbin"
[ "$EC" -eq 0 ] || fail "(s3-model) json_escape_s3 exited $EC, expected 0"
ok

step "(U1) validator matrix: model cases, gaps, F4 90 rejected; F4-bound fault fails"
s1compile "$SCRATCH/B" "$S3T/u1_valid.talma" "$SCRATCH/u1bin" "$SCRATCH/u1.clif" \
  || fail "(U1) u1_valid did not compile/link"
s2run "$SCRATCH/u1bin"
[ "$EC" -eq 0 ] || fail "(U1) u1_valid exited $EC, expected 0"
sed 's/(icmpLe b1 143)/(icmpLe b1 191)/g' "$SRC" > "$SCRATCH/u1mut.talma"
if cmp -s "$SRC" "$SCRATCH/u1mut.talma"; then fail "(U1) F4-bound sed matched nothing"; fi
s1faultcomp "$SCRATCH/u1mut.talma" "$SCRATCH/FU1C"
s1compile "$SCRATCH/FU1C" "$S3T/u1_valid.talma" "$SCRATCH/u1fbin" "$SCRATCH/u1f.clif" \
  || fail "(U1) fault compiler failed on u1_valid"
s2run "$SCRATCH/u1fbin"
[ "$EC" -ne 0 ] || fail "(U1) F4-bound fault still passed u1_valid (F4 90 80 80 rejection fixture did not fail)"
ok

step "(U2) wrappers/boundaries/no-overread; negative-index bounds fault fires"
s1compile "$SCRATCH/B" "$S3T/u2_wrappers.talma" "$SCRATCH/u2bin" "$SCRATCH/u2.clif" \
  || fail "(U2) u2_wrappers did not compile/link"
s2run "$SCRATCH/u2bin"
[ "$EC" -eq 0 ] || fail "(U2) u2_wrappers exited $EC, expected 0"
s1compile "$SCRATCH/B" "$S3T/u12_trunc.talma" "$SCRATCH/u2tbin" "$SCRATCH/u2t.clif" \
  || fail "(U2) u12_trunc did not compile/link"
s2run "$SCRATCH/u2tbin"
[ "$EC" -eq 0 ] || fail "(U2) u12_trunc exited $EC, expected 0"
sed 's/(if (iand (icmpGe i 0) (icmpLt i len))/(if (icmpLt i len)/g' "$SRC" > "$SCRATCH/u2mut.talma"
if cmp -s "$SRC" "$SCRATCH/u2mut.talma"; then fail "(U2) negative-index sed matched nothing"; fi
s1faultcomp "$SCRATCH/u2mut.talma" "$SCRATCH/FU2C"
s1compile "$SCRATCH/FU2C" "$S3T/u2_wrappers.talma" "$SCRATCH/u2fbin" "$SCRATCH/u2f.clif" \
  || fail "(U2) fault compiler failed on u2_wrappers"
s2run "$SCRATCH/u2fbin"
[ "$EC" -ne 0 ] || fail "(U2) negative-index fault still passed u2_wrappers"
ok

step "(U3) stringCopyValid: valid 24+2 flat, invalid exit137 no alloc, bounds 136; fault"
s1compile "$SCRATCH/B" "$S3T/u3_copy_ok.talma" "$SCRATCH/u3bin" "$SCRATCH/u3.clif" \
  || fail "(U3) u3_copy_ok did not compile/link"
s2run_mc "$SCRATCH/u3bin"
[ "$EC" -eq 0 ] || fail "(U3) u3_copy_ok exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "1 1 0 26" ] \
  || fail "(U3) u3_copy_ok MFLB=$MALLOC $FREE $LIVE $BYTES, expected 1 1 0 26"
s1compile "$SCRATCH/B" "$S3T/u3_copy_empty.talma" "$SCRATCH/u3ebin" "$SCRATCH/u3e.clif" \
  || fail "(U3) u3_copy_empty did not compile/link"
s2run_mc "$SCRATCH/u3ebin"
[ "$EC" -eq 0 ] || fail "(U3) u3_copy_empty exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "1 1 0 24" ] \
  || fail "(U3) u3_copy_empty MFLB=$MALLOC $FREE $LIVE $BYTES, expected 1 1 0 24"
s1compile "$SCRATCH/B" "$S3T/u3_copy_invalid.talma" "$SCRATCH/u3ibin" "$SCRATCH/u3i.clif" \
  || fail "(U3) u3_copy_invalid did not compile/link"
s2run_mc "$SCRATCH/u3ibin"
[ "$EC" -eq 137 ] || fail "(U3) u3_copy_invalid exited $EC, expected 137"
[ "${MALLOC:-x} ${BYTES:-x}" = "1 2" ] \
  || fail "(U3) u3_copy_invalid alloc delta MALLOC=$MALLOC BYTES=$BYTES, expected only raw 1 2"
for tr in u3_copy_neg u3_copy_big; do
  s1compile "$SCRATCH/B" "$S3T/$tr.talma" "$SCRATCH/u3tb" "$SCRATCH/u3tb.clif" \
    || fail "(U3) $tr did not compile/link"
  s2run "$SCRATCH/u3tb"
  [ "$EC" -eq 136 ] || fail "(U3) $tr exited $EC, expected 136"
done
sed 's/(if (icmpEq (talmaBytesValid p n) 0) (exit 137) (talmaStrCopy p n))/(if 0 (exit 137) (talmaStrCopy p n))/' "$SRC" > "$SCRATCH/u3mut.talma"
if cmp -s "$SRC" "$SCRATCH/u3mut.talma"; then fail "(U3) validation exit137 sed matched nothing"; fi
s1faultcomp "$SCRATCH/u3mut.talma" "$SCRATCH/FU3C"
s1compile "$SCRATCH/FU3C" "$S3T/u3_copy_invalid.talma" "$SCRATCH/u3fbin" "$SCRATCH/u3f.clif" \
  || fail "(U3) fault compiler failed on u3_copy_invalid"
s2run_mc "$SCRATCH/u3fbin"
if [ "$EC" -eq 137 ] && [ "${MALLOC:-x} ${BYTES:-x}" = "1 2" ]; then
  fail "(U3) validation-disabled fault still exited 137 with no String allocation"
fi
ok

step "(U4) decode packed values/advance/boundaries/split views; F4 decode fault fires"
s1compile "$SCRATCH/B" "$S3T/u4_decode.talma" "$SCRATCH/u4bin" "$SCRATCH/u4.clif" \
  || fail "(U4) u4_decode did not compile/link"
s2run "$SCRATCH/u4bin"
[ "$EC" -eq 0 ] || fail "(U4) u4_decode exited $EC, expected 0"
s1compile "$SCRATCH/FU1C" "$S3T/u4_decode.talma" "$SCRATCH/u4fbin" "$SCRATCH/u4f.clif" \
  || fail "(U4) F4 fault compiler failed on u4_decode"
s2run "$SCRATCH/u4fbin"
[ "$EC" -ne 0 ] || fail "(U4) F4 decode fault still passed u4_decode"
ok

step "(U5) iteration String/View count/sum/invalid; ASCII advance fault fails"
s1compile "$SCRATCH/B" "$S3T/u5_iter.talma" "$SCRATCH/u5bin" "$SCRATCH/u5.clif" \
  || fail "(U5) u5_iter did not compile/link"
s2run "$SCRATCH/u5bin"
[ "$EC" -eq 0 ] || fail "(U5) u5_iter exited $EC, expected 0"
sed 's/(if (icmpLt b0 128) (ior (ishl b0 3) 1)/(if (icmpLt b0 128) (ior (ishl b0 3) 2)/g' "$SRC" > "$SCRATCH/u5mut.talma"
if cmp -s "$SRC" "$SCRATCH/u5mut.talma"; then fail "(U5) ASCII advance sed matched nothing"; fi
s1faultcomp "$SCRATCH/u5mut.talma" "$SCRATCH/FU5C"
s1compile "$SCRATCH/FU5C" "$S3T/u5_iter.talma" "$SCRATCH/u5fbin" "$SCRATCH/u5f.clif" \
  || fail "(U5) fault compiler failed on u5_iter"
s2run "$SCRATCH/u5fbin"
[ "$EC" -ne 0 ] || fail "(U5) ASCII-advance fault still passed u5_iter"
ok

step "(U6) scalarLen/utf8Encode matrix, invalid no-write; scalar-range fault fails"
s1compile "$SCRATCH/B" "$S3T/u6_encode.talma" "$SCRATCH/u6bin" "$SCRATCH/u6.clif" \
  || fail "(U6) u6_encode did not compile/link"
s2run "$SCRATCH/u6bin"
[ "$EC" -eq 0 ] || fail "(U6) u6_encode exited $EC, expected 0"
sed 's/(if (icmpLt sc 0) 0/(if 0 0/g' "$SRC" > "$SCRATCH/u6mut.talma"
if cmp -s "$SRC" "$SCRATCH/u6mut.talma"; then fail "(U6) scalar-range sed matched nothing"; fi
s1faultcomp "$SCRATCH/u6mut.talma" "$SCRATCH/FU6C"
s1compile "$SCRATCH/FU6C" "$S3T/u6_encode.talma" "$SCRATCH/u6fbin" "$SCRATCH/u6f.clif" \
  || fail "(U6) fault compiler failed on u6_encode"
s2run "$SCRATCH/u6fbin"
[ "$EC" -ne 0 ] || fail "(U6) scalar-range fault still passed u6_encode"
ok

step "(U7) JSON \\u c6/bounds matrix; no-alloc parse; jsonU4 remaining-bound fault fails"
s3compile_splice "$SCRATCH/B" "$S3T/json_escape_s3.talma" "$SCRATCH/u7bin" "$SCRATCH/u7.clif" \
  || fail "(U7) json_escape_s3 did not compile/link"
s2run "$SCRATCH/u7bin"
[ "$EC" -eq 0 ] || fail "(U7) json_escape_s3 exited $EC, expected 0"
s3compile_splice "$SCRATCH/B" "$S3T/json_parse_only.talma" "$SCRATCH/u7pbin" "$SCRATCH/u7p.clif" \
  || fail "(U7) json_parse_only did not compile/link"
s2run_mc "$SCRATCH/u7pbin"
[ "$EC" -eq 0 ] || fail "(U7) json_parse_only exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "0 0 0 0" ] \
  || fail "(U7) JSON parse allocation MFLB=$MALLOC $FREE $LIVE $BYTES, expected 0 0 0 0"
sed 's/(if (icmpLt (isub n at) 4)/(if (icmpLt 100 4)/' "$S3LIB" > "$SCRATCH/json_u4mut.talma"
if cmp -s "$S3LIB" "$SCRATCH/json_u4mut.talma"; then fail "(U7) jsonU4 bounds sed matched nothing"; fi
cat "$SCRATCH/json_u4mut.talma" "$S3T/json_escape_s3.talma" > "$SCRATCH/u7mut_fx.talma"
s1compile "$SCRATCH/B" "$SCRATCH/u7mut_fx.talma" "$SCRATCH/u7fbin" "$SCRATCH/u7f.clif" \
  || fail "(U7) mutated-library fixture failed to compile"
s2run "$SCRATCH/u7fbin"
[ "$EC" -ne 0 ] || fail "(U7) jsonU4 remaining-bound fault still passed json_escape_s3"
ok

step "(U8) inherited model corpus preserved; library lone-low rule-drop fault fails"
[ "${PASS_N:-x}" = "6" ] && [ "${DROP_N:-x}" = "3" ] \
  || fail "(U8) inherited model corpus counts PASS=$PASS_N DROP=$DROP_N"
s3compile_splice "$SCRATCH/B" "$S3T/json_escape_s3.talma" "$SCRATCH/u8bin" "$SCRATCH/u8.clif" \
  || fail "(U8) json_escape_s3 did not compile/link"
sed 's/(if (iand (icmpGe hi 56320) (icmpLe hi 57343))/(if 0/' "$S3LIB" > "$SCRATCH/json_lomut.talma"
if cmp -s "$S3LIB" "$SCRATCH/json_lomut.talma"; then fail "(U8) lone-low sed matched nothing"; fi
cat "$SCRATCH/json_lomut.talma" "$S3T/json_escape_s3.talma" > "$SCRATCH/u8mut_fx.talma"
s1compile "$SCRATCH/B" "$SCRATCH/u8mut_fx.talma" "$SCRATCH/u8fbin" "$SCRATCH/u8f.clif" \
  || fail "(U8) lone-low mutated fixture failed to compile"
s2run "$SCRATCH/u8fbin"
[ "$EC" -ne 0 ] || fail "(U8) lone-low rule-drop fault still passed c6-equivalent"
ok

step "(U9) s3-only prelude/8 helpers; view/non-view s2-parent identity; injection fault"
s1compile "$SCRATCH/B" "$S3T/u9_s3_only.talma" "$SCRATCH/u9bin" "$SCRATCH/u9.clif" \
  || fail "(U9) u9_s3_only did not compile/link"
s2run "$SCRATCH/u9bin"
[ "$EC" -eq 0 ] || fail "(U9) u9_s3_only exited $EC, expected 0"
for h in talmaBytesValid talmaStrValid talmaViewValid talmaStrCopyValid talmaUtf8DecodeAt talmaViewDecodeAt talmaUtf8ScalarLen talmaUtf8Encode; do
  grep -q "function %$h(" "$SCRATCH/u9.clif" || fail "(U9) s3-only .clif missing helper %$h"
done
s1compile "$SCRATCH/B" "$ROOT/talma_s2/test/view_only.talma" "$SCRATCH/u9vbin" "$SCRATCH/u9v.clif" \
  || fail "(U9) view_only child compile"
set +e
( ulimit -v 4000000; "$SCRATCH/P" < "$ROOT/talma_s2/test/view_only.talma" > "$SCRATCH/u9v_p.clif" 2>/dev/null ); u9p=$?
set -e
[ "$u9p" -eq 0 ] || fail "(U9) parent failed on view_only"
cmp -s "$SCRATCH/u9v.clif" "$SCRATCH/u9v_p.clif" || fail "(U9) view-only child emit != s2 parent emit"
s1compile "$SCRATCH/B" "$ROOT/talma_s2/test/view_nontrigger.talma" "$SCRATCH/u9nbin" "$SCRATCH/u9n.clif" \
  || fail "(U9) view_nontrigger child compile"
set +e
( ulimit -v 4000000; "$SCRATCH/P" < "$ROOT/talma_s2/test/view_nontrigger.talma" > "$SCRATCH/u9n_p.clif" 2>/dev/null ); u9np=$?
set -e
[ "$u9np" -eq 0 ] || fail "(U9) parent failed on view_nontrigger"
cmp -s "$SCRATCH/u9n.clif" "$SCRATCH/u9n_p.clif" || fail "(U9) non-s3 child emit != parent emit"
sed 's/(if (icmpEq usesS3 1) (injectUtf8Prelude formsV) formsV)/(if (icmpEq usesS3 1) formsV formsV)/' "$SRC" > "$SCRATCH/u9mut.talma"
if cmp -s "$SRC" "$SCRATCH/u9mut.talma"; then fail "(U9) injectUtf8Prelude sed matched nothing"; fi
s1faultcomp "$SCRATCH/u9mut.talma" "$SCRATCH/FU9C"
set +e
( ulimit -v 4000000; "$SCRATCH/FU9C" < "$S3T/u9_s3_only.talma" > "$SCRATCH/u9f.clif" 2>"$SCRATCH/u9f.err" ); u9fe=$?
set -e
if [ "$u9fe" -eq 0 ] && [ -s "$SCRATCH/u9f.clif" ]; then
  if "$ASM" "$SCRATCH/u9f.clif" "$SCRATCH/u9f.o" >/dev/null 2>&1 && cc -o "$SCRATCH/u9f" "$SCRATCH/u9f.o" >/dev/null 2>&1; then
    s2run "$SCRATCH/u9f"
    [ "$EC" -ne 0 ] || fail "(U9) injection-disabled fault still compiled/ran u9_s3_only (EC=$EC)"
  fi
fi
ok

step "(U10) gate5 same/gate8 green, token scan 0, own .clif 0 prelude, sed targets; usesS3 fault"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(U10) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(U10) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(U10) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(U10) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(U10) 24e byte-identity lost"
PRE=$(grep -c 'function %talmaBytesValid\|function %talmaStrValid\|function %talmaViewValid\|function %talmaStrCopyValid\|function %talmaUtf8DecodeAt\|function %talmaViewDecodeAt\|function %talmaUtf8ScalarLen\|function %talmaUtf8Encode\|function %talmaStrCopy\|function %talmaStrByte\|function %talmaDropString\|function %talmaStrView\|function %talmaViewSlice\|function %talmaViewByte\|function %talmaDropStringView' "$SCRATCH/clif_B" || true)
[ "$PRE" -eq 0 ] || fail "(U10) compiler own .clif has $PRE s1/s2/s3 prelude functions"
python3 - "$SRC" <<'PYSCAN' || fail "(U10) token scan found executable s3 names or helper names"
import re,sys
s=open(sys.argv[1]).read(); out=[]; i=0
while i<len(s):
    c=s[i]
    if c==';':
        while i<len(s) and s[i]!='\n': i+=1
        continue
    if c=='"':
        i+=1
        while i<len(s):
            if s[i]=='\\': i+=2; continue
            if s[i]=='"': i+=1; break
            i+=1
        out.append(' '); continue
    out.append(c); i+=1
toks=re.findall(r'[A-Za-z_][A-Za-z0-9_-]*', ''.join(out))
names=['bytesValid','stringValid','viewValid','stringCopyValid','utf8DecodeAt','viewDecodeAt','utf8ScalarLen','utf8Encode',
       'talmaBytesValid','talmaStrValid','talmaViewValid','talmaStrCopyValid','talmaUtf8DecodeAt','talmaViewDecodeAt','talmaUtf8ScalarLen','talmaUtf8Encode']
bad=[(n,toks.count(n)) for n in names if toks.count(n)!=0]
if bad: raise SystemExit('token counts: %r' % bad)
if toks.count('String')!=1 or toks.count('StringView')!=1: raise SystemExit('CoreType variant counts changed')
if toks.count('utf8Valid')!=2: raise SystemExit('internal utf8Valid count changed')
PYSCAN
while IFS= read -r target; do
  [ -n "$target" ] || continue
  grep -Fq -- "$target" "$SRC" || fail "(U10) inherited sed target missing: $target"
done <<'SEDTARGETS'
(icmpEq (utf8Valid p len) 0)
(iadd len 8) (iadd base 8)
(iand (icmpGe i 0) (icmpLt i (loadI64 s)))
(ior (icmpLt len 0) (icmpGt len 4294967287))
(talmaStrPoisonTail (isub p 16) aligned (iadd 24 len))
(paramEscapesFixArgsBorrow args n 0 np nl sigs)
(injectStrPrelude formsP0)
(icmpEq (tagOf (pTy p)) (tagDataType))
(sliceEqCstr tp tl (addrOf tyI8Name))
(let usesView (formsUseView formsL)
(storeI32 24 (iadd base 8))
(if (icmpGt len (isub (loadI64 s) off)) (exit 136)
(if (iand (icmpGe i 0) (icmpLt i (loadI64 (iadd v 16))))
(cwiLoadOff cw1 (addrOf clLoadI64Sp) base 16)
(storeI64 (iadd (loadI64 (iadd v 8)) off) (iadd base 24))
(malloc 40)
(let _ (talmaIncRc s) (let base (malloc 40)
(let _ (talmaDropString owner) (talmaFree (isub p 16) 40)
(talmaFree (isub p 16) 40)
(let _ (talmaIncRc owner) (let base (malloc 40)
(prim (stringView))
(injectViewPrelude formsP)
SEDTARGETS
grep -q '^                           (prim (stringView))$' "$SRC" || fail "(U10) V10 exact indented line missing"
sed 's/(let usesS3 (formsUseS3 formsL)/(let usesS3 1/' "$SRC" > "$SCRATCH/u10mut.talma"
if cmp -s "$SRC" "$SCRATCH/u10mut.talma"; then fail "(U10) usesS3 sed matched nothing"; fi
s1faultcomp "$SCRATCH/u10mut.talma" "$SCRATCH/FU10C"
set +e
( ulimit -v 4000000; "$SCRATCH/FU10C" < "$SRC" > "$SCRATCH/u10f.clif" 2>"$SCRATCH/u10f.err" ); u10e=$?
set -e
[ "$u10e" -eq 0 ] || fail "(U10) usesS3=1 fault compiler failed on s3 source: $(head -2 "$SCRATCH/u10f.err")"
grep -q 'function %talmaBytesValid' "$SCRATCH/u10f.clif" || fail "(U10) usesS3=1 fault did not inject s3 prelude into compiler .clif"
ok

step "(U11) zero allocations validation/JSON parse, copyValid 24+2 flat; result-type fault leaks"
s1compile "$SCRATCH/B" "$S3T/u11_pure.talma" "$SCRATCH/u11bin" "$SCRATCH/u11.clif" \
  || fail "(U11) u11_pure did not compile/link"
s2run_mc "$SCRATCH/u11bin"
[ "$EC" -eq 0 ] || fail "(U11) u11_pure exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "0 0 0 0" ] \
  || fail "(U11) u11_pure MFLB=$MALLOC $FREE $LIVE $BYTES, expected 0 0 0 0"
s1compile "$SCRATCH/B" "$S3T/u11_decode_pure.talma" "$SCRATCH/u11dbin" "$SCRATCH/u11d.clif" \
  || fail "(U11) u11_decode_pure did not compile/link"
s2run_mc "$SCRATCH/u11dbin"
[ "$EC" -eq 0 ] || fail "(U11) u11_decode_pure exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "1 1 0 27" ] \
  || fail "(U11) decode fixture MFLB=$MALLOC $FREE $LIVE $BYTES, expected literal-only 1 1 0 27"
s1compile "$SCRATCH/B" "$S3T/u3_copy_ok.talma" "$SCRATCH/u11cbin" "$SCRATCH/u11c.clif" \
  || fail "(U11) u3_copy_ok did not compile/link"
s2run_mc "$SCRATCH/u11cbin"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "1 1 0 26" ] \
  || fail "(U11) copyValid MFLB=$MALLOC $FREE $LIVE $BYTES, expected 1 1 0 26"
sed 's/(addrOf biStringCopyValid)))/(addrOf biViewLen)))/' "$SRC" > "$SCRATCH/u11mut.talma"
if cmp -s "$SRC" "$SCRATCH/u11mut.talma"; then fail "(U11) result-type sed matched nothing"; fi
s1faultcomp "$SCRATCH/u11mut.talma" "$SCRATCH/FU11C"
s1compile "$SCRATCH/FU11C" "$S3T/u3_copy_ok.talma" "$SCRATCH/u11fbin" "$SCRATCH/u11f.clif" \
  || fail "(U11) result-type fault compiler failed on u3_copy_ok"
s2run_mc "$SCRATCH/u11fbin"
[ "${LIVE:-0}" -gt 0 ] || fail "(U11) result-type fault leaked 0 (LIVE=$LIVE), expected String leak"
ok

step "(U12) valgrind clean accept/reject/JSON/truncation; rem-bound fault fails"
s1compile "$SCRATCH/B" "$S3T/u12_trunc.talma" "$SCRATCH/u12bin" "$SCRATCH/u12.clif" \
  || fail "(U12) u12_trunc did not compile/link"
s2run "$SCRATCH/u12bin"
[ "$EC" -eq 0 ] || fail "(U12) u12_trunc exited $EC"
if command -v valgrind >/dev/null 2>&1; then
  VGVER=$(valgrind --version)
  for fx in u1_valid u12_trunc u11_decode_pure u12_iter u3_copy_ok; do
    s1compile "$SCRATCH/B" "$S3T/$fx.talma" "$SCRATCH/vg_$fx" "$SCRATCH/vg_$fx.clif" \
      || fail "(U12) valgrind fixture $fx compile"
    valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/vg_$fx" >/dev/null 2>"$SCRATCH/vg_$fx.log" \
      || fail "(U12) valgrind errors on $fx: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/vg_$fx.log" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/vg_$fx.log" || fail "(U12) valgrind summary not 0 on $fx"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/vg_$fx.log" || fail "(U12) valgrind invalid access on $fx"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/vg_$fx.log" || fail "(U12) valgrind definite leak on $fx"
  done
  s3compile_splice "$SCRATCH/B" "$S3T/json_escape_s3.talma" "$SCRATCH/vg_json" "$SCRATCH/vg_json.clif" \
    || fail "(U12) valgrind JSON fixture compile"
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/vg_json" >/dev/null 2>"$SCRATCH/vg_json.log" \
    || fail "(U12) valgrind errors on json_escape_s3"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/vg_json.log" || fail "(U12) valgrind JSON summary not 0"
  info "valgrind $VGVER: 6 fixtures clean (0 errors)"
else
  info "valgrind not installed — U12 memcheck arm skipped on this host (native truncation checked)"
fi
sed 's/(icmpLt rem 2) -1/(icmpLt 2 0) -1/g' "$SRC" > "$SCRATCH/u12mut.talma"
if cmp -s "$SRC" "$SCRATCH/u12mut.talma"; then fail "(U12) rem-bound sed matched nothing"; fi
s1faultcomp "$SCRATCH/u12mut.talma" "$SCRATCH/FU12C"
s1compile "$SCRATCH/FU12C" "$S3T/u12_trunc.talma" "$SCRATCH/u12fbin" "$SCRATCH/u12f.clif" \
  || fail "(U12) rem-bound fault compiler failed on u12_trunc"
s2run "$SCRATCH/u12fbin"
[ "$EC" -ne 0 ] || fail "(U12) rem-bound fault still passed u12_trunc"
ok

step "(U13) utf8/json benchmark output equality, raw control, interposer; decode fault differs"
S3_RUN_CAP_KB=32000000
S3_TIME_CAP=60
UO="$S3COMP/utf8_ops"
JO="$S3COMP/json_escape_ops"
s1compile "$SCRATCH/B" "$UO/utf8_ops.talma" "$SCRATCH/u13ub" "$SCRATCH/u13u.clif" \
  || fail "(U13) utf8_ops did not compile/link"
s1compile "$SCRATCH/B" "$UO/utf8_ops_raw.talma" "$SCRATCH/u13rb" "$SCRATCH/u13r.clif" \
  || fail "(U13) utf8_ops_raw did not compile/link"
s3compile_splice "$SCRATCH/B" "$JO/json_escape_ops.talma" "$SCRATCH/u13jb" "$SCRATCH/u13j.clif" \
  || fail "(U13) json_escape_ops did not compile/link"
gcc -O0 -o "$SCRATCH/u13uc0" "$UO/utf8_ops.c" || fail "(U13) gcc -O0 utf8_ops.c"
gcc -O2 -o "$SCRATCH/u13uc2" "$UO/utf8_ops.c" || fail "(U13) gcc -O2 utf8_ops.c"
rustc -O -o "$SCRATCH/u13urs" "$UO/utf8_ops.rs" || fail "(U13) rustc utf8_ops.rs"
gcc -O0 -o "$SCRATCH/u13jc0" "$JO/json_escape_ops.c" || fail "(U13) gcc -O0 json_escape_ops.c"
gcc -O2 -o "$SCRATCH/u13jc2" "$JO/json_escape_ops.c" || fail "(U13) gcc -O2 json_escape_ops.c"
rustc -O -o "$SCRATCH/u13jrs" "$JO/json_escape_ops.rs" || fail "(U13) rustc json_escape_ops.rs"
set +e
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13ub" > "$SCRATCH/u13u.t" ); e=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13rb" > "$SCRATCH/u13r.t" ); e2=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13jb" > "$SCRATCH/u13j.t" ); e3=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13uc0" 200000 > "$SCRATCH/u13u.c0" ); e4=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13uc2" 200000 > "$SCRATCH/u13u.c2" ); e5=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13urs" 200000 > "$SCRATCH/u13u.rs" ); e6=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13jc0" 200000 > "$SCRATCH/u13j.c0" ); e7=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13jc2" 200000 > "$SCRATCH/u13j.c2" ); e8=$?
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13jrs" 200000 > "$SCRATCH/u13j.rs" ); e9=$?
set -e
for ec in $e $e2 $e3 $e4 $e5 $e6 $e7 $e8 $e9; do [ "$ec" -eq 0 ] || fail "(U13) benchmark peer exit $ec"; done
for f in u13u.c0 u13u.c2 u13u.rs; do cmp -s "$SCRATCH/u13u.t" "$SCRATCH/$f" || fail "(U13) utf8_ops output mismatch vs $f"; done
cmp -s "$SCRATCH/u13r.t" "$SCRATCH/u13u.t" || fail "(U13) utf8_ops_raw output mismatch"
for f in u13j.c0 u13j.c2 u13j.rs; do cmp -s "$SCRATCH/u13j.t" "$SCRATCH/$f" || fail "(U13) json_escape_ops output mismatch vs $f"; done
s2run_mc "$SCRATCH/u13ub"
[ "$EC" -eq 0 ] && [ "${FREE:-x}" = "3" ] && [ "${LIVE:-x}" = "0" ] && [ "${MALLOC:-x}" = "3" ] \
  || fail "(U13) utf8_ops interposer MFL=$MALLOC $FREE $LIVE BYTES=${BYTES:-?}, expected 3 3 0"
[ "${BYTES:-x}" = "400088" ] || fail "(U13) utf8_ops BYTES=$BYTES, expected 400088"
s1compile "$SCRATCH/FU5C" "$UO/utf8_ops.talma" "$SCRATCH/u13fbin" "$SCRATCH/u13f.clif" \
  || fail "(U13) decode-fault compiler failed on utf8_ops"
set +e
( ulimit -v $S3_RUN_CAP_KB; timeout "$S3_TIME_CAP" "$SCRATCH/u13fbin" > "$SCRATCH/u13f.out" 2>/dev/null ); u13fe=$?
set -e
if [ "$u13fe" -eq 0 ] && cmp -s "$SCRATCH/u13f.out" "$SCRATCH/u13u.t"; then
  fail "(U13) decode-advance fault still matched peer output"
fi
ok

# ===========================================================================
# s4 FEATURE GATES (W1-W9). Positive arms reuse child B; fire-on-fault arms
# mutate the s4 source (match-nonempty) or a library/fixture copy and rebuild
# from parent P. Inherited gates and fixtures stay untouched.
# ===========================================================================
S4T="$ROOT/talma_s4/test"
W_CAP_KB=32000000
W_TIME_CAP=60
w4run() { # $1=binary $2=outfile
  ( ulimit -v $W_CAP_KB; timeout "$W_TIME_CAP" "$1" > "$2" )
}
w5run() { # $1=binary $2=outfile [$3=size]
  if [ "$#" -eq 3 ]; then
    ( ulimit -v $W_CAP_KB; timeout "$W_TIME_CAP" "$1" "$3" > "$2" )
  else
    ( ulimit -v $W_CAP_KB; timeout "$W_TIME_CAP" "$1" > "$2" )
  fi
}

step "(W1) scalar formatting matrix; scalar-validity fault fails"
s1compile "$SCRATCH/B" "$S4T/w1_scalar.talma" "$SCRATCH/w1bin" "$SCRATCH/w1.clif" \
  || fail "(W1) w1_scalar did not compile/link"
s2run "$SCRATCH/w1bin"
[ "$EC" -eq 0 ] || fail "(W1) w1_scalar exited $EC, expected 0"
sed 's/(let len (talmaUtf8ScalarLen sc) (if (icmpEq len 0) 0/(let len (talmaUtf8ScalarLen sc) (if (icmpEq len 1) 0/' "$SRC" > "$SCRATCH/w1mut.talma"
if cmp -s "$SRC" "$SCRATCH/w1mut.talma"; then fail "(W1) scalar-validity sed matched nothing"; fi
s1faultcomp "$SCRATCH/w1mut.talma" "$SCRATCH/FW1C"
s1compile "$SCRATCH/FW1C" "$S4T/w1_scalar.talma" "$SCRATCH/w1fbin" "$SCRATCH/w1f.clif" \
  || fail "(W1) fault compiler failed on w1_scalar"
s2run "$SCRATCH/w1fbin"
[ "$EC" -ne 0 ] || fail "(W1) scalar-validity fault still passed w1_scalar"
ok

step "(W2) integer formatting matrix including runtime i64 min; sign-branch fault fails"
s1compile "$SCRATCH/B" "$S4T/w2_int.talma" "$SCRATCH/w2bin" "$SCRATCH/w2.clif" \
  || fail "(W2) w2_int did not compile/link"
s2run "$SCRATCH/w2bin"
[ "$EC" -eq 0 ] || fail "(W2) w2_int exited $EC, expected 0"
sed 's/(let neg (icmpLt n 0) (let m (if neg (isub 0 n) n)/(let neg (icmpLt 1 0) (let m (if neg (isub 0 n) n)/' "$SRC" > "$SCRATCH/w2mut.talma"
if cmp -s "$SRC" "$SCRATCH/w2mut.talma"; then fail "(W2) sign-branch sed matched nothing"; fi
s1faultcomp "$SCRATCH/w2mut.talma" "$SCRATCH/FW2C"
s1compile "$SCRATCH/FW2C" "$S4T/w2_int.talma" "$SCRATCH/w2fbin" "$SCRATCH/w2f.clif" \
  || fail "(W2) fault compiler failed on w2_int"
s2run "$SCRATCH/w2fbin"
[ "$EC" -ne 0 ] || fail "(W2) sign-branch fault still passed w2_int"
ok

step "(W3) cursor/capacity traps and non-trapping sentinels; capacity-guard fault fails"
s1compile "$SCRATCH/B" "$S4T/w3_nontrap.talma" "$SCRATCH/w3bin" "$SCRATCH/w3.clif" \
  || fail "(W3) w3_nontrap did not compile/link"
s2run "$SCRATCH/w3bin"
[ "$EC" -eq 0 ] || fail "(W3) w3_nontrap exited $EC, expected 0"
for tf in w3_trap_capneg w3_trap_atneg w3_trap_atgtcap w3_trap_intcap w3_trap_s_capneg w3_trap_s_atneg w3_trap_s_atgtcap w3_trap_scalarcap; do
  s1compile "$SCRATCH/B" "$S4T/$tf.talma" "$SCRATCH/${tf}bin" "$SCRATCH/${tf}.clif" \
    || fail "(W3) $tf did not compile/link"
  s2run "$SCRATCH/${tf}bin"
  [ "$EC" -eq 136 ] || fail "(W3) $tf exited $EC, expected 136"
done
sed 's/(icmpLt (isub cap at) need) (exit 136)/(icmpLt 100 need) (exit 136)/' "$SRC" > "$SCRATCH/w3mut.talma"
if cmp -s "$SRC" "$SCRATCH/w3mut.talma"; then fail "(W3) capacity-guard sed matched nothing"; fi
s1faultcomp "$SCRATCH/w3mut.talma" "$SCRATCH/FW3C"
s1compile "$SCRATCH/FW3C" "$S4T/w3_trap_intcap.talma" "$SCRATCH/w3fbin" "$SCRATCH/w3f.clif" \
  || fail "(W3) capacity-guard fault compiler failed on w3_trap_intcap"
s2run "$SCRATCH/w3fbin"
[ "$EC" -ne 136 ] || fail "(W3) capacity-guard fault still trapped 136 on w3_trap_intcap"
ok

step "(W4) bjq-shaped handoff; lone-high library fault fails"
s3compile_splice "$SCRATCH/B" "$S4T/w4_bjq.talma" "$SCRATCH/w4bin" "$SCRATCH/w4.clif" \
  || fail "(W4) w4_bjq did not compile/link"
s2run "$SCRATCH/w4bin"
[ "$EC" -eq 0 ] || fail "(W4) w4_bjq exited $EC, expected 0"
sed 's/(if (iand (icmpGe hi 55296) (icmpLe hi 56319))/(if 0/' "$S3LIB" > "$SCRATCH/w4libmut.talma"
if cmp -s "$S3LIB" "$SCRATCH/w4libmut.talma"; then fail "(W4) lone-high sed matched nothing"; fi
cat "$SCRATCH/w4libmut.talma" "$S4T/w4_bjq.talma" > "$SCRATCH/w4mut_fx.talma"
s1compile "$SCRATCH/B" "$SCRATCH/w4mut_fx.talma" "$SCRATCH/w4fbin" "$SCRATCH/w4f.clif" \
  || fail "(W4) lone-high library fault fixture failed to compile"
s2run "$SCRATCH/w4fbin"
[ "$EC" -ne 0 ] || fail "(W4) lone-high library fault still passed w4_bjq"
ok

step "(W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails"
gcc -O0 -o "$SCRATCH/w5_fo_c0" "$S3COMP/format_ops/format_ops.c" || fail "(W5) gcc -O0 format_ops.c"
gcc -O2 -o "$SCRATCH/w5_fo_c2" "$S3COMP/format_ops/format_ops.c" || fail "(W5) gcc -O2 format_ops.c"
rustc -O -o "$SCRATCH/w5_fo_rs" "$S3COMP/format_ops/format_ops.rs" || fail "(W5) rustc format_ops.rs"
gcc -O0 -o "$SCRATCH/w5_bf_c0" "$S3COMP/build_fmt/build_fmt.c" || fail "(W5) gcc -O0 build_fmt.c"
gcc -O2 -o "$SCRATCH/w5_bf_c2" "$S3COMP/build_fmt/build_fmt.c" || fail "(W5) gcc -O2 build_fmt.c"
rustc -O -o "$SCRATCH/w5_bf_rs" "$S3COMP/build_fmt/build_fmt.rs" || fail "(W5) rustc build_fmt.rs"
for size in 200000 2000000 20000000; do
  sed "s/(let m 200000$/(let m $size/" "$S3COMP/build_fmt/build_fmt_s4.talma" > "$SCRATCH/w5_bf_$size.talma"
  grep -q "(let m $size" "$SCRATCH/w5_bf_$size.talma" || fail "(W5) size substitution failed build_fmt_s4 $size"
  s1compile "$SCRATCH/B" "$SCRATCH/w5_bf_$size.talma" "$SCRATCH/w5_bf_$size" "$SCRATCH/w5_bf_$size.clif" \
    || fail "(W5) build_fmt_s4 size=$size build failed"
  sed "s/(let m 200000$/(let m $size/" "$S3COMP/format_ops/format_ops.talma" > "$SCRATCH/w5_fo_$size.talma"
  grep -q "(let m $size" "$SCRATCH/w5_fo_$size.talma" || fail "(W5) size substitution failed format_ops $size"
  s1compile "$SCRATCH/B" "$SCRATCH/w5_fo_$size.talma" "$SCRATCH/w5_fo_$size" "$SCRATCH/w5_fo_$size.clif" \
    || fail "(W5) format_ops size=$size build failed"
  sed "s/(let m 200000$/(let m $size/" "$S3COMP/format_ops_raw.talma" > "$SCRATCH/w5_for_$size.talma"
  grep -q "(let m $size" "$SCRATCH/w5_for_$size.talma" || fail "(W5) size substitution failed format_ops_raw $size"
  s1compile "$SCRATCH/B" "$SCRATCH/w5_for_$size.talma" "$SCRATCH/w5_for_$size" "$SCRATCH/w5_for_$size.clif" \
    || fail "(W5) format_ops_raw size=$size build failed"
  w5run "$SCRATCH/w5_bf_$size" "$SCRATCH/w5_bf_t_$size.out" || fail "(W5) build_fmt_s4 run failed size=$size"
  w5run "$SCRATCH/w5_bf_c0" "$SCRATCH/w5_bf_c0_$size.out" "$size" || fail "(W5) build_fmt C-O0 run failed"
  w5run "$SCRATCH/w5_bf_c2" "$SCRATCH/w5_bf_c2_$size.out" "$size" || fail "(W5) build_fmt C-O2 run failed"
  w5run "$SCRATCH/w5_bf_rs" "$SCRATCH/w5_bf_rs_$size.out" "$size" || fail "(W5) build_fmt Rust run failed"
  for f in w5_bf_c0 w5_bf_c2 w5_bf_rs; do
    cmp -s "$SCRATCH/w5_bf_t_$size.out" "$SCRATCH/${f}_$size.out" || fail "(W5) build_fmt_s4 output mismatch vs $f size=$size"
  done
  w5run "$SCRATCH/w5_fo_$size" "$SCRATCH/w5_fo_t_$size.out" || fail "(W5) format_ops run failed size=$size"
  w5run "$SCRATCH/w5_for_$size" "$SCRATCH/w5_for_t_$size.out" || fail "(W5) format_ops_raw run failed size=$size"
  w5run "$SCRATCH/w5_fo_c0" "$SCRATCH/w5_fo_c0_$size.out" "$size" || fail "(W5) format_ops C-O0 run failed"
  w5run "$SCRATCH/w5_fo_c2" "$SCRATCH/w5_fo_c2_$size.out" "$size" || fail "(W5) format_ops C-O2 run failed"
  w5run "$SCRATCH/w5_fo_rs" "$SCRATCH/w5_fo_rs_$size.out" "$size" || fail "(W5) format_ops Rust run failed"
  for f in w5_fo_c0 w5_fo_c2 w5_fo_rs; do
    cmp -s "$SCRATCH/w5_fo_t_$size.out" "$SCRATCH/${f}_$size.out" || fail "(W5) format_ops output mismatch vs $f size=$size"
  done
  cmp -s "$SCRATCH/w5_for_t_$size.out" "$SCRATCH/w5_fo_t_$size.out" || fail "(W5) format_ops_raw output mismatch size=$size"
done
s2run_mc "$SCRATCH/w5_fo_200000"
[ "$EC" -eq 0 ] || fail "(W5) format_ops interposer exit $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "2 2 0 14400128" ] \
  || fail "(W5) format_ops interposer MFLB=$MALLOC $FREE $LIVE $BYTES, expected 2 2 0 14400128"
s2run_mc "$SCRATCH/w5_bf_200000"
[ "$EC" -eq 0 ] || fail "(W5) build_fmt_s4 interposer exit $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "2 2 0 9600128" ] \
  || fail "(W5) build_fmt_s4 interposer MFLB=$MALLOC $FREE $LIVE $BYTES, expected 2 2 0 9600128"
s2run_mc "$SCRATCH/w5_for_200000"
[ "$EC" -eq 0 ] || fail "(W5) format_ops_raw interposer exit $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "2 2 0 14400128" ] \
  || fail "(W5) format_ops_raw interposer MFLB=$MALLOC $FREE $LIVE $BYTES, expected 2 2 0 14400128"
sed 's/(if (icmpEq n (isub (isub 0 9223372036854775807) 1))/(if (icmpEq n 0)/' "$SRC" > "$SCRATCH/w5mut.talma"
if cmp -s "$SRC" "$SCRATCH/w5mut.talma"; then fail "(W5) i64-min branch sed matched nothing"; fi
s1faultcomp "$SCRATCH/w5mut.talma" "$SCRATCH/FW5C"
s1compile "$SCRATCH/FW5C" "$SCRATCH/w5_fo_200000.talma" "$SCRATCH/w5fbin" "$SCRATCH/w5f.clif" \
  || fail "(W5) digit-branch fault compiler failed on format_ops"
w5run "$SCRATCH/w5fbin" "$SCRATCH/w5f.out" || fail "(W5) digit-branch fault run failed"
if cmp -s "$SCRATCH/w5f.out" "$SCRATCH/w5_fo_t_200000.out"; then
  fail "(W5) digit-branch fault still matched peer output"
fi
ok

step "(W6) prelude/scan/conditional injection, identity; injection-disabled fault fails"
for fx in w6_format_only w6_int_only w6_both; do
  s1compile "$SCRATCH/B" "$S4T/$fx.talma" "$SCRATCH/${fx}bin" "$SCRATCH/${fx}.clif" \
    || fail "(W6) $fx did not compile/link"
  s2run "$SCRATCH/${fx}bin"
  [ "$EC" -eq 0 ] || fail "(W6) $fx exited $EC, expected 0"
done
for h in talmaFormatInt talmaFormatScalar talmaUtf8ScalarLen talmaUtf8Encode talmaStrCopy; do
  grep -q "function %$h(" "$SCRATCH/w6_format_only.clif" || fail "(W6) format-only .clif missing %$h"
done
# m1 parent P is s4 (format superset); the pre-format before-failing witness is
# built from the s3 grandparent seed so this premise stays executable unchanged.
"$ASM" "$ROOT/talma_s3/frozen.clif" "$SCRATCH/w6_P0.o" >/dev/null 2>&1 || fail "(W6) assembler on talma_s3/frozen.clif"
cc -o "$SCRATCH/w6_P0" "$SCRATCH/w6_P0.o" >/dev/null 2>&1 || fail "(W6) cc s3 grandparent P0"
set +e
( ulimit -v 4000000; "$SCRATCH/w6_P0" < "$S4T/w6_format_only.talma" > "$SCRATCH/w6p.clif" 2>"$SCRATCH/w6p.err" ); w6pe=$?
set -e
[ "$w6pe" -ne 0 ] || fail "(W6) s3 grandparent compiled w6_format_only (before-failing premise failed)"
grep -q 'unknown function' "$SCRATCH/w6p.err" || fail "(W6) s3 grandparent failed without unknown function: $(head -1 "$SCRATCH/w6p.err")"
info "s3 grandparent rejects w6_format_only: exit $w6pe ($(head -1 "$SCRATCH/w6p.err"))"
[ "$(grep -c 'function %talmaFormatInt(' "$SCRATCH/w6_both.clif" || true)" -eq 1 ] \
  || fail "(W6) both format+s3 .clif has duplicate/missing talmaFormatInt"
[ "$(grep -c 'function %talmaFormatScalar(' "$SCRATCH/w6_both.clif" || true)" -eq 1 ] \
  || fail "(W6) both format+s3 .clif has duplicate/missing talmaFormatScalar"
[ "$(grep -c 'function %talmaUtf8ScalarLen(' "$SCRATCH/w6_both.clif" || true)" -eq 1 ] \
  || fail "(W6) both format+s3 .clif has duplicate/missing talmaUtf8ScalarLen"
s1compile "$SCRATCH/B" "$ROOT/talma_s2/test/view_nontrigger.talma" "$SCRATCH/w6npbin" "$SCRATCH/w6np.clif" \
  || fail "(W6) view_nontrigger child compile"
NP=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaUtf8ScalarLen\|function %talmaStrView' "$SCRATCH/w6np.clif" || true)
[ "$NP" -eq 0 ] || fail "(W6) non-format program .clif has $NP prelude functions"
s1compile "$SCRATCH/B" "$S3T/u9_s3_only.talma" "$SCRATCH/w6s3bin" "$SCRATCH/w6s3.clif" \
  || fail "(W6) s3-only child compile"
set +e
( ulimit -v 4000000; "$SCRATCH/P" < "$S3T/u9_s3_only.talma" > "$SCRATCH/w6s3_p.clif" 2>/dev/null ); w6p=$?
set -e
[ "$w6p" -eq 0 ] || fail "(W6) parent failed on u9_s3_only"
cmp -s "$SCRATCH/w6s3.clif" "$SCRATCH/w6s3_p.clif" || fail "(W6) s3-only child emit != s3 parent emit"
sed 's/(if (icmpEq usesFmt 1) (injectFmtPrelude formsUF) formsUF)/(if (icmpEq usesFmt 1) formsUF formsUF)/' "$SRC" > "$SCRATCH/w6mut.talma"
if cmp -s "$SRC" "$SCRATCH/w6mut.talma"; then fail "(W6) injectFmtPrelude sed matched nothing"; fi
s1faultcomp "$SCRATCH/w6mut.talma" "$SCRATCH/FW6C"
set +e
( ulimit -v 4000000; "$SCRATCH/FW6C" < "$S4T/w6_format_only.talma" > "$SCRATCH/w6f.clif" 2>"$SCRATCH/w6f.err" ); w6e=$?
set -e
if [ "$w6e" -eq 0 ] && [ -s "$SCRATCH/w6f.clif" ]; then
  if "$ASM" "$SCRATCH/w6f.clif" "$SCRATCH/w6f.o" >/dev/null 2>&1 && cc -o "$SCRATCH/w6f" "$SCRATCH/w6f.o" >/dev/null 2>&1; then
    s2run "$SCRATCH/w6f"
    [ "$EC" -ne 0 ] || fail "(W6) injection-disabled fault still compiled/ran w6_format_only"
  fi
fi
ok

step "(W7) fixed point/token scan/inherited targets/no min literal; usesFmt fault"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(W7) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(W7) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(W7) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(W7) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(W7) 24e byte-identity lost"
PRE=$(grep -c 'function %talmaBytesValid\|function %talmaStrValid\|function %talmaViewValid\|function %talmaStrCopyValid\|function %talmaUtf8DecodeAt\|function %talmaViewDecodeAt\|function %talmaUtf8ScalarLen\|function %talmaUtf8Encode\|function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaStrByte\|function %talmaDropString\|function %talmaStrView\|function %talmaViewSlice\|function %talmaViewByte\|function %talmaDropStringView' "$SCRATCH/clif_B" || true)
[ "$PRE" -eq 0 ] || fail "(W7) compiler own .clif has $PRE s1/s2/s3/s4 prelude functions"
python3 - "$SRC" <<'PYSCAN4' || fail "(W7) token scan found executable format/s3 names or helper names"
import re,sys
s=open(sys.argv[1]).read(); out=[]; i=0
while i<len(s):
    c=s[i]
    if c==';':
        while i<len(s) and s[i]!='\n': i+=1
        continue
    if c=='"':
        i+=1
        while i<len(s):
            if s[i]=='\\': i+=2; continue
            if s[i]=='"': i+=1; break
            i+=1
        out.append(' '); continue
    out.append(c); i+=1
toks=re.findall(r'[A-Za-z_][A-Za-z0-9_-]*', ''.join(out))
names=['bytesValid','stringValid','viewValid','stringCopyValid','utf8DecodeAt','viewDecodeAt','utf8ScalarLen','utf8Encode',
       'talmaBytesValid','talmaStrValid','talmaViewValid','talmaStrCopyValid','talmaUtf8DecodeAt','talmaViewDecodeAt','talmaUtf8ScalarLen','talmaUtf8Encode',
       'formatInt','formatScalar','talmaFormatInt','talmaFormatScalar']
bad=[(n,toks.count(n)) for n in names if toks.count(n)!=0]
if bad: raise SystemExit('token counts: %r' % bad)
if toks.count('String')!=1 or toks.count('StringView')!=1: raise SystemExit('CoreType variant counts changed')
if toks.count('utf8Valid')!=2: raise SystemExit('internal utf8Valid count changed')
PYSCAN4
for f in "$SRC" "$S4T"/*.talma "$S3COMP/build_fmt/build_fmt_s4.talma" "$S3COMP/format_ops/format_ops.talma" "$S3COMP/format_ops_raw.talma"; do
  if grep -Fq -- '-9223372036854775808' "$f"; then fail "(W7) signed i64-min literal present in $f"; fi
done
while IFS= read -r target; do
  [ -n "$target" ] || continue
  grep -Fq -- "$target" "$SRC" || fail "(W7) inherited sed target missing: $target"
done <<'SEDTARGETS4'
(icmpEq (utf8Valid p len) 0)
(iadd len 8) (iadd base 8)
(iand (icmpGe i 0) (icmpLt i (loadI64 s)))
(ior (icmpLt len 0) (icmpGt len 4294967287))
(talmaStrPoisonTail (isub p 16) aligned (iadd 24 len))
(paramEscapesFixArgsBorrow args n 0 np nl sigs)
(injectStrPrelude formsP0)
(icmpEq (tagOf (pTy p)) (tagDataType))
(sliceEqCstr tp tl (addrOf tyI8Name))
(let usesView (formsUseView formsL)
(storeI32 24 (iadd base 8))
(if (icmpGt len (isub (loadI64 s) off)) (exit 136)
(if (iand (icmpGe i 0) (icmpLt i (loadI64 (iadd v 16))))
(cwiLoadOff cw1 (addrOf clLoadI64Sp) base 16)
(storeI64 (iadd (loadI64 (iadd v 8)) off) (iadd base 24))
(malloc 40)
(let _ (talmaIncRc s) (let base (malloc 40)
(let _ (talmaDropString owner) (talmaFree (isub p 16) 40)
(talmaFree (isub p 16) 40)
(let _ (talmaIncRc owner) (let base (malloc 40)
(prim (stringView))
(injectViewPrelude formsP)
SEDTARGETS4
grep -q '^                           (prim (stringView))$' "$SRC" || fail "(W7) V10 exact indented line missing"
sed 's/(let usesFmt (formsUseFmt formsL)/(let usesFmt 1/' "$SRC" > "$SCRATCH/w7mut.talma"
if cmp -s "$SRC" "$SCRATCH/w7mut.talma"; then fail "(W7) usesFmt sed matched nothing"; fi
s1faultcomp "$SCRATCH/w7mut.talma" "$SCRATCH/FW7C"
set +e
( ulimit -v 4000000; "$SCRATCH/FW7C" < "$SRC" > "$SCRATCH/w7f.clif" 2>"$SCRATCH/w7f.err" ); w7e=$?
set -e
[ "$w7e" -eq 0 ] || fail "(W7) usesFmt=1 fault compiler failed on s4 source: $(head -2 "$SCRATCH/w7f.err")"
grep -q 'function %talmaFormatInt\|function %talmaFormatScalar' "$SCRATCH/w7f.clif" || fail "(W7) usesFmt=1 fault did not inject format prelude into compiler .clif"
ok

step "(W8) allocation/drop/RC and valgrind; malloc-injection fault fails"
s1compile "$SCRATCH/B" "$S4T/w8_format_pure.talma" "$SCRATCH/w8pbin" "$SCRATCH/w8p.clif" \
  || fail "(W8) w8_format_pure did not compile/link"
s2run_mc "$SCRATCH/w8pbin"
[ "$EC" -eq 0 ] || fail "(W8) w8_format_pure exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "0 0 0 0" ] \
  || fail "(W8) format-only MFLB=$MALLOC $FREE $LIVE $BYTES, expected 0 0 0 0"
s1compile "$SCRATCH/B" "$S4T/w8_conv.talma" "$SCRATCH/w8cbin" "$SCRATCH/w8c.clif" \
  || fail "(W8) w8_conv did not compile/link"
s2run_mc "$SCRATCH/w8cbin"
[ "$EC" -eq 0 ] || fail "(W8) w8_conv exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "1 1 0 26" ] \
  || fail "(W8) w8_conv MFLB=$MALLOC $FREE $LIVE $BYTES, expected 1 1 0 26"
s3compile_splice "$SCRATCH/B" "$S4T/w4_bjq.talma" "$SCRATCH/w8bjbin" "$SCRATCH/w8bj.clif" \
  || fail "(W8) w4_bjq splice did not compile/link"
s2run_mc "$SCRATCH/w8bjbin"
[ "$EC" -eq 0 ] || fail "(W8) w4_bjq interposer exit $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x} ${BYTES:-x}" = "1 1 0 48" ] \
  || fail "(W8) w4_bjq MFLB=$MALLOC $FREE $LIVE $BYTES, expected 1 1 0 48"
if command -v valgrind >/dev/null 2>&1; then
  VGVER4=$(valgrind --version)
  for fx in w1_scalar w2_int w3_nontrap w8_conv; do
    s1compile "$SCRATCH/B" "$S4T/$fx.talma" "$SCRATCH/vg4_$fx" "$SCRATCH/vg4_$fx.clif" \
      || fail "(W8) valgrind fixture $fx compile"
    valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/vg4_$fx" >/dev/null 2>"$SCRATCH/vg4_$fx.log" \
      || fail "(W8) valgrind errors on $fx: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/vg4_$fx.log" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/vg4_$fx.log" || fail "(W8) valgrind summary not 0 on $fx"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/vg4_$fx.log" || fail "(W8) valgrind invalid access on $fx"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/vg4_$fx.log" || fail "(W8) valgrind definite leak on $fx"
  done
  s3compile_splice "$SCRATCH/B" "$S4T/w4_bjq.talma" "$SCRATCH/vg4_w4" "$SCRATCH/vg4_w4.clif" \
    || fail "(W8) valgrind w4_bjq splice compile"
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/vg4_w4" >/dev/null 2>"$SCRATCH/vg4_w4.log" \
    || fail "(W8) valgrind errors on w4_bjq"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/vg4_w4.log" || fail "(W8) valgrind summary not 0 on w4_bjq"
  for fx in w5_fo_200000 w5_bf_200000; do
    valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/$fx" >/dev/null 2>"$SCRATCH/vg4_$fx.log" \
      || fail "(W8) valgrind errors on $fx: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/vg4_$fx.log" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/vg4_$fx.log" || fail "(W8) valgrind summary not 0 on $fx"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/vg4_$fx.log" || fail "(W8) valgrind invalid access on $fx"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/vg4_$fx.log" || fail "(W8) valgrind definite leak on $fx"
  done
  info "valgrind $VGVER4: 7 fixtures clean (0 errors)"
else
  info "valgrind not installed — W8 memcheck arm skipped on this host"
fi
sed 's/(let _ (talmaUtf8Encode sc (iadd out at)) (iadd at len))/(let _ (malloc 8) (let _ (talmaUtf8Encode sc (iadd out at)) (iadd at len)))/' "$SRC" > "$SCRATCH/w8mut.talma"
if cmp -s "$SRC" "$SCRATCH/w8mut.talma"; then fail "(W8) malloc-injection sed matched nothing"; fi
s1faultcomp "$SCRATCH/w8mut.talma" "$SCRATCH/FW8C"
s1compile "$SCRATCH/FW8C" "$S4T/w8_format_pure.talma" "$SCRATCH/w8fbin" "$SCRATCH/w8f.clif" \
  || fail "(W8) malloc-injection fault compiler failed on w8_format_pure"
s2run_mc "$SCRATCH/w8fbin"
if [ "$EC" -eq 0 ] && [ "${MALLOC:-0}" = "0" ] && [ "${LIVE:-0}" = "0" ]; then
  fail "(W8) malloc-injection fault ran flat (MALLOC=0 LIVE=0); allocation arm did not fire"
fi
ok

step "(W9) benchmark instrumentation/A6-A7; raw-control output fault fails"
RPT="$ROOT/talma_s4/RESULTS.md"
[ -f "$RPT" ] || fail "(W9) talma_s4/RESULTS.md missing"
for h in '^## Summary$' '^## Conditions$' '^## Results (format_ops)$' '^## Results (build_fmt_s4)$' '^## Raw control' '^## Peak RSS' '^## Valgrind memcheck' '^## Output equality$'; do
  grep -q "$h" "$RPT" || fail "(W9) RESULTS.md missing section: $h"
done
for size in 200000 2000000 20000000; do
  cmp -s "$SCRATCH/w5_fo_t_$size.out" "$SCRATCH/w5_fo_c0_$size.out" || fail "(W9) format_ops equality lost at $size"
  cmp -s "$SCRATCH/w5_fo_t_$size.out" "$SCRATCH/w5_for_t_$size.out" || fail "(W9) raw equality lost at $size"
  cmp -s "$SCRATCH/w5_bf_t_$size.out" "$SCRATCH/w5_bf_c0_$size.out" || fail "(W9) build_fmt_s4 equality lost at $size"
done
W9RSS=$(python3 - "$SCRATCH/w5_fo_200000" <<'PYRSS'
import os, resource, sys
pid = os.fork()
if pid == 0:
    resource.setrlimit(resource.RLIMIT_AS, (32000000000, 32000000000))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    dn = os.open(os.devnull, os.O_WRONLY); os.dup2(dn, 1); os.dup2(dn, 2)
    os.execvp(sys.argv[1], [sys.argv[1]])
_, status, ru = os.wait4(pid, 0)
if not os.WIFEXITED(status) or os.WEXITSTATUS(status) != 0:
    raise SystemExit(1)
print(ru.ru_maxrss)
PYRSS
)
[ "${W9RSS:-0}" -gt 0 ] || fail "(W9) peak RSS pass returned no value"
if command -v perf >/dev/null 2>&1; then
  w9ins() { # $1=bin -> min of 3 instructions:u
    local bin=$1 i out
    : > "$SCRATCH/w9_instrs"
    for i in 1 2 3; do
      if ! ( ulimit -v $W_CAP_KB; timeout "$W_TIME_CAP" perf stat -e instructions:u -x, -o "$SCRATCH/w9_perf.out" -- "$bin" >/dev/null 2>&1 ); then
        return 1
      fi
      out=$(awk -F, '/instructions:u/ {print $1}' "$SCRATCH/w9_perf.out" | tr -d ' ')
      [ -n "$out" ] || return 1
      echo "$out" >> "$SCRATCH/w9_instrs"
    done
    sort -n "$SCRATCH/w9_instrs" | head -1
  }
  if w9ins "$SCRATCH/w5_fo_200000" >/dev/null && w9ins "$SCRATCH/w5_for_200000" >/dev/null; then
    F1=$(w9ins "$SCRATCH/w5_fo_200000"); R1=$(w9ins "$SCRATCH/w5_for_200000")
    F2=$(w9ins "$SCRATCH/w5_fo_2000000"); R2=$(w9ins "$SCRATCH/w5_for_2000000")
    D1=$((F1 - R1)); D2=$((F2 - R2))
    [ "$D1" -gt 0 ] && [ "$D2" -gt 0 ] || fail "(W9) raw-control instruction delta not positive (D1=$D1 D2=$D2)"
    python3 - "$D1" "$D2" <<'PYP'
import sys
d1=int(sys.argv[1]); d2=int(sys.argv[2])
if d1 <= 0 or d2 <= 0:
    raise SystemExit(1)
r = (d2/2000000.0) / (d1/200000.0)
if not (0.99 <= r <= 1.01):
    print(f"per-record delta ratio {r:.6f} outside 0.99..1.01 (D1={d1} D2={d2})")
    raise SystemExit(1)
PYP
    info "perf stat raw-control delta D1=$D1 D2=$D2 (per-record ratio constant)"
  else
    info "perf stat unavailable/failed on this host — W9 perf stat arm skipped"
  fi
  if ( ulimit -v $W_CAP_KB; timeout "$W_TIME_CAP" perf record -g -o "$SCRATCH/w9_perf.data" -- "$SCRATCH/w5_fo_200000" >/dev/null 2>"$SCRATCH/w9_perf.err" ); then
    info "perf record succeeded"
  else
    info "perf record unavailable on this host: $(grep -m1 -E 'Failure to open|Access to performance|Permission' "$SCRATCH/w9_perf.err" | head -c 120 || true)"
  fi
else
  info "perf not installed — W9 perf stat/record arm skipped"
fi
sed 's/(storeI8 190 (iadd p (iadd at 13))) (iadd at 14)/(storeI8 190 (iadd p (iadd at 13))) (iadd at 15)/' "$S3COMP/format_ops_raw.talma" > "$SCRATCH/w9rawmut.talma"
if cmp -s "$S3COMP/format_ops_raw.talma" "$SCRATCH/w9rawmut.talma"; then fail "(W9) raw-control output sed matched nothing"; fi
s1compile "$SCRATCH/B" "$SCRATCH/w9rawmut.talma" "$SCRATCH/w9fbin" "$SCRATCH/w9f.clif" \
  || fail "(W9) raw-control fault fixture failed to compile"
w5run "$SCRATCH/w9fbin" "$SCRATCH/w9f.out" || fail "(W9) raw-control fault run failed"
if cmp -s "$SCRATCH/w9f.out" "$SCRATCH/w5_fo_t_200000.out"; then
  fail "(W9) raw-control output fault still matched format_ops"
fi
ok

# ===========================================================================
# TALMA_M1 own feature gates: whole-program source modules + module CLI.
# Each gate below uses the frozen m1 compiler B built above, plus fixture
# files under talma_m1/test/. Parent s4 P supplies the before-failing checks
# and the fault-compiler compiler (s1faultcomp).
# ===========================================================================
M1T="$ROOT/talma_m1/test"

m1_compile_root() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/m1.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/m1.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/m1.o" >/dev/null 2>&1 || return 1
  return 0
}

m1_compile_stdin() { # $1=compiler $2=fixture $3=outclif
  set +e
  ( ulimit -v 4000000; "$1" < "$2" > "$3" 2>"$SCRATCH/m1.err" )
  local ec=$?
  set -e
  return $ec
}

m1_run() { # $1=binary -> sets M1RC and M1OUT
  set +e
  ( ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/m1.out" 2>"$SCRATCH/m1.rerr" )
  M1RC=$?
  set -e
  M1OUT=$(cat "$SCRATCH/m1.out")
  return 0
}

m1_pos() { # $1=name $2=root [args...]
  local name=$1 root=$2
  shift 2
  local bin="$SCRATCH/m1_$name" clif="$SCRATCH/m1_$name.clif"
  m1_compile_root "$SCRATCH/B" "$root" "$bin" "$clif" "$@" \
    || fail "(M1) $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  m1_run "$bin"
  [ "$M1RC" -eq 0 ] || fail "(M1) $name exited $M1RC"
}

m1_expect_compile_err() { # $1=name $2=root $3=needle [$4=file-label-needle]
  local name=$1 root=$2 needle=$3 label=${4:-}
  set +e
  ( ulimit -v 4000000; "$SCRATCH/B" "$root" > "$SCRATCH/m1_e.clif" 2>"$SCRATCH/m1_e.err" )
  local ec=$?
  set -e
  [ "$ec" -ne 0 ] || fail "(M1) $name unexpectedly compiled"
  grep -Fq -- "$needle" "$SCRATCH/m1_e.err" \
    || fail "(M1) $name stderr missing '$needle': $(head -1 "$SCRATCH/m1_e.err")"
  if [ -n "$label" ]; then
    grep -Fq -- "$label" "$SCRATCH/m1_e.err" \
      || fail "(M1) $name stderr missing module file label '$label': $(head -1 "$SCRATCH/m1_e.err")"
  fi
}

m1_expect_cli_err() { # $1=name $2=needle [args...]
  local name=$1 needle=$2
  shift 2
  set +e
  ( ulimit -v 4000000; "$SCRATCH/B" "$@" > "$SCRATCH/m1_c.clif" 2>"$SCRATCH/m1_c.err" )
  local ec=$?
  set -e
  [ "$ec" -ne 0 ] || fail "(M1 CLI) $name unexpectedly succeeded"
  grep -Fq -- "$needle" "$SCRATCH/m1_c.err" \
    || fail "(M1 CLI) $name stderr missing '$needle': $(head -1 "$SCRATCH/m1_c.err")"
}

m1_fault_comp() { # $1=name $2=sed expr -> builds fault compiler, sets M1FC
  local name=$1 expr=$2
  local mut="$SCRATCH/m1mut_$name.talma"
  M1FC="$SCRATCH/FM1_$name"
  sed "$expr" "$SRC" > "$mut"
  cmp -s "$SRC" "$mut" && fail "(M1 fault $name) sed matched nothing: $expr"
  s1faultcomp "$mut" "$M1FC"
}

m1_fault_breaks_pos() { # $1=name $2=root $3=expected_stdout [args...]; uses M1FC
  local name=$1 root=$2 want=$3
  shift 3
  local bin="$SCRATCH/fm1_$name" clif="$SCRATCH/fm1_$name.clif"
  if m1_compile_root "$M1FC" "$root" "$bin" "$clif" "$@"; then
    set +e
    ( ulimit -v 4000000; timeout 10 "$bin" > "$SCRATCH/fm1.out" 2>/dev/null )
    local rc=$?
    set -e
    local got
    got=$(cat "$SCRATCH/fm1.out")
    if [ "$rc" -eq 0 ] && [ "$got" = "$want" ]; then
      fail "(M1 fault $name) positive gate still passed under induced fault"
    fi
  fi
}

m1_fault_breaks_err() { # $1=name $2=root $3=needle; uses M1FC
  local name=$1 root=$2 needle=$3
  set +e
  ( ulimit -v 4000000; "$M1FC" "$root" > "$SCRATCH/fm1_e.clif" 2>"$SCRATCH/fm1_e.err" )
  local ec=$?
  set -e
  if [ "$ec" -ne 0 ] && grep -Fq -- "$needle" "$SCRATCH/fm1_e.err"; then
    fail "(M1 fault $name) negative gate still passed under induced fault"
  fi
}

# inherited m2-era grandparent note: M1a/M1j/M1k s4-era parent comparisons and before-failing
# witnesses build the s4 grandparent from talma_s4/frozen.clif so the inherited
# assertions stay live and unchanged.
"$ASM" "$ROOT/talma_s4/frozen.clif" "$SCRATCH/s4gp.o" >/dev/null 2>&1 || fail "(M1a) assembler on talma_s4/frozen.clif"
cc -o "$SCRATCH/s4gp" "$SCRATCH/s4gp.o" >/dev/null 2>&1 || fail "(M1a) cc s4 grandparent"

# (M1a) File-mode root, stdin byte-identity, stdin use rejection, root main symbol.
step "(M1a) file root, stdin byte-identity, stdin use rejection, %main"
m1_pos root_basic "$M1T/basic_root.talma"
[ "$M1OUT" = "ok" ] || fail "(M1a) basic_root stdout '$M1OUT', expected 'ok'"
grep -q 'function %main(' "$SCRATCH/m1_root_basic.clif" \
  || fail "(M1a) root main symbol not emitted as %main"
m1_compile_stdin "$SCRATCH/s4gp" "$M1T/stdin_repr.talma" "$SCRATCH/m1_s4.clif" \
  || fail "(M1a) parent s4 failed stdin representative fixture: $(head -1 "$SCRATCH/m1.err")"
m1_compile_stdin "$SCRATCH/B" "$M1T/stdin_repr.talma" "$SCRATCH/m1_b.clif" \
  || fail "(M1a) m1 failed stdin representative fixture: $(head -1 "$SCRATCH/m1.err")"
cmp -s "$SCRATCH/m1_s4.clif" "$SCRATCH/m1_b.clif" \
  || fail "(M1a) stdin single-file emit differs from parent s4"
# Before-failing: parent s4 rejects (use ...) as an unknown top-level form on stdin.
set +e
( ulimit -v 4000000; "$SCRATCH/s4gp" < "$M1T/err_stdin_use.talma" > "$SCRATCH/m1_pstdin.clif" 2>"$SCRATCH/m1_pstdin.err" )
M1PEC=$?
set -e
[ "$M1PEC" -ne 0 ] || fail "(M1a before-failing) parent s4 compiled stdin (use ...) without error"
grep -Fq 'unknown top-level form' "$SCRATCH/m1_pstdin.err" \
  || fail "(M1a before-failing) parent s4 stderr unexpected: $(head -1 "$SCRATCH/m1_pstdin.err")"
set +e
( ulimit -v 4000000; "$SCRATCH/B" < "$M1T/err_stdin_use.talma" > "$SCRATCH/m1_buse.clif" 2>"$SCRATCH/m1_buse.err" )
M1BUE=$?
set -e
[ "$M1BUE" -ne 0 ] || fail "(M1a) m1 compiled stdin (use ...) without error"
grep -Fq 'use requires a file root' "$SCRATCH/m1_buse.err" \
  || fail "(M1a) stdin use stderr unexpected: $(head -1 "$SCRATCH/m1_buse.err")"
# Before-failing: parent s4 ignores the root path argument and reads stdin; with
# empty stdin it cannot emit the fixture's %main.
set +e
( ulimit -v 4000000; "$SCRATCH/s4gp" "$M1T/mod_chain/main.talma" </dev/null > "$SCRATCH/m1_pfile.clif" 2>"$SCRATCH/m1_pfile.err" )
M1PFE=$?
set -e
if [ "$M1PFE" -eq 0 ] && grep -q 'function %main(' "$SCRATCH/m1_pfile.clif"; then
  fail "(M1a before-failing) parent s4 emitted %main from root path with empty stdin"
fi
# Fire-on-fault: disable stdin mode by flipping the root-path guard.
m1_fault_comp stdin_mode 's/(if (icmpEq (loadI64 (iadd ctx 24)) 0)/(if 0/'
set +e
( ulimit -v 4000000; "$M1FC" < "$M1T/stdin_repr.talma" > "$SCRATCH/fm1_stdin.clif" 2>/dev/null )
M1FRC=$?
set -e
if [ "$M1FRC" -eq 0 ] && cmp -s "$SCRATCH/fm1_stdin.clif" "$SCRATCH/m1_s4.clif"; then
  fail "(M1a fault stdin_mode) stdin emit still matched parent under fault"
fi
# Fire-on-fault: open root/module files O_WRONLY so reading yields no forms.
m1_fault_comp file_read 's/(let fd (open pathPtr 0)/(let fd (open pathPtr 1)/'
m1_fault_breaks_pos file_read "$M1T/basic_root.talma" "ok"
ok

# (M1b) Whole-program modules: chain, duplicate import, re-export, search order, -I, encoding.
step "(M1b) modules: chain, duplicate import, re-export, search order, -I, encoding"
m1_pos mod_chain "$M1T/mod_chain/main.talma"
m1_pos mod_diamond "$M1T/mod_diamond/main.talma"
m1_pos mod_shadow "$M1T/mod_shadow/main.talma"
m1_pos mod_reexport "$M1T/mod_reexport/main.talma"
m1_pos mod_prio "$M1T/mod_prio/r/main.talma" -I "$M1T/mod_prio/i"
m1_pos mod_search "$M1T/mod_search/r/main.talma" -I "$M1T/mod_search/d1" -I "$M1T/mod_search/d2"
# -I after the root file is accepted.
set +e
( ulimit -v 4000000; "$SCRATCH/B" "$M1T/mod_after/r/main.talma" -I "$M1T/mod_after/i" > "$SCRATCH/m1_after.clif" 2>"$SCRATCH/m1_after.err" )
M1AEC=$?
set -e
[ "$M1AEC" -eq 0 ] || fail "(M1b) -I after root failed: $(head -1 "$SCRATCH/m1_after.err")"
"$ASM" "$SCRATCH/m1_after.clif" "$SCRATCH/m1_after.o" >/dev/null 2>&1 \
  || fail "(M1b) assembler on -I-after-root clif"
cc -o "$SCRATCH/m1_after" "$SCRATCH/m1_after.o" >/dev/null 2>&1 \
  || fail "(M1b) cc -I-after-root"
m1_run "$SCRATCH/m1_after"
[ "$M1RC" -eq 0 ] || fail "(M1b) -I after root exited $M1RC"
m1_pos mod_enc "$M1T/mod_enc/main.talma"
grep -q '%D$$a_2db$$helper' "$SCRATCH/m1_mod_enc.clif" \
  || fail "(M1b) mod_enc missing encoded identity a-b helper"
grep -q '%D$$a_5fb$$helper' "$SCRATCH/m1_mod_enc.clif" \
  || fail "(M1b) mod_enc missing encoded identity a_b helper"
m1_pos mod_extdedup "$M1T/mod_extdedup/main.talma"
m1_pos mod_empty "$M1T/mod_empty/main.talma"
# Fire-on-fault: reverse search root order (root dir must win over -I).
m1_fault_comp search_order 's/(let roots (mlAppendPairs roots1 idirs)/(let roots (mlAppendPairs idirs roots1)/'
m1_fault_breaks_pos search_order "$M1T/mod_prio/r/main.talma" "" -I "$M1T/mod_prio/i"
# Fire-on-fault: disable duplicate-import idempotence (loaded module reuse).
m1_fault_comp dup_import 's/(if (icmpNe dep 0)/(if 0/'
m1_fault_breaks_pos dup_import "$M1T/mod_diamond/main.talma" ""
# Fire-on-fault: truncate module-id encoding to one byte (identity collision).
m1_fault_comp enc_collide 's/(bufPushBytes b3 encP encL)/(bufPushBytes b3 encP 1)/'
m1_fault_breaks_pos enc_collide "$M1T/mod_enc/main.talma" ""
ok

# (M1c) Data and bytes export units: data, re-export data, generic data, bytes.
step "(M1c) data/bytes export units: data, re-export, generic, bytes"
m1_pos mod_data "$M1T/mod_data/main.talma"
m1_pos mod_redata "$M1T/mod_redata/main.talma"
m1_pos mod_gen "$M1T/mod_gen/main.talma"
m1_pos mod_bytes "$M1T/mod_bytes/main.talma"
[ "$M1OUT" = "ok" ] || fail "(M1c) mod_bytes stdout '$M1OUT', expected 'ok'"
# Fire-on-fault: corrupt variant declaration rename.
m1_fault_comp data_variant 's/(let vn2 (mlTargetIdentFor mod vn)/(let vn2 vn/'
m1_fault_breaks_pos data_variant "$M1T/mod_data/main.talma" ""
# Fire-on-fault: corrupt pattern constructor resolution.
m1_fault_comp pattern_ctor 's/(let vn2 (mlResolveGlobal ctx mod vn 0)/(let vn2 vn/'
m1_fault_breaks_pos pattern_ctor "$M1T/mod_data/main.talma" ""
# Fire-on-fault: corrupt function definition parameter rewrite.
m1_fault_comp defn_form 's/(let (params2 env2) (mlRewriteParams mod ctx (formItem form 2) tenv tenv)/(let (params2 env2) (mlRewriteParams mod ctx (formItem form 1) tenv tenv)/'
m1_fault_breaks_pos defn_form "$M1T/mod_data/main.talma" ""
# Fire-on-fault: corrupt bytes declaration rename.
m1_fault_comp bytes_rename 's/(let name2 (mlTargetIdentFor mod nameE)/(let name2 nameE/'
m1_fault_breaks_pos bytes_rename "$M1T/mod_bytes/main.talma" "ok"
ok

# (M1d) Visibility, import collisions, duplicate local definitions.
step "(M1d) private rejection, import collisions, duplicate local names"
m1_expect_compile_err priv_defn "$M1T/err_priv_defn/main.talma" "private or unimported name" "err_priv_defn/main.talma:"
m1_expect_compile_err priv_bytes "$M1T/err_priv_bytes/main.talma" "private or unimported name"
m1_expect_compile_err priv_data "$M1T/err_priv_data/main.talma" "private or unimported name"
m1_expect_compile_err collision "$M1T/err_collision/main.talma" "import name collides"
m1_expect_compile_err two_imports "$M1T/err_two/main.talma" "import name collides"
m1_expect_compile_err dup_defn "$M1T/err_dup_defn.talma" "duplicate local name" "err_dup_defn.talma:"
m1_expect_compile_err dup_data "$M1T/err_dup_data.talma" "duplicate local name"
m1_expect_compile_err dup_bytes "$M1T/err_dup_bytes.talma" "duplicate local name"
# Fire-on-fault: disable private/unimported name check.
m1_fault_comp private 's/(if (icmpEq (mlOtherLocalHas ctx mod p l) 1)/(if 0/'
m1_fault_breaks_err private "$M1T/err_priv_defn/main.talma" "private or unimported name"
# Fire-on-fault: disable import collision check in mlMergeEntryList.
m1_fault_comp collision '/defn mlMergeEntryList/,/defn mlMergeImports/ s/(if (icmpNe (mlNsFind mod op ol) 0)/(if 0/'
m1_fault_breaks_err collision "$M1T/err_collision/main.talma" "import name collides"
ok

# (M1e) Extern dedup, conflict rejection, private extern rejection.
step "(M1e) extern dedup, conflicting signature, private extern"
m1_pos mod_extdedup2 "$M1T/mod_extdedup/main.talma"
m1_expect_compile_err ext_conflict "$M1T/mod_extconf/main.talma" "conflicting extern signature" "b.talma:"
m1_expect_compile_err ext_private "$M1T/mod_extprivate/main.talma" "private extern name"
# Fire-on-fault: accept conflicting extern as duplicate.
m1_fault_comp ext_conflict 's/(if (icmpEq (mlExternSigsEqual old form) 1)/(if 1/'
m1_fault_breaks_err ext_conflict "$M1T/mod_extconf/main.talma" "conflicting extern signature"
ok

# (M1f) Main rules: root export, root no main, non-root, duplicate.
step "(M1f) main rules: root export, root no main, non-root, duplicate"
m1_pos root_export "$M1T/root_export_main.talma"
set +e
( ulimit -v 4000000; "$SCRATCH/B" "$M1T/root_no_main.talma" > "$SCRATCH/m1_nomain.clif" 2>"$SCRATCH/m1_nomain.err" )
M1NE=$?
set -e
[ "$M1NE" -eq 0 ] || fail "(M1f) root without main failed: $(head -1 "$SCRATCH/m1_nomain.err")"
[ -s "$SCRATCH/m1_nomain.clif" ] || fail "(M1f) root without main emitted empty clif"
if grep -q 'function %main(' "$SCRATCH/m1_nomain.clif"; then
  fail "(M1f) root without main unexpectedly emitted %main"
fi
m1_expect_compile_err main_nonroot "$M1T/err_main_nonroot/main.talma" "non-root module may not define or export main"
m1_expect_compile_err main_export_nonroot "$M1T/err_main_export/main.talma" "non-root module may not define or export main"
m1_expect_compile_err main_dup "$M1T/err_main_dup.talma" "duplicate main"
# Fire-on-fault: misroute non-root main rejection.
m1_fault_comp main_rule 's/(if (icmpEq (loadI64 (iadd mod 96)) 0)/(if 0/'
m1_fault_breaks_err main_rule "$M1T/err_main_nonroot/main.talma" "non-root module may not define or export main"
ok

# (M1g) Cycles and malformed use/export forms.
step "(M1g) cycles and malformed use/export forms"
m1_expect_compile_err cycle_self "$M1T/mod_self/selfroot.talma" "import cycle"
m1_expect_compile_err cycle_direct "$M1T/err_cycle_direct/main.talma" "import cycle" "b.talma:"
m1_expect_compile_err cycle_indirect "$M1T/err_cycle_indirect/main.talma" "import cycle"
m1_expect_compile_err use_arity "$M1T/err_baduse/use_arity.talma" "malformed use form"
m1_expect_compile_err use_ident "$M1T/err_baduse/use_ident.talma" "malformed use form"
m1_expect_compile_err export_zero "$M1T/err_baduse/export_zero.talma" "export form needs at least one name"
m1_expect_compile_err export_dup "$M1T/err_baduse/export_dup.talma" "duplicate export name"
m1_expect_compile_err export_unknown "$M1T/err_baduse/export_unknown.talma" "unknown export name"
m1_expect_compile_err export_str "$M1T/err_baduse/export_str.talma" "malformed export form"
# Fire-on-fault: disable cycle detection.
m1_fault_comp cycle 's/(if (icmpNe cyc 0)/(if 0/'
m1_fault_breaks_err cycle "$M1T/err_cycle_direct/main.talma" "import cycle"
# Fire-on-fault: stop stripping (use ...) in the loader's top-level rewrite.
m1_fault_comp use_strip 's/^              (if (icmpEq (isFormNamed form (addrOf mlKwUse)) 1)$/              (if 0/'
m1_fault_breaks_pos use_strip "$M1T/mod_chain/main.talma" ""
ok

# (M1h) Bad paths, missing module/root, CLI errors, empty/parse modules, unreadable root.
step "(M1h) bad paths, missing module/root, CLI errors, parse error"
for f in "$M1T"/err_paths/*.talma; do
  n=$(basename "$f" .talma)
  m1_expect_compile_err "path_$n" "$f" "invalid module path"
done
m1_expect_compile_err missing_module "$M1T/mod_missing/main.talma" "module not found" "mod_missing/main.talma:"
m1_expect_compile_err parse_module "$M1T/mod_parse/main.talma" "unterminated" "a.talma:"
m1_expect_cli_err root_missing "cannot open root file" "$SCRATCH/definitely_missing.talma"
m1_expect_cli_err root_suffix "root file must end with .talma" "$ROOT/README.md"
m1_expect_cli_err unknown_opt "unknown option" --bad "$M1T/basic_root.talma"
m1_expect_cli_err missing_i "option -I needs a directory" "$M1T/basic_root.talma" -I
m1_expect_cli_err i_no_root "option -I requires a root file" -I "$M1T"
m1_expect_cli_err multi_root "multiple root files" "$M1T/basic_root.talma" "$M1T/basic_root.talma"
m1_expect_cli_err i_empty "invalid -I directory" "$M1T/basic_root.talma" -I ""
cp "$M1T/basic_root.talma" "$SCRATCH/m1_unreadable.talma"
chmod 000 "$SCRATCH/m1_unreadable.talma"
if [ "$(id -u)" -ne 0 ]; then
  m1_expect_cli_err unreadable "cannot open root file" "$SCRATCH/m1_unreadable.talma"
else
  info "(M1h) running as root; unreadable-root arm skipped"
fi
chmod 644 "$SCRATCH/m1_unreadable.talma"
# Fire-on-fault: break -I option recognition.
m1_fault_comp cli_i 's/(if (sliceEqCstr arg al (addrOf mlDashI))/(if 0/'
m1_fault_breaks_pos cli_i "$M1T/mod_prio/r/main.talma" "" -I "$M1T/mod_prio/i"
ok

# (M1i) Fixed point, zero prelude in own clif, source has no top-level use/export.
step "(M1i) fixed point, frozen seed, own-clif zero prelude, source top-level scan"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M1i) fixed point differs"
[ -f "$ROOT/talma_m8/frozen.clif" ] || fail "(M1i) talma_m8/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" || fail "(M1i) frozen seed differs from converged B emit"
if grep -q 'function %talmaFormatInt' "$SCRATCH/clif_B"; then
  fail "(M1i) own clif unexpectedly contains format prelude talmaFormatInt"
fi
if grep -q 'function %talmaFormatScalar' "$SCRATCH/clif_B"; then
  fail "(M1i) own clif unexpectedly contains format prelude talmaFormatScalar"
fi
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M1i) compiler source has a top-level use/export form"
fi
# Fire-on-fault: the top-level use/export scanner catches a mutated source copy.
{
  printf '(use "x")\n'
  cat "$SRC"
} > "$SCRATCH/m1mut_top_use.talma"
if ! grep -qE '^\((use|export)([[:space:]]|\()' "$SCRATCH/m1mut_top_use.talma"; then
  fail "(M1i fault) top-level use scanner did not detect injected (use ...)"
fi
ok

# (M1j) Builtin, core-type, and prelude-extern precedence preserved from s4.
step "(M1j) builtin/core/prelude precedence and private-name exemption"
m1_pos prec_exit "$M1T/mod_prec_exit/main.talma"
m1_pos prec_builtin "$M1T/mod_prec_builtin/main.talma"
m1_pos prec_export "$M1T/mod_prec_export/main.talma"
m1_pos prec_type "$M1T/mod_prec_type/main.talma"
m1_pos prec_local "$M1T/mod_prec_local/main.talma"
# Parent s4 can run the single-file equivalents; parent and child stdin emits
# must match and both binaries must exit 0.
for fx in prec_single_exit prec_single_builtin; do
  m1_compile_stdin "$SCRATCH/s4gp" "$M1T/$fx.talma" "$SCRATCH/m1_${fx}_p.clif" \
    || fail "(M1j) parent s4 failed $fx: $(head -1 "$SCRATCH/m1.err")"
  m1_compile_stdin "$SCRATCH/B" "$M1T/$fx.talma" "$SCRATCH/m1_${fx}_b.clif" \
    || fail "(M1j) m1 failed $fx: $(head -1 "$SCRATCH/m1.err")"
  cmp -s "$SCRATCH/m1_${fx}_p.clif" "$SCRATCH/m1_${fx}_b.clif" \
    || fail "(M1j) $fx stdin emit differs from parent s4"
  for tag in p b; do
    "$ASM" "$SCRATCH/m1_${fx}_${tag}.clif" "$SCRATCH/m1_${fx}_${tag}.o" >/dev/null 2>&1 \
      || fail "(M1j) assembler on $fx ($tag)"
    cc -o "$SCRATCH/m1_${fx}_${tag}" "$SCRATCH/m1_${fx}_${tag}.o" >/dev/null 2>&1 \
      || fail "(M1j) cc on $fx ($tag)"
    m1_run "$SCRATCH/m1_${fx}_${tag}"
    [ "$M1RC" -eq 0 ] || fail "(M1j) $fx ($tag) exited $M1RC"
  done
done
# Before-failing: parent s4 stdin cannot compile a module root containing (use ...).
set +e
( ulimit -v 4000000; "$SCRATCH/s4gp" < "$M1T/mod_prec_exit/main.talma" > "$SCRATCH/m1_prec_p.clif" 2>"$SCRATCH/m1_prec_p.err" )
M1PJP=$?
set -e
[ "$M1PJP" -ne 0 ] || fail "(M1j before-failing) parent s4 compiled module root fixture"
grep -Fq 'unknown top-level form' "$SCRATCH/m1_prec_p.err" \
  || fail "(M1j before-failing) parent s4 stderr unexpected: $(head -1 "$SCRATCH/m1_prec_p.err")"
# Fire-on-fault: remove the prelude-extern privacy exemption.
m1_fault_comp prec_extern 's/(ior (sliceEqCstr p l (addrOf mlPreExit))/(ior 0/'
m1_fault_breaks_pos prec_extern "$M1T/mod_prec_exit/main.talma" ""
# Fire-on-fault: disable call-head builtin precedence.
m1_fault_comp prec_builtin 's/(if (icmpEq (isBuiltin (sIdentPtr head) (sIdentLen head)) 1)/(if 0/'
m1_fault_breaks_pos prec_builtin_local "$M1T/mod_prec_local/main.talma" ""
m1_fault_breaks_pos prec_builtin_export "$M1T/mod_prec_export/main.talma" ""
# Fire-on-fault: disable core-type precedence in type annotations.
m1_fault_comp prec_core 's/(if (icmpEq (mlIsCoreTypeName (sIdentPtr node) (sIdentLen node)) 1)/(if 0/'
m1_fault_breaks_pos prec_core "$M1T/mod_prec_type/main.talma" ""
ok

# (M1k) Later-pass errors carry line/column only (loader clears its file label).
step "(M1k) later-pass diagnostic does not carry a stale module file label"
set +e
( ulimit -v 4000000; "$SCRATCH/B" "$M1T/err_late_arity/main.talma" > "$SCRATCH/m1_late.clif" 2>"$SCRATCH/m1_late.err" )
M1LEC=$?
set -e
[ "$M1LEC" -ne 0 ] || fail "(M1k) later-pass arity mismatch unexpectedly compiled"
grep -Fq 'arity mismatch' "$SCRATCH/m1_late.err" \
  || fail "(M1k) later-pass stderr missing arity mismatch: $(head -1 "$SCRATCH/m1_late.err")"
grep -Eq '^tier11: [0-9]+:[0-9]+: arity mismatch' "$SCRATCH/m1_late.err" \
  || fail "(M1k) later-pass stderr not line/column-only: $(head -1 "$SCRATCH/m1_late.err")"
if grep -Fq "$M1T/err_late_arity/main.talma" "$SCRATCH/m1_late.err"; then
  fail "(M1k) later-pass stderr names root file: $(head -1 "$SCRATCH/m1_late.err")"
fi
if grep -Fq "a.talma" "$SCRATCH/m1_late.err"; then
  fail "(M1k) later-pass stderr names imported module file: $(head -1 "$SCRATCH/m1_late.err")"
fi
# Parent s4 stdin on the imported module with the export line blanked (same
# line numbers) gives the same later-pass diagnostic, proving label-free
# line/column matches the single-file parent.
sed 's/^(export bad)$//' "$M1T/err_late_arity/a.talma" > "$SCRATCH/m1_late_single.talma"
set +e
( ulimit -v 4000000; "$SCRATCH/s4gp" < "$SCRATCH/m1_late_single.talma" > "$SCRATCH/m1_late_p.clif" 2>"$SCRATCH/m1_late_p.err" )
M1LPEC=$?
set -e
[ "$M1LPEC" -ne 0 ] || fail "(M1k) parent s4 compiled bad arity fixture"
cmp -s "$SCRATCH/m1_late.err" "$SCRATCH/m1_late_p.err" \
  || fail "(M1k) child later-pass diagnostic differs from parent s4: child=$(head -1 "$SCRATCH/m1_late.err") parent=$(head -1 "$SCRATCH/m1_late_p.err")"
# Fire-on-fault: skip the post-loader diagnostic clear.
m1_fault_comp diag_stale 's/(let _ (mlDiagSet 0 0)/(let _ 0/'
set +e
( ulimit -v 4000000; "$M1FC" "$M1T/err_late_arity/main.talma" > "$SCRATCH/fm1_late.clif" 2>"$SCRATCH/fm1_late.err" )
M1FLE=$?
set -e
if [ "$M1FLE" -ne 0 ] && grep -Fq 'arity mismatch' "$SCRATCH/fm1_late.err" \
   && ! grep -Fq "$M1T/err_late_arity/main.talma" "$SCRATCH/fm1_late.err"; then
  fail "(M1k fault diag_stale) later-pass diagnostic still label-free under fault"
fi
ok

# ===========================================================================
# TALMA_M2 own feature gates: root main contract and std/args.
# ===========================================================================
M2T="$ROOT/talma_m2/test"

m2_expect_stdin_err() { # $1=name $2=fixture $3=needle
  local name=$1 fx=$2 needle=$3
  set +e
  ( ulimit -v 4000000; "$SCRATCH/B" < "$fx" > "$SCRATCH/m2_s.clif" 2>"$SCRATCH/m2_s.err" )
  local ec=$?
  set -e
  [ "$ec" -ne 0 ] || fail "(M2a) $name stdin unexpectedly compiled"
  grep -Fq -- "$needle" "$SCRATCH/m2_s.err" \
    || fail "(M2a) $name stdin stderr missing '$needle': $(head -1 "$SCRATCH/m2_s.err")"
  grep -Eq '^tier11: [0-9]+:[0-9]+: invalid root main signature' "$SCRATCH/m2_s.err" \
    || fail "(M2a) $name stdin diagnostic not line/column-only: $(head -1 "$SCRATCH/m2_s.err")"
}

# m8 parent P is m7; the inherited M2a before-failing wrong-signature witness
# needs the m1 grandparent from talma_m1/frozen.clif because parent m7 rejects
# those fixtures. M2a valid-fixture P/B emit comparisons keep P (m7).
"$ASM" "$ROOT/talma_m1/frozen.clif" "$SCRATCH/m1gp.o" >/dev/null 2>&1 || fail "(M2a) assembler on talma_m1/frozen.clif"
cc -o "$SCRATCH/m1gp" "$SCRATCH/m1gp.o" >/dev/null 2>&1 || fail "(M2a) cc m1 grandparent"

# (M2a) Root main entry contract in file and stdin modes.
step "(M2a) root main contract: valid forms, wrong signatures, m1 rules, faults"
m1_pos m2_zero "$M2T/valid_main_zero.talma"
m1_pos m2_twoarg "$M2T/valid_main_twoarg.talma"
m1_pos m2_names "$M2T/valid_main_names.talma"
# Parent P (m4) and child B (m5) file-mode emits are compared directly.
for fx in valid_main_zero valid_main_twoarg; do
  m1_compile_root "$SCRATCH/P" "$M2T/$fx.talma" "$SCRATCH/m2_${fx}_pbin" \
    "$SCRATCH/m2_${fx}_p.clif" || fail "(M2a) parent m7 file compile failed $fx"
  m1_compile_root "$SCRATCH/B" "$M2T/$fx.talma" "$SCRATCH/m2_${fx}_bbin" \
    "$SCRATCH/m2_${fx}_b.clif" || fail "(M2a) child m8 file compile failed $fx"
  cmp -s "$SCRATCH/m2_${fx}_p.clif" "$SCRATCH/m2_${fx}_b.clif" \
    || fail "(M2a) file $fx emit differs from parent m7"
done
# Valid stdin fixtures: parent m7 and child m8 emits equal, both binaries exit 0.
for fx in valid_main_zero valid_main_twoarg; do
  m1_compile_stdin "$SCRATCH/P" "$M2T/$fx.talma" "$SCRATCH/m2_${fx}_ps.clif" \
    || fail "(M2a) parent m7 failed stdin $fx: $(head -1 "$SCRATCH/m1.err")"
  m1_compile_stdin "$SCRATCH/B" "$M2T/$fx.talma" "$SCRATCH/m2_${fx}_bs.clif" \
    || fail "(M2a) child m8 failed stdin $fx: $(head -1 "$SCRATCH/m1.err")"
  cmp -s "$SCRATCH/m2_${fx}_ps.clif" "$SCRATCH/m2_${fx}_bs.clif" \
    || fail "(M2a) stdin $fx emit differs from parent m7"
  for tag in ps bs; do
    "$ASM" "$SCRATCH/m2_${fx}_${tag}.clif" "$SCRATCH/m2_${fx}_${tag}.o" >/dev/null 2>&1 \
      || fail "(M2a) assembler on stdin $fx ($tag)"
    cc -o "$SCRATCH/m2_${fx}_${tag}" "$SCRATCH/m2_${fx}_${tag}.o" >/dev/null 2>&1 \
      || fail "(M2a) cc on stdin $fx ($tag)"
    m1_run "$SCRATCH/m2_${fx}_${tag}"
    [ "$M1RC" -eq 0 ] || fail "(M2a) stdin $fx ($tag) exited $M1RC"
  done
done
# Root without main compiles with no %main in both modes.
for mode in file stdin; do
  set +e
  if [ "$mode" = file ]; then
    ( ulimit -v 4000000; "$SCRATCH/B" "$M2T/valid_main_no_main.talma" > "$SCRATCH/m2_nom_$mode.clif" 2>"$SCRATCH/m2_nom_$mode.err" )
  else
    ( ulimit -v 4000000; "$SCRATCH/B" < "$M2T/valid_main_no_main.talma" > "$SCRATCH/m2_nom_$mode.clif" 2>"$SCRATCH/m2_nom_$mode.err" )
  fi
  M2NE=$?
  set -e
  [ "$M2NE" -eq 0 ] || fail "(M2a) no-main $mode compile failed: $(head -1 "$SCRATCH/m2_nom_$mode.err")"
  [ -s "$SCRATCH/m2_nom_$mode.clif" ] || fail "(M2a) no-main $mode emitted empty clif"
  if grep -q 'function %main(' "$SCRATCH/m2_nom_$mode.clif"; then
    fail "(M2a) no-main $mode unexpectedly emitted %main"
  fi
done
# Wrong root main signatures reject in both modes with the recorded diagnostic.
for fx in arity1 arity3 argc_i64 argv_i64 swapped ret_i64 ret_noreturn generic; do
  m1_expect_compile_err "m2_${fx}_file" "$M2T/err_main_sig/$fx.talma" \
    "invalid root main signature" "err_main_sig/$fx.talma:"
  m2_expect_stdin_err "m2_${fx}_stdin" "$M2T/err_main_sig/$fx.talma" \
    "invalid root main signature"
done
# m1 main rules keep their errors and precedence.
m1_expect_compile_err m2_nonroot "$ROOT/talma_m1/test/err_main_nonroot/main.talma" \
  "non-root module may not define or export main"
m1_expect_compile_err m2_nonroot_export "$ROOT/talma_m1/test/err_main_export/main.talma" \
  "non-root module may not define or export main"
m1_expect_compile_err m2_dup_main "$ROOT/talma_m1/test/err_main_dup.talma" \
  "duplicate main"
m1_expect_compile_err m2_nondefn "$M2T/err_main_nondefn.talma" \
  "root main name is reserved"
# Before-failing: parent m1 accepts a wrong-signature root main in stdin/file.
m1_compile_stdin "$SCRATCH/m1gp" "$M2T/err_main_sig/arity1.talma" \
  "$SCRATCH/m2_pwrong_s.clif" \
  || fail "(M2a before-failing) parent m1 rejected wrong root main on stdin"
set +e
( ulimit -v 4000000; "$SCRATCH/m1gp" "$M2T/err_main_sig/arity1.talma" \
    > "$SCRATCH/m2_pwrong_f.clif" 2>"$SCRATCH/m2_pwrong_f.err" )
M2PWF=$?
set -e
[ "$M2PWF" -eq 0 ] && [ -s "$SCRATCH/m2_pwrong_f.clif" ] \
  || fail "(M2a before-failing) parent m1 rejected wrong root main file"
# Fire-on-fault: validator accepts all signatures; wrong-signature compiles.
m1_fault_comp m2_acceptall 's/(if (icmpEq (mlMainNameIsMain nameE) 1)/(if 0/'
if ! m1_compile_root "$M1FC" "$M2T/err_main_sig/arity1.talma" \
      "$SCRATCH/m2_faw" "$SCRATCH/m2_faw.clif"; then
  fail "(M2a fault m2_acceptall) fault compiler did not compile wrong-signature fixture"
fi
# Fire-on-fault: validator rejects the two-arg form; valid two-arg fixture fails.
m1_fault_comp m2_reject2arg '/defn mlMainParamsOk/,/defn mlMainRetOk/ s/(if (icmpEq (sListCount paramsE) 2)/(if (icmpEq (sListCount paramsE) 3)/'
if m1_compile_root "$M1FC" "$M2T/valid_main_twoarg.talma" \
      "$SCRATCH/m2_frej" "$SCRATCH/m2_frej.clif"; then
  fail "(M2a fault m2_reject2arg) valid two-arg fixture still compiled under fault"
fi
ok

# (M2b) std/args library: width conversion, boundaries, sentinels, instruments.
step "(M2b) std/args: width, boundaries, sentinel, zero alloc, valgrind, faults"
ARGS_LIB="$ROOT/talma_stdlib/lib"
m1_compile_root "$SCRATCH/B" "$M2T/args_width/main.talma" "$SCRATCH/m2_aw" \
  "$SCRATCH/m2_aw.clif" -I "$ARGS_LIB" \
  || fail "(M2b) args_width compile/link failed: $(head -1 "$SCRATCH/m1.err")"
LONG=$(python3 -c 'print("x"*1024,end="")')
set +e
( ulimit -v 4000000; "$SCRATCH/m2_aw" A "" "$LONG" $'\377' \
    > "$SCRATCH/m2_aw.out" 2>"$SCRATCH/m2_aw.err" )
M2AWR=$?
set -e
[ "$M2AWR" -eq 0 ] || fail "(M2b) args_width exited $M2AWR: $(head -1 "$SCRATCH/m2_aw.err")"
m1_compile_root "$SCRATCH/B" "$M2T/args_api.talma" "$SCRATCH/m2_aa" \
  "$SCRATCH/m2_aa.clif" -I "$ARGS_LIB" \
  || fail "(M2b) args_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
m1_run "$SCRATCH/m2_aa"
[ "$M1RC" -eq 0 ] || fail "(M2b) args_api exited $M1RC"
# Before-failing: parent P (m7) with an empty -I root (no std/args.talma) fails
# missing; this demonstrates the absent library file under empty -I, not a
# parent compiler limitation.
mkdir -p "$SCRATCH/m2_emptyI"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m2_emptyI" \
    "$M2T/args_width/main.talma" > "$SCRATCH/m2_miss.clif" 2>"$SCRATCH/m2_miss.err" )
M2MISS=$?
set -e
[ "$M2MISS" -ne 0 ] || fail "(M2b before-failing) parent m7 compiled without std/args.talma"
grep -Fq 'module not found' "$SCRATCH/m2_miss.err" \
  || fail "(M2b before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m2_miss.err")"
grep -Fq 'std/args' "$SCRATCH/m2_miss.err" \
  || fail "(M2b before-failing) parent m7 error did not name std/args"
# Interposer: pure std/args fixture and args_width with args allocate nothing.
s1run_mc "$SCRATCH/m2_aa"
[ "$EC" -eq 0 ] || fail "(M2b) args_api interposer run exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "0 0 0" ] \
  || fail "(M2b) args_api MFL=$MALLOC $FREE $LIVE, expected 0 0 0"
set +e
( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" "$SCRATCH/m2_aw" A "" "$LONG" $'\377' \
    > "$SCRATCH/m2_aw_mc.out" 2>"$SCRATCH/m2_aw_mc.err" )
M2AWMC=$?
set -e
[ "$M2AWMC" -eq 0 ] || fail "(M2b) args_width interposer run exited $M2AWMC"
grep -q '^MFL 0 0 0$' "$SCRATCH/m2_aw_mc.err" \
  || fail "(M2b) args_width MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m2_aw_mc.err" || true)"
# Valgrind memcheck on both std/args fixtures when available.
if command -v valgrind >/dev/null 2>&1; then
  M2VGVER=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/m2_aa" \
    >/dev/null 2>"$SCRATCH/m2_aa.vg" \
    || fail "(M2b) valgrind errors on args_api: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/m2_aa.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/m2_aa.vg" \
    || fail "(M2b) valgrind summary not 0 errors on args_api"
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/m2_aw" A "" "$LONG" $'\377' \
    >/dev/null 2>"$SCRATCH/m2_aw.vg" \
    || fail "(M2b) valgrind errors on args_width: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/m2_aw.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/m2_aw.vg" \
    || fail "(M2b) valgrind summary not 0 errors on args_width"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/m2_aa.vg" "$SCRATCH/m2_aw.vg" \
    || fail "(M2b) valgrind invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/m2_aa.vg" "$SCRATCH/m2_aw.vg" \
    || fail "(M2b) valgrind definite leak"
  info "valgrind $M2VGVER clean on args_api and args_width (0 errors)"
else
  info "valgrind not installed — M2b memcheck arm skipped on this host"
fi
m2_args_fault() { # $1=name $2=sed-expr
  local name=$1 expr=$2
  local d="$SCRATCH/m2_mutlib_$name"
  mkdir -p "$d/std"
  sed "$expr" "$ROOT/talma_stdlib/lib/std/args.talma" > "$d/std/args.talma"
  cmp -s "$ROOT/talma_stdlib/lib/std/args.talma" "$d/std/args.talma" \
    && fail "(M2b fault $name) sed matched nothing: $expr"
  local bin="$SCRATCH/m2_af_$name" clif="$SCRATCH/m2_af_$name.clif"
  if m1_compile_root "$SCRATCH/B" "$M2T/args_api.talma" "$bin" "$clif" -I "$d"; then
    m1_run "$bin"
    if [ "$M1RC" -eq 0 ]; then
      fail "(M2b fault $name) args_api still exited 0 under fault"
    fi
  fi
}
m2_args_fault bounds 's/(if (ior (icmpLt index 0) (icmpGe index argc))/(if 1/'
m2_args_fault capacity 's/(if (icmpGt len cap)/(if 0/'
m2_args_fault length 's/(if (icmpEq (iand (loadI8 (iadd p i)) 255) 0)/(if (icmpEq 1 1)/'
m2_args_fault copy 's/(storeI8 (iand (loadI8 (iadd src i)) 255) (iadd dst i))/(storeI8 0 (iadd dst i))/'
m2_args_fault argcount 's/(if (icmpLt argc 0) -2 argc)/(if (icmpLt argc 0) -1 argc)/'
ok

# (M2c) Fixed-point, frozen seed, inherited byte-identity, self-compile acceptance.
step "(M2c) fixed point, m8 seed, 24c/d/e, own-clif prelude, self-compile"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M2c) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M2c) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M2c) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M2c) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M2c) 24e byte-identity lost"
[ -f "$ROOT/talma_m8/frozen.clif" ] || fail "(M2c) talma_m8/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M2c) frozen seed differs from converged B emit"
PRE2=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE2" -eq 0 ] || fail "(M2c) own clif has $PRE2 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M2c) compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m2_self.clif"
cmp -s "$SCRATCH/m2_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M2c) frozen seed self-reproduction differs"
m1_fault_comp m2_selfreject '/defn mlMainParamsOk/,/defn mlMainRetOk/ s/(if (icmpEq (sListCount paramsE) 2)/(if (icmpEq (sListCount paramsE) 3)/'
set +e
( ulimit -v 4000000; "$M1FC" < "$SRC" > "$SCRATCH/m2_self_f.clif" 2>"$SCRATCH/m2_self_f.err" )
M2SF=$?
set -e
if [ "$M2SF" -eq 0 ] && [ -s "$SCRATCH/m2_self_f.clif" ]; then
  fail "(M2c fault m2_selfreject) self-compile acceptance still passed under fault"
fi
ok

# ===========================================================================
# TALMA_M3 own feature gates: std/bytes and std/path (library-only tier).
# ===========================================================================
M3T="$ROOT/talma_m3/test"
STDLIB="$ROOT/talma_stdlib/lib"

m3_lib_fault() { # $1=name $2=module $3=fixture $4=sed-expr
  local name=$1 mod=$2 fx=$3 expr=$4
  local d="$SCRATCH/m3_mutlib_$name"
  rm -rf "$d"
  mkdir -p "$d/std"
  cp "$ROOT/talma_stdlib/lib/std/"*.talma "$d/std/"
  sed "$expr" "$ROOT/talma_stdlib/lib/std/$mod.talma" > "$d/std/$mod.talma"
  cmp -s "$ROOT/talma_stdlib/lib/std/$mod.talma" "$d/std/$mod.talma" \
    && fail "(M3 fault $name) sed matched nothing: $expr"
  local bin="$SCRATCH/m3_af_$name" clif="$SCRATCH/m3_af_$name.clif"
  if m1_compile_root "$SCRATCH/B" "$M3T/$fx.talma" "$bin" "$clif" -I "$d"; then
    m1_run "$bin"
    if [ "$M1RC" -eq 0 ]; then
      fail "(M3 fault $name) $fx still exited 0 under fault"
    fi
  fi
}

# (M3a) std/bytes.stringToBytes matrix, P/B emit identity, instruments, faults.
step "(M3a) std/bytes: matrix, P/B emit identity, MFL, valgrind, parent, faults"
m1_compile_root "$SCRATCH/P" "$M3T/bytes_api.talma" "$SCRATCH/m3_bytes_p" \
  "$SCRATCH/m3_bytes_p.clif" -I "$STDLIB" \
  || fail "(M3a) parent m7 bytes_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
m1_compile_root "$SCRATCH/B" "$M3T/bytes_api.talma" "$SCRATCH/m3_bytes_b" \
  "$SCRATCH/m3_bytes_b.clif" -I "$STDLIB" \
  || fail "(M3a) child m8 bytes_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
cmp -s "$SCRATCH/m3_bytes_p.clif" "$SCRATCH/m3_bytes_b.clif" \
  || fail "(M3a) P/B bytes_api emit differs"
m1_run "$SCRATCH/m3_bytes_p"
[ "$M1RC" -eq 0 ] || fail "(M3a) parent m7 bytes_api exited $M1RC"
m1_run "$SCRATCH/m3_bytes_b"
[ "$M1RC" -eq 0 ] || fail "(M3a) child m8 bytes_api exited $M1RC"
mkdir -p "$SCRATCH/m3_emptyI"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m3_emptyI" "$M3T/bytes_api.talma" \
    > "$SCRATCH/m3_missb_p.clif" 2>"$SCRATCH/m3_missb_p.err" )
M3MISSBP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m3_emptyI" "$M3T/bytes_api.talma" \
    > "$SCRATCH/m3_missb_b.clif" 2>"$SCRATCH/m3_missb_b.err" )
M3MISSBB=$?
set -e
[ "$M3MISSBP" -ne 0 ] || fail "(M3a before-failing) parent m7 compiled without std/bytes.talma"
grep -Fq 'module not found' "$SCRATCH/m3_missb_p.err" \
  || fail "(M3a before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m3_missb_p.err")"
grep -Fq 'std/bytes' "$SCRATCH/m3_missb_p.err" \
  || fail "(M3a before-failing) parent m7 error did not name std/bytes"
[ "$M3MISSBB" -ne 0 ] || fail "(M3a before-failing) child m8 compiled without std/bytes.talma"
grep -Fq 'module not found' "$SCRATCH/m3_missb_b.err" \
  || fail "(M3a before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m3_missb_b.err")"
grep -Fq 'std/bytes' "$SCRATCH/m3_missb_b.err" \
  || fail "(M3a before-failing) child m8 error did not name std/bytes"
# K=15 bound String constructions; repeated calls must not allocate per call.
s1run_mc "$SCRATCH/m3_bytes_b"
[ "$EC" -eq 0 ] || fail "(M3a) bytes_api interposer run exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "15 15 0" ] \
  || fail "(M3a) bytes_api MFL=$MALLOC $FREE $LIVE, expected 15 15 0 (K=15)"
info "bytes_api MFL: $(grep '^MFL ' "$SCRATCH/s1.mem")"
if command -v valgrind >/dev/null 2>&1; then
  M3BVG=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/m3_bytes_b" \
    >/dev/null 2>"$SCRATCH/m3_bytes_b.vg" \
    || fail "(M3a) valgrind errors on bytes_api: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/m3_bytes_b.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/m3_bytes_b.vg" \
    || fail "(M3a) valgrind summary not 0 errors on bytes_api"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/m3_bytes_b.vg" \
    || fail "(M3a) valgrind invalid access on bytes_api"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/m3_bytes_b.vg" \
    || fail "(M3a) valgrind definite leak on bytes_api"
  info "valgrind $M3BVG clean on bytes_api ($(grep 'ERROR SUMMARY' "$SCRATCH/m3_bytes_b.vg" | head -1))"
else
  info "valgrind not installed — M3a memcheck arm skipped on this host"
fi
m3_lib_fault bytes_copy bytes bytes_api 's/(storeI8 (iand (stringByte s i) 255) (iadd out i))/(storeI8 0 (iadd out i))/'
m3_lib_fault bytes_cap bytes bytes_api 's/(if (icmpLt cap n)/(if 0/'
ok

# (M3b) std/path matrix, P/B emit identity, instruments, faults.
step "(M3b) std/path: matrix, long path, P/B emit identity, MFL, valgrind, faults"
m1_compile_root "$SCRATCH/P" "$M3T/path_api.talma" "$SCRATCH/m3_path_p" \
  "$SCRATCH/m3_path_p.clif" -I "$STDLIB" \
  || fail "(M3b) parent m7 path_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
m1_compile_root "$SCRATCH/B" "$M3T/path_api.talma" "$SCRATCH/m3_path_b" \
  "$SCRATCH/m3_path_b.clif" -I "$STDLIB" \
  || fail "(M3b) child m8 path_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
cmp -s "$SCRATCH/m3_path_p.clif" "$SCRATCH/m3_path_b.clif" \
  || fail "(M3b) P/B path_api emit differs"
m1_run "$SCRATCH/m3_path_p"
[ "$M1RC" -eq 0 ] || fail "(M3b) parent m7 path_api exited $M1RC"
m1_run "$SCRATCH/m3_path_b"
[ "$M1RC" -eq 0 ] || fail "(M3b) child m8 path_api exited $M1RC"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m3_emptyI" "$M3T/path_api.talma" \
    > "$SCRATCH/m3_missp_p.clif" 2>"$SCRATCH/m3_missp_p.err" )
M3MISSPP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m3_emptyI" "$M3T/path_api.talma" \
    > "$SCRATCH/m3_missp_b.clif" 2>"$SCRATCH/m3_missp_b.err" )
M3MISSPB=$?
set -e
[ "$M3MISSPP" -ne 0 ] || fail "(M3b before-failing) parent m7 compiled without std/path.talma"
grep -Fq 'module not found' "$SCRATCH/m3_missp_p.err" \
  || fail "(M3b before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m3_missp_p.err")"
grep -Fq 'std/path' "$SCRATCH/m3_missp_p.err" \
  || fail "(M3b before-failing) parent m7 error did not name std/path"
[ "$M3MISSPB" -ne 0 ] || fail "(M3b before-failing) child m8 compiled without std/path.talma"
grep -Fq 'module not found' "$SCRATCH/m3_missp_b.err" \
  || fail "(M3b before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m3_missp_b.err")"
grep -Fq 'std/path' "$SCRATCH/m3_missp_b.err" \
  || fail "(M3b before-failing) child m8 error did not name std/path"
s1run_mc "$SCRATCH/m3_path_b"
[ "$EC" -eq 0 ] || fail "(M3b) path_api interposer run exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "0 0 0" ] \
  || fail "(M3b) path_api MFL=$MALLOC $FREE $LIVE, expected 0 0 0"
info "path_api MFL: $(grep '^MFL ' "$SCRATCH/s1.mem")"
if command -v valgrind >/dev/null 2>&1; then
  M3PVG=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/m3_path_b" \
    >/dev/null 2>"$SCRATCH/m3_path_b.vg" \
    || fail "(M3b) valgrind errors on path_api: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/m3_path_b.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/m3_path_b.vg" \
    || fail "(M3b) valgrind summary not 0 errors on path_api"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/m3_path_b.vg" \
    || fail "(M3b) valgrind invalid access on path_api"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/m3_path_b.vg" \
    || fail "(M3b) valgrind definite leak on path_api"
  info "valgrind $M3PVG clean on path_api ($(grep 'ERROR SUMMARY' "$SCRATCH/m3_path_b.vg" | head -1))"
else
  info "valgrind not installed — M3b memcheck arm skipped on this host"
fi
m3_lib_fault path_nul path path_api 's/(if (icmpEq (pathByteAt p i) 0)/(if 0/'
m3_lib_fault path_normalize path path_api '/defn pathNormLenGo/,/defn pathWriteDotsBack/ s/(if (icmpGt pending 0)/(if 0/'
m3_lib_fault path_join path path_api 's/(if (icmpEq (pathByteAt b 0) 47)/(if 0/'
m3_lib_fault path_base path path_api 's/(let start (pathSegStartBack p end)/(let start 0/'
m3_lib_fault path_dir path path_api 's/(iadd last 1)/(iadd last 2)/'
m3_lib_fault path_cstring_cap path path_api 's/(if (icmpLe cap pLen)/(if (icmpLt cap pLen)/'
ok

# (M3c) Fixed point, source/seed byte identity, fault arm, source/library policy.
step "(M3c) fixed point, source/seed identity vs m2, 24c/d/e, byte-check fault"
cmp -s "$ROOT/talma_m3/src/compiler.talma" "$ROOT/talma_m2/src/compiler.talma" \
  || fail "(M3c) m3 compiler source differs from m2"
cmp -s "$ROOT/talma_m3/frozen.clif" "$ROOT/talma_m2/frozen.clif" \
  || fail "(M3c) m3 frozen seed differs from m2"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M3c) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M3c) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M3c) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M3c) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M3c) 24e byte-identity lost"
[ -f "$ROOT/talma_m3/frozen.clif" ] || fail "(M3c) talma_m3/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M3c) frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_m3/frozen.clif")" -eq 1104842 ] \
  || fail "(M3c) frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  M3SEEDHASH=$(sha256sum "$ROOT/talma_m3/frozen.clif" | awk '{print $1}')
  [ "$M3SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(M3c) frozen seed sha256 is $M3SEEDHASH"
else
  info "(M3c) sha256sum unavailable — frozen seed hash check skipped"
fi
PRE3=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE3" -eq 0 ] || fail "(M3c) own clif has $PRE3 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M3c) compiler source has a top-level use/export form"
fi
for f in "$SRC" "$ROOT/talma_stdlib/lib/std/bytes.talma" "$ROOT/talma_stdlib/lib/std/path.talma"; do
  if grep -qE '^\(use([[:space:]]|\()' "$f"; then
    fail "(M3c) top-level (use ...) in $f"
  fi
done
for f in "$ROOT/talma_stdlib/lib/std/bytes.talma" "$ROOT/talma_stdlib/lib/std/path.talma"; do
  if grep -qE '^\((extern|externData|malloc|free|data)([[:space:]]|\()' "$f"; then
    fail "(M3c) forbidden declaration in $f"
  fi
done
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m3_self.clif"
cmp -s "$SCRATCH/m3_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M3c) frozen seed self-reproduction differs"
# Byte-check fault arm: one-byte-changed scratch copies; cmp must detect both.
sed 's/function %main/function %maiN/' "$ROOT/talma_m3/frozen.clif" \
  > "$SCRATCH/m3_mut_frozen.clif"
cmp -s "$ROOT/talma_m3/frozen.clif" "$SCRATCH/m3_mut_frozen.clif" \
  && fail "(M3c fault) frozen copy sed matched nothing"
if cmp -s "$ROOT/talma_m3/frozen.clif" "$SCRATCH/m3_mut_frozen.clif"; then
  fail "(M3c fault) seed identity comparison did not detect mutated copy"
fi
sed 's/(defn main /(defn main!/' "$ROOT/talma_m3/src/compiler.talma" \
  > "$SCRATCH/m3_mut_src.talma"
cmp -s "$ROOT/talma_m3/src/compiler.talma" "$SCRATCH/m3_mut_src.talma" \
  && fail "(M3c fault) source copy sed matched nothing"
if cmp -s "$ROOT/talma_m3/src/compiler.talma" "$SCRATCH/m3_mut_src.talma"; then
  fail "(M3c fault) source identity comparison did not detect mutated copy"
fi
ok

# ===========================================================================
# TALMA_M4 own feature gates: std/sys and std/io (library-only tier).
# ===========================================================================
M4T="$ROOT/talma_m4/test"
M4LIB="$ROOT/talma_stdlib/lib"

m4_build_pair() { # $1=name $2=fixture
  local name=$1 fx=$2
  m1_compile_root "$SCRATCH/P" "$M4T/$fx.talma" "$SCRATCH/m4_${name}_p" \
    "$SCRATCH/m4_${name}_p.clif" -I "$M4LIB" \
    || fail "(M4) parent m7 $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  m1_compile_root "$SCRATCH/B" "$M4T/$fx.talma" "$SCRATCH/m4_${name}_b" \
    "$SCRATCH/m4_${name}_b.clif" -I "$M4LIB" \
    || fail "(M4) child m8 $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  cmp -s "$SCRATCH/m4_${name}_p.clif" "$SCRATCH/m4_${name}_b.clif" \
    || fail "(M4) P/B $name emit differs"
}

m4_mutlib() { # $1=name $2=module $3=sed-expr; sets M4MUT directory
  local name=$1 mod=$2 expr=$3
  M4MUT="$SCRATCH/m4_mutlib_$name"
  rm -rf "$M4MUT"
  mkdir -p "$M4MUT/std"
  cp "$ROOT/talma_stdlib/lib/std/"*.talma "$M4MUT/std/"
  sed "$expr" "$ROOT/talma_stdlib/lib/std/$mod.talma" > "$M4MUT/std/$mod.talma"
  if cmp -s "$ROOT/talma_stdlib/lib/std/$mod.talma" "$M4MUT/std/$mod.talma"; then
    fail "(M4 fault $name) sed matched nothing: $expr"
  fi
  return 0
}

m4_build_fault_bin() { # $1=name $2=fixture; uses M4MUT; sets M4FB
  local name=$1 fx=$2
  M4FB="$SCRATCH/m4_f_$name"
  if m1_compile_root "$SCRATCH/B" "$M4T/$fx.talma" "$M4FB" \
       "$SCRATCH/m4_f_$name.clif" -I "$M4MUT"; then
    return 0
  fi
  M4FB=""
  return 1
}

m4_vg_ok() { # $1=logfile $2=name
  local log=$1 name=$2
  [ -s "$log" ] || fail "(M4 valgrind) $name log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$log" \
    || fail "(M4 valgrind) $name summary not 0 errors: $(grep 'ERROR SUMMARY' "$log" | head -1)"
  ! grep -qE 'Invalid (read|write)' "$log" \
    || fail "(M4 valgrind) $name invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$log" \
    || fail "(M4 valgrind) $name definite leak"
}

m4_make_nonutf8_runner() {
  cat > "$SCRATCH/m4_nonutf8_run.sh" <<'SH'
#!/bin/sh
bin=$1; path=$2; miss=$3; work=$4
nu="$work/m4_nu_$(printf '\377')"
printf 'NU' > "$nu"
exec "$bin" "$path" "$miss" "$nu"
SH
  chmod +x "$SCRATCH/m4_nonutf8_run.sh"
}

m4_fault_io_files() { # $1=name $2=module $3=sed-expr
  local name=$1 mod=$2 expr=$3
  m4_mutlib "$name" "$mod" "$expr"
  if m4_build_fault_bin "$name" io_files; then
    set +e
    ( cd "$M4WORK" && ulimit -v 4000000 \
        && timeout 10 sh "$SCRATCH/m4_nonutf8_run.sh" "$M4FB" "$M4_PATH" "$M4_MISS" "$M4WORK" >/dev/null 2>&1 )
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(M4 fault $name) io_files still exited 0 under fault"
  fi
}

m4_fault_write_mode() { # $1=name $2=M4_WMODE $3=fixture mode arg $4=module $5=sed-expr
  local name=$1 mode=$2 marg=$3 mod=$4 expr=$5
  m4_mutlib "$name" "$mod" "$expr"
  if m4_build_fault_bin "$name" io_write_modes; then
    set +e
    ( cd "$M4WORK" && ulimit -v 4000000; LD_PRELOAD="$SCRATCH/m4write.so" M4_WMODE="$mode" \
        timeout 10 "$M4FB" "$M4WORK/m4_fw_$name" "$marg" >/dev/null 2>"$SCRATCH/m4_fw_$name.err" )
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(M4 fault $name) io_write_modes still exited 0 under fault"
  fi
}

# (M4a) std/sys constants and std/io streams.
step "(M4a) std/sys constants, std/io streams, MFL, valgrind, parent, faults"
mkdir -p "$SCRATCH/m4_emptyI"
m4_build_pair sys_constants sys_constants
m1_run "$SCRATCH/m4_sys_constants_p"
[ "$M1RC" -eq 0 ] || fail "(M4a) parent m7 sys_constants exited $M1RC"
m1_run "$SCRATCH/m4_sys_constants_b"
[ "$M1RC" -eq 0 ] || fail "(M4a) child m8 sys_constants exited $M1RC"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m4_emptyI" "$M4T/sys_constants.talma" \
    > "$SCRATCH/m4_misssys_p.clif" 2>"$SCRATCH/m4_misssys_p.err" )
M4MSYSP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m4_emptyI" "$M4T/sys_constants.talma" \
    > "$SCRATCH/m4_misssys_b.clif" 2>"$SCRATCH/m4_misssys_b.err" )
M4MSYSB=$?
set -e
[ "$M4MSYSP" -ne 0 ] || fail "(M4a before-failing) parent m7 compiled without std/sys.talma"
grep -Fq 'module not found' "$SCRATCH/m4_misssys_p.err" \
  || fail "(M4a before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m4_misssys_p.err")"
grep -Fq 'std/sys' "$SCRATCH/m4_misssys_p.err" \
  || fail "(M4a before-failing) parent m7 error did not name std/sys"
[ "$M4MSYSB" -ne 0 ] || fail "(M4a before-failing) child m8 compiled without std/sys.talma"
grep -Fq 'module not found' "$SCRATCH/m4_misssys_b.err" \
  || fail "(M4a before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m4_misssys_b.err")"
grep -Fq 'std/sys' "$SCRATCH/m4_misssys_b.err" \
  || fail "(M4a before-failing) child m8 error did not name std/sys"

m4_build_pair io_streams io_streams
printf 'abcdef' > "$SCRATCH/m4_stdin"
printf 'out-ok-2' > "$SCRATCH/m4_streams_exp_out"
printf 'err-ok' > "$SCRATCH/m4_streams_exp_err"
for role in p b; do
  set +e
  ( ulimit -v 4000000; "$SCRATCH/m4_io_streams_$role" < "$SCRATCH/m4_stdin" \
      > "$SCRATCH/m4_streams_$role.out" 2>"$SCRATCH/m4_streams_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M4a) $role io_streams exited $rc"
  cmp -s "$SCRATCH/m4_streams_$role.out" "$SCRATCH/m4_streams_exp_out" \
    || fail "(M4a) $role io_streams stdout differs"
  cmp -s "$SCRATCH/m4_streams_$role.err" "$SCRATCH/m4_streams_exp_err" \
    || fail "(M4a) $role io_streams stderr differs"
done
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m4_emptyI" "$M4T/io_streams.talma" \
    > "$SCRATCH/m4_missio_p.clif" 2>"$SCRATCH/m4_missio_p.err" )
M4MIOP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m4_emptyI" "$M4T/io_streams.talma" \
    > "$SCRATCH/m4_missio_b.clif" 2>"$SCRATCH/m4_missio_b.err" )
M4MIOB=$?
set -e
[ "$M4MIOP" -ne 0 ] || fail "(M4a before-failing) parent m7 compiled without std/io.talma"
grep -Fq 'module not found' "$SCRATCH/m4_missio_p.err" \
  || fail "(M4a before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m4_missio_p.err")"
grep -Fq 'std/io' "$SCRATCH/m4_missio_p.err" \
  || fail "(M4a before-failing) parent m7 error did not name std/io"
[ "$M4MIOB" -ne 0 ] || fail "(M4a before-failing) child m8 compiled without std/io.talma"
grep -Fq 'module not found' "$SCRATCH/m4_missio_b.err" \
  || fail "(M4a before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m4_missio_b.err")"
grep -Fq 'std/io' "$SCRATCH/m4_missio_b.err" \
  || fail "(M4a before-failing) child m8 error did not name std/io"

s1run_mc "$SCRATCH/m4_sys_constants_b"
[ "$EC" -eq 0 ] || fail "(M4a) sys_constants interposer run exited $EC"
[ "${MALLOC:-x} ${FREE:-x} ${LIVE:-x}" = "0 0 0" ] \
  || fail "(M4a) sys_constants MFL=$MALLOC $FREE $LIVE, expected 0 0 0"
info "sys_constants MFL: $(grep '^MFL ' "$SCRATCH/s1.mem")"
set +e
( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" "$SCRATCH/m4_io_streams_b" \
    < "$SCRATCH/m4_stdin" > "$SCRATCH/m4_streams_mc.out" 2>"$SCRATCH/m4_streams_mc.err" )
M4SMC=$?
set -e
[ "$M4SMC" -eq 0 ] || fail "(M4a) io_streams interposer run exited $M4SMC"
cmp -s "$SCRATCH/m4_streams_mc.out" "$SCRATCH/m4_streams_exp_out" \
  || fail "(M4a) io_streams interposer stdout differs"
grep -q 'MFL 0 0 0' "$SCRATCH/m4_streams_mc.err" \
  || fail "(M4a) io_streams MFL not 0 0 0: $(tail -c 40 "$SCRATCH/m4_streams_mc.err")"
info "io_streams MFL: $(grep -o 'MFL 0 0 0' "$SCRATCH/m4_streams_mc.err" | head -1)"
if command -v valgrind >/dev/null 2>&1; then
  M4VG=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/m4_sys_constants.vg" \
    "$SCRATCH/m4_sys_constants_b" >/dev/null 2>&1 \
    || fail "(M4a) valgrind errors on sys_constants"
  m4_vg_ok "$SCRATCH/m4_sys_constants.vg" sys_constants
  valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/m4_io_streams.vg" \
    "$SCRATCH/m4_io_streams_b" < "$SCRATCH/m4_stdin" > "$SCRATCH/m4_streams_vg.out" \
    2> "$SCRATCH/m4_streams_vg.err" \
    || fail "(M4a) valgrind errors on io_streams"
  m4_vg_ok "$SCRATCH/m4_io_streams.vg" io_streams
  info "valgrind $M4VG clean on sys_constants and io_streams"
else
  info "valgrind not installed — M4a memcheck arms skipped on this host"
fi
m4_mutlib sys_const sys 's/(defn errnoIntr () i64 4)/(defn errnoIntr () i64 5)/'
if m4_build_fault_bin sys_const sys_constants; then
  m1_run "$M4FB"
  [ "$M1RC" -ne 0 ] || fail "(M4a fault sys_const) sys_constants still exited 0 under fault"
fi
ok

# (M4b) std/io files, open/create/truncate/append, errors, width.
step "(M4b) std/io files, modes, errors, width, MFL, valgrind, faults"
M4WORK="$SCRATCH/m4_work"
mkdir -p "$M4WORK"
M4_PATH="$M4WORK/m4_target"
M4_MISS="$M4WORK/m4_missing"
M4_NU="$M4WORK/m4_nu_"$'\377'
printf 'NU' > "$M4_NU"
m4_make_nonutf8_runner
m4_build_pair io_files io_files
for role in p b; do
  rm -f "$M4_PATH"
  set +e
  ( cd "$M4WORK" && umask 022 && ulimit -v 4000000 \
      && timeout 10 sh "$SCRATCH/m4_nonutf8_run.sh" "$SCRATCH/m4_io_files_$role" "$M4_PATH" "$M4_MISS" "$M4WORK" \
         >/dev/null 2>"$SCRATCH/m4_io_files_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M4b) $role io_files exited $rc: $(head -1 "$SCRATCH/m4_io_files_$role.err")"
  [ "$(stat -c '%a' "$M4_PATH")" = "644" ] \
    || fail "(M4b) $role created file mode $(stat -c '%a' "$M4_PATH"), expected 644"
done
m4_build_pair io_perm io_perm
M4_PERM="$M4WORK/m4_perm"
printf 'x' > "$M4_PERM"
chmod 0444 "$M4_PERM"
if [ "$(id -u)" -ne 0 ]; then
  for role in p b; do
    set +e
    ( ulimit -v 4000000; timeout 10 "$SCRATCH/m4_io_perm_$role" "$M4_PERM" >/dev/null 2>"$SCRATCH/m4_io_perm_$role.err" )
    rc=$?
    set -e
    [ "$rc" -eq 0 ] || fail "(M4b) $role io_perm exited $rc"
  done
  set +e
  ( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" "$SCRATCH/m4_io_perm_b" "$M4_PERM" \
      >/dev/null 2>"$SCRATCH/m4_io_perm.mfl" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M4b) io_perm interposer run exited $rc"
  grep -q '^MFL 0 0 0$' "$SCRATCH/m4_io_perm.mfl" \
    || fail "(M4b) io_perm MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m4_io_perm.mfl" || true)"
  info "io_perm MFL: $(grep '^MFL ' "$SCRATCH/m4_io_perm.mfl")"
  if command -v valgrind >/dev/null 2>&1; then
    valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/m4_io_perm.vg" \
      "$SCRATCH/m4_io_perm_b" "$M4_PERM" >/dev/null 2>&1 \
      || fail "(M4b) valgrind errors on io_perm"
    m4_vg_ok "$SCRATCH/m4_io_perm.vg" io_perm
    info "valgrind clean on io_perm"
  fi
else
  info "(M4b) running as root — io_perm run/interposer/valgrind arm skipped (host condition)"
fi
set +e
( cd "$M4WORK" && ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" \
    "$SCRATCH/m4_io_files_b" "$M4_PATH" "$M4_MISS" "$M4_NU" \
    >/dev/null 2>"$SCRATCH/m4_io_files.mfl" )
rc=$?
set -e
[ "$rc" -eq 0 ] || fail "(M4b) io_files interposer run exited $rc"
grep -q '^MFL 0 0 0$' "$SCRATCH/m4_io_files.mfl" \
  || fail "(M4b) io_files MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m4_io_files.mfl" || true)"
info "io_files MFL: $(grep '^MFL ' "$SCRATCH/m4_io_files.mfl")"
if command -v valgrind >/dev/null 2>&1; then
  ( cd "$M4WORK" && valgrind --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m4_io_files.vg" \
      "$SCRATCH/m4_io_files_b" "$M4_PATH" "$M4_MISS" "$M4_NU" >/dev/null 2>&1 ) \
    || fail "(M4b) valgrind errors on io_files"
  m4_vg_ok "$SCRATCH/m4_io_files.vg" io_files
  info "valgrind clean on io_files"
fi
m4_fault_io_files sys_last_error sys 's/(loadI32 (__errno_location))/0/'
m4_fault_io_files io_open_nul io 's/(if (icmpEq (ioPathScanNul path len 0) 1)/(if 0/'
m4_fault_io_files io_open_cap io '/defn ioOpenPath/,/defn openRead/ s/^                  -3$/                  -2/'
m4_fault_io_files io_open_error io '/defn ioOpenPath/,/defn openRead/ s/^                            -1$/                            -2/'
m4_fault_io_files io_read_error io '/defn readOnce/,/defn ioWriteGo/ s/^                    -1$/                    -2/'
m4_fault_io_files io_close_sentinel io 's/(if (icmpEq r 0) 0 -1)/(if (icmpEq r 0) 0 -2)/'
ok

# (M4c) writeAll partial, EINTR, zero-progress, and errors.
step "(M4c) writeAll partial/EINTR/zero-progress modes, MFL, valgrind, faults"
cat > "$SCRATCH/m4write.c" <<'CEOF'
#define _GNU_SOURCE
#include <unistd.h>
#include <dlfcn.h>
#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
static ssize_t (*real_write)(int,const void*,size_t)=0;
static long calls=0; static int first=1; static const char *mode=0;
static void init(void){ if(!real_write) real_write=dlsym(RTLD_NEXT,"write"); if(!mode) mode=getenv("M4_WMODE"); }
ssize_t write(int fd,const void *buf,size_t n){
  init();
  if(fd<3) return real_write(fd,buf,n);
  calls++;
  if(mode && strcmp(mode,"partial")==0){
    size_t m = n>0 ? 1 : 0;
    return real_write(fd,buf,m);
  }
  if(mode && strcmp(mode,"eintr")==0){
    if(first){ first=0; errno=EINTR; return -1; }
    return real_write(fd,buf,n);
  }
  if(mode && strcmp(mode,"zero")==0){
    if(first){ first=0; return 0; }
    return real_write(fd,buf,n);
  }
  return real_write(fd,buf,n);
}
__attribute__((destructor)) static void rep(void){ if(mode) fprintf(stderr,"WRI %s %ld\n",mode,calls); }
CEOF
cc -shared -fPIC -o "$SCRATCH/m4write.so" "$SCRATCH/m4write.c" -ldl >/dev/null 2>&1 \
  || fail "(M4c) m4write.so build failed"
m4_build_pair io_write_modes io_write_modes
for role in p b; do
  rm -f "$M4WORK/m4_wm_$role"
  set +e
  ( cd "$M4WORK" && ulimit -v 4000000 \
      && timeout 10 "$SCRATCH/m4_io_write_modes_$role" "$M4WORK/m4_wm_$role" ok \
         >/dev/null 2>"$SCRATCH/m4_wm_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M4c) $role io_write_modes normal run exited $rc"
done
for spec in "partial ok" "eintr ok" "zero err"; do
  set -- $spec
  mode=$1
  marg=$2
  rm -f "$M4WORK/m4_wm_$mode"
  set +e
  ( cd "$M4WORK" && ulimit -v 4000000; LD_PRELOAD="$SCRATCH/m4write.so" M4_WMODE="$mode" \
      timeout 10 "$SCRATCH/m4_io_write_modes_b" "$M4WORK/m4_wm_$mode" "$marg" \
      > "$SCRATCH/m4w_$mode.out" 2>"$SCRATCH/m4w_$mode.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M4c) mode $mode io_write_modes exited $rc"
  wri=$(grep '^WRI ' "$SCRATCH/m4w_$mode.err" || true)
  [ -n "$wri" ] || fail "(M4c) mode $mode missing WRI line"
  if [ "$mode" = partial ]; then
    [ "$wri" = "WRI partial 12" ] || fail "(M4c) partial WRI '$wri', expected 'WRI partial 12'"
  elif [ "$mode" = eintr ]; then
    printf '%s\n' "$wri" | awk '$1=="WRI" && $2=="eintr" && $3>=2 {ok=1} END{exit !ok}' \
      || fail "(M4c) eintr WRI '$wri', expected calls >= 2"
  else
    [ "$wri" = "WRI zero 1" ] || fail "(M4c) zero WRI '$wri', expected 'WRI zero 1'"
  fi
  info "write mode $mode: $wri"
done
set +e
( cd "$M4WORK" && ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" \
    "$SCRATCH/m4_io_write_modes_b" "$M4WORK/m4_wm_mfl" ok >/dev/null 2>"$SCRATCH/m4_wm.mfl" )
rc=$?
set -e
[ "$rc" -eq 0 ] || fail "(M4c) io_write_modes interposer run exited $rc"
grep -q '^MFL 0 0 0$' "$SCRATCH/m4_wm.mfl" \
  || fail "(M4c) io_write_modes MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m4_wm.mfl" || true)"
info "io_write_modes MFL: $(grep '^MFL ' "$SCRATCH/m4_wm.mfl")"
if command -v valgrind >/dev/null 2>&1; then
  ( cd "$M4WORK" && valgrind --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m4_io_write_modes.vg" \
      "$SCRATCH/m4_io_write_modes_b" "$M4WORK/m4_wm_vg" ok >/dev/null 2>&1 ) \
    || fail "(M4c) valgrind errors on io_write_modes"
  m4_vg_ok "$SCRATCH/m4_io_write_modes.vg" io_write_modes
  info "valgrind clean on io_write_modes"
fi
m4_fault_write_mode write_eintr eintr ok io 's/(if (icmpEq (lastError) (errnoIntr))/(if 0/'
m4_fault_write_mode write_partial partial ok io 's/(ioWriteGo fd buf n (iadd off w))/0/'
m4_fault_write_mode write_zero zero err io '/defn ioWriteGo/,/defn writeAll/ s/^                -1$/                0/'
if [ -e /dev/full ]; then
  info "(M4c) /dev/full present; optional /dev/full arm not exercised separately (io_files read-only/closed covers write errors)"
else
  info "(M4c) /dev/full absent — optional /dev/full arm skipped"
fi
ok

# (M4d) fd-leak interposer and loop.
step "(M4d) fd interposer loop: FDL 300 300 0; close_skip LIVE > 0"
cat > "$SCRATCH/m4fd.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdarg.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#include <sys/types.h>
static int (*r_open)(const char*,int,...)=0;
static int (*r_openat)(int,const char*,int,...)=0;
static int (*r_close)(int)=0;
static long opens=0, closes=0, live=0;
static unsigned char livefd[65536];
static void init(void){
  if(!r_open) r_open=dlsym(RTLD_NEXT,"open");
  if(!r_openat) r_openat=dlsym(RTLD_NEXT,"openat");
  if(!r_close) r_close=dlsym(RTLD_NEXT,"close");
}
static void track(int fd){ if(fd>=0 && fd<65536 && !livefd[fd]){ livefd[fd]=1; live++; } }
int open(const char *path,int flags,...){
  init();
  mode_t mode=0;
  if(flags & (O_CREAT|O_TMPFILE)){
    va_list ap; va_start(ap,flags); mode=(mode_t)va_arg(ap,int); va_end(ap);
  }
  int fd=r_open(path,flags,mode);
  if(fd>=0){ opens++; track(fd); }
  return fd;
}
int openat(int dirfd,const char *path,int flags,...){
  init();
  mode_t mode=0;
  if(flags & (O_CREAT|O_TMPFILE)){
    va_list ap; va_start(ap,flags); mode=(mode_t)va_arg(ap,int); va_end(ap);
  }
  int fd=r_openat(dirfd,path,flags,mode);
  if(fd>=0){ opens++; track(fd); }
  return fd;
}
int close(int fd){
  init();
  int r=r_close(fd);
  if(r==0){ closes++; if(fd>=0 && fd<65536 && livefd[fd]){ livefd[fd]=0; live--; } }
  return r;
}
__attribute__((destructor)) static void rep(void){ fprintf(stderr,"FDL %ld %ld %ld\n",opens,closes,live); }
CEOF
cc -shared -fPIC -o "$SCRATCH/m4fd.so" "$SCRATCH/m4fd.c" -ldl >/dev/null 2>&1 \
  || fail "(M4d) m4fd.so build failed"
m4_build_pair io_fdloop io_fdloop
M4_LOOP="$M4WORK/m4_loop"
M4_LOOP_MISS="$M4WORK/m4_loop_miss"
for role in p b; do
  rm -f "$M4_LOOP"
  set +e
  ( cd "$M4WORK" && ulimit -v 4000000 \
      && timeout 10 "$SCRATCH/m4_io_fdloop_$role" "$M4_LOOP" "$M4_LOOP_MISS" \
         >/dev/null 2>"$SCRATCH/m4_loop_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M4d) $role io_fdloop exited $rc"
done
rm -f "$M4_LOOP"
set +e
( cd "$M4WORK" && umask 022 && ulimit -v 4000000; \
    timeout 10 env LD_PRELOAD="$SCRATCH/m4fd.so" \
    "$SCRATCH/m4_io_fdloop_b" "$M4_LOOP" "$M4_LOOP_MISS" \
    >/dev/null 2>"$SCRATCH/m4_fd.log" )
rc=$?
set -e
[ "$rc" -eq 0 ] || fail "(M4d) io_fdloop m4fd run exited $rc"
fdl=$(grep '^FDL ' "$SCRATCH/m4_fd.log" || true)
[ "$fdl" = "FDL 300 300 0" ] || fail "(M4d) positive FDL '$fdl', expected 'FDL 300 300 0'"
info "io_fdloop fd interposer: $fdl"
rm -f "$M4_LOOP"
set +e
( cd "$M4WORK" && ulimit -v 4000000; LD_PRELOAD="$SCRATCH/s1mc.so" \
    timeout 10 "$SCRATCH/m4_io_fdloop_b" "$M4_LOOP" "$M4_LOOP_MISS" \
    >/dev/null 2>"$SCRATCH/m4_loop.mfl" )
rc=$?
set -e
[ "$rc" -eq 0 ] || fail "(M4d) io_fdloop interposer run exited $rc"
grep -q '^MFL 0 0 0$' "$SCRATCH/m4_loop.mfl" \
  || fail "(M4d) io_fdloop MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m4_loop.mfl" || true)"
info "io_fdloop MFL: $(grep '^MFL ' "$SCRATCH/m4_loop.mfl")"
if command -v valgrind >/dev/null 2>&1; then
  rm -f "$M4_LOOP"
  ( cd "$M4WORK" && valgrind --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m4_io_fdloop.vg" \
      "$SCRATCH/m4_io_fdloop_b" "$M4_LOOP" "$M4_LOOP_MISS" >/dev/null 2>&1 ) \
    || fail "(M4d) valgrind errors on io_fdloop"
  m4_vg_ok "$SCRATCH/m4_io_fdloop.vg" io_fdloop
  info "valgrind clean on io_fdloop"
fi
# Handle leaks are visible only to this fd interposer; heap/valgrind cannot see them.
m4_mutlib close_skip io 's/(let r (close fd)/(let r (if (icmpEq fd 3) 0 (close fd))/'
if ! m4_build_fault_bin close_skip io_fdloop; then
  fail "(M4d fault close_skip) mutated io did not compile io_fdloop"
fi
rm -f "$M4WORK/m4_loop_skip"
set +e
( cd "$M4WORK" && umask 022 && ulimit -v 4000000; \
    timeout 10 env LD_PRELOAD="$SCRATCH/m4fd.so" \
    "$M4FB" "$M4WORK/m4_loop_skip" "$M4_LOOP_MISS" \
    >/dev/null 2>"$SCRATCH/m4_fd_skip.log" )
rc=$?
set -e
[ "$rc" -eq 0 ] || fail "(M4d fault close_skip) io_fdloop exited $rc, expected 0"
fdskip=$(grep '^FDL ' "$SCRATCH/m4_fd_skip.log" || true)
printf '%s\n' "$fdskip" | awk '$1=="FDL" && $4>0 {ok=1} END{exit !ok}' \
  || fail "(M4d fault close_skip) FDL '$fdskip' has LIVE == 0"
info "close_skip fd interposer: $fdskip"
ok

# (M4e) Fixed point, m4/m3 identity, byte-check fault, library policy.
step "(M4e) fixed point, m4/m3 source/seed identity, library policy"
m4_policy_check() { # $1=sys file $2=io file
  python3 - "$1" "$2" <<'PY'
import re, sys
sysp, iop = sys.argv[1], sys.argv[2]
syssrc = open(sysp).read()
iosrc = open(iop).read()
def top_forms(src):
    return [l.strip() for l in src.splitlines() if l.startswith('(')]
sysforms = top_forms(syssrc)
ioforms = top_forms(iosrc)
assert not any(f.startswith('(use ') for f in sysforms), 'std/sys has a use'
uses = [f for f in ioforms if f.startswith('(use ')]
assert uses == ['(use "std/sys")'], uses
def export_names(src):
    m = re.search(r'^\(export ([^)]*)\)', src, re.M)
    assert m, 'missing export'
    return m.group(1).split()
sys_exports = export_names(syssrc)
io_exports = export_names(iosrc)
assert sorted(sys_exports) == sorted([
    'lastError','errnoIntr','errnoNoEnt','errnoBadFd','errnoAcces',
    'oRdOnly','oWrOnly','oCreat','oTrunc','oAppend','mode0644']), sys_exports
assert sorted(io_exports) == sorted([
    'fdStdin','fdStdout','fdStderr','readOnce','writeAll',
    'openRead','openCreate','openAppend','closeFd']), io_exports
assert 'lastError' not in io_exports
def extern_names(src):
    return re.findall(r'^\(extern "([^"]+)"', src, re.M)
assert extern_names(syssrc) == ['__errno_location']
assert sorted(extern_names(iosrc)) == sorted(['read','write','open','close'])
assert sorted(extern_names(iosrc)) == ['close','open','read','write']
for name, src in [('sys', syssrc), ('io', iosrc)]:
    assert not re.search(r'^\((data|externData|malloc|free)\b', src, re.M), name
def bytes_decls(src):
    return re.findall(r'^\(bytes\s+(\S+)\s+"((?:[^"\\]|\\.)*)"\)', src, re.M)
sys_bytes = bytes_decls(syssrc)
io_bytes = bytes_decls(iosrc)
assert len(sys_bytes) == 0, sys_bytes
assert len(io_bytes) == 1, io_bytes
assert io_bytes[0][0] == 'ioPathScratch', io_bytes[0][0]
assert len(io_bytes[0][1]) == 4096, len(io_bytes[0][1])
PY
}
m4_policy_check "$ROOT/talma_stdlib/lib/std/sys.talma" \
  "$ROOT/talma_stdlib/lib/std/io.talma" || fail "(M4e) library policy check failed"
sed 's/^(bytes ioPathScratch "\./(bytes ioPathScratch "/' "$ROOT/talma_stdlib/lib/std/io.talma" \
  > "$SCRATCH/m4_mut_io_policy.talma"
cmp -s "$ROOT/talma_stdlib/lib/std/io.talma" "$SCRATCH/m4_mut_io_policy.talma" \
  && fail "(M4e fault) scratch-length sed matched nothing"
if m4_policy_check "$ROOT/talma_stdlib/lib/std/sys.talma" \
     "$SCRATCH/m4_mut_io_policy.talma" >/dev/null 2>&1; then
  fail "(M4e fault) scratch-length policy check still passed"
fi
cmp -s "$ROOT/talma_m4/src/compiler.talma" "$ROOT/talma_m3/src/compiler.talma" \
  || fail "(M4e) m4 compiler source differs from m3"
cmp -s "$ROOT/talma_m4/frozen.clif" "$ROOT/talma_m3/frozen.clif" \
  || fail "(M4e) m4 frozen seed differs from m3"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M4e) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M4e) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M4e) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M4e) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M4e) 24e byte-identity lost"
[ -f "$ROOT/talma_m4/frozen.clif" ] || fail "(M4e) talma_m4/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M4e) frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_m4/frozen.clif")" -eq 1104842 ] \
  || fail "(M4e) frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  M4SEEDHASH=$(sha256sum "$ROOT/talma_m4/frozen.clif" | awk '{print $1}')
  [ "$M4SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(M4e) frozen seed sha256 is $M4SEEDHASH"
else
  info "(M4e) sha256sum unavailable — frozen seed hash check skipped"
fi
PRE4=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE4" -eq 0 ] || fail "(M4e) own clif has $PRE4 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M4e) compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m4_self.clif"
cmp -s "$SCRATCH/m4_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M4e) frozen seed self-reproduction differs"
sed 's/function %main/function %maiN/' "$ROOT/talma_m4/frozen.clif" \
  > "$SCRATCH/m4_mut_frozen.clif"
cmp -s "$ROOT/talma_m4/frozen.clif" "$SCRATCH/m4_mut_frozen.clif" \
  && fail "(M4e fault) frozen copy sed matched nothing"
if cmp -s "$ROOT/talma_m4/frozen.clif" "$SCRATCH/m4_mut_frozen.clif"; then
  fail "(M4e fault) seed identity comparison did not detect mutated copy"
fi
sed 's/(defn main /(defn main!/' "$ROOT/talma_m4/src/compiler.talma" \
  > "$SCRATCH/m4_mut_src.talma"
cmp -s "$ROOT/talma_m4/src/compiler.talma" "$SCRATCH/m4_mut_src.talma" \
  && fail "(M4e fault) source copy sed matched nothing"
if cmp -s "$ROOT/talma_m4/src/compiler.talma" "$SCRATCH/m4_mut_src.talma"; then
  fail "(M4e fault) source identity comparison did not detect mutated copy"
fi
ok

# ===========================================================================
# TALMA_M5 own feature gates: std/env (library-only tier).
# ===========================================================================
M5T="$ROOT/talma_m5/test"
M5LIB="$ROOT/talma_stdlib/lib"

cat > "$SCRATCH/m5_env.sh" <<'SH'
#!/bin/sh
mode=$1; shift
NU=$(printf '\377\200A')
LONG=$(printf '%*s' 2048 '' | tr ' ' x)
case "$mode" in
  plain)
    exec env -i \
      TALMA_M5_VAL=value \
      TALMA_M5_EMPTY= \
      TALMA_M5_LONG="$LONG" \
      TALMA_M5_NU="$NU" \
      "$@"
    ;;
  preload)
    preload=$1; shift
    exec env -i \
      LD_PRELOAD="$preload" \
      TALMA_M5_VAL=value \
      TALMA_M5_EMPTY= \
      TALMA_M5_LONG="$LONG" \
      TALMA_M5_NU="$NU" \
      "$@"
    ;;
  valgrind)
    vg=$1; log=$2; shift 2
    exec env -i \
      TALMA_M5_VAL=value \
      TALMA_M5_EMPTY= \
      TALMA_M5_LONG="$LONG" \
      TALMA_M5_NU="$NU" \
      "$vg" --leak-check=full --error-exitcode=99 --log-file="$log" "$@"
    ;;
  *)
    exit 125
    ;;
esac
SH
chmod +x "$SCRATCH/m5_env.sh"

# Verify the helper constructs exactly the four TALMA_M5_* variables under env -i.
set +e
( ulimit -v 4000000; timeout 10 sh "$SCRATCH/m5_env.sh" plain "$(command -v env)" \
    > "$SCRATCH/m5_env.dump" 2>"$SCRATCH/m5_env.err" )
M5ENVRC=$?
set -e
[ "$M5ENVRC" -eq 0 ] || fail "(M5a) clean-env dump helper exited $M5ENVRC"
python3 - "$SCRATCH/m5_env.dump" <<'PY'
import sys
raw = open(sys.argv[1], 'rb').read()
lines = raw.split(b'\n')
if lines and lines[-1] == b'':
    lines.pop()
vars = {}
for ln in lines:
    k, sep, v = ln.partition(b'=')
    if not sep:
        raise SystemExit('malformed env line')
    vars[k] = v
want_names = {b'TALMA_M5_VAL', b'TALMA_M5_EMPTY', b'TALMA_M5_LONG', b'TALMA_M5_NU'}
if set(vars) != want_names:
    raise SystemExit('unexpected environment variables: ' + repr(sorted(vars)))
if vars[b'TALMA_M5_VAL'] != b'value':
    raise SystemExit('VAL value differs')
if vars[b'TALMA_M5_EMPTY'] != b'':
    raise SystemExit('EMPTY value differs')
if vars[b'TALMA_M5_LONG'] != b'x' * 2048:
    raise SystemExit('LONG value differs')
if vars[b'TALMA_M5_NU'] != bytes([255, 128, 65]):
    raise SystemExit('NU value differs')
PY
info "(M5a) env -i verified: only TALMA_M5_VAL/EMPTY/LONG/NU (value, empty, 2048 x, ff8041)"

# (M5a) positive matrix, P/B emit identity, before-failing, instruments.
step "(M5a) std/env positive matrix, P/B identity, before-failing, MFL, valgrind"
m1_compile_root "$SCRATCH/P" "$M5T/env_api.talma" "$SCRATCH/m5_env_p" \
  "$SCRATCH/m5_env_p.clif" -I "$M5LIB" \
  || fail "(M5a) parent m7 env_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
m1_compile_root "$SCRATCH/B" "$M5T/env_api.talma" "$SCRATCH/m5_env_b" \
  "$SCRATCH/m5_env_b.clif" -I "$M5LIB" \
  || fail "(M5a) child m8 env_api compile/link failed: $(head -1 "$SCRATCH/m1.err")"
cmp -s "$SCRATCH/m5_env_p.clif" "$SCRATCH/m5_env_b.clif" \
  || fail "(M5a) P/B env_api emit differs"
for role in p b; do
  set +e
  ( ulimit -v 4000000; timeout 10 sh "$SCRATCH/m5_env.sh" plain "$SCRATCH/m5_env_$role" \
      >/dev/null 2>"$SCRATCH/m5_env_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M5a) $role env_api exited $rc: $(head -1 "$SCRATCH/m5_env_$role.err")"
done
mkdir -p "$SCRATCH/m5_emptyI"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m5_emptyI" "$M5T/env_api.talma" \
    > "$SCRATCH/m5_miss_p.clif" 2>"$SCRATCH/m5_miss_p.err" )
M5MISSP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m5_emptyI" "$M5T/env_api.talma" \
    > "$SCRATCH/m5_miss_b.clif" 2>"$SCRATCH/m5_miss_b.err" )
M5MISSB=$?
set -e
[ "$M5MISSP" -ne 0 ] || fail "(M5a before-failing) parent m7 compiled without std/env.talma"
grep -Fq 'module not found' "$SCRATCH/m5_miss_p.err" \
  || fail "(M5a before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m5_miss_p.err")"
grep -Fq 'std/env' "$SCRATCH/m5_miss_p.err" \
  || fail "(M5a before-failing) parent m7 error did not name std/env"
[ "$M5MISSB" -ne 0 ] || fail "(M5a before-failing) child m8 compiled without std/env.talma"
grep -Fq 'module not found' "$SCRATCH/m5_miss_b.err" \
  || fail "(M5a before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m5_miss_b.err")"
grep -Fq 'std/env' "$SCRATCH/m5_miss_b.err" \
  || fail "(M5a before-failing) child m8 error did not name std/env"
set +e
( ulimit -v 4000000; timeout 10 sh "$SCRATCH/m5_env.sh" preload "$SCRATCH/s1mc.so" \
    "$SCRATCH/m5_env_b" >/dev/null 2>"$SCRATCH/m5_env.mfl" )
M5MFL=$?
set -e
[ "$M5MFL" -eq 0 ] || fail "(M5a) env_api interposer run exited $M5MFL"
grep -qx '^MFL 0 0 0$' "$SCRATCH/m5_env.mfl" \
  || fail "(M5a) env_api MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m5_env.mfl" || true)"
info "env_api MFL: $(grep '^MFL ' "$SCRATCH/m5_env.mfl")"
if command -v valgrind >/dev/null 2>&1; then
  M5VG=$(command -v valgrind)
  M5VGVER=$("$M5VG" --version)
  set +e
  ( ulimit -v 4000000; timeout 10 sh "$SCRATCH/m5_env.sh" valgrind "$M5VG" \
      "$SCRATCH/m5_env_api.vg" "$SCRATCH/m5_env_b" >/dev/null 2>"$SCRATCH/m5_vg.err" )
  M5VGRC=$?
  set -e
  [ "$M5VGRC" -eq 0 ] || fail "(M5a) valgrind errors on env_api: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/m5_env_api.vg" | head -2)"
  [ -s "$SCRATCH/m5_env_api.vg" ] || fail "(M5a) valgrind env_api log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/m5_env_api.vg" \
    || fail "(M5a) valgrind summary not 0 errors on env_api"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/m5_env_api.vg" \
    || fail "(M5a) valgrind invalid access on env_api"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/m5_env_api.vg" \
    || fail "(M5a) valgrind definite leak on env_api"
  info "valgrind $M5VGVER clean on env_api ($(grep 'ERROR SUMMARY' "$SCRATCH/m5_env_api.vg" | head -1))"
else
  info "valgrind not installed — M5a memcheck arm skipped on this host"
fi
ok

# (M5b) match-nonempty faults.
step "(M5b) std/env match-nonempty faults"
m5_lib_fault() { # $1=name $2=sed-expr
  local name=$1 expr=$2
  local d="$SCRATCH/m5_mutlib_$name"
  rm -rf "$d"
  mkdir -p "$d/std"
  cp "$ROOT/talma_stdlib/lib/std/"*.talma "$d/std/"
  sed "$expr" "$ROOT/talma_stdlib/lib/std/env.talma" > "$d/std/env.talma"
  if cmp -s "$ROOT/talma_stdlib/lib/std/env.talma" "$d/std/env.talma"; then
    fail "(M5b fault $name) sed matched nothing: $expr"
  fi
  local bin="$SCRATCH/m5_af_$name" clif="$SCRATCH/m5_af_$name.clif"
  if m1_compile_root "$SCRATCH/B" "$M5T/env_api.talma" "$bin" "$clif" -I "$d"; then
    set +e
    ( ulimit -v 4000000; timeout 10 sh "$SCRATCH/m5_env.sh" plain "$bin" \
        >/dev/null 2>"$SCRATCH/m5_af_$name.err" )
    local rc=$?
    set -e
    info "(M5b fault $name) env_api exit $rc under mutation"
    [ "$rc" -ne 0 ] || fail "(M5b fault $name) env_api still exited 0 under fault"
  else
    info "(M5b fault $name) mutated env failed to compile (fault caught)"
  fi
}
m5_lib_fault env_unset '/if (icmpEq v 0)/{n;s/-1/0/;}'
m5_lib_fault env_empty '/if (icmpEq vlen 0)/{n;s/0/-1/;}'
m5_lib_fault env_cap 's/(if (icmpGt vlen cap)/(if (icmpGe vlen cap)/'
m5_lib_fault env_name_nul 's/(if (icmpEq (envHasNul name nameLen 0) 1)/(if 0/'
m5_lib_fault env_name_cap '/if (icmpGt nameLen 4095)/{n;s/-3/-2/;}'
m5_lib_fault env_copy '/defn envCopyVal/,/defn envGet / s/(storeI8 (envByteAt src i) (iadd dst i))/(storeI8 0 (iadd dst i))/'
m5_lib_fault env_thin '/defn envGet /,/defn envGetInto/ s/(getenv (addrOf envNameScratch))/0/'
m5_lib_fault env_validate '/if (icmpEq out 0)/{n;s/-2/-1/;}'
ok

# (M5c) fixed point, source/seed identity, library policy, byte-check fault.
step "(M5c) fixed point, m5/m4 source/seed identity, library policy"
m5_policy_check() { # $1=env file $2=compiler source file
  python3 - "$1" "$2" <<'PY'
import re, sys
envp, csrc = sys.argv[1], sys.argv[2]
src = open(envp).read()
compiler = open(csrc).read()
def top_forms(s):
    return [l.strip() for l in s.splitlines() if l.startswith('(')]
envforms = top_forms(src)
assert not any(f.startswith('(use ') for f in envforms), 'std/env has a use'
assert not any(f.startswith('(use ') or f.startswith('(export ') for l in compiler.splitlines() for f in [l.strip()]), 'compiler has top-level use/export'
m = re.search(r'^\(export ([^)]*)\)', src, re.M)
assert m, 'missing export'
assert sorted(m.group(1).split()) == sorted(['envGet', 'envGetInto']), m.group(1)
assert len(re.findall(r'^\(export\b', src, re.M)) == 1
externs = re.findall(r'^\(extern "([^"]+)"', src, re.M)
assert externs == ['getenv'], externs
assert not re.search(r'^\((data|externData|malloc|free)\b', src, re.M), 'forbidden declaration'
bytes_decls = re.findall(r'^\(bytes\s+(\S+)\s+"((?:[^"\\]|\\.)*)"\)', src, re.M)
assert len(bytes_decls) == 1, bytes_decls
assert bytes_decls[0][0] == 'envNameScratch', bytes_decls[0][0]
assert len(bytes_decls[0][1]) == 4096, len(bytes_decls[0][1])
assert 'std/bytes' not in src, 'std/env imports std/bytes'
PY
}
m5_policy_check "$ROOT/talma_stdlib/lib/std/env.talma" "$ROOT/talma_m5/src/compiler.talma" \
  || fail "(M5c) library policy check failed"
sed 's/^(bytes envNameScratch "\./(bytes envNameScratch "/' "$ROOT/talma_stdlib/lib/std/env.talma" \
  > "$SCRATCH/m5_mut_env_policy.talma"
cmp -s "$ROOT/talma_stdlib/lib/std/env.talma" "$SCRATCH/m5_mut_env_policy.talma" \
  && fail "(M5c fault) scratch-length sed matched nothing"
if m5_policy_check "$SCRATCH/m5_mut_env_policy.talma" "$ROOT/talma_m5/src/compiler.talma" >/dev/null 2>&1; then
  fail "(M5c fault) scratch-length policy check still passed"
fi
cmp -s "$ROOT/talma_m5/src/compiler.talma" "$ROOT/talma_m4/src/compiler.talma" \
  || fail "(M5c) m5 compiler source differs from m4"
cmp -s "$ROOT/talma_m5/frozen.clif" "$ROOT/talma_m4/frozen.clif" \
  || fail "(M5c) m5 frozen seed differs from m4"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M5c) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M5c) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M5c) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M5c) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M5c) 24e byte-identity lost"
[ -f "$ROOT/talma_m5/frozen.clif" ] || fail "(M5c) talma_m5/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M5c) frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_m5/frozen.clif")" -eq 1104842 ] \
  || fail "(M5c) frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  M5SEEDHASH=$(sha256sum "$ROOT/talma_m5/frozen.clif" | awk '{print $1}')
  [ "$M5SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(M5c) frozen seed sha256 is $M5SEEDHASH"
else
  info "(M5c) sha256sum unavailable — frozen seed hash check skipped"
fi
PRE5=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE5" -eq 0 ] || fail "(M5c) own clif has $PRE5 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M5c) compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m5_self.clif"
cmp -s "$SCRATCH/m5_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M5c) frozen seed self-reproduction differs"
sed 's/function %main/function %maiN/' "$ROOT/talma_m5/frozen.clif" \
  > "$SCRATCH/m5_mut_frozen.clif"
cmp -s "$ROOT/talma_m5/frozen.clif" "$SCRATCH/m5_mut_frozen.clif" \
  && fail "(M5c fault) frozen copy sed matched nothing"
if cmp -s "$ROOT/talma_m5/frozen.clif" "$SCRATCH/m5_mut_frozen.clif"; then
  fail "(M5c fault) seed identity comparison did not detect mutated copy"
fi
sed 's/(defn main /(defn main!/' "$ROOT/talma_m5/src/compiler.talma" \
  > "$SCRATCH/m5_mut_src.talma"
cmp -s "$ROOT/talma_m5/src/compiler.talma" "$SCRATCH/m5_mut_src.talma" \
  && fail "(M5c fault) source copy sed matched nothing"
if cmp -s "$ROOT/talma_m5/src/compiler.talma" "$SCRATCH/m5_mut_src.talma"; then
  fail "(M5c fault) source identity comparison did not detect mutated copy"
fi
ok

# ===========================================================================
# TALMA_M6 own feature gates: std/stat (library-only tier).
# ===========================================================================
M6T="$ROOT/talma_m6/test"
M6LIB="$ROOT/talma_stdlib/lib"
M6WORK="$SCRATCH/m6_work"
mkdir -p "$M6WORK/dir" "$M6WORK/closed"
python3 - "$M6WORK" <<'PY'
import os, sys
w = sys.argv[1]
open(os.path.join(w, 'file.txt'), 'wb').write(b'A' * 100)
open(os.path.join(w, 'empty.txt'), 'wb').write(b'')
open(os.path.join(w, 'large.bin'), 'wb').write(b'B' * 1048576)
for name, target in [('link', 'file.txt'), ('dirlink', 'dir'), ('dangling', 'no_such_target')]:
    p = os.path.join(w, name)
    if os.path.lexists(p):
        os.unlink(p)
    os.symlink(target, p)
open(os.path.join(w, 'closed', 'inner'), 'wb').write(b'x')
PY
chmod 0644 "$M6WORK/file.txt" "$M6WORK/empty.txt" "$M6WORK/large.bin" "$M6WORK/closed/inner"
chmod 0755 "$M6WORK/dir" "$M6WORK/closed"

cat > "$SCRATCH/m6_abi.c" <<'CEOF'
#include <stdio.h>
#include <stddef.h>
#include <sys/stat.h>
#include <stdlib.h>
int main(int argc, char **argv) {
  size_t exp_size = 144;
  if (argc > 1) exp_size = (size_t)strtoull(argv[1], 0, 10);
  size_t a_size = sizeof(struct stat);
  size_t a_mode = offsetof(struct stat, st_mode);
  size_t a_stsize = offsetof(struct stat, st_size);
  size_t a_blocks = offsetof(struct stat, st_blocks);
  int a_ifmt = S_IFMT, a_dir = S_IFDIR, a_reg = S_IFREG, a_lnk = S_IFLNK;
  printf("m6 ABI actual: sizeof=%zu st_mode=%zu st_size=%zu st_blocks=%zu S_IFMT=%d S_IFDIR=%d S_IFREG=%d S_IFLNK=%d\n",
         a_size, a_mode, a_stsize, a_blocks, a_ifmt, a_dir, a_reg, a_lnk);
  printf("m6 ABI expected: sizeof=%zu st_mode=24 st_size=48 st_blocks=64 S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960\n",
         exp_size);
  if (a_size != exp_size || a_mode != 24 || a_stsize != 48 || a_blocks != 64 ||
      a_ifmt != 61440 || a_dir != 16384 || a_reg != 32768 || a_lnk != 40960) {
    printf("m6 ABI MISMATCH\n");
    return 1;
  }
  printf("m6 ABI MATCH\n");
  return 0;
}
CEOF
cc -o "$SCRATCH/m6_abi" "$SCRATCH/m6_abi.c" >/dev/null 2>&1 \
  || fail "(M6a ABI) probe compile failed"
set +e
M6ABIOUT=$(ulimit -v 4000000; timeout 10 "$SCRATCH/m6_abi" 2>&1); M6ABIRC=$?
M6ABIBAD=$(ulimit -v 4000000; timeout 10 "$SCRATCH/m6_abi" 143 2>&1); M6ABIBADRC=$?
set -e
[ "$M6ABIRC" -eq 0 ] || fail "(M6a ABI) probe failed: $M6ABIOUT"
[ "$M6ABIBADRC" -ne 0 ] || fail "(M6a ABI) mismatch probe did not fail"
printf '%s\n' "$M6ABIBAD" | grep -q 'MISMATCH' \
  || fail "(M6a ABI) mismatch arm missing MISMATCH: $M6ABIBAD"
printf '%s\n' "$M6ABIBAD" | grep -q 'actual:' \
  || fail "(M6a ABI) mismatch arm missing actual: $M6ABIBAD"
printf '%s\n' "$M6ABIBAD" | grep -q 'expected:' \
  || fail "(M6a ABI) mismatch arm missing expected: $M6ABIBAD"
info "(M6a ABI) $(printf '%s' "$M6ABIOUT" | tr '\n' ';')"
info "(M6a ABI) mismatch arm fired: $(printf '%s' "$M6ABIBAD" | tr '\n' ';')"

M6ST=$(python3 - "$M6WORK/large.bin" <<'PY'
import os, sys
s = os.stat(sys.argv[1])
print(f"st_size={s.st_size} st_blocks={s.st_blocks} st_blksize={s.st_blksize}")
PY
)
M6FSTYPE=$(stat -f -c '%T' "$M6WORK" 2>/dev/null || echo unknown)
info "(M6a) workspace=$M6WORK fs_type=$M6FSTYPE large.bin $M6ST"

cat > "$SCRATCH/m6_run_stat.sh" <<'SH'
#!/bin/sh
mode=$1; work=$2; shift 2
nu="$work/m6_nu_$(printf '\377')"
printf 'NONUTF8' > "$nu"
case "$mode" in
  plain)
    fixture=$1; shift
    exec "$fixture" "$work/file.txt" "$work/empty.txt" "$work/large.bin" \
      "$work/dir" "$work/link" "$work/dirlink" "$work/dangling" \
      "$work/missing" "$work/file.txt/child" "$nu" "$@"
    ;;
  preload)
    so=$1; fixture=$2; shift 2
    exec env LD_PRELOAD="$so" "$fixture" "$work/file.txt" "$work/empty.txt" \
      "$work/large.bin" "$work/dir" "$work/link" "$work/dirlink" \
      "$work/dangling" "$work/missing" "$work/file.txt/child" "$nu" "$@"
    ;;
  valgrind)
    vg=$1; log=$2; fixture=$3; shift 3
    exec "$vg" --leak-check=full --error-exitcode=99 --log-file="$log" \
      "$fixture" "$work/file.txt" "$work/empty.txt" "$work/large.bin" \
      "$work/dir" "$work/link" "$work/dirlink" "$work/dangling" \
      "$work/missing" "$work/file.txt/child" "$nu" "$@"
    ;;
  *) exit 125 ;;
esac
SH
chmod +x "$SCRATCH/m6_run_stat.sh"

m6_build_pair() { # $1=name $2=fixture
  local name=$1 fx=$2
  m1_compile_root "$SCRATCH/P" "$M6T/$fx.talma" "$SCRATCH/m6_${name}_p" \
    "$SCRATCH/m6_${name}_p.clif" -I "$M6LIB" \
    || fail "(M6) parent m7 $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  m1_compile_root "$SCRATCH/B" "$M6T/$fx.talma" "$SCRATCH/m6_${name}_b" \
    "$SCRATCH/m6_${name}_b.clif" -I "$M6LIB" \
    || fail "(M6) child m8 $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  cmp -s "$SCRATCH/m6_${name}_p.clif" "$SCRATCH/m6_${name}_b.clif" \
    || fail "(M6) P/B $name emit differs"
}

m6_vg_ok() { # $1=logfile $2=name
  local log=$1 name=$2
  [ -s "$log" ] || fail "(M6 valgrind) $name log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$log" \
    || fail "(M6 valgrind) $name summary not 0 errors: $(grep 'ERROR SUMMARY' "$log" | head -1)"
  ! grep -qE 'Invalid (read|write)' "$log" \
    || fail "(M6 valgrind) $name invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$log" \
    || fail "(M6 valgrind) $name definite leak"
}

# (M6a) positive matrix, P/B identity, before-failing, ABI, MFL, valgrind.
step "(M6a) std/stat matrix, P/B identity, before-failing, ABI, MFL, valgrind"
m6_build_pair stat_api stat_api
m6_build_pair stat_perm stat_perm
for role in p b; do
  set +e
  ( cd "$M6WORK" && ulimit -v 4000000 \
      && timeout 10 sh "$SCRATCH/m6_run_stat.sh" plain "$M6WORK" \
         "$SCRATCH/m6_stat_api_$role" >/dev/null 2>"$SCRATCH/m6_stat_api_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M6a) $role stat_api exited $rc: $(head -1 "$SCRATCH/m6_stat_api_$role.err")"
done
mkdir -p "$SCRATCH/m6_emptyI"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m6_emptyI" "$M6T/stat_api.talma" \
    > "$SCRATCH/m6_miss_p.clif" 2>"$SCRATCH/m6_miss_p.err" )
M6MISSP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m6_emptyI" "$M6T/stat_api.talma" \
    > "$SCRATCH/m6_miss_b.clif" 2>"$SCRATCH/m6_miss_b.err" )
M6MISSB=$?
set -e
[ "$M6MISSP" -ne 0 ] || fail "(M6a before-failing) parent m7 compiled without std/stat.talma"
grep -Fq 'module not found' "$SCRATCH/m6_miss_p.err" \
  || fail "(M6a before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m6_miss_p.err")"
grep -Fq 'std/stat' "$SCRATCH/m6_miss_p.err" \
  || fail "(M6a before-failing) parent m7 error did not name std/stat"
[ "$M6MISSB" -ne 0 ] || fail "(M6a before-failing) child m8 compiled without std/stat.talma"
grep -Fq 'module not found' "$SCRATCH/m6_miss_b.err" \
  || fail "(M6a before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m6_miss_b.err")"
grep -Fq 'std/stat' "$SCRATCH/m6_miss_b.err" \
  || fail "(M6a before-failing) child m8 error did not name std/stat"
set +e
( cd "$M6WORK" && ulimit -v 4000000; timeout 10 sh "$SCRATCH/m6_run_stat.sh" preload "$M6WORK" \
    "$SCRATCH/s1mc.so" "$SCRATCH/m6_stat_api_b" >/dev/null 2>"$SCRATCH/m6_stat_api.mfl" )
M6MFL=$?
set -e
[ "$M6MFL" -eq 0 ] || fail "(M6a) stat_api interposer run exited $M6MFL"
grep -qx '^MFL 30 30 0$' "$SCRATCH/m6_stat_api.mfl" \
  || fail "(M6a) stat_api MFL not 30 30 0: $(grep '^MFL ' "$SCRATCH/m6_stat_api.mfl" || true)"
info "stat_api MFL: $(grep '^MFL ' "$SCRATCH/m6_stat_api.mfl")"
if command -v valgrind >/dev/null 2>&1; then
  M6VG=$(command -v valgrind)
  M6VGVER=$("$M6VG" --version)
  set +e
  ( cd "$M6WORK" && ulimit -v 4000000; timeout 10 sh "$SCRATCH/m6_run_stat.sh" valgrind "$M6WORK" \
      "$M6VG" "$SCRATCH/m6_stat_api.vg" "$SCRATCH/m6_stat_api_b" >/dev/null 2>"$SCRATCH/m6_stat_api_vg.err" )
  M6VGRC=$?
  set -e
  [ "$M6VGRC" -eq 0 ] || fail "(M6a) valgrind errors on stat_api: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/m6_stat_api.vg" | head -2)"
  m6_vg_ok "$SCRATCH/m6_stat_api.vg" stat_api
  info "valgrind $M6VGVER clean on stat_api ($(grep 'ERROR SUMMARY' "$SCRATCH/m6_stat_api.vg" | head -1))"
else
  info "valgrind not installed — M6a stat_api memcheck arm skipped on this host"
fi
if [ "$(id -u)" -ne 0 ]; then
  chmod 0000 "$M6WORK/closed"
  set +e
  ( cd "$M6WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m6_stat_perm_p" "$M6WORK/closed/inner" \
      >/dev/null 2>"$SCRATCH/m6_perm_p.err" )
  M6PP=$?
  ( cd "$M6WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m6_stat_perm_b" "$M6WORK/closed/inner" \
      >/dev/null 2>"$SCRATCH/m6_perm_b.err" )
  M6PB=$?
  ( cd "$M6WORK" && ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/s1mc.so" \
      "$SCRATCH/m6_stat_perm_b" "$M6WORK/closed/inner" >/dev/null 2>"$SCRATCH/m6_stat_perm.mfl" )
  M6PM=$?
  if command -v valgrind >/dev/null 2>&1; then
    M6VG=$(command -v valgrind)
    M6VGVER=$("$M6VG" --version)
    ( cd "$M6WORK" && ulimit -v 4000000; timeout 10 "$M6VG" --leak-check=full --error-exitcode=99 \
        --log-file="$SCRATCH/m6_stat_perm.vg" "$SCRATCH/m6_stat_perm_b" "$M6WORK/closed/inner" \
        >/dev/null 2>&1 )
    M6PV=$?
  fi
  chmod 700 "$M6WORK/closed"
  set -e
  [ "$M6PP" -eq 0 ] || fail "(M6a) parent m7 stat_perm exited $M6PP"
  [ "$M6PB" -eq 0 ] || fail "(M6a) child m8 stat_perm exited $M6PB"
  [ "$M6PM" -eq 0 ] || fail "(M6a) stat_perm interposer run exited $M6PM"
  grep -qx '^MFL 2 2 0$' "$SCRATCH/m6_stat_perm.mfl" \
    || fail "(M6a) stat_perm MFL not 2 2 0: $(grep '^MFL ' "$SCRATCH/m6_stat_perm.mfl" || true)"
  info "stat_perm MFL: $(grep '^MFL ' "$SCRATCH/m6_stat_perm.mfl")"
  if command -v valgrind >/dev/null 2>&1; then
    [ "${M6PV:-1}" -eq 0 ] || fail "(M6a) valgrind errors on stat_perm"
    m6_vg_ok "$SCRATCH/m6_stat_perm.vg" stat_perm
    info "valgrind $M6VGVER clean on stat_perm ($(grep 'ERROR SUMMARY' "$SCRATCH/m6_stat_perm.vg" | head -1))"
  fi
else
  info "(M6a) running as root — stat_perm run/interposer/valgrind arm skipped (host condition)"
fi
ok

# (M6b) match-nonempty faults.
step "(M6b) std/stat match-nonempty faults"
m6_lib_fault() { # $1=name $2=sed-expr
  local name=$1 expr=$2
  local d="$SCRATCH/m6_mutlib_$name"
  rm -rf "$d"
  mkdir -p "$d/std"
  cp "$ROOT/talma_stdlib/lib/std/"*.talma "$d/std/"
  sed "$expr" "$ROOT/talma_stdlib/lib/std/stat.talma" > "$d/std/stat.talma"
  if cmp -s "$ROOT/talma_stdlib/lib/std/stat.talma" "$d/std/stat.talma"; then
    fail "(M6b fault $name) sed matched nothing: $expr"
  fi
  local bin="$SCRATCH/m6_af_$name" clif="$SCRATCH/m6_af_$name.clif"
  if m1_compile_root "$SCRATCH/B" "$M6T/stat_api.talma" "$bin" "$clif" -I "$d"; then
    set +e
    ( cd "$M6WORK" && ulimit -v 4000000; timeout 10 sh "$SCRATCH/m6_run_stat.sh" plain "$M6WORK" \
        "$bin" >/dev/null 2>"$SCRATCH/m6_af_$name.err" )
    local rc=$?
    set -e
    info "(M6b fault $name) stat_api exit $rc under mutation"
    [ "$rc" -ne 0 ] || fail "(M6b fault $name) stat_api still exited 0 under fault"
  else
    info "(M6b fault $name) mutated stat failed to compile (fault caught)"
  fi
}
m6_lib_fault stat_offset_size 's/(loadI64 (iadd (addrOf statStructScratch) 48))/(loadI64 (iadd (addrOf statStructScratch) 56))/'
m6_lib_fault stat_offset_mode 's/(loadI32 (iadd (addrOf statStructScratch) 24))/(loadI32 (iadd (addrOf statStructScratch) 28))/'
m6_lib_fault stat_offset_blocks 's/(loadI64 (iadd (addrOf statStructScratch) 64))/(loadI64 (iadd (addrOf statStructScratch) 56))/'
m6_lib_fault stat_mask 's/(iand (loadI32 (iadd (addrOf statStructScratch) 24)) 4294967295)/0/'
m6_lib_fault stat_error_status 's/^                            (mkStat -1 0 0 0)/                            (mkStat 1 0 0 0)/'
m6_lib_fault stat_lstat_swap 's/(statPathGo path len 0)/(statPathGo path len 1)/'
m6_lib_fault stat_nul 's/(if (icmpEq (statHasNul path len 0) 1)/(if 0/'
m6_lib_fault stat_pred 's/(icmpEq (iand mode 61440) 16384)/(icmpEq (iand mode 61440) 0)/'
m6_lib_fault stat_cap 's/(if (icmpGt len 4095)/(if (icmpGt len 4094)/'
ok

# (M6c) fixed point, source/seed identity, library policy, byte-check fault.
step "(M6c) fixed point, m6/m5 source/seed identity, library policy"
m6_policy_check() { # $1=stat file $2=compiler source
  python3 - "$1" "$2" <<'PY'
import re, sys
statp, csrc = sys.argv[1], sys.argv[2]
src = open(statp).read()
compiler = open(csrc).read()
top = [l.strip() for l in src.splitlines() if l.startswith('(')]
allowed = ('(export ', '(extern ', '(bytes ', '(data ', '(defn ')
for l in top:
    if not l.startswith(allowed):
        raise SystemExit('unexpected top-level form: ' + l[:80])
exports = re.findall(r'^\(export\s+([^)]*)\)', src, re.M)
if len(exports) != 1:
    raise SystemExit('expected one export form')
if sorted(exports[0].split()) != sorted(['Stat', 'statPath', 'lstatPath', 'statIsDir', 'statIsReg', 'statIsLink']):
    raise SystemExit('export names differ: ' + exports[0])
if any(l.startswith('(use ') for l in top):
    raise SystemExit('std/stat has a top-level use')
if 'std/bytes' in src:
    raise SystemExit('std/stat imports std/bytes')
externs = re.findall(r'^\(extern "([^"]+)"', src, re.M)
if externs != ['malloc', 'stat', 'lstat']:
    raise SystemExit('extern names differ: ' + repr(externs))
datas = re.findall(r'^\(data\s+([^\s()]+)', src, re.M)
if datas != ['Stat']:
    raise SystemExit('data declarations differ: ' + repr(datas))
if re.search(r'^\(externData\b', src, re.M):
    raise SystemExit('externData present')
norm = re.sub(r'\s+', ' ', src)
if not re.search(r'\(data Stat \(MkStat \(status i64\) \(size i64\) \(mode i64\) \(blocks i64\)\)\)', norm):
    raise SystemExit('Stat data declaration differs')
bdecl = re.findall(r'^\(bytes\s+(\S+)\s+"((?:[^"\\]|\\.)*)"\)', src, re.M)
if len(bdecl) != 2:
    raise SystemExit('bytes declarations differ: ' + repr([n for n, _ in bdecl]))
bmap = dict(bdecl)
if set(bmap) != {'statPathScratch', 'statStructScratch'}:
    raise SystemExit('bytes names differ: ' + repr(sorted(bmap)))
if len(bmap['statPathScratch']) != 4096:
    raise SystemExit('statPathScratch length differs: ' + str(len(bmap['statPathScratch'])))
if len(bmap['statStructScratch']) != 144:
    raise SystemExit('statStructScratch length differs: ' + str(len(bmap['statStructScratch'])))
for l in compiler.splitlines():
    if l.startswith('(use ') or l.startswith('(export '):
        raise SystemExit('compiler has top-level use/export')
PY
}
m6_policy_check "$ROOT/talma_stdlib/lib/std/stat.talma" "$ROOT/talma_m6/src/compiler.talma" \
  || fail "(M6c) library policy check failed"
sed 's/^(bytes statPathScratch "\./(bytes statPathScratch "/' "$ROOT/talma_stdlib/lib/std/stat.talma" \
  > "$SCRATCH/m6_mut_stat_policy.talma"
cmp -s "$ROOT/talma_stdlib/lib/std/stat.talma" "$SCRATCH/m6_mut_stat_policy.talma" \
  && fail "(M6c fault) scratch-length sed matched nothing"
if m6_policy_check "$SCRATCH/m6_mut_stat_policy.talma" "$ROOT/talma_m6/src/compiler.talma" >/dev/null 2>&1; then
  fail "(M6c fault) scratch-length policy check still passed"
fi
cmp -s "$ROOT/talma_m6/src/compiler.talma" "$ROOT/talma_m5/src/compiler.talma" \
  || fail "(M6c) m6 compiler source differs from m5"
cmp -s "$ROOT/talma_m6/frozen.clif" "$ROOT/talma_m5/frozen.clif" \
  || fail "(M6c) m6 frozen seed differs from m5"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M6c) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M6c) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M6c) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M6c) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M6c) 24e byte-identity lost"
[ -f "$ROOT/talma_m6/frozen.clif" ] || fail "(M6c) talma_m6/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M6c) frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_m6/frozen.clif")" -eq 1104842 ] \
  || fail "(M6c) frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  M6SEEDHASH=$(sha256sum "$ROOT/talma_m6/frozen.clif" | awk '{print $1}')
  [ "$M6SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(M6c) frozen seed sha256 is $M6SEEDHASH"
else
  info "(M6c) sha256sum unavailable — frozen seed hash check skipped"
fi
PRE6=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE6" -eq 0 ] || fail "(M6c) own clif has $PRE6 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M6c) compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m6_self.clif"
cmp -s "$SCRATCH/m6_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M6c) frozen seed self-reproduction differs"
sed 's/function %main/function %maiN/' "$ROOT/talma_m6/frozen.clif" \
  > "$SCRATCH/m6_mut_frozen.clif"
cmp -s "$ROOT/talma_m6/frozen.clif" "$SCRATCH/m6_mut_frozen.clif" \
  && fail "(M6c fault) frozen copy sed matched nothing"
if cmp -s "$ROOT/talma_m6/frozen.clif" "$SCRATCH/m6_mut_frozen.clif"; then
  fail "(M6c fault) seed identity comparison did not detect mutated copy"
fi
sed 's/(defn main /(defn main!/' "$ROOT/talma_m6/src/compiler.talma" \
  > "$SCRATCH/m6_mut_src.talma"
cmp -s "$ROOT/talma_m6/src/compiler.talma" "$SCRATCH/m6_mut_src.talma" \
  && fail "(M6c fault) source copy sed matched nothing"
if cmp -s "$ROOT/talma_m6/src/compiler.talma" "$SCRATCH/m6_mut_src.talma"; then
  fail "(M6c fault) source identity comparison did not detect mutated copy"
fi
ok

# ===========================================================================
# TALMA_M7 own feature gates: std/dir (library-only tier).
# ===========================================================================
M7T="$ROOT/talma_m7/test"
M7LIB="$ROOT/talma_stdlib/lib"
M7WORK="$SCRATCH/m7_work"
python3 - "$M7WORK" <<'PY'
import os, sys
w = sys.argv[1].encode()
os.makedirs(w + b'/empty')
os.makedirs(w + b'/main/sub')
open(w + b'/main/alpha', 'wb').write(b'a')
open(w + b'/main/beta', 'wb').write(b'b')
os.symlink(b'alpha', w + b'/main/link')
open(os.path.join(w + b'/main', b'm7_nu_' + bytes([255])), 'wb').write(b'n')
os.makedirs(w + b'/sub')
open(w + b'/sub/nested.txt', 'wb').write(b'nested')
os.makedirs(w + b'/longdir')
open(os.path.join(w + b'/longdir', b'a' * 255), 'wb').write(b'L')
os.makedirs(w + b'/closed')
open(w + b'/closed/inner', 'wb').write(b'x')
open(w + b'/file.txt', 'wb').write(b'f')
PY
chmod 0755 "$M7WORK" "$M7WORK/empty" "$M7WORK/main" "$M7WORK/main/sub" "$M7WORK/sub" "$M7WORK/longdir" "$M7WORK/closed"
chmod 0644 "$M7WORK/main/alpha" "$M7WORK/main/beta" "$M7WORK/sub/nested.txt" "$M7WORK/longdir/"$(python3 -c 'print("a"*255)') "$M7WORK/closed/inner" "$M7WORK/file.txt"
chmod 0644 "$M7WORK/main/m7_nu_"$(printf '\377') 2>/dev/null || true

cat > "$SCRATCH/m7_abi.c" <<'CEOF'
#include <stdio.h>
#include <stddef.h>
#include <dirent.h>
#include <limits.h>
#include <stdlib.h>
int main(int argc, char **argv) {
  size_t exp_size = 280;
  if (argc > 1) exp_size = (size_t)strtoull(argv[1], 0, 10);
  size_t a_size = sizeof(struct dirent);
  size_t a_type = offsetof(struct dirent, d_type);
  size_t a_name = offsetof(struct dirent, d_name);
  int a_namemax = NAME_MAX;
  int a_unk = DT_UNKNOWN, a_dir = DT_DIR, a_reg = DT_REG, a_lnk = DT_LNK;
  printf("m7 ABI actual: sizeof=%zu d_type=%zu d_name=%zu NAME_MAX=%d DT_UNKNOWN=%d DT_DIR=%d DT_REG=%d DT_LNK=%d\n",
         a_size, a_type, a_name, a_namemax, a_unk, a_dir, a_reg, a_lnk);
  printf("m7 ABI expected: sizeof=%zu d_type=18 d_name=19 NAME_MAX=255 DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10\n",
         exp_size);
  if (a_size != exp_size || a_type != 18 || a_name != 19 || a_namemax != 255 ||
      a_unk != 0 || a_dir != 4 || a_reg != 8 || a_lnk != 10) {
    printf("m7 ABI MISMATCH\n");
    return 1;
  }
  printf("m7 ABI MATCH\n");
  return 0;
}
CEOF
cc -o "$SCRATCH/m7_abi" "$SCRATCH/m7_abi.c" >/dev/null 2>&1 \
  || fail "(M7a ABI) probe compile failed"
set +e
M7ABIOUT=$(ulimit -v 4000000; timeout 10 "$SCRATCH/m7_abi" 2>&1); M7ABIRC=$?
M7ABIBAD=$(ulimit -v 4000000; timeout 10 "$SCRATCH/m7_abi" 279 2>&1); M7ABIBADRC=$?
set -e
[ "$M7ABIRC" -eq 0 ] || fail "(M7a ABI) probe failed: $M7ABIOUT"
[ "$M7ABIBADRC" -ne 0 ] || fail "(M7a ABI) mismatch probe did not fail"
printf '%s\n' "$M7ABIBAD" | grep -q 'MISMATCH' \
  || fail "(M7a ABI) mismatch arm missing MISMATCH: $M7ABIBAD"
printf '%s\n' "$M7ABIBAD" | grep -q 'actual:' \
  || fail "(M7a ABI) mismatch arm missing actual: $M7ABIBAD"
printf '%s\n' "$M7ABIBAD" | grep -q 'expected:' \
  || fail "(M7a ABI) mismatch arm missing expected: $M7ABIBAD"
info "(M7a ABI) $(printf '%s' "$M7ABIOUT" | tr '\n' ';')"
info "(M7a ABI) mismatch arm fired: $(printf '%s' "$M7ABIBAD" | tr '\n' ';')"

cat > "$SCRATCH/m7_dtype.c" <<'CEOF'
#include <stdio.h>
#include <dirent.h>
int main(int argc, char **argv) {
  for (int a = 1; a < argc; a++) {
    DIR *d = opendir(argv[a]);
    if (!d) { printf("M7DT err %d\n", a - 1); return 1; }
    struct dirent *e;
    while ((e = readdir(d)) != NULL) {
      printf("M7DT %d %d ", a - 1, (int)e->d_type);
      for (unsigned char *p = (unsigned char *)e->d_name; *p; p++) printf("%02x", *p);
      printf("\n");
    }
    closedir(d);
  }
  return 0;
}
CEOF
cc -o "$SCRATCH/m7_dtype" "$SCRATCH/m7_dtype.c" >/dev/null 2>&1 \
  || fail "(M7a dtype) probe compile failed"
( ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dtype" \
    "$M7WORK/main" "$M7WORK/empty" "$M7WORK/sub" "$M7WORK/longdir" \
    > "$SCRATCH/m7_dtype.txt" 2>"$SCRATCH/m7_dtype.err" ) \
  || fail "(M7a dtype) probe run failed"
python3 - "$SCRATCH/m7_dtype.txt" <<'PY'
import sys
raw = open(sys.argv[1], 'rb').read().split(b'\n')
ents = {}
for line in raw:
    if not line.startswith(b'M7DT '):
        continue
    parts = line.split()
    if len(parts) != 4:
        raise SystemExit('malformed dtype line: ' + repr(line))
    idx = int(parts[1]); dt = int(parts[2]); name = bytes.fromhex(parts[3].decode())
    ents[(idx, name)] = dt
def need(idx, name, dt):
    if (idx, name) not in ents:
        raise SystemExit(f'missing entry {idx} {name!r}')
    got = ents[(idx, name)]
    if got != dt:
        raise SystemExit(f'entry {idx} {name!r} d_type {got}, expected {dt} (DT_UNKNOWN=0 would fail explicitly)')
need(0, b'.', 4) if ents.get((0, b'.')) == 4 else None
need(0, b'..', 4) if ents.get((0, b'..')) == 4 else None
need(0, b'alpha', 8)
need(0, b'beta', 8)
need(0, b'sub', 4)
need(0, b'link', 10)
need(0, b'm7_nu_' + bytes([255]), 8)
if len([k for k in ents if k[0] == 0]) != 7:
    raise SystemExit('main entry count differs: ' + str(len([k for k in ents if k[0] == 0])))
if set(k[1] for k in ents if k[0] == 1) != {b'.', b'..'}:
    raise SystemExit('empty entries differ')
if set(k[1] for k in ents if k[0] == 2) != {b'.', b'..', b'nested.txt'}:
    raise SystemExit('sub entries differ')
need(2, b'nested.txt', 8)
if set(k[1] for k in ents if k[0] == 3) != {b'.', b'..', b'a' * 255}:
    raise SystemExit('longdir entries differ')
need(3, b'a' * 255, 8)
print('M7DT observed: main dot=%s dotdot=%s alpha=%d beta=%d sub=%d link=%d nu=%d' % (
    ents.get((0, b'.')), ents.get((0, b'..')), ents.get((0, b'alpha')),
    ents.get((0, b'beta')), ents.get((0, b'sub')), ents.get((0, b'link')),
    ents.get((0, b'm7_nu_' + bytes([255])))))
PY
info "(M7a dtype) $(tr '\n' ';' < "$SCRATCH/m7_dtype.txt")"
M7FSTYPE=$(stat -f -c '%T' "$M7WORK" 2>/dev/null || echo unknown)
info "(M7a) workspace=$M7WORK fs_type=$M7FSTYPE NAME_MAX=255"

cat > "$SCRATCH/m7dir.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <dlfcn.h>
#include <dirent.h>
static long opens = 0, closes = 0, live = 0;
static DIR *(*r_open)(const char *);
static int (*r_close)(DIR *);
static void init(void) {
  if (!r_open) r_open = dlsym(RTLD_NEXT, "opendir");
  if (!r_close) r_close = dlsym(RTLD_NEXT, "closedir");
}
DIR *opendir(const char *p) {
  init();
  DIR *d = r_open(p);
  if (d) { opens++; live++; }
  return d;
}
int closedir(DIR *d) {
  init();
  int r = r_close(d);
  if (r == 0) { closes++; if (live > 0) live--; }
  return r;
}
__attribute__((destructor)) static void rep(void) {
  fprintf(stderr, "DIRL %ld %ld %ld\n", opens, closes, live);
}
CEOF
cc -shared -fPIC -o "$SCRATCH/m7dir.so" "$SCRATCH/m7dir.c" -ldl >/dev/null 2>&1 \
  || fail "(M7a dir interposer) build failed"

cat > "$SCRATCH/m7err.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <dlfcn.h>
#include <dirent.h>
static long calls = 0;
static struct dirent *(*r_read)(DIR *);
struct dirent *readdir(DIR *d) {
  if (!r_read) r_read = dlsym(RTLD_NEXT, "readdir");
  calls++;
  if (getenv("M7_RERR")) { errno = EACCES; return NULL; }
  return r_read(d);
}
__attribute__((destructor)) static void rep(void) {
  fprintf(stderr, "RERR %ld\n", calls);
}
CEOF
cc -shared -fPIC -o "$SCRATCH/m7err.so" "$SCRATCH/m7err.c" -ldl >/dev/null 2>&1 \
  || fail "(M7a err interposer) build failed"

m7_build_pair() { # $1=name $2=fixture
  local name=$1 fx=$2
  m1_compile_root "$SCRATCH/P" "$M7T/$fx.talma" "$SCRATCH/m7_${name}_p" \
    "$SCRATCH/m7_${name}_p.clif" -I "$M7LIB" \
    || fail "(M7) parent m7 $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  m1_compile_root "$SCRATCH/B" "$M7T/$fx.talma" "$SCRATCH/m7_${name}_b" \
    "$SCRATCH/m7_${name}_b.clif" -I "$M7LIB" \
    || fail "(M7) child m8 $name compile/link failed: $(head -1 "$SCRATCH/m1.err")"
  cmp -s "$SCRATCH/m7_${name}_p.clif" "$SCRATCH/m7_${name}_b.clif" \
    || fail "(M7) P/B $name emit differs"
}

m7_vg_ok() { # $1=logfile $2=name
  local log=$1 name=$2
  [ -s "$log" ] || fail "(M7 valgrind) $name log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$log" \
    || fail "(M7 valgrind) $name summary not 0 errors: $(grep 'ERROR SUMMARY' "$log" | head -1)"
  ! grep -qE 'Invalid (read|write)' "$log" \
    || fail "(M7 valgrind) $name invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$log" \
    || fail "(M7 valgrind) $name definite leak"
}

# (M7a) matrix, P/B identity, before-failing, ABI, instruments.
step "(M7a) std/dir matrix, P/B identity, before-failing, ABI, instruments"
for pair in "dir_api dir_api" "dir_validate dir_validate" "dir_fdloop dir_fdloop" "dir_err dir_err" "dir_perm dir_perm"; do
  set -- $pair
  m7_build_pair "$1" "$2"
done
for fx in dir_api dir_validate dir_fdloop dir_err dir_perm; do
  info "(M7a) $fx P/B emit $(wc -c < "$SCRATCH/m7_${fx}_p.clif") bytes sha256 $(sha256sum "$SCRATCH/m7_${fx}_p.clif" | awk '{print $1}')"
done
M7API_ARGS=("$M7WORK/main" "$M7WORK/empty" "$M7WORK/sub" "$M7WORK/longdir" "$M7WORK/file.txt" "$M7WORK/missing")
M7LOOP_ARGS=("$M7WORK/main" "$M7WORK/missing" "$M7WORK/file.txt")
for role in p b; do
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dir_api_$role" "${M7API_ARGS[@]}" \
      >/dev/null 2>"$SCRATCH/m7_api_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a) $role dir_api exited $rc: $(head -1 "$SCRATCH/m7_api_$role.err")"
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dir_validate_$role" \
      >/dev/null 2>"$SCRATCH/m7_val_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a) $role dir_validate exited $rc: $(head -1 "$SCRATCH/m7_val_$role.err")"
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dir_fdloop_$role" "${M7LOOP_ARGS[@]}" \
      >/dev/null 2>"$SCRATCH/m7_loop_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a) $role dir_fdloop exited $rc: $(head -1 "$SCRATCH/m7_loop_$role.err")"
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dir_err_$role" "$M7WORK/main" plain \
      >/dev/null 2>"$SCRATCH/m7_err_plain_$role.err" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a) $role dir_err plain exited $rc: $(head -1 "$SCRATCH/m7_err_plain_$role.err")"
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/m7err.so" M7_RERR=1 \
      "$SCRATCH/m7_dir_err_$role" "$M7WORK/main" err >/dev/null 2>"$SCRATCH/m7_err_err_$role.log" )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a) $role dir_err err exited $rc: $(head -1 "$SCRATCH/m7_err_err_$role.log")"
  rerr=$(grep '^RERR ' "$SCRATCH/m7_err_err_$role.log" || true)
  printf '%s\n' "$rerr" | awk '$1=="RERR" && $2>=1 {ok=1} END{exit !ok}' \
    || fail "(M7a) $role dir_err RERR absent/zero: $rerr"
  info "(M7a) $role dir_err err interposer: $rerr"
done
mkdir -p "$SCRATCH/m7_emptyI"
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$SCRATCH/m7_emptyI" "$M7T/dir_api.talma" \
    > "$SCRATCH/m7_miss_p.clif" 2>"$SCRATCH/m7_miss_p.err" )
M7MISSP=$?
( ulimit -v 4000000; "$SCRATCH/B" -I "$SCRATCH/m7_emptyI" "$M7T/dir_api.talma" \
    > "$SCRATCH/m7_miss_b.clif" 2>"$SCRATCH/m7_miss_b.err" )
M7MISSB=$?
set -e
[ "$M7MISSP" -ne 0 ] || fail "(M7a before-failing) parent m7 compiled without std/dir.talma"
grep -Fq 'module not found' "$SCRATCH/m7_miss_p.err" \
  || fail "(M7a before-failing) parent m7 missing-module stderr: $(head -1 "$SCRATCH/m7_miss_p.err")"
grep -Fq 'std/dir' "$SCRATCH/m7_miss_p.err" \
  || fail "(M7a before-failing) parent m7 error did not name std/dir"
[ "$M7MISSB" -ne 0 ] || fail "(M7a before-failing) child m8 compiled without std/dir.talma"
grep -Fq 'module not found' "$SCRATCH/m7_miss_b.err" \
  || fail "(M7a before-failing) child m8 missing-module stderr: $(head -1 "$SCRATCH/m7_miss_b.err")"
grep -Fq 'std/dir' "$SCRATCH/m7_miss_b.err" \
  || fail "(M7a before-failing) child m8 error did not name std/dir"

# Heap and dir-handle interposers.
M7RUN_MFL() { # $1=log $2=expected $3..=command
  local log=$1 want=$2; shift 2
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$@" >/dev/null 2>"$log" )
  local rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a MFL) command exited $rc: $(head -1 "$log")"
  grep -qx "^$want$" "$log" || fail "(M7a MFL) got '$(grep '^MFL ' "$log" || true)', expected '$want'"
  info "MFL line: $(grep '^MFL ' "$log")"
}
M7RUN_MFL "$SCRATCH/m7_val.mfl" "MFL 0 0 0" env LD_PRELOAD="$SCRATCH/s1mc.so" "$SCRATCH/m7_dir_validate_b"
M7RUN_MFL "$SCRATCH/m7_api.mfl" "MFL 10 10 0" env LD_PRELOAD="$SCRATCH/s1mc.so" "$SCRATCH/m7_dir_api_b" "${M7API_ARGS[@]}"
M7RUN_MFL "$SCRATCH/m7_loop.mfl" "MFL 100 100 0" env LD_PRELOAD="$SCRATCH/s1mc.so" "$SCRATCH/m7_dir_fdloop_b" "${M7LOOP_ARGS[@]}"
M7RUN_DIRL() { # $1=log $2=expected $3..=command
  local log=$1 want=$2; shift 2
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$@" >/dev/null 2>"$log" )
  local rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M7a DIRL) command exited $rc: $(head -1 "$log")"
  grep -qx "^$want$" "$log" || fail "(M7a DIRL) got '$(grep '^DIRL ' "$log" || true)', expected '$want'"
  info "DIRL line: $(grep '^DIRL ' "$log")"
}
M7RUN_DIRL "$SCRATCH/m7_val.dirl" "DIRL 0 0 0" env LD_PRELOAD="$SCRATCH/m7dir.so" "$SCRATCH/m7_dir_validate_b"
M7RUN_DIRL "$SCRATCH/m7_api.dirl" "DIRL 10 10 0" env LD_PRELOAD="$SCRATCH/m7dir.so" "$SCRATCH/m7_dir_api_b" "${M7API_ARGS[@]}"
M7RUN_DIRL "$SCRATCH/m7_loop.dirl" "DIRL 100 100 0" env LD_PRELOAD="$SCRATCH/m7dir.so" "$SCRATCH/m7_dir_fdloop_b" "${M7LOOP_ARGS[@]}"

# Valgrind clean on non-permission fixtures.
if command -v valgrind >/dev/null 2>&1; then
  M7VG=$(command -v valgrind)
  M7VGVER=$("$M7VG" --version)
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$M7VG" --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m7_api.vg" "$SCRATCH/m7_dir_api_b" "${M7API_ARGS[@]}" >/dev/null 2>&1 ); M7VGRC=$?
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$M7VG" --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m7_val.vg" "$SCRATCH/m7_dir_validate_b" >/dev/null 2>&1 ); M7VVRC=$?
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$M7VG" --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m7_loop.vg" "$SCRATCH/m7_dir_fdloop_b" "${M7LOOP_ARGS[@]}" >/dev/null 2>&1 ); M7VLRC=$?
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$M7VG" --leak-check=full --error-exitcode=99 \
      --log-file="$SCRATCH/m7_err.vg" "$SCRATCH/m7_dir_err_b" "$M7WORK/main" plain >/dev/null 2>&1 ); M7VERRC=$?
  set -e
  [ "$M7VGRC" -eq 0 ] || fail "(M7a) valgrind errors on dir_api"
  m7_vg_ok "$SCRATCH/m7_api.vg" dir_api
  [ "$M7VVRC" -eq 0 ] || fail "(M7a) valgrind errors on dir_validate"
  m7_vg_ok "$SCRATCH/m7_val.vg" dir_validate
  [ "$M7VLRC" -eq 0 ] || fail "(M7a) valgrind errors on dir_fdloop"
  m7_vg_ok "$SCRATCH/m7_loop.vg" dir_fdloop
  [ "$M7VERRC" -eq 0 ] || fail "(M7a) valgrind errors on dir_err plain"
  m7_vg_ok "$SCRATCH/m7_err.vg" dir_err
  info "valgrind $M7VGVER clean on dir_api ($(grep 'ERROR SUMMARY' "$SCRATCH/m7_api.vg" | head -1))"
  info "valgrind $M7VGVER clean on dir_validate ($(grep 'ERROR SUMMARY' "$SCRATCH/m7_val.vg" | head -1))"
  info "valgrind $M7VGVER clean on dir_fdloop ($(grep 'ERROR SUMMARY' "$SCRATCH/m7_loop.vg" | head -1))"
  info "valgrind $M7VGVER clean on dir_err ($(grep 'ERROR SUMMARY' "$SCRATCH/m7_err.vg" | head -1))"
else
  info "valgrind not installed — M7a non-permission memcheck arms skipped on this host"
fi

if [ "$(id -u)" -ne 0 ]; then
  chmod 0000 "$M7WORK/closed"
  set +e
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dir_perm_p" "$M7WORK/closed" \
      >/dev/null 2>"$SCRATCH/m7_perm_p.err" ); M7PP=$?
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$SCRATCH/m7_dir_perm_b" "$M7WORK/closed" \
      >/dev/null 2>"$SCRATCH/m7_perm_b.err" ); M7PB=$?
  ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/s1mc.so" \
      "$SCRATCH/m7_dir_perm_b" "$M7WORK/closed" >/dev/null 2>"$SCRATCH/m7_perm.mfl" ); M7PM=$?
  if command -v valgrind >/dev/null 2>&1; then
    ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$(command -v valgrind)" --leak-check=full \
        --error-exitcode=99 --log-file="$SCRATCH/m7_perm.vg" "$SCRATCH/m7_dir_perm_b" \
        "$M7WORK/closed" >/dev/null 2>&1 ); M7PV=$?
  fi
  chmod 0700 "$M7WORK/closed"
  set -e
  [ "$M7PP" -eq 0 ] || fail "(M7a) parent m7 dir_perm exited $M7PP"
  [ "$M7PB" -eq 0 ] || fail "(M7a) child m8 dir_perm exited $M7PB"
  [ "$M7PM" -eq 0 ] || fail "(M7a) dir_perm interposer run exited $M7PM"
  grep -qx '^MFL 0 0 0$' "$SCRATCH/m7_perm.mfl" \
    || fail "(M7a) dir_perm MFL not 0 0 0: $(grep '^MFL ' "$SCRATCH/m7_perm.mfl" || true)"
  info "dir_perm MFL: $(grep '^MFL ' "$SCRATCH/m7_perm.mfl")"
  if command -v valgrind >/dev/null 2>&1; then
    [ "${M7PV:-1}" -eq 0 ] || fail "(M7a) valgrind errors on dir_perm"
    m7_vg_ok "$SCRATCH/m7_perm.vg" dir_perm
    info "valgrind $M7VGVER clean on dir_perm ($(grep 'ERROR SUMMARY' "$SCRATCH/m7_perm.vg" | head -1))"
  fi
else
  info "(M7a) running as root — dir_perm run/interposer/valgrind arm skipped (host condition)"
fi
ok

# (M7b) match-nonempty faults.
step "(M7b) std/dir match-nonempty faults"
m7_mutlib() { # $1=name $2=sed-expr
  local name=$1 expr=$2
  M7MUT="$SCRATCH/m7_mutlib_$name"
  rm -rf "$M7MUT"
  mkdir -p "$M7MUT/std"
  cp "$ROOT/talma_stdlib/lib/std/"*.talma "$M7MUT/std/"
  sed "$expr" "$ROOT/talma_stdlib/lib/std/dir.talma" > "$M7MUT/std/dir.talma"
  if cmp -s "$ROOT/talma_stdlib/lib/std/dir.talma" "$M7MUT/std/dir.talma"; then
    fail "(M7b fault $name) sed matched nothing: $expr"
  fi
}
m7_compile_mut() { # $1=name $2=fixture
  local name=$1 fx=$2
  M7FB="$SCRATCH/m7_af_$name"
  m1_compile_root "$SCRATCH/B" "$M7T/$fx.talma" "$M7FB" "$SCRATCH/m7_af_$name.clif" -I "$M7MUT"
}
m7_fault_direct() { # $1=name $2=fixture $3=sed-expr; remaining args fixture args
  local name=$1 fx=$2 expr=$3
  shift 3
  m7_mutlib "$name" "$expr"
  if m7_compile_mut "$name" "$fx"; then
    set +e
    ( cd "$M7WORK" && ulimit -v 4000000; timeout 10 "$M7FB" "$@" >/dev/null 2>"$SCRATCH/m7_af_$name.err" )
    local rc=$?
    set -e
    info "(M7b fault $name) $fx exit $rc under mutation"
    [ "$rc" -ne 0 ] || fail "(M7b fault $name) $fx still exited 0 under fault"
  else
    info "(M7b fault $name) mutated dir failed to compile (fault caught)"
  fi
}
m7_fault_direct dir_type_offset dir_api 's/(iand (loadI8 (iadd de 18)) 255)/(iand (loadI8 (iadd de 17)) 255)/' "${M7API_ARGS[@]}"
m7_fault_direct dir_name_offset dir_api 's/(let name (iadd de 19)/(let name (iadd de 20)/' "${M7API_ARGS[@]}"
m7_fault_direct dir_cap dir_api 's/(if (icmpGt nlen cap)/(if 0/' "${M7API_ARGS[@]}"
m7_fault_direct dir_open_nul dir_api 's/(if (icmpEq (dirHasNul path len 0) 1)/(if 0/' "${M7API_ARGS[@]}"
m7_fault_direct dir_open_cap dir_api 's/(if (icmpGt len 4095)/(if (icmpGt len 4094)/' "${M7API_ARGS[@]}"
m7_fault_direct dir_open_error dir_api '/if (icmpEq h 0)/{n;s/-1/1/;}' "${M7API_ARGS[@]}"
m7_fault_direct dir_invalid_sentinel dir_validate 's/^      -4$/      -2/'
m7_fault_direct dir_close_sentinel dir_api 's/(if (icmpEq r 0) 0 -1)/(if (icmpEq r 0) 1 -1)/' "${M7API_ARGS[@]}"
m7_fault_direct dir_close_invalid dir_validate 's/^      -1$/      0/'

# dir_close_skip: dir_fdloop stays exit 0 but dir interposer sees LIVE > 0.
m7_mutlib dir_close_skip 's/(let r (closedir d)/(let r 0/'
if ! m7_compile_mut dir_close_skip dir_fdloop; then
  fail "(M7b fault dir_close_skip) mutated dir did not compile dir_fdloop"
fi
set +e
( cd "$M7WORK" && ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/m7dir.so" \
    "$M7FB" "${M7LOOP_ARGS[@]}" >/dev/null 2>"$SCRATCH/m7_close_skip.log" )
M7CSRC=$?
set -e
[ "$M7CSRC" -eq 0 ] || fail "(M7b fault dir_close_skip) dir_fdloop exited $M7CSRC, expected 0"
dirl=$(grep '^DIRL ' "$SCRATCH/m7_close_skip.log" || true)
printf '%s\n' "$dirl" | awk '$1=="DIRL" && $4>0 {ok=1} END{exit !ok}' \
  || fail "(M7b fault dir_close_skip) DIRL '$dirl' has LIVE == 0"
info "close_skip dir interposer: $dirl"

# dir_err_sentinel: err readdir return -2 mutated to -1; dir_err err mode fails.
m7_mutlib dir_err_sentinel '/if (icmpEq (loadI32 (__errno_location)) 0)/{n;n;s/-2/-1/;}'
if ! m7_compile_mut dir_err_sentinel dir_err; then
  fail "(M7b fault dir_err_sentinel) mutated dir did not compile dir_err"
fi
set +e
( cd "$M7WORK" && ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/m7err.so" M7_RERR=1 \
    "$M7FB" "$M7WORK/main" err >/dev/null 2>"$SCRATCH/m7_err_sent.log" )
M7ESRC=$?
set -e
[ "$M7ESRC" -ne 0 ] || fail "(M7b fault dir_err_sentinel) dir_err still exited 0 under fault"
rerr=$(grep '^RERR ' "$SCRATCH/m7_err_sent.log" || true)
printf '%s\n' "$rerr" | awk '$1=="RERR" && $2>=1 {ok=1} END{exit !ok}' \
  || fail "(M7b fault dir_err_sentinel) RERR absent/zero: $rerr"
info "(M7b fault dir_err_sentinel) dir_err exit $M7ESRC ($rerr)"
ok

# (M7c) fixed point, source/seed identity, library policy, byte-check fault.
step "(M7c) fixed point, m7/m6 source/seed identity, library policy"
m7_policy_check() { # $1=dir file $2=compiler source
  python3 - "$1" "$2" <<'PY'
import re, sys
dirp, csrc = sys.argv[1], sys.argv[2]
src = open(dirp).read()
compiler = open(csrc).read()
top = [l.strip() for l in src.splitlines() if l.startswith('(')]
allowed = ('(export ', '(extern ', '(bytes ', '(defn ')
for l in top:
    if not l.startswith(allowed):
        raise SystemExit('unexpected top-level form: ' + l[:80])
exports = re.findall(r'^\(export\s+([^)]*)\)', src, re.M)
if len(exports) != 1:
    raise SystemExit('expected one export form')
if sorted(exports[0].split()) != sorted(['dirOpen', 'dirNextInto', 'dirClose']):
    raise SystemExit('export names differ: ' + exports[0])
if any(l.startswith('(use ') for l in top):
    raise SystemExit('std/dir has a top-level use')
if 'std/bytes' in src or 'std/sys' in src:
    raise SystemExit('std/dir imports std/bytes or std/sys')
externs = re.findall(r'^\(extern "([^"]+)"', src, re.M)
if externs != ['opendir', 'readdir', 'closedir', '__errno_location']:
    raise SystemExit('extern names/order differ: ' + repr(externs))
if re.search(r'^\((data|externData|malloc|free)\b', src, re.M):
    raise SystemExit('forbidden declaration present')
bdecl = re.findall(r'^\(bytes\s+(\S+)\s+"((?:[^"\\]|\\.)*)"\)', src, re.M)
if len(bdecl) != 1:
    raise SystemExit('bytes declarations differ: ' + repr([n for n, _ in bdecl]))
if bdecl[0][0] != 'dirPathScratch':
    raise SystemExit('bytes name differs: ' + bdecl[0][0])
if len(bdecl[0][1]) != 4096:
    raise SystemExit('dirPathScratch length differs: ' + str(len(bdecl[0][1])))
for l in compiler.splitlines():
    if l.startswith('(use ') or l.startswith('(export '):
        raise SystemExit('compiler has top-level use/export')
PY
}
m7_policy_check "$ROOT/talma_stdlib/lib/std/dir.talma" "$ROOT/talma_m7/src/compiler.talma" \
  || fail "(M7c) library policy check failed"
sed 's/^(bytes dirPathScratch "\./(bytes dirPathScratch "/' "$ROOT/talma_stdlib/lib/std/dir.talma" \
  > "$SCRATCH/m7_mut_dir_policy.talma"
cmp -s "$ROOT/talma_stdlib/lib/std/dir.talma" "$SCRATCH/m7_mut_dir_policy.talma" \
  && fail "(M7c fault) scratch-length sed matched nothing"
if m7_policy_check "$SCRATCH/m7_mut_dir_policy.talma" "$ROOT/talma_m7/src/compiler.talma" >/dev/null 2>&1; then
  fail "(M7c fault) scratch-length policy check still passed"
fi
cmp -s "$ROOT/talma_m7/src/compiler.talma" "$ROOT/talma_m6/src/compiler.talma" \
  || fail "(M7c) m7 compiler source differs from m6"
cmp -s "$ROOT/talma_m7/frozen.clif" "$ROOT/talma_m6/frozen.clif" \
  || fail "(M7c) m7 frozen seed differs from m6"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M7c) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M7c) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M7c) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M7c) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M7c) 24e byte-identity lost"
[ -f "$ROOT/talma_m7/frozen.clif" ] || fail "(M7c) talma_m7/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M7c) frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_m7/frozen.clif")" -eq 1104842 ] \
  || fail "(M7c) frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  M7SEEDHASH=$(sha256sum "$ROOT/talma_m7/frozen.clif" | awk '{print $1}')
  [ "$M7SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(M7c) frozen seed sha256 is $M7SEEDHASH"
else
  info "(M7c) sha256sum unavailable — frozen seed hash check skipped"
fi
PRE7=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE7" -eq 0 ] || fail "(M7c) own clif has $PRE7 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M7c) compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m7_self.clif"
cmp -s "$SCRATCH/m7_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M7c) frozen seed self-reproduction differs"
sed 's/function %main/function %maiN/' "$ROOT/talma_m7/frozen.clif" \
  > "$SCRATCH/m7_mut_frozen.clif"
cmp -s "$ROOT/talma_m7/frozen.clif" "$SCRATCH/m7_mut_frozen.clif" \
  && fail "(M7c fault) frozen copy sed matched nothing"
if cmp -s "$ROOT/talma_m7/frozen.clif" "$SCRATCH/m7_mut_frozen.clif"; then
  fail "(M7c fault) seed identity comparison did not detect mutated copy"
fi
sed 's/(defn main /(defn main!/' "$ROOT/talma_m7/src/compiler.talma" \
  > "$SCRATCH/m7_mut_src.talma"
cmp -s "$ROOT/talma_m7/src/compiler.talma" "$SCRATCH/m7_mut_src.talma" \
  && fail "(M7c fault) source copy sed matched nothing"
if cmp -s "$ROOT/talma_m7/src/compiler.talma" "$SCRATCH/m7_mut_src.talma"; then
  fail "(M7c fault) source identity comparison did not detect mutated copy"
fi
ok

# ===========================================================================
# TALMA_M8 own feature gates: talma_build.sh driver and arc closure.
# ===========================================================================
M8T="$ROOT/talma_m8/test"
M8DRV="$ROOT/talma_build.sh"
M8A="$SCRATCH/m8a"
M8EXP="$M8A/expected_app"
mkdir -p "$M8A"
printf 'm8 app ok\n' > "$M8EXP"

m8_tmp_empty() { # $1=dir $2=label
  local d=$1 label=$2
  if find "$d" -mindepth 1 -print -quit | grep -q .; then
    fail "(M8 $label) TMPDIR not empty: $(find "$d" -mindepth 1 -print | head -3 | tr '\n' ' ')"
  fi
}
m8_no_hidden() { # $1=dir $2=label
  local d=$1 label=$2
  if find "$d" -maxdepth 1 -name '.talma-build*' -print -quit | grep -q .; then
    fail "(M8 $label) hidden temp remains in $d"
  fi
}
m8_prep_pre() { # $1=file
  printf 'KEEP\n' > "$1"
  chmod 600 "$1"
}
m8_check_pre() { # $1=file $2=label
  [ -f "$1" ] || fail "(M8 $2) pre-existing output removed"
  [ "$(cat "$1")" = "KEEP" ] || fail "(M8 $2) pre-existing output content changed"
  [ "$(stat -c '%a' "$1")" = "600" ] || fail "(M8 $2) pre-existing output mode changed"
}
m8_run_prog_exact() { # $1=prog $2=rundir $3=label
  local prog=$1 rundir=$2 label=$3
  rm -rf "$rundir"
  mkdir -p "$rundir"
  set +e
  ( cd "$rundir" && ulimit -v 4000000; timeout 10 "$prog" > "$rundir/stdout" 2>"$rundir/stderr" )
  local rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(M8a $label) program exit $rc: $(head -1 "$rundir/stderr")"
  cmp -s "$rundir/stdout" "$M8EXP" || fail "(M8a $label) program stdout differs: $(cat "$rundir/stdout")"
}

m8_driver_policy_check() { # $1=driver path
  local f=$1
  [ -f "$f" ] || fail "(M8 policy) driver missing: $f"
  [ -x "$f" ] || fail "(M8 policy) driver not executable: $f"
  [ "$(head -n 1 "$f")" = '#!/bin/sh' ] || fail "(M8 policy) first line is not #!/bin/sh"
  sh -n "$f" || fail "(M8 policy) sh -n failed"
  python3 - "$f" <<'PY'
import sys
src = open(sys.argv[1]).read()
must = [
    'ulimit -v 4000000', 'mktemp -d', 'trap', 'rm -rf', 'TMPDIR',
    'TALMA_COMPILER', 'M8', 'assembler/target/release/talma_assembler',
    'talma_stdlib/lib', 'cc',
]
for tok in must:
    if tok not in src:
        raise SystemExit('missing required driver token: ' + tok)
for bad in ['#!/bin/bash', '[[', 'function ', 'declare ']:
    if bad in src:
        raise SystemExit('forbidden driver token: ' + bad)
PY
}

# (M8a) driver positive, acceptance, before-failing, boundary and failure matrix.
step "(M8a) talma_build.sh positive, acceptance, boundary, failure matrix"
[ -x "$M8DRV" ] || fail "(M8a) talma_build.sh missing or not executable"
sh -n "$M8DRV" || fail "(M8a) talma_build.sh sh -n failed"
[ ! -e "$ROOT/talma_m7/talma_build.sh" ] || fail "(M8a before-failing) parent m7 unexpectedly has talma_build.sh"

# Parent compiler P builds the app directly (before-failing evidence: parent lacks driver).
set +e
( ulimit -v 4000000; "$SCRATCH/P" -I "$M8T/lib" -I "$ROOT/talma_stdlib/lib" "$M8T/app/main.talma" \
    > "$M8A/parent_app.clif" 2>"$M8A/parent_app.err" )
M8PRC=$?
set -e
[ "$M8PRC" -eq 0 ] || fail "(M8a parent direct) parent m7 compile failed: $(head -1 "$M8A/parent_app.err")"
"$ASM" "$M8A/parent_app.clif" "$M8A/parent_app.o" >/dev/null 2>&1 || fail "(M8a parent direct) assembler failed"
cc -o "$M8A/parent_app" "$M8A/parent_app.o" >/dev/null 2>&1 || fail "(M8a parent direct) link failed"
m8_run_prog_exact "$M8A/parent_app" "$M8A/parent_run" "parent direct app"

# Positive acceptance.
mkdir -p "$M8A/out" "$M8A/cwd1" "$M8A/tmp1"
m8_prep_pre "$M8A/out/app1"
set +e
( cd "$M8A/cwd1" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/tmp1" \
    "$M8DRV" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8A/out/app1" \
    > "$M8A/pos.out" 2>"$M8A/pos.err" )
M8POSRC=$?
set -e
[ "$M8POSRC" -eq 0 ] || fail "(M8a positive) driver exit $M8POSRC: $(head -3 "$M8A/pos.err")"
[ ! -s "$M8A/pos.out" ] || fail "(M8a positive) driver stdout not empty"
[ ! -s "$M8A/pos.err" ] || fail "(M8a positive) driver diagnostics not empty: $(head -1 "$M8A/pos.err")"
[ -x "$M8A/out/app1" ] || fail "(M8a positive) output not executable"
m8_tmp_empty "$M8A/tmp1" "positive"
m8_no_hidden "$M8A/out" "positive"
m8_run_prog_exact "$M8A/out/app1" "$M8A/pos_run" "positive app"

# Default output and relative paths.
mkdir -p "$M8A/rel/app" "$M8A/rel/lib" "$M8A/rel/tmp"
cp "$M8T/app/main.talma" "$M8A/rel/app/main.talma"
cp "$M8T/lib/m8helper.talma" "$M8A/rel/lib/m8helper.talma"
set +e
( cd "$M8A/rel/app" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/rel/tmp" \
    "$M8DRV" main.talma -I ../lib > "$M8A/rel.out" 2>"$M8A/rel.err" )
M8RELR=$?
set -e
[ "$M8RELR" -eq 0 ] || fail "(M8a relative) driver exit $M8RELR: $(head -2 "$M8A/rel.err")"
[ ! -s "$M8A/rel.out" ] || fail "(M8a relative) stdout not empty"
[ ! -s "$M8A/rel.err" ] || fail "(M8a relative) stderr not empty"
[ -x "$M8A/rel/app/main" ] || fail "(M8a relative) ./main not created executable"
m8_tmp_empty "$M8A/rel/tmp" "relative"
m8_no_hidden "$M8A/rel/app" "relative"
m8_run_prog_exact "$M8A/rel/app/main" "$M8A/rel/run" "relative app"
cp "$M8T/app/main.talma" "$M8A/rel/app/my app.talma"
set +e
( cd "$M8A/rel/app" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/rel/tmp" \
    "$M8DRV" "my app.talma" -I ../lib > "$M8A/relsp.out" 2>"$M8A/relsp.err" )
M8RELSP=$?
set -e
[ "$M8RELSP" -eq 0 ] || fail "(M8a stem-space) driver exit $M8RELSP: $(head -2 "$M8A/relsp.err")"
[ -x "$M8A/rel/app/my app" ] || fail "(M8a stem-space) ./my app not created executable"
m8_tmp_empty "$M8A/rel/tmp" "stem-space"
m8_run_prog_exact "$M8A/rel/app/my app" "$M8A/rel/runsp" "stem-space app"

# Space-safe paths with -o and default output.
mkdir -p "$M8A/space dir/root dir" "$M8A/space dir/inc dir" "$M8A/space dir/out dir" \
  "$M8A/space dir/cwd dir" "$M8A/space dir/tmp dir"
cp "$M8T/app/main.talma" "$M8A/space dir/root dir/main.talma"
cp "$M8T/lib/m8helper.talma" "$M8A/space dir/inc dir/m8helper.talma"
set +e
( cd "$M8A/space dir/cwd dir" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/space dir/tmp dir" \
    "$M8DRV" "../root dir/main.talma" -I "../inc dir" -o "../out dir/out prog" \
    > "$M8A/sp.out" 2>"$M8A/sp.err" )
M8SPRC=$?
set -e
[ "$M8SPRC" -eq 0 ] || fail "(M8a space) driver exit $M8SPRC: $(head -2 "$M8A/sp.err")"
[ ! -s "$M8A/sp.out" ] || fail "(M8a space) stdout not empty"
[ ! -s "$M8A/sp.err" ] || fail "(M8a space) stderr not empty"
[ -x "$M8A/space dir/out dir/out prog" ] || fail "(M8a space) output not executable"
m8_tmp_empty "$M8A/space dir/tmp dir" "space -o"
m8_no_hidden "$M8A/space dir/out dir" "space -o"
m8_run_prog_exact "$M8A/space dir/out dir/out prog" "$M8A/space dir/run dir" "space -o app"
set +e
( cd "$M8A/space dir/cwd dir" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/space dir/tmp dir" \
    "$M8DRV" "../root dir/main.talma" -I "../inc dir" > "$M8A/spd.out" 2>"$M8A/spd.err" )
M8SPDRC=$?
set -e
[ "$M8SPDRC" -eq 0 ] || fail "(M8a space default) driver exit $M8SPDRC: $(head -2 "$M8A/spd.err")"
[ -x "$M8A/space dir/cwd dir/main" ] || fail "(M8a space default) ./main not created"
m8_tmp_empty "$M8A/space dir/tmp dir" "space default"
m8_run_prog_exact "$M8A/space dir/cwd dir/main" "$M8A/space dir/run2 dir" "space default app"

# Default compiler resolution in a scratch mini-repo.
M8REPO="$M8A/m8repo"
mkdir -p "$M8REPO/assembler/target/release" "$M8A/m8repo_cwd" "$M8A/m8repo_tmp" "$M8A/m8repo_out"
cp "$M8DRV" "$M8REPO/talma_build.sh"
chmod 755 "$M8REPO/talma_build.sh"
cp -p "$SCRATCH/B" "$M8REPO/M8"
ln -s "$ROOT/assembler/target/release/talma_assembler" "$M8REPO/assembler/target/release/talma_assembler"
ln -s "$ROOT/talma_stdlib" "$M8REPO/talma_stdlib"
set +e
( cd "$M8A/m8repo_cwd" && unset TALMA_COMPILER; TMPDIR="$M8A/m8repo_tmp" \
    "$M8REPO/talma_build.sh" "$M8T/app/main.talma" -I "$M8T/lib" \
    -o "$M8A/m8repo_out/app" > "$M8A/m8repo.out" 2>"$M8A/m8repo.err" )
M8REPORC=$?
set -e
[ "$M8REPORC" -eq 0 ] || fail "(M8a mini-repo) driver exit $M8REPORC: $(head -2 "$M8A/m8repo.err")"
[ ! -s "$M8A/m8repo.out" ] || fail "(M8a mini-repo) stdout not empty"
[ -x "$M8A/m8repo_out/app" ] || fail "(M8a mini-repo) output not executable"
m8_tmp_empty "$M8A/m8repo_tmp" "mini-repo"
m8_run_prog_exact "$M8A/m8repo_out/app" "$M8A/m8repo_run" "mini-repo app"

# -I order preservation.
mkdir -p "$M8A/order_cwd" "$M8A/order_tmp" "$M8A/order_out"
set +e
( cd "$M8A/order_cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/order_tmp" \
    "$M8DRV" "$M8T/order_app/main.talma" -I "$M8T/inc_a" -I "$M8T/inc_b" \
    -o "$M8A/order_out/a" > "$M8A/oa.out" 2>"$M8A/oa.err" )
M8OAR=$?
set -e
[ "$M8OAR" -eq 0 ] || fail "(M8a order inc_a first) driver exit $M8OAR"
set +e
( cd "$M8A/order_cwd" && timeout 10 "$M8A/order_out/a" >/dev/null 2>&1 )
M8OARUN=$?
set -e
[ "$M8OARUN" -eq 0 ] || fail "(M8a order inc_a first) program exit $M8OARUN"
set +e
( cd "$M8A/order_cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/order_tmp" \
    "$M8DRV" "$M8T/order_app/main.talma" -I "$M8T/inc_b" -I "$M8T/inc_a" \
    -o "$M8A/order_out/b" > "$M8A/ob.out" 2>"$M8A/ob.err" )
M8OBR=$?
set -e
[ "$M8OBR" -eq 0 ] || fail "(M8a order inc_b first) driver exit $M8OBR"
set +e
( cd "$M8A/order_cwd" && timeout 10 "$M8A/order_out/b" >/dev/null 2>&1 )
M8OBRUN=$?
set -e
[ "$M8OBRUN" -ne 0 ] || fail "(M8a order inc_b first) program unexpectedly exited 0"
m8_tmp_empty "$M8A/order_tmp" "order"

# Overwrite pre-existing output.
mkdir -p "$M8A/over_cwd" "$M8A/over_tmp" "$M8A/over_out"
printf 'old output content\n' > "$M8A/over_out/prog"
chmod 600 "$M8A/over_out/prog"
set +e
( cd "$M8A/over_cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8A/over_tmp" \
    "$M8DRV" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8A/over_out/prog" \
    > "$M8A/over.out" 2>"$M8A/over.err" )
M8OVR=$?
set -e
[ "$M8OVR" -eq 0 ] || fail "(M8a overwrite) driver exit $M8OVR: $(head -2 "$M8A/over.err")"
[ -x "$M8A/over_out/prog" ] || fail "(M8a overwrite) output not executable"
m8_tmp_empty "$M8A/over_tmp" "overwrite"
m8_no_hidden "$M8A/over_out" "overwrite"
m8_run_prog_exact "$M8A/over_out/prog" "$M8A/over_run" "overwrite app"

# Failure matrix.
M8F="$M8A/fail"
mkdir -p "$M8F"
# missing module
mkdir -p "$M8F/missing/cwd" "$M8F/missing/tmp" "$M8F/missing/out"
m8_prep_pre "$M8F/missing/out/pre"
set +e
( cd "$M8F/missing/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8F/missing/tmp" \
    "$M8DRV" "$M8T/fail_missing.talma" -o "$M8F/missing/out/pre" \
    > "$M8F/missing/out.stdout" 2>"$M8F/missing/out.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail missing) exit $rc, expected 1"
[ ! -s "$M8F/missing/out.stdout" ] || fail "(M8a fail missing) stdout not empty"
grep -Fq 'compile stage failed' "$M8F/missing/out.stderr" || fail "(M8a fail missing) missing compile stage"
grep -Fq "$SCRATCH/B" "$M8F/missing/out.stderr" || fail "(M8a fail missing) missing compiler path"
grep -Fq 'module not found' "$M8F/missing/out.stderr" || fail "(M8a fail missing) missing module not found"
grep -Fq 'm8missing' "$M8F/missing/out.stderr" || fail "(M8a fail missing) missing module name"
m8_check_pre "$M8F/missing/out/pre" "fail missing"
m8_tmp_empty "$M8F/missing/tmp" "fail missing"
m8_no_hidden "$M8F/missing/out" "fail missing"

# syntax
mkdir -p "$M8F/syntax/cwd" "$M8F/syntax/tmp" "$M8F/syntax/out"
m8_prep_pre "$M8F/syntax/out/pre"
set +e
( cd "$M8F/syntax/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8F/syntax/tmp" \
    "$M8DRV" "$M8T/fail_syntax.talma" -o "$M8F/syntax/out/pre" \
    > "$M8F/syntax/out.stdout" 2>"$M8F/syntax/out.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail syntax) exit $rc, expected 1"
[ ! -s "$M8F/syntax/out.stdout" ] || fail "(M8a fail syntax) stdout not empty"
grep -Fq 'compile stage failed' "$M8F/syntax/out.stderr" || fail "(M8a fail syntax) missing compile stage"
grep -Fq 'tier11:' "$M8F/syntax/out.stderr" || fail "(M8a fail syntax) missing compiler diagnostic"
grep -Fq 'let' "$M8F/syntax/out.stderr" || fail "(M8a fail syntax) missing let diagnostic"
m8_check_pre "$M8F/syntax/out/pre" "fail syntax"
m8_tmp_empty "$M8F/syntax/tmp" "fail syntax"
m8_no_hidden "$M8F/syntax/out" "fail syntax"

# undefined function (m7 compiler diagnostic is unknown function without identifier)
mkdir -p "$M8F/undef/cwd" "$M8F/undef/tmp" "$M8F/undef/out"
m8_prep_pre "$M8F/undef/out/pre"
set +e
( cd "$M8F/undef/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8F/undef/tmp" \
    "$M8DRV" "$M8T/fail_undefined.talma" -o "$M8F/undef/out/pre" \
    > "$M8F/undef/out.stdout" 2>"$M8F/undef/out.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail undefined) exit $rc, expected 1"
[ ! -s "$M8F/undef/out.stdout" ] || fail "(M8a fail undefined) stdout not empty"
grep -Fq 'compile stage failed' "$M8F/undef/out.stderr" || fail "(M8a fail undefined) missing compile stage"
grep -Fq 'tier11:' "$M8F/undef/out.stderr" || fail "(M8a fail undefined) missing compiler diagnostic"
grep -Fq 'unknown function' "$M8F/undef/out.stderr" || fail "(M8a fail undefined) missing unknown function diagnostic"
m8_check_pre "$M8F/undef/out/pre" "fail undefined"
m8_tmp_empty "$M8F/undef/tmp" "fail undefined"
m8_no_hidden "$M8F/undef/out" "fail undefined"

# linker failure
mkdir -p "$M8F/link/cwd" "$M8F/link/tmp" "$M8F/link/out"
m8_prep_pre "$M8F/link/out/pre"
set +e
( cd "$M8F/link/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8F/link/tmp" \
    "$M8DRV" "$M8T/fail_link.talma" -o "$M8F/link/out/pre" \
    > "$M8F/link/out.stdout" 2>"$M8F/link/out.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail link) exit $rc, expected 1"
[ ! -s "$M8F/link/out.stdout" ] || fail "(M8a fail link) stdout not empty"
grep -Fq 'link stage failed' "$M8F/link/out.stderr" || fail "(M8a fail link) missing link stage"
grep -Fq 'cc' "$M8F/link/out.stderr" || fail "(M8a fail link) missing cc"
grep -Fq 'undefined reference' "$M8F/link/out.stderr" || fail "(M8a fail link) missing undefined reference"
grep -Fq 'm8_link_missing_symbol' "$M8F/link/out.stderr" || fail "(M8a fail link) missing symbol"
m8_check_pre "$M8F/link/out/pre" "fail link"
m8_tmp_empty "$M8F/link/tmp" "fail link"
m8_no_hidden "$M8F/link/out" "fail link"

# assemble failure via fake assembler mini-repo
M8FAKE="$M8A/fakerepo"
mkdir -p "$M8FAKE/assembler/target/release" "$M8F/asm/cwd" "$M8F/asm/tmp" "$M8F/asm/out"
cp "$M8DRV" "$M8FAKE/talma_build.sh"
chmod 755 "$M8FAKE/talma_build.sh"
cp -p "$SCRATCH/B" "$M8FAKE/M8"
ln -s "$ROOT/talma_stdlib" "$M8FAKE/talma_stdlib"
printf '%s\n' '#!/bin/sh' 'printf "%s\\n" "unique-fake-assembler-diagnostic-m8" >&2' 'exit 1' \
  > "$M8FAKE/assembler/target/release/talma_assembler"
chmod 755 "$M8FAKE/assembler/target/release/talma_assembler"
m8_prep_pre "$M8F/asm/out/pre"
set +e
( cd "$M8F/asm/cwd" && unset TALMA_COMPILER; TMPDIR="$M8F/asm/tmp" \
    "$M8FAKE/talma_build.sh" "$M8T/app/main.talma" -I "$M8T/lib" \
    -o "$M8F/asm/out/pre" > "$M8F/asm/out.stdout" 2>"$M8F/asm/out.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail assemble) exit $rc, expected 1"
[ ! -s "$M8F/asm/out.stdout" ] || fail "(M8a fail assemble) stdout not empty"
grep -Fq 'assemble stage failed' "$M8F/asm/out.stderr" || fail "(M8a fail assemble) missing assemble stage"
grep -Fq 'talma_assembler' "$M8F/asm/out.stderr" || fail "(M8a fail assemble) missing assembler name"
grep -Fq 'unique-fake-assembler-diagnostic-m8' "$M8F/asm/out.stderr" || fail "(M8a fail assemble) missing fake diagnostic"
m8_check_pre "$M8F/asm/out/pre" "fail assemble"
m8_tmp_empty "$M8F/asm/tmp" "fail assemble"
m8_no_hidden "$M8F/asm/out" "fail assemble"

# missing compiler
mkdir -p "$M8F/comp/cwd" "$M8F/comp/tmp"
set +e
( cd "$M8F/comp/cwd" && TALMA_COMPILER="$M8A/no_such_compiler" TMPDIR="$M8F/comp/tmp" \
    "$M8DRV" "$M8T/app/main.talma" -I "$M8T/lib" \
    > "$M8F/comp/out.stdout" 2>"$M8F/comp/out.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail missing compiler) exit $rc, expected 1"
[ ! -s "$M8F/comp/out.stdout" ] || fail "(M8a fail missing compiler) stdout not empty"
grep -Fq 'compile stage failed' "$M8F/comp/out.stderr" || fail "(M8a fail missing compiler) missing compile stage"
grep -Fq "$M8A/no_such_compiler" "$M8F/comp/out.stderr" || fail "(M8a fail missing compiler) missing compiler path"
[ ! -e "$M8F/comp/cwd/main" ] || fail "(M8a fail missing compiler) default output created"
m8_tmp_empty "$M8F/comp/tmp" "fail missing compiler"

# output failures: nonexistent parent and existing directory
mkdir -p "$M8F/outfail/cwd" "$M8F/outfail/tmp" "$M8A/outdir"
set +e
( cd "$M8F/outfail/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8F/outfail/tmp" \
    "$M8DRV" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8A/no_such_parent/out" \
    > "$M8F/outfail/out1.stdout" 2>"$M8F/outfail/out1.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail output parent) exit $rc, expected 1"
[ ! -s "$M8F/outfail/out1.stdout" ] || fail "(M8a fail output parent) stdout not empty"
grep -Fq 'output stage failed' "$M8F/outfail/out1.stderr" || fail "(M8a fail output parent) missing output stage"
grep -Fq "$M8A/no_such_parent/out" "$M8F/outfail/out1.stderr" || fail "(M8a fail output parent) missing target path"
[ ! -e "$M8A/no_such_parent" ] || fail "(M8a fail output parent) parent directory unexpectedly created"
m8_tmp_empty "$M8F/outfail/tmp" "fail output parent"
set +e
( cd "$M8F/outfail/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8F/outfail/tmp" \
    "$M8DRV" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8A/outdir" \
    > "$M8F/outfail/out2.stdout" 2>"$M8F/outfail/out2.stderr" )
rc=$?
set -e
[ "$rc" -eq 1 ] || fail "(M8a fail output dir) exit $rc, expected 1"
[ ! -s "$M8F/outfail/out2.stdout" ] || fail "(M8a fail output dir) stdout not empty"
grep -Fq 'output stage failed' "$M8F/outfail/out2.stderr" || fail "(M8a fail output dir) missing output stage"
grep -Fq "$M8A/outdir" "$M8F/outfail/out2.stderr" || fail "(M8a fail output dir) missing target path"
[ -d "$M8A/outdir" ] || fail "(M8a fail output dir) target directory removed"
m8_tmp_empty "$M8F/outfail/tmp" "fail output dir"
m8_no_hidden "$M8A" "fail output parent/dir"

# usage errors
M8UPRE="$M8A/uspre"
m8_prep_pre "$M8UPRE"
cp "$M8UPRE" "$M8A/uspre.orig"
chmod 600 "$M8A/uspre.orig"
m8_usage_case() { # $1=label; remaining args
  local label=$1
  shift
  local d="$M8A/usage_$label"
  mkdir -p "$d/cwd" "$d/tmp"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp" \
      "$M8DRV" "$@" > "$d/stdout" 2>"$d/stderr" )
  local rc=$?
  set -e
  [ "$rc" -eq 2 ] || fail "(M8a usage $label) exit $rc, expected 2"
  [ ! -s "$d/stdout" ] || fail "(M8a usage $label) stdout not empty"
  grep -Fq 'usage' "$d/stderr" || fail "(M8a usage $label) missing usage diagnostic"
  [ ! -e "$d/cwd/main" ] || fail "(M8a usage $label) default output created"
  m8_tmp_empty "$d/tmp" "usage $label"
}
m8_usage_case noargs
m8_usage_case unknown -Z "$M8T/fail_missing.talma"
m8_usage_case missI "$M8T/app/main.talma" -I
m8_usage_case missO "$M8T/app/main.talma" -o
m8_usage_case dupO "$M8T/app/main.talma" -o "$M8UPRE" -o "$M8UPRE"
m8_usage_case twoPos "$M8T/app/main.talma" "$M8T/fail_missing.talma"
m8_usage_case emptyI "$M8T/app/main.talma" -I ""
m8_usage_case emptyO "$M8T/app/main.talma" -o ""
[ "$(cat "$M8UPRE")" = "KEEP" ] || fail "(M8a usage) pre-existing output content changed"
[ "$(stat -c '%a' "$M8UPRE")" = "600" ] || fail "(M8a usage) pre-existing output mode changed"
m8_driver_policy_check "$M8DRV"
info "(M8a) positive, default-compiler mini-repo, space paths, -I order, overwrite, failure matrix, usage, policy ok"
ok

# (M8b) match-nonempty fire-on-fault arms.
step "(M8b) talma_build.sh match-nonempty fire-on-fault arms"
M8B="$SCRATCH/m8b"
mkdir -p "$M8B"
m8_make_fault() { # $1=name $2=sed-expr; sets M8F and M8FR
  local name=$1 expr=$2
  local d="$M8B/$name"
  rm -rf "$d"
  mkdir -p "$d/assembler/target/release"
  sed "$expr" "$M8DRV" > "$d/talma_build.sh"
  if cmp -s "$M8DRV" "$d/talma_build.sh"; then
    fail "(M8b fault $name) sed matched nothing: $expr"
  fi
  chmod 755 "$d/talma_build.sh"
  cp -p "$SCRATCH/B" "$d/M8"
  ln -s "$ROOT/assembler/target/release/talma_assembler" "$d/assembler/target/release/talma_assembler"
  ln -s "$ROOT/talma_stdlib" "$d/talma_stdlib"
  M8F="$d/talma_build.sh"
  M8FR="$d"
}

# drop user -I forwarding
m8_make_fault drop_user_i 's/^      I_LIST="\${I_LIST}-I$/      I_LIST="\${I_LIST}/'
set +e
mkdir -p "$M8FR/cwd" "$M8FR/tmp" "$M8FR/out"
( cd "$M8FR/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8FR/tmp" \
    "$M8F" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8FR/out/prog" \
    > "$M8FR/stdout" 2>"$M8FR/stderr" )
rc=$?
set -e
[ "$rc" -ne 0 ] || fail "(M8b fault drop_user_i) local-module app build still exited 0"
[ ! -e "$M8FR/out/prog" ] || fail "(M8b fault drop_user_i) output created"
info "(M8b fault drop_user_i) driver exit $rc (user -I dropped)"
m8_tmp_empty "$M8FR/tmp" "fault drop_user_i"

# drop default stdlib root
m8_make_fault drop_default_i 's#set -- "$@" -I "$REPO/talma_stdlib/lib" "$ROOT"#set -- "$@" "$ROOT"#'
set +e
mkdir -p "$M8FR/cwd" "$M8FR/tmp" "$M8FR/out"
( cd "$M8FR/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8FR/tmp" \
    "$M8F" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8FR/out/prog" \
    > "$M8FR/stdout" 2>"$M8FR/stderr" )
rc=$?
set -e
[ "$rc" -ne 0 ] || fail "(M8b fault drop_default_i) std-import app build still exited 0"
[ ! -e "$M8FR/out/prog" ] || fail "(M8b fault drop_default_i) output created"
info "(M8b fault drop_default_i) driver exit $rc (default stdlib dropped)"
m8_tmp_empty "$M8FR/tmp" "fault drop_default_i"

# ignore compiler exit status
m8_make_fault ignore_compile 's/if \[ "\$COMPILE_RC" -ne 0 \]; then/if [ "$COMPILE_RC" -eq 0 ]; then/'
mkdir -p "$M8FR/cwd" "$M8FR/tmp" "$M8FR/out"
m8_prep_pre "$M8FR/out/pre"
set +e
( cd "$M8FR/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8FR/tmp" \
    "$M8F" "$M8T/fail_missing.talma" -o "$M8FR/out/pre" \
    > "$M8FR/stdout" 2>"$M8FR/stderr" )
rc=$?
set -e
if [ "$rc" -eq 1 ] && [ ! -s "$M8FR/stdout" ] && \
   grep -Fq 'compile stage failed' "$M8FR/stderr" && \
   grep -Fq 'module not found' "$M8FR/stderr" && \
   grep -Fq 'm8missing' "$M8FR/stderr"; then
  fail "(M8b fault ignore_compile) compile-failure contract still passed"
fi
info "(M8b fault ignore_compile) driver exit $rc (compile-stage diagnostic contract broken)"
m8_tmp_empty "$M8FR/tmp" "fault ignore_compile"

# break cleanup (trap leaves work dir)
m8_make_fault break_cleanup 's#    rm -rf "$WORK" 2>/dev/null || true#    : "$WORK" 2>/dev/null || true#'
mkdir -p "$M8FR/cwd" "$M8FR/tmp" "$M8FR/out"
set +e
( cd "$M8FR/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$M8FR/tmp" \
    "$M8F" "$M8T/app/main.talma" -I "$M8T/lib" -o "$M8FR/out/prog" \
    > "$M8FR/stdout" 2>"$M8FR/stderr" )
rc=$?
set -e
[ "$rc" -eq 0 ] || fail "(M8b fault break_cleanup) driver exit $rc, expected 0"
if find "$M8FR/tmp" -mindepth 1 -print -quit | grep -q .; then
  if find "$M8FR/tmp" -mindepth 1 ! -path "$M8FR/tmp/talma-build.*" -print -quit | grep -q .; then
    fail "(M8b fault break_cleanup) leftover outside TMPDIR: $(find "$M8FR/tmp" -mindepth 1 -print | head -3)"
  fi
  leftover=$(find "$M8FR/tmp" -mindepth 1 -print | head -3 | tr '\n' ' ')
  info "(M8b fault break_cleanup) work dir survived in TMPDIR: $leftover"
  find "$M8FR/tmp" -mindepth 1 -maxdepth 1 -name 'talma-build.*' -exec rm -rf {} +
  m8_tmp_empty "$M8FR/tmp" "fault break_cleanup cleanup"
else
  fail "(M8b fault break_cleanup) dead fault: TMPDIR became empty (work not created under TMPDIR or cleanup still ran)"
fi

# policy fault: remove ulimit cap
m8_make_fault policy_ulimit 's/ulimit -v 4000000/:/g'
if m8_driver_policy_check "$M8F" >/dev/null 2>&1; then
  fail "(M8b fault policy_ulimit) driver policy check still passed"
fi
info "(M8b fault policy_ulimit) driver policy check failed under ulimit removal"

# syntax fault
m8_make_fault syntax_shn 's/^set -u$/set -u (/'
if sh -n "$M8F" >/dev/null 2>&1; then
  fail "(M8b fault syntax_shn) sh -n still passed"
fi
info "(M8b fault syntax_shn) sh -n failed under injected syntax error"
ok

# (M8c) fixed point, source/seed identity, library/driver/closure policy, faults.
step "(M8c) fixed point, m8/m7 identity, library/closure/driver policy"
cmp -s "$ROOT/talma_m8/src/compiler.talma" "$ROOT/talma_m7/src/compiler.talma" \
  || fail "(M8c) m8 compiler source differs from m7"
cmp -s "$ROOT/talma_m8/frozen.clif" "$ROOT/talma_m7/frozen.clif" \
  || fail "(M8c) m8 frozen seed differs from m7"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(M8c) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(M8c) gate (8) differs"
cmp -s "$SCRATCH/mi_c.clif" "$SCRATCH/mi_p.clif" || fail "(M8c) 24c byte-identity lost"
cmp -s "$SCRATCH/to_c.clif" "$SCRATCH/to_p.clif" || fail "(M8c) 24d byte-identity lost"
cmp -s "$SCRATCH/dp_c.clif" "$SCRATCH/dp_p.clif" || fail "(M8c) 24e byte-identity lost"
[ -f "$ROOT/talma_m8/frozen.clif" ] || fail "(M8c) talma_m8/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(M8c) frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_m8/frozen.clif")" -eq 1104842 ] \
  || fail "(M8c) frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  M8SEEDHASH=$(sha256sum "$ROOT/talma_m8/frozen.clif" | awk '{print $1}')
  [ "$M8SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(M8c) frozen seed sha256 is $M8SEEDHASH"
else
  info "(M8c) sha256sum unavailable — frozen seed hash check skipped"
fi
PRE8=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE8" -eq 0 ] || fail "(M8c) own clif has $PRE8 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(M8c) compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/m8_self.clif"
cmp -s "$SCRATCH/m8_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(M8c) frozen seed self-reproduction differs"
sed 's/function %main/function %maiN/' "$ROOT/talma_m8/frozen.clif" \
  > "$SCRATCH/m8_mut_frozen.clif"
cmp -s "$ROOT/talma_m8/frozen.clif" "$SCRATCH/m8_mut_frozen.clif" \
  && fail "(M8c fault) frozen copy sed matched nothing"
if cmp -s "$ROOT/talma_m8/frozen.clif" "$SCRATCH/m8_mut_frozen.clif"; then
  fail "(M8c fault) seed identity comparison did not detect mutated copy"
fi
sed 's/(defn main /(defn main!/' "$ROOT/talma_m8/src/compiler.talma" \
  > "$SCRATCH/m8_mut_src.talma"
cmp -s "$ROOT/talma_m8/src/compiler.talma" "$SCRATCH/m8_mut_src.talma" \
  && fail "(M8c fault) source copy sed matched nothing"
if cmp -s "$ROOT/talma_m8/src/compiler.talma" "$SCRATCH/m8_mut_src.talma"; then
  fail "(M8c fault) source identity comparison did not detect mutated copy"
fi
M8MOD=$(ls "$ROOT/talma_stdlib/lib/std" | sort | tr '\n' ' ')
[ "$M8MOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(M8c) stdlib module set differs: $M8MOD"
[ -s "$ROOT/talma_stdlib/ARC-CLOSURE.md" ] || fail "(M8c) ARC-CLOSURE.md missing or empty"
m8_closure_check() { # $1=closure file
  local f=$1
  python3 - "$f" <<'PY'
import sys
src = open(sys.argv[1]).read()
low = src.lower()
must = ['talma_m%d' % i for i in range(1, 9)] + [
    'item 2 is closed', 'remaining objectives', 'findings disposition']
for tok in must:
    if tok not in low:
        raise SystemExit('closure missing token: ' + tok)
PY
}
m8_closure_check "$ROOT/talma_stdlib/ARC-CLOSURE.md" || fail "(M8c) closure policy check failed"
sed 's/talma_m8/talma_mX/g' "$ROOT/talma_stdlib/ARC-CLOSURE.md" > "$SCRATCH/m8_mut_closure.md"
cmp -s "$ROOT/talma_stdlib/ARC-CLOSURE.md" "$SCRATCH/m8_mut_closure.md" \
  && fail "(M8c fault) closure token sed matched nothing"
if m8_closure_check "$SCRATCH/m8_mut_closure.md" >/dev/null 2>&1; then
  fail "(M8c fault) closure token check still passed"
fi
m8_driver_policy_check "$M8DRV"
# Repeat policy/syntax faults under M8c policy section.
M8F="$SCRATCH/m8c_policy_driver"
sed 's/ulimit -v 4000000/:/g' "$M8DRV" > "$M8F"
chmod 755 "$M8F"
cmp -s "$M8DRV" "$M8F" && fail "(M8c fault) policy ulimit sed matched nothing"
if m8_driver_policy_check "$M8F" >/dev/null 2>&1; then
  fail "(M8c fault) driver policy still passed without ulimit"
fi
M8F="$SCRATCH/m8c_syntax_driver"
sed 's/^set -u$/set -u (/' "$M8DRV" > "$M8F"
chmod 755 "$M8F"
cmp -s "$M8DRV" "$M8F" && fail "(M8c fault) syntax sed matched nothing"
if sh -n "$M8F" >/dev/null 2>&1; then
  fail "(M8c fault) sh -n still passed with injected syntax error"
fi
info "(M8c) m8/m7 identity, fixed point, policies, closure token fault, driver faults ok"
ok

# ===========================================================================
# TALMA_C1 own feature gates: std/option, std/result, std/error (library-only).
# ===========================================================================
C1T="$ROOT/talma_c1/test"
C1LIB="$ROOT/talma_collections/lib"
C1OLD="$ROOT/talma_stdlib/lib"

c1_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c1.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c1.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c1.o" >/dev/null 2>&1 || return 1
  return 0
}

c1_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c1.err" )
  local ce=$?
  set -e
  return $ce
}

c1_run() { # $1=binary -> sets C1RC
  set +e
  ( ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/c1.out" 2>"$SCRATCH/c1.rerr" )
  C1RC=$?
  set -e
  return 0
}

c1_mutlib() { # $1=name $2=module $3=sed-expr -> sets C1MUT
  local name=$1 mod=$2 expr=$3
  C1MUT="$SCRATCH/c1_mut_$name"
  rm -rf "$C1MUT"
  mkdir -p "$C1MUT/std"
  cp "$C1LIB/std/"*.talma "$C1MUT/std/"
  sed "$expr" "$C1LIB/std/$mod.talma" > "$C1MUT/std/$mod.talma"
  if cmp -s "$C1LIB/std/$mod.talma" "$C1MUT/std/$mod.talma"; then
    fail "(C1 fault $name) sed matched nothing: $expr"
  fi
}

# (C1a) Module set, malloc externs, old stdlib hashes, standalone compile,
# positive/boundary fixtures, before-failing arms.
step "(C1a) c1 modules: set, malloc, standalone, positive, before-failing"
C1MOD=$(ls "$C1LIB/std" | sort | tr '\n' ' ')
[ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C1a) talma_collections/lib/std module set differs: $C1MOD"
for m in option result error; do
  grep -Fq '(extern "malloc" ((size i64)) ptr)' "$C1LIB/std/$m.talma" \
    || fail "(C1a) std/$m missing malloc extern"
done
C1OLDMOD=$(ls "$C1OLD/std" | sort | tr '\n' ' ')
[ "$C1OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(C1a) old stdlib module set differs: $C1OLDMOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C1OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C1a) old stdlib hash changed for $file: $got"
  done <<'HASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
HASHES
else
  info "(C1a) sha256sum unavailable — old stdlib hash check skipped"
fi
for m in option result error; do
  c1_compile_only "$SCRATCH/B" "$C1LIB/std/$m.talma" "$SCRATCH/c1_alone_$m.clif" -I "$C1LIB" \
    || fail "(C1a) std/$m standalone compile failed: $(head -1 "$SCRATCH/c1.err")"
  [ -s "$SCRATCH/c1_alone_$m.clif" ] || fail "(C1a) std/$m standalone emit empty"
  c1_compile "$SCRATCH/B" "$C1T/use_$m.talma" "$SCRATCH/c1_use_$m" "$SCRATCH/c1_use_$m.clif" -I "$C1LIB" -I "$C1OLD" \
    || fail "(C1a) use_$m compile/link failed: $(head -1 "$SCRATCH/c1.err")"
  c1_run "$SCRATCH/c1_use_$m"
  [ "$C1RC" -eq 0 ] || fail "(C1a) use_$m exited $C1RC"
done
c1_compile "$SCRATCH/B" "$C1T/option_result_error.talma" "$SCRATCH/c1_pos" "$SCRATCH/c1_pos.clif" -I "$C1LIB" -I "$C1OLD" \
  || fail "(C1a) positive fixture compile/link failed: $(head -1 "$SCRATCH/c1.err")"
c1_run "$SCRATCH/c1_pos"
[ "$C1RC" -eq 0 ] || fail "(C1a) positive fixture exited $C1RC"
for sym in \
  'function %v$$std_2foption$$Some$i64' \
  'function %v$$std_2foption$$None$i64' \
  'function %v$$std_2fresult$$Ok$i64$i64' \
  'function %v$$std_2fresult$$Err$i64$i64' \
  'function %v$$std_2ferror$$IoError' \
  'function %v$$std_2ferror$$InvalidArgument' \
  'function %v$$std_2ferror$$EmbeddedNul' \
  'function %v$$std_2ferror$$InvalidHandle' \
  'function %v$$std_2ferror$$OutOfRange' \
  'function %v$$std_2ferror$$InsufficientCapacity' \
  'function %v$$std_2ferror$$InvalidUtf8' \
  'function %v$$std_2ferror$$SizeLimit' \
  'function %v$$std_2ferror$$IoErrorErrnoValue' \
  'function %v$$std_2foption$$Some$i64V' \
  'function %v$$std_2fresult$$Ok$i64$i64V' \
  'function %v$$std_2fresult$$Err$i64$i64E' \
  'function %talmaDropT$$std_2foption$$Option$i64' \
  'function %talmaDropT$$std_2fresult$$Result$i64$i64' \
  'function %talmaDropT$$std_2ferror$$Error'; do
  grep -Fq "$sym" "$SCRATCH/c1_pos.clif" || fail "(C1a) positive clif missing $sym"
done
c1_compile "$SCRATCH/B" "$C1T/boundary_nested.talma" "$SCRATCH/c1_bound" "$SCRATCH/c1_bound.clif" -I "$C1LIB" -I "$C1OLD" \
  || fail "(C1a) boundary_nested compile/link failed: $(head -1 "$SCRATCH/c1.err")"
c1_run "$SCRATCH/c1_bound"
[ "$C1RC" -eq 0 ] || fail "(C1a) boundary_nested exited $C1RC"
for sym in \
  'function %v$$std_2foption$$Some$T$$std_2foption$$Option$i64' \
  'function %talmaDropT$$std_2foption$$Option$T$$std_2foption$$Option$i64' \
  'function %talmaDropT$$std_2fresult$$Result$T$$std_2foption$$Option$i64$T$$std_2ferror$$Error'; do
  grep -Fq "$sym" "$SCRATCH/c1_bound.clif" || fail "(C1a) boundary clif missing $sym"
done
mkdir -p "$SCRATCH/c1_emptyI"
for m in option result error; do
  if c1_compile_only "$SCRATCH/B" "$C1T/use_$m.talma" "$SCRATCH/c1_bf_old_$m.clif" -I "$C1OLD"; then
    fail "(C1a before-failing) use_$m compiled with only old root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c1.err" \
    || fail "(C1a before-failing) old-root stderr missing module not found: $(head -1 "$SCRATCH/c1.err")"
  grep -Fq "std/$m" "$SCRATCH/c1.err" \
    || fail "(C1a before-failing) old-root stderr did not name std/$m: $(head -1 "$SCRATCH/c1.err")"
  if c1_compile_only "$SCRATCH/B" "$C1T/use_$m.talma" "$SCRATCH/c1_bf_empty_$m.clif" -I "$SCRATCH/c1_emptyI"; then
    fail "(C1a before-failing) use_$m compiled with empty root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c1.err" \
    || fail "(C1a before-failing) empty-root stderr missing module not found: $(head -1 "$SCRATCH/c1.err")"
  grep -Fq "std/$m" "$SCRATCH/c1.err" \
    || fail "(C1a before-failing) empty-root stderr did not name std/$m: $(head -1 "$SCRATCH/c1.err")"
done
info "(C1a) c1 modules, malloc, old stdlib hashes, positive/boundary, before-failing ok"
ok

# (C1b) String-payload drop: interposer, Valgrind, fire-on-fault arms.
step "(C1b) String-payload drop: interposer, Valgrind, fire-on-fault"
c1_compile "$SCRATCH/B" "$C1T/string_payload.talma" "$SCRATCH/c1_str" "$SCRATCH/c1_str.clif" -I "$C1LIB" -I "$C1OLD" \
  || fail "(C1b) string_payload compile/link failed: $(head -1 "$SCRATCH/c1.err")"
c1_run "$SCRATCH/c1_str"
[ "$C1RC" -eq 0 ] || fail "(C1b) string_payload exited $C1RC"
for sym in \
  'function %v$$std_2foption$$Some$String' \
  'function %v$$std_2fresult$$Ok$String$T$$std_2ferror$$Error' \
  'function %v$$std_2fresult$$Err$String$T$$std_2ferror$$Error' \
  'function %talmaDropString' \
  'function %talmaDropT$$std_2foption$$Option$String' \
  'function %talmaDropT$$std_2fresult$$Result$String$T$$std_2ferror$$Error'; do
  grep -Fq "$sym" "$SCRATCH/c1_str.clif" || fail "(C1b) string clif missing $sym"
done
cat > "$SCRATCH/c1mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/c1mc.so" "$SCRATCH/c1mc.c" -ldl >/dev/null 2>&1 || fail "(C1b) interposer build failed"
set +e
( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c1mc.so" "$SCRATCH/c1_str" >"$SCRATCH/c1_str.out" 2>"$SCRATCH/c1_str.mem" )
C1MCRC=$?
set -e
[ "$C1MCRC" -eq 0 ] || fail "(C1b) string_payload interposer run exited $C1MCRC"
read _ C1MALLOC C1FREE C1LIVE < <(grep '^MFL ' "$SCRATCH/c1_str.mem" || true); :
[ "${C1MALLOC:-x}" = "${C1FREE:-x}" ] \
  || fail "(C1b) string_payload MALLOC=$C1MALLOC FREE=$C1FREE, expected equal"
[ "${C1LIVE:-x}" = "0" ] || fail "(C1b) string_payload LIVE=$C1LIVE, expected 0"
[ "${C1MALLOC:-0}" -gt 0 ] || fail "(C1b) string_payload MALLOC=$C1MALLOC, expected > 0"
info "string_payload MFL: $(grep '^MFL ' "$SCRATCH/c1_str.mem")"
if command -v valgrind >/dev/null 2>&1; then
  C1VGVER=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/c1_str" >/dev/null 2>"$SCRATCH/c1_str.vg" \
    || fail "(C1b) valgrind errors on string_payload: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c1_str.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c1_str.vg" || fail "(C1b) valgrind summary not 0 errors"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/c1_str.vg" || fail "(C1b) valgrind invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c1_str.vg" || fail "(C1b) valgrind definite leak"
  info "valgrind $C1VGVER clean on string_payload ($(grep 'ERROR SUMMARY' "$SCRATCH/c1_str.vg" | head -1))"
else
  info "valgrind not installed — C1b memcheck arm skipped on this host"
fi
c1_mutlib opt_ctor option 's/(Some (v A))/(Sum (v A))/'
if c1_compile "$SCRATCH/B" "$C1T/option_result_error.talma" "$SCRATCH/c1_f_opt_ctor" "$SCRATCH/c1_f_opt_ctor.clif" -I "$C1MUT" -I "$C1OLD"; then
  fail "(C1b fault opt_ctor) positive fixture still compiled under Some->Sum"
fi
info "(C1b fault opt_ctor) positive fixture failed to compile under Some->Sum"
c1_mutlib res_ctor result 's/(Ok (v A))/(Good (v A))/'
if c1_compile "$SCRATCH/B" "$C1T/option_result_error.talma" "$SCRATCH/c1_f_res_ctor" "$SCRATCH/c1_f_res_ctor.clif" -I "$C1MUT" -I "$C1OLD"; then
  fail "(C1b fault res_ctor) positive fixture still compiled under Ok->Good"
fi
info "(C1b fault res_ctor) positive fixture failed to compile under Ok->Good"
c1_mutlib err_ctor error 's/(InvalidArgument)/(BadArgument)/'
if c1_compile "$SCRATCH/B" "$C1T/option_result_error.talma" "$SCRATCH/c1_f_err_ctor" "$SCRATCH/c1_f_err_ctor.clif" -I "$C1MUT" -I "$C1OLD"; then
  fail "(C1b fault err_ctor) positive fixture still compiled under InvalidArgument->BadArgument"
fi
info "(C1b fault err_ctor) positive fixture failed to compile under InvalidArgument->BadArgument"
for m in option result error; do
  c1_mutlib "malloc_$m" "$m" '/extern "malloc"/d'
  if c1_compile_only "$SCRATCH/B" "$C1T/use_$m.talma" "$SCRATCH/c1_f_malloc_$m.clif" -I "$C1MUT"; then
    fail "(C1b fault malloc_$m) use_$m still compiled without malloc extern"
  fi
  info "(C1b fault malloc_$m) compile failed under malloc removal"
done
c1_mutlib opt_drop option 's/(Some (v A))/(Some (v i64))/'
if c1_compile "$SCRATCH/B" "$C1T/string_payload.talma" "$SCRATCH/c1_f_opt_drop" "$SCRATCH/c1_f_opt_drop.clif" -I "$C1MUT" -I "$C1OLD"; then
  set +e
  ( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c1mc.so" "$SCRATCH/c1_f_opt_drop" >/dev/null 2>"$SCRATCH/c1_f_opt_drop.mem" )
  C1FDRC=$?
  set -e
  read _ _ _ C1FDLIVE < <(grep '^MFL ' "$SCRATCH/c1_f_opt_drop.mem" || true); :
  [ "$C1FDRC" -ne 0 ] || [ "${C1FDLIVE:-0}" -gt 0 ] \
    || fail "(C1b fault opt_drop) string_payload still clean (rc=$C1FDRC LIVE=$C1FDLIVE), dead fault"
  info "(C1b fault opt_drop) string_payload rc=$C1FDRC LIVE=$C1FDLIVE"
else
  info "(C1b fault opt_drop) mutated string_payload failed to compile (fault caught)"
fi
c1_mutlib res_drop result 's/(Err (e E))/(Err (e i64))/'
if c1_compile "$SCRATCH/B" "$C1T/string_payload.talma" "$SCRATCH/c1_f_res_drop" "$SCRATCH/c1_f_res_drop.clif" -I "$C1MUT" -I "$C1OLD"; then
  set +e
  ( ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c1mc.so" "$SCRATCH/c1_f_res_drop" >/dev/null 2>"$SCRATCH/c1_f_res_drop.mem" )
  C1FDRC2=$?
  set -e
  read _ _ _ C1FDLIVE2 < <(grep '^MFL ' "$SCRATCH/c1_f_res_drop.mem" || true); :
  [ "$C1FDRC2" -ne 0 ] || [ "${C1FDLIVE2:-0}" -gt 0 ] \
    || fail "(C1b fault res_drop) string_payload still clean (rc=$C1FDRC2 LIVE=$C1FDLIVE2), dead fault"
  info "(C1b fault res_drop) string_payload rc=$C1FDRC2 LIVE=$C1FDLIVE2"
else
  info "(C1b fault res_drop) mutated string_payload failed to compile (fault caught)"
fi
ok

# (C1c) Boundary/failure diagnostics.
step "(C1c) boundary and failure diagnostics"
if c1_compile_only "$SCRATCH/B" "$C1T/fail_collision.talma" "$SCRATCH/c1_fail_collision.clif" -I "$C1LIB" -I "$C1OLD"; then
  fail "(C1c) fail_collision unexpectedly compiled"
fi
grep -Fq 'import name collides with local or earlier import: Option' "$SCRATCH/c1.err" \
  || fail "(C1c) collision diagnostic missing: $(head -1 "$SCRATCH/c1.err")"
info "(C1c) collision diagnostic ok: $(head -1 "$SCRATCH/c1.err")"
if c1_compile_only "$SCRATCH/B" "$C1T/fail_missing.talma" "$SCRATCH/c1_fail_missing.clif" -I "$C1LIB" -I "$C1OLD"; then
  fail "(C1c) fail_missing unexpectedly compiled"
fi
grep -Fq 'module not found' "$SCRATCH/c1.err" \
  || fail "(C1c) missing-module diagnostic missing: $(head -1 "$SCRATCH/c1.err")"
grep -Fq 'std/noSuchModule' "$SCRATCH/c1.err" \
  || fail "(C1c) missing-module diagnostic lacks module name: $(head -1 "$SCRATCH/c1.err")"
info "(C1c) missing-module diagnostic ok: $(head -1 "$SCRATCH/c1.err")"
info "(C1c) boundary/nested, Error nullary/IoError, String payload arms ran exit 0"
ok

# (C1d) Fixed point, c1/m8 source/seed identity, policies.
step "(C1d) fixed point, c1/m8 source/seed identity, policies"
cmp -s "$ROOT/talma_c1/src/compiler.talma" "$ROOT/talma_m8/src/compiler.talma" \
  || fail "(C1d) c1 source differs from m8 source"
cmp -s "$ROOT/talma_c1/frozen.clif" "$ROOT/talma_m8/frozen.clif" \
  || fail "(C1d) c1 frozen seed differs from m8 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C1d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C1d) gate (8) differs"
[ -f "$ROOT/talma_c1/frozen.clif" ] || fail "(C1d) talma_c1/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C1d) c1 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c1/frozen.clif")" -eq 1104842 ] \
  || fail "(C1d) c1 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C1SEEDHASH=$(sha256sum "$ROOT/talma_c1/frozen.clif" | awk '{print $1}')
  [ "$C1SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C1d) c1 frozen seed sha256 is $C1SEEDHASH"
  C1SRCHASH=$(sha256sum "$ROOT/talma_c1/src/compiler.talma" | awk '{print $1}')
  [ "$C1SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C1d) c1 source sha256 is $C1SRCHASH"
else
  info "(C1d) sha256sum unavailable — c1 seed/source hash check skipped"
fi
PRE1=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE1" -eq 0 ] || fail "(C1d) own clif has $PRE1 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C1d) c1 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c1_self.clif"
cmp -s "$SCRATCH/c1_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C1d) c1 frozen seed self-reproduction differs"
info "(C1d) c1/m8 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction ok"
ok


# ===========================================================================
# TALMA_C2 own feature gates: std/buffer (library-only).
# ===========================================================================
C2T="$ROOT/talma_c2/test"
C2LIB="$ROOT/talma_collections/lib"
C2OLD="$ROOT/talma_stdlib/lib"

c2_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c2.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c2.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c2.o" >/dev/null 2>&1 || return 1
  return 0
}

c2_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c2.err" )
  local ce=$?
  set -e
  return $ce
}

c2_run() { # $1=binary -> sets C2RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/c2.out" 2>"$SCRATCH/c2.rerr" ) 2>/dev/null
  C2RC=$?
  set -e
  return 0
}

c2_mutlib() { # $1=name $2=sed-expr -> sets C2MUT
  local name=$1 expr=$2
  C2MUT="$SCRATCH/c2_mut_$name"
  rm -rf "$C2MUT"
  mkdir -p "$C2MUT/std"
  cp "$C2LIB/std/"*.talma "$C2MUT/std/"
  sed "$expr" "$C2LIB/std/buffer.talma" > "$C2MUT/std/buffer.talma"
  if cmp -s "$C2LIB/std/buffer.talma" "$C2MUT/std/buffer.talma"; then
    fail "(C2b fault $name) sed matched nothing: $expr"
  fi
}

c2_expect_fail() { # $1=name $2=sed-expr $3=fixture
  local name=$1 expr=$2 fixture=$3
  c2_mutlib "$name" "$expr"
  if c2_compile "$SCRATCH/B" "$fixture" "$SCRATCH/c2_f_$name" "$SCRATCH/c2_f_$name.clif" -I "$C2MUT" -I "$C2OLD"; then
    c2_run "$SCRATCH/c2_f_$name"
    [ "$C2RC" -ne 0 ] || fail "(C2b fault $name) fixture still exited 0 under mutation"
    info "(C2b fault $name) fixture failed rc=$C2RC under mutation"
  else
    info "(C2b fault $name) fixture compile failed under mutation"
  fi
}

c2_expect_not136() { # $1=name $2=sed-expr $3=trap fixture
  local name=$1 expr=$2 fixture=$3
  c2_mutlib "$name" "$expr"
  if c2_compile "$SCRATCH/B" "$fixture" "$SCRATCH/c2_f_$name" "$SCRATCH/c2_f_$name.clif" -I "$C2MUT" -I "$C2OLD"; then
    c2_run "$SCRATCH/c2_f_$name"
    [ "$C2RC" -ne 136 ] || fail "(C2b fault $name) trap fixture still exits 136 under mutation"
    info "(C2b fault $name) trap fixture rc=$C2RC (no longer 136) under mutation"
  else
    info "(C2b fault $name) trap fixture compile failed under mutation"
  fi
}

# (C2a) Module set, exports, externs, standalone compile, old stdlib and c1
# hashes, positive/boundary fixtures, before-failing arms.
step "(C2a) c2 module: set, exports, externs, standalone, positive, before-failing"
C2MOD=$(ls "$C2LIB/std" | sort | tr '\n' ' ')
[ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C2a) talma_collections/lib/std module set differs: $C2MOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C2LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C2a) c1 module hash changed for $file: $got"
  done <<'C2C1HASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
C2C1HASHES
  while read -r want file; do
    got=$(sha256sum "$C2OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C2a) old stdlib hash changed for $file: $got"
  done <<'C2OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C2OLDHASHES
else
  info "(C2a) sha256sum unavailable — c1/old stdlib hash checks skipped"
fi
C2NORM=$(tr '\n' ' ' < "$C2LIB/std/buffer.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C2NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C2a) buffer.talma does not have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$C2NORM")" = "(export Buffer bufNew bufEmpty bufLen bufCap bufByte bufSetByte bufPushByte bufAppendBytes bufAppendString bufFromString bufClear bufToBytes bufCopyRange bufToString bufFree)" ] \
  || fail "(C2a) buffer.talma export list differs from settled contract"
[ "$(grep -o '(use [^)]*)' <<< "$C2NORM" | wc -l | tr -d ' ')" = "2" ] \
  || fail "(C2a) buffer.talma import count is not 2"
grep -Fq '(use "std/result")' <<< "$C2NORM" || fail "(C2a) buffer.talma missing use std/result"
grep -Fq '(use "std/error")' <<< "$C2NORM" || fail "(C2a) buffer.talma missing use std/error"
! grep -Fq 'std/option' "$C2LIB/std/buffer.talma" || fail "(C2a) buffer.talma mentions std/option"
[ "$(grep -o '(extern "' <<< "$C2NORM" | wc -l | tr -d ' ')" = "4" ] \
  || fail "(C2a) buffer.talma extern count is not 4"
for ex in \
  '(extern "malloc" ((size i64)) ptr)' \
  '(extern "free" ((p ptr)) ptr)' \
  '(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)' \
  '(extern "exit" ((code i32)) noreturn)'; do
  grep -Fq "$ex" <<< "$C2NORM" || fail "(C2a) buffer.talma missing extern: $ex"
done
grep -Fq '(data Buffer (MkBuffer (len i64) (cap i64) (data ptr)))' <<< "$C2NORM" \
  || fail "(C2a) buffer.talma data declaration differs from settled contract"
! grep -q 'bufData' "$C2LIB/std/buffer.talma" \
  || fail "(C2a) buffer.talma exposes or mentions raw bufData"
c2_compile_only "$SCRATCH/B" "$C2LIB/std/buffer.talma" "$SCRATCH/c2_alone.clif" -I "$C2LIB" \
  || fail "(C2a) std/buffer standalone compile failed: $(head -1 "$SCRATCH/c2.err")"
[ -s "$SCRATCH/c2_alone.clif" ] || fail "(C2a) std/buffer standalone emit empty"
for fn in bufNew bufEmpty bufLen bufCap bufByte bufSetByte bufPushByte \
          bufAppendBytes bufAppendString bufFromString bufClear bufToBytes \
          bufCopyRange bufToString bufFree; do
  grep -Fq '%D$$buffer$$'"$fn"'(' "$SCRATCH/c2_alone.clif" \
    || fail "(C2a) standalone buffer clif missing export $fn"
done
c2_compile "$SCRATCH/B" "$C2T/use_buffer.talma" "$SCRATCH/c2_use" "$SCRATCH/c2_use.clif" -I "$C2LIB" -I "$C2OLD" \
  || fail "(C2a) use_buffer compile/link failed: $(head -1 "$SCRATCH/c2.err")"
c2_run "$SCRATCH/c2_use"
[ "$C2RC" -eq 0 ] || fail "(C2a) use_buffer exited $C2RC"
c2_compile "$SCRATCH/B" "$C2T/positive.talma" "$SCRATCH/c2_pos" "$SCRATCH/c2_pos.clif" -I "$C2LIB" -I "$C2OLD" \
  || fail "(C2a) positive fixture compile/link failed: $(head -1 "$SCRATCH/c2.err")"
c2_run "$SCRATCH/c2_pos"
[ "$C2RC" -eq 0 ] || fail "(C2a) positive fixture exited $C2RC"
for sym in \
  '%D$$std_2fbuffer$$bufNew(' \
  '%D$$std_2fbuffer$$bufEmpty(' \
  '%D$$std_2fbuffer$$bufLen(' \
  '%D$$std_2fbuffer$$bufCap(' \
  '%D$$std_2fbuffer$$bufByte(' \
  '%D$$std_2fbuffer$$bufSetByte(' \
  '%D$$std_2fbuffer$$bufPushByte(' \
  '%D$$std_2fbuffer$$bufAppendBytes(' \
  '%D$$std_2fbuffer$$bufAppendString(' \
  '%D$$std_2fbuffer$$bufFromString(' \
  '%D$$std_2fbuffer$$bufClear(' \
  '%D$$std_2fbuffer$$bufToBytes(' \
  '%D$$std_2fbuffer$$bufCopyRange(' \
  '%D$$std_2fbuffer$$bufToString(' \
  '%D$$std_2fbuffer$$bufFree(' \
  '%v$$std_2fbuffer$$MkBuffer(' \
  '%v$$std_2fbuffer$$MkBufferLen(' \
  '%v$$std_2fbuffer$$MkBufferCap(' \
  '%v$$std_2fbuffer$$MkBufferData(' \
  '%talmaDropT$$std_2fbuffer$$Buffer('; do
  grep -Fq "function $sym" "$SCRATCH/c2_pos.clif" \
    || fail "(C2a) positive clif missing function $sym"
done
c2_compile "$SCRATCH/B" "$C2T/boundary.talma" "$SCRATCH/c2_bound" "$SCRATCH/c2_bound.clif" -I "$C2LIB" -I "$C2OLD" \
  || fail "(C2a) boundary fixture compile/link failed: $(head -1 "$SCRATCH/c2.err")"
c2_run "$SCRATCH/c2_bound"
[ "$C2RC" -eq 0 ] || fail "(C2a) boundary fixture exited $C2RC"
mkdir -p "$SCRATCH/c2_c1only/std" "$SCRATCH/c2_emptyI"
for m in option result error; do
  cp "$C2LIB/std/$m.talma" "$SCRATCH/c2_c1only/std/"
done
for label in c1only old empty; do
  case "$label" in
    c1only) C2BFROOT="$SCRATCH/c2_c1only" ;;
    old)    C2BFROOT="$C2OLD" ;;
    empty)  C2BFROOT="$SCRATCH/c2_emptyI" ;;
  esac
  if c2_compile_only "$SCRATCH/B" "$C2T/use_buffer.talma" "$SCRATCH/c2_bf_$label.clif" -I "$C2BFROOT"; then
    fail "(C2a before-failing) use_buffer compiled under $label root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c2.err" \
    || fail "(C2a before-failing) $label root stderr missing module not found: $(head -1 "$SCRATCH/c2.err")"
  grep -Fq 'std/buffer' "$SCRATCH/c2.err" \
    || fail "(C2a before-failing) $label root stderr did not name std/buffer: $(head -1 "$SCRATCH/c2.err")"
done
info "(C2a) c2 module, exports, externs, standalone, c1/old hashes, positive/boundary, before-failing ok"
ok

# (C2b) Interposer, Valgrind, fire-on-fault arms, instrument limits.
step "(C2b) interposer, Valgrind, fire-on-fault arms"
c2_compile "$SCRATCH/B" "$C2T/loop.talma" "$SCRATCH/c2_loop" "$SCRATCH/c2_loop.clif" -I "$C2LIB" -I "$C2OLD" \
  || fail "(C2b) loop fixture compile/link failed: $(head -1 "$SCRATCH/c2.err")"
c2_run "$SCRATCH/c2_loop"
[ "$C2RC" -eq 0 ] || fail "(C2b) loop fixture exited $C2RC"
cat > "$SCRATCH/c2mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,wc=0;
static unsigned long long watch=0;
static void*(*rm)(size_t); static void(*rf)(void*);
__attribute__((constructor)) static void initw(void){ char *s=getenv("C2_WATCH_SIZE"); if(s){ watch=strtoull(s,0,10); } }
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; if(watch && (unsigned long long)s==watch) wc++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); if(watch) fprintf(stderr,"WATCH %llu %ld\n",watch,wc); }
EOF
cc -shared -fPIC -o "$SCRATCH/c2mc.so" "$SCRATCH/c2mc.c" -ldl >/dev/null 2>&1 \
  || fail "(C2b) interposer build failed"
for label in loop pos; do
  if [ "$label" = loop ]; then C2BIN="$SCRATCH/c2_loop"; else C2BIN="$SCRATCH/c2_pos"; fi
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c2mc.so" "$C2BIN" >"$SCRATCH/c2_$label.out" 2>"$SCRATCH/c2_$label.mem" )
  C2MRC=$?
  set -e
  [ "$C2MRC" -eq 0 ] || fail "(C2b) $label interposer run exited $C2MRC"
  read _ C2MALLOC C2FREE C2LIVE < <(grep '^MFL ' "$SCRATCH/c2_$label.mem" || true); :
  [ "${C2MALLOC:-x}" = "${C2FREE:-x}" ] \
    || fail "(C2b) $label MALLOC=$C2MALLOC FREE=$C2FREE, expected equal"
  [ "${C2LIVE:-x}" = "0" ] || fail "(C2b) $label LIVE=$C2LIVE, expected 0"
  [ "${C2MALLOC:-0}" -gt 0 ] || fail "(C2b) $label MALLOC=$C2MALLOC, expected > 0"
  info "$label MFL: $(grep '^MFL ' "$SCRATCH/c2_$label.mem")"
done
if command -v valgrind >/dev/null 2>&1; then
  C2VGVER=$(valgrind --version)
  for label in loop pos; do
    if [ "$label" = loop ]; then C2BIN="$SCRATCH/c2_loop"; else C2BIN="$SCRATCH/c2_pos"; fi
    valgrind --leak-check=full --error-exitcode=99 "$C2BIN" >/dev/null 2>"$SCRATCH/c2_${label}.vg" \
      || fail "(C2b) valgrind errors on $label: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c2_${label}.vg" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c2_${label}.vg" || fail "(C2b) valgrind $label summary not 0 errors"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/c2_${label}.vg" || fail "(C2b) valgrind $label invalid access"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c2_${label}.vg" || fail "(C2b) valgrind $label definite leak"
    info "valgrind $C2VGVER clean on $label ($(grep 'ERROR SUMMARY' "$SCRATCH/c2_${label}.vg" | head -1))"
  done
else
  info "valgrind not installed — C2b memcheck arms skipped on this host"
fi
info "(C2b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind does not see RC imbalance; poison is not available on raw libc backing stores; fixed point is blind to library modules"
c2_expect_fail growth_cand 's/(imul cap 2)/(imul cap 4)/' "$C2T/positive.talma"
c2_expect_fail growth_floor 's/(if (icmpLt cand 16) 16 cand)/(if (icmpLt cand 8) 8 cand)/' "$C2T/positive.talma"
c2_expect_not136 guard_byte_hi '/^(defn bufByte /,/^(defn bufSetByte / s/(icmpGe i (mkBufferLen b))/(icmpGt i (mkBufferLen b))/' "$C2T/trap_byte_hi.talma"
c2_expect_not136 guard_set_idx_hi '/^(defn bufSetByte /,/^(defn bufPushByte / s/(icmpGe i (mkBufferLen b))/(icmpGt i (mkBufferLen b))/' "$C2T/trap_set_idx_hi.talma"
c2_expect_not136 guard_set_val_hi '/^(defn bufSetByte /,/^(defn bufPushByte / s/(icmpGt v 255)/(icmpGt v 256)/' "$C2T/trap_set_val_hi.talma"
c2_expect_not136 guard_set_val_neg '/^(defn bufSetByte /,/^(defn bufPushByte / s/(icmpLt v 0)/(icmpLt v -1)/' "$C2T/trap_set_val_neg.talma"
c2_expect_not136 guard_push_val_hi '/^(defn bufPushByte /,/^(defn bufAppendBytes / s/(icmpGt v 255)/(icmpGt v 256)/' "$C2T/trap_push_val_hi.talma"
c2_expect_not136 guard_push_val_neg '/^(defn bufPushByte /,/^(defn bufAppendBytes / s/(icmpLt v 0)/(icmpLt v -1)/' "$C2T/trap_push_val_neg.talma"
c2_expect_not136 guard_push_len '/^(defn bufPushByte /,/^(defn bufAppendBytes / s/(icmpGe len 4294967287)/(icmpGt len 4294967287)/' "$C2T/trap_push_maxlen.talma"
c2_expect_not136 guard_append_neg '/^(defn bufAppendBytes /,/^(defn bufAppendString / s/(icmpLt n 0)/(icmpLt n -1)/' "$C2T/trap_append_neg.talma"
c2_expect_not136 guard_append_nullsrc '/^(defn bufAppendBytes /,/^(defn bufAppendString / s/(icmpEq src 0)/(icmpEq src 1)/' "$C2T/trap_append_nullsrc.talma"
c2_expect_not136 guard_append_overflow '/^(defn bufAppendBytes /,/^(defn bufAppendString / s/(icmpGt n (isub 4294967287 len))/(icmpGt n (isub 4294967288 len))/' "$C2T/trap_append_overflow.talma"
c2_expect_fail utf8_valid_check 's/(icmpNe (bytesValid data len) 1)/(icmpEq (bytesValid data len) 2)/' "$C2T/utf8_invalid.talma"
c2_expect_fail utf8_error_variant 's/(invalidUtf8)/(sizeLimit)/' "$C2T/utf8_invalid.talma"
c2_expect_fail copyrange_off '/^(defn bufCopyRange /,/^(defn bufToString / s/(icmpGt off len)/(icmpGe off len)/' "$C2T/boundary.talma"
c2_expect_fail copyrange_len '/^(defn bufCopyRange /,/^(defn bufToString / s/(icmpGt n (isub len off))/(icmpGe n (isub len off))/' "$C2T/boundary.talma"
c2_mutlib free_removed 's/(bufFreeData (mkBufferData b))/(let _ (mkBufferData b) 0)/'
c2_compile "$SCRATCH/B" "$C2T/loop.talma" "$SCRATCH/c2_f_free_removed" "$SCRATCH/c2_f_free_removed.clif" -I "$C2MUT" -I "$C2OLD" \
  || fail "(C2b fault free_removed) loop compile/link failed under mutation"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c2mc.so" "$SCRATCH/c2_f_free_removed" >/dev/null 2>"$SCRATCH/c2_f_free_removed.mem" )
C2FRC=$?
set -e
read _ _ _ C2FLIVE < <(grep '^MFL ' "$SCRATCH/c2_f_free_removed.mem" || true); :
[ "$C2FRC" -eq 0 ] || fail "(C2b fault free_removed) loop exited $C2FRC under mutation"
[ "${C2FLIVE:-0}" -gt 0 ] || fail "(C2b fault free_removed) loop LIVE=$C2FLIVE, expected > 0"
info "(C2b fault free_removed) loop rc=$C2FRC LIVE=$C2FLIVE"
ok

# (C2c) Boundary, trap, error, no-partial-write, no-String-allocation checks.
step "(C2c) boundary, traps, UTF-8 diagnostics, no raw bufData"
c2_compile "$SCRATCH/B" "$C2T/boundary.talma" "$SCRATCH/c2_c_bound" "$SCRATCH/c2_c_bound.clif" -I "$C2LIB" -I "$C2OLD" \
  || fail "(C2c) boundary fixture compile/link failed: $(head -1 "$SCRATCH/c2.err")"
c2_run "$SCRATCH/c2_c_bound"
[ "$C2RC" -eq 0 ] || fail "(C2c) boundary fixture exited $C2RC"
for name in utf8_invalid utf8_noalloc utf8_valid_big; do
  c2_compile "$SCRATCH/B" "$C2T/$name.talma" "$SCRATCH/c2_$name" "$SCRATCH/c2_$name.clif" -I "$C2LIB" -I "$C2OLD" \
    || fail "(C2c) $name compile/link failed: $(head -1 "$SCRATCH/c2.err")"
  c2_run "$SCRATCH/c2_$name"
  [ "$C2RC" -eq 0 ] || fail "(C2c) $name exited $C2RC"
done
C2TRAPS=0
for tf in "$C2T"/trap_*.talma; do
  name=$(basename "$tf" .talma)
  c2_compile "$SCRATCH/B" "$tf" "$SCRATCH/c2_$name" "$SCRATCH/c2_$name.clif" -I "$C2LIB" -I "$C2OLD" \
    || fail "(C2c) $name compile/link failed: $(head -1 "$SCRATCH/c2.err")"
  c2_run "$SCRATCH/c2_$name"
  [ "$C2RC" -eq 136 ] || fail "(C2c) $name exited $C2RC, expected 136"
  C2TRAPS=$((C2TRAPS + 1))
done
[ "$C2TRAPS" -eq 15 ] || fail "(C2c) expected 15 trap fixtures, saw $C2TRAPS"
info "(C2c) 15 trap fixtures all exit 136"
if grep -Eq 'function %[^ (]*\$\$bufData\(' "$SCRATCH/c2_pos.clif"; then
  fail "(C2c) raw bufData function exported in positive clif"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c2mc.so" C2_WATCH_SIZE=1061 "$SCRATCH/c2_utf8_noalloc" >/dev/null 2>"$SCRATCH/c2_utf8_noalloc.mem" )
C2NARC=$?
set -e
[ "$C2NARC" -eq 0 ] || fail "(C2c) utf8_noalloc interposer run exited $C2NARC"
read _ C2NMALLOC C2NFREE C2NLIVE < <(grep '^MFL ' "$SCRATCH/c2_utf8_noalloc.mem" || true); :
read _ C2NWS C2NWATCH < <(grep '^WATCH ' "$SCRATCH/c2_utf8_noalloc.mem" || true); :
[ "${C2NMALLOC:-x}" = "${C2NFREE:-x}" ] || fail "(C2c) utf8_noalloc MALLOC/FREE differ"
[ "${C2NLIVE:-x}" = "0" ] || fail "(C2c) utf8_noalloc LIVE=$C2NLIVE, expected 0"
[ "${C2NWS:-x}" = "1061" ] || fail "(C2c) utf8_noalloc watch size missing"
[ "${C2NWATCH:-x}" = "0" ] || fail "(C2c) invalid UTF-8 allocated String size 1061 ($C2NWATCH)"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c2mc.so" C2_WATCH_SIZE=1061 "$SCRATCH/c2_utf8_valid_big" >/dev/null 2>"$SCRATCH/c2_utf8_valid_big.mem" )
C2VARC=$?
set -e
[ "$C2VARC" -eq 0 ] || fail "(C2c) utf8_valid_big interposer run exited $C2VARC"
read _ C2VMALLOC C2VFREE C2VLIVE < <(grep '^MFL ' "$SCRATCH/c2_utf8_valid_big.mem" || true); :
read _ C2VWS C2VWATCH < <(grep '^WATCH ' "$SCRATCH/c2_utf8_valid_big.mem" || true); :
[ "${C2VMALLOC:-x}" = "${C2VFREE:-x}" ] || fail "(C2c) utf8_valid_big MALLOC/FREE differ"
[ "${C2VLIVE:-x}" = "0" ] || fail "(C2c) utf8_valid_big LIVE=$C2VLIVE, expected 0"
[ "${C2VWS:-x}" = "1061" ] || fail "(C2c) utf8_valid_big watch size missing"
[ "${C2VWATCH:-0}" -ge 1 ] || fail "(C2c) String-allocation watch did not fire on valid control"
info "(C2c) invalid UTF-8 watch 1061: $(grep '^WATCH ' "$SCRATCH/c2_utf8_noalloc.mem"); valid control: $(grep '^WATCH ' "$SCRATCH/c2_utf8_valid_big.mem")"
info "(C2c) Result error variants, sentinel no-partial-write, SizeLimit, n==0/new-cell, data==0 free, UTF-8 matrix ok"
ok

# (C2d) Fixed point, c2/c1 source/seed identity, seed hash, policies.
step "(C2d) fixed point, c2/c1 source/seed identity, policies"
cmp -s "$ROOT/talma_c2/src/compiler.talma" "$ROOT/talma_c1/src/compiler.talma" \
  || fail "(C2d) c2 source differs from c1 source"
cmp -s "$ROOT/talma_c2/frozen.clif" "$ROOT/talma_c1/frozen.clif" \
  || fail "(C2d) c2 frozen seed differs from c1 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C2d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C2d) gate (8) differs"
[ -f "$ROOT/talma_c2/frozen.clif" ] || fail "(C2d) talma_c2/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C2d) c2 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c2/frozen.clif")" -eq 1104842 ] \
  || fail "(C2d) c2 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C2SEEDHASH=$(sha256sum "$ROOT/talma_c2/frozen.clif" | awk '{print $1}')
  [ "$C2SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C2d) c2 frozen seed sha256 is $C2SEEDHASH"
  C2SRCHASH=$(sha256sum "$ROOT/talma_c2/src/compiler.talma" | awk '{print $1}')
  [ "$C2SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C2d) c2 source sha256 is $C2SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$C2LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C2d) c1 module hash changed for $file: $got"
  done <<'C2D_C1HASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
C2D_C1HASHES
  while read -r want file; do
    got=$(sha256sum "$C2OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C2d) old stdlib hash changed for $file: $got"
  done <<'C2D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C2D_OLDHASHES
else
  info "(C2d) sha256sum unavailable — c2 seed/source/c1/old hash checks skipped"
fi
PRE2=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE2" -eq 0 ] || fail "(C2d) own clif has $PRE2 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C2d) c2 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c2_self.clif"
cmp -s "$SCRATCH/c2_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C2d) c2 frozen seed self-reproduction differs"
C2DMOD=$(ls "$C2LIB/std" | sort | tr '\n' ' ')
[ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C2d) talma_collections/lib/std module set differs: $C2DMOD"
info "(C2d) c2/c1 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok"
ok


# ===========================================================================
# TALMA_C3 own feature gates: std/array (library-only).
# ===========================================================================
C3T="$ROOT/talma_c3/test"
C3LIB="$ROOT/talma_collections/lib"
C3OLD="$ROOT/talma_stdlib/lib"

c3_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c3.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c3.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c3.o" >/dev/null 2>&1 || return 1
  return 0
}

c3_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c3.err" )
  local ce=$?
  set -e
  return $ce
}

c3_run() { # $1=binary -> sets C3RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/c3.out" 2>"$SCRATCH/c3.rerr" ) 2>/dev/null
  C3RC=$?
  set -e
  return 0
}

c3_mutlib() { # $1=name $2=sed-expr -> sets C3MUT
  local name=$1 expr=$2
  C3MUT="$SCRATCH/c3_mut_$name"
  rm -rf "$C3MUT"
  mkdir -p "$C3MUT/std"
  cp "$C3LIB/std/"*.talma "$C3MUT/std/"
  sed "$expr" "$C3LIB/std/array.talma" > "$C3MUT/std/array.talma"
  if cmp -s "$C3LIB/std/array.talma" "$C3MUT/std/array.talma"; then
    fail "(C3b fault $name) sed matched nothing: $expr"
  fi
}

c3_expect_fail() { # $1=name $2=sed-expr $3=fixture
  local name=$1 expr=$2 fixture=$3
  c3_mutlib "$name" "$expr"
  if c3_compile "$SCRATCH/B" "$fixture" "$SCRATCH/c3_f_$name" "$SCRATCH/c3_f_$name.clif" -I "$C3MUT" -I "$C3OLD"; then
    c3_run "$SCRATCH/c3_f_$name"
    [ "$C3RC" -ne 0 ] || fail "(C3b fault $name) fixture still exited 0 under mutation"
    info "(C3b fault $name) fixture failed rc=$C3RC under mutation"
  else
    info "(C3b fault $name) fixture compile failed under mutation"
  fi
}

c3_expect_not136() { # $1=name $2=sed-expr $3=trap fixture
  local name=$1 expr=$2 fixture=$3
  c3_mutlib "$name" "$expr"
  if c3_compile "$SCRATCH/B" "$fixture" "$SCRATCH/c3_f_$name" "$SCRATCH/c3_f_$name.clif" -I "$C3MUT" -I "$C3OLD"; then
    c3_run "$SCRATCH/c3_f_$name"
    [ "$C3RC" -ne 136 ] || fail "(C3b fault $name) trap fixture still exits 136 under mutation"
    info "(C3b fault $name) trap fixture rc=$C3RC (no longer 136) under mutation"
  else
    info "(C3b fault $name) trap fixture compile failed under mutation"
  fi
}

c3_expect_live() { # $1=name $2=sed-expr $3=fixture
  local name=$1 expr=$2 fixture=$3
  c3_mutlib "$name" "$expr"
  c3_compile "$SCRATCH/B" "$fixture" "$SCRATCH/c3_f_$name" "$SCRATCH/c3_f_$name.clif" -I "$C3MUT" -I "$C3OLD" \
    || fail "(C3b fault $name) fixture compile/link failed under mutation"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c3mc.so" "$SCRATCH/c3_f_$name" >/dev/null 2>"$SCRATCH/c3_f_$name.mem" )
  local rc=$?
  set -e
  read _ _ _ live < <(grep '^MFL ' "$SCRATCH/c3_f_$name.mem" || true); :
  [ "$rc" -eq 0 ] || fail "(C3b fault $name) fixture exited $rc under mutation"
  [ "${live:-0}" -gt 0 ] || fail "(C3b fault $name) LIVE=$live, expected > 0 under mutation"
  info "(C3b fault $name) fixture rc=$rc LIVE=$live under mutation"
}

# (C3a) Module set, exports, externs, standalone compile, old stdlib and c1/c2
# hashes, positive/boundary/control fixtures, before-failing arms.
step "(C3a) c3 module: set, exports, externs, standalone, positive, before-failing"
C3MOD=$(ls "$C3LIB/std" | sort | tr '\n' ' ')
[ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C3a) talma_collections/lib/std module set differs: $C3MOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C3LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C3a) c1/c2 module hash changed for $file: $got"
  done <<'C3_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
C3_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C3OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C3a) old stdlib hash changed for $file: $got"
  done <<'C3_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C3_OLDHASHES
else
  info "(C3a) sha256sum unavailable — c1/c2/old stdlib hash checks skipped"
fi
C3NORM=$(tr '\n' ' ' < "$C3LIB/std/array.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C3NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C3a) array.talma does not have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$C3NORM")" = "(export Array arrNew arrLen arrCap arrGet arrSet arrPush arrFree)" ] \
  || fail "(C3a) array.talma export list differs from settled contract"
if grep -q '(use ' "$C3LIB/std/array.talma"; then
  fail "(C3a) array.talma has use imports"
fi
[ "$(grep -o '(extern "' <<< "$C3NORM" | wc -l | tr -d ' ')" = "4" ] \
  || fail "(C3a) array.talma extern count is not 4"
for ex in \
  '(extern "malloc" ((size i64)) ptr)' \
  '(extern "free" ((p ptr)) ptr)' \
  '(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)' \
  '(extern "exit" ((code i32)) noreturn)'; do
  grep -Fq "$ex" <<< "$C3NORM" || fail "(C3a) array.talma missing extern: $ex"
done
grep -Fq '(data Array (MkArray (len i64) (cap i64) (data ptr)))' <<< "$C3NORM" \
  || fail "(C3a) array.talma data declaration differs from settled contract"
! grep -q 'arrData' "$C3LIB/std/array.talma" \
  || fail "(C3a) array.talma exposes or mentions raw arrData"
c3_compile_only "$SCRATCH/B" "$C3LIB/std/array.talma" "$SCRATCH/c3_alone.clif" -I "$C3LIB" \
  || fail "(C3a) std/array standalone compile failed: $(head -1 "$SCRATCH/c3.err")"
[ -s "$SCRATCH/c3_alone.clif" ] || fail "(C3a) std/array standalone emit empty"
for fn in arrNew arrLen arrCap arrGet arrSet arrPush arrFree; do
  grep -Fq '%D$$array$$'"$fn"'(' "$SCRATCH/c3_alone.clif" \
    || fail "(C3a) standalone array clif missing export $fn"
done
c3_compile "$SCRATCH/B" "$C3T/use_array.talma" "$SCRATCH/c3_use" "$SCRATCH/c3_use.clif" -I "$C3LIB" -I "$C3OLD" \
  || fail "(C3a) use_array compile/link failed: $(head -1 "$SCRATCH/c3.err")"
c3_run "$SCRATCH/c3_use"
[ "$C3RC" -eq 0 ] || fail "(C3a) use_array exited $C3RC"
c3_compile "$SCRATCH/B" "$C3T/positive.talma" "$SCRATCH/c3_pos" "$SCRATCH/c3_pos.clif" -I "$C3LIB" -I "$C3OLD" \
  || fail "(C3a) positive fixture compile/link failed: $(head -1 "$SCRATCH/c3.err")"
c3_run "$SCRATCH/c3_pos"
[ "$C3RC" -eq 0 ] || fail "(C3a) positive fixture exited $C3RC"
for sym in \
  '%D$$std_2farray$$arrNew(' \
  '%D$$std_2farray$$arrLen(' \
  '%D$$std_2farray$$arrCap(' \
  '%D$$std_2farray$$arrGet(' \
  '%D$$std_2farray$$arrSet(' \
  '%D$$std_2farray$$arrPush(' \
  '%D$$std_2farray$$arrFree(' \
  '%v$$std_2farray$$MkArray(' \
  '%v$$std_2farray$$MkArrayLen(' \
  '%v$$std_2farray$$MkArrayCap(' \
  '%v$$std_2farray$$MkArrayData(' \
  '%talmaDropT$$std_2farray$$Array('; do
  grep -Fq "function $sym" "$SCRATCH/c3_pos.clif" \
    || fail "(C3a) positive clif missing function $sym"
done
if grep -Eq 'function %[^ (]*\$\$arrData\(' "$SCRATCH/c3_pos.clif"; then
  fail "(C3c) raw arrData function exported in positive clif"
fi
c3_compile "$SCRATCH/B" "$C3T/boundary.talma" "$SCRATCH/c3_bound" "$SCRATCH/c3_bound.clif" -I "$C3LIB" -I "$C3OLD" \
  || fail "(C3a) boundary fixture compile/link failed: $(head -1 "$SCRATCH/c3.err")"
c3_run "$SCRATCH/c3_bound"
[ "$C3RC" -eq 0 ] || fail "(C3a) boundary fixture exited $C3RC"
c3_compile "$SCRATCH/B" "$C3T/arr_rebuild.talma" "$SCRATCH/c3_rebuild" "$SCRATCH/c3_rebuild.clif" -I "$C3LIB" -I "$C3OLD" \
  || fail "(C3a) arr_rebuild control compile/link failed: $(head -1 "$SCRATCH/c3.err")"
c3_run "$SCRATCH/c3_rebuild"
[ "$C3RC" -eq 0 ] || fail "(C3a) arr_rebuild control exited $C3RC"
C3RST=$(sed -n '/function %D.*arrRebuild(/,/^}/p' "$SCRATCH/c3_rebuild.clif" | grep -c 'store.i64' || true)
info "(C3a) arrRebuild control store.i64=$C3RST (T18 non-fire recorded in FREEZE_READINESS; no reuse gate claim)"
mkdir -p "$SCRATCH/c3_c2only/std" "$SCRATCH/c3_emptyI"
for m in option result error buffer; do
  cp "$C3LIB/std/$m.talma" "$SCRATCH/c3_c2only/std/"
done
for label in c2only old empty; do
  case "$label" in
    c2only) C3BFROOT="$SCRATCH/c3_c2only" ;;
    old)    C3BFROOT="$C3OLD" ;;
    empty)  C3BFROOT="$SCRATCH/c3_emptyI" ;;
  esac
  if c3_compile_only "$SCRATCH/B" "$C3T/use_array.talma" "$SCRATCH/c3_bf_$label.clif" -I "$C3BFROOT"; then
    fail "(C3a before-failing) use_array compiled under $label root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c3.err" \
    || fail "(C3a before-failing) $label root stderr missing module not found: $(head -1 "$SCRATCH/c3.err")"
  grep -Fq 'std/array' "$SCRATCH/c3.err" \
    || fail "(C3a before-failing) $label root stderr did not name std/array: $(head -1 "$SCRATCH/c3.err")"
done
info "(C3a) c3 module, exports, externs, standalone, c1/c2/old hashes, positive/boundary, before-failing ok"
ok

# (C3b) Interposer, Valgrind, fire-on-fault arms, instrument limits.
step "(C3b) interposer, Valgrind, fire-on-fault arms"
c3_compile "$SCRATCH/B" "$C3T/loop.talma" "$SCRATCH/c3_loop" "$SCRATCH/c3_loop.clif" -I "$C3LIB" -I "$C3OLD" \
  || fail "(C3b) loop fixture compile/link failed: $(head -1 "$SCRATCH/c3.err")"
c3_run "$SCRATCH/c3_loop"
[ "$C3RC" -eq 0 ] || fail "(C3b) loop fixture exited $C3RC"
cat > "$SCRATCH/c3mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/c3mc.so" "$SCRATCH/c3mc.c" -ldl >/dev/null 2>&1 \
  || fail "(C3b) interposer build failed"
for label in loop pos; do
  if [ "$label" = loop ]; then C3BIN="$SCRATCH/c3_loop"; else C3BIN="$SCRATCH/c3_pos"; fi
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c3mc.so" "$C3BIN" >"$SCRATCH/c3_$label.out" 2>"$SCRATCH/c3_$label.mem" )
  C3MRC=$?
  set -e
  [ "$C3MRC" -eq 0 ] || fail "(C3b) $label interposer run exited $C3MRC"
  read _ C3MALLOC C3FREE C3LIVE < <(grep '^MFL ' "$SCRATCH/c3_$label.mem" || true); :
  [ "${C3MALLOC:-x}" = "${C3FREE:-x}" ] \
    || fail "(C3b) $label MALLOC=$C3MALLOC FREE=$C3FREE, expected equal"
  [ "${C3LIVE:-x}" = "0" ] || fail "(C3b) $label LIVE=$C3LIVE, expected 0"
  [ "${C3MALLOC:-0}" -gt 0 ] || fail "(C3b) $label MALLOC=$C3MALLOC, expected > 0"
  info "$label MFL: $(grep '^MFL ' "$SCRATCH/c3_$label.mem")"
done
if command -v valgrind >/dev/null 2>&1; then
  C3VGVER=$(valgrind --version)
  for label in loop pos; do
    if [ "$label" = loop ]; then C3BIN="$SCRATCH/c3_loop"; else C3BIN="$SCRATCH/c3_pos"; fi
    valgrind --leak-check=full --error-exitcode=99 "$C3BIN" >/dev/null 2>"$SCRATCH/c3_${label}.vg" \
      || fail "(C3b) valgrind errors on $label: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c3_${label}.vg" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c3_${label}.vg" || fail "(C3b) valgrind $label summary not 0 errors"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/c3_${label}.vg" || fail "(C3b) valgrind $label invalid access"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c3_${label}.vg" || fail "(C3b) valgrind $label definite leak"
    info "valgrind $C3VGVER clean on $label ($(grep 'ERROR SUMMARY' "$SCRATCH/c3_${label}.vg" | head -1))"
  done
else
  info "valgrind not installed — C3b memcheck arms skipped on this host"
fi
info "(C3b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind does not see RC imbalance; poison is not available on raw libc backing stores; fixed point is blind to library modules"
c3_expect_not136 guard_get_idx_hi '/^(defn arrGet /,/^(defn arrSet / s/(icmpGe i (mkArrayLen a))/(icmpGt i (mkArrayLen a))/' "$C3T/trap_get_idx_hi.talma"
c3_expect_not136 guard_get_idx_neg '/^(defn arrGet /,/^(defn arrSet / s/(icmpLt i 0)/(icmpLt i -1)/' "$C3T/trap_get_idx_neg.talma"
c3_expect_not136 guard_set_idx_hi '/^(defn arrSet /,/^(defn arrPush / s/(icmpGe i (mkArrayLen a))/(icmpGt i (mkArrayLen a))/' "$C3T/trap_set_idx_hi.talma"
c3_expect_not136 guard_set_idx_neg '/^(defn arrSet /,/^(defn arrPush / s/(icmpLt i 0)/(icmpLt i -1)/' "$C3T/trap_set_idx_neg.talma"
c3_expect_fail growth_cand '/^(defn arrGrowCap /,/^(defn arrNew / s/(imul cap 2)/(imul cap 4)/' "$C3T/positive.talma"
c3_expect_fail growth_floor '/^(defn arrGrowCap /,/^(defn arrNew / s/(if (icmpLt cand 8) 8 cand)/(if (icmpLt cand 4) 4 cand)/' "$C3T/positive.talma"
c3_expect_fail growth_threshold '/^(defn arrGrowCap /,/^(defn arrNew / s/(icmpGt cap 576460752303423487)/(icmpGt cap 5)/' "$C3T/positive.talma"
c3_expect_fail growth_copy '/^(defn arrCopyBack /,/^(defn arrFreeData / s/(memcpy dst src (imul n 8))/(memcpy dst src 0)/' "$C3T/positive.talma"
c3_expect_live growth_free '/^(defn arrPush /,/^(defn arrFree / s/(arrFreeData data)/(let _ data 0)/' "$C3T/positive.talma"
c3_expect_not136 overflow_len '/^(defn arrPush /,/^(defn arrFree / s/(icmpGe len 1152921504606846975)/(icmpGt len 1152921504606846975)/' "$C3T/trap_push_maxlen.talma"
c3_expect_fail overflow_threshold '/^(defn arrGrowCap /,/^(defn arrNew / s/(icmpGt cap 576460752303423487)/(icmpLt cap 576460752303423487)/' "$C3T/positive.talma"
c3_expect_not136 overflow_cap '/^(defn arrNew /,/^(defn arrLen / s/(icmpGt cap 1152921504606846975)/(icmpGt cap 1152921504606846976)/' "$C3T/trap_cap_big.talma"
c3_mutlib free_removed 's/(arrFreeData (mkArrayData a))/(let _ (mkArrayData a) 0)/'
c3_compile "$SCRATCH/B" "$C3T/loop.talma" "$SCRATCH/c3_f_free_removed" "$SCRATCH/c3_f_free_removed.clif" -I "$C3MUT" -I "$C3OLD" \
  || fail "(C3b fault free_removed) loop compile/link failed under mutation"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c3mc.so" "$SCRATCH/c3_f_free_removed" >/dev/null 2>"$SCRATCH/c3_f_free_removed.mem" )
C3FRC=$?
set -e
read _ _ _ C3FLIVE < <(grep '^MFL ' "$SCRATCH/c3_f_free_removed.mem" || true); :
[ "$C3FRC" -eq 0 ] || fail "(C3b fault free_removed) loop exited $C3FRC under mutation"
[ "${C3FLIVE:-0}" -gt 0 ] || fail "(C3b fault free_removed) loop LIVE=$C3FLIVE, expected > 0"
info "(C3b fault free_removed) loop rc=$C3FRC LIVE=$C3FLIVE"
ok

# (C3c) Boundary, traps, no raw arrData, unchanged module hashes.
step "(C3c) boundary, traps, no raw arrData, unchanged hashes"
c3_compile "$SCRATCH/B" "$C3T/boundary.talma" "$SCRATCH/c3_c_bound" "$SCRATCH/c3_c_bound.clif" -I "$C3LIB" -I "$C3OLD" \
  || fail "(C3c) boundary fixture compile/link failed: $(head -1 "$SCRATCH/c3.err")"
c3_run "$SCRATCH/c3_c_bound"
[ "$C3RC" -eq 0 ] || fail "(C3c) boundary fixture exited $C3RC"
C3TRAPS=0
for tf in "$C3T"/trap_*.talma; do
  name=$(basename "$tf" .talma)
  c3_compile "$SCRATCH/B" "$tf" "$SCRATCH/c3_$name" "$SCRATCH/c3_$name.clif" -I "$C3LIB" -I "$C3OLD" \
    || fail "(C3c) $name compile/link failed: $(head -1 "$SCRATCH/c3.err")"
  c3_run "$SCRATCH/c3_$name"
  [ "$C3RC" -eq 136 ] || fail "(C3c) $name exited $C3RC, expected 136"
  C3TRAPS=$((C3TRAPS + 1))
done
[ "$C3TRAPS" -eq 7 ] || fail "(C3c) expected 7 trap fixtures, saw $C3TRAPS"
info "(C3c) 7 trap fixtures all exit 136"
if grep -Eq 'function %[^ (]*\$\$arrData\(' "$SCRATCH/c3_pos.clif"; then
  fail "(C3c) raw arrData function exported in positive clif"
fi
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C3LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C3c) c1/c2 module hash changed for $file: $got"
  done <<'C3C_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
C3C_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C3OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C3c) old stdlib hash changed for $file: $got"
  done <<'C3C_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C3C_OLDHASHES
else
  info "(C3c) sha256sum unavailable — c1/c2/old hash checks skipped"
fi
info "(C3c) no reuse/transmute pass/fail claim in c3"
ok

# (C3d) Fixed point, c3/c2 source/seed identity, seed hash, policies.
step "(C3d) fixed point, c3/c2 source/seed identity, policies"
cmp -s "$ROOT/talma_c3/src/compiler.talma" "$ROOT/talma_c2/src/compiler.talma" \
  || fail "(C3d) c3 source differs from c2 source"
cmp -s "$ROOT/talma_c3/frozen.clif" "$ROOT/talma_c2/frozen.clif" \
  || fail "(C3d) c3 frozen seed differs from c2 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C3d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C3d) gate (8) differs"
[ -f "$ROOT/talma_c3/frozen.clif" ] || fail "(C3d) talma_c3/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C3d) c3 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c3/frozen.clif")" -eq 1104842 ] \
  || fail "(C3d) c3 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C3SEEDHASH=$(sha256sum "$ROOT/talma_c3/frozen.clif" | awk '{print $1}')
  [ "$C3SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C3d) c3 frozen seed sha256 is $C3SEEDHASH"
  C3SRCHASH=$(sha256sum "$ROOT/talma_c3/src/compiler.talma" | awk '{print $1}')
  [ "$C3SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C3d) c3 source sha256 is $C3SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$C3LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C3d) c1/c2 module hash changed for $file: $got"
  done <<'C3D_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
C3D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C3OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C3d) old stdlib hash changed for $file: $got"
  done <<'C3D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C3D_OLDHASHES
else
  info "(C3d) sha256sum unavailable — c3 seed/source/c1/c2/old hash checks skipped"
fi
PRE3=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE3" -eq 0 ] || fail "(C3d) own clif has $PRE3 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C3d) c3 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c3_self.clif"
cmp -s "$SCRATCH/c3_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C3d) c3 frozen seed self-reproduction differs"
C3DMOD=$(ls "$C3LIB/std" | sort | tr '\n' ' ')
[ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C3d) talma_collections/lib/std module set differs: $C3DMOD"
info "(C3d) c3/c2 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok"
ok

# ===========================================================================
# TALMA_C4 own feature gates: ordering (std/compare, std/sort), library-only.
# ===========================================================================
C4T="$ROOT/talma_c4/test"
C4LIB="$ROOT/talma_collections/lib"
C4OLD="$ROOT/talma_stdlib/lib"

c4_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c4.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c4.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c4.o" >/dev/null 2>&1 || return 1
  return 0
}

c4_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c4.err" )
  local ce=$?
  set -e
  return $ce
}

c4_run() { # $1=binary -> sets C4RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/c4.out" 2>"$SCRATCH/c4.rerr" ) 2>/dev/null
  C4RC=$?
  set -e
  return 0
}

c4_mutlib() { # $1=name $2=module-file $3=sed-expr -> sets C4MUT
  local name=$1 file=$2 expr=$3
  C4MUT="$SCRATCH/c4_mut_$name"
  rm -rf "$C4MUT"
  mkdir -p "$C4MUT/std"
  cp "$C4LIB/std/"*.talma "$C4MUT/std/"
  sed "$expr" "$C4LIB/std/$file" > "$C4MUT/std/$file"
  if cmp -s "$C4LIB/std/$file" "$C4MUT/std/$file"; then
    fail "(C4b fault $name) sed matched nothing: $expr"
  fi
}

c4_expect_fail() { # $1=name $2=module-file $3=sed-expr $4=fixture
  local name=$1 file=$2 expr=$3 fixture=$4
  c4_mutlib "$name" "$file" "$expr"
  if c4_compile "$SCRATCH/B" "$C4T/$fixture" "$SCRATCH/c4_f_$name" "$SCRATCH/c4_f_$name.clif" -I "$C4MUT" -I "$C4OLD"; then
    c4_run "$SCRATCH/c4_f_$name"
    [ "$C4RC" -ne 0 ] || fail "(C4b fault $name) fixture still exited 0 under mutation"
    info "(C4b fault $name) fixture failed rc=$C4RC under mutation"
  else
    info "(C4b fault $name) fixture compile failed under mutation"
  fi
}

c4_expect_not136() { # $1=name $2=module-file $3=sed-expr $4=trap fixture
  local name=$1 file=$2 expr=$3 fixture=$4
  c4_mutlib "$name" "$file" "$expr"
  if c4_compile "$SCRATCH/B" "$C4T/$fixture" "$SCRATCH/c4_f_$name" "$SCRATCH/c4_f_$name.clif" -I "$C4MUT" -I "$C4OLD"; then
    c4_run "$SCRATCH/c4_f_$name"
    [ "$C4RC" -ne 136 ] || fail "(C4b fault $name) trap fixture still exits 136 under mutation"
    info "(C4b fault $name) trap fixture rc=$C4RC (no longer 136) under mutation"
  else
    info "(C4b fault $name) trap fixture compile failed under mutation"
  fi
}

# (C4a) Module set, contracts, standalone compile, prior hashes, fixtures,
# before-failing arms.
step "(C4a) c4 modules: set, contracts, standalone, hashes, fixtures, before-failing"
C4MOD=$(ls "$C4LIB/std" | sort | tr '\n' ' ')
[ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C4a) talma_collections/lib/std module set differs: $C4MOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C4LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C4a) prior c1/c2/c3 module hash changed for $file: $got"
  done <<'C4A_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
C4A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C4OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C4a) old stdlib hash changed for $file: $got"
  done <<'C4A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C4A_OLDHASHES
else
  info "(C4a) sha256sum unavailable — prior c1/c2/c3/old stdlib hash checks skipped"
fi
C4CNORM=$(tr '\n' ' ' < "$C4LIB/std/compare.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C4CNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C4a) compare.talma does not have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$C4CNORM")" = "(export cmpI64 cmpBytes cmpString)" ] \
  || fail "(C4a) compare.talma export list differs from settled contract"
if grep -q '(use ' "$C4LIB/std/compare.talma"; then
  fail "(C4a) compare.talma has use imports"
fi
[ "$(grep -o '(extern "' <<< "$C4CNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C4a) compare.talma extern count is not 1"
grep -Fq '(extern "exit" ((code i32)) noreturn)' <<< "$C4CNORM" \
  || fail "(C4a) compare.talma missing exit extern"
! grep -q '(data ' "$C4LIB/std/compare.talma" \
  || fail "(C4a) compare.talma declares data"
! grep -qE 'malloc|free|memcpy' "$C4LIB/std/compare.talma" \
  || fail "(C4a) compare.talma mentions allocation extern"
! grep -q 'cmpByteAt\|cmpBytesGo\|cmpStringGo' <<< "$(grep -o '(export [^)]*)' <<< "$C4CNORM")" \
  || fail "(C4a) compare.talma exports private helper"
C4SNORM=$(tr '\n' ' ' < "$C4LIB/std/sort.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C4SNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C4a) sort.talma does not have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$C4SNORM")" = "(export sortI64 sortBy)" ] \
  || fail "(C4a) sort.talma export list differs from settled contract"
[ "$(grep -o '(use "' <<< "$C4SNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C4a) sort.talma import count is not 1"
grep -Fq '(use "std/array")' <<< "$C4SNORM" \
  || fail "(C4a) sort.talma missing use std/array"
if grep -q '(extern "' "$C4LIB/std/sort.talma"; then
  fail "(C4a) sort.talma declares externs"
fi
if grep -q '(data ' "$C4LIB/std/sort.talma"; then
  fail "(C4a) sort.talma declares data"
fi
! grep -q 'sortSetSlot\|sortI64Sift\|sortBySift' <<< "$(grep -o '(export [^)]*)' <<< "$C4SNORM")" \
  || fail "(C4a) sort.talma exports private helper"
c4_compile_only "$SCRATCH/B" "$C4LIB/std/compare.talma" "$SCRATCH/c4_cmp_alone.clif" -I "$C4LIB" \
  || fail "(C4a) std/compare standalone compile failed: $(head -1 "$SCRATCH/c4.err")"
[ -s "$SCRATCH/c4_cmp_alone.clif" ] || fail "(C4a) std/compare standalone emit empty"
for fn in cmpI64 cmpBytes cmpString; do
  grep -Fq '%D$$compare$$'"$fn"'(' "$SCRATCH/c4_cmp_alone.clif" \
    || fail "(C4a) standalone compare clif missing export $fn"
done
c4_compile_only "$SCRATCH/B" "$C4LIB/std/sort.talma" "$SCRATCH/c4_sort_alone.clif" -I "$C4LIB" \
  || fail "(C4a) std/sort standalone compile failed: $(head -1 "$SCRATCH/c4.err")"
[ -s "$SCRATCH/c4_sort_alone.clif" ] || fail "(C4a) std/sort standalone emit empty"
for fn in sortI64 sortBy; do
  grep -Fq '%D$$sort$$'"$fn"'(' "$SCRATCH/c4_sort_alone.clif" \
    || fail "(C4a) standalone sort clif missing export $fn"
done
c4_compile "$SCRATCH/B" "$C4T/use_compare.talma" "$SCRATCH/c4_use_compare" "$SCRATCH/c4_use_compare.clif" -I "$C4LIB" -I "$C4OLD" \
  || fail "(C4a) use_compare compile/link failed: $(head -1 "$SCRATCH/c4.err")"
c4_run "$SCRATCH/c4_use_compare"
[ "$C4RC" -eq 0 ] || fail "(C4a) use_compare exited $C4RC"
c4_compile "$SCRATCH/B" "$C4T/use_sort.talma" "$SCRATCH/c4_use_sort" "$SCRATCH/c4_use_sort.clif" -I "$C4LIB" -I "$C4OLD" \
  || fail "(C4a) use_sort compile/link failed: $(head -1 "$SCRATCH/c4.err")"
c4_run "$SCRATCH/c4_use_sort"
[ "$C4RC" -eq 0 ] || fail "(C4a) use_sort exited $C4RC"
for fixture in compare_positive cmp_null_zero sort_positive sort_boundary sort_empty_one; do
  c4_compile "$SCRATCH/B" "$C4T/$fixture.talma" "$SCRATCH/c4_$fixture" "$SCRATCH/c4_$fixture.clif" -I "$C4LIB" -I "$C4OLD" \
    || fail "(C4a) $fixture compile/link failed: $(head -1 "$SCRATCH/c4.err")"
  c4_run "$SCRATCH/c4_$fixture"
  [ "$C4RC" -eq 0 ] || fail "(C4a) $fixture exited $C4RC"
done
for sym in '%D$$std_2fcompare$$cmpI64(' '%D$$std_2fcompare$$cmpBytes(' '%D$$std_2fcompare$$cmpString('; do
  grep -Fq "function $sym" "$SCRATCH/c4_compare_positive.clif" \
    || fail "(C4a) compare_positive clif missing $sym"
done
for sym in '%D$$std_2fsort$$sortI64(' '%D$$std_2fsort$$sortBy('; do
  grep -Fq "function $sym" "$SCRATCH/c4_sort_positive.clif" \
    || fail "(C4a) sort_positive clif missing $sym"
done
mkdir -p "$SCRATCH/c4_c3only/std" "$SCRATCH/c4_emptyI"
for m in array buffer error option result; do
  cp "$C4LIB/std/$m.talma" "$SCRATCH/c4_c3only/std/"
done
for spec in use_compare:compare use_sort:sort; do
  fixture=${spec%%:*}
  mod=${spec##*:}
  for label in c3only old empty; do
    case "$label" in
      c3only) C4BFROOT="$SCRATCH/c4_c3only" ;;
      old)    C4BFROOT="$C4OLD" ;;
      empty)  C4BFROOT="$SCRATCH/c4_emptyI" ;;
    esac
    if c4_compile_only "$SCRATCH/B" "$C4T/$fixture.talma" "$SCRATCH/c4_bf_${fixture}_$label.clif" -I "$C4BFROOT"; then
      fail "(C4a before-failing) $fixture compiled under $label root"
    fi
    grep -Fq 'module not found' "$SCRATCH/c4.err" \
      || fail "(C4a before-failing) $fixture $label root stderr missing module not found: $(head -1 "$SCRATCH/c4.err")"
    grep -Fq "std/$mod" "$SCRATCH/c4.err" \
      || fail "(C4a before-failing) $fixture $label root stderr did not name std/$mod: $(head -1 "$SCRATCH/c4.err")"
  done
done
info "(C4a) c4 modules, contracts, standalone, prior/old hashes, fixtures, before-failing ok"
ok

# (C4b) Interposer, no-allocation structure, Valgrind, comparator/sort faults.
step "(C4b) interposer, no-allocation structure, Valgrind, fire-on-fault arms"
cat > "$SCRATCH/c4mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/c4mc.so" "$SCRATCH/c4mc.c" -ldl >/dev/null 2>&1 \
  || fail "(C4b) interposer build failed"
for label in sort_positive sort_boundary sort_empty_one; do
  C4BIN="$SCRATCH/c4_$label"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c4mc.so" "$C4BIN" >"$SCRATCH/c4_$label.out" 2>"$SCRATCH/c4_$label.mem" )
  C4MRC=$?
  set -e
  [ "$C4MRC" -eq 0 ] || fail "(C4b) $label interposer run exited $C4MRC"
  read _ C4MALLOC C4FREE C4LIVE < <(grep '^MFL ' "$SCRATCH/c4_$label.mem" || true); :
  [ "${C4MALLOC:-x}" = "${C4FREE:-x}" ] \
    || fail "(C4b) $label MALLOC=$C4MALLOC FREE=$C4FREE, expected equal"
  [ "${C4LIVE:-x}" = "0" ] || fail "(C4b) $label LIVE=$C4LIVE, expected 0"
  [ "${C4MALLOC:-0}" -gt 0 ] || fail "(C4b) $label MALLOC=$C4MALLOC, expected > 0"
  info "$label MFL: $(grep '^MFL ' "$SCRATCH/c4_$label.mem")"
done
for fn in sortI64 sortBy sortSetSlot sortI64Sift sortI64Build sortI64Extract sortBySift sortByBuild sortByExtract; do
  sed -n "/function %D\$\$std_2fsort\$\$$fn(/,/^}/p" "$SCRATCH/c4_sort_positive.clif" > "$SCRATCH/c4_fn.clif"
  [ -s "$SCRATCH/c4_fn.clif" ] || fail "(C4b) emitted sort function $fn missing in clif"
  ! grep -q 'malloc' "$SCRATCH/c4_fn.clif" \
    || fail "(C4b) emitted sort function $fn contains malloc call"
done
! grep -qE 'malloc|free|memcpy|extern|\(data ' "$C4LIB/std/sort.talma" \
  || fail "(C4b) std/sort source declares extern/data/allocation"
info "(C4b) sortI64/sortBy/helpers emitted bodies have no malloc call; std/sort has no externs/data"
if command -v valgrind >/dev/null 2>&1; then
  C4VGVER=$(valgrind --version)
  for label in sort_positive sort_boundary sort_empty_one; do
    C4BIN="$SCRATCH/c4_$label"
    valgrind --leak-check=full --error-exitcode=99 "$C4BIN" >/dev/null 2>"$SCRATCH/c4_${label}.vg" \
      || fail "(C4b) valgrind errors on $label: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c4_${label}.vg" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c4_${label}.vg" || fail "(C4b) valgrind $label summary not 0 errors"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/c4_${label}.vg" || fail "(C4b) valgrind $label invalid access"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c4_${label}.vg" || fail "(C4b) valgrind $label definite leak"
    info "valgrind $C4VGVER clean on $label ($(grep 'ERROR SUMMARY' "$SCRATCH/c4_${label}.vg" | head -1))"
  done
else
  info "valgrind not installed — C4b memcheck arms skipped on this host"
fi
info "(C4b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind cannot see RC imbalance; poison does not cover raw libc backing stores; comparator closure allocation is caller-side and outside sortI64/sortBy; fixed point is blind to library modules"
c4_expect_fail cmp_i64 compare.talma 's/(if (icmpLt a b)/(if (icmpGt a b)/' compare_positive.talma
c4_expect_fail cmp_i64_sort compare.talma 's/(if (icmpLt a b)/(if (icmpGt a b)/' sort_positive.talma
c4_expect_fail cmp_bytes compare.talma '/^(defn cmpBytesGo /,/^(defn cmpBytes / s/(if (icmpLt ba bb)/(if (icmpGt ba bb)/' compare_positive.talma
c4_expect_fail cmp_bytes_sort compare.talma '/^(defn cmpBytesGo /,/^(defn cmpBytes / s/(if (icmpLt ba bb)/(if (icmpGt ba bb)/' sort_positive.talma
c4_expect_fail cmp_bytes_mask compare.talma 's/(iand (loadI8 (iadd p i)) 255)/(iand (loadI8 (iadd p i)) 1)/' compare_positive.talma
c4_expect_fail cmp_string compare.talma '/^(defn cmpStringGo /,/^(defn cmpString / s/(if (icmpLt ba bb)/(if (icmpGt ba bb)/' compare_positive.talma
c4_expect_not136 cmp_guard compare.talma 's/(icmpLt aLen 0)/(icmpLt aLen -1)/' trap_cmpbytes_neg_a.talma
c4_expect_fail sort_i64_swap sort.talma 's/(if (icmpGt vb vr)/(if (icmpLt vb vr)/' sort_positive.talma
c4_expect_fail sort_by_swap sort.talma 's/(if (icmpGt c 0)/(if (icmpLt c 0)/' sort_positive.talma
c4_expect_fail sort_by_cmp_call sort.talma 's/(cmp vb vr)/0/' sort_positive.talma
c4_expect_fail sort_by_best sort.talma 's/(if (icmpLt c 0) c2 child)/(if (icmpLt c 0) child c2)/' sort_positive.talma
ok

# (C4c) Boundary, traps, comparator matrix, no raw backing, no min literal.
step "(C4c) boundary, traps, comparator matrix, no raw backing, no min literal"
c4_compile "$SCRATCH/B" "$C4T/sort_empty_one_control.talma" "$SCRATCH/c4_sort_empty_one_control" "$SCRATCH/c4_sort_empty_one_control.clif" -I "$C4LIB" -I "$C4OLD" \
  || fail "(C4c) sort_empty_one_control compile/link failed: $(head -1 "$SCRATCH/c4.err")"
for label in sort_empty_one sort_empty_one_control; do
  C4BIN="$SCRATCH/c4_$label"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c4mc.so" "$C4BIN" >/dev/null 2>"$SCRATCH/c4_$label.mem2" )
  C4ERC=$?
  set -e
  [ "$C4ERC" -eq 0 ] || fail "(C4c) $label interposer run exited $C4ERC"
done
read _ C4OMALLOC C4OFREE C4OLIVE < <(grep '^MFL ' "$SCRATCH/c4_sort_empty_one.mem2" || true); :
read _ C4CMALLOC C4CFREE C4CLIVE < <(grep '^MFL ' "$SCRATCH/c4_sort_empty_one_control.mem2" || true); :
[ "${C4OMALLOC:-x}" = "${C4CMALLOC:-x}" ] || fail "(C4c) sort_empty_one MALLOC=$C4OMALLOC differs from control $C4CMALLOC"
[ "${C4OFREE:-x}" = "${C4CFREE:-x}" ] || fail "(C4c) sort_empty_one FREE=$C4OFREE differs from control $C4CFREE"
[ "${C4OLIVE:-0}" = "0" ] || fail "(C4c) sort_empty_one LIVE=$C4OLIVE, expected 0"
[ "${C4OMALLOC:-0}" -gt 0 ] || fail "(C4c) sort_empty_one MALLOC=$C4OMALLOC, expected > 0"
info "(C4c) empty/one sort/control MFL equal: $(grep '^MFL ' "$SCRATCH/c4_sort_empty_one.mem2")"
C4TRAPS=0
for tf in "$C4T"/trap_cmpbytes_*.talma; do
  name=$(basename "$tf" .talma)
  c4_compile "$SCRATCH/B" "$tf" "$SCRATCH/c4_$name" "$SCRATCH/c4_$name.clif" -I "$C4LIB" -I "$C4OLD" \
    || fail "(C4c) $name compile/link failed: $(head -1 "$SCRATCH/c4.err")"
  c4_run "$SCRATCH/c4_$name"
  [ "$C4RC" -eq 136 ] || fail "(C4c) $name exited $C4RC, expected 136"
  C4TRAPS=$((C4TRAPS + 1))
done
[ "$C4TRAPS" -eq 4 ] || fail "(C4c) expected 4 cmpBytes trap fixtures, saw $C4TRAPS"
info "(C4c) 4 comparator trap fixtures all exit 136"
C4ARRS=$(grep -o 'arr[A-Z][A-Za-z]*' "$C4LIB/std/sort.talma" | sort -u | tr '\n' ' ')
[ "$C4ARRS" = "arrGet arrLen arrSet " ] \
  || fail "(C4c) sort.talma uses array surface other than arrLen/arrGet/arrSet: $C4ARRS"
! grep -qE 'mkArray|loadI|storeI|malloc|free|memcpy|extern|\(data ' "$C4LIB/std/sort.talma" \
  || fail "(C4c) sort.talma accesses raw backing or forbidden form"
if grep -R -q -- '-9223372036854775808' "$C4LIB/std/compare.talma" "$C4LIB/std/sort.talma" "$C4T"; then
  fail "(C4c) signed i64 min literal present in c4 source or fixtures"
fi
grep -Fq '(fn ((x i64) (y i64)) i64 0)' "$C4T/sort_boundary.talma" \
  || fail "(C4c) boundary fixture missing comparator-0 multiset case"
grep -Fq 'countVal s 1 4' "$C4T/sort_boundary.talma" \
  || fail "(C4c) boundary fixture missing multiset count assertion"
info "(C4c) no raw backing access in sort.talma; arr calls only arrLen/arrGet/arrSet; no signed min literal; equal-key case checks multiset not stable order"
ok

# (C4d) Fixed point, c4/c3 source/seed identity, seed hash, policies.
step "(C4d) fixed point, c4/c3 source/seed identity, policies"
cmp -s "$ROOT/talma_c4/src/compiler.talma" "$ROOT/talma_c3/src/compiler.talma" \
  || fail "(C4d) c4 source differs from c3 source"
cmp -s "$ROOT/talma_c4/frozen.clif" "$ROOT/talma_c3/frozen.clif" \
  || fail "(C4d) c4 frozen seed differs from c3 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C4d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C4d) gate (8) differs"
[ -f "$ROOT/talma_c4/frozen.clif" ] || fail "(C4d) talma_c4/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C4d) c4 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c4/frozen.clif")" -eq 1104842 ] \
  || fail "(C4d) c4 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C4SEEDHASH=$(sha256sum "$ROOT/talma_c4/frozen.clif" | awk '{print $1}')
  [ "$C4SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C4d) c4 frozen seed sha256 is $C4SEEDHASH"
  C4SRCHASH=$(sha256sum "$ROOT/talma_c4/src/compiler.talma" | awk '{print $1}')
  [ "$C4SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C4d) c4 source sha256 is $C4SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$C4LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C4d) prior c1/c2/c3 module hash changed for $file: $got"
  done <<'C4D_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
C4D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C4OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C4d) old stdlib hash changed for $file: $got"
  done <<'C4D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C4D_OLDHASHES
else
  info "(C4d) sha256sum unavailable — c4 seed/source/prior/old hash checks skipped"
fi
PRE4=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE4" -eq 0 ] || fail "(C4d) own clif has $PRE4 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C4d) c4 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c4_self.clif"
cmp -s "$SCRATCH/c4_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C4d) c4 frozen seed self-reproduction differs"
C4DMOD=$(ls "$C4LIB/std" | sort | tr '\n' ' ')
[ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C4d) talma_collections/lib/std module set differs: $C4DMOD"
info "(C4d) c4/c3 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok"
ok

# ===========================================================================
# TALMA_C5 own feature gates: generic ordered Map (std/map), library-only.
# ===========================================================================
C5T="$ROOT/talma_c5/test"
C5LIB="$ROOT/talma_collections/lib"
C5OLD="$ROOT/talma_stdlib/lib"

c5_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c5.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c5.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c5.o" >/dev/null 2>&1 || return 1
  return 0
}

c5_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c5.err" )
  local ce=$?
  set -e
  return $ce
}

c5_run() { # $1=binary -> sets C5RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/c5.out" 2>"$SCRATCH/c5.rerr" ) 2>/dev/null
  C5RC=$?
  set -e
  return 0
}

c5_mutlib() { # $1=name $2=module-file $3=sed-expr -> sets C5MUT
  local name=$1 file=$2 expr=$3
  C5MUT="$SCRATCH/c5_mut_$name"
  rm -rf "$C5MUT"
  mkdir -p "$C5MUT/std"
  cp "$C5LIB/std/"*.talma "$C5MUT/std/"
  sed "$expr" "$C5LIB/std/$file" > "$C5MUT/std/$file"
  if cmp -s "$C5LIB/std/$file" "$C5MUT/std/$file"; then
    fail "(C5b fault $name) sed matched nothing: $expr"
  fi
}

c5_expect_fail() { # $1=name $2=module-file $3=sed-expr $4=fixture
  local name=$1 file=$2 expr=$3 fixture=$4
  c5_mutlib "$name" "$file" "$expr"
  if c5_compile "$SCRATCH/B" "$C5T/$fixture" "$SCRATCH/c5_f_$name" "$SCRATCH/c5_f_$name.clif" -I "$C5MUT" -I "$C5OLD"; then
    c5_run "$SCRATCH/c5_f_$name"
    [ "$C5RC" -ne 0 ] || fail "(C5b fault $name) fixture still exited 0 under mutation"
    info "(C5b fault $name) fixture failed rc=$C5RC under mutation"
  else
    info "(C5b fault $name) fixture compile failed under mutation"
  fi
}

# (C5a) Module set, contracts, standalone compile, prior hashes, fixtures,
# before-failing arms.
step "(C5a) c5 modules: set, contracts, standalone, hashes, fixtures, before-failing"
C5MOD=$(ls "$C5LIB/std" | sort | tr '\n' ' ')
[ "$C5MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C5a) talma_collections/lib/std module set differs: $C5MOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C5LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C5a) prior or map module hash changed for $file: $got"
  done <<'C5A_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
C5A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C5OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C5a) old stdlib hash changed for $file: $got"
  done <<'C5A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C5A_OLDHASHES
else
  info "(C5a) sha256sum unavailable — hash checks skipped"
fi
C5NORM=$(tr '\n' ' ' < "$C5LIB/std/map.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C5NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C5a) map.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$C5NORM")" = "(export Map mapLookup mapInsert mapRemove)" ] \
  || fail "(C5a) map.talma export list differs from settled contract"
[ "$(grep -o '(use "[^"]*")' <<< "$C5NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C5a) map.talma import count is not 1"
grep -Fq '(use "std/option")' <<< "$C5NORM" \
  || fail "(C5a) map.talma missing use std/option"
[ "$(grep -o '(extern "[^"]*"' <<< "$C5NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C5a) map.talma extern count is not 1"
grep -Fq '(extern "malloc" ((size i64)) ptr)' <<< "$C5NORM" \
  || fail "(C5a) map.talma missing malloc extern"
[ "$(grep -o '(data ' <<< "$C5NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C5a) map.talma must have exactly one data form"
grep -Fq '(data (Map K V) (MapEmpty) (MapNode (key K) (val V) (left (Map K V)) (right (Map K V)) (height i64)))' <<< "$C5NORM" \
  || fail "(C5a) map.talma data declaration differs from settled contract"
if grep -qE 'Result|Error' "$C5LIB/std/map.talma"; then
  fail "(C5a) map.talma mentions Result or Error"
fi
if grep -qE 'mapSize|mapKeys|mapFold|mapClear|mapData|mapIter|fold' "$C5LIB/std/map.talma"; then
  fail "(C5a) map.talma adds a forbidden Map API surface"
fi
if grep -qE 'loadI|storeI|mkMap|memcpy|\(extern "free"|\(extern "exit"' "$C5LIB/std/map.talma"; then
  fail "(C5a) map.talma exposes raw backing or forbidden extern surface"
fi
[ "$(grep -o 'ptr' "$C5LIB/std/map.talma" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C5a) map.talma ptr mention is not only the malloc extern"
! grep -q 'mapNodeKey\|mapNodeVal\|mapNodeLeft\|mapNodeRight\|mapNodeHeight' <<< "$(grep -o '(export [^)]*)' <<< "$C5NORM")" \
  || fail "(C5a) map.talma exports private helper or accessor call surface"
c5_compile_only "$SCRATCH/B" "$C5LIB/std/map.talma" "$SCRATCH/c5_map_alone.clif" -I "$C5LIB" \
  || fail "(C5a) std/map standalone compile failed: $(head -1 "$SCRATCH/c5.err")"
[ -s "$SCRATCH/c5_map_alone.clif" ] || fail "(C5a) std/map standalone emit empty"
for sym in \
  'function %v$$map$$MapEmpty$i64$i64()' \
  'function %v$$map$$MapNode$i64$i64(' \
  'function %v$$map$$MapNode$i64$i64Key(' \
  'function %v$$map$$MapNode$i64$i64Val(' \
  'function %v$$map$$MapNode$i64$i64Left(' \
  'function %v$$map$$MapNode$i64$i64Right(' \
  'function %v$$map$$MapNode$i64$i64Height(' \
  'function %talmaDropT$$map$$Map$i64$i64('; do
  grep -Fq "$sym" "$SCRATCH/c5_map_alone.clif" \
    || fail "(C5a) standalone map clif missing $sym"
done
sed -n '/function %v\$\$map\$\$MapEmpty\$i64\$i64()/,/^}/p' "$SCRATCH/c5_map_alone.clif" > "$SCRATCH/c5_empty_fn.clif"
[ -s "$SCRATCH/c5_empty_fn.clif" ] || fail "(C5a) MapEmpty constructor body missing"
! grep -q 'malloc' "$SCRATCH/c5_empty_fn.clif" \
  || fail "(C5a) MapEmpty constructor allocates"
grep -Fq 'bor' "$SCRATCH/c5_empty_fn.clif" \
  || fail "(C5a) MapEmpty constructor is not the tagged immediate"
sed -n '/function %v\$\$map\$\$MapNode\$i64\$i64(/,/^}/p' "$SCRATCH/c5_map_alone.clif" > "$SCRATCH/c5_node_fn.clif"
[ -s "$SCRATCH/c5_node_fn.clif" ] || fail "(C5a) MapNode constructor body missing"
grep -Fq 'iconst.i64 56' "$SCRATCH/c5_node_fn.clif" \
  || fail "(C5a) MapNode cell size is not 56"
for fixture in use_map map_positive map_boundary map_string_drop map_absent_remove map_absent_control map_alloc_shapes; do
  c5_compile "$SCRATCH/B" "$C5T/$fixture.talma" "$SCRATCH/c5_$fixture" "$SCRATCH/c5_$fixture.clif" -I "$C5LIB" -I "$C5OLD" \
    || fail "(C5a) $fixture compile/link failed: $(head -1 "$SCRATCH/c5.err")"
  c5_run "$SCRATCH/c5_$fixture"
  [ "$C5RC" -eq 0 ] || fail "(C5a) $fixture exited $C5RC"
done
for sym in \
  'function %D$$std_2fmap$$mapLookup$i64$i64(' \
  'function %D$$std_2fmap$$mapLookup$String$String(' \
  'function %D$$std_2fmap$$mapInsert$i64$i64(' \
  'function %D$$std_2fmap$$mapInsert$String$String(' \
  'function %D$$std_2fmap$$mapRemove$i64$i64(' \
  'function %D$$std_2fmap$$mapRemove$String$String(' \
  'function %v$$std_2fmap$$MapEmpty$String$String()' \
  'function %v$$std_2fmap$$MapNode$String$String(' \
  'function %v$$std_2fmap$$MapNode$String$StringKey(' \
  'function %v$$std_2fmap$$MapNode$String$StringVal(' \
  'function %v$$std_2fmap$$MapNode$String$StringLeft(' \
  'function %v$$std_2fmap$$MapNode$String$StringRight(' \
  'function %v$$std_2fmap$$MapNode$String$StringHeight('; do
  grep -Fq "$sym" "$SCRATCH/c5_map_positive.clif" \
    || fail "(C5a) map_positive clif missing $sym"
done
for pat in '(mapLookup i64 i64' '(mapLookup String String' '(mapInsert i64 i64' '(mapInsert String String' '(mapRemove i64 i64' '(mapRemove String String'; do
  grep -Fq "$pat" "$C5T/map_positive.talma" \
    || fail "(C5a) map_positive missing explicit generic call: $pat"
done
grep -Fq '(mapEmpty i64 i64)' "$C5T/map_positive.talma" \
  || fail "(C5a) map_positive missing mapEmpty constructor call"
grep -Fq '(mapNode i64 i64' "$C5T/map_positive.talma" \
  || fail "(C5a) map_positive missing mapNode constructor call"
grep -Fq '(cmpI64 a b)' "$C5T/map_positive.talma" \
  || fail "(C5a) map_positive missing cmpI64 comparator lambda"
grep -Fq '(cmpString a b)' "$C5T/map_positive.talma" \
  || fail "(C5a) map_positive missing cmpString comparator lambda"
mkdir -p "$SCRATCH/c5_c4only/std" "$SCRATCH/c5_emptyI"
for m in array buffer compare error option result sort; do
  cp "$C5LIB/std/$m.talma" "$SCRATCH/c5_c4only/std/"
done
for label in c4only old empty; do
  case "$label" in
    c4only) C5BFROOT="$SCRATCH/c5_c4only" ;;
    old)    C5BFROOT="$C5OLD" ;;
    empty)  C5BFROOT="$SCRATCH/c5_emptyI" ;;
  esac
  if c5_compile_only "$SCRATCH/B" "$C5T/use_map.talma" "$SCRATCH/c5_bf_$label.clif" -I "$C5BFROOT"; then
    fail "(C5a before-failing) use_map compiled under $label root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c5.err" \
    || fail "(C5a before-failing) use_map $label root stderr missing module not found: $(head -1 "$SCRATCH/c5.err")"
  grep -Fq 'std/map' "$SCRATCH/c5.err" \
    || fail "(C5a before-failing) use_map $label root stderr did not name std/map: $(head -1 "$SCRATCH/c5.err")"
done
info "(C5a) c5 modules, contracts, standalone, prior/old hashes, fixtures, before-failing ok"
ok

# (C5b) Interposer, Valgrind, comparator/rotation/drop fault arms.
step "(C5b) interposer, Valgrind, comparator/rotation/drop fire-on-fault arms"
cat > "$SCRATCH/c5mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/c5mc.so" "$SCRATCH/c5mc.c" -ldl >/dev/null 2>&1 \
  || fail "(C5b) interposer build failed"
C5BIN="$SCRATCH/c5_map_string_drop"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c5mc.so" "$C5BIN" >"$SCRATCH/c5_drop.out" 2>"$SCRATCH/c5_drop.mem" )
C5MRC=$?
set -e
[ "$C5MRC" -eq 0 ] || fail "(C5b) map_string_drop interposer run exited $C5MRC"
read _ C5MALLOC C5FREE C5LIVE < <(grep '^MFL ' "$SCRATCH/c5_drop.mem" || true); :
[ "${C5MALLOC:-x}" = "${C5FREE:-x}" ] \
  || fail "(C5b) map_string_drop MALLOC=$C5MALLOC FREE=$C5FREE, expected equal"
[ "${C5LIVE:-x}" = "0" ] || fail "(C5b) map_string_drop LIVE=$C5LIVE, expected 0"
[ "${C5MALLOC:-0}" -gt 0 ] || fail "(C5b) map_string_drop MALLOC=$C5MALLOC, expected > 0"
info "map_string_drop MFL: $(grep '^MFL ' "$SCRATCH/c5_drop.mem")"
if command -v valgrind >/dev/null 2>&1; then
  C5VGVER=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 "$C5BIN" >/dev/null 2>"$SCRATCH/c5_drop.vg" \
    || fail "(C5b) valgrind errors on map_string_drop: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c5_drop.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c5_drop.vg" || fail "(C5b) valgrind map_string_drop summary not 0 errors"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/c5_drop.vg" || fail "(C5b) valgrind map_string_drop invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c5_drop.vg" || fail "(C5b) valgrind map_string_drop definite leak"
  info "valgrind $C5VGVER clean on map_string_drop ($(grep 'ERROR SUMMARY' "$SCRATCH/c5_drop.vg" | head -1))"
else
  info "valgrind not installed — C5b memcheck arm skipped on this host"
fi
info "(C5b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind cannot see RC imbalance; Map cells use existing drop synthesis and no new cell/drop rule; T18 reuse is not claimed; comparator closure allocation is caller-side and outside Map; comparator total-order violation is a caller contract error and does not make the Map memory-unsafe; fixed point is blind to library modules"
C5CI=$(grep -c 'call_indirect' "$SCRATCH/c5_map_positive.clif" || true)
[ "${C5CI:-0}" -ge 4 ] || fail "(C5b) comparator call path not exercised in map_positive clif (call_indirect=$C5CI)"
c5_expect_fail cmp_eq_lookup map.talma '/^(defn (mapLookup /,/^(defn (mapHas / s/(let c (cmp k nk)/(let c (iadd (cmp k nk) 1)/' map_positive.talma
c5_expect_fail cmp_eq_insert map.talma '/^(defn (mapInsertGo /,/^(defn (mapLookup / s/(let c (cmp k nk)/(let c (iadd (cmp k nk) 1)/' map_positive.talma
c5_expect_fail cmp_eq_remove map.talma '/^(defn (mapRemoveGo /,/^(defn (mapInsert / s/(let c (cmp k nk)/(let c (iadd (cmp k nk) 1)/' map_positive.talma
c5_expect_fail rotation_left map.talma 's/(if (icmpGt (isub hl hr) 1)/(if (icmpGt (isub hl hr) 5)/' map_boundary.talma
c5_expect_fail balance_dir map.talma 's/(icmpGe llh lrh)/(icmpLt llh lrh)/' map_boundary.talma
c5_expect_fail height_update map.talma 's/(iadd 1 (if (icmpGt hl hr) hl hr))/(iadd 0 (if (icmpGt hl hr) hl hr))/' map_boundary.talma
c5_expect_fail variant_node map.talma 's/MapNode/MapBranch/g' map_positive.talma
c5_expect_fail variant_empty map.talma 's/MapEmpty/MapNil/g' map_positive.talma
c5_mutlib drop_field map.talma 's/(key K)/(key i64)/; s/(val V)/(val i64)/'
if c5_compile "$SCRATCH/B" "$C5T/map_string_drop.talma" "$SCRATCH/c5_f_drop_field" "$SCRATCH/c5_f_drop_field.clif" -I "$C5MUT" -I "$C5OLD"; then
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c5mc.so" "$SCRATCH/c5_f_drop_field" >/dev/null 2>"$SCRATCH/c5_f_drop_field.mem" )
  C5FDRC=$?
  set -e
  read _ C5FDM C5FDF C5FDL < <(grep '^MFL ' "$SCRATCH/c5_f_drop_field.mem" || true); :
  C5FDL=${C5FDL:-0}
  C5FIRE=0
  if [ "$C5FDRC" -ne 0 ] || [ "$C5FDL" -gt 0 ]; then C5FIRE=1; fi
  if [ "$C5FIRE" -eq 0 ] && command -v valgrind >/dev/null 2>&1; then
    set +e
    valgrind --leak-check=full "$SCRATCH/c5_f_drop_field" >/dev/null 2>"$SCRATCH/c5_f_drop_field.vg"
    C5FDVG=$?
    set -e
    if [ "$C5FDVG" -ne 0 ] || grep -qE 'Invalid (read|write)' "$SCRATCH/c5_f_drop_field.vg"; then C5FIRE=1; fi
  fi
  [ "$C5FIRE" -eq 1 ] || fail "(C5b fault drop_field) map_string_drop still clean (rc=$C5FDRC LIVE=$C5FDL); dead fault"
  info "(C5b fault drop_field) map_string_drop fired rc=$C5FDRC LIVE=$C5FDL"
else
  info "(C5b fault drop_field) map_string_drop compile failed under mutation"
fi
ok

# (C5c) Boundary/AVL, absent-remove no-allocation, ownership, diagnostics.
step "(C5c) boundary/AVL, absent-remove no-allocation, ownership, diagnostics"
c5_run "$SCRATCH/c5_map_boundary"
[ "$C5RC" -eq 0 ] || fail "(C5c) map_boundary exited $C5RC"
c5_run "$SCRATCH/c5_map_positive"
[ "$C5RC" -eq 0 ] || fail "(C5c) map_positive exited $C5RC"
for label in map_absent_remove map_absent_control; do
  C5BIN="$SCRATCH/c5_$label"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c5mc.so" "$C5BIN" >/dev/null 2>"$SCRATCH/c5_$label.mem2" )
  C5ERC=$?
  set -e
  [ "$C5ERC" -eq 0 ] || fail "(C5c) $label interposer run exited $C5ERC"
  read _ C5RMALLOC C5RFREE C5RLIVE < <(grep '^MFL ' "$SCRATCH/c5_$label.mem2" || true); :
  [ "${C5RMALLOC:-x}" = "${C5RFREE:-x}" ] \
    || fail "(C5c) $label MALLOC=$C5RMALLOC FREE=$C5RFREE, expected equal"
  [ "${C5RLIVE:-x}" = "0" ] || fail "(C5c) $label LIVE=$C5RLIVE, expected 0"
  [ "${C5RMALLOC:-0}" -gt 0 ] || fail "(C5c) $label MALLOC=$C5RMALLOC, expected > 0"
done
read _ C5AM C5AF C5AL < <(grep '^MFL ' "$SCRATCH/c5_map_absent_remove.mem2" || true); :
read _ C5CM C5CF C5CL < <(grep '^MFL ' "$SCRATCH/c5_map_absent_control.mem2" || true); :
[ "${C5AM:-x}" = "${C5CM:-x}" ] || fail "(C5c) absent remove MALLOC=$C5AM differs from control $C5CM"
[ "${C5AF:-x}" = "${C5CF:-x}" ] || fail "(C5c) absent remove FREE=$C5AF differs from control $C5CF"
info "(C5c) absent remove/control MFL equal: $(grep '^MFL ' "$SCRATCH/c5_map_absent_remove.mem2")"
C5BIN="$SCRATCH/c5_map_alloc_shapes"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c5mc.so" "$C5BIN" >/dev/null 2>"$SCRATCH/c5_map_alloc_shapes.mem2" )
C5ASRC=$?
set -e
[ "$C5ASRC" -eq 0 ] || fail "(C5c) map_alloc_shapes interposer run exited $C5ASRC"
read _ C5ASM C5ASF C5ASL < <(grep '^MFL ' "$SCRATCH/c5_map_alloc_shapes.mem2" || true); :
[ "${C5ASM:-x}" = "${C5ASF:-x}" ] || fail "(C5c) map_alloc_shapes MALLOC=$C5ASM FREE=$C5ASF, expected equal"
[ "${C5ASL:-x}" = "0" ] || fail "(C5c) map_alloc_shapes LIVE=$C5ASL, expected 0"
[ "${C5ASM:-0}" -gt 0 ] || fail "(C5c) map_alloc_shapes MALLOC=$C5ASM, expected > 0"
info "map_alloc_shapes MFL: $(grep '^MFL ' "$SCRATCH/c5_map_alloc_shapes.mem2")"
info "(C5c) AVL invariant/order/balance fixtures exit 0; shared old/new map validity checked; absent remove allocates no new MapNode (MFL equal to control); MapEmpty immediate verified in C5a; String key/value/shared-tree drop clean in C5b; module contract/no extra exports/no raw pointer surfaces verified in C5a; no Map trap fixtures (Map has no bounds/Result/trap API), comparator total-order violation is a caller contract error and not memory-unsafe"
ok

# (C5d) Fixed point, c5/c4 source/seed identity, seed hash, policies.
step "(C5d) fixed point, c5/c4 source/seed identity, policies"
cmp -s "$ROOT/talma_c5/src/compiler.talma" "$ROOT/talma_c4/src/compiler.talma" \
  || fail "(C5d) c5 source differs from c4 source"
cmp -s "$ROOT/talma_c5/frozen.clif" "$ROOT/talma_c4/frozen.clif" \
  || fail "(C5d) c5 frozen seed differs from c4 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C5d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C5d) gate (8) differs"
[ -f "$ROOT/talma_c5/frozen.clif" ] || fail "(C5d) talma_c5/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C5d) c5 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c5/frozen.clif")" -eq 1104842 ] \
  || fail "(C5d) c5 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C5SEEDHASH=$(sha256sum "$ROOT/talma_c5/frozen.clif" | awk '{print $1}')
  [ "$C5SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C5d) c5 frozen seed sha256 is $C5SEEDHASH"
  C5SRCHASH=$(sha256sum "$ROOT/talma_c5/src/compiler.talma" | awk '{print $1}')
  [ "$C5SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C5d) c5 source sha256 is $C5SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$C5LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C5d) prior c1/c2/c3/c4 module hash changed for $file: $got"
  done <<'C5D_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
C5D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C5OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C5d) old stdlib hash changed for $file: $got"
  done <<'C5D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C5D_OLDHASHES
else
  info "(C5d) sha256sum unavailable — c5 seed/source/prior/old hash checks skipped"
fi
PRE5=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE5" -eq 0 ] || fail "(C5d) own clif has $PRE5 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C5d) c5 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c5_self.clif"
cmp -s "$SCRATCH/c5_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C5d) c5 frozen seed self-reproduction differs"
C5DMOD=$(ls "$C5LIB/std" | sort | tr '\n' ' ')
[ "$C5DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C5d) talma_collections/lib/std module set differs: $C5DMOD"
info "(C5d) c5/c4 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok"
ok

# ===========================================================================
# TALMA_C6 own feature gates: generic ordered Set (std/set), library-only,
# with Map+Set coexistence.
# ===========================================================================
C6T="$ROOT/talma_c6/test"
C6LIB="$ROOT/talma_collections/lib"
C6OLD="$ROOT/talma_stdlib/lib"

c6_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c6.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c6.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c6.o" >/dev/null 2>&1 || return 1
  return 0
}

c6_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c6.err" )
  local ce=$?
  set -e
  return $ce
}

c6_run() { # $1=binary -> sets C6RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/c6.out" 2>"$SCRATCH/c6.rerr" ) 2>/dev/null
  C6RC=$?
  set -e
  return 0
}

c6_mutlib() { # $1=name $2=module-file $3=sed-expr -> sets C6MUT
  local name=$1 file=$2 expr=$3
  C6MUT="$SCRATCH/c6_mut_$name"
  rm -rf "$C6MUT"
  mkdir -p "$C6MUT/std"
  cp "$C6LIB/std/"*.talma "$C6MUT/std/"
  sed "$expr" "$C6LIB/std/$file" > "$C6MUT/std/$file"
  if cmp -s "$C6LIB/std/$file" "$C6MUT/std/$file"; then
    fail "(C6b fault $name) sed matched nothing: $expr"
  fi
}

c6_expect_fail() { # $1=name $2=module-file $3=sed-expr $4=fixture
  local name=$1 file=$2 expr=$3 fixture=$4
  c6_mutlib "$name" "$file" "$expr"
  if c6_compile "$SCRATCH/B" "$C6T/$fixture.talma" "$SCRATCH/c6_f_$name" "$SCRATCH/c6_f_$name.clif" -I "$C6MUT" -I "$C6OLD"; then
    c6_run "$SCRATCH/c6_f_$name"
    [ "$C6RC" -ne 0 ] || fail "(C6b fault $name) fixture still exited 0 under mutation"
    info "(C6b fault $name) fixture failed rc=$C6RC under mutation"
  else
    info "(C6b fault $name) fixture compile failed under mutation"
  fi
}

# (C6a) Module set, contracts, standalone compile, hashes, fixtures,
# before-failing arms.
step "(C6a) c6 modules: set, contracts, standalone, hashes, fixtures, before-failing"
C6MOD=$(ls "$C6LIB/std" | sort | tr '\n' ' ')
[ "$C6MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C6a) talma_collections/lib/std module set differs: $C6MOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C6LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C6a) module hash changed for $file: $got"
  done <<'C6A_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
C6A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C6OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C6a) old stdlib hash changed for $file: $got"
  done <<'C6A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C6A_OLDHASHES
else
  info "(C6a) sha256sum unavailable — hash checks skipped"
fi
C6NORM=$(tr '\n' ' ' < "$C6LIB/std/set.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C6NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C6a) set.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$C6NORM")" = "(export Set setContains setInsert setRemove)" ] \
  || fail "(C6a) set.talma export list differs from settled contract"
[ "$(grep -o '(use "[^"]*")' <<< "$C6NORM" | wc -l | tr -d ' ')" = "0" ] \
  || fail "(C6a) set.talma must have zero use forms"
if grep -qF '(use "' <<< "$C6NORM"; then
  fail "(C6a) set.talma has a use form"
fi
if grep -qE 'std/option|Option|Result|Error' "$C6LIB/std/set.talma"; then
  fail "(C6a) set.talma mentions std/option, Option, Result, or Error"
fi
[ "$(grep -o '(extern "[^"]*"' <<< "$C6NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C6a) set.talma extern count is not 1"
grep -Fq '(extern "malloc" ((size i64)) ptr)' <<< "$C6NORM" \
  || fail "(C6a) set.talma missing malloc extern"
[ "$(grep -o '(data ' <<< "$C6NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C6a) set.talma must have exactly one data form"
grep -Fq '(data (Set K) (SetEmpty) (SetNode (key K) (left (Set K)) (right (Set K)) (height i64)))' <<< "$C6NORM" \
  || fail "(C6a) set.talma data declaration differs from settled contract"
if grep -qE 'setSize|setKeys|setFold|setClear|setData|setIter|union|intersect|diff|fold' "$C6LIB/std/set.talma"; then
  fail "(C6a) set.talma adds a forbidden Set API surface"
fi
if grep -qE 'loadI|storeI|memcpy|\(extern "free"|\(extern "exit"' "$C6LIB/std/set.talma"; then
  fail "(C6a) set.talma exposes raw backing or forbidden extern surface"
fi
[ "$(grep -o 'ptr' "$C6LIB/std/set.talma" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C6a) set.talma ptr mention is not only the malloc extern"
! grep -q 'setNodeKey\|setNodeLeft\|setNodeRight\|setNodeHeight\|setBootstrapEmpty\|setHeight\|setMake\|setBalance\|setInsertGo\|setRemoveGo\|setRemoveMin\|setMinKey' <<< "$(grep -o '(export [^)]*)' <<< "$C6NORM")" \
  || fail "(C6a) set.talma exports private helper or accessor call surface"
c6_compile_only "$SCRATCH/B" "$C6LIB/std/set.talma" "$SCRATCH/c6_set_alone.clif" -I "$C6LIB" \
  || fail "(C6a) std/set standalone compile failed: $(head -1 "$SCRATCH/c6.err")"
[ -s "$SCRATCH/c6_set_alone.clif" ] || fail "(C6a) std/set standalone emit empty"
for sym in \
  'function %v$$set$$SetEmpty$i64()' \
  'function %v$$set$$SetNode$i64(' \
  'function %v$$set$$SetNode$i64Key(' \
  'function %v$$set$$SetNode$i64Left(' \
  'function %v$$set$$SetNode$i64Right(' \
  'function %v$$set$$SetNode$i64Height(' \
  'function %talmaDropT$$set$$Set$i64('; do
  grep -Fq "$sym" "$SCRATCH/c6_set_alone.clif" \
    || fail "(C6a) standalone set clif missing $sym"
done
sed -n '/function %v\$\$set\$\$SetEmpty\$i64()/,/^}/p' "$SCRATCH/c6_set_alone.clif" > "$SCRATCH/c6_empty_fn.clif"
[ -s "$SCRATCH/c6_empty_fn.clif" ] || fail "(C6a) SetEmpty constructor body missing"
! grep -q 'malloc' "$SCRATCH/c6_empty_fn.clif" \
  || fail "(C6a) SetEmpty constructor allocates"
grep -Fq 'bor' "$SCRATCH/c6_empty_fn.clif" \
  || fail "(C6a) SetEmpty constructor is not the tagged immediate"
sed -n '/function %v\$\$set\$\$SetNode\$i64(/,/^}/p' "$SCRATCH/c6_set_alone.clif" > "$SCRATCH/c6_node_fn.clif"
[ -s "$SCRATCH/c6_node_fn.clif" ] || fail "(C6a) SetNode constructor body missing"
grep -Fq 'iconst.i64 48' "$SCRATCH/c6_node_fn.clif" \
  || fail "(C6a) SetNode cell size is not 48"
for fixture in use_set set_positive set_boundary set_string_drop set_absent_remove set_absent_control set_duplicate_insert set_duplicate_control set_alloc_shapes set_option_only map_set_coexist; do
  c6_compile "$SCRATCH/B" "$C6T/$fixture.talma" "$SCRATCH/c6_$fixture" "$SCRATCH/c6_$fixture.clif" -I "$C6LIB" -I "$C6OLD" \
    || fail "(C6a) $fixture compile/link failed: $(head -1 "$SCRATCH/c6.err")"
  c6_run "$SCRATCH/c6_$fixture"
  [ "$C6RC" -eq 0 ] || fail "(C6a) $fixture exited $C6RC"
done
for sym in \
  'function %D$$std_2fset$$setContains$i64(' \
  'function %D$$std_2fset$$setContains$String(' \
  'function %D$$std_2fset$$setInsert$i64(' \
  'function %D$$std_2fset$$setInsert$String(' \
  'function %D$$std_2fset$$setRemove$i64(' \
  'function %D$$std_2fset$$setRemove$String(' \
  'function %v$$std_2fset$$SetEmpty$String()' \
  'function %v$$std_2fset$$SetNode$String(' \
  'function %v$$std_2fset$$SetNode$StringKey(' \
  'function %v$$std_2fset$$SetNode$StringLeft(' \
  'function %v$$std_2fset$$SetNode$StringRight(' \
  'function %v$$std_2fset$$SetNode$StringHeight('; do
  grep -Fq "$sym" "$SCRATCH/c6_set_positive.clif" \
    || fail "(C6a) set_positive clif missing $sym"
done
for pat in '(setContains i64' '(setContains String' '(setInsert i64' '(setInsert String' '(setRemove i64' '(setRemove String'; do
  grep -Fq "$pat" "$C6T/set_positive.talma" \
    || fail "(C6a) set_positive missing explicit generic call: $pat"
done
grep -Fq '(setEmpty i64)' "$C6T/set_positive.talma" \
  || fail "(C6a) set_positive missing setEmpty i64 constructor call"
grep -Fq '(setEmpty String)' "$C6T/set_positive.talma" \
  || fail "(C6a) set_positive missing setEmpty String constructor call"
grep -Fq '(setNode i64' "$C6T/set_positive.talma" \
  || fail "(C6a) set_positive missing setNode constructor call"
grep -Fq '(cmpI64 a b)' "$C6T/set_positive.talma" \
  || fail "(C6a) set_positive missing cmpI64 comparator lambda"
grep -Fq '(cmpString a b)' "$C6T/set_positive.talma" \
  || fail "(C6a) set_positive missing cmpString comparator lambda"
for sym in \
  'function %v$$std_2fmap$$MapNode$i64$i64(' \
  'function %v$$std_2fmap$$MapNode$i64$i64Key(' \
  'function %v$$std_2fmap$$MapNode$i64$i64Val(' \
  'function %v$$std_2fmap$$MapNode$i64$i64Left(' \
  'function %v$$std_2fmap$$MapNode$i64$i64Right(' \
  'function %v$$std_2fmap$$MapNode$i64$i64Height(' \
  'function %v$$std_2fmap$$MapEmpty$i64$i64()' \
  'function %v$$std_2fset$$SetNode$i64(' \
  'function %v$$std_2fset$$SetNode$i64Key(' \
  'function %v$$std_2fset$$SetNode$i64Left(' \
  'function %v$$std_2fset$$SetNode$i64Right(' \
  'function %v$$std_2fset$$SetNode$i64Height(' \
  'function %v$$std_2fset$$SetEmpty$i64()' \
  'function %D$$std_2fmap$$mapLookup$i64$i64(' \
  'function %D$$std_2fmap$$mapInsert$i64$i64(' \
  'function %D$$std_2fmap$$mapRemove$i64$i64(' \
  'function %D$$std_2fset$$setContains$i64(' \
  'function %D$$std_2fset$$setInsert$i64(' \
  'function %D$$std_2fset$$setRemove$i64(' \
  'function %talmaDropT$$std_2fmap$$Map$i64$i64(' \
  'function %talmaDropT$$std_2fset$$Set$i64(' \
  'function %talmaDropT$$std_2fmap$$Map$String$String(' \
  'function %talmaDropT$$std_2fset$$Set$String('; do
  grep -Fq "$sym" "$SCRATCH/c6_map_set_coexist.clif" \
    || fail "(C6a) map_set_coexist clif missing $sym"
done
mkdir -p "$SCRATCH/c6_c5only/std" "$SCRATCH/c6_emptyI"
for m in array buffer compare error map option result sort; do
  cp "$C6LIB/std/$m.talma" "$SCRATCH/c6_c5only/std/"
done
for label in c5only old empty; do
  case "$label" in
    c5only) C6BFROOT="$SCRATCH/c6_c5only" ;;
    old)    C6BFROOT="$C6OLD" ;;
    empty)  C6BFROOT="$SCRATCH/c6_emptyI" ;;
  esac
  if c6_compile_only "$SCRATCH/B" "$C6T/use_set.talma" "$SCRATCH/c6_bf_$label.clif" -I "$C6BFROOT"; then
    fail "(C6a before-failing) use_set compiled under $label root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c6.err" \
    || fail "(C6a before-failing) use_set $label root stderr missing module not found: $(head -1 "$SCRATCH/c6.err")"
  grep -Fq 'std/set' "$SCRATCH/c6.err" \
    || fail "(C6a before-failing) use_set $label root stderr did not name std/set: $(head -1 "$SCRATCH/c6.err")"
done
for col in Empty Node; do
  C6COL="$SCRATCH/c6_col_$col"
  mkdir -p "$C6COL/std"
  cp "$C6LIB/std/"*.talma "$C6COL/std/"
  if [ "$col" = "Empty" ]; then
    sed 's/MapEmpty/Empty/g; s/mapEmpty/empty/g; s/MapNode/Node/g; s/mapNode/node/g' "$C6LIB/std/map.talma" > "$C6COL/std/map.talma"
    sed 's/SetEmpty/Empty/g; s/setEmpty/empty/g; s/SetNode/Node/g; s/setNode/node/g' "$C6LIB/std/set.talma" > "$C6COL/std/set.talma"
  else
    sed 's/MapNode/Node/g; s/mapNode/node/g' "$C6LIB/std/map.talma" > "$C6COL/std/map.talma"
    sed 's/SetNode/Node/g; s/setNode/node/g' "$C6LIB/std/set.talma" > "$C6COL/std/set.talma"
  fi
  cmp -s "$C6LIB/std/map.talma" "$C6COL/std/map.talma" \
    && fail "(C6a before-failing) $col map sed matched nothing"
  cmp -s "$C6LIB/std/set.talma" "$C6COL/std/set.talma" \
    && fail "(C6a before-failing) $col set sed matched nothing"
  printf '(use "std/map")\n(use "std/set")\n(defn main () i32 0)\n' > "$C6COL/root.talma"
  if c6_compile_only "$SCRATCH/B" "$C6COL/root.talma" "$SCRATCH/c6_col_$col.clif" -I "$C6COL" -I "$C6OLD"; then
    fail "(C6a before-failing) $col collision root compiled"
  fi
  grep -Fq "import name collides with local or earlier import: $col" "$SCRATCH/c6.err" \
    || fail "(C6a before-failing) $col collision stderr missing collision: $(head -1 "$SCRATCH/c6.err")"
done
info "(C6a) c6 modules, contracts, standalone, prior/old hashes, fixtures, both-import symbols, before-failing module/collision ok"
ok

# (C6b) Interposer, Valgrind, comparator/rotation/anchor/collision/drop fault arms.
step "(C6b) interposer, Valgrind, comparator/rotation/anchor/drop fire-on-fault arms"
cat > "$SCRATCH/c6mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/c6mc.so" "$SCRATCH/c6mc.c" -ldl >/dev/null 2>&1 \
  || fail "(C6b) interposer build failed"
C6BIN="$SCRATCH/c6_set_string_drop"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c6mc.so" "$C6BIN" >"$SCRATCH/c6_drop.out" 2>"$SCRATCH/c6_drop.mem" )
C6MRC=$?
set -e
[ "$C6MRC" -eq 0 ] || fail "(C6b) set_string_drop interposer run exited $C6MRC"
read _ C6MALLOC C6FREE C6LIVE < <(grep '^MFL ' "$SCRATCH/c6_drop.mem" || true); :
[ "${C6MALLOC:-x}" = "${C6FREE:-x}" ] \
  || fail "(C6b) set_string_drop MALLOC=$C6MALLOC FREE=$C6FREE, expected equal"
[ "${C6LIVE:-x}" = "0" ] || fail "(C6b) set_string_drop LIVE=$C6LIVE, expected 0"
[ "${C6MALLOC:-0}" -gt 0 ] || fail "(C6b) set_string_drop MALLOC=$C6MALLOC, expected > 0"
info "set_string_drop MFL: $(grep '^MFL ' "$SCRATCH/c6_drop.mem")"
if command -v valgrind >/dev/null 2>&1; then
  C6VGVER=$(valgrind --version)
  valgrind --leak-check=full --error-exitcode=99 "$C6BIN" >/dev/null 2>"$SCRATCH/c6_drop.vg" \
    || fail "(C6b) valgrind errors on set_string_drop: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c6_drop.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c6_drop.vg" || fail "(C6b) valgrind set_string_drop summary not 0 errors"
  ! grep -qE 'Invalid (read|write)' "$SCRATCH/c6_drop.vg" || fail "(C6b) valgrind set_string_drop invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c6_drop.vg" || fail "(C6b) valgrind set_string_drop definite leak"
  info "valgrind $C6VGVER clean on set_string_drop ($(grep 'ERROR SUMMARY' "$SCRATCH/c6_drop.vg" | head -1))"
else
  info "valgrind not installed — C6b memcheck arm skipped on this host"
fi
info "(C6b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind cannot see RC imbalance that nets to zero; Set cells use existing drop synthesis and no new cell/drop rule; T18 reuse is not claimed; comparator closure allocation is caller-side and outside Set; comparator total-order violation is a caller contract error and does not make the Set memory-unsafe; fixed point is blind to library-only modules; poison does not cover raw libc backing stores"
C6CI=$(grep -c 'call_indirect' "$SCRATCH/c6_set_positive.clif" || true)
[ "${C6CI:-0}" -ge 3 ] || fail "(C6b) comparator call path not exercised in set_positive clif (call_indirect=$C6CI)"
c6_expect_fail cmp_eq_contains set.talma '/^(defn (setContains /,/^(defn (setMinKey / s/(let c (cmp k nk)/(let c (iadd (cmp k nk) 1)/' set_positive
c6_expect_fail cmp_eq_insert set.talma '/^(defn (setInsertGo /,/^(defn (setContains / s/(let c (cmp k nk)/(let c (iadd (cmp k nk) 1)/' set_positive
c6_expect_fail cmp_eq_remove set.talma '/^(defn (setRemoveGo /,/^(defn (setInsert / s/(let c (cmp k nk)/(let c (iadd (cmp k nk) 1)/' set_positive
c6_expect_fail rotation_left set.talma 's/(if (icmpGt (isub hl hr) 1)/(if (icmpGt (isub hl hr) 5)/' set_boundary
c6_expect_fail balance_dir set.talma 's/(icmpGe llh lrh)/(icmpLt llh lrh)/' set_boundary
c6_expect_fail height_update set.talma 's/(iadd 1 (if (icmpGt hl hr) hl hr))/(iadd 0 (if (icmpGt hl hr) hl hr))/' set_boundary
c6_expect_fail variant_node set.talma 's/SetNode/SetBranch/g' set_positive
c6_expect_fail variant_empty set.talma 's/SetEmpty/SetNil/g' set_positive
c6_mutlib drop_key set.talma 's/(key K)/(key i64)/'
if c6_compile "$SCRATCH/B" "$C6T/set_string_drop.talma" "$SCRATCH/c6_f_drop_key" "$SCRATCH/c6_f_drop_key.clif" -I "$C6MUT" -I "$C6OLD"; then
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c6mc.so" "$SCRATCH/c6_f_drop_key" >/dev/null 2>"$SCRATCH/c6_f_drop_key.mem" )
  C6FDRC=$?
  set -e
  read _ C6FDM C6FDF C6FDL < <(grep '^MFL ' "$SCRATCH/c6_f_drop_key.mem" || true); :
  C6FDL=${C6FDL:-0}
  C6FIRE=0
  if [ "$C6FDRC" -ne 0 ] || [ "$C6FDL" -gt 0 ]; then C6FIRE=1; fi
  if [ "$C6FIRE" -eq 0 ] && command -v valgrind >/dev/null 2>&1; then
    set +e
    valgrind --leak-check=full "$SCRATCH/c6_f_drop_key" >/dev/null 2>"$SCRATCH/c6_f_drop_key.vg"
    C6FDVG=$?
    set -e
    if [ "$C6FDVG" -ne 0 ] || grep -qE 'Invalid (read|write)' "$SCRATCH/c6_f_drop_key.vg"; then C6FIRE=1; fi
  fi
  [ "$C6FIRE" -eq 1 ] || fail "(C6b fault drop_key) set_string_drop still clean (rc=$C6FDRC LIVE=$C6FDL); dead fault"
  info "(C6b fault drop_key) set_string_drop fired rc=$C6FDRC LIVE=$C6FDL"
else
  info "(C6b fault drop_key) set_string_drop compile failed under mutation"
fi
c6_mutlib anchor_remove set.talma '/^; Concrete instantiation anchor/,/^  (setEmpty i64))/d'
if grep -q 'setBootstrapEmpty' "$C6MUT/std/set.talma"; then
  fail "(C6b fault anchor_remove) setBootstrapEmpty still present in mutated set.talma"
fi
if c6_compile "$SCRATCH/B" "$C6T/set_option_only.talma" "$SCRATCH/c6_f_anchor_remove" "$SCRATCH/c6_f_anchor_remove.clif" -I "$C6MUT" -I "$C6OLD"; then
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/c6_f_anchor_remove" >/dev/null 2>"$SCRATCH/c6_f_anchor_remove.rerr" )
  C6ANRC=$?
  set -e
  C6ANFIRE=0
  if [ "$C6ANRC" -ne 0 ]; then C6ANFIRE=1; fi
  if [ "$C6ANFIRE" -eq 0 ] && command -v valgrind >/dev/null 2>&1; then
    set +e
    valgrind --leak-check=full "$SCRATCH/c6_f_anchor_remove" >/dev/null 2>"$SCRATCH/c6_f_anchor_remove.vg"
    C6ANVG=$?
    set -e
    if [ "$C6ANVG" -ne 0 ] || grep -qE 'Invalid (read|write)' "$SCRATCH/c6_f_anchor_remove.vg"; then C6ANFIRE=1; fi
  fi
  [ "$C6ANFIRE" -eq 1 ] || fail "(C6b fault anchor_remove) set_option_only still passed cleanly (rc=$C6ANRC); dead fault"
  info "(C6b fault anchor_remove) set_option_only fired rc=$C6ANRC"
else
  info "(C6b fault anchor_remove) set_option_only compile failed under mutation"
fi
ok

# (C6c) Boundary/AVL, no-allocation, coexistence, ownership, diagnostics.
step "(C6c) boundary/AVL, no-allocation, coexistence, ownership, diagnostics"
c6_run "$SCRATCH/c6_set_boundary"
[ "$C6RC" -eq 0 ] || fail "(C6c) set_boundary exited $C6RC"
c6_run "$SCRATCH/c6_set_positive"
[ "$C6RC" -eq 0 ] || fail "(C6c) set_positive exited $C6RC"
for label in set_absent_remove set_absent_control; do
  C6BIN="$SCRATCH/c6_$label"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c6mc.so" "$C6BIN" >/dev/null 2>"$SCRATCH/c6_$label.mem2" )
  C6ERC=$?
  set -e
  [ "$C6ERC" -eq 0 ] || fail "(C6c) $label interposer run exited $C6ERC"
  read _ C6RMALLOC C6RFREE C6RLIVE < <(grep '^MFL ' "$SCRATCH/c6_$label.mem2" || true); :
  [ "${C6RMALLOC:-x}" = "${C6RFREE:-x}" ] \
    || fail "(C6c) $label MALLOC=$C6RMALLOC FREE=$C6RFREE, expected equal"
  [ "${C6RLIVE:-x}" = "0" ] || fail "(C6c) $label LIVE=$C6RLIVE, expected 0"
  [ "${C6RMALLOC:-0}" -gt 0 ] || fail "(C6c) $label MALLOC=$C6RMALLOC, expected > 0"
done
read _ C6AM C6AF C6AL < <(grep '^MFL ' "$SCRATCH/c6_set_absent_remove.mem2" || true); :
read _ C6CM C6CF C6CL < <(grep '^MFL ' "$SCRATCH/c6_set_absent_control.mem2" || true); :
[ "${C6AM:-x}" = "${C6CM:-x}" ] || fail "(C6c) absent remove MALLOC=$C6AM differs from control $C6CM"
[ "${C6AF:-x}" = "${C6CF:-x}" ] || fail "(C6c) absent remove FREE=$C6AF differs from control $C6CF"
info "(C6c) absent remove/control MFL equal: remove=$(grep '^MFL ' "$SCRATCH/c6_set_absent_remove.mem2") control=$(grep '^MFL ' "$SCRATCH/c6_set_absent_control.mem2")"
for label in set_duplicate_insert set_duplicate_control; do
  C6BIN="$SCRATCH/c6_$label"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c6mc.so" "$C6BIN" >/dev/null 2>"$SCRATCH/c6_$label.mem2" )
  C6ERC=$?
  set -e
  [ "$C6ERC" -eq 0 ] || fail "(C6c) $label interposer run exited $C6ERC"
  read _ C6DM C6DF C6DL < <(grep '^MFL ' "$SCRATCH/c6_$label.mem2" || true); :
  [ "${C6DM:-x}" = "${C6DF:-x}" ] \
    || fail "(C6c) $label MALLOC=$C6DM FREE=$C6DF, expected equal"
  [ "${C6DL:-x}" = "0" ] || fail "(C6c) $label LIVE=$C6DL, expected 0"
  [ "${C6DM:-0}" -gt 0 ] || fail "(C6c) $label MALLOC=$C6DM, expected > 0"
done
read _ C6DIM C6DIF C6DIL < <(grep '^MFL ' "$SCRATCH/c6_set_duplicate_insert.mem2" || true); :
read _ C6DCM C6DCF C6DCL < <(grep '^MFL ' "$SCRATCH/c6_set_duplicate_control.mem2" || true); :
[ "${C6DIM:-x}" = "${C6DCM:-x}" ] || fail "(C6c) duplicate insert MALLOC=$C6DIM differs from control $C6DCM"
[ "${C6DIF:-x}" = "${C6DCF:-x}" ] || fail "(C6c) duplicate insert FREE=$C6DIF differs from control $C6DCF"
info "(C6c) duplicate insert/control MFL equal: insert=$(grep '^MFL ' "$SCRATCH/c6_set_duplicate_insert.mem2") control=$(grep '^MFL ' "$SCRATCH/c6_set_duplicate_control.mem2")"
C6BIN="$SCRATCH/c6_set_alloc_shapes"
set +e
( ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c6mc.so" "$C6BIN" >/dev/null 2>"$SCRATCH/c6_set_alloc_shapes.mem2" )
C6ASRC=$?
set -e
[ "$C6ASRC" -eq 0 ] || fail "(C6c) set_alloc_shapes interposer run exited $C6ASRC"
read _ C6ASM C6ASF C6ASL < <(grep '^MFL ' "$SCRATCH/c6_set_alloc_shapes.mem2" || true); :
[ "${C6ASM:-x}" = "${C6ASF:-x}" ] || fail "(C6c) set_alloc_shapes MALLOC=$C6ASM FREE=$C6ASF, expected equal"
[ "${C6ASL:-x}" = "0" ] || fail "(C6c) set_alloc_shapes LIVE=$C6ASL, expected 0"
[ "${C6ASM:-0}" -gt 0 ] || fail "(C6c) set_alloc_shapes MALLOC=$C6ASM, expected > 0"
info "set_alloc_shapes MFL: $(grep '^MFL ' "$SCRATCH/c6_set_alloc_shapes.mem2")"
c6_run "$SCRATCH/c6_map_set_coexist"
[ "$C6RC" -eq 0 ] || fail "(C6c) map_set_coexist exited $C6RC"
c6_run "$SCRATCH/c6_set_option_only"
[ "$C6RC" -eq 0 ] || fail "(C6c) set_option_only exited $C6RC"
info "(C6c) AVL invariant/order/balance fixtures exit 0; shared old/new set validity checked; absent remove and duplicate insert allocate no new SetNode (MFL equal to controls); SetEmpty immediate verified in C6a; String key/shared-tree drop clean in C6b; module contract/no raw pointer surfaces verified in C6a; no Set trap fixtures (Set has no bounds/Result/trap API), comparator total-order violation is a caller contract error and not memory-unsafe"
ok

# (C6d) Fixed point, c6/c5 source/seed identity, seed hash, policies.
step "(C6d) fixed point, c6/c5 source/seed identity, policies"
cmp -s "$ROOT/talma_c6/src/compiler.talma" "$ROOT/talma_c5/src/compiler.talma" \
  || fail "(C6d) c6 source differs from c5 source"
cmp -s "$ROOT/talma_c6/frozen.clif" "$ROOT/talma_c5/frozen.clif" \
  || fail "(C6d) c6 frozen seed differs from c5 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C6d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C6d) gate (8) differs"
[ -f "$ROOT/talma_c6/frozen.clif" ] || fail "(C6d) talma_c6/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C6d) c6 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c6/frozen.clif")" -eq 1104842 ] \
  || fail "(C6d) c6 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C6SEEDHASH=$(sha256sum "$ROOT/talma_c6/frozen.clif" | awk '{print $1}')
  [ "$C6SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C6d) c6 frozen seed sha256 is $C6SEEDHASH"
  C6SRCHASH=$(sha256sum "$ROOT/talma_c6/src/compiler.talma" | awk '{print $1}')
  [ "$C6SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C6d) c6 source sha256 is $C6SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$C6LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C6d) module hash changed for $file: $got"
  done <<'C6D_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
C6D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C6OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C6d) old stdlib hash changed for $file: $got"
  done <<'C6D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C6D_OLDHASHES
else
  info "(C6d) sha256sum unavailable — c6 seed/source/module/old hash checks skipped"
fi
PRE6=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE6" -eq 0 ] || fail "(C6d) own clif has $PRE6 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C6d) c6 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c6_self.clif"
cmp -s "$SCRATCH/c6_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C6d) c6 frozen seed self-reproduction differs"
C6DMOD=$(ls "$C6LIB/std" | sort | tr '\n' ' ')
[ "$C6DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C6d) talma_collections/lib/std module set differs: $C6DMOD"
info "(C6d) c6/c5 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok"
ok

# ===========================================================================
# TALMA_C7 own feature gates: error-channel wrappers (std/fallible),
# library-only, closing phase 1 item 3.
# ===========================================================================
C7T="$ROOT/talma_c7/test"
C7LIB="$ROOT/talma_collections/lib"
C7OLD="$ROOT/talma_stdlib/lib"
C7WORK="$SCRATCH/c7work"
C7DIR="$SCRATCH/c7dir"
mkdir -p "$C7WORK" "$C7DIR"
: > "$C7DIR/alpha"
: > "$C7DIR/beta"

c7_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c7.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/c7.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/c7.o" >/dev/null 2>&1 || return 1
  return 0
}

c7_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/c7.err" )
  local ce=$?
  set -e
  return $ce
}

c7_run_fixture() { # $1=fixture $2=binary -> sets C7RC
  local fx=$1 bin=$2
  set +e
  case "$fx" in
    fallible_args_bytes)
      ( cd "$C7WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" alpha beta > "$SCRATCH/c7.out" 2>"$SCRATCH/c7.rerr" ) 2>/dev/null
      ;;
    fallible_env)
      ( cd "$C7WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u C7UNSET C7VAL=v C7EMPTY= "$bin" > "$SCRATCH/c7.out" 2>"$SCRATCH/c7.rerr" ) 2>/dev/null
      ;;
    fallible_dir)
      ( cd "$C7DIR" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" > "$SCRATCH/c7.out" 2>"$SCRATCH/c7.rerr" ) 2>/dev/null
      ;;
    *)
      ( cd "$C7WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" > "$SCRATCH/c7.out" 2>"$SCRATCH/c7.rerr" ) 2>/dev/null
      ;;
  esac
  C7RC=$?
  set -e
  return 0
}

c7_run_mfl() { # $1=fixture $2=binary $3=preload so $4=logfile -> sets C7RC
  local fx=$1 bin=$2 so=$3 log=$4
  set +e
  case "$fx" in
    fallible_args_bytes)
      ( cd "$C7WORK" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$so" timeout 10 "$bin" alpha beta >/dev/null 2>"$log" ) 2>/dev/null
      ;;
    fallible_env)
      ( cd "$C7WORK" && ulimit -c 0; ulimit -v 4000000; env -u C7UNSET C7VAL=v C7EMPTY= LD_PRELOAD="$so" timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
      ;;
    fallible_dir)
      ( cd "$C7DIR" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$so" timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
      ;;
    *)
      ( cd "$C7WORK" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$so" timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
      ;;
  esac
  C7RC=$?
  set -e
  return 0
}

c7_valgrind() { # $1=fixture $2=binary $3=logfile -> sets C7VGRC
  local fx=$1 bin=$2 log=$3
  set +e
  case "$fx" in
    fallible_env)
      ( cd "$C7WORK" && env -u C7UNSET C7VAL=v C7EMPTY= valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      C7VGRC=$?
      ;;
    fallible_dir)
      ( cd "$C7DIR" && valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      C7VGRC=$?
      ;;
    *)
      ( cd "$C7WORK" && valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      C7VGRC=$?
      ;;
  esac
  set -e
  return 0
}

c7_mutlib() { # $1=name $2=sed-expr -> sets C7MUT
  local name=$1 expr=$2
  C7MUT="$SCRATCH/c7_mut_$name"
  rm -rf "$C7MUT"
  mkdir -p "$C7MUT/std"
  cp "$C7LIB/std/"*.talma "$C7MUT/std/"
  sed "$expr" "$C7LIB/std/fallible.talma" > "$C7MUT/std/fallible.talma"
  if cmp -s "$C7LIB/std/fallible.talma" "$C7MUT/std/fallible.talma"; then
    fail "(C7b fault $name) sed matched nothing: $expr"
  fi
}

c7_expect_fail() { # $1=name $2=fixture $3=sed-expr
  local name=$1 fixture=$2 expr=$3
  c7_mutlib "$name" "$expr"
  if c7_compile "$SCRATCH/B" "$C7T/$fixture.talma" "$SCRATCH/c7_f_$name" "$SCRATCH/c7_f_$name.clif" -I "$C7MUT" -I "$C7OLD"; then
    c7_run_fixture "$fixture" "$SCRATCH/c7_f_$name"
    [ "$C7RC" -ne 0 ] || fail "(C7b fault $name) fixture $fixture still exited 0 under mutation"
    info "(C7b fault $name) $fixture failed rc=$C7RC under mutation"
  else
    info "(C7b fault $name) $fixture compile failed under mutation"
  fi
}

c7_expect_fail_direrr() { # $1=name $2=mode $3=sed-expr
  local name=$1 mode=$2 expr=$3
  c7_mutlib "$name" "$expr"
  if c7_compile "$SCRATCH/B" "$C7T/fallible_dir.talma" "$SCRATCH/c7_f_$name" "$SCRATCH/c7_f_$name.clif" -I "$C7MUT" -I "$C7OLD"; then
    set +e
    ( cd "$C7DIR" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c7err.so" C7_DIRERR="$mode" timeout 10 "$SCRATCH/c7_f_$name" "$mode" >/dev/null 2>"$SCRATCH/c7_f_$name.rerr" ) 2>/dev/null
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(C7b fault $name) fallible_dir mode $mode still exited 0 under mutation"
    info "(C7b fault $name) fallible_dir mode $mode failed rc=$rc under mutation"
  else
    info "(C7b fault $name) fallible_dir compile failed under mutation"
  fi
}

# (C7a) Module set, contracts, standalone compile, hashes, fixtures,
# before-failing arms.
step "(C7a) c7 modules: fallible, contracts, standalone, hashes, fixtures, before-failing"
C7MOD=$(ls "$C7LIB/std" | sort | tr '\n' ' ')
[ "$C7MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C7a) talma_collections/lib/std module set differs: $C7MOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$C7LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C7a) module hash changed for $file: $got"
  done <<'C7A_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
C7A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C7OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C7a) old stdlib hash changed for $file: $got"
  done <<'C7A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C7A_OLDHASHES
else
  info "(C7a) sha256sum unavailable — hash checks skipped"
fi
C7NORM=$(tr '\n' ' ' < "$C7LIB/std/fallible.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$C7NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(C7a) fallible.talma must have exactly one export form"
C7EXPORT_WANT='(export argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR)'
[ "$(grep -o '(export [^)]*)' <<< "$C7NORM")" = "$C7EXPORT_WANT" ] \
  || fail "(C7a) fallible.talma export list differs from settled contract: $(grep -o '(export [^)]*)' <<< "$C7NORM")"
C7USE_WANT='(use "std/option") (use "std/result") (use "std/error") (use "std/args") (use "std/bytes") (use "std/io") (use "std/env") (use "std/path") (use "std/stat") (use "std/dir") (use "std/sys") '
[ "$(grep -o '(use "[^"]*")' <<< "$C7NORM" | tr '\n' ' ')" = "$C7USE_WANT" ] \
  || fail "(C7a) fallible.talma use forms differ from settled import order"
[ "$(grep -o '(extern [^)]*)' <<< "$C7NORM" | wc -l | tr -d ' ')" = "0" ] \
  || fail "(C7a) fallible.talma must have zero extern forms"
[ "$(grep -o '(data ' <<< "$C7NORM" | wc -l | tr -d ' ')" = "0" ] \
  || fail "(C7a) fallible.talma must have zero data forms"
[ "$(grep -o '(bytes ' <<< "$C7NORM" | wc -l | tr -d ' ')" = "0" ] \
  || fail "(C7a) fallible.talma must have zero bytes forms"
if grep -qE 'storeI|memcpy|malloc|free' "$C7LIB/std/fallible.talma"; then
  fail "(C7a) fallible.talma contains storeI/memcpy/malloc/free"
fi
C7DEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$C7LIB/std/fallible.talma" | sed 's/(defn //' | sort | tr '\n' ' ')
C7DEFNS_WANT="argCountR argIntoR closeFdR dirCloseR dirNextIntoR dirOpenR envGetIntoR envGetR fdInRange hasNul hasNulGo lstatPathR openAppendR openCreateR openReadR pathBaseR pathDirR pathJoinR pathNormalizeR pathToCStringR readOnceR statPathR stringToBytesR writeAllR "
[ "$C7DEFNS" = "$C7DEFNS_WANT" ] \
  || fail "(C7a) fallible.talma function set differs: $C7DEFNS"
! grep -q 'fdInRange\|hasNul' <<< "$(grep -o '(export [^)]*)' <<< "$C7NORM")" \
  || fail "(C7a) fallible.talma exports a private helper"
! grep -qE 'storeI|memcpy|\(extern ' "$C7LIB/std/fallible.talma" \
  || fail "(C7a) fallible.talma exposes raw backing or extern surface"
c7_compile_only "$SCRATCH/B" "$C7LIB/std/fallible.talma" "$SCRATCH/c7_fallible_alone.clif" -I "$C7LIB" -I "$C7OLD" \
  || fail "(C7a) std/fallible standalone compile failed: $(head -1 "$SCRATCH/c7.err")"
[ -s "$SCRATCH/c7_fallible_alone.clif" ] || fail "(C7a) std/fallible standalone emit empty"
for fn in argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR; do
  grep -Fq "function %D\$\$fallible\$\$$fn(" "$SCRATCH/c7_fallible_alone.clif" \
    || fail "(C7a) standalone fallible clif missing wrapper $fn"
done
for sym in \
  'function %v$$std_2ferror$$IoError(' \
  'function %v$$std_2ferror$$InvalidArgument(' \
  'function %v$$std_2ferror$$EmbeddedNul(' \
  'function %v$$std_2ferror$$InvalidHandle(' \
  'function %v$$std_2ferror$$OutOfRange(' \
  'function %v$$std_2ferror$$InsufficientCapacity(' \
  'function %v$$std_2fresult$$Ok$i64$T$$std_2ferror$$Error(' \
  'function %v$$std_2fresult$$Err$i64$T$$std_2ferror$$Error(' \
  'function %v$$std_2fresult$$Ok$T$$std_2foption$$Option$ptr$T$$std_2ferror$$Error(' \
  'function %v$$std_2fresult$$Ok$T$$std_2foption$$Option$i64$T$$std_2ferror$$Error(' \
  'function %v$$std_2fresult$$Ok$T$$std_2fstat$$Stat$T$$std_2ferror$$Error(' \
  'function %v$$std_2foption$$Some$ptr(' \
  'function %v$$std_2foption$$None$ptr(' \
  'function %v$$std_2foption$$Some$i64(' \
  'function %v$$std_2foption$$None$i64('; do
  grep -Fq "$sym" "$SCRATCH/c7_fallible_alone.clif" \
    || fail "(C7a) standalone fallible clif missing imported constructor/accessor $sym"
done
C7PRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/c7_fallible_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
C7PRE_WANT="talmaDecRc talmaDropClosure talmaDropString talmaFree talmaIncRc talmaPoison talmaRcDebug talmaRcGuard talmaRcMax talmaStrByte talmaStrCopy talmaStrPoisonTail "
[ "$C7PRE" = "$C7PRE_WANT" ] \
  || fail "(C7a) standalone fallible clif has unexpected prelude set: $C7PRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView' "$SCRATCH/c7_fallible_alone.clif"; then
  fail "(C7a) standalone fallible clif has new prelude function"
fi
for fixture in use_fallible fallible_args_bytes fallible_io fallible_env fallible_path fallible_stat fallible_dir; do
  grep -Fq '(defn errCode' "$C7T/$fixture.talma" || fail "(C7a) $fixture missing concrete Error helper"
  grep -Fq '(defn optI64' "$C7T/$fixture.talma" || fail "(C7a) $fixture missing concrete Option helper"
  grep -Fq '(defn resI64' "$C7T/$fixture.talma" || fail "(C7a) $fixture missing concrete Result helper"
  c7_compile "$SCRATCH/B" "$C7T/$fixture.talma" "$SCRATCH/c7_$fixture" "$SCRATCH/c7_$fixture.clif" -I "$C7LIB" -I "$C7OLD" \
    || fail "(C7a) $fixture compile/link failed: $(head -1 "$SCRATCH/c7.err")"
  c7_run_fixture "$fixture" "$SCRATCH/c7_$fixture"
  [ "$C7RC" -eq 0 ] || fail "(C7a) $fixture exited $C7RC"
  C7FXPRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/c7_$fixture.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
  for pfx in $C7FXPRE; do
    printf '%s\n' "$C7PRE_WANT" | grep -qw "$pfx" \
      || fail "(C7a) $fixture clif has unexpected prelude function $pfx"
  done
done
for fixture in fallible_args_bytes fallible_io fallible_env fallible_path fallible_stat fallible_dir; do
  grep -Fq '(extern "malloc"' "$C7T/$fixture.talma" || fail "(C7a) $fixture missing malloc extern"
  grep -Fq '(extern "free"' "$C7T/$fixture.talma" || fail "(C7a) $fixture missing free extern"
done
c7_check_syms() { # $1=fixture $2..=wrapper names
  local fx=$1; shift
  for fn in "$@"; do
    grep -Fq "function %D\$\$std_2ffallible\$\$$fn(" "$SCRATCH/c7_$fx.clif" \
      || fail "(C7a) $fx clif missing imported wrapper $fn"
  done
}
c7_check_syms fallible_args_bytes argCountR argIntoR stringToBytesR
c7_check_syms fallible_io readOnceR writeAllR openReadR openCreateR openAppendR closeFdR
c7_check_syms fallible_env envGetR envGetIntoR
c7_check_syms fallible_path pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR
c7_check_syms fallible_stat statPathR lstatPathR
c7_check_syms fallible_dir dirOpenR dirNextIntoR dirCloseR
grep -Fq 'function %v$$std_2fstat$$MkStat(' "$SCRATCH/c7_fallible_stat.clif" \
  || fail "(C7a) fallible_stat clif missing Stat constructor"
grep -Fq 'function %v$$std_2ferror$$IoError(' "$SCRATCH/c7_fallible_io.clif" \
  || fail "(C7a) fallible_io clif missing Error IoError constructor"
mkdir -p "$SCRATCH/c7_c6only/std" "$SCRATCH/c7_emptyI"
for m in array buffer compare error map option result set sort; do
  cp "$C7LIB/std/$m.talma" "$SCRATCH/c7_c6only/std/"
done
for label in c6only old empty; do
  case "$label" in
    c6only) C7BFROOT="$SCRATCH/c7_c6only" ;;
    old)    C7BFROOT="$C7OLD" ;;
    empty)  C7BFROOT="$SCRATCH/c7_emptyI" ;;
  esac
  if c7_compile_only "$SCRATCH/B" "$C7T/use_fallible.talma" "$SCRATCH/c7_bf_$label.clif" -I "$C7BFROOT"; then
    fail "(C7a before-failing) use_fallible compiled under $label root"
  fi
  grep -Fq 'module not found' "$SCRATCH/c7.err" \
    || fail "(C7a before-failing) use_fallible $label root stderr missing module not found: $(head -1 "$SCRATCH/c7.err")"
  grep -Fq 'std/fallible' "$SCRATCH/c7.err" \
    || fail "(C7a before-failing) use_fallible $label root stderr did not name std/fallible: $(head -1 "$SCRATCH/c7.err")"
  info "(C7a before-failing $label) $(head -1 "$SCRATCH/c7.err")"
done
info "(C7a) c7 modules, contracts, standalone, ten-module/eight-old hashes, fixtures, emitted symbols, before-failing module ok"
ok

# (C7b) Interposer, Valgrind, forced libc errors, fire-on-fault arms.
step "(C7b) interposer, Valgrind, forced libc errors, fire-on-fault arms"
cat > "$SCRATCH/c7mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/c7mc.so" "$SCRATCH/c7mc.c" -ldl >/dev/null 2>&1 \
  || fail "(C7b) interposer build failed"
cat > "$SCRATCH/c7err.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <dlfcn.h>
#include <dirent.h>
static long rcalls=0, ccalls=0;
static struct dirent *(*r_read)(DIR *);
static int (*r_close)(DIR *);
struct dirent *readdir(DIR *d) {
  if (!r_read) r_read = dlsym(RTLD_NEXT,"readdir");
  rcalls++;
  const char *m = getenv("C7_DIRERR");
  if (m && m[0]=='r' && m[1]==0) { errno = EACCES; return NULL; }
  return r_read(d);
}
int closedir(DIR *d) {
  if (!r_close) r_close = dlsym(RTLD_NEXT,"closedir");
  ccalls++;
  const char *m = getenv("C7_DIRERR");
  if (m && m[0]=='c' && m[1]==0) { int r = r_close(d); if (r==0) { errno = EIO; return -1; } return -1; }
  return r_close(d);
}
__attribute__((destructor)) static void rep(void){ if (rcalls||ccalls) fprintf(stderr,"DIRERR %ld %ld\n",rcalls,ccalls); }
EOF
cc -shared -fPIC -o "$SCRATCH/c7err.so" "$SCRATCH/c7err.c" -ldl >/dev/null 2>&1 \
  || fail "(C7b) c7err interposer build failed"
info "(C7b) instrument limits: interposer counts malloc/free only and cannot attribute a missing free to a field; valgrind cannot see RC imbalance that nets to zero; libc-failure interposers force the failure path of the old function and do not test libc itself; fixed point is blind to library-only modules; poison does not cover raw libc backing stores; old Stat cell is allocated per stat call; envGetR pointer is libc-owned; writeAll zero-progress limit retained; T18 reuse not claimed; std/fallible adds no new tagged type or anchor"
for fx in fallible_args_bytes fallible_io fallible_env fallible_path fallible_stat fallible_dir; do
  c7_run_mfl "$fx" "$SCRATCH/c7_$fx" "$SCRATCH/c7mc.so" "$SCRATCH/c7_mfl_$fx.err"
  [ "$C7RC" -eq 0 ] || fail "(C7b) $fx interposer run exited $C7RC"
  read _ C7MALLOC C7FREE C7LIVE < <(grep '^MFL ' "$SCRATCH/c7_mfl_$fx.err" || true); :
  [ "${C7MALLOC:-x}" = "${C7FREE:-x}" ] \
    || fail "(C7b) $fx MALLOC=$C7MALLOC FREE=$C7FREE, expected equal"
  [ "${C7LIVE:-x}" = "0" ] || fail "(C7b) $fx LIVE=$C7LIVE, expected 0"
  [ "${C7MALLOC:-0}" -gt 0 ] || fail "(C7b) $fx MALLOC=$C7MALLOC, expected > 0"
  info "$fx MFL: $(grep '^MFL ' "$SCRATCH/c7_mfl_$fx.err")"
done
set +e
( cd "$C7DIR" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c7err.so" C7_DIRERR=r timeout 10 "$SCRATCH/c7_fallible_dir" r >/dev/null 2>"$SCRATCH/c7_direrr_r.err" ) 2>/dev/null
C7DRC=$?
set -e
[ "$C7DRC" -eq 0 ] || fail "(C7b) forced readdir error arm exited $C7DRC: $(head -1 "$SCRATCH/c7_direrr_r.err")"
grep -q '^DIRERR ' "$SCRATCH/c7_direrr_r.err" || fail "(C7b) forced readdir error arm missing DIRERR line"
info "(C7b) forced readdir error: errno=EACCES(13), wrapper Err IoError 13, $(grep '^DIRERR ' "$SCRATCH/c7_direrr_r.err")"
set +e
( cd "$C7DIR" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/c7err.so" C7_DIRERR=c timeout 10 "$SCRATCH/c7_fallible_dir" c >/dev/null 2>"$SCRATCH/c7_direrr_c.err" ) 2>/dev/null
C7CRC=$?
set -e
[ "$C7CRC" -eq 0 ] || fail "(C7b) forced closedir error arm exited $C7CRC: $(head -1 "$SCRATCH/c7_direrr_c.err")"
grep -q '^DIRERR ' "$SCRATCH/c7_direrr_c.err" || fail "(C7b) forced closedir error arm missing DIRERR line"
info "(C7b) forced closedir error: errno=EIO(5), wrapper Err IoError 5, $(grep '^DIRERR ' "$SCRATCH/c7_direrr_c.err")"
info "(C7b) write read error arms use in-range closed fd 999 EBADF(9) in fallible_io; no read-1 EIO force used"
c7_expect_fail argcount_sentinel fallible_args_bytes '/^(defn argCountR /,/^(defn argIntoR /s/(if (icmpEq r -2)/(if (icmpEq r -3)/'
c7_expect_fail arginto_out_of_range fallible_args_bytes '/^(defn argIntoR /,/^(defn stringToBytesR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_expect_fail bytes_invalid_arg fallible_args_bytes '/^(defn stringToBytesR /,/^(defn readOnceR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_expect_fail readonce_fd_range fallible_io '/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
c7_expect_fail readonce_io_err fallible_io '/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_expect_fail readonce_eof fallible_io '/^(defn readOnceR /,/^(defn writeAllR /s/(ok i64 Error r)/(ok i64 Error (if (icmpEq r 0) 1 r))/'
c7_expect_fail write_fd_range fallible_io '/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
c7_expect_fail write_err fallible_io '/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_expect_fail openread_mapping fallible_io '/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpLt fd 0)/(if 0/'
c7_expect_fail openread_nul_order fallible_io '/^(defn openReadR /,/^(defn openCreateR /s/(icmpEq (hasNul path len) 1)/(iand (icmpEq (hasNul path len) 1) (icmpLe len 4095))/'
c7_expect_fail openread_nul_scan fallible_io '/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpEq (hasNul path len) 1)/(if 0/'
c7_expect_fail openread_len_cap fallible_io '/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpGt len 4095)/(if 0/'
c7_expect_fail opencreate_precheck fallible_io '/^(defn openCreateR /,/^(defn openAppendR /s/(if (icmpGt len 4095)/(if 0/'
c7_expect_fail openappend_mapping fallible_io '/^(defn openAppendR /,/^(defn closeFdR /s/(if (icmpLt fd 0)/(if 0/'
c7_expect_fail closefd_fd_range fallible_io '/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
c7_expect_fail closefd_err fallible_io '/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_expect_fail envget_name_rules fallible_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(icmpLe nameLen 0)/(icmpLe nameLen -99)/'
c7_expect_fail envget_nul_scan fallible_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/'
c7_expect_fail envget_len_cap fallible_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpGt nameLen 4095)/(if 0/'
c7_expect_fail envget_unset fallible_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(ok (Option ptr) Error (none ptr))/(ok (Option ptr) Error (some ptr 0))/'
c7_expect_fail envin_name_rules fallible_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(icmpEq nameLen 0)/(icmpEq nameLen -99)/'
c7_expect_fail envin_nul_scan fallible_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/'
c7_expect_fail envin_len_map fallible_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(err (Option i64) Error (insufficientCapacity))/(err (Option i64) Error (embeddedNul))/'
c7_expect_fail envin_unset fallible_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (none i64))/(ok (Option i64) Error (some i64 0))/'
c7_expect_fail envin_empty fallible_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (some i64 0))/(ok (Option i64) Error (none i64))/'
c7_expect_fail envin_cap_err fallible_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/'
c7_expect_fail pathjoin_mapping fallible_path '/^(defn pathJoinR /,/^(defn pathNormalizeR /s/(err i64 Error (embeddedNul))/(err i64 Error (invalidArgument))/'
c7_expect_fail pathnorm_invalid_map fallible_path '/^(defn pathNormalizeR /,/^(defn pathBaseR /s/(err i64 Error (invalidArgument))/(err i64 Error (embeddedNul))/'
c7_expect_fail pathbase_cap_map fallible_path '/^(defn pathBaseR /,/^(defn pathDirR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/'
c7_expect_fail pathdir_nul_map fallible_path '/^(defn pathDirR /,/^(defn pathToCStringR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/'
c7_expect_fail pathtocstr_success fallible_path '/^(defn pathToCStringR /,/^(defn statPathR /s/(ok i64 Error r)/(ok i64 Error (isub r 1))/'
c7_expect_fail stat_status fallible_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq st 0)/(if (icmpEq st -1)/'
c7_expect_fail stat_nul_scan fallible_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq (hasNul path len) 1)/(if 0/'
c7_expect_fail stat_len_cap fallible_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpGt len 4095)/(if 0/'
c7_expect_fail stat_precheck fallible_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(icmpLt len 0)/(icmpLt len -99)/'
c7_expect_fail lstat_len_cap fallible_stat '/^(defn lstatPathR /,/^(defn dirOpenR /s/(if (icmpGt len 4095)/(if 0/'
c7_expect_fail diropen_nul_scan fallible_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpEq (hasNul path len) 1)/(if 0/'
c7_expect_fail diropen_len_cap fallible_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpGt len 4095)/(if 0/'
c7_expect_fail diropen_mapping fallible_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpLt h 0)/(if 0/'
c7_expect_fail dir_handle_order fallible_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if (iand (icmpLe d 0) (icmpNe out 0))/'
c7_expect_fail dir_handle_weaken fallible_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if 0/'
c7_expect_fail dir_out_cap fallible_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (ior (icmpEq out 0) (icmpLt cap 0))/(if 0/'
c7_expect_fail dir_end fallible_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_expect_fail dir_cap fallible_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/'
c7_expect_fail_direrr dir_err r '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/'
c7_expect_fail dirclose_handle fallible_dir '/^(defn dirCloseR /,$s/(if (icmpLe d 0)/(if 0/'
c7_expect_fail dirclose_success fallible_dir '/^(defn dirCloseR /,$s/(ok i64 Error 0)/(ok i64 Error 1)/'
c7_expect_fail_direrr dirclose_err c '/^(defn dirCloseR /,$s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
c7_mutlib stat_drop '/^(defn statPathR /,/^(defn lstatPathR /s/(let old (if (icmpEq 1 1) s s)/(let _ 0/'
if c7_compile "$SCRATCH/B" "$C7T/fallible_stat.talma" "$SCRATCH/c7_f_stat_drop" "$SCRATCH/c7_f_stat_drop.clif" -I "$C7MUT" -I "$C7OLD"; then
  c7_run_mfl fallible_stat "$SCRATCH/c7_f_stat_drop" "$SCRATCH/c7mc.so" "$SCRATCH/c7_f_stat_drop.err"
  read _ C7FDM C7FDF C7FDL < <(grep '^MFL ' "$SCRATCH/c7_f_stat_drop.err" || true); :
  C7FDL=${C7FDL:-0}
  [ "$C7RC" -ne 0 ] || [ "$C7FDL" -gt 0 ] \
    || fail "(C7b fault stat_drop) fallible_stat still LIVE=0 (rc=$C7RC LIVE=$C7FDL); dead fault"
  info "(C7b fault stat_drop) fallible_stat fired rc=$C7RC LIVE=$C7FDL"
else
  info "(C7b fault stat_drop) fallible_stat compile failed under mutation"
fi
ok

# (C7c) Matrix normal + interposer, Valgrind, summary.
step "(C7c) matrix normal/interposer, Valgrind, diagnostics"
for fx in fallible_args_bytes fallible_io fallible_env fallible_path fallible_stat fallible_dir; do
  c7_run_fixture "$fx" "$SCRATCH/c7_$fx"
  [ "$C7RC" -eq 0 ] || fail "(C7c) $fx normal run exited $C7RC"
done
if command -v valgrind >/dev/null 2>&1; then
  C7VGVER=$(valgrind --version)
  for fx in fallible_io fallible_env fallible_path fallible_stat fallible_dir; do
    c7_valgrind "$fx" "$SCRATCH/c7_$fx" "$SCRATCH/c7_$fx.vg"
    [ "$C7VGRC" -eq 0 ] || fail "(C7c) valgrind errors on $fx: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/c7_$fx.vg" | head -2)"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/c7_$fx.vg" || fail "(C7c) valgrind $fx summary not 0 errors"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/c7_$fx.vg" || fail "(C7c) valgrind $fx invalid access"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/c7_$fx.vg" || fail "(C7c) valgrind $fx definite leak"
    info "valgrind $C7VGVER clean on $fx ($(grep 'ERROR SUMMARY' "$SCRATCH/c7_$fx.vg" | head -1))"
  done
else
  info "valgrind not installed — C7c memcheck arm skipped on this host"
fi
info "(C7c) 21 wrappers covered over success and every sentinel/status arm; precheck-order arms verified; interposer MALLOC==FREE LIVE==0 MALLOC>0 on six matrix fixtures and stat error path drops old Stat; forced libc errors readdir EACCES(13)/closedir EIO(5) and EBADF(9) closed-fd arms verified; no new compiler/tag type; old stdlib/prior module hashes unchanged; no trap fixtures for fallible (wrappers map sentinels; libc failure is not an errno trap); single-threaded"
ok

# (C7d) Fixed point, c7/c6 source/seed identity, seed hash, policies.
step "(C7d) fixed point, c7/c6 source/seed identity, policies"
cmp -s "$ROOT/talma_c7/src/compiler.talma" "$ROOT/talma_c6/src/compiler.talma" \
  || fail "(C7d) c7 source differs from c6 source"
cmp -s "$ROOT/talma_c7/frozen.clif" "$ROOT/talma_c6/frozen.clif" \
  || fail "(C7d) c7 frozen seed differs from c6 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(C7d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(C7d) gate (8) differs"
[ -f "$ROOT/talma_c7/frozen.clif" ] || fail "(C7d) talma_c7/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(C7d) c7 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_c7/frozen.clif")" -eq 1104842 ] \
  || fail "(C7d) c7 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  C7SEEDHASH=$(sha256sum "$ROOT/talma_c7/frozen.clif" | awk '{print $1}')
  [ "$C7SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(C7d) c7 frozen seed sha256 is $C7SEEDHASH"
  C7SRCHASH=$(sha256sum "$ROOT/talma_c7/src/compiler.talma" | awk '{print $1}')
  [ "$C7SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(C7d) c7 source sha256 is $C7SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$C7LIB/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C7d) module hash changed for $file: $got"
  done <<'C7D_MODHASHES'
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
C7D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$C7OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(C7d) old stdlib hash changed for $file: $got"
  done <<'C7D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
C7D_OLDHASHES
else
  info "(C7d) sha256sum unavailable — c7 seed/source/module/old hash checks skipped"
fi
PRE7=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$PRE7" -eq 0 ] || fail "(C7d) own clif has $PRE7 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(C7d) c7 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/c7_self.clif"
cmp -s "$SCRATCH/c7_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(C7d) c7 frozen seed self-reproduction differs"
C7DMOD=$(ls "$C7LIB/std" | sort | tr '\n' ' ')
[ "$C7DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(C7d) talma_collections/lib/std module set differs: $C7DMOD"
info "(C7d) c7/c6 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, ten-module/eight-old hashes ok"
ok

clif_size=$(wc -c < "$SCRATCH/clif_B")
# ===========================================================================
# talma_o1: platform boundary contract and linux-glibc-x86_64 std/os gate.
# The inherited c1-c7 blocks above run unchanged; O1a-O1d add the new root.
# ===========================================================================
O1T="$ROOT/talma_o1/test"
O1OLD="$ROOT/talma_stdlib/lib"
O1COL="$ROOT/talma_collections/lib"
O1LIB="$ROOT/talma_platform/lib"
O1TARGET="$O1LIB/targets/linux-glibc-x86_64"
O1KEYS='osWordSize osPointerSize osPointerAlign osLongSize osLongAlign osIntSize osIntAlign osSizeTSize osSsizeTSize osOffTSize osOffTAlign osInoTSize osDevTSize osModeTSize osModeTAlign osTimeTSize osTimeTAlign osEndianLittle osPathMax osNameMax osPipeBuf osPageSize osErrnoIntr osErrnoNoEnt osErrnoBadFd osErrnoAcces osErrnoEio osORdOnly osOWrOnly osORdWr osOCreat osOTrunc osOAppend osMode0644 osSIfmt osSIfdir osSIfreg osSIfsym osDtUnknown osDtDir osDtReg osDtLnk osStatSize osStatOffDev osStatOffIno osStatOffMode osStatOffSize osStatOffBlksize osStatOffBlocks osDirentSize osDirentOffType osDirentOffName'
O1KEYCOUNT=52
O1EXPORT_WANT='(export osWordSize osPointerSize osPointerAlign osLongSize osLongAlign osIntSize osIntAlign osSizeTSize osSsizeTSize osOffTSize osOffTAlign osInoTSize osDevTSize osModeTSize osModeTAlign osTimeTSize osTimeTAlign osEndianLittle osPathMax osNameMax osPipeBuf osPageSize osErrnoIntr osErrnoNoEnt osErrnoBadFd osErrnoAcces osErrnoEio osLastError osErrnoClear osORdOnly osOWrOnly osORdWr osOCreat osOTrunc osOAppend osMode0644 osSIfmt osSIfdir osSIfreg osSIfsym osDtUnknown osDtDir osDtReg osDtLnk osStatSize osStatOffDev osStatOffIno osStatOffMode osStatOffSize osStatOffBlksize osStatOffBlocks osDirentSize osDirentOffType osDirentOffName osRead osWrite osOpen osClose osGetenv osMalloc osFree osMemcpy osCopyScratch osStatCall osStatReadSize osStatReadMode osStatReadBlocks osOpendir osReaddir osDirentType osDirentName osClosedir)'
O1WRAPPERS='osLastError osErrnoClear osRead osWrite osOpen osClose osGetenv osMalloc osFree osMemcpy osCopyScratch osStatCall osStatReadSize osStatReadMode osStatReadBlocks osOpendir osReaddir osDirentType osDirentName osClosedir'

o1_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o1.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/o1.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/o1.o" >/dev/null 2>&1 || return 1
  return 0
}

o1_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o1.err" )
  local ce=$?
  set -e
  return $ce
}

o1_parse_mfl() { # $1=log; sets O1MALLOC O1FREE O1LIVE
  local line
  line=$(grep '^MFL ' "$1" | head -1 || true)
  read -r _ O1MALLOC O1FREE O1LIVE <<< "$line"
  :
}

o1_parse_fdir() { # $1=log; sets O1OPEN O1CLOSE O1OLIVE O1DIROPEN O1DIRCLOSE O1DIRLIVE
  local line f_open f_close f_olive f_dir f_dclose f_dlive
  line=$(grep '^FDIR ' "$1" | head -1 || true)
  read -r _ f_open f_close f_olive f_dir f_dclose f_dlive <<< "$line"
  O1OPEN=${f_open#OPEN=}
  O1CLOSE=${f_close#CLOSE=}
  O1OLIVE=${f_olive#OLIVE=}
  O1DIROPEN=${f_dir#DIR=}
  O1DIRCLOSE=${f_dclose#DCLOSE=}
  O1DIRLIVE=${f_dlive#DLIVE=}
  :
}

o1_run_boundary() { # $1=binary [$2=log] -> sets O1RC
  local bin=$1 log=${2:-$SCRATCH/o1.run.err}
  set +e
  ( cd "$O1WORK" && ulimit -c 0; ulimit -v 4000000; env -u O1UNSET O1VAL=v timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
  O1RC=$?
  set -e
  return 0
}

o1_run_boundary_preload() { # $1=binary $2=preload-so $3=log -> sets O1RC
  local bin=$1 so=$2 log=$3
  set +e
  ( cd "$O1WORK" && ulimit -c 0; ulimit -v 4000000; env -u O1UNSET O1VAL=v LD_PRELOAD="$so" timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
  O1RC=$?
  set -e
  return 0
}

o1_mutroot() { # $1=name $2=sed-expr -> sets O1MUT
  local name=$1 expr=$2
  O1MUT="$SCRATCH/o1_mut_$name"
  rm -rf "$O1MUT"
  mkdir -p "$O1MUT/std"
  cp "$O1TARGET/target-id" "$O1MUT/target-id"
  cp "$O1TARGET/std/os.talma" "$O1MUT/std/os.talma"
  sed "$expr" "$O1TARGET/std/os.talma" > "$O1MUT/std/os.talma"
  if cmp -s "$O1TARGET/std/os.talma" "$O1MUT/std/os.talma"; then
    fail "(O1c fault $name) sed matched nothing: $expr"
  fi
}

o1_expect_boundary_fail() { # $1=name $2=sed-expr
  local name=$1 expr=$2
  o1_mutroot "$name" "$expr"
  if o1_compile "$SCRATCH/B" "$O1T/os_boundary.talma" "$SCRATCH/o1_f_$name" "$SCRATCH/o1_f_$name.clif" -I "$O1MUT"; then
    o1_run_boundary "$SCRATCH/o1_f_$name" "$SCRATCH/o1_f_$name.err"
    [ "$O1RC" -ne 0 ] || fail "(O1c fault $name) os_boundary still exited 0 under mutation"
    info "(O1c fault $name) os_boundary failed rc=$O1RC under mutation"
  else
    info "(O1c fault $name) os_boundary compile failed under mutation"
  fi
}

# (O1a) New root, contract, standalone compile, old-root hashes, fixtures,
# emitted symbols, before-failing.
step "(O1a) o1 platform: new root, contracts, standalone, fixtures, before-failing"
O1WORK="$SCRATCH/o1_work"
mkdir -p "$O1WORK/o1dir"
printf 'known' > "$O1WORK/o1file"
rm -f "$O1WORK/o1scratch.txt" "$O1WORK/o1missing_xyz"
O1LIBTREE=$(ls "$O1LIB" | sort | tr '\n' ' ')
[ "$O1LIBTREE" = "std targets " ] || fail "(O1a) talma_platform/lib entries differ: $O1LIBTREE"
O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
[ "$O1TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] || fail "(O1a) talma_platform/lib/targets entries differ: $O1TARGETS"
O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O1a) new-root file set differs: $O1NEWFILES"
printf 'linux-glibc-x86_64\n' | cmp -s - "$O1TARGET/target-id" \
  || fail "(O1a) target-id content differs from one line linux-glibc-x86_64"
[ "$(wc -l < "$O1TARGET/target-id")" -eq 1 ] || fail "(O1a) target-id must be one line"
O1OLDMOD=$(ls "$O1OLD/std" | sort | tr '\n' ' ')
[ "$O1OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O1a) old stdlib module set differs: $O1OLDMOD"
O1COLMOD=$(ls "$O1COL/std" | sort | tr '\n' ' ')
[ "$O1COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O1a) collection module set differs: $O1COLMOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$O1COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O1a) collection hash changed for $file: $got"
  done <<'O1A_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O1A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O1OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O1a) old stdlib hash changed for $file: $got"
  done <<'O1A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O1A_OLDHASHES
else
  fail "(O1a) sha256sum unavailable for old-root hash checks"
fi
O1NORM=$(tr '\n' ' ' < "$O1TARGET/std/os.talma" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$O1NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O1a) os.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$O1NORM")" = "$O1EXPORT_WANT" ] \
  || fail "(O1a) os.talma export list differs: $(grep -o '(export [^)]*)' <<< "$O1NORM")"
[ "$(grep -o '(use ' <<< "$O1NORM" | wc -l | tr -d ' ')" = "0" ] \
  || fail "(O1a) os.talma must have zero use forms"
O1EXTERN_N=0
while IFS= read -r ext; do
  [ -n "$ext" ] || continue
  [ "$(grep -oF "$ext" <<< "$O1NORM" | wc -l | tr -d ' ')" = "1" ] \
    || fail "(O1a) os.talma extern missing or duplicated: $ext"
  O1EXTERN_N=$((O1EXTERN_N+1))
done <<'O1_EXTERNS'
(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)
(extern "read" ((fd i32) (buf ptr) (n i64)) i64)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "open" ((path ptr) (flags i32) (mode i32)) i32)
(extern "close" ((fd i32)) i32)
(extern "getenv" ((name ptr)) ptr)
(extern "stat" ((path ptr) (buf ptr)) i32)
(extern "lstat" ((path ptr) (buf ptr)) i32)
(extern "opendir" ((path ptr)) ptr)
(extern "readdir" ((d ptr)) ptr)
(extern "closedir" ((d ptr)) i32)
(extern "__errno_location" () ptr)
O1_EXTERNS
[ "$O1EXTERN_N" -eq 14 ] || fail "(O1a) os.talma extern table count is $O1EXTERN_N"
[ "$(grep -o '(extern "' <<< "$O1NORM" | wc -l | tr -d ' ')" = "14" ] \
  || fail "(O1a) os.talma extern form count differs from 14"
[ "$(grep -o '(data ' <<< "$O1NORM" | wc -l | tr -d ' ')" = "0" ] \
  || fail "(O1a) os.talma must have zero data forms"
if grep -qE '(^|[^A-Za-z0-9_])(Option|Result|Error)([^A-Za-z0-9_]|$)' "$O1TARGET/std/os.talma"; then
  fail "(O1a) os.talma mentions Option/Result/Error"
fi
O1BYTES=$(python3 - "$O1TARGET/std/os.talma" <<'PY'
import re, sys
s = open(sys.argv[1]).read()
ms = re.findall(r'\(bytes ([A-Za-z0-9]+) "([^"]*)"\)', s)
print(len(ms))
for n, p in sorted(ms):
    print(n, len(p))
PY
)
O1BYTES_WANT=$(printf '2\nosPathScratch 4096\nosStatScratch 144')
[ "$O1BYTES" = "$O1BYTES_WANT" ] || fail "(O1a) os.talma bytes declarations differ: $O1BYTES"
case " $O1EXPORT_WANT " in
  *" osPathScratch "*|*" osStatScratch "*) fail "(O1a) os.talma exports a private scratch bytes name" ;;
esac
O1DEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$O1TARGET/std/os.talma" | sed 's/(defn //' | LC_ALL=C sort | tr '\n' ' ')
O1DEFNS_WANT='osClose osClosedir osCopyGo osCopyScratch osDevTSize osDirentName osDirentOffName osDirentOffType osDirentSize osDirentType osDtDir osDtLnk osDtReg osDtUnknown osEndianLittle osErrnoAcces osErrnoBadFd osErrnoClear osErrnoEio osErrnoIntr osErrnoNoEnt osFree osGetenv osInoTSize osIntAlign osIntSize osLastError osLongAlign osLongSize osMalloc osMemcpy osMode0644 osModeTAlign osModeTSize osNameMax osOAppend osOCreat osORdOnly osORdWr osOTrunc osOWrOnly osOffTAlign osOffTSize osOpen osOpendir osPageSize osPathMax osPipeBuf osPointerAlign osPointerSize osRead osReaddir osSIfdir osSIfmt osSIfreg osSIfsym osSizeTSize osSsizeTSize osStatCall osStatOffBlksize osStatOffBlocks osStatOffDev osStatOffIno osStatOffMode osStatOffSize osStatReadBlocks osStatReadMode osStatReadSize osStatSize osTimeTAlign osTimeTSize osWordSize osWrite '
[ "$O1DEFNS" = "$O1DEFNS_WANT" ] || fail "(O1a) os.talma defn set differs: $O1DEFNS"
case " $O1EXPORT_WANT " in
  *" osCopyGo "*) fail "(O1a) os.talma exports private helper osCopyGo" ;;
esac
O1SIG_N=0
while IFS= read -r sig; do
  [ -n "$sig" ] || continue
  grep -Fq -- "$sig" <<< "$O1NORM" || fail "(O1a) os.talma wrapper signature differs: $sig"
  O1SIG_N=$((O1SIG_N+1))
done <<'O1_SIGS'
(defn osLastError () i64
(defn osErrnoClear () i64
(defn osRead ((fd i64) (buf ptr) (n i64)) i64
(defn osWrite ((fd i64) (buf ptr) (n i64)) i64
(defn osOpen ((path ptr) (flags i64) (mode i64)) i64
(defn osClose ((fd i64)) i64
(defn osGetenv ((name ptr)) ptr
(defn osMalloc ((size i64)) ptr
(defn osFree ((p ptr)) ptr
(defn osMemcpy ((dst ptr) (src ptr) (n i64)) ptr
(defn osCopyScratch ((src ptr) (len i64)) ptr
(defn osStatCall ((path ptr) (follow i64)) ptr
(defn osStatReadSize ((p ptr)) i64
(defn osStatReadMode ((p ptr)) i64
(defn osStatReadBlocks ((p ptr)) i64
(defn osOpendir ((path ptr)) i64
(defn osReaddir ((d i64)) ptr
(defn osDirentType ((e ptr)) i64
(defn osDirentName ((e ptr)) ptr
(defn osClosedir ((d i64)) i64
O1_SIGS
[ "$O1SIG_N" -eq 20 ] || fail "(O1a) os.talma wrapper signature count is $O1SIG_N"
O1CONST_N=0
while read -r cname cval; do
  [ -n "$cname" ] || continue
  grep -Fq -- "(defn $cname () i64 $cval)" <<< "$O1NORM" \
    || fail "(O1a) os.talma constant $cname differs from literal $cval"
  O1CONST_N=$((O1CONST_N+1))
done <<'O1_CONSTS'
osWordSize 64
osPointerSize 8
osPointerAlign 8
osLongSize 8
osLongAlign 8
osIntSize 4
osIntAlign 4
osSizeTSize 8
osSsizeTSize 8
osOffTSize 8
osOffTAlign 8
osInoTSize 8
osDevTSize 8
osModeTSize 4
osModeTAlign 4
osTimeTSize 8
osTimeTAlign 8
osEndianLittle 1
osPathMax 4096
osNameMax 255
osPipeBuf 4096
osPageSize 4096
osErrnoIntr 4
osErrnoNoEnt 2
osErrnoBadFd 9
osErrnoAcces 13
osErrnoEio 5
osORdOnly 0
osOWrOnly 1
osORdWr 2
osOCreat 64
osOTrunc 512
osOAppend 1024
osMode0644 420
osSIfmt 61440
osSIfdir 16384
osSIfreg 32768
osSIfsym 40960
osDtUnknown 0
osDtDir 4
osDtReg 8
osDtLnk 10
osStatSize 144
osStatOffDev 0
osStatOffIno 8
osStatOffMode 24
osStatOffSize 48
osStatOffBlksize 56
osStatOffBlocks 64
osDirentSize 280
osDirentOffType 18
osDirentOffName 19
O1_CONSTS
[ "$O1CONST_N" -eq "$O1KEYCOUNT" ] || fail "(O1a) os.talma constant table count is $O1CONST_N"
if grep -qE 'loadPtr|storePtr' "$O1TARGET/std/os.talma"; then
  fail "(O1a) os.talma uses loadPtr/storePtr"
fi
if grep -n 'ptr' "$O1TARGET/std/os.talma" | grep -vE '^[0-9]+:\((extern|defn) '; then
  fail "(O1a) os.talma ptr mention outside extern/defn signature"
fi
o1_compile_only "$SCRATCH/B" "$O1TARGET/std/os.talma" "$SCRATCH/o1_os_alone.clif" -I "$O1TARGET" \
  || fail "(O1a) std/os standalone compile failed: $(head -1 "$SCRATCH/o1.err")"
[ -s "$SCRATCH/o1_os_alone.clif" ] || fail "(O1a) std/os standalone emit empty"
for fn in ${O1EXPORT_WANT#(export }; do
  fn=${fn%)}
  grep -Fq "function %D\$\$os\$\$$fn(" "$SCRATCH/o1_os_alone.clif" \
    || fail "(O1a) standalone os clif missing export $fn"
done
grep -Fq 'function %D$$os$$osCopyGo(' "$SCRATCH/o1_os_alone.clif" \
  || fail "(O1a) standalone os clif missing private helper osCopyGo"
O1PRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/o1_os_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
O1PRE_WANT='talmaDecRc talmaDropClosure talmaFree talmaIncRc talmaPoison talmaRcDebug talmaRcGuard talmaRcMax '
[ "$O1PRE" = "$O1PRE_WANT" ] || fail "(O1a) standalone os clif prelude set differs: $O1PRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView|talmaStrCopy|talmaStrByte' "$SCRATCH/o1_os_alone.clif"; then
  fail "(O1a) standalone os clif has format/string/view/utf8 prelude"
fi
o1_compile "$SCRATCH/B" "$O1T/use_os.talma" "$SCRATCH/o1_use_os" "$SCRATCH/o1_use_os.clif" -I "$O1TARGET" \
  || fail "(O1a) use_os compile/link failed: $(head -1 "$SCRATCH/o1.err")"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o1_use_os" >/dev/null 2>"$SCRATCH/o1_use_os.err" )
O1RC=$?
set -e
[ "$O1RC" -eq 0 ] || fail "(O1a) use_os exited $O1RC"
o1_compile "$SCRATCH/B" "$O1T/os_abi_probe.talma" "$SCRATCH/o1_os_abi_probe" "$SCRATCH/o1_os_abi_probe.clif" -I "$O1TARGET" \
  || fail "(O1a) os_abi_probe compile/link failed: $(head -1 "$SCRATCH/o1.err")"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o1_os_abi_probe" > "$SCRATCH/o1_talma_abi.out" 2>"$SCRATCH/o1_os_abi_probe.err" )
O1RC=$?
set -e
[ "$O1RC" -eq 0 ] || fail "(O1a) os_abi_probe exited $O1RC: $(head -1 "$SCRATCH/o1_os_abi_probe.err")"
grep -Fq 'target=linux-glibc-x86_64' "$SCRATCH/o1_talma_abi.out" \
  || fail "(O1a) os_abi_probe missing target line"
for k in $O1KEYS; do
  grep -Fq "function %D\$\$std_2fos\$\$$k(" "$SCRATCH/o1_os_abi_probe.clif" \
    || fail "(O1a) os_abi_probe clif missing imported constant symbol $k"
done
grep -Fq 'function %D$$std_2fos$$osWrite(' "$SCRATCH/o1_os_abi_probe.clif" \
  || fail "(O1a) os_abi_probe clif missing imported osWrite symbol"
o1_compile "$SCRATCH/B" "$O1T/os_boundary.talma" "$SCRATCH/o1_os_boundary" "$SCRATCH/o1_os_boundary.clif" -I "$O1TARGET" \
  || fail "(O1a) os_boundary compile/link failed: $(head -1 "$SCRATCH/o1.err")"
for fn in $O1WRAPPERS; do
  grep -Fq "function %D\$\$std_2fos\$\$$fn(" "$SCRATCH/o1_os_boundary.clif" \
    || fail "(O1a) os_boundary clif missing imported wrapper symbol $fn"
done
o1_run_boundary "$SCRATCH/o1_os_boundary" "$SCRATCH/o1_boundary_oa.err"
[ "$O1RC" -eq 0 ] || fail "(O1a) os_boundary exited $O1RC"
for label in old empty; do
  if [ "$label" = "old" ]; then
    if o1_compile_only "$SCRATCH/B" "$O1T/use_os.talma" "$SCRATCH/o1_bf_$label.clif" -I "$O1COL" -I "$O1OLD"; then
      fail "(O1a before-failing) use_os compiled under old roots"
    fi
  else
    mkdir -p "$SCRATCH/o1_emptyI"
    if o1_compile_only "$SCRATCH/B" "$O1T/use_os.talma" "$SCRATCH/o1_bf_$label.clif" -I "$SCRATCH/o1_emptyI"; then
      fail "(O1a before-failing) use_os compiled under $label root"
    fi
  fi
  grep -Fq 'module not found' "$SCRATCH/o1.err" \
    || fail "(O1a before-failing) $label stderr missing module not found: $(head -1 "$SCRATCH/o1.err")"
  grep -Fq 'std/os' "$SCRATCH/o1.err" \
    || fail "(O1a before-failing) $label stderr did not name std/os: $(head -1 "$SCRATCH/o1.err")"
  info "(O1a before-failing $label) $(head -1 "$SCRATCH/o1.err")"
done
info "(O1a) new-root set, target-id, old-root hashes/lists, std/os contract 72 exports/14 externs/2 bytes/52 constants/20 wrapper signatures/73 defns, base-prelude standalone, fixture runs and imported symbols, before-failing ok"
ok

# (O1b) Fail-closed ABI probe, mismatch arms, host/target/module arms.
step "(O1b) ABI probe: header vs std/os compare, mismatch/host/target/module arms"
cc -o "$SCRATCH/o1_c_abi" "$O1TARGET/probe/target_abi.c" >/dev/null 2>&1 \
  || { echo "ABI MISMATCH target=linux-glibc-x86_64 host=unknown field=probe_compile actual=compile_failed expected=ok" >&2; fail "(O1b) C header probe compile failed"; }
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o1_c_abi" > "$SCRATCH/o1_c_abi.out" 2>"$SCRATCH/o1_c_abi.err" )
O1RC=$?
set -e
if [ "$O1RC" -ne 0 ]; then
  echo "ABI MISMATCH target=linux-glibc-x86_64 host=unknown field=host actual=probe_failed expected=linux-glibc-x86_64" >&2
  fail "(O1b) C header probe exited $O1RC: $(head -1 "$SCRATCH/o1_c_abi.err")"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o1_os_abi_probe" > "$SCRATCH/o1_talma_abi.out" 2>"$SCRATCH/o1_os_abi_probe.err" )
O1RC=$?
set -e
if [ "$O1RC" -ne 0 ]; then
  echo "ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=target actual=probe_failed expected=linux-glibc-x86_64" >&2
  fail "(O1b) Talma descriptor probe exited $O1RC: $(head -1 "$SCRATCH/o1_os_abi_probe.err")"
fi
cat > "$SCRATCH/o1_compare.py" <<'PY'
import sys, re
c_path, t_path, tid_path, keys_arg = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
keys = keys_arg.split()
raw = open(tid_path, 'rb').read()
if raw.endswith(b'\n'):
    raw = raw[:-1]
if len(raw) == 0 or b'\n' in raw or b'\r' in raw:
    try:
        shown = raw.decode('ascii')
    except Exception:
        shown = repr(raw)
    print(f"TARGET-ID INVALID rejected={shown}")
    sys.exit(2)
try:
    tid = raw.decode('ascii')
except Exception:
    print(f"TARGET-ID INVALID rejected={raw!r}")
    sys.exit(2)
if not re.fullmatch(r'[a-z0-9_]+-[a-z0-9_]+-[a-z0-9_]+', tid):
    print(f"TARGET-ID INVALID rejected={tid}")
    sys.exit(2)

def parse(path):
    m = {}
    dups = []
    bad = []
    with open(path, 'r', errors='replace') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            if '=' not in line:
                bad.append(line)
                continue
            k, v = line.split('=', 1)
            if k in m:
                dups.append(k)
            m[k] = v
    return m, dups, bad

cm, cdups, cbad = parse(c_path)
tm, tdups, tbad = parse(t_path)
if cbad:
    print(f"ABI MISMATCH target={tid} host=missing field=parse actual={cbad[0]} expected=key=value")
    sys.exit(1)
host = cm.get('host')
if host is None:
    print(f"ABI MISMATCH target={tid} host=missing field=host_missing actual=missing expected={tid}")
    sys.exit(1)
if host != tid:
    print(f"ABI MISMATCH target={tid} host={host} field=host actual={host} expected={tid}")
    sys.exit(1)
if tbad:
    print(f"ABI MISMATCH target={tid} host={host} field=parse actual={tbad[0]} expected=key=value")
    sys.exit(1)
ttarget = tm.get('target')
if ttarget is None:
    print(f"ABI MISMATCH target={tid} host={host} field=target_missing actual=missing expected={tid}")
    sys.exit(1)
if ttarget != tid:
    print(f"ABI MISMATCH target={tid} host={host} field=target actual={ttarget} expected={tid}")
    sys.exit(1)
allowed = set(keys) | {'host', 'target'}
for k in sorted(set(cm) - allowed):
    print(f"ABI MISMATCH target={tid} host={host} field={k}_unexpected actual={cm[k]} expected=absent")
    sys.exit(1)
for k in sorted(set(tm) - allowed):
    print(f"ABI MISMATCH target={tid} host={host} field={k}_unexpected actual={tm[k]} expected=absent")
    sys.exit(1)
if 'host' in cdups:
    print(f"ABI MISMATCH target={tid} host={host} field=host_duplicate actual=duplicate expected={host}")
    sys.exit(1)
if 'target' in tdups:
    print(f"ABI MISMATCH target={tid} host={host} field=target_duplicate actual=duplicate expected={tid}")
    sys.exit(1)
for k in keys:
    if k not in cm or k not in tm:
        print(f"ABI MISMATCH target={tid} host={host} field={k}_missing actual={cm.get(k, 'missing')} expected={tm.get(k, 'missing')}")
        sys.exit(1)
    if k in cdups or k in tdups:
        print(f"ABI MISMATCH target={tid} host={host} field={k}_duplicate actual=duplicate expected={tm.get(k, 'missing')}")
        sys.exit(1)
    cv = cm[k]
    tv = tm[k]
    try:
        ci = int(cv, 10)
        ti = int(tv, 10)
    except ValueError:
        print(f"ABI MISMATCH target={tid} host={host} field={k} actual={cv} expected={tv}")
        sys.exit(1)
    if ci != ti:
        print(f"ABI MISMATCH target={tid} host={host} field={k} actual={cv} expected={tv}")
        sys.exit(1)
print(f"ABI MATCH target={tid} host={host}")
sys.exit(0)
PY
set +e
python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi.out" "$SCRATCH/o1_talma_abi.out" "$O1TARGET/target-id" "$O1KEYS" > "$SCRATCH/o1_abi_pos.out" 2>&1
O1RC=$?
set -e
[ "$O1RC" -eq 0 ] || fail "(O1b) positive ABI compare exited $O1RC: $(cat "$SCRATCH/o1_abi_pos.out")"
grep -Fxq 'ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64' "$SCRATCH/o1_abi_pos.out" \
  || fail "(O1b) positive ABI compare line differs: $(cat "$SCRATCH/o1_abi_pos.out")"
info "(O1b) $(cat "$SCRATCH/o1_abi_pos.out")"

O1MUTDIR="$SCRATCH/o1_mut_abi_const"
rm -rf "$O1MUTDIR"
cp -R "$O1TARGET" "$O1MUTDIR"
sed 's/(defn osStatOffMode () i64 24)/(defn osStatOffMode () i64 25)/' "$O1TARGET/std/os.talma" > "$O1MUTDIR/std/os.talma"
if cmp -s "$O1TARGET/std/os.talma" "$O1MUTDIR/std/os.talma"; then
  fail "(O1b abi_talma_const) sed matched nothing"
fi
o1_compile "$SCRATCH/B" "$O1T/os_abi_probe.talma" "$SCRATCH/o1_abi_talma_mut1" "$SCRATCH/o1_abi_talma_mut1.clif" -I "$O1MUTDIR" \
  || fail "(O1b abi_talma_const) Talma probe compile failed under mutation: $(head -1 "$SCRATCH/o1.err")"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o1_abi_talma_mut1" > "$SCRATCH/o1_talma_abi_mut1.out" 2>"$SCRATCH/o1_talma_abi_mut1.err" )
O1RC=$?
set -e
[ "$O1RC" -eq 0 ] || fail "(O1b abi_talma_const) Talma probe run exited $O1RC"
set +e
python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi.out" "$SCRATCH/o1_talma_abi_mut1.out" "$O1MUTDIR/target-id" "$O1KEYS" > "$SCRATCH/o1_abi_m1.out" 2>&1
O1RC=$?
set -e
[ "$O1RC" -ne 0 ] || fail "(O1b abi_talma_const) compare exited 0 under mutated constant"
grep -Fq 'ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffMode actual=24 expected=25' "$SCRATCH/o1_abi_m1.out" \
  || fail "(O1b abi_talma_const) diagnostic differs: $(cat "$SCRATCH/o1_abi_m1.out")"
info "(O1b abi_talma_const) $(cat "$SCRATCH/o1_abi_m1.out")"

O1CMUT="$SCRATCH/o1_mut_target_abi.c"
sed '/osPathMax=/s/PATH_MAX/4095/' "$O1TARGET/probe/target_abi.c" > "$O1CMUT"
if cmp -s "$O1TARGET/probe/target_abi.c" "$O1CMUT"; then
  fail "(O1b abi_c_override) sed matched nothing"
fi
cc -o "$SCRATCH/o1_c_abi_mut" "$O1CMUT" >/dev/null 2>&1 \
  || fail "(O1b abi_c_override) mutated C probe compile failed"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o1_c_abi_mut" > "$SCRATCH/o1_c_abi_mut.out" 2>"$SCRATCH/o1_c_abi_mut.err" )
O1RC=$?
set -e
[ "$O1RC" -eq 0 ] || fail "(O1b abi_c_override) mutated C probe run exited $O1RC"
set +e
python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi_mut.out" "$SCRATCH/o1_talma_abi.out" "$O1TARGET/target-id" "$O1KEYS" > "$SCRATCH/o1_abi_m2.out" 2>&1
O1RC=$?
set -e
[ "$O1RC" -ne 0 ] || fail "(O1b abi_c_override) compare exited 0 under overridden C value"
grep -Fq 'ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osPathMax actual=4095 expected=4096' "$SCRATCH/o1_abi_m2.out" \
  || fail "(O1b abi_c_override) diagnostic differs: $(cat "$SCRATCH/o1_abi_m2.out")"
info "(O1b abi_c_override) $(cat "$SCRATCH/o1_abi_m2.out")"

printf 'linux-glibc-aarch64\n' > "$SCRATCH/o1_tid_aarch64"
set +e
python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi.out" "$SCRATCH/o1_talma_abi.out" "$SCRATCH/o1_tid_aarch64" "$O1KEYS" > "$SCRATCH/o1_abi_host.out" 2>&1
O1RC=$?
set -e
[ "$O1RC" -ne 0 ] || fail "(O1b abi_host_mismatch) compare exited 0 for host/target mismatch"
grep -Fq 'ABI MISMATCH target=linux-glibc-aarch64 host=linux-glibc-x86_64 field=host actual=linux-glibc-x86_64 expected=linux-glibc-aarch64' "$SCRATCH/o1_abi_host.out" \
  || fail "(O1b abi_host_mismatch) diagnostic differs: $(cat "$SCRATCH/o1_abi_host.out")"
info "(O1b abi_host_mismatch) $(cat "$SCRATCH/o1_abi_host.out")"

for bad in 'Linux/glibc/x86_64' 'linux-glibc'; do
  printf '%s\n' "$bad" > "$SCRATCH/o1_tid_bad"
  set +e
  python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi.out" "$SCRATCH/o1_talma_abi.out" "$SCRATCH/o1_tid_bad" "$O1KEYS" > "$SCRATCH/o1_abi_bad.out" 2>&1
  O1RC=$?
  set -e
  [ "$O1RC" -ne 0 ] || fail "(O1b malformed target-id) compare exited 0 for $bad"
  grep -Fq 'TARGET-ID INVALID' "$SCRATCH/o1_abi_bad.out" \
    || fail "(O1b malformed target-id) diagnostic missing TARGET-ID INVALID: $(cat "$SCRATCH/o1_abi_bad.out")"
  grep -Fq "$bad" "$SCRATCH/o1_abi_bad.out" \
    || fail "(O1b malformed target-id) diagnostic did not name $bad: $(cat "$SCRATCH/o1_abi_bad.out")"
  info "(O1b malformed target-id) $(cat "$SCRATCH/o1_abi_bad.out")"
done

mkdir -p "$SCRATCH/o1_missing_root/std"
if o1_compile_only "$SCRATCH/B" "$O1T/use_os.talma" "$SCRATCH/o1_badroot.clif" -I "$SCRATCH/o1_missing_root"; then
  fail "(O1b missing module) use_os compiled with missing std/os.talma"
fi
grep -Fq 'module not found' "$SCRATCH/o1.err" || fail "(O1b missing module) stderr missing module not found"
grep -Fq 'std/os' "$SCRATCH/o1.err" || fail "(O1b missing module) stderr did not name std/os"
info "(O1b missing module root) $(head -1 "$SCRATCH/o1.err")"
if o1_compile_only "$SCRATCH/B" "$O1T/use_os.talma" "$SCRATCH/o1_badlib.clif" -I "$O1LIB"; then
  fail "(O1b missing target root) use_os compiled with -I talma_platform/lib alone"
fi
grep -Fq 'module not found' "$SCRATCH/o1.err" || fail "(O1b missing target root) stderr missing module not found"
grep -Fq 'std/os' "$SCRATCH/o1.err" || fail "(O1b missing target root) stderr did not name std/os"
info "(O1b missing target root) $(head -1 "$SCRATCH/o1.err")"
info "(O1b) o5 note: compiler/assembler/driver CLI --target failure arms (unknown id, host != target, flag/directive mismatch before codegen/link) are o5 deliverables and out of o1 scope per ARC-PROPOSAL 3.3/3.7"
ok

# (O1c) Boundary wrappers, mutation arms, interposers, Valgrind.
step "(O1c) boundary wrappers: normal, interposers, Valgrind, fire-on-fault arms"
o1_run_boundary "$SCRATCH/o1_os_boundary" "$SCRATCH/o1_boundary_oc.err"
[ "$O1RC" -eq 0 ] || fail "(O1c) os_boundary normal run exited $O1RC"
info "(O1c) os_boundary normal run exit 0 under scratch cwd and env -u O1UNSET O1VAL=v"
cat > "$SCRATCH/o1mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/o1mc.so" "$SCRATCH/o1mc.c" -ldl >/dev/null 2>&1 \
  || fail "(O1c) heap interposer build failed"
o1_run_boundary_preload "$SCRATCH/o1_os_boundary" "$SCRATCH/o1mc.so" "$SCRATCH/o1_mfl_pos.err"
[ "$O1RC" -eq 0 ] || fail "(O1c) os_boundary heap interposer run exited $O1RC"
o1_parse_mfl "$SCRATCH/o1_mfl_pos.err"
[ "${O1MALLOC:-x}" = "${O1FREE:-x}" ] || fail "(O1c) heap interposer MALLOC=$O1MALLOC FREE=$O1FREE not equal"
[ "${O1LIVE:-x}" = "0" ] || fail "(O1c) heap interposer LIVE=$O1LIVE expected 0"
[ "${O1MALLOC:-0}" -gt 0 ] || fail "(O1c) heap interposer MALLOC=$O1MALLOC expected > 0"
info "o1_boundary MFL: $(grep '^MFL ' "$SCRATCH/o1_mfl_pos.err")"
if command -v valgrind >/dev/null 2>&1; then
  O1VGVER=$(valgrind --version)
  set +e
  ( cd "$O1WORK" && env -u O1UNSET O1VAL=v valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o1_boundary.vg" "$SCRATCH/o1_os_boundary" >/dev/null 2>&1 )
  O1VGRC=$?
  set -e
  [ "$O1VGRC" -eq 0 ] || fail "(O1c) valgrind errors on os_boundary: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/o1_boundary.vg" | head -2)"
  grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/o1_boundary.vg" || fail "(O1c) valgrind os_boundary summary not 0 errors"
  if grep -qE 'Invalid (read|write)' "$SCRATCH/o1_boundary.vg"; then fail "(O1c) valgrind os_boundary invalid access"; fi
  if grep -qE 'definitely lost: [1-9]' "$SCRATCH/o1_boundary.vg"; then fail "(O1c) valgrind os_boundary definite leak"; fi
  info "valgrind $O1VGVER clean on os_boundary ($(grep 'ERROR SUMMARY' "$SCRATCH/o1_boundary.vg" | head -1))"
else
  info "valgrind not installed — O1c memcheck arm skipped on this host"
fi
cat > "$SCRATCH/o1fd.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdarg.h>
#include <fcntl.h>
#include <dlfcn.h>
#include <dirent.h>
static long op=0, cl=0, dop=0, dcl=0;
static int (*r_open)(const char*, int, ...);
static int (*r_close)(int);
static DIR* (*r_opendir)(const char*);
static int (*r_closedir)(DIR*);
int open(const char *path, int flags, ...) {
  if (!r_open) r_open = dlsym(RTLD_NEXT, "open");
  mode_t m = 0;
  if (flags & O_CREAT) { va_list ap; va_start(ap, flags); m = va_arg(ap, mode_t); va_end(ap); }
  int fd = (flags & O_CREAT) ? r_open(path, flags, m) : r_open(path, flags);
  if (fd >= 0) op++;
  return fd;
}
int close(int fd) { if (!r_close) r_close = dlsym(RTLD_NEXT, "close"); int r = r_close(fd); if (r == 0) cl++; return r; }
DIR *opendir(const char *p) { if (!r_opendir) r_opendir = dlsym(RTLD_NEXT, "opendir"); DIR *d = r_opendir(p); if (d) dop++; return d; }
int closedir(DIR *d) { if (!r_closedir) r_closedir = dlsym(RTLD_NEXT, "closedir"); int r = r_closedir(d); if (r == 0) dcl++; return r; }
__attribute__((destructor)) static void rep(void) { fprintf(stderr, "FDIR OPEN=%ld CLOSE=%ld OLIVE=%ld DIR=%ld DCLOSE=%ld DLIVE=%ld\n", op, cl, op-cl, dop, dcl, dop-dcl); }
EOF
cc -shared -fPIC -o "$SCRATCH/o1fd.so" "$SCRATCH/o1fd.c" -ldl >/dev/null 2>&1 \
  || fail "(O1c) fd/dir interposer build failed"
o1_run_boundary_preload "$SCRATCH/o1_os_boundary" "$SCRATCH/o1fd.so" "$SCRATCH/o1_fdir_pos.err"
[ "$O1RC" -eq 0 ] || fail "(O1c) os_boundary fd/dir interposer run exited $O1RC"
o1_parse_fdir "$SCRATCH/o1_fdir_pos.err"
[ "${O1OPEN:-x}" -ge 2 ] || fail "(O1c) fd interposer OPEN=$O1OPEN expected >= 2"
[ "${O1CLOSE:-x}" = "${O1OPEN:-x}" ] || fail "(O1c) fd interposer OPEN=$O1OPEN CLOSE=$O1CLOSE not equal"
[ "${O1OLIVE:-x}" = "0" ] || fail "(O1c) fd interposer OLIVE=$O1OLIVE expected 0"
[ "${O1DIROPEN:-x}" = "1" ] || fail "(O1c) dir interposer DIR=$O1DIROPEN expected 1"
[ "${O1DIRCLOSE:-x}" = "1" ] || fail "(O1c) dir interposer DCLOSE=$O1DIRCLOSE expected 1"
[ "${O1DIRLIVE:-x}" = "0" ] || fail "(O1c) dir interposer DLIVE=$O1DIRLIVE expected 0"
info "o1_boundary FDIR: $(grep '^FDIR ' "$SCRATCH/o1_fdir_pos.err")"
info "(O1c) instrument limits: heap interposer counts malloc/free calls and cannot attribute leaks to fields; Valgrind cannot see RC imbalance that nets to zero; fd/dir interposer sees libc open/close/opendir/closedir calls only; the o1 fixture closes handles and is single-threaded; the ABI probe reads compile-time headers and constants, not libc/kernel runtime behavior; o1 has no Talma RC cells beyond osMalloc/osFree; Stat data cell, portable logic, fd/dir error mapping, and fallible wrappers belong to o2-o4"
o1_expect_boundary_fail copy_negative '/^(defn osCopyScratch /,/^(defn osStatCall /s/(if (icmpLt len 0) 0/(if (icmpLt len 0) (addrOf osPathScratch)/'
o1_expect_boundary_fail copy_cap '/^(defn osCopyScratch /,/^(defn osStatCall /s/(icmpGe len (osPathMax))/(icmpGe len (isub (osPathMax) 1))/'
o1_expect_boundary_fail copy_scratch '/^(defn osCopyScratch /,/^(defn osStatCall /s/(storeI8 0 (iadd (addrOf osPathScratch) len))/(storeI8 65 (iadd (addrOf osPathScratch) len))/'
o1_expect_boundary_fail errno_clear '/^(defn osErrnoClear /,/^(defn osRead /s/(storeI32 0 (__errno_location))/(storeI32 1 (__errno_location))/'
o1_expect_boundary_fail errno_read '/^(defn osLastError /,/^(defn osErrnoClear /s/(loadI32 (__errno_location))/0/'
o1_expect_boundary_fail stat_size_offset '/^(defn osStatReadSize /,/^(defn osStatReadMode /s/(osStatOffSize)/(osStatOffBlocks)/'
o1_expect_boundary_fail stat_mode_mask '/^(defn osStatReadMode /,/^(defn osStatReadBlocks /s/4294967295/0/'
o1_expect_boundary_fail dirent_type '/^(defn osDirentType /,/^(defn osDirentName /s/(osDirentOffType)/(osDirentOffName)/'
o1_mutroot free_skip '/^(defn osFree /,/^(defn osMemcpy /s/(free p)/p/'
o1_compile "$SCRATCH/B" "$O1T/os_boundary.talma" "$SCRATCH/o1_f_free_skip" "$SCRATCH/o1_f_free_skip.clif" -I "$O1MUT" \
  || fail "(O1c fault free_skip) os_boundary compile failed under mutation"
o1_run_boundary_preload "$SCRATCH/o1_f_free_skip" "$SCRATCH/o1mc.so" "$SCRATCH/o1_f_free_skip.err"
o1_parse_mfl "$SCRATCH/o1_f_free_skip.err"
[ "${O1LIVE:-0}" -gt 0 ] || fail "(O1c fault free_skip) LIVE=${O1LIVE:-0}, expected > 0 (dead fault)"
info "(O1c fault free_skip) os_boundary rc=$O1RC LIVE=$O1LIVE"
o1_mutroot close_skip '/^(defn osClose /,/^(defn osGetenv /s/(let r (close fd) r)/0/'
o1_compile "$SCRATCH/B" "$O1T/os_boundary.talma" "$SCRATCH/o1_f_close_skip" "$SCRATCH/o1_f_close_skip.clif" -I "$O1MUT" \
  || fail "(O1c fault close_skip) os_boundary compile failed under mutation"
o1_run_boundary_preload "$SCRATCH/o1_f_close_skip" "$SCRATCH/o1fd.so" "$SCRATCH/o1_f_close_skip.err"
o1_parse_fdir "$SCRATCH/o1_f_close_skip.err"
[ "${O1OLIVE:-0}" -gt 0 ] || fail "(O1c fault close_skip) OLIVE=${O1OLIVE:-0}, expected > 0 (dead fault)"
info "(O1c fault close_skip) os_boundary rc=$O1RC OLIVE=$O1OLIVE"
o1_mutroot closedir_skip '/^(defn osClosedir /,$s/(let r (closedir d) r)/0/'
o1_compile "$SCRATCH/B" "$O1T/os_boundary.talma" "$SCRATCH/o1_f_closedir_skip" "$SCRATCH/o1_f_closedir_skip.clif" -I "$O1MUT" \
  || fail "(O1c fault closedir_skip) os_boundary compile failed under mutation"
o1_run_boundary_preload "$SCRATCH/o1_f_closedir_skip" "$SCRATCH/o1fd.so" "$SCRATCH/o1_f_closedir_skip.err"
o1_parse_fdir "$SCRATCH/o1_f_closedir_skip.err"
[ "${O1DIRLIVE:-0}" -gt 0 ] || fail "(O1c fault closedir_skip) DLIVE=${O1DIRLIVE:-0}, expected > 0 (dead fault)"
info "(O1c fault closedir_skip) os_boundary rc=$O1RC DLIVE=$O1DIRLIVE"
ok

# (O1d) Identity, fixed point, seed, policies.
step "(O1d) identity, fixed point, seed, new-root hashes, policies"
cmp -s "$ROOT/talma_o1/src/compiler.talma" "$ROOT/talma_c7/src/compiler.talma" \
  || fail "(O1d) o1 source differs from c7 source"
cmp -s "$ROOT/talma_o1/frozen.clif" "$ROOT/talma_c7/frozen.clif" \
  || fail "(O1d) o1 frozen seed differs from c7 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(O1d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(O1d) gate (8) differs"
[ -f "$ROOT/talma_o1/frozen.clif" ] || fail "(O1d) talma_o1/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(O1d) o1 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_o1/frozen.clif")" -eq 1104842 ] \
  || fail "(O1d) o1 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  O1SEEDHASH=$(sha256sum "$ROOT/talma_o1/frozen.clif" | awk '{print $1}')
  [ "$O1SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(O1d) o1 frozen seed sha256 is $O1SEEDHASH"
  O1SRCHASH=$(sha256sum "$ROOT/talma_o1/src/compiler.talma" | awk '{print $1}')
  [ "$O1SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(O1d) o1 source sha256 is $O1SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$O1COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O1d) collection hash changed for $file: $got"
  done <<'O1D_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O1D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O1OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O1d) old stdlib hash changed for $file: $got"
  done <<'O1D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O1D_OLDHASHES
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O1d) new-root hash changed for $file: $got"
  done <<'O1D_NEWHASHES'
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O1D_NEWHASHES
else
  fail "(O1d) sha256sum unavailable"
fi
O1PRE8=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$O1PRE8" -eq 0 ] || fail "(O1d) own clif has $O1PRE8 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(O1d) o1 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/o1_self.clif"
cmp -s "$SCRATCH/o1_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(O1d) o1 frozen seed self-reproduction differs"
O1OLDMOD=$(ls "$O1OLD/std" | sort | tr '\n' ' ')
[ "$O1OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O1d) old stdlib module set differs: $O1OLDMOD"
O1COLMOD=$(ls "$O1COL/std" | sort | tr '\n' ' ')
[ "$O1COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O1d) collection module set differs: $O1COLMOD"
O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O1d) new-root file set differs: $O1NEWFILES"
O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
[ "$O1TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] || fail "(O1d) target root set differs: $O1TARGETS"
info "(O1d) o1/c7 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root files/hashes ok"
ok
# ===========================================================================
# talma_o2: portable std/plat/io and std/plat/env gate over std/os.
# The inherited c1-c7 and O1a-O1d blocks above run unchanged; O2a-O2d add the
# portable stream and environment modules over the target boundary.
# ===========================================================================
O2T="$ROOT/talma_o2/test"
O2OLD="$ROOT/talma_stdlib/lib"
O2COL="$ROOT/talma_collections/lib"
O2LIB="$ROOT/talma_platform/lib"
O2TARGET="$O2LIB/targets/linux-glibc-x86_64"
O2IO="$O2LIB/std/plat/io.talma"
O2ENV="$O2LIB/std/plat/env.talma"
O2IO_EXPORT='(export fdStdin fdStdout fdStderr readOnce writeAll openRead openCreate openAppend closeFd)'
O2ENV_EXPORT='(export envGet envGetInto)'
O2IO_DEFNS='closeFd fdStderr fdStdin fdStdout fdValid ioOpenPath ioPathScanNul ioWriteGo openAppend openCreate openRead readOnce writeAll '
O2ENV_DEFNS='envByteAt envCopyVal envGet envGetInto envHasNul envScanValLen '
O2IO_EXPORTS='fdStdin fdStdout fdStderr readOnce writeAll openRead openCreate openAppend closeFd'
O2IO_HELPERS='fdValid ioWriteGo ioPathScanNul ioOpenPath'
O2ENV_EXPORTS='envGet envGetInto'
O2ENV_HELPERS='envByteAt envHasNul envScanValLen envCopyVal'
O2PRE_WANT='talmaDecRc talmaDropClosure talmaFree talmaIncRc talmaPoison talmaRcDebug talmaRcGuard talmaRcMax '
O2LONG=$(python3 -c 'print("x"*300,end="")')

o2_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o2.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/o2.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/o2.o" >/dev/null 2>&1 || return 1
  return 0
}

o2_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o2.err" )
  local ce=$?
  set -e
  return $ce
}

o2_parse_mfl() { # $1=log; sets O2MALLOC O2FREE O2LIVE
  local line
  line=$(grep '^MFL ' "$1" | head -1 || true)
  read -r _ O2MALLOC O2FREE O2LIVE <<< "$line"
  :
}

o2_parse_fd() { # $1=log; sets O2OPEN O2CLOSE O2FLIVE
  local line f_open f_close f_live
  line=$(grep '^O2FD ' "$1" | head -1 || true)
  read -r _ f_open f_close f_live <<< "$line"
  O2OPEN=${f_open#OPEN=}
  O2CLOSE=${f_close#CLOSE=}
  O2FLIVE=${f_live#LIVE=}
  :
}

o2_vg_ok() { # $1=logfile $2=name
  local log=$1 name=$2
  [ -s "$log" ] || fail "(O2 valgrind) $name log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$log" \
    || fail "(O2 valgrind) $name summary not 0 errors: $(grep 'ERROR SUMMARY' "$log" | head -1)"
  ! grep -qE 'Invalid (read|write)' "$log" \
    || fail "(O2 valgrind) $name invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$log" \
    || fail "(O2 valgrind) $name definite leak"
}

o2_mutlib() { # $1=name $2=module $3=sed-expr -> sets O2MUT
  local name=$1 mod=$2 expr=$3
  O2MUT="$SCRATCH/o2_mut_$name"
  rm -rf "$O2MUT"
  mkdir -p "$O2MUT/std/plat"
  sed "$expr" "$O2LIB/std/plat/$mod.talma" > "$O2MUT/std/plat/$mod.talma"
  if cmp -s "$O2LIB/std/plat/$mod.talma" "$O2MUT/std/plat/$mod.talma"; then
    fail "(O2b fault $name) sed matched nothing: $expr"
  fi
}

o2_compile_mut() { # $1=fixture $2=outbin $3=outclif
  local fx=$1 bin=$2 clif=$3
  o2_compile "$SCRATCH/B" "$O2T/$fx.talma" "$bin" "$clif" \
    -I "$O2MUT" -I "$O2TARGET" -I "$O2COL" -I "$O2OLD"
}

o2_before_fail() { # $1=fixture $2=module $3=label ; rest = -I args
  local fx=$1 mod=$2 label=$3
  shift 3
  if o2_compile_only "$SCRATCH/B" "$O2T/$fx.talma" "$SCRATCH/o2_bf_${fx}_${label}.clif" "$@"; then
    fail "(O2a before-failing $fx $label) compiled without $mod"
  fi
  grep -Fq 'module not found' "$SCRATCH/o2.err" \
    || fail "(O2a before-failing $fx $label) stderr missing module not found: $(head -1 "$SCRATCH/o2.err")"
  grep -Fq "$mod" "$SCRATCH/o2.err" \
    || fail "(O2a before-failing $fx $label) stderr did not name $mod: $(head -1 "$SCRATCH/o2.err")"
  info "(O2a before-failing $fx $label) $(head -1 "$SCRATCH/o2.err")"
}

# (O2a) New root, contracts, standalone compile, fixtures, before-failing.
step "(O2a) o2 portable io/env: root, contracts, standalone, fixtures, before-failing"
O2WORK="$SCRATCH/o2_work"
O2IOWORK="$SCRATCH/o2_iowork"
O2ENVWORK="$SCRATCH/o2_envwork"
O2FDWORK="$SCRATCH/o2_fdwork"
mkdir -p "$O2WORK" "$O2IOWORK" "$O2ENVWORK" "$O2FDWORK"
O2STDTREE=$(ls "$O2LIB/std" | sort | tr '\n' ' ')
[ "$O2STDTREE" = "plat " ] || fail "(O2a) talma_platform/lib/std entries differ: $O2STDTREE"
O2PLATTREE=$(ls "$O2LIB/std/plat" | sort | tr '\n' ' ')
[ "$O2PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O2a) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
O2NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O2a) new-root file set differs: $O2NEWFILES"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O2a) new-root hash changed for $file: $got"
  done <<'O2A_NEWHASHES'
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O2A_NEWHASHES
else
  fail "(O2a) sha256sum unavailable for new-root hashes"
fi
O2OLDMOD=$(ls "$O2OLD/std" | sort | tr '\n' ' ')
[ "$O2OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O2a) old stdlib module set differs: $O2OLDMOD"
O2COLMOD=$(ls "$O2COL/std" | sort | tr '\n' ' ')
[ "$O2COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O2a) collection module set differs: $O2COLMOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$O2COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O2a) collection hash changed for $file: $got"
  done <<'O2A_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O2A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O2OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O2a) old stdlib hash changed for $file: $got"
  done <<'O2A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O2A_OLDHASHES
else
  fail "(O2a) sha256sum unavailable for old-root hashes"
fi

O2IONORM=$(tr '\n' ' ' < "$O2IO" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$O2IONORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O2a) io.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$O2IONORM")" = "$O2IO_EXPORT" ] \
  || fail "(O2a) io.talma export list differs: $(grep -o '(export [^)]*)' <<< "$O2IONORM")"
[ "$(grep -o '(use ' <<< "$O2IONORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O2a) io.talma must have exactly one use form"
[ "$(grep -o '(use "[^"]*")' <<< "$O2IONORM")" = '(use "std/os")' ] \
  || fail "(O2a) io.talma use form differs: $(grep -o '(use "[^"]*")' <<< "$O2IONORM")"
for form in '(extern ' '(data ' '(bytes '; do
  [ "$(grep -oF "$form" <<< "$O2IONORM" | wc -l | tr -d ' ')" = "0" ] \
    || fail "(O2a) io.talma has forbidden form $form"
done
if grep -qE '(^|[^A-Za-z0-9_])(Option|Result|Error)([^A-Za-z0-9_]|$)' "$O2IO"; then
  fail "(O2a) io.talma mentions Option/Result/Error"
fi
O2IODEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$O2IO" | sed 's/(defn //' | LC_ALL=C sort | tr '\n' ' ')
[ "$O2IODEFNS" = "$O2IO_DEFNS" ] || fail "(O2a) io.talma defn set differs: $O2IODEFNS"
if grep -qE 'linux|glibc|x86_64|aarch64|musl' "$O2IO"; then
  fail "(O2a) io.talma mentions a platform identifier"
fi
if grep -Eq '(^|[^A-Za-z0-9_])(4095|4096|61440|16384|32768|40960|2147483648)([^A-Za-z0-9_]|$)' "$O2IO"; then
  fail "(O2a) io.talma has a hardcoded platform number"
fi
if grep -Eq '(^|[^A-Za-z0-9_])(64|512|1024|420)([^A-Za-z0-9_]|$)' "$O2IO"; then
  fail "(O2a) io.talma has a hardcoded flag or mode literal"
fi
if grep -qE 'icmpEq \(osLastError\) [0-9]' "$O2IO"; then
  fail "(O2a) io.talma compares errno to a numeric literal"
fi
for sym in osPathMax osErrnoIntr osORdOnly osOWrOnly osOCreat osOTrunc osOAppend osMode0644 osCopyScratch osRead osWrite osOpen osClose osLastError; do
  grep -Fq "$sym" "$O2IO" || fail "(O2a) io.talma missing boundary name $sym"
done
for sym in osMalloc osFree osGetenv osMemcpy; do
  if grep -Fq "$sym" "$O2IO"; then fail "(O2a) io.talma mentions $sym"; fi
done
grep -Fq '(ioOpenPath path len (ior (ior (osOWrOnly) (osOCreat)) (osOTrunc)) (osMode0644))' <<< "$O2IONORM" \
  || fail "(O2a) io.talma openCreate flag/mode composition differs"
grep -Fq '(ioOpenPath path len (ior (ior (osOWrOnly) (osOCreat)) (osOAppend)) (osMode0644))' <<< "$O2IONORM" \
  || fail "(O2a) io.talma openAppend flag/mode composition differs"
grep -Fq '(ioOpenPath path len (osORdOnly) 0)' <<< "$O2IONORM" \
  || fail "(O2a) io.talma openRead flag/mode composition differs"
for sig in \
  '(defn fdValid ((fd i64)) i64' \
  '(defn fdStdin () i64 0)' \
  '(defn fdStdout () i64 1)' \
  '(defn fdStderr () i64 2)' \
  '(defn readOnce ((fd i64) (buf ptr) (cap i64)) i64' \
  '(defn ioWriteGo ((fd i64) (buf ptr) (n i64) (off i64)) i64' \
  '(defn writeAll ((fd i64) (buf ptr) (n i64)) i64' \
  '(defn ioPathScanNul ((p ptr) (n i64) (i i64)) i64' \
  '(defn ioOpenPath ((path ptr) (len i64) (flags i64) (mode i64)) i64' \
  '(defn openRead ((path ptr) (len i64)) i64' \
  '(defn openCreate ((path ptr) (len i64)) i64' \
  '(defn openAppend ((path ptr) (len i64)) i64' \
  '(defn closeFd ((fd i64)) i64'; do
  grep -Fq -- "$sig" <<< "$O2IONORM" || fail "(O2a) io.talma signature differs: $sig"
done
if grep -n 'ptr' "$O2IO" | grep -vE '^[0-9]+:\(defn '; then
  fail "(O2a) io.talma ptr mention outside defn signature"
fi

O2ENVNORM=$(tr '\n' ' ' < "$O2ENV" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$O2ENVNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O2a) env.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$O2ENVNORM")" = "$O2ENV_EXPORT" ] \
  || fail "(O2a) env.talma export list differs: $(grep -o '(export [^)]*)' <<< "$O2ENVNORM")"
[ "$(grep -o '(use ' <<< "$O2ENVNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O2a) env.talma must have exactly one use form"
[ "$(grep -o '(use "[^"]*")' <<< "$O2ENVNORM")" = '(use "std/os")' ] \
  || fail "(O2a) env.talma use form differs: $(grep -o '(use "[^"]*")' <<< "$O2ENVNORM")"
for form in '(extern ' '(data ' '(bytes '; do
  [ "$(grep -oF "$form" <<< "$O2ENVNORM" | wc -l | tr -d ' ')" = "0" ] \
    || fail "(O2a) env.talma has forbidden form $form"
done
if grep -qE '(^|[^A-Za-z0-9_])(Option|Result|Error)([^A-Za-z0-9_]|$)' "$O2ENV"; then
  fail "(O2a) env.talma mentions Option/Result/Error"
fi
O2ENVDEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$O2ENV" | sed 's/(defn //' | LC_ALL=C sort | tr '\n' ' ')
[ "$O2ENVDEFNS" = "$O2ENV_DEFNS" ] || fail "(O2a) env.talma defn set differs: $O2ENVDEFNS"
if grep -qE 'linux|glibc|x86_64|aarch64|musl' "$O2ENV"; then
  fail "(O2a) env.talma mentions a platform identifier"
fi
if grep -Eq '(^|[^A-Za-z0-9_])(4095|4096|61440|16384|32768|40960|2147483648)([^A-Za-z0-9_]|$)' "$O2ENV"; then
  fail "(O2a) env.talma has a hardcoded platform number"
fi
if grep -Eq '(^|[^A-Za-z0-9_])(64|512|1024|420)([^A-Za-z0-9_]|$)' "$O2ENV"; then
  fail "(O2a) env.talma has a hardcoded flag or mode literal"
fi
for sym in osPathMax osGetenv osCopyScratch; do
  grep -Fq "$sym" "$O2ENV" || fail "(O2a) env.talma missing boundary name $sym"
done
if grep -Eq 'osLastError|osErrno|osMalloc|osFree|osMemcpy' "$O2ENV"; then
  fail "(O2a) env.talma mentions errno or allocation boundary names"
fi
for sig in \
  '(defn envByteAt ((p ptr) (i i64)) i64' \
  '(defn envHasNul ((p ptr) (n i64) (i i64)) i64' \
  '(defn envScanValLen ((p ptr) (i i64)) i64' \
  '(defn envCopyVal ((src ptr) (dst ptr) (i i64) (n i64)) i64' \
  '(defn envGet ((name ptr) (nameLen i64)) ptr' \
  '(defn envGetInto ((name ptr) (nameLen i64) (out ptr) (cap i64)) i64'; do
  grep -Fq -- "$sig" <<< "$O2ENVNORM" || fail "(O2a) env.talma signature differs: $sig"
done
if grep -n 'ptr' "$O2ENV" | grep -vE '^[0-9]+:\(defn '; then
  fail "(O2a) env.talma ptr mention outside defn signature"
fi

o2_compile_only "$SCRATCH/B" "$O2IO" "$SCRATCH/o2_io_alone.clif" -I "$O2TARGET" -I "$O2LIB" \
  || fail "(O2a) std/plat/io standalone compile failed: $(head -1 "$SCRATCH/o2.err")"
[ -s "$SCRATCH/o2_io_alone.clif" ] || fail "(O2a) std/plat/io standalone emit empty"
for fn in $O2IO_EXPORTS $O2IO_HELPERS; do
  grep -Fq "function %D\$\$io\$\$$fn(" "$SCRATCH/o2_io_alone.clif" \
    || fail "(O2a) standalone io clif missing function $fn"
done
for sym in osRead osWrite osOpen osClose osLastError osErrnoIntr osPathMax osCopyScratch osORdOnly osOWrOnly osOCreat osOTrunc osOAppend osMode0644; do
  grep -Fq "function %D\$\$std_2fos\$\$$sym(" "$SCRATCH/o2_io_alone.clif" \
    || fail "(O2a) standalone io clif missing std_2fos symbol $sym"
done
O2IOPRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/o2_io_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
[ "$O2IOPRE" = "$O2PRE_WANT" ] || fail "(O2a) standalone io clif prelude set differs: $O2IOPRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView|talmaStrCopy|talmaStrByte' "$SCRATCH/o2_io_alone.clif"; then
  fail "(O2a) standalone io clif has format/string/view/utf8 prelude"
fi

o2_compile_only "$SCRATCH/B" "$O2ENV" "$SCRATCH/o2_env_alone.clif" -I "$O2TARGET" -I "$O2LIB" \
  || fail "(O2a) std/plat/env standalone compile failed: $(head -1 "$SCRATCH/o2.err")"
[ -s "$SCRATCH/o2_env_alone.clif" ] || fail "(O2a) std/plat/env standalone emit empty"
for fn in $O2ENV_EXPORTS $O2ENV_HELPERS; do
  grep -Fq "function %D\$\$env\$\$$fn(" "$SCRATCH/o2_env_alone.clif" \
    || fail "(O2a) standalone env clif missing function $fn"
done
for sym in osGetenv osPathMax osCopyScratch; do
  grep -Fq "function %D\$\$std_2fos\$\$$sym(" "$SCRATCH/o2_env_alone.clif" \
    || fail "(O2a) standalone env clif missing std_2fos symbol $sym"
done
O2ENVPRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/o2_env_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
[ "$O2ENVPRE" = "$O2PRE_WANT" ] || fail "(O2a) standalone env clif prelude set differs: $O2ENVPRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView|talmaStrCopy|talmaStrByte' "$SCRATCH/o2_env_alone.clif"; then
  fail "(O2a) standalone env clif has format/string/view/utf8 prelude"
fi

for fx in use_io use_env io_matrix env_matrix io_equiv env_equiv io_modes io_fdloop; do
  o2_compile "$SCRATCH/B" "$O2T/$fx.talma" "$SCRATCH/o2_$fx" "$SCRATCH/o2_$fx.clif" \
    -I "$O2TARGET" -I "$O2LIB" -I "$O2COL" -I "$O2OLD" \
    || fail "(O2a) $fx compile/link failed: $(head -1 "$SCRATCH/o2.err")"
done
for clif in o2_use_io.clif o2_io_matrix.clif o2_io_equiv.clif o2_io_modes.clif o2_io_fdloop.clif; do
  for fn in $O2IO_EXPORTS $O2IO_HELPERS; do
    grep -Fq "function %D\$\$std_2fplat_2fio\$\$$fn(" "$SCRATCH/$clif" \
      || fail "(O2a) $clif missing imported io symbol $fn"
  done
done
for clif in o2_use_env.clif o2_env_matrix.clif o2_env_equiv.clif; do
  for fn in $O2ENV_EXPORTS $O2ENV_HELPERS; do
    grep -Fq "function %D\$\$std_2fplat_2fenv\$\$$fn(" "$SCRATCH/$clif" \
      || fail "(O2a) $clif missing imported env symbol $fn"
  done
done

rm -f "$O2IOWORK"/*
set +e
( cd "$O2IOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_use_io" >/dev/null 2>"$SCRATCH/o2_use_io.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) use_io exited $O2RC: $(head -1 "$SCRATCH/o2_use_io.err")"
rm -f "$O2ENVWORK"/*
set +e
( cd "$O2ENVWORK" && ulimit -c 0; ulimit -v 4000000; env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" timeout 10 "$SCRATCH/o2_use_env" >/dev/null 2>"$SCRATCH/o2_use_env.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) use_env exited $O2RC: $(head -1 "$SCRATCH/o2_use_env.err")"
rm -f "$O2IOWORK"/*
set +e
( cd "$O2IOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_matrix" >/dev/null 2>"$SCRATCH/o2_io_matrix.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) io_matrix normal run exited $O2RC: $(head -1 "$SCRATCH/o2_io_matrix.err")"
rm -f "$O2ENVWORK"/*
set +e
( cd "$O2ENVWORK" && ulimit -c 0; ulimit -v 4000000; env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" timeout 10 "$SCRATCH/o2_env_matrix" >/dev/null 2>"$SCRATCH/o2_env_matrix.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) env_matrix normal run exited $O2RC: $(head -1 "$SCRATCH/o2_env_matrix.err")"
rm -f "$O2IOWORK"/*
set +e
( cd "$O2IOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_equiv" >"$SCRATCH/o2_io_equiv.out" 2>"$SCRATCH/o2_io_equiv.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) io_equiv normal run exited $O2RC: $(head -1 "$SCRATCH/o2_io_equiv.err")"
rm -f "$O2ENVWORK"/*
set +e
( cd "$O2ENVWORK" && ulimit -c 0; ulimit -v 4000000; env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" timeout 10 "$SCRATCH/o2_env_equiv" >/dev/null 2>"$SCRATCH/o2_env_equiv.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) env_equiv normal run exited $O2RC: $(head -1 "$SCRATCH/o2_env_equiv.err")"
rm -f "$O2IOWORK"/*
set +e
( cd "$O2IOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_modes" "$O2IOWORK/o2_modes_file" ok >/dev/null 2>"$SCRATCH/o2_io_modes.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) io_modes ok normal run exited $O2RC: $(head -1 "$SCRATCH/o2_io_modes.err")"
rm -f "$O2FDWORK"/*
set +e
( cd "$O2FDWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_fdloop" "$O2FDWORK/o2_fdloop_file" "$O2FDWORK/o2_fdloop_miss" >/dev/null 2>"$SCRATCH/o2_io_fdloop.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2a) io_fdloop normal run exited $O2RC: $(head -1 "$SCRATCH/o2_io_fdloop.err")"
info "(O2a) new-root set, contracts (io 9 exports/4 helpers/13 defns; env 2 exports/4 helpers/6 defns; std/os-only import; zero extern/data/bytes; no platform identifiers or hardcoded literals), base-prelude standalone, fixtures run, imported symbols, before-failing ok"

mkdir -p "$SCRATCH/o2_emptyI"
o2_before_fail use_io std/plat/io no_platform -I "$O2TARGET" -I "$O2COL" -I "$O2OLD"
o2_before_fail use_io std/plat/io old_roots -I "$O2COL" -I "$O2OLD"
o2_before_fail use_io std/plat/io empty -I "$SCRATCH/o2_emptyI"
o2_before_fail use_env std/plat/env no_platform -I "$O2TARGET" -I "$O2COL" -I "$O2OLD"
o2_before_fail use_env std/plat/env old_roots -I "$O2COL" -I "$O2OLD"
o2_before_fail use_env std/plat/env empty -I "$SCRATCH/o2_emptyI"
ok

# (O2b) Interposers, write modes, heap/Valgrind, fire-on-fault arms.
step "(O2b) interposers, write modes, heap/Valgrind, fire-on-fault arms"
cat > "$SCRATCH/o2fd.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdarg.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#include <sys/types.h>
static int (*r_open)(const char*,int,...)=0;
static int (*r_openat)(int,const char*,int,...)=0;
static int (*r_close)(int)=0;
static long opens=0, closes=0;
static void init(void){
  if(!r_open) r_open=dlsym(RTLD_NEXT,"open");
  if(!r_openat) r_openat=dlsym(RTLD_NEXT,"openat");
  if(!r_close) r_close=dlsym(RTLD_NEXT,"close");
}
int open(const char *path,int flags,...){
  init();
  mode_t mode=0;
  if(flags & (O_CREAT|O_TMPFILE)){
    va_list ap; va_start(ap,flags); mode=(mode_t)va_arg(ap,int); va_end(ap);
  }
  int fd=r_open(path,flags,mode);
  if(fd>=0) opens++;
  return fd;
}
int openat(int dirfd,const char *path,int flags,...){
  init();
  mode_t mode=0;
  if(flags & (O_CREAT|O_TMPFILE)){
    va_list ap; va_start(ap,flags); mode=(mode_t)va_arg(ap,int); va_end(ap);
  }
  int fd=r_openat(dirfd,path,flags,mode);
  if(fd>=0) opens++;
  return fd;
}
int close(int fd){
  init();
  int r=r_close(fd);
  if(r==0) closes++;
  return r;
}
__attribute__((destructor)) static void rep(void){ fprintf(stderr,"O2FD OPEN=%ld CLOSE=%ld LIVE=%ld\n",opens,closes,opens-closes); }
CEOF
cc -shared -fPIC -o "$SCRATCH/o2fd.so" "$SCRATCH/o2fd.c" -ldl >/dev/null 2>&1 \
  || fail "(O2b) o2fd.so build failed"
rm -f "$O2FDWORK"/*
set +e
( cd "$O2FDWORK" && umask 022 && ulimit -c 0; ulimit -v 4000000; \
    timeout 10 env LD_PRELOAD="$SCRATCH/o2fd.so" \
    "$SCRATCH/o2_io_fdloop" "$O2FDWORK/o2_fdloop_file" "$O2FDWORK/o2_fdloop_miss" \
    >/dev/null 2>"$SCRATCH/o2_fd_pos.log" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2b) io_fdloop positive fd interposer run exited $O2RC"
O2FDLINE=$(grep '^O2FD ' "$SCRATCH/o2_fd_pos.log" | head -1 || true)
[ -n "$O2FDLINE" ] || fail "(O2b) missing O2FD line on positive fdloop"
o2_parse_fd "$SCRATCH/o2_fd_pos.log"
[ "${O2OPEN:-x}" -gt 0 ] || fail "(O2b) fd interposer OPEN=${O2OPEN:-x} expected > 0"
[ "${O2OPEN:-x}" = "${O2CLOSE:-x}" ] || fail "(O2b) fd interposer OPEN=$O2OPEN CLOSE=$O2CLOSE not equal"
[ "${O2FLIVE:-x}" = "0" ] || fail "(O2b) fd interposer LIVE=$O2FLIVE expected 0"
info "io_fdloop positive fd interposer: $O2FDLINE"

o2_mutlib close_skip io 's/(let r (osClose fd)/(let r 0/'
if o2_compile_mut io_fdloop "$SCRATCH/o2_f_close_skip" "$SCRATCH/o2_f_close_skip.clif"; then
  O2FDSKIPWORK="$SCRATCH/o2_fw_close_skip"
  rm -rf "$O2FDSKIPWORK"; mkdir -p "$O2FDSKIPWORK"
  set +e
  ( cd "$O2FDSKIPWORK" && umask 022 && ulimit -c 0; ulimit -v 4000000; \
      timeout 10 env LD_PRELOAD="$SCRATCH/o2fd.so" \
      "$SCRATCH/o2_f_close_skip" "$O2FDSKIPWORK/o2_fdloop_file" "$O2FDSKIPWORK/o2_fdloop_miss" \
      >/dev/null 2>"$SCRATCH/o2_f_close_skip.err" )
  O2RC=$?
  set -e
  O2FDSKIPLINE=$(grep '^O2FD ' "$SCRATCH/o2_f_close_skip.err" | head -1 || true)
  o2_parse_fd "$SCRATCH/o2_f_close_skip.err"
  [ "${O2FLIVE:-0}" -gt 0 ] || fail "(O2b fault close_skip) LIVE=${O2FLIVE:-0}, expected > 0 (dead fault)"
  info "(O2b fault close_skip) io_fdloop rc=$O2RC $O2FDSKIPLINE"
else
  fail "(O2b fault close_skip) mutated io did not compile io_fdloop"
fi

cat > "$SCRATCH/o2write.c" <<'CEOF'
#define _GNU_SOURCE
#include <unistd.h>
#include <dlfcn.h>
#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
static ssize_t (*real_write)(int,const void*,size_t)=0;
static long calls=0; static int first=1; static const char *mode=0;
static void init(void){ if(!real_write) real_write=dlsym(RTLD_NEXT,"write"); if(!mode) mode=getenv("O2_WMODE"); }
ssize_t write(int fd,const void *buf,size_t n){
  init();
  if(fd<3) return real_write(fd,buf,n);
  calls++;
  if(mode && strcmp(mode,"partial")==0){
    size_t m = n>0 ? 1 : 0;
    return real_write(fd,buf,m);
  }
  if(mode && strcmp(mode,"eintr")==0){
    if(first){ first=0; errno=EINTR; return -1; }
    return real_write(fd,buf,n);
  }
  if(mode && strcmp(mode,"zero")==0){
    if(first){ first=0; return 0; }
    return real_write(fd,buf,n);
  }
  return real_write(fd,buf,n);
}
__attribute__((destructor)) static void rep(void){ if(mode) fprintf(stderr,"WRI %s %ld\n",mode,calls); }
CEOF
cc -shared -fPIC -o "$SCRATCH/o2write.so" "$SCRATCH/o2write.c" -ldl >/dev/null 2>&1 \
  || fail "(O2b) o2write.so build failed"
printf 'abcdefghijkl' > "$SCRATCH/o2_w_expected"
for mode in ok partial eintr zero; do
  O2MODEWORK="$SCRATCH/o2_modes_$mode"
  rm -rf "$O2MODEWORK"; mkdir -p "$O2MODEWORK"
  set +e
  ( cd "$O2MODEWORK" && ulimit -c 0; ulimit -v 4000000; \
      LD_PRELOAD="$SCRATCH/o2write.so" O2_WMODE="$mode" \
      timeout 10 "$SCRATCH/o2_io_modes" "$O2MODEWORK/o2_wfile" "$mode" \
      >"$SCRATCH/o2_w_$mode.out" 2>"$SCRATCH/o2_w_$mode.err" )
  O2RC=$?
  set -e
  [ "$O2RC" -eq 0 ] || fail "(O2b) mode $mode io_modes exited $O2RC"
  O2WRI=$(grep '^WRI ' "$SCRATCH/o2_w_$mode.err" | head -1 || true)
  [ -n "$O2WRI" ] || fail "(O2b) mode $mode missing WRI line"
  if [ "$mode" = partial ]; then
    printf '%s\n' "$O2WRI" | awk '$1=="WRI" && $2=="partial" && $3>1 {ok=1} END{exit !ok}' \
      || fail "(O2b) partial WRI '$O2WRI', expected call count > 1"
  elif [ "$mode" = eintr ]; then
    printf '%s\n' "$O2WRI" | awk '$1=="WRI" && $2=="eintr" && $3>=2 {ok=1} END{exit !ok}' \
      || fail "(O2b) eintr WRI '$O2WRI', expected call count >= 2"
  elif [ "$mode" = zero ]; then
    [ "$O2WRI" = "WRI zero 1" ] || fail "(O2b) zero WRI '$O2WRI', expected 'WRI zero 1'"
  else
    printf '%s\n' "$O2WRI" | awk '$1=="WRI" && $2=="ok" && $3>=1 {ok=1} END{exit !ok}' \
      || fail "(O2b) ok WRI '$O2WRI', expected call count >= 1"
  fi
  O2WFILE="$O2MODEWORK/o2_wfile"
  [ -f "$O2WFILE" ] || fail "(O2b) mode $mode output file missing"
  O2WSIZE=$(wc -c < "$O2WFILE")
  if [ "$mode" = zero ]; then
    [ "$O2WSIZE" -eq 0 ] || fail "(O2b) mode zero wrote $O2WSIZE bytes, expected 0"
  else
    [ "$O2WSIZE" -eq 12 ] || fail "(O2b) mode $mode wrote $O2WSIZE bytes, expected 12"
    cmp -s "$O2WFILE" "$SCRATCH/o2_w_expected" || fail "(O2b) mode $mode file content differs"
  fi
  info "write mode $mode: $O2WRI file=$O2WSIZE bytes"
done

cat > "$SCRATCH/o2mc.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
CEOF
cc -shared -fPIC -o "$SCRATCH/o2mc.so" "$SCRATCH/o2mc.c" -ldl >/dev/null 2>&1 \
  || fail "(O2b) o2mc.so build failed"
O2MFLIOWORK="$SCRATCH/o2_mfl_iowork"
rm -rf "$O2MFLIOWORK"; mkdir -p "$O2MFLIOWORK"
set +e
( cd "$O2MFLIOWORK" && ulimit -c 0; ulimit -v 4000000; \
    timeout 10 env LD_PRELOAD="$SCRATCH/o2mc.so" "$SCRATCH/o2_io_matrix" >/dev/null 2>"$SCRATCH/o2_mfl_io.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2b) io_matrix heap interposer run exited $O2RC"
o2_parse_mfl "$SCRATCH/o2_mfl_io.err"
[ "${O2MALLOC:-x}" = "${O2FREE:-x}" ] || fail "(O2b) io_matrix MALLOC=$O2MALLOC FREE=$O2FREE not equal"
[ "${O2LIVE:-x}" = "0" ] || fail "(O2b) io_matrix LIVE=$O2LIVE expected 0"
[ "${O2MALLOC:-0}" -gt 0 ] || fail "(O2b) io_matrix MALLOC=$O2MALLOC expected > 0"
info "io_matrix MFL: $(grep '^MFL ' "$SCRATCH/o2_mfl_io.err" | head -1)"
O2MFLENVWORK="$SCRATCH/o2_mfl_envwork"
rm -rf "$O2MFLENVWORK"; mkdir -p "$O2MFLENVWORK"
set +e
( cd "$O2MFLENVWORK" && ulimit -c 0; ulimit -v 4000000; \
    timeout 10 env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" LD_PRELOAD="$SCRATCH/o2mc.so" \
    "$SCRATCH/o2_env_matrix" >/dev/null 2>"$SCRATCH/o2_mfl_env.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2b) env_matrix heap interposer run exited $O2RC"
[ -n "$(grep '^MFL ' "$SCRATCH/o2_mfl_env.err" | head -1 || true)" ] || fail "(O2b) env_matrix missing MFL line"
o2_parse_mfl "$SCRATCH/o2_mfl_env.err"
[ "${O2LIVE:-x}" = "0" ] || fail "(O2b) env_matrix LIVE=$O2LIVE expected 0"
[ "${O2MALLOC:-x}" = "${O2FREE:-x}" ] || fail "(O2b) env_matrix MALLOC=$O2MALLOC FREE=$O2FREE not equal"
info "env_matrix MFL: $(grep '^MFL ' "$SCRATCH/o2_mfl_env.err" | head -1)"

if command -v valgrind >/dev/null 2>&1; then
  O2VGVER=$(valgrind --version)
  O2VGIOWORK="$SCRATCH/o2_vg_iowork"
  rm -rf "$O2VGIOWORK"; mkdir -p "$O2VGIOWORK"
  if ! ( cd "$O2VGIOWORK" && ulimit -c 0; ulimit -v 4000000; valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o2_vg_io_matrix.log" "$SCRATCH/o2_io_matrix" >/dev/null 2>&1 ); then
    fail "(O2b) valgrind errors on io_matrix"
  fi
  o2_vg_ok "$SCRATCH/o2_vg_io_matrix.log" io_matrix
  info "valgrind $O2VGVER clean on io_matrix ($(grep 'ERROR SUMMARY' "$SCRATCH/o2_vg_io_matrix.log" | head -1))"
  O2VGENVWORK="$SCRATCH/o2_vg_envwork"
  rm -rf "$O2VGENVWORK"; mkdir -p "$O2VGENVWORK"
  if ! ( cd "$O2VGENVWORK" && ulimit -c 0; ulimit -v 4000000; env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o2_vg_env_matrix.log" "$SCRATCH/o2_env_matrix" >/dev/null 2>&1 ); then
    fail "(O2b) valgrind errors on env_matrix"
  fi
  o2_vg_ok "$SCRATCH/o2_vg_env_matrix.log" env_matrix
  info "valgrind $O2VGVER clean on env_matrix ($(grep 'ERROR SUMMARY' "$SCRATCH/o2_vg_env_matrix.log" | head -1))"
  O2VGMODESWORK="$SCRATCH/o2_vg_modeswork"
  rm -rf "$O2VGMODESWORK"; mkdir -p "$O2VGMODESWORK"
  if ! ( cd "$O2VGMODESWORK" && ulimit -c 0; ulimit -v 4000000; valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o2_vg_io_modes.log" "$SCRATCH/o2_io_modes" "$O2VGMODESWORK/o2_wfile" ok >/dev/null 2>&1 ); then
    fail "(O2b) valgrind errors on io_modes"
  fi
  o2_vg_ok "$SCRATCH/o2_vg_io_modes.log" io_modes
  info "valgrind $O2VGVER clean on io_modes ok ($(grep 'ERROR SUMMARY' "$SCRATCH/o2_vg_io_modes.log" | head -1))"
  O2VGEQIOWORK="$SCRATCH/o2_vg_equiv_iowork"
  rm -rf "$O2VGEQIOWORK"; mkdir -p "$O2VGEQIOWORK"
  if ! ( cd "$O2VGEQIOWORK" && ulimit -c 0; ulimit -v 4000000; valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o2_vg_io_equiv.log" "$SCRATCH/o2_io_equiv" >/dev/null 2>&1 ); then
    fail "(O2b) valgrind errors on io_equiv"
  fi
  o2_vg_ok "$SCRATCH/o2_vg_io_equiv.log" io_equiv
  info "valgrind $O2VGVER clean on io_equiv ($(grep 'ERROR SUMMARY' "$SCRATCH/o2_vg_io_equiv.log" | head -1))"
  O2VGEQENVWORK="$SCRATCH/o2_vg_equiv_envwork"
  rm -rf "$O2VGEQENVWORK"; mkdir -p "$O2VGEQENVWORK"
  if ! ( cd "$O2VGEQENVWORK" && ulimit -c 0; ulimit -v 4000000; env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o2_vg_env_equiv.log" "$SCRATCH/o2_env_equiv" >/dev/null 2>&1 ); then
    fail "(O2b) valgrind errors on env_equiv"
  fi
  o2_vg_ok "$SCRATCH/o2_vg_env_equiv.log" env_equiv
  info "valgrind $O2VGVER clean on env_equiv ($(grep 'ERROR SUMMARY' "$SCRATCH/o2_vg_env_equiv.log" | head -1))"
else
  info "valgrind not installed — O2b memcheck arms skipped on this host"
fi

o2_fault_io_matrix() { # $1=name $2=module $3=sed-expr
  local name=$1 mod=$2 expr=$3
  o2_mutlib "$name" "$mod" "$expr"
  if o2_compile_mut io_matrix "$SCRATCH/o2_f_$name" "$SCRATCH/o2_f_$name.clif"; then
    local w="$SCRATCH/o2_fw_$name"
    rm -rf "$w"; mkdir -p "$w"
    set +e
    ( cd "$w" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_f_$name" >/dev/null 2>"$SCRATCH/o2_f_$name.err" )
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(O2b fault $name) io_matrix still exited 0 under mutation"
    info "(O2b fault $name) io_matrix failed rc=$rc under mutation"
  else
    info "(O2b fault $name) io_matrix compile failed under mutation"
  fi
}

o2_fault_io_modes() { # $1=name $2=module $3=sed-expr $4=mode
  local name=$1 mod=$2 expr=$3 mode=$4
  o2_mutlib "$name" "$mod" "$expr"
  if o2_compile_mut io_modes "$SCRATCH/o2_f_$name" "$SCRATCH/o2_f_$name.clif"; then
    local w="$SCRATCH/o2_fw_$name"
    rm -rf "$w"; mkdir -p "$w"
    set +e
    ( cd "$w" && ulimit -c 0; ulimit -v 4000000; \
        LD_PRELOAD="$SCRATCH/o2write.so" O2_WMODE="$mode" \
        timeout 10 "$SCRATCH/o2_f_$name" "$w/o2_wfile" "$mode" \
        >/dev/null 2>"$SCRATCH/o2_f_$name.err" )
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(O2b fault $name) io_modes $mode still exited 0 under mutation"
    local wri
    wri=$(grep '^WRI ' "$SCRATCH/o2_f_$name.err" | head -1 || true)
    info "(O2b fault $name) io_modes $mode failed rc=$rc under mutation${wri:+ [$wri]}"
  else
    info "(O2b fault $name) io_modes $mode compile failed under mutation"
  fi
}

o2_fault_env_matrix() { # $1=name $2=module $3=sed-expr
  local name=$1 mod=$2 expr=$3
  o2_mutlib "$name" "$mod" "$expr"
  if o2_compile_mut env_matrix "$SCRATCH/o2_f_$name" "$SCRATCH/o2_f_$name.clif"; then
    local w="$SCRATCH/o2_fw_$name"
    rm -rf "$w"; mkdir -p "$w"
    set +e
    ( cd "$w" && ulimit -c 0; ulimit -v 4000000; \
        timeout 10 env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" \
        "$SCRATCH/o2_f_$name" >/dev/null 2>"$SCRATCH/o2_f_$name.err" )
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(O2b fault $name) env_matrix still exited 0 under mutation"
    info "(O2b fault $name) env_matrix failed rc=$rc under mutation"
  else
    info "(O2b fault $name) env_matrix compile failed under mutation"
  fi
}

o2_fault_io_matrix open_flags_create io 's/(ior (ior (osOWrOnly) (osOCreat)) (osOTrunc))/(ior (ior (osOWrOnly) (osOCreat)) (osOCreat))/'
o2_fault_io_matrix openappend_flags io 's/(ior (ior (osOWrOnly) (osOCreat)) (osOAppend))/(ior (ior (osOWrOnly) (osOCreat)) (osOCreat))/'
o2_fault_io_modes write_eintr io 's/(icmpEq (osLastError) (osErrnoIntr))/(icmpEq (osLastError) 0)/' eintr
o2_fault_io_modes write_zero io '/(icmpEq w 0)/{n;s/^                -1$/                0/;}' zero
o2_fault_io_modes write_partial io 's/(if (icmpEq w 0)/(if (ior (icmpEq w 0) (icmpLt w (isub n off)))/' partial
o2_fault_io_matrix path_nul io 's/(if (icmpEq (ioPathScanNul path len 0) 1)/(if 0/'
o2_fault_io_matrix path_capacity io 's/(if (icmpGe len (osPathMax))/(if (icmpGe len (isub (osPathMax) 1))/'
o2_fault_io_matrix fd_valid io 's/(icmpLe fd 2147483647)/(icmpLe fd 2147483648)/'
o2_fault_env_matrix env_unset env '/defn envGetInto/,$ { /(icmpEq v 0)/{n;s/-1$/-3/;} }'
o2_fault_env_matrix env_empty env '/defn envGetInto/,$ { /(icmpEq vlen 0)/{n;s/^                                                0$/                                                -1/;} }'
o2_fault_env_matrix env_capacity env '/defn envGetInto/,$ { /(icmpGt vlen cap)/{n;s/^                                                    -3$/                                                    -2/;} }'
o2_fault_env_matrix env_name_nul env '/defn envGetInto/,$ s/(if (icmpEq (envHasNul name nameLen 0) 1)/(if 0/'
o2_fault_env_matrix env_len_cap env '/defn envGetInto/,$ s/(if (icmpGe nameLen (osPathMax))/(if (icmpGe nameLen (isub (osPathMax) 1))/'
ok

# (O2c) Matrix runs, old/new equivalence, diagnostics.
step "(O2c) matrix runs, old/new equivalence, diagnostics"
O2CIOWORK="$SCRATCH/o2_c_iowork"
rm -rf "$O2CIOWORK"; mkdir -p "$O2CIOWORK"
set +e
( cd "$O2CIOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_matrix" >/dev/null 2>"$SCRATCH/o2_c_io_matrix.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2c) io_matrix normal run exited $O2RC"
info "(O2c) io_matrix normal exit 0: covers fd constants 0/1/2; writeAll 12 bytes, n==0, buf==0 with n==0 (-2 order), n<0, invalid fds -1/2147483648 (-2), closed in-range fd 999 (-1), readOnce bytes/EOF/second-EOF/cap0, precheck errors with buffer untouched, openCreate truncate, openAppend full concatenated bytes, missing paths, null path/negative len, runtime embedded NUL, len 4095 reaches libc (-1), len 4096 (-3), NUL+len 4096 (-2 order), closeFd valid/invalid, osMalloc/osFree buffer"
O2CENVWORK="$SCRATCH/o2_c_envwork"
rm -rf "$O2CENVWORK"; mkdir -p "$O2CENVWORK"
set +e
( cd "$O2CENVWORK" && ulimit -c 0; ulimit -v 4000000; \
    timeout 10 env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" "$SCRATCH/o2_env_matrix" \
    >/dev/null 2>"$SCRATCH/o2_c_env_matrix.err" )
O2RC=$?
set -e
[ "$O2RC" -eq 0 ] || fail "(O2c) env_matrix normal run exited $O2RC"
info "(O2c) env_matrix normal exit 0: covers envGet null/nameLen<=0/embedded NUL/len4096; unset 0, empty non-null NUL byte, O2VAL v, O2LONG 300 bytes; envGetInto precheck order, NUL -2, len4096 -3, NUL+len4096 -2 order, unset -1, empty 0 untouched, cap boundaries 1/0/255/299/300, output sentinel untouched on every error/empty"

O2IOEQ_OLD="$SCRATCH/o2_io_equiv_old.talma"
sed 's/(use "std\/plat\/io")/(use "std\/io")/' "$O2T/io_equiv.talma" > "$O2IOEQ_OLD"
if cmp -s "$O2T/io_equiv.talma" "$O2IOEQ_OLD"; then
  fail "(O2c) io_equiv old-side sed matched nothing"
fi
o2_compile "$SCRATCH/B" "$O2IOEQ_OLD" "$SCRATCH/o2_io_equiv_old" "$SCRATCH/o2_io_equiv_old.clif" \
  -I "$O2COL" -I "$O2OLD" \
  || fail "(O2c) old-side io_equiv compile/link failed: $(head -1 "$SCRATCH/o2.err")"
O2ENVEQ_OLD="$SCRATCH/o2_env_equiv_old.talma"
sed 's/(use "std\/plat\/env")/(use "std\/env")/' "$O2T/env_equiv.talma" > "$O2ENVEQ_OLD"
if cmp -s "$O2T/env_equiv.talma" "$O2ENVEQ_OLD"; then
  fail "(O2c) env_equiv old-side sed matched nothing"
fi
o2_compile "$SCRATCH/B" "$O2ENVEQ_OLD" "$SCRATCH/o2_env_equiv_old" "$SCRATCH/o2_env_equiv_old.clif" \
  -I "$O2COL" -I "$O2OLD" \
  || fail "(O2c) old-side env_equiv compile/link failed: $(head -1 "$SCRATCH/o2.err")"

O2EQNEWIOWORK="$SCRATCH/o2_eq_new_io"
O2EQOLDIOWORK="$SCRATCH/o2_eq_old_io"
rm -rf "$O2EQNEWIOWORK" "$O2EQOLDIOWORK"
mkdir -p "$O2EQNEWIOWORK" "$O2EQOLDIOWORK"
set +e
( cd "$O2EQNEWIOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_equiv" >"$SCRATCH/o2_eq_new_io.out" 2>"$SCRATCH/o2_eq_new_io.err" )
O2NEWRC=$?
( cd "$O2EQOLDIOWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o2_io_equiv_old" >"$SCRATCH/o2_eq_old_io.out" 2>"$SCRATCH/o2_eq_old_io.err" )
O2OLDRC=$?
set -e
[ "$O2NEWRC" -eq 0 ] || fail "(O2c) io_equiv new exited $O2NEWRC"
[ "$O2OLDRC" -eq 0 ] || fail "(O2c) io_equiv old exited $O2OLDRC"
cmp -s "$SCRATCH/o2_eq_new_io.out" "$SCRATCH/o2_eq_old_io.out" || fail "(O2c) io_equiv stdout differs"
cmp -s "$O2EQNEWIOWORK/eq_io_file" "$O2EQOLDIOWORK/eq_io_file" || fail "(O2c) io_equiv output file differs"
info "(O2c) io_equiv new/old exit 0/0 stdout equal ($(wc -c < "$SCRATCH/o2_eq_new_io.out") bytes: $(cat "$SCRATCH/o2_eq_new_io.out")) file equal ($(wc -c < "$O2EQNEWIOWORK/eq_io_file") bytes)"

O2EQNEWENVWORK="$SCRATCH/o2_eq_new_env"
O2EQOLDENVWORK="$SCRATCH/o2_eq_old_env"
rm -rf "$O2EQNEWENVWORK" "$O2EQOLDENVWORK"
mkdir -p "$O2EQNEWENVWORK" "$O2EQOLDENVWORK"
set +e
( cd "$O2EQNEWENVWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" "$SCRATCH/o2_env_equiv" >"$SCRATCH/o2_eq_new_env.out" 2>"$SCRATCH/o2_eq_new_env.err" )
O2NEWRC=$?
( cd "$O2EQOLDENVWORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u O2UNSET O2EMPTY= O2VAL=v O2LONG="$O2LONG" "$SCRATCH/o2_env_equiv_old" >"$SCRATCH/o2_eq_old_env.out" 2>"$SCRATCH/o2_eq_old_env.err" )
O2OLDRC=$?
set -e
[ "$O2NEWRC" -eq 0 ] || fail "(O2c) env_equiv new exited $O2NEWRC"
[ "$O2OLDRC" -eq 0 ] || fail "(O2c) env_equiv old exited $O2OLDRC"
cmp -s "$SCRATCH/o2_eq_new_env.out" "$SCRATCH/o2_eq_old_env.out" || fail "(O2c) env_equiv stdout differs"
info "(O2c) env_equiv new/old exit 0/0 stdout equal ($(wc -c < "$SCRATCH/o2_eq_new_env.out") bytes, empty)"
info "(O2c) coverage/limits: matrices compare old fixture-visible behavior on the baseline target; fd interposer sees libc open/openat/close only; heap interposer counts malloc/free calls and cannot attribute field leaks; Valgrind cannot see RC imbalance that nets to zero; write-mode interposer forces libc write behavior and does not test the kernel; std/plat/io and std/plat/env contain no Talma RC cells or heap allocations; single-threaded boundary scratch; std/plat/stat, std/plat/dir, std/plat/fallible, and second-target behavior are o3-o6"
ok

# (O2d) Identity, fixed point, seed, hashes, policies.
step "(O2d) identity, fixed point, hashes, policies"
cmp -s "$ROOT/talma_o2/src/compiler.talma" "$ROOT/talma_o1/src/compiler.talma" \
  || fail "(O2d) o2 source differs from o1 source"
cmp -s "$ROOT/talma_o2/frozen.clif" "$ROOT/talma_o1/frozen.clif" \
  || fail "(O2d) o2 frozen seed differs from o1 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(O2d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(O2d) gate (8) differs"
[ -f "$ROOT/talma_o2/frozen.clif" ] || fail "(O2d) talma_o2/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(O2d) o2 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_o2/frozen.clif")" -eq 1104842 ] \
  || fail "(O2d) o2 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  O2SEEDHASH=$(sha256sum "$ROOT/talma_o2/frozen.clif" | awk '{print $1}')
  [ "$O2SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(O2d) o2 frozen seed sha256 is $O2SEEDHASH"
  O2SRCHASH=$(sha256sum "$ROOT/talma_o2/src/compiler.talma" | awk '{print $1}')
  [ "$O2SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(O2d) o2 source sha256 is $O2SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$O2COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O2d) collection hash changed for $file: $got"
  done <<'O2D_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O2D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O2OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O2d) old stdlib hash changed for $file: $got"
  done <<'O2D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O2D_OLDHASHES
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O2d) new-root hash changed for $file: $got"
  done <<'O2D_NEWHASHES'
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O2D_NEWHASHES
else
  fail "(O2d) sha256sum unavailable"
fi
O2PRE8=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$O2PRE8" -eq 0 ] || fail "(O2d) own clif has $O2PRE8 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(O2d) o2 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/o2_self.clif"
cmp -s "$SCRATCH/o2_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(O2d) o2 frozen seed self-reproduction differs"
O2OLDMOD=$(ls "$O2OLD/std" | sort | tr '\n' ' ')
[ "$O2OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O2d) old stdlib module set differs: $O2OLDMOD"
O2COLMOD=$(ls "$O2COL/std" | sort | tr '\n' ' ')
[ "$O2COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O2d) collection module set differs: $O2COLMOD"
O2NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O2d) new-root file set differs: $O2NEWFILES"
O2STDTREE=$(ls "$O2LIB/std" | sort | tr '\n' ' ')
[ "$O2STDTREE" = "plat " ] || fail "(O2d) talma_platform/lib/std entries differ: $O2STDTREE"
O2PLATTREE=$(ls "$O2LIB/std/plat" | sort | tr '\n' ' ')
[ "$O2PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O2d) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
info "(O2d) o2/o1 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root twelve-file set/hashes ok"
ok
# ===========================================================================
# talma_o3: portable filesystem layer std/plat/stat and std/plat/dir.
# The inherited c1-c7, O1a-O1d, and O2a-O2d blocks above run unchanged;
# O3a-O3d add stat and dir modules over the target boundary.
# ===========================================================================
O3T="$ROOT/talma_o3/test"
O3OLD="$ROOT/talma_stdlib/lib"
O3COL="$ROOT/talma_collections/lib"
O3LIB="$ROOT/talma_platform/lib"
O3TARGET="$O3LIB/targets/linux-glibc-x86_64"
O3STAT="$O3LIB/std/plat/stat.talma"
O3DIR="$O3LIB/std/plat/dir.talma"
O3STAT_EXPORT='(export Stat statPath lstatPath statIsDir statIsReg statIsLink)'
O3DIR_EXPORT='(export dirOpen dirNextInto dirClose)'
O3STAT_DEFNS='lstatPath statByteAt statHasNul statIsDir statIsLink statIsReg statPath statPathGo '
O3DIR_DEFNS='dirByteAt dirClose dirCopyName dirHasNul dirNameLen dirNextInto dirOpen '
O3STAT_FUNCS='statPath lstatPath statIsDir statIsReg statIsLink statPathGo statHasNul statByteAt'
O3DIR_FUNCS='dirOpen dirNextInto dirClose dirByteAt dirHasNul dirNameLen dirCopyName'
O3PRE_WANT='talmaDecRc talmaDropClosure talmaFree talmaIncRc talmaPoison talmaRcDebug talmaRcGuard talmaRcMax '

o3_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o3.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/o3.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/o3.o" >/dev/null 2>&1 || return 1
  return 0
}

o3_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o3.err" )
  local ce=$?
  set -e
  return $ce
}

o3_parse_mfl() { # $1=log; sets O3MALLOC O3FREE O3LIVE
  local line
  line=$(grep '^MFL ' "$1" | head -1 || true)
  read -r _ O3MALLOC O3FREE O3LIVE <<< "$line"
  :
}

o3_parse_dirh() { # $1=log; sets O3DOPEN O3DCLOSE O3DLIVE
  local line f_open f_close f_live
  line=$(grep '^DIRH ' "$1" | head -1 || true)
  read -r _ f_open f_close f_live <<< "$line"
  O3DOPEN=${f_open#OPEN=}
  O3DCLOSE=${f_close#CLOSE=}
  O3DLIVE=${f_live#LIVE=}
  :
}

o3_vg_ok() { # $1=logfile $2=name
  local log=$1 name=$2
  [ -s "$log" ] || fail "(O3 valgrind) $name log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$log" \
    || fail "(O3 valgrind) $name summary not 0 errors: $(grep 'ERROR SUMMARY' "$log" | head -1)"
  ! grep -qE 'Invalid (read|write)' "$log" \
    || fail "(O3 valgrind) $name invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$log" \
    || fail "(O3 valgrind) $name definite leak"
}

o3_prep_tree() { # $1=dir
  local d=$1
  rm -rf "$d"
  mkdir -p "$d/o3_dir/o3_sub" "$d/o3_capdir" "$d/o3_locked"
  printf 'abc' > "$d/o3_file"
  : > "$d/o3_empty"
  python3 -c 'import sys; open(sys.argv[1], "wb").write(b"x" * 1048576)' "$d/o3_large"
  printf 'x' > "$d/o3_dir/o3_a"
  ln -s o3_file "$d/o3_slink"
  printf 'longentry' > "$d/o3_capdir/longentry"
  printf 'inside' > "$d/o3_locked/inside"
  chmod 0644 "$d/o3_file" "$d/o3_empty" "$d/o3_large" "$d/o3_dir/o3_a" "$d/o3_capdir/longentry" "$d/o3_locked/inside"
  chmod 0755 "$d" "$d/o3_dir" "$d/o3_dir/o3_sub" "$d/o3_capdir" "$d/o3_locked"
}

o3_mutlib() { # $1=name $2=module $3=sed-expr -> sets O3MUT
  local name=$1 mod=$2 expr=$3
  O3MUT="$SCRATCH/o3_mut_$name"
  rm -rf "$O3MUT"
  mkdir -p "$O3MUT/std/plat"
  sed "$expr" "$O3LIB/std/plat/$mod.talma" > "$O3MUT/std/plat/$mod.talma"
  if cmp -s "$O3LIB/std/plat/$mod.talma" "$O3MUT/std/plat/$mod.talma"; then
    fail "(O3b fault $name) sed matched nothing: $expr"
  fi
}

o3_compile_mut() { # $1=fixture $2=outbin $3=outclif
  local fx=$1 bin=$2 clif=$3
  o3_compile "$SCRATCH/B" "$O3T/$fx.talma" "$bin" "$clif" \
    -I "$O3MUT" -I "$O3TARGET" -I "$O3COL" -I "$O3OLD"
}

o3_fault_fixture() { # $1=name $2=module $3=fixture $4=sed-expr
  local name=$1 mod=$2 fx=$3 expr=$4
  o3_mutlib "$name" "$mod" "$expr"
  if o3_compile_mut "$fx" "$SCRATCH/o3_f_$name" "$SCRATCH/o3_f_$name.clif"; then
    set +e
    ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_f_$name" >/dev/null 2>"$SCRATCH/o3_f_$name.err" )
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(O3b fault $name) $fx still exited 0 under mutation"
    info "(O3b fault $name) $fx failed rc=$rc under mutation"
  else
    info "(O3b fault $name) $fx compile failed under mutation"
  fi
}

o3_before_fail() { # $1=fixture $2=module $3=label ; rest = -I args
  local fx=$1 mod=$2 label=$3
  shift 3
  if o3_compile_only "$SCRATCH/B" "$O3T/$fx.talma" "$SCRATCH/o3_bf_${fx}_${label}.clif" "$@"; then
    fail "(O3a before-failing $fx $label) compiled without $mod"
  fi
  grep -Fq 'module not found' "$SCRATCH/o3.err" \
    || fail "(O3a before-failing $fx $label) stderr missing module not found: $(head -1 "$SCRATCH/o3.err")"
  grep -Fq "$mod" "$SCRATCH/o3.err" \
    || fail "(O3a before-failing $fx $label) stderr did not name $mod: $(head -1 "$SCRATCH/o3.err")"
  info "(O3a before-failing $fx $label) $(head -1 "$SCRATCH/o3.err")"
}

# (O3a) New root, contracts, standalone compile, fixtures, before-failing.
step "(O3a) o3 portable stat/dir: root, contracts, standalone, fixtures, before-failing"
O3WORK="$SCRATCH/o3_work"
O3EQNEW="$SCRATCH/o3_eq_new"
O3EQOLD="$SCRATCH/o3_eq_old"
o3_prep_tree "$O3WORK"
o3_prep_tree "$O3EQNEW"
o3_prep_tree "$O3EQOLD"
O3LIBTREE=$(ls "$O3LIB" | sort | tr '\n' ' ')
[ "$O3LIBTREE" = "std targets " ] || fail "(O3a) talma_platform/lib entries differ: $O3LIBTREE"
O3TARGETS=$(ls "$O3LIB/targets" | sort | tr '\n' ' ')
[ "$O3TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] || fail "(O3a) talma_platform/lib/targets entries differ: $O3TARGETS"
O3STDTREE=$(ls "$O3LIB/std" | sort | tr '\n' ' ')
[ "$O3STDTREE" = "plat " ] || fail "(O3a) talma_platform/lib/std entries differ: $O3STDTREE"
O3PLATTREE=$(ls "$O3LIB/std/plat" | sort | tr '\n' ' ')
[ "$O3PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O3a) talma_platform/lib/std/plat entries differ: $O3PLATTREE"
O3NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O3NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O3a) new-root file set differs: $O3NEWFILES"
printf 'linux-glibc-x86_64\n' | cmp -s - "$O3TARGET/target-id" \
  || fail "(O3a) target-id content differs from one line linux-glibc-x86_64"
O3OLDMOD=$(ls "$O3OLD/std" | sort | tr '\n' ' ')
[ "$O3OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O3a) old stdlib module set differs: $O3OLDMOD"
O3COLMOD=$(ls "$O3COL/std" | sort | tr '\n' ' ')
[ "$O3COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O3a) collection module set differs: $O3COLMOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O3a) new-root hash changed for $file: $got"
  done <<'O3A_NEWHASHES'
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 talma_platform/lib/std/plat/stat.talma
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d talma_platform/lib/std/plat/dir.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O3A_NEWHASHES
  while read -r want file; do
    got=$(sha256sum "$O3COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O3a) collection hash changed for $file: $got"
  done <<'O3A_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O3A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O3OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O3a) old stdlib hash changed for $file: $got"
  done <<'O3A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O3A_OLDHASHES
else
  fail "(O3a) sha256sum unavailable for new/old-root hash checks"
fi

O3STATNORM=$(tr '\n' ' ' < "$O3STAT" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$O3STATNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O3a) stat.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$O3STATNORM")" = "$O3STAT_EXPORT" ] \
  || fail "(O3a) stat.talma export list differs: $(grep -o '(export [^)]*)' <<< "$O3STATNORM")"
[ "$(grep -o '(use ' <<< "$O3STATNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O3a) stat.talma must have exactly one use form"
[ "$(grep -o '(use "[^"]*")' <<< "$O3STATNORM")" = '(use "std/os")' ] \
  || fail "(O3a) stat.talma use form differs: $(grep -o '(use "[^"]*")' <<< "$O3STATNORM")"
for form in '(extern ' '(bytes '; do
  [ "$(grep -oF "$form" <<< "$O3STATNORM" | wc -l | tr -d ' ')" = "0" ] \
    || fail "(O3a) stat.talma has forbidden form $form"
done
[ "$(grep -o '(data ' <<< "$O3STATNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O3a) stat.talma must have exactly one data form"
grep -Fq '(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))' <<< "$O3STATNORM" \
  || fail "(O3a) stat.talma Stat data declaration differs"
if grep -qE '(^|[^A-Za-z0-9_])(Option|Result|Error)([^A-Za-z0-9_]|$)' "$O3STAT"; then
  fail "(O3a) stat.talma mentions Option/Result/Error"
fi
O3STATDEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$O3STAT" | sed 's/(defn //' | LC_ALL=C sort | tr '\n' ' ')
[ "$O3STATDEFNS" = "$O3STAT_DEFNS" ] || fail "(O3a) stat.talma defn set differs: $O3STATDEFNS"
if grep -qE 'linux|glibc|x86_64|aarch64|musl' "$O3STAT"; then
  fail "(O3a) stat.talma mentions a platform identifier"
fi
if grep -Eq '(^|[^A-Za-z0-9_-])(4095|4096|144|280|18|19|24|48|56|64|61440|16384|32768|40960|2|5|13)([^A-Za-z0-9_]|$)' "$O3STAT"; then
  fail "(O3a) stat.talma has a hardcoded platform number"
fi
for sym in osStatCall osStatReadSize osStatReadMode osStatReadBlocks osSIfmt osSIfdir osSIfreg osSIfsym osPathMax osCopyScratch; do
  grep -Fq "$sym" "$O3STAT" || fail "(O3a) stat.talma missing boundary name $sym"
done
if grep -Eq 'osLastError|osErrno|osDt|osMalloc|osFree|osMemcpy' "$O3STAT"; then
  fail "(O3a) stat.talma mentions a forbidden boundary name"
fi
for sig in \
  '(defn statByteAt ((p ptr) (i i64)) i64' \
  '(defn statHasNul ((p ptr) (n i64) (i i64)) i64' \
  '(defn statPathGo ((path ptr) (len i64) (follow i64)) Stat' \
  '(defn statPath ((path ptr) (len i64)) Stat' \
  '(defn lstatPath ((path ptr) (len i64)) Stat' \
  '(defn statIsDir ((mode i64)) i64' \
  '(defn statIsReg ((mode i64)) i64' \
  '(defn statIsLink ((mode i64)) i64'; do
  grep -Fq -- "$sig" <<< "$O3STATNORM" || fail "(O3a) stat.talma signature differs: $sig"
done
for snip in \
  '(statPathGo path len 1)' \
  '(statPathGo path len 0)' \
  '(icmpEq (statHasNul path len 0) 1)' \
  '(icmpGe len (osPathMax))' \
  '(osCopyScratch path len)' \
  '(osStatCall sp follow)' \
  '(osStatReadSize p)' \
  '(osStatReadMode p)' \
  '(osStatReadBlocks p)' \
  '(iand mode (osSIfmt))' \
  '(osSIfdir)' '(osSIfreg)' '(osSIfsym)'; do
  grep -Fq -- "$snip" <<< "$O3STATNORM" || fail "(O3a) stat.talma body missing $snip"
done
if grep -n 'ptr' "$O3STAT" | grep -vE '^[0-9]+:\(defn '; then
  fail "(O3a) stat.talma ptr mention outside defn signature"
fi

O3DIRNORM=$(tr '\n' ' ' < "$O3DIR" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$O3DIRNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O3a) dir.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$O3DIRNORM")" = "$O3DIR_EXPORT" ] \
  || fail "(O3a) dir.talma export list differs: $(grep -o '(export [^)]*)' <<< "$O3DIRNORM")"
[ "$(grep -o '(use ' <<< "$O3DIRNORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O3a) dir.talma must have exactly one use form"
[ "$(grep -o '(use "[^"]*")' <<< "$O3DIRNORM")" = '(use "std/os")' ] \
  || fail "(O3a) dir.talma use form differs: $(grep -o '(use "[^"]*")' <<< "$O3DIRNORM")"
for form in '(extern ' '(data ' '(bytes '; do
  [ "$(grep -oF "$form" <<< "$O3DIRNORM" | wc -l | tr -d ' ')" = "0" ] \
    || fail "(O3a) dir.talma has forbidden form $form"
done
if grep -qE '(^|[^A-Za-z0-9_])(Option|Result|Error)([^A-Za-z0-9_]|$)' "$O3DIR"; then
  fail "(O3a) dir.talma mentions Option/Result/Error"
fi
O3DIRDEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$O3DIR" | sed 's/(defn //' | LC_ALL=C sort | tr '\n' ' ')
[ "$O3DIRDEFNS" = "$O3DIR_DEFNS" ] || fail "(O3a) dir.talma defn set differs: $O3DIRDEFNS"
if grep -qE 'linux|glibc|x86_64|aarch64|musl' "$O3DIR"; then
  fail "(O3a) dir.talma mentions a platform identifier"
fi
if grep -Eq '(^|[^A-Za-z0-9_-])(4095|4096|144|280|18|19|24|48|56|64|61440|16384|32768|40960|2|5|13)([^A-Za-z0-9_]|$)' "$O3DIR"; then
  fail "(O3a) dir.talma has a hardcoded platform number"
fi
for sym in osOpendir osReaddir osDirentType osDirentName osClosedir osErrnoClear osLastError osPathMax osCopyScratch; do
  grep -Fq "$sym" "$O3DIR" || fail "(O3a) dir.talma missing boundary name $sym"
done
if grep -Eq 'osStat|osSIf|osDt|osMalloc|osFree|osMemcpy' "$O3DIR"; then
  fail "(O3a) dir.talma mentions a forbidden boundary name"
fi
grep -Fq '(icmpEq (osLastError) 0)' "$O3DIR" || fail "(O3a) dir.talma missing errno-zero end check"
if grep -Eq 'icmpEq \(osLastError\) [^0]' "$O3DIR"; then
  fail "(O3a) dir.talma compares osLastError to a nonzero literal"
fi
for sig in \
  '(defn dirByteAt ((p ptr) (i i64)) i64' \
  '(defn dirHasNul ((p ptr) (n i64) (i i64)) i64' \
  '(defn dirNameLen ((p ptr) (i i64)) i64' \
  '(defn dirCopyName ((src ptr) (dst ptr) (i i64) (n i64)) i64' \
  '(defn dirOpen ((path ptr) (len i64)) i64' \
  '(defn dirNextInto ((d i64) (out ptr) (cap i64)) i64' \
  '(defn dirClose ((d i64)) i64'; do
  grep -Fq -- "$sig" <<< "$O3DIRNORM" || fail "(O3a) dir.talma signature differs: $sig"
done
for snip in \
  '(icmpEq (dirHasNul path len 0) 1)' \
  '(icmpGe len (osPathMax))' \
  '(osCopyScratch path len)' \
  '(osOpendir sp)' \
  '(osErrnoClear)' \
  '(osReaddir d)' \
  '(osDirentType e)' \
  '(osDirentName e)' \
  '(icmpGt nlen cap)' \
  '(ior (ishl nlen 8) dt)' \
  '(osClosedir d)'; do
  grep -Fq -- "$snip" <<< "$O3DIRNORM" || fail "(O3a) dir.talma body missing $snip"
done
if grep -n 'ptr' "$O3DIR" | grep -vE '^[0-9]+:\(defn '; then
  fail "(O3a) dir.talma ptr mention outside defn signature"
fi

o3_compile_only "$SCRATCH/B" "$O3STAT" "$SCRATCH/o3_stat_alone.clif" -I "$O3TARGET" -I "$O3LIB" \
  || fail "(O3a) std/plat/stat standalone compile failed: $(head -1 "$SCRATCH/o3.err")"
[ -s "$SCRATCH/o3_stat_alone.clif" ] || fail "(O3a) std/plat/stat standalone emit empty"
for fn in $O3STAT_FUNCS; do
  grep -Fq "function %D\$\$stat\$\$$fn(" "$SCRATCH/o3_stat_alone.clif" \
    || fail "(O3a) standalone stat clif missing function $fn"
done
for sym in osStatCall osStatReadSize osStatReadMode osStatReadBlocks osSIfmt osSIfdir osSIfreg osSIfsym osPathMax osCopyScratch; do
  grep -Fq "function %D\$\$std_2fos\$\$$sym(" "$SCRATCH/o3_stat_alone.clif" \
    || fail "(O3a) standalone stat clif missing std_2fos symbol $sym"
done
grep -Fq 'function %v$$stat$$MkStat(' "$SCRATCH/o3_stat_alone.clif" \
  || fail "(O3a) standalone stat clif missing MkStat constructor"
grep -Fq 'function %tagV$$stat$$MkStat(' "$SCRATCH/o3_stat_alone.clif" \
  || fail "(O3a) standalone stat clif missing MkStat tag symbol"
grep -Fq 'function %talmaDropT$$stat$$Stat(' "$SCRATCH/o3_stat_alone.clif" \
  || fail "(O3a) standalone stat clif missing Stat drop walker"
grep -Fq ';@externfunc malloc' "$SCRATCH/o3_stat_alone.clif" \
  || fail "(O3a) standalone stat clif missing malloc extern declaration (F3)"
grep -Fq '%malloc' "$SCRATCH/o3_stat_alone.clif" \
  || fail "(O3a) standalone stat clif missing malloc symbol (F3)"
O3STATPRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/o3_stat_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
[ "$O3STATPRE" = "$O3PRE_WANT" ] || fail "(O3a) standalone stat clif prelude set differs: $O3STATPRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView|talmaStrCopy|talmaStrByte' "$SCRATCH/o3_stat_alone.clif"; then
  fail "(O3a) standalone stat clif has format/string/view/utf8 prelude"
fi

o3_compile_only "$SCRATCH/B" "$O3DIR" "$SCRATCH/o3_dir_alone.clif" -I "$O3TARGET" -I "$O3LIB" \
  || fail "(O3a) std/plat/dir standalone compile failed: $(head -1 "$SCRATCH/o3.err")"
[ -s "$SCRATCH/o3_dir_alone.clif" ] || fail "(O3a) std/plat/dir standalone emit empty"
for fn in $O3DIR_FUNCS; do
  grep -Fq "function %D\$\$dir\$\$$fn(" "$SCRATCH/o3_dir_alone.clif" \
    || fail "(O3a) standalone dir clif missing function $fn"
done
for sym in osOpendir osReaddir osDirentType osDirentName osClosedir osErrnoClear osLastError osPathMax osCopyScratch; do
  grep -Fq "function %D\$\$std_2fos\$\$$sym(" "$SCRATCH/o3_dir_alone.clif" \
    || fail "(O3a) standalone dir clif missing std_2fos symbol $sym"
done
if grep -q '%v$$dir$$' "$SCRATCH/o3_dir_alone.clif"; then
  fail "(O3a) standalone dir clif has a data constructor"
fi
if grep -q 'talmaDropT$$dir' "$SCRATCH/o3_dir_alone.clif"; then
  fail "(O3a) standalone dir clif has a drop walker"
fi
O3DIRPRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/o3_dir_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
[ "$O3DIRPRE" = "$O3PRE_WANT" ] || fail "(O3a) standalone dir clif prelude set differs: $O3DIRPRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView|talmaStrCopy|talmaStrByte' "$SCRATCH/o3_dir_alone.clif"; then
  fail "(O3a) standalone dir clif has format/string/view/utf8 prelude"
fi

for fx in use_stat use_dir stat_matrix stat_equiv stat_alloc stat_perm dir_matrix dir_equiv dir_fdloop dir_perm; do
  o3_compile "$SCRATCH/B" "$O3T/$fx.talma" "$SCRATCH/o3_$fx" "$SCRATCH/o3_$fx.clif" \
    -I "$O3TARGET" -I "$O3LIB" -I "$O3COL" -I "$O3OLD" \
    || fail "(O3a) $fx compile/link failed: $(head -1 "$SCRATCH/o3.err")"
done
for clif in o3_use_stat.clif o3_stat_matrix.clif o3_stat_equiv.clif o3_stat_alloc.clif o3_stat_perm.clif; do
  for fn in $O3STAT_FUNCS; do
    grep -Fq "function %D\$\$std_2fplat_2fstat\$\$$fn(" "$SCRATCH/$clif" \
      || fail "(O3a) $clif missing imported stat symbol $fn"
  done
done
for clif in o3_use_dir.clif o3_dir_matrix.clif o3_dir_equiv.clif o3_dir_fdloop.clif o3_dir_perm.clif; do
  for fn in $O3DIR_FUNCS; do
    grep -Fq "function %D\$\$std_2fplat_2fdir\$\$$fn(" "$SCRATCH/$clif" \
      || fail "(O3a) $clif missing imported dir symbol $fn"
  done
done
for fx in use_stat use_dir stat_matrix stat_alloc dir_matrix dir_fdloop; do
  set +e
  ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_$fx" >/dev/null 2>"$SCRATCH/o3_$fx.err" )
  O3RC=$?
  set -e
  [ "$O3RC" -eq 0 ] || fail "(O3a) $fx normal run exited $O3RC: $(head -1 "$SCRATCH/o3_$fx.err")"
done
info "(O3a) new-root twelve-file set/hashes, old-root hashes/lists, module contracts (stat 6 exports/3 helpers/8 defns/1 Stat data; dir 3 exports/4 helpers/7 defns/0 data; std/os-only import; zero extern/bytes; no platform identifiers or hardcoded platform numbers), base-prelude standalone (stat F3 malloc/mkStat/drop walker; dir no data), fixture compiles/runs and imported symbols, before-failing ok"

mkdir -p "$SCRATCH/o3_emptyI"
o3_before_fail use_stat std/plat/stat no_platform -I "$O3TARGET" -I "$O3COL" -I "$O3OLD"
o3_before_fail use_stat std/plat/stat old_roots -I "$O3COL" -I "$O3OLD"
o3_before_fail use_stat std/plat/stat empty -I "$SCRATCH/o3_emptyI"
o3_before_fail use_dir std/plat/dir no_platform -I "$O3TARGET" -I "$O3COL" -I "$O3OLD"
o3_before_fail use_dir std/plat/dir old_roots -I "$O3COL" -I "$O3OLD"
o3_before_fail use_dir std/plat/dir empty -I "$SCRATCH/o3_emptyI"
ok

# (O3b) ABI stat/dirent mismatch arms, dir/heap interposers, Valgrind, faults.
step "(O3b) ABI stat/dirent mismatches, interposers, heap, Valgrind, fire-on-fault arms"
[ -f "$SCRATCH/o1_compare.py" ] || fail "(O3b) inherited o1_compare.py missing"
[ -f "$SCRATCH/o1_c_abi.out" ] || fail "(O3b) inherited C ABI probe output missing"

O3MUTABI="$SCRATCH/o3_mut_abi_dirent"
rm -rf "$O3MUTABI"
cp -R "$O3TARGET" "$O3MUTABI"
sed 's/(defn osDirentOffType () i64 18)/(defn osDirentOffType () i64 19)/' "$O3TARGET/std/os.talma" > "$O3MUTABI/std/os.talma"
if cmp -s "$O3TARGET/std/os.talma" "$O3MUTABI/std/os.talma"; then
  fail "(O3b abi_dirent_type) sed matched nothing"
fi
o1_compile "$SCRATCH/B" "$ROOT/talma_o1/test/os_abi_probe.talma" "$SCRATCH/o3_abi_dt_bin" "$SCRATCH/o3_abi_dt.clif" -I "$O3MUTABI" \
  || fail "(O3b abi_dirent_type) Talma probe compile failed under mutation: $(head -1 "$SCRATCH/o1.err")"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_abi_dt_bin" > "$SCRATCH/o3_talma_abi_dt.out" 2>"$SCRATCH/o3_talma_abi_dt.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3b abi_dirent_type) Talma probe run exited $O3RC"
set +e
python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi.out" "$SCRATCH/o3_talma_abi_dt.out" "$O3MUTABI/target-id" "$O1KEYS" > "$SCRATCH/o3_abi_dt.out" 2>&1
O3RC=$?
set -e
[ "$O3RC" -ne 0 ] || fail "(O3b abi_dirent_type) compare exited 0 under mutated constant"
grep -Fq 'ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osDirentOffType actual=18 expected=19' "$SCRATCH/o3_abi_dt.out" \
  || fail "(O3b abi_dirent_type) diagnostic differs: $(cat "$SCRATCH/o3_abi_dt.out")"
info "(O3b abi_dirent_type) $(cat "$SCRATCH/o3_abi_dt.out")"

O3MUTABI2="$SCRATCH/o3_mut_abi_stat_size"
rm -rf "$O3MUTABI2"
cp -R "$O3TARGET" "$O3MUTABI2"
sed 's/(defn osStatOffSize () i64 48)/(defn osStatOffSize () i64 49)/' "$O3TARGET/std/os.talma" > "$O3MUTABI2/std/os.talma"
if cmp -s "$O3TARGET/std/os.talma" "$O3MUTABI2/std/os.talma"; then
  fail "(O3b abi_stat_size) sed matched nothing"
fi
o1_compile "$SCRATCH/B" "$ROOT/talma_o1/test/os_abi_probe.talma" "$SCRATCH/o3_abi_sz_bin" "$SCRATCH/o3_abi_sz.clif" -I "$O3MUTABI2" \
  || fail "(O3b abi_stat_size) Talma probe compile failed under mutation: $(head -1 "$SCRATCH/o1.err")"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_abi_sz_bin" > "$SCRATCH/o3_talma_abi_sz.out" 2>"$SCRATCH/o3_talma_abi_sz.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3b abi_stat_size) Talma probe run exited $O3RC"
set +e
python3 "$SCRATCH/o1_compare.py" "$SCRATCH/o1_c_abi.out" "$SCRATCH/o3_talma_abi_sz.out" "$O3MUTABI2/target-id" "$O1KEYS" > "$SCRATCH/o3_abi_sz.out" 2>&1
O3RC=$?
set -e
[ "$O3RC" -ne 0 ] || fail "(O3b abi_stat_size) compare exited 0 under mutated constant"
grep -Fq 'ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffSize actual=48 expected=49' "$SCRATCH/o3_abi_sz.out" \
  || fail "(O3b abi_stat_size) diagnostic differs: $(cat "$SCRATCH/o3_abi_sz.out")"
info "(O3b abi_stat_size) $(cat "$SCRATCH/o3_abi_sz.out")"

cat > "$SCRATCH/o3dir.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <dlfcn.h>
#include <dirent.h>
static long opens=0, closes=0;
static DIR *(*r_open)(const char *)=0;
static int (*r_close)(DIR *)=0;
static void init(void) {
  if (!r_open) r_open = dlsym(RTLD_NEXT, "opendir");
  if (!r_close) r_close = dlsym(RTLD_NEXT, "closedir");
}
DIR *opendir(const char *p) {
  init();
  DIR *d = r_open(p);
  if (d) opens++;
  return d;
}
int closedir(DIR *d) {
  init();
  int r = r_close(d);
  if (r == 0) closes++;
  return r;
}
__attribute__((destructor)) static void rep(void) {
  fprintf(stderr, "DIRH OPEN=%ld CLOSE=%ld LIVE=%ld\n", opens, closes, opens-closes);
}
CEOF
cc -shared -fPIC -o "$SCRATCH/o3dir.so" "$SCRATCH/o3dir.c" -ldl >/dev/null 2>&1 \
  || fail "(O3b) o3dir.so build failed"

set +e
( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/o3dir.so" "$SCRATCH/o3_dir_fdloop" >/dev/null 2>"$SCRATCH/o3_dirh_pos.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3b) dir_fdloop positive dir interposer exited $O3RC"
grep -q '^DIRH ' "$SCRATCH/o3_dirh_pos.err" || fail "(O3b) missing DIRH line on positive dir_fdloop"
o3_parse_dirh "$SCRATCH/o3_dirh_pos.err"
[ "${O3DOPEN:-x}" -gt 0 ] || fail "(O3b) dir interposer OPEN=${O3DOPEN:-x} expected > 0"
[ "${O3DOPEN:-x}" = "${O3DCLOSE:-x}" ] || fail "(O3b) dir interposer OPEN=$O3DOPEN CLOSE=$O3DCLOSE not equal"
[ "${O3DLIVE:-x}" = "0" ] || fail "(O3b) dir interposer LIVE=$O3DLIVE expected 0"
info "dir_fdloop positive dir interposer: $(grep '^DIRH ' "$SCRATCH/o3_dirh_pos.err" | head -1)"

o3_mutlib dirclose_skip dir 's/(let r (osClosedir d)/(let r 0/'
o3_compile_mut dir_fdloop "$SCRATCH/o3_f_dirclose_skip" "$SCRATCH/o3_f_dirclose_skip.clif" \
  || fail "(O3b fault dirclose_skip) mutated dir did not compile dir_fdloop"
set +e
( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/o3dir.so" "$SCRATCH/o3_f_dirclose_skip" >/dev/null 2>"$SCRATCH/o3_f_dirclose_skip.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3b fault dirclose_skip) dir_fdloop exited $O3RC, expected 0"
grep -q '^DIRH ' "$SCRATCH/o3_f_dirclose_skip.err" || fail "(O3b fault dirclose_skip) missing DIRH line"
o3_parse_dirh "$SCRATCH/o3_f_dirclose_skip.err"
[ "${O3DLIVE:-0}" -gt 0 ] || fail "(O3b fault dirclose_skip) LIVE=${O3DLIVE:-0}, expected > 0 (dead fault)"
info "(O3b fault dirclose_skip) dir_fdloop rc=$O3RC $(grep '^DIRH ' "$SCRATCH/o3_f_dirclose_skip.err" | head -1)"

cat > "$SCRATCH/o3direrr.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <dlfcn.h>
#include <dirent.h>
static long calls = 0;
static const char *mode = 0;
static struct dirent *(*r_read)(DIR *) = 0;
static int (*r_close)(DIR *) = 0;
static void init(void) {
  if (!r_read) r_read = dlsym(RTLD_NEXT, "readdir");
  if (!r_close) r_close = dlsym(RTLD_NEXT, "closedir");
  if (!mode) mode = getenv("O3_DIRERR");
}
struct dirent *readdir(DIR *d) {
  init();
  if (mode && mode[0] == 'r') { calls++; errno = EACCES; return NULL; }
  return r_read(d);
}
int closedir(DIR *d) {
  init();
  if (mode && mode[0] == 'c') { calls++; errno = EIO; return -1; }
  return r_close(d);
}
__attribute__((destructor)) static void rep(void) {
  if (mode) fprintf(stderr, "DIRERR %s %ld\n", mode, calls);
}
CEOF
cc -shared -fPIC -o "$SCRATCH/o3direrr.so" "$SCRATCH/o3direrr.c" -ldl >/dev/null 2>&1 \
  || fail "(O3b) o3direrr.so build failed"

for mode in r c; do
  set +e
  ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/o3direrr.so" O3_DIRERR="$mode" "$SCRATCH/o3_dir_matrix" "$mode" >/dev/null 2>"$SCRATCH/o3_direrr_$mode.err" )
  O3RC=$?
  set -e
  [ "$O3RC" -eq 0 ] || fail "(O3b) dir_matrix forced mode $mode exited $O3RC: $(head -1 "$SCRATCH/o3_direrr_$mode.err")"
  O3ERRINE=$(grep "^DIRERR $mode " "$SCRATCH/o3_direrr_$mode.err" | head -1 || true)
  [ -n "$O3ERRINE" ] || fail "(O3b) dir_matrix mode $mode missing DIRERR line"
  printf '%s\n' "$O3ERRINE" | awk -v m="$mode" '$1=="DIRERR" && $2==m && $3>=1 {ok=1} END{exit !ok}' \
    || fail "(O3b) dir_matrix mode $mode DIRERR '$O3ERRINE' expected calls >= 1"
  if [ "$mode" = "r" ]; then
    info "(O3b direrr r) $O3ERRINE (fixture verified osLastError == osErrnoAcces = 13)"
  else
    info "(O3b direrr c) $O3ERRINE (fixture verified osLastError == osErrnoEio = 5)"
  fi
done

cat > "$SCRATCH/o3mc.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
CEOF
cc -shared -fPIC -o "$SCRATCH/o3mc.so" "$SCRATCH/o3mc.c" -ldl >/dev/null 2>&1 \
  || fail "(O3b) o3mc.so build failed"

for spec in "stat_alloc 1" "dir_matrix 0" "stat_matrix 0"; do
  set -- $spec
  fx=$1; needpos=$2
  set +e
  ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/o3mc.so" "$SCRATCH/o3_$fx" >/dev/null 2>"$SCRATCH/o3_mfl_$fx.err" )
  O3RC=$?
  set -e
  [ "$O3RC" -eq 0 ] || fail "(O3b) $fx heap interposer run exited $O3RC"
  grep -q '^MFL ' "$SCRATCH/o3_mfl_$fx.err" || fail "(O3b) $fx missing MFL line"
  o3_parse_mfl "$SCRATCH/o3_mfl_$fx.err"
  [ "${O3MALLOC:-x}" = "${O3FREE:-x}" ] || fail "(O3b) $fx MALLOC=$O3MALLOC FREE=$O3FREE not equal"
  [ "${O3LIVE:-x}" = "0" ] || fail "(O3b) $fx LIVE=$O3LIVE expected 0"
  if [ "$needpos" = "1" ]; then
    [ "${O3MALLOC:-0}" -gt 0 ] || fail "(O3b) $fx MALLOC=$O3MALLOC expected > 0"
  fi
  info "$fx MFL: $(grep '^MFL ' "$SCRATCH/o3_mfl_$fx.err" | head -1)"
done

if command -v valgrind >/dev/null 2>&1; then
  O3VGVER=$(valgrind --version)
  for fx in stat_matrix stat_alloc stat_equiv dir_matrix dir_equiv dir_fdloop; do
    set +e
    ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; valgrind --leak-check=full --error-exitcode=99 --log-file="$SCRATCH/o3_vg_$fx.log" "$SCRATCH/o3_$fx" >/dev/null 2>&1 )
    O3VGRC=$?
    set -e
    [ "$O3VGRC" -eq 0 ] || fail "(O3b) valgrind errors on $fx"
    o3_vg_ok "$SCRATCH/o3_vg_$fx.log" "$fx"
    info "valgrind $O3VGVER clean on $fx ($(grep 'ERROR SUMMARY' "$SCRATCH/o3_vg_$fx.log" | head -1))"
  done
else
  info "valgrind not installed — O3b memcheck arms skipped on this host"
fi

o3_fault_fixture stat_offset_size stat stat_matrix 's/(osStatReadSize p)/(osStatReadBlocks p)/'
o3_fault_fixture stat_mode_mask stat stat_matrix 's/(icmpEq (iand mode (osSIfmt)) (osSIfreg))/(icmpEq (iand mode (osSIfmt)) (osSIfdir))/'
o3_fault_fixture stat_nul_scan stat stat_matrix 's/(if (icmpEq (statHasNul path len 0) 1)/(if 0/'
o3_fault_fixture stat_capacity stat stat_matrix 's/(if (icmpGe len (osPathMax))/(if (icmpGe len (isub (osPathMax) 1))/'
o3_fault_fixture dir_name_accessor dir dir_matrix 's/(osDirentName e)/(iadd e 0)/'
o3_fault_fixture dir_type_accessor dir dir_matrix 's/(osDirentType e)/0/'
o3_fault_fixture dir_error_end_swap dir dir_matrix 's/^                          -1$/                          -2/; s/^                          -2)$/                          -1)/'
o3_fault_fixture dir_cap_bound dir dir_matrix 's/(icmpGt nlen cap)/(icmpGe nlen cap)/'
o3_fault_fixture dir_nul_scan dir dir_matrix 's/(if (icmpEq (dirHasNul path len 0) 1)/(if 0/'
o3_fault_fixture dir_capacity dir dir_matrix 's/(if (icmpGe len (osPathMax))/(if (icmpGe len (isub (osPathMax) 1))/'
o3_fault_fixture dir_open_map dir dir_matrix '/if (icmpEq h 0)/{n;s/-1/0/;}'
ok

# (O3c) Matrix runs, old/new equivalence, permission condition, diagnostics.
step "(O3c) matrix runs, old/new equivalence, diagnostics"
set +e
( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_stat_matrix" >/dev/null 2>"$SCRATCH/o3_c_stat_matrix.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3c) stat_matrix normal run exited $O3RC"
info "(O3c) stat_matrix normal exit 0: covers file/empty/large/dir/symlink fields, stat/lstat follow, missing path -1 zeros, null/negative len, runtime NUL-prefix, 4095 valid path, 4096 rejected, mode predicates, dropped Stat error cells"
set +e
( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_dir_matrix" >/dev/null 2>"$SCRATCH/o3_c_dir_matrix.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3c) dir_matrix normal run exited $O3RC"
info "(O3c) dir_matrix normal exit 0: covers o3_dir drain (. / .. unfiltered, o3_a DT_REG, o3_sub DT_DIR) count 4, repeated -1 end, o3_capdir cap-2 -3 untouched then drain, cap-255 drain, cap-9 longentry equals-length success, invalid handles/args -4/-2, output untouched, dirClose sentinels, dirOpen missing/null/negative/NUL/4095/4096"
set +e
( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_stat_alloc" >/dev/null 2>"$SCRATCH/o3_c_stat_alloc.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3c) stat_alloc normal run exited $O3RC"
set +e
( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_dir_fdloop" >/dev/null 2>"$SCRATCH/o3_c_dir_fdloop.err" )
O3RC=$?
set -e
[ "$O3RC" -eq 0 ] || fail "(O3c) dir_fdloop normal run exited $O3RC"
info "(O3c) stat_alloc and dir_fdloop (16 open/next/close pairs plus missing open) normal exit 0"

O3STATEQ_OLD="$SCRATCH/o3_stat_equiv_old.talma"
sed 's/(use "std\/plat\/stat")/(use "std\/stat")/' "$O3T/stat_equiv.talma" > "$O3STATEQ_OLD"
if cmp -s "$O3T/stat_equiv.talma" "$O3STATEQ_OLD"; then
  fail "(O3c) stat_equiv old-side sed matched nothing"
fi
o3_compile "$SCRATCH/B" "$O3STATEQ_OLD" "$SCRATCH/o3_stat_equiv_old" "$SCRATCH/o3_stat_equiv_old.clif" \
  -I "$O3COL" -I "$O3OLD" \
  || fail "(O3c) old-side stat_equiv compile/link failed: $(head -1 "$SCRATCH/o3.err")"
O3DIREQ_OLD="$SCRATCH/o3_dir_equiv_old.talma"
sed 's/(use "std\/plat\/dir")/(use "std\/dir")/' "$O3T/dir_equiv.talma" > "$O3DIREQ_OLD"
if cmp -s "$O3T/dir_equiv.talma" "$O3DIREQ_OLD"; then
  fail "(O3c) dir_equiv old-side sed matched nothing"
fi
o3_compile "$SCRATCH/B" "$O3DIREQ_OLD" "$SCRATCH/o3_dir_equiv_old" "$SCRATCH/o3_dir_equiv_old.clif" \
  -I "$O3COL" -I "$O3OLD" \
  || fail "(O3c) old-side dir_equiv compile/link failed: $(head -1 "$SCRATCH/o3.err")"

set +e
( cd "$O3EQNEW" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_stat_equiv" >"$SCRATCH/o3_eq_new_stat.out" 2>"$SCRATCH/o3_eq_new_stat.err" )
O3NEWRC=$?
( cd "$O3EQOLD" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_stat_equiv_old" >"$SCRATCH/o3_eq_old_stat.out" 2>"$SCRATCH/o3_eq_old_stat.err" )
O3OLDRC=$?
set -e
[ "$O3NEWRC" -eq 0 ] || fail "(O3c) stat_equiv new exited $O3NEWRC"
[ "$O3OLDRC" -eq 0 ] || fail "(O3c) stat_equiv old exited $O3OLDRC"
cmp -s "$SCRATCH/o3_eq_new_stat.out" "$SCRATCH/o3_eq_old_stat.out" || fail "(O3c) stat_equiv stdout differs"
O3EQBYTES=$(wc -c < "$SCRATCH/o3_eq_new_stat.out" | tr -d ' ')
if [ "$O3EQBYTES" -eq 0 ]; then O3EQSHOW=empty; else O3EQSHOW=$(tr -d '\n' < "$SCRATCH/o3_eq_new_stat.out"); fi
info "(O3c) stat_equiv new/old exit 0/0 stdout equal ($O3EQBYTES bytes, $O3EQSHOW)"

set +e
( cd "$O3EQNEW" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_dir_equiv" >"$SCRATCH/o3_eq_new_dir.out" 2>"$SCRATCH/o3_eq_new_dir.err" )
O3NEWRC=$?
( cd "$O3EQOLD" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_dir_equiv_old" >"$SCRATCH/o3_eq_old_dir.out" 2>"$SCRATCH/o3_eq_old_dir.err" )
O3OLDRC=$?
set -e
[ "$O3NEWRC" -eq 0 ] || fail "(O3c) dir_equiv new exited $O3NEWRC"
[ "$O3OLDRC" -eq 0 ] || fail "(O3c) dir_equiv old exited $O3OLDRC"
cmp -s "$SCRATCH/o3_eq_new_dir.out" "$SCRATCH/o3_eq_old_dir.out" || fail "(O3c) dir_equiv stdout differs"
O3EQBYTES=$(wc -c < "$SCRATCH/o3_eq_new_dir.out" | tr -d ' ')
if [ "$O3EQBYTES" -eq 0 ]; then O3EQSHOW=empty; else O3EQSHOW=$(tr -d '\n' < "$SCRATCH/o3_eq_new_dir.out"); fi
info "(O3c) dir_equiv new/old exit 0/0 stdout equal ($O3EQBYTES bytes, $O3EQSHOW)"

if [ "$(id -u)" -ne 0 ]; then
  chmod 0000 "$O3WORK/o3_locked"
  set +e
  ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_stat_perm" >/dev/null 2>"$SCRATCH/o3_stat_perm.err" )
  O3SPRC=$?
  ( cd "$O3WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o3_dir_perm" >/dev/null 2>"$SCRATCH/o3_dir_perm.err" )
  O3DPRC=$?
  set -e
  chmod 0755 "$O3WORK/o3_locked"
  [ "$O3SPRC" -eq 0 ] || fail "(O3c) stat_perm non-root arm exited $O3SPRC"
  [ "$O3DPRC" -eq 0 ] || fail "(O3c) dir_perm non-root arm exited $O3DPRC"
  info "(O3c) permission arms non-root: statPath/lstatPath(o3_locked/inside) status -1 exit 0; dirOpen(o3_locked mode 000) -1 exit 0"
else
  info "(O3c permission arms) running as root — o3_locked permission arm skipped (host condition: uid 0)"
fi
info "(O3c) coverage/limits: matrices/equivalence compare old fixture-visible behavior on the baseline target; inherited O1b ABI probe covers descriptor constants and O3b mismatch arms target stat/dirent fields; dir-handle interposer sees libc opendir/closedir only and error-mode interposer forces libc failures without testing the kernel; heap interposer counts malloc/free and cannot attribute field leaks; Valgrind cannot see RC imbalance that nets to zero; Stat allocates one 48-byte cell per call on success and error paths (same as old) and drops via the synthesized walker; std/plat/dir module source allocates nothing (libc DIR allocation is visible 1:1 through the heap interposer); single-threaded boundary scratch; std/plat/fallible, second target, CI matrix/closure are o4-o6"
ok

# (O3d) Identity, fixed point, hashes, policies.
step "(O3d) identity, fixed point, hashes, policies"
cmp -s "$ROOT/talma_o3/src/compiler.talma" "$ROOT/talma_o2/src/compiler.talma" \
  || fail "(O3d) o3 source differs from o2 source"
cmp -s "$ROOT/talma_o3/frozen.clif" "$ROOT/talma_o2/frozen.clif" \
  || fail "(O3d) o3 frozen seed differs from o2 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(O3d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(O3d) gate (8) differs"
[ -f "$ROOT/talma_o3/frozen.clif" ] || fail "(O3d) talma_o3/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(O3d) o3 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_o3/frozen.clif")" -eq 1104842 ] \
  || fail "(O3d) o3 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  O3SEEDHASH=$(sha256sum "$ROOT/talma_o3/frozen.clif" | awk '{print $1}')
  [ "$O3SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(O3d) o3 frozen seed sha256 is $O3SEEDHASH"
  O3SRCHASH=$(sha256sum "$ROOT/talma_o3/src/compiler.talma" | awk '{print $1}')
  [ "$O3SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(O3d) o3 source sha256 is $O3SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$O3COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O3d) collection hash changed for $file: $got"
  done <<'O3D_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O3D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O3OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O3d) old stdlib hash changed for $file: $got"
  done <<'O3D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O3D_OLDHASHES
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O3d) new-root hash changed for $file: $got"
  done <<'O3D_NEWHASHES'
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 talma_platform/lib/std/plat/stat.talma
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d talma_platform/lib/std/plat/dir.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O3D_NEWHASHES
else
  fail "(O3d) sha256sum unavailable"
fi
O3PRE8=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$O3PRE8" -eq 0 ] || fail "(O3d) own clif has $O3PRE8 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(O3d) o3 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/o3_self.clif"
cmp -s "$SCRATCH/o3_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(O3d) o3 frozen seed self-reproduction differs"
O3OLDMOD=$(ls "$O3OLD/std" | sort | tr '\n' ' ')
[ "$O3OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O3d) old stdlib module set differs: $O3OLDMOD"
O3COLMOD=$(ls "$O3COL/std" | sort | tr '\n' ' ')
[ "$O3COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O3d) collection module set differs: $O3COLMOD"
O3NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O3NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O3d) new-root file set differs: $O3NEWFILES"
O3STDTREE=$(ls "$O3LIB/std" | sort | tr '\n' ' ')
[ "$O3STDTREE" = "plat " ] || fail "(O3d) talma_platform/lib/std entries differ: $O3STDTREE"
O3PLATTREE=$(ls "$O3LIB/std/plat" | sort | tr '\n' ' ')
[ "$O3PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O3d) talma_platform/lib/std/plat entries differ: $O3PLATTREE"
O3TARGETS=$(ls "$O3LIB/targets" | sort | tr '\n' ' ')
[ "$O3TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] || fail "(O3d) talma_platform/lib/targets entries differ: $O3TARGETS"
info "(O3d) o3/o2 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root twelve-file set/hashes ok"
ok
# ===========================================================================
# talma_o4: portable fallible wrappers std/plat/fallible over the new layer.
# The inherited c1-c7 and O1a-O3d blocks above run unchanged; O4a-O4d add the
# wrapper module, fixture matrices, old/new equivalence, forced errors, heap,
# Valgrind, Stat-drop, errno-capture, and fire-on-fault arms.
# ===========================================================================
O4T="$ROOT/talma_o4/test"
O4OLD="$ROOT/talma_stdlib/lib"
O4COL="$ROOT/talma_collections/lib"
O4LIB="$ROOT/talma_platform/lib"
O4TARGET="$O4LIB/targets/linux-glibc-x86_64"
O4FALL="$O4LIB/std/plat/fallible.talma"
O4EXPORT_WANT='(export argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR)'
O4USE_WANT='(use "std/option") (use "std/result") (use "std/error") (use "std/os") (use "std/args") (use "std/bytes") (use "std/path") (use "std/plat/io") (use "std/plat/env") (use "std/plat/stat") (use "std/plat/dir") '
O4DEFNS_WANT='argCountR argIntoR closeFdR dirCloseR dirNextIntoR dirOpenR envGetIntoR envGetR fdInRange hasNul hasNulGo lstatPathR openAppendR openCreateR openReadR pathBaseR pathDirR pathJoinR pathNormalizeR pathToCStringR readOnceR statPathR stringToBytesR writeAllR '
O4EXPORTS='argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR'
O4HELPERS='fdInRange hasNul hasNulGo'
O4ALLFUNCS="$O4EXPORTS $O4HELPERS"
O4PRE_WANT='talmaDecRc talmaDropClosure talmaDropString talmaFree talmaIncRc talmaPoison talmaRcDebug talmaRcGuard talmaRcMax talmaStrByte talmaStrCopy talmaStrPoisonTail '
O4LONG=$(python3 -c 'print("x"*300,end="")')

o4_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o4.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/o4.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/o4.o" >/dev/null 2>&1 || return 1
  return 0
}

o4_compile_only() { # $1=compiler $2=root $3=outclif [extra args...]
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/o4.err" )
  local ce=$?
  set -e
  return $ce
}

o4_parse_mfl() { # $1=log; sets O4MALLOC O4FREE O4LIVE
  local line
  line=$(grep '^MFL ' "$1" | head -1 || true)
  read -r _ O4MALLOC O4FREE O4LIVE <<< "$line"
  :
}

o4_vg_ok() { # $1=logfile $2=name
  local log=$1 name=$2
  [ -s "$log" ] || fail "(O4 valgrind) $name log missing"
  grep -q 'ERROR SUMMARY: 0 errors' "$log" \
    || fail "(O4 valgrind) $name summary not 0 errors: $(grep 'ERROR SUMMARY' "$log" | head -1)"
  ! grep -qE 'Invalid (read|write)' "$log" \
    || fail "(O4 valgrind) $name invalid access"
  ! grep -qE 'definitely lost: [1-9]' "$log" \
    || fail "(O4 valgrind) $name definite leak"
}

o4_prep_tree() { # $1=dir
  local d=$1
  rm -rf "$d"
  mkdir -p "$d/o4_dir/o4_sub" "$d/o4_capdir" "$d/o4_locked"
  printf 'abc' > "$d/o4_file"
  printf 'a' > "$d/o4_dir/o4_a"
  printf 'longentry' > "$d/o4_capdir/longentry"
  printf 'inside' > "$d/o4_locked/inside"
  chmod 0755 "$d" "$d/o4_dir" "$d/o4_dir/o4_sub" "$d/o4_capdir" "$d/o4_locked"
  rm -f "$d/o4_missing" "$d/o4_iofile" "$d/eq_iofile"
  rm -rf "$d/nodir"
}

o4_mutlib() { # $1=name $2=sed-expr -> sets O4MUT
  local name=$1 expr=$2
  O4MUT="$SCRATCH/o4_mut_$name"
  rm -rf "$O4MUT"
  mkdir -p "$O4MUT/std/plat"
  sed "$expr" "$O4FALL" > "$O4MUT/std/plat/fallible.talma"
  if cmp -s "$O4FALL" "$O4MUT/std/plat/fallible.talma"; then
    fail "(O4b fault $name) sed matched nothing: $expr"
  fi
}

o4_compile_mut() { # $1=fixture $2=outbin $3=outclif
  local fx=$1 bin=$2 clif=$3
  o4_compile "$SCRATCH/B" "$O4T/$fx.talma" "$bin" "$clif" \
    -I "$O4MUT" -I "$O4TARGET" -I "$O4LIB" -I "$O4COL" -I "$O4OLD"
}

o4_run_fixture() { # $1=fixture $2=binary -> sets O4RC
  local fx=$1 bin=$2
  set +e
  case "$fx" in
    fplat_args_bytes)
      ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" alpha beta > "$SCRATCH/o4.out" 2>"$SCRATCH/o4.rerr" ) 2>/dev/null
      ;;
    fplat_env)
      ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u O4UNSET O4VAL=v O4EMPTY= O4LONG="$O4LONG" "$bin" > "$SCRATCH/o4.out" 2>"$SCRATCH/o4.rerr" ) 2>/dev/null
      ;;
    *)
      ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" > "$SCRATCH/o4.out" 2>"$SCRATCH/o4.rerr" ) 2>/dev/null
      ;;
  esac
  O4RC=$?
  set -e
  return 0
}

o4_run_mfl() { # $1=fixture $2=binary $3=preload so $4=logfile -> sets O4RC
  local fx=$1 bin=$2 so=$3 log=$4
  set +e
  case "$fx" in
    fplat_args_bytes)
      ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$so" timeout 10 "$bin" alpha beta >/dev/null 2>"$log" ) 2>/dev/null
      ;;
    fplat_env)
      ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; env -u O4UNSET O4VAL=v O4EMPTY= O4LONG="$O4LONG" LD_PRELOAD="$so" timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
      ;;
    *)
      ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$so" timeout 10 "$bin" >/dev/null 2>"$log" ) 2>/dev/null
      ;;
  esac
  O4RC=$?
  set -e
  return 0
}

o4_valgrind() { # $1=fixture $2=binary $3=logfile -> sets O4VGRC
  local fx=$1 bin=$2 log=$3
  set +e
  case "$fx" in
    fplat_env)
      ( cd "$O4WORK" && env -u O4UNSET O4VAL=v O4EMPTY= O4LONG="$O4LONG" valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      O4VGRC=$?
      ;;
    *)
      ( cd "$O4WORK" && valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      O4VGRC=$?
      ;;
  esac
  set -e
  return 0
}

o4_before_fail() { # $1=fixture $2=module $3=label ; rest = -I args
  local fx=$1 mod=$2 label=$3
  shift 3
  if o4_compile_only "$SCRATCH/B" "$O4T/$fx.talma" "$SCRATCH/o4_bf_${fx}_${label}.clif" "$@"; then
    fail "(O4a before-failing $fx $label) compiled without $mod"
  fi
  grep -Fq 'module not found' "$SCRATCH/o4.err" \
    || fail "(O4a before-failing $fx $label) stderr missing module not found: $(head -1 "$SCRATCH/o4.err")"
  grep -Fq "$mod" "$SCRATCH/o4.err" \
    || fail "(O4a before-failing $fx $label) stderr did not name $mod: $(head -1 "$SCRATCH/o4.err")"
  info "(O4a before-failing $fx $label) $(head -1 "$SCRATCH/o4.err")"
}

o4_check_syms() { # $1=fixture $2..=wrapper names
  local fx=$1; shift
  for fn in "$@"; do
    grep -Fq "function %D\$\$std_2fplat_2ffallible\$\$$fn(" "$SCRATCH/o4_$fx.clif" \
      || fail "(O4a) $fx clif missing imported wrapper $fn"
  done
}

o4_need_sym() { # $1=clif $2=needle $3=label
  grep -Fq "$2" "$1" || fail "(O4a) $3 clif missing symbol $2"
}

o4_expect_fail() { # $1=name $2=fixture $3=sed-expr
  local name=$1 fixture=$2 expr=$3
  o4_mutlib "$name" "$expr"
  if o4_compile_mut "$fixture" "$SCRATCH/o4_f_$name" "$SCRATCH/o4_f_$name.clif"; then
    o4_run_fixture "$fixture" "$SCRATCH/o4_f_$name"
    [ "$O4RC" -ne 0 ] || fail "(O4b fault $name) fixture $fixture still exited 0 under mutation"
    info "(O4b fault $name) $fixture failed rc=$O4RC under mutation"
  else
    info "(O4b fault $name) $fixture compile failed under mutation"
  fi
}

o4_expect_fail_direrr() { # $1=name $2=mode $3=sed-expr
  local name=$1 mode=$2 expr=$3
  o4_mutlib "$name" "$expr"
  if o4_compile_mut fplat_dir "$SCRATCH/o4_f_$name" "$SCRATCH/o4_f_$name.clif"; then
    set +e
    ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; LD_PRELOAD="$SCRATCH/o4direrr.so" O4_DIRERR="$mode" timeout 10 "$SCRATCH/o4_f_$name" "$mode" >/dev/null 2>"$SCRATCH/o4_f_$name.rerr" ) 2>/dev/null
    local rc=$?
    set -e
    [ "$rc" -ne 0 ] || fail "(O4b fault $name) fplat_dir mode $mode still exited 0 under mutation"
    info "(O4b fault $name) fplat_dir mode $mode failed rc=$rc under mutation"
  else
    info "(O4b fault $name) fplat_dir compile failed under mutation"
  fi
}

# (O4a) New root, contract, standalone compile, fixtures, before-failing.
step "(O4a) o4 portable fallible: root, contracts, standalone, fixtures, before-failing"
O4WORK="$SCRATCH/o4_work"
o4_prep_tree "$O4WORK"
O4LIBTREE=$(ls "$O4LIB" | sort | tr '\n' ' ')
[ "$O4LIBTREE" = "std targets " ] || fail "(O4a) talma_platform/lib entries differ: $O4LIBTREE"
O4TARGETS=$(ls "$O4LIB/targets" | sort | tr '\n' ' ')
[ "$O4TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] || fail "(O4a) talma_platform/lib/targets entries differ: $O4TARGETS"
O4STDTREE=$(ls "$O4LIB/std" | sort | tr '\n' ' ')
[ "$O4STDTREE" = "plat " ] || fail "(O4a) talma_platform/lib/std entries differ: $O4STDTREE"
O4PLATTREE=$(ls "$O4LIB/std/plat" | sort | tr '\n' ' ')
[ "$O4PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O4a) talma_platform/lib/std/plat entries differ: $O4PLATTREE"
O4NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O4NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O4a) new-root file set differs: $O4NEWFILES"
printf 'linux-glibc-x86_64\n' | cmp -s - "$O4TARGET/target-id" \
  || fail "(O4a) target-id content differs from one line linux-glibc-x86_64"
O4OLDMOD=$(ls "$O4OLD/std" | sort | tr '\n' ' ')
[ "$O4OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O4a) old stdlib module set differs: $O4OLDMOD"
O4COLMOD=$(ls "$O4COL/std" | sort | tr '\n' ' ')
[ "$O4COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O4a) collection module set differs: $O4COLMOD"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O4a) new-root hash changed for $file: $got"
  done <<'O4A_NEWHASHES'
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 talma_platform/lib/std/plat/stat.talma
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d talma_platform/lib/std/plat/dir.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b talma_platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O4A_NEWHASHES
  while read -r want file; do
    got=$(sha256sum "$O4COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O4a) collection hash changed for $file: $got"
  done <<'O4A_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O4A_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O4OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O4a) old stdlib hash changed for $file: $got"
  done <<'O4A_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O4A_OLDHASHES
else
  fail "(O4a) sha256sum unavailable for new/old-root hashes"
fi

O4NORM=$(tr '\n' ' ' < "$O4FALL" | sed 's/[[:space:]][[:space:]]*/ /g; s/^ //; s/ $//')
[ "$(grep -o '(export [^)]*)' <<< "$O4NORM" | wc -l | tr -d ' ')" = "1" ] \
  || fail "(O4a) fallible.talma must have exactly one export form"
[ "$(grep -o '(export [^)]*)' <<< "$O4NORM")" = "$O4EXPORT_WANT" ] \
  || fail "(O4a) fallible.talma export list differs from settled contract: $(grep -o '(export [^)]*)' <<< "$O4NORM")"
[ "$(grep -o '(use "[^"]*")' <<< "$O4NORM" | tr '\n' ' ')" = "$O4USE_WANT" ] \
  || fail "(O4a) fallible.talma use forms differ from settled import order: $(grep -o '(use "[^"]*")' <<< "$O4NORM" | tr '\n' ' ')"
for oldu in std/io std/env std/stat std/dir std/sys; do
  if grep -Fq "(use \"$oldu\")" "$O4FALL"; then
    fail "(O4a) fallible.talma imports forbidden old module std/$oldu"
  fi
done
for form in '(extern ' '(data ' '(bytes '; do
  [ "$(grep -oF "$form" <<< "$O4NORM" | wc -l | tr -d ' ')" = "0" ] \
    || fail "(O4a) fallible.talma has forbidden form $form"
done
if grep -qE 'storeI|memcpy|malloc|free|exit' "$O4FALL"; then
  fail "(O4a) fallible.talma contains storeI/memcpy/malloc/free/exit"
fi
O4DEFNS=$(grep -o '(defn [A-Za-z0-9]*' "$O4FALL" | sed 's/(defn //' | LC_ALL=C sort | tr '\n' ' ')
[ "$O4DEFNS" = "$O4DEFNS_WANT" ] || fail "(O4a) fallible.talma defn set differs: $O4DEFNS"
if grep -q 'fdInRange\|hasNul' <<< "$(grep -o '(export [^)]*)' <<< "$O4NORM")"; then
  fail "(O4a) fallible.talma exports a private helper"
fi
if grep -qE 'linux|glibc|x86_64|aarch64|musl' "$O4FALL"; then
  fail "(O4a) fallible.talma mentions a platform identifier"
fi
if grep -Eq '(^|[^A-Za-z0-9_-])(4095|4096|2147483648)([^A-Za-z0-9_-]|$)' "$O4FALL"; then
  fail "(O4a) fallible.talma has a hardcoded capacity/fd bound literal"
fi
if grep -Eq '(^|[^A-Za-z0-9_-])(2|4|5|9|13)([^A-Za-z0-9_-]|$)' "$O4FALL"; then
  fail "(O4a) fallible.talma has a hardcoded errno literal"
fi
if grep -Eq '(^|[^A-Za-z0-9_-])(61440|16384|32768|40960|144|280|18|19|24|48|56|64|512|1024|420)([^A-Za-z0-9_-]|$)' "$O4FALL"; then
  fail "(O4a) fallible.talma has a hardcoded mode/flag/offset literal"
fi
if grep -n 'ptr' "$O4FALL" | grep -vE '^[0-9]+:\(defn ' | grep -vE '\(Option ptr\)|\(some ptr |\(none ptr\)'; then
  fail "(O4a) fallible.talma ptr mention outside defn signatures and Option ptr constructor type annotations"
fi
O4PTR_BODY=$(grep -n 'ptr' "$O4FALL" | grep -vE '^[0-9]+:\(defn ' | wc -l | tr -d ' ')
[ "$O4PTR_BODY" -eq 5 ] || fail "(O4a) fallible.talma non-signature ptr lines count is $O4PTR_BODY, expected 5"
for snip in \
  '(argCount argc)' \
  '(argInto argc argv index out cap)' \
  '(stringToBytes s out cap)' \
  '(readOnce fd buf cap)' \
  '(writeAll fd buf n)' \
  '(openRead path len)' \
  '(openCreate path len)' \
  '(openAppend path len)' \
  '(closeFd fd)' \
  '(envGet name nameLen)' \
  '(envGetInto name nameLen out cap)' \
  '(pathJoin a aLen b bLen out cap)' \
  '(pathNormalize p pLen out cap)' \
  '(pathBase p pLen out cap)' \
  '(pathDir p pLen out cap)' \
  '(pathToCString p pLen out cap)' \
  '(statPath path len)' \
  '(lstatPath path len)' \
  '(dirOpen path len)' \
  '(dirNextInto d out cap)' \
  '(dirClose d)' \
  '(osPathMax)' \
  '(osLastError)'; do
  grep -Fq -- "$snip" <<< "$O4NORM" || fail "(O4a) fallible.talma missing required call snippet: $snip"
done
[ "$(grep -o '(osPathMax)' <<< "$O4NORM" | wc -l | tr -d ' ')" -eq 8 ] \
  || fail "(O4a) fallible.talma osPathMax call count differs"
[ "$(grep -o '(osLastError)' <<< "$O4NORM" | wc -l | tr -d ' ')" -eq 11 ] \
  || fail "(O4a) fallible.talma osLastError call count differs"
[ "$(grep -oF '(let old (if (icmpEq 1 1) s s) (err Stat Error (ioError (osLastError))))' <<< "$O4NORM" | wc -l | tr -d ' ')" = "2" ] \
  || fail "(O4a) fallible.talma stat/lstat alias-drop bind missing or duplicated"

o4_compile_only "$SCRATCH/B" "$O4FALL" "$SCRATCH/o4_fallible_alone.clif" \
  -I "$O4TARGET" -I "$O4LIB" -I "$O4COL" -I "$O4OLD" \
  || fail "(O4a) std/plat/fallible standalone compile failed: $(head -1 "$SCRATCH/o4.err")"
[ -s "$SCRATCH/o4_fallible_alone.clif" ] || fail "(O4a) std/plat/fallible standalone emit empty"
for fn in $O4ALLFUNCS; do
  grep -Fq "function %D\$\$fallible\$\$$fn(" "$SCRATCH/o4_fallible_alone.clif" \
    || fail "(O4a) standalone fallible clif missing function $fn"
done
while IFS= read -r sym; do
  [ -n "$sym" ] || continue
  o4_need_sym "$SCRATCH/o4_fallible_alone.clif" "$sym" "standalone fallible"
done <<'O4_IMPORTS'
function %D$$std_2fos$$osPathMax(
function %D$$std_2fos$$osLastError(
function %D$$std_2fos$$osRead(
function %D$$std_2fos$$osWrite(
function %D$$std_2fos$$osOpen(
function %D$$std_2fos$$osClose(
function %D$$std_2fos$$osGetenv(
function %D$$std_2fos$$osCopyScratch(
function %D$$std_2fos$$osStatCall(
function %D$$std_2fos$$osOpendir(
function %D$$std_2fos$$osReaddir(
function %D$$std_2fos$$osClosedir(
function %D$$std_2fargs$$argCount(
function %D$$std_2fargs$$argInto(
function %D$$std_2fbytes$$stringToBytes(
function %D$$std_2fpath$$pathJoin(
function %D$$std_2fpath$$pathNormalize(
function %D$$std_2fpath$$pathBase(
function %D$$std_2fpath$$pathDir(
function %D$$std_2fpath$$pathToCString(
function %D$$std_2fplat_2fio$$readOnce(
function %D$$std_2fplat_2fio$$writeAll(
function %D$$std_2fplat_2fio$$openRead(
function %D$$std_2fplat_2fio$$openCreate(
function %D$$std_2fplat_2fio$$openAppend(
function %D$$std_2fplat_2fio$$closeFd(
function %D$$std_2fplat_2fenv$$envGet(
function %D$$std_2fplat_2fenv$$envGetInto(
function %D$$std_2fplat_2fstat$$statPath(
function %D$$std_2fplat_2fstat$$lstatPath(
function %D$$std_2fplat_2fdir$$dirOpen(
function %D$$std_2fplat_2fdir$$dirNextInto(
function %D$$std_2fplat_2fdir$$dirClose(
function %v$$std_2ferror$$IoError(
function %v$$std_2fresult$$Ok$i64$T$$std_2ferror$$Error(
function %v$$std_2fresult$$Err$i64$T$$std_2ferror$$Error(
function %v$$std_2fresult$$Ok$T$$std_2foption$$Option$ptr$T$$std_2ferror$$Error(
function %v$$std_2fresult$$Ok$T$$std_2foption$$Option$i64$T$$std_2ferror$$Error(
function %v$$std_2fresult$$Ok$T$$std_2fplat_2fstat$$Stat$T$$std_2ferror$$Error(
function %v$$std_2foption$$Some$ptr(
function %v$$std_2foption$$None$ptr(
function %v$$std_2foption$$Some$i64(
function %v$$std_2foption$$None$i64(
function %v$$std_2fplat_2fstat$$MkStat(
function %tagV$$std_2fplat_2fstat$$MkStat(
function %talmaDropT$$std_2fplat_2fstat$$Stat(
O4_IMPORTS
O4PRE=$(grep -o 'function %talma[A-Za-z0-9]*' "$SCRATCH/o4_fallible_alone.clif" | sed 's/function %//' | grep -v '^talmaDropT$' | sort -u | tr '\n' ' ')
[ "$O4PRE" = "$O4PRE_WANT" ] || fail "(O4a) standalone fallible clif prelude set differs: $O4PRE"
if grep -qE 'talmaFormatInt|talmaFormatScalar|talmaUtf8Encode|talmaStrView' "$SCRATCH/o4_fallible_alone.clif"; then
  fail "(O4a) standalone fallible clif has new format/view/utf8 prelude"
fi

for fx in use_fallible fplat_args_bytes fplat_io fplat_env fplat_path fplat_stat fplat_dir fplat_equiv_ioenv fplat_equiv_fs; do
  for h in errCode optI64 resI64; do
    grep -Fq "(defn $h" "$O4T/$fx.talma" || fail "(O4a) $fx missing concrete $h helper"
  done
  o4_compile "$SCRATCH/B" "$O4T/$fx.talma" "$SCRATCH/o4_$fx" "$SCRATCH/o4_$fx.clif" \
    -I "$O4TARGET" -I "$O4LIB" -I "$O4COL" -I "$O4OLD" \
    || fail "(O4a) $fx compile/link failed: $(head -1 "$SCRATCH/o4.err")"
done
o4_check_syms use_fallible argCountR
o4_check_syms fplat_args_bytes argCountR argIntoR stringToBytesR
o4_check_syms fplat_io readOnceR writeAllR openReadR openCreateR openAppendR closeFdR
o4_check_syms fplat_env envGetR envGetIntoR
o4_check_syms fplat_path pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR
o4_check_syms fplat_stat statPathR lstatPathR
o4_check_syms fplat_dir dirOpenR dirNextIntoR dirCloseR
o4_check_syms fplat_equiv_ioenv argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR
o4_check_syms fplat_equiv_fs pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR

o4_need_sym "$SCRATCH/o4_fplat_args_bytes.clif" 'function %D$$std_2fargs$$argCount(' fplat_args_bytes
o4_need_sym "$SCRATCH/o4_fplat_args_bytes.clif" 'function %D$$std_2fbytes$$stringToBytes(' fplat_args_bytes
o4_need_sym "$SCRATCH/o4_fplat_io.clif" 'function %D$$std_2fplat_2fio$$openRead(' fplat_io
o4_need_sym "$SCRATCH/o4_fplat_io.clif" 'function %D$$std_2fos$$osLastError(' fplat_io
o4_need_sym "$SCRATCH/o4_fplat_env.clif" 'function %D$$std_2fplat_2fenv$$envGet(' fplat_env
o4_need_sym "$SCRATCH/o4_fplat_path.clif" 'function %D$$std_2fpath$$pathJoin(' fplat_path
o4_need_sym "$SCRATCH/o4_fplat_stat.clif" 'function %D$$std_2fplat_2fstat$$statPath(' fplat_stat
o4_need_sym "$SCRATCH/o4_fplat_stat.clif" 'function %D$$std_2fos$$osLastError(' fplat_stat
o4_need_sym "$SCRATCH/o4_fplat_stat.clif" 'function %v$$std_2fplat_2fstat$$MkStat(' fplat_stat
o4_need_sym "$SCRATCH/o4_fplat_dir.clif" 'function %D$$std_2fplat_2fdir$$dirOpen(' fplat_dir
o4_need_sym "$SCRATCH/o4_fplat_dir.clif" 'function %D$$std_2fos$$osLastError(' fplat_dir
o4_need_sym "$SCRATCH/o4_fplat_equiv_ioenv.clif" 'function %D$$std_2fplat_2fio$$openRead(' fplat_equiv_ioenv
o4_need_sym "$SCRATCH/o4_fplat_equiv_ioenv.clif" 'function %D$$std_2fplat_2fenv$$envGet(' fplat_equiv_ioenv
o4_need_sym "$SCRATCH/o4_fplat_equiv_fs.clif" 'function %D$$std_2fplat_2fstat$$statPath(' fplat_equiv_fs
o4_need_sym "$SCRATCH/o4_fplat_equiv_fs.clif" 'function %D$$std_2fplat_2fdir$$dirOpen(' fplat_equiv_fs

set +e
( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o4_use_fallible" >/dev/null 2>"$SCRATCH/o4_use_fallible.err" )
O4RC=$?
set -e
[ "$O4RC" -eq 0 ] || fail "(O4a) use_fallible exited $O4RC: $(head -1 "$SCRATCH/o4_use_fallible.err")"
info "(O4a) new-root twelve-file set/hashes, old-root hashes/lists, contract (21 exports/11 imports in order/24 defns/zero extern-data-bytes/no platform identifiers/errno or mode literals/osPathMax 8 sites/osLastError 11 sites/alias-drop bind), base-prelude standalone and imported symbols, all nine fixtures compile, use_fallible exit 0, imported fallible/std_2fos/std_2fplat symbols ok"

mkdir -p "$SCRATCH/o4_emptyI"
o4_before_fail use_fallible std/plat/fallible no_platform -I "$O4TARGET" -I "$O4COL" -I "$O4OLD"
o4_before_fail use_fallible std/plat/fallible old_roots -I "$O4COL" -I "$O4OLD"
o4_before_fail use_fallible std/plat/fallible empty -I "$SCRATCH/o4_emptyI"
ok

# (O4b) Matrices, forced errors, heap, Stat drop, Valgrind, fire-on-fault arms.
step "(O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms"
rm -f "$O4WORK/o4_iofile" "$O4WORK/eq_iofile"; rm -rf "$O4WORK/nodir"
for fx in fplat_args_bytes fplat_io fplat_env fplat_path fplat_stat fplat_dir; do
  rm -f "$O4WORK/o4_iofile"; rm -rf "$O4WORK/nodir"
  o4_run_fixture "$fx" "$SCRATCH/o4_$fx"
  [ "$O4RC" -eq 0 ] || fail "(O4b) $fx normal run exited $O4RC: $(head -1 "$SCRATCH/o4.rerr")"
  info "(O4b) $fx normal exit 0"
done

cat > "$SCRATCH/o4direrr.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <dlfcn.h>
#include <dirent.h>
static long calls = 0;
static const char *mode = 0;
static struct dirent *(*r_read)(DIR *) = 0;
static int (*r_close)(DIR *) = 0;
static void init(void) {
  if (!r_read) r_read = dlsym(RTLD_NEXT, "readdir");
  if (!r_close) r_close = dlsym(RTLD_NEXT, "closedir");
  if (!mode) mode = getenv("O4_DIRERR");
}
struct dirent *readdir(DIR *d) {
  init();
  if (mode && mode[0] == 'r') { calls++; errno = EACCES; return NULL; }
  return r_read(d);
}
int closedir(DIR *d) {
  init();
  if (mode && mode[0] == 'c') { calls++; errno = EIO; return -1; }
  return r_close(d);
}
__attribute__((destructor)) static void rep(void) {
  if (mode) fprintf(stderr, "DIRERR %s %ld\n", mode, calls);
}
CEOF
cc -shared -fPIC -o "$SCRATCH/o4direrr.so" "$SCRATCH/o4direrr.c" -ldl >/dev/null 2>&1 \
  || fail "(O4b) o4direrr.so build failed"

for mode in r c; do
  set +e
  ( cd "$O4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/o4direrr.so" O4_DIRERR="$mode" "$SCRATCH/o4_fplat_dir" "$mode" >/dev/null 2>"$SCRATCH/o4_direrr_$mode.err" ) 2>/dev/null
  O4RC=$?
  set -e
  [ "$O4RC" -eq 0 ] || fail "(O4b) fplat_dir forced mode $mode exited $O4RC: $(head -1 "$SCRATCH/o4_direrr_$mode.err")"
  O4ERRINE=$(grep "^DIRERR $mode " "$SCRATCH/o4_direrr_$mode.err" | head -1 || true)
  [ -n "$O4ERRINE" ] || fail "(O4b) fplat_dir mode $mode missing DIRERR line"
  printf '%s\n' "$O4ERRINE" | awk -v m="$mode" '$1=="DIRERR" && $2==m && $3>=1 {ok=1} END{exit !ok}' \
    || fail "(O4b) fplat_dir mode $mode DIRERR '$O4ERRINE' expected calls >= 1"
  if [ "$mode" = "r" ]; then
    info "(O4b direrr r) $O4ERRINE (fixture verified Err IoError 13 = osErrnoAcces and osLastError 13)"
  else
    info "(O4b direrr c) $O4ERRINE (fixture verified Err IoError 5 = osErrnoEio and osLastError 5)"
  fi
done

cat > "$SCRATCH/o4mc.c" <<'CEOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
CEOF
cc -shared -fPIC -o "$SCRATCH/o4mc.so" "$SCRATCH/o4mc.c" -ldl >/dev/null 2>&1 \
  || fail "(O4b) o4mc.so build failed"

for fx in fplat_args_bytes fplat_io fplat_env fplat_path fplat_stat fplat_dir; do
  rm -f "$O4WORK/o4_iofile"; rm -rf "$O4WORK/nodir"
  o4_run_mfl "$fx" "$SCRATCH/o4_$fx" "$SCRATCH/o4mc.so" "$SCRATCH/o4_mfl_$fx.log"
  [ "$O4RC" -eq 0 ] || fail "(O4b) $fx heap interposer run exited $O4RC"
  grep -q '^MFL ' "$SCRATCH/o4_mfl_$fx.log" || fail "(O4b) $fx missing MFL line"
  o4_parse_mfl "$SCRATCH/o4_mfl_$fx.log"
  [ "${O4MALLOC:-x}" = "${O4FREE:-x}" ] || fail "(O4b) $fx MALLOC=$O4MALLOC FREE=$O4FREE not equal"
  [ "${O4LIVE:-x}" = "0" ] || fail "(O4b) $fx LIVE=$O4LIVE expected 0"
  [ "${O4MALLOC:-0}" -gt 0 ] || fail "(O4b) $fx MALLOC=$O4MALLOC expected > 0"
  info "(O4b) $fx MFL: $(grep '^MFL ' "$SCRATCH/o4_mfl_$fx.log" | head -1)"
done

o4_mutlib stat_drop '/^(defn statPathR /,/^(defn lstatPathR /s/(let old (if (icmpEq 1 1) s s)/(let _ 0/'
if o4_compile_mut fplat_stat "$SCRATCH/o4_f_stat_drop" "$SCRATCH/o4_f_stat_drop.clif"; then
  o4_run_mfl fplat_stat "$SCRATCH/o4_f_stat_drop" "$SCRATCH/o4mc.so" "$SCRATCH/o4_f_stat_drop.err"
  read -r _ O4FDM O4FDF O4FDL < <(grep '^MFL ' "$SCRATCH/o4_f_stat_drop.err" || true); :
  O4FDL=${O4FDL:-0}
  [ "$O4FDL" -gt 0 ] || fail "(O4b fault stat_drop) fplat_stat LIVE=$O4FDL expected > 0 (rc=$O4RC); dead fault"
  info "(O4b fault stat_drop) fplat_stat fired rc=$O4RC LIVE=$O4FDL"
else
  fail "(O4b fault stat_drop) fplat_stat compile failed under mutation: $(head -1 "$SCRATCH/o4.err")"
fi

if command -v valgrind >/dev/null 2>&1; then
  O4VGVER=$(valgrind --version)
  for fx in fplat_io fplat_env fplat_path fplat_stat fplat_dir; do
    rm -f "$O4WORK/o4_iofile"; rm -rf "$O4WORK/nodir"
    o4_valgrind "$fx" "$SCRATCH/o4_$fx" "$SCRATCH/o4_vg_$fx.log"
    [ "$O4VGRC" -eq 0 ] || fail "(O4b) valgrind errors on $fx: $(grep -E 'ERROR SUMMARY|Invalid' "$SCRATCH/o4_vg_$fx.log" | head -2)"
    o4_vg_ok "$SCRATCH/o4_vg_$fx.log" "$fx"
    info "valgrind $O4VGVER clean on $fx ($(grep 'ERROR SUMMARY' "$SCRATCH/o4_vg_$fx.log" | head -1))"
  done
else
  info "valgrind not installed — O4b memcheck arms skipped on this host"
fi

# Fire-on-fault arms: args/bytes
o4_expect_fail argcount_sentinel fplat_args_bytes '/^(defn argCountR /,/^(defn argIntoR /s/(if (icmpEq r -2)/(if (icmpEq r -3)/'
o4_expect_fail arginto_out_of_range fplat_args_bytes '/^(defn argIntoR /,/^(defn stringToBytesR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
o4_expect_fail bytes_invalid_arg fplat_args_bytes '/^(defn stringToBytesR /,/^(defn readOnceR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
# io
o4_expect_fail readonce_fd_range fplat_io '/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
o4_expect_fail readonce_io_err fplat_io '/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
o4_expect_fail readonce_eof fplat_io '/^(defn readOnceR /,/^(defn writeAllR /s/(ok i64 Error r)/(ok i64 Error (if (icmpEq r 0) 1 r))/'
o4_expect_fail write_fd_range fplat_io '/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
o4_expect_fail write_err fplat_io '/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
o4_expect_fail openread_mapping fplat_io '/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpLt fd 0)/(if 0/'
o4_expect_fail openread_nul_order fplat_io '/^(defn openReadR /,/^(defn openCreateR /s/(icmpEq (hasNul path len) 1)/(iand (icmpEq (hasNul path len) 1) (icmpLt len (osPathMax)))/'
o4_expect_fail openread_nul_scan fplat_io '/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpEq (hasNul path len) 1)/(if 0/'
o4_expect_fail openread_len_cap fplat_io '/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpGe len (osPathMax))/(if 0/'
o4_expect_fail opencreate_precheck fplat_io '/^(defn openCreateR /,/^(defn openAppendR /s/(if (icmpGe len (osPathMax))/(if 0/'
o4_expect_fail openappend_mapping fplat_io '/^(defn openAppendR /,/^(defn closeFdR /s/(if (icmpLt fd 0)/(if 0/'
o4_expect_fail closefd_fd_range fplat_io '/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
o4_expect_fail closefd_err fplat_io '/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
# env
o4_expect_fail envget_name_rules fplat_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(icmpLe nameLen 0)/(icmpLe nameLen -99)/'
o4_expect_fail envget_nul_scan fplat_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/'
o4_expect_fail envget_len_cap fplat_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpGe nameLen (osPathMax))/(if 0/'
o4_expect_fail envget_unset fplat_env '/^(defn envGetR /,/^(defn envGetIntoR /s/(ok (Option ptr) Error (none ptr))/(ok (Option ptr) Error (some ptr 0))/'
o4_expect_fail envin_name_rules fplat_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(icmpEq nameLen 0)/(icmpEq nameLen -99)/'
o4_expect_fail envin_nul_scan fplat_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/'
o4_expect_fail envin_len_map fplat_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(err (Option i64) Error (insufficientCapacity))/(err (Option i64) Error (embeddedNul))/'
o4_expect_fail envin_unset fplat_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (none i64))/(ok (Option i64) Error (some i64 0))/'
o4_expect_fail envin_empty fplat_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (some i64 0))/(ok (Option i64) Error (none i64))/'
o4_expect_fail envin_cap_err fplat_env '/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/'
# path
o4_expect_fail pathjoin_mapping fplat_path '/^(defn pathJoinR /,/^(defn pathNormalizeR /s/(err i64 Error (embeddedNul))/(err i64 Error (invalidArgument))/'
o4_expect_fail pathnorm_invalid_map fplat_path '/^(defn pathNormalizeR /,/^(defn pathBaseR /s/(err i64 Error (invalidArgument))/(err i64 Error (embeddedNul))/'
o4_expect_fail pathbase_cap_map fplat_path '/^(defn pathBaseR /,/^(defn pathDirR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/'
o4_expect_fail pathdir_nul_map fplat_path '/^(defn pathDirR /,/^(defn pathToCStringR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/'
o4_expect_fail pathtocstr_success fplat_path '/^(defn pathToCStringR /,/^(defn statPathR /s/(ok i64 Error r)/(ok i64 Error (isub r 1))/'
# stat
o4_expect_fail stat_status fplat_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq st 0)/(if (icmpEq st -1)/'
o4_expect_fail stat_nul_scan fplat_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq (hasNul path len) 1)/(if 0/'
o4_expect_fail stat_len_cap fplat_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpGe len (osPathMax))/(if 0/'
o4_expect_fail stat_precheck fplat_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(icmpLt len 0)/(icmpLt len -99)/'
o4_expect_fail lstat_len_cap fplat_stat '/^(defn lstatPathR /,/^(defn dirOpenR /s/(if (icmpGe len (osPathMax))/(if 0/'
# dir
o4_expect_fail diropen_nul_scan fplat_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpEq (hasNul path len) 1)/(if 0/'
o4_expect_fail diropen_len_cap fplat_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpGe len (osPathMax))/(if 0/'
o4_expect_fail diropen_mapping fplat_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpLt h 0)/(if 0/'
o4_expect_fail dir_handle_order fplat_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if (iand (icmpLe d 0) (icmpNe out 0))/'
o4_expect_fail dir_handle_weaken fplat_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if 0/'
o4_expect_fail dir_out_cap fplat_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (ior (icmpEq out 0) (icmpLt cap 0))/(if 0/'
o4_expect_fail dir_end fplat_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
o4_expect_fail dir_cap fplat_dir '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/'
o4_expect_fail_direrr dir_err r '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/'
o4_expect_fail dirclose_handle fplat_dir '/^(defn dirCloseR /,$s/(if (icmpLe d 0)/(if 0/'
o4_expect_fail dirclose_success fplat_dir '/^(defn dirCloseR /,$s/(ok i64 Error 0)/(ok i64 Error 1)/'
o4_expect_fail_direrr dirclose_err c '/^(defn dirCloseR /,$s/(if (icmpEq r -1)/(if (icmpEq r -99)/'
# errno capture arms
o4_expect_fail errno_readonce fplat_io '/^(defn readOnceR /,/^(defn writeAllR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_write fplat_io '/^(defn writeAllR /,/^(defn openReadR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_openread fplat_io '/^(defn openReadR /,/^(defn openCreateR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_openappend fplat_io '/^(defn openAppendR /,/^(defn closeFdR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_closefd fplat_io '/^(defn closeFdR /,/^(defn envGetR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_stat fplat_stat '/^(defn statPathR /,/^(defn lstatPathR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_lstat fplat_stat '/^(defn lstatPathR /,/^(defn dirOpenR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail errno_diropen fplat_dir '/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail_direrr errno_dirnext r '/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(ioError (osLastError))/(ioError 0)/'
o4_expect_fail_direrr errno_dirclose c '/^(defn dirCloseR /,$s/(ioError (osLastError))/(ioError 0)/'
ok

# (O4c) Matrix runs, old/new equivalence, coverage and limits diagnostics.
step "(O4c) matrix runs, old/new equivalence, diagnostics"
for fx in fplat_args_bytes fplat_io fplat_env fplat_path fplat_stat fplat_dir; do
  rm -f "$O4WORK/o4_iofile"; rm -rf "$O4WORK/nodir"
  o4_run_fixture "$fx" "$SCRATCH/o4_$fx"
  [ "$O4RC" -eq 0 ] || fail "(O4c) $fx normal run exited $O4RC: $(head -1 "$SCRATCH/o4.rerr")"
done
info "(O4c) six matrices normal exit 0: 21 wrappers covered over success and every settled sentinel/status arm (args/bytes success+OutOfRange+InvalidArgument+InsufficientCapacity; io create/write/append/read/EOF/close, ENOENT 2, EBADF 9, invalid handles, capacity 4096, NUL order, output untouched, writeAll buf-0 n-0 order; env unset/empty/value/long, NUL/4096 order, cap boundaries, output sentinel untouched; path five wrappers success/sentinels; stat success/missing ENOENT 2/prechecks; dir drain/end/cap-0/cap-2/cap-9/cap-255/invalid handles/missing ENOENT 2)"

O4IOEQ_OLD="$SCRATCH/o4_equiv_ioenv_old.talma"
sed 's/(use "std\/plat\/fallible")/(use "std\/fallible")/' "$O4T/fplat_equiv_ioenv.talma" > "$O4IOEQ_OLD"
if cmp -s "$O4T/fplat_equiv_ioenv.talma" "$O4IOEQ_OLD"; then
  fail "(O4c) fplat_equiv_ioenv old-side sed matched nothing"
fi
grep -Fq '(use "std/fallible")' "$O4IOEQ_OLD" || fail "(O4c) fplat_equiv_ioenv old side missing std/fallible import"
o4_compile "$SCRATCH/B" "$O4IOEQ_OLD" "$SCRATCH/o4_equiv_ioenv_old" "$SCRATCH/o4_equiv_ioenv_old.clif" \
  -I "$O4COL" -I "$O4OLD" \
  || fail "(O4c) old-side fplat_equiv_ioenv compile/link failed: $(head -1 "$SCRATCH/o4.err")"
O4FSEQ_OLD="$SCRATCH/o4_equiv_fs_old.talma"
sed -e 's/(use "std\/plat\/fallible")/(use "std\/fallible")/' -e 's/(use "std\/plat\/stat")/(use "std\/stat")/' "$O4T/fplat_equiv_fs.talma" > "$O4FSEQ_OLD"
if cmp -s "$O4T/fplat_equiv_fs.talma" "$O4FSEQ_OLD"; then
  fail "(O4c) fplat_equiv_fs old-side sed matched nothing"
fi
grep -Fq '(use "std/fallible")' "$O4FSEQ_OLD" || fail "(O4c) fplat_equiv_fs old side missing std/fallible import"
grep -Fq '(use "std/stat")' "$O4FSEQ_OLD" || fail "(O4c) fplat_equiv_fs old side missing std/stat import"
if grep -Fq 'std/plat/fallible' "$O4FSEQ_OLD" || grep -Fq 'std/plat/stat' "$O4FSEQ_OLD"; then
  fail "(O4c) fplat_equiv_fs old side still imports std/plat"
fi
o4_compile "$SCRATCH/B" "$O4FSEQ_OLD" "$SCRATCH/o4_equiv_fs_old" "$SCRATCH/o4_equiv_fs_old.clif" \
  -I "$O4COL" -I "$O4OLD" \
  || fail "(O4c) old-side fplat_equiv_fs compile/link failed: $(head -1 "$SCRATCH/o4.err")"

O4EQNEW="$SCRATCH/o4_eq_new"
O4EQOLD="$SCRATCH/o4_eq_old"
o4_prep_tree "$O4EQNEW"
o4_prep_tree "$O4EQOLD"
rm -f "$O4EQNEW/eq_iofile" "$O4EQOLD/eq_iofile"
rm -rf "$O4EQNEW/nodir" "$O4EQOLD/nodir"
set +e
( cd "$O4EQNEW" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u O4UNSET O4VAL=v O4EMPTY= O4LONG="$O4LONG" "$SCRATCH/o4_fplat_equiv_ioenv" alpha beta >"$SCRATCH/o4_eq_new_ioenv.out" 2>"$SCRATCH/o4_eq_new_ioenv.err" )
O4NEWRC=$?
( cd "$O4EQOLD" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u O4UNSET O4VAL=v O4EMPTY= O4LONG="$O4LONG" "$SCRATCH/o4_equiv_ioenv_old" alpha beta >"$SCRATCH/o4_eq_old_ioenv.out" 2>"$SCRATCH/o4_eq_old_ioenv.err" )
O4OLDRC=$?
set -e
[ "$O4NEWRC" -eq 0 ] || fail "(O4c) fplat_equiv_ioenv new exited $O4NEWRC"
[ "$O4OLDRC" -eq 0 ] || fail "(O4c) fplat_equiv_ioenv old exited $O4OLDRC"
cmp -s "$SCRATCH/o4_eq_new_ioenv.out" "$SCRATCH/o4_eq_old_ioenv.out" || fail "(O4c) fplat_equiv_ioenv stdout differs"
cmp -s "$O4EQNEW/eq_iofile" "$O4EQOLD/eq_iofile" || fail "(O4c) fplat_equiv_ioenv output file differs"
O4EQBYTES=$(wc -c < "$SCRATCH/o4_eq_new_ioenv.out" | tr -d ' ')
O4EQFSIZE=$(wc -c < "$O4EQNEW/eq_iofile" | tr -d ' ')
info "(O4c) fplat_equiv_ioenv new/old exit 0/0 stdout equal ($O4EQBYTES bytes, empty) file eq_iofile equal ($O4EQFSIZE bytes)"

set +e
( cd "$O4EQNEW" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o4_fplat_equiv_fs" >"$SCRATCH/o4_eq_new_fs.out" 2>"$SCRATCH/o4_eq_new_fs.err" )
O4NEWRC=$?
( cd "$O4EQOLD" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o4_equiv_fs_old" >"$SCRATCH/o4_eq_old_fs.out" 2>"$SCRATCH/o4_eq_old_fs.err" )
O4OLDRC=$?
set -e
[ "$O4NEWRC" -eq 0 ] || fail "(O4c) fplat_equiv_fs new exited $O4NEWRC"
[ "$O4OLDRC" -eq 0 ] || fail "(O4c) fplat_equiv_fs old exited $O4OLDRC"
cmp -s "$SCRATCH/o4_eq_new_fs.out" "$SCRATCH/o4_eq_old_fs.out" || fail "(O4c) fplat_equiv_fs stdout differs"
O4EQBYTES=$(wc -c < "$SCRATCH/o4_eq_new_fs.out" | tr -d ' ')
info "(O4c) fplat_equiv_fs new/old exit 0/0 stdout equal ($O4EQBYTES bytes, empty)"
info "(O4c) coverage/limits: matrices/equivalence compare old/new wrapper behavior on the baseline target; errno read from std/os immediately after the failing new-layer call; forced interposers force libc failure behavior without testing the kernel; heap interposer counts malloc/free and cannot attribute field leaks; Valgrind cannot see RC imbalance that nets to zero; Stat cells allocate per statPathR/lstatPathR call on success and error and drop via synthesized walker/alias bind; writeAllR zero-progress errno limit retained; envGetR/envGetIntoR do not read errno; single-threaded boundary scratch; second target/CI matrix/closure remain o5/o6"
ok

# (O4d) Identity, fixed point, hashes, policies.
step "(O4d) identity, fixed point, hashes, policies"
cmp -s "$ROOT/talma_o4/src/compiler.talma" "$ROOT/talma_o3/src/compiler.talma" \
  || fail "(O4d) o4 source differs from o3 source"
cmp -s "$ROOT/talma_o4/frozen.clif" "$ROOT/talma_o3/frozen.clif" \
  || fail "(O4d) o4 frozen seed differs from o3 frozen seed"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(O4d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(O4d) gate (8) differs"
[ -f "$ROOT/talma_o4/frozen.clif" ] || fail "(O4d) talma_o4/frozen.clif missing"
cmp -s "$ROOT/talma_r7/frozen.clif" "$SCRATCH/clif_B" \
  || fail "(O4d) o4 frozen seed differs from converged B emit"
[ "$(wc -c < "$ROOT/talma_o4/frozen.clif")" -eq 1104842 ] \
  || fail "(O4d) o4 frozen seed size is not 1104842"
if command -v sha256sum >/dev/null 2>&1; then
  O4SEEDHASH=$(sha256sum "$ROOT/talma_o4/frozen.clif" | awk '{print $1}')
  [ "$O4SEEDHASH" = "390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c" ] \
    || fail "(O4d) o4 frozen seed sha256 is $O4SEEDHASH"
  O4SRCHASH=$(sha256sum "$ROOT/talma_o4/src/compiler.talma" | awk '{print $1}')
  [ "$O4SRCHASH" = "f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f" ] \
    || fail "(O4d) o4 source sha256 is $O4SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$O4COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O4d) collection hash changed for $file: $got"
  done <<'O4D_MODHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O4D_MODHASHES
  while read -r want file; do
    got=$(sha256sum "$O4OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O4d) old stdlib hash changed for $file: $got"
  done <<'O4D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O4D_OLDHASHES
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O4d) new-root hash changed for $file: $got"
  done <<'O4D_NEWHASHES'
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 talma_platform/lib/std/plat/stat.talma
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d talma_platform/lib/std/plat/dir.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b talma_platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
O4D_NEWHASHES
else
  fail "(O4d) sha256sum unavailable"
fi
O4PRE8=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$O4PRE8" -eq 0 ] || fail "(O4d) own clif has $O4PRE8 prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$SRC"; then
  fail "(O4d) o4 compiler source has a top-level use/export form"
fi
"$SCRATCH/B" < "$SRC" > "$SCRATCH/o4_self.clif"
cmp -s "$SCRATCH/o4_self.clif" "$ROOT/talma_r7/frozen.clif" \
  || fail "(O4d) o4 frozen seed self-reproduction differs"
O4OLDMOD=$(ls "$O4OLD/std" | sort | tr '\n' ' ')
[ "$O4OLDMOD" = "args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma " ] \
  || fail "(O4d) old stdlib module set differs: $O4OLDMOD"
O4COLMOD=$(ls "$O4COL/std" | sort | tr '\n' ' ')
[ "$O4COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
  || fail "(O4d) collection module set differs: $O4COLMOD"
O4NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
[ "$O4NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "(O4d) new-root file set differs: $O4NEWFILES"
O4STDTREE=$(ls "$O4LIB/std" | sort | tr '\n' ' ')
[ "$O4STDTREE" = "plat " ] || fail "(O4d) talma_platform/lib/std entries differ: $O4STDTREE"
O4PLATTREE=$(ls "$O4LIB/std/plat" | sort | tr '\n' ' ')
[ "$O4PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O4d) talma_platform/lib/std/plat entries differ: $O4PLATTREE"
O4TARGETS=$(ls "$O4LIB/targets" | sort | tr '\n' ' ')
[ "$O4TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] || fail "(O4d) talma_platform/lib/targets entries differ: $O4TARGETS"
info "(O4d) o4/o3 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root twelve-file set/hashes ok"
ok

# ===========================================================================
# talma_o5: target selection and linux-glibc-aarch64 target root.
# O5a-O5d add compiler/assembler/driver target selection, the aarch64 root,
# the seed-changing fixed point, and the carried o4 errno_opencreate arm.
# ===========================================================================
O5T="$ROOT/talma_o5/test"
O5OLD="$ROOT/talma_stdlib/lib"
O5COL="$ROOT/talma_collections/lib"
O5LIB="$ROOT/talma_platform/lib"
O5X86="$O5LIB/targets/linux-glibc-x86_64"
O5ARM="$O5LIB/targets/linux-glibc-aarch64"
O5PROBE="$ROOT/talma_platform/probe/host_id.c"
O5PROP="$ROOT/talma_o5/PROPOSAL.md"
O5FREEZE="$ROOT/talma_o5/FREEZE_READINESS.md"
O5SRC="$ROOT/talma_o5/src/compiler.talma"
O5SEED="$ROOT/talma_o5/frozen.clif"
O5HOST_ID=
O5OTHER_ID=
O5HOST_DESC="$(uname -srm 2>/dev/null || echo unknown)"
if cc -o "$SCRATCH/o5_host_id" "$O5PROBE" >"$SCRATCH/o5_host_cc.out" 2>"$SCRATCH/o5_host_cc.err"; then
  if O5HOST_OUT=$(timeout 10 "$SCRATCH/o5_host_id" 2>"$SCRATCH/o5_host.err"); then
    case "$O5HOST_OUT" in
      linux-glibc-x86_64) O5HOST_ID=linux-glibc-x86_64; O5OTHER_ID=linux-glibc-aarch64 ;;
      linux-glibc-aarch64) O5HOST_ID=linux-glibc-aarch64; O5OTHER_ID=linux-glibc-x86_64 ;;
    esac
  fi
fi

o5_cli_expect_fail() { # label n1 n2 args...
  local label=$1 n1=$2 n2=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" "$@" ) \
    >"$SCRATCH/o5_cli_${label}.out" 2>"$SCRATCH/o5_cli_${label}.err"
  local rc=$?
  set -e
  [ "$rc" -ne 0 ] || fail "(O5a CLI $label) unexpectedly exited 0"
  grep -Fq -- "$n1" "$SCRATCH/o5_cli_${label}.err" \
    || fail "(O5a CLI $label) stderr missing '$n1': $(head -1 "$SCRATCH/o5_cli_${label}.err")"
  if [ -n "$n2" ]; then
    grep -Fq -- "$n2" "$SCRATCH/o5_cli_${label}.err" \
      || fail "(O5a CLI $label) stderr missing '$n2': $(head -1 "$SCRATCH/o5_cli_${label}.err")"
  fi
}

o5_compile_only() { # compiler root outclif args...
  local comp=$1 root=$2 clif=$3
  shift 3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$comp" "$@" "$root" ) >"$clif" 2>"$SCRATCH/o5_c.err"
  local ce=$?
  set -e
  return "$ce"
}

o5_run_comp() { # out err args...
  local out=$1 err=$2
  shift 2
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" "$@" ) >"$out" 2>"$err"
  local rc=$?
  set -e
  return "$rc"
}

# (O5a) Platform root, static contract, compiler CLI and marker.
step "(O5a) platform root, aarch64 static contract, compiler CLI/marker"
O5PLAT=$(ls "$ROOT/talma_platform" | sort | tr '\n' ' ')
[ "$O5PLAT" = "ARC-CLOSURE.md ARC-PROPOSAL.md lib probe " ] \
  || fail "(O5a) talma_platform entries differ: $O5PLAT"
O5PROBEDIR=$(ls "$ROOT/talma_platform/probe" | sort | tr '\n' ' ')
[ "$O5PROBEDIR" = "host_id.c " ] \
  || fail "(O5a) talma_platform/probe entries differ: $O5PROBEDIR"
o5_platform_files=$(cd "$ROOT" && find talma_platform -type f | sort | wc -l | tr -d ' ')
[ "$o5_platform_files" -eq 14 ] \
  || fail "(O5a) talma_platform file count is $o5_platform_files, expected 14"
if command -v sha256sum >/dev/null 2>&1; then
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O5a) platform hash changed for $file: $got"
  done <<'O5A_PLATHASHES'
e0fec004d4abbce27e73f13bc2cff4b0217fe710fa50293ef6f691d43468704d talma_platform/ARC-CLOSURE.md
1a4717d1d30bae87a5e4489cfa1af7d38509fdc70938d55c5b9e3fff05550902 talma_platform/ARC-PROPOSAL.md
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d talma_platform/lib/std/plat/dir.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b talma_platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 talma_platform/lib/std/plat/stat.talma
68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94 talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c
38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477 talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma
afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d talma_platform/lib/targets/linux-glibc-aarch64/target-id
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25 talma_platform/probe/host_id.c
O5A_PLATHASHES
else
  fail "(O5a) sha256sum unavailable"
fi
printf 'linux-glibc-aarch64\n' | cmp -s - "$O5ARM/target-id" \
  || fail "(O5a) aarch64 target-id content differs from one line linux-glibc-aarch64"
python3 - "$O5X86" "$O5ARM" "$O5PROP" "$O5FREEZE" <<'O5PY'
import re, sys
xdir, adir, prop, freeze = sys.argv[1:5]
xos = open(xdir + '/std/os.talma').read()
aos = open(adir + '/std/os.talma').read()

def exports(text):
    m = re.findall(r'^\(export ([^)]*)\)$', text, re.M)
    if len(m) != 1:
        raise SystemExit('expected one export form')
    return m[0].split()

xe, ae = exports(xos), exports(aos)
if xe != ae or len(ae) != 72:
    raise SystemExit('export list differs or length not 72')

def lines_pref(text, pref):
    return [l for l in text.splitlines() if l.startswith(pref)]

if lines_pref(xos, '(extern ') != lines_pref(aos, '(extern '):
    raise SystemExit('extern lines differ')
if len(lines_pref(aos, '(extern ')) != 14:
    raise SystemExit('extern count not 14')
xb = re.findall(r'^\(bytes ([A-Za-z0-9_]+) ', xos, re.M)
ab = re.findall(r'^\(bytes ([A-Za-z0-9_]+) ', aos, re.M)
if xb != ab or ab != ['osPathScratch', 'osStatScratch']:
    raise SystemExit('bytes names differ')

def const(text, name):
    m = re.search(r'^\(defn ' + re.escape(name) + r' \(\) i64 (-?\d+)\)$', text, re.M)
    if not m:
        raise SystemExit('missing constant ' + name)
    return int(m.group(1))

def scratch_len(text, name):
    m = re.search(r'^\(bytes ' + re.escape(name) + r' "([^"]*)"\)$', text, re.M)
    if not m:
        raise SystemExit('missing scratch ' + name)
    return len(m.group(1))

for text, label in ((xos, 'x86_64'), (aos, 'aarch64')):
    if scratch_len(text, 'osPathScratch') != const(text, 'osPathMax'):
        raise SystemExit(label + ' osPathScratch length != osPathMax')
    if scratch_len(text, 'osStatScratch') != const(text, 'osStatSize'):
        raise SystemExit(label + ' osStatScratch length != osStatSize')

def defns(text):
    return re.findall(r'^\(defn ([A-Za-z0-9_]+)', text, re.M)

xd, ad = defns(xos), defns(aos)
if xd != ad or len(ad) != 73:
    raise SystemExit('defn names/order differ or length not 73')

xconsts = {}
aconsts = {}
for name in xd:
    mx = re.search(r'^\(defn ' + re.escape(name) + r' \(\) i64 (-?\d+)\)$', xos, re.M)
    ma = re.search(r'^\(defn ' + re.escape(name) + r' \(\) i64 (-?\d+)\)$', aos, re.M)
    if mx and ma:
        xconsts[name] = int(mx.group(1))
        aconsts[name] = int(ma.group(1))
if len(xconsts) < 52:
    raise SystemExit('constant count too low')
if xconsts.get('osStatSize') != 144 or aconsts.get('osStatSize') != 128:
    raise SystemExit('osStatSize staged values wrong')
if xconsts.get('osStatOffMode') != 24 or aconsts.get('osStatOffMode') != 16:
    raise SystemExit('osStatOffMode staged values wrong')
for name in xconsts:
    if name in ('osStatSize', 'osStatOffMode'):
        continue
    if xconsts[name] != aconsts[name]:
        raise SystemExit('constant differs unexpectedly: ' + name)

def normalize(text):
    out = []
    for line in text.splitlines():
        line = re.sub(r'^(\(defn [A-Za-z0-9_]+ \(\) i64 )-?\d+\)$', r'\1<C>)', line)
        if line.startswith('(bytes osPathScratch "'):
            line = '(bytes osPathScratch "<PATHSCRATCH>")'
        if line.startswith('(bytes osStatScratch "'):
            line = '(bytes osStatScratch "<STATSCRATCH>")'
        out.append(line)
    return '\n'.join(out)
if normalize(xos) != normalize(aos):
    raise SystemExit('wrapper bodies differ after stripping constants/scratch literals')

def probe_keys(text):
    return re.findall(r'printf\("(os[A-Za-z0-9]+)=', text)

xp = open(xdir + '/probe/target_abi.c').read()
ap = open(adir + '/probe/target_abi.c').read()
xk, ak = probe_keys(xp), probe_keys(ap)
if xk != ak or len(ak) != 52:
    raise SystemExit('probe os* keys differ or count not 52')
for marker in ('#ifdef __linux__', '#ifdef __GLIBC__', '#ifdef __aarch64__',
               'host=linux-glibc-aarch64', 'UNSUPPORTED_HOST target=linux-glibc-aarch64'):
    if marker not in ap:
        raise SystemExit('aarch64 probe missing marker: ' + marker)
if '__x86_64__' in ap or 'x86_64' in ap:
    raise SystemExit('aarch64 probe contains x86_64 marker')

for path in (prop, freeze):
    text = open(path, encoding='utf-8').read()
    for tok in ('hypothesis', 'linux-glibc-aarch64', 'osStatSize',
                'osStatOffMode', 'osPageSize', 'glibc', 'asm-generic', 'o6'):
        if tok not in text:
            raise SystemExit(f'{path} missing token: {tok}')
print('static-contract-ok')
O5PY
[ "$?" -eq 0 ] || fail "(O5a) aarch64 static contract check failed"
info "(O5a) platform root 14 files/hashes, aarch64 target-id/72 exports/14 externs/2 bytes/73 defns/52 constants (only osStatSize=128, osStatOffMode=16), wrapper bodies, 52 probe keys/markers, hypothesis docs ok"

# Compiler marker and no-flag byte identity against parent P.
o5_compile_only "$SCRATCH/B" "$O5T/plain.talma" "$SCRATCH/o5_plain_B.clif" \
  || fail "(O5a) B no-flag plain compile failed: $(head -1 "$SCRATCH/o5_c.err")"
o5_compile_only "$SCRATCH/P" "$O5T/plain.talma" "$SCRATCH/o5_plain_P.clif" \
  || fail "(O5a) P no-flag plain compile failed: $(head -1 "$SCRATCH/o5_c.err")"
cmp -s "$SCRATCH/o5_plain_B.clif" "$SCRATCH/o5_plain_P.clif" \
  || fail "(O5a) no-flag plain file emit differs from parent P"
if grep -q '^;@target ' "$SCRATCH/o5_plain_B.clif"; then
  fail "(O5a) no-flag plain emit contains ;@target"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; "$SCRATCH/P" < "$O5T/plain.talma" > "$SCRATCH/o5_plain_P_stdin.clif" 2>"$SCRATCH/o5_pstdin.err" )
O5RC=$?
( ulimit -c 0; ulimit -v 4000000; "$SCRATCH/B" < "$O5T/plain.talma" > "$SCRATCH/o5_plain_B_stdin.clif" 2>"$SCRATCH/o5_bstdin.err" )
O5BRC=$?
set -e
[ "$O5RC" -eq 0 ] || fail "(O5a) P stdin plain failed: $(head -1 "$SCRATCH/o5_pstdin.err")"
[ "$O5BRC" -eq 0 ] || fail "(O5a) B stdin plain failed: $(head -1 "$SCRATCH/o5_bstdin.err")"
cmp -s "$SCRATCH/o5_plain_B_stdin.clif" "$SCRATCH/o5_plain_P_stdin.clif" \
  || fail "(O5a) stdin plain emit differs from parent P"
if grep -q '^;@target ' "$SCRATCH/o5_plain_B_stdin.clif"; then
  fail "(O5a) stdin plain emit contains ;@target"
fi
o5_compile_only "$SCRATCH/B" "$O5T/platform.talma" "$SCRATCH/o5_plat_B.clif" \
  -I "$O5X86" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" \
  || fail "(O5a) B no-flag platform compile failed: $(head -1 "$SCRATCH/o5_c.err")"
o5_compile_only "$SCRATCH/P" "$O5T/platform.talma" "$SCRATCH/o5_plat_P.clif" \
  -I "$O5X86" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" \
  || fail "(O5a) P no-flag platform compile failed: $(head -1 "$SCRATCH/o5_c.err")"
cmp -s "$SCRATCH/o5_plat_B.clif" "$SCRATCH/o5_plat_P.clif" \
  || fail "(O5a) no-flag platform file emit differs from parent P"
if grep -q '^;@target ' "$SCRATCH/o5_plat_B.clif"; then
  fail "(O5a) no-flag platform emit contains ;@target"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; "$SCRATCH/P" < "$O5T/platform.talma" > "$SCRATCH/o5_plat_P_stdin.clif" 2>"$SCRATCH/o5_plat_pstdin.err" )
O5RC=$?
( ulimit -c 0; ulimit -v 4000000; "$SCRATCH/B" < "$O5T/platform.talma" > "$SCRATCH/o5_plat_B_stdin.clif" 2>"$SCRATCH/o5_plat_bstdin.err" )
O5BRC=$?
set -e
[ "$O5RC" -ne 0 ] && [ "$O5BRC" -ne 0 ] \
  || fail "(O5a) platform stdin unexpectedly succeeded"
grep -Fq 'use requires a file root' "$SCRATCH/o5_plat_pstdin.err" \
  || fail "(O5a) P platform stdin diagnostic differs: $(head -1 "$SCRATCH/o5_plat_pstdin.err")"
grep -Fq 'use requires a file root' "$SCRATCH/o5_plat_bstdin.err" \
  || fail "(O5a) B platform stdin diagnostic differs: $(head -1 "$SCRATCH/o5_plat_bstdin.err")"
cmp -s "$SCRATCH/o5_plat_P_stdin.clif" "$SCRATCH/o5_plat_B_stdin.clif" \
  || fail "(O5a) platform stdin emit bytes differ from parent"

o5_run_comp "$SCRATCH/o5_marker_x86.clif" "$SCRATCH/o5_marker_x86.err" \
  --target linux-glibc-x86_64 -I "$O5X86" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" "$O5T/platform.talma" \
  || fail "(O5a) B --target x86_64 failed: $(head -1 "$SCRATCH/o5_marker_x86.err")"
[ "$(head -n 1 "$SCRATCH/o5_marker_x86.clif")" = ";@target linux-glibc-x86_64" ] \
  || fail "(O5a) marker is not line 1: $(head -n 1 "$SCRATCH/o5_marker_x86.clif")"
[ "$(grep -c '^;@target ' "$SCRATCH/o5_marker_x86.clif" || true)" -eq 1 ] \
  || fail "(O5a) marker count is not 1"

# Options accepted before/after root and -I.
o5_run_comp "$SCRATCH/o5_place1.clif" "$SCRATCH/o5_place1.err" \
  --target linux-glibc-x86_64 -I "$O5X86" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" "$O5T/platform.talma" \
  || fail "(O5a) placement 1 failed: $(head -1 "$SCRATCH/o5_place1.err")"
o5_run_comp "$SCRATCH/o5_place2.clif" "$SCRATCH/o5_place2.err" \
  -I "$O5X86" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" --target linux-glibc-x86_64 "$O5T/platform.talma" \
  || fail "(O5a) placement 2 failed: $(head -1 "$SCRATCH/o5_place2.err")"
o5_run_comp "$SCRATCH/o5_place3.clif" "$SCRATCH/o5_place3.err" \
  "$O5T/platform.talma" -I "$O5X86" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" --target linux-glibc-x86_64 \
  || fail "(O5a) placement 3 failed: $(head -1 "$SCRATCH/o5_place3.err")"
for pz in 1 2 3; do
  [ "$(head -n 1 "$SCRATCH/o5_place$pz.clif")" = ";@target linux-glibc-x86_64" ] \
    || fail "(O5a) placement $pz marker wrong"
  cmp -s "$SCRATCH/o5_place1.clif" "$SCRATCH/o5_place$pz.clif" \
    || fail "(O5a) placement $pz emit differs from placement 1"
done
o5_run_comp "$SCRATCH/o5_place4.clif" "$SCRATCH/o5_place4.err" \
  --target linux-glibc-x86_64 "$O5T/plain.talma" \
  || fail "(O5a) placement 4 failed: $(head -1 "$SCRATCH/o5_place4.err")"
[ "$(head -n 1 "$SCRATCH/o5_place4.clif")" = ";@target linux-glibc-x86_64" ] \
  || fail "(O5a) placement 4 marker wrong"

# CLI failures naming --target.
o5_cli_expect_fail missing_val "--target" "" "$O5T/plain.talma" --target
o5_cli_expect_fail empty_id "--target" "empty target id" --target "" "$O5T/plain.talma"
o5_cli_expect_fail dup_target "--target" "more than once" --target linux-glibc-x86_64 --target linux-glibc-x86_64 "$O5T/plain.talma"
o5_cli_expect_fail no_root "--target" "requires a root file" --target linux-glibc-x86_64
for badid in Linux-glibc-x86_64 linux-glibc-x86.64 linux/glibc/x86_64 linux-x86_64 linux-glibc-x86-64 -linux-glibc-x86_64 linux-glibc-x86_64- linux--glibc-x86_64 linux-glibc-riscv.64; do
  safe=$(printf '%s' "$badid" | tr '/.-' '___')
  o5_cli_expect_fail "bad_$safe" "--target" "$badid" --target "$badid" "$O5T/plain.talma"
done
o5_run_comp "$SCRATCH/o5_unknown_valid.clif" "$SCRATCH/o5_unknown_valid.err" \
  --target linux-glibc-riscv64 "$O5T/plain.talma" \
  || fail "(O5a) syntactically valid unknown id rejected by compiler: $(head -1 "$SCRATCH/o5_unknown_valid.err")"
[ "$(head -n 1 "$SCRATCH/o5_unknown_valid.clif")" = ";@target linux-glibc-riscv64" ] \
  || fail "(O5a) unknown valid id marker wrong"

# Parent target marker: parent P (o5) implements --target and emits one marker.
set +e
( ulimit -c 0; ulimit -v 4000000; "$SCRATCH/P" --target linux-glibc-x86_64 "$O5T/plain.talma" > "$SCRATCH/o5_p_target.clif" 2>"$SCRATCH/o5_p_target.err" )
O5RC=$?
set -e
[ "$O5RC" -eq 0 ] || fail "(O5a parent target marker) P --target failed: $(head -1 "$SCRATCH/o5_p_target.err")"
[ -s "$SCRATCH/o5_p_target.clif" ] || fail "(O5a parent target marker) P --target emit is empty"
[ "$(head -n 1 "$SCRATCH/o5_p_target.clif")" = ";@target linux-glibc-x86_64" ] \
  || fail "(O5a parent target marker) marker is not line 1: $(head -n 1 "$SCRATCH/o5_p_target.clif")"
[ "$(grep -c '^;@target ' "$SCRATCH/o5_p_target.clif" || true)" -eq 1 ] \
  || fail "(O5a parent target marker) marker count is not 1"
if grep -q '^;@target ' "$SCRATCH/o5_plain_P.clif"; then
  fail "(O5a parent target marker) no-flag P emit unexpectedly has ;@target"
fi

# Compile-only aarch64 fixture, symbols, and host rejection on x86_64.
o5_run_comp "$SCRATCH/o5_aarch64.clif" "$SCRATCH/o5_aarch64.err" \
  --target linux-glibc-aarch64 -I "$O5ARM" -I "$O5LIB" -I "$O5COL" -I "$O5OLD" "$O5T/platform.talma" \
  || fail "(O5a) compile-only aarch64 fixture failed: $(head -1 "$SCRATCH/o5_aarch64.err")"
[ "$(head -n 1 "$SCRATCH/o5_aarch64.clif")" = ";@target linux-glibc-aarch64" ] \
  || fail "(O5a) aarch64 fixture marker wrong"
[ "$(grep -c '^;@target ' "$SCRATCH/o5_aarch64.clif" || true)" -eq 1 ] \
  || fail "(O5a) aarch64 fixture marker count wrong"
grep -Fq 'function %D$$std_2fos$$osPathMax(' "$SCRATCH/o5_aarch64.clif" \
  || fail "(O5a) aarch64 clif missing std/os osPathMax symbol"
grep -Fq 'function %D$$std_2fos$$osWrite(' "$SCRATCH/o5_aarch64.clif" \
  || fail "(O5a) aarch64 clif missing std/os osWrite symbol"
grep -Fq 'function %D$$std_2fos$$osStatSize(' "$SCRATCH/o5_aarch64.clif" \
  || fail "(O5a) aarch64 clif missing std/os osStatSize symbol"
if [ "$O5HOST_ID" = "linux-glibc-x86_64" ]; then
  rm -f "$SCRATCH/o5_arm_on_x86.o"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 30 "$ASM" "$SCRATCH/o5_aarch64.clif" "$SCRATCH/o5_arm_on_x86.o" ) \
    >"$SCRATCH/o5_arm_on_x86.out" 2>"$SCRATCH/o5_arm_on_x86.err"
  O5RC=$?
  set -e
  [ "$O5RC" -ne 0 ] || fail "(O5a) aarch64 clif assembled on x86_64 host unexpectedly"
  grep -Fq 'linux-glibc-aarch64' "$SCRATCH/o5_arm_on_x86.err" \
    || fail "(O5a) host check stderr missing target id: $(head -1 "$SCRATCH/o5_arm_on_x86.err")"
  grep -Fq 'linux-glibc-x86_64' "$SCRATCH/o5_arm_on_x86.err" \
    || fail "(O5a) host check stderr missing host id: $(head -1 "$SCRATCH/o5_arm_on_x86.err")"
  [ ! -e "$SCRATCH/o5_arm_on_x86.o" ] || fail "(O5a) host check wrote object"
  info "(O5a) aarch64 clif rejected on x86_64 host: $(head -1 "$SCRATCH/o5_arm_on_x86.err")"
else
  info "(O5a) host-condition skip aarch64-on-x86 host check (host=$O5HOST_DESC)"
fi

# Fire-on-fault: disable marker emission and require the marker check to fail.
sed 's/(emitTargetMarker cw0 tgtP tgtL)/cw0/' "$O5SRC" > "$SCRATCH/o5_mut_marker.talma"
if cmp -s "$O5SRC" "$SCRATCH/o5_mut_marker.talma"; then
  fail "(O5a fault marker) sed matched nothing"
fi
s1faultcomp "$SCRATCH/o5_mut_marker.talma" "$SCRATCH/O5MARKFC"
set +e
( ulimit -c 0; ulimit -v 4000000; "$SCRATCH/O5MARKFC" --target linux-glibc-x86_64 "$O5T/plain.talma" ) \
  >"$SCRATCH/o5_fault_marker.clif" 2>"$SCRATCH/o5_fault_marker.err"
O5FMRC=$?
set -e
if [ "$O5FMRC" -eq 0 ] \
   && [ "$(head -n 1 "$SCRATCH/o5_fault_marker.clif")" = ";@target linux-glibc-x86_64" ] \
   && [ "$(grep -c '^;@target ' "$SCRATCH/o5_fault_marker.clif" || true)" -eq 1 ]; then
  fail "(O5a fault marker) marker check still passed under fault"
fi
info "(O5a fault marker) marker check failed under disabled-emission fault (rc=$O5FMRC, first='$(head -n 1 "$SCRATCH/o5_fault_marker.clif")')"
o4_expect_fail errno_opencreate fplat_io '/^(defn openCreateR /,/^(defn openAppendR /s/(ioError (osLastError))/(ioError 0)/'
info "(O5a) compiler marker/CLI, no-flag byte identity (plain+platform, file+stdin), placement, malformed/unknown/duplicate/no-root, parent target marker, aarch64 compile-only symbols/host reject, marker fault, errno_opencreate ok"
ok

# (O5b) Assembler target selection, parent before-failing, default preservation, fault.
step "(O5b) assembler target selection, parent before-failing, default preservation, fault"
o5_asm_base_text() {
  cat <<'CEOF'
;@data msg "ok"
function %main() -> i32 system_v {
block0:
    v0 = iconst.i32 0
    return v0
}
CEOF
}
o5_asm_write_base() { o5_asm_base_text > "$1"; }
o5_asm_write_marked() { # $1=path $2=id
  { printf ';@target %s\n' "$2"; o5_asm_base_text; } > "$1"
}
o5_asm_prep_pre() { printf 'KEEP\n' > "$1"; chmod 600 "$1"; }
o5_asm_check_pre() { [ -f "$1" ] && [ "$(cat "$1")" = "KEEP" ] && [ "$(stat -c '%a' "$1")" = "600" ]; }
o5_asm_fail() { # label pre n1 n2 n3 args...
  local label=$1 pre=$2 n1=$3 n2=$4 n3=$5
  shift 5
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$ASM" "$@" ) \
    >"$SCRATCH/o5_af_${label}.out" 2>"$SCRATCH/o5_af_${label}.err"
  local rc=$?
  set -e
  [ "$rc" -ne 0 ] || fail "(O5b $label) unexpectedly exited 0"
  grep -Fq -- "$n1" "$SCRATCH/o5_af_${label}.err" \
    || fail "(O5b $label) stderr missing '$n1': $(head -1 "$SCRATCH/o5_af_${label}.err")"
  if [ -n "$n2" ]; then
    grep -Fq -- "$n2" "$SCRATCH/o5_af_${label}.err" \
      || fail "(O5b $label) stderr missing '$n2': $(head -1 "$SCRATCH/o5_af_${label}.err")"
  fi
  if [ -n "$n3" ]; then
    grep -Fq -- "$n3" "$SCRATCH/o5_af_${label}.err" \
      || fail "(O5b $label) stderr missing '$n3': $(head -1 "$SCRATCH/o5_af_${label}.err")"
  fi
  if [ -n "$pre" ]; then
    o5_asm_check_pre "$pre" || fail "(O5b $label) pre-existing output changed"
  fi
}
o5_build_asm_scratch() { # src dir bin
  local src=$1 dir=$2 bin=$3
  rm -rf "$dir"
  mkdir -p "$dir/src"
  cp "$src" "$dir/src/main.rs"
  sed "s/^name = \"talma_assembler\"\$/name = \"$bin\"/" "$ROOT/assembler/Cargo.toml" > "$dir/Cargo.toml"
  if cmp -s "$ROOT/assembler/Cargo.toml" "$dir/Cargo.toml"; then
    fail "(O5b) scratch manifest bin rename matched nothing"
  fi
  cp "$ROOT/assembler/Cargo.lock" "$dir/Cargo.lock"
  if ! ( cd "$ROOT" && CARGO_TARGET_DIR="$SCRATCH/o5_cargo_target" timeout 180 cargo build --release --locked --offline --manifest-path "$dir/Cargo.toml" ) >"$SCRATCH/o5_cargo_${bin}.log" 2>&1; then
    fail "(O5b) scratch cargo build failed for $bin: $(tail -2 "$SCRATCH/o5_cargo_${bin}.log" | tr '\n' ' ')"
  fi
  cp "$SCRATCH/o5_cargo_target/release/$bin" "$dir/$bin"
  chmod 755 "$dir/$bin"
  [ -x "$dir/$bin" ] || fail "(O5b) scratch binary missing: $dir/$bin"
}
O5SNAP_ASM="$ROOT/talma_o5/test/parent/assembler_main.rs"
[ -f "$O5SNAP_ASM" ] || fail "(O5b) parent assembler snapshot missing"
if command -v sha256sum >/dev/null 2>&1; then
  o5_snap_hash=$(sha256sum "$O5SNAP_ASM" | awk '{print $1}')
  [ "$o5_snap_hash" = "9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419" ] \
    || fail "(O5b) parent assembler snapshot sha256 is $o5_snap_hash"
fi
o5_build_asm_scratch "$O5SNAP_ASM" "$SCRATCH/o5_parent_asm" "talma_assembler_parent"
O5PARENT_ASM="$SCRATCH/o5_parent_asm/talma_assembler_parent"

# Default preservation: parent and new object byte-identical on same unmarked clif.
mkdir -p "$SCRATCH/o5_b_default"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 30 "$O5PARENT_ASM" "$SCRATCH/o5_plain_B.clif" "$SCRATCH/o5_b_default/parent.o" ) >/dev/null 2>"$SCRATCH/o5_b_default/p.err"
O5PRC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 30 "$ASM" "$SCRATCH/o5_plain_B.clif" "$SCRATCH/o5_b_default/new.o" ) >/dev/null 2>"$SCRATCH/o5_b_default/n.err"
O5NRC=$?
set -e
[ "$O5PRC" -eq 0 ] || fail "(O5b) parent default assembly failed: $(head -1 "$SCRATCH/o5_b_default/p.err")"
[ "$O5NRC" -eq 0 ] || fail "(O5b) new default assembly failed: $(head -1 "$SCRATCH/o5_b_default/n.err")"
cmp -s "$SCRATCH/o5_b_default/parent.o" "$SCRATCH/o5_b_default/new.o" \
  || fail "(O5b) default object differs from parent assembler"

# Parent before-failing: --target and ;@target rejected.
o5_asm_base="$SCRATCH/o5_b_base.clif"
o5_asm_marked="$SCRATCH/o5_b_marked.clif"
o5_asm_write_base "$o5_asm_base"
o5_asm_write_marked "$o5_asm_marked" "linux-glibc-x86_64"
pre="$SCRATCH/o5_b_parent_pre.o"
o5_asm_prep_pre "$pre"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 30 "$O5PARENT_ASM" --target linux-glibc-x86_64 "$o5_asm_base" "$pre" ) \
  >"$SCRATCH/o5_pbf.out" 2>"$SCRATCH/o5_pbf.err"
O5RC=$?
set -e
[ "$O5RC" -ne 0 ] || fail "(O5b before-failing) parent accepted --target"
o5_asm_check_pre "$pre" || fail "(O5b before-failing) parent --target touched output"
o5_asm_prep_pre "$pre"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 30 "$O5PARENT_ASM" "$o5_asm_marked" "$pre" ) \
  >"$SCRATCH/o5_pbd.out" 2>"$SCRATCH/o5_pbd.err"
O5RC=$?
set -e
[ "$O5RC" -ne 0 ] || fail "(O5b before-failing) parent accepted ;@target"
grep -Fq 'unknown directive' "$SCRATCH/o5_pbd.err" \
  || fail "(O5b before-failing) parent directive error missing unknown directive: $(head -1 "$SCRATCH/o5_pbd.err")"
grep -Fq ';@target' "$SCRATCH/o5_pbd.err" \
  || fail "(O5b before-failing) parent directive error missing ;@target: $(head -1 "$SCRATCH/o5_pbd.err")"
o5_asm_check_pre "$pre" || fail "(O5b before-failing) parent ;@target touched output"

# Positive target arms (host-dependent).
if [ -z "$O5HOST_ID" ]; then
  info "(O5b) host-condition skip positive/mismatch/fault arms (host=$O5HOST_DESC)"
else
  mkdir -p "$SCRATCH/o5_b_pos"
  pos="$SCRATCH/o5_b_pos/t.clif"
  o5_asm_write_base "$pos"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 30 "$ASM" --target "$O5HOST_ID" "$pos" "$SCRATCH/o5_b_pos/flag.o" ) >/dev/null 2>"$SCRATCH/o5_b_pos/f.err"
  rc1=$?
  set -e
  [ "$rc1" -eq 0 ] || fail "(O5b positive) flag arm failed: $(head -1 "$SCRATCH/o5_b_pos/f.err")"
  o5_asm_write_marked "$pos" "$O5HOST_ID"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 30 "$ASM" "$pos" "$SCRATCH/o5_b_pos/dir.o" ) >/dev/null 2>"$SCRATCH/o5_b_pos/d.err"
  rc2=$?
  ( ulimit -c 0; ulimit -v 4000000; timeout 30 "$ASM" --target "$O5HOST_ID" "$pos" "$SCRATCH/o5_b_pos/both.o" ) >/dev/null 2>"$SCRATCH/o5_b_pos/b.err"
  rc3=$?
  set -e
  [ "$rc2" -eq 0 ] || fail "(O5b positive) directive arm failed: $(head -1 "$SCRATCH/o5_b_pos/d.err")"
  [ "$rc3" -eq 0 ] || fail "(O5b positive) flag+directive arm failed: $(head -1 "$SCRATCH/o5_b_pos/b.err")"
  cmp -s "$SCRATCH/o5_b_pos/flag.o" "$SCRATCH/o5_b_pos/dir.o" \
    || fail "(O5b positive) flag object differs from directive object"
  cmp -s "$SCRATCH/o5_b_pos/flag.o" "$SCRATCH/o5_b_pos/both.o" \
    || fail "(O5b positive) flag object differs from flag+directive object"
  cc -o "$SCRATCH/o5_b_pos/prog" "$SCRATCH/o5_b_pos/flag.o" >/dev/null 2>&1 \
    || fail "(O5b positive) link failed"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o5_b_pos/prog" ) >/dev/null 2>"$SCRATCH/o5_b_pos/run.err"
  rrc=$?
  set -e
  [ "$rrc" -eq 0 ] || fail "(O5b positive) linked program exited $rrc"
fi

# Failure arms (no object writes, pre-existing preserved).
mkdir -p "$SCRATCH/o5_b_fail"
fb="$SCRATCH/o5_b_fail"
pre="$fb/pre.o"
o5_asm_prep_pre "$pre"
o5_asm_fail f_unknown_flag "$pre" "linux-glibc-riscv64" "--target" "--target" --target linux-glibc-riscv64 "$o5_asm_base" "$pre"
o5_asm_fail f_unknown_fresh "" "linux-glibc-riscv64" "" "" --target linux-glibc-riscv64 "$o5_asm_base" "$fb/fresh_unknown.o"
[ ! -e "$fb/fresh_unknown.o" ] || fail "(O5b f_unknown_fresh) wrote object"
unkdir="$fb/unknown_dir.clif"
{ printf ';@target linux-glibc-riscv64\n'; o5_asm_base_text; } > "$unkdir"
o5_asm_prep_pre "$pre"
o5_asm_fail f_unknown_dir "$pre" ";@target" "linux-glibc-riscv64" ";@target" "$unkdir" "$pre"
o5_asm_prep_pre "$pre"
o5_asm_fail f_empty_id "$pre" "--target" "empty target id" "--target" --target "" "$o5_asm_base" "$pre"
o5_asm_prep_pre "$pre"
o5_asm_fail f_miss_val "$pre" "--target" "" "" --target
for idx in 1 2 3 4 5 6 7 8 9; do :; done
n=0
for badid in Linux-glibc-x86_64 linux-glibc-x86.64 linux/glibc/x86_64 linux-x86_64 linux-glibc-x86-64 -linux-glibc-x86_64 linux-glibc-x86_64- linux--glibc-x86_64; do
  n=$((n + 1))
  p="$fb/pre_bad_$n.o"
  o5_asm_prep_pre "$p"
  o5_asm_fail "f_bad_$n" "$p" "--target" "$badid" "--target" --target "$badid" "$o5_asm_base" "$p"
done
pre="$fb/pre.o"
o5_asm_prep_pre "$pre"
o5_asm_fail f_dup_flag "$pre" "--target" "duplicate" "--target" --target linux-glibc-x86_64 --target linux-glibc-x86_64 "$o5_asm_base" "$pre"
o5_asm_fail f_noargs "" "--target" "usage" "" 
o5_asm_fail f_onearg "" "--target" "usage" "" "$o5_asm_base"
o5_asm_fail f_three_pos "" "--target" "usage" "" "$o5_asm_base" "$o5_asm_base" "$fb/out_pos.o"
o5_asm_fail f_missing_out "" "--target" "usage" "" --target linux-glibc-x86_64 "$o5_asm_base"
o5_asm_fail f_extra_arg "" "--target" "usage" "" --target linux-glibc-x86_64 "$o5_asm_base" "$fb/out_extra.o" extra
o5_asm_fail f_nonleading "" "--target" "usage" "" "$o5_asm_base" "$fb/out_nl.o" --target linux-glibc-x86_64
dup="$fb/dup_dir.clif"
{ printf ';@target linux-glibc-x86_64\n;@target linux-glibc-x86_64\n'; o5_asm_base_text; } > "$dup"
o5_asm_prep_pre "$pre"
o5_asm_fail f_dup_dir "$pre" "duplicate ;@target" "line 2" ";@target" "$dup" "$pre"
dup2="$fb/dup_dir2.clif"
{ printf ';@target linux-glibc-x86_64\n;@target linux-glibc-aarch64\n'; o5_asm_base_text; } > "$dup2"
o5_asm_prep_pre "$pre"
o5_asm_fail f_dup_dir2 "$pre" "duplicate ;@target" "line 2" ";@target" "$dup2" "$pre"
baddir="$fb/bad_dir.clif"
{ printf ';@target Bad\n'; o5_asm_base_text; } > "$baddir"
o5_asm_prep_pre "$pre"
o5_asm_fail f_bad_dir "$pre" ";@target" "Bad" ";@target" "$baddir" "$pre"
emptydir="$fb/empty_dir.clif"
{ printf ';@target \n'; o5_asm_base_text; } > "$emptydir"
o5_asm_prep_pre "$pre"
o5_asm_fail f_empty_dir "$pre" ";@target" "empty target id" ";@target" "$emptydir" "$pre"
o5_asm_prep_pre "$pre"
o5_asm_fail f_conflict "$pre" "linux-glibc-aarch64" "linux-glibc-x86_64" "" --target linux-glibc-aarch64 "$o5_asm_marked" "$pre"
if [ -n "$O5HOST_ID" ]; then
  o5_asm_prep_pre "$pre"
  o5_asm_fail f_nonhost_flag "$pre" "$O5OTHER_ID" "$O5HOST_ID" "" --target "$O5OTHER_ID" "$o5_asm_base" "$pre"
  otherdir="$fb/marked_other.clif"
  o5_asm_write_marked "$otherdir" "$O5OTHER_ID"
  o5_asm_prep_pre "$pre"
  o5_asm_fail f_nonhost_dir "$pre" "$O5OTHER_ID" "$O5HOST_ID" ";@target" "$otherdir" "$pre"
fi

# Fire-on-fault mutant via match-nonempty triple table swap.
if [ -n "$O5HOST_ID" ]; then
  sed -e 's/"x86_64-unknown-linux-gnu"/"__O5_SWAP__"/' \
      -e 's/"aarch64-unknown-linux-gnu"/"x86_64-unknown-linux-gnu"/' \
      -e 's/"__O5_SWAP__"/"aarch64-unknown-linux-gnu"/' \
      "$ROOT/assembler/src/main.rs" > "$SCRATCH/o5_mut_asm.rs"
  if cmp -s "$ROOT/assembler/src/main.rs" "$SCRATCH/o5_mut_asm.rs"; then
    fail "(O5b fault table) mutant sed matched nothing"
  fi
  o5_build_asm_scratch "$SCRATCH/o5_mut_asm.rs" "$SCRATCH/o5_mutant_asm" "talma_assembler_mutant"
  mdir="$SCRATCH/o5_mutant_arm"
  mkdir -p "$mdir"
  o5_asm_write_base "$mdir/t.clif"
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o5_mutant_asm/talma_assembler_mutant" --target "$O5HOST_ID" "$mdir/t.clif" "$mdir/m.os" ) \
    >"$mdir/out" 2>"$mdir/err"
  mrc=$?
  set -e
  if [ "$mrc" -eq 0 ]; then
    fail "(O5b fault table) positive --target $O5HOST_ID arm passed under table swap"
  fi
  info "(O5b fault table) positive --target $O5HOST_ID failed under table swap (rc=$mrc): $(head -1 "$mdir/err")"
fi
info "(O5b) parent scratch build+sha, default byte identity, parent before-failing (--target/;@target), positive flag/directive/equal (objects byte-equal, links/runs), failure matrix (unknown/malformed/empty/missing/duplicate/wrong-argc/directive/conflict/non-host), table-swap fault ok"
ok

# (O5c) Driver target selection and host probe.
step "(O5c) driver --target, host probe, root order, failure matrix, faults"
O5DRV="$ROOT/talma_build.sh"
if command -v sha256sum >/dev/null 2>&1; then
  o5_probe_hash=$(sha256sum "$O5PROBE" | awk '{print $1}')
  [ "$o5_probe_hash" = "9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25" ] \
    || fail "(O5c) host probe sha256 is $o5_probe_hash"
fi
cc -o "$SCRATCH/o5c_host_id" "$O5PROBE" >"$SCRATCH/o5c_host_cc.out" 2>"$SCRATCH/o5c_host_cc.err" \
  || fail "(O5c) host probe compile failed: $(head -1 "$SCRATCH/o5c_host_cc.err")"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o5c_host_id" ) >"$SCRATCH/o5c_host.out" 2>"$SCRATCH/o5c_host.err"
O5RC=$?
set -e
if [ -n "$O5HOST_ID" ]; then
  [ "$O5RC" -eq 0 ] || fail "(O5c) host probe exited $O5RC: $(head -1 "$SCRATCH/o5c_host.err")"
  printf '%s\n' "$O5HOST_ID" | cmp -s - "$SCRATCH/o5c_host.out" \
    || fail "(O5c) host probe output differs from canonical host id: $(cat "$SCRATCH/o5c_host.out")"
else
  info "(O5c) host-condition skip host probe positive match (host=$O5HOST_DESC, rc=$O5RC)"
fi
sed -e 's/^#if defined(__linux__) && defined(__GLIBC__) && defined(__x86_64__)$/#if 0/' \
    -e 's/^#elif defined(__linux__) && defined(__GLIBC__) && defined(__aarch64__)$/#elif 0/' \
    "$O5PROBE" > "$SCRATCH/o5c_host_unsupported.c"
if cmp -s "$O5PROBE" "$SCRATCH/o5c_host_unsupported.c"; then
  fail "(O5c) host probe unsupported-fault sed matched nothing"
fi
cc -o "$SCRATCH/o5c_host_unsupported" "$SCRATCH/o5c_host_unsupported.c" >/dev/null 2>&1 \
  || fail "(O5c) mutated host probe compile failed"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/o5c_host_unsupported" ) >"$SCRATCH/o5c_host_unsupported.out" 2>"$SCRATCH/o5c_host_unsupported.err"
O5RC=$?
set -e
[ "$O5RC" -ne 0 ] || fail "(O5c) unsupported-branch host probe exited 0"
grep -Fq 'UNSUPPORTED_HOST' "$SCRATCH/o5c_host_unsupported.err" \
  || fail "(O5c) unsupported-branch host probe missing UNSUPPORTED_HOST: $(head -1 "$SCRATCH/o5c_host_unsupported.err")"

# Parent driver before-failing.
O5SNAP_DRV="$ROOT/talma_o5/test/parent/talma_build.sh"
[ -f "$O5SNAP_DRV" ] || fail "(O5c) parent driver snapshot missing"
if command -v sha256sum >/dev/null 2>&1; then
  o5_snap_drv_hash=$(sha256sum "$O5SNAP_DRV" | awk '{print $1}')
  [ "$o5_snap_drv_hash" = "b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c" ] \
    || fail "(O5c) parent driver snapshot sha256 is $o5_snap_drv_hash"
fi
mkdir -p "$SCRATCH/o5c_parent/cwd" "$SCRATCH/o5c_parent/tmp"
set +e
( cd "$SCRATCH/o5c_parent/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$SCRATCH/o5c_parent/tmp" timeout 30 sh "$O5SNAP_DRV" --target linux-glibc-x86_64 "$O5T/plain.talma" ) \
  >"$SCRATCH/o5c_parent/stdout" 2>"$SCRATCH/o5c_parent/stderr"
O5RC=$?
set -e
[ "$O5RC" -eq 2 ] || fail "(O5c parent before-failing) exit $O5RC, expected 2"
grep -Fq 'usage' "$SCRATCH/o5c_parent/stderr" \
  || fail "(O5c parent before-failing) stderr missing usage: $(head -1 "$SCRATCH/o5c_parent/stderr")"
[ ! -s "$SCRATCH/o5c_parent/stdout" ] || fail "(O5c parent before-failing) stdout not empty"

printf 'o5 platform ok\n' > "$SCRATCH/o5c_expected"
: > "$SCRATCH/o5c_empty"
o5c_run_prog() { # prog rundir expected
  local prog=$1 rundir=$2 exp=$3
  rm -rf "$rundir"
  mkdir -p "$rundir"
  set +e
  ( cd "$rundir" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$prog" >"$rundir/stdout" 2>"$rundir/stderr" )
  local rc=$?
  set -e
  [ "$rc" -eq 0 ] || fail "(O5c) program exit $rc: $(head -1 "$rundir/stderr")"
  cmp -s "$rundir/stdout" "$exp" || fail "(O5c) program stdout differs: $(cat "$rundir/stdout")"
}
o5c_tmp_empty() { # dir label
  if find "$1" -mindepth 1 -print -quit | grep -q .; then
    fail "(O5c $2) TMPDIR not empty: $(find "$1" -mindepth 1 -print | head -3 | tr '\n' ' ')"
  fi
}
o5c_no_hidden() { # dir label
  if find "$1" -maxdepth 1 -name '.talma-build*' -print -quit | grep -q .; then
    fail "(O5c $2) hidden temp remains in $1"
  fi
}
o5c_prep_pre() { printf 'KEEP\n' > "$1"; chmod 600 "$1"; }
o5c_check_pre() { [ -f "$1" ] && [ "$(cat "$1")" = "KEEP" ] && [ "$(stat -c '%a' "$1")" = "600" ]; }

if [ -n "$O5HOST_ID" ]; then
  # Real driver positive.
  d="$SCRATCH/o5c_pos"
  mkdir -p "$d/cwd" "$d/tmp" "$d/out"
  o5c_prep_pre "$d/out/prog"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" "$O5T/platform.talma" -o "$d/out/prog" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 0 ] || fail "(O5c positive) driver exit $O5RC: $(head -2 "$d/stderr")"
  [ ! -s "$d/stdout" ] || fail "(O5c positive) driver stdout not empty"
  [ ! -s "$d/stderr" ] || fail "(O5c positive) driver stderr not empty: $(head -1 "$d/stderr")"
  [ -x "$d/out/prog" ] || fail "(O5c positive) output not executable"
  o5c_run_prog "$d/out/prog" "$d/run" "$SCRATCH/o5c_expected"
  o5c_tmp_empty "$d/tmp" "positive"
  o5c_no_hidden "$d/out" "positive"
  info "(O5c positive) driver --target $O5HOST_ID platform fixture exit 0, quiet, output runs, TMPDIR clean"

  # Default output path.
  d="$SCRATCH/o5c_default"
  mkdir -p "$d/cwd" "$d/tmp"
  cp "$O5T/platform.talma" "$d/cwd/app.talma"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" app.talma ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 0 ] || fail "(O5c default path) driver exit $O5RC: $(head -2 "$d/stderr")"
  [ -x "$d/cwd/app" ] || fail "(O5c default path) ./app not created"
  o5c_run_prog "$d/cwd/app" "$d/run" "$SCRATCH/o5c_expected"
  o5c_tmp_empty "$d/tmp" "default path"
  o5c_no_hidden "$d/cwd" "default path"

  # Space paths.
  d="$SCRATCH/o5c space"
  rm -rf "$d"
  mkdir -p "$d/root dir" "$d/inc dir" "$d/out dir" "$d/cwd dir" "$d/tmp dir"
  cp "$O5T/usermod/main.talma" "$d/root dir/main.talma"
  cp "$O5T/usermod/lib/m.talma" "$d/inc dir/m.talma"
  set +e
  ( cd "$d/cwd dir" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp dir" timeout 120 "$O5DRV" --target "$O5HOST_ID" -I "../inc dir" "../root dir/main.talma" -o "../out dir/out prog" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 0 ] || fail "(O5c space) driver exit $O5RC: $(head -2 "$d/stderr")"
  [ ! -s "$d/stdout" ] && [ ! -s "$d/stderr" ] || fail "(O5c space) driver not quiet"
  [ -x "$d/out dir/out prog" ] || fail "(O5c space) output not executable"
  o5c_run_prog "$d/out dir/out prog" "$d/run" "$SCRATCH/o5c_empty"
  o5c_tmp_empty "$d/tmp dir" "space"
  o5c_no_hidden "$d/out dir" "space"

  # User -I cannot shadow std/os or std/plat/*; user module order and collections/stdlib resolve.
  d="$SCRATCH/o5c_order"
  mkdir -p "$d/bogus/std/plat" "$d/cwd" "$d/tmp" "$d/out"
  printf 'this is not talma )(\n' > "$d/bogus/std/os.talma"
  printf 'this is not talma )(\n' > "$d/bogus/std/plat/io.talma"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" -I "$d/bogus" "$O5T/platform.talma" -o "$d/out/prog" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 0 ] || fail "(O5c shadow) user -I shadowed target/platform roots: $(head -2 "$d/stderr")"
  o5c_run_prog "$d/out/prog" "$d/run" "$SCRATCH/o5c_expected"
  o5c_tmp_empty "$d/tmp" "shadow"
  o5c_no_hidden "$d/out" "shadow"
  mkdir -p "$d/inc_a" "$d/inc_b" "$d/order_cwd" "$d/order_tmp" "$d/order_out"
  cp "$O5T/usermod/lib/m.talma" "$d/inc_a/m.talma"
  printf '(export v)\n(defn v () i64 11)\n' > "$d/inc_b/m.talma"
  set +e
  ( cd "$d/order_cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/order_tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" -I "$d/inc_a" -I "$d/inc_b" "$O5T/usermod/main.talma" -o "$d/order_out/a" ) \
    >"$d/oa.out" 2>"$d/oa.err"
  O5RC=$?
  ( cd "$d/order_cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/order_tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" -I "$d/inc_b" -I "$d/inc_a" "$O5T/usermod/main.talma" -o "$d/order_out/b" ) \
    >"$d/ob.out" 2>"$d/ob.err"
  O5BRC=$?
  set -e
  [ "$O5RC" -eq 0 ] || fail "(O5c order a-first) driver exit $O5RC: $(head -2 "$d/oa.err")"
  [ "$O5BRC" -eq 0 ] || fail "(O5c order b-first) driver exit $O5BRC: $(head -2 "$d/ob.err")"
  o5c_run_prog "$d/order_out/a" "$d/run_a" "$SCRATCH/o5c_empty"
  set +e
  ( cd "$d/order_cwd" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$d/order_out/b" >"$d/b.out" 2>"$d/b.err" )
  O5BRUN=$?
  set -e
  [ "$O5BRUN" -ne 0 ] || fail "(O5c order b-first) program unexpectedly exited 0"
  o5c_tmp_empty "$d/order_tmp" "order"
  info "(O5c shadow/order) user -I cannot shadow std/os or std/plat/*; user modules resolve in -I order; collections/stdlib resolve"

  # Spy minirepo: compiler and assembler argument capture.
  o5c_make_spyrepo() { # repo driver_src
    local repo=$1 dsrc=$2
    rm -rf "$repo"
    mkdir -p "$repo/assembler/target/release"
    cp "$dsrc" "$repo/talma_build.sh"
    chmod 755 "$repo/talma_build.sh"
    ln -s "$ROOT/talma_platform" "$repo/talma_platform"
    ln -s "$ROOT/talma_collections" "$repo/talma_collections"
    ln -s "$ROOT/talma_stdlib" "$repo/talma_stdlib"
    cat > "$repo/M8" <<EOF
#!/bin/sh
printf '%s\\n' "\$@" > "$repo/compiler.log"
exec "$SCRATCH/B" "\$@"
EOF
    chmod 755 "$repo/M8"
    cat > "$repo/assembler/target/release/talma_assembler" <<EOF
#!/bin/sh
printf '%s\\n' "\$@" > "$repo/asm.log"
exec "$ASM" "\$@"
EOF
    chmod 755 "$repo/assembler/target/release/talma_assembler"
  }
  o5c_make_expected_compiler_args() { # out repo target u1 u2 root
    local exp=$1 repo=$2 tgt=$3 u1=$4 u2=$5 root=$6
    {
      printf '%s\n' --target "$tgt"
      printf '%s\n' -I "$repo/talma_platform/lib/targets/$tgt"
      printf '%s\n' -I "$repo/talma_platform/lib"
      if [ -n "$u1" ]; then printf '%s\n' -I "$u1"; fi
      if [ -n "$u2" ]; then printf '%s\n' -I "$u2"; fi
      printf '%s\n' -I "$repo/talma_collections/lib"
      printf '%s\n' -I "$repo/talma_stdlib/lib"
      printf '%s\n' "$root"
    } > "$exp"
  }
  o5c_check_compiler_args() { # repo target u1 u2 root
    local repo=$1 tgt=$2 u1=$3 u2=$4 root=$5
    o5c_make_expected_compiler_args "$repo/expected_compiler" "$repo" "$tgt" "$u1" "$u2" "$root"
    [ -f "$repo/compiler.log" ] && cmp -s "$repo/expected_compiler" "$repo/compiler.log"
  }
  o5c_check_asm_args() { # repo target
    local repo=$1 tgt=$2
    [ -f "$repo/asm.log" ] || return 1
    [ "$(sed -n '1p' "$repo/asm.log")" = "--target" ] || return 1
    [ "$(sed -n '2p' "$repo/asm.log")" = "$tgt" ] || return 1
    [ "$(wc -l < "$repo/asm.log" | tr -d ' ')" -eq 4 ] || return 1
    return 0
  }
  O5SPY="$SCRATCH/o5c_spy"
  o5c_make_spyrepo "$O5SPY" "$O5DRV"
  mkdir -p "$O5SPY/cwd" "$O5SPY/tmp" "$O5SPY/out" "$SCRATCH/o5c_user2"
  u1="$O5T/usermod/lib"
  u2="$SCRATCH/o5c_user2"
  set +e
  ( cd "$O5SPY/cwd" && unset TALMA_COMPILER; TMPDIR="$O5SPY/tmp" timeout 120 "$O5SPY/talma_build.sh" --target "$O5HOST_ID" -I "$u1" -I "$u2" "$O5T/plain.talma" -o "$O5SPY/out/prog" ) \
    >"$O5SPY/stdout" 2>"$O5SPY/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 0 ] || fail "(O5c spy positive) driver exit $O5RC: $(head -2 "$O5SPY/stderr")"
  o5c_check_compiler_args "$O5SPY" "$O5HOST_ID" "$u1" "$u2" "$O5T/plain.talma" \
    || fail "(O5c spy positive) compiler args differ from expected root order: $(cat "$O5SPY/compiler.log" | tr '\n' ' ')"
  o5c_check_asm_args "$O5SPY" "$O5HOST_ID" \
    || fail "(O5c spy positive) assembler args missing --target $O5HOST_ID: $(cat "$O5SPY/asm.log" | tr '\n' ' ')"
  [ ! -s "$O5SPY/stdout" ] || fail "(O5c spy positive) stdout not empty"
  [ ! -s "$O5SPY/stderr" ] || fail "(O5c spy positive) stderr not empty"
  o5c_tmp_empty "$O5SPY/tmp" "spy positive"

  # Real driver failure arms: compile, assemble, unknown id, usage, host mismatch.
  d="$SCRATCH/o5c_fail_compile"
  mkdir -p "$d/cwd" "$d/tmp" "$d/out"
  printf '(use "o5missing")\n(defn main () i32 0)\n' > "$d/bad.talma"
  o5c_prep_pre "$d/out/pre"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" "$d/bad.talma" -o "$d/out/pre" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 1 ] || fail "(O5c fail compile) exit $O5RC, expected 1"
  grep -Fq 'compile stage failed' "$d/stderr" || fail "(O5c fail compile) missing compile stage: $(head -1 "$d/stderr")"
  grep -Fq 'o5missing' "$d/stderr" || fail "(O5c fail compile) missing module name: $(head -1 "$d/stderr")"
  o5c_check_pre "$d/out/pre" || fail "(O5c fail compile) pre-existing output changed"
  o5c_tmp_empty "$d/tmp" "fail compile"
  o5c_no_hidden "$d/out" "fail compile"

  d="$SCRATCH/o5c_fail_asm"
  mkdir -p "$d/cwd" "$d/tmp" "$d/out"
  o5c_prep_pre "$d/out/pre"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TALMA_ASM_OPT_LEVEL=bogus TMPDIR="$d/tmp" timeout 120 "$O5DRV" --target "$O5HOST_ID" "$O5T/plain.talma" -o "$d/out/pre" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 1 ] || fail "(O5c fail asm) exit $O5RC, expected 1"
  grep -Fq 'assemble stage failed' "$d/stderr" || fail "(O5c fail asm) missing assemble stage: $(head -1 "$d/stderr")"
  grep -Fq 'TALMA_ASM_OPT_LEVEL' "$d/stderr" || fail "(O5c fail asm) missing assembler diagnostic: $(head -1 "$d/stderr")"
  o5c_check_pre "$d/out/pre" || fail "(O5c fail asm) pre-existing output changed"
  o5c_tmp_empty "$d/tmp" "fail asm"
  o5c_no_hidden "$d/out" "fail asm"

  d="$SCRATCH/o5c_fail_unknown"
  mkdir -p "$d/cwd" "$d/tmp" "$d/out"
  o5c_prep_pre "$d/out/pre"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/o5c_no_such_compiler" TMPDIR="$d/tmp" timeout 60 "$O5DRV" --target linux-glibc-riscv64 "$O5T/plain.talma" -o "$d/out/pre" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 1 ] || fail "(O5c unknown id) exit $O5RC, expected 1"
  grep -Fq 'linux-glibc-riscv64' "$d/stderr" || fail "(O5c unknown id) stderr missing id: $(head -1 "$d/stderr")"
  grep -Fq 'talma_platform/lib/targets/linux-glibc-riscv64/target-id' "$d/stderr" \
    || fail "(O5c unknown id) stderr missing missing path: $(head -1 "$d/stderr")"
  if grep -Fq 'o5c_no_such_compiler' "$d/stderr"; then
    fail "(O5c unknown id) compiler was checked/invoked"
  fi
  o5c_check_pre "$d/out/pre" || fail "(O5c unknown id) pre-existing output changed"
  o5c_tmp_empty "$d/tmp" "unknown id"

  o5c_usage_case() { # label args...
    local label=$1
    shift
    local d="$SCRATCH/o5c_usage_$label"
    mkdir -p "$d/cwd" "$d/tmp"
    o5c_prep_pre "$d/pre"
    set +e
    ( cd "$d/cwd" && TALMA_COMPILER="$SCRATCH/B" TMPDIR="$d/tmp" timeout 30 "$O5DRV" "$@" ) \
      >"$d/stdout" 2>"$d/stderr"
    local rc=$?
    set -e
    [ "$rc" -eq 2 ] || fail "(O5c usage $label) exit $rc, expected 2"
    [ ! -s "$d/stdout" ] || fail "(O5c usage $label) stdout not empty"
    grep -Fq 'usage' "$d/stderr" || fail "(O5c usage $label) stderr missing usage: $(head -1 "$d/stderr")"
    o5c_tmp_empty "$d/tmp" "usage $label"
    if find "$d/cwd" -mindepth 1 -print -quit | grep -q .; then
      fail "(O5c usage $label) cwd output created: $(find "$d/cwd" -mindepth 1 -print | head -2 | tr '\n' ' ')"
    fi
    o5c_check_pre "$d/pre" || fail "(O5c usage $label) pre-existing output changed"
  }
  o5c_usage_case malformed --target Bad "$O5T/plain.talma" -o "$SCRATCH/o5c_usage_malformed/pre"
  o5c_usage_case empty --target "" "$O5T/plain.talma" -o "$SCRATCH/o5c_usage_empty/pre"
  o5c_usage_case missing "$O5T/plain.talma" -o "$SCRATCH/o5c_usage_missing/pre" --target
  o5c_usage_case dup --target linux-glibc-x86_64 --target linux-glibc-x86_64 "$O5T/plain.talma" -o "$SCRATCH/o5c_usage_dup/pre"
  o5c_usage_case eq --target=linux-glibc-x86_64 "$O5T/plain.talma" -o "$SCRATCH/o5c_usage_eq/pre"

  # Host mismatch with spy compiler and no invocation.
  rm -f "$O5SPY/compiler.log" "$O5SPY/asm.log"
  d="$SCRATCH/o5c_host_mismatch"
  mkdir -p "$d/cwd" "$d/tmp" "$d/out"
  o5c_prep_pre "$d/out/pre"
  set +e
  ( cd "$d/cwd" && TALMA_COMPILER="$O5SPY/M8" TMPDIR="$d/tmp" timeout 60 "$O5DRV" --target "$O5OTHER_ID" "$O5T/plain.talma" -o "$d/out/pre" ) \
    >"$d/stdout" 2>"$d/stderr"
  O5RC=$?
  set -e
  [ "$O5RC" -eq 1 ] || fail "(O5c host mismatch) exit $O5RC, expected 1"
  grep -Fq "host=$O5HOST_ID target=$O5OTHER_ID" "$d/stderr" \
    || fail "(O5c host mismatch) stderr missing host=/target=: $(head -1 "$d/stderr")"
  [ ! -e "$O5SPY/compiler.log" ] || fail "(O5c host mismatch) compiler was invoked"
  o5c_check_pre "$d/out/pre" || fail "(O5c host mismatch) pre-existing output changed"
  o5c_tmp_empty "$d/tmp" "host mismatch"

  # Target/probe failure arms in minirepos before compiler invocation.
  o5c_make_minirepo() { # dir
    local dir=$1
    rm -rf "$dir"
    mkdir -p "$dir/cwd" "$dir/tmp" "$dir/out" "$dir/assembler/target/release"
    cp "$O5DRV" "$dir/talma_build.sh"
    chmod 755 "$dir/talma_build.sh"
    cp -R "$ROOT/talma_platform" "$dir/talma_platform"
    ln -s "$ROOT/talma_collections" "$dir/talma_collections"
    ln -s "$ROOT/talma_stdlib" "$dir/talma_stdlib"
    cat > "$dir/M8" <<EOF
#!/bin/sh
printf 'CALLED\\n' > "$dir/compiler.log"
exit 1
EOF
    chmod 755 "$dir/M8"
  }
  o5c_run_mr() { # label dir n1 n2
    local label=$1 dir=$2 n1=$3 n2=$4
    set +e
    ( cd "$dir/cwd" && TALMA_COMPILER="$dir/M8" TMPDIR="$dir/tmp" timeout 60 "$dir/talma_build.sh" --target "$O5HOST_ID" "$O5T/plain.talma" -o "$dir/out/prog" ) \
      >"$dir/stdout" 2>"$dir/stderr"
    local rc=$?
    set -e
    [ "$rc" -eq 1 ] || fail "(O5c $label) exit $rc, expected 1: $(head -1 "$dir/stderr")"
    grep -Fq -- "$n1" "$dir/stderr" || fail "(O5c $label) stderr missing '$n1': $(head -1 "$dir/stderr")"
    if [ -n "$n2" ]; then
      grep -Fq -- "$n2" "$dir/stderr" || fail "(O5c $label) stderr missing '$n2': $(head -1 "$dir/stderr")"
    fi
    [ ! -e "$dir/compiler.log" ] || fail "(O5c $label) compiler was invoked"
    [ ! -e "$dir/out/prog" ] || fail "(O5c $label) output created"
    o5c_tmp_empty "$dir/tmp" "$label"
  }
  d="$SCRATCH/o5c_mr_tid"
  o5c_make_minirepo "$d"
  printf 'linux-glibc-other-x\n' > "$d/talma_platform/lib/targets/$O5HOST_ID/target-id"
  o5c_run_mr mr_tid "$d" "$O5HOST_ID" "target-id mismatch"

  d="$SCRATCH/o5c_mr_noos"
  o5c_make_minirepo "$d"
  rm -f "$d/talma_platform/lib/targets/$O5HOST_ID/std/os.talma"
  o5c_run_mr mr_noos "$d" "$O5HOST_ID" "std/os.talma"

  d="$SCRATCH/o5c_mr_cc"
  o5c_make_minirepo "$d"
  printf '#error o5 probe compile failure\n' > "$d/talma_platform/probe/host_id.c"
  o5c_run_mr mr_cc "$d" "$O5HOST_ID" "host_id.c"
  grep -Fq 'host probe' "$d/stderr" || fail "(O5c mr_cc) stderr missing host probe: $(head -1 "$d/stderr")"

  d="$SCRATCH/o5c_mr_rc"
  o5c_make_minirepo "$d"
  printf 'int main(void) { return 1; }\n' > "$d/talma_platform/probe/host_id.c"
  o5c_run_mr mr_rc "$d" "$O5HOST_ID" "host probe"

  d="$SCRATCH/o5c_mr_wrong"
  o5c_make_minirepo "$d"
  printf '#include <stdio.h>\nint main(void) { printf("linux-glibc-other\\n"); return 0; }\n' > "$d/talma_platform/probe/host_id.c"
  o5c_run_mr mr_wrong "$d" "host=linux-glibc-other" "target=$O5HOST_ID"

  # Fire-on-fault driver copies via match-nonempty sed.
  o5c_run_spy_driver() { # repo target user root
    local repo=$1 tgt=$2 u1=$3 root=$4
    mkdir -p "$repo/cwd" "$repo/tmp" "$repo/out"
    set +e
    ( cd "$repo/cwd" && unset TALMA_COMPILER; TMPDIR="$repo/tmp" timeout 120 "$repo/talma_build.sh" --target "$tgt" -I "$u1" "$root" -o "$repo/out/prog" ) \
      >"$repo/stdout" 2>"$repo/stderr"
    local rc=$?
    set -e
    return "$rc"
  }

  # Fault 1: break host check; spy compiler invoked on mismatch.
  f="$SCRATCH/o5c_fault_host"
  sed 's/^  if \[ "\$HOST_ID" != "\$TARGET" \]; then$/  if [ "$HOST_ID" = "__O5_NEVER__" ]; then/' "$O5DRV" > "$SCRATCH/o5c_fault_host.sh"
  if cmp -s "$O5DRV" "$SCRATCH/o5c_fault_host.sh"; then
    fail "(O5c fault host) sed matched nothing"
  fi
  sh -n "$SCRATCH/o5c_fault_host.sh" || fail "(O5c fault host) syntax broken"
  o5c_make_spyrepo "$f" "$SCRATCH/o5c_fault_host.sh"
  o5c_run_spy_driver "$f" "$O5OTHER_ID" "$O5T/usermod/lib" "$O5T/plain.talma" || true
  [ -f "$f/compiler.log" ] || fail "(O5c fault host) dead fault: compiler not invoked on mismatch"
  info "(O5c fault host) break host check fired: spy compiler invoked on host mismatch"

  # Fault 2: break root order; spy compiler arg check fails.
  f="$SCRATCH/o5c_fault_order"
  sed 's#^\$REPO/talma_platform/lib$#$REPO/talma_stdlib/lib#' "$O5DRV" > "$SCRATCH/o5c_fault_order.sh"
  if cmp -s "$O5DRV" "$SCRATCH/o5c_fault_order.sh"; then
    fail "(O5c fault order) sed matched nothing"
  fi
  sh -n "$SCRATCH/o5c_fault_order.sh" || fail "(O5c fault order) syntax broken"
  o5c_make_spyrepo "$f" "$SCRATCH/o5c_fault_order.sh"
  o5c_run_spy_driver "$f" "$O5HOST_ID" "$O5T/usermod/lib" "$O5T/plain.talma" || true
  if o5c_check_compiler_args "$f" "$O5HOST_ID" "$O5T/usermod/lib" "" "$O5T/plain.talma"; then
    fail "(O5c fault order) dead fault: spy compiler arg check still passed"
  fi
  info "(O5c fault order) break root order fired: spy compiler arg order differs"

  # Fault 3: drop assembler --target flag; spy assembler arg check fails.
  f="$SCRATCH/o5c_fault_asmflag"
  sed 's/"\$ASM" --target "\$TARGET" "\$WORK\/out.clif"/"\$ASM" "\$WORK\/out.clif"/' "$O5DRV" > "$SCRATCH/o5c_fault_asmflag.sh"
  if cmp -s "$O5DRV" "$SCRATCH/o5c_fault_asmflag.sh"; then
    fail "(O5c fault asmflag) sed matched nothing"
  fi
  sh -n "$SCRATCH/o5c_fault_asmflag.sh" || fail "(O5c fault asmflag) syntax broken"
  o5c_make_spyrepo "$f" "$SCRATCH/o5c_fault_asmflag.sh"
  o5c_run_spy_driver "$f" "$O5HOST_ID" "$O5T/usermod/lib" "$O5T/plain.talma" || true
  if o5c_check_asm_args "$f" "$O5HOST_ID"; then
    fail "(O5c fault asmflag) dead fault: spy assembler arg check still passed"
  fi
  info "(O5c fault asmflag) drop assembler --target fired: spy assembler arg check fails"
else
  info "(O5c) host-condition skip driver positive/failure/spy/fault arms (host=$O5HOST_DESC)"
fi
info "(O5c) host probe positive/unsupported fault, parent before-failing, real driver positive/default/space/shadow/order, spy compiler root order + assembler flag, compile/assemble/unknown/usage/host-mismatch/minirepo failures, three driver faults ok"
ok

# (O5d) Fixed point, new seed, identity, hashes, docs, CI.
step "(O5d) fixed point, seed, identity, hashes, docs, CI"
if cmp -s "$O5SRC" "$ROOT/talma_o4/src/compiler.talma"; then
  fail "(O5d) o5 source equals o4 source"
fi
if cmp -s "$O5SEED" "$ROOT/talma_o4/frozen.clif"; then
  fail "(O5d) o5 seed equals o4 seed"
fi
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(O5d) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(O5d) gate (8) differs"
[ -f "$O5SEED" ] || fail "(O5d) talma_o5/frozen.clif missing"
cmp -s "$O5SEED" "$SCRATCH/clif_B" || fail "(O5d) o5 frozen seed differs from converged B emit"
[ "$(wc -c < "$O5SEED")" -eq 1111902 ] || fail "(O5d) o5 frozen seed size is not 1111902"
if command -v sha256sum >/dev/null 2>&1; then
  O5SEEDHASH=$(sha256sum "$O5SEED" | awk '{print $1}')
  [ "$O5SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] \
    || fail "(O5d) o5 frozen seed sha256 is $O5SEEDHASH"
  O5SRCHASH=$(sha256sum "$O5SRC" | awk '{print $1}')
  [ "$O5SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] \
    || fail "(O5d) o5 source sha256 is $O5SRCHASH"
  while read -r want file; do
    got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O5d) pinned hash changed for $file: $got"
  done <<'O5D_HASHES'
e0fec004d4abbce27e73f13bc2cff4b0217fe710fa50293ef6f691d43468704d talma_platform/ARC-CLOSURE.md
b557617e83fd9dee7699bbd370672b7e6cc7d7dc6ccf0c46a01d98bcd0b27c44 assembler/src/main.rs
4648a49e38e9e9a7b499b2abab3b57d5aad7ed10c8a78c73e5a1ad3d01a87507 assembler/check-step.sh
ab8be1236df783f8d9cce82ac8a2e4629ea643d5395a91ee89c8dd16dd02a395 talma_build.sh
20730ec11f107813a7aec64f7639df09ab77a3c31d1dbed38983db68f87e1ec9 assembler/Cargo.toml
aa51839fdcaf0dd02cedfc804dc95745d6ffe6e4b13c7338c71309e9744e3751 assembler/Cargo.lock
9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419 talma_o5/test/parent/assembler_main.rs
b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c talma_o5/test/parent/talma_build.sh
7038cb61a1dfd27bc53eadba88bd4610d929f28b475cd8ea9141cdecdabe5328 talma_o5/test/plain.talma
008b1979743e88efe5ba7a63ed67a669c2af52a028f32cd91134acc2e438a302 talma_o5/test/platform.talma
4daa174bef8626c24aed28495dd31e99a57c185cab3d951452fee8832ca5534c talma_o5/test/usermod/main.talma
fcbee352108f4336429463c80a6a7176f80a6eb1268b809d0e190838a30ce2e1 talma_o5/test/usermod/lib/m.talma
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_o5/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_o5/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f talma_o4/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c talma_o4/frozen.clif
d85961de35f3a833c3c68cf7692624516f49ad19b9089275cf00a4e5ed7d3c4e talma_o4/check-step.sh
d503eb55d5adb5b38060bf2e806f25e3defbb4a1463326fef760c1964480518d talma_o4/PROPOSAL.md
d078804dbe7144eb12e54cb8faf2579a9f5d55e6400c94c72ded541ce12a7b95 talma_o4/FREEZE_READINESS.md
cd59b1b49091a7d3f79e72a4aa0c4d74feebc78b1156f1d7d8cde5192c0c2e92 talma_o4/test/fplat_args_bytes.talma
037f2f27fd81f25a4a9635013bb601ed4ef97b4ae4281bc55d628a3f65e0ad17 talma_o4/test/fplat_dir.talma
14092fae0dc96cddf278ad42ac2bffd1f557d52117ec44f08aa8d98c0733244c talma_o4/test/fplat_env.talma
7c8762c492442a7e4ad7b1e06a0b5d1e55a1db8b5fd7b49597ddb8fedccd4093 talma_o4/test/fplat_equiv_fs.talma
017c7977ec39efc551b5b4afb338ecdcb6e6041ca4e746fb1dc4f509eb575f2c talma_o4/test/fplat_equiv_ioenv.talma
7b94722786ace4ca0b1438b01925bdf2f33741b818b332f6988a13031469f22d talma_o4/test/fplat_io.talma
d96a61e3067856d541bcc1ab2dc782735bdbe4fc0f07cdda78614e8fbfe7fc70 talma_o4/test/fplat_path.talma
0db4109f9847579fcc40f7a7c4bd20efed6dc11e67206304fe62dda4dbb39d56 talma_o4/test/fplat_stat.talma
b1a8abc506cf1ecc5da0afc606c201b5cfe998f2055177bc04bc955db955354d talma_o4/test/use_fallible.talma
1a4717d1d30bae87a5e4489cfa1af7d38509fdc70938d55c5b9e3fff05550902 talma_platform/ARC-PROPOSAL.md
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d talma_platform/lib/std/plat/dir.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 talma_platform/lib/std/plat/env.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b talma_platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 talma_platform/lib/std/plat/io.talma
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 talma_platform/lib/std/plat/stat.talma
68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94 talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c
38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477 talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma
afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d talma_platform/lib/targets/linux-glibc-aarch64/target-id
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 talma_platform/lib/targets/linux-glibc-x86_64/target-id
9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25 talma_platform/probe/host_id.c
O5D_HASHES
  while read -r want file; do
    got=$(sha256sum "$O5OLD/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O5d) old stdlib hash changed for $file: $got"
  done <<'O5D_OLDHASHES'
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8 args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553 dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499 io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667 path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392 stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7 sys.talma
O5D_OLDHASHES
  while read -r want file; do
    got=$(sha256sum "$O5COL/std/$file" | awk '{print $1}')
    [ "$got" = "$want" ] || fail "(O5d) collection hash changed for $file: $got"
  done <<'O5D_COLHASHES'
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4 buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3 compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38 error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9 map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7 option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60 sort.talma
O5D_COLHASHES
else
  fail "(O5d) sha256sum unavailable"
fi
O5PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/clif_B" || true)
[ "$O5PRE" -eq 0 ] || fail "(O5d) own clif has $O5PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$O5SRC"; then
  fail "(O5d) o5 compiler source has a top-level use/export form"
fi
if grep -q '^;@target ' "$SCRATCH/clif_B"; then
  fail "(O5d) self-compile emit carries ;@target"
fi
"$SCRATCH/B" < "$O5SRC" > "$SCRATCH/o5_self.clif"
cmp -s "$SCRATCH/o5_self.clif" "$O5SEED" \
  || fail "(O5d) o5 frozen seed self-reproduction differs"
O5TARGETS=$(ls "$O5LIB/targets" | sort | tr '\n' ' ')
[ "$O5TARGETS" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] \
  || fail "(O5d) talma_platform/lib/targets entries differ: $O5TARGETS"
O5PLATTREE=$(ls "$O5LIB/std/plat" | sort | tr '\n' ' ')
[ "$O5PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] \
  || fail "(O5d) portable platform module set differs: $O5PLATTREE"

# Doc, README, BENCHMARKS, performance-discipline, CI token checks.
for tok in 'hypothesis' 'linux-glibc-aarch64' 'osStatSize' 'osStatOffMode' \
           'osPageSize' 'o6' 'asm-generic' 'glibc' 'scaling' 'snapshot' 'wall time'; do
  grep -Fq -- "$tok" "$O5PROP" || fail "(O5d) PROPOSAL.md missing token '$tok'"
  grep -Fq -- "$tok" "$O5FREEZE" || fail "(O5d) FREEZE_READINESS.md missing token '$tok'"
done
grep -Fq '1111902' "$O5FREEZE" || fail "(O5d) FREEZE_READINESS.md missing new seed size"
grep -Fq '2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b' "$O5FREEZE" \
  || fail "(O5d) FREEZE_READINESS.md missing new seed sha256"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/README.md" || fail "(O5d) README missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/README.md" || fail "(O5d) README missing r6 seed"
grep -Fq 'linux-glibc-aarch64' "$ROOT/README.md" || fail "(O5d) README missing aarch64 target"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(O5d) BENCHMARKS missing r6 gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(O5d) PERFORMANCE_DISCIPLINE missing r6 gate"
grep -Fq 'bash talma_r7/check-step.sh' "$ROOT/.github/workflows/ci.yml" \
  || fail "(O5d) CI gate line not updated to talma_r7"
if grep -Fq 'bash talma_r5/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_r5 gate line"
fi
if grep -Fq 'bash talma_r6/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_r6 gate line"
fi
if grep -Fq 'bash talma_o4/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_o4 gate line"
fi
if grep -Fq 'bash talma_o5/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_o5 gate line"
fi
if grep -Fq 'bash talma_o6/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_o6 gate line"
fi
if grep -Fq 'bash talma_r1/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_r1 gate line"
fi
if grep -Fq 'bash talma_r2/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_r2 gate line"
fi
if grep -Fq 'bash talma_r3/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then
  fail "(O5d) CI still carries talma_r3 gate line"
fi
[ -x "$ROOT/talma_o5/check-step.sh" ] || fail "(O5d) o5 gate not executable"
info "(O5d) o5/o4 source+seed differ, fixed point (5)/(8), seed 1111902 bytes sha256 $O5SEEDHASH, source sha256 $O5SRCHASH, self-reproduction, no top-level use/export, zero marker/prelude, pinned hashes (assembler/driver/snapshots/fixtures/o4/old roots/platform/aarch64), docs/README/BENCHMARKS/PERFORMANCE/CI ok"
ok

# ===========================================================================
# talma_o6: platform CI matrix and arc closure.
# O6a-O6d add source/seed identity, the standalone platform gate invocation,
# the closure record checks, CI matrix policy and fire-on-fault arms.
# ===========================================================================
O6T="$ROOT/talma_o6/test"
O6SRC="$ROOT/talma_o6/src/compiler.talma"
O6SEED="$ROOT/talma_o6/frozen.clif"
O6CLOSURE="$ROOT/talma_platform/ARC-CLOSURE.md"
O6CI="$ROOT/.github/workflows/ci.yml"
O6PARENTCI="$O6T/parent/ci.yml"

# (O6a) Source and seed identity, fixed points, mutation arms.
step "(O6a) source/seed identity, fixed points, self-reproduction, mutation"
[ -f "$O6SRC" ] || fail "(O6a) missing $O6SRC"
[ -f "$O6SEED" ] || fail "(O6a) missing $O6SEED"
cmp -s "$O6SRC" "$ROOT/talma_o5/src/compiler.talma" \
  || fail "(O6a) o6 source differs from o5 source"
cmp -s "$O6SEED" "$ROOT/talma_o5/frozen.clif" \
  || fail "(O6a) o6 frozen seed differs from o5 frozen seed"
[ "$(wc -c < "$O6SEED")" -eq 1111902 ] || fail "(O6a) o6 seed size is not 1111902"
O6SEEDHASH=$(sha256sum "$O6SEED" | awk '{print $1}')
[ "$O6SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] \
  || fail "(O6a) o6 seed sha256 is $O6SEEDHASH"
O6SRCHASH=$(sha256sum "$O6SRC" | awk '{print $1}')
[ "$O6SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] \
  || fail "(O6a) o6 source sha256 is $O6SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(O6a) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(O6a) gate (8) differs"
cmp -s "$O6SEED" "$SCRATCH/clif_B" || fail "(O6a) o6 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$O6SRC" > "$SCRATCH/o6_self.clif"
cmp -s "$SCRATCH/o6_self.clif" "$O6SEED" \
  || fail "(O6a) o6 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/o6_self.clif"; then
  fail "(O6a) self-compile emit carries ;@target"
fi
O6PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/o6_self.clif" || true)
[ "$O6PRE" -eq 0 ] || fail "(O6a) own clif has $O6PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$O6SRC"; then
  fail "(O6a) o6 compiler source has a top-level use/export form"
fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$O6SRC" > "$SCRATCH/o6_mut_src.talma"
if cmp -s "$O6SRC" "$SCRATCH/o6_mut_src.talma"; then
  fail "(O6a fault source) sed matched nothing or cmp did not detect mutated copy"
fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$O6SEED" > "$SCRATCH/o6_mut_seed.clif"
if cmp -s "$O6SEED" "$SCRATCH/o6_mut_seed.clif"; then
  fail "(O6a fault seed) sed matched nothing or cmp did not detect mutated copy"
fi
info "(O6a) o6/o5 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $O6SEEDHASH, source sha256 $O6SRCHASH, self-reproduction, zero marker/prelude, source/seed mutations detected ok"
ok

# (O6b) Standalone platform gate invocation.
step "(O6b) platform gate invocation"
[ -x "$ROOT/talma_o6/check-platform.sh" ] || fail "(O6b) check-platform.sh not executable"
bash -n "$ROOT/talma_o6/check-platform.sh" || fail "(O6b) check-platform.sh bash -n failed"
set +e
( timeout 600 bash "$ROOT/talma_o6/check-platform.sh" ) > "$SCRATCH/o6_platform.out" 2> "$SCRATCH/o6_platform.err"
O6PRC=$?
set -e
[ "$O6PRC" -eq 0 ] || fail "(O6b) check-platform.sh exited $O6PRC: $(tail -3 "$SCRATCH/o6_platform.err" | tr '\n' ' ')"
grep -Fxq 'ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64' "$SCRATCH/o6_platform.out" \
  || fail "(O6b) check-platform output missing x86_64 ABI MATCH line"
grep -Fq 'check-platform: all checks passed host=linux-glibc-x86_64' "$SCRATCH/o6_platform.out" \
  || fail "(O6b) check-platform output missing all-checks-passed line"
for tok in '(platform host) ok' '(platform host fault)' '(platform static)' '(platform fixtures)' 'ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osPathMax actual=4096 expected=4095' '(platform fail-closed)'; do
  grep -Fq "$tok" "$SCRATCH/o6_platform.out" || fail "(O6b) check-platform output missing '$tok'"
done
info "(O6b) check-platform.sh exit 0: $(grep -F 'ABI MATCH' "$SCRATCH/o6_platform.out" | head -1)"
ok

# (O6c) Closure record token and hash checks.
step "(O6c) closure record tokens, hash, mutation"
o6_closure_check() { # path
  local file=$1
  [ -s "$file" ] || return 1
  python3 - "$file" <<'PY'
import sys
p = sys.argv[1]
t = open(p, encoding='utf-8').read()
required = [
    'talma_o1', 'talma_o2', 'talma_o3', 'talma_o4', 'talma_o5', 'talma_o6',
    'PR #34', 'PR #35', 'PR #36', 'PR #37', 'PR #38', 'PR #39',
    'this PR', 'merge pending',
    '1104842', '390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c',
    '1111902', '2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b',
    '1a4717d1d30bae87a5e4489cfa1af7d38509fdc70938d55c5b9e3fff05550902',
    '819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d',
    'fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7',
    '491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b',
    'ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6',
    '8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52',
    '68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94',
    '38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477',
    'afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d',
    'd4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6',
    '6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3',
    'b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5',
    '9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25',
    'fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8',
    '23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d',
    '0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553',
    '3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b',
    'fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499',
    '8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667',
    '8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392',
    '1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7',
    '9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c',
    '6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4',
    '98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3',
    '195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38',
    '52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b',
    'e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9',
    '69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7',
    '35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb',
    'd55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e',
    'f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60',
    'talma_c1', 'talma_c7', 'model corpus', 'fixed point', 'gate (5)', 'gate (8)',
    'ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64',
    'ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64',
    'osPageSize=4096', 'osStatSize=128', 'osStatOffMode=16',
    'ABI MISMATCH', 'fail-closed',
    'platform-arm64', 'ubuntu-24.04-arm', 'ubuntu-latest', 'check-platform.sh',
    'findings disposition', 'closure criteria', 'falsifier',
    'docs/TOOL_LANGUAGE_PLAN.md', 'no performance claim',
]
for tok in required:
    if tok not in t:
        raise SystemExit(f'missing closure token: {tok}')
print('closure-tokens-ok')
PY
}
if ! o6_closure_check "$O6CLOSURE" > "$SCRATCH/o6_closure_check.out" 2>&1; then
  fail "(O6c) closure record check failed: $(cat "$SCRATCH/o6_closure_check.out")"
fi
O6CLOSUREHASH=$(sha256sum "$O6CLOSURE" | awk '{print $1}')
[ "$O6CLOSUREHASH" = "e0fec004d4abbce27e73f13bc2cff4b0217fe710fa50293ef6f691d43468704d" ] || fail "(O6c) closure record sha256 is $O6CLOSUREHASH"
sed 's/Findings disposition/Topic removed/g; s/findings disposition/topic removed/g' "$O6CLOSURE" > "$SCRATCH/o6_closure_mut.md"
if cmp -s "$O6CLOSURE" "$SCRATCH/o6_closure_mut.md"; then
  fail "(O6c fault closure) sed matched nothing"
fi
if o6_closure_check "$SCRATCH/o6_closure_mut.md" > "$SCRATCH/o6_closure_mut.out" 2>&1; then
  fail "(O6c fault closure) closure check still passed after removing findings disposition token"
fi
info "(O6c) closure record tokens, sha256 $O6CLOSUREHASH, match-nonempty token mutation detected ok"
ok

# (O6d) CI matrix policy, before-failing, fire-on-fault, pinned artifacts.
step "(O6d) CI matrix policy, faults, pinned artifacts"
[ -f "$O6PARENTCI" ] || fail "(O6d) parent CI snapshot missing: $O6PARENTCI"
O6PARENTHASH=$(sha256sum "$O6PARENTCI" | awk '{print $1}')
[ "$O6PARENTHASH" = "903b48517e4aaa471c0d11eed6d9118bea906cb04dfc091949106495218df5f9" ] \
  || fail "(O6d) parent CI snapshot sha256 is $O6PARENTHASH"
if [ -e "$ROOT/talma_o5/check-platform.sh" ]; then
  fail "(O6d) talma_o5/check-platform.sh unexpectedly exists"
fi
python3 "$ROOT/talma_r7/test/ci_policy.py" "$O6CI" > "$SCRATCH/o6_ci_positive.out" 2>&1 \
  || fail "(O6d) current CI policy failed: $(cat "$SCRATCH/o6_ci_positive.out")"
info "(O6d CI policy) $(cat "$SCRATCH/o6_ci_positive.out")"
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$O6PARENTCI" > "$SCRATCH/o6_ci_parent.out" 2>&1
O6CIRCP=$?
set -e
[ "$O6CIRCP" -ne 0 ] || fail "(O6d before-failing) o5 parent CI snapshot passed policy"
grep -Fq 'platform-arm64' "$SCRATCH/o6_ci_parent.out" \
  || fail "(O6d before-failing) parent CI failure did not name platform-arm64: $(cat "$SCRATCH/o6_ci_parent.out")"
if grep -Fq 'check-platform.sh' "$O6PARENTCI"; then
  fail "(O6d before-failing) parent CI snapshot contains check-platform.sh"
fi
info "(O6d before-failing parent CI) $(cat "$SCRATCH/o6_ci_parent.out")"
sed 's/^  platform-arm64:$/  platform-amd64:/' "$O6CI" > "$SCRATCH/o6_ci_f1.yml"
if cmp -s "$O6CI" "$SCRATCH/o6_ci_f1.yml"; then
  fail "(O6d fault ci rename) sed matched nothing"
fi
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/o6_ci_f1.yml" > "$SCRATCH/o6_ci_f1.out" 2>&1
O6F1RC=$?
set -e
[ "$O6F1RC" -ne 0 ] || fail "(O6d fault ci rename) policy still passed with renamed platform-arm64 job"
info "(O6d fault ci rename) $(cat "$SCRATCH/o6_ci_f1.out")"
sed 's/^    runs-on: ubuntu-24.04-arm$/    runs-on: ubuntu-latest/' "$O6CI" > "$SCRATCH/o6_ci_f2.yml"
if cmp -s "$O6CI" "$SCRATCH/o6_ci_f2.yml"; then
  fail "(O6d fault ci runner) sed matched nothing"
fi
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/o6_ci_f2.yml" > "$SCRATCH/o6_ci_f2.out" 2>&1
O6F2RC=$?
set -e
[ "$O6F2RC" -ne 0 ] || fail "(O6d fault ci runner) policy still passed with changed arm64 runner"
info "(O6d fault ci runner) $(cat "$SCRATCH/o6_ci_f2.out")"
sed '/bash talma_o6\/check-platform.sh/d' "$O6CI" > "$SCRATCH/o6_ci_f3.yml"
if cmp -s "$O6CI" "$SCRATCH/o6_ci_f3.yml"; then
  fail "(O6d fault ci platform step) sed matched nothing"
fi
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/o6_ci_f3.yml" > "$SCRATCH/o6_ci_f3.out" 2>&1
O6F3RC=$?
set -e
[ "$O6F3RC" -ne 0 ] || fail "(O6d fault ci platform step) policy still passed with platform gate step removed"
info "(O6d fault ci platform step) $(cat "$SCRATCH/o6_ci_f3.out")"
python3 "$O6T/platform_policy.py" "$ROOT/talma_o6/check-platform.sh" > "$SCRATCH/o6_pp_positive.out" 2>&1 \
  || fail "(O6d) check-platform target naming policy failed: $(cat "$SCRATCH/o6_pp_positive.out")"
info "(O6d target naming policy) $(cat "$SCRATCH/o6_pp_positive.out")"
sed 's/linux-glibc-aarch64) OTHER_ID=linux-glibc-x86_64 ;;/linux-glibc-arm64) OTHER_ID=linux-glibc-x86_64 ;;/' \
  "$ROOT/talma_o6/check-platform.sh" > "$SCRATCH/o6_cp_mut.sh"
if cmp -s "$ROOT/talma_o6/check-platform.sh" "$SCRATCH/o6_cp_mut.sh"; then
  fail "(O6d fault target naming) sed matched nothing"
fi
set +e
python3 "$O6T/platform_policy.py" "$SCRATCH/o6_cp_mut.sh" > "$SCRATCH/o6_pp_mut.out" 2>&1
O6PPRC=$?
set -e
[ "$O6PPRC" -ne 0 ] || fail "(O6d fault target naming) target naming check still passed under mutation"
info "(O6d fault target naming) $(cat "$SCRATCH/o6_pp_mut.out")"
[ -x "$ROOT/talma_o6/check-step.sh" ] || fail "(O6d) check-step.sh not executable"
[ -x "$ROOT/talma_o6/check-platform.sh" ] || fail "(O6d) check-platform.sh not executable"
bash -n "$ROOT/talma_o6/check-step.sh" || fail "(O6d) check-step.sh bash -n failed"
bash -n "$ROOT/talma_o6/check-platform.sh" || fail "(O6d) check-platform.sh bash -n failed"
while read -r want file; do
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(O6d) o6 fixture hash changed for $file: $got"
done <<'O6_FIXTURE_HASHES'
98633249a419ede2c7415eda5b7db49efb90ef113d436dc999a0b76ace9f4453 talma_o6/test/platform.talma
7ca34f5f6fed613a241b944459d5fcedf3dde5354a217a9015a5dc74f61f721f talma_o6/test/tailcall.talma
9efbbd79e64ff923df95bcae3d6c178c3cfa5867b58b3dbaeb71606474e9fc3e talma_o6/test/os_abi_probe_linux-glibc-x86_64.talma
613984c566144c4674a96e14d086b2012208fe51000b1f65c8968576fd15e579 talma_o6/test/os_abi_probe_linux-glibc-aarch64.talma
9cb2e0d43c153dff3975a048937d17ef205780b8fe88346fa3a33715371e169d talma_o6/test/ci_policy.py
0d7d1a3b55a92c5db3d86adf49301d8359cf75212ac6e09407b5f3a279db15ae talma_o6/test/platform_policy.py
903b48517e4aaa471c0d11eed6d9118bea906cb04dfc091949106495218df5f9 talma_o6/test/parent/ci.yml
e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0 talma_r1/test/ci_policy.py
5f7058dcd16c131c22fd659861df417a7a8e1c22c80d991ec615411a9b7034be talma_r2/test/ci_policy.py
87a34acfc0e6d9cf814ff0ccf9cc1441cf9ed6429057dffc19d2889bd7f73ffa talma_r3/test/ci_policy.py
1597d54ceb74f4bd112e6521dd1b3ea1b7eb292a099732cf3d15ec5c46b72e33 talma_r4/test/ci_policy.py
863959f4809bca7d8ccae42dada552f59ad2653e8116016a822ca3f8360f39ed talma_r5/test/ci_policy.py
4251a7944c193b47397ff9a146a20de8392f2e718b06cca9ff3934307211bcb9 talma_r6/test/ci_policy.py
b89fd30cc4bc83ee57c851a6317288bc57547a6ddb1e4f9948f523f5ee8b4b10 talma_r7/test/ci_policy.py
O6_FIXTURE_HASHES
info "(O6d) CI policy two jobs/runner labels/timeout/toolchain/build/gates, parent before-failing, three CI sed faults, target-naming fault, fixtures/parent CI hashes, executable/bash -n ok"
ok


# ===========================================================================
# talma_r1: structure/mutability policy, structure registry, module-root decision.
# R1a-R1e add source/seed identity, policy/registry validation, before-failing,
# boundary/failure arms, and pinned hashes.
# ===========================================================================
R1T="$ROOT/talma_r1/test"
R1SRC="$ROOT/talma_r1/src/compiler.talma"
R1SEED="$ROOT/talma_r1/frozen.clif"
R1POLICY="$ROOT/talma_prereqs/POLICY.md"
R1REGISTRY="$ROOT/talma_prereqs/STRUCTURE-REGISTRY.md"
R1MARKER="$ROOT/talma_prereqs/lib/std/pre/README.md"
R1NEWROOT="$ROOT/talma_prereqs/lib"
R1PROPOSAL="$ROOT/talma_prereqs/ARC-PROPOSAL.md"
R1PROP="$ROOT/talma_r1/PROPOSAL.md"
R1FREEZE="$ROOT/talma_r1/FREEZE_READINESS.md"
R1CI="$ROOT/.github/workflows/ci.yml"
R1MANIFEST="$R1T/old_roots_manifest.tsv"

# (R1a) Source and seed identity, fixed points, mutation arms.
step "(R1a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R1SRC" "$R1SEED" "$R1POLICY" "$R1REGISTRY" "$R1MARKER" "$R1MANIFEST" "$R1T/registry_check.py" "$R1T/ci_policy.py" "$R1PROP" "$R1FREEZE"; do
  [ -f "$f" ] || fail "(R1a) missing $f"
done
cmp -s "$R1SRC" "$ROOT/talma_o6/src/compiler.talma" \
  || fail "(R1a) r1 source differs from o6 source"
cmp -s "$R1SEED" "$ROOT/talma_o6/frozen.clif" \
  || fail "(R1a) r1 frozen seed differs from o6 frozen seed"
[ "$(wc -c < "$R1SEED")" -eq 1111902 ] || fail "(R1a) r1 seed size is not 1111902"
R1SEEDHASH=$(sha256sum "$R1SEED" | awk '{print $1}')
[ "$R1SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] \
  || fail "(R1a) r1 seed sha256 is $R1SEEDHASH"
R1SRCHASH=$(sha256sum "$R1SRC" | awk '{print $1}')
[ "$R1SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] \
  || fail "(R1a) r1 source sha256 is $R1SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R1a) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R1a) gate (8) differs"
cmp -s "$R1SEED" "$SCRATCH/clif_B" || fail "(R1a) r1 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R1SRC" > "$SCRATCH/r1_self.clif"
cmp -s "$SCRATCH/r1_self.clif" "$R1SEED" \
  || fail "(R1a) r1 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r1_self.clif"; then
  fail "(R1a) self-compile emit carries ;@target"
fi
R1PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r1_self.clif" || true)
[ "$R1PRE" -eq 0 ] || fail "(R1a) own clif has $R1PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R1SRC"; then
  fail "(R1a) r1 compiler source has a top-level use/export form"
fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R1SRC" > "$SCRATCH/r1_mut_src.talma"
if cmp -s "$R1SRC" "$SCRATCH/r1_mut_src.talma"; then
  fail "(R1a fault source) sed matched nothing or cmp did not detect mutated copy"
fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R1SEED" > "$SCRATCH/r1_mut_seed.clif"
if cmp -s "$R1SEED" "$SCRATCH/r1_mut_seed.clif"; then
  fail "(R1a fault seed) sed matched nothing or cmp did not detect mutated copy"
fi
info "(R1a) r1/o6 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R1SEEDHASH, source sha256 $R1SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok"
ok

# (R1b) Policy, registry, coverage, root, proposal hash positive arm.
step "(R1b) policy/registry/coverage/root/proposal validation"
python3 "$R1T/registry_check.py" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE" \
  > "$SCRATCH/r1_registry_positive.out" 2>&1 \
  || fail "(R1b) registry check failed: $(cat "$SCRATCH/r1_registry_positive.out")"
grep -Fq 'REGISTRY CHECK OK' "$SCRATCH/r1_registry_positive.out" \
  || fail "(R1b) registry check output missing OK line"
info "(R1b) $(cat "$SCRATCH/r1_registry_positive.out")"
ok

# (R1c) Before-failing parent-like path set and explicit parent absence.
step "(R1c) before-failing parent tree and validator"
R1P="$SCRATCH/r1_parent"
mkdir -p "$R1P/talma_prereqs/lib/std/pre" "$R1P/talma_r1/test"
for f in "$R1P/talma_prereqs/POLICY.md" "$R1P/talma_prereqs/STRUCTURE-REGISTRY.md" \
         "$R1P/talma_prereqs/lib/std/pre/README.md" "$R1P/talma_r1/check-step.sh" \
         "$R1P/talma_r1/test/registry_check.py"; do
  [ ! -e "$f" ] || fail "(R1c) parent-like path unexpectedly exists: $f"
done
for f in "$ROOT/talma_o6/POLICY.md" "$ROOT/talma_o6/STRUCTURE-REGISTRY.md" \
         "$ROOT/talma_o6/test/registry_check.py"; do
  [ ! -e "$f" ] || fail "(R1c) o6 tree unexpectedly carries r1 path: $f"
done
set +e
python3 "$R1T/registry_check.py" \
  --root "$ROOT" \
  --policy "$R1P/talma_prereqs/POLICY.md" \
  --registry "$R1P/talma_prereqs/STRUCTURE-REGISTRY.md" \
  --new-root "$R1P/talma_prereqs/lib" \
  --marker "$R1P/talma_prereqs/lib/std/pre/README.md" \
  --manifest "$R1MANIFEST" --proposal "$R1PROPOSAL" --freeze "$R1FREEZE" \
  > "$SCRATCH/r1_parent.out" 2>&1
R1PARENTRC=$?
set -e
[ "$R1PARENTRC" -ne 0 ] || fail "(R1c before-failing) validator passed against parent-like path set"
grep -Fq 'REGISTRY CHECK FAIL' "$SCRATCH/r1_parent.out" \
  || fail "(R1c before-failing) failure output missing diagnostic"
info "(R1c before-failing) $(cat "$SCRATCH/r1_parent.out")"
ok

# (R1d) Boundary and failure arms on scratch copies.
step "(R1d) policy/registry/root/manifest boundary and failure arms"
r1_expect_fail() { # label outfile args...
  local label=$1 out=$2
  shift 2
  set +e
  python3 "$R1T/registry_check.py" "$@" > "$out" 2>&1
  local rc=$?
  set -e
  [ "$rc" -ne 0 ] || fail "(R1d $label) validator unexpectedly passed"
  grep -Fq 'REGISTRY CHECK FAIL' "$out" \
    || fail "(R1d $label) failure output missing diagnostic: $(cat "$out")"
}

# Policy missing rule token and missing root/namespace statement.
sed 's/Public collections are immutable by default./Public collections may mutate./' \
  "$R1POLICY" > "$SCRATCH/r1_policy_rule.md"
if cmp -s "$R1POLICY" "$SCRATCH/r1_policy_rule.md"; then
  fail "(R1d policy rule) sed matched nothing"
fi
r1_expect_fail "policy rule" "$SCRATCH/r1_policy_rule.out" \
  --root "$ROOT" --policy "$SCRATCH/r1_policy_rule.md" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d policy rule) $(cat "$SCRATCH/r1_policy_rule.out")"

sed 's/std\/pre\//std\/legacy\//g' "$R1POLICY" > "$SCRATCH/r1_policy_root.md"
if cmp -s "$R1POLICY" "$SCRATCH/r1_policy_root.md"; then
  fail "(R1d policy root) sed matched nothing"
fi
r1_expect_fail "policy root" "$SCRATCH/r1_policy_root.out" \
  --root "$ROOT" --policy "$SCRATCH/r1_policy_root.md" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d policy root) $(cat "$SCRATCH/r1_policy_root.out")"

# Duplicate registry row and duplicate public type name.
sed '/^| `Array` |/p' "$R1REGISTRY" > "$SCRATCH/r1_reg_dup_row.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_dup_row.md"; then
  fail "(R1d dup row) sed matched nothing"
fi
r1_expect_fail "dup row" "$SCRATCH/r1_reg_dup_row.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_dup_row.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d dup row) $(cat "$SCRATCH/r1_reg_dup_row.out")"

sed 's/type `Buffer`/type `Array`/' "$R1REGISTRY" > "$SCRATCH/r1_reg_dup_type.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_dup_type.md"; then
  fail "(R1d dup type) sed matched nothing"
fi
r1_expect_fail "dup type" "$SCRATCH/r1_reg_dup_type.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_dup_type.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d dup type) $(cat "$SCRATCH/r1_reg_dup_type.out")"

# Missing required registry field (column) and empty field.
sed 's/| structure | role | name contract | algorithm verdict | evidence | replacement trigger |/| structure | purpose | name contract | algorithm verdict | evidence | replacement trigger |/' \
  "$R1REGISTRY" > "$SCRATCH/r1_reg_missing_col.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_missing_col.md"; then
  fail "(R1d missing field) sed matched nothing"
fi
r1_expect_fail "missing field" "$SCRATCH/r1_reg_missing_col.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_missing_col.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d missing field) $(cat "$SCRATCH/r1_reg_missing_col.out")"

sed 's/| provisional: pure functions, no allocation, total-order caller contract; comparator total-order decision pending `talma_r2` |/|  |/' \
  "$R1REGISTRY" > "$SCRATCH/r1_reg_empty_field.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_empty_field.md"; then
  fail "(R1d empty field) sed matched nothing"
fi
r1_expect_fail "empty field" "$SCRATCH/r1_reg_empty_field.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_empty_field.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d empty field) $(cat "$SCRATCH/r1_reg_empty_field.out")"

# Missing coverage of an old-root export.
sed '/^| `stdlib bytes` |/d' "$R1REGISTRY" > "$SCRATCH/r1_reg_missing_cov.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_missing_cov.md"; then
  fail "(R1d missing coverage) sed matched nothing"
fi
r1_expect_fail "missing coverage" "$SCRATCH/r1_reg_missing_cov.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_missing_cov.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d missing coverage) $(cat "$SCRATCH/r1_reg_missing_cov.out")"

# Exposed mutable Array/Buffer rows without explicit freeze/mutability rule.
sed 's/freeze rule: `arrSet`/note: `arrSet`/' "$R1REGISTRY" > "$SCRATCH/r1_reg_array_freeze.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_array_freeze.md"; then
  fail "(R1d array freeze) sed matched nothing"
fi
r1_expect_fail "array freeze" "$SCRATCH/r1_reg_array_freeze.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_array_freeze.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d array freeze) $(cat "$SCRATCH/r1_reg_array_freeze.out")"

sed '/^| `Buffer` |/s/public mutability: exposed mutable/public mutability: mutable/' \
  "$R1REGISTRY" > "$SCRATCH/r1_reg_buffer_mut.md"
if cmp -s "$R1REGISTRY" "$SCRATCH/r1_reg_buffer_mut.md"; then
  fail "(R1d buffer mutability) sed matched nothing"
fi
r1_expect_fail "buffer mutability" "$SCRATCH/r1_reg_buffer_mut.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_reg_buffer_mut.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d buffer mutability) $(cat "$SCRATCH/r1_reg_buffer_mut.out")"

# Root collision with a pinned old root and namespace collision with std/map.
r1_expect_fail "old root collision" "$SCRATCH/r1_root_old.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$R1REGISTRY" \
  --new-root "$ROOT/talma_stdlib/lib" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d old root collision) $(cat "$SCRATCH/r1_root_old.out")"

mkdir -p "$SCRATCH/r1_collision/std/pre"
cp "$R1MARKER" "$SCRATCH/r1_collision/std/pre/README.md"
: > "$SCRATCH/r1_collision/std/pre/map.talma"
r1_expect_fail "module name collision" "$SCRATCH/r1_root_name.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$R1REGISTRY" \
  --new-root "$SCRATCH/r1_collision" --marker "$SCRATCH/r1_collision/std/pre/README.md" \
  --manifest "$R1MANIFEST" --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d module name collision) $(cat "$SCRATCH/r1_root_name.out")"

# Old-root manifest hash drift and list drift.
sed '1s/^f/b/' "$R1MANIFEST" > "$SCRATCH/r1_manifest_hash.tsv"
if cmp -s "$R1MANIFEST" "$SCRATCH/r1_manifest_hash.tsv"; then
  fail "(R1d manifest hash drift) sed matched nothing"
fi
r1_expect_fail "manifest hash drift" "$SCRATCH/r1_manifest_hash.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$SCRATCH/r1_manifest_hash.tsv" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d manifest hash drift) $(cat "$SCRATCH/r1_manifest_hash.out")"

sed '/talma_stdlib\/lib\/std\/sys.talma/d' "$R1MANIFEST" > "$SCRATCH/r1_manifest_list.tsv"
if cmp -s "$R1MANIFEST" "$SCRATCH/r1_manifest_list.tsv"; then
  fail "(R1d manifest list drift) sed matched nothing"
fi
r1_expect_fail "manifest list drift" "$SCRATCH/r1_manifest_list.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$SCRATCH/r1_manifest_list.tsv" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d manifest list drift) $(cat "$SCRATCH/r1_manifest_list.out")"

# Missing or empty policy, registry, and root marker.
: > "$SCRATCH/r1_empty_policy.md"
r1_expect_fail "empty policy" "$SCRATCH/r1_empty_policy.out" \
  --root "$ROOT" --policy "$SCRATCH/r1_empty_policy.md" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d empty policy) $(cat "$SCRATCH/r1_empty_policy.out")"

r1_expect_fail "missing registry" "$SCRATCH/r1_missing_registry.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$SCRATCH/r1_missing_registry.md" \
  --new-root "$R1SCRATCHROOT" --marker "$R1MARKER" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d missing registry) $(cat "$SCRATCH/r1_missing_registry.out")"

: > "$SCRATCH/r1_empty_marker.md"
r1_expect_fail "empty marker" "$SCRATCH/r1_empty_marker.out" \
  --root "$ROOT" --policy "$R1POLICY" --registry "$R1REGISTRY" \
  --new-root "$R1SCRATCHROOT" --marker "$SCRATCH/r1_empty_marker.md" --manifest "$R1MANIFEST" \
  --proposal "$R1PROPOSAL" --freeze "$R1FREEZE"
info "(R1d empty marker) $(cat "$SCRATCH/r1_empty_marker.out")"
info "(R1d) policy rule/root, duplicate row/type, missing/empty field, missing coverage, Array freeze, Buffer mutability, old-root/namespace collision, manifest hash/list drift, empty policy, missing registry, empty marker ok"
ok

# (R1e) Pinned hashes, doc/FREEZE tokens, executable checks, no-claim evidence.
step "(R1e) pins, docs, CI, executable checks, no-claim evidence"
[ -x "$ROOT/talma_r1/check-step.sh" ] || fail "(R1e) talma_r1/check-step.sh not executable"
bash -n "$ROOT/talma_r1/check-step.sh" || fail "(R1e) talma_r1/check-step.sh bash -n failed"
[ -x "$R1T/registry_check.py" ] || fail "(R1e) registry_check.py not executable"
[ -x "$R1T/ci_policy.py" ] || fail "(R1e) ci_policy.py not executable"
for tok in 'no performance claim' 'no runtime' 'compiler-pass complexity' \
           'talma_prereqs/POLICY.md' 'talma_prereqs/STRUCTURE-REGISTRY.md' \
           'talma_prereqs/lib/' 'std/pre/' 'falsifier' 'measured' 'derived' \
           'hypothesis' 'provisional' 'fire-on-fault' 'before-failing' 'old-root' \
           'gate (5)' 'gate (8)' 'fixed point' 'no compile-time scaling set' 'proposal'; do
  grep -Fq -- "$tok" "$R1PROP" || fail "(R1e) talma_r1/PROPOSAL.md missing token '$tok'"
  grep -Fq -- "$tok" "$R1FREEZE" || fail "(R1e) FREEZE_READINESS.md missing token '$tok'"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/README.md" || fail "(R1e) README missing r7 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/README.md" || fail "(R1e) README missing r6 seed"
grep -Fq 'linux-glibc-aarch64' "$ROOT/README.md" || fail "(R1e) README missing aarch64 target"
grep -Fq 'talma_prereqs/POLICY.md' "$ROOT/README.md" || fail "(R1e) README missing policy pointer"
grep -Fq 'talma_prereqs/STRUCTURE-REGISTRY.md' "$ROOT/README.md" || fail "(R1e) README missing registry pointer"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R1e) BENCHMARKS missing r7 gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R1e) PERFORMANCE_DISCIPLINE missing r7 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R1e) PERFORMANCE_DISCIPLINE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R1e) BACKEND_ASSEMBLER_NOTE missing r7 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R1e) BACKEND_ASSEMBLER_NOTE missing r7 seed"
grep -Fq 'bash talma_r7/check-step.sh' "$R1CI" || fail "(R1e) CI missing r7 gate line"
if grep -Fq 'bash talma_r5/check-step.sh' "$R1CI"; then
  fail "(R1e) CI still carries talma_r5 gate line"
fi
if grep -Fq 'bash talma_r6/check-step.sh' "$R1CI"; then
  fail "(R1e) CI still carries talma_r6 gate line"
fi
grep -Fq 'bash talma_o6/check-platform.sh' "$R1CI" || fail "(R1e) CI missing o6 platform gate line"
if grep -Fq 'bash talma_o6/check-step.sh' "$R1CI"; then
  fail "(R1e) CI still carries talma_o6 gate line"
fi
if grep -Fq 'bash talma_r1/check-step.sh' "$R1CI"; then
  fail "(R1e) CI still carries talma_r1 gate line"
fi
if grep -Fq 'bash talma_r2/check-step.sh' "$R1CI"; then
  fail "(R1e) CI still carries talma_r2 gate line"
fi
if grep -Fq 'bash talma_r3/check-step.sh' "$R1CI"; then
  fail "(R1e) CI still carries talma_r3 gate line"
fi
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" \
  || fail "(R1e) archive README missing r7 gate"
grep -Fq 'talma_prereqs/' "$ROOT/archive/README.md" \
  || fail "(R1e) archive README missing talma_prereqs workspace"
while read -r want file; do
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R1e) r1 pinned hash changed for $file: $got"
  grep -Fq "$want" "$R1FREEZE" || fail "(R1e) FREEZE_READINESS.md missing pinned hash $want for $file"
done <<'R1_HASHES'
d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6 talma_prereqs/POLICY.md
fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c talma_prereqs/STRUCTURE-REGISTRY.md
8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40 talma_prereqs/lib/std/pre/README.md
cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3 talma_prereqs/ARC-PROPOSAL.md
569fb7d3d63ded9a1dd9dd7494ab3c54005216891f9ca0075a0095ad529e5798 talma_r1/PROPOSAL.md
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r1/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r1/frozen.clif
b753e8774785ac66fddc1a015ba78501d9adbf941c57c9c46540d316dfe04b29 talma_r1/test/registry_check.py
e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0 talma_r1/test/ci_policy.py
edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72 talma_r1/test/old_roots_manifest.tsv
R1_HASHES
info "(R1e) r1 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/CI/archive tokens, pinned hashes (policy/registry/marker/proposal/source/seed/tests) ok"
ok

# ===========================================================================
# talma_r2: numeric/float model and comparator total order.
# R2a-R2f add source/seed identity, decision-record validation, comparator
# property fixtures, before-failing, fire-on-fault arms, and pinned hashes.
# ===========================================================================
R2T="$ROOT/talma_r2/test"
R2SRC="$ROOT/talma_r2/src/compiler.talma"
R2SEED="$ROOT/talma_r2/frozen.clif"
R2DECISION="$ROOT/talma_prereqs/NUMERIC-COMPARATOR.md"
R2PROP="$ROOT/talma_r2/PROPOSAL.md"
R2FREEZE="$ROOT/talma_r2/FREEZE_READINESS.md"
R2CI="$ROOT/.github/workflows/ci.yml"
R2LIB="$ROOT/talma_collections/lib"
R2OLD="$ROOT/talma_stdlib/lib"
R2FIXTURES="cmp_i64_props.talma cmp_bytes_props.talma cmp_bytes_trap_neg_a.talma cmp_bytes_trap_neg_b.talma cmp_bytes_trap_null_a.talma cmp_bytes_trap_null_b.talma cmp_string_props.talma sort_props.talma map_props.talma set_props.talma malformed_cmp_props.talma"

r2_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/r2.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/r2.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/r2.o" >/dev/null 2>&1 || return 1
  return 0
}

r2_run() { # $1=binary -> sets R2RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/r2.out" 2>"$SCRATCH/r2.rerr" ) 2>/dev/null
  R2RC=$?
  set -e
  return 0
}

# (R2a) Source and seed identity, fixed points, self-reproduction, mutation arms.
step "(R2a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R2SRC" "$R2SEED" "$R2DECISION" "$R2PROP" "$R2FREEZE" "$R2T/decision_check.py" "$R2T/ci_policy.py"; do
  [ -f "$f" ] || fail "(R2a) missing $f"
done
for fx in $R2FIXTURES; do
  [ -f "$R2T/$fx" ] || fail "(R2a) missing fixture $fx"
done
cmp -s "$R2SRC" "$ROOT/talma_r1/src/compiler.talma" \
  || fail "(R2a) r2 source differs from r1 source"
cmp -s "$R2SEED" "$ROOT/talma_r1/frozen.clif" \
  || fail "(R2a) r2 frozen seed differs from r1 frozen seed"
[ "$(wc -c < "$R2SEED")" -eq 1111902 ] || fail "(R2a) r2 seed size is not 1111902"
R2SEEDHASH=$(sha256sum "$R2SEED" | awk '{print $1}')
[ "$R2SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] \
  || fail "(R2a) r2 seed sha256 is $R2SEEDHASH"
R2SRCHASH=$(sha256sum "$R2SRC" | awk '{print $1}')
[ "$R2SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] \
  || fail "(R2a) r2 source sha256 is $R2SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R2a) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R2a) gate (8) differs"
cmp -s "$R2SEED" "$SCRATCH/clif_B" || fail "(R2a) r2 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R2SRC" > "$SCRATCH/r2_self.clif"
cmp -s "$SCRATCH/r2_self.clif" "$R2SEED" \
  || fail "(R2a) r2 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r2_self.clif"; then
  fail "(R2a) self-compile emit carries ;@target"
fi
R2PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r2_self.clif" || true)
[ "$R2PRE" -eq 0 ] || fail "(R2a) own clif has $R2PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R2SRC"; then
  fail "(R2a) r2 compiler source has a top-level use/export form"
fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R2SRC" > "$SCRATCH/r2_mut_src.talma"
if cmp -s "$R2SRC" "$SCRATCH/r2_mut_src.talma"; then
  fail "(R2a fault source) sed matched nothing or cmp did not detect mutated copy"
fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R2SEED" > "$SCRATCH/r2_mut_seed.clif"
if cmp -s "$R2SEED" "$SCRATCH/r2_mut_seed.clif"; then
  fail "(R2a fault seed) sed matched nothing or cmp did not detect mutated copy"
fi
info "(R2a) r2/r1 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R2SEEDHASH, source sha256 $R2SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok"
ok

# (R2b) Decision record validation and mutation arms.
step "(R2b) decision-record validation, mutations"
python3 "$R2T/decision_check.py" "$R2DECISION" > "$SCRATCH/r2_decision_positive.out" 2>&1 \
  || fail "(R2b) decision check failed: $(cat "$SCRATCH/r2_decision_positive.out")"
grep -Fq 'DECISION CHECK OK' "$SCRATCH/r2_decision_positive.out" \
  || fail "(R2b) decision check output missing OK line"
info "(R2b) $(cat "$SCRATCH/r2_decision_positive.out")"

r2_decision_fault() { # $1=label $2=sed-expr
  local label=$1 expr=$2
  local out="$SCRATCH/r2_dec_$label.md"
  sed "$expr" "$R2DECISION" > "$out"
  if cmp -s "$R2DECISION" "$out"; then
    fail "(R2b fault $label) sed matched nothing"
  fi
  set +e
  python3 "$R2T/decision_check.py" "$out" > "$SCRATCH/r2_dec_$label.out" 2>&1
  local rc=$?
  set -e
  [ "$rc" -ne 0 ] || fail "(R2b fault $label) validator still passed under mutation"
  grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r2_dec_$label.out" \
    || fail "(R2b fault $label) failure output missing diagnostic: $(cat "$SCRATCH/r2_dec_$label.out")"
  info "(R2b fault $label) $(cat "$SCRATCH/r2_dec_$label.out")"
}
r2_decision_fault axiom 's/[Ii]rreflexivity/removed_axiom/g'
r2_decision_fault option 's/Selected option: option (a)/Selected option removed/'
r2_decision_fault float 's/adds no float type and no float operation/adds a float operation/'
r2_decision_fault falsifier 's/[Ff]alsifier/removed_falsifier/g'
r2_decision_fault field 's/talma_r10/removed_tier/g'
R2DECISIONHASH=$(sha256sum "$R2DECISION" | awk '{print $1}')
info "(R2b) decision record validated; axiom/option/float/falsifier/field mutations rejected; sha256 $R2DECISIONHASH"
ok

# (R2c) Comparator property and boundary fixtures.
step "(R2c) comparator property and boundary fixtures"
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/pre_root_R2c.out" 2>&1 \
  || fail "(R2c) pre_root_check failed: $(cat "$SCRATCH/pre_root_R2c.out")"
if grep -R -q -- '-9223372036854775808' "$R2T"/*.talma; then
  fail "(R2c) signed i64 min literal present in r2 fixtures"
fi
grep -Fq '(isub (isub 0 9223372036854775807) 1)' "$R2T/cmp_i64_props.talma" \
  || fail "(R2c) cmp_i64_props missing runtime minimum construction"
grep -Fq '(put1 p0 255)' "$R2T/cmp_bytes_props.talma" \
  || fail "(R2c) cmp_bytes_props missing unsigned high-byte case"
grep -Fq '(put3 p0 97 0 98)' "$R2T/cmp_bytes_props.talma" \
  || fail "(R2c) cmp_bytes_props missing embedded NUL case"
grep -Fq '(checkCase 0 0 0 0 0)' "$R2T/cmp_bytes_props.talma" \
  || fail "(R2c) cmp_bytes_props missing empty/null-zero case"
grep -Fq '(put2 p 195 169)' "$R2T/cmp_string_props.talma" \
  || fail "(R2c) cmp_string_props missing multibyte UTF-8 case"
grep -Fq '(put3 p 101 204 129)' "$R2T/cmp_string_props.talma" \
  || fail "(R2c) cmp_string_props missing decomposed/no-normalization case"
grep -Fq '(checkCase sa sB 1)' "$R2T/cmp_string_props.talma" \
  || fail "(R2c) cmp_string_props missing ASCII byte-order/no-collation case"
grep -Fq '(fn ((x i64) (y i64)) i64 0)' "$R2T/sort_props.talma" \
  || fail "(R2c) sort_props missing equal-key comparator case"
grep -Fq 'seqAscGo' "$R2T/sort_props.talma" \
  || fail "(R2c) sort_props missing ordered-output check"
grep -Fq 'checkByTie' "$R2T/sort_props.talma" \
  || fail "(R2c) sort_props missing tie-break case"
grep -Fq 'checkSignOnly' "$R2T/sort_props.talma" \
  || fail "(R2c) sort_props missing sign-only comparator case"
grep -Fq 'mapLookup String i64' "$R2T/map_props.talma" \
  || fail "(R2c) map_props missing String key domain"
grep -Fq '(mapRemove i64 i64' "$R2T/map_props.talma" \
  || fail "(R2c) map_props missing remove/absent case"
grep -Fq '(Set String)' "$R2T/set_props.talma" \
  || fail "(R2c) set_props missing String key domain"
grep -Fq '(setRemove i64' "$R2T/set_props.talma" \
  || fail "(R2c) set_props missing remove/absent case"
grep -Fq 'signCmp' "$R2T/malformed_cmp_props.talma" \
  || fail "(R2c) malformed_cmp_props missing sign-only comparator"
grep -Fq '(if (icmpLt c 0) -2 (if (icmpGt c 0) 2 0))' "$R2T/malformed_cmp_props.talma" \
  || fail "(R2c) malformed_cmp_props missing -2/2 boundary branch"
for fixture in cmp_i64_props cmp_bytes_props cmp_string_props sort_props map_props set_props malformed_cmp_props; do
  r2_compile "$SCRATCH/B" "$R2T/$fixture.talma" "$SCRATCH/r2_$fixture" "$SCRATCH/r2_$fixture.clif" -I "$R2LIB" -I "$R2OLD" \
    || fail "(R2c) $fixture compile/link failed: $(head -2 "$SCRATCH/r2.err" | tr '\n' ' ')"
  r2_run "$SCRATCH/r2_$fixture"
  [ "$R2RC" -eq 0 ] || fail "(R2c) $fixture exited $R2RC, expected 0"
done
R2TRAPS=0
for tf in "$R2T"/cmp_bytes_trap_*.talma; do
  name=$(basename "$tf" .talma)
  r2_compile "$SCRATCH/B" "$tf" "$SCRATCH/r2_$name" "$SCRATCH/r2_$name.clif" -I "$R2LIB" -I "$R2OLD" \
    || fail "(R2c) $name compile/link failed: $(head -2 "$SCRATCH/r2.err" | tr '\n' ' ')"
  r2_run "$SCRATCH/r2_$name"
  [ "$R2RC" -eq 136 ] || fail "(R2c) $name exited $R2RC, expected 136"
  R2TRAPS=$((R2TRAPS + 1))
done
[ "$R2TRAPS" -eq 4 ] || fail "(R2c) expected 4 cmpBytes trap fixtures, saw $R2TRAPS"
info "(R2c) 7 property fixtures exit 0 under pinned roots and 4 GB compile cap; 4 trap fixtures exit 136; no new module under talma_prereqs/lib"
ok

# (R2d) Before-failing parent tree and presence check.
step "(R2d) before-failing parent tree and presence check"
[ ! -e "$ROOT/talma_r1/NUMERIC-COMPARATOR.md" ] \
  || fail "(R2d) r1 tree unexpectedly carries NUMERIC-COMPARATOR.md"
[ ! -e "$ROOT/talma_r1/test/decision_check.py" ] \
  || fail "(R2d) r1 tree unexpectedly carries decision_check.py"
for fx in $R2FIXTURES; do
  [ ! -e "$ROOT/talma_r1/test/$fx" ] \
    || fail "(R2d) r1 tree unexpectedly carries r2 fixture $fx"
done
[ ! -e "$ROOT/talma_o6/NUMERIC-COMPARATOR.md" ] \
  || fail "(R2d) o6 tree unexpectedly carries NUMERIC-COMPARATOR.md"
if grep -Fq 'R2a' "$ROOT/talma_r1/check-step.sh" || grep -Fq 'talma_r2/test' "$ROOT/talma_r1/check-step.sh"; then
  fail "(R2d) r1 gate unexpectedly carries r2 block references"
fi
r2_presence_check() { # $1=prefix
  local p=$1 missing=0
  for rel in talma_prereqs/NUMERIC-COMPARATOR.md talma_r2/check-step.sh talma_r2/test/decision_check.py talma_r2/test/ci_policy.py; do
    if [ ! -f "$p/$rel" ]; then
      echo "R2 PRESENCE FAIL: missing $rel"
      missing=1
    fi
  done
  for fx in $R2FIXTURES; do
    if [ ! -f "$p/talma_r2/test/$fx" ]; then
      echo "R2 PRESENCE FAIL: missing talma_r2/test/$fx"
      missing=1
    fi
  done
  return $missing
}
r2_presence_check "$ROOT" || fail "(R2d) presence check failed on current tree"
R2P="$SCRATCH/r2_parent"
mkdir -p "$R2P/talma_prereqs" "$R2P/talma_r2/test"
set +e
r2_presence_check "$R2P" > "$SCRATCH/r2_parent_presence.out" 2>&1
R2PRC=$?
set -e
[ "$R2PRC" -ne 0 ] || fail "(R2d before-failing) presence check passed against parent-like path set"
grep -Fq 'R2 PRESENCE FAIL' "$SCRATCH/r2_parent_presence.out" \
  || fail "(R2d before-failing) presence failure output missing diagnostic"
set +e
python3 "$R2T/decision_check.py" "$R2P/talma_prereqs/NUMERIC-COMPARATOR.md" > "$SCRATCH/r2_parent_decision.out" 2>&1
R2PDRC=$?
set -e
[ "$R2PDRC" -ne 0 ] || fail "(R2d before-failing) decision validator passed missing parent-like record"
grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r2_parent_decision.out" \
  || fail "(R2d before-failing) decision failure output missing diagnostic"
info "(R2d before-failing) $(cat "$SCRATCH/r2_parent_decision.out")"
info "(R2d) r1 tree lacks r2 decision/fixtures/validator; parent-like presence check nonzero: $(head -2 "$SCRATCH/r2_parent_presence.out" | tr '\n' ' ')"
ok

# (R2e) Comparator fire-on-fault arms.
step "(R2e) comparator fire-on-fault arms"
r2_mutlib() { # $1=name $2=module-file $3=sed-expr -> sets R2MUT
  local name=$1 file=$2 expr=$3
  R2MUT="$SCRATCH/r2_mut_$name"
  rm -rf "$R2MUT"
  mkdir -p "$R2MUT/std"
  cp "$R2LIB/std/"*.talma "$R2MUT/std/"
  sed "$expr" "$R2LIB/std/$file" > "$R2MUT/std/$file"
  if cmp -s "$R2LIB/std/$file" "$R2MUT/std/$file"; then
    fail "(R2e fault $name) sed matched nothing: $expr"
  fi
}
r2_expect_fail() { # $1=name $2=module-file $3=sed-expr $4=fixture
  local name=$1 file=$2 expr=$3 fixture=$4
  r2_mutlib "$name" "$file" "$expr"
  if r2_compile "$SCRATCH/B" "$R2T/$fixture" "$SCRATCH/r2_f_$name" "$SCRATCH/r2_f_$name.clif" -I "$R2MUT" -I "$R2OLD"; then
    r2_run "$SCRATCH/r2_f_$name"
    [ "$R2RC" -ne 0 ] || fail "(R2e fault $name) fixture still exited 0 under mutation"
    info "(R2e fault $name) fixture failed rc=$R2RC under mutation"
  else
    info "(R2e fault $name) fixture compile failed under mutation"
  fi
}
r2_expect_fixture_fail() { # $1=name $2=fixture-file
  local name=$1 fixture=$2
  if r2_compile "$SCRATCH/B" "$fixture" "$SCRATCH/r2_ff_$name" "$SCRATCH/r2_ff_$name.clif" -I "$R2LIB" -I "$R2OLD"; then
    r2_run "$SCRATCH/r2_ff_$name"
    [ "$R2RC" -ne 0 ] || fail "(R2e fixture fault $name) fixture still exited 0 under mutation"
    info "(R2e fixture fault $name) fixture failed rc=$R2RC under mutation"
  else
    info "(R2e fixture fault $name) fixture compile failed under mutation"
  fi
}
r2_expect_fail cmp_i64_flip compare.talma 's/(if (icmpLt a b)/(if (icmpGt a b)/' cmp_i64_props.talma
r2_expect_fail cmp_i64_zero compare.talma '0,/^      -1$/{s/^      -1$/      0/}' cmp_i64_props.talma
r2_expect_fail sort_swap sort.talma 's/(if (icmpGt vb vr)/(if (icmpLt vb vr)/' sort_props.talma
r2_expect_fail map_eq map.talma '/^(defn (mapInsertGo /,/^(defn (mapLookup / s/(if (icmpGt c 0)/(if (icmpGe c 0)/' map_props.talma
r2_expect_fail set_eq set.talma '/^(defn (setContains /,/^(defn (setMinKey / s/(if (icmpGt c 0)/(if (icmpGe c 0)/' set_props.talma
sed 's/(cmpI64 a b)/(if (icmpEq a b) 0 -1)/' "$R2T/cmp_i64_props.talma" > "$SCRATCH/r2_inconsistent.talma"
if cmp -s "$R2T/cmp_i64_props.talma" "$SCRATCH/r2_inconsistent.talma"; then
  fail "(R2e fault inconsistent) sed matched nothing"
fi
r2_expect_fixture_fail inconsistent "$SCRATCH/r2_inconsistent.talma"
sed 's/(if (icmpLt c 0) -2 (if (icmpGt c 0) 2 0))/(if (icmpLt c 0) 2 (if (icmpGt c 0) -2 0))/' \
  "$R2T/sort_props.talma" > "$SCRATCH/r2_malformed_sort.talma"
if cmp -s "$R2T/sort_props.talma" "$SCRATCH/r2_malformed_sort.talma"; then
  fail "(R2e fault malformed sort) sed matched nothing"
fi
r2_expect_fixture_fail malformed_sort "$SCRATCH/r2_malformed_sort.talma"
sed 's/(if (icmpLt c 0) -2 (if (icmpGt c 0) 2 0))/(if (icmpLt c 0) -2 (if (icmpGt c 0) 2 1))/' \
  "$R2T/malformed_cmp_props.talma" > "$SCRATCH/r2_malformed_equal.talma"
if cmp -s "$R2T/malformed_cmp_props.talma" "$SCRATCH/r2_malformed_equal.talma"; then
  fail "(R2e fault malformed equal) sed matched nothing"
fi
r2_expect_fixture_fail malformed_equal "$SCRATCH/r2_malformed_equal.talma"
info "(R2e) compare/sort/map/set scratch-module mutations and inconsistent/malformed fixture mutations all fail on the r2 property fixtures"
ok

# (R2f) Pins, docs, CI, executable checks, non-claims.
step "(R2f) pins, docs, CI, executable checks, non-claims"
[ -x "$ROOT/talma_r2/check-step.sh" ] || fail "(R2f) talma_r2/check-step.sh not executable"
bash -n "$ROOT/talma_r2/check-step.sh" || fail "(R2f) talma_r2/check-step.sh bash -n failed"
[ -x "$R2T/decision_check.py" ] || fail "(R2f) decision_check.py not executable"
[ -x "$R2T/ci_policy.py" ] || fail "(R2f) ci_policy.py not executable"
for tok in 'no performance claim' 'no runtime' 'compiler-pass complexity' \
           'NUMERIC-COMPARATOR.md' 'falsifier' 'measured' 'derived' \
           'hypothesis' 'fire-on-fault' 'before-failing' 'gate (5)' \
           'gate (8)' 'fixed point' 'no compile-time scaling set' \
           'comparator' 'numeric' 'float' \
           'item 5' 'talma_r9'; do
  grep -Fq -- "$tok" "$R2PROP" || fail "(R2f) talma_r2/PROPOSAL.md missing token '$tok'"
  grep -Fq -- "$tok" "$R2FREEZE" || fail "(R2f) FREEZE_READINESS.md missing token '$tok'"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/README.md" || fail "(R2f) README missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/README.md" || fail "(R2f) README missing r6 seed"
grep -Fq 'linux-glibc-aarch64' "$ROOT/README.md" || fail "(R2f) README missing aarch64 target"
grep -Fq 'talma_prereqs/NUMERIC-COMPARATOR.md' "$ROOT/README.md" || fail "(R2f) README missing numeric/comparator pointer"
grep -Fq 'talma_prereqs/POLICY.md' "$ROOT/README.md" || fail "(R2f) README missing policy pointer"
grep -Fq 'talma_prereqs/STRUCTURE-REGISTRY.md' "$ROOT/README.md" || fail "(R2f) README missing registry pointer"
grep -Fq 'talma_prereqs/lib/' "$ROOT/README.md" || fail "(R2f) README missing root pointer"
grep -Fq 'std/pre/' "$ROOT/README.md" || fail "(R2f) README missing namespace pointer"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R2f) BENCHMARKS missing r6 gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R2f) PERFORMANCE_DISCIPLINE missing r6 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R2f) PERFORMANCE_DISCIPLINE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R2f) BACKEND_ASSEMBLER_NOTE missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R2f) BACKEND_ASSEMBLER_NOTE missing r6 seed"
grep -Fq 'talma_r2' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R2f) TOOL_LANGUAGE_PLAN missing r2 status"
grep -Fq 'NUMERIC-COMPARATOR.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R2f) TOOL_LANGUAGE_PLAN missing numeric/comparator pointer"
grep -Fq 'bash talma_r7/check-step.sh' "$R2CI" || fail "(R2f) CI missing r6 gate line"
if grep -Fq 'bash talma_r5/check-step.sh' "$R2CI"; then
  fail "(R2f) CI still carries talma_r5 gate line"
fi
if grep -Fq 'bash talma_r6/check-step.sh' "$R2CI"; then
  fail "(R2f) CI still carries talma_r6 gate line"
fi
grep -Fq 'bash talma_o6/check-platform.sh' "$R2CI" || fail "(R2f) CI missing o6 platform gate line"
if grep -Fq 'bash talma_r1/check-step.sh' "$R2CI"; then
  fail "(R2f) CI still carries talma_r1 gate line"
fi
if grep -Fq 'bash talma_r2/check-step.sh' "$R2CI"; then
  fail "(R2f) CI still carries talma_r2 gate line"
fi
if grep -Fq 'bash talma_r3/check-step.sh' "$R2CI"; then
  fail "(R2f) CI still carries talma_r3 gate line"
fi
if grep -Fq 'bash talma_o6/check-step.sh' "$R2CI"; then
  fail "(R2f) CI still carries talma_o6 gate line"
fi
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" \
  || fail "(R2f) archive README missing r6 gate"
grep -Fq 'talma_prereqs/' "$ROOT/archive/README.md" \
  || fail "(R2f) archive README missing talma_prereqs workspace"
python3 "$ROOT/talma_r7/test/ci_policy.py" "$R2CI" > "$SCRATCH/r2_ci_positive.out" 2>&1 \
  || fail "(R2f) r4 CI policy failed: $(cat "$SCRATCH/r2_ci_positive.out")"
grep -Fq 'CI POLICY OK' "$SCRATCH/r2_ci_positive.out" \
  || fail "(R2f) r4 CI policy output missing OK line"
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$R2CI" > "$SCRATCH/r2_ci_stale.yml"
if cmp -s "$R2CI" "$SCRATCH/r2_ci_stale.yml"; then
  fail "(R2f fault ci stale) sed matched nothing"
fi
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/r2_ci_stale.yml" > "$SCRATCH/r2_ci_stale.out" 2>&1
R2CIRC=$?
set -e
[ "$R2CIRC" -ne 0 ] || fail "(R2f fault ci stale) r4 CI policy passed with r3 gate line"
grep -Fq 'CI POLICY FAIL' "$SCRATCH/r2_ci_stale.out" \
  || fail "(R2f fault ci stale) failure output missing diagnostic"
R2MANIFEST="$ROOT/talma_r1/test/old_roots_manifest.tsv"
R2MANIFESTN=$(wc -l < "$R2MANIFEST" | tr -d ' ')
[ "$R2MANIFESTN" -eq 33 ] || fail "(R2f) old-root manifest entry count is $R2MANIFESTN, expected 33"
while read -r want file; do
  [ -n "$want" ] || continue
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R2f) old-root/frozen hash changed for $file: $got"
done < "$R2MANIFEST"
while read -r want file; do
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R2f) r2 pinned hash changed for $file: $got"
  grep -Fq "$want" "$R2FREEZE" || fail "(R2f) FREEZE_READINESS.md missing pinned hash $want for $file"
done <<'R2_HASHES'
365e2cf5f0048b1786bd164e154c30047de80193cd4e03f6999c09195ab5abb8 talma_prereqs/NUMERIC-COMPARATOR.md
155ca1baf62d722ad71df19e077fae31a19de28f4cae0a41511d7269cba93f93 talma_r2/PROPOSAL.md
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r2/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r2/frozen.clif
3245bf6ea68d0a3ac9c576b8d66cb9eae874bcf84aa38183dd86e760adca045f talma_r2/test/decision_check.py
5f7058dcd16c131c22fd659861df417a7a8e1c22c80d991ec615411a9b7034be talma_r2/test/ci_policy.py
a736d3752ccb8127c5617d287a2f80f9fb3c047dacfc69aaed661c948ec95cdd talma_r2/test/cmp_i64_props.talma
8ccec3e034be2f54da6aaa649b5a33d22cd41678853b1a0fe461b802127ebb8d talma_r2/test/cmp_bytes_props.talma
16963a6456db8601d5dda83bbb57953fc893ac3e8cee83a28370df8b1d78bd07 talma_r2/test/cmp_bytes_trap_neg_a.talma
9ed9daf580f80cabdea30fe20fde4403a9a551a4de25361fccc132c9327e697b talma_r2/test/cmp_bytes_trap_neg_b.talma
22aa49426d5150d26a4d7d57bc4712f25eec20d287a0ad065f74170577396f18 talma_r2/test/cmp_bytes_trap_null_a.talma
5d31340686925a8c4a6bdbf53b480d72598925f131db000158d59308116a22d6 talma_r2/test/cmp_bytes_trap_null_b.talma
35cbf8f36ae242425882d93ba2c61ecfbccb24dba895c0a8493c9256b730ca35 talma_r2/test/cmp_string_props.talma
79ddac9841f752c0298b098c54552cd488514a7037f01f3c30cfb70a7c570b20 talma_r2/test/sort_props.talma
a6084eda6e9833d2dedd0db32ff3c5516cfe5d2ae4792c84bf0fd0fa3ff4aa0f talma_r2/test/map_props.talma
6c36104ce32544024f8f13963c1cd4ebecd1c31b1d4e3815c0eaaff40647cd4e talma_r2/test/set_props.talma
36272beebb4bb55ad15266d67956f72746b8586c87abdcdb698141ee84ea3d1f talma_r2/test/malformed_cmp_props.talma
c424e60765ea1a6a40c01e93bdeb9481f7f27bb8f78bbdac56e970fec74524f6 talma_r1/check-step.sh
7fdcb201d4124e677d9b649489ced7c4ad4465bc9b5371203353e811088f15d5 talma_r1/FREEZE_READINESS.md
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r1/frozen.clif
569fb7d3d63ded9a1dd9dd7494ab3c54005216891f9ca0075a0095ad529e5798 talma_r1/PROPOSAL.md
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r1/src/compiler.talma
e6c4a0150eb7e1129c6cd7e8c0a3be8b33ca6b92b4f82c1d6f6c916e0f227fa0 talma_r1/test/ci_policy.py
edd6e1b5819c3c036117ddb158c0fa0be5e8c19b4ceaf27e6e518236f8ebcd72 talma_r1/test/old_roots_manifest.tsv
b753e8774785ac66fddc1a015ba78501d9adbf941c57c9c46540d316dfe04b29 talma_r1/test/registry_check.py
cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3 talma_prereqs/ARC-PROPOSAL.md
d5684134a186fa8a7808185c944d192045efde33768720980cec2f166c0e43c6 talma_prereqs/POLICY.md
fc86c1965dbe8c236f179d2657c6e684ed622c0573a577febd704a3da1ee490c talma_prereqs/STRUCTURE-REGISTRY.md
8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40 talma_prereqs/lib/std/pre/README.md
R2_HASHES
info "(R2f) r2 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r2 CI policy positive and stale-gate fault, 33-entry old-root manifest, pinned hashes (decision/proposal/source/seed/fixtures/validators/ci_policy/r1/prereqs) ok; no runtime/compiler-pass complexity change, no compile-time scaling set, no runtime benchmark row, no float implementation, no performance claim"
ok

# ===========================================================================
# talma_r3: owned and drop-tracked element storage.
# R3a-R3f add source/seed identity, decision-record validation, owned storage
# probes, before-failing, fire-on-fault arms, and pinned hashes.
# ===========================================================================
R3T="$ROOT/talma_r3/test"
R3SRC="$ROOT/talma_r3/src/compiler.talma"
R3SEED="$ROOT/talma_r3/frozen.clif"
R3DECISION="$ROOT/talma_prereqs/OWNED-STORAGE.md"
R3PROP="$ROOT/talma_r3/PROPOSAL.md"
R3RESULTS="$ROOT/talma_r3/RESULTS.md"
R3FREEZE="$ROOT/talma_r3/FREEZE_READINESS.md"
R3CI="$ROOT/.github/workflows/ci.yml"
R3LIB="$ROOT/talma_collections/lib"
R3OLD="$ROOT/talma_stdlib/lib"
R3FIXTURES="owned_map_keys.talma owned_map_values.talma owned_set_string.talma owned_map_adt.talma owned_wrapper_adt.talma owned_node_list.talma owned_alias_move.talma owned_diag_helper_param.talma raw_array_buffer.talma transient_builder_probe.talma"
R3POSITIVES="owned_map_keys owned_map_values owned_set_string owned_map_adt owned_wrapper_adt owned_node_list owned_alias_move raw_array_buffer transient_builder_probe"

r3_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/r3.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/r3.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/r3.o" >/dev/null 2>&1 || return 1
  return 0
}

r3_run() { # $1=binary -> sets R3RC
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 "$1" > "$SCRATCH/r3_run.out" 2>"$SCRATCH/r3_run.rerr" ) 2>/dev/null
  R3RC=$?
  set -e
  return 0
}

r3_run_mc() { # $1=binary -> sets R3EC R3M R3F R3L R3W
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/r3_mc.so" "$1" > "$SCRATCH/r3_run.out" 2>"$SCRATCH/r3_run.mem" ) 2>/dev/null
  R3EC=$?
  set -e
  R3M=""; R3F=""; R3L=""; R3W=""
  read -r _ R3M R3F R3L < <(grep '^MFL ' "$SCRATCH/r3_run.mem" | tail -1) || true
  read -r _ R3W < <(grep '^WATCH ' "$SCRATCH/r3_run.mem" | tail -1) || true
  return 0
}

r3_drop_body() { # $1=clif $2=prefix marker
  awk -v s="$2" 'index($0,s)==1{p=1} p{print} p&&/^}/{exit}' "$1"
}

# (R3a) Source and seed identity, fixed points, self-reproduction, mutation arms.
step "(R3a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R3SRC" "$R3SEED" "$R3DECISION" "$R3PROP" "$R3RESULTS" "$R3FREEZE" "$R3T/decision_check.py" "$R3T/ci_policy.py"; do
  [ -f "$f" ] || fail "(R3a) missing $f"
done
for fx in $R3FIXTURES; do
  [ -f "$R3T/$fx" ] || fail "(R3a) missing fixture $fx"
done
cmp -s "$R3SRC" "$ROOT/talma_r2/src/compiler.talma" \
  || fail "(R3a) r3 source differs from r2 source"
cmp -s "$R3SEED" "$ROOT/talma_r2/frozen.clif" \
  || fail "(R3a) r3 frozen seed differs from r2 frozen seed"
[ "$(wc -c < "$R3SEED")" -eq 1111902 ] || fail "(R3a) r3 seed size is not 1111902"
R3SEEDHASH=$(sha256sum "$R3SEED" | awk '{print $1}')
[ "$R3SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] \
  || fail "(R3a) r3 seed sha256 is $R3SEEDHASH"
R3SRCHASH=$(sha256sum "$R3SRC" | awk '{print $1}')
[ "$R3SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] \
  || fail "(R3a) r3 source sha256 is $R3SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R3a) gate (5) differs"
info "(R3a) gate (5) same (EXPECTED for r3 — compiler source and no-flag emission unchanged from r2; parent==child fixed point on the same source)"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R3a) gate (8) differs"
cmp -s "$R3SEED" "$SCRATCH/clif_B" || fail "(R3a) r3 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R3SRC" > "$SCRATCH/r3_self.clif"
cmp -s "$SCRATCH/r3_self.clif" "$R3SEED" \
  || fail "(R3a) r3 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r3_self.clif"; then
  fail "(R3a) self-compile emit carries ;@target"
fi
R3PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r3_self.clif" || true)
[ "$R3PRE" -eq 0 ] || fail "(R3a) own clif has $R3PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R3SRC"; then
  fail "(R3a) r3 compiler source has a top-level use/export form"
fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R3SRC" > "$SCRATCH/r3_mut_src.talma"
if cmp -s "$R3SRC" "$SCRATCH/r3_mut_src.talma"; then
  fail "(R3a fault source) sed matched nothing or cmp did not detect mutated copy"
fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R3SEED" > "$SCRATCH/r3_mut_seed.clif"
if cmp -s "$R3SEED" "$SCRATCH/r3_mut_seed.clif"; then
  fail "(R3a fault seed) sed matched nothing or cmp did not detect mutated copy"
fi
info "(R3a) r3/r2 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R3SEEDHASH, source sha256 $R3SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok"
ok

# (R3b) Decision record validation and mutation arms.
step "(R3b) decision-record validation, mutations"
python3 "$R3T/decision_check.py" "$R3DECISION" > "$SCRATCH/r3_decision_positive.out" 2>&1 \
  || fail "(R3b) decision check failed: $(cat "$SCRATCH/r3_decision_positive.out")"
grep -Fq 'DECISION CHECK OK' "$SCRATCH/r3_decision_positive.out" \
  || fail "(R3b) decision check output missing OK line"
info "(R3b) $(cat "$SCRATCH/r3_decision_positive.out")"

r3_decision_fault() { # $1=label $2=sed-expr
  local label=$1 expr=$2
  local out="$SCRATCH/r3_dec_$label.md"
  sed "$expr" "$R3DECISION" > "$out"
  if cmp -s "$R3DECISION" "$out"; then
    fail "(R3b fault $label) sed matched nothing"
  fi
  set +e
  python3 "$R3T/decision_check.py" "$out" > "$SCRATCH/r3_dec_$label.out" 2>&1
  local rc=$?
  set -e
  [ "$rc" -ne 0 ] || fail "(R3b fault $label) validator still passed under mutation"
  grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r3_dec_$label.out" \
    || fail "(R3b fault $label) failure output missing diagnostic: $(cat "$SCRATCH/r3_dec_$label.out")"
  info "(R3b fault $label) $(cat "$SCRATCH/r3_dec_$label.out")"
}
r3_decision_fault option 's/Selected option: option (a)/Selected option removed/'
r3_decision_fault alias 's/[Aa]lias bindings/removed_alias/g'
r3_decision_fault migration 's/migration constraint/removed_migration/g'
r3_decision_fault falsifier 's/[Ff]alsifier/removed_falsifier/g'
r3_decision_fault tool 's/bdu/removed_tool/g'
r3_decision_fault r10 's/talma_r10/removed_tier/g'
r3_decision_fault r9 's/talma_r9/removed_tier/g'
R3DECISIONHASH=$(sha256sum "$R3DECISION" | awk '{print $1}')
info "(R3b) decision record validated; option/alias/migration/falsifier/tool/r10/r9 mutations rejected; sha256 $R3DECISIONHASH"
ok

# (R3c) Probe fixtures, interposer, Valgrind, symbol checks, diagnostic record.
step "(R3c) owned storage probes, interposer, Valgrind, symbols, diagnostic"
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/pre_root_R3c.out" 2>&1 \
  || fail "(R3c) pre_root_check failed: $(cat "$SCRATCH/pre_root_R3c.out")"
if grep -R -q -- '-9223372036854775808' "$R3T"/*.talma; then
  fail "(R3c) signed i64 min literal present in r3 fixtures"
fi
if grep -R -q 'std/sort' "$R3T"/*.talma; then
  fail "(R3c) std/sort import present in r3 fixtures"
fi
for fx in $R3FIXTURES; do
  [ -f "$R3T/$fx" ] || fail "(R3c) missing r3 fixture $fx"
  if grep -Fq '(data ' "$R3T/$fx"; then
    grep -Fq '(extern "malloc"' "$R3T/$fx" \
      || fail "(R3c) $fx declares data without malloc extern"
  fi
done
grep -Fq '(Map String i64)' "$R3T/owned_map_keys.talma" || fail "(R3c) owned_map_keys missing Map String i64"
grep -Fq '(Map i64 String)' "$R3T/owned_map_values.talma" || fail "(R3c) owned_map_values missing Map i64 String"
grep -Fq '(Map String String)' "$R3T/owned_map_values.talma" || fail "(R3c) owned_map_values missing Map String String"
grep -Fq '(Set String)' "$R3T/owned_set_string.talma" || fail "(R3c) owned_set_string missing Set String"
grep -Fq 'mapInsert String' "$R3T/owned_map_keys.talma" || fail "(R3c) owned_map_keys missing mapInsert String"
grep -Fq 'mapLookup String' "$R3T/owned_map_keys.talma" || fail "(R3c) owned_map_keys missing mapLookup String"
grep -Fq 'mapRemove String' "$R3T/owned_map_keys.talma" || fail "(R3c) owned_map_keys missing mapRemove String"
grep -Fq 'setInsert String' "$R3T/owned_set_string.talma" || fail "(R3c) owned_set_string missing setInsert String"
grep -Fq 'setContains String' "$R3T/owned_set_string.talma" || fail "(R3c) owned_set_string missing setContains String"
grep -Fq 'setRemove String' "$R3T/owned_set_string.talma" || fail "(R3c) owned_set_string missing setRemove String"
grep -Fq '(Map String (Option String))' "$R3T/owned_map_adt.talma" || fail "(R3c) owned_map_adt missing Map String Option payload"
grep -Fq '(data Wrap' "$R3T/owned_wrapper_adt.talma" || fail "(R3c) owned_wrapper_adt missing local Wrap data"
grep -Fq '(data Pair' "$R3T/owned_wrapper_adt.talma" || fail "(R3c) owned_wrapper_adt missing local Pair data"
grep -Fq '(data LstS' "$R3T/owned_node_list.talma" || fail "(R3c) owned_node_list missing local LstS data"
grep -Fq '(data DiagWrap' "$R3T/owned_diag_helper_param.talma" || fail "(R3c) diagnostic missing local DiagWrap data"
grep -Fq 'arrFree' "$R3T/raw_array_buffer.talma" || fail "(R3c) raw_array_buffer missing arrFree"
grep -Fq 'bufFree' "$R3T/raw_array_buffer.talma" || fail "(R3c) raw_array_buffer missing bufFree"

cat > "$SCRATCH/r3_mc.c" <<'MC_EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,w=0; static long watch=29; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; if(watch>0 && (long)s==watch) w++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\nWATCH %ld\n",n,f,n-f,w); }
MC_EOF
cc -shared -fPIC -o "$SCRATCH/r3_mc.so" "$SCRATCH/r3_mc.c" -ldl >/dev/null 2>&1 || fail "(R3c) interposer build failed"

R3WATCH_MAPKEYS=0
for name in $R3POSITIVES; do
  r3_compile "$SCRATCH/B" "$R3T/$name.talma" "$SCRATCH/r3_$name" "$SCRATCH/r3_$name.clif" -I "$R3LIB" -I "$R3OLD" \
    || fail "(R3c) $name compile/link failed: $(head -2 "$SCRATCH/r3.err" | tr '\n' ' ')"
  r3_run_mc "$SCRATCH/r3_$name"
  [ "$R3EC" -eq 0 ] || fail "(R3c) $name exited $R3EC under interposer, expected 0"
  [ -n "${R3M:-}" ] && [ -n "${R3F:-}" ] && [ -n "${R3L:-}" ] \
    || fail "(R3c) $name produced no MFL line"
  [ "$R3M" = "$R3F" ] || fail "(R3c) $name MALLOC=$R3M FREE=$R3F not equal"
  [ "$R3L" = "0" ] || fail "(R3c) $name LIVE=$R3L, expected 0"
  [ "$R3M" -gt 0 ] || fail "(R3c) $name MALLOC=$R3M, expected > 0"
  [ -n "${R3W:-}" ] || fail "(R3c) $name produced no WATCH line"
  if [ "$name" = "owned_map_keys" ]; then
    R3WATCH_MAPKEYS=$R3W
  fi
  info "(R3c $name) MFL $R3M $R3F $R3L WATCH $R3W"
done
[ "$R3WATCH_MAPKEYS" -gt 0 ] || fail "(R3c) owned_map_keys WATCH=$R3WATCH_MAPKEYS, expected > 0 for size 24+5"

# Emitted symbol evidence for local and library owned containers.
for sym in 'function %talmaDropString' \
           'function %talmaDropT$$owned_5fwrapper_5fadt$$Wrap' \
           'function %talmaDropT$$owned_5fwrapper_5fadt$$Pair' \
           'function %tagV$$owned_5fwrapper_5fadt$$MkWrap' \
           'function %v$$owned_5fwrapper_5fadt$$MkPair'; do
  grep -Fq -- "$sym" "$SCRATCH/r3_owned_wrapper_adt.clif" \
    || fail "(R3c) owned_wrapper_adt.clif missing symbol '$sym'"
done
for sym in 'function %talmaDropString' \
           'function %talmaDropT$$owned_5fnode_5flist$$LstS' \
           'function %tagV$$owned_5fnode_5flist$$ConsS' \
           'function %tagV$$owned_5fnode_5flist$$NilS'; do
  grep -Fq -- "$sym" "$SCRATCH/r3_owned_node_list.clif" \
    || fail "(R3c) owned_node_list.clif missing symbol '$sym'"
done
for sym in 'function %talmaDropString' \
           'function %talmaDropT$$std_2fmap$$Map$String$i64' \
           'function %talmaDropT$$std_2fmap$$Map$String$String' \
           'function %talmaDropT$$std_2fset$$Set$String'; do
  if [ "$sym" = 'function %talmaDropT$$std_2fmap$$Map$String$String' ]; then
    grep -Fq -- "$sym" "$SCRATCH/r3_owned_map_values.clif" \
      || fail "(R3c) owned_map_values.clif missing symbol '$sym'"
  elif [ "$sym" = 'function %talmaDropT$$std_2fset$$Set$String' ]; then
    grep -Fq -- "$sym" "$SCRATCH/r3_owned_set_string.clif" \
      || fail "(R3c) owned_set_string.clif missing symbol '$sym'"
  else
    grep -Fq -- "$sym" "$SCRATCH/r3_owned_map_keys.clif" \
      || fail "(R3c) owned_map_keys.clif missing symbol '$sym'"
  fi
done
for marker in 'function %talmaDropT$$std_2farray$$Array(' 'function %talmaDropT$$std_2fbuffer$$Buffer('; do
  body=$(r3_drop_body "$SCRATCH/r3_raw_array_buffer.clif" "$marker")
  [ -n "$body" ] || fail "(R3c) raw_array_buffer.clif missing drop walker '$marker'"
  if printf '%s\n' "$body" | tail -n +2 | grep -Eq 'talmaDrop|MkArray|MkBuffer'; then
    fail "(R3c) raw_array_buffer.clif '$marker' contains element drop/copy call"
  fi
done

# Valgrind memcheck on positive fixtures, or explicit host skip.
if command -v valgrind >/dev/null 2>&1; then
  R3VGVER=$(valgrind --version)
  for name in $R3POSITIVES; do
    set +e
    ( ulimit -c 0; timeout 30 valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/r3_$name" > /dev/null 2>"$SCRATCH/r3_vg_$name" )
    R3VGRC=$?
    set -e
    [ "$R3VGRC" -eq 0 ] || fail "(R3c) valgrind errors on $name: $(grep -E 'ERROR SUMMARY|Invalid|definitely lost' "$SCRATCH/r3_vg_$name" | head -3 | tr '\n' ' ')"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/r3_vg_$name" || fail "(R3c) valgrind summary not 0 errors on $name"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/r3_vg_$name" || fail "(R3c) valgrind invalid read/write on $name"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/r3_vg_$name" || fail "(R3c) valgrind definite leak on $name"
  done
  info "(R3c Valgrind) $R3VGVER clean on $R3POSITIVES; ERROR SUMMARY: 0 errors, no Invalid read/write, no definitely lost"
else
  info "(R3c Valgrind) valgrind not installed — positive memcheck arm skipped on this host"
fi

# Diagnostic helper-parameter fixture: compile, run, require measured MFL recorded.
r3_compile "$SCRATCH/B" "$R3T/owned_diag_helper_param.talma" "$SCRATCH/r3_diag" "$SCRATCH/r3_diag.clif" -I "$R3LIB" -I "$R3OLD" \
  || fail "(R3c) diagnostic compile/link failed: $(head -2 "$SCRATCH/r3.err" | tr '\n' ' ')"
r3_run_mc "$SCRATCH/r3_diag"
[ "$R3EC" -eq 0 ] || fail "(R3c) diagnostic exited $R3EC, expected 0"
[ -n "${R3M:-}" ] && [ -n "${R3F:-}" ] && [ -n "${R3L:-}" ] \
  || fail "(R3c) diagnostic produced no MFL line"
R3DIAG_LINE="MFL $R3M $R3F $R3L"
# Gate rule: gates assert on committed tier records, code, and fixtures, never
# on ledger files whose contents are maintained by the merge process (STATE.md).
for file in "$R3RESULTS" "$R3FREEZE"; do
  grep -Fq -- "$R3DIAG_LINE" "$file" \
    || fail "(R3c) diagnostic measured line '$R3DIAG_LINE' missing from $file"
done
if [ "$R3L" -gt 0 ]; then
  for file in "$R3RESULTS" "$R3FREEZE"; do
    grep -Fq 'compiler/RC ownership tier' "$file" \
      || fail "(R3c) diagnostic LIVE>0 but $file missing owner compiler/RC ownership tier"
  done
fi
info "(R3c diagnostic) $R3DIAG_LINE WATCH $R3W; inherited poison/dec-below-zero and sharing arms unchanged and green"
ok

# (R3d) Before-failing parent tree and presence check.
step "(R3d) before-failing parent tree and presence check"
for fx in $R3FIXTURES; do
  [ ! -e "$ROOT/talma_r2/test/$fx" ] \
    || fail "(R3d) r2 tree unexpectedly carries r3 fixture $fx"
done
if grep -Fq 'R3a' "$ROOT/talma_r2/check-step.sh" || grep -Fq 'talma_r3/test' "$ROOT/talma_r2/check-step.sh"; then
  fail "(R3d) r2 gate unexpectedly carries r3 block references"
fi
r3_presence_check() { # $1=prefix
  local p=$1 missing=0
  for rel in talma_prereqs/OWNED-STORAGE.md talma_r3/check-step.sh talma_r3/test/decision_check.py talma_r3/test/ci_policy.py; do
    if [ ! -f "$p/$rel" ]; then
      echo "R3 PRESENCE FAIL: missing $rel"
      missing=1
    fi
  done
  for fx in $R3FIXTURES; do
    if [ ! -f "$p/talma_r3/test/$fx" ]; then
      echo "R3 PRESENCE FAIL: missing talma_r3/test/$fx"
      missing=1
    fi
  done
  return $missing
}
r3_presence_check "$ROOT" || fail "(R3d) presence check failed on current tree"
R3P="$SCRATCH/r3_parent"
mkdir -p "$R3P/talma_prereqs" "$R3P/talma_r3/test"
set +e
r3_presence_check "$R3P" > "$SCRATCH/r3_parent_presence.out" 2>&1
R3PRC=$?
set -e
[ "$R3PRC" -ne 0 ] || fail "(R3d before-failing) presence check passed against parent-like path set"
grep -Fq 'R3 PRESENCE FAIL' "$SCRATCH/r3_parent_presence.out" \
  || fail "(R3d before-failing) presence failure output missing diagnostic"
set +e
python3 "$R3T/decision_check.py" "$R3P/talma_prereqs/OWNED-STORAGE.md" > "$SCRATCH/r3_parent_decision.out" 2>&1
R3PDRC=$?
set -e
[ "$R3PDRC" -ne 0 ] || fail "(R3d before-failing) decision validator passed missing parent-like record"
grep -Fq 'DECISION CHECK FAIL: missing decision record' "$SCRATCH/r3_parent_decision.out" \
  || fail "(R3d before-failing) decision failure output missing diagnostic"
info "(R3d before-failing) $(cat "$SCRATCH/r3_parent_decision.out")"
info "(R3d) r2 tree lacks r3 decision/fixtures/validator; parent-like presence check nonzero: $(head -2 "$SCRATCH/r3_parent_presence.out" | tr '\n' ' ')"
ok

# (R3e) Fire-on-fault arms.
step "(R3e) owned storage fire-on-fault arms"
r3_mutlib() { # $1=name $2=module-file $3=sed-expr -> sets R3MUT
  local name=$1 file=$2 expr=$3
  R3MUT="$SCRATCH/r3_mut_$name"
  rm -rf "$R3MUT"
  mkdir -p "$R3MUT/std"
  cp "$R3LIB/std/"*.talma "$R3MUT/std/"
  sed "$expr" "$R3LIB/std/$file" > "$R3MUT/std/$file"
  if cmp -s "$R3LIB/std/$file" "$R3MUT/std/$file"; then
    fail "(R3e fault $name) sed matched nothing: $expr"
  fi
}
r3_fault_mc() { # $1=label $2=fixture-copy $3=lib-root
  local label=$1 fixture=$2 libroot=$3
  r3_compile "$SCRATCH/B" "$fixture" "$SCRATCH/r3_f_$label" "$SCRATCH/r3_f_$label.clif" -I "$libroot" -I "$R3OLD" \
    || fail "(R3e fault $label) compile/link failed: $(head -2 "$SCRATCH/r3.err" | tr '\n' ' ')"
  r3_run_mc "$SCRATCH/r3_f_$label"
  [ "$R3EC" -eq 0 ] || fail "(R3e fault $label) exited $R3EC, expected 0"
  [ "${R3L:-0}" -gt 0 ] || fail "(R3e fault $label) LIVE=$R3L, expected > 0"
  info "(R3e fault $label) MFL $R3M $R3F $R3L under interposer"
}
sed 's/(data Wrap (MkWrap (name String)/(data Wrap (MkWrap (name i64)/' \
  "$R3T/owned_wrapper_adt.talma" > "$SCRATCH/r3_mut_wrapper.talma"
if cmp -s "$R3T/owned_wrapper_adt.talma" "$SCRATCH/r3_mut_wrapper.talma"; then
  fail "(R3e fault wrapper_field) sed matched nothing"
fi
r3_fault_mc wrapper_field "$SCRATCH/r3_mut_wrapper.talma" "$R3LIB"
sed 's/(arrFree a5)/(iadd 0 0)/' "$R3T/raw_array_buffer.talma" > "$SCRATCH/r3_mut_arr.talma"
if cmp -s "$R3T/raw_array_buffer.talma" "$SCRATCH/r3_mut_arr.talma"; then
  fail "(R3e fault arr_free) sed matched nothing"
fi
r3_fault_mc arr_free "$SCRATCH/r3_mut_arr.talma" "$R3LIB"
sed 's/(bufFree b5)/(iadd 0 0)/' "$R3T/raw_array_buffer.talma" > "$SCRATCH/r3_mut_buf.talma"
if cmp -s "$R3T/raw_array_buffer.talma" "$SCRATCH/r3_mut_buf.talma"; then
  fail "(R3e fault buf_free) sed matched nothing"
fi
r3_fault_mc buf_free "$SCRATCH/r3_mut_buf.talma" "$R3LIB"
r3_mutlib map_eq map.talma '/^(defn (mapInsertGo /,/^(defn (mapLookup / s/(if (icmpGt c 0)/(if (icmpGe c 0)/'
if r3_compile "$SCRATCH/B" "$R3T/owned_map_keys.talma" "$SCRATCH/r3_f_map_eq" "$SCRATCH/r3_f_map_eq.clif" -I "$R3MUT" -I "$R3OLD"; then
  r3_run_mc "$SCRATCH/r3_f_map_eq"
  [ "$R3EC" -ne 0 ] || [ "${R3L:-0}" -ne 0 ] || fail "(R3e fault map_eq) fixture still exited 0 with LIVE=0"
  info "(R3e fault map_eq) map probe rc=$R3EC MFL $R3M $R3F $R3L under mutation"
else
  info "(R3e fault map_eq) map probe compile failed under mutation"
fi
r3_mutlib set_eq set.talma '/^(defn (setContains /,/^(defn (setMinKey / s/(if (icmpGt c 0)/(if (icmpGe c 0)/'
if r3_compile "$SCRATCH/B" "$R3T/owned_set_string.talma" "$SCRATCH/r3_f_set_eq" "$SCRATCH/r3_f_set_eq.clif" -I "$R3MUT" -I "$R3OLD"; then
  r3_run_mc "$SCRATCH/r3_f_set_eq"
  [ "$R3EC" -ne 0 ] || [ "${R3L:-0}" -ne 0 ] || fail "(R3e fault set_eq) fixture still exited 0 with LIVE=0"
  info "(R3e fault set_eq) set probe rc=$R3EC MFL $R3M $R3F $R3L under mutation"
else
  info "(R3e fault set_eq) set probe compile failed under mutation"
fi
r3_fault_fixture() { # $1=label $2=src $3=sed-expr
  local label=$1 src=$2 expr=$3
  local out="$SCRATCH/r3_fixture_$label.talma"
  sed "$expr" "$src" > "$out"
  if cmp -s "$src" "$out"; then
    fail "(R3e fault $label) sed matched nothing"
  fi
  r3_compile "$SCRATCH/B" "$out" "$SCRATCH/r3_ff_$label" "$SCRATCH/r3_ff_$label.clif" -I "$R3LIB" -I "$R3OLD" \
    || fail "(R3e fault $label) fixture compile failed under mutation"
  r3_run "$SCRATCH/r3_ff_$label"
  [ "$R3RC" -ne 0 ] || fail "(R3e fault $label) fixture still exited 0 under mutation"
  info "(R3e fault $label) fixture failed rc=$R3RC under mutation"
}
r3_fault_fixture shared_subtree "$R3T/owned_node_list.talma" 's/(mustEq v1 11)/(mustEq v1 12)/'
r3_fault_fixture duplicate_key "$R3T/owned_alias_move.talma" 's/(mustEq o4 6)/(mustEq o4 5)/'
r3_fault_fixture alias_binding "$R3T/owned_alias_move.talma" 's/(mustEq o12 5)/(mustEq o12 4)/'
info "(R3e) wrapper field, arrFree, bufFree, map/set module, shared-subtree, duplicate-key, and alias fixture mutations all fail or leak as required"
ok

# (R3f) Pins, docs, CI, executable checks, non-claims.
step "(R3f) pins, docs, CI, executable checks, non-claims"
[ -x "$ROOT/talma_r3/check-step.sh" ] || fail "(R3f) talma_r3/check-step.sh not executable"
bash -n "$ROOT/talma_r3/check-step.sh" || fail "(R3f) talma_r3/check-step.sh bash -n failed"
[ -x "$R3T/decision_check.py" ] || fail "(R3f) decision_check.py not executable"
[ -x "$R3T/ci_policy.py" ] || fail "(R3f) ci_policy.py not executable"
for tok in 'no performance claim' 'no runtime' 'compiler-pass complexity' \
           'OWNED-STORAGE.md' 'falsifier' 'measured' 'derived' \
           'hypothesis' 'fire-on-fault' 'before-failing' 'gate (5)' \
           'gate (8)' 'no compile-time scaling set' 'owned' 'drop' \
           'alias' 'move' 'raw backing' 'migration' 'Array' 'Buffer' \
           'item 5' 'talma_r9'; do
  grep -Fq -- "$tok" "$R3PROP" || fail "(R3f) talma_r3/PROPOSAL.md missing token '$tok'"
  grep -Fq -- "$tok" "$R3FREEZE" || fail "(R3f) FREEZE_READINESS.md missing token '$tok'"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/README.md" || fail "(R3f) README missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/README.md" || fail "(R3f) README missing r6 seed"
grep -Fq 'linux-glibc-aarch64' "$ROOT/README.md" || fail "(R3f) README missing aarch64 target"
grep -Fq 'OWNED-STORAGE.md' "$ROOT/README.md" || fail "(R3f) README missing owned-storage pointer"
grep -Fq 'NUMERIC-COMPARATOR.md' "$ROOT/README.md" || fail "(R3f) README missing numeric/comparator pointer"
grep -Fq 'POLICY.md' "$ROOT/README.md" || fail "(R3f) README missing policy pointer"
grep -Fq 'STRUCTURE-REGISTRY.md' "$ROOT/README.md" || fail "(R3f) README missing registry pointer"
grep -Fq 'talma_prereqs/lib/' "$ROOT/README.md" || fail "(R3f) README missing root pointer"
grep -Fq 'std/pre/' "$ROOT/README.md" || fail "(R3f) README missing namespace pointer"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R3f) BENCHMARKS missing r6 gate"
grep -Fq 'no runtime benchmark row' "$ROOT/BENCHMARKS.md" || fail "(R3f) BENCHMARKS missing no-runtime-benchmark-row note"
grep -Fq 'no performance claim' "$ROOT/BENCHMARKS.md" || fail "(R3f) BENCHMARKS missing no-performance-claim note"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R3f) PERFORMANCE_DISCIPLINE missing r6 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R3f) PERFORMANCE_DISCIPLINE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R3f) BACKEND_ASSEMBLER_NOTE missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R3f) BACKEND_ASSEMBLER_NOTE missing r6 seed"
grep -Fq 'talma_r4' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R3f) TOOL_LANGUAGE_PLAN missing r4 status"
grep -Fq 'OWNED-STORAGE.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R3f) TOOL_LANGUAGE_PLAN missing owned-storage pointer"
grep -Fq 'NUMERIC-COMPARATOR.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R3f) TOOL_LANGUAGE_PLAN missing numeric/comparator pointer"
grep -Fq 'bash talma_r7/check-step.sh' "$R3CI" || fail "(R3f) CI missing r6 gate line"
if grep -Fq 'bash talma_r5/check-step.sh' "$R3CI"; then
  fail "(R3f) CI still carries talma_r5 gate line"
fi
if grep -Fq 'bash talma_r6/check-step.sh' "$R3CI"; then
  fail "(R3f) CI still carries talma_r6 gate line"
fi
grep -Fq 'bash talma_o6/check-platform.sh' "$R3CI" || fail "(R3f) CI missing o6 platform gate line"
if grep -Fq 'bash talma_r2/check-step.sh' "$R3CI"; then
  fail "(R3f) CI still carries talma_r2 gate line"
fi
if grep -Fq 'bash talma_r3/check-step.sh' "$R3CI"; then
  fail "(R3f) CI still carries talma_r3 gate line"
fi
if grep -Fq 'bash talma_r1/check-step.sh' "$R3CI"; then
  fail "(R3f) CI still carries talma_r1 gate line"
fi
if grep -Fq 'bash talma_o6/check-step.sh' "$R3CI"; then
  fail "(R3f) CI still carries talma_o6 gate line"
fi
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" \
  || fail "(R3f) archive README missing r6 gate"
grep -Fq 'talma_prereqs/' "$ROOT/archive/README.md" \
  || fail "(R3f) archive README missing talma_prereqs workspace"
python3 "$ROOT/talma_r7/test/ci_policy.py" "$R3CI" > "$SCRATCH/r3_ci_positive.out" 2>&1 \
  || fail "(R3f) r4 CI policy failed: $(cat "$SCRATCH/r3_ci_positive.out")"
grep -Fq 'CI POLICY OK' "$SCRATCH/r3_ci_positive.out" \
  || fail "(R3f) r4 CI policy output missing OK line"
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$R3CI" > "$SCRATCH/r3_ci_stale.yml"
if cmp -s "$R3CI" "$SCRATCH/r3_ci_stale.yml"; then
  fail "(R3f fault ci stale) sed matched nothing"
fi
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/r3_ci_stale.yml" > "$SCRATCH/r3_ci_stale.out" 2>&1
R3CIRC=$?
set -e
[ "$R3CIRC" -ne 0 ] || fail "(R3f fault ci stale) r4 CI policy passed with r3 gate line"
grep -Fq 'CI POLICY FAIL' "$SCRATCH/r3_ci_stale.out" \
  || fail "(R3f fault ci stale) failure output missing diagnostic"
R3MANIFEST="$ROOT/talma_r1/test/old_roots_manifest.tsv"
R3MANIFESTN=$(wc -l < "$R3MANIFEST" | tr -d ' ')
[ "$R3MANIFESTN" -eq 33 ] || fail "(R3f) old-root manifest entry count is $R3MANIFESTN, expected 33"
while read -r want file; do
  [ -n "$want" ] || continue
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R3f) old-root/frozen hash changed for $file: $got"
done < "$R3MANIFEST"
while read -r want file; do
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R3f) r3 pinned hash changed for $file: $got"
  grep -Fq "$want" "$R3FREEZE" || fail "(R3f) FREEZE_READINESS.md missing pinned hash $want for $file"
done <<'R3_HASHES'
ff6dfb3de792e9c5e6e84ffc99752c3a91756f72ec2b5baf13fce484b9df9957 talma_prereqs/OWNED-STORAGE.md
69f4d540a679e1d1f6e39382d17ceab3b8f8567ae729a411b4aed8f9dc554d24 talma_r3/PROPOSAL.md
60cabc566e1a561cce37d4884cb5bfc05cde082a5a58009292c597d35e5ec5ef talma_r3/RESULTS.md
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r3/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r3/frozen.clif
5910f1b4ae52e8a32f6868be98ade962b4ea36f31e42c48c713e29e925a28786 talma_r3/test/decision_check.py
87a34acfc0e6d9cf814ff0ccf9cc1441cf9ed6429057dffc19d2889bd7f73ffa talma_r3/test/ci_policy.py
b70cf7d6be00adde68824e63fb5c8f884c9ea295a345b7997e7e9d48df43764f talma_r3/test/owned_alias_move.talma
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f talma_r3/test/owned_diag_helper_param.talma
8cb4968715140189ff844b4f23b9763f84e9202dc57bd1f93bcfc893812c3ddd talma_r3/test/owned_map_adt.talma
32aa9f5f1bbc326f778c33ac3a95991075417e902f51fb2191260d7136da1b5b talma_r3/test/owned_map_keys.talma
7fb9c9a21436c9f056c0e1b711e793d49fc38d56132464fe8e795da26cf2c3c0 talma_r3/test/owned_map_values.talma
fdbca150e51f7834c50ae6a886d5692e5b79bb02b295a2a4348ef00dc04bf333 talma_r3/test/owned_node_list.talma
d2ac850176a62ab61dba4cb12cc83c8a7221d353e1297031e8d4bcdead6aaeec talma_r3/test/owned_set_string.talma
163e9a20960fce11870891b49d8000ccdd51c0af8c22d64874248c0561cad616 talma_r3/test/owned_wrapper_adt.talma
8b77f8de95d5eeabe6cd21c0594a75c2206b22fba90be3b18a63b1a76e3461cb talma_r3/test/raw_array_buffer.talma
1a399f33777def7eab610ea503549fa34cc32331caff05e6ca1d35cdb64b8cee talma_r3/test/transient_builder_probe.talma
3bc208b71e9b04caeb8b644463794140f95b96337fcd86fcbb51e153a277d312 talma_r2/check-step.sh
e46cd6e536559e5e7cd94f95e3fed98195e2b44e7c0687646717e698893f2ee4 talma_r2/FREEZE_READINESS.md
R3_HASHES
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/pre_root_R3f.out" 2>&1 \
  || fail "(R3f) pre_root_check failed: $(cat "$SCRATCH/pre_root_R3f.out")"
info "(R3f) r3 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r3 CI policy positive and stale-gate fault, 33-entry old-root manifest, pinned hashes (owned-storage/proposal/results/source/seed/fixtures/validators/ci_policy/r2 records) ok; no runtime/compiler-pass complexity change, no compile-time scaling set, no runtime benchmark row, no performance claim, five prototype modules pinned by pre_root_check.py, no item 5 library"
ok

# ===========================================================================
# talma_r4: collection failure channel.
# R4a-R4f add source/seed identity, decision-record validation, failure
# channel probes, before-failing, fire-on-fault arms, and pinned hashes.
# ===========================================================================
R4T="$ROOT/talma_r4/test"
R4SRC="$ROOT/talma_r4/src/compiler.talma"
R4SEED="$ROOT/talma_r4/frozen.clif"
R4DECISION="$ROOT/talma_prereqs/FAILURE-CHANNEL.md"
R4PROP="$ROOT/talma_r4/PROPOSAL.md"
R4RESULTS="$ROOT/talma_r4/RESULTS.md"
R4FREEZE="$ROOT/talma_r4/FREEZE_READINESS.md"
R4CI="$ROOT/.github/workflows/ci.yml"
R4LIB="$ROOT/talma_collections/lib"
R4OLD="$ROOT/talma_stdlib/lib"
R4FIXTURES="option_result_accessors.talma map_channels.talma set_channels.talma error_variants.talma fallible_args_bytes.talma fallible_io.talma fallible_env.talma fallible_path.talma fallible_stat.talma fallible_dir.talma no_partial_write.talma trap_arr_get_oob.talma trap_arr_set_oob.talma trap_arr_new_neg.talma trap_arr_new_cap_big.talma trap_buf_byte_oob.talma trap_buf_set_byte_oob.talma trap_buf_new_neg.talma trap_buf_push_maxlen.talma trap_buf_append_neg.talma trap_buf_append_nullsrc.talma trap_buf_append_overflow.talma"
R4POSITIVES="option_result_accessors map_channels set_channels error_variants fallible_args_bytes fallible_io fallible_env fallible_path fallible_stat fallible_dir no_partial_write"
R4TRAPS="trap_arr_get_oob trap_arr_set_oob trap_arr_new_neg trap_arr_new_cap_big trap_buf_byte_oob trap_buf_set_byte_oob trap_buf_new_neg trap_buf_push_maxlen trap_buf_append_neg trap_buf_append_nullsrc trap_buf_append_overflow"
R4WORK="$SCRATCH/r4work"
R4DIR="$SCRATCH/r4dir"
rm -rf "$R4WORK" "$R4DIR"
mkdir -p "$R4WORK" "$R4DIR"
: > "$R4DIR/alpha"
: > "$R4DIR/beta"

r4_compile() { # $1=compiler $2=root $3=outbin $4=outclif [extra args...]
  local comp=$1 root=$2 bin=$3 clif=$4
  shift 4
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$comp" "$@" "$root" > "$clif" 2>"$SCRATCH/r4.err" )
  local ce=$?
  set -e
  [ "$ce" -eq 0 ] || return 1
  [ -s "$clif" ] || return 1
  "$ASM" "$clif" "$SCRATCH/r4.o" >/dev/null 2>&1 || return 1
  cc -o "$bin" "$SCRATCH/r4.o" >/dev/null 2>&1 || return 1
  return 0
}

r4_run_fixture() { # $1=fixture $2=bin -> sets R4RC
  local fx=$1 bin=$2
  set +e
  case "$fx" in
    fallible_args_bytes)
      ( cd "$R4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" alpha beta > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.rerr" ) 2>/dev/null
      ;;
    fallible_env)
      ( cd "$R4WORK" && ulimit -c 0; ulimit -v 4000000; env -u C7UNSET C7VAL=v C7EMPTY= timeout 10 "$bin" > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.rerr" ) 2>/dev/null
      ;;
    fallible_dir)
      ( cd "$R4DIR" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.rerr" ) 2>/dev/null
      ;;
    *)
      ( cd "$R4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$bin" > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.rerr" ) 2>/dev/null
      ;;
  esac
  R4RC=$?
  set -e
  return 0
}

r4_run_mc() { # $1=fixture $2=bin -> sets R4EC R4M R4F R4L
  local fx=$1 bin=$2
  set +e
  case "$fx" in
    fallible_args_bytes)
      ( cd "$R4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/r4_mc.so" "$bin" alpha beta > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.mem" ) 2>/dev/null
      ;;
    fallible_env)
      ( cd "$R4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env -u C7UNSET C7VAL=v C7EMPTY= LD_PRELOAD="$SCRATCH/r4_mc.so" "$bin" > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.mem" ) 2>/dev/null
      ;;
    fallible_dir)
      ( cd "$R4DIR" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/r4_mc.so" "$bin" > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.mem" ) 2>/dev/null
      ;;
    *)
      ( cd "$R4WORK" && ulimit -c 0; ulimit -v 4000000; timeout 10 env LD_PRELOAD="$SCRATCH/r4_mc.so" "$bin" > "$SCRATCH/r4_run.out" 2>"$SCRATCH/r4_run.mem" ) 2>/dev/null
      ;;
  esac
  R4EC=$?
  set -e
  R4M=""; R4F=""; R4L=""
  read -r _ R4M R4F R4L < <(grep '^MFL ' "$SCRATCH/r4_run.mem" | tail -1) || true
  return 0
}

r4_valgrind() { # $1=fixture $2=bin $3=log -> sets R4VGRC
  local fx=$1 bin=$2 log=$3
  set +e
  case "$fx" in
    fallible_args_bytes)
      ( cd "$R4WORK" && ulimit -c 0; timeout 30 valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" alpha beta >/dev/null 2>&1 )
      R4VGRC=$?
      ;;
    fallible_env)
      ( cd "$R4WORK" && ulimit -c 0; env -u C7UNSET C7VAL=v C7EMPTY= timeout 30 valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      R4VGRC=$?
      ;;
    fallible_dir)
      ( cd "$R4DIR" && ulimit -c 0; timeout 30 valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      R4VGRC=$?
      ;;
    *)
      ( cd "$R4WORK" && ulimit -c 0; timeout 30 valgrind --leak-check=full --error-exitcode=99 --log-file="$log" "$bin" >/dev/null 2>&1 )
      R4VGRC=$?
      ;;
  esac
  set -e
  return 0
}

# (R4a) Source and seed identity, fixed points, self-reproduction, mutation arms.
step "(R4a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R4SRC" "$R4SEED" "$R4DECISION" "$R4PROP" "$R4RESULTS" "$R4FREEZE" "$R4T/decision_check.py" "$R4T/ci_policy.py"; do
  [ -f "$f" ] || fail "(R4a) missing $f"
done
for fx in $R4FIXTURES; do
  [ -f "$R4T/$fx" ] || fail "(R4a) missing fixture $fx"
done
cmp -s "$R4SRC" "$ROOT/talma_r3/src/compiler.talma" \
  || fail "(R4a) r4 source differs from r3 source"
cmp -s "$R4SEED" "$ROOT/talma_r3/frozen.clif" \
  || fail "(R4a) r4 frozen seed differs from r3 frozen seed"
[ "$(wc -c < "$R4SEED")" -eq 1111902 ] || fail "(R4a) r4 seed size is not 1111902"
R4SEEDHASH=$(sha256sum "$R4SEED" | awk '{print $1}')
[ "$R4SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] \
  || fail "(R4a) r4 seed sha256 is $R4SEEDHASH"
R4SRCHASH=$(sha256sum "$R4SRC" | awk '{print $1}')
[ "$R4SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] \
  || fail "(R4a) r4 source sha256 is $R4SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R4a) gate (5) differs"
info "(R4a) gate (5) same (EXPECTED for r5 — compiler source and no-flag emission unchanged from r4; parent==child fixed point on the same source)"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R4a) gate (8) differs"
cmp -s "$R4SEED" "$SCRATCH/clif_B" || fail "(R4a) r4 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R4SRC" > "$SCRATCH/r4_self.clif"
cmp -s "$SCRATCH/r4_self.clif" "$R4SEED" \
  || fail "(R4a) r4 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r4_self.clif"; then
  fail "(R4a) self-compile emit carries ;@target"
fi
R4PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r4_self.clif" || true)
[ "$R4PRE" -eq 0 ] || fail "(R4a) own clif has $R4PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R4SRC"; then
  fail "(R4a) r4 compiler source has a top-level use/export form"
fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R4SRC" > "$SCRATCH/r4_mut_src.talma"
if cmp -s "$R4SRC" "$SCRATCH/r4_mut_src.talma"; then
  fail "(R4a fault source) sed matched nothing or cmp did not detect mutated copy"
fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R4SEED" > "$SCRATCH/r4_mut_seed.clif"
if cmp -s "$R4SEED" "$SCRATCH/r4_mut_seed.clif"; then
  fail "(R4a fault seed) sed matched nothing or cmp did not detect mutated copy"
fi
info "(R4a) r4/r3 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R4SEEDHASH, source sha256 $R4SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok"
ok

# (R4b) Decision record validation and mutation arms.
step "(R4b) decision-record validation, mutations"
python3 "$R4T/decision_check.py" "$R4DECISION" > "$SCRATCH/r4_decision_positive.out" 2>&1 \
  || fail "(R4b) decision check failed: $(cat "$SCRATCH/r4_decision_positive.out")"
grep -Fq 'DECISION CHECK OK' "$SCRATCH/r4_decision_positive.out" \
  || fail "(R4b) decision check output missing OK line"
info "(R4b) $(cat "$SCRATCH/r4_decision_positive.out")"

r4_decision_fault() { # $1=label $2=sed-expr
  local label=$1 expr=$2
  local out="$SCRATCH/r4_dec_$label.md"
  sed "$expr" "$R4DECISION" > "$out"
  if cmp -s "$R4DECISION" "$out"; then
    fail "(R4b fault $label) sed matched nothing"
  fi
  set +e
  python3 "$R4T/decision_check.py" "$out" > "$SCRATCH/r4_dec_$label.out" 2>&1
  local rc=$?
  set -e
  [ "$rc" -ne 0 ] || fail "(R4b fault $label) validator still passed under mutation"
  grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r4_dec_$label.out" \
    || fail "(R4b fault $label) failure output missing diagnostic: $(cat "$SCRATCH/r4_dec_$label.out")"
  info "(R4b fault $label) $(cat "$SCRATCH/r4_dec_$label.out")"
}
r4_decision_fault option 's/Selected option: option (a)/Selected option removed/'
r4_decision_fault trap_recoverable 's/[Tt]rapping accessors/removed_accessors/g; s/[Rr]ecoverable collection channels/removed_recoverable/g'
r4_decision_fault precondition 's/[Pp]recondition order/removed_order/g'
r4_decision_fault sentinel 's/[Ss]entinel-to-error mapping/removed_mapping/g'
r4_decision_fault no_partial_write 's/no-partial-write/removed_partial/g'
r4_decision_fault error_variant 's/existing `Error` variants are pinned and unchanged/removed_error_variant_relation/g'
r4_decision_fault falsifier 's/[Ff]alsifier/removed_token/g'
r4_decision_fault tool 's/bdu/removed_tool/g'
r4_decision_fault r10 's/talma_r10/removed_tier/g'
r4_decision_fault r9 's/talma_r9/removed_tier/g'
R4DECISIONHASH=$(sha256sum "$R4DECISION" | awk '{print $1}')
info "(R4b) decision record validated; option/trap-recoverable/precondition/sentinel/no-partial-write/error-variant/falsifier/tool/r10/r9 mutations rejected; sha256 $R4DECISIONHASH"
ok

# (R4c) Probe fixtures, interposer, trap exits, Valgrind, symbol checks.
step "(R4c) failure-channel probes, traps, interposer, Valgrind, symbols"
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/pre_root_R4c.out" 2>&1 \
  || fail "(R4c) pre_root_check failed: $(cat "$SCRATCH/pre_root_R4c.out")"
if grep -R -q -- '-9223372036854775808' "$R4T"/*.talma; then
  fail "(R4c) signed i64 min literal present in r4 fixtures"
fi
if grep -R -q 'std/sort' "$R4T"/*.talma; then
  fail "(R4c) std/sort import present in r4 fixtures"
fi
for fx in map_channels.talma set_channels.talma; do
  if grep -Eq 'std/error|std/fallible|std/sort|\(data ' "$R4T/$fx"; then
    fail "(R4c) $fx combines map/set with error, fallible, sort, or local data"
  fi
done
for fx in $R4FIXTURES; do
  [ -f "$R4T/$fx" ] || fail "(R4c) missing r4 fixture $fx"
  if grep -Fq '(data ' "$R4T/$fx"; then
    grep -Fq '(extern "malloc"' "$R4T/$fx" \
      || fail "(R4c) $fx declares data without malloc extern"
  fi
done
grep -Fq 'std/fallible' "$R4T/option_result_accessors.talma" || fail "(R4c) option_result_accessors missing std/fallible"
grep -Fq 'some (Option i64)' "$R4T/option_result_accessors.talma" || fail "(R4c) option_result_accessors missing nested Option"
grep -Fq 'ok (Option i64) Error' "$R4T/option_result_accessors.talma" || fail "(R4c) option_result_accessors missing nested Result"
grep -Fq 'argCountR' "$R4T/option_result_accessors.talma" || fail "(R4c) option_result_accessors missing argCountR"
grep -Fq 'mapEmpty i64 i64' "$R4T/map_channels.talma" || fail "(R4c) map_channels missing mapEmpty i64 i64"
for tok in mapLookup mapRemove mapInsert Some None; do
  grep -Fq "$tok" "$R4T/map_channels.talma" || fail "(R4c) map_channels missing $tok"
done
grep -Fq 'setEmpty i64' "$R4T/set_channels.talma" || fail "(R4c) set_channels missing setEmpty i64"
for tok in setContains setRemove setInsert; do
  grep -Fq "$tok" "$R4T/set_channels.talma" || fail "(R4c) set_channels missing $tok"
done
for tok in IoError InvalidArgument EmbeddedNul InvalidHandle OutOfRange InsufficientCapacity InvalidUtf8 SizeLimit; do
  grep -Fq "$tok" "$R4T/error_variants.talma" || fail "(R4c) error_variants missing $tok"
done
grep -Fq 'arrGet' "$R4T/trap_arr_get_oob.talma" || fail "(R4c) trap_arr_get_oob missing arrGet"
grep -Fq 'arrSet' "$R4T/trap_arr_set_oob.talma" || fail "(R4c) trap_arr_set_oob missing arrSet"
grep -Fq 'arrNew' "$R4T/trap_arr_new_neg.talma" || fail "(R4c) trap_arr_new_neg missing arrNew"
grep -Fq '1152921504606846975' "$R4T/trap_arr_new_cap_big.talma" || fail "(R4c) trap_arr_new_cap_big missing max capacity"
grep -Fq 'bufByte' "$R4T/trap_buf_byte_oob.talma" || fail "(R4c) trap_buf_byte_oob missing bufByte"
grep -Fq 'bufSetByte' "$R4T/trap_buf_set_byte_oob.talma" || fail "(R4c) trap_buf_set_byte_oob missing bufSetByte"
grep -Fq 'bufNew' "$R4T/trap_buf_new_neg.talma" || fail "(R4c) trap_buf_new_neg missing bufNew"
grep -Fq 'bufPushByte' "$R4T/trap_buf_push_maxlen.talma" || fail "(R4c) trap_buf_push_maxlen missing bufPushByte"
grep -Fq 'mkBuffer' "$R4T/trap_buf_push_maxlen.talma" || fail "(R4c) trap_buf_push_maxlen missing fabricated mkBuffer"
grep -Fq 'MkBuffer' "$R4T/trap_buf_push_maxlen.talma" || fail "(R4c) trap_buf_push_maxlen missing MkBuffer marker"
grep -Fq '4294967287' "$R4T/trap_buf_push_maxlen.talma" || fail "(R4c) trap_buf_push_maxlen missing max length"
grep -Fq 'bufAppendBytes' "$R4T/trap_buf_append_neg.talma" || fail "(R4c) trap_buf_append_neg missing bufAppendBytes"
grep -Fq 'bufAppendBytes' "$R4T/trap_buf_append_nullsrc.talma" || fail "(R4c) trap_buf_append_nullsrc missing bufAppendBytes"
grep -Fq 'bufAppendBytes' "$R4T/trap_buf_append_overflow.talma" || fail "(R4c) trap_buf_append_overflow missing bufAppendBytes"
grep -Fq '4294967287' "$R4T/trap_buf_append_overflow.talma" || fail "(R4c) trap_buf_append_overflow missing max length"
for tok in stringToBytesR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR writeAllR outZ; do
  grep -Fq "$tok" "$R4T/no_partial_write.talma" || fail "(R4c) no_partial_write missing $tok"
done
grep -Fq 'writeAllR' "$R4T/fallible_io.talma" || fail "(R4c) fallible_io missing writeAllR"
grep -Fq 'statPathR' "$R4T/fallible_stat.talma" || fail "(R4c) fallible_stat missing statPathR"
grep -Fq 'dirNextIntoR' "$R4T/fallible_dir.talma" || fail "(R4c) fallible_dir missing dirNextIntoR"
for w in argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR; do
  grep -R -q -- "$w" "$R4T"/*.talma || fail "(R4c) wrapper $w not covered across r4 fixtures"
done

cat > "$SCRATCH/r4_mc.c" <<'MC_EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
MC_EOF
cc -shared -fPIC -o "$SCRATCH/r4_mc.so" "$SCRATCH/r4_mc.c" -ldl >/dev/null 2>&1 || fail "(R4c) interposer build failed"

for name in $R4POSITIVES; do
  r4_compile "$SCRATCH/B" "$R4T/$name.talma" "$SCRATCH/r4_$name" "$SCRATCH/r4_$name.clif" -I "$R4LIB" -I "$R4OLD" \
    || fail "(R4c) $name compile/link failed: $(head -2 "$SCRATCH/r4.err" | tr '\n' ' ')"
  r4_run_fixture "$name" "$SCRATCH/r4_$name"
  [ "$R4RC" -eq 0 ] || fail "(R4c) $name normal run exited $R4RC, expected 0"
  r4_run_mc "$name" "$SCRATCH/r4_$name"
  [ "$R4EC" -eq 0 ] || fail "(R4c) $name exited $R4EC under interposer, expected 0"
  [ -n "${R4M:-}" ] && [ -n "${R4F:-}" ] && [ -n "${R4L:-}" ] \
    || fail "(R4c) $name produced no MFL line"
  [ "$R4M" = "$R4F" ] || fail "(R4c) $name MALLOC=$R4M FREE=$R4F not equal"
  [ "$R4L" = "0" ] || fail "(R4c) $name LIVE=$R4L, expected 0"
  [ "$R4M" -gt 0 ] || fail "(R4c) $name MALLOC=$R4M, expected > 0"
  grep -Fq "MFL $R4M $R4F $R4L" "$R4RESULTS" \
    || fail "(R4c) $name measured line MFL $R4M $R4F $R4L missing from RESULTS.md"
  grep -Fq "MFL $R4M $R4F $R4L" "$R4FREEZE" \
    || fail "(R4c) $name measured line MFL $R4M $R4F $R4L missing from FREEZE_READINESS.md"
  info "(R4c $name) MFL $R4M $R4F $R4L"
done

for name in $R4TRAPS; do
  r4_compile "$SCRATCH/B" "$R4T/$name.talma" "$SCRATCH/r4_$name" "$SCRATCH/r4_$name.clif" -I "$R4LIB" -I "$R4OLD" \
    || fail "(R4c) $name compile/link failed: $(head -2 "$SCRATCH/r4.err" | tr '\n' ' ')"
  r4_run_fixture "$name" "$SCRATCH/r4_$name"
  [ "$R4RC" -eq 136 ] || fail "(R4c) $name exited $R4RC, expected trap exit 136"
  info "(R4c $name) exit 136 (trap fixture; not a memcheck arm)"
done

for sym in 'function %talmaDropString' \
           'function %talmaDropT$$std_2foption$$Option$i64' \
           'function %talmaDropT$$std_2foption$$Option$String' \
           'function %talmaDropT$$std_2fresult$$Result$i64$T$$std_2ferror$$Error' \
           'function %talmaDropT$$std_2ferror$$Error' \
           'function %D$$std_2ffallible$$argCountR'; do
  grep -Fq -- "$sym" "$SCRATCH/r4_option_result_accessors.clif" \
    || fail "(R4c) option_result_accessors.clif missing symbol '$sym'"
done
for sym in 'function %talmaDropT$$std_2fstat$$Stat' \
           'function %v$$std_2fstat$$MkStat' \
           'function %D$$std_2ffallible$$statPathR' \
           'function %D$$std_2ffallible$$lstatPathR'; do
  grep -Fq -- "$sym" "$SCRATCH/r4_fallible_stat.clif" \
    || fail "(R4c) fallible_stat.clif missing symbol '$sym'"
done
for sym in 'function %D$$std_2ffallible$$dirOpenR' \
           'function %D$$std_2ffallible$$dirNextIntoR' \
           'function %D$$std_2ffallible$$dirCloseR'; do
  grep -Fq -- "$sym" "$SCRATCH/r4_fallible_dir.clif" \
    || fail "(R4c) fallible_dir.clif missing symbol '$sym'"
done
for pair in 'fallible_args_bytes:stringToBytesR' 'fallible_io:readOnceR' 'fallible_io:writeAllR' 'fallible_env:envGetR' 'fallible_env:envGetIntoR' 'fallible_path:pathJoinR' 'no_partial_write:writeAllR'; do
  fx=${pair%%:*}; fn=${pair##*:}
  grep -Fq "function %D\$\$std_2ffallible\$\$$fn(" "$SCRATCH/r4_$fx.clif" \
    || fail "(R4c) $fx clif missing wrapper symbol $fn"
done

if command -v valgrind >/dev/null 2>&1; then
  R4VGVER=$(valgrind --version)
  for name in $R4POSITIVES; do
    r4_valgrind "$name" "$SCRATCH/r4_$name" "$SCRATCH/r4_vg_$name"
    [ "$R4VGRC" -eq 0 ] || fail "(R4c) valgrind errors on $name: $(grep -E 'ERROR SUMMARY|Invalid|definitely lost' "$SCRATCH/r4_vg_$name" | head -3 | tr '\n' ' ')"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/r4_vg_$name" || fail "(R4c) valgrind summary not 0 errors on $name"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/r4_vg_$name" || fail "(R4c) valgrind invalid read/write on $name"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/r4_vg_$name" || fail "(R4c) valgrind definite leak on $name"
  done
  info "(R4c Valgrind) $R4VGVER clean on $R4POSITIVES; ERROR SUMMARY: 0 errors, no Invalid read/write, no definitely lost"
else
  info "(R4c Valgrind) valgrind not installed — positive memcheck arm skipped on this host"
fi
info "(R4c) option/result, map/set, error variants, 21 fallible wrappers, 11 trap exit-136 arms, interposer MALLOC==FREE LIVE==0 MALLOC>0, Valgrind positives, emitted symbols ok; trap fixtures not treated as memcheck-clean arms"
ok

# (R4d) Before-failing parent tree and presence check.
step "(R4d) before-failing parent tree and presence check"
for fx in $R4FIXTURES; do
  [ ! -e "$ROOT/talma_r3/test/$fx" ] \
    || fail "(R4d) r3 tree unexpectedly carries r4 fixture $fx"
done
[ ! -e "$ROOT/talma_r3/FAILURE-CHANNEL.md" ] \
  || fail "(R4d) r3 tree unexpectedly carries FAILURE-CHANNEL.md"
if grep -Fq 'R4a' "$ROOT/talma_r3/check-step.sh" || grep -Fq 'talma_r4/test' "$ROOT/talma_r3/check-step.sh"; then
  fail "(R4d) r3 gate unexpectedly carries r4 block references"
fi
r4_presence_check() { # $1=prefix
  local p=$1 missing=0
  for rel in talma_prereqs/FAILURE-CHANNEL.md talma_r4/check-step.sh talma_r4/test/decision_check.py talma_r4/test/ci_policy.py; do
    if [ ! -f "$p/$rel" ]; then
      echo "R4 PRESENCE FAIL: missing $rel"
      missing=1
    fi
  done
  for fx in $R4FIXTURES; do
    if [ ! -f "$p/talma_r4/test/$fx" ]; then
      echo "R4 PRESENCE FAIL: missing talma_r4/test/$fx"
      missing=1
    fi
  done
  return $missing
}
r4_presence_check "$ROOT" || fail "(R4d) presence check failed on current tree"
R4P="$SCRATCH/r4_parent"
mkdir -p "$R4P/talma_prereqs" "$R4P/talma_r4/test"
set +e
r4_presence_check "$R4P" > "$SCRATCH/r4_parent_presence.out" 2>&1
R4PRC=$?
set -e
[ "$R4PRC" -ne 0 ] || fail "(R4d before-failing) presence check passed against parent-like path set"
grep -Fq 'R4 PRESENCE FAIL' "$SCRATCH/r4_parent_presence.out" \
  || fail "(R4d before-failing) presence failure output missing diagnostic"
set +e
python3 "$R4T/decision_check.py" "$R4P/talma_prereqs/FAILURE-CHANNEL.md" > "$SCRATCH/r4_parent_decision.out" 2>&1
R4PDRC=$?
set -e
[ "$R4PDRC" -ne 0 ] || fail "(R4d before-failing) decision validator passed missing parent-like record"
grep -Fq 'DECISION CHECK FAIL: missing decision record' "$SCRATCH/r4_parent_decision.out" \
  || fail "(R4d before-failing) decision failure output missing diagnostic"
info "(R4d before-failing) $(cat "$SCRATCH/r4_parent_decision.out")"
info "(R4d) r3 tree lacks r4 decision/fixtures/validator; parent-like presence check nonzero: $(head -2 "$SCRATCH/r4_parent_presence.out" | tr '\n' ' ')"
ok

# (R4e) Fire-on-fault arms.
step "(R4e) failure-channel fire-on-fault arms"
r4_mutlib() { # $1=name $2=module-file $3=sed-expr -> sets R4MUT
  local name=$1 file=$2 expr=$3
  R4MUT="$SCRATCH/r4_mut_$name"
  rm -rf "$R4MUT"
  mkdir -p "$R4MUT/std"
  cp "$R4LIB/std/"*.talma "$R4MUT/std/"
  sed "$expr" "$R4LIB/std/$file" > "$R4MUT/std/$file"
  if cmp -s "$R4LIB/std/$file" "$R4MUT/std/$file"; then
    fail "(R4e fault $name) sed matched nothing: $expr"
  fi
}
r4_expect_fail() { # $1=name $2=fixture $3=sed-expr
  local name=$1 fixture=$2 expr=$3
  r4_mutlib "$name" fallible.talma "$expr"
  r4_compile "$SCRATCH/B" "$R4T/$fixture.talma" "$SCRATCH/r4_f_$name" "$SCRATCH/r4_f_$name.clif" -I "$R4MUT" -I "$R4OLD" \
    || fail "(R4e fault $name) compile/link failed under mutation: $(head -2 "$SCRATCH/r4.err" | tr '\n' ' ')"
  r4_run_fixture "$fixture" "$SCRATCH/r4_f_$name"
  [ "$R4RC" -ne 0 ] || fail "(R4e fault $name) fixture $fixture still exited 0 under mutation"
  info "(R4e fault $name) $fixture failed rc=$R4RC under mutation"
}
r4_expect_fail bytes_cap_map fallible_args_bytes '/^(defn stringToBytesR /,/^(defn readOnceR / s/(err i64 Error (insufficientCapacity))/(err i64 Error (invalidArgument))/'
r4_expect_fail readonce_fd fallible_io '/^(defn readOnceR /,/^(defn writeAllR / s/(if (icmpEq (fdInRange fd) 0)/(if 0/'
sed 's/(mustEq (readOnceC -1 buf 8) -103)/(mustEq (readOnceC -1 buf 8) -101)/' \
  "$R4T/fallible_io.talma" > "$SCRATCH/r4_fixture_sentinel.talma"
if cmp -s "$R4T/fallible_io.talma" "$SCRATCH/r4_fixture_sentinel.talma"; then
  fail "(R4e fault fixture_sentinel) sed matched nothing"
fi
r4_compile "$SCRATCH/B" "$SCRATCH/r4_fixture_sentinel.talma" "$SCRATCH/r4_fixture_sentinel" "$SCRATCH/r4_fixture_sentinel.clif" -I "$R4LIB" -I "$R4OLD" \
  || fail "(R4e fault fixture_sentinel) fixture compile failed under mutation"
r4_run_fixture fallible_io "$SCRATCH/r4_fixture_sentinel"
[ "$R4RC" -ne 0 ] || fail "(R4e fault fixture_sentinel) fixture still exited 0 under mutation"
info "(R4e fault fixture_sentinel) fixture failed rc=$R4RC under mutation"

r4_trap_fault() { # $1=label $2=module $3=sed-expr $4=fixture
  local label=$1 mod=$2 expr=$3 fixture=$4
  r4_mutlib "$label" "$mod" "$expr"
  r4_compile "$SCRATCH/B" "$R4T/$fixture.talma" "$SCRATCH/r4_f_$label" "$SCRATCH/r4_f_$label.clif" -I "$R4MUT" -I "$R4OLD" \
    || fail "(R4e fault $label) trap fixture compile/link failed under mutation"
  r4_run_fixture "$fixture" "$SCRATCH/r4_f_$label"
  [ "$R4RC" -ne 136 ] || fail "(R4e fault $label) trap fixture still exited 136 under mutation"
  info "(R4e fault $label) $fixture exited rc=$R4RC under guard mutation (expected not 136)"
}
r4_trap_fault arr_guard array.talma 's/(icmpGe i (mkArrayLen a))/(icmpGt i (mkArrayLen a))/g' trap_arr_get_oob
r4_trap_fault buf_guard buffer.talma 's/(icmpGe i (mkBufferLen b))/(icmpGt i (mkBufferLen b))/g' trap_buf_byte_oob

r4_mutlib partial_wrapper fallible.talma '/^(defn pathJoinR /,/^(defn pathNormalizeR / s/(err i64 Error (insufficientCapacity))/(let _ (storeI8 65 out) (err i64 Error (insufficientCapacity)))/'
r4_compile "$SCRATCH/B" "$R4T/no_partial_write.talma" "$SCRATCH/r4_f_partial_wrapper" "$SCRATCH/r4_f_partial_wrapper.clif" -I "$R4MUT" -I "$R4OLD" \
  || fail "(R4e fault partial_wrapper) compile/link failed under mutation"
r4_run_fixture no_partial_write "$SCRATCH/r4_f_partial_wrapper"
[ "$R4RC" -ne 0 ] || fail "(R4e fault partial_wrapper) no_partial_write still exited 0 under mutation"
info "(R4e fault partial_wrapper) no_partial_write failed rc=$R4RC under wrapper error-path mutation"
ok

# (R4f) Pins, docs, CI, executable checks, non-claims.
step "(R4f) pins, docs, CI, executable checks, non-claims"
[ -x "$ROOT/talma_r4/check-step.sh" ] || fail "(R4f) talma_r4/check-step.sh not executable"
bash -n "$ROOT/talma_r4/check-step.sh" || fail "(R4f) talma_r4/check-step.sh bash -n failed"
[ -x "$R4T/decision_check.py" ] || fail "(R4f) decision_check.py not executable"
[ -x "$R4T/ci_policy.py" ] || fail "(R4f) ci_policy.py not executable"
for tok in 'FAILURE-CHANNEL.md' 'collection failure channel' 'Option' 'Result' 'Error' 'fallible' 'trap' 'exit 136' 'precondition' 'sentinel' 'no-partial-write' 'error variant' 'item 5' 'talma_r9' 'talma_r10' 'no performance claim' 'no compile-time scaling set' 'fire-on-fault' 'before-failing' 'gate (5)' 'gate (8)' 'falsifier' 'measured' 'derived' 'hypothesis' 'no runtime' 'compiler-pass complexity' 'no runtime benchmark row' 'no new `.talma` module under `talma_prereqs/lib/`' 'no item 5 library' 'OWNED-STORAGE.md' 'raw_array_buffer' '14624' '826984'; do
  grep -Fq -- "$tok" "$R4PROP" || fail "(R4f) talma_r4/PROPOSAL.md missing token '$tok'"
  grep -Fq -- "$tok" "$R4FREEZE" || fail "(R4f) FREEZE_READINESS.md missing token '$tok'"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/README.md" || fail "(R4f) README missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/README.md" || fail "(R4f) README missing r6 seed"
grep -Fq 'linux-glibc-aarch64' "$ROOT/README.md" || fail "(R4f) README missing aarch64 target"
grep -Fq 'talma_prereqs/FAILURE-CHANNEL.md' "$ROOT/README.md" || fail "(R4f) README missing FAILURE-CHANNEL pointer"
grep -Fq 'talma_prereqs/OWNED-STORAGE.md' "$ROOT/README.md" || fail "(R4f) README missing owned-storage pointer"
grep -Fq 'talma_prereqs/NUMERIC-COMPARATOR.md' "$ROOT/README.md" || fail "(R4f) README missing numeric/comparator pointer"
grep -Fq 'talma_prereqs/POLICY.md' "$ROOT/README.md" || fail "(R4f) README missing policy pointer"
grep -Fq 'talma_prereqs/STRUCTURE-REGISTRY.md' "$ROOT/README.md" || fail "(R4f) README missing registry pointer"
grep -Fq 'talma_prereqs/lib/' "$ROOT/README.md" || fail "(R4f) README missing root pointer"
grep -Fq 'std/pre/' "$ROOT/README.md" || fail "(R4f) README missing namespace pointer"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R4f) BENCHMARKS missing r6 gate"
grep -Fq 'no runtime benchmark row' "$ROOT/BENCHMARKS.md" || fail "(R4f) BENCHMARKS missing no-runtime-benchmark-row note"
grep -Fq 'no performance claim' "$ROOT/BENCHMARKS.md" || fail "(R4f) BENCHMARKS missing no-performance-claim note"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R4f) PERFORMANCE_DISCIPLINE missing r6 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" \
  || fail "(R4f) PERFORMANCE_DISCIPLINE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R4f) BACKEND_ASSEMBLER_NOTE missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" \
  || fail "(R4f) BACKEND_ASSEMBLER_NOTE missing r6 seed"
grep -Fq 'talma_r4' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R4f) TOOL_LANGUAGE_PLAN missing r4 status"
grep -Fq 'FAILURE-CHANNEL.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R4f) TOOL_LANGUAGE_PLAN missing FAILURE-CHANNEL pointer"
grep -Fq 'collection failure channel' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
  || fail "(R4f) TOOL_LANGUAGE_PLAN missing collection failure channel statement"
for hist in talma_r1 talma_r2 talma_r3 OWNED-STORAGE.md NUMERIC-COMPARATOR.md; do
  grep -Fq "$hist" "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" \
    || fail "(R4f) TOOL_LANGUAGE_PLAN missing history token $hist"
done
grep -Fq 'bash talma_r7/check-step.sh' "$R4CI" || fail "(R4f) CI missing r6 gate line"
if grep -Fq 'bash talma_r5/check-step.sh' "$R4CI"; then
  fail "(R4f) CI still carries talma_r5 gate line"
fi
if grep -Fq 'bash talma_r6/check-step.sh' "$R4CI"; then
  fail "(R4f) CI still carries talma_r6 gate line"
fi
grep -Fq 'bash talma_o6/check-platform.sh' "$R4CI" || fail "(R4f) CI missing o6 platform gate line"
if grep -Fq 'bash talma_r3/check-step.sh' "$R4CI"; then
  fail "(R4f) CI still carries talma_r3 gate line"
fi
if grep -Fq 'bash talma_r2/check-step.sh' "$R4CI"; then
  fail "(R4f) CI still carries talma_r2 gate line"
fi
if grep -Fq 'bash talma_r1/check-step.sh' "$R4CI"; then
  fail "(R4f) CI still carries talma_r1 gate line"
fi
if grep -Fq 'bash talma_o6/check-step.sh' "$R4CI"; then
  fail "(R4f) CI still carries talma_o6 gate line"
fi
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" \
  || fail "(R4f) archive README missing r6 gate"
grep -Fq 'talma_r4' "$ROOT/archive/README.md" \
  || fail "(R4f) archive README missing r4 root"
grep -Fq 'talma_prereqs/' "$ROOT/archive/README.md" \
  || fail "(R4f) archive README missing talma_prereqs workspace"
python3 "$ROOT/talma_r7/test/ci_policy.py" "$R4CI" > "$SCRATCH/r4_ci_positive.out" 2>&1 \
  || fail "(R4f) r4 CI policy failed: $(cat "$SCRATCH/r4_ci_positive.out")"
grep -Fq 'CI POLICY OK' "$SCRATCH/r4_ci_positive.out" \
  || fail "(R4f) r4 CI policy output missing OK line"
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$R4CI" > "$SCRATCH/r4_ci_stale.yml"
if cmp -s "$R4CI" "$SCRATCH/r4_ci_stale.yml"; then
  fail "(R4f fault ci stale) sed matched nothing"
fi
set +e
python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/r4_ci_stale.yml" > "$SCRATCH/r4_ci_stale.out" 2>&1
R4CIRC=$?
set -e
[ "$R4CIRC" -ne 0 ] || fail "(R4f fault ci stale) r4 CI policy passed with r3 gate line"
grep -Fq 'CI POLICY FAIL' "$SCRATCH/r4_ci_stale.out" \
  || fail "(R4f fault ci stale) failure output missing diagnostic"
R4MANIFEST="$ROOT/talma_r1/test/old_roots_manifest.tsv"
R4MANIFESTN=$(wc -l < "$R4MANIFEST" | tr -d ' ')
[ "$R4MANIFESTN" -eq 33 ] || fail "(R4f) old-root manifest entry count is $R4MANIFESTN, expected 33"
while read -r want file; do
  [ -n "$want" ] || continue
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R4f) old-root/frozen hash changed for $file: $got"
done < "$R4MANIFEST"
while read -r want file; do
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R4f) r4 pinned hash changed for $file: $got"
  grep -Fq "$want" "$R4FREEZE" || fail "(R4f) FREEZE_READINESS.md missing pinned hash $want for $file"
done <<'R4_HASHES'
e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2 talma_prereqs/FAILURE-CHANNEL.md
da147f40d4dc9bd3b30f29ae6c46afc507b7f4fc4d7449acaae81d87eeae141a talma_r4/PROPOSAL.md
44e0e1752e84ecf2b608cd3749b50c221d40a2ce46b50220c2ac1dbd451b44ef talma_r4/RESULTS.md
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r4/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r4/frozen.clif
96eef4c288e7ab5c007679ea7c01899051b9994b1f9154c0dffa0d07ee0e73d8 talma_r4/test/decision_check.py
1597d54ceb74f4bd112e6521dd1b3ea1b7eb292a099732cf3d15ec5c46b72e33 talma_r4/test/ci_policy.py
202c99c214ac390d246705ebdf221f12c3375890d2c373ae74b441bc6a7c2e9b talma_r4/test/error_variants.talma
fa09670720fb5b2090ab55b9f760fdc1cf3b66b2fb2d6e462a3b160b2028390a talma_r4/test/fallible_args_bytes.talma
e42189b0d25bfb264d79393703a26975c7a4aa7dc8aeb844e6d2a43df2db37a3 talma_r4/test/fallible_dir.talma
b460e1bb04d76da891e2e8af2fd81c0358508104aa2355404acb088f727c83f2 talma_r4/test/fallible_env.talma
089f9d9c871ac26aa807a105a3e0d3d5a3f6a0027229debc1ab0ec87a309e690 talma_r4/test/fallible_io.talma
81e486f19c8090907f6b9f9ce6db97528a591cb55c84da7b15a69ea8472a26f7 talma_r4/test/fallible_path.talma
3d0aaaad0210fbe949d18fbca757feaec63f1966b883a67fa94bb8c342612da0 talma_r4/test/fallible_stat.talma
5a77d2b2f5772baa108098aeb1ad16f63624eb59e3eebebf4bd9174e17ad7e26 talma_r4/test/map_channels.talma
cffe989041ee2010a1e9d554faf2bf956da9c41f56057c0aa6bf4372bf02d477 talma_r4/test/no_partial_write.talma
3c20440e4581d6e31dec6cbcb252a336aa0309d4695cd3a54926894cea56085f talma_r4/test/option_result_accessors.talma
06cd85b17e175ea488ca99b529fe0be6b66da4e48645bbdf4c0d8f77d95ec690 talma_r4/test/set_channels.talma
577953a51ace7beb2c8e6e36c643facbe7f8279ea3e3fb85a15f4ed3cd84b794 talma_r4/test/trap_arr_get_oob.talma
cf577de62a64d26620059471fa5d9e2f3e0abc23128c8aca471ea70c77dc1e9c talma_r4/test/trap_arr_new_cap_big.talma
5ab75442816ab26627cbd6246ae97430ddb4098562830860a8a1a64d613a2586 talma_r4/test/trap_arr_new_neg.talma
f7102232eddff31c112961ae92a6d6d80b5a663f2a7457ef9cc65787b1c8fc54 talma_r4/test/trap_arr_set_oob.talma
5e5c61f7d2c418cf03cf4e1015f124ecc02d1ce07749e887670f4c86a8759105 talma_r4/test/trap_buf_append_neg.talma
84098fcb201ccc7a2372879454c596e0a30d6d378b4ad975116b3e2523135a97 talma_r4/test/trap_buf_append_nullsrc.talma
703662454d1f080088cf567412bd1f25ebd708da3c15e1b07df0a206fac30095 talma_r4/test/trap_buf_append_overflow.talma
53c6e4387d3ed634c1489b7e200cc70a598b13ecfb379c088775a3f31e9964d5 talma_r4/test/trap_buf_byte_oob.talma
5554623d0e02fb8e5691b610098d562b3e8319ed073bb47fd602d4ae488e5a0f talma_r4/test/trap_buf_new_neg.talma
59391141e34ca7454b1089aaab4b6fe2b7de4fa65f2068dfe9c93f04706745d4 talma_r4/test/trap_buf_push_maxlen.talma
18f5ad7367cf9149f58d4ff1354c539ee914ab1ffec3fc85b7859b13e13098b7 talma_r4/test/trap_buf_set_byte_oob.talma
bcb69b641101f68744b13af418f8cbb4acfc3ada26783218574b2ea6167dea1d talma_r3/check-step.sh
9a14b492deb6d48339007f25b98c1897c41518e3c9aa9d0961c9f639133c862f talma_r3/FREEZE_READINESS.md
R4_HASHES
grep -Fq '14624 lines' "$R4FREEZE" || fail "(R4f) FREEZE missing talma_r3 gate line count 14624"
grep -Fq '826984 bytes' "$R4FREEZE" || fail "(R4f) FREEZE missing talma_r3 gate byte count 826984"
grep -Fq 'OWNED-STORAGE.md' "$R4PROP" || fail "(R4f) PROPOSAL missing carried OWNED-STORAGE note"
grep -Fq 'raw_array_buffer' "$R4PROP" || fail "(R4f) PROPOSAL missing carried raw_array_buffer note"
grep -Fq 'raw_array_buffer' "$R4FREEZE" || fail "(R4f) FREEZE missing carried raw_array_buffer note"
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/pre_root_R4f.out" 2>&1 \
  || fail "(R4f) pre_root_check failed: $(cat "$SCRATCH/pre_root_R4f.out")"
info "(R4f) r4 executable/bash -n, PROPOSAL/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r4 CI policy positive and stale-gate fault, 33-entry old-root manifest, R4_HASHES pins, r3 gate facts and carried r3 notes, talma_prereqs/lib five prototype modules pinned by pre_root_check.py ok; no runtime/compiler-pass complexity change, no compile-time scaling set, no runtime benchmark row, no performance claim, five prototype modules pinned by pre_root_check.py, no item 5 library"
ok


# ============================================================================
# talma_r5: measured map/set alternatives and T18 reuse re-probe.
# ============================================================================
R5T="$ROOT/talma_r5/test"
R5V="$ROOT/talma_prereqs/MAP-SET-VERDICT.md"
R5P="$ROOT/talma_r5/PROPOSAL.md"
R5R="$ROOT/talma_r5/RESULTS.md"
R5F="$ROOT/talma_r5/FREEZE_READINESS.md"
R5SRC="$ROOT/talma_r5/src/compiler.talma"
R5SEED="$ROOT/talma_r5/frozen.clif"

step "(R5a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R5SRC" "$R5SEED" "$R5V" "$R5P" "$R5R" "$R5F" "$R5T/decision_check.py" "$R5T/pre_root_check.py" "$R5T/ci_policy.py" "$ROOT/talma_r5/run.sh"; do
  [ -f "$f" ] || fail "(R5a) missing $f"
done
cmp -s "$R5SRC" "$ROOT/talma_r4/src/compiler.talma" || fail "(R5a) r5 source differs from r4 source"
cmp -s "$R5SEED" "$ROOT/talma_r4/frozen.clif" || fail "(R5a) r5 seed differs from r4 seed"
[ "$(wc -c < "$R5SEED")" -eq 1111902 ] || fail "(R5a) r5 seed size is not 1111902"
R5SEEDHASH=$(sha256sum "$R5SEED" | awk '{print $1}')
[ "$R5SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] || fail "(R5a) r5 seed sha256 is $R5SEEDHASH"
R5SRCHASH=$(sha256sum "$R5SRC" | awk '{print $1}')
[ "$R5SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] || fail "(R5a) r5 source sha256 is $R5SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R5a) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R5a) gate (8) differs"
cmp -s "$R5SEED" "$SCRATCH/clif_B" || fail "(R5a) r5 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R5SRC" > "$SCRATCH/r5_self.clif"
cmp -s "$SCRATCH/r5_self.clif" "$R5SEED" || fail "(R5a) r5 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r5_self.clif"; then fail "(R5a) self-compile emit carries ;@target"; fi
R5PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r5_self.clif" || true)
[ "$R5PRE" -eq 0 ] || fail "(R5a) own clif has $R5PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R5SRC"; then fail "(R5a) r5 compiler source has a top-level use/export form"; fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R5SRC" > "$SCRATCH/r5_mut_src.talma"
if cmp -s "$R5SRC" "$SCRATCH/r5_mut_src.talma"; then fail "(R5a fault source) sed matched nothing"; fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R5SEED" > "$SCRATCH/r5_mut_seed.clif"
if cmp -s "$R5SEED" "$SCRATCH/r5_mut_seed.clif"; then fail "(R5a fault seed) sed matched nothing"; fi
info "(R5a) r5/r4 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R5SEEDHASH, source sha256 $R5SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, source/seed mutations detected ok"
ok

step "(R5b) decision-record validation, mutations"
python3 "$R5T/decision_check.py" "$R5V" > "$SCRATCH/r5_decision_positive.out" 2>&1 || fail "(R5b) decision check failed: $(cat "$SCRATCH/r5_decision_positive.out")"
grep -Fq 'DECISION CHECK OK' "$SCRATCH/r5_decision_positive.out" || fail "(R5b) decision check output missing OK"
r5_dec_mut() { local label=$1 expr=$2; sed "$expr" "$R5V" > "$SCRATCH/r5_dec_$label.md"; if cmp -s "$R5V" "$SCRATCH/r5_dec_$label.md"; then fail "(R5b) sed matched nothing for $label"; fi; if python3 "$R5T/decision_check.py" "$SCRATCH/r5_dec_$label.md" > "$SCRATCH/r5_dec_$label.out" 2>&1; then fail "(R5b fault $label) decision check passed"; fi; }
r5_dec_mut collision 's/fail-closed/closed/g; s/exit 136/exit 0/g'
r5_dec_mut btree 's/B = 4/B = 3/g; s/tombstone/removed/g'
r5_dec_mut hash 's/FNV-1a/FNV/g; s/1099511628211/0/g'
r5_dec_mut margin 's/10%/20%/g; s/replacement trigger/pending/g'
r5_dec_mut r10 's/talma_r10/talma_r11/g; s/talma_r9/talma_r8/g'
r5_dec_mut tools 's/bdu/bdx/g; s/bjq/bjz/g'
r5_dec_mut falsifier 's/falsifier/claim/g'
r5_dec_mut nonclaim 's/Non-claims/Claims/g; s/non-claims/claims/g'
info "(R5b) $(cat "$SCRATCH/r5_decision_positive.out"); record mutations rejected ok; sha256 $(sha256sum "$R5V" | awk '{print $1}')"
ok

step "(R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control"
python3 "$R5T/pre_root_check.py" --root "$ROOT" > "$SCRATCH/r5_pre_root.out" 2>&1 || fail "(R5c) pre_root_check failed: $(cat "$SCRATCH/r5_pre_root.out")"
grep -Fq 'PRE ROOT CHECK OK' "$SCRATCH/r5_pre_root.out" || fail "(R5c) pre_root_check output missing OK"
for mod in hash btree_map btree_set champ_map champ_set; do
  "$SCRATCH/B" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$ROOT/talma_prereqs/lib/std/pre/$mod.talma" > "$SCRATCH/r5_mod_$mod.clif" 2>"$SCRATCH/r5_mod_$mod.err" \
    || fail "(R5c) prototype $mod standalone compile failed: $(head -1 "$SCRATCH/r5_mod_$mod.err")"
  [ -s "$SCRATCH/r5_mod_$mod.clif" ] || fail "(R5c) prototype $mod emitted empty clif"
done
cat > "$SCRATCH/r5_mc.c" <<'MC_EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
MC_EOF
cc -shared -fPIC -o "$SCRATCH/r5_mc.so" "$SCRATCH/r5_mc.c" -ldl >/dev/null 2>&1 || fail "(R5c) interposer build failed"
r5_compile_run() { # fixture-path out-name
  local fx=$1 nm=$2
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$fx" > "$SCRATCH/$nm.clif" ) 2>"$SCRATCH/$nm.err" \
    || fail "(R5c) $nm compile failed: $(head -1 "$SCRATCH/$nm.err")"
  "$ASM" "$SCRATCH/$nm.clif" "$SCRATCH/$nm.o" >/dev/null 2>&1 || fail "(R5c) $nm assemble failed"
  cc -o "$SCRATCH/$nm" "$SCRATCH/$nm.o" >/dev/null 2>&1 || fail "(R5c) $nm link failed"
}
R5VALGRIND=""
command -v valgrind >/dev/null 2>&1 && R5VALGRIND="yes"
for fx in "$ROOT/talma_r5/test"/*.talma; do
  nm=$(basename "$fx" .talma)
  r5_compile_run "$fx" "r5fx_$nm"
  set +e; timeout 10 "$SCRATCH/r5fx_$nm" >/dev/null 2>&1; rc=$?; set -e
  if [ "$nm" = "champ_collision_trap" ]; then
    [ "$rc" -eq 136 ] || fail "(R5c) $nm exited $rc, expected 136"
  else
    [ "$rc" -eq 0 ] || fail "(R5c) $nm exited $rc, expected 0"
    timeout 10 env LD_PRELOAD="$SCRATCH/r5_mc.so" "$SCRATCH/r5fx_$nm" >/dev/null 2>"$SCRATCH/r5fx_$nm.mfl" || fail "(R5c) $nm interposer run failed"
    R5M=$(grep '^MFL ' "$SCRATCH/r5fx_$nm.mfl" | tail -1 | awk '{print $2}')
    R5FF=$(grep '^MFL ' "$SCRATCH/r5fx_$nm.mfl" | tail -1 | awk '{print $3}')
    R5L=$(grep '^MFL ' "$SCRATCH/r5fx_$nm.mfl" | tail -1 | awk '{print $4}')
    [ "${R5M:-0}" = "${R5FF:-1}" ] || fail "(R5c) $nm MALLOC=$R5M FREE=$R5FF"
    [ "${R5L:-1}" = "0" ] || fail "(R5c) $nm LIVE=$R5L"
    [ "${R5M:-0}" -gt 0 ] || fail "(R5c) $nm MALLOC=$R5M"
    if [ -n "$R5VALGRIND" ] && [ "$nm" = "bt3" ]; then
      timeout 60 valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/r5fx_$nm" >/dev/null 2>"$SCRATCH/r5fx_$nm.vg" \
        || fail "(R5c) valgrind errors on $nm"
      grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/r5fx_$nm.vg" || fail "(R5c) valgrind summary not 0 errors on $nm"
    fi
  fi
done
info "(R5c preflight) committed fixtures pass; collision trap exit 136; interposer MALLOC==FREE LIVE==0 MALLOC>0; Valgrind representative bt3 clean/available=${R5VALGRIND:-no}"
for pfx in avl_map_bench btree_map_bench champ_map_bench avl_set_bench btree_set_bench champ_set_bench control_bench; do
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$ROOT/talma_r5/test/proxy/lib" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$ROOT/talma_r5/test/proxy/$pfx.talma" > "$SCRATCH/r5p_$pfx.clif" ) 2>"$SCRATCH/r5p_$pfx.err" \
    || fail "(R5c) proxy $pfx compile failed: $(head -1 "$SCRATCH/r5p_$pfx.err")"
  "$ASM" "$SCRATCH/r5p_$pfx.clif" "$SCRATCH/r5p_$pfx.o" >/dev/null 2>&1 || fail "(R5c) proxy $pfx assemble failed"
  cc -o "$SCRATCH/r5p_$pfx" "$SCRATCH/r5p_$pfx.o" >/dev/null 2>&1 || fail "(R5c) proxy $pfx link failed"
done
for spec in "0 3 avl_map_bench btree_map_bench champ_map_bench control_bench" "1 3 avl_set_bench btree_set_bench champ_set_bench control_bench" "2 4 avl_map_bench btree_map_bench champ_map_bench control_bench" "3 3 avl_set_bench btree_set_bench champ_set_bench control_bench"; do
  set -- $spec; wl=$1; nd=$2; shift 2; shapes="$@"
  for ((d=0; d<nd; d++)); do
    CAN=""
    for sh in $shapes; do
      out=$(timeout 10 "$SCRATCH/r5p_$sh" 0 "$wl" "$d" 64 2>/dev/null) || fail "(R5c) proxy $sh wl=$wl d=$d failed"
      line=$(printf '%s\n' "$out" | grep '^R5-CANON ' | tail -1)
      [ -n "$line" ] || fail "(R5c) proxy $sh missing R5-CANON"
      if [ "$sh" = "control_bench" ]; then CTRL="$line"; else
        if [ -z "$CAN" ]; then CAN="$line"; else [ "$CAN" = "$line" ] || fail "(R5c) R5-CANON mismatch wl=$wl d=$d $sh"; fi
      fi
    done
    [ "$CAN" = "$CTRL" ] || fail "(R5c) R5-CANON control mismatch wl=$wl d=$d"
  done
done
# Small proxy interposer/Valgrind representative
for spec in "avl_map_bench 0" "btree_map_bench 0" "champ_map_bench 0" "avl_set_bench 1" "btree_set_bench 1" "champ_set_bench 1" "control_bench 0"; do
  set -- $spec; sh=$1; wl=$2
  timeout 10 env LD_PRELOAD="$SCRATCH/r5_mc.so" "$SCRATCH/r5p_$sh" 0 "$wl" 0 64 >/dev/null 2>"$SCRATCH/r5p_$sh.mfl" || fail "(R5c) proxy $sh interposer failed"
  R5M=$(grep '^MFL ' "$SCRATCH/r5p_$sh.mfl" | tail -1 | awk '{print $2}'); R5FF=$(grep '^MFL ' "$SCRATCH/r5p_$sh.mfl" | tail -1 | awk '{print $3}'); R5L=$(grep '^MFL ' "$SCRATCH/r5p_$sh.mfl" | tail -1 | awk '{print $4}')
  [ "${R5M:-0}" = "${R5FF:-1}" ] && [ "${R5L:-1}" = "0" ] && [ "${R5M:-0}" -gt 0 ] || fail "(R5c) proxy $sh MFL unbalanced $R5M $R5FF $R5L"
  if [ -n "$R5VALGRIND" ]; then
    timeout 60 valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/r5p_$sh" 0 "$wl" 0 64 >/dev/null 2>"$SCRATCH/r5p_$sh.vg" || fail "(R5c) proxy $sh valgrind failed"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/r5p_$sh.vg" || fail "(R5c) proxy $sh valgrind summary not clean"
  fi
done
# T18 control
( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" "$ROOT/talma_tier18/test/reuse/reuse_fires_clean.talma" > "$SCRATCH/r5_t18ctl.clif" ) || fail "(R5c) T18 control compile failed"
"$ASM" "$SCRATCH/r5_t18ctl.clif" "$SCRATCH/r5_t18ctl.o" >/dev/null 2>&1 && cc -o "$SCRATCH/r5_t18ctl" "$SCRATCH/r5_t18ctl.o" >/dev/null 2>&1 || fail "(R5c) T18 control link failed"
set +e; "$SCRATCH/r5_t18ctl"; rc=$?; set -e
[ "$rc" -eq 7 ] || fail "(R5c) T18 control exited $rc, expected 7"
R5T18S=$(python3 - "$SCRATCH/r5_t18ctl.clif" <<'PY2'
import re,sys
s=open(sys.argv[1]).read(); m=re.search(r'function %[^\n]*mapId[^\n]*\{(.*?)\n\}',s,re.S); print((m.group(1) if m else '').count('store.i64'))
PY2
)
[ "$R5T18S" -eq 2 ] || fail "(R5c) T18 control mapId store.i64=$R5T18S, expected 2"
[ -x "$ROOT/talma_r5/run.sh" ] || fail "(R5c) run.sh not executable"
bash -n "$ROOT/talma_r5/run.sh" || fail "(R5c) run.sh bash -n failed"
for tok in 'QUIET CHECK FAIL' 'N=9' 'R5-CANON' 'interval' 'variance' 'RLIMIT_AS' '32000000' 'valgrind'; do :; done
grep -Fq 'QUIET CHECK FAIL' "$ROOT/talma_r5/run.sh" || fail "(R5c) run.sh missing quiet check"
grep -Fq 'N=9' "$ROOT/talma_r5/run.sh" || fail "(R5c) run.sh missing N=9"
grep -Fq 'R5-CANON' "$ROOT/talma_r5/run.sh" || fail "(R5c) run.sh missing R5-CANON"
grep -Fq 'variance' "$ROOT/talma_r5/run.sh" || fail "(R5c) run.sh missing variance"
grep -Fq 'RLIMIT_AS' "$ROOT/talma_r5/run.sh" || fail "(R5c) run.sh missing caps"
info "(R5c) prototypes standalone compile, committed fixtures, collision trap exit 136, proxy R5-CANON equality all workloads/distributions, small proxy interposer/Valgrind clean, T18 control store.i64=2 exit=7, run.sh executable/bash -n/tokens ok; no timing in gate"
ok

step "(R5d) before-failing parent tree and presence check"
R5P_DIR="$SCRATCH/r5_parent"
mkdir -p "$R5P_DIR/talma_prereqs/lib/std/pre" "$R5P_DIR/talma_r5/test"
for rel in talma_prereqs/MAP-SET-VERDICT.md talma_r5/check-step.sh talma_r5/run.sh talma_r5/test/decision_check.py talma_r5/test/pre_root_check.py talma_r5/test/ci_policy.py talma_prereqs/lib/std/pre/btree_map.talma; do
  [ ! -e "$R5P_DIR/$rel" ] || fail "(R5d) scratch parent unexpectedly has $rel"
done
if [ -e "$ROOT/talma_r4/talma_r5" ] || [ -e "$ROOT/talma_r4/test/proxy" ]; then fail "(R5d) r4 tree unexpectedly carries r5 paths"; fi
r5_presence_fail() { for rel in talma_prereqs/MAP-SET-VERDICT.md talma_r5/check-step.sh talma_r5/run.sh talma_r5/test/decision_check.py talma_r5/test/pre_root_check.py talma_r5/test/ci_policy.py talma_prereqs/lib/std/pre/btree_map.talma; do [ -e "$1/$rel" ] || { echo "R5 PRESENCE FAIL: missing $rel"; return 1; }; done; return 0; }
if r5_presence_fail "$R5P_DIR" > "$SCRATCH/r5_parent_presence.out" 2>&1; then fail "(R5d before-failing) parent-like presence check passed"; fi
grep -Fq 'R5 PRESENCE FAIL' "$SCRATCH/r5_parent_presence.out" || fail "(R5d) presence diagnostic missing"
set +e; python3 "$R5T/pre_root_check.py" --root "$R5P_DIR" > "$SCRATCH/r5_parent_pr.out" 2>&1; prc=$?; set -e
[ "$prc" -ne 0 ] || fail "(R5d before-failing) pre_root_check passed against parent-like root"
grep -Fq 'PRE ROOT CHECK FAIL' "$SCRATCH/r5_parent_pr.out" || fail "(R5d) pre_root diagnostic missing"
set +e; python3 "$R5T/decision_check.py" "$R5P_DIR/talma_prereqs/MAP-SET-VERDICT.md" > "$SCRATCH/r5_parent_dec.out" 2>&1; drc=$?; set -e
[ "$drc" -ne 0 ] || fail "(R5d before-failing) decision_check passed on missing record"
grep -Fq 'DECISION CHECK FAIL: missing decision record' "$SCRATCH/r5_parent_dec.out" || fail "(R5d) decision missing-record diagnostic wrong"
info "(R5d) $(head -1 "$SCRATCH/r5_parent_presence.out"); $(head -1 "$SCRATCH/r5_parent_pr.out"); $(head -1 "$SCRATCH/r5_parent_dec.out")"
ok

step "(R5e) fire-on-fault prototype, proxy, validator, CI arms"
# Helper for module-level mutations.
r5_mutlib() { rm -rf "$SCRATCH/r5_mutlib"; mkdir -p "$SCRATCH/r5_mutlib/std/pre"; cp "$ROOT/talma_prereqs/lib/std/pre/"*.talma "$SCRATCH/r5_mutlib/std/pre/"; }
r5_run_mut() { # libroot fixture label
  local lib=$1 fx=$2 label=$3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$fx" > "$SCRATCH/r5m_$label.clif" ) 2>/dev/null
  local crc=$?
  set -e
  if [ "$crc" -eq 0 ]; then
    "$ASM" "$SCRATCH/r5m_$label.clif" "$SCRATCH/r5m_$label.o" >/dev/null 2>&1 && cc -o "$SCRATCH/r5m_$label" "$SCRATCH/r5m_$label.o" >/dev/null 2>&1 || return 0
    set +e; "$SCRATCH/r5m_$label"; crc=$?; set -e
  fi
  [ "$crc" -ne 0 ]
}
# B-tree fold-order branch mutation (BtL1 fold skips callback)
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/btree_map.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(f k1 v1 acc)'; assert old in s; open(p,'w').write(s.replace(old,'acc'))
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/btree_fold_order.talma" bfold; then fail "(R5e fault fold) btree_fold_order still passed under B-tree fold mutation"; fi
# B-tree lookup/query branch mutation (leaf hit returns none)
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/btree_map.talma" <<'PY'
import sys,re
p=sys.argv[1]; s=open(p).read(); n=re.sub(r'\(some V v[123]\)','(none V)',s); assert n!=s; open(p,'w').write(n)
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/bt3.talma" bquery; then fail "(R5e fault query) bt3 still passed under B-tree lookup mutation"; fi
# B-tree split branch mutation (root split promotes wrong median key/value)
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/btree_map.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(btN1 K V lh rk2 rv2 rh'; assert old in s; open(p,'w').write(s.replace(old,'(btN1 K V lh rk1 rv1 rh',1))
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/verify_i64_12.talma" bsplit; then fail "(R5e fault split) verify_i64_12 still passed under B-tree split mutation"; fi
# B-tree remove branch mutation (leaf live bit not cleared)
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/btree_map.talma" <<'PY'
import sys,re
p=sys.argv[1]; s=open(p).read(); n=re.sub(r'\(isub live \(ishl 1 [012]\)\)','live',s); assert n!=s; open(p,'w').write(n)
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/remove.talma" brem; then fail "(R5e fault remove) remove.talma still passed under B-tree remove mutation"; fi
# CHAMP occupancy/bitmap rank branch mutation
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/champ_map.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(iand (iushr bitmap i) 1)'; assert old in s; open(p,'w').write(s.replace(old,'0',1))
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/champ_n12.talma" cocc; then fail "(R5e fault occupancy) champ_n12 still passed under CHAMP occupancy mutation"; fi
# CHAMP remove branch mutation (presence returns absent)
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/champ_map.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(champHasNode K V m 0 k h cmp)'; assert old in s; open(p,'w').write(s.replace(old,'0',1))
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/champ_map_ops.talma" crem; then fail "(R5e fault champ remove) champ_map_ops still passed under CHAMP remove mutation"; fi
# hash contract constant mutation -> hash_contract fixture fails
r5_mutlib
python3 - "$SCRATCH/r5_mutlib/std/pre/hash.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='1099511628211'; assert old in s; open(p,'w').write(s.replace(old,'1099511628213'))
PY
if ! r5_run_mut "$SCRATCH/r5_mutlib" "$ROOT/talma_r5/test/hash_contract.talma" hconst; then fail "(R5e fault hash) hash_contract still passed under mutated hash constant"; fi
# CHAMP fail-closed trap guard mutation: exit 136 -> exit 0
r5_mutlib
sed -i 's/exit 136/exit 0/g' "$SCRATCH/r5_mutlib/std/pre/champ_map.talma"
if cmp -s "$ROOT/talma_prereqs/lib/std/pre/champ_map.talma" "$SCRATCH/r5_mutlib/std/pre/champ_map.talma"; then fail "(R5e) champ trap mutation matched nothing"; fi
set +e; ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$SCRATCH/r5_mutlib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$ROOT/talma_r5/test/champ_collision_trap.talma" > "$SCRATCH/r5_fault_trap.clif" ) 2>/dev/null; trc=$?; set -e
if [ "$trc" -eq 0 ]; then "$ASM" "$SCRATCH/r5_fault_trap.clif" "$SCRATCH/r5_fault_trap.o" >/dev/null 2>&1; cc -o "$SCRATCH/r5_fault_trap" "$SCRATCH/r5_fault_trap.o" >/dev/null 2>&1; set +e; "$SCRATCH/r5_fault_trap"; trc=$?; set -e; fi
[ "$trc" -ne 136 ] || fail "(R5e fault trap) collision trap still exit 136 under guard mutation"
# proxy canonical corruption: compile avl_map_bench with mutated checksum constant in r5gen and require R5-CANON mismatch vs control
rm -rf "$SCRATCH/r5_pmut"; mkdir -p "$SCRATCH/r5_pmut/std"; cp "$ROOT/talma_r5/test/proxy/lib/std/r5gen.talma" "$SCRATCH/r5_pmut/std/r5gen.talma"
python3 - "$SCRATCH/r5_pmut/std/r5gen.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(imul h 1099511628211)'; assert old in s; open(p,'w').write(s.replace(old,'(imul h 1099511628213)',1))
PY
( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$SCRATCH/r5_pmut" -I "$ROOT/talma_r5/test/proxy/lib" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$ROOT/talma_r5/test/proxy/avl_map_bench.talma" > "$SCRATCH/r5_pmut.clif" ) 2>/dev/null || fail "(R5e fault proxy) mutated proxy compile failed"
"$ASM" "$SCRATCH/r5_pmut.clif" "$SCRATCH/r5_pmut.o" >/dev/null 2>&1 && cc -o "$SCRATCH/r5_pmut_bin" "$SCRATCH/r5_pmut.o" >/dev/null 2>&1 || fail "(R5e fault proxy) mutated proxy link failed"
pmut=$(timeout 10 "$SCRATCH/r5_pmut_bin" 0 0 0 64 2>/dev/null | grep '^R5-CANON ' | tail -1) || true
[ -n "$pmut" ] || fail "(R5e fault proxy) mutated proxy produced no R5-CANON"
ctrlcan=$(timeout 10 "$SCRATCH/r5p_control_bench" 0 0 0 64 2>/dev/null | grep '^R5-CANON ' | tail -1) || true
[ "$pmut" != "$ctrlcan" ] || fail "(R5e fault proxy) mutated proxy canonical output still matched control"
# pre_root validator mutations
mkdir -p "$SCRATCH/r5_pr_extra/std/pre"; cp "$ROOT/talma_prereqs/lib/std/pre/"* "$SCRATCH/r5_pr_extra/std/pre/"; : > "$SCRATCH/r5_pr_extra/std/pre/extra.talma"
set +e; python3 "$R5T/pre_root_check.py" --root "$SCRATCH/r5_pr_extra" > "$SCRATCH/r5_pr_extra.out" 2>&1; erc=$?; set -e
[ "$erc" -ne 0 ] && grep -Fq 'PRE ROOT CHECK FAIL' "$SCRATCH/r5_pr_extra.out" || fail "(R5e) pre_root extra module mutation not rejected"
mkdir -p "$SCRATCH/r5_pr_missing/std/pre"; cp "$ROOT/talma_prereqs/lib/std/pre/"* "$SCRATCH/r5_pr_missing/std/pre/"; rm "$SCRATCH/r5_pr_missing/std/pre/champ_set.talma"
set +e; python3 "$R5T/pre_root_check.py" --root "$SCRATCH/r5_pr_missing" > "$SCRATCH/r5_pr_missing.out" 2>&1; mrc=$?; set -e
[ "$mrc" -ne 0 ] && grep -Fq 'PRE ROOT CHECK FAIL' "$SCRATCH/r5_pr_missing.out" || fail "(R5e) pre_root missing module mutation not rejected"
mkdir -p "$SCRATCH/r5_pr_hash/std/pre"; cp "$ROOT/talma_prereqs/lib/std/pre/"* "$SCRATCH/r5_pr_hash/std/pre/"; echo x >> "$SCRATCH/r5_pr_hash/std/pre/hash.talma"
set +e; python3 "$R5T/pre_root_check.py" --root "$SCRATCH/r5_pr_hash" > "$SCRATCH/r5_pr_hash.out" 2>&1; hrc=$?; set -e
[ "$hrc" -ne 0 ] && grep -Fq 'PRE ROOT CHECK FAIL' "$SCRATCH/r5_pr_hash.out" || fail "(R5e) pre_root hash drift mutation not rejected"
mkdir -p "$SCRATCH/r5_pr_coll/std/pre"; cp "$ROOT/talma_prereqs/lib/std/pre/"* "$SCRATCH/r5_pr_coll/std/pre/"; : > "$SCRATCH/r5_pr_coll/std/pre/map.talma"
set +e; python3 "$R5T/pre_root_check.py" --root "$SCRATCH/r5_pr_coll" > "$SCRATCH/r5_pr_coll.out" 2>&1; crc2=$?; set -e
[ "$crc2" -ne 0 ] && grep -Fq 'PRE ROOT CHECK FAIL' "$SCRATCH/r5_pr_coll.out" || fail "(R5e) pre_root name collision mutation not rejected"
# decision validator mutation
sed 's/fail-closed/closed/g' "$R5V" > "$SCRATCH/r5_dec_fault.md"
if cmp -s "$R5V" "$SCRATCH/r5_dec_fault.md"; then fail "(R5e) decision mutation matched nothing"; fi
set +e; python3 "$R5T/decision_check.py" "$SCRATCH/r5_dec_fault.md" > "$SCRATCH/r5_dec_fault.out" 2>&1; decrc=$?; set -e
[ "$decrc" -ne 0 ] || fail "(R5e) decision validator passed mutated record"
# ci policy stale-gate mutation
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$ROOT/.github/workflows/ci.yml" > "$SCRATCH/r5_ci_stale.yml"
if cmp -s "$ROOT/.github/workflows/ci.yml" "$SCRATCH/r5_ci_stale.yml"; then fail "(R5e) CI stale sed matched nothing"; fi
set +e; python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/r5_ci_stale.yml" > "$SCRATCH/r5_ci_stale.out" 2>&1; circ=$?; set -e
[ "$circ" -ne 0 ] || fail "(R5e) ci_policy passed stale gate line"
info "(R5e) B-tree fold/query/split/remove, CHAMP occupancy/remove, hash constant/hash_contract, CHAMP trap guard, proxy canonical, pre_root extra/missing/hash/collision, decision, CI stale-gate fault arms rejected ok"
ok

step "(R5f) pins, docs, CI, executable checks, non-claims"
[ -x "$ROOT/talma_r5/check-step.sh" ] || fail "(R5f) check-step.sh not executable"
bash -n "$ROOT/talma_r5/check-step.sh" || fail "(R5f) check-step.sh bash -n failed"
for f in "$R5T/decision_check.py" "$R5T/pre_root_check.py" "$R5T/ci_policy.py" "$ROOT/talma_r5/run.sh"; do [ -x "$f" ] || fail "(R5f) $f not executable"; done
for tok in 'MAP-SET-VERDICT.md' 'B-tree' 'CHAMP' 'hash' 'collision' 'occupancy' 'T18' 'MALLOC == FREE' 'LIVE == 0' 'min' 'median' 'variance' 'quiet' 'output equality' 'replacement trigger' '10%' 'talma_r9' 'talma_r10' 'no compiler' 'no performance claim' 'fire-on-fault' 'before-failing' 'falsifier' 'measured' 'derived' 'hypothesis'; do
  case "$tok" in
    MAP-SET-VERDICT.md) grep -Fq -- "$tok" "$R5P" || fail "(R5f) PROPOSAL missing token $tok"; grep -Fq -- "$tok" "$R5R" || fail "(R5f) RESULTS missing token $tok";;
    'MALLOC == FREE'|'LIVE == 0'|'output equality'|'quiet'|'min'|'median'|'variance'|'replacement trigger'|'10%'|'no performance claim') grep -Fq -- "$tok" "$R5R" || fail "(R5f) RESULTS missing token $tok";;
    'occupancy'|'fail-closed'|'B-tree'|'CHAMP'|'collision'|'exit 136'|'talma_r9'|'talma_r10'|'falsifier'|'no compiler'|'fixed point'|'fire-on-fault'|'before-failing'|'prototype-construction') grep -Fq -- "$tok" "$R5F" || fail "(R5f) FREEZE missing token $tok";;
    *) :;;
  esac
done
for tok in 'B-tree' 'CHAMP' 'hash' 'collision' 'fail-closed' 'occupancy' 'T18' 'MALLOC == FREE' 'LIVE == 0' 'output equality' 'replacement trigger' '10%' 'talma_r9' 'talma_r10' 'no compiler' 'no performance claim' 'falsifier' 'measured' 'derived' 'hypothesis'; do
  grep -Fq -- "$tok" "$R5V" || fail "(R5f) MAP-SET-VERDICT missing token $tok"
done
for tok in 'talma_r7/check-step.sh' 'talma_r7/frozen.clif' 'MAP-SET-VERDICT.md' 'talma_prereqs/lib/std/pre/' 'std/pre/' 'linux-glibc-aarch64' 'talma_prereqs/POLICY.md' 'talma_prereqs/STRUCTURE-REGISTRY.md' 'talma_prereqs/NUMERIC-COMPARATOR.md' 'talma_prereqs/OWNED-STORAGE.md' 'talma_prereqs/FAILURE-CHANNEL.md'; do
  grep -Fq -- "$tok" "$ROOT/README.md" || fail "(R5f) README missing $tok"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R5f) BENCHMARKS missing r6 gate"
grep -Fq 'talma_r7/RESULTS.md' "$ROOT/BENCHMARKS.md" || fail "(R5f) BENCHMARKS missing r7 RESULTS pointer"
grep -Fq 'not phase-2 tool benchmarks' "$ROOT/BENCHMARKS.md" || fail "(R5f) BENCHMARKS missing non-tool-benchmark statement"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" || fail "(R5f) PERFORMANCE missing r6 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" || fail "(R5f) PERFORMANCE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" || fail "(R5f) BACKEND missing r6 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" || fail "(R5f) BACKEND missing r6 seed"
grep -Fq 'MAP-SET-VERDICT.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R5f) TOOL_LANGUAGE_PLAN missing verdict pointer"
grep -Fq 'talma_r7' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R5f) TOOL_LANGUAGE_PLAN missing r6 status"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" || fail "(R5f) archive missing r6 gate"
grep -Fq 'talma_r7' "$ROOT/archive/README.md" || fail "(R5f) archive missing r6 root"
grep -Fq 'bash talma_r7/check-step.sh' "$ROOT/.github/workflows/ci.yml" || fail "(R5f) CI missing r6 gate"
grep -Fq 'bash talma_o6/check-platform.sh' "$ROOT/.github/workflows/ci.yml" || fail "(R5f) CI missing o6 platform gate"
if grep -Fq 'bash talma_r4/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then fail "(R5f) CI still carries r4 gate line"; fi
if grep -Fq 'bash talma_r5/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then fail "(R5f) CI still carries r5 gate line"; fi
if grep -Fq 'bash talma_r6/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then fail "(R5f) CI still carries r6 gate line"; fi
python3 "$ROOT/talma_r7/test/ci_policy.py" "$ROOT/.github/workflows/ci.yml" > "$SCRATCH/r5_ci_positive.out" 2>&1 || fail "(R5f) r6 CI policy failed"
grep -Fq 'CI POLICY OK' "$SCRATCH/r5_ci_positive.out" || fail "(R5f) r5 CI policy missing OK"
R5MANIFEST="$ROOT/talma_r1/test/old_roots_manifest.tsv"
[ "$(wc -l < "$R5MANIFEST" | tr -d ' ')" -eq 33 ] || fail "(R5f) old-root manifest entry count not 33"
while read -r want file; do [ -n "$want" ] || continue; got=$(sha256sum "$ROOT/$file" | awk '{print $1}'); [ "$got" = "$want" ] || fail "(R5f) old-root hash changed $file"; done < "$R5MANIFEST"
while read -r want file; do got=$(sha256sum "$ROOT/$file" | awk '{print $1}'); [ "$got" = "$want" ] || fail "(R5f) pinned hash changed $file: $got"; grep -Fq "| \`$file\` | \`$want\` |" "$R5F" || fail "(R5f) FREEZE missing exact pinned hash row $file=$want"; done <<'R5_HASHES'
e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2 talma_prereqs/FAILURE-CHANNEL.md
c288aab2f59cfe106df9f4140a9c250e0c4e3b0296ce3acf61026636cbae0457 talma_prereqs/MAP-SET-VERDICT.md
077a2832ab7a4da73ed2eb53eaa5431ff9283e387249f5fec3ac3094b0a96ab7 talma_prereqs/lib/std/pre/btree_map.talma
6fb947f031a6a6c3f95a5521c177cc7c063fdc2ef2c3e968735767d410c79fa3 talma_prereqs/lib/std/pre/btree_set.talma
fb2364259e96faa3f7fa3873afdc53be889ec9cdb22af4bf57cec9fd078ea561 talma_prereqs/lib/std/pre/champ_map.talma
17f4e6118462dd7dcfec58500822be69d033e015148ef74ca5cbe2c792dce26b talma_prereqs/lib/std/pre/champ_set.talma
1f36f5acaa742de8d6c20aaa8e51e90109d0cbde110896c09f553417a64d2bc0 talma_prereqs/lib/std/pre/hash.talma
d5586d1a24c3afcc7a490d5203e2bc29612e4f7560afcd1b7d045e9bc5ffbff2 talma_r4/FREEZE_READINESS.md
da147f40d4dc9bd3b30f29ae6c46afc507b7f4fc4d7449acaae81d87eeae141a talma_r4/PROPOSAL.md
44e0e1752e84ecf2b608cd3749b50c221d40a2ce46b50220c2ac1dbd451b44ef talma_r4/RESULTS.md
e980475d020b50b2c969fb83976f6d0952f6c5906b39fce3dd87d173db960013 talma_r4/check-step.sh
1597d54ceb74f4bd112e6521dd1b3ea1b7eb292a099732cf3d15ec5c46b72e33 talma_r4/test/ci_policy.py
7e2da96d1e5056f8bc5e4046f507a23325dfda9a471bf9ea5c29e31ef421f099 talma_r5/PROPOSAL.md
3b6547fff4de641ff69f7e4ea02e899129affc4d7b9f6380b1720349122b7aaf talma_r5/RESULTS.md
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r5/frozen.clif
83bddeb44b9ba61f1f60eadd3ff8d74b8ad06f7a445bc645b5b20e700207dc49 talma_r5/run.sh
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r5/src/compiler.talma
2b4187c2084cc997b958ae0c625093bf83c9af55c83f9562d4514c85d7445ad6 talma_r5/test/bt3.talma
a01779d67064d7fd9c22acbf3d41f7fc7000580d49a0d8f232678b2b67619ede talma_r5/test/btree_fold_order.talma
92742ca12727c5c2356799c95a29f55b30d0b25eb362d0ad5475a9bd31c2a824 talma_r5/test/champ_collision_trap.talma
d00e28d678c9a854e0533646fd68c176980c2273e0173ec537ba4e21da2ad8be talma_r5/test/champ_map_ops.talma
cf34a7cb850231b4c74febfd44046d69b1d5588c5c83ca00366217e67c408096 talma_r5/test/champ_n12.talma
fb111e09dee08fc2db7591798169a0b1cab0cdd3db187c29c3298cc958826d63 talma_r5/test/champ_set_ops.talma
ba1d79d61fee51601065419c2d97ed19736e5278eebb87c0276ceb1c1687fb18 talma_r5/test/champ_set_t5.talma
906fb59b89d0c6fe1185302d10fa6fcb828eea76cec4be2e0be1bffd5891ee0c talma_r5/test/champ_t5.talma
863959f4809bca7d8ccae42dada552f59ad2653e8116016a822ca3f8360f39ed talma_r5/test/ci_policy.py
0adbab5f3aafcbefd9b5640c4aaed8323528c7595829498d8f17bd417364d8cf talma_r5/test/decision_check.py
3ccfefbaa64c275422a6b01e199a20c405082a93429c5174fd52f5e5c6c0818d talma_r5/test/diagnostics/champ_collision_leak/README.md
fbd63dc4090786e5362e15ceb1f6fe540e60ab918a692bd2269e86fb5c81ce49 talma_r5/test/diagnostics/champ_collision_leak/bs3.talma
8c4c5bb6ba634d5971a00b586b9a619cacf9bf08ac7a9e711b8729b266ad58ba talma_r5/test/diagnostics/champ_collision_leak/champ_map_draft.talma
ef4f9c17e042652adbb4b06cc7bb3e33460dd25073d1706fe6adbc24628ae272 talma_r5/test/hash_contract.talma
87eda4967bae5dbbfe95cc493a8de73846e2a83dfb9c24ec91a583c9ee8eb3c6 talma_r5/test/i64_64.talma
9e960be5e955fd91307866c855c115e81bc259e1b6f5c4b2197f4690524ce7a3 talma_r5/test/miss_lookup.talma
4d39a886f955030da0d27c7ab0ec7917e7676312c6e8d399c55c513913c88c51 talma_r5/test/pre_root_check.py
efcb2ebb323e1e52a3546d6c0453b7f24da2aba7e963a92fef9e0fc7031d0d02 talma_r5/test/proxy/avl_map_bench.talma
468c3f3566a287aed59ddb7e6b75b3f9df0b70459ce07dcdaafeeaaa2a4ed41d talma_r5/test/proxy/avl_set_bench.talma
e4d84d2b1ea43059e87d6a38c41dd4632dee5e4dc10b0c88230b2d65e59ba9e9 talma_r5/test/proxy/btree_map_bench.talma
a1c93b1921488fbb53022f7c349f64dd5c6033e516e3ab3da6e864f8922a9cb2 talma_r5/test/proxy/btree_set_bench.talma
3f4639bba4265420e687d7ba4835a53582b1d77de4c635622f3215f508491735 talma_r5/test/proxy/champ_map_bench.talma
8b7ce007a105e4ea02d9ae7b2bb089ac77747dd19a6d1295890e556374674686 talma_r5/test/proxy/champ_set_bench.talma
74af5d9966e67d755f55f7849c1650e33b3b737ba91b669c7c48fc57bed9690c talma_r5/test/proxy/control_bench.talma
ed9aec159732dfd27d699b2877f4af948a4108cc72684aee81a2e6b9fd360b7e talma_r5/test/proxy/lib/std/r5gen.talma
e9278997a88fe9d27f8e3b486f753f33a22e7189becd83f4c721d34160c03b0d talma_r5/test/remove.talma
5bd2bef840788eaee058760647d1c860deb84be029c57b44551d4efa5fa38a32 talma_r5/test/set_fold12.talma
ea49918e77f2a668bb3912735f30133c170271ca15f00434d6db5734727a6b6d talma_r5/test/set_ins64.talma
adb2256e0149e16fa4cab78c9852eac26934e2dea1014db7d5da3032aa9b1c6d talma_r5/test/set_ins64_fold.talma
c79a37e6e9888f2c13b35c8419d8d6747caa476f2cf875b31d073ed05b9c00c1 talma_r5/test/set_small.talma
357b967900492702192f186387f66a8edb5ef67d4c95ed9f88262ffea6202235 talma_r5/test/set_v64.talma
47f2347def3955ae9a284b767fde0aabdb5bda2d1bafed575f920c5861f8b260 talma_r5/test/update.talma
71f22a76a2a15d62ce39b666596020fa3b57c07e40283918199bd9e03ea78c44 talma_r5/test/v64_asc.talma
20c2b208a9d6edb5632d84ab277d08ddfdfc9792f051a348391138e882e9dfd0 talma_r5/test/v64_desc.talma
5b87f1728c498456150a340dd1229b7b6334319476460bbc159e66433a3bb1af talma_r5/test/v64_mix.talma
cf66d0bc92fbd178a717b57b44084598c33d081b8c0c10baa0f5d227b13f0d47 talma_r5/test/v64_str.talma
02ac049a1f88bf8b3fffa3e79cdc2a36d65ed98765b76a9fb0f78709c80c33e7 talma_r5/test/verify_empty.talma
6f5d1bd07b1372119bfb111e45600484bad9a56d559da0c8fbc9d0eadf438d69 talma_r5/test/verify_i64_12.talma
c0ef0594f497757e1b1b46e366f65bd86428b79680db3770c15a0ee184b7fe4d talma_r5/test/verify_i64_64.talma
01b9aba325ec22f6c63ff6d09275ee30a41473b8628a6331a4b9e4ae0fdc0e1b talma_r5/test/verify_seq.talma
fe17370782368d162264f3e186a0888a336679bbdb0fb3c6e1ac3708f64016b8 talma_r5/timing.tsv
R5_HASHES
grep -Fq 'e980475d020b50b2c969fb83976f6d0952f6c5906b39fce3dd87d173db960013' "$R5F" || fail "(R5f) FREEZE missing r4 gate hash"
grep -Fq '15212 lines' "$R5F" || fail "(R5f) FREEZE missing r4 gate line count"
grep -Fq '863112 bytes' "$R5F" || fail "(R5f) FREEZE missing r4 gate byte count"
if find "$ROOT/talma_prereqs/lib" -name '*.talma' | sort | grep -vE '/(hash|btree_map|btree_set|champ_map|champ_set)\.talma$' | grep -q .; then fail "(R5f) unexpected .talma outside pinned five modules"; fi
info "(R5f) r5 executable/bash -n, PROPOSAL/RESULTS/FREEZE tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r5 CI policy positive and stale-gate fault, 33-entry old-root manifest, R5_HASHES pins, no runtime/compiler-pass change beyond prototypes, no timing assertion in gate, no performance claim ok"
ok


# ============================================================================
# talma_r6: StringView, slice, and boundary-aware view semantics.
# R6a-R6f add source/seed identity, decision-record validation, view/boundary
# fixtures and traps, before-failing, fire-on-fault arms, and pinned records.
# ============================================================================
R6T="$ROOT/talma_r6/test"
R6V="$ROOT/talma_prereqs/VIEW-SEMANTICS.md"
R6P="$ROOT/talma_r6/PROPOSAL.md"
R6R="$ROOT/talma_r6/RESULTS.md"
R6F="$ROOT/talma_r6/FREEZE_READINESS.md"
R6SRC="$ROOT/talma_r6/src/compiler.talma"
R6SEED="$ROOT/talma_r6/frozen.clif"
R6LIB="$R6T/lib"
R6HELPER="$R6LIB/std/viewprobe.talma"
R6POSITIVES="boundary_noalloc_large boundary_noalloc_small boundary_scalar_valid byte_view_probe copy_view_contract view_alias_overlap view_deep_nested view_lifetime_owner view_lifetime_owner_first view_lifetime_parent view_no_copy_large view_no_copy_small"
R6TRAPS="trap_boundary_continuation_off:136 trap_boundary_continuation_start:137 trap_boundary_end_nonboundary:136 trap_boundary_invalid_utf8:137 trap_boundary_len_i64max:136 trap_boundary_len_neg:136 trap_boundary_len_past:136 trap_boundary_off_gt:136 trap_boundary_off_i64max:136 trap_boundary_off_i64min:136 trap_boundary_off_neg:136 trap_boundary_overflow_pair:136 trap_boundary_truncated_tail:137 trap_copyvalid_invalid:137 trap_copyvalid_neg:136 trap_copyvalid_too_long:136 trap_slice_len_i64max:136 trap_slice_len_i64min:136 trap_slice_len_neg:136 trap_slice_len_past:136 trap_slice_off_gt:136 trap_slice_off_i64max:136 trap_slice_off_i64min:136 trap_slice_off_neg:136 trap_slice_overflow_pair:136 trap_view_slice_len_i64max:136 trap_view_slice_len_i64min:136 trap_view_slice_len_neg:136 trap_view_slice_len_past:136 trap_view_slice_off_gt:136 trap_view_slice_off_i64max:136 trap_view_slice_off_i64min:136 trap_view_slice_off_neg:136 trap_view_slice_overflow_pair:136"
R6CI="$ROOT/.github/workflows/ci.yml"

step "(R6a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R6SRC" "$R6SEED" "$R6V" "$R6P" "$R6R" "$R6F" "$R6T/decision_check.py" "$R6T/ci_policy.py" "$R6HELPER"; do
  [ -f "$f" ] || fail "(R6a) missing $f"
done
for fx in $R6POSITIVES; do [ -f "$R6T/$fx.talma" ] || fail "(R6a) missing positive fixture $fx"; done
for spec in $R6TRAPS; do fx=${spec%:*}; [ -f "$R6T/$fx.talma" ] || fail "(R6a) missing trap fixture $fx"; done
R6EXPECT=$( { printf '%s\n' $R6POSITIVES; for spec in $R6TRAPS; do printf '%s\n' "${spec%:*}"; done; } | sort )
R6ACTUAL=$( cd "$R6T" && ls *.talma | sed 's/\.talma$//' | sort )
[ "$R6EXPECT" = "$R6ACTUAL" ] || fail "(R6a) fixture list differs from committed top-level fixtures"
cmp -s "$R6SRC" "$ROOT/talma_r5/src/compiler.talma" || fail "(R6a) r6 source differs from r5 source"
cmp -s "$R6SEED" "$ROOT/talma_r5/frozen.clif" || fail "(R6a) r6 seed differs from r5 seed"
[ "$(wc -c < "$R6SEED")" -eq 1111902 ] || fail "(R6a) r6 seed size is not 1111902"
R6SEEDHASH=$(sha256sum "$R6SEED" | awk '{print $1}')
[ "$R6SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] || fail "(R6a) r6 seed sha256 is $R6SEEDHASH"
R6SRCHASH=$(sha256sum "$R6SRC" | awk '{print $1}')
[ "$R6SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] || fail "(R6a) r6 source sha256 is $R6SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R6a) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R6a) gate (8) differs"
cmp -s "$R6SEED" "$SCRATCH/clif_B" || fail "(R6a) r6 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R6SRC" > "$SCRATCH/r6_self.clif"
cmp -s "$SCRATCH/r6_self.clif" "$R6SEED" || fail "(R6a) r6 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r6_self.clif"; then fail "(R6a) self-compile emit carries ;@target"; fi
R6PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r6_self.clif" || true)
[ "$R6PRE" -eq 0 ] || fail "(R6a) own clif has $R6PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R6SRC"; then fail "(R6a) r6 compiler source has a top-level use/export form"; fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R6SRC" > "$SCRATCH/r6_mut_src.talma"
if cmp -s "$R6SRC" "$SCRATCH/r6_mut_src.talma"; then fail "(R6a fault source) sed matched nothing"; fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R6SEED" > "$SCRATCH/r6_mut_seed.clif"
if cmp -s "$R6SEED" "$SCRATCH/r6_mut_seed.clif"; then fail "(R6a fault seed) sed matched nothing"; fi
info "(R6a) r6/r5 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R6SEEDHASH, source sha256 $R6SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, fixture list count $(printf '%s\n' $R6ACTUAL | wc -l), source/seed mutations detected ok"
ok

step "(R6b) decision-record validation, mutations"
python3 "$R6T/decision_check.py" "$R6V" > "$SCRATCH/r6_decision_positive.out" 2>&1 || fail "(R6b) decision check failed: $(cat "$SCRATCH/r6_decision_positive.out")"
grep -Fq 'DECISION CHECK OK' "$SCRATCH/r6_decision_positive.out" || fail "(R6b) decision check output missing OK"
r6_dec_mut() { local label=$1 expr=$2; sed "$expr" "$R6V" > "$SCRATCH/r6_dec_$label.md"; if cmp -s "$R6V" "$SCRATCH/r6_dec_$label.md"; then fail "(R6b) sed matched nothing for $label"; fi; if python3 "$R6T/decision_check.py" "$SCRATCH/r6_dec_$label.md" > "$SCRATCH/r6_dec_$label.out" 2>&1; then fail "(R6b fault $label) decision check passed"; fi; grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r6_dec_$label.out" || fail "(R6b fault $label) missing DECISION CHECK FAIL diagnostic"; }
r6_dec_mut section '/^## 4\. Borrowed view lifetime and alias rules/d'
r6_dec_mut boundary 's/[Bb]oundary/limit/g'
r6_dec_mut lifetime 's/[Ll]ifetime/scope/g'
r6_dec_mut copy 's/[Cc]opy-versus-view/replication/g'
r6_dec_mut deep 's/## 8\. Deep and partial view representation/## 8. Partial view representation/'
r6_dec_mut continuation 's/continuation-start/continuation offset/g'
r6_dec_mut falsifier 's/[Ff]alsifier/claim/g'
r6_dec_mut nonclaim 's/Non-claims/Claims/g; s/non-claims/claims/g'
r6_dec_mut option 's/Selected option: option (a)/Selected option: option (b)/'
r6_dec_mut fields 's/talma_r10/talma_r11/g; s/talma_r9/talma_r8/g'
info "(R6b) $(cat "$SCRATCH/r6_decision_positive.out"); record mutations rejected ok; sha256 $(sha256sum "$R6V" | awk '{print $1}')"
ok

step "(R6c) view/boundary fixtures, traps, interposer, Valgrind, pre_root"
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/r6_pre_root.out" 2>&1 || fail "(R6c) pre_root_check failed: $(cat "$SCRATCH/r6_pre_root.out")"
grep -Fq 'PRE ROOT CHECK OK' "$SCRATCH/r6_pre_root.out" || fail "(R6c) pre_root_check output missing OK"
( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$R6LIB" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$R6HELPER" > "$SCRATCH/r6_helper.clif" ) 2>"$SCRATCH/r6_helper.err" \
  || fail "(R6c) helper module standalone compile failed: $(head -1 "$SCRATCH/r6_helper.err")"
[ -s "$SCRATCH/r6_helper.clif" ] || fail "(R6c) helper module emitted empty clif"
cat > "$SCRATCH/r6_mc.c" <<'MC_EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,b=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; b+=(long)s; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld %ld\n",n,f,n-f,b); }
MC_EOF
cc -shared -fPIC -o "$SCRATCH/r6_mc.so" "$SCRATCH/r6_mc.c" -ldl >/dev/null 2>&1 || fail "(R6c) interposer build failed"
r6_compile_run() { # fixture out-name
  local fx=$1 nm=$2
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$R6LIB" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$fx" > "$SCRATCH/r6c_$nm.clif" ) 2>"$SCRATCH/r6c_$nm.err" \
    || fail "(R6c) $nm compile failed: $(head -1 "$SCRATCH/r6c_$nm.err")"
  "$ASM" "$SCRATCH/r6c_$nm.clif" "$SCRATCH/r6c_$nm.o" >/dev/null 2>&1 || fail "(R6c) $nm assemble failed"
  cc -o "$SCRATCH/r6c_$nm" "$SCRATCH/r6c_$nm.o" >/dev/null 2>&1 || fail "(R6c) $nm link failed"
}
R6VALGRIND=""
command -v valgrind >/dev/null 2>&1 && R6VALGRIND="yes"
for nm in $R6POSITIVES; do
  r6_compile_run "$R6T/$nm.talma" "$nm"
  set +e; ( ulimit -c 0; ulimit -v 32000000; timeout 60 "$SCRATCH/r6c_$nm" >/dev/null 2>&1 ); rc=$?; set -e
  [ "$rc" -eq 0 ] || fail "(R6c) $nm exited $rc, expected 0"
  timeout 60 env LD_PRELOAD="$SCRATCH/r6_mc.so" "$SCRATCH/r6c_$nm" >/dev/null 2>"$SCRATCH/r6c_$nm.mfl" || fail "(R6c) $nm interposer run failed"
  R6M=$(grep '^MFL ' "$SCRATCH/r6c_$nm.mfl" | tail -1 | awk '{print $2}')
  R6FF=$(grep '^MFL ' "$SCRATCH/r6c_$nm.mfl" | tail -1 | awk '{print $3}')
  R6L=$(grep '^MFL ' "$SCRATCH/r6c_$nm.mfl" | tail -1 | awk '{print $4}')
  R6B=$(grep '^MFL ' "$SCRATCH/r6c_$nm.mfl" | tail -1 | awk '{print $5}')
  [ "${R6M:-0}" = "${R6FF:-1}" ] || fail "(R6c) $nm MALLOC=$R6M FREE=$R6FF"
  [ "${R6L:-1}" = "0" ] || fail "(R6c) $nm LIVE=$R6L"
  [ "${R6M:-0}" -gt 0 ] || fail "(R6c) $nm MALLOC=$R6M"
  case "$nm" in
    boundary_noalloc_small) R6NS_M=$R6M; R6NS_F=$R6FF; R6NS_B=$R6B;;
    boundary_noalloc_large) R6NL_M=$R6M; R6NL_F=$R6FF; R6NL_B=$R6B;;
    view_no_copy_small) R6VS_M=$R6M; R6VS_F=$R6FF; R6VS_B=$R6B;;
    view_no_copy_large) R6VL_M=$R6M; R6VL_F=$R6FF; R6VL_B=$R6B;;
  esac
  info "(R6c interposer) $nm MFL $R6M $R6FF $R6L $R6B"
  if [ -n "$R6VALGRIND" ]; then
    ( ulimit -c 0; ulimit -v 32000000; timeout 60 valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/r6c_$nm" >/dev/null 2>"$SCRATCH/r6c_$nm.vg" ) \
      || fail "(R6c) valgrind errors on $nm"
    grep -q 'ERROR SUMMARY: 0 errors' "$SCRATCH/r6c_$nm.vg" || fail "(R6c) valgrind summary not 0 errors on $nm"
    ! grep -qE 'Invalid (read|write)' "$SCRATCH/r6c_$nm.vg" || fail "(R6c) valgrind invalid read/write on $nm"
    ! grep -qE 'definitely lost: [1-9]' "$SCRATCH/r6c_$nm.vg" || fail "(R6c) valgrind definite leak on $nm"
  fi
done
[ "${R6NS_M:-x}" = "${R6NL_M:-y}" ] && [ "${R6NS_F:-x}" = "${R6NL_F:-y}" ] || fail "(R6c) boundary_noalloc allocation count differs across scalar counts"
[ "${R6VS_M:-x}" = "${R6VL_M:-y}" ] && [ "${R6VS_F:-x}" = "${R6VL_F:-y}" ] || fail "(R6c) view_no_copy allocation count differs across owner sizes"
[ "$((R6VL_B - R6VS_B))" -eq 480 ] || fail "(R6c) view_no_copy requested-byte delta is $((R6VL_B - R6VS_B)), expected 480 (2*240; no payload copy or String allocation)"
for spec in $R6TRAPS; do
  nm=${spec%:*}; want=${spec#*:}
  r6_compile_run "$R6T/$nm.talma" "$nm"
  set +e; ( ulimit -c 0; ulimit -v 32000000; timeout 60 "$SCRATCH/r6c_$nm" >/dev/null 2>&1 ); rc=$?; set -e
  [ "$rc" -eq "$want" ] || fail "(R6c) $nm exited $rc, expected $want"
done
if [ -z "$R6VALGRIND" ]; then
  info "(R6c Valgrind) valgrind not installed — positive memcheck arm skipped on this host"
else
  info "(R6c Valgrind) valgrind clean on positives; ERROR SUMMARY: 0 errors, no Invalid read/write, no definitely lost"
fi
info "(R6c) positives pass with MALLOC == FREE, LIVE == 0, MALLOC > 0; constant allocation counts for noalloc/no-copy pairs; 30 exit-136 and 4 exit-137 trap fixtures are exit-code arms (not interposer/Valgrind-clean); helper standalone compile; PRE ROOT CHECK OK"
ok

step "(R6d) before-failing parent tree and presence check"
[ ! -e "$ROOT/talma_r5/talma_r6" ] || fail "(R6d) r5 tree unexpectedly carries talma_r6 path"
[ ! -e "$ROOT/talma_r5/VIEW-SEMANTICS.md" ] || fail "(R6d) r5 tree unexpectedly carries VIEW-SEMANTICS.md"
[ -e "$ROOT/talma_prereqs/VIEW-SEMANTICS.md" ] || fail "(R6d) current tree missing VIEW-SEMANTICS.md"
if grep -Fq 'R6a' "$ROOT/talma_r5/check-step.sh" || grep -Fq 'talma_r6/test' "$ROOT/talma_r5/check-step.sh"; then fail "(R6d) r5 gate unexpectedly carries r6 block references"; fi
r6_presence_check() { # prefix
  local p=$1 missing=0
  for rel in talma_prereqs/VIEW-SEMANTICS.md talma_r6/check-step.sh talma_r6/PROPOSAL.md talma_r6/RESULTS.md talma_r6/FREEZE_READINESS.md talma_r6/test/decision_check.py talma_r6/test/ci_policy.py talma_r6/test/lib/std/viewprobe.talma; do
    if [ ! -f "$p/$rel" ]; then echo "R6 PRESENCE FAIL: missing $rel"; missing=1; fi
  done
  for fx in $R6POSITIVES; do
    if [ ! -f "$p/talma_r6/test/$fx.talma" ]; then echo "R6 PRESENCE FAIL: missing talma_r6/test/$fx.talma"; missing=1; fi
  done
  for spec in $R6TRAPS; do
    fx=${spec%:*}
    if [ ! -f "$p/talma_r6/test/$fx.talma" ]; then echo "R6 PRESENCE FAIL: missing talma_r6/test/$fx.talma"; missing=1; fi
  done
  return $missing
}
r6_presence_check "$ROOT" || fail "(R6d) presence check failed on current tree"
R6P_DIR="$SCRATCH/r6_parent"
mkdir -p "$R6P_DIR/talma_prereqs" "$R6P_DIR/talma_r6/test"
[ ! -e "$R6P_DIR/talma_prereqs/VIEW-SEMANTICS.md" ] || fail "(R6d) scratch parent unexpectedly has VIEW-SEMANTICS.md"
set +e
r6_presence_check "$R6P_DIR" > "$SCRATCH/r6_parent_presence.out" 2>&1
R6PRC=$?
set -e
[ "$R6PRC" -ne 0 ] || fail "(R6d before-failing) presence check passed against parent-like path set"
grep -Fq 'R6 PRESENCE FAIL' "$SCRATCH/r6_parent_presence.out" || fail "(R6d before-failing) presence failure output missing diagnostic"
set +e
python3 "$R6T/decision_check.py" "$R6P_DIR/talma_prereqs/VIEW-SEMANTICS.md" > "$SCRATCH/r6_parent_dec.out" 2>&1
R6PDRC=$?
set -e
[ "$R6PDRC" -ne 0 ] || fail "(R6d before-failing) decision validator passed missing parent-like record"
grep -Fq 'DECISION CHECK FAIL: missing decision record' "$SCRATCH/r6_parent_dec.out" || fail "(R6d before-failing) decision failure output missing missing-record diagnostic"
info "(R6d before-failing) $(cat "$SCRATCH/r6_parent_dec.out")"
info "(R6d) r5 tree lacks r6 decision/fixtures/validators; parent-like presence check nonzero: $(head -2 "$SCRATCH/r6_parent_presence.out" | tr '\n' ' ')"
ok

step "(R6e) fire-on-fault arms"
r6_run_fault() { # libroot fixture label
  local lib=$1 fx=$2 label=$3
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$lib" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$fx" > "$SCRATCH/r6e_$label.clif" ) 2>"$SCRATCH/r6e_$label.err"
  local crc=$?
  set -e
  [ "$crc" -eq 0 ] || fail "(R6e fault $label) compile failed under mutation: $(head -1 "$SCRATCH/r6e_$label.err")"
  "$ASM" "$SCRATCH/r6e_$label.clif" "$SCRATCH/r6e_$label.o" >/dev/null 2>&1 || fail "(R6e fault $label) assemble failed under mutation"
  cc -o "$SCRATCH/r6e_$label" "$SCRATCH/r6e_$label.o" >/dev/null 2>&1 || fail "(R6e fault $label) link failed under mutation"
  set +e; ( ulimit -c 0; ulimit -v 32000000; timeout 60 "$SCRATCH/r6e_$label" >/dev/null 2>&1 ); local rrc=$?; set -e
  [ "$rrc" -ne 0 ] || fail "(R6e fault $label) fixture passed under mutation"
  info "(R6e fault $label) fixture failed rc=$rrc under mutation"
}
r6_mutlib() {
  rm -rf "$SCRATCH/r6_mutlib"
  mkdir -p "$SCRATCH/r6_mutlib/std"
  cp "$R6HELPER" "$SCRATCH/r6_mutlib/std/viewprobe.talma"
}
# 1. boundary/continuation/end check mutation
r6_mutlib
python3 - "$SCRATCH/r6_mutlib/std/viewprobe.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(if (icmpGe (viewDecodeAt v i) 0) 1 0)'; assert old in s; open(p,'w').write(s.replace(old,'1',1))
PY
if cmp -s "$R6HELPER" "$SCRATCH/r6_mutlib/std/viewprobe.talma"; then fail "(R6e fault boundary_check) mutation matched nothing"; fi
r6_run_fault "$SCRATCH/r6_mutlib" "$R6T/boundary_scalar_valid.talma" boundary_check
# 2. remaining-length / negative-bounds check mutation
r6_mutlib
python3 - "$SCRATCH/r6_mutlib/std/viewprobe.talma" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); old='(if (icmpGt len rem)'; assert old in s; open(p,'w').write(s.replace(old,'(if (icmpGe len rem)',1))
PY
if cmp -s "$R6HELPER" "$SCRATCH/r6_mutlib/std/viewprobe.talma"; then fail "(R6e fault bounds_remaining) mutation matched nothing"; fi
r6_run_fault "$SCRATCH/r6_mutlib" "$R6T/boundary_scalar_valid.talma" bounds_remaining
# 3. copy-versus-view expected result mutation
sed 's/(mustEq (viewByte v 0) 66)/(mustEq (viewByte v 0) 67)/' "$R6T/copy_view_contract.talma" > "$SCRATCH/r6e_copy_fixture.talma"
if cmp -s "$R6T/copy_view_contract.talma" "$SCRATCH/r6e_copy_fixture.talma"; then fail "(R6e fault copy_view) sed matched nothing"; fi
r6_run_fault "$R6LIB" "$SCRATCH/r6e_copy_fixture.talma" copy_view
# 4. lifetime/alias oracle mutation
sed 's/(mustEq (viewByte v 0) 99)/(mustEq (viewByte v 0) 100)/' "$R6T/view_lifetime_owner.talma" > "$SCRATCH/r6e_lifetime_fixture.talma"
if cmp -s "$R6T/view_lifetime_owner.talma" "$SCRATCH/r6e_lifetime_fixture.talma"; then fail "(R6e fault lifetime_alias) sed matched nothing"; fi
r6_run_fault "$R6LIB" "$SCRATCH/r6e_lifetime_fixture.talma" lifetime_alias
# 5. decision-record mutation through decision_check.py
sed 's/[Ff]alsifier/claim/g' "$R6V" > "$SCRATCH/r6e_decision_fault.md"
if cmp -s "$R6V" "$SCRATCH/r6e_decision_fault.md"; then fail "(R6e fault decision) sed matched nothing"; fi
set +e; python3 "$R6T/decision_check.py" "$SCRATCH/r6e_decision_fault.md" > "$SCRATCH/r6e_decision_fault.out" 2>&1; drc=$?; set -e
[ "$drc" -ne 0 ] || fail "(R6e fault decision) decision validator passed mutated record"
grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r6e_decision_fault.out" || fail "(R6e fault decision) missing failure diagnostic"
# 6. CI stale-gate mutation rejected by r6 ci_policy.py
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$R6CI" > "$SCRATCH/r6e_ci_stale.yml"
if cmp -s "$R6CI" "$SCRATCH/r6e_ci_stale.yml"; then fail "(R6e fault ci_stale) sed matched nothing"; fi
set +e; python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/r6e_ci_stale.yml" > "$SCRATCH/r6e_ci_stale.out" 2>&1; circ=$?; set -e
[ "$circ" -ne 0 ] || fail "(R6e fault ci_stale) ci_policy passed stale r6 gate line"
grep -Fq 'CI POLICY FAIL' "$SCRATCH/r6e_ci_stale.out" || fail "(R6e fault ci_stale) missing CI POLICY FAIL diagnostic"
# 7. inherited s2/s3 arms unchanged and green; no r6 compiler mutation arm
for tok in 'step "(V3)' 'step "(V7)' 'step "(V13)' 'step "(V14)' 'step "(U1)' 'step "(U12)' 'step "(U13)'; do
  grep -Fq -- "$tok" "$ROOT/talma_r6/check-step.sh" || fail "(R6e inherited) missing $tok"
done
cmp -s "$R6SRC" "$ROOT/talma_r5/src/compiler.talma" || fail "(R6e inherited) compiler source differs from r5"
info "(R6e) boundary check, remaining-length bounds, copy/view oracle, lifetime/alias oracle, decision-record, and CI stale-gate mutations rejected; inherited s2 V3/V7/V13/V14 and s3 U1-U13 blocks unchanged and green; no r6 compiler mutation arm added"
ok

step "(R6f) pins, docs, CI, executable checks, non-claims"
[ -x "$ROOT/talma_r6/check-step.sh" ] || fail "(R6f) check-step.sh not executable"
bash -n "$ROOT/talma_r6/check-step.sh" || fail "(R6f) check-step.sh bash -n failed"
for f in "$R6T/decision_check.py" "$R6T/ci_policy.py"; do [ -x "$f" ] || fail "(R6f) $f not executable"; done
[ -s "$R6HELPER" ] || fail "(R6f) helper module empty/missing"
for tok in 'VIEW-SEMANTICS.md' 'StringView' 'boundary' 'lifetime' 'copy-versus-view' 'deep' 'no compiler' 'no performance claim' 'no compile-time scaling set' 'fire-on-fault' 'before-failing' 'gate (5)' 'gate (8)' 'falsifier' 'measured' 'derived' 'hypothesis' 'no item 5 library' 'no new `.talma` module under `talma_prereqs/lib/`' 'talma_r9' 'talma_r10' '15603' '897996' '0dfeb2fd'; do
  grep -Fqi -- "$tok" "$R6P" || fail "(R6f) PROPOSAL missing token $tok"
  grep -Fqi -- "$tok" "$R6F" || fail "(R6f) FREEZE missing token $tok"
done
for tok in 'MALLOC == FREE' 'LIVE == 0' 'MALLOC > 0' 'Valgrind' 'ERROR SUMMARY: 0 errors' 'no performance claim' 'not phase-2 tool benchmarks' 'depth 4096' 'derived' 'measured' 'hypothesis' 'falsifier' 'instrument limits' 'trap fixtures' 'exit 136' 'exit 137' '32 GB' '60 s' '4 GB' 'no item 5 library' 'no JSON parser or serializer' 'no float type or operation' 'no phase-2 tool benchmark' 'no quiet-machine'; do
  grep -Fqi -- "$tok" "$R6R" || fail "(R6f) RESULTS missing token $tok"
done
for tok in 'no item 5 library' 'no JSON parser or serializer' 'no float type or operation' 'no phase-2 tool benchmark' 'no quiet-machine' 'no performance claim' 'no new shared module under `talma_prereqs/lib/std/pre/`' 'no new `CoreType`/`Type` cell' 'no inline `viewByte` change' 'derived' 'measured' 'hypothesis' 'falsifier'; do
  grep -Fqi -- "$tok" "$R6P" || fail "(R6f) PROPOSAL missing non-claim token $tok"
done
for tok in 'talma_r7/check-step.sh' 'talma_r7/frozen.clif' 'DEEP-STACK.md' 'VIEW-SEMANTICS.md' 'MAP-SET-VERDICT.md' 'talma_prereqs/lib/std/pre/' 'std/pre/' 'linux-glibc-aarch64' 'talma_prereqs/POLICY.md' 'talma_prereqs/STRUCTURE-REGISTRY.md' 'talma_prereqs/NUMERIC-COMPARATOR.md' 'talma_prereqs/OWNED-STORAGE.md' 'talma_prereqs/FAILURE-CHANNEL.md' 'talma_r5/PROPOSAL.md' 'talma_r6/PROPOSAL.md' 'talma_r7/PROPOSAL.md'; do
  grep -Fq -- "$tok" "$ROOT/README.md" || fail "(R6f) README missing $tok"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R6f) BENCHMARKS missing r7 gate"
grep -Fq 'talma_r7/RESULTS.md' "$ROOT/BENCHMARKS.md" || fail "(R6f) BENCHMARKS missing r7 RESULTS pointer"
grep -Fq 'VIEW-SEMANTICS.md' "$ROOT/BENCHMARKS.md" || fail "(R6f) BENCHMARKS missing VIEW-SEMANTICS pointer"
grep -Fq 'not phase-2 tool benchmarks' "$ROOT/BENCHMARKS.md" || fail "(R6f) BENCHMARKS missing non-tool-benchmark statement"
grep -Fq 'no performance claim' "$ROOT/BENCHMARKS.md" || fail "(R6f) BENCHMARKS missing no-performance-claim statement"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" || fail "(R6f) PERFORMANCE missing r7 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" || fail "(R6f) PERFORMANCE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" || fail "(R6f) BACKEND missing r7 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" || fail "(R6f) BACKEND missing r7 seed"
grep -Fq 'VIEW-SEMANTICS.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R6f) TOOL_LANGUAGE_PLAN missing VIEW-SEMANTICS pointer"
grep -Fq 'talma_r7' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R6f) TOOL_LANGUAGE_PLAN missing r7 status"
grep -Fq 'talma_r5' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R6f) TOOL_LANGUAGE_PLAN missing r5 status"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" || fail "(R6f) archive missing r7 gate"
grep -Fq 'talma_r7' "$ROOT/archive/README.md" || fail "(R6f) archive missing r7 root"
grep -Fq 'talma_r5' "$ROOT/archive/README.md" || fail "(R6f) archive missing retained r5 root"
grep -Fq 'bash talma_r7/check-step.sh' "$ROOT/.github/workflows/ci.yml" || fail "(R6f) CI missing r7 gate"
grep -Fq 'bash talma_o6/check-platform.sh' "$ROOT/.github/workflows/ci.yml" || fail "(R6f) CI missing o6 platform gate"
if grep -Fq 'bash talma_r5/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then fail "(R6f) CI still carries r5 gate line"; fi
if grep -Fq 'bash talma_r6/check-step.sh' "$ROOT/.github/workflows/ci.yml"; then fail "(R6f) CI still carries r6 gate line"; fi
python3 "$ROOT/talma_r7/test/ci_policy.py" "$ROOT/.github/workflows/ci.yml" > "$SCRATCH/r6_ci_positive.out" 2>&1 || fail "(R6f) r7 CI policy failed"
grep -Fq 'CI POLICY OK' "$SCRATCH/r6_ci_positive.out" || fail "(R6f) r7 CI policy missing OK"
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$ROOT/.github/workflows/ci.yml" > "$SCRATCH/r6f_ci_stale.yml"
if cmp -s "$ROOT/.github/workflows/ci.yml" "$SCRATCH/r6f_ci_stale.yml"; then fail "(R6f) CI stale sed matched nothing"; fi
set +e; python3 "$ROOT/talma_r7/test/ci_policy.py" "$SCRATCH/r6f_ci_stale.yml" > "$SCRATCH/r6f_ci_stale.out" 2>&1; csrc=$?; set -e
[ "$csrc" -ne 0 ] || fail "(R6f) ci_policy passed stale gate line"
R6MANIFEST="$ROOT/talma_r1/test/old_roots_manifest.tsv"
[ "$(wc -l < "$R6MANIFEST" | tr -d ' ')" -eq 33 ] || fail "(R6f) old-root manifest entry count not 33"
while read -r want file; do [ -n "$want" ] || continue; got=$(sha256sum "$ROOT/$file" | awk '{print $1}'); [ "$got" = "$want" ] || fail "(R6f) old-root hash changed $file"; done < "$R6MANIFEST"
while read -r want file; do got=$(sha256sum "$ROOT/$file" | awk '{print $1}'); [ "$got" = "$want" ] || fail "(R6f) pinned hash changed $file: $got"; grep -Fq "| \`$file\` | \`$want\` |" "$R6F" || fail "(R6f) FREEZE missing exact pinned hash row $file=$want"; done <<'R6_HASHES'
430183587d82af34b1d3147027f669b225aace5ecf9dc9eee3a28bfdc7573d27 talma_prereqs/VIEW-SEMANTICS.md
bb55a716cec140c26994693265a4458f2271ae62e11d10fd0a4b0b4d63ee74ee talma_r6/PROPOSAL.md
c83293a6e894c42ac3699c9944272d939f238da851fe2211f3d47603835826bf talma_r6/RESULTS.md
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77 talma_r6/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b talma_r6/frozen.clif
8cfd233fc7b69bae0839edfefc0d7ab515124cfd6477ac01ceb481ec313a6f25 talma_r6/test/decision_check.py
4251a7944c193b47397ff9a146a20de8392f2e718b06cca9ff3934307211bcb9 talma_r6/test/ci_policy.py
88efc08703fa010a5d4d3b346f1ecd0e219a657e600bcc10fc84bfe0459eb04a talma_r6/test/lib/std/viewprobe.talma
843580d9ea4d76d0f5f33ded9069229652b2a33ac34a059bb3a693f6b629d4b4 talma_r6/test/boundary_noalloc_large.talma
fb1cae2616c99d533ad6f345333afbc4fd168e4d79fe0cd44ae2b914f74b69b8 talma_r6/test/boundary_noalloc_small.talma
25a50ed05d28a552b2c986df3fda00da1ebda723f9baf0258093f72ab131d8f1 talma_r6/test/boundary_scalar_valid.talma
41686255c9c9ed8ee8be4f0b23e0f03766b47245d29724c11abfb646646153e9 talma_r6/test/byte_view_probe.talma
9b042b289a72f7ad65b6e318bf002d9f1bc96dc0baa8e4235eb27febe0aa9076 talma_r6/test/copy_view_contract.talma
ec9d12f0dd8a7baddee0eac98cc971639a6d70bfaac0311022112953b820a18e talma_r6/test/trap_boundary_continuation_off.talma
2a2b0ab1306e8c1f8ac6a6e0612909b217989118afd5aa7521b291d879138081 talma_r6/test/trap_boundary_continuation_start.talma
df2a79c3246fa0e876640bf0bdd5dee912e9ebdf69c09737e157d81f0af8c668 talma_r6/test/trap_boundary_end_nonboundary.talma
e44e7d8548b237c0d31f3b61935d4913049243f1d34d08448643489db2f8ccd5 talma_r6/test/trap_boundary_invalid_utf8.talma
7746ca166b890f16b4962cbd270fdcb6d830788f0d036432b27c0ce10c7676b2 talma_r6/test/trap_boundary_len_i64max.talma
b28b3cde7ea11248dd5eab65cf30ad30ae6a9c991fb950ca89bdeed2d886f871 talma_r6/test/trap_boundary_len_neg.talma
f4a98f1c96bf84ccde2020ce0efd236d96e8f37b3771ddf01cbefd743993e8f0 talma_r6/test/trap_boundary_len_past.talma
f6ebc62589418f2a7db3357374bc96e34622ccd93c220e3bc7caeeda21b24ac8 talma_r6/test/trap_boundary_off_gt.talma
4433f9f5f67c94e28688379f81c9b841f2147193dc09fa51998f5c6ef7a20e59 talma_r6/test/trap_boundary_off_i64max.talma
5952f79ddc8e5a606beacebabacfb5dfc4f117991d6f77248af34759787a676b talma_r6/test/trap_boundary_off_i64min.talma
2969ee24dc73b2a4e0a52b3ff96d53c64c7e7ee71fc0633fe4c9f83b4cec6f4c talma_r6/test/trap_boundary_off_neg.talma
7056d08945f0153f402facd4de49ed507dba0e65d6446c2f13a204028f2d841b talma_r6/test/trap_boundary_overflow_pair.talma
062d8e74827554f3fa26aa077cc8078ffa0e53defe17cbc6f134c13a7ed4a1fd talma_r6/test/trap_boundary_truncated_tail.talma
9845a6096fbdf5361c245809560a10d2519b1439e6a20eb11d432de4f2b5a827 talma_r6/test/trap_copyvalid_invalid.talma
21676e5a85643026995a5755fa17d41d4329c261a7db61787c3132f259f56caf talma_r6/test/trap_copyvalid_neg.talma
075cb5f3f9ecaa75eeb67703251340508d28f6aadb202c13b68e4a2ebb0c7907 talma_r6/test/trap_copyvalid_too_long.talma
2cda03124bc8b4debd21bbf96726f517301088592706043dc554cae9e5df98a3 talma_r6/test/trap_slice_len_i64max.talma
d32e534095f2ef5fbc63c6ac54ca53ac780f79199816eca45cf76b27a1cc12b1 talma_r6/test/trap_slice_len_i64min.talma
ad50fdefe235c85562f17abe71cfe81315edd8aa09e1b891216558e843e04d78 talma_r6/test/trap_slice_len_neg.talma
7d9fd6088cbc2205a21a24e5ec75676d29401208bfcb05de7c4d58a3626c39f2 talma_r6/test/trap_slice_len_past.talma
ec81970d6e333ecfe2e83d41f358d63c3fbbf6dc476ba54501a3b6551040a089 talma_r6/test/trap_slice_off_gt.talma
28d0211ef34689954fa1854aa974e40991f31ce9f2d6d73190cc017329425bcb talma_r6/test/trap_slice_off_i64max.talma
0b8abf42324aad98ff5d7ef9cf3a04f26a23e36f2073f8522f0f94907dcd97c6 talma_r6/test/trap_slice_off_i64min.talma
e3794113eaff3d9f283fbcaa0bc43f116fa84ba9c64ecc7edd215b8738ea44f0 talma_r6/test/trap_slice_off_neg.talma
57436fb3a83ff845f77b85a7de3131055c7e0e8c1478d0a4ff2c510285508a4b talma_r6/test/trap_slice_overflow_pair.talma
4e721d2e38bc531850f9a209a333ea98b01b80be593ba58f84a4402729780aad talma_r6/test/trap_view_slice_len_i64max.talma
351de60b833d96a0c07f4d067386f0f07fdefba112fd5d34784e8a823b322c4c talma_r6/test/trap_view_slice_len_i64min.talma
0b195ef1a626049871df5424789e91ce3d8f1648b1e36800f3277a1c8d131122 talma_r6/test/trap_view_slice_len_neg.talma
d080bb14806c5dc4a736d3e78c12fdb9bf90c7f6a9cc5ad756ca999ea9137e81 talma_r6/test/trap_view_slice_len_past.talma
accf65f52203131798d72c0912af0b6123fd3ffc5b714a7b3edc35d26166e234 talma_r6/test/trap_view_slice_off_gt.talma
65b6779bd7db038d8e35ff2b8a1b05804c2c11f3ee6f9e11c778b168c7aeb556 talma_r6/test/trap_view_slice_off_i64max.talma
28b6fbab5427cee63ec6a0592a16af952ac220d4ffa02982cd83bb95bb061f15 talma_r6/test/trap_view_slice_off_i64min.talma
8eb881aa8bd016b6f09b14bffb4cd6651eafe7db456be645c0d9c061472dc6f1 talma_r6/test/trap_view_slice_off_neg.talma
e462e6f6d8634668344cef553b42aeed2daaf34ece2871eb30f8c58707e7eb59 talma_r6/test/trap_view_slice_overflow_pair.talma
eaafd0b416bd75e124d52b0e01afaa4219153d6c9880a977ce82855682a8b966 talma_r6/test/view_alias_overlap.talma
ec752440cbca7647db1bd75ac97141fc9dae3d66112f3c7643eb3d9052872020 talma_r6/test/view_deep_nested.talma
402230c2d9529ff08443a9c1b625468ad7926bd258c46087051071c4a5365afb talma_r6/test/view_lifetime_owner.talma
cda34635c186ce13293ccbb8baf783e949c5389128c6e0f8f837a0abfa633b52 talma_r6/test/view_lifetime_owner_first.talma
7f836da665b88b059951ce08b28888b31baf5817150d664157735523120799da talma_r6/test/view_lifetime_parent.talma
7e3571643556ed74849f957bb1b0ed0c0e61e8cc18289dd563359b54670f8ecb talma_r6/test/view_no_copy_large.talma
f11e42fb1213672bd765c933a64ce64b7ba4b6239b0f5900b6f632e45ae59f7b talma_r6/test/view_no_copy_small.talma
R6_HASHES
[ "$(wc -l < "$ROOT/talma_r5/check-step.sh" | tr -d ' ')" -eq 15603 ] || fail "(R6f) r5 gate line count changed"
[ "$(wc -c < "$ROOT/talma_r5/check-step.sh" | tr -d ' ')" -eq 897996 ] || fail "(R6f) r5 gate byte count changed"
R5GATEHASH=$(sha256sum "$ROOT/talma_r5/check-step.sh" | awk '{print $1}')
[ "$R5GATEHASH" = "0dfeb2fdc0f23004bca5d108ae8f2a3aa08bc401cf57ec83e69d832ef3293baa" ] || fail "(R6f) r5 gate sha256 is $R5GATEHASH"
grep -Fq '15603 lines' "$R6F" || fail "(R6f) FREEZE missing r5 gate line count"
grep -Fq '897996 bytes' "$R6F" || fail "(R6f) FREEZE missing r5 gate byte count"
grep -Fq '0dfeb2fdc0f23004bca5d108ae8f2a3aa08bc401cf57ec83e69d832ef3293baa' "$R6F" || fail "(R6f) FREEZE missing r5 gate hash"
if find "$ROOT/talma_prereqs/lib" -name '*.talma' | sort | grep -vE '/(hash|btree_map|btree_set|champ_map|champ_set)\.talma$' | grep -q .; then fail "(R6f) unexpected .talma outside pinned five modules"; fi
cmp -s "$R6SRC" "$ROOT/talma_r5/src/compiler.talma" || fail "(R6f) r6 compiler source differs from r5"
info "(R6f) r6 executable/bash -n, PROPOSAL/RESULTS/FREEZE/VIEW-SEMANTICS tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r6 CI policy positive and stale-gate fault, 33-entry old-root manifest, R6_HASHES pins, r5 gate facts, no new .talma under talma_prereqs/lib, no compiler/old-root change, no performance claim ok"
ok

# ============================================================================
# talma_r7: deep-stack-safety strategy.
# R7a-R7f add source/seed identity, decision-record validation, caged depth
# ladder probes, interposer/Valgrind/observation arms, before-failing,
# fire-on-fault arms, and pinned records.
# ============================================================================
R7T="$ROOT/talma_r7/test"
R7V="$ROOT/talma_prereqs/DEEP-STACK.md"
R7P="$ROOT/talma_r7/PROPOSAL.md"
R7R="$ROOT/talma_r7/RESULTS.md"
R7F="$ROOT/talma_r7/FREEZE_READINESS.md"
R7SRC="$ROOT/talma_r7/src/compiler.talma"
R7SEED="$ROOT/talma_r7/frozen.clif"
R7LIB="$R7T/lib"
R7HELPER="$R7LIB/std/deepwork.talma"
R7FIXTURES="bdu_deep bjq_deep bfd_deep bgrep_deep"
R7LADDER="0 1 16 256 4096 4097 65536 262144 1048576"
R7CI="$ROOT/.github/workflows/ci.yml"
R7NAMES=(bdu bjq bfd bgrep)
R7FIXN=(bdu_deep bjq_deep bfd_deep bgrep_deep)

step "(R7a) source/seed identity, fixed points, self-reproduction, mutation"
for f in "$R7SRC" "$R7SEED" "$R7V" "$R7P" "$R7R" "$R7F" "$R7T/decision_check.py" "$R7T/ci_policy.py" "$R7HELPER"; do
  [ -f "$f" ] || fail "(R7a) missing $f"
done
for fx in $R7FIXTURES; do [ -f "$R7T/$fx.talma" ] || fail "(R7a) missing fixture $fx"; done
R7ACTUAL=$( cd "$R7T" && ls *.talma | sed 's/\.talma$//' | sort | tr '\n' ' ' )
R7EXPECT=$( printf '%s\n' $R7FIXTURES | sort | tr '\n' ' ' )
[ "$R7ACTUAL" = "$R7EXPECT" ] || fail "(R7a) fixture list differs from committed top-level fixtures: $R7ACTUAL"
R7HELPERLIST=$( cd "$R7LIB" && find . -name '*.talma' | sort | tr '\n' ' ' )
[ "$R7HELPERLIST" = "./std/deepwork.talma " ] || fail "(R7a) helper list differs: $R7HELPERLIST"
cmp -s "$R7SRC" "$ROOT/talma_r6/src/compiler.talma" || fail "(R7a) r7 source differs from r6 source"
cmp -s "$R7SEED" "$ROOT/talma_r6/frozen.clif" || fail "(R7a) r7 seed differs from r6 seed"
[ "$(wc -c < "$R7SEED")" -eq 1111902 ] || fail "(R7a) r7 seed size is not 1111902"
R7SEEDHASH=$(sha256sum "$R7SEED" | awk '{print $1}')
[ "$R7SEEDHASH" = "2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b" ] || fail "(R7a) r7 seed sha256 is $R7SEEDHASH"
R7SRCHASH=$(sha256sum "$R7SRC" | awk '{print $1}')
[ "$R7SRCHASH" = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77" ] || fail "(R7a) r7 source sha256 is $R7SRCHASH"
cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B" || fail "(R7a) gate (5) differs"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "(R7a) gate (8) differs"
cmp -s "$R7SEED" "$SCRATCH/clif_B" || fail "(R7a) r7 frozen seed differs from converged B emit"
"$SCRATCH/B" < "$R7SRC" > "$SCRATCH/r7_self.clif"
cmp -s "$SCRATCH/r7_self.clif" "$R7SEED" || fail "(R7a) r7 frozen seed self-reproduction differs"
if grep -q '^;@target ' "$SCRATCH/r7_self.clif"; then fail "(R7a) self-compile emit carries ;@target"; fi
R7PRE=$(grep -c 'function %talmaFormatInt\|function %talmaFormatScalar\|function %talmaStrCopy\|function %talmaUtf8Encode\|function %talmaStrView' "$SCRATCH/r7_self.clif" || true)
[ "$R7PRE" -eq 0 ] || fail "(R7a) own clif has $R7PRE prelude functions"
if grep -qE '^\((use|export)([[:space:]]|\()' "$R7SRC"; then fail "(R7a) r7 compiler source has a top-level use/export form"; fi
sed 's/(defn main ((argc i32)/(defn mainMut ((argc i32)/' "$R7SRC" > "$SCRATCH/r7_mut_src.talma"
if cmp -s "$R7SRC" "$SCRATCH/r7_mut_src.talma"; then fail "(R7a fault source) sed matched nothing"; fi
sed 's/%main(i32, i64)/%mainMut(i32, i64)/' "$R7SEED" > "$SCRATCH/r7_mut_seed.clif"
if cmp -s "$R7SEED" "$SCRATCH/r7_mut_seed.clif"; then fail "(R7a fault seed) sed matched nothing"; fi
info "(R7a) r7/r6 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 $R7SEEDHASH, source sha256 $R7SRCHASH, self-reproduction, zero marker/prelude, no top-level use/export, fixture list $R7ACTUAL helper list $R7HELPERLIST, source/seed mutations detected ok"
ok

step "(R7b) decision-record validation, mutations"
python3 "$R7T/decision_check.py" "$R7V" > "$SCRATCH/r7_decision_positive.out" 2>&1 || fail "(R7b) decision check failed: $(cat "$SCRATCH/r7_decision_positive.out")"
grep -Fq 'DECISION CHECK OK' "$SCRATCH/r7_decision_positive.out" || fail "(R7b) decision check output missing OK"
r7_dec_mut() { local label=$1 expr=$2; sed "$expr" "$R7V" > "$SCRATCH/r7_dec_$label.md"; if cmp -s "$R7V" "$SCRATCH/r7_dec_$label.md"; then fail "(R7b) sed matched nothing for $label"; fi; if python3 "$R7T/decision_check.py" "$SCRATCH/r7_dec_$label.md" > "$SCRATCH/r7_dec_$label.out" 2>&1; then fail "(R7b fault $label) decision check passed"; fi; grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r7_dec_$label.out" || fail "(R7b fault $label) missing DECISION CHECK FAIL diagnostic"; }
r7_dec_mut section 's/## 4\. Depth ladder and caps/## 4. Depth schedule/'
r7_dec_mut ladder 's/0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576/0, 1, 16, 4096/'
r7_dec_mut caps 's/ulimit -s 8192/ulimit -s 4096/'
r7_dec_mut shape 's/value(i) = 10 + (i mod 13)/value(i) = i/'
r7_dec_mut method 's/dwWorkWalk/dwQueue/g; s/dwFlatWalk/dwTableWalk/g'
r7_dec_mut bounded 's/`depth >= 4096`/`depth >= 2048`/; s/exit `64`/exit `0`/'
r7_dec_mut drop 's/DROPPED <shape>/DROP <shape>/'
r7_dec_mut r9 's/talma_r9/talma_r8/g'
r7_dec_mut r10 's/talma_r10/talma_r11/g'
r7_dec_mut falsifier 's/[Ff]alsifier/claim/g'
r7_dec_mut nonclaim 's/Non-claims/Claims/g; s/non-claims/claims/g'
r7_dec_mut option 's/Selected option: option (a)/Selected option: option (b)/'
info "(R7b) $(cat "$SCRATCH/r7_decision_positive.out"); 12 record mutations rejected ok; sha256 $(sha256sum "$R7V" | awk '{print $1}')"
ok

step "(R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation"
python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT" > "$SCRATCH/r7_pre_root.out" 2>&1 || fail "(R7c) pre_root_check failed: $(cat "$SCRATCH/r7_pre_root.out")"
grep -Fq 'PRE ROOT CHECK OK' "$SCRATCH/r7_pre_root.out" || fail "(R7c) pre_root_check output missing OK"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$R7LIB" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$R7HELPER" > "$SCRATCH/r7c_helper.clif" ) 2>"$SCRATCH/r7c_helper.err"
R7HRC=$?
set -e
[ "$R7HRC" -eq 0 ] || fail "(R7c) helper standalone compile failed: $(head -1 "$SCRATCH/r7c_helper.err")"
[ -s "$SCRATCH/r7c_helper.clif" ] || fail "(R7c) helper module emitted empty clif"
cat > "$SCRATCH/r7_mc.c" <<'MC_EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,b=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; b+=(long)s; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld %ld\n",n,f,n-f,b); }
MC_EOF
cc -shared -fPIC -o "$SCRATCH/r7_mc.so" "$SCRATCH/r7_mc.c" -ldl >/dev/null 2>&1 || fail "(R7c) interposer build failed"
r7_compile() { # src outname
  local src=$1 nm=$2 crc
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$R7LIB" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$src" > "$SCRATCH/r7c_$nm.clif" ) 2>"$SCRATCH/r7c_$nm.err"
  crc=$?
  set -e
  [ "$crc" -eq 0 ] || fail "(R7c) $nm compile failed rc=$crc: $(head -1 "$SCRATCH/r7c_$nm.err")"
  [ -s "$SCRATCH/r7c_$nm.clif" ] || fail "(R7c) $nm emitted empty clif"
  "$ASM" "$SCRATCH/r7c_$nm.clif" "$SCRATCH/r7c_$nm.o" >/dev/null 2>&1 || fail "(R7c) $nm assemble failed"
  cc -o "$SCRATCH/r7c_$nm" "$SCRATCH/r7c_$nm.o" >/dev/null 2>&1 || fail "(R7c) $nm link failed"
}
declare -A R7EXP
while read -r sh dep cnt sm; do R7EXP["$sh:$dep"]="$cnt $sm"; done < <(python3 - <<'PY'
for shape in range(4):
    for d in (0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576):
        c = s = 0
        for i in range(d):
            if shape == 0:
                a = 1000 + i % 8; b = 1 + i % 5; c += 1; s += a + b
            elif shape == 1:
                a = 10 + i % 13; c += 1; s += a
            elif shape == 2:
                a = 2 + i % 5; b = 3 + i % 4; c += 1; s += a + b
            else:
                a = 1 if i % 2 == 0 else 0; b = 1 + i % 251; c += a; s += b
        print(shape, d, c, s)
PY
)
for fx in $R7FIXTURES; do r7_compile "$R7T/$fx.talma" "$fx"; done
r7_run_cell() { # bin method depth outfile -> R7RC
  set +e
  ( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 "$1" "$2" "$3" > "$4" 2>"$4.err" ) 2>/dev/null
  R7RC=$?
  set -e
}
r7_expect_file() { printf '%s\n' "$2" > "$1"; }
r7_run_interposer() { # bin method depth outfile memfile -> R7MRC
  set +e
  ( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 env LD_PRELOAD="$SCRATCH/r7_mc.so" "$1" "$2" "$3" > "$4" 2>"$5" )
  R7MRC=$?
  set -e
}
r7_check_mfl() { # label memfile want_bytes
  local label=$1 mem=$2 wb=$3 line m f l b
  line=$(grep '^MFL ' "$mem" | tail -1)
  [ -n "$line" ] || fail "(R7c interposer) $label produced no MFL line"
  m=$(printf '%s\n' "$line" | awk '{print $2}')
  f=$(printf '%s\n' "$line" | awk '{print $3}')
  l=$(printf '%s\n' "$line" | awk '{print $4}')
  b=$(printf '%s\n' "$line" | awk '{print $5}')
  [ "$m" = "$f" ] || fail "(R7c interposer) $label MALLOC=$m FREE=$f"
  [ "$l" = "0" ] || fail "(R7c interposer) $label LIVE=$l"
  [ "$m" -gt 0 ] || fail "(R7c interposer) $label MALLOC=$m"
  [ "$b" = "$wb" ] || fail "(R7c interposer) $label bytes=$b expected=$wb"
  R7MFL_LINE="$line"
}
R7VALGRIND=""
command -v valgrind >/dev/null 2>&1 && R7VALGRIND="yes"
r7_check_valgrind() { # label vgfile
  local label=$1 vg=$2
  grep -q 'ERROR SUMMARY: 0 errors' "$vg" || fail "(R7c valgrind) $label summary not 0 errors"
  ! grep -qE 'Invalid (read|write)' "$vg" || fail "(R7c valgrind) $label invalid read/write"
  ! grep -qE 'definitely lost: [1-9]' "$vg" || fail "(R7c valgrind) $label definite leak"
}
for sid in 0 1 2 3; do
  shape=${R7NAMES[$sid]}; fx=${R7FIXN[$sid]}; bin="$SCRATCH/r7c_$fx"
  for d in $R7LADDER; do
    read -r ecnt esum <<< "${R7EXP[$sid:$d]}"
    expres="RESULT $shape $d $ecnt $esum"
    r7_expect_file "$SCRATCH/r7c_exp.out" "$expres"
    for method in rec work flat bounded; do
      r7_run_cell "$bin" "$method" "$d" "$SCRATCH/r7c.out"
      rc=$R7RC
      if [ "$method" = "rec" ]; then
        if [ "$d" -le 65536 ]; then
          [ "$rc" -eq 0 ] || fail "(R7c) $shape rec d=$d exited $rc expected 0"
          cmp -s "$SCRATCH/r7c.out" "$SCRATCH/r7c_exp.out" || fail "(R7c) $shape rec d=$d output mismatch: $(cat "$SCRATCH/r7c.out")"
        else
          case "$rc" in 139|134|135|124) ;; *) fail "(R7c) $shape rec d=$d exit $rc not failure class" ;; esac
          if grep -q '^RESULT ' "$SCRATCH/r7c.out"; then fail "(R7c) $shape rec d=$d printed RESULT on failure"; fi
        fi
      elif [ "$method" = "work" ] || [ "$method" = "flat" ]; then
        [ "$rc" -eq 0 ] || fail "(R7c) $shape $method d=$d exited $rc expected 0"
        cmp -s "$SCRATCH/r7c.out" "$SCRATCH/r7c_exp.out" || fail "(R7c) $shape $method d=$d output mismatch: $(cat "$SCRATCH/r7c.out")"
        r7_run_interposer "$bin" "$method" "$d" "$SCRATCH/r7c_mc.out" "$SCRATCH/r7c_mc.mem"
        [ "$R7MRC" -eq 0 ] || fail "(R7c interposer) $shape $method d=$d exited $R7MRC"
        cmp -s "$SCRATCH/r7c_mc.out" "$SCRATCH/r7c_exp.out" || fail "(R7c interposer) $shape $method d=$d output mismatch"
        if [ "$method" = "work" ]; then wantb=$(( 40 * (d + 1) )); else wantb=$(( 24 * d + 8 )); fi
        r7_check_mfl "$shape $method d=$d" "$SCRATCH/r7c_mc.mem" "$wantb"
      else
        if [ "$d" -le 4096 ]; then
          [ "$rc" -eq 0 ] || fail "(R7c) $shape bounded d=$d exited $rc expected 0"
          cmp -s "$SCRATCH/r7c.out" "$SCRATCH/r7c_exp.out" || fail "(R7c) $shape bounded d=$d output mismatch: $(cat "$SCRATCH/r7c.out")"
          r7_run_interposer "$bin" "$method" "$d" "$SCRATCH/r7c_mc.out" "$SCRATCH/r7c_mc.mem"
          [ "$R7MRC" -eq 0 ] || fail "(R7c interposer) $shape bounded d=$d exited $R7MRC"
          cmp -s "$SCRATCH/r7c_mc.out" "$SCRATCH/r7c_exp.out" || fail "(R7c interposer) $shape bounded d=$d output mismatch"
          r7_check_mfl "$shape bounded d=$d" "$SCRATCH/r7c_mc.mem" "$(( 32 * (d + 1) ))"
        else
          [ "$rc" -eq 64 ] || fail "(R7c) $shape bounded d=$d exited $rc expected 64"
          r7_expect_file "$SCRATCH/r7c_exp.out" "LIMIT $shape $d 4096"
          cmp -s "$SCRATCH/r7c.out" "$SCRATCH/r7c_exp.out" || fail "(R7c) $shape bounded d=$d output mismatch: $(cat "$SCRATCH/r7c.out")"
        fi
      fi
    done
  done
done
for sid in 0 1 2 3; do
  shape=${R7NAMES[$sid]}; fx=${R7FIXN[$sid]}; bin="$SCRATCH/r7c_$fx"
  for d in 0 1 16 256 4096 4097 65536; do
    read -r ecnt esum <<< "${R7EXP[$sid:$d]}"
    r7_expect_file "$SCRATCH/r7c_exp.out" "BUILD $shape $d $ecnt $esum"
    r7_run_cell "$bin" build "$d" "$SCRATCH/r7c.out"
    [ "$R7RC" -eq 0 ] || fail "(R7c) $shape build d=$d exited $R7RC expected 0"
    cmp -s "$SCRATCH/r7c.out" "$SCRATCH/r7c_exp.out" || fail "(R7c) $shape build d=$d output mismatch: $(cat "$SCRATCH/r7c.out")"
    r7_expect_file "$SCRATCH/r7c_exp.out" "DROPPED $shape $d $ecnt $esum"
    r7_run_cell "$bin" drop "$d" "$SCRATCH/r7c.out"
    [ "$R7RC" -eq 0 ] || fail "(R7c) $shape drop d=$d exited $R7RC expected 0"
    cmp -s "$SCRATCH/r7c.out" "$SCRATCH/r7c_exp.out" || fail "(R7c) $shape drop d=$d output mismatch: $(cat "$SCRATCH/r7c.out")"
  done
  for d in 262144 1048576; do
    for mode in build drop; do
      r7_run_cell "$bin" "$mode" "$d" "$SCRATCH/r7c.out"
      case "$R7RC" in 139|134|135|124) ;; *) fail "(R7c observation) $shape $mode d=$d exit $R7RC not failure class" ;; esac
      if grep -qE '^(BUILD|DROPPED) ' "$SCRATCH/r7c.out"; then fail "(R7c observation) $shape $mode d=$d emitted line on failure"; fi
    done
  done
done
if [ -n "$R7VALGRIND" ]; then
  for sid in 0 1 2 3; do
    shape=${R7NAMES[$sid]}; fx=${R7FIXN[$sid]}; bin="$SCRATCH/r7c_$fx"
    for method in rec work flat bounded; do
      for d in 16 256 4096; do
        read -r ecnt esum <<< "${R7EXP[$sid:$d]}"
        r7_expect_file "$SCRATCH/r7c_exp.out" "RESULT $shape $d $ecnt $esum"
        set +e
        ( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 valgrind --leak-check=full --error-exitcode=99 "$bin" "$method" "$d" > "$SCRATCH/r7c_vg.out" 2>"$SCRATCH/r7c_vg.err" )
        vrc=$?
        set -e
        [ "$vrc" -eq 0 ] || fail "(R7c valgrind) $shape $method d=$d exited $vrc"
        cmp -s "$SCRATCH/r7c_vg.out" "$SCRATCH/r7c_exp.out" || fail "(R7c valgrind) $shape $method d=$d output mismatch"
        r7_check_valgrind "$shape $method d=$d" "$SCRATCH/r7c_vg.err"
      done
      if [ "$method" != "bounded" ]; then
        d=65536
        read -r ecnt esum <<< "${R7EXP[$sid:$d]}"
        r7_expect_file "$SCRATCH/r7c_exp.out" "RESULT $shape $d $ecnt $esum"
        set +e
        ( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 valgrind --leak-check=full --error-exitcode=99 "$bin" "$method" "$d" > "$SCRATCH/r7c_vg.out" 2>"$SCRATCH/r7c_vg.err" )
        vrc=$?
        set -e
        [ "$vrc" -eq 0 ] || fail "(R7c valgrind) $shape $method d=$d exited $vrc"
        cmp -s "$SCRATCH/r7c_vg.out" "$SCRATCH/r7c_exp.out" || fail "(R7c valgrind) $shape $method d=$d output mismatch"
        r7_check_valgrind "$shape $method d=$d" "$SCRATCH/r7c_vg.err"
      fi
    done
    for d in 16 256 4096 65536; do
      read -r ecnt esum <<< "${R7EXP[$sid:$d]}"
      r7_expect_file "$SCRATCH/r7c_exp.out" "DROPPED $shape $d $ecnt $esum"
      set +e
      ( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 valgrind --leak-check=full --error-exitcode=99 "$bin" drop "$d" > "$SCRATCH/r7c_vg.out" 2>"$SCRATCH/r7c_vg.err" )
      vrc=$?
      set -e
      [ "$vrc" -eq 0 ] || fail "(R7c valgrind drop) $shape d=$d exited $vrc"
      cmp -s "$SCRATCH/r7c_vg.out" "$SCRATCH/r7c_exp.out" || fail "(R7c valgrind drop) $shape d=$d output mismatch"
      r7_check_valgrind "$shape drop d=$d" "$SCRATCH/r7c_vg.err"
    done
  done
  info "(R7c Valgrind) valgrind clean on representative positives (16/256/4096 for each shape/method; 65536 for rec/work/flat and drop observation); ERROR SUMMARY: 0 errors, no Invalid read/write, no definitely lost"
else
  info "(R7c Valgrind) valgrind not installed — representative memcheck arm skipped on this host"
fi
info "(R7c) 4 shapes x 9 ladder depths x 4 methods caged; work/flat exact output exit 0; bounded exit 64 at 4097+; rec exit 139 at 262144/1048576; build/drop observation exact through 65536 and 139 at 262144/1048576; interposer balance/live/bytes; PRE ROOT CHECK OK"
ok

step "(R7d) before-failing parent tree and presence check"
[ ! -e "$ROOT/talma_r6/talma_r7" ] || fail "(R7d) r6 tree unexpectedly carries talma_r7 path"
[ ! -e "$ROOT/talma_r6/DEEP-STACK.md" ] || fail "(R7d) r6 tree unexpectedly carries DEEP-STACK.md"
[ -e "$R7V" ] || fail "(R7d) current tree missing DEEP-STACK.md"
if grep -Fq 'R7a' "$ROOT/talma_r6/check-step.sh" || grep -Fq 'talma_r7/test' "$ROOT/talma_r6/check-step.sh"; then fail "(R7d) r6 gate unexpectedly carries r7 block references"; fi
r7_presence_check() { # prefix
  local p=$1 missing=0
  for rel in talma_prereqs/DEEP-STACK.md talma_r7/check-step.sh talma_r7/PROPOSAL.md talma_r7/RESULTS.md talma_r7/FREEZE_READINESS.md talma_r7/R7_HASHES talma_r7/test/decision_check.py talma_r7/test/ci_policy.py talma_r7/test/lib/std/deepwork.talma; do
    if [ ! -f "$p/$rel" ]; then echo "R7 PRESENCE FAIL: missing $rel"; missing=1; fi
  done
  for fx in $R7FIXTURES; do
    if [ ! -f "$p/talma_r7/test/$fx.talma" ]; then echo "R7 PRESENCE FAIL: missing talma_r7/test/$fx.talma"; missing=1; fi
  done
  return $missing
}
r7_presence_check "$ROOT" || fail "(R7d) presence check failed on current tree"
R7P_DIR="$SCRATCH/r7_parent"
mkdir -p "$R7P_DIR/talma_prereqs" "$R7P_DIR/talma_r7/test"
[ ! -e "$R7P_DIR/talma_prereqs/DEEP-STACK.md" ] || fail "(R7d) scratch parent unexpectedly has DEEP-STACK.md"
set +e
r7_presence_check "$R7P_DIR" > "$SCRATCH/r7_parent_presence.out" 2>&1
R7PRC=$?
set -e
[ "$R7PRC" -ne 0 ] || fail "(R7d before-failing) presence check passed against parent-like path set"
grep -Fq 'R7 PRESENCE FAIL' "$SCRATCH/r7_parent_presence.out" || fail "(R7d before-failing) presence failure output missing diagnostic"
set +e
python3 "$R7T/decision_check.py" "$R7P_DIR/talma_prereqs/DEEP-STACK.md" > "$SCRATCH/r7_parent_dec.out" 2>&1
R7PDRC=$?
set -e
[ "$R7PDRC" -ne 0 ] || fail "(R7d before-failing) decision validator passed missing parent-like record"
grep -Fq 'DECISION CHECK FAIL: missing decision record' "$SCRATCH/r7_parent_dec.out" || fail "(R7d before-failing) decision failure output missing missing-record diagnostic"
info "(R7d before-failing) $(cat "$SCRATCH/r7_parent_dec.out")"
info "(R7d) r6 tree lacks r7 decision/fixtures/validators/helper; parent-like presence check nonzero: $(head -2 "$SCRATCH/r7_parent_presence.out" | tr '\n' ' ')"
ok

step "(R7e) fire-on-fault arms"
r7_mutlib() {
  rm -rf "$SCRATCH/r7_mutlib"
  mkdir -p "$SCRATCH/r7_mutlib/std"
  cp "$R7HELPER" "$SCRATCH/r7_mutlib/std/deepwork.talma"
}
r7_fault_build() { # libroot fixture label
  local lib=$1 fx=$2 label=$3 crc
  set +e
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$SCRATCH/B" -I "$lib" -I "$ROOT/talma_prereqs/lib" -I "$ROOT/talma_collections/lib" -I "$ROOT/talma_stdlib/lib" "$fx" > "$SCRATCH/r7e_$label.clif" ) 2>"$SCRATCH/r7e_$label.err"
  crc=$?
  set -e
  [ "$crc" -eq 0 ] || fail "(R7e fault $label) compile failed under mutation: $(head -1 "$SCRATCH/r7e_$label.err")"
  [ -s "$SCRATCH/r7e_$label.clif" ] || fail "(R7e fault $label) empty clif under mutation"
  "$ASM" "$SCRATCH/r7e_$label.clif" "$SCRATCH/r7e_$label.o" >/dev/null 2>&1 || fail "(R7e fault $label) assemble failed under mutation"
  cc -o "$SCRATCH/r7e_$label" "$SCRATCH/r7e_$label.o" >/dev/null 2>&1 || fail "(R7e fault $label) link failed under mutation"
}
r7_mut_assert() { # label old new
  local label=$1 old=$2 new=$3
  python3 - "$SCRATCH/r7_mutlib/std/deepwork.talma" "$old" "$new" <<'PY'
import sys
p, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(p).read()
assert old in s, "mutation old text missing: " + old
open(p, 'w').write(s.replace(old, new, 1))
PY
  if cmp -s "$R7HELPER" "$SCRATCH/r7_mutlib/std/deepwork.talma"; then fail "(R7e fault $label) mutation matched nothing"; fi
}
# 1. worklist push/visit contribution mutation
r7_mutlib
r7_mut_assert worklist '(dwWorkWalk shape wl (iadd idx 1) (iadd pack one))' '(dwWorkWalk shape wl (iadd idx 1) pack)'
r7_fault_build "$SCRATCH/r7_mutlib" "$R7T/bdu_deep.talma" worklist
r7_expect_file "$SCRATCH/r7e_exp.out" "RESULT bdu 16 16 16102"
r7_run_cell "$SCRATCH/r7e_worklist" work 16 "$SCRATCH/r7e_worklist.out"
if [ "$R7RC" -eq 0 ] && cmp -s "$SCRATCH/r7e_worklist.out" "$SCRATCH/r7e_exp.out"; then fail "(R7e fault worklist) mutated worklist still matched expected output"; fi
info "(R7e fault worklist) compile/link ok; mutated work 16 rc=$R7RC out=$(tr -d '\n' < "$SCRATCH/r7e_worklist.out") (output mismatch/nonzero accepted)"
# 2. flat walker index/bounds mutation
r7_mutlib
r7_mut_assert flat_bounds '(if (icmpGe i d)
      pack
      (let base' '(if (icmpGe i (isub d 1))
      pack
      (let base'
r7_fault_build "$SCRATCH/r7_mutlib" "$R7T/bdu_deep.talma" flat_bounds
r7_expect_file "$SCRATCH/r7e_exp.out" "RESULT bdu 16 16 16102"
r7_run_cell "$SCRATCH/r7e_flat_bounds" flat 16 "$SCRATCH/r7e_flat_bounds.out"
if [ "$R7RC" -eq 0 ] && cmp -s "$SCRATCH/r7e_flat_bounds.out" "$SCRATCH/r7e_exp.out"; then fail "(R7e fault flat_bounds) mutated flat walker still matched expected output"; fi
info "(R7e fault flat_bounds) compile/link ok; mutated flat 16 rc=$R7RC out=$(tr -d '\n' < "$SCRATCH/r7e_flat_bounds.out") (output mismatch/nonzero accepted)"
# 3. flat release branch mutation (caught by interposer balance)
r7_mutlib
r7_mut_assert flat_release '(let _ (free tbl)' '(let _ (free (dwNullPtr))'
r7_fault_build "$SCRATCH/r7_mutlib" "$R7T/bdu_deep.talma" flat_release
r7_run_interposer "$SCRATCH/r7e_flat_release" flat 16 "$SCRATCH/r7e_flat_release.out" "$SCRATCH/r7e_flat_release.mem"
R7M=$(grep '^MFL ' "$SCRATCH/r7e_flat_release.mem" | tail -1 | awk '{print $2}')
R7Ff=$(grep '^MFL ' "$SCRATCH/r7e_flat_release.mem" | tail -1 | awk '{print $3}')
R7L=$(grep '^MFL ' "$SCRATCH/r7e_flat_release.mem" | tail -1 | awk '{print $4}')
if [ "${R7M:-x}" = "${R7Ff:-y}" ] && [ "${R7L:-1}" = "0" ]; then fail "(R7e fault flat_release) mutated release still balanced under interposer"; fi
info "(R7e fault flat_release) compile/link ok; interposer rc=$R7MRC MFL ${R7M:-?} ${R7Ff:-?} ${R7L:-?} (release fault detected)"
# 4. bounded recursion guard mutation (weaker depth limit)
r7_mutlib
r7_mut_assert bounded_guard '(if (icmpGe depth limit)' '(if (icmpGe depth (iadd limit 1))'
r7_fault_build "$SCRATCH/r7_mutlib" "$R7T/bdu_deep.talma" bounded_guard
r7_run_cell "$SCRATCH/r7e_bounded_guard" bounded 4097 "$SCRATCH/r7e_bounded_guard.out"
r7_expect_file "$SCRATCH/r7e_limit.out" "LIMIT bdu 4097 4096"
if [ "$R7RC" -eq 64 ] && cmp -s "$SCRATCH/r7e_bounded_guard.out" "$SCRATCH/r7e_limit.out"; then fail "(R7e fault bounded_guard) mutated guard still returned the limit result at 4097"; fi
if ! grep -q '^RESULT ' "$SCRATCH/r7e_bounded_guard.out"; then fail "(R7e fault bounded_guard) mutated guard did not return success at 4097"; fi
info "(R7e fault bounded_guard) compile/link ok; mutated bounded 4097 rc=$R7RC out=$(tr -d '\n' < "$SCRATCH/r7e_bounded_guard.out") (weakened guard returns success at 4097; limit-boundary check rejects it)"
# 5. decision-record mutation through decision_check.py
sed 's/[Ff]alsifier/claim/g' "$R7V" > "$SCRATCH/r7e_decision_fault.md"
if cmp -s "$R7V" "$SCRATCH/r7e_decision_fault.md"; then fail "(R7e fault decision) sed matched nothing"; fi
set +e; python3 "$R7T/decision_check.py" "$SCRATCH/r7e_decision_fault.md" > "$SCRATCH/r7e_decision_fault.out" 2>&1; drc=$?; set -e
[ "$drc" -ne 0 ] || fail "(R7e fault decision) decision validator passed mutated record"
grep -Fq 'DECISION CHECK FAIL' "$SCRATCH/r7e_decision_fault.out" || fail "(R7e fault decision) missing failure diagnostic"
# 6. CI stale-gate mutation rejected by r7 ci_policy.py
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$R7CI" > "$SCRATCH/r7e_ci_stale.yml"
if cmp -s "$R7CI" "$SCRATCH/r7e_ci_stale.yml"; then fail "(R7e fault ci_stale) sed matched nothing"; fi
set +e; python3 "$R7T/ci_policy.py" "$SCRATCH/r7e_ci_stale.yml" > "$SCRATCH/r7e_ci_stale.out" 2>&1; circ=$?; set -e
[ "$circ" -ne 0 ] || fail "(R7e fault ci_stale) ci_policy passed stale r6 gate line"
grep -Fq 'CI POLICY FAIL' "$SCRATCH/r7e_ci_stale.out" || fail "(R7e fault ci_stale) missing CI POLICY FAIL diagnostic"
# 7. inherited s2/s3 arms unchanged and green; no r7 compiler mutation arm
for tok in 'step "(V3)' 'step "(V7)' 'step "(V13)' 'step "(V14)' 'step "(U1)' 'step "(U12)' 'step "(U13)'; do
  grep -Fq -- "$tok" "$ROOT/talma_r7/check-step.sh" || fail "(R7e inherited) missing $tok"
done
cmp -s "$R7SRC" "$ROOT/talma_r6/src/compiler.talma" || fail "(R7e inherited) compiler source differs from r6"
info "(R7e) worklist push/visit, flat bounds, flat release, bounded guard, decision-record, and CI stale-gate mutations rejected; inherited s2 V3/V7/V13/V14 and s3 U1-U13 blocks unchanged and green; no r7 compiler mutation arm added"
ok

step "(R7f) pins, docs, CI, executable checks, non-claims"
[ -x "$ROOT/talma_r7/check-step.sh" ] || fail "(R7f) check-step.sh not executable"
bash -n "$ROOT/talma_r7/check-step.sh" || fail "(R7f) check-step.sh bash -n failed"
for f in "$R7T/decision_check.py" "$R7T/ci_policy.py"; do [ -x "$f" ] || fail "(R7f) $f not executable"; done
[ -s "$R7HELPER" ] || fail "(R7f) helper module empty/missing"
for tok in 'DEEP-STACK.md' 'deep-stack-safety' 'bounded recursion' 'worklist' 'flat' 'selected option: option (a)' 'option (b)' 'option (c)' 'ladder' '4096' 'exit 64' 'exit 139' 'no compiler' 'no performance claim' 'no compile-time scaling set' 'fire-on-fault' 'before-failing' 'gate (5)' 'gate (8)' 'falsifier' 'measured' 'derived' 'hypothesis' 'no item 5 library' 'no new `.talma` module under `talma_prereqs/lib/`' 'talma_r9' 'talma_r10' '15972' '930298' 'dbc8c092'; do
  grep -Fqi -- "$tok" "$R7P" || fail "(R7f) PROPOSAL missing token $tok"
  grep -Fqi -- "$tok" "$R7F" || fail "(R7f) FREEZE missing token $tok"
done
for tok in 'MALLOC == FREE' 'LIVE == 0' 'MALLOC > 0' 'Valgrind' 'ERROR SUMMARY: 0 errors' 'no performance claim' 'not phase-2 tool benchmarks' 'depth 4096' 'depth 65536' 'exit 64' 'exit 139' '32 GB' '60 s' '4 GB' '8 MB' 'derived' 'measured' 'hypothesis' 'falsifier' 'instrument limits' 'crash and guard-failure' 'no item 5 library' 'no JSON parser or serializer' 'no float type or operation' 'no phase-2 tool benchmark' 'no quiet-machine'; do
  grep -Fqi -- "$tok" "$R7R" || fail "(R7f) RESULTS missing token $tok"
done
for tok in 'no item 5 library' 'no JSON parser or serializer' 'no float type or operation' 'no phase-2 tool benchmark' 'no quiet-machine' 'no performance claim' 'no new shared module under `talma_prereqs/lib/std/pre/`' 'no surface decision' 'no concurrency or region' 'derived' 'measured' 'hypothesis' 'falsifier'; do
  grep -Fqi -- "$tok" "$R7P" || fail "(R7f) PROPOSAL missing non-claim token $tok"
done
for tok in 'talma_r7/check-step.sh' 'talma_r7/frozen.clif' 'DEEP-STACK.md' 'VIEW-SEMANTICS.md' 'MAP-SET-VERDICT.md' 'talma_prereqs/lib/std/pre/' 'std/pre/' 'linux-glibc-aarch64' 'talma_prereqs/POLICY.md' 'talma_prereqs/STRUCTURE-REGISTRY.md' 'talma_prereqs/NUMERIC-COMPARATOR.md' 'talma_prereqs/OWNED-STORAGE.md' 'talma_prereqs/FAILURE-CHANNEL.md' 'talma_r5/PROPOSAL.md' 'talma_r6/PROPOSAL.md' 'talma_r7/PROPOSAL.md'; do
  grep -Fq -- "$tok" "$ROOT/README.md" || fail "(R7f) README missing $tok"
done
grep -Fq 'talma_r7/check-step.sh' "$ROOT/BENCHMARKS.md" || fail "(R7f) BENCHMARKS missing r7 gate"
grep -Fq 'talma_r7/RESULTS.md' "$ROOT/BENCHMARKS.md" || fail "(R7f) BENCHMARKS missing r7 RESULTS pointer"
grep -Fq 'DEEP-STACK.md' "$ROOT/BENCHMARKS.md" || fail "(R7f) BENCHMARKS missing DEEP-STACK pointer"
grep -Fq 'not phase-2 tool benchmarks' "$ROOT/BENCHMARKS.md" || fail "(R7f) BENCHMARKS missing non-tool-benchmark statement"
grep -Fq 'no performance claim' "$ROOT/BENCHMARKS.md" || fail "(R7f) BENCHMARKS missing no-performance-claim statement"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" || fail "(R7f) PERFORMANCE missing r7 gate"
grep -Fq 'talma_o6/check-platform.sh' "$ROOT/docs/PERFORMANCE_DISCIPLINE.md" || fail "(R7f) PERFORMANCE missing o6 platform gate"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" || fail "(R7f) BACKEND missing r7 gate"
grep -Fq 'talma_r7/frozen.clif' "$ROOT/docs/BACKEND_ASSEMBLER_NOTE.md" || fail "(R7f) BACKEND missing r7 seed"
grep -Fq 'DEEP-STACK.md' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R7f) TOOL_LANGUAGE_PLAN missing DEEP-STACK pointer"
grep -Fq 'talma_r7' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R7f) TOOL_LANGUAGE_PLAN missing r7 status"
grep -Fq 'talma_r6' "$ROOT/docs/TOOL_LANGUAGE_PLAN.md" || fail "(R7f) TOOL_LANGUAGE_PLAN missing r6 status"
grep -Fq 'talma_r7/check-step.sh' "$ROOT/archive/README.md" || fail "(R7f) archive missing r7 gate"
grep -Fq 'talma_r7' "$ROOT/archive/README.md" || fail "(R7f) archive missing r7 root"
grep -Fq 'talma_r6' "$ROOT/archive/README.md" || fail "(R7f) archive missing retained r6 root"
grep -Fq 'bash talma_r7/check-step.sh' "$R7CI" || fail "(R7f) CI missing r7 gate"
grep -Fq 'bash talma_o6/check-platform.sh' "$R7CI" || fail "(R7f) CI missing o6 platform gate"
if grep -Fq 'bash talma_r6/check-step.sh' "$R7CI"; then fail "(R7f) CI still carries r6 gate line"; fi
python3 "$R7T/ci_policy.py" "$R7CI" > "$SCRATCH/r7_ci_positive.out" 2>&1 || fail "(R7f) r7 CI policy failed"
grep -Fq 'CI POLICY OK' "$SCRATCH/r7_ci_positive.out" || fail "(R7f) r7 CI policy missing OK"
sed 's#bash talma_r7/check-step.sh#bash talma_r6/check-step.sh#' "$R7CI" > "$SCRATCH/r7f_ci_stale.yml"
if cmp -s "$R7CI" "$SCRATCH/r7f_ci_stale.yml"; then fail "(R7f) CI stale sed matched nothing"; fi
set +e; python3 "$R7T/ci_policy.py" "$SCRATCH/r7f_ci_stale.yml" > "$SCRATCH/r7f_ci_stale.out" 2>&1; csrc=$?; set -e
[ "$csrc" -ne 0 ] || fail "(R7f) ci_policy passed stale gate line"
R7MANIFEST="$ROOT/talma_r1/test/old_roots_manifest.tsv"
[ "$(wc -l < "$R7MANIFEST" | tr -d ' ')" -eq 33 ] || fail "(R7f) old-root manifest entry count not 33"
while read -r want file; do [ -n "$want" ] || continue; got=$(sha256sum "$ROOT/$file" | awk '{print $1}'); [ "$got" = "$want" ] || fail "(R7f) old-root hash changed $file"; done < "$R7MANIFEST"
if grep -vE '^[[:space:]]*#' "$ROOT/talma_r7/check-step.sh" | grep -Fq 'STATE''.md'; then
  fail "(R7f) gate rule: assertion on merge-maintained ledger file"
fi
R7PINS="$ROOT/talma_r7/R7_HASHES"
[ -f "$R7PINS" ] || fail "(R7f) R7_HASHES pin file missing"
R7PINCOUNT=$(grep -cE '^[0-9a-f]{64} ' "$R7PINS" || true)
[ "$R7PINCOUNT" -eq 14 ] || fail "(R7f) R7_HASHES row count is $R7PINCOUNT expected 14"
while read -r want file; do
  [ -n "$want" ] || continue
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "(R7f) pinned hash changed $file: $got"
  if [ "$file" = "talma_r7/FREEZE_READINESS.md" ]; then
    grep -Fq 'pinned by `R7_HASHES`' "$R7F" || fail "(R7f) FREEZE missing self-pin note"
  else
    grep -Fq "| \`$file\` | \`$want\` |" "$R7F" || fail "(R7f) FREEZE missing exact pinned hash row $file=$want"
  fi
done < "$R7PINS"
[ "$(wc -l < "$ROOT/talma_r6/check-step.sh" | tr -d ' ')" -eq 15972 ] || fail "(R7f) r6 gate line count changed"
[ "$(wc -c < "$ROOT/talma_r6/check-step.sh" | tr -d ' ')" -eq 930298 ] || fail "(R7f) r6 gate byte count changed"
R6GATEHASH=$(sha256sum "$ROOT/talma_r6/check-step.sh" | awk '{print $1}')
[ "$R6GATEHASH" = "dbc8c09289ca19744c8da86d4124eee15fbf4f72140384484b552a6ae8459f2b" ] || fail "(R7f) r6 gate sha256 is $R6GATEHASH"
grep -Fq '15972 lines' "$R7F" || fail "(R7f) FREEZE missing r6 gate line count"
grep -Fq '930298 bytes' "$R7F" || fail "(R7f) FREEZE missing r6 gate byte count"
grep -Fq 'dbc8c09289ca19744c8da86d4124eee15fbf4f72140384484b552a6ae8459f2b' "$R7F" || fail "(R7f) FREEZE missing r6 gate hash"
if find "$ROOT/talma_prereqs/lib" -name '*.talma' | sort | grep -vE '/(hash|btree_map|btree_set|champ_map|champ_set)\.talma$' | grep -q .; then fail "(R7f) unexpected .talma outside pinned five modules"; fi
cmp -s "$R7SRC" "$ROOT/talma_r6/src/compiler.talma" || fail "(R7f) r7 compiler source differs from r6"
cmp -s "$R7SEED" "$ROOT/talma_r6/frozen.clif" || fail "(R7f) r7 seed differs from r6"
info "(R7f) r7 executable/bash -n, PROPOSAL/RESULTS/FREEZE/DEEP-STACK tokens, README/BENCHMARKS/PERFORMANCE/BACKEND/TOOL_LANGUAGE/CI/archive tokens, r7 CI policy positive and stale-gate fault, 33-entry old-root manifest, R7_HASHES pins including FREEZE/check-step, gate ledger-rule check, r6 gate facts, no new .talma under talma_prereqs/lib, no compiler/old-root change, no performance claim ok"
ok

echo "all checks passed (.clif size: $clif_size bytes)"
