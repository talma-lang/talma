# T16E param-drop pre-flight probes (the "rides C" refutation)

See ../PREFLIGHT_FINDING.md. These probed whether param-drop is a clean rider
on C's placeDeadDrop. Runner: BIN=<compiler> ./run.sh prog (defaults to the
T16d parent P at /tmp/t16e_probe/P). The decisive result is the SELF-HOST break
on the full compiler source (not a single small probe) — small probes mostly
balance via arg-inc's per-call net-zero; the cumulative DataType-param drop on
the shared retTy/Term/Surface values is what frees-while-live at scale.

| probe | what it shows |
|---|---|
| param_dead          | heap param leaks in T16d (no drop) — the gap |
| param_tailmove      | tail-transferred param must NOT be dropped (move) |
| param_retain        | param retained into a container (arg-inc balanced) |
| aliased_param       | aliased borrow param — balanced by arg-inc per-call net-zero |
| recursive_borrow    | recursive borrow via non-tail call — balanced |
| owned_return_param  | owned-return-accessor param — balanced by the accessor inc |
| borrow_match_drop   | match-scrutinee guard protects borrowed match params |
| THROWAWAY_paramdrop_ridesC.talma | the throwaway: placeDeadDropParams folding C over params. SELF-HOST FAILS at step 7 (DataType params: retTy freed while aliased -> "not a function type" at applyI64Fn). FnType-only bisect self-hosts but is vacuous. |
