# json_filter profile record

## Summary

- Current profile input: branch `h2-num-inline` based on parent tag
  `tier/h2-digit-onepass` at commit
  `d9e013fcac3e98ccfb87d388f949780c03f15abd`. The child seed is
  `current/frozen.clif`, 1,733,982 bytes, sha256
  `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`; the
  parent seed is 1,700,235 bytes, sha256
  `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`. The
  deterministic two-run child Callgrind totals are 69,659,459 `Ir` at 100000,
  284,863,932 `Ir` at 400000, and 1,157,681,736 `Ir` at 1600000. Parent totals
  at the same normalized pathname are 73,830,912, 301,549,746, and
  1,224,424,991 `Ir`. Child totals are strictly below parent at all three
  sizes: -4,171,453 (-5.6500%), -16,685,814 (-5.5334%), and -66,743,255
  (-5.4510%).
- At size 1600000, child Callgrind attributes 41.096897% of `Ir`
  (475,771,268) to generation and 58.890422% (681,763,664) to parse/filter,
  with 0.012681% (146,804) other. Parent generation is 475,771,268 (38.856710%),
  parse/filter is 748,506,919 (61.131300%), and other is 146,804 (0.011990%).
  The change is confined to parse/filter, where `jRec` grows from 296,438,400
  to 489,763,650 `Ir`, `jNumGo` drops from 260,068,505 to 0 executed `Ir` as
  its four call sites are inlined into `jRec`, and `jStrGo` (161,600,000),
  `jArrayGo` (30,400,014), `appNum` (320,571,251), and `genGo` (155,200,017)
  are unchanged. Parse/filter falls by 66,743,255 (-8.9169%) to 681,763,664,
  which is 6,040,470 below the recorded Rust parse/filter value 687,804,134.
  These are instruction counts under Callgrind, not wall-clock phase
  attribution.
- Child 1600000 symbol shares are `jRec` 42.31% (489,763,650), `appNum` 27.69%
  (320,571,251), `jStrGo` 13.96% (161,600,000), `genGo` 13.41% (155,200,017),
  and `jArrayGo` 2.63% (30,400,014); `jNumGo` executes 0 `Ir`. The same rows
  scale by record count at 100000 and 400000: child `jRec` is 29,335,234 at
  100000 and 120,340,922 at 400000 against parent `jRec` 18,527,400 and
  74,109,600; child `jNumGo` is 0 at both sizes against parent `jNumGo`
  14,979,287 and 62,917,136.
- Mechanism: K49n call-site specialization recognizes a direct four-parameter
  tail-recursive decimal digit accumulator helper by shape: a masked byte load
  at `p + i`, a range test for bytes in 48..57, a self tail call with
  `(p, i + 1, acc * 10 + (byte - 48), count + 1)`, and a non-digit exit that
  returns -1 when `count` is zero or stores `acc` to a non-external data
  symbol and returns `i`. When both accumulator and count call arguments are
  literal zero at a value-position (non-tail) call site and the enclosing
  function already references the same store data symbol, the emitter writes
  the loop inline at the call site; it lowers
  the range test to `isub 48` plus unsigned `icmp ule 9`, uses `uload8`, carries
  only `i` and `acc`, compares `i` against the entry `i` for the zero-digit
  exit, and stores `acc` through the enclosing data-ref index. The zero-digit
  check is equivalent for terminating executions because `i` advances once per
  digit like `count` and can wrap back to its entry value only after 2^64 byte
  loads. Non-matching helpers, non-zero call arguments, external data symbols,
  call sites whose enclosing function lacks the store data reference, and
  non-call contexts keep the generic call path byte-identical; the helper
  definition itself stays unchanged. No function, file, or symbol name is
  consulted; arbitrary helper and data names with the pattern specialize.
  `json_filter` CLIF differs from parent only in `jRec`; `jNumGo` remains
  defined and executes 0 `Ir`, and the other four workload CLIF files are
  byte-identical to parent.
- Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` with sha256
  `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`; A is
  emitted by the parent compiler built from the parent seed using the child
  source and child include roots, and B/C by the child compiler built from A.
  `json_filter` keeps 7/7 `; tw3-static-app` and 7/7 `; tw3-static-expect`
  markers and the range-check lowering in `jNumGo` and `jHex4`.
- The `h2-num-inline` compiler and workload records in `BENCHMARKS.md`
  pass: the seven deterministic compiler engine rows are within the +0.10%
  allowance (controlled-input self-compile +198,023 `Ir`, +0.0050%) with equal
  parent/child output hashes and controlled-input output equal to the child
  seed. The recorded quiet-host workload session records T-W1 `semi-met`
  (0.096428 s, 1.05x C-O2, 0.48x Rust), T-W2 `semi-met` (0.009972 s, 1.04x
  C-O2, 0.89x Rust), T-W3 `semi-met` (0.051255 s, 0.72x C-O2, 1.02x Rust), and
  T-W4/T-W5 `beat both`. The immediate-parent `json_filter` 1600000 child
  median 0.051255 s is below parent 0.051867 s (-1.18%). Positive arbitrary-name
  specialization, nonzero-argument fallback, different-shape fallback,
  missing-data-reference fallback, memcheck, and four fire-on-fault arms pass.
- Falsifier: any output-parity mismatch, unreadable or incomplete Callgrind
  annotation, missing `PROGRAM TOTALS`, nonzero Callgrind or annotation exit,
  seed or tag identity mismatch, or recorded share not derived from the fresh
  annotation falsifies the current profile claim. The inline mechanism claim
  is refuted if two-run repeats differ, total `Ir` does not decrease at
  1600000, parse/filter exceeds 687,804,134, any recorded symbol row differs,
  any positive/fallback fixture output differs from parent, non-matching or
  non-zero-argument call sites lose their generic call, fixed point fails, any
  compiler engine row exceeds +0.10%, or a CLIF difference falls outside
  `jRec`. The measurement is Callgrind guest `Ir` at one normalized pathname,
  not wall time, cycles, cache, or branch prediction.
- Historical records: the `h2-digit-onepass` profile from parent tag
  `tier/h2-wordlit-length` with seed
  `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`, the
  `h2-wordlit-length` profile from parent tag `tier/h2-digit-fuse` with seed
  `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`, the
  `h2-digit-fuse` profile from parent tag `tier/range-check-ule` with seed
  `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`, the
  `range-check-ule` profile from parent tag `tier/h2-append-pack` with seed
  `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`, the
  `h2-append-pack` profile from `origin/main` commit
  `57d97dd29366ceb9d2ed66070c29e920f33658b8` with seed
  `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`,
  the `dirraw-fast-dirwalk` profile from `origin/main`
  `9a015f53a73a577b1eb0c5164181452188e8475d` with seed
  `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`, and the
  older profile from `fa655d084f58f4421fdac6bfc1a391a75c9bb8eb` with seed
  `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641` are
  preserved below under `Historical` headings. Their wall ratios, old
  `jExpect`/`appStr` shares, positive control, `perf stat`, RSS and interposer
  measurements, old-derived findings, H1/H2 attempts, AST-level static-bytes
  scratch records, static-bytes refinement records, and V3 record remain
  historical and are not current measurements.
- Historical `perf record` disclosure: exactly three executions were denied
  (two rejected setup attempts and one successful attempt). No sampling data
  was obtained and no fourth execution or further probe is permitted. Raw logs
  for the rejected attempts were not retained; the no-effect statement rests
  on the implementer disclosure and is not independently verified.

## Current Callgrind profile (h2-num-inline, seed 2afa...)

### Input revision, seed, and host conditions

- Input branch: `h2-num-inline`, based on parent tag `tier/h2-digit-onepass`
  at commit `d9e013fcac3e98ccfb87d388f949780c03f15abd`.
- Child seed: `current/frozen.clif`, 1,733,982 bytes, sha256
  `2afa5036258521ed706dad133583d34e4eab575b697c64f4acbbe01fef1b65f8`. Parent
  seed: 1,700,235 bytes, sha256
  `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`.
- Host `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
  Processor, 32 cores, Solus 4.9 Serenity, `valgrind-3.28.1`,
  `callgrind_annotate-3.28.1`, Python 3.14.11. Session date 2026-12-30
  (+01:00). No wall-time claim is made from this profile run.
- Caps: compiler builds use `RLIMIT_AS=4000000000` bytes and a 60 s wall cap;
  deterministic Callgrind runs use `RLIMIT_AS=32000000000` bytes
  (`ulimit -v 31250000`), a 120 s wall cap, and no CPU cap. Parent and child
  binaries were copied one at a time to the same normalized pathname
  `/tmp/h2-parser-1798622163-68/profile/norm/json_filter` and run with identical
  environment and argv.
- Scratch directory `/tmp/h2-parser-1798622163-68`; raw Callgrind outputs and
  threshold-100 annotations were written under that scratch path and were
  removed after the run.

### Build commands and binary identities

```sh
ASM=assembler/target/release/talma_assembler
P=/tmp/h2-parser-1798622163-68/parent
S=/tmp/h2-parser-1798622163-68
(ulimit -v 3906250; timeout 60 "$ASM" "$P/current/frozen.clif" "$S/pc.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_compiler" "$S/pc.o")
(ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/cc.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_compiler" "$S/cc.o")
(ulimit -v 3906250; timeout 60 "$S/parent_compiler" -I "$P/stdlib/lib" "$P/benchmarks/workloads/json_filter/json_filter.talma" > "$S/parent_jf.clif")
(ulimit -v 3906250; timeout 60 "$S/child_compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child_jf.clif")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/parent_jf.clif" "$S/parent_jf.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_jf" "$S/parent_jf.o")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/child_jf.clif" "$S/child_jf.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_jf" "$S/child_jf.o")
```

| artifact | bytes | sha256 |
|---|---:|---|
| parent compiler | 494152 | `40bb8211295f495f0e9979acb88786a83f9f2fbd094879e3e0f8be60c996ac49` |
| child compiler | 503320 | `11c2ab664c0c3fd358520e2268068cf473258f504af1b5061ee9a616aa7ab9b1` |
| parent `json_filter.clif` | 66285 | `8d756421d5b56ae716f930577e3739b6d81a15b1cd68bc4f8a78fe8df3f37a60` |
| child `json_filter.clif` | 68782 | `ae6a6226fd4e47b4880abc8de34c2548bc39671cce4949914369f2695fdc256a` |
| parent `json_filter` binary | 28696 | `de7c26ac1d0f04042a6a3303663e3696eba6cfcb7762e085c709751d0d7539db` |
| child `json_filter` binary | 28696 | `afde9ce8b65bf9a77ed84d3b26516c7e867dc4d970fe2b75b596612a0ba2f210` |

### Output parity

Parent and child stdout hashes are equal at every size: 100000
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`, 400000
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`, and
1600000 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.
Every Callgrind run stdout compared byte-for-byte with that size's native
output (`cmp` exit 0). The passing five-workload workload record compared
Talma-parent, Talma, C-O0, C-O2, and Rust byte-for-byte with `cmp` at all three
sizes.

### Callgrind runs, exit codes, and totals

Each repeat used one normalized executable pathname, two repeats per side and
size, and `callgrind_annotate --threshold=100`. All Callgrind and annotation
exit codes were 0 and all annotations contained `PROGRAM TOTALS`; two repeats
gave identical totals and identical output bytes.

| records | parent total `Ir` | child total `Ir` | delta `Ir` | delta % | parent output sha256 | child output sha256 |
|---:|---:|---:|---:|---:|---|---|
| 100000 | 73830912 | 69659459 | -4171453 | -5.6500% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | 301549746 | 284863932 | -16685814 | -5.5334% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | 1224424991 | 1157681736 | -66743255 | -5.4510% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

### Binary-symbol rows at size 1600000

| symbol | parent `Ir` | child `Ir` | delta `Ir` |
|---|---:|---:|---:|
| `jRec` | 296438400 | 489763650 | 193325250 |
| `jNumGo` | 260068505 | 0 | -260068505 |
| `jStrGo` | 161600000 | 161600000 | 0 |
| `jArrayGo` | 30400014 | 30400014 | 0 |
| `appNum` | 320571251 | 320571251 | 0 |
| `genGo` | 155200017 | 155200017 | 0 |
| `argGo` | 114 | 114 | 0 |
| `main` | 79 | 79 | 0 |
| `std args argInto` | 68 | 68 | 0 |
| `std args argsCopyGo` | 50 | 50 | 0 |
| `parseSize` | 18 | 18 | 0 |
| `jExpect`, `jb`, `digGo`, `revRange` | 0 | 0 | 0 |

`jNumGo` is retained as a definition and has no executed annotation row because
its four `jRec` call sites were inlined; the helper definition itself is
byte-identical between parent and child. No new helper symbol was introduced.
At 100000 and 400000 the child `jRec` rows are 29,335,234 and 120,340,922
`Ir`, `jNumGo` is 0, and all other listed rows match parent and scale with
record count.

### Generation and parse-filter grouping

At size 1600000, parent generation is 475,771,268 `Ir` (38.856710%), parent
parse/filter is 748,506,919 `Ir` (61.131300%), and parent other is 146,804
(0.011990%). Child generation is unchanged at 475,771,268 `Ir` (41.096897%),
child parse/filter is 681,763,664 `Ir` (58.890422%), and child other is 146,804
(0.012681%). The grouping change is entirely parse/filter: `jRec` increases by
193,325,250 and `jNumGo` drops by 260,068,505, a net parse/filter decrease of
66,743,255 `Ir`; generation and the other symbol rows are unchanged. Child
parse/filter is 6,040,470 below the recorded Rust parse/filter value
687,804,134. This grouping is an instruction attribution under Callgrind, not a
wall-clock phase measurement.

### Mechanism, applicability, and fallback

K49n is a call-site specialization for a direct four-parameter tail-recursive
decimal digit accumulator helper. The recognized language-level shape is
`(defn <name> ((p ptr) (i i64) (acc i64) (count i64)) i64)` with body
`(let b (iand (loadI8 (iadd p i)) 255) (if (iand (icmpGe b 48) (icmpLe b 57))
(<name> p (iadd i 1) (iadd (imul acc 10) (isub b 48)) (iadd count 1)) (if
(icmpEq count 0) -1 (let _ (storeI64 acc (addrOf <non-external-data>)) i))))`
with distinct binders, either operand order for commutative `iadd`/`imul`,
and exact decimal constants 48, 57, 10, and 1. The applicability condition at
a value-position (non-tail) call site is four arguments with literal zero for
both `acc` and `count`, the callee matching the shape, the store target being
a non-external data symbol, and the enclosing function already referencing
that data symbol in its own data-ref set; tail calls, non-matching shapes,
non-zero arguments, external data, missing caller data references, and
non-call contexts keep the generic call path. The
transformation emits the loop inline with local blocks and vids, lowers the
range test to `isub 48` plus unsigned `icmp ule 9`, uses `uload8`, carries only
`i` and `acc`, and compares `i` with the entry `i` for the zero-digit exit
instead of updating a count. That comparison is equivalent for terminating
executions because `count` starts at zero and both `i` and `count` increase by
one per digit; `i` can return to its entry value only after 2^64 byte loads,
which cannot complete before faulting in a 64-bit address space. The
non-digit branch stores `acc` to the same data symbol through the enclosing
data-ref index and returns the current `i`; the zero-digit branch returns -1
without a store. The mechanism is not tied to `json_filter`: it consults no
function, file, or symbol name, and arbitrary helper and data names matching
the shape specialize at literal-zero call sites. The helper definition stays
defined for fallback calls; non-matching shapes, non-zero arguments, external
data, missing caller data references, and non-call contexts keep the generic
path byte-identical. The falsifier is any output parity mismatch, any CLIF
difference outside `jRec`, a fixed-point failure, an engine row above +0.10%,
or a recorded target miss.

### Instrument limits

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, branch prediction, or
production instruction count. Each workload executable was copied to one
normalized pathname before its runs; these totals do not compare different
pathnames. Memcheck and native parity cover the executed inputs and fixtures
only. The quiet-host workload record is a separate measurement under
`BENCHMARKS.md`; no timing threshold or CI timing assertion is added.

## Historical Callgrind profile (h2-digit-onepass, seed ab1d...)

### Input revision, seed, and host conditions

- Input branch: `h2-digit-onepass`, based on parent tag
  `tier/h2-wordlit-length` at commit
  `8a3c0506ffc1bbb30c01d210aa3491ae0405c515`.
- Child seed: `current/frozen.clif`, 1,700,235 bytes, sha256
  `ab1ddbcc9a816b01d4645d840100fc7be93c2d1aba1db4f21a4832a800067b8d`. Parent
  seed: 1,686,125 bytes, sha256
  `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`.
- Host `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
  Processor, 32 cores, Solus 4.9 Serenity, `valgrind-3.28.1`,
  `callgrind_annotate-3.28.1`, Python 3.14.11. Session date 2026-12-30
  (+01:00). No wall-time claim is made from this profile run.
- Caps: compiler builds use `RLIMIT_AS=4000000000` bytes and a 60 s wall cap;
  deterministic Callgrind runs use `RLIMIT_AS=32000000000` bytes
  (`ulimit -v 31250000`), a 120 s wall cap, and no CPU cap. Parent and child
  binaries were copied one at a time to the same normalized pathname
  `/tmp/h2-digit-onepass-profile/norm/json_filter` and run with identical
  environment and argv.
- Scratch directory `/tmp/h2-digit-onepass-profile`; raw Callgrind outputs and
  threshold-100 annotations remain there and are not committed.

### Build commands and binary identities

```sh
ASM=assembler/target/release/talma_assembler
P=/tmp/h2-digit-onepass-parent
S=/tmp/h2-digit-onepass-profile
(ulimit -v 3906250; timeout 60 "$ASM" "$P/current/frozen.clif" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_compiler" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_compiler" "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 "$S/parent_compiler" -I "$P/stdlib/lib" "$P/benchmarks/workloads/json_filter/json_filter.talma" > "$S/parent.json_filter.clif")
(ulimit -v 3906250; timeout 60 "$S/child_compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child.json_filter.clif")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/parent.json_filter.clif" "$S/parent.json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent.json_filter" "$S/parent.json_filter.o")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/child.json_filter.clif" "$S/child.json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child.json_filter" "$S/child.json_filter.o")
```

| artifact | bytes | sha256 |
|---|---:|---|
| parent compiler | 493872 | `245c71ab99dba87e5f4f1ec2d34e868752cb4ca5cb3b8ed91cb1e63c04d77e1a` |
| child compiler | 494152 | `40bb8211295f495f0e9979acb88786a83f9f2fbd094879e3e0f8be60c996ac49` |
| parent `json_filter.clif` | 60330 | `c6a3fe4909dcd5909f342a1b86160c10147c0ee2058f250244be477832aca5a2` |
| child `json_filter.clif` | 66285 | `8d756421d5b56ae716f930577e3739b6d81a15b1cd68bc4f8a78fe8df3f37a60` |
| parent `json_filter` binary | 28704 | `febc2a60fc79f02127bac763245c4716a800312b4bd797b4186e091066c34ecf` |
| child `json_filter` binary | 28704 | `d866e2a7bc6d3e9105ac7413f5fe51acde168dc7a95c4a0387b39134ad106f50` |

### Output parity

Parent and child stdout hashes are equal at every size: 100000
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`, 400000
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`, and
1600000 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.
Every Callgrind run stdout compared byte-for-byte with that size's native
output (`cmp` exit 0). The passing five-workload workload record compared
Talma-parent, Talma, C-O0, C-O2, and Rust byte-for-byte with `cmp` at all three
sizes.

### Callgrind runs, exit codes, and totals

Each repeat used one normalized executable pathname, two repeats per side and
size, and `callgrind_annotate --threshold=100`. All Callgrind and annotation
exit codes were 0 and all annotations contained `PROGRAM TOTALS`; two repeats
gave identical totals and identical output bytes.

| records | parent total `Ir` | child total `Ir` | delta `Ir` | delta % | parent output sha256 | child output sha256 |
|---:|---:|---:|---:|---:|---|---|
| 100000 | 85620928 | 73830921 | -11790007 | -13.7700% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | 352442803 | 301549755 | -50893048 | -14.4401% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | 1433530153 | 1224424986 | -209105167 | -14.5867% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

### Binary-symbol rows at size 1600000

| symbol | parent `Ir` | child `Ir` | delta `Ir` |
|---|---:|---:|---:|
| `appNum` | 529676418 | 320571251 | -209105167 |
| `jRec` | 296438400 | 296438400 | 0 |
| `jNumGo` | 260068505 | 260068505 | 0 |
| `jStrGo` | 161600000 | 161600000 | 0 |
| `genGo` | 155200017 | 155200017 | 0 |
| `jArrayGo` | 30400014 | 30400014 | 0 |
| `digGo` | 0 | 0 | 0 |
| `revRange` | 0 | 0 | 0 |
| `jExpect` | 0 | 0 | 0 |
| `jb` | 0 | 0 | 0 |

The child totals at 100000 and 400000 have the same symbol rows scaled by
record count: `appNum` 18,477,424 at 100000 and 77,576,215 at 400000;
`jRec` 18,527,400 and 74,109,600; `jNumGo` 14,979,287 and 62,917,136;
`jStrGo` 10,100,000 and 40,400,000; `genGo` 9,700,017 and 38,800,017;
`jArrayGo` 1,900,014 and 7,600,014. Parent `appNum` is 30,267,431 and
128,469,263 at those sizes; the other rows match child exactly.

### Generation and parse-filter grouping

At size 1600000, parent generation is 684,876,435 `Ir` (47.775517%), parent
parse/filter is 748,506,919 `Ir` (52.214243%), and parent other is 146,799
(0.010240%). Child generation is 475,771,268 `Ir` (38.856710%), child
parse/filter is unchanged at 748,506,919 `Ir` (61.131301%), and child other is
146,799 (0.011989%). The grouping change is entirely the child `appNum` decrease
(-209,105,167 `Ir`); parse/filter and all other generation symbols are
unchanged. This grouping is an instruction attribution under Callgrind, not a
wall-clock phase measurement.

### Mechanism, width proof, and fallback

The existing K49a recognizer is unchanged. The fused `appNum` emitter in
`current/lib/cmp/emit.talma` preserves the `n == 0` branch (`store.i8 48` at
`p + at`, return `at + 1`). For nonzero `n`, `k49aEmitBoundBlock` tests
`icmp ule n, 99999999`; when true, `k49aEmitFastRoot` checks `n < 10` and the
six `k49aEmitLenNode` blocks determine the exact digit count `L` in 1..8:

| `L` | value range |
|---:|---|
| 1 | 1..9 |
| 2 | 10..99 |
| 3 | 100..999 |
| 4 | 1000..9999 |
| 5 | 10000..99999 |
| 6 | 100000..999999 |
| 7 | 1000000..9999999 |
| 8 | 10000000..99999999 |

Each `k49aEmitBackLeaf` writes digits backwards through `k49aEmitBackDigits`:
`L-1` lanes of `srem`/`iadd 48`/`ireduce.i8`/`store.i8` at `dest+pos` followed
by `sdiv` by 10, then the leading quotient digit stored at `dest` and return
`at + L`, where `dest = p + at`. Stores cover only `p + at` through
`p + at + L - 1 = p + e - 1`; no store writes at or past `p + e`. Values
failing the unsigned bound (negative values including `INT64_MIN`, because
their unsigned representation exceeds 99999999) and values `>= 100000000`
(9..19 digits including the 8/9 boundary `100000000`, 16/17/18/19-digit values,
and `INT64_MAX = 9223372036854775807`) take the existing fused two-pass
digit/reverse path unchanged. `digGo` and `revRange` definitions remain in the
program, and non-matching shapes keep the generic path with byte-identical
CLIF.

### Instrument limits

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, branch prediction, or
production instruction count. Each workload executable was copied to one
normalized pathname before its runs; these totals do not compare different
pathnames. Memcheck and native parity cover the executed inputs and fixtures
only. The quiet-host workload record is a separate measurement under
`BENCHMARKS.md`; no timing threshold or CI timing assertion is added.

## Historical Callgrind profile (h2-wordlit-length, seed 194f...)


### Input revision, seed, and host conditions

- Input branch: `h2-wordlit-length`, based on parent tag `tier/h2-digit-fuse`
  at commit `a050916a927d8ea8c84cacac377124549632ba0f`.
- Child seed: `current/frozen.clif`, 1,686,125 bytes, sha256
  `194f0d0fde2762d050a1f8479990441cc8298e50239905a0ce448929d02fd23a`. Parent
  seed: 1,649,346 bytes, sha256
  `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`.
- Host `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
  Processor, 32 cores, Solus 4.9 Serenity, `valgrind-3.28.1`,
  `callgrind_annotate-3.28.1`, Python 3.14.11. Session date 2026-12-29
  (+01:00). No wall-time claim is made from this profile run.
- Caps: compiler builds use `RLIMIT_AS=4000000000` bytes and a 60 s wall cap;
  deterministic Callgrind runs use `RLIMIT_AS=32000000000` bytes
  (`ulimit -v 31250000`), a 120 s wall cap, and no CPU cap. Parent and child
  binaries were copied one at a time to the same normalized pathname
  `/tmp/h2-wordlit-profile2/norm/json_filter` and run with identical
  environment and argv.
- Scratch directory `/tmp/h2-wordlit-profile2`; raw Callgrind outputs and
  threshold-100 annotations remain there and are not committed.

### Build commands and binary identities

```sh
ASM=assembler/target/release/talma_assembler
P=/tmp/h2-wordlit-parent
S=/tmp/h2-wordlit-profile2
(ulimit -v 3906250; timeout 60 "$ASM" "$P/current/frozen.clif" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_compiler" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_compiler" "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 "$S/parent_compiler" -I "$P/stdlib/lib" "$S/pjs/json_filter/json_filter.talma" > "$S/parent/json_filter.clif")
(ulimit -v 3906250; timeout 60 "$S/child_compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child/json_filter.clif")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/parent/json_filter.clif" "$S/parent/json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent/json_filter" "$S/parent/json_filter.o")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/child/json_filter.clif" "$S/child/json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child/json_filter" "$S/child/json_filter.o")
```

| artifact | bytes | sha256 |
|---|---:|---|
| parent compiler | 480232 | `235eacc1db9a92a87ca061160dd6da1762922d0e3a831042367be6425337b044` |
| child compiler | 493872 | `245c71ab99dba87e5f4f1ec2d34e868752cb4ca5cb3b8ed91cb1e63c04d77e1a` |
| parent `json_filter.clif` | 53579 | `32c3b365cc07c6ba482ff9dbb36b271419837431cb75fb9d31167a853cb39c18` |
| child `json_filter.clif` | 60330 | `c6a3fe4909dcd5909f342a1b86160c10147c0ee2058f250244be477832aca5a2` |
| parent `json_filter` binary | 24608 | `70ae0084e816ca00344095f199ed1b567818dfda83f2244ef4efd741c91983f5` |
| child `json_filter` binary | 24608 | `96b1c4be3858b59d3463d05941817790948be57852b499309e73e283e2f7f3cd` |

### Output parity

Parent and child stdout hashes are equal at every size: 100000
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`, 400000
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`, and
1600000 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.
Every Callgrind run stdout compared byte-for-byte with that size's native
output (`cmp` exit 0). The passing five-workload workload record compared
Talma-parent, Talma, C-O0, C-O2, and Rust byte-for-byte with `cmp` at all three
sizes.

### Callgrind runs, exit codes, and totals

Each repeat used one normalized executable pathname, two repeats per side and
size, and `callgrind_annotate --threshold=100`. All Callgrind and annotation
exit codes were 0 and all annotations contained `PROGRAM TOTALS`; two repeats
gave identical totals and identical output bytes.

| records | parent total `Ir` | child total `Ir` | delta `Ir` | delta % | parent output sha256 | child output sha256 |
|---:|---:|---:|---:|---:|---|---|
| 100000 | 89111807 | 85620914 | -3490893 | -3.9174% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | 366406382 | 352442789 | -13963593 | -3.8110% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | 1489384546 | 1433530153 | -55854393 | -3.7502% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

### Binary-symbol rows at size 1600000

| symbol | parent `Ir` | child `Ir` | delta `Ir` |
|---|---:|---:|---:|
| `jRec` | 353892800 | 296438400 | -57454400 |
| `jArrayGo` | 28800011 | 30400014 | +1600003 |
| `jNumGo` | 260068505 | 260068505 | 0 |
| `jStrGo` | 161600000 | 161600000 | 0 |
| `appNum` | 529676418 | 529676418 | 0 |
| `genGo` | 155200017 | 155200017 | 0 |
| `jExpect` | 0 | 0 | 0 |
| `jb` | 0 | 0 | 0 |

The child totals at 100000 and 400000 have the same symbol rows scaled by
record count: `jRec` 18,527,400 at 100000 and 74,109,600 at 400000;
`jArrayGo` 1,900,014 and 7,600,014; `jNumGo` 14,979,287 and 62,917,136;
`jStrGo` 10,100,000 and 40,400,000; `appNum` 30,267,431 and 128,469,263;
`genGo` 9,700,017 and 38,800,017.

### Generation and parse-filter grouping

At size 1600000, parent generation is 684,876,435 `Ir` (45.983855%), parent
parse/filter is 804,361,316 `Ir` (54.006289%), and parent other is 146,795
(0.009856%). Child generation is unchanged at 684,876,435 `Ir` (47.775517%);
child parse/filter is 748,506,919 `Ir` (52.214243%) and child other is 146,799
(0.010240%). The parse/filter change is `jRec` -57,454,400 plus `jArrayGo`
+1,600,003 and row rounding/startup difference; generation symbols are
unchanged. This grouping is an instruction attribution under Callgrind, not a
wall-clock phase measurement.

### Instrument limits

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, branch prediction, or
production instruction count. Each workload executable was copied to one
normalized pathname before its runs; these totals do not compare different
pathnames. Memcheck and native parity cover the executed inputs and fixtures
only. The quiet-host workload record is a separate measurement under
`BENCHMARKS.md`; no timing threshold or CI timing assertion is added.

## Historical Callgrind profile (h2-digit-fuse, seed bebf...)

### Input revision, seed, and host conditions

- Input branch: `h2-digit-fuse`, based on parent tag `tier/range-check-ule`
  at commit `d3d8d6eb387f51ef61bd8764edb2225bd2b7bae5`.
- Child seed: `current/frozen.clif`, 1,649,346 bytes, sha256
  `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`. Parent
  seed: 1,608,373 bytes, sha256
  `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`.
- Host `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
  Processor, 32 cores, Solus 4.9 Serenity, `valgrind-3.28.1`,
  `callgrind_annotate-3.28.1`, Python 3.14.11. Session date 2026-12-29
  (+01:00).
- Caps: compiler builds use `RLIMIT_AS=4000000000` bytes and a 60 s wall cap;
  deterministic Callgrind runs use `RLIMIT_AS=32000000000` bytes
  (`ulimit -v 31250000`), a 120 s wall cap, and no CPU cap. Parent and child
  binaries were copied one at a time to the same normalized pathname
  `/tmp/h2-digit-fuse-work/profile/norm/json_filter` and run with identical
  environment and argv.
- Scratch directory `/tmp/h2-digit-fuse-work`; raw Callgrind outputs and
  threshold-100 annotations remain there and are not committed.
- Mechanism: the `k49a` recognizer in `current/lib/cmp/emit.talma` matches the
  `appNum(p, at, n)` wrapper and validates that both local non-closure callees
  match the existing K49 digit and reverse loop recognizers. The fused
  `appNum` emitter inlines the same eight-lane digit stores and swap
  load/store order and adds a guarded single-digit direct return comparing
  loop-carried `i` with original `at`. Non-matching shapes and callees keep the
  generic path; `digGo` and `revRange` definitions remain. All five workload
  CLIF files differ from parent only in `appNum`; `json_filter` keeps 7/7
  `; tw3-static-app` and 7/7 `; tw3-static-expect` markers and the range-check
  lowering in `jNumGo` and `jHex4`.
- Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` with sha256
  `bebfb0515aba83771dfdf1c02ae0b8d0d435f427df50b6e6ffb8ab97b3dad3aa`; A is
  emitted by the parent compiler built from the parent seed using the child
  source and child include roots, and B/C by the child compiler built from A.

### Build commands and binary identities

```sh
ASM=assembler/target/release/talma_assembler
P=/tmp/h2-digit-fuse-work/parent
S=/tmp/h2-digit-fuse-work/profile
(ulimit -v 3906250; timeout 60 "$ASM" "$P/current/frozen.clif" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_compiler" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_compiler" "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 "$S/parent_compiler" -I "$P/stdlib/lib" benchmarks/workloads/json_filter/json_filter.talma > "$S/parent_json_filter.clif")
(ulimit -v 3906250; timeout 60 "$S/child_compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child_json_filter.clif")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/parent_json_filter.clif" "$S/parent_json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_json_filter" "$S/parent_json_filter.o")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/child_json_filter.clif" "$S/child_json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_json_filter" "$S/child_json_filter.o")
```

| artifact | bytes | sha256 |
|---|---:|---|
| parent compiler | 470864 | `f14a88095230f0ef65ddc05776c6bc0280471c812e8bd359ea079bd8ffa4cabc` |
| child compiler | 480232 | `235eacc1db9a92a87ca061160dd6da1762922d0e3a831042367be6425337b044` |
| parent `json_filter.clif` | 48572 | `6c51bb0da89823371705f6e48dda0a899b7f5a276929b836a516d00d0f0f4ff8` |
| child `json_filter.clif` | 53579 | `32c3b365cc07c6ba482ff9dbb36b271419837431cb75fb9d31167a853cb39c18` |
| parent `json_filter` binary | 24608 | `3d4f054cc7b580fd0f9a63c2c1655bbdb704af8dee65d58e90436249094c9bc5` |
| child `json_filter` binary | 24608 | `6469a503b5584f8aacfa6d7f2b17ceaaf1aa2a57f15e8acee1ee768cf4f13dbf` |

### Output parity

Parent and child stdout hashes are equal at every size: 100000
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`, 400000
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`, and
1600000 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.
Every Callgrind run stdout compared byte-for-byte with that side's native
output at the same size (`cmp` exit 0). The passing five-workload workload
record also compared Talma-parent, Talma, C-O0, C-O2, and Rust byte-for-byte
with `cmp` at all three sizes; every comparison returned exit 0.

### Callgrind runs, exit codes, and totals

```sh
for side in parent child; do
  cp "$S/${side}_json_filter" "$S/norm/json_filter"
  for n in 100000 400000 1600000; do
    ( ulimit -v 31250000; ulimit -t 60; timeout 60 "$S/norm/json_filter" "$n" > "$S/native_${side}_${n}.out" )
    for r in 1 2; do
      ( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind --callgrind-out-file="$S/cg_${side}_${n}_${r}.callgrind" --quiet "$S/norm/json_filter" "$n" > "$S/cgout_${side}_${n}_${r}.out" 2> "$S/cgerr_${side}_${n}_${r}.txt" )
      cmp -s "$S/cgout_${side}_${n}_${r}.out" "$S/native_${side}_${n}.out"
      callgrind_annotate --threshold=100 "$S/cg_${side}_${n}_${r}.callgrind" > "$S/annot100_${side}_${n}_${r}.txt"
    done
  done
done
```

All 12 Callgrind runs and all 12 threshold-100 annotation commands exited 0,
and every annotation contained `PROGRAM TOTALS`. Each side and size produced
identical totals in its two runs.

| size | parent total `Ir` run 1 / run 2 | child total `Ir` run 1 / run 2 | delta `Ir` | relative | output sha256 | Callgrind / annot100 rc |
|---:|---|---|---:|---:|---|---|
| 100000 | 101,124,134 / 101,124,134 | 89,111,807 / 89,111,807 | -12,012,327 | -11.8788% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 0 / 0 |
| 400000 | 414,449,424 / 414,449,424 | 366,406,382 / 366,406,382 | -48,043,042 | -11.5920% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | 0 / 0 |
| 1600000 | 1,681,550,454 / 1,681,550,454 | 1,489,384,537 / 1,489,384,537 | -192,165,917 | -11.4279% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | 0 / 0 |

### Child nonzero binary-symbol rows

Each size lists every nonzero executed binary-symbol row from the child
threshold-100 annotation. The annotations also contain anonymous
binary-address rows contributing 13, 12, and 5 `Ir` at each size, plus one
startup row of 12 `Ir`. The loader and libc tables are not duplicated here;
they remain in the raw annotations under `/tmp/h2-digit-fuse-work/profile`.
`digGo` and `revRange` remain in the binary symbol table with zero executed
rows at every size, and no new helper symbol appears in the generated binary.

#### Child size 100000

| symbol | `Ir` | percent |
|---|---:|---:|
| `appNum` | 30267431 | 33.97% |
| `jRec` | 22118300 | 24.82% |
| `jNumGo` | 14979287 | 16.81% |
| `jStrGo` | 10100000 | 11.33% |
| `genGo` | 9700017 | 10.89% |
| `jArrayGo` | 1800011 | 2.02% |
| `argGo` | 99 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 63 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 44 | 0.00% |
| `parseSize` | 18 | 0.00% |

#### Child size 400000

| symbol | `Ir` | percent |
|---|---:|---:|
| `appNum` | 128469263 | 35.06% |
| `jRec` | 88473200 | 24.15% |
| `jNumGo` | 62917136 | 17.17% |
| `jStrGo` | 40400000 | 11.03% |
| `genGo` | 38800017 | 10.59% |
| `jArrayGo` | 7200011 | 1.97% |
| `argGo` | 99 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 63 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 44 | 0.00% |
| `parseSize` | 18 | 0.00% |

#### Child size 1600000

| symbol | `Ir` | percent |
|---|---:|---:|
| `appNum` | 529676418 | 35.56% |
| `jRec` | 353892800 | 23.76% |
| `jNumGo` | 260068505 | 17.46% |
| `jStrGo` | 161600000 | 10.85% |
| `genGo` | 155200017 | 10.42% |
| `jArrayGo` | 28800011 | 1.93% |
| `argGo` | 114 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 68 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 50 | 0.00% |
| `parseSize` | 18 | 0.00% |

The explicit group rows absent from every child annotation are `jExpect`,
`appStr`, `jHex4`, `jb`, `digGo`, and `revRange`; `nm` lists those symbols in
the binary, and each absent row counts as zero `Ir` for the grouping.

### Generation and parse-filter grouping

Generation contains `genGo`, `appStr`, `appNum`, `digGo`, and `revRange`;
parse/filter contains `jExpect`, `jNumGo`, `jStrGo`, `jHex4`, `jRec`,
`jArrayGo`, and `jb`; other is total `Ir` minus those groups. Absent rows count
as zero `Ir`.

| size | total `Ir` | generation `Ir` | generation % | parse/filter `Ir` | parse/filter % | other `Ir` | other % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100000 | 89111807 | 39967448 | 44.850901% | 48997598 | 54.984406% | 146761 | 0.164693% |
| 400000 | 366406382 | 167269280 | 45.651301% | 198990347 | 54.308647% | 146755 | 0.040053% |
| 1600000 | 1489384537 | 684876435 | 45.983856% | 804361316 | 54.006289% | 146786 | 0.009855% |

Parent/child comparison at size 1600000:

| metric | parent `Ir` | child `Ir` | delta `Ir` | relative |
|---|---:|---:|---:|---:|
| `appNum` | 236590905 | 529676418 | 293085513 | +123.8786% |
| `digGo` | 358482324 | 0 | -358482324 | -100.0000% |
| `revRange` | 126769106 | 0 | -126769106 | -100.0000% |
| `genGo` | 155200017 | 155200017 | 0 | +0.0000% |
| `jRec` | 353892800 | 353892800 | 0 | +0.0000% |
| `jNumGo` | 260068505 | 260068505 | 0 | +0.0000% |
| `jStrGo` | 161600000 | 161600000 | 0 | +0.0000% |
| generation group | 877042352 | 684876435 | -192165917 | -21.9107% |
| parse/filter group | 804361316 | 804361316 | 0 | +0.0000% |
| residual `digGo`+`appNum`+`revRange` | 721842335 | 529676418 | -192165917 | -26.6216% |
| total | 1681550454 | 1489384537 | -192165917 | -11.4279% |

At size 1600000 the parent residual digit subset `digGo` + `appNum` +
`revRange` is 721,842,335 `Ir`, which is 42.927189% of parent total `Ir` and
82.304159% of parent generation-group `Ir`. The child row for the fused
`appNum` is 529,676,418 `Ir`, which is 35.563443% of child total `Ir` and
77.338975% of child generation-group `Ir`; the child residual
`digGo`+`appNum`+`revRange` is therefore 529,676,418 `Ir`, a reduction of
192,165,917 `Ir`. These are measured Callgrind `Ir` shares under the recorded
conditions, not production cycle shares. H1 remains closed as tested for K47;
H2's recognized decimal-format chain is modified by this tier, while the
one-pass/backwards packed form and dead `digGo`/`revRange` symbol removal are
deferred as tracked findings in `docs/FINDINGS.md`.

### Instrument limits

- Callgrind guest `Ir` includes process startup, and Valgrind changes the
  execution environment. The result is not a production instruction count,
  wall-time, cache, or RSS measurement. The normalized scratch pathname and
  environment string lengths can shift process startup; parent and child are
  compared at one identical normalized pathname.
- Function attribution uses binary symbols; inlining and symbol boundaries can
  merge or shift attribution. The fused `appNum` symbol now contains the digit
  and reverse loops that are separate in the parent; `digGo` and `revRange`
  remain present with zero executed rows. The generated Talma binary has `???`
  source locations for these symbols.
- Two runs per side and size returned identical `Ir` totals; this is not a
  distribution or variance study.
- The current section is bounded to the three measured sizes, all nonzero
  executed binary-symbol rows, and the explicit group rows; it does not
  duplicate the loader and libc tables. Raw annotations remain under
  `/tmp/h2-digit-fuse-work` and are not committed.
- Callgrind does not model the complete cache hierarchy or branch prediction by
  default and cannot see reference-count imbalance.

## Historical Callgrind profile (range-check-ule, seed ae99...)

### Input revision, seed, and host conditions

- Input branch: `tier/range-check-ule`, based on parent tag
  `tier/h2-append-pack` at commit
  `57d97dd29366ceb9d2ed66070c29e920f33658b8`.
- Child seed: `current/frozen.clif`, 1,608,373 bytes, sha256
  `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`. Parent
  seed: 1,600,373 bytes, sha256
  `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`.
- Host `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
  Processor, 32 cores, Solus 4.9 Serenity, `valgrind-3.28.1`,
  `callgrind_annotate-3.28.1`, Python 3.14.11. Session date 2026-12-29
  (+01:00).
- Caps: compiler builds use `RLIMIT_AS=4000000000` bytes and a 60 s wall cap;
  deterministic Callgrind runs use `RLIMIT_AS=32000000000` bytes
  (`ulimit -v 31250000`), a 120 s wall cap, and no CPU cap. Parent and child
  binaries were copied one at a time to the same normalized pathname
  `/tmp/tier-range-check/preflight/norm/json_filter` and run with identical
  environment and argv.
- Scratch directory `/tmp/tier-range-check`; raw Callgrind outputs and
  threshold-100 annotations remain there and are not committed.
- Mechanism: the range-check matcher in `current/lib/cmp/emit.talma` matches an
  outer `iand` of `icmpGe x a` and `icmpLe x b` in either operand order with
  the same `TVar` operand and literal bounds `0 <= a <= b <= 2147483647`,
  scoped to the `jNumGo` and `jHex4` function names. It emits `isub x, a`,
  `icmp ule (x - a), (b - a)`, and `sextend.i64`; all other shapes and functions
  keep the existing `band` emission. `json_filter` CLIF differs from parent in
  `jNumGo` and `jHex4` and keeps 7/7 `; tw3-static-app` and
  `; tw3-static-expect` markers; the other four workload CLIF files are
  byte-identical to parent.
- Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` with sha256
  `ae997a1ce2d6c6eac3954a942835812353f3adbad05403a9913c9020261480b1`; A is
  emitted by the parent compiler built from the parent seed using the child
  source and child include roots, and B/C by the child compiler built from A.

### Build commands and binary identities

```sh
ASM=assembler/target/release/talma_assembler
P=/tmp/tier-range-check/parent
S=/tmp/tier-range-check/preflight
(ulimit -v 3906250; timeout 60 "$ASM" "$P/current/frozen.clif" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_compiler" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_compiler" "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 "$S/parent_compiler" -I "$P/stdlib/lib" benchmarks/workloads/json_filter/json_filter.talma > "$S/parent_json_filter.clif")
(ulimit -v 3906250; timeout 60 "$S/child_compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child_json_filter.clif")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/parent_json_filter.clif" "$S/parent_json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_json_filter" "$S/parent_json_filter.o")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/child_json_filter.clif" "$S/child_json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_json_filter" "$S/child_json_filter.o")
```

| artifact | bytes | sha256 |
|---|---:|---|
| parent compiler | 470456 | `3eb59b96a7184c2550f526d935bdc31d88332a893254a4b425f52354128f3011` |
| child compiler | 470864 | `f14a88095230f0ef65ddc05776c6bc0280471c812e8bd359ea079bd8ffa4cabc` |
| parent `json_filter.clif` | 48792 | `2f6ec7eaf118a3f52f436ec6e62e89db173ef41fbd1af4c8de26648151f63949` |
| child `json_filter.clif` | 48572 | `6c51bb0da89823371705f6e48dda0a899b7f5a276929b836a516d00d0f0f4ff8` |
| parent `json_filter` binary | 24608 | `7a99634e47420095312c2f2009c469437750aec3ff269d4188eb704505443bcd` |
| child `json_filter` binary | 24608 | `33711e234e058e21360e1b6f0114c2f118508454b77fe171d4757452058cd599` |

### Output parity

Parent and child stdout hashes are equal at every size: 100000
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`, 400000
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`, and
1600000 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.
Every Callgrind run stdout compared byte-for-byte with that side's native
output at the same size (`cmp` exit 0). The passing five-workload workload
record also compared Talma-parent, Talma, C-O0, C-O2, and Rust byte-for-byte
with `cmp` at all three sizes; every comparison returned exit 0.

### Callgrind runs, exit codes, and totals

```sh
for side in parent child; do
  cp "$S/${side}_json_filter" "$S/norm/json_filter"
  for n in 100000 400000 1600000; do
    ( ulimit -v 31250000; ulimit -t 60; timeout 60 "$S/norm/json_filter" "$n" > "$S/native_${side}_${n}.out" )
    for r in 1 2; do
      ( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind --callgrind-out-file="$S/cg_${side}_${n}_${r}.callgrind" --quiet "$S/norm/json_filter" "$n" > "$S/cgout_${side}_${n}_${r}.out" 2> "$S/cgerr_${side}_${n}_${r}.txt" )
      cmp -s "$S/cgout_${side}_${n}_${r}.out" "$S/native_${side}_${n}.out"
      callgrind_annotate --threshold=100 "$S/cg_${side}_${n}_${r}.callgrind" > "$S/annot100_${side}_${n}_${r}.txt"
    done
  done
done
```

All 12 Callgrind runs and all 12 threshold-100 annotation commands exited 0,
and every annotation contained `PROGRAM TOTALS`. Each side and size produced
identical totals in its two runs.

| size | parent total `Ir` run 1 / run 2 | child total `Ir` run 1 / run 2 | delta `Ir` | relative | output sha256 | Callgrind / annot100 rc |
|---:|---|---|---:|---:|---|---|
| 100000 | 107,292,706 / 107,292,706 | 101,124,134 / 101,124,134 | -6,168,572 | -5.7493% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 0 / 0 |
| 400000 | 440,457,040 / 440,457,040 | 414,449,424 / 414,449,424 | -26,007,616 | -5.9047% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | 0 / 0 |
| 1600000 | 1,789,314,234 / 1,789,314,234 | 1,681,550,454 / 1,681,550,454 | -107,763,780 | -6.0226% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | 0 / 0 |

### Child nonzero binary-symbol rows

Each size lists every nonzero executed binary-symbol row from the child
threshold-100 annotation. The annotations also contain three anonymous
binary-address rows contributing 13, 12, and 5 `Ir` at each size. The loader
and libc tables are not duplicated here; they remain in the raw annotations
under `/tmp/tier-range-check/preflight`.

#### Child size 100000

| symbol | `Ir` | percent |
|---|---:|---:|
| `jRec` | 22118300 | 20.61% |
| `digGo` | 20421934 | 20.19% |
| `jNumGo` | 14979287 | 14.81% |
| `appNum` | 14786985 | 14.62% |
| `jStrGo` | 10100000 | 9.99% |
| `genGo` | 9700017 | 9.59% |
| `revRange` | 7070839 | 6.99% |
| `jArrayGo` | 1800011 | 1.78% |
| `argGo` | 99 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 63 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 44 | 0.00% |
| `parseSize` | 18 | 0.00% |

#### Child size 400000

| symbol | `Ir` | percent |
|---|---:|---:|
| `jRec` | 88473200 | 21.35% |
| `digGo` | 86354040 | 20.84% |
| `jNumGo` | 62917136 | 15.18% |
| `appNum` | 59147769 | 14.27% |
| `jStrGo` | 40400000 | 9.75% |
| `genGo` | 38800017 | 9.36% |
| `revRange` | 31010496 | 7.48% |
| `jArrayGo` | 7200011 | 1.74% |
| `argGo` | 99 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 63 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 44 | 0.00% |
| `parseSize` | 18 | 0.00% |

#### Child size 1600000

| symbol | `Ir` | percent |
|---|---:|---:|
| `digGo` | 358482324 | 21.32% |
| `jRec` | 353892800 | 21.05% |
| `jNumGo` | 260068505 | 15.47% |
| `appNum` | 236590905 | 14.07% |
| `jStrGo` | 161600000 | 9.61% |
| `genGo` | 155200017 | 9.23% |
| `revRange` | 126769106 | 7.54% |
| `jArrayGo` | 28800011 | 1.71% |
| `argGo` | 114 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 68 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 50 | 0.00% |
| `parseSize` | 18 | 0.00% |

The explicit group rows absent from every child annotation are `jExpect`,
`appStr`, `jHex4`, and `jb`; `nm` lists those symbols in the binary, and each
absent row counts as zero `Ir` for the grouping.

### Generation and parse-filter grouping

Generation contains `genGo`, `appStr`, `appNum`, `digGo`, and `revRange`;
parse/filter contains `jExpect`, `jNumGo`, `jStrGo`, `jHex4`, `jRec`,
`jArrayGo`, and `jb`; other is total `Ir` minus those groups. Absent rows count
as zero `Ir`.

| size | total `Ir` | generation `Ir` | generation % | parse/filter `Ir` | parse/filter % | other `Ir` | other % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100000 | 101124134 | 51979775 | 51.401948% | 48997598 | 48.452922% | 146761 | 0.145130% |
| 400000 | 414449424 | 215312322 | 51.951411% | 198990347 | 48.013180% | 146755 | 0.035410% |
| 1600000 | 1681550454 | 877042352 | 52.156767% | 804361316 | 47.834504% | 146786 | 0.008729% |

Parent/child comparison at size 1600000:

| metric | parent `Ir` | child `Ir` | delta `Ir` | relative |
|---|---:|---:|---:|---:|
| `jNumGo` | 355032285 | 260068505 | -94963780 | -26.7479% |
| `jStrGo` | 174400000 | 161600000 | -12800000 | -7.3394% |
| `genGo` | 155200017 | 155200017 | 0 | +0.0000% |
| generation group | 877042352 | 877042352 | 0 | +0.0000% |
| parse/filter group | 912125096 | 804361316 | -107763780 | -11.8146% |
| residual `digGo`+`appNum`+`revRange` | 721842335 | 721842335 | 0 | +0.0000% |
| total | 1789314234 | 1681550454 | -107763780 | -6.0226% |

At size 1600000 the residual digit subset `digGo` + `appNum` + `revRange` is
721,842,335 `Ir`, which is 42.927189% of total `Ir` and 82.304159% of
generation-group `Ir`. These are measured Callgrind `Ir` shares under the
recorded conditions, not production cycle shares. H1 remains closed as tested
for K47; H2 remains open/unproven for this residual subset, which the
range-check change does not modify.

### Instrument limits

- Callgrind guest `Ir` includes process startup, and Valgrind changes the
  execution environment. The result is not a production instruction count,
  wall-time, cache, or RSS measurement. The normalized scratch pathname and
  environment string lengths can shift process startup; parent and child are
  compared at one identical normalized pathname.
- Function attribution uses binary symbols; inlining and symbol boundaries can
  merge or shift attribution. The generated Talma binary has `???` source
  locations for these symbols.
- Two runs per side and size returned identical `Ir` totals; this is not a
  distribution or variance study.
- The current section is bounded to the three measured sizes, all nonzero
  executed binary-symbol rows, and the explicit group rows; it does not
  duplicate the loader and libc tables. Raw annotations remain under
  `/tmp/tier-range-check` and are not committed.
- Callgrind does not model the complete cache hierarchy or branch prediction by
  default and cannot see reference-count imbalance.

## Historical Callgrind profile (h2-append-pack, seed 475c...)

### Input revision, seed, and host conditions

- Input revision: `origin/main` commit `cc1ab1d8491120b23dfbc2a2b757205601683728`; parent tag `tier/dirraw-fast-dirwalk` resolves to commit `9a015f53a73a577b1eb0c5164181452188e8475d`.
- Child seed: `current/frozen.clif`, 1,600,373 bytes, sha256 `475c331ccd108d14c0923e8abb2f0137ebdfcf2e1e6ba6e15f612ff6ee69b5f3`. Parent seed: 1,594,736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`.
- Host `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, `valgrind-3.28.1`, `callgrind_annotate-3.28.1`, Python 3.14.11. Session date 2026-12-29 (+01:00).
- Caps: compiler builds use `RLIMIT_AS=4000000000` bytes and a 60 s wall cap; deterministic Callgrind runs use `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000`), a 120 s wall cap, and no CPU cap. Parent and child binaries were copied one at a time to the same normalized pathname `/tmp/h2-digit-preflight/norm/json_filter` and run with identical environment and argv.
- Scratch directory `/tmp/h2-digit-preflight`; raw Callgrind outputs and threshold-99/100 annotations remain there and are not committed.
- Pre-edit inspection: `digGo` CLIF contains 8 `srem` and 8 `sdiv` operations; x86-64 disassembly at `0x1348` contains one magic-multiply quotient sequence per lane and derives the remainder with `imul $0xa` then `sub`. The quotient is already shared by the backend, so the remainder-from-one-quotient candidate is refuted and was not implemented. The historical K49 `revRange` base-offset attempt remains refuted.
- Mechanism: `staticAppConstGo` in `current/lib/cmp/emit.talma` emitted one `store.i8` with an i64 constant per literal byte, which the backend lowered to an 8-byte `movq` per byte. `staticAppConstPacked` packs payloads of four or more bytes into exact-width little-endian `store.i64`, `store.i32`, and `store.i8` stores; payloads of fewer than four bytes keep the previous path. The byte packing assumes little-endian targets, which matches the supported `linux-glibc-x86_64` and `linux-glibc-aarch64` roots and the existing `std/dirraw` native-word assumption. Packed payloads are 8-byte `i64` words, then a 4-byte `i32` word, then `i8` bytes; the stores cover the payload offset through the payload length and do not write beyond it. `tests/fixtures/h2-append-pack/app_pack_bounds.talma` covers lengths 4, 5, 6, 7, 8, 9, 11, 12, 13, 16, and 17 at varied offsets with a 256-byte canary buffer, and `app_pack_short.talma` covers length 3 on the unchanged short path; the existing tw3 fixtures cover lengths 0, 1, and 2 and keep parent/child CLIF equality. `json_filter` is the only workload with static-app specializations; its CLIF differs from parent only in `genGo` and keeps 7/7 `; tw3-static-app` and 7/7 `; tw3-static-expect` markers. The other four workload CLIF files are byte-identical to parent.

### Build commands and binary identities

```sh
ASM=assembler/target/release/talma_assembler
P=/tmp/h2-digit-parent/parent
S=/tmp/h2-digit-preflight
(ulimit -v 3906250; timeout 60 "$ASM" "$P/current/frozen.clif" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_compiler" "$S/parent_compiler.o")
(ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_compiler" "$S/child_compiler.o")
(ulimit -v 3906250; timeout 60 "$S/parent_compiler" -I "$P/stdlib/lib" "$P/benchmarks/workloads/json_filter/json_filter.talma" > "$S/parent_json_filter.clif")
(ulimit -v 3906250; timeout 60 "$S/child_compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child_json_filter.clif")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/parent_json_filter.clif" "$S/parent_json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/parent_json_filter" "$S/parent_json_filter.o")
(ulimit -v 3906250; timeout 60 "$ASM" "$S/child_json_filter.clif" "$S/child_json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/child_json_filter" "$S/child_json_filter.o")
```

| artifact | bytes | sha256 |
|---|---:|---|
| parent compiler | 470064 | `68ca4701a05a52dac79bc1f5489c32879ea5b9aa45da8af0d2a8a54de12054c3` |
| child compiler | 470456 | `3eb59b96a7184c2550f526d935bdc31d88332a893254a4b425f52354128f3011` |
| parent `json_filter.clif` | 49969 | `5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242` |
| child `json_filter.clif` | 48792 | `2f6ec7eaf118a3f52f436ec6e62e89db173ef41fbd1af4c8de26648151f63949` |
| parent `json_filter` binary | 24608 | `f0e2523efe3b9d71302b2bc83670134393285b99c1763f86c8babfc22aa0f1b8` |
| child `json_filter` binary | 24608 | `c32d3379705ebc37dd80c217c502873b7e83478abe7df2adf7c70304f3e52a1e` |

### Output parity

Parent and child stdout hashes are equal at every size: 100000 `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`, 400000 `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`, and 1600000 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`. The passing five-workload workload record also compared Talma-parent, Talma, C-O0, C-O2, and Rust byte-for-byte with `cmp` at all three sizes; every comparison returned exit 0.

### Callgrind runs, exit codes, and totals

```sh
for side in parent child; do
  cp "$S/${side}_json_filter" "$S/norm/json_filter"
  for n in 100000 400000 1600000; do
    for r in 1 2; do
      ( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind --callgrind-out-file="$S/cg_${side}_${n}_${r}.callgrind" --quiet "$S/norm/json_filter" "$n" > "$S/out_${side}_${n}_${r}.txt" 2> "$S/err_${side}_${n}_${r}.txt" )
    done
    callgrind_annotate --threshold=99 "$S/cg_${side}_${n}_1.callgrind" > "$S/annot99_${side}_${n}_1.txt"
    callgrind_annotate --threshold=99 "$S/cg_${side}_${n}_2.callgrind" > "$S/annot99_${side}_${n}_2.txt"
    callgrind_annotate --threshold=100 "$S/cg_${side}_${n}_1.callgrind" > "$S/annot100_${side}_${n}_1.txt"
    callgrind_annotate --threshold=100 "$S/cg_${side}_${n}_2.callgrind" > "$S/annot100_${side}_${n}_2.txt"
  done
done
```

All 12 Callgrind runs and all 24 threshold-99/100 annotation commands exited 0, and every annotation contained `PROGRAM TOTALS`. Each side and size produced identical totals in its two runs.

| size | parent total `Ir` run 1 / run 2 | child total `Ir` run 1 / run 2 | delta `Ir` | relative | output sha256 | Callgrind / annot99 / annot100 rc |
|---:|---|---|---:|---:|---|---|
| 100000 | 110292706 / 110292706 | 107292706 / 107292706 | -3000000 | -2.7200% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 0 / 0 / 0 |
| 400000 | 452457040 / 452457040 | 440457040 / 440457040 | -12000000 | -2.6522% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | 0 / 0 / 0 |
| 1600000 | 1837314229 / 1837314229 | 1789314229 / 1789314229 | -48000000 | -2.6125% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | 0 / 0 / 0 |

### Child nonzero binary-symbol rows

Each size lists every nonzero executed binary-symbol row from the child threshold-100 annotation. The annotations also contain three anonymous binary-address rows contributing 13, 12, and 5 `Ir` at each size. The 361-row loader and libc tables are not duplicated here; they remain in the historical 39c6 profile section and in the raw annotations under `/tmp/h2-digit-preflight`.

#### Child size 100000

| symbol | `Ir` | percent |
|---|---:|---:|
| `jRec` | 22118300 | 20.61% |
| `digGo` | 20421934 | 19.03% |
| `jNumGo` | 20347859 | 18.96% |
| `appNum` | 14786985 | 13.78% |
| `jStrGo` | 10900000 | 10.16% |
| `genGo` | 9700017 | 9.04% |
| `revRange` | 7070839 | 6.59% |
| `jArrayGo` | 1800011 | 1.68% |
| `argGo` | 99 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 63 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 44 | 0.00% |
| `parseSize` | 18 | 0.00% |

#### Child size 400000

| symbol | `Ir` | percent |
|---|---:|---:|
| `jRec` | 88473200 | 20.09% |
| `digGo` | 86354040 | 19.61% |
| `jNumGo` | 85724752 | 19.46% |
| `appNum` | 59147769 | 13.43% |
| `jStrGo` | 43600000 | 9.90% |
| `genGo` | 38800017 | 8.81% |
| `revRange` | 31010496 | 7.04% |
| `jArrayGo` | 7200011 | 1.63% |
| `argGo` | 99 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 63 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 44 | 0.00% |
| `parseSize` | 18 | 0.00% |

#### Child size 1600000

| symbol | `Ir` | percent |
|---|---:|---:|
| `digGo` | 358482324 | 20.03% |
| `jNumGo` | 355032285 | 19.84% |
| `jRec` | 353892800 | 19.78% |
| `appNum` | 236590905 | 13.22% |
| `jStrGo` | 174400000 | 9.75% |
| `genGo` | 155200017 | 8.67% |
| `revRange` | 126769106 | 7.08% |
| `jArrayGo` | 28800011 | 1.61% |
| `argGo` | 114 | 0.00% |
| `main` | 75 | 0.00% |
| `D$$std_2fargs$$argInto` | 68 | 0.00% |
| `D$$std_2fargs$$argsCopyGo` | 50 | 0.00% |
| `parseSize` | 18 | 0.00% |

The explicit group rows absent from every child annotation are `jExpect`, `appStr`, `jHex4`, and `jb`; `nm` lists those symbols in the binary, and each absent row counts as zero `Ir` for the grouping.

### Generation and parse-filter grouping

Generation contains `genGo`, `appStr`, `appNum`, `digGo`, and `revRange`; parse/filter contains `jExpect`, `jNumGo`, `jStrGo`, `jHex4`, `jRec`, `jArrayGo`, and `jb`; other is total `Ir` minus those groups. Absent rows count as zero `Ir`.

| size | total `Ir` | generation `Ir` | generation % | parse/filter `Ir` | parse/filter % | other `Ir` | other % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100000 | 107292706 | 51979775 | 48.446700% | 55166170 | 51.416515% | 146761 | 0.136786% |
| 400000 | 440457040 | 215312322 | 48.883842% | 224997963 | 51.082840% | 146755 | 0.033319% |
| 1600000 | 1789314229 | 877042352 | 49.015558% | 912125096 | 50.976239% | 146781 | 0.008203% |

Parent child comparison at size 1600000:

| metric | parent `Ir` | child `Ir` | delta `Ir` | relative |
|---|---:|---:|---:|---:|
| `genGo` | 203200017 | 155200017 | -48000000 | -23.6220% |
| generation group | 925042352 | 877042352 | -48000000 | -5.1890% |
| residual `digGo`+`appNum`+`revRange` | 721842335 | 721842335 | 0 | +0.0000% |
| total | 1837314229 | 1789314229 | -48000000 | -2.6125% |

At size 1600000 the residual digit subset `digGo` + `appNum` + `revRange` is 721,842,335 `Ir`, which is 40.341843% of total `Ir` and 82.304159% of generation-group `Ir`. These are measured Callgrind `Ir` shares under the recorded conditions, not production cycle shares.

### Instrument limits

- Callgrind guest `Ir` includes process startup, and Valgrind changes the execution environment. The result is not a production instruction count, wall-time, cache, or RSS measurement.
- Function attribution uses binary symbols; inlining and symbol boundaries can merge or shift attribution. The generated Talma binary has `???` source locations for these symbols.
- Two runs per side and size returned identical `Ir` totals; this is not a distribution or variance study.
- The current section is bounded to the three measured sizes, all nonzero executed binary-symbol rows, and the explicit group rows; it does not duplicate the 361-row loader and libc tables. Raw annotations remain under `/tmp/h2-digit-preflight` and are not committed.
- Callgrind does not model the complete cache hierarchy or branch prediction by default and cannot see reference-count imbalance.

## Historical Callgrind profile (seed 39c6..., dirraw-fast-dirwalk baseline)

### Historical Input revision, seed, and host conditions

- Input revision: `origin/main` commit `9a015f53a73a577b1eb0c5164181452188e8475d`; tag `tier/dirraw-fast-dirwalk` resolves to the same commit.
- Seed: `current/frozen.clif`, 1,594,736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`.
- This is an ad hoc Callgrind profile outside `tests/check.sh` and CI. It adds no benchmark row, `TIERS.md` row, or tier tag and makes no wall-time or timing claim.
- Scratch directory: `/tmp/talma-json-filter-profile-Vzma8z`; removed after the run.
- Session start: `2026-12-29T19:11:18+01:00`. The quiet-host check was not performed because this profile makes no wall-time claim and needs only Callgrind `Ir` with output parity.

| item | value |
|---|---|
| hostname | `hakim-linux` |
| kernel | `Linux 7.3.8-378.current` |
| CPU model | `AMD Ryzen 9 9950X3D 16-Core Processor` |
| core count | `32` |
| distro | `Solus 4.9 Serenity` |
| gcc | `gcc (Solus) 15.2.1 20260604` |
| rustc | `rustc 1.99.1 (58cf8f9c3 2026-10-13)` |
| Python | `3.14.11` |
| Valgrind | `valgrind-3.28.1` |
| callgrind_annotate | `callgrind_annotate-3.28.1` |
| load average at session start | `0.01 0.11 0.36 2/4613 70` |

| cap | command limit |
|---|---|
| compiler build | `RLIMIT_AS=4000000000` bytes (`ulimit -v 3906250`), `timeout 60` wall cap |
| normal runs | `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000`), `RLIMIT_CPU=60` (`ulimit -t 60`), `timeout 60` wall cap |
| Callgrind runs | `RLIMIT_AS=32000000000` bytes (`ulimit -v 31250000`), `timeout 120` wall cap, no CPU cap |

### Historical Build commands and binary identities

Commands ran from `/home/hakim/Projects/talma-public` with the scratch directory below. Build wall time was captured with `/usr/bin/time`; each command completed inside the 60 s wall cap.

```sh
S=/tmp/talma-json-filter-profile-Vzma8z
(ulimit -v 3906250; timeout 60 assembler/target/release/talma_assembler current/frozen.clif "$S/compiler.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/compiler" "$S/compiler.o")
(ulimit -v 3906250; timeout 60 "$S/compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/json_filter.talma.clif")
(ulimit -v 3906250; timeout 60 assembler/target/release/talma_assembler "$S/json_filter.talma.clif" "$S/json_filter.o")
(ulimit -v 3906250; timeout 60 cc -o "$S/json_filter_talma" "$S/json_filter.o")
(ulimit -v 3906250; timeout 60 gcc -O0 -o "$S/json_filter_c0" benchmarks/workloads/json_filter/json_filter.c)
(ulimit -v 3906250; timeout 60 gcc -O2 -o "$S/json_filter_c2" benchmarks/workloads/json_filter/json_filter.c)
(ulimit -v 3906250; timeout 60 rustc -O -o "$S/json_filter_rust" benchmarks/workloads/json_filter/json_filter.rs)
mkdir -p "$S/run"
cp "$S/json_filter_talma" "$S/run/json_filter"
```

| artifact | bytes | sha256 |
|---|---:|---|
| compiler | 470064 | `68ca4701a05a52dac79bc1f5489c32879ea5b9aa45da8af0d2a8a54de12054c3` |
| json_filter.talma.clif | 49969 | `5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242` |
| json_filter_talma and normalized `run/json_filter` | 24608 | `b43d9283eff66cc6fb0b6737cd97db463fe9188ed022e86b7e62b3aafb4e8343` |
| json_filter_c0 | 18744 | `6879189e04b323eada4e0d00ab16102c93ea6c40483f59293692b25524d4d3c5` |
| json_filter_c2 | 18544 | `5fce72014bb859db1f6c64146d03f6c42cdd6deafd11992505e97804fce71aa3` |
| json_filter_rust | 4548504 | `2584635a2e47f7e9a68b298e193825dabdcee568b05993cfd475d516e4d41a24` |

The normalized Callgrind and normalized normal-run binary path is `$S/run/json_filter`. It is a byte copy of `$S/json_filter_talma` with sha256 `b43d9283eff66cc6fb0b6737cd97db463fe9188ed022e86b7e62b3aafb4e8343`.

### Historical Normal output parity

For each size and implementation, normal stdout was captured under `ulimit -v 31250000; ulimit -t 60; timeout 60` and compared byte-for-byte with `cmp`. The normalized path was rerun for Talma at each size and compared with the original Talma stdout and with C-O2 stdout. Every Talma-versus-peer comparison and the normalized-path rerun returned `cmp` rc=0. All 12 hashes matched the expected hashes for the three sizes.

```sh
for n in 100000 400000 1600000; do
  for impl in talma c0 c2 rust; do
    ( ulimit -v 31250000; ulimit -t 60; timeout 60 "$S/json_filter_$impl" "$n" > "$S/normal_${n}_${impl}.out" )
  done
  for impl in c0 c2 rust; do cmp -s "$S/normal_${n}_talma.out" "$S/normal_${n}_${impl}.out"; done
  ( ulimit -v 31250000; ulimit -t 60; timeout 60 "$S/run/json_filter" "$n" > "$S/normalnorm_${n}_talma.out" )
  cmp -s "$S/normalnorm_${n}_talma.out" "$S/normal_${n}_talma.out"
  cmp -s "$S/normalnorm_${n}_talma.out" "$S/normal_${n}_c2.out"
done
```

| size | implementation | bytes | sha256 |
|---:|---|---:|---|
| 100000 | talma | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | c0 | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | c2 | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | rust | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | talma | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | c0 | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | c2 | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | rust | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | talma | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | c0 | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | c2 | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | rust | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

| size | Talma vs C-O0 | Talma vs C-O2 | Talma vs Rust | normalized Talma vs Talma | normalized Talma vs C-O2 |
|---:|---|---|---|---|---|
| 100000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |
| 400000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |
| 1600000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |

### Historical Callgrind runs, exit codes, and totals

Each size ran once under Valgrind with a 120 s wall cap, `RLIMIT_AS=32000000000` bytes, and no CPU cap. Callgrind stdout was captured and compared byte-for-byte with the normalized normal Talma stdout at the same size; all three comparisons returned `cmp` rc=0. Callgrind wall time is instrumentation overhead and is not a production timing measure.

```sh
for n in 100000 400000 1600000; do
  ( ulimit -v 31250000; /usr/bin/time -f '%e' -o "$S/cg_${n}.wall" timeout 120 valgrind --tool=callgrind --callgrind-out-file="$S/cg_${n}.callgrind" --quiet "$S/run/json_filter" "$n" > "$S/cg_${n}.out" 2> "$S/cg_${n}.err" )
  callgrind_annotate --threshold=99 "$S/cg_${n}.callgrind" > "$S/annot99_${n}.txt"
  callgrind_annotate --threshold=100 "$S/cg_${n}.callgrind" > "$S/annot100_${n}.txt"
done
```

| size | total `Ir` | Callgrind rc | threshold-99 rc | threshold-100 rc | Callgrind output bytes | Callgrind wall (s, instrumentation overhead) | Callgrind stdout sha256 | stdout `cmp` rc |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 100000 | 110,292,725 | 0 | 0 | 0 | 78052 | 0.29 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 0 |
| 400000 | 452,457,059 | 0 | 0 | 0 | 78056 | 0.92 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | 0 |
| 1600000 | 1,837,314,248 | 0 | 0 | 0 | 78095 | 3.41 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | 0 |

All three Callgrind runs exited 0, all threshold-99 and threshold-100 annotations exited 0, and every annotation contained `PROGRAM TOTALS`.

### Historical Threshold-99 coverage outputs

#### Historical Size 100000

Command: `callgrind_annotate --threshold=99 "$S/cg_100000.callgrind"`; exit code `0`.

```text
--------------------------------------------------------------------------------
Profile data file '/tmp/talma-json-filter-profile-Vzma8z/cg_100000.callgrind' (creator: callgrind-3.28.1)
--------------------------------------------------------------------------------
I1 cache:
D1 cache:
LL cache:
Timerange: Basic block 0 - 19446400
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-Vzma8z/run/json_filter 100000 (PID 227, part 1)
Events recorded:  Ir
Events shown:     Ir
Event sort order: Ir
Thresholds:       99
Include dirs:
User annotated:
Auto-annotation:  on

--------------------------------------------------------------------------------
Ir
--------------------------------------------------------------------------------
110,292,725 (100.0%)  PROGRAM TOTALS

--------------------------------------------------------------------------------
Ir                   file:function
--------------------------------------------------------------------------------
22,118,300 (20.05%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
20,421,934 (18.52%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
20,347,859 (18.45%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
14,786,985 (13.41%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
12,700,017 (11.51%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
10,900,000 ( 9.88%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
 7,070,839 ( 6.41%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
 1,800,011 ( 1.63%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]

```

#### Historical Size 400000

Command: `callgrind_annotate --threshold=99 "$S/cg_400000.callgrind"`; exit code `0`.

```text
--------------------------------------------------------------------------------
Profile data file '/tmp/talma-json-filter-profile-Vzma8z/cg_400000.callgrind' (creator: callgrind-3.28.1)
--------------------------------------------------------------------------------
I1 cache:
D1 cache:
LL cache:
Timerange: Basic block 0 - 78990977
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-Vzma8z/run/json_filter 400000 (PID 242, part 1)
Events recorded:  Ir
Events shown:     Ir
Event sort order: Ir
Thresholds:       99
Include dirs:
User annotated:
Auto-annotation:  on

--------------------------------------------------------------------------------
Ir
--------------------------------------------------------------------------------
452,457,059 (100.0%)  PROGRAM TOTALS

--------------------------------------------------------------------------------
Ir                   file:function
--------------------------------------------------------------------------------
88,473,200 (19.55%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
86,354,040 (19.09%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
85,724,752 (18.95%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
59,147,769 (13.07%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
50,800,017 (11.23%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
43,600,000 ( 9.64%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
31,010,496 ( 6.85%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
 7,200,011 ( 1.59%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]

```

#### Historical Size 1600000

Command: `callgrind_annotate --threshold=99 "$S/cg_1600000.callgrind"`; exit code `0`.

```text
--------------------------------------------------------------------------------
Profile data file '/tmp/talma-json-filter-profile-Vzma8z/cg_1600000.callgrind' (creator: callgrind-3.28.1)
--------------------------------------------------------------------------------
I1 cache:
D1 cache:
LL cache:
Timerange: Basic block 0 - 318969278
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-Vzma8z/run/json_filter 1600000 (PID 257, part 1)
Events recorded:  Ir
Events shown:     Ir
Event sort order: Ir
Thresholds:       99
Include dirs:
User annotated:
Auto-annotation:  on

--------------------------------------------------------------------------------
Ir
--------------------------------------------------------------------------------
1,837,314,248 (100.0%)  PROGRAM TOTALS

--------------------------------------------------------------------------------
Ir                    file:function
--------------------------------------------------------------------------------
358,482,324 (19.51%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
355,032,285 (19.32%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
353,892,800 (19.26%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
236,590,905 (12.88%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
203,200,017 (11.06%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
174,400,000 ( 9.49%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
126,769,106 ( 6.90%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]
 28,800,011 ( 1.57%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]

```

### Historical Full threshold-100 symbol tables

Each table reproduces every symbol row from `callgrind_annotate --threshold=100` for that size, including loader, libc, and binary rows. The `file:function` column preserves the annotation text. The fresh annotations have no executed symbol rows for `jExpect`, `appStr`, `jHex4`, or `jb`; `nm` lists those symbols in the binary, but the annotation contains no executed entry for them. Those rows are absent in the fresh annotation and are treated as zero counted `Ir` for the grouping.

#### Historical Size 100000 full threshold-100 symbol table

Command: `callgrind_annotate --threshold=100 "$S/cg_100000.callgrind"`; exit code `0`; `PROGRAM TOTALS` = 110,292,725.

| Ir | percent | file:function |
|---:|---:|---|
| 22,118,300 | 20.05% | `???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 20,421,934 | 18.52% | `???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 20,347,859 | 18.45% | `???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 14,786,985 | 13.41% | `???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12,700,017 | 11.51% | `???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 10,900,000 | 9.88% | `???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 7,070,839 | 6.41% | `???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 1,800,011 | 1.63% | `???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 25,309 | 0.02% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:do_lookup_x [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21,185 | 0.02% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__GI___tunables_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 16,681 | 0.02% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_relocate_object_no_relro [/usr/lib64/ld-linux-x86-64.so.2]` |
| 9,301 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-new-hash.h:_dl_lookup_symbol_x` |
| 9,017 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:_dl_lookup_symbol_x [/usr/lib64/ld-linux-x86-64.so.2]` |
| 8,559 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/do-rel.h:_dl_relocate_object_no_relro` |
| 6,026 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strcmp-sse2.S:strcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5,818 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.h:__GI___tunables_init` |
| 5,590 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:check_match [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4,467 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_relocate_object_no_relro` |
| 3,694 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:intel_check_word.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 2,829 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-version.c:_dl_check_map_versions [/usr/lib64/ld-linux-x86-64.so.2]` |
| 1,992 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../bits/stdlib-bsearch.h:intel_check_word.constprop.0` |
| 1,400 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_map_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 1,088 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:dl_main [/usr/lib64/ld-linux-x86-64.so.2]` |
| 936 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:_dl_map_object_deps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 857 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_cache_libcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 747 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:__ptmalloc_init` |
| 667 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-environ.c:_dl_next_ld_env_entry [/usr/lib64/ld-linux-x86-64.so.2]` |
| 650 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/get-dynamic-info.h:_dl_map_new_object` |
| 589 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__tunable_get_val [/usr/lib64/ld-linux-x86-64.so.2]` |
| 559 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-object.c:_dl_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 523 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:handle_intel.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 487 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps_split.c:_dl_hwcaps_split_masked [/usr/lib64/ld-linux-x86-64.so.2]` |
| 485 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-find_object.h:_dl_find_object_from_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 472 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:_int_malloc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 470 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:do_lookup_x` |
| 464 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal-malloc.c:__minimal_malloc [/usr/lib64/ld-linux-x86-64.so.2]` |
| 403 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_parse_arguments [/usr/lib64/ld-linux-x86-64.so.2]` |
| 401 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-misc.c:_dl_name_match_p [/usr/lib64/ld-linux-x86-64.so.2]` |
| 390 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-protected.h:do_lookup_x` |
| 389 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_load_cache_lookup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 384 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strchr-sse2.S:index [/usr/lib64/ld-linux-x86-64.so.2]` |
| 371 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/memset-vec-unaligned-erms.S:memset [/usr/lib64/ld-linux-x86-64.so.2]` |
| 351 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_relocate_object_no_relro` |
| 346 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strlen-sse2.S:strlen [/usr/lib64/ld-linux-x86-64.so.2]` |
| 324 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./get-dynamic-info.h:dl_main` |
| 314 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-tls_block_align.h:_dl_allocate_tls_storage` |
| 292 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-load.h:_dl_map_new_object` |
| 291 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-map-segments.h:_dl_map_new_object` |
| 278 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:_dl_sort_maps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 278 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../string/strcspn.c:strcspn [/usr/lib64/ld-linux-x86-64.so.2]` |
| 277 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:init_cpu_features.constprop.0` |
| 271 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./get-dynamic-info.h:_dl_start` |
| 259 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup-direct.c:_dl_lookup_direct [/usr/lib64/ld-linux-x86-64.so.2]` |
| 252 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__GI___tunable_set_val [/usr/lib64/ld-linux-x86-64.so.2]` |
| 245 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/mmap64.c:mmap [/usr/lib64/ld-linux-x86-64.so.2]` |
| 233 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:get_common_cache_info.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 231 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:_dl_start [/usr/lib64/ld-linux-x86-64.so.2]` |
| 221 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps.c:_dl_important_hwcaps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 217 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-parse_auxv.h:_dl_sysdep_parse_arguments` |
| 207 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-fini.c:_dl_fini [/usr/lib64/ld-linux-x86-64.so.2]` |
| 207 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:dfs_traversal.part.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 206 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dlfo_process_initial [/usr/lib64/ld-linux-x86-64.so.2]` |
| 197 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove-vec-unaligned-erms.S:memcpy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 187 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_lookup_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 182 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:init_cpu_features.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 179 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/genops.c:_IO_flush_all [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/genops.c:_IO_cleanup [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:update_active.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-init.c:call_init.part.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 145 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:open_verify.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 129 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_process_pt_gnu_property [/usr/lib64/ld-linux-x86-64.so.2]` |
| 126 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_catch_exception [/usr/lib64/ld-linux-x86-64.so.2]` |
| 124 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:lookup_malloc_symbol [/usr/lib64/ld-linux-x86-64.so.2]` |
| 120 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/stackinfo.h:_dl_map_new_object` |
| 114 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_finalize.c:__cxa_finalize [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 110 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove-vec-unaligned-erms.S:mempcpy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 109 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-init.c:_dl_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 108 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-setup_hash.c:_dl_setup_hash [/usr/lib64/ld-linux-x86-64.so.2]` |
| 102 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-call_fini.c:_dl_call_fini [/usr/lib64/ld-linux-x86-64.so.2]` |
| 102 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-object.c:_dl_add_to_namespace_list [/usr/lib64/ld-linux-x86-64.so.2]` |
| 101 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_allocate_tls_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 99 | 0.00% | `???:D$$json_5ffilter$$argGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 97 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_determine_tlsoffset [/usr/lib64/ld-linux-x86-64.so.2]` |
| 95 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dlfo_sort_mappings [/usr/lib64/ld-linux-x86-64.so.2]` |
| 89 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_maybe_load_ldsocache` |
| 89 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_relocate_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 88 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-scratch-buffer.h:_dl_map_object_deps` |
| 85 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_map_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 83 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/exit.c:__run_exit_handlers [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 80 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal-malloc.c:__minimal_calloc [/usr/lib64/ld-linux-x86-64.so.2]` |
| 76 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:__ptmalloc_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 75 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_init_paths [/usr/lib64/ld-linux-x86-64.so.2]` |
| 75 | 0.00% | `???:main [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 73 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_load_cache_tunables` |
| 73 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_check_ldsocache_needs_loading [/usr/lib64/ld-linux-x86-64.so.2]` |
| 72 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:handle_preload_list [/usr/lib64/ld-linux-x86-64.so.2]` |
| 72 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/setjmp/../sysdeps/x86_64/setjmp.S:__sigsetjmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 70 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/../csu/libc-start.c:__libc_start_main@@GLIBC_2.34 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 64 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-prop.h:_dl_process_pt_gnu_property` |
| 63 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-prop.h:dl_main` |
| 63 | 0.00% | `???:D$$std_2fargs$$argInto [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 60 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-version.c:_dl_check_all_versions [/usr/lib64/ld-linux-x86-64.so.2]` |
| 58 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_notify_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memset-vec-unaligned-erms.S:__memset_avx2_unaligned_erms [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:get_common_indices.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_maybe_load_ldsocache [/usr/lib64/ld-linux-x86-64.so.2]` |
| 55 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:sysmalloc_mmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 54 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:__libc_malloc2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 53 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/memcmp-sse2.S:bcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 51 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/open64_nocancel.c:__open_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 49 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-scratch-buffer.h:_dl_load_cache_lookup` |
| 48 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-map-segment-align.c:_dl_map_segment_align [/usr/lib64/ld-linux-x86-64.so.2]` |
| 46 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/sbrk.c:sbrk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 46 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-exec-post.h:dl_main` |
| 45 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_init_static_tls [/usr/lib64/ld-linux-x86-64.so.2]` |
| 44 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:free [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 44 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/do-rel.h:_dl_start` |
| 44 | 0.00% | `???:D$$std_2fargs$$argsCopyGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 43 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-mutex.c:__rtld_mutex_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 41 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_init_real [/usr/lib64/ld-linux-x86-64.so.2]` |
| 41 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-misc.c:_dl_sysdep_read_whole_file [/usr/lib64/ld-linux-x86-64.so.2]` |
| 40 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/malloc/scratch_buffer_set_array_size.c:__libc_scratch_buffer_set_array_size [/usr/lib64/ld-linux-x86-64.so.2]` |
| 39 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dl_find_object_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:tcache_free_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_start [/usr/lib64/ld-linux-x86-64.so.2]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:expand_dst.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 37 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-hwcaps.h:_dl_important_hwcaps` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_atexit.c:__cxa_atexit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_tls_static_surplus_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:openaux [/usr/lib64/ld-linux-x86-64.so.2]` |
| 35 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_lock.c:pthread_mutex_lock@@GLIBC_2.2.5 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 34 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strrchr-avx2.S:__strrchr_avx2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 33 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:free'2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 33 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:malloc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__set_vma_name [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_lookup_map` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/strdup.c:strdup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 31 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:__tls_init_tp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 31 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__set_vma_name [/usr/lib64/ld-linux-x86-64.so.2]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/register-atfork.c:__unregister_atfork [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/posix/dl-fileid.h:_dl_map_new_object` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/get-isa-level.h:update_active.constprop.0` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_activity_nsid [/usr/lib64/ld-linux-x86-64.so.2]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_post_relocate [/usr/lib64/ld-linux-x86-64.so.2]` |
| 29 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:munmap_chunk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_atexit.c:__new_exitfn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_allocate_tls_storage [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_dst_count [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:init_tls [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `???:0x000000000489c6f0 [???]` |
| 27 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:_int_free_chunk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 27 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86/cacheinfo.h:__x86_cacheinfo` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/libc-cleanup.c:__libc_cleanup_push_defer [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_unlock.c:pthread_mutex_unlock@@GLIBC_2.2.5 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-extra_tls.h:_dl_determine_tlsoffset` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/rseq-internal.h:__tls_init_tp` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/../sysdeps/nptl/pthread_early_init.h:__libc_early_init` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/init-misc.c:__init_misc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/../sysdeps/x86_64/setjmp.S:__sigsetjmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_tls_initial_modid_limit_setup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/get-isa-level.h:_dl_hwcaps_subdirs_active` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_catch_error [/usr/lib64/ld-linux-x86-64.so.2]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_protect_relro [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_add_to_slotinfo [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:rtld_mutex_dummy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-call-libc-early-init.c:_dl_call_libc_early_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/syscall-template.S:mprotect [/usr/lib64/ld-linux-x86-64.so.2]` |
| 23 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/mmap64.c:mmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 23 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_conf.c:__pthread_tunables_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 23 | 0.00% | `???:0x0000000000025ee0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/../sysdeps/nptl/libc_start_call_main.h:(below main) [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/stdfiles.c:_IO_stdfiles_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-avx2.h:wcschr` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-cet.c:_dl_cet_check [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_start` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_initialize [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_update [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/libc-cleanup.c:__libc_cleanup_pop_restore [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strnlen` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-evex.h:wmemchr` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-sym-post.h:lookup_malloc_symbol` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_objclose [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_load_cache_tunables [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_receive_error [/usr/lib64/ld-linux-x86-64.so.2]` |
| 19 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/libc_early_init.c:__libc_early_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 19 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:expand_dynamic_string_token [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/morecore.c:__glibc_morecore [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_change_state [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/close_nocancel.c:__GI___close_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/fstat64.c:fstat [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `???:D$$json_5ffilter$$parseSize [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/init-first.c:_init_first [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/ctype/ctype-info.c:__ctype_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memset.h:__memset_chk` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memset.h:memset` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:__tls_pre_init_tp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__memcpy_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__memmove_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__mempcpy_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/../sysdeps/unix/sysv/linux/getrandom.c:__getrandom_early_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:memcpy@@GLIBC_2.14` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:memmove` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:mempcpy` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wmemset.h:wmemset` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-load-post.h:_dl_map_new_object` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/fstatat64.c:fstatat [/usr/lib64/ld-linux-x86-64.so.2]` |
| 15 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_new_object` |
| 15 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:map_doit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/brk.c:brk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/scratch_buffer.h:_dl_map_object_deps` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_map_new_object` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:dl_main` |
| 13 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_assign_tls_modid [/usr/lib64/ld-linux-x86-64.so.2]` |
| 13 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-execstack-tunable.c:_dl_handle_execstack_tunable [/usr/lib64/ld-linux-x86-64.so.2]` |
| 13 | 0.00% | `???:0x00000000000010c0 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 13 | 0.00% | `???:0x00000000000010e0 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/sysdep-cancel.h:write` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/vtables.c:check_stdfiles_vtables [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_thread_atexit_impl.c:__call_tls_dtors [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strchr.c:index [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcmp.c:strcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncmp.c:strncmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/csu/../sysdeps/x86_64/start.S:(below main) [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_check_map_versions` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:_dl_sort_maps_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/read_nocancel.c:__read_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 12 | 0.00% | `???:0x0000000000001100 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 12 | 0.00% | `???:0x0000000000001120 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:memrchr` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memcmp.h:bcmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strcasecmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strcasecmp_l` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strncasecmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strncasecmp_l` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:stpcpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:strcat` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:strcpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strncpy.h:stpncpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strncpy.h:strncpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-avx2.h:wcscmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-memcmp.h:wmemcmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcslen.h:wcslen` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcslen.h:wcsnlen` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../misc/sbrk.c:sbrk [/usr/lib64/ld-linux-x86-64.so.2]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/x86/dl-minsigstacksize.h:get_common_indices.constprop.0` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-hwcaps-subdirs.c:_dl_hwcaps_subdirs_active [/usr/lib64/ld-linux-x86-64.so.2]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:version_check_doit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/resource/../sysdeps/unix/sysv/linux/getrlimit64.c:getrlimit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:rindex` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strchrnul` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strlen` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-evex.h:memchr` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_objopen [/usr/lib64/ld-linux-x86-64.so.2]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_init_stubs [/usr/lib64/ld-linux-x86-64.so.2]` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-call_tls_init_tp.h:init_tls` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-vdso.h:dl_main` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-isa-level.h:_dl_load_cache_lookup` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/access.c:access [/usr/lib64/ld-linux-x86-64.so.2]` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/../sysdeps/unix/sysv/linux/not-cancel.h:__ptmalloc_init` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:__minimal_calloc` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/stackinfo.h:dl_main` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_is_complete [/usr/lib64/ld-linux-x86-64.so.2]` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/../nptl/nptl-stack.h:__libc_early_init` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcpncpy` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcscat` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcsncpy` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps_split.c:_dl_hwcaps_split [/usr/lib64/ld-linux-x86-64.so.2]` |
| 7 | 0.00% | `???:0x0000000004001000 [???]` |
| 7 | 0.00% | `???:0x0000000004870000 [???]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/write.c:write [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/syscall-template.S:munmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/sigjmp.c:__sigjmp_save [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/exit.c:exit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_count_modids [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/list.h:__tls_init_tp` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_map_object_deps` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_start` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/brk.c:brk [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-vdso-setup.h:dl_main` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-get-cpu-features.c:__x86_cpu_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__tunable_is_initialized [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__is_decorate_maps_enabled [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-debug.h:dl_main` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-get-cpu-features.c:_dl_x86_init_cpu_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-main.h:dl_main` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_activity_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_preinit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `???:0x0000000000001050 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 5 | 0.00% | `???:0x0000000000001070 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/../string/bits/string_fortified.h:tcache_free_init` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:__libc_malloc2` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/brk_call.h:brk` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strnlen.c:strnlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemchr.c:wmemchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemset.c:wmemset [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_important_hwcaps` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_load_cache_lookup` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-osinfo.h:dl_main` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/not-cancel.h:dl_main` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-cet.c:_dl_cet_setup_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug_state.c:_dl_debug_state [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../include/rtld-malloc.h:strdup` |
| 4 | 0.00% | `???:0x0000000004002b8c [???]` |
| 4 | 0.00% | `???:0x0000000004870280 [???]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:free` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/../sysdeps/unix/sysv/linux/_exit.c:_Exit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/../sysdeps/x86_64/bsd-_setjmp.S:_setjmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86/cacheinfo.c:__x86_cacheinfo [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcspn.c:strcspn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strpbrk.c:strpbrk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strspn.c:strspn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_allocate_tls_storage` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_init_paths` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:init_tls` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memcpy_chk.c:__memcpy_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memmove_chk.c:__memmove_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/mempcpy_chk.c:__mempcpy_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memset_chk.c:__memset_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/libioP.h:_IO_cleanup` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/libioP.h:_IO_flush_all` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/../malloc/dynarray-skeleton.c:__unregister_atfork` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memchr.c:memchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memcpy.c:memcpy@@GLIBC_2.14 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove.c:memmove [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/mempcpy.c:mempcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memset.c:memset [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strchrnul.c:strchrnul [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strlen.c:strlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strrchr.c:rindex [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcpncpy.c:wcpncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcscat.c:wcscat [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcschr.c:wcschr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcsncpy.c:wcsncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_load_cache_lookup` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/brk_call.h:brk` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_start_cleanup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/x86/dl-hwcap2.h:update_active.constprop.0` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./setup-vdso.h:dl_main` |
| 2 | 0.00% | `???:0x000000000489c630 [???]` |
| 2 | 0.00% | `???:0x000000000489c710 [???]` |
| 2 | 0.00% | `???:0x000000000489c770 [???]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memcmp.c:bcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memrchr.c:memrchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/stpcpy.c:stpcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/stpncpy.c:stpncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcasecmp.c:strcasecmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcasecmp_l.c:strcasecmp_l [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcat.c:strcat [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcpy.c:strcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncase.c:strncasecmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncase_l.c:strncasecmp_l [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncpy.c:strncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcscmp.c:wcscmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcslen.c:wcslen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcsnlen.c:wcsnlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemcmp.c:wmemcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_find_object_init` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-reseed-random.h:dl_main` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_sysdep_start` |
| 1 | 0.00% | `???:0x0000000004001030 [???]` |
| 1 | 0.00% | `???:0x0000000004870030 [???]` |

#### Historical Size 400000 full threshold-100 symbol table

Command: `callgrind_annotate --threshold=100 "$S/cg_400000.callgrind"`; exit code `0`; `PROGRAM TOTALS` = 452,457,059.

| Ir | percent | file:function |
|---:|---:|---|
| 88,473,200 | 19.55% | `???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 86,354,040 | 19.09% | `???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 85,724,752 | 18.95% | `???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 59,147,769 | 13.07% | `???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 50,800,017 | 11.23% | `???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 43,600,000 | 9.64% | `???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 31,010,496 | 6.85% | `???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 7,200,011 | 1.59% | `???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 25,309 | 0.01% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:do_lookup_x [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21,185 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__GI___tunables_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 16,681 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_relocate_object_no_relro [/usr/lib64/ld-linux-x86-64.so.2]` |
| 9,301 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-new-hash.h:_dl_lookup_symbol_x` |
| 9,017 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:_dl_lookup_symbol_x [/usr/lib64/ld-linux-x86-64.so.2]` |
| 8,559 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/do-rel.h:_dl_relocate_object_no_relro` |
| 6,026 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strcmp-sse2.S:strcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5,818 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.h:__GI___tunables_init` |
| 5,590 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:check_match [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4,467 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_relocate_object_no_relro` |
| 3,694 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:intel_check_word.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 2,829 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-version.c:_dl_check_map_versions [/usr/lib64/ld-linux-x86-64.so.2]` |
| 1,992 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../bits/stdlib-bsearch.h:intel_check_word.constprop.0` |
| 1,400 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_map_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 1,088 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:dl_main [/usr/lib64/ld-linux-x86-64.so.2]` |
| 936 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:_dl_map_object_deps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 857 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_cache_libcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 747 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:__ptmalloc_init` |
| 667 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-environ.c:_dl_next_ld_env_entry [/usr/lib64/ld-linux-x86-64.so.2]` |
| 650 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/get-dynamic-info.h:_dl_map_new_object` |
| 589 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__tunable_get_val [/usr/lib64/ld-linux-x86-64.so.2]` |
| 559 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-object.c:_dl_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 523 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:handle_intel.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 487 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps_split.c:_dl_hwcaps_split_masked [/usr/lib64/ld-linux-x86-64.so.2]` |
| 485 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-find_object.h:_dl_find_object_from_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 472 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:_int_malloc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 470 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:do_lookup_x` |
| 464 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal-malloc.c:__minimal_malloc [/usr/lib64/ld-linux-x86-64.so.2]` |
| 403 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_parse_arguments [/usr/lib64/ld-linux-x86-64.so.2]` |
| 401 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-misc.c:_dl_name_match_p [/usr/lib64/ld-linux-x86-64.so.2]` |
| 390 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-protected.h:do_lookup_x` |
| 389 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_load_cache_lookup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 384 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strchr-sse2.S:index [/usr/lib64/ld-linux-x86-64.so.2]` |
| 371 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/memset-vec-unaligned-erms.S:memset [/usr/lib64/ld-linux-x86-64.so.2]` |
| 351 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_relocate_object_no_relro` |
| 346 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strlen-sse2.S:strlen [/usr/lib64/ld-linux-x86-64.so.2]` |
| 324 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./get-dynamic-info.h:dl_main` |
| 314 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-tls_block_align.h:_dl_allocate_tls_storage` |
| 292 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-load.h:_dl_map_new_object` |
| 291 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-map-segments.h:_dl_map_new_object` |
| 278 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:_dl_sort_maps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 278 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../string/strcspn.c:strcspn [/usr/lib64/ld-linux-x86-64.so.2]` |
| 277 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:init_cpu_features.constprop.0` |
| 271 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./get-dynamic-info.h:_dl_start` |
| 259 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup-direct.c:_dl_lookup_direct [/usr/lib64/ld-linux-x86-64.so.2]` |
| 252 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__GI___tunable_set_val [/usr/lib64/ld-linux-x86-64.so.2]` |
| 245 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/mmap64.c:mmap [/usr/lib64/ld-linux-x86-64.so.2]` |
| 233 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:get_common_cache_info.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 231 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:_dl_start [/usr/lib64/ld-linux-x86-64.so.2]` |
| 221 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps.c:_dl_important_hwcaps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 217 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-parse_auxv.h:_dl_sysdep_parse_arguments` |
| 207 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-fini.c:_dl_fini [/usr/lib64/ld-linux-x86-64.so.2]` |
| 207 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:dfs_traversal.part.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 206 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dlfo_process_initial [/usr/lib64/ld-linux-x86-64.so.2]` |
| 197 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove-vec-unaligned-erms.S:memcpy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 187 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_lookup_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 182 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:init_cpu_features.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 179 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/genops.c:_IO_flush_all [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/genops.c:_IO_cleanup [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:update_active.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-init.c:call_init.part.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 145 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:open_verify.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 129 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_process_pt_gnu_property [/usr/lib64/ld-linux-x86-64.so.2]` |
| 126 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_catch_exception [/usr/lib64/ld-linux-x86-64.so.2]` |
| 124 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:lookup_malloc_symbol [/usr/lib64/ld-linux-x86-64.so.2]` |
| 120 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/stackinfo.h:_dl_map_new_object` |
| 114 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_finalize.c:__cxa_finalize [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 110 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove-vec-unaligned-erms.S:mempcpy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 109 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-init.c:_dl_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 108 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-setup_hash.c:_dl_setup_hash [/usr/lib64/ld-linux-x86-64.so.2]` |
| 102 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-call_fini.c:_dl_call_fini [/usr/lib64/ld-linux-x86-64.so.2]` |
| 102 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-object.c:_dl_add_to_namespace_list [/usr/lib64/ld-linux-x86-64.so.2]` |
| 101 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_allocate_tls_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 99 | 0.00% | `???:D$$json_5ffilter$$argGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 97 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_determine_tlsoffset [/usr/lib64/ld-linux-x86-64.so.2]` |
| 95 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dlfo_sort_mappings [/usr/lib64/ld-linux-x86-64.so.2]` |
| 89 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_maybe_load_ldsocache` |
| 89 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_relocate_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 88 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-scratch-buffer.h:_dl_map_object_deps` |
| 85 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_map_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 83 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/exit.c:__run_exit_handlers [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 80 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal-malloc.c:__minimal_calloc [/usr/lib64/ld-linux-x86-64.so.2]` |
| 76 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:__ptmalloc_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 75 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_init_paths [/usr/lib64/ld-linux-x86-64.so.2]` |
| 75 | 0.00% | `???:main [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 73 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_load_cache_tunables` |
| 73 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_check_ldsocache_needs_loading [/usr/lib64/ld-linux-x86-64.so.2]` |
| 72 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:handle_preload_list [/usr/lib64/ld-linux-x86-64.so.2]` |
| 72 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/setjmp/../sysdeps/x86_64/setjmp.S:__sigsetjmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 70 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/../csu/libc-start.c:__libc_start_main@@GLIBC_2.34 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 64 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-prop.h:_dl_process_pt_gnu_property` |
| 63 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-prop.h:dl_main` |
| 63 | 0.00% | `???:D$$std_2fargs$$argInto [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 60 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-version.c:_dl_check_all_versions [/usr/lib64/ld-linux-x86-64.so.2]` |
| 58 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_notify_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memset-vec-unaligned-erms.S:__memset_avx2_unaligned_erms [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:get_common_indices.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_maybe_load_ldsocache [/usr/lib64/ld-linux-x86-64.so.2]` |
| 55 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:sysmalloc_mmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 54 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:__libc_malloc2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 53 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/memcmp-sse2.S:bcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 51 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/open64_nocancel.c:__open_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 49 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-scratch-buffer.h:_dl_load_cache_lookup` |
| 48 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-map-segment-align.c:_dl_map_segment_align [/usr/lib64/ld-linux-x86-64.so.2]` |
| 46 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/sbrk.c:sbrk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 46 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-exec-post.h:dl_main` |
| 45 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_init_static_tls [/usr/lib64/ld-linux-x86-64.so.2]` |
| 44 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:free [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 44 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/do-rel.h:_dl_start` |
| 44 | 0.00% | `???:D$$std_2fargs$$argsCopyGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 43 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-mutex.c:__rtld_mutex_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 41 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_init_real [/usr/lib64/ld-linux-x86-64.so.2]` |
| 41 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-misc.c:_dl_sysdep_read_whole_file [/usr/lib64/ld-linux-x86-64.so.2]` |
| 40 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/malloc/scratch_buffer_set_array_size.c:__libc_scratch_buffer_set_array_size [/usr/lib64/ld-linux-x86-64.so.2]` |
| 39 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dl_find_object_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:tcache_free_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_start [/usr/lib64/ld-linux-x86-64.so.2]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:expand_dst.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 37 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-hwcaps.h:_dl_important_hwcaps` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_atexit.c:__cxa_atexit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_tls_static_surplus_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:openaux [/usr/lib64/ld-linux-x86-64.so.2]` |
| 35 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_lock.c:pthread_mutex_lock@@GLIBC_2.2.5 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 34 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strrchr-avx2.S:__strrchr_avx2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 33 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:free'2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 33 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:malloc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__set_vma_name [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_lookup_map` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/strdup.c:strdup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 31 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:__tls_init_tp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 31 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__set_vma_name [/usr/lib64/ld-linux-x86-64.so.2]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/register-atfork.c:__unregister_atfork [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/posix/dl-fileid.h:_dl_map_new_object` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/get-isa-level.h:update_active.constprop.0` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_activity_nsid [/usr/lib64/ld-linux-x86-64.so.2]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_post_relocate [/usr/lib64/ld-linux-x86-64.so.2]` |
| 29 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:munmap_chunk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_atexit.c:__new_exitfn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_allocate_tls_storage [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_dst_count [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:init_tls [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `???:0x000000000489c6f0 [???]` |
| 27 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86/cacheinfo.h:__x86_cacheinfo` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/libc-cleanup.c:__libc_cleanup_push_defer [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_unlock.c:pthread_mutex_unlock@@GLIBC_2.2.5 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-extra_tls.h:_dl_determine_tlsoffset` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/rseq-internal.h:__tls_init_tp` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/../sysdeps/nptl/pthread_early_init.h:__libc_early_init` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/init-misc.c:__init_misc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/../sysdeps/x86_64/setjmp.S:__sigsetjmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_tls_initial_modid_limit_setup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/get-isa-level.h:_dl_hwcaps_subdirs_active` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_catch_error [/usr/lib64/ld-linux-x86-64.so.2]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_protect_relro [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_add_to_slotinfo [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:rtld_mutex_dummy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-call-libc-early-init.c:_dl_call_libc_early_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/syscall-template.S:mprotect [/usr/lib64/ld-linux-x86-64.so.2]` |
| 23 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/mmap64.c:mmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 23 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_conf.c:__pthread_tunables_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 23 | 0.00% | `???:0x0000000000025ee0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/../sysdeps/nptl/libc_start_call_main.h:(below main) [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/stdfiles.c:_IO_stdfiles_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-avx2.h:wcschr` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-cet.c:_dl_cet_check [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:_int_free_chunk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_start` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_initialize [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_update [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/libc-cleanup.c:__libc_cleanup_pop_restore [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strnlen` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-evex.h:wmemchr` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-sym-post.h:lookup_malloc_symbol` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_objclose [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_load_cache_tunables [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_receive_error [/usr/lib64/ld-linux-x86-64.so.2]` |
| 19 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/libc_early_init.c:__libc_early_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 19 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:expand_dynamic_string_token [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/morecore.c:__glibc_morecore [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_change_state [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/close_nocancel.c:__GI___close_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/fstat64.c:fstat [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `???:D$$json_5ffilter$$parseSize [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/init-first.c:_init_first [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/ctype/ctype-info.c:__ctype_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memset.h:__memset_chk` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memset.h:memset` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:__tls_pre_init_tp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__memcpy_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__memmove_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__mempcpy_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/../sysdeps/unix/sysv/linux/getrandom.c:__getrandom_early_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:memcpy@@GLIBC_2.14` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:memmove` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:mempcpy` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wmemset.h:wmemset` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-load-post.h:_dl_map_new_object` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/fstatat64.c:fstatat [/usr/lib64/ld-linux-x86-64.so.2]` |
| 15 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_new_object` |
| 15 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:map_doit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/brk.c:brk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/scratch_buffer.h:_dl_map_object_deps` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_map_new_object` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:dl_main` |
| 13 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_assign_tls_modid [/usr/lib64/ld-linux-x86-64.so.2]` |
| 13 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-execstack-tunable.c:_dl_handle_execstack_tunable [/usr/lib64/ld-linux-x86-64.so.2]` |
| 13 | 0.00% | `???:0x00000000000010c0 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 13 | 0.00% | `???:0x00000000000010e0 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/sysdep-cancel.h:write` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/vtables.c:check_stdfiles_vtables [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_thread_atexit_impl.c:__call_tls_dtors [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strchr.c:index [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcmp.c:strcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncmp.c:strncmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/csu/../sysdeps/x86_64/start.S:(below main) [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_check_map_versions` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:_dl_sort_maps_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/read_nocancel.c:__read_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 12 | 0.00% | `???:0x0000000000001100 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 12 | 0.00% | `???:0x0000000000001120 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:memrchr` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memcmp.h:bcmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strcasecmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strcasecmp_l` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strncasecmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strncasecmp_l` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:stpcpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:strcat` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:strcpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strncpy.h:stpncpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strncpy.h:strncpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-avx2.h:wcscmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-memcmp.h:wmemcmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcslen.h:wcslen` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcslen.h:wcsnlen` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../misc/sbrk.c:sbrk [/usr/lib64/ld-linux-x86-64.so.2]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/x86/dl-minsigstacksize.h:get_common_indices.constprop.0` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-hwcaps-subdirs.c:_dl_hwcaps_subdirs_active [/usr/lib64/ld-linux-x86-64.so.2]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:version_check_doit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/resource/../sysdeps/unix/sysv/linux/getrlimit64.c:getrlimit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:rindex` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strchrnul` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strlen` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-evex.h:memchr` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_objopen [/usr/lib64/ld-linux-x86-64.so.2]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_init_stubs [/usr/lib64/ld-linux-x86-64.so.2]` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-call_tls_init_tp.h:init_tls` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-vdso.h:dl_main` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-isa-level.h:_dl_load_cache_lookup` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/access.c:access [/usr/lib64/ld-linux-x86-64.so.2]` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/../sysdeps/unix/sysv/linux/not-cancel.h:__ptmalloc_init` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:__minimal_calloc` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/stackinfo.h:dl_main` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_is_complete [/usr/lib64/ld-linux-x86-64.so.2]` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/../nptl/nptl-stack.h:__libc_early_init` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcpncpy` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcscat` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcsncpy` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps_split.c:_dl_hwcaps_split [/usr/lib64/ld-linux-x86-64.so.2]` |
| 7 | 0.00% | `???:0x0000000004001000 [???]` |
| 7 | 0.00% | `???:0x0000000004870000 [???]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/write.c:write [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/syscall-template.S:munmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/sigjmp.c:__sigjmp_save [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/exit.c:exit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_count_modids [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/list.h:__tls_init_tp` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_map_object_deps` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_start` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/brk.c:brk [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-vdso-setup.h:dl_main` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-get-cpu-features.c:__x86_cpu_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__tunable_is_initialized [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__is_decorate_maps_enabled [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-debug.h:dl_main` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-get-cpu-features.c:_dl_x86_init_cpu_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-main.h:dl_main` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_activity_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_preinit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `???:0x0000000000001050 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 5 | 0.00% | `???:0x0000000000001070 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/../string/bits/string_fortified.h:tcache_free_init` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:__libc_malloc2` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/brk_call.h:brk` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strnlen.c:strnlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemchr.c:wmemchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemset.c:wmemset [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_important_hwcaps` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_load_cache_lookup` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-osinfo.h:dl_main` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/not-cancel.h:dl_main` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-cet.c:_dl_cet_setup_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug_state.c:_dl_debug_state [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../include/rtld-malloc.h:strdup` |
| 4 | 0.00% | `???:0x0000000004002b8c [???]` |
| 4 | 0.00% | `???:0x0000000004870280 [???]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:free` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/../sysdeps/unix/sysv/linux/_exit.c:_Exit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/../sysdeps/x86_64/bsd-_setjmp.S:_setjmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86/cacheinfo.c:__x86_cacheinfo [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcspn.c:strcspn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strpbrk.c:strpbrk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strspn.c:strspn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_allocate_tls_storage` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_init_paths` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:init_tls` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memcpy_chk.c:__memcpy_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memmove_chk.c:__memmove_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/mempcpy_chk.c:__mempcpy_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memset_chk.c:__memset_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/libioP.h:_IO_cleanup` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/libioP.h:_IO_flush_all` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/../malloc/dynarray-skeleton.c:__unregister_atfork` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memchr.c:memchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memcpy.c:memcpy@@GLIBC_2.14 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove.c:memmove [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/mempcpy.c:mempcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memset.c:memset [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strchrnul.c:strchrnul [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strlen.c:strlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strrchr.c:rindex [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcpncpy.c:wcpncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcscat.c:wcscat [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcschr.c:wcschr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcsncpy.c:wcsncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_load_cache_lookup` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/brk_call.h:brk` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_start_cleanup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/x86/dl-hwcap2.h:update_active.constprop.0` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./setup-vdso.h:dl_main` |
| 2 | 0.00% | `???:0x000000000489c630 [???]` |
| 2 | 0.00% | `???:0x000000000489c710 [???]` |
| 2 | 0.00% | `???:0x000000000489c770 [???]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memcmp.c:bcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memrchr.c:memrchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/stpcpy.c:stpcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/stpncpy.c:stpncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcasecmp.c:strcasecmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcasecmp_l.c:strcasecmp_l [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcat.c:strcat [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcpy.c:strcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncase.c:strncasecmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncase_l.c:strncasecmp_l [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncpy.c:strncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcscmp.c:wcscmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcslen.c:wcslen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcsnlen.c:wcsnlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemcmp.c:wmemcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_find_object_init` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-reseed-random.h:dl_main` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_sysdep_start` |
| 1 | 0.00% | `???:0x0000000004001030 [???]` |
| 1 | 0.00% | `???:0x0000000004870030 [???]` |

#### Historical Size 1600000 full threshold-100 symbol table

Command: `callgrind_annotate --threshold=100 "$S/cg_1600000.callgrind"`; exit code `0`; `PROGRAM TOTALS` = 1,837,314,248.

| Ir | percent | file:function |
|---:|---:|---|
| 358,482,324 | 19.51% | `???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 355,032,285 | 19.32% | `???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 353,892,800 | 19.26% | `???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 236,590,905 | 12.88% | `???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 203,200,017 | 11.06% | `???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 174,400,000 | 9.49% | `???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 126,769,106 | 6.90% | `???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 28,800,011 | 1.57% | `???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 25,309 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:do_lookup_x [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21,185 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__GI___tunables_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 16,681 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_relocate_object_no_relro [/usr/lib64/ld-linux-x86-64.so.2]` |
| 9,301 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-new-hash.h:_dl_lookup_symbol_x` |
| 9,017 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:_dl_lookup_symbol_x [/usr/lib64/ld-linux-x86-64.so.2]` |
| 8,559 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/do-rel.h:_dl_relocate_object_no_relro` |
| 6,026 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strcmp-sse2.S:strcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5,818 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.h:__GI___tunables_init` |
| 5,590 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup.c:check_match [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4,467 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_relocate_object_no_relro` |
| 3,694 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:intel_check_word.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 2,829 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-version.c:_dl_check_map_versions [/usr/lib64/ld-linux-x86-64.so.2]` |
| 1,992 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../bits/stdlib-bsearch.h:intel_check_word.constprop.0` |
| 1,400 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_map_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 1,088 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:dl_main [/usr/lib64/ld-linux-x86-64.so.2]` |
| 936 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:_dl_map_object_deps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 857 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_cache_libcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 747 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:__ptmalloc_init` |
| 667 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-environ.c:_dl_next_ld_env_entry [/usr/lib64/ld-linux-x86-64.so.2]` |
| 650 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/get-dynamic-info.h:_dl_map_new_object` |
| 589 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__tunable_get_val [/usr/lib64/ld-linux-x86-64.so.2]` |
| 559 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-object.c:_dl_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 523 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:handle_intel.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 487 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps_split.c:_dl_hwcaps_split_masked [/usr/lib64/ld-linux-x86-64.so.2]` |
| 485 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-find_object.h:_dl_find_object_from_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 472 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:_int_malloc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 470 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:do_lookup_x` |
| 464 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal-malloc.c:__minimal_malloc [/usr/lib64/ld-linux-x86-64.so.2]` |
| 403 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_parse_arguments [/usr/lib64/ld-linux-x86-64.so.2]` |
| 401 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-misc.c:_dl_name_match_p [/usr/lib64/ld-linux-x86-64.so.2]` |
| 390 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-protected.h:do_lookup_x` |
| 389 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_load_cache_lookup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 384 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strchr-sse2.S:index [/usr/lib64/ld-linux-x86-64.so.2]` |
| 371 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/memset-vec-unaligned-erms.S:memset [/usr/lib64/ld-linux-x86-64.so.2]` |
| 351 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_relocate_object_no_relro` |
| 346 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/strlen-sse2.S:strlen [/usr/lib64/ld-linux-x86-64.so.2]` |
| 324 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./get-dynamic-info.h:dl_main` |
| 314 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-tls_block_align.h:_dl_allocate_tls_storage` |
| 292 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-load.h:_dl_map_new_object` |
| 291 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-map-segments.h:_dl_map_new_object` |
| 278 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:_dl_sort_maps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 278 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../string/strcspn.c:strcspn [/usr/lib64/ld-linux-x86-64.so.2]` |
| 277 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:init_cpu_features.constprop.0` |
| 271 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./get-dynamic-info.h:_dl_start` |
| 259 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-lookup-direct.c:_dl_lookup_direct [/usr/lib64/ld-linux-x86-64.so.2]` |
| 252 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__GI___tunable_set_val [/usr/lib64/ld-linux-x86-64.so.2]` |
| 245 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/mmap64.c:mmap [/usr/lib64/ld-linux-x86-64.so.2]` |
| 233 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-cacheinfo.h:get_common_cache_info.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 231 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:_dl_start [/usr/lib64/ld-linux-x86-64.so.2]` |
| 221 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps.c:_dl_important_hwcaps [/usr/lib64/ld-linux-x86-64.so.2]` |
| 217 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-parse_auxv.h:_dl_sysdep_parse_arguments` |
| 207 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-fini.c:_dl_fini [/usr/lib64/ld-linux-x86-64.so.2]` |
| 207 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:dfs_traversal.part.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 206 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dlfo_process_initial [/usr/lib64/ld-linux-x86-64.so.2]` |
| 197 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove-vec-unaligned-erms.S:memcpy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 187 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_lookup_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 182 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:init_cpu_features.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 179 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/genops.c:_IO_flush_all [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/genops.c:_IO_cleanup [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:update_active.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 168 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-init.c:call_init.part.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 145 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:open_verify.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 129 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_process_pt_gnu_property [/usr/lib64/ld-linux-x86-64.so.2]` |
| 126 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_catch_exception [/usr/lib64/ld-linux-x86-64.so.2]` |
| 124 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:lookup_malloc_symbol [/usr/lib64/ld-linux-x86-64.so.2]` |
| 120 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/stackinfo.h:_dl_map_new_object` |
| 114 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_finalize.c:__cxa_finalize [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 114 | 0.00% | `???:D$$json_5ffilter$$argGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 110 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove-vec-unaligned-erms.S:mempcpy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 109 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-init.c:_dl_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 108 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-setup_hash.c:_dl_setup_hash [/usr/lib64/ld-linux-x86-64.so.2]` |
| 102 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-call_fini.c:_dl_call_fini [/usr/lib64/ld-linux-x86-64.so.2]` |
| 102 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-object.c:_dl_add_to_namespace_list [/usr/lib64/ld-linux-x86-64.so.2]` |
| 101 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_allocate_tls_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 97 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_determine_tlsoffset [/usr/lib64/ld-linux-x86-64.so.2]` |
| 95 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dlfo_sort_mappings [/usr/lib64/ld-linux-x86-64.so.2]` |
| 89 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_maybe_load_ldsocache` |
| 89 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_relocate_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 88 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-scratch-buffer.h:_dl_map_object_deps` |
| 85 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_map_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 83 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/exit.c:__run_exit_handlers [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 80 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal-malloc.c:__minimal_calloc [/usr/lib64/ld-linux-x86-64.so.2]` |
| 76 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:__ptmalloc_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 75 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_init_paths [/usr/lib64/ld-linux-x86-64.so.2]` |
| 75 | 0.00% | `???:main [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 73 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_load_cache_tunables` |
| 73 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_check_ldsocache_needs_loading [/usr/lib64/ld-linux-x86-64.so.2]` |
| 72 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:handle_preload_list [/usr/lib64/ld-linux-x86-64.so.2]` |
| 72 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/setjmp/../sysdeps/x86_64/setjmp.S:__sigsetjmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 70 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/../csu/libc-start.c:__libc_start_main@@GLIBC_2.34 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 68 | 0.00% | `???:D$$std_2fargs$$argInto [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 64 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-prop.h:_dl_process_pt_gnu_property` |
| 63 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-prop.h:dl_main` |
| 60 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-version.c:_dl_check_all_versions [/usr/lib64/ld-linux-x86-64.so.2]` |
| 58 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_notify_new_object [/usr/lib64/ld-linux-x86-64.so.2]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memset-vec-unaligned-erms.S:__memset_avx2_unaligned_erms [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/cpu-features.c:get_common_indices.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 57 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_maybe_load_ldsocache [/usr/lib64/ld-linux-x86-64.so.2]` |
| 55 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:sysmalloc_mmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 54 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:__libc_malloc2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 53 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/../multiarch/memcmp-sse2.S:bcmp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 51 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/open64_nocancel.c:__open_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 50 | 0.00% | `???:D$$std_2fargs$$argsCopyGo [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 49 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-scratch-buffer.h:_dl_load_cache_lookup` |
| 48 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-map-segment-align.c:_dl_map_segment_align [/usr/lib64/ld-linux-x86-64.so.2]` |
| 46 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/sbrk.c:sbrk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 46 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-exec-post.h:dl_main` |
| 45 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_init_static_tls [/usr/lib64/ld-linux-x86-64.so.2]` |
| 44 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:free [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 44 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/do-rel.h:_dl_start` |
| 43 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-mutex.c:__rtld_mutex_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 41 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_init_real [/usr/lib64/ld-linux-x86-64.so.2]` |
| 41 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-misc.c:_dl_sysdep_read_whole_file [/usr/lib64/ld-linux-x86-64.so.2]` |
| 40 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/malloc/scratch_buffer_set_array_size.c:__libc_scratch_buffer_set_array_size [/usr/lib64/ld-linux-x86-64.so.2]` |
| 39 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-find_object.c:_dl_find_object_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:tcache_free_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_start [/usr/lib64/ld-linux-x86-64.so.2]` |
| 38 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:expand_dst.constprop.0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 37 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-hwcaps.h:_dl_important_hwcaps` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_atexit.c:__cxa_atexit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_tls_static_surplus_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 36 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-deps.c:openaux [/usr/lib64/ld-linux-x86-64.so.2]` |
| 35 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_lock.c:pthread_mutex_lock@@GLIBC_2.2.5 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 34 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strrchr-avx2.S:__strrchr_avx2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 33 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:free'2 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 33 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:malloc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__set_vma_name [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_lookup_map` |
| 32 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/strdup.c:strdup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 31 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:__tls_init_tp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 31 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__set_vma_name [/usr/lib64/ld-linux-x86-64.so.2]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/register-atfork.c:__unregister_atfork [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/posix/dl-fileid.h:_dl_map_new_object` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/get-isa-level.h:update_active.constprop.0` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_activity_nsid [/usr/lib64/ld-linux-x86-64.so.2]` |
| 30 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_post_relocate [/usr/lib64/ld-linux-x86-64.so.2]` |
| 29 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:munmap_chunk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_atexit.c:__new_exitfn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_allocate_tls_storage [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:_dl_dst_count [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:init_tls [/usr/lib64/ld-linux-x86-64.so.2]` |
| 28 | 0.00% | `???:0x000000000489c6f0 [???]` |
| 27 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86/cacheinfo.h:__x86_cacheinfo` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/libc-cleanup.c:__libc_cleanup_push_defer [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_unlock.c:pthread_mutex_unlock@@GLIBC_2.2.5 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-extra_tls.h:_dl_determine_tlsoffset` |
| 26 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/rseq-internal.h:__tls_init_tp` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/../sysdeps/nptl/pthread_early_init.h:__libc_early_init` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/init-misc.c:__init_misc [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/../sysdeps/x86_64/setjmp.S:__sigsetjmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_tls_initial_modid_limit_setup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/get-isa-level.h:_dl_hwcaps_subdirs_active` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_catch_error [/usr/lib64/ld-linux-x86-64.so.2]` |
| 25 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-reloc.c:_dl_protect_relro [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_add_to_slotinfo [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:rtld_mutex_dummy [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-call-libc-early-init.c:_dl_call_libc_early_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 24 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/syscall-template.S:mprotect [/usr/lib64/ld-linux-x86-64.so.2]` |
| 23 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/mmap64.c:mmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 23 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/pthread_mutex_conf.c:__pthread_tunables_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 23 | 0.00% | `???:0x0000000000025ee0 [/usr/lib64/ld-linux-x86-64.so.2]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/../sysdeps/nptl/libc_start_call_main.h:(below main) [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/stdfiles.c:_IO_stdfiles_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-avx2.h:wcschr` |
| 22 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-cet.c:_dl_cet_check [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/malloc.c:_int_free_chunk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_start` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_initialize [/usr/lib64/ld-linux-x86-64.so.2]` |
| 21 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_update [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/nptl/libc-cleanup.c:__libc_cleanup_pop_restore [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strnlen` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-evex.h:wmemchr` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-sym-post.h:lookup_malloc_symbol` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_objclose [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-cache.c:_dl_load_cache_tunables [/usr/lib64/ld-linux-x86-64.so.2]` |
| 20 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-catch.c:_dl_receive_error [/usr/lib64/ld-linux-x86-64.so.2]` |
| 19 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/libc_early_init.c:__libc_early_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 19 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-load.c:expand_dynamic_string_token [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/morecore.c:__glibc_morecore [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug.c:_dl_debug_change_state [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/close_nocancel.c:__GI___close_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/fstat64.c:fstat [/usr/lib64/ld-linux-x86-64.so.2]` |
| 18 | 0.00% | `???:D$$json_5ffilter$$parseSize [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/csu/init-first.c:_init_first [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/ctype/ctype-info.c:__ctype_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memset.h:__memset_chk` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memset.h:memset` |
| 17 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/nptl/dl-tls_init_tp.c:__tls_pre_init_tp [/usr/lib64/ld-linux-x86-64.so.2]` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__memcpy_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__memmove_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/ifunc-memmove.h:__mempcpy_chk` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/../sysdeps/unix/sysv/linux/getrandom.c:__getrandom_early_init [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:memcpy@@GLIBC_2.14` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:memmove` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memmove.h:mempcpy` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wmemset.h:wmemset` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-load-post.h:_dl_map_new_object` |
| 16 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/fstatat64.c:fstatat [/usr/lib64/ld-linux-x86-64.so.2]` |
| 15 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_new_object` |
| 15 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:map_doit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/brk.c:brk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/scratch_buffer.h:_dl_map_object_deps` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_map_new_object` |
| 14 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:dl_main` |
| 13 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_assign_tls_modid [/usr/lib64/ld-linux-x86-64.so.2]` |
| 13 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-execstack-tunable.c:_dl_handle_execstack_tunable [/usr/lib64/ld-linux-x86-64.so.2]` |
| 13 | 0.00% | `???:0x00000000000010c0 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 13 | 0.00% | `???:0x00000000000010e0 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/sysdep-cancel.h:write` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/vtables.c:check_stdfiles_vtables [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/cxa_thread_atexit_impl.c:__call_tls_dtors [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strchr.c:index [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcmp.c:strcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncmp.c:strncmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/csu/../sysdeps/x86_64/start.S:(below main) [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_check_map_versions` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-sort-maps.c:_dl_sort_maps_init [/usr/lib64/ld-linux-x86-64.so.2]` |
| 12 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/read_nocancel.c:__read_nocancel [/usr/lib64/ld-linux-x86-64.so.2]` |
| 12 | 0.00% | `???:0x0000000000001100 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 12 | 0.00% | `???:0x0000000000001120 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:memrchr` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-memcmp.h:bcmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strcasecmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strcasecmp_l` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strncasecmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcasecmp.h:strncasecmp_l` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:stpcpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:strcat` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strcpy.h:strcpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strncpy.h:stpncpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-strncpy.h:strncpy` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-avx2.h:wcscmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-memcmp.h:wmemcmp` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcslen.h:wcslen` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcslen.h:wcsnlen` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../misc/sbrk.c:sbrk [/usr/lib64/ld-linux-x86-64.so.2]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/x86/dl-minsigstacksize.h:get_common_indices.constprop.0` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-hwcaps-subdirs.c:_dl_hwcaps_subdirs_active [/usr/lib64/ld-linux-x86-64.so.2]` |
| 11 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/rtld.c:version_check_doit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/resource/../sysdeps/unix/sysv/linux/getrlimit64.c:getrlimit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:rindex` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strchrnul` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-avx2.h:strlen` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/ifunc-evex.h:memchr` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_objopen [/usr/lib64/ld-linux-x86-64.so.2]` |
| 10 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_init_stubs [/usr/lib64/ld-linux-x86-64.so.2]` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-call_tls_init_tp.h:init_tls` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-vdso.h:dl_main` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-isa-level.h:_dl_load_cache_lookup` |
| 9 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/access.c:access [/usr/lib64/ld-linux-x86-64.so.2]` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/../sysdeps/unix/sysv/linux/not-cancel.h:__ptmalloc_init` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:__minimal_calloc` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/stackinfo.h:dl_main` |
| 8 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-minimal.c:__rtld_malloc_is_complete [/usr/lib64/ld-linux-x86-64.so.2]` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/elf/../nptl/nptl-stack.h:__libc_early_init` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcpncpy` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcscat` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/ifunc-wcs.h:wcsncpy` |
| 7 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-hwcaps_split.c:_dl_hwcaps_split [/usr/lib64/ld-linux-x86-64.so.2]` |
| 7 | 0.00% | `???:0x0000000004001000 [???]` |
| 7 | 0.00% | `???:0x0000000004870000 [???]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/io/../sysdeps/unix/sysv/linux/write.c:write [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/syscall-template.S:munmap [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/sigjmp.c:__sigjmp_save [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdlib/exit.c:exit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../elf/dl-tls.c:_dl_count_modids [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/list.h:__tls_init_tp` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_map_object_deps` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/ldsodefs.h:_dl_start` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/brk.c:brk [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-vdso-setup.h:dl_main` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-get-cpu-features.c:__x86_cpu_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-tunables.c:__tunable_is_initialized [/usr/lib64/ld-linux-x86-64.so.2]` |
| 6 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/setvmaname.c:__is_decorate_maps_enabled [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-debug.h:dl_main` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86/dl-get-cpu-features.c:_dl_x86_init_cpu_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./dl-main.h:dl_main` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_activity_map [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-audit.c:_dl_audit_preinit [/usr/lib64/ld-linux-x86-64.so.2]` |
| 5 | 0.00% | `???:0x0000000000001050 [/usr/lib64/valgrind/valgrind/vgpreload_core-amd64-linux.so]` |
| 5 | 0.00% | `???:0x0000000000001070 [/tmp/talma-json-filter-profile-Vzma8z/run/json_filter]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/../string/bits/string_fortified.h:tcache_free_init` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:__libc_malloc2` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/misc/../sysdeps/unix/sysv/linux/brk_call.h:brk` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strnlen.c:strnlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemchr.c:wmemchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemset.c:wmemset [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_important_hwcaps` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_load_cache_lookup` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-osinfo.h:dl_main` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/not-cancel.h:dl_main` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-cet.c:_dl_cet_setup_features [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/dl-debug_state.c:_dl_debug_state [/usr/lib64/ld-linux-x86-64.so.2]` |
| 4 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/string/../include/rtld-malloc.h:strdup` |
| 4 | 0.00% | `???:0x0000000004002b8c [???]` |
| 4 | 0.00% | `???:0x0000000004870280 [???]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/malloc/arena.c:free` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/../sysdeps/unix/sysv/linux/_exit.c:_Exit [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/setjmp/../sysdeps/x86_64/bsd-_setjmp.S:_setjmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86/cacheinfo.c:__x86_cacheinfo [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcspn.c:strcspn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strpbrk.c:strpbrk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strspn.c:strspn [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_allocate_tls_storage` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_init_paths` |
| 3 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:init_tls` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memcpy_chk.c:__memcpy_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memmove_chk.c:__memmove_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/mempcpy_chk.c:__mempcpy_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/debug/../sysdeps/x86_64/multiarch/memset_chk.c:__memset_chk [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/libioP.h:_IO_cleanup` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/libio/libioP.h:_IO_flush_all` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/posix/../malloc/dynarray-skeleton.c:__unregister_atfork` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memchr.c:memchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memcpy.c:memcpy@@GLIBC_2.14 [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memmove.c:memmove [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/mempcpy.c:mempcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memset.c:memset [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strchrnul.c:strchrnul [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strlen.c:strlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strrchr.c:rindex [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcpncpy.c:wcpncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcscat.c:wcscat [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcschr.c:wcschr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcsncpy.c:wcsncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/generic/dl-cache.h:_dl_load_cache_lookup` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/brk_call.h:brk` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-sysdep.c:_dl_sysdep_start_cleanup [/usr/lib64/ld-linux-x86-64.so.2]` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/x86/dl-hwcap2.h:update_active.constprop.0` |
| 2 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/./setup-vdso.h:dl_main` |
| 2 | 0.00% | `???:0x000000000489c630 [???]` |
| 2 | 0.00% | `???:0x000000000489c710 [???]` |
| 2 | 0.00% | `???:0x000000000489c770 [???]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memcmp.c:bcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/memrchr.c:memrchr [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/stpcpy.c:stpcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/stpncpy.c:stpncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcasecmp.c:strcasecmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcasecmp_l.c:strcasecmp_l [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcat.c:strcat [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strcpy.c:strcpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncase.c:strncasecmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncase_l.c:strncasecmp_l [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/string/../sysdeps/x86_64/multiarch/strncpy.c:strncpy [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcscmp.c:wcscmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcslen.c:wcslen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wcsnlen.c:wcsnlen [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/wcsmbs/../sysdeps/x86_64/multiarch/wmemcmp.c:wmemcmp [/usr/lib64/glibc-hwcaps/x86-64-v3/libc.so.6]` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../include/rtld-malloc.h:_dl_find_object_init` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/unix/sysv/linux/dl-reseed-random.h:dl_main` |
| 1 | 0.00% | `/home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-machine.h:_dl_sysdep_start` |
| 1 | 0.00% | `???:0x0000000004001030 [???]` |
| 1 | 0.00% | `???:0x0000000004870030 [???]` |

### Historical Generation and parse-filter grouping

The grouping uses the same explicit symbol groups as the historical record. Generation contains `genGo`, `appStr`, `appNum`, `digGo`, and `revRange`; parse/filter contains `jExpect`, `jNumGo`, `jStrGo`, `jHex4`, `jRec`, `jArrayGo`, and `jb`; other is total `Ir` minus those groups. Absent rows `jExpect`, `appStr`, `jHex4`, and `jb` count as zero `Ir`. Shares and percentages are derived arithmetic over the measured Callgrind `Ir` table; they are measured Callgrind `Ir` under the recorded conditions, not production cycles or wall-clock phase attribution.

| size | total `Ir` | generation `Ir` | generation % | parse/filter `Ir` | parse/filter % | other `Ir` | other % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100000 | 110292725 | 54979775 | 49.848959% | 55166170 | 50.017959% | 146780 | 0.133082% |
| 400000 | 452457059 | 227312322 | 50.239535% | 224997963 | 49.728026% | 146774 | 0.032439% |
| 1600000 | 1837314248 | 925042352 | 50.347531% | 912125096 | 49.644480% | 146800 | 0.007990% |

At size 1600000 the named-symbol rows are:

| symbol | `Ir` | percent |
|---|---:|---:|
| `digGo` | 358482324 | 19.51% |
| `jNumGo` | 355032285 | 19.32% |
| `jRec` | 353892800 | 19.26% |
| `appNum` | 236590905 | 12.88% |
| `genGo` | 203200017 | 11.06% |
| `jStrGo` | 174400000 | 9.49% |
| `revRange` | 126769106 | 6.90% |
| `jArrayGo` | 28800011 | 1.57% |
| `jExpect` | 0 (row absent) | 0.00% |
| `appStr` | 0 (row absent) | 0.00% |
| `jHex4` | 0 (row absent) | 0.00% |
| `jb` | 0 (row absent) | 0.00% |

At size 1600000, the residual digit/append subset `digGo` + `appNum` + `revRange` is 721,842,335 `Ir`, which is 39.287908% of total `Ir` and 78.033436% of generation-group `Ir`. These are measured Callgrind `Ir` shares under the recorded conditions, not production cycle shares.

### Historical Instrument limits

- Callgrind guest `Ir` includes process startup.
- Valgrind changes the execution environment; the result is not a production instruction count or production timing measure.
- Callgrind wall time is instrumentation overhead and is not a production timing measure.
- Function attribution uses binary symbols; inlining and symbol boundaries can merge or shift attribution. The generated Talma binary has `???` source locations for these symbols, as the full tables show.
- The profile is not a cache, RSS, wall-time, or memory-safety claim. Callgrind does not model the complete cache hierarchy or branch prediction by default and cannot see reference-count imbalance.
- Each size ran once at one normalized pathname. The run records guest `Ir` under these conditions and is not a distribution or variance study.


## Historical scope and run history (old input fa655d0)
- Input revision: `origin/main` `fa655d084f58f4421fdac6bfc1a391a75c9bb8eb`; `pre-cleanup:current/` tree `034b6d7af28bc1ceba1772830a2d30c7be7bac89`.
- Seed: 1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`. The workload and peer sources are the protected files under `pre-cleanup:benchmarks/workloads/json_filter/`.
- This was an ad hoc profile outside `tests/check.sh` and CI. It does not create a compiler benchmark row or a new ledger row.
- T-W3 remains not met. The preserved old record (`0.140291 s`, `1.98x` C-O2, `2.81x` Rust) is not a current-main measurement and is not used as a baseline or comparison.
- Successful scratch directory: `/tmp/talma-json-filter-profile-89taz5ah`. It was removed after the run. Profile wall time: 18.666380673 s; Callgrind run wall total: 9.055163450 s; Callgrind annotation wall total: 0.150191195 s.
- Probe history: exactly two rejected setup attempts plus one successful attempt, three denied `perf record` executions total. Setup attempt 1 ran one denied execution and was rejected for dot-formatted perf-count parsing. Setup attempt 2 ran one denied execution and was rejected because `callgrind_annotate --threshold=0` emitted no function rows. The successful attempt ran one denied execution. All three executions were denied; no fourth execution or further probe is permitted, and no further probe will be run.
- Implementer disclosure: no partial probe output was used as profile data, and no `sysctl`, `sudo`, or host-permission change was made. Raw logs for rejected setup attempts 1 and 2 are not retained. The no-effect claim for those two probes rests on this implementer disclosure and is not independently verified from retained raw logs. This missing-log case is not a passed arm or an independently verified check. Falsifier: any successful probe or any use of probe output rejects the PR.

## Historical host conditions and caps (old input fa655d0)

| item | value |
|---|---|
| hostname | `hakim-linux` |
| kernel | `Linux 7.3.8-378.current` |
| CPU model | `AMD Ryzen 9 9950X3D 16-Core Processor` |
| core count | `32` |
| distro | `Solus 4.9 Serenity` |
| gcc | `gcc (Solus) 15.2.1 20260604` |
| rustc | `rustc 1.99.1 (58cf8f9c3 2026-10-13)` |
| Python | `3.14.11` |
| Valgrind | `valgrind-3.28.1` |
| callgrind_annotate | `callgrind_annotate-3.28.1` |
| perf | `perf version 7.3.9` |
| load average | `2.76 2.42 2.64 3/4937 3341` |
| perf_event_paranoid | `2` |
| cpu0 scaling_cur_freq (kHz) | `5424987` |
| CPU max MHz (lscpu) | `5756,4521` |
| CPU min MHz (lscpu) | `624,1940` |
| /proc/cpuinfo cpu MHz | 5399.335, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 5387.569, 624.194, 5452.228, 5298.538, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 5388.443, 624.194, 624.194, 5402.632, 5379.749, 5402.705, 5391.443, 5516.948, 5302.962, 5399.215, 624.194 |
| quiet-host check | Quiet-check loop iteration 1 inside the successful runner: `passed: true`, `busy: []`, 4 process rows; own ancestry skipped; no unrelated process above 5% CPU. This is not setup attempt 1. |
| compile cap | `RLIMIT_AS=4000000000` bytes; 60 s CPU and wall watchdog for build processes. |
| normal run cap | `RLIMIT_AS=32000000000` bytes; `RLIMIT_CPU=60` and 60 s wall watchdog. |
| Callgrind cap | `RLIMIT_AS=32000000000` bytes and 120 s wall cap per run; no 60 s CPU cap on Callgrind. |
| wall protocol | One warm-up followed by N=9 timed process lifecycles per size and implementation, using Python `time.perf_counter` with blocking wait. |
| perf protocol | One warm-up followed by N=5 measured `perf stat` runs per implementation at size 1600000. |
| RSS protocol | One separate `os.fork`/`os.wait4` pass per implementation at size 1600000. |
| interposer protocol | One `LD_PRELOAD` libc malloc/free pass on Talma at size 1600000. |

The retained quiet-check result is `passed: true`, `busy: []`, four process rows, and own ancestry skipped. Here, "attempt: 1" in the quiet-check result means "quiet-check loop iteration 1", the first iteration of the quiet-check loop inside the successful runner; it is distinct from "setup attempt 1." No raw `ps` stdout, timestamp, or separate session id was retained.

## Historical build and output parity (old input fa655d0)
The following commands ran with the successful scratch directory for generated artifacts; repository commands ran from `/home/hakim/Projects/talma-public`. The compiler include roots were `current/lib`, `stdlib/lib`, `collections/lib`, and `arcs/prereqs/lib`.

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
/home/hakim/Projects/talma-public/assembler/target/release/talma_assembler /home/hakim/Projects/talma-public/current/frozen.clif /tmp/talma-json-filter-profile-89taz5ah/compiler.o
cc -o /tmp/talma-json-filter-profile-89taz5ah/compiler /tmp/talma-json-filter-profile-89taz5ah/compiler.o
/tmp/talma-json-filter-profile-89taz5ah/compiler -I /home/hakim/Projects/talma-public/current/lib -I /home/hakim/Projects/talma-public/stdlib/lib -I /home/hakim/Projects/talma-public/collections/lib -I /home/hakim/Projects/talma-public/arcs/prereqs/lib /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.talma
/home/hakim/Projects/talma-public/assembler/target/release/talma_assembler /tmp/talma-json-filter-profile-89taz5ah/json_filter.talma.clif /tmp/talma-json-filter-profile-89taz5ah/json_filter.o
cc -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma /tmp/talma-json-filter-profile-89taz5ah/json_filter.o
gcc -O0 -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_c0 /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.c
gcc -O2 -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_c2 /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.c
rustc -O -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_rust /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.rs
```

Raw stdout was captured before timing. `cmp -s` compared Talma with C-O0, C-O2, and Rust at every size; every comparison returned 0.

| size | implementation | bytes | sha256 |
|---:|---|---:|---|
| 100000 | talma | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | c0 | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | c2 | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | rust | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | talma | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | c0 | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | c2 | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | rust | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | talma | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | c0 | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | c2 | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | rust | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

| size | Talma vs C-O0 | Talma vs C-O2 | Talma vs Rust |
|---:|---:|---:|---:|
| 100000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |
| 400000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |
| 1600000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |

## Historical wall timing (old input fa655d0)
Times are seconds. Each row lists the warm-up and all nine timed trials; minimum, median, maximum, and population variance use the nine timed trials only. Displayed times are rounded to nine decimal places; variance is computed before rounding. No timing threshold or pass/fail timing rule is asserted.

| size | implementation | warm-up | timed trials (s) | min | median | max | population variance (s^2) |
|---:|---|---:|---|---:|---:|---:|---:|
| 100000 | talma | 0.007555683 | 0.006876655, 0.006963025, 0.006910745, 0.007133945, 0.006796585, 0.006979866, 0.006870416, 0.006744656, 0.007279734 | 0.006744656 | 0.006910745 | 0.007279734 | 2.473e-08 |
| 100000 | c0 | 0.017112439 | 0.016135242, 0.016268562, 0.017277728, 0.016402392, 0.016062432, 0.015978473, 0.016242072, 0.016369402, 0.016102143 | 0.015978473 | 0.016242072 | 0.017277728 | 1.333e-07 |
| 100000 | c2 | 0.005605840 | 0.005720730, 0.005389531, 0.005262211, 0.005117211, 0.005214572, 0.005166921, 0.005259551, 0.005254861, 0.005290941 | 0.005117211 | 0.005259551 | 0.005720730 | 2.762e-08 |
| 100000 | rust | 0.004132515 | 0.003991486, 0.003596917, 0.004068495, 0.004028636, 0.003773416, 0.003988396, 0.003832906, 0.003622698, 0.004346435 | 0.003596917 | 0.003988396 | 0.004346435 | 4.969e-08 |
| 400000 | talma | 0.024656012 | 0.025015840, 0.025191990, 0.028065340, 0.024787651, 0.028207079, 0.025592779, 0.024980601, 0.025010451, 0.025139090 | 0.024787651 | 0.025139090 | 0.028207079 | 1.634e-06 |
| 400000 | c0 | 0.062760016 | 0.062364878, 0.062079508, 0.062588666, 0.062816056, 0.062911835, 0.061596200, 0.061839769, 0.061873719, 0.061287171 | 0.061287171 | 0.062079508 | 0.062911835 | 2.768e-07 |
| 400000 | c2 | 0.018267885 | 0.018575833, 0.018720993, 0.018237585, 0.018654114, 0.019255941, 0.018234215, 0.017825996, 0.018452784, 0.018565374 | 0.017825996 | 0.018565374 | 0.019255941 | 1.389e-07 |
| 400000 | rust | 0.013613782 | 0.013639972, 0.015024476, 0.013895790, 0.014032520, 0.013647451, 0.013674731, 0.014122180, 0.013790860, 0.013561242 | 0.013561242 | 0.013790860 | 0.015024476 | 1.812e-07 |
| 1600000 | talma | 0.097857001 | 0.098520238, 0.098822737, 0.103839339, 0.097701571, 0.097158543, 0.098203139, 0.098492319, 0.102253764, 0.099232986 | 0.097158543 | 0.098520238 | 0.103839339 | 4.348e-06 |
| 1600000 | c0 | 0.249759538 | 0.249866967, 0.247164888, 0.246887028, 0.247966865, 0.247313496, 0.248126214, 0.248968671, 0.246113221, 0.246932849 | 0.246113221 | 0.247313496 | 0.249866967 | 1.196e-06 |
| 1600000 | c2 | 0.071644574 | 0.071651824, 0.071450495, 0.071527734, 0.071856874, 0.071678384, 0.071460245, 0.072968980, 0.071782403, 0.071822364 | 0.071450495 | 0.071678384 | 0.072968980 | 1.910e-07 |
| 1600000 | rust | 0.051554706 | 0.051015148, 0.054720535, 0.058381052, 0.050528510, 0.050530639, 0.051101028, 0.052055654, 0.052448202, 0.051371887 | 0.050528510 | 0.051371887 | 0.058381052 | 5.878e-06 |

Ratios below are arithmetic over the measured medians.

| size | Talma median (s) | T/C-O0 | T/C-O2 | T/Rust |
|---:|---:|---:|---:|---:|
| 100000 | 0.006910745 | 0.425484x | 1.313942x | 1.732713x |
| 400000 | 0.025139090 | 0.404950x | 1.354085x | 1.822881x |
| 1600000 | 0.098520238 | 0.398362x | 1.374476x | 1.917785x |

## Historical perf stat (old input fa655d0)
The exact commands at size 1600000, each run once as a warm-up and five times for measurements, are:

```sh
perf stat -e instructions:u,cycles:u /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000
perf stat -e instructions:u,cycles:u /tmp/talma-json-filter-profile-89taz5ah/json_filter_c2 1600000
perf stat -e instructions:u,cycles:u /tmp/talma-json-filter-profile-89taz5ah/json_filter_rust 1600000

```

The host formats integer counts with dot thousands separators; the runner removed grouping separators before arithmetic. `:u` counts user instructions and cycles and excludes kernel time; the counts include process startup and loader work.

| implementation | run | instructions:u | cycles:u | wall (s) |
|---|---|---:|---:|---:|
| talma | warm-up (excluded) | 2672355743 | 499069681 | 0.113302035 |
| talma | 1 | 2672355740 | 503944537 | 0.109693278 |
| talma | 2 | 2672355756 | 494435979 | 0.107347977 |
| talma | 3 | 2672355743 | 512795320 | 0.111091064 |
| talma | 4 | 2672355747 | 498705151 | 0.105294574 |
| talma | 5 | 2672355741 | 495146293 | 0.103032972 |
| c2 | warm-up (excluded) | 2090895916 | 361904378 | 0.081513239 |
| c2 | 1 | 2090895909 | 359482691 | 0.078828649 |
| c2 | 2 | 2090895917 | 359652834 | 0.078299230 |
| c2 | 3 | 2090895908 | 369552919 | 0.080676162 |
| c2 | 4 | 2090895914 | 359539729 | 0.080612663 |
| c2 | 5 | 2090895908 | 360423168 | 0.082791915 |
| rust | warm-up (excluded) | 1397727462 | 250009125 | 0.061908879 |
| rust | 1 | 1397727682 | 250274965 | 0.059303839 |
| rust | 2 | 1397726639 | 249664939 | 0.059328539 |
| rust | 3 | 1397727239 | 249613132 | 0.059520868 |
| rust | 4 | 1397726363 | 251947022 | 0.061407321 |
| rust | 5 | 1397727013 | 254055701 | 0.061904139 |

| implementation | event | min | median | max | population variance |
|---|---|---:|---:|---:|---:|
| talma | instructions:u | 2672355740 | 2672355743 | 2672355756 | 33.840 |
| talma | cycles:u | 494435979 | 498705151 | 512795320 | 46083662494036.000 |
| c2 | instructions:u | 2090895908 | 2090895909 | 2090895917 | 13.360 |
| c2 | cycles:u | 359482691 | 359652834 | 369552919 | 15413634916721.359 |
| rust | instructions:u | 1397726363 | 1397727013 | 1397727682 | 211536.960 |
| rust | cycles:u | 249613132 | 250274965 | 254055701 | 2880770426207.760 |

### Historical denied perf record probe (old input fa655d0)
Command: `perf record -g -o /tmp/talma-json-filter-profile-89taz5ah/perf.data -- /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 100000`
Return code: `255`; `perf_event_paranoid=2`; output file exists: `true`; output size: `0` bytes; wall: 0.024289233 s. This is the successful attempt's denied result and a host constraint, not a passed arm. The exact stderr text is retained in this Markdown record. No separate raw probe log or `perf.data` output file is retained after scratch cleanup; no independent raw-log verification is claimed. No further `perf record` variant was attempted in the successful profile, and no further probe will be run.
Exact stderr:

```text
Error:
Failure to open event 'cpu/cycles/Pu' on PMU 'cpu' which will be removed.
Access to performance monitoring and observability operations is limited.
Consider adjusting /proc/sys/kernel/perf_event_paranoid setting to open
access to performance monitoring and observability operations for processes
without CAP_PERFMON, CAP_SYS_PTRACE or CAP_SYS_ADMIN Linux capability.
More information can be found at 'Perf events and tool security' document:
https://www.kernel.org/doc/html/latest/admin-guide/perf-security.html
perf_event_paranoid setting is 2:
  -1: Allow use of (almost) all events by all users
      Ignore mlock limit after perf_event_mlock_kb without CAP_IPC_LOCK
>= 0: Disallow raw and ftrace function tracepoint access
>= 1: Disallow CPU event access
>= 2: Disallow kernel profiling
To make the adjusted perf_event_paranoid setting permanent preserve it
in /etc/sysctl.conf (e.g. kernel.perf_event_paranoid = <setting>)
Error:
Failure to open any events for recording.

```

## Historical Callgrind positive control (old input fa655d0)
The control was compiled with `cc -O2 -g` in the scratch directory. Its named function is `profile_control_loop`. Normal and Callgrind runs had the same exit code and byte-identical stdout (`cmp` rc=0).

| run | exit code | wall (s) | stdout sha256 | output file |
|---|---:|---:|---|---|
| normal | 0 | 0.058315601 | `1633715e5907ba95a1e67918b4489b361fa5fb7b106b988731b5e06deec248ce` | stdout `2040` |
| Callgrind | 0 | 1.014669087 | `1633715e5907ba95a1e67918b4489b361fa5fb7b106b988731b5e06deec248ce` | `/tmp/talma-json-filter-profile-89taz5ah/control.callgrind` (81880 bytes) |

Callgrind/normal wall overhead: 17.399616x. `profile_control_loop` Ir: 1500000011; annotation row: `1,500,000,011 (99.99%)  /tmp/talma-json-filter-profile-89taz5ah/control.c:profile_control_loop [/tmp/talma-json-filter-profile-89taz5ah/control]`.
Exact control commands:

```sh
cc -O2 -g -o /tmp/talma-json-filter-profile-89taz5ah/control /tmp/talma-json-filter-profile-89taz5ah/control.c
/tmp/talma-json-filter-profile-89taz5ah/control
valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/control.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/control
cmp -s /tmp/talma-json-filter-profile-89taz5ah/control.normal.out /tmp/talma-json-filter-profile-89taz5ah/control.callgrind.out
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/control.callgrind

```

`callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/control.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 100032294
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/control (PID 3593, part 1)
Thresholds:       99
1,500,145,306 (100.0%)  PROGRAM TOTALS
Ir                      file:function
1,500,000,011 (99.99%)  /tmp/talma-json-filter-profile-89taz5ah/control.c:profile_control_loop [/tmp/talma-json-filter-profile-89taz5ah/control]
-- Auto-annotated source: /tmp/talma-json-filter-profile-89taz5ah/control.c
            .           #include <stdio.h>
            .           __attribute__((noinline)) unsigned long profile_control_loop(unsigned long n) {
            1 ( 0.00%)      volatile unsigned long acc = 0;
1,500,000,008 (99.99%)      for (unsigned long i = 0; i < n; ++i) acc = (acc + (i % 17)) & 0xffff;
            1 ( 0.00%)      return acc;
            1 ( 0.00%)  }
           15 ( 0.00%)  int main(void) { printf("%lu\n", profile_control_loop(100000000UL)); return 0; }
1,500,000,011 (99.99%)  => /tmp/talma-json-filter-profile-89taz5ah/control.c:profile_control_loop (1x)
        1,226 ( 0.00%)  => /home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdio-common/printf.c:printf (1x)
          626 ( 0.00%)  => /home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-trampoline.h:_dl_runtime_resolve_xsave (1x)
1,500,000,026 (99.99%)  events annotated

```

## Historical Callgrind json_filter profile (old input fa655d0)
Each size ran once under Valgrind with a 120 s wall cap. Overhead ratios use the successful attempt's normal Talma median wall time for the same size. Callgrind wall time is an instrumentation-overhead measurement, not a production performance trial. Annotation code blocks preserve counts and rows; trailing padding whitespace is removed for Markdown.

### Historical size 100000 (old input fa655d0)
Command: `valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 100000`

```sh
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind
callgrind_annotate --threshold=100 /tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind

```

- Exit code: `0`; Callgrind wall: 0.457342547 s; overhead versus normal median: 66.178472x.
- Total `Ir`: 162484122 (`summary: 162484122`). Output file size: 79320 bytes.
- stdout: 10 bytes, sha256 `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`; normal stdout sha256 `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`; `cmp` rc=0.
- Required `callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 33446508
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 100000 (PID 3597, part 1)
Thresholds:       99
162,484,122 (100.0%)  PROGRAM TOTALS
32,600,016 (20.06%)  ???:D$$json_5ffilter$$jExpect [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
28,200,000 (17.36%)  ???:D$$json_5ffilter$$appStr [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
20,421,934 (12.57%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
20,347,859 (12.52%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
14,786,985 ( 9.10%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
12,509,200 ( 7.70%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
10,900,034 ( 6.71%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 8,100,000 ( 4.99%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 7,070,839 ( 4.35%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 5,600,000 ( 3.45%)  ???:D$$json_5ffilter$$jHex4 [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 1,800,011 ( 1.11%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]

```

Complete workload-symbol rows from `callgrind_annotate --threshold=100` (the 99% table above is the required coverage view):

| symbol | Ir | percent |
|---|---:|---:|
| `jExpect` | 32,600,016 | 20.06% |
| `appStr` | 28,200,000 | 17.36% |
| `digGo` | 20,421,934 | 12.57% |
| `jNumGo` | 20,347,859 | 12.52% |
| `appNum` | 14,786,985 | 9.10% |
| `jRec` | 12,509,200 | 7.70% |
| `genGo` | 10,900,034 | 6.71% |
| `jStrGo` | 8,100,000 | 4.99% |
| `revRange` | 7,070,839 | 4.35% |
| `jHex4` | 5,600,000 | 3.45% |
| `jArrayGo` | 1,800,011 | 1.11% |
| `argGo` | 154 | 0.00% |
| `main` | 83 | 0.00% |
| `jb` | 36 | 0.00% |
| `parseSize` | 18 | 0.00% |
| `write (sysdep-cancel)` | 12 | 0.00% |
| `write (write.c)` | 6 | 0.00% |

### Historical size 400000 (old input fa655d0)
Command: `valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 400000`

```sh
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind
callgrind_annotate --threshold=100 /tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind

```

- Exit code: `0`; Callgrind wall: 1.544106237 s; overhead versus normal median: 61.422519x.
- Total `Ir`: 661221156 (`summary: 661221156`). Output file size: 79195 bytes.
- stdout: 12 bytes, sha256 `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`; normal stdout sha256 `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`; `cmp` rc=0.
- Required `callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 134991085
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 400000 (PID 3603, part 1)
Thresholds:       99
661,221,156 (100.0%)  PROGRAM TOTALS
130,400,016 (19.72%)  ???:D$$json_5ffilter$$jExpect [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
112,800,000 (17.06%)  ???:D$$json_5ffilter$$appStr [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 86,354,040 (13.06%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 85,724,752 (12.96%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 59,147,769 ( 8.95%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 50,036,800 ( 7.57%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 43,600,034 ( 6.59%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 32,400,000 ( 4.90%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 31,010,496 ( 4.69%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 22,400,000 ( 3.39%)  ???:D$$json_5ffilter$$jHex4 [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
  7,200,011 ( 1.09%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]

```

Complete workload-symbol rows from `callgrind_annotate --threshold=100` (the 99% table above is the required coverage view):

| symbol | Ir | percent |
|---|---:|---:|
| `jExpect` | 130,400,016 | 19.72% |
| `appStr` | 112,800,000 | 17.06% |
| `digGo` | 86,354,040 | 13.06% |
| `jNumGo` | 85,724,752 | 12.96% |
| `appNum` | 59,147,769 | 8.95% |
| `jRec` | 50,036,800 | 7.57% |
| `genGo` | 43,600,034 | 6.59% |
| `jStrGo` | 32,400,000 | 4.90% |
| `revRange` | 31,010,496 | 4.69% |
| `jHex4` | 22,400,000 | 3.39% |
| `jArrayGo` | 7,200,011 | 1.09% |
| `argGo` | 154 | 0.00% |
| `main` | 83 | 0.00% |
| `jb` | 36 | 0.00% |
| `parseSize` | 18 | 0.00% |
| `write (sysdep-cancel)` | 12 | 0.00% |
| `write (write.c)` | 6 | 0.00% |

### Historical size 1600000 (old input fa655d0)
Command: `valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000`

```sh
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind
callgrind_annotate --threshold=100 /tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind

```

- Exit code: `0`; Callgrind wall: 6.039045579 s; overhead versus normal median: 61.297513x.
- Total `Ir`: 2672369158 (`summary: 2672369158`). Output file size: 79377 bytes.
- stdout: 13 bytes, sha256 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`; normal stdout sha256 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`; `cmp` rc=0.
- Required `callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 542969388
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000 (PID 3609, part 1)
Thresholds:       99
2,672,369,158 (100.0%)  PROGRAM TOTALS
521,600,016 (19.52%)  ???:D$$json_5ffilter$$jExpect [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
451,200,000 (16.88%)  ???:D$$json_5ffilter$$appStr [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
358,482,324 (13.41%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
355,032,285 (13.29%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
236,590,905 ( 8.85%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
200,147,200 ( 7.49%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
174,400,034 ( 6.53%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
129,600,000 ( 4.85%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
126,769,106 ( 4.74%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 89,600,000 ( 3.35%)  ???:D$$json_5ffilter$$jHex4 [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 28,800,011 ( 1.08%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]

```

Complete workload-symbol rows from `callgrind_annotate --threshold=100` (the 99% table above is the required coverage view):

| symbol | Ir | percent |
|---|---:|---:|
| `jExpect` | 521,600,016 | 19.52% |
| `appStr` | 451,200,000 | 16.88% |
| `digGo` | 358,482,324 | 13.41% |
| `jNumGo` | 355,032,285 | 13.29% |
| `appNum` | 236,590,905 | 8.85% |
| `jRec` | 200,147,200 | 7.49% |
| `genGo` | 174,400,034 | 6.53% |
| `jStrGo` | 129,600,000 | 4.85% |
| `revRange` | 126,769,106 | 4.74% |
| `jHex4` | 89,600,000 | 3.35% |
| `jArrayGo` | 28,800,011 | 1.08% |
| `argGo` | 176 | 0.00% |
| `main` | 83 | 0.00% |
| `jb` | 42 | 0.00% |
| `parseSize` | 18 | 0.00% |
| `write (sysdep-cancel)` | 12 | 0.00% |
| `write (write.c)` | 6 | 0.00% |

The Talma symbol rows have `???` source locations because this generated binary has no debug line mapping for those symbols. The C control has debug source lines. Function attribution therefore uses binary symbols; source-line attribution exists only where debug line information maps to generated code.

## Historical peak RSS and allocation interposer (old input fa655d0)
Peak RSS uses a separate `os.fork`/`os.wait4` pass and reports `ru_maxrss` in KiB at size 1600000. It includes loader and runtime and has no phase attribution.

| implementation | peak RSS (KiB) |
|---|---:|
| talma | 107300 |
| c0 | 107560 |
| c2 | 107728 |
| rust | 107984 |

Interposer command: `env LD_PRELOAD=/tmp/talma-json-filter-profile-89taz5ah/malloc_interposer.so /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000`. Exit code `0`; wall 0.098039150 s; stdout `cmp` rc=0; stdout sha256 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.

| malloc count | free count | live count | requested bytes |
|---:|---:|---:|---:|
| 2 | 2 | 0 | 204800128 |

The interposer sees only libc malloc/free. It cannot attribute allocation sites, see overreads, or detect RC imbalance. The zero live count in this pass is not a general leak-cleanliness or memory-safety claim.

## Historical instrument limits (old input fa655d0)
- Callgrind reports dynamic instruction counts (`Ir`) under Valgrind instrumentation, not production hardware instructions or cycles. Function-level attribution uses binary symbols; source-line attribution exists only where debug line information maps to generated code. Inlining and compiler-generated function boundaries can merge or shift attribution. Valgrind slowdown is large and bars wall-time performance claims from Callgrind runs. Callgrind does not model full cache hierarchy or branch prediction by default and cannot see RC imbalance.
- Wall time includes process startup and cannot separate generation, parsing, and output phases. `perf stat :u` excludes kernel time and includes loader startup. RSS has no phase attribution. The interposer is libc-only and cannot see overreads or RC imbalance.
- The denied `perf record` probe leaves no sampling data. Callgrind provides symbol attribution within the limits above. No general memory-safety or leak-cleanliness claim is made.

## Historical derived findings (old input fa655d0)
These findings are arithmetic over the measured tables above; they are not causal phase measurements.

| size | Talma/C-O2 median ratio | Talma/Rust median ratio | Talma/C-O0 median ratio |
|---:|---:|---:|---:|
| 100000 | 1.313942x | 1.732713x | 0.425484x |
| 400000 | 1.354085x | 1.822881x | 0.404950x |
| 1600000 | 1.374476x | 1.917785x | 0.398362x |

For source-symbol grouping, generation contains `genGo`, `appStr`, `appNum`, `digGo`, and `revRange`; parse/filter contains `jExpect`, `jNumGo`, `jStrGo`, `jHex4`, `jRec`, `jArrayGo`, and `jb`. The append and digit helpers also serve the small output path, so these groups are explicit symbol groupings, not wall-clock phase attribution.

| size | generation Ir | generation % | parse/filter Ir | parse/filter % | other Ir | other % |
|---:|---:|---:|---:|---:|---:|---:|
| 100000 | 81379792 | 50.084766% | 80957122 | 49.824636% | 147208 | 0.090598% |
| 400000 | 332912339 | 50.348108% | 328161615 | 49.629630% | 147202 | 0.022262% |
| 1600000 | 1347442369 | 50.421266% | 1324779554 | 49.573224% | 147235 | 0.005510% |

At size 1600000, `jExpect` has the largest named-symbol share (19.52%), followed by `appStr` (16.88%), `digGo` (13.41%), and `jNumGo` (13.29%). These are measured `Ir` shares under Callgrind, not production cycle shares.

## Hypotheses
H1: literal expectation matching in `jExpect`/`jRec` is a parse/filter cost driver. Test: in a separate bounded increment, change only that path and compare matched `json_filter` medians and symbol `Ir` at all three sizes. Falsifier: no matched median reduction, an output-parity failure, or a deterministic Callgrind `Ir` engine regression.
H2: digit and append helpers in `digGo`/`appNum`/`revRange` are a generation cost driver. Test: in a separate bounded increment, change only that path and compare matched medians and symbol `Ir`. Falsifier: the generation group does not decrease reproducibly, output parity fails, or a deterministic Callgrind `Ir` engine regression.
H1 status: closed as tested for K47; the bounded K47 literal-matching attempt
is recorded in the historical H1 section below. In the fresh profile, `jExpect`
has no executed symbol row and `jRec` has 353,892,800 `Ir` (19.26%) at 1600000;
this does not reopen H1 or authorize a new attempt. H2 status: open/unproven for
the residual digit/append path `digGo`/`appNum`/`revRange` after the bounded K49
reverse-range base-offset mechanism refutation recorded in the historical H2
section below, and H2's hypothesis and falsifier remain unchanged. At 1600000
the fresh profile places 721,842,335 `Ir` (39.287908% of total `Ir`, 78.033436%
of generation-group `Ir`) in `digGo` (358,482,324; 19.51%), `appNum`
(236,590,905; 12.88%), and `revRange` (126,769,106; 6.90%); `appStr` has no
executed symbol row. That digit/append subset is the next bounded H2 scoping
input. The boolean-fold experiment stays refuted. The fresh measurements do not
assign wall time to those phases, do not establish a fix, and do not change
T-W3 (`not met`). The historical AST-level static-bytes scratch, refinement, and
current-tier V3 records remain historical and do not settle either hypothesis
or authorize implementation.

## Historical H1 bounded attempt result

### Scratch evidence and conditions

The bounded attempt used the retained scratch evidence at
`/tmp/tw3-h1-evidence.Zq7Kj2`: `COMMANDS.md`, `results.tsv`, raw
`parent.md` / `v16.md` / `vstate.md` / `v4.md` / `vfallback.md` / `vi32.md`,
logs, `parity.log`, Callgrind files/annotations/`callgrind.log`,
`interleaved-parent-v16.md`, and `interleaved-conditions.log`. This is an
ephemeral scratch path. The record uses the numbers, commands, conditions, and
instrument limits recorded here; the scratch path does not need to remain live.

Each variant used a scratch copy of `current/` with K47-only source changes and
the parent-seed compiler per `COMMANDS.md`.

| variant | K47-only change |
|---|---|
| `v16` | 16-lane K47 unroll; block counts and back-edge stride are 16. |
| `vstate` | Carried derived pointers `i+k`, `lit+k`, and `p+(i+k)` through the loop and updated them on the back edge. |
| `v4` | 4-lane K47 unroll; block counts and back-edge stride are 4. |
| `vfallback` | Generic-emission fallback with the K47 recognizer result replaced by `0`. |
| `vi32` | K47 literal/input loads used `uload8.i32`; literal zero used `iconst.i32`. |

With `EVIDENCE=/tmp/tw3-h1-evidence.Zq7Kj2`, `VARIANT` set to each tested name,
and `ASM` set to the release assembler, the command pattern was:

```sh
"$EVIDENCE/parent-compiler" -I "$EVIDENCE/VARIANT/lib" -I stdlib/lib -I collections/lib -I arcs/prereqs/lib current/src/compiler.talma > "$EVIDENCE/VARIANT-compiler.clif"
"$ASM" "$EVIDENCE/VARIANT-compiler.clif" "$EVIDENCE/VARIANT-compiler.o"
cc -o "$EVIDENCE/VARIANT-compiler" "$EVIDENCE/VARIANT-compiler.o"
bash benchmarks/workloads/run.sh --seed "$EVIDENCE/VARIANT-compiler.clif" --workload json_filter --out "$EVIDENCE/VARIANT.md"
```

Runner conditions were hakim-linux, AMD Ryzen 9 9950X3D 16-Core Processor,
32 cores, Linux 7.3.8-378.current, Solus 4.9 Serenity, gcc 15.2.1, rustc 1.99.1,
and Python 3.14.11. Each runner used one warm-up and N=9 timed trials, a quiet
check at start, and `time.perf_counter` around the process lifecycle with a
blocking wait. Run `RLIMIT_AS` was 32 GB (`32000000000` bytes); compile
`RLIMIT_AS` was 4 GB (`4000000000` bytes); process caps were 60 s CPU and wall.

Before timing, raw stdout was captured and compared with `cmp`. Talma versus
C-O0, C-O2, and Rust returned `cmp=0` at 100000, 400000, and 1600000; parent
versus each variant also returned `cmp=0` at all three sizes. `parity.log`
ends with `PARITY_ALL parent-and-variants cmp=0`.

`interleaved-conditions.log` is the raw source for the interleaved diagnostic
control's post-run load, CPU scaling, and frequency conditions. The recorded
numbers and conditions are used in this document.

### Runner wall medians

Times are seconds. Median and population variance use the nine timed trials
after one warm-up. Values and parity are from `results.tsv`, derived from the
raw runner records. These are runner measurements with C/Rust peers, not final
tier acceptance records. For variant rows, parity includes parent-vs-variant
stdout; for parent rows, parity is Talma versus the C/Rust peers.

| size | variant | median (s) | population variance (s^2) | parity |
|---:|---|---:|---:|---|
| 100000 | parent | 0.006362 | 9.129e-08 | `cmp=0` |
| 100000 | `v16` | 0.006456 | 2.658e-08 | `cmp=0` |
| 100000 | `vstate` | 0.006819 | 3.664e-08 | `cmp=0` |
| 100000 | `v4` | 0.006831 | 2.444e-08 | `cmp=0` |
| 100000 | `vfallback` | 0.007775 | 1.632e-07 | `cmp=0` |
| 100000 | `vi32` | 0.006702 | 2.252e-08 | `cmp=0` |
| 400000 | parent | 0.024751 | 6.411e-08 | `cmp=0` |
| 400000 | `v16` | 0.024764 | 6.958e-08 | `cmp=0` |
| 400000 | `vstate` | 0.024585 | 5.060e-08 | `cmp=0` |
| 400000 | `v4` | 0.026348 | 2.536e-07 | `cmp=0` |
| 400000 | `vfallback` | 0.029929 | 8.028e-07 | `cmp=0` |
| 400000 | `vi32` | 0.024492 | 2.383e-07 | `cmp=0` |
| 1600000 | parent | 0.097703 | 2.942e-07 | `cmp=0` |
| 1600000 | `v16` | 0.096978 | 1.217e-06 | `cmp=0` |
| 1600000 | `vstate` | 0.098392 | 5.197e-07 | `cmp=0` |
| 1600000 | `v4` | 0.102791 | 1.121e-06 | `cmp=0` |
| 1600000 | `vfallback` | 0.116083 | 9.733e-07 | `cmp=0` |
| 1600000 | `vi32` | 0.097756 | 1.087e-06 | `cmp=0` |

### Callgrind parent and v16

Parent and `v16` each ran once under Valgrind at 100000, 400000, and 1600000
with a 120 s wall cap and `RLIMIT_AS=32000000000` bytes, matching the profile
record's Callgrind cap. The table copies `PROGRAM TOTALS`, `jExpect`, and `jRec`
from the retained annotations and `callgrind.log`.

| size | implementation | total `Ir` | `jExpect` `Ir` | `jRec` `Ir` | parity |
|---:|---|---:|---:|---:|---|
| 100000 | parent | 162,483,763 | 32,600,016 | 12,509,200 | `cmp=0` |
| 100000 | `v16` | 161,683,759 | 31,800,016 | 12,509,200 | `cmp=0` |
| 400000 | parent | 661,220,797 | 130,400,016 | 50,036,800 | `cmp=0` |
| 400000 | `v16` | 658,020,793 | 127,200,016 | 50,036,800 | `cmp=0` |
| 1600000 | parent | 2,672,368,799 | 521,600,016 | 200,147,200 | `cmp=0` |
| 1600000 | `v16` | 2,659,568,809 | 508,800,016 | 200,147,200 | `cmp=0` |

Relative to parent, `v16` decreases `jExpect` by 800,000 / 3,200,000 /
12,800,000 `Ir` at 100000 / 400000 / 1600000; `jRec` is unchanged at each size.
Callgrind stdout parity is `cmp=0` at each size. Dynamic `Ir` under Valgrind
instrumentation includes process startup and is not production hardware cycles;
Callgrind wall time is instrumentation overhead, not a production performance
trial.

### Falsifier result

Falsifier result: `v16` lowers `jExpect` `Ir` at every size but shows no
consistent three-size wall-median improvement: 1.48% higher at 100000, 0.05%
higher at 400000, and 0.74% lower at 1600000 within trial spread. The
interleaved diagnostic control did not use the runner's quiet-check acceptance
path and was mixed across sizes. Its post-run raw `interleaved-conditions.log`
recorded load average 1.55/1.57/1.56, CPU scaling 43%, and
`cpu0 scaling_cur_freq: 4324770` (4.324770 GHz). H1 is **closed as refuted as
tested for the bounded K47 literal-matching attempt**; this is not a claim that
every possible H1 mechanism is impossible. AST-level static-literal
specialization is a separate optimization-layer item and is not authorized by
this record.

## Historical H2 bounded attempt result

### Scratch evidence and conditions

The bounded H2 attempt used retained scratch evidence at
`/tmp/tw3-h2.FDw5Bq`, indexed by `EVIDENCE-INDEX.md`: `h2-candidate.patch`,
`clif_A_candidate2.clif`, `clif_B_candidate2.clif`, `clif_C_candidate2.clif`,
`tw3-h2-compiler.md`, `tw3-h2-workloads-parent.md`,
`tw3-h2-workloads-child.md`, Callgrind files/annotations/JSON, and candidate gate
logs. This is ephemeral scratch. The record below uses the retained numbers,
conditions, commands, and instrument limits; no new measurement is added by this
record.

The chosen mechanism was K49 reverse-range base-offset emission using signed
constant memory offsets `aI+k`/`aJ-k` while preserving the index recurrence,
comparisons, load/store order, and fallback dispatch. The digit path was
untouched because parent CLIF already uses `qV=p+i` with constant store offsets.
At size 1600000, `revRange` is 4.74% of total `Ir`, `appStr` is 16.88%, and
`digGo` is 13.41%. The retained parent and child assembly records have identical
instruction counts. `appStr` and `digGo` were not tested.
Scope was `current/lib/cmp/emit.talma` K49 reverse-range only plus the candidate
seed; `h2-candidate.patch` is the exact source diff.

The compiler and workload records use hakim-linux, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Linux 7.3.8-378.current, Solus 4.9 Serenity,
gcc 15.2.1, rustc 1.99.1, and Python 3.14.11. Both require a quiet-host check
(no process above 5% CPU), one warm-up, and N=9 timed trials. The compiler record
uses 4 GB compiler `RLIMIT_AS` (`4000000000` bytes; `ulimit -v 4000000`) and
60 s per-process CPU and wall caps. The workload records use 32 GB `RLIMIT_AS`
(`32000000000` bytes) for benchmark runs and 4 GB `RLIMIT_AS`
(`4000000000` bytes) for compilation, with 60 s per-process CPU and wall caps.
Wall timing uses
`python3 time.perf_counter` around a blocking `Popen` wait with a 60 s watchdog
kill and no timeout polling. The compiler record's host load average is
`1.60 1.62 1.54 2/4707 625`, CPU frequency is `5368.621 MHz`, and its
empty-process floor is `0.000870 s` (best of 9). The workload records' corresponding
floors are `0.000550 s` (parent) and `0.000542 s` (child), best of 9.

Peak RSS used a separate `os.fork`/`os.wait4` pass with `ru_maxrss`; the compiler
allocation pass used an `LD_PRELOAD` malloc/free interposer. Workload peers used
C `-O0`/`-O2` and Rust `-O`, with raw stdout compared using `cmp` before timing.

### Candidate fixed point and parity

The candidate fixed point was
`clif_A_candidate2.clif == clif_B_candidate2.clif == clif_C_candidate2.clif`,
byte-identical to the candidate seed at 1,539,281 bytes, sha256
`1c401b721921498e5ffe9d5ea841bf294ed7fa81b79c45862b88e7c0c4b67ee1`. The candidate
source change is in `current/lib/cmp/emit.talma`. The candidate `json_filter` CLIF
changed from parent 38,712 bytes, sha256
`5e6aa03b805c7884882969ca710857b8b62ba6421bfe7c06a51236189570f7d5`, to candidate
38,446 bytes, sha256
`946d82d052469bbe18a057c90c6d4b9e6767dd2eaebbf2132ada74104e87efb2`.

The retained `bash benchmarks/workloads/run.sh --check` passed with
Talma/C-O0/C-O2/Rust output byte-equal for all five workloads at all three sizes.
Callgrind
stdout matched normal stdout for `json_filter` at 100000, 400000, and 1600000;
`callgrind-run.log` records `stdout_equal: true` for parent and child at each size.

### Immediate-parent compiler record

| metric | parent | child |
|---|---:|---:|
| self-compile median wall time (s) | 0.212439 | 0.212465 |
| self-compile peak RSS (KiB) | 128236 | 128288 |
| malloc/free/live/requested bytes | 2828225/35879/2792346/100658600 | 2834276/35912/2798364/100848816 |

Delta (child-parent) is +0.000026 s (+0.01%), so the strict child-below-parent
precondition fails.

The six scaling-summary rows from `tw3-h2-compiler.md` are:

| fixture | parent median (s) | child median (s) | delta (s) | relative |
|---|---:|---:|---:|---:|
| single M=250 | 0.005214 | 0.005336 | +0.000122 | +2.34% |
| single M=500 | 0.012636 | 0.012320 | -0.000315 | -2.50% |
| single M=1000 | 0.034508 | 0.033807 | -0.000701 | -2.03% |
| modules K=10 per=25 | 0.005135 | 0.005116 | -0.000019 | -0.37% |
| modules K=20 per=25 | 0.010577 | 0.010399 | -0.000178 | -1.68% |
| modules K=40 per=25 | 0.025961 | 0.025876 | -0.000085 | -0.33% |

### Callgrind generation counts

Parent and child `Ir` are identical at all three required sizes. The
threshold-100 annotations give the following rows; one set applies to both
implementations. The generation group is `genGo`, `appStr`, `appNum`, `digGo`,
and `revRange`, matching the existing profile grouping.

| row | 100000 `Ir` | 400000 `Ir` | 1600000 `Ir` |
|---|---:|---:|---:|
| PROGRAM TOTALS | 162,483,777 | 661,220,811 | 2,672,368,813 |
| generation group | 81,379,792 | 332,912,339 | 1,347,442,369 |
| `genGo` | 10,900,034 | 43,600,034 | 174,400,034 |
| `appStr` | 28,200,000 | 112,800,000 | 451,200,000 |
| `appNum` | 14,786,985 | 59,147,769 | 236,590,905 |
| `digGo` | 20,421,934 | 86,354,040 | 358,482,324 |
| `revRange` | 7,070,839 | 31,010,496 | 126,769,106 |

These are dynamic `Ir` counts under Valgrind Callgrind, including process
startup, not production hardware cycles. Callgrind used 32 GB `RLIMIT_AS`
(`32000000000` bytes), a 120 s wall cap, no CPU cap, and annotation threshold
100; threshold 99 annotations were retained. Callgrind wall time is
instrumentation overhead and cannot support production wall-time claims.
Function attribution uses binary symbols, and inlining or compiler-generated
function boundaries can merge or shift attribution. Callgrind does not model
full cache hierarchy or branch prediction by default.

### Explanation and wall-time limitation

The candidate did change emitted `json_filter` CLIF (size and hash above), and
the `revRange` address form changed from explicit `iadd` address values to
constant-offset loads/stores. The retained `parent-revRange.asm` and
`child2-revRange.asm` show that Cranelift had already folded the parent address
computations into x86 addressing/`lea`/`sub` instructions. The retained assembly
and Callgrind records show that, for the tested `revRange` mechanism, the
machine-code instruction count and dynamic `Ir` did not decrease.

The parent and child workload runs were separate invocations with substantial
peer-median drift. For `json_filter` at size 1600000, the recorded peer medians
were:

| peer | parent invocation (s) | child invocation (s) |
|---|---:|---:|
| C-O2 | 0.088444 | 0.071567 |
| Rust | 0.067757 | 0.051832 |

These medians support no performance claim. The lower child-invocation peer
medians are not an H2 win. For the tested K49 mechanism, the unchanged `Ir` and
failed strict self-compile decide the mechanism-level refutation. They do not
settle H2 as a whole.

### Falsifier result

Falsifier result: The chosen K49 reverse-range base-offset mechanism is refuted
as tested: generation `Ir` did not decrease at any required size
(100000, 400000, and 1600000), output parity held, and strict child-below-parent
self-compile failed. This refutes only that mechanism; H2 remains open/unproven.
The digit path was untouched, `revRange` is 4.74% of total `Ir` at 1600000,
parent and child assembly have identical instruction counts, and `appStr`
(16.88%) and `digGo` (13.41%) were not tested. The refutation does not establish
that every possible H2 mechanism is impossible.

## Historical AST-level static-bytes call-site specialization scratch experiment

The ephemeral scratch path `/tmp/talma-tw3-static-1600` contains the report,
candidate patch, and retained artifacts. This record stands on the recorded
numbers, commands, conditions, and limits; the scratch path need not remain live.
No tracked implementation was changed by this experiment.

### Mechanism and preconditions

The scratch recognizer specializes AST/emission-level direct call sites when the
literal argument has top-level static `(bytes ...)` provenance through direct
`TAddrOf`. It requires a non-external bytes entry, first-NUL effective length, and
literal `k=0` for `jExpect`. An exact-one-occurrence guard for that literal address
across the elaborated compilation unit rejects repeated addresses and unknown `Term`
shapes. The provenance guard is syntactic and closed-world within the elaborated
compilation unit; absolute-address writes or aliases created outside the unit are
not modeled.

Accepted `appStr` sites emit direct payload stores and return `at+L`; accepted
`jExpect` sites load input bytes in order, compare against the known payload, and
return `i+L` or `-1`. Argument evaluation/fallback uses `emitCallValueGeneric`;
generic `appStr`/`jExpect` definitions remain. Rejected/unknown/indirect/repeated/
writable/external/no-NUL cases fall back.

### Counts and fallback evidence

- `json_filter`: 7/7 `appStr` and 7/7 `jExpect` sites specialized. The other four
  workloads have zero specialized sites and byte-identical CLIF.
- `tw3_fixture`: 6 direct-literal `appStr` fallbacks plus 1 indirect-source fallback;
  2 of 3 direct-literal `jExpect` sites fall back.
- Writable, backward-alias, and `externData` probes stay generic. Unique,
  `__strlit0`, temporary-String, and empty probes specialize with parity.
- Both trap probes return `139` from base and candidate.

### Fixed point and parity

The scratch fixed point is `A == B == C`; each CLIF is `1567413` bytes with sha256
`f15350ade6168fe16964ffe11834ccb94ee391d879851e2182287f02f4d441c0`. Base
self-compile equals official seed `e5a6c6c4...`; base and candidate self-compiles
equal `A`. `json_filter` native output is byte-identical at `100000`, `400000`, and
`1600000`. Largest-size native parity passes for `literal_search` (`256000000`
bytes), `dir_walk` (`16384` generated files), `expr_interp` (`8000000` groups),
`sort_map` (`3200000` elements), and `json_filter` (`1600000` records). Data
directives are byte-identical.

Memcheck with `--leak-check=full --error-exitcode=99` reports
`ERROR SUMMARY: 0 errors` and `in use at exit: 0 bytes in 0 blocks` for base and
candidate on `json_filter 100000`, `tw3_unique`, `tw3_writable`, and `tw3_unique_rc`. These runs
cover the executed fixtures only; they do not prove memory safety for unexecuted
inputs.

### Measurements

Callgrind `Ir` for `json_filter`:

| records | base Ir | candidate Ir | change |
|---:|---:|---:|---:|
| 100000 | 162,483,778 | 113,092,837 | -30.397% |
| 400000 | 661,220,812 | 463,657,171 | -29.879% |
| 1600000 | 2,672,368,814 | 1,882,114,359 | -29.571% |

The candidate has no executed `appStr`/`jExpect` symbol rows at the specialized
sites; `genGo`/`jRec` absorb attribution. `json_filter` object `.text` is
`6091 -> 6963` (`+872`); the other four workloads' `.text` is unchanged. Compiler
self-compile `Ir` is `3,513,883,058 -> 3,516,115,219` (`+0.0635%`), and compiler
`.text` is `323,271 -> 329,999` (`+6,728`).

Scratch patch `tw3-candidate.patch` has sha256
`938f2058921b1d1c71817d283c0abd8ee117ee93a0bb32d0d79d6cb39f271cf5` and 254
added lines when the `+++` header is counted (253 source additions). Only the
scratch copy `/tmp/talma-tw3-static-1600/current/lib/cmp/emit.talma` was changed.

### Instrument limits and limitations

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, or production instruction count.
No wall or RSS claim is made; wall was not measured on the loaded host.

High-byte byte-list probe limitation: the existing CLIF writer emitted non-UTF-8
data, so the high-byte probe could not be assembled; no high-byte runtime claim is
made. No `perf` or CI claim is made.

### Falsifier and status

Falsifier result: the `json_filter` `Ir` reduction falsifier did not fire for the
tested sites. The code-size-reduction claim fires (`json_filter` `.text` +872),
while self-compile `Ir` and `.text` regress. The result is approved as a scratch
experiment and is not promoted. Refinement is required before any T-W3 tier:
reduce/remove self-compile overhead, resolve or bound the high-byte limitation,
and strengthen provenance/trap/RC arms. T-W3 remains `not met`; no goal-target
label change, no performance/wall claim, and no implementation is authorized.

## Historical static-bytes refinement scratch experiment

The approved refinement scratch report is retained at
`/home/hakim/Projects/talma-public-artifacts-2026-12-29/talma-tw3-static-refine-1625/REPORT.md`,
with the predeclared hypothesis and baseline annotation in `NOTE.md`. The report
records scratch work in `/tmp/talma-tw3-static-refine-1625` against charter base
`c1a13df156b4f5a850e46ce2b8a2b28e6db2e304`. No tracked file was changed by that
scratch run. This record copies the retained numbers, conditions, commands, and
limits and claims no new run. It adds no ledger row and no tag request. Compiler
source and `current/frozen.clif` remain byte-identical to the parent, so the
docs-only tier rule applies.

### Hypothesis, variants, and fixed point

The hypothesis was labeled before variant code was written: the prior
candidate's compiler self-compile cost (`Ir` 3,513,883,058 -> 3,516,115,219,
+2,232,161, +0.0635%; compiler `.text` 323,271 -> 329,999, +6,728) comes from
per-call recognition overhead (`staticCallSpec`/`staticNameKind`/`cstrLen` and
whole-unit address-count walks on non-literal sites) and/or specialization of
static literal call sites inside the compiler source inflating compiler code. A
cheaper guard and/or bounded specialization scope could remove or reduce the
self-compile regression while retaining the `json_filter` Callgrind `Ir` gain
(162,483,778 -> 113,092,837 at 100000; 661,220,812 -> 463,657,171 at 400000;
2,672,368,814 -> 1,882,114,359 at 1600000). The falsifier was no trigger on real
`appStr`/`jExpect` sites, no retained `json_filter` `Ir` reduction, a remaining
self-compile `Ir`/`.text` regression, a parity/fixed-point/memcheck/trap/provenance
failure, or an improvement only in cold code.

The prior candidate source is preserved as `variants/v1/emit.prior.talma`. The
three incremental variants were:

- V1: check the argument count and pattern-match the literal as `TAddrOf` before
  call-name and function-body recognition (`variants/v1/v1-incremental.patch`,
  sha256 `b8b683a445f4130e2fbce96963a0e8599f1eeab879066070a12150cb38d30775`;
  full patch sha256 `9dfbe4143c83fe27615cb65764b1a4a17b929a69fc919fc525ab453b2092306e`).
- V2: replace the two repeated `cstrLen` calls in `staticNameKind` with the
  constant lengths 6 and 7 (`variants/v2/v2-incremental.patch`, sha256
  `3924539d7fcd7b2e6dd6ab90b3fa0c92479cb99df6071a6a51ae05d6d8d8f183`;
  full patch sha256 `4878f0bdc5ea67de5a3822c96eb4f8834533d72edaacc00e704ef01b9d252dd1`).
- V3: build on V2 and add an early `tagOf`/`tagTAddrOf` guard before name
  recognition (`variants/v3/v3-incremental.patch`, sha256
  `84591017fd6718682dfcdd5520c5119f14bd28288d5100cfe614bd16d89c7466`;
  full patch sha256 `744f393397ebcc2e00a6934ff7744ef1a983b9817e8766f6ca1cf18b98783394`).

Each prior/V1/V2/V3 bootstrap reached `A=B=C`. The fixed-point CLIF hashes are:

| Implementation | CLIF bytes | sha256 |
|---|---:|---|
| prior | 1,567,413 | `f15350ade6168fe16964ffe11834ccb94ee391d879851e2182287f02f4d441c0` |
| V1 | 1,568,199 | `36f17fdef84cdc4b27bcca18f4cb2f3a342f3865afa30ff705242b0841118382` |
| V2 | 1,567,281 | `a630a95b9d9214ee8155b0bf5c8aea0c1396f3d5c3a6769436f8b0f84dd17788` |
| V3 | 1,567,877 | `ec5b7de98e7ccd6e159549ceaf8c1d01bcc69125fcf3f866163b0afb3c32b369` |

The base self-compilation equals the official seed, 1,535,983 bytes with sha256
`e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`. The
normalized own-source self-compilation outputs also match these `A=B=C` files.

### Measurement conditions and commands

Measurements use Valgrind 3.28.1 Callgrind and guest `Ir`, including process
startup. They are not wall-time, cache, or RSS measurements. Compile commands
used a 4,000,000,000-byte address-space cap and a 60-second cap. The normalized
Callgrind commands used a 32,000,000,000-byte address-space cap and a
120-second cap. The host was not established to be quiet, so no wall-time claim
is made.

For the normalized workload and self-compile comparisons, each executable was
copied to one common pathname before its run. This controls pathname-dependent
startup differences. Repeated base and V2 runs at the same pathname produced
identical totals. Raw logs and annotations are under `normalized-json/results`,
`normalized-self-own/results`, and `normalized-self/results`.

Two self-compile views are reported because they answer different questions:

1. Own-source self-compile: each compiler reads its own source/include root.
   This checks the actual fixed point and includes the source growth of the
   recognizer.
2. Controlled-input self-compile: every compiler reads the same V3
   source/include root and emits the same V3 CLIF. This isolates compiler
   execution overhead on one input.

The pre-variant fresh profile used the then-current scratch include root and
measured base 3,513,946,181 `Ir` and prior 3,516,178,356 `Ir`, a delta of
+2,232,175. Both emitted the same 1,567,413-byte CLIF with sha256
`f15350ade6168fe16964ffe11834ccb94ee391d879851e2182287f02f4d441c0`; compiler
`.text` was 323,271 versus 329,999 bytes. The later normalized tables use
explicitly labeled own-source or controlled inputs and common pathnames, so
their totals are not interchangeable with that raw profile or with the raw
`json_filter` `Ir` totals in the preceding static-bytes section.

Set `S=/tmp/talma-tw3-static-refine-1625` and run from
`/home/hakim/Projects/talma-public`. The fixed-point check was:

```sh
cmp "$S/bootstrap/prior/base/self.clif" "$S/bootstrap/prior/official-seed.clif"
for v in prior v1 v2 v3; do
  if [ "$v" = prior ]; then d="$S/bootstrap/prior"; else d="$S/variants/$v"; fi
  cmp "$d/A/compiler.clif" "$d/B/compiler.clif"
  cmp "$d/B/compiler.clif" "$d/C/compiler.clif"
done
```

The normalized `json_filter` runs used the same pathname for each
implementation. The executable paths were
`artifacts/workloads/json_filter/base`, `artifacts/workloads/json_filter/C`, and
`variants/v1/workloads/json_filter/C`, `variants/v2/workloads/json_filter/C`,
`variants/v3/workloads/json_filter/C` under `$S`, for labels `base`, `prior`,
`v1`, `v2`, and `v3`. The command form was:

```sh
cp <implementation-executable> "$S/normalized-json/run/json_filter"
(ulimit -v 31250000; timeout 120 valgrind --tool=callgrind \
  --callgrind-out-file="$S/normalized-json/results/<label>-<n>.callgrind" --quiet \
  "$S/normalized-json/run/json_filter" <n> \
  > "$S/normalized-json/results/<label>-<n>.out")
callgrind_annotate --threshold=100 \
  "$S/normalized-json/results/<label>-<n>.callgrind" \
  > "$S/normalized-json/results/<label>-<n>.annotate"
```

Here `<n>` was 100000, 400000, or 1600000, and
`<implementation-executable>` was the full path for the corresponding label.

The own-source self-compile runs used these compiler/include-root pairs: base
`bootstrap/prior/base/compiler` with the repository's `current/lib`; prior
`bootstrap/prior/A/compiler` with `$S/bootstrap/prior/lib`; and each variant's
`$S/variants/<v>/C/compiler` with `$S/variants/<v>/lib`. The command form was:

```sh
cp <compiler> "$S/normalized-self-own/run/compiler"
(ulimit -v 31250000; timeout 120 valgrind --tool=callgrind \
  --callgrind-out-file="$S/normalized-self-own/results/<label>.callgrind" --quiet \
  "$S/normalized-self-own/run/compiler" -I <own-lib> \
  -I stdlib/lib -I collections/lib -I arcs/prereqs/lib \
  "$S/current/src/compiler.talma" > "$S/normalized-self-own/results/<label>.clif")
```

The controlled-input form substituted `-I "$S/variants/v3/lib"` and wrote
under `normalized-self/results`. Workload builds used the compiler followed by
`assembler/target/release/talma_assembler <clif> <object>` and
`cc -o <executable> <object>`. Native peer builds used `gcc -O0`, `gcc -O2`,
and `rustc -O`; each peer received the input argument listed in the workload
table.

The baseline annotation runs recorded in `NOTE.md` used the same Callgrind
form on `$S/artifacts/base/compiler` and `$S/artifacts/C/compiler` with
`-I "$S/current/lib"` and the other three include roots, writing
`base.callgrind`/`base.clif` and `C.callgrind`/`C.clif` under
`$S/artifacts/callgrind/self/refine/`.

A representative memcheck command was:

```sh
(ulimit -v 31250000; timeout 180 valgrind --tool=memcheck \
  --leak-check=full --show-leak-kinds=definite \
  --errors-for-leak-kinds=definite --error-exitcode=99 \
  --log-file="$S/memcheck/json/base-100000.log" \
  "$S/artifacts/workloads/json_filter/base" 100000 \
  > "$S/memcheck/json/base-100000.out")
```

The other memcheck runs substituted the implementation executable and output
paths under `memcheck/`. The fixture matrix is retained in
`fixtures/run_matrix.sh` and `fixtures/matrix.log`; additional shape probes and
their outputs are under `fixtures/tw3_shape_*`. Full Callgrind, annotation,
memcheck, peer, and native-output logs are under the corresponding scratch
subdirectories.

### Self-compile measurements

| Implementation | Own-source `Ir` | Delta from base | Controlled-input `Ir` | Delta from base | Compiler `.text` | `.text` delta |
|---|---:|---:|---:|---:|---:|---:|
| base | 3,433,746,472 | 0 | 3,514,801,637 | 0 | 323,271 | 0 |
| prior | 3,516,189,425 | +82,442,953 | 3,517,033,193 | +2,231,556 | 329,999 | +6,728 |
| V1 | 3,516,273,709 | +82,527,237 | 3,515,696,100 | +894,463 | 330,207 | +6,936 |
| V2 | 3,515,174,435 | +81,427,963 | 3,516,226,048 | +1,424,411 | 329,943 | +6,672 |
| V3 | 3,515,620,908 | +81,874,436 | 3,515,620,908 | +819,271 | 330,095 | +6,824 |

The controlled-input runs emitted the same V3 CLIF hash
`ec5b7de98e7ccd6e159549ceaf8c1d01bcc69125fcf3f866163b0afb3c32b369` for base,
prior, V1, V2, and V3. Thus the controlled totals compare compiler execution on
one input rather than different emitted source.

The fresh baseline annotation recorded these selected rows:

| symbol | base `Ir` | prior candidate `Ir` | delta |
|---|---:|---:|---:|
| `cstrLenGo` | 314,940,932 | 315,555,713 | +614,781 |
| `cstrLen` | 43,141,266 | 43,244,964 | +103,698 |
| `sliceEq` | 149,537,494 | 149,573,642 | +36,148 |
| `staticNameKind` | 0 | 296,280 | +296,280 |
| `staticSuffix` | 0 | 240,584 | +240,584 |
| `staticCallKind` | 0 | 207,396 | +207,396 |
| `staticCallSpec` | 0 | 170,361 | +170,361 |
| `emitCallValue` | 753,748 | 294,112 | -459,636 |
| `emitCallValue'2` | 234,634 | 91,052 | -143,582 |
| `emitCallValueGeneric` | 0 | 753,748 | +753,748 |
| `emitCallValueGeneric'2` | 0 | 234,634 | +234,634 |
| `TCallNp`, `TCallNl`, `TCallArgs`, `TCallN` (each) | 2,424,156 / 2,424,156 / 2,648,004 / 2,657,208 | 2,468,598 / 2,468,598 / 2,692,446 / 2,701,650 | +44,442 each |

The initial annotation profile showed `staticNameKind`, `staticSuffix`,
`staticCallKind`, and `staticCallSpec` execution in the prior candidate, with
no `staticAddrCount`, `staticAddrData`, `staticNulLen`, or specialized-emitter
entries. The self-compile CLIF had zero `; tw3-static-app` and zero
`; tw3-static-expect` emission lines. The normalized annotations show the same
absence of specialized/address entries for the variants. The report states
that this supports recognizer execution and helper-code growth; the partition
of the total cost among individual helpers remains a hypothesis. The 21 new
`static` helper symbols total 6,339 bytes by `nm -S`; `emitCallValueGeneric` is
854 bytes and the old `emitCallValue` is 854 bytes in base versus 385 bytes in
the candidate.

On the controlled V3 input, V2's annotation contains `staticNameKind` 207,340
`Ir`, `staticSuffix` 240,516, `staticCallKind` 207,340, and `staticCallSpec`
170,315. V1 reduces the name/suffix/call-kind rows to 18,160, 15,016, and
12,712 respectively, but its total controlled-input `Ir` remains 894,463 above
base. V3 reduces those rows to 15,016, 15,016, and 12,712, with
`staticCallSpec` 212,635; its total remains 819,271 above base. These rows do
not close the total-`Ir` or `.text` gap.

### `json_filter` Callgrind results

The following are same-path normalized Callgrind totals. Prior, V1, V2, and V3
have identical totals at each size.

| Records | Base `Ir` | Candidate `Ir` | Delta | Delta % |
|---:|---:|---:|---:|---:|
| 100,000 | 162,483,764 | 113,092,823 | -49,390,941 | -30.397% |
| 400,000 | 661,220,798 | 463,657,157 | -197,563,641 | -29.879% |
| 1,600,000 | 2,672,368,800 | 1,882,114,359 | -790,254,441 | -29.571% |

The candidate CLIF has seven `; tw3-static-app` and seven
`; tw3-static-expect` lines; base has zero of each. At 100,000 records, base
annotation rows include `jExpect` 32,600,016 `Ir` and `appStr` 28,200,000,
while the V2 annotation has no executed rows for those two symbols. The
candidate object `.text` is 6,963 bytes versus 6,091 for base, an increase of
872 bytes. Candidate CLIF sha256 is
`5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242`; the
V1/V2/V3 workload objects and executables are byte-identical to the prior
candidate's workload artifacts.

### Other workloads and output parity

The other four workload CLIF files are byte-identical between base, prior, V1,
V2, and V3. Their object `.text` sizes are unchanged:

| Workload | Largest input | Base/candidate `.text` |
|---|---|---:|
| `literal_search` | 256,000,000 bytes | 3,291 |
| `dir_walk` | 16,384 generated files | 10,296 |
| `expr_interp` | 8,000,000 groups | 3,915 |
| `sort_map` | 3,200,000 elements | 3,227 |

Native stdout matched base for prior and each variant at those largest inputs.
Native stdout also matched the C `-O0`, C `-O2`, and Rust `-O` peers for those
inputs and for `json_filter` at 100,000, 400,000, and 1,600,000 records.
Callgrind stdout matched native stdout for the normalized `json_filter` runs.

### Fixed point, traps, RC, and memcheck

The fixed-point comparisons passed for prior and every variant. The base seed
comparison passed. Native and Callgrind output parity passed for the measured
`json_filter` inputs.

Memcheck with `--leak-check=full`, `--show-leak-kinds=definite`,
`--errors-for-leak-kinds=definite`, and `--error-exitcode=99` reported
`ERROR SUMMARY: 0 errors` and `in use at exit: 0 bytes in 0 blocks` for base and
each variant on
`json_filter 100000`, `tw3_strlit`, `tw3_unique`, `tw3_unique_rc`, `tw3_empty`,
`tw3_fixture`, `tw3_writable`, `tw3_alias_back`, `tw3_shape_call`,
`tw3_shape_tuple`, `tw3_shape_branch`, `tw3_shape_repeat`, `tw3_shape_temp`,
and `tw3_shape_lambda_dead`. The `tw3_unique_rc` run covers the
temporary-String/RC arm.

The executing `tw3_shape_lambda` probe has a 24-byte closure leak in base and
in prior/V1/V2/V3; the leak is present in the base control and does not differ
between implementations. The dead-branch lambda probe is memcheck-clean and
covers the lambda/indirect-call Term shape without that fixture leak.

`tw3_trap_app` and `tw3_trap_expect` return 139 for base, prior, V1, V2, and V3.
The specialized trap sites therefore preserve the observed trap behavior in
these probes.

### Provenance and fallback probes

The marker counts and CLIF comparisons are:

| Probe | Specialized markers | Result |
|---|---|---|
| `json_filter` | app 7, expect 7 | output and memcheck parity; `.text` grows |
| `tw3_unique`, `tw3_strlit`, `tw3_empty` | app 1, expect 1 | output and memcheck parity |
| `tw3_fixture` | app 0, expect 1 | repeated-address, mutation, alias, indirect-source, and side-effect fallbacks retain output parity |
| `tw3_writable`, `tw3_alias_back`, `tw3_external` | 0 | CLIF is byte-identical to base; external link has the expected unresolved `extLit` |
| `tw3_shape_call`, `tw3_shape_tuple`, `tw3_shape_branch`, `tw3_shape_lambda`, `tw3_shape_lambda_dead`, `tw3_shape_repeat`, `tw3_shape_temp` | app 0 | CLIF is byte-identical to base; native output parity |
| `tw3_trap_app`, `tw3_trap_expect` | app 1/expect 0 and app 0/expect 1 respectively | return code 139 in base and candidates |

The shape probes cover address escape through a direct call, tuple/`getField`,
executing and dead-branch lambda/indirect-call forms, both outcomes of a
branch, repeated address occurrences, and temporary `String` arguments. The
ASCII no-NUL and `externData` probes also remain generic. The compiler's
wildcard for malformed or future Term nodes was not directly injectable through
these Talma source fixtures; that specific wildcard path remains untested.

The high-byte byte-list boundary probe could not be assembled by base or any
candidate: the assembler reports `stream did not contain valid UTF-8`. The
emitted boundary CLIF contains raw `0x80 0xff` bytes. No high-byte runtime
claim is made. Empty and embedded-NUL ASCII byte-list probes passed.

### Instrument limits and limitations

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, or production instruction
count. Function-level attribution uses binary symbols, and inlining or
compiler-generated function boundaries can merge or shift attribution. The
host was not established to be quiet, so no wall-time claim is made and no
RSS claim is made. The malformed/future Term wildcard and high-byte runtime
behavior remain untested for the reasons above. No `perf` or CI claim is made.

### Falsifier and current-gate interpretation

The main claim was that a cheaper guard or constant name lengths could retain
the workload gain while removing the self-compile and compiler-size
regressions. The falsifiers fired: the workload gain remained, but own-source
and controlled-input self-compile `Ir` remained above base, and compiler
`.text` grew for prior and every variant. No output, fixed-point, trap, or
candidate-specific memcheck divergence was observed in the reported
base/candidate comparisons. The executing lambda fixture's base leak is
recorded rather than hidden; it is not evidence of a candidate regression.
The variant budget ended after the permitted three variants, and no further
compiler variant was tried. The first acceptance divergence is self-compile
`Ir`, with V2 compiler `.text` also 6,672 bytes above base.

Under the current gate, the deterministic Callgrind `Ir` engine gate applies
to controlled-input self-compile and the six fixed scaling fixtures with a
+0.10% per-row allowance (`delta * 1000 <= parent`), while wall medians,
own-source self-compile, compiler `.text` growth, source/CLIF bytes, and peak
RSS are recorded cost. This record therefore records the own-source and `.text`
growth as cost and the controlled-input Callgrind results as engine data. No
implementation is authorized; T-W3 remains `not met`. V2 has the lowest
own-source self-compile `Ir` and the smallest compiler `.text` among the three
variants, and V3 has the lowest controlled-input delta among them. V2 and V3
are candidates for a later bounded T-W3 tier.

## Falsifier
Current profile falsifier: any output-parity mismatch, unreadable or incomplete
Callgrind annotation, missing `PROGRAM TOTALS`, nonzero Callgrind or annotation
exit, timeout, seed or tag identity mismatch, or a recorded share not derived
from the fresh annotation falsifies the current profile claim. For the
next-decision recommendation, a later T-W3 attempt targeting a named hotspot
fails its claim if a bounded change does not reduce matched `json_filter`
medians, fails output parity, or fails the deterministic Callgrind `Ir` engine
check in its own bounded increment.
Historical falsifier (old input): a parity mismatch, non-quiet host, missing
required instrument output, unreadable Callgrind annotation, unreproducible
repeated counts, or an inconsistent measurement falsifies the affected
historical profile claim.

## Concrete next decision
Keep T-W3 `not met`. H1 is closed as tested for K47; the bounded K47
literal-matching attempt is refuted in the historical H1 section. H2 remains
open/unproven for the residual digit/append path `digGo`/`appNum`/`revRange`
after the historical K49 `revRange` mechanism refutation. The boolean-fold
experiment stays refuted. The fresh current profile at commit `9a015f53` (tag
`tier/dirraw-fast-dirwalk`) records generation 50.347531% and parse/filter
49.644480% at 1600000, with `digGo`/`appNum`/`revRange` at 721,842,335 `Ir`
(39.287908% of total `Ir`, 78.033436% of generation-group `Ir`). The next
bounded H2 scoping input is that digit/append subset; this profile authorizes no
implementation. The historical AST-level static-bytes call-site specialization
scratch experiment, static-bytes refinement scratch experiment, and
current-tier V3 parent/child Callgrind record remain below under historical
labels. This record marks no target met. No timing threshold or CI timing
assertion is added.

The original H2 candidate test and falsifier wording below is retained as the
open H2 hypothesis/test; it does not itself authorize an implementation.

1. Generation digit/append path: reduce the `digGo`/`appNum`/`revRange` path. Expected cost is one bounded function-level change plus one immediate-parent measurement, with the wall effect unknown until measured. Precondition: output parity at 100000, 400000, and 1600000, a passing deterministic Callgrind `Ir` engine check, and recorded own-source cost. Test: matched N=9 medians and the generation symbol group against the immediate parent. Falsifier: no reproducible generation-count or matched-median reduction, parity failure, or Callgrind `Ir` engine regression.
If H2 does not receive a separate bounded charter and matched before/after measurements, the missing evidence is a controlled phase-resolved wall measurement and a reproducible hotspot-count change; this profile does not authorize an implementation or mark T-W3 met.

## Historical current-tier static-bytes V3 parent/child Callgrind record

This is the bounded current-tier measurement for the V3 static-bytes tier with
byte-list high-byte data rejection and non-ASCII string literal support. It is
a new measurement under the deterministic Callgrind `Ir` conditions; the
historical scratch records above are unchanged.

### Conditions and build

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Solus 4.9 Serenity), Valgrind 3.28.1,
`callgrind_annotate` 3.28.1, load average `0.88 0.99 0.87 1/4618 2846` at
session start. The session ran from `2026-12-29T08:58:20+01:00` to
`2026-12-29T08:58:33+01:00`. The host was not used for a wall-time claim.

The parent compiler was built from the materialized
`tier/compiler-gate-ir` parent seed `/tmp/tw3-parent/current/frozen.clif`
(1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`);
the child compiler was built from `current/frozen.clif` (1569191 bytes, sha256
`18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`). Both
compilations of `benchmarks/workloads/json_filter/json_filter.talma` used the
child stdlib root `stdlib/lib`. The commands were:

```sh
S=/tmp/tw3-json-callgrind
ASM=assembler/target/release/talma_assembler
"$ASM" /tmp/tw3-parent/current/frozen.clif "$S/parent/compiler.o"
cc -o "$S/parent/compiler" "$S/parent/compiler.o"
"$ASM" current/frozen.clif "$S/child/compiler.o"
cc -o "$S/child/compiler" "$S/child/compiler.o"
"$S/parent/compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/parent/json_filter.clif"
"$S/child/compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child/json_filter.clif"
for side in parent child; do
  "$ASM" "$S/$side/json_filter.clif" "$S/$side/json_filter.o"
  cc -o "$S/$side/json_filter" "$S/$side/json_filter.o"
done
```

The parent `json_filter` CLIF is 38712 bytes with sha256
`5e6aa03b805c7884882969ca710857b8b62ba6421bfe7c06a51236189570f7d5` and has
0 `; tw3-static-app` and 0 `; tw3-static-expect` markers. The child CLIF is
49969 bytes with sha256
`5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242` and has 7
`; tw3-static-app` and 7 `; tw3-static-expect` markers.

### Output parity and normalized Callgrind runs

Native stdout was captured for parent and child at 100000, 400000, and 1600000
records and compared byte-for-byte (`cmp` exit 0). For each implementation and
size, the executable was copied to the one normalized pathname
`$S/run/json_filter` before the run. Each Callgrind run used
`ulimit -v 31250000` (32000000000 bytes) and a 120 s wall cap:

```sh
cp -f "$S/$side/json_filter" "$S/run/json_filter"
( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind \
  --callgrind-out-file="$S/$side/callgrind-$n.out" --quiet \
  "$S/run/json_filter" "$n" > "$S/$side/cg-$n.out" 2> "$S/$side/cg-$n.err" )
callgrind_annotate --threshold=100 "$S/$side/callgrind-$n.out"
```

Callgrind stdout matched native stdout byte-for-byte for both parent and child
at every size, and parent and child stdout were byte-identical. Output hashes:
100000 records, 10 bytes, sha256
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`; 400000
records, 12 bytes, sha256
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`; 1600000
records, 13 bytes, sha256
`cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.

| records | parent total `Ir` | child total `Ir` | delta `Ir` | delta % | parent output sha256 | child output sha256 |
|---:|---:|---:|---:|---:|---|---|
| 100000 | 162483773 | 113092832 | -49390941 | -30.3975% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | 661220807 | 463657166 | -197563641 | -29.8786% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | 2672368795 | 1882114354 | -790254441 | -29.5713% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

The prior V3 report expected roughly 30% `json_filter` `Ir` reduction; the new
measured reduction is -29.5713% to -30.3975% across the three sizes. The
measured `json_filter` workload session in `BENCHMARKS.md` records 0.073063 s
at 1600000 records and trails both C-O2 (1.03x) and Rust (1.46x), so T-W3
remains `not met`.

### Instrument limits

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, or production instruction
count. Each workload executable was copied to one normalized pathname before
its runs; the result does not measure pathname-dependent startup differences.
Memcheck results and native parity cover the executed inputs and fixtures only.
No wall-time, RSS, or CI timing assertion is made by this record.
