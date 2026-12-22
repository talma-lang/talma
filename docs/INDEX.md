# Documentation index

Start with `docs/START_HERE.md` and `docs/TIERS.md`. This page is the full
document map.

## Core documents

- `docs/START_HERE.md`: short overview, current status, reading path, and build
  commands.
- `docs/ARCHITECTURE.md`: current compiler source, compiler module DAG, live
  library roots, and tier rotation.
- `docs/TOOL_LANGUAGE_PLAN.md`: direction, identity, phase order, prerequisites,
  and scope decisions.
- `docs/PERFORMANCE_DISCIPLINE.md`: measurement rules, instruments, gates,
  findings register, leak-closure evidence, regression-test acceptance, and
  root-hygiene rules.
- `docs/BACKEND_ASSEMBLER_NOTE.md`: backend and assembler state, plan, and open
  items.
- `docs/FINDINGS.md`: tracked findings register carrying the carried §7 rows
  of `arcs/prereqs/ARC-CLOSURE.md` and `arcs/compiler/ARC-CLOSURE.md`.
- `docs/PROVENANCE.md`: public-snapshot provenance and sanitization scope.
- `docs/TIERS.md`: current tier, previous retained tiers, tier prefix map,
  rotation rule, arc records, and archive organization.
- `docs/INDEX.md`: this document map.

## Closure records

- `arcs/strings/ARC-CLOSURE.md`
- `stdlib/ARC-CLOSURE.md`
- `collections/ARC-CLOSURE.md`
- `platform/ARC-CLOSURE.md`
- `arcs/prereqs/ARC-CLOSURE.md`
- `arcs/compiler/ARC-CLOSURE.md`
- `arcs/surface/SURFACE-DECISION.md`
- `platform/ARC-PROPOSAL.md`
- `arcs/prereqs/ARC-PROPOSAL.md`
- `arcs/compiler/ARC-PROPOSAL.md`, `arcs/compiler/ARC-AMENDMENT.md`
- `arcs/closure/ARC-PROPOSAL.md`: active closure arc proposal and staged
  leak and bottleneck closure roadmap.

## Tier records

- `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`,
  `current/COMPILER_BENCHMARK.md`: current `talma_k4` tool-shaped pre-tool
  benchmark corpus tier records (40 files), `F037`/`F051` closure evidence, gate arms
  `K4a`, `K4b`, `K4c`, `K4d`, no-compiler-change rationale, and compiler benchmark record
  byte-identical to retained `tiers/talma_k3/COMPILER_BENCHMARK.md`; the
  current compiler source is `current/src/compiler.talma` and modules are under
  `current/lib/cmp/`. Retained `tiers/talma_k3/` records `tiers/talma_k3/PROPOSAL.md` and `tiers/talma_k3/FREEZE_READINESS.md` and records the literal, tuple,
  and F3 defect closure of `F069`/`F077`/`F013`/`F061` with gate arms
  `K3a`-`K3f`. Retained `tiers/talma_k2/` records the compiler RC and
  drop-placement closure of `F020`/`F027`/`F045`/`F065` with gate arms
  `K2a`-`K2f`.
- `tiers/talma_k1/PROPOSAL.md`, `tiers/talma_k1/FREEZE_READINESS.md`: retained
  closure arc intake tier records.
- `tiers/talma_h3/PROPOSAL.md`, `tiers/talma_h3/FREEZE_READINESS.md`: retained
  compiler-performance baseline tier records.
- `current/check-step.sh`, `current/check-docs.sh`, `current/frozen.clif`: current
  gate, static check, and frozen seed (1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`);
  retained `tiers/talma_k2/frozen.clif` preserves the 1266105-byte seed with
  sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`.
- `tiers/`: the 58 previous retained tier directories, including
  `tiers/talma_k3/`, `tiers/talma_k2/`, `tiers/talma_k1/`, `tiers/talma_h2/`,
  and `tiers/talma_h3/`; the historical 56 previous retained tier count stays
  in retained records and retained `tiers/talma_k3/` keeps the 57 previous retained tiers count.
  Retired tiers are under `archive/tiers/`. The tier map holds 58 previous
  retained tiers including `tiers/talma_k3/`.
- `tiers/talma_h2/PROPOSAL.md`, `tiers/talma_h2/FREEZE_READINESS.md`: retained
  repository-hygiene, findings-register, and root-hygiene records.
- `tiers/talma_h1/PROPOSAL.md`, `tiers/talma_h1/FREEZE_READINESS.md`: CI efficiency and
  policy hardening records.
- `tiers/talma_d1/PROPOSAL.md`, `tiers/talma_d1/FREEZE_READINESS.md`: surface decision
  records.
- `tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`,
  `tiers/talma_x7/check-step.sh`, `tiers/talma_x7/frozen.clif`; `tiers/talma_x6/`,
  `tiers/talma_x5/`, `tiers/talma_x4/`, `tiers/talma_x3/`, `tiers/talma_x2/`, `tiers/talma_x1/`,
  `tiers/talma_l1/`: compiler self-modularization records and seeds.
- `tiers/talma_r10/PROPOSAL.md`, `tiers/talma_r10/FREEZE_READINESS.md`;
  `tiers/talma_r1/` through `tiers/talma_r8/` as present: prerequisite records.
- `tiers/talma_o6/PROPOSAL.md`, `tiers/talma_o6/FREEZE_READINESS.md`: OS/platform closure
  records.
- `tiers/talma_s1/`–`tiers/talma_s4/`, `tiers/talma_m1/`–`tiers/talma_m8/`, `tiers/talma_c1/`–`tiers/talma_c7/`:
  each tier carries its own `PROPOSAL.md` and `FREEZE_READINESS.md`.
- `tiers/talma_r8/COMPILER-INVENTORY.md`: read-only compiler structure and
  ownership inventory.
- `arcs/prereqs/lib/std/pre/`: five prototype modules (`hash`, `btree_map`,
  `btree_set`, `champ_map`, `champ_set`); live library roots are
  `stdlib/lib/std/`, `collections/lib/std/`, and `platform/lib/`.

## Benchmarks and operating records

- `BENCHMARKS.md`, `benchmarks/strings/README.md`,
  `benchmarks/compiler/README.md`, `benchmarks/workloads/README.md`, and
  `benchmarks/workloads/run.sh`: benchmark summary, protocols, and runner;
  `benchmarks/compiler/RESULTS.md` is the committed compiler-performance
  baseline record, `tiers/talma_k2/COMPILER_BENCHMARK.md` is the retained
  `talma_k2` parent-versus-child delta record, `tiers/talma_k3/COMPILER_BENCHMARK.md`
  is the retained `talma_k3` delta record, and `current/COMPILER_BENCHMARK.md`
  is byte-identical to retained `tiers/talma_k3/COMPILER_BENCHMARK.md`.
  `benchmarks/workloads/RESULTS.md` is the k4 pre-tool workload record with
  `F037`/`F051` closure evidence and gate arms `K4b`/`K4c`; the checker is
  `current/test/workload_benchmark_policy.py`. The current tier is `talma_k4`
  with retained `tiers/talma_k3/`, `tiers/talma_k2/`, and `tiers/talma_k1/`.
- `STATE.md`: development ledger.
- `DESIGN.md`: methodology and earlier design record.
- `docs/history/`: historical prose and journey chapters.
- `archive/README.md`: archive path mapping; retired tiers and parked arcs live
  under `archive/tiers/` and `archive/arcs/`.
