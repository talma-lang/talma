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

The crate uses Cranelift 0.138.2 and Rust 1.99.1. The assembler source and
fixtures are under `assembler/src/` and `assembler/tests/`.

## One-caller inlining

Before module declaration, the assembler runs a conservative one-caller CLIF
inliner. It inlines a direct ordinary `call` only when the callee has exactly
one direct call site in the input, is not address-taken by `func_addr`, has no
recursive or outgoing call, and has a body limited to arithmetic/CFG and
ordinary load instructions. Stores, calls, tail calls, indirect calls,
`func_addr`, explicit traps, trapping integer division/remainder, trapping
float-to-integer conversion, atomics, stack slots and stack operations, global
values, fences, sequence points, pinned registers, and aligned, volatile, or
non-default-trap-code loads are excluded. Every out-of-line function and symbol
remains present; the pass performs no dead-code elimination or linkage change.

`TALMA_ASM_INLINE_STATS` is an optional measurement knob. When it is set, the
assembler prints one `inline-pass ...` line to stderr with function, eligible
callee, inlined call-site, preserved-root, and zero DCE counts. It is off by
default and normal assembly stderr stays silent. The positive and fire-on-fault
assembler arms cover a pure arithmetic-plus-load callee and multi-caller,
address-taken, store/RC, call/tail-call, excluded-op, and explicit-trap shapes.
