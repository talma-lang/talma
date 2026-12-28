# Talma

Talma is a small self-hosting functional programming language. It compiles to
native code through Cranelift with deterministic compiler-managed reference
counting and no runtime.

## Build and run

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
bash tests/check.sh
```

The gate builds the current compiler at
`assembler/target/release/talma_compiler`. After the gate, compile and link a
root with:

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
- `benchmarks/`: workload sources and current benchmark records.
- `arcs/`: current arc design records and the strings model corpus.
- `tools/check.py`: a small source-balance checker.

## Status

The current seed is 1,535,983 bytes with sha256
`e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`.
`docs/FINDINGS.md` records the open debt. No performance claim is made beyond
the conditions in `benchmarks/compiler/RESULTS.md` and
`docs/PERFORMANCE_DISCIPLINE.md`.

Talma is released under the GNU Affero General Public License v3.0 only
(`AGPL-3.0-only`). See `LICENSE`.
