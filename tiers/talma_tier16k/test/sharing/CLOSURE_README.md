# T16A closure sharing test (dec-below-zero on a CLOSURE record)

The closure analog of the T15 DataType sharing test (`share_*.talma`). T16A
adds FnType to the RC-tracked set, so the closure record now gets consume-inc
and scope-end drop. This test is the freeze bar's adversarial check that the
dec-below-zero instrument discriminates on a **closure** value — the
"fired on induced fault, not just passes" standard, now for FnType.

Two programs, run via the tier's own compiler binary (T16A.B):

- `closure_share_balanced.talma` — a closure record at rc=1, inc'd to rc=2
  (the share), then two `talmaDecRc` bring it back to 0. No refcount goes
  negative. **Expected exit 0.**
- `closure_share_fault.talma` — the SAME shape with the share's inc REMOVED
  (the missed closure-inc). rc=1, two decs → 1→0→−1. The second dec trips
  dec-below-zero. **Expected exit 135.**

The fault firing (135) on the induced missed-closure-inc is the proof that
dec-below-zero discriminates on a closure record — removing the inc that
balances a shared closure's decs is exactly the bug T16A's closure-RC
discipline prevents.

## Why bridge the closure to i64 before binding (rawFn)

Both arms pass the `(fn ...)` lambda through `rawFn ((f (FnType (i64) i64))) i64`,
binding the returned **i64** to `pf`. This is deliberate: now that the gate
admits FnType, binding a closure value DIRECTLY (`(let pf (fn ...) ...)` with
`pf` FnType-typed) would trigger T16A's own auto-injected scope-end closure
drop, contaminating the manual inc/dec accounting. Binding the bridged i64
(untracked) leaves the manual `talmaIncRc`/`talmaDecRc` calls as the only RC
ops on the record — exactly how the DataType arm binds `raw`'s i64 result. The
closure is born rc=1 at `emitClosurePtr`; passing it to `rawFn` is an owned
move (TLambda producer, §2), so rc enters main's body at 1.

## Fault-model note (direct talmaDecRc, not double-talmaDropClosure)

Same reasoning as the DataType arm: the fault uses `talmaDecRc` DIRECTLY, not
two `talmaDropClosure` calls. A double record-drop frees the record on the
first drop (rc→0 → talmaFree), so the second would read freed memory — the trap
becomes unreliable. Direct `talmaDecRc` decrements without the intervening
free, so the clean 0→−1 transition is observed and dec-below-zero fires
deterministically.
