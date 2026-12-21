# Smoke tests

Two reference Talma programs in T1 surface syntax. They originally drove T0 development; today they're the regression battery that any future tier (T2+) must keep passing.

## End-to-end workflow (for each test)

```
talma_tier1 < test/golden/factorial.talma > /tmp/factorial.clif
../assembler/target/release/talma_assembler /tmp/factorial.clif /tmp/factorial.o
cc -o /tmp/factorial /tmp/factorial.o      # links libc and produces an executable
/tmp/factorial; echo "exit=$?"             # check expected behavior
```

The `talma_tier1` binary itself comes from feeding `talma_tier1/frozen.clif` (or any byte-equivalent .clif produced by an earlier T1 build) through the assembler.

## What each test exercises

### `factorial.talma`

- `defn`, `let`, `if`
- Integer arithmetic: `icmp-eq`, `isub`, `imul`
- Recursive function calls -- both tail-recursive (`fact-go` calling itself in the `else` branch of `if`) and non-tail (`fact` calling `fact-go`, where the call is the tail position of `fact` so it's tail too -- but `fact-go`'s recursive call inside the else-branch shows the elaborator's tail-detection working through nested ifs)
- Extern function with `noreturn` return type (`exit`)
- `CallConv::Tail` for internal functions, `CallConv::SystemV` for `exit`

Expected behavior: the binary exits with code `(fact 5) = 120`. The input is deliberately small so the result fits cleanly in a u8 exit code -- `fact(10) = 3628800`, which is `0 mod 256` and would mask a real bug as a "successful" exit. To stress-test tail calls separately, run `(fact 1000)` once the basic test passes; the binary should still exit cleanly (the result is meaningless mod 256, but the absence of stack overflow is the signal).

### `hello.talma`

- Top-level `data` declaration with string escapes (`\n`, `\0`)
- `addr-of` for static data
- `extern-data` for libc globals (`stdout`)
- `load-ptr` builtin to dereference a `FILE**`
- `fputs` call via `CallConv::SystemV`

Expected behavior: prints `hello, world\n` and exits with code 0.

## Failure modes that should be caught

- Tail-call lowering bug -> factorial blows the stack on large inputs
- Calling-convention mismatch -> linker accepts but binary segfaults on call into libc
- String-escape bug in lexer -> hello prints garbage or crashes
- Data-section emission bug -> `addr-of` returns the wrong address, prints garbage
