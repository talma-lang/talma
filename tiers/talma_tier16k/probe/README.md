# T16I param-drop probes (eighth attempt — fired instruments)

Runner: BIN=<compiler> ./run.sh prog.talma. Parent = T16h (fixpoint, no
param-drop), child = T16I. Load-bearing regressions in ../test/paramdrop/ (gate
17) and the standing T16e/g guards (gates 13b/14c).

| probe | what it verifies |
|---|---|
| drop_owned       | OWNED param dropped on its dead branch is SOUND across BOTH caller forms (fresh-owned→no-inc, borrow→scheme-a-inc): caller-binding-drop and callee-param-drop consume DIFFERENT references. exit 106. THE per-caller-form balance proof. |
| pd_fires / pd_fires2 | param-drop FIRES only when the dead branch is value-emittable (a leaf, not a tail-call): pd_fires (dead branch = tail-call `mk 99`) → NO drop (precise-tail guard); pd_fires2 (dead branch = literal leaf) → drop fires, exit 99 |
| loopborrow       | a borrow-through-a-call param (rd + tail-recursion) is ==0 → EXCLUDED from param-drop (caller owns it); clean exit 7 |
| drop_borrow_BAD  | (confounded — adding an explicit drop flips classification to escape; documents that injecting a drop makes a param escape-classified, hence the stability argument) |

DESIGN: param-drop drops p iff (1) tyIsDropTracked(p) AND (2)
calleeParamEscapes(self,p)==1 (fixpoint-proven OWNED) AND (3) placeDeadDrop finds
a dead-not-escaping value-emittable sub-position. Borrow-classified (==0) params
are EXCLUDED (the eighth-attempt UAF guard — caller owns them).

RECLAMATION (honest): param-drop fires on NOTHING in the self-compile (23→23
drop sites; cA==cB) — the compiler's owned params rarely have a value-emittable
dead branch (owned params escape on their value paths; dead branches tend to be
tail-calls). Real (gate 17a fires on a constructed program) but vacuous here,
exactly as anticipated. The milestone is RC-for-params CLOSED soundly, not a
self-compile reclamation delta — same character as T16c.
