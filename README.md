# Talma

<img width="1280" height="640" alt="the-talma-programming-language" src="https://github.com/user-attachments/assets/228f8b3b-266e-493a-8b0f-6b53e9595aae" />

Talma is a small self-hosting functional programming language. It compiles to
native code through Cranelift with deterministic compiler-managed reference
counting and no runtime.

## What works today

- The current compiler source is under `current/`; `tests/check.sh` builds it,
  checks the parent fixed point and output parity, and runs the behavioral
  suites.
- The current surface uses s-expressions. Algebraic data types, pattern
  matching, tail calls, strings and byte views, modules, collections, error
  paths, and Linux/glibc platform roots are present.
- The five workloads in `benchmarks/workloads/` have Talma, C `-O0`, C `-O2`,
  and Rust `-O` peers. Output parity is checked before any timing.
- The current seed is fixed-point checked. The ledger in `TIERS.md` names each
  immediate parent through its `tier/<parent>` tag.

## Build and run

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
bash tests/check.sh
```

The gate builds the current compiler at
`assembler/target/release/talma_compiler`. Compile and link a root with:

```sh
bash talma_build.sh path/to/root.talma -o path/to/program
```

Run the platform gate on a supported Linux/glibc host with
`bash platform/check-platform.sh`.

## Layout

- `current/src/compiler.talma` and `current/lib/cmp/`: current compiler source.
- `current/frozen.clif`: current seed.
- `tests/`: consolidated behavioral fixtures and the `tests/check.sh` gate.
- `TIERS.md`: the root tier ledger; earlier evolution is in git history.
- `assembler/`: the Cranelift assembler and its tests.
- `stdlib/`, `collections/`, `platform/`: live library roots.
- `benchmarks/`: workload sources and the generated root `BENCHMARKS.md` summary.
- `arcs/`: current arc design records and the strings model corpus.
- `docs/`: design, measurement, findings, and provenance documents.
- `tools/check.py`: a small source-balance checker.

## Status

The current seed is 1,733,982 bytes with sha256
`2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`.
`docs/FINDINGS.md` records the open debt. The preserved workload record and its
limits are in `BENCHMARKS.md`; `docs/PERFORMANCE_MILESTONE.md` states the
reframed goal outcomes. No performance claim is made beyond the recorded
conditions.

Talma is released under the GNU Affero General Public License v3.0 only
(`AGPL-3.0-only`). See `LICENSE`.
