# T16D scheme-selection probes (exploratory, not run by check-step)

These programs were used to DECIDE the arg-inc scheme (PROPOSAL §0/§1) against
fired instruments rather than the enumeration's described model. `run.sh`
compiles a program through the parent (T16c) compiler P at /tmp; the
standing/regression versions of the load-bearing three live in
`../test/arginc/` and are run by check-step gate 14.

Matrix (parent T16c vs child T16D, exit codes; 170=poison-UAF, 177=double-free):

| probe | parent | child | meaning |
|---|---|---|---|
| retain_nontail   | 170 | 7  | callee retains arg, non-tail scope (UAF fixed) |
| ctor_retain      | 170 | 7  | heap value into (data) field via ctor (UAF fixed) |
| alias_paramdrop  | 177 | 14 | same box -> 2 param-dropping callees (param-drop precond) |
| borrow_nontail   | 42  | 42 | callee borrows arg (now leaks +1 — owned-args tradeoff) |
| tail_move        | 7   | 7  | sole tail-call arg (move, no inc) |
| tail_move_inc    | 7   | 7  | tail move WITH a manual inc -> leaks rc1 (over-inc sound) |
| inc_tailscope    | 14  | 14 | borrow arg, binding in tail scope (no scope-end balance; leaks, sound) |
| rawtuple_donate  | 170 | 170 | heap TVar into raw (tuple ...) — OUT OF SCOPE (incing it segfaults self-compile) |
| retain_inc/borrow_inc/alias_inc | — | — | scheme-(a) hand-injection prototypes (manual talmaIncRc) |
