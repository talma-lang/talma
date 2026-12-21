# T16C caller-side dead-path drop tests

T16C adds a drop where a tracked heap binding is **totally absent** on a
TIf/TSwitch branch — reclaiming the leak T15's inTail suppression leaves on
non-tail branches of tail-position bodies. The soundness rests on **total
absence** (`¬usedBelow(arm)`): a drop lands only where the name does not appear
at all, so nothing on that path used / returned / tail-transferred / **retained**
it — needing zero callee retain-vs-borrow knowledge (finding 5).

Two things to verify: (1) the placement **actually moved** a drop earlier than
T15's scope-end (not a no-op), and (2) the placement is **sound** — it never
drops a value that is still live via use, transfer, retain-into-container, or
lambda-capture (the no-double-free guarantee).

The tests, run via the tier's own compiler binary (T16C.B):

- `dp_placement_moved.talma` — the `pick` shape. `b` dead on the `42` arm
  (dropped — T15 leaked it), transferred to `useBox` on the other arm (not
  dropped). **Structural assertion** (the gate greps the CLIF): the `42` arm's
  block contains a `talmaDropBox` call before its return; the `useBox` arm does
  not. **Runtime: exit 42** (the dead-branch drop is sound). Proves placement
  moved — T15 emits zero drops in `pick`, T16C emits exactly one on the dead
  branch.

- `dp_retain_not_dropped.talma` — the finding-5 no-double-free guarantee. `b`
  is retained into a cell (`storeI64`) before an `if`, then absent from both
  arms. A naive "dead-on-arm" rule would drop it → UAF (exit 170 = 0xAA poison,
  verified under the unsound rule). T16C's TLet-val-use guard stops descent at
  the retaining `(let _ (stash cell b) <if>)` — no drop placed. **Expected exit
  7** (b live, NOT dropped). The poison instrument staying SILENT here is the
  guarantee, by the fired-instrument standard.

- `dp_capture_not_dropped.talma` — the usedBelow-scans-lambda-bodies
  obligation. `b` is captured by a lambda on the c==0 arm (appears only inside
  the lambda body, not as a bare TVar). `usedBelow` must recurse the lambda
  body (diverging from `collectFreeVars`'s nested-skip) and see `b` → no drop.
  A captured value is live through the closure. **Expected exit 7** (b live via
  capture, not dropped). If `usedBelow` skipped lambda bodies it would drop a
  captured-live value → UAF.

## Why "placement moved" is asserted structurally, not by an exit code

A dead-branch drop fires exactly where the value is ABSENT below it — so
nothing on that path can reference the value after the drop to observe its
refcount (reading it would make it present → no drop). The drop's effect is
therefore not observable *within* the program by an exit code. So
`dp_placement_moved` asserts the move **structurally** (the CLIF gate: the dead
arm gained a drop T15 didn't emit) and asserts **soundness** by the clean exit.
The retain/capture tests assert soundness by the poison instrument staying
silent (clean exit) where the unsound rules would have fired it (exit 170).
This is the fire-on-fault standard applied to a placement whose *presence* is
structural and whose *soundness* is the instrument's silence.
