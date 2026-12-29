# Tier ledger

Git commits and tags are the history record. Each row names its parent tier.
The last row is the current tier. Each row's `parent` is the previous row's
tier name, resolved through tag `tier/<parent>`, except the first row whose
parent is the base commit `c5f915c81126188a84303373c5c797fa6c8ef648`.

After a squash merge the architect creates and pushes the annotated tag
`tier/<name>` at the merge commit. The outcome field records the tier outcome.

| tier | parent | seed bytes | seed sha256 | changed source files | benchmark | outcome |
|---|---|---:|---|---|---|---|
| reset | c5f915c81126188a84303373c5c797fa6c8ef648 | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | none | source and seed identical to parent; no benchmark run | reset |
| json-filter-profile | reset | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | none | identity; no benchmark run; ad hoc profile record | profile recorded |
| cranelift-0.138.2 | json-filter-profile | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | assembler/Cargo.toml, assembler/Cargo.lock | maintenance record in BENCHMARKS.md; fixed point and parity gates | maintenance; no performance claim; measured effects recorded in BENCHMARKS.md |
| compiler-gate-two-views | cranelift-0.138.2 | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | none | identity; no benchmark run; gate and docs updated | tooling; compiler gate uses controlled-input engine check and records own-source cost; no performance claim |
| tw2-stdlib | compiler-gate-two-views | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | stdlib/lib/std/dir.talma, stdlib/lib/std/path.talma, stdlib/lib/std/stat.talma, benchmarks/workloads/dir_walk/dir_walk.talma | workload record in BENCHMARKS.md; fixed point, compiler identity, parent/child parity and dir_walk ordering | T-W2 stdlib candidate; dir_walk immediate-parent record; no timing threshold or CI timing assertion |
| compiler-gate-ir | tw2-stdlib | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | none | identity; no benchmark run; gate instrument and docs updated | tooling; compiler engine gate uses deterministic Callgrind Ir with +0.10% allowance and wall medians recorded as cost; no performance claim |
| tw3-static-bytes | compiler-gate-ir | 1569191 | 18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce | current/lib/cmp/bytes.talma, current/lib/cmp/elab.talma, current/lib/cmp/emit.talma | compiler record and workload record in BENCHMARKS.md; deterministic Callgrind Ir engine gate, recorded wall/own-source cost, and json_filter specialization | T-W3 static-bytes V3 with byte-list high-byte data rejection and non-ASCII string literal support; T-W3 remains not met because the recorded json_filter session trails C-O2 and Rust; fixed point, parity, memcheck, trap, and provenance arms pass; no timing threshold or CI timing assertion |
| assembler-inline-candidate2 | tw3-static-bytes | 1569191 | 18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce | assembler/src/main.rs, assembler/src/inline_pass.rs | compiler record and workload record in BENCHMARKS.md; deterministic Callgrind Ir engine gate, recorded wall/own-source cost, and five-workload parent/child parity and timing | assembler one-caller inlining candidate 2; keeps all out-of-line functions and symbols with zero DCE; opcode/trap/RC review and positive/fire-on-fault arms pass; fixed point, five-way workload output parity, and seven-row deterministic Callgrind Ir engine gate pass (controlled-input self-compile -2,891,959 Ir, all rows negative); recorded workload session keeps T-W1/T-W2 semi-met, T-W3 not met, T-W4/T-W5 beat both; changed-workload strict-ordering validation unchanged and selects no workload; memcheck and trap arms pass; no timing threshold or CI timing assertion |
