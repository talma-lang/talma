# T16H borrow-through-a-call fixpoint probes (fired instruments)

Runner: BIN=<compiler> ./run.sh prog.talma. Parent = T16f (single-pass), child
= T16H (fixpoint). The load-bearing regression versions are in
../test/fixpoint/ (gate 16) and ../test/borrow/ (gate 15, inherited).

| probe | what it verifies |
|---|---|
| nameshape       | the T16g refuting shape (borrow-through-a-borrowing-call + tail-recursion) converges to BORROW under the fixpoint (T16f inc=1 → T16H inc=0), clean |
| rec_escape      | recursive param that RETURNS (escape) stays escape despite the cycle — fixpoint not spuriously optimistic; inc kept, clean |
| tail_returns_arg| param tail-passed to a returning callee escapes (idBox returns its arg) — inc kept |
| ownsig          | the OWNERSHIP SIGNAL for param-drop: an escape-classified param dropped on a dead branch is sound across BOTH caller forms (fresh-owned → no inc; borrow → inc'd). Per-call-site-complete. exit 106 |

KEY BUG FOUND + FIXED during this tier: the fixpoint initially mis-classified
synthesized drop-walkers (talmaDropBox) as borrow, because fixUpdateMask skipped
non-tyIsDropTracked params — and walkers declare their param `(p i64)` (Long,
under the bridge). That left talmaDropBox's param at the optimistic borrow
default, so consumeBox→talmaDropBox elided its inc → double-free (alias_paramdrop
177). Fix: compute the escape bit for EVERY param regardless of declared type
(escape is a body property; the tyIsDropTracked gate belongs at the caller's
elision via incIfBorrow, not at signature construction). See PROPOSAL §2.

THE OWNERSHIP SIGNAL (for param-drop, the following tier): the converged
signature IS the per-call-site-complete callee-ownership signal.
calleeParamEscapes(sigs,C,j)==0 ⟹ callee BORROWS param j ⟹ param-drop must NOT
drop it. ==1 ⟹ callee OWNS it ⟹ droppable when dead-not-escaping. Verified
complete: an escape-classified param receives an owned ref from EVERY caller
form (fresh-owned, or borrow-inc'd by scheme a) — ownsig, exit 106.
