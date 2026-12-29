# Consolidated tests

Run `bash tests/check.sh` from the repository root. The entrypoint builds the
current compiler and runs these sections:

- `tests/structural.py`: layout, layout-policy and evidence schemas, the
  seven-column tier ledger, root benchmark summary, CI, license, documentation
  checks, and generated benchmark-table validation. The workload schema arms
  cover source identity, timed trials, and parent-versus-child tables. The
  maintenance schema arms cover marked sections, Conditions rows, Callgrind
  and sift tables, arithmetic, hashes, and regression-state consistency.
- `tests/parent.py`: immediate-parent materialization through the ledger
  parent commit or `tier/<parent>` tag, compiler and runtime change classes,
  global changed-source ledger checks, fixed point, assertion-mutation probes,
  and bounded benchmark-path fault arms. Compiler records require the
  deterministic Callgrind `Ir` engine gate on the seven rows of `## Engine
  instruction counts` (controlled-input self-compile and the six fixed scaling
  fixtures), the `engine gate instrument` and `engine allowance (percent)`
  Conditions rows, exact integer `delta * 1000 <= parent` (+0.10%) allowance,
  relative arithmetic, and parent/child output hash equality, with
  controlled-input self-compile output equal to the child seed sha256. Wall
  medians and own-source cost fields (peak RSS, source bytes, CLIF bytes, and
  compiler `.text` bytes) are recorded as cost without child-versus-parent
  ordering assertions. Runtime records validate parent/child seeds, stdlib
  trees, workload sources, nine-trial statistics, output hashes, and
  changed-workload ordering. Output parity covers the fixed probe and all five
  workloads at all three sizes with Talma, C-O0, C-O2, and Rust peers. The
  static-bytes arms check `json_filter` specialization marker counts (parent
  0/0, child 7/7 when the parent predates static-bytes; parent/child CLIF is
  byte-identical with 7/7 markers when the parent already has static-bytes),
  shape markers for the other four workloads, and
  `check_static_bytes_fixtures` for specialized, fallback, external-link,
  lambda, and trap fixtures under `tests/fixtures/tw3/`.
  The parent/child workload CLIF transition helper splits CLIF into the
  preamble and ordered function blocks, requires identical preamble and
  function names, requires exactly one `appNum` per side, requires every
  non-`appNum` block to be byte-identical, requires the parent `appNum` to be
  the generic helper-call form and the child `appNum` to be the fused form with
  no helper calls, and rejects any difference outside `appNum` or an unfused
  child. For the current `h2-wordlit-length` transition the `appNum` pair may
  be equal fused, and `json_filter` separately requires a bounded
  parser-confined transition: identical preamble, function names, and order,
  with differences allowed only in `jExpect`, `jRec`, `jArrayGo`, and `main`
  while the other four workloads stay byte-identical to the parent. It
  applies to all five workloads in addition to the vector, raw directory, and
  static-bytes marker checks, with positive and fire-on-fault arms for
  disallowed-function differences, a preamble change, non-`appNum`
  differences, and an unfused child.
  A ledger outcome beginning with `maintenance;` selects the maintenance
  record validator while retaining ledger, fixed-point, and parity checks.
  Performance outcomes without that prefix retain the deterministic Callgrind
  `Ir` engine gate, recorded wall and own-source cost validation, and workload
  strict ordering even when a maintenance section exists. For `literal_search`
  the parent/child CLIF check requires both sides to carry the canonical vector
  fill ops (`store.i8x16` 2, `vconst.i8x16` 3, `splat.i8x16` 1, `iadd.i8x16` 4)
  and the canonical `C=37` lane constants, and accepts a parent/child
  difference only when the `appNum` transition rules hold; equal parent/child
  CLIF is accepted only for the compatibility arm when both carry those ops
  and lanes. Fire-on-fault arms reject missing or wrong vector CLIF
  expectations, unexpected parent vector ops, non-`appNum` differences, and an
  unfused child.
- `tests/legacy.py`: retained V1–V14, U1–U13, and s3-model positive and
  fire-on-fault arms. View fixtures are under `tests/fixtures/legacy/view/`;
  UTF-8/JSON fixtures and the JSON library are under
  `tests/fixtures/legacy/string/` and `tests/fixtures/legacy/`.
- `tests/behavior.py`: current fixtures, module fixtures, multi-compile,
  driver failures, benchmark check mode with selected child/parent assembler
  path checks, bounded Callgrind fixture-total and two-run-equality positive
  assertions (including the split-assembler `--parent-seed` path), instrument
  fire-on-fault arms for malformed `callgrind_annotate` and failing `valgrind`,
  workload parity with a selected assembler path, and parent/child workload
  compilation with separate stdlib roots. The old-API arms use parent-only and
  child-only symbols and reject cross-root compilation, output mismatches, and
  missing parent inputs.
- `tests/restored.py`: restored behavioural suites from the pre-cleanup tier
  fixtures: `s1` and `s4` (strings base and formatting), `m2`-`m8` (stdlib
  args, bytes/path, io/sys, env, stat, dir, build driver), `c1`-`c7`
  (collections, map/set, CHAMP/AVL, fallible), `o1`-`o6` (OS/platform
  boundary), `r2`-`r4` (numeric comparator, owned storage, failure
  channel), `tw3` (byte-list high-byte data rejection, non-ASCII string
  literal acceptance, ASCII byte-list handling, wildcard conservative
  fallback, weakened-mutant fault, and specialization marker checks), and
  `tvec` (generalized canonical vector fill for literal `C`/`K`: canonical
  `C=37,K=11` and non-canonical `C=5,K=7`, `C=13,K=300` CLIF and output
  checks at edge sizes, tail/guard/nonzero-entry/unaligned/canary cases,
  scalar K44 and T22 fallback CLIF checks, fire-on-fault compiler mutants for
  guard, lane, step, tail, offset, ineligible-shape, and non-low-byte consumer
  enforcement, heap interposer balance, and Valgrind cleanliness; 7 positive
  and 7 fault arms), `range-check` (target-gated range-check lowering on
  matching and fallback fixtures), and `h2-digit-fuse` (appNum decimal-format
  fusion: edge values including `256000000` and INT64 bounds with a 64-byte
  `0x5A` canary, fallback fixture with non-matching `digGo`, ten `tw3`
  provenance fixtures, null and page-end trap probes, fixed-probe CLIF and
  output parity, five-workload CLIF `appNum`-only differences and output parity
  at all three sizes, Valgrind arms for `json_filter` 100000, edge, and
  fallback, identical parent/child `layout` `talmaStrCopy` definite-lost leak
  status, and compiler fire-on-fault mutations for the `i == at` guard,
  fallback validation bypass, and digit lane; fixtures under
  `tests/fixtures/h2-digit-fuse/`), and `h2-wordlit-length`
  (shape-based length-guarded static-literal compare: guard-page probes at
  offsets 0, 1, 4, and every 2/4/8-byte chunk boundary with page-edge mismatch,
  sufficient-bound complete matches, and insufficient-bound byte fallback;
  short/canary buffers with embedded NUL, escape, and malformed prefixes and
  canary checks; positive word-width CLIF checks for arbitrary helper names
  with 8/4/2-byte and tail/byte fallback literal lengths and exact
  little-endian word constants; byte-loop unguarded-`jExpect`, different-shape,
  and non-unique-literal generic fallbacks; ten `tw3` provenance byte-loop CLIF
  equality arms; fixed-probe CLIF and output parity; five-workload parent/child
  CLIF and five-way output parity at all three sizes; strict Valgrind memcheck
  on the word-width, fallback, guard-page, canary, and `json_filter` 100000
  arms; and compiler/source fire-on-fault mutations for guard removal,
  off-by-one bound, wrong word width, wrong literal constant, wrong match
  result, and source-side off-by-one; fixtures under
  `tests/fixtures/h2-wordlit-length/`). Fixtures
  live under `tests/fixtures/<suite>/`; the platform
  fixtures shared with the platform gate remain under
  `tests/fixtures/platform/`. Each suite keeps positive fixture expectations,
  trap and negative-diagnostic arms, a fire-on-fault arm, and the cheap
  heap-interposer or Valgrind arms checked by the old suite (including the m7
  readdir-error interposer and the o6 host-probe fault). Omitted pre-cleanup
  interposer arms: the M4c write-mode interposer modes, the M4d fd open/close
  interposer, and the O1/O2/O3 fd/dir interposer arms; their sources remain at
  tag `pre-cleanup`.
- `arcs/strings/model/run.sh`: the strings model corpus and its rule-drop arms.

The root ledger `TIERS.md` is a seven-column table. The last row is the
current tier. The first row's `parent` is the base commit
`c5f915c81126188a84303373c5c797fa6c8ef648`; every later row's `parent` is the
previous row's tier name, resolved through tag `tier/<parent>`. The gate validates the
exact header, non-empty required fields, unique tier names, integer seed size,
64-hex seed sha256, parent format, the current row seed against
`current/frozen.clif`, and tag or commit resolution for the current row's
parent, and checks that the resolved parent is an ancestor of
`main`/`origin/main`. After a squash merge the architect creates and pushes the
annotated tag `tier/<name>` at the merge commit; there is no follow-up
promotion PR and no post-merge ledger edit.

The gate executes positive and fire-on-fault arms, prints each section's wall
time, and prints positive and fault counts separately by section and in total.
Only injected fault arms requiring rejection are included in the fault total.
Acceptance evidence is retained in the pull request and git history.

`tests/layout_policy.json` is the machine-readable layout policy. This reset
uses `copy-identity`: no live `tests/layout_evidence.json` is required. A future
`numeric` record requires that file with the ten fields defined by the policy
validator. The 64-byte controlled-address-shift value is a falsifier for the
layout mechanism, not a timing target.
