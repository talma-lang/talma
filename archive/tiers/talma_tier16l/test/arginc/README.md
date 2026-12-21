# T16D arg-inc tests (fire-on-fault, both arms)

These programs exercise UAF / double-free hazards that **frozen T16c exhibits**
and that arg-pass ownership accounting (arg-inc) **resolves**. check-step.sh
gate (14) runs each under both the parent (T16c.A, built from
`talma_tier16c/frozen.clif`) and the child (T16D.B):

- the **parent must FIRE the fault** (poison exit 170 / double-free 177) —
  proving the hazard is real in the frozen tier, not hypothetical;
- the **child must be SOUND** (clean exit) — proving arg-inc fixed it, not that
  the program happened to balance (the scope-end-in-disguise trap).

This is the same fire-on-fault standard the T15 instrument triad and the T16C
dead-path tests are held to: an instrument/feature must demonstrably fire on
induced behavior, not merely pass when balanced.

| test | shape | parent T16c | child T16D |
|---|---|---|---|
| `retain_balanced` | callee retains arg into a cell, binding in non-tail scope | 170 (UAF) | 7 (sound) |
| `ctor_retain` | heap value stored into a `(data)` field via a constructor | 170 (UAF) | 7 (sound) |
| `alias_paramdrop` | same box passed to two param-dropping callees | 177 (double-free) | 14 (sound) |

`retain_balanced` and `ctor_retain` are finding 4's transfer-blind scope-end
drop firing on a **retaining** callee — a hazard live in frozen T16c, closed by
balancing the drop with an arg-inc (scheme a). `alias_paramdrop` is the
param-drop precondition: without arg-inc, N callee-drops of an rc=1 value
double-free; with arg-inc each pass incs, so each callee-drop is balanced.

The broader exploratory probe matrix (borrow case, tail-move, tail-scope leak,
raw-tuple donation boundary) is preserved in `talma_tier16d/probe/` with a
`run.sh` runner; those document the scheme-selection reasoning (PROPOSAL §0/§1)
but are not run by check-step.
