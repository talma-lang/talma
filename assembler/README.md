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

## Bounded multi-caller inlining

Before module declaration, the assembler runs a conservative bounded CLIF
inliner. It inlines direct ordinary `call` sites whose local callee is never
address-taken by `func_addr` or targeted by `return_call`, has no local,
indirect, tail, or try call in its body, and has a body limited to
arithmetic/CFG, ordinary load and store instructions, explicit unconditional
`trap`, and calls to imported externs declared `;@externfunc ... -> noreturn`.
Any local call, including self-recursion and mutual recursion, makes the callee
ineligible. A callee may have multiple ordinary call sites. Stores, explicit
unconditional traps, and calls to imported `noreturn` externs (such as
`exit(136)`) stay at the call site in source order.

The pass keeps every out-of-line function and symbol and performs no dead-code
elimination or linkage change. The existing exclusions remain: trapping integer
division/remainder, trapping float-to-integer conversion, atomics, stack slots
and stack operations, global values, fences, sequence points, pinned
registers, aligned, volatile, or non-default-trap-code loads and stores, and
calls to imported externs that are not `noreturn`.

The size and instruction cost model uses exact constants:

- `MAX_CALLEE_INSTRUCTIONS = 64`: reject a structurally eligible callee with
  more than 64 instructions, counting terminators, traps, stores, and calls,
  excluding block headers, block parameters, and function-local declarations.
- `MAX_CALLEE_REPLICATION_INSTRUCTIONS = 1024`: reject a structurally eligible
  callee whose instruction count times its ordinary direct call-site count
exceeds 1024.
- `MAX_TOTAL_INLINED_SITES = 256`: leave later eligible call sites as calls
  once the next site would exceed 256 inlined sites.
- `MAX_TOTAL_INLINED_INSTRUCTIONS = 4096`: leave later eligible call sites as
  calls once the next site would make inlined instructions exceed 4096.

Selection order is input function order, block layout order, and instruction
order. Skipped eligible sites stay as calls and the out-of-line callee remains
defined.

`TALMA_ASM_INLINE_STATS` is an optional measurement knob. When it is set, the
assembler prints one `inline-pass ...` line to stderr with input, function,
eligible-callee, inlined-site, preserved-root, zero-DCE, cost-rejected,
cap-rejected-site, and inlined-instruction counts in that order. It is off by
default and normal assembly stderr stays silent. The positive and fire-on-fault
assembler arms cover pure arithmetic-plus-load, multi-caller pure, store leaf,
trap leaf, store/trap ordering, external-noreturn `exit(136)` ordering,
address-taken, tail-call, excluded-op, excluded-store, non-noreturn-extern,
cost-rejection, global-cap, self-recursive, and mutual-recursive shapes.
