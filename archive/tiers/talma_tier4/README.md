# talma_tier4 — Destructuring let conversion pass

T4 adds *no new surface or core feature*. It walks T3's compiler and converts every multi-return-unpack site to use `(let (a b) <call> body)` instead of the manual three-step pattern T1 introduced for the threaded-CodeWriter.

> **Status:** in progress.

## Why a separate tier

T3 introduced destructuring let and dogfooded one site (`cwi-iconst`) as the existence proof. The remaining ~80 occurrences of:

```
(let p (cw-fresh-v cw)
  (let cw0 (get-field p 0)
    (let r   (get-field p 1)
      ...body using cw0 and r)))
```

still use the old shape. Per the tier-per-feature contract (DESIGN.md §2 invariant 1), bulk conversion is its own tier — T2 had the same shape for switch.

The win: each conversion drops two lines (the `(get-field p 0)` and `(get-field p 1)` bindings) and removes a hand-named intermediate (`p`). For a site like `emit-call-value`, that's 6+ lines saved, and the function becomes meaningfully shorter to read.

## Scope

In:

- Convert `(let p <multi-return-call> (let X (get-field p 0) (let Y (get-field p 1) BODY)))` to `(let (X Y) <multi-return-call> BODY)` everywhere it appears.
- Same shape with a 3-tuple unpack also covered.
- Drop the now-unused `p` intermediate. If any site reads `p` directly (i.e., not just `(get-field p i)`), keep the manual unpack — destructuring throws the tuple away after extraction.

Out:

- New surface or core changes.
- Conversion of `(let buf-name buf-foo (let other-buf (foo buf-name) ...))` patterns where `buf-name` is read both directly and via accessors. Those aren't multi-return unpacks; leave them.
- Pattern matching (T5).

## Bootstrap

T4 inherits T3's frozen.clif:

```sh
../assembler/target/release/talma_assembler ../talma_tier3/frozen.clif /tmp/t3.o
cc -o /tmp/t3.A /tmp/t3.o
/tmp/t3.A < src/compiler.talma > /tmp/t4.clif
../assembler/target/release/talma_assembler /tmp/t4.clif /tmp/t4.o
cc -o /tmp/t4.A /tmp/t4.o
/tmp/t4.A < src/compiler.talma > /tmp/t4.B.clif
cmp /tmp/t4.clif /tmp/t4.B.clif       # T4 fixed-point
```

## Freeze gate

1. T3.A compiles `src/compiler.talma` → T4 binary A.
2. T4.A self-emit equals T3.A's emit-of-T4-src.
3. T4.B (built from T4.A's clif) self-emit equals T4.A's.
4. Smoke tests run correctly.
5. The dogfood "site" is the entire converted codebase — by construction, T4 makes broad use of T3's surface form, exactly as T2 did with T1's switch core node.
