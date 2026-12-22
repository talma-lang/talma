# Tier map

Talma is developed in small, self-hosting tiers. Each tier adds one feature,
keeps the inherited gates green, and freezes a seed. This page explains the
current tier at `current/`, the previous retained tiers under `tiers/`, the
archive under `archive/`, the root library roots, and the arc record
directories under `arcs/`.

## Directory prefixes

| prefix | area | examples |
|---|---|---|
| `talma_s` | runtime strings and bytes | `talma_s1`, `talma_s4` |
| `talma_m` | modules and standard library | `talma_m1`, `talma_m8` |
| `talma_c` | collections and error paths | `talma_c1`, `talma_c7` |
| `talma_o` | OS/platform abstraction | `talma_o1`, `talma_o6` |
| `talma_r` | representation and sequencing prerequisites | `talma_r1`, `talma_r10` |
| `talma_x` | compiler self-modularization | `talma_x1`, `talma_x7` |
| `talma_l` | module-loader fix | `talma_l1` |
| `talma_d` | phase-1 item-4 surface decision | `talma_d1` |
| `talma_h` | CI and repository hardening | `talma_h1`, `talma_h2`, `talma_h3` |
| `talma_k` | closure arc leak and bottleneck closures | `talma_k1` |
| `talma_tier*` | retained historical tiers | `talma_tier16i`, `talma_tier16k`, `talma_tier17`, `talma_tier18`, `talma_tier21`, `talma_tier22`, `talma_tier23` |
| `talma_p1a`, `talma_p1b` | parked polymorphism tiers | `talma_p1a`, `talma_p1b` |

## What is current

The current tier is the directory `current/` (`talma_k1`). It holds the current
compiler source `current/src/compiler.talma`, the modules under
`current/lib/cmp/`, the seed `current/frozen.clif`, the gates
`current/check-step.sh` and `current/check-docs.sh`, the records
`current/PROPOSAL.md` and `current/FREEZE_READINESS.md`, and `current/test/`.
The current `talma_k1` tier copies the compiler source and seed from
`tiers/talma_h3/` byte-identically, opens `arcs/closure/ARC-PROPOSAL.md`,
adds `F077` (`closure:1`), retires the non-shipped CHAMP collision prototype
findings with the shipped fail-closed `exit 136` guard, and closes the
compiler-buffer findings by the recorded measured bound (151192 KiB peak RSS,
114703032 requested bytes, `bufGrow` and `listGrow` geometric growth). The
retained `talma_h3` tier adds the compiler-performance baseline at
`benchmarks/compiler/`.

- Current correctness gate: `bash current/check-step.sh`.
- Current static documentation, findings, and root-hygiene check:
  `bash current/check-docs.sh`.
- Current seed: `current/frozen.clif` (1,232,448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).
- Current development focus: phase 1 item 5, tool libraries only as needed by
  a named tool; then item 6 performance primitives when measured; then the
  phase-2 order `bdu`, `bfd`, `bjq`, `bgrep`.
- Live library and benchmark roots: `stdlib/lib/std/`, `collections/lib/std/`,
  `platform/lib/`, and `benchmarks/`, including `benchmarks/compiler/`.
- Arc records and decision workspaces under `arcs/`: `arcs/compiler/`,
  `arcs/prereqs/`, `arcs/strings/`, `arcs/surface/`, and `arcs/closure/` with
  `arcs/closure/ARC-PROPOSAL.md`.

## Current tier rotation rule

When a new tier becomes current, the old `current/` is renamed to
`tiers/<tier-name>/` and the new tier becomes `current/`. The 55 previous
retained tiers stay under `tiers/`, including `tiers/talma_h2/` and
`tiers/talma_h3/`, with their frozen records, gates, seeds, and sources;
retired tiers and parked arcs stay under `archive/tiers/` and
`archive/arcs/`. The root library and benchmark roots `stdlib/`, `collections/`,
`platform/`, and `benchmarks/` stay at the repository root as live code and
measurement roots.

## Closed arcs

- Strings and bytes: `talma_s4`, closure `arcs/strings/ARC-CLOSURE.md`.
- Modules and standard library: `talma_m8`, closure
  `stdlib/ARC-CLOSURE.md`.
- Collections and error paths: `talma_c7`, closure
  `collections/ARC-CLOSURE.md`.
- OS/platform abstraction: `talma_o6`, closure
  `platform/ARC-CLOSURE.md`, with native `linux-glibc-x86_64` and
  `linux-glibc-aarch64` ABI probes.
- Representation and sequencing prerequisites: `talma_r10`, closure
  `arcs/prereqs/ARC-CLOSURE.md`.
- Compiler self-modularization: `talma_x7`, closure
  `arcs/compiler/ARC-CLOSURE.md`.
- Surface decision: `talma_d1`, decision record
  `arcs/surface/SURFACE-DECISION.md` (keep s-expressions for the first
  tools).
- Active closure arc: `arcs/closure/ARC-PROPOSAL.md` stages `talma_k1` through
  `talma_k5` over every carried leak and performance row.

## Frozen records and archives

The 55 directories under `tiers/` are previous retained tier records with
`PROPOSAL.md`, `FREEZE_READINESS.md`, `check-step.sh`, and `frozen.clif`. The
gate chain references their historical paths, so they remain under `tiers/`.
Arc records and decision workspaces live under `arcs/`: `arcs/compiler/`,
`arcs/prereqs/`, `arcs/strings/`, `arcs/surface/`, and `arcs/closure/`. Retired
tiers and
parked arcs are under `archive/tiers/` and `archive/arcs/`, and historical
prose is under `docs/history/`; `archive/README.md` maps the old paths.
