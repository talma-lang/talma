# talma_assembler

`talma_assembler` reads Cranelift IR text and writes a linkable object file.

```sh
talma_assembler [--target <id>] <input.clif> <output.o>
```

The supported target identifiers are `linux-glibc-x86_64` and
`linux-glibc-aarch64`. Target selection validates the identifier and host
architecture, and a failed invocation leaves an existing output untouched.
`TALMA_ASM_OPT_LEVEL` accepts `none`, `speed`, and `speed_and_size`.

Build and check it with:

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
bash assembler/check-step.sh
```

The crate uses Cranelift 0.137.1 and Rust 1.99.1. The assembler source and
golden tests are under `assembler/src/` and `assembler/tests/golden/`.
