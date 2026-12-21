# T16J Perceus pre-flight probes (fired instruments)

See ../PREFLIGHT_FINDING.md. Runner: BIN=<compiler> ./run.sh prog.talma
(defaults to the T16i parent at /tmp/t16j_probe/P). These probed whether Perceus
reuse-on-rc-1 can fire on Talma's IR and what it actually costs.

| probe | what it shows |
|---|---|
| layout_check    | the single-allocation layout supports IN-PLACE reuse: overwrite a cell's field via storeI64, read back → 99. NOT a layout dead-end. |
| reuse_token     | reuse-token-through-constructor WORKS: a hand-written mkBoxReuse(tok,field) writes in place when tok≠0, skips malloc → exit 8. The real Perceus mechanism (Koka/Lean) is expressible on this layout. |
| explicit_pair   | a deliberately-constructed "drop then construct" — shows the construct is a return_call to a SEPARATE ctor fn (malloc lives in mk, not beside the drop) |
| reuse_shape     | a "bump" (read old, build new same-shape): old BORROWS (no drop), construct is a tail-call to mk — no reuse-pair |
| match_reconstruct | the canonical Perceus site (match xs, reconstruct Cons): xs borrows (no drop in map1), Cons via return_call cons — no reuse-pair |

KEY FINDINGS (see the finding doc):
1. Layout supports reuse (layout_check). 2. Token mechanism works (reuse_token).
3. Ctor ABI change is additive (CReuse variant; mk untouched; reuse only at
   static direct calls → no T13/T14b ripple).
4. THE re-scope: Talma drops are scope-END (construct-then-drop, via
   wrapScopeEndDrop); Perceus needs drop-THEN-construct. Opposite order. Reuse
   requires a FUSION PASS (the real Perceus reuse analysis) that reorders +
   threads a token — a borrow-inference-sized tier, NOT an emit-check rider.

The first probe over-claimed "no site to fire on"; pushed to verify (layout +
token by hand), the honest verdict is "needs a fusion pass the prompt didn't
scope; foundation is sound for it." Same discipline that held the arc: verify
before concluding.
