# Compiler arc closure

The current compiler entry point is `current/src/compiler.talma`; its modules are under `current/lib/cmp/`. The reset gate builds the locked assembler, compiles the compiler, assembles `current/frozen.clif`, links the resulting compiler, and runs `tests/check.sh`.

The compiler source and seed are byte-identical to ledger parent `c5f915c81126188a84303373c5c797fa6c8ef648`. This reset records no compiler feature or performance change.
