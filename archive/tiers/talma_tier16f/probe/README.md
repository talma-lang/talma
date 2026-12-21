# T16F borrow-inference probes (scheme-verification, fired instruments)

Runner: BIN=<compiler> ./run.sh prog.talma. Parent T16d compiler and child
T16F compiler are built from frozen.clif / the rewritten source. The
load-bearing regression versions live in ../test/borrow/ (gate 15).

| probe | what it verifies |
|---|---|
| rewrite_borrows  | INHERITED PRE-FLIGHT (fired): rewrite passes borrow their inputs — input survives, no talmaDropNode in rebuild (exit 15) |
| borrow_leak / reclaim | the +1 leak is real: inc-at-pass + scope-end drop = leak (T16d); elision → reclaim (T16F drop-only) |
| borrow_direct    | param read via DIRECT getField → borrow-elided (inc 1→0), clean |
| borrow_elided    | param via mkX ACCESSOR call → NOT elided (no-fixpoint limit; conservative) |
| escape_via_return| param read via getField AND returned → escape → inc KEPT (soundness) |
| escape_via_store | param read via getField AND storeI64'd (retain) → escape → inc KEPT, exit 7 not 170 |
| alias_escape     | param aliased via let then returned → escape → inc kept |
| tailpass         | param passed to a tail-call → escape → inc kept |
| shadow           | param shadowed by inner same-name let → name-match biases to escape (safe) |

Soundness direction (the hard invariant): conservative-to-borrow. A false
"escape" keeps the inc (leak, sound); a false "borrow" elides a needed inc
(UAF). paramEscapes returns borrow(0) ONLY for the TGetField-target read.
