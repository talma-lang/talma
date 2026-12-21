# MT-2: refcount balance over the fully-tracked-lifecycle set

MT-2 asserts inc/dec balance — but ONLY meaningfully over the
tracked-and-reclaimed set. A global counter wired into the shipping prelude
would measure the WRONG set: on self-compile it counts all the by-design
leaks (donations, closures, params, over-suppressed tail bindings, §5), so it
could never read zero and would red on the honest leak regime.

So MT-2 is a purpose-built test program (sibling to the sharing test), NOT a
prelude counter. It keeps every heap value in the fully-tracked-lifecycle
regime — a Box constructed, inc'd, dec'd, never donated / shared-into-a-
container / captured — so the tracked set IS the whole set and balance is
assertable. Balance is observed DIRECTLY via the refcount slot (loadI64 at
p-8): nothing is baked into the prelude, no global mutable counter, no atexit.
The exit code is the balance.

- `mt2_balanced.talma` — construct (rc=1), inc×2 (rc=3), dec×2 (rc=1); exit
  (rc - 1). **Expected exit 0** (net-zero inc/dec returns rc to its start).
- `mt2_fault.talma` — SAME with one dec REMOVED (rc=2, an inc with no matching
  dec — the imbalance MT-2 exists to catch); exit (rc - 1). **Expected exit 1**
  (nonzero — imbalance observed).

The fault arm exiting nonzero on the induced imbalance is the proof MT-2
discriminates (fire-on-fault, not pass-when-balanced). MT-2 is balance over
TRACKED values; donations/closures/params (§5) are the statically-character-
ized non-balancing set and are deliberately absent from this program.
