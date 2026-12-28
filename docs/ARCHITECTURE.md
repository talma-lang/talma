# Architecture

The current compiler root is `current/src/compiler.talma`. Its modules are in
`current/lib/cmp/`: `base`, `borrow`, `bytes`, `data`, `diag`, `elab`, `emit`,
`lexer`, `loader`, `mono`, `names`, `parser`, `prelude`, `rc`, `reuse`,
`typecheck`, `types`, and `unroll`.

The live include roots are `current/lib`, `stdlib/lib`, `collections/lib`, and
`arcs/prereqs/lib`. Platform target roots are under `platform/lib/targets/`.
The assembler is built from `assembler/Cargo.toml` with the pinned Rust
toolchain in `rust-toolchain.toml`.

`tests/check.sh` builds the parent and child compilers from the ledger parent
and the current seed, checks the fixed point and output parity, and runs the
consolidated behavioral suite. `platform/check-platform.sh` checks the supported
host target and its ABI probes. `TIERS.md` names each immediate parent; git
history contains earlier source and seed bytes.
