# T15 sharing test (dec-below-zero, the load-bearing instrument)

The freeze bar's adversarial check for the missed-inc failure mode — the
net-balance blind spot MT-2 cannot see (a missed-inc/premature-free pair nets
to zero). Standard: the instrument must FIRE on an induced fault, not merely
"pass when balanced."

Two programs, run via the tier's own compiler binary (T15.B):

- `share_balanced.talma` — models a genuine double-reference: a Box at rc=1,
  inc'd to rc=2 (the share), then two `talmaDecRc` bring it back to 0. No
  refcount goes negative. **Expected exit 0.**
- `share_fault.talma` — the SAME shape with the share's inc REMOVED (the
  missed inc). rc=1, two decs → 1→0→−1. The second dec trips dec-below-zero.
  **Expected exit 135.**

The fault firing (135) on the induced missed-inc is the proof that
dec-below-zero discriminates — removing the inc that balances a shared value's
decs is exactly the bug the RC discipline prevents, and the instrument catches
it unconditionally (no read required, independent of net balance).

## Fault-model note (why direct talmaDecRc, not double-talmaDrop)

The fault uses `talmaDecRc` DIRECTLY, not two `talmaDrop<T>` walker calls. A
double-drop frees the block on the first drop (rc→0 → talmaFree), so the
second drop reads FREED memory — undefined behavior, and the trap becomes
unreliable (the allocator may overwrite the refcount slot, so the second dec
reads garbage that happens to pass both the dec-below-zero and header-guard
checks). Direct `talmaDecRc` decrements without the intervening free, so the
0→−1 transition is observed cleanly. The reliable fault model is "dec past
zero without an intervening free," which direct talmaDecRc produces and
double-drop does not.
