#!/usr/bin/env bash
# Per-step bootstrap check for T16K (param-drop) implementation.
#
# Bootstraps from T16i/frozen.clif (the parent tier's frozen seed) since T16K's
# frozen.clif isn't updated until freeze.
#
# Usage: talma_tier16k/check-step.sh
#
# Steps:
#   (1) Build P (parent, T16c.A) from T16c/frozen.clif.
#   (2) P emits T16K source -> clif_A.
#   (3) Build A (child, T16K.A) from clif_A.
#   (4) A emits T16K source -> clif_B.
#   (5) INFO: report whether clif_A == clif_B (see note below).
#   (6) Build B (child, T16K.B) from clif_B.
#   (7) B emits T16K source -> clif_C.
#   (8) PASS if clif_B == clif_C (fixed-point — the hard gate).
#
# The hard gate is (8): the child compiler must be a fixed point on its own
# source (clif_B == clif_C). This is the per-step proxy for the freeze
# criterion — at freeze, frozen.clif := clif_B and freeze-gate.sh's
# seed-vs-self comparison passes precisely because clif_B == clif_C.
#
# (5) clif_A == clif_B is NOT a gate, only a signal. clif_A is the PARENT's
# (T16i.A's) emit of T16K source; clif_B is the CHILD's (T16K.A's). Any step
# that changes emit *behavior* makes clif_A != clif_B by construction: the
# parent emits the old shape, the child the new. T16K's feature is a crwTerm
# rewrite (pre-tail drop-completion, sites 2+3: dropping owned dead-not-
# transferred values BEFORE a tail call, via placeDeadDropPT) — it changes the
# EMITTED program, so (5) differing is EXPECTED; (5) matching means the step left
# injection untouched. It's reported so an *unexpected* emit change stays
# visible, but it does not fail the check.
#
# NOTE on gates 17a/17b: param-drop (T16i's feature) is now INHERITED from the
# T16i parent. These gates were written for the T16h→T16i transition (parent
# emits no drop, child introduces it). Under T16i→T16K both parent and child
# drop, so they are repurposed as REGRESSION guards: param-drop stays working
# (both drop, child exit unchanged). T16K's own feature is verified by the
# churn re-test + the pre-tail/transfer-guard gates (18*).
#
# Run this after every saved edit to talma_tier16k/src/compiler.talma during
# implementation. Mirrors freeze-gate.sh's logic without the seed-vs-self
# comparison (which doesn't apply until the frozen.clif seed is updated at
# freeze).

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SRC="$ROOT/talma_tier16k/src/compiler.talma"
PARENT_FROZEN="$ROOT/talma_tier16i/frozen.clif"

for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-t16i-step-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-50s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
info() { printf '\033[33m%s\033[0m\n' "$1"; }

echo "T16K step check (bootstrap from T16i/frozen.clif)"

step "(1) build P (T16i.A) from T16i/frozen.clif"
"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on T16i/frozen.clif"
cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
ok

step "(2) P emits T16K source -> clif_A"
"$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
ok

step "(3) build A (T16K.A) from clif_A"
"$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
ok

step "(4) A emits T16K source -> clif_B"
"$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
[ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
ok

step "(5) clif_A == clif_B (signal, not a gate)"
if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
  info "same (RC injection unchanged vs parent)"
else
  info "differ (emit changed vs parent — expected once arg-inc lands)"
fi

step "(6) build B (T16K.B) from clif_B"
"$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
ok

step "(7) B emits T16K source -> clif_C"
"$SCRATCH/B" < "$SRC" > "$SCRATCH/clif_C"
ok

step "(8) clif_B == clif_C (fixed-point — hard gate)"
cmp -s "$SCRATCH/clif_B" "$SCRATCH/clif_C" || fail "fixed-point differs"
ok

# (9) External-program gate. Fixed-point proves SELF-hosting, not general
# correctness — the compiler self-supplies anything the synthesizer
# references (RC-prelude support fns), so "emitted program depends on ambient
# support" bugs are invisible to (8). This gate compiles a minimal NON-compiler
# program with a (data ...) type via T16K.B and runs it: exercises data-decl ->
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
# -> exit 135. Both via T16K.B. See test/sharing/README.md.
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
MT2="$ROOT/talma_tier16i/test/mt2"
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
# dec past zero) -> exit 135. Both via T16K.B. See test/sharing/CLOSURE_README.md.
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
  step "(15a) borrow elision still holds under child: no inc, clean -> 0"
  cinc=$(gincs "$SCRATCH/B" "$BORROW/be_elided.talma")
  [ "$cinc" -eq 0 ] || fail "be_elided: CHILD g() has $cinc talmaIncRc — a T16H change re-broke borrow elision"
  ce=$(runprog "$SCRATCH/B" "$BORROW/be_elided.talma")
  [ "$ce" -eq 0 ] || fail "be_elided under child exited $ce, expected 0 (elided-inc program unsound)"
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

# (16) [T16H fixpoint, reframed as STANDING regression for T16K] The parent seed
# is T16h, which already carries the fixpoint and already elides through-call —
# so 16a's parent-incs arm (which measured the T16f->T16h transition) is
# meaningless against a T16h parent. What stays valuable: the CHILD (whatever
# T16K's param-drop changes) keeps the fixpoint's borrow-through-a-call elision
# (16a) and convergence soundness (16b). T16K's NEW param reclamation is gated
# separately at (17).
FIXPOINT="$ROOT/talma_tier16i/test/fixpoint"
if [ -f "$FIXPOINT/fp_through_call.talma" ]; then
  step "(16a) borrow-through-a-call elision holds under child: no inc, clean -> 7"
  cinc=$(gincs "$SCRATCH/B" "$FIXPOINT/fp_through_call.talma")
  [ "$cinc" -eq 0 ] || fail "fp_through_call: CHILD g() has $cinc talmaIncRc — a T16K change re-broke the borrow-through-a-call elision"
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

# (17) [T16K] param-drop tests — FIRE-ON-FAULT, parent-vs-child.
#  (17a) param-drop FIRES: an OWNED (calleeParamEscapes==1) param, dead on a
#        value-emittable branch, is dropped there — reclaiming the owned ref.
#        Parent T16h emits NO drop in f(); child T16K does (STRUCTURAL). Clean.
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
  [ "$cdrop" -eq "$pdrop" ] || fail "pd_owned_dropped: child drops ($cdrop) != parent ($pdrop) — T16K perturbed param-drop"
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

# (18) [T16K] Pre-tail drop-completion (sites 2+3). The tier's OWN feature gates.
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

clif_size=$(wc -c < "$SCRATCH/clif_B")
echo "all checks passed (.clif size: $clif_size bytes)"
