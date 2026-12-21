# T16G param-drop pre-flight probes — escape-classification ≠ ownership

See ../PREFLIGHT_FINDING.md. The throwaway (escape-only param-drop, excluding
borrow-classified params) self-host-FAILED (segfault, same 25 elab/tc functions
as T16e). Mechanism: escape-classification (paramEscapes=1) over-claims callee
ownership — a param passed only to BORROWING accessor-calls (sIdentPtr nameE)
and tail-threaded (never inc'd) is escape-classified yet is a pure borrow the
caller owns. Dropping it UAFs.

Runner: BIN=<compiler> ./run.sh prog.talma (defaults to T16f parent P).

| probe | what it shows |
|---|---|
| escape_param        | a returned param IS escape-classified and IS inc'd at the call (true escape) |
| escape_dead_branch  | escape-classified param dead on a branch — the hoped-for drop target |
| escape_not_owned    | THE refutation: param passed to a borrowing accessor-call (escape-classified) + tail-threaded (never inc'd) = borrow the caller owns; dropping it UAFs. T16f baseline clean (exit 7). |
| THROWAWAY_paramdrop_escape_only.talma.txt | the throwaway diff (self-host segfault) |

Conclusion: param-drop needs a per-CALL-SITE callee-ownership signal (inc'd-on-
pass or fresh-owned at all callers), which paramEscapes does not provide. That
signal is the borrow-through-a-call fixpoint; param-drop rides it, not the
single-pass borrow analysis. Recommendation (1) in the finding.
