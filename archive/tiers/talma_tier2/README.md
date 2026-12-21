# talma_tier2 — Switch dogfooding pass

T2 adds *no new surface or core feature*. It refactors T1's compiler to use `(switch ...)` everywhere an integer-tag if-chain previously lived. The IR's switch core node already existed in T1, was already used in two places (`lex-one-go` and `parse-expr-go`), and was the natural dogfood site to expand on. T2 is the diff that finishes that job.

> **Status:** in progress.

## Why a separate tier

Per DESIGN.md §2 invariant 4, every tier dogfoods at least one site to use the feature it adds. T1 was the introduction of `(switch ...)` as a core IR node; T2 is the dogfooding pass that exercises that node across the whole compiler.

This is the smallest coherent step — there is no new lexer rule, no new elaborator pass, no new emit case. The diff is purely a code-shape refactor inside `compiler.talma`.

## Scope

In:

- Convert integer-tag if-chains to `(switch ...)`. Targets are the dispatch sites in `parse-list-go`, `parse-byte-list-go`, `elab-expr`, `collect-refs`, `emit-value`, `emit-tail`, `cw-ty`, plus any others where the chain is `(if (icmp-eq tag (tag-X)) ... (if (icmp-eq tag (tag-Y)) ...))`.

Out (deferred to later tiers):

- String/keyword dispatch in `elab-form-go`, `parse-coretype`, `is-builtin`. These compare slices to cstrs, not integer tags, so they can't lower to `(switch ...)` without a separate "intern keywords as ints" tier first.
- Two-way if-chains (e.g. `(if cond1 a (if cond2 b c))` for store-kind selection in `emit-builtin-store`). The boilerplate of a switch is bigger than a 2-way if, and the dogfood point is already made.
- Any new feature. T2's accepted language is exactly T1's accepted language.

## Bootstrap

T2 inherits T1's frozen.clif. The build path:

```sh
# Build a T1 binary from T1's frozen.clif.
../assembler/target/release/talma_assembler ../talma_tier1/frozen.clif /tmp/t1.o
cc -o /tmp/t1.A /tmp/t1.o

# T1.A compiles T2's source -> T2 binary.
/tmp/t1.A < src/compiler.talma > /tmp/t2.clif
../assembler/target/release/talma_assembler /tmp/t2.clif /tmp/t2.o
cc -o /tmp/t2.A /tmp/t2.o

# Fixed-point: T2.A compiles its own source; result must be byte-identical
# to T1.A's output on the same source.
/tmp/t2.A < src/compiler.talma > /tmp/t2.B.clif
cmp /tmp/t2.clif /tmp/t2.B.clif       # T2 fixed-point
```

Note: T2's .clif on `src/compiler.talma` is *not* expected to equal T1's `frozen.clif`. Switch lowering allocates value-ids and blocks differently from icmp+brif chains, so the bytes diverge wherever the source uses `(switch ...)`. The freeze contract is the *fixed-point* (T1-built T2 == T2-built T2), not equality with T1's output.

## Freeze gate

Per DESIGN.md §3:

1. T1.A compiles `src/compiler.talma` -> T2 binary A.
2. A compiles `src/compiler.talma` -> binary B.
3. .clif from A and B must be byte-identical (`cmp` clean).
4. Smoke tests (`test/golden/factorial.talma`, `test/golden/hello.talma`) compile to runnable binaries that produce correct output.
5. The dogfood site (Switch usage in T2's own source) is the *purpose* of this tier; satisfied by construction.

When all four hold, save `frozen.clif`, tag `tier2-frozen`. T1 stays in tree: per DESIGN.md §4.3 the deletion exception is specifically T0→T1 because T0 was in Dart. T1→T2 is a normal additive tier; T1's source stays as a checked-in earlier point on the chain.
