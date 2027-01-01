# Structural Callgrind attribution

This document holds the current function-level attribution measured on the `54026ae` tree, the superseded `d93830f`, `0367fe3`, `46cc986`, `799af19`, and pre-#112 structural profiles kept below as historical evidence.

## Current attribution at 54026ae (tier waist-field-hoist)

This section reports the twelve-row attribution measured on
`54026ae72d1e1cc077a0b85d47d9b36d553079a9` (tier `waist-field-hoist`) with the
compiler built from that commit's seed. The measurement is diagnostic evidence,
not a gate or timing threshold. The `d93830f` attribution below is historical.

### Disposition and provenance

| item | value |
|---|---|
| repository commit | `54026ae72d1e1cc077a0b85d47d9b36d553079a9` (tier `waist-field-hoist`) |
| seed | `current/frozen.clif`, 2,483,027 bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358` |
| compiler source | `current/src/compiler.talma`, sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| pass source | `current/lib/cmp/bounds.talma`, sha256 `d057ffd2bb78426e627da1bfa5731e1d13fb30dd34213e43427c35770426b2cc` |
| emit source | `current/lib/cmp/emit.talma`, sha256 `e96c63a1310be291cf5a08ce5a0d7a617ce0d481c7541fdc60c9e392c3051090` |
| numeric library source | `collections/lib/std/num.talma`, sha256 `3b799c8841ef5867c1c61b54b3fb6dab843703033bf9d7bab196e7b5a8140e88` |
| assembler | `assembler/target/release/talma_assembler`, 7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223` |
| compiler binary | built from `current/frozen.clif` with that assembler as `/tmp/tbs-attr-00000/compiler`, 701,080 bytes, sha256 `c94cc617ca8e488b9ad4a998099b2b5c10e8ef1b59926604e5d3c6623a6ffe9f`; matches the auditor build hash |
| rows measured | twelve: safe and raw Talma plus safe Rust and raw Rust for `json_filter 100000`, `expr_interp 500000`, `sort_map 200000` |
| reporting cut | symbol self share at least 5% of `PROGRAM TOTALS`, plus listed context rows and the separately measured libc `L` rows; inclusive rows overlap and are context only |
| source, seed, workload changes in the attribution measurement | none |

### Conditions and commands

| item | value |
|---|---|
| session date | 2027-01-01 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores |
| tool versions | rustc 1.99.1 (58cf8f9c3 2026-10-13); valgrind-3.28.1; callgrind_annotate-3.28.1; cc (Solus) 15.2.1 20260604; Python 3.14.11 |
| scratch directory | `/tmp/tbs-attr-00000` (ephemeral) |
| normalized executable pathname | `/tmp/tbs-attr-00000/norm/workload` (one 33-character pathname for every Callgrind run) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no `RLIMIT_CPU` cap |
| safe Talma build | `<compiler> -I stdlib/lib -I collections/lib <safe-workload-source>`; assemble and link with `cc` |
| raw Talma build | `<compiler> -I stdlib/lib <raw-workload-source>`; assemble and link with `cc` |
| safe/raw Rust build | `rustc -O` |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no`; inclusive rows from `--inclusive=yes`; call tree and counts from `--tree=calling --threshold=100` |
| two-run check | every row run twice from the same normalized pathname; run-1 and run-2 totals and self rows identical; native, run-1, and run-2 stdout hashes byte-equal |

Compiler build commands:

```sh
ASM=assembler/target/release/talma_assembler
( ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif /tmp/tbs-attr-00000/compiler.o )
( ulimit -v 3906250; timeout 60 cc -o /tmp/tbs-attr-00000/compiler /tmp/tbs-attr-00000/compiler.o )
build_talma() { name=$1; src=$2; shift 2; \
  ( ulimit -v 3906250; timeout 60 /tmp/tbs-attr-00000/compiler "$@" "$src" > "/tmp/tbs-attr-00000/bin/$name.clif" ) && \
  ( ulimit -v 3906250; timeout 60 "$ASM" "/tmp/tbs-attr-00000/bin/$name.clif" "/tmp/tbs-attr-00000/bin/$name.o" ) && \
  ( ulimit -v 3906250; timeout 60 cc -o "/tmp/tbs-attr-00000/bin/$name" "/tmp/tbs-attr-00000/bin/$name.o" ); }
build_talma safe-json_filter benchmarks/workloads/json_filter/safe/json_filter.talma -I stdlib/lib -I collections/lib
build_talma raw-json_filter benchmarks/workloads/json_filter/json_filter.talma -I stdlib/lib
build_talma safe-expr_interp benchmarks/workloads/expr_interp/safe/expr_interp.talma -I stdlib/lib -I collections/lib
build_talma raw-expr_interp benchmarks/workloads/expr_interp/expr_interp.talma -I stdlib/lib
build_talma safe-sort_map benchmarks/workloads/sort_map/safe/sort_map.talma -I stdlib/lib -I collections/lib
build_talma raw-sort_map benchmarks/workloads/sort_map/sort_map.talma -I stdlib/lib
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/tbs-attr-00000/bin/safe-rs-json_filter benchmarks/workloads/json_filter/safe/json_filter.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/tbs-attr-00000/bin/raw-rs-json_filter benchmarks/workloads/json_filter/json_filter.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/tbs-attr-00000/bin/safe-rs-expr_interp benchmarks/workloads/expr_interp/safe/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/tbs-attr-00000/bin/raw-rs-expr_interp benchmarks/workloads/expr_interp/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/tbs-attr-00000/bin/safe-rs-sort_map benchmarks/workloads/sort_map/safe/sort_map.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/tbs-attr-00000/bin/raw-rs-sort_map benchmarks/workloads/sort_map/sort_map.rs )
```

Callgrind commands, repeated for each of the twelve rows and two runs:

```sh
cp -p /tmp/tbs-attr-00000/bin/<row> /tmp/tbs-attr-00000/norm/workload
( ulimit -v 31250000; timeout 120 \
  valgrind --tool=callgrind --callgrind-out-file=/tmp/tbs-attr-00000/cg/<row>-<run>.cg --quiet \
  /tmp/tbs-attr-00000/norm/workload <argv> > /tmp/tbs-attr-00000/out/<row>-<run>.out )
callgrind_annotate --threshold=100 --inclusive=no  /tmp/tbs-attr-00000/cg/<row>-<run>.cg
callgrind_annotate --threshold=100 --inclusive=yes /tmp/tbs-attr-00000/cg/<row>-<run>.cg
callgrind_annotate --tree=calling --threshold=100 /tmp/tbs-attr-00000/cg/<row>-<run>.cg
```

Args: `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`.

### Totals and output parity

| row | profile | size | Talma Ir | Rust Ir | Talma/Rust | Talma minus Rust | output sha256 |
|---|---|---:|---:|---:|---:|---:|---|
| `safe json_filter` | safe | 100000 | 180751517 | 90987968 | 1.9865x | 89763549 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `safe expr_interp` | safe | 500000 | 182154540 | 130992478 | 1.3906x | 51162062 | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `safe sort_map` | safe | 200000 | 140213850 | 90736438 | 1.5453x | 49477412 | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `raw json_filter` | raw | 100000 | 69659464 | 73011342 | 0.9541x | -3351878 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `raw expr_interp` | raw | 500000 | 127647176 | 102158940 | 1.2495x | 25488236 | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `raw sort_map` | raw | 200000 | 63530811 | 64755266 | 0.9811x | -1224455 | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Cross-check against the auditor tables: every Talma row total is +6 Ir from

the auditor value, and every Rust row total is +10 Ir. The self rows match the

auditor table exactly, including `jRec` 46,399,084, `bufSetRangeFrom`
24,500,000, `bufRangeEq` 21,000,035, `sortI64Sift` 124,359,869, `execGo`
137,500,033, and safe Rust `json_filter::main` 90,662,532. The +6/+10 Ir
differences are in loader/startup rows from the different 33-character scratch
pathname content and session; all safe-row totals differ by at most 10 Ir,
well inside the 1,000 Ir tolerance. No run-1/run-2 mismatch or output hash
mismatch occurred. Combined residual safe gap on these measured totals is
`89763549 + 51162062 + 49477412 = 190403023 Ir`; the auditor combined gap
190,403,035 Ir differs by the same 12 Ir startup sum.

### Self rows at least 5% of row totals

| row | symbol | self Ir | self share |
|---|---|---:|---:|
| `safe json_filter` | `jRec` | 46399084 | 25.67% |
| `safe json_filter` | `bufSetRangeFrom` | 24500000 | 13.55% |
| `safe json_filter` | `bufRangeEq` | 21000035 | 11.62% |
| `safe json_filter` | `numFormatI64` | 18547611 | 10.26% |
| `safe json_filter` | `numPutDigitsBack` | 16774410 | 9.28% |
| `safe json_filter` | `jStrGo` | 14600000 | 8.08% |
| `safe json_filter` | `genGo` | 14000021 | 7.75% |
| `safe json_filter` | `__memcmp_avx2_movbe` | 12175248 | 6.74% |
| `safe json_filter` | `__memcpy_avx_unaligned_erms` | 10200059 | 5.64% |
| `safe expr_interp` | `execGo` | 137500033 | 75.49% |
| `safe expr_interp` | `genGo` | 44500009 | 24.43% |
| `safe sort_map` | `sortI64Sift` | 124359869 | 88.69% |
| `safe sort_map` | `runAll` | 8400051 | 5.99% |

Context rows below 5%: `safe json_filter` `jArrayGo` 2,400,022 (1.33%);
`safe sort_map` `sortI64Extract` 5,799,991 (4.14%), `sortI64Build` 1,500,021
(1.07%), `sortI64` 44. Raw context rows at 5%: `raw json_filter` `jRec`
29,335,234, `appNum` 18,477,424, `jStrGo` 10,100,000, `genGo` 9,700,017; `raw
expr_interp` `execGo` 95,500,016, `genGroup` 25,000,000, `genGo` 7,000,021;
`raw sort_map` `extractGo` 54,166,539, `main` 9,216,994. Safe Rust:
`json_filter::main` 90,662,532; `expr_interp::main` 130,666,919;
`sort_map::sift` 84,110,266 and `sort_map::main` 6,300,232. Raw Rust: `main`
72,688,189, 101,833,561, 64,429,374.

### Inclusive and call-tree context (overlapping, context only)

- `safe json_filter`: `jRec` is called 100,000x from `jArrayGo` (`jArrayGo` self
  2,400,022; inclusive edge 94,174,322) and calls `bufRangeEq` 600,000x (edge
  33,175,238) and `jStrGo` 100,000x (14,600,000). `genGo` calls `numFormatI64`
  500,000x (edge 35,321,817) and `bufSetRangeFrom` 700,000x (edge 34,700,000).
  `bufSetRangeFrom` self 24,500,000 calls `__memcpy_avx_unaligned_erms` 700,000x
  (self/inclusive 10,200,059). `bufRangeEq` self 21,000,035 calls
  `__memcmp_avx2_movbe` 600,001x (self/inclusive 12,175,248). `numFormatI64`
  self 18,547,611 calls `numPutDigitsBack` 500,002x (16,774,410). `runAll`
  calls `jArrayGo` 1x (96,574,344), `genGo` 1x (84,021,838), `emitOut` 1x
  (1,490).
- `safe expr_interp`: `execGo` self 137,500,033 and `genGo` self 44,500,009 are
  called 1x from `runAll` with inclusive edges 137,500,033 and 44,500,009.
  `execGo` has 9 parameters and `genGo` has cached Array length/data projection
  parameters from #121; both contain inlined checked accessors with remaining
  range guards.
- `safe sort_map`: `sortI64Sift` self 124,359,869 is called 199,999x from
  `sortI64Extract` (edge 116,691,546) and 100,000x from `sortI64Build` (edge
  7,668,323); `runAll` self 8,400,051 calls `sortI64` 1x (131,659,937
  inclusive), which calls `sortI64Extract` 1x (122,491,537) and `sortI64Build`
  1x (9,168,344). `sortI64Sift` has 5 parameters with cached Array len/data
  projections.

### B rows (whole self rows of named library functions)

`bufFindByte` is 0 in all three rows.

| row | B self Ir | components |
|---|---:|---|
| `safe json_filter` | 80822252 | `bufSetRangeFrom` 24,500,000 + `bufRangeEq` 21,000,035 + `numFormatI64` 18,547,611 + `numPutDigitsBack` 16,774,410 + `numParseMagGo` 157 + `numParseI64Trap` 39 |
| `safe expr_interp` | 472 | `numPutDigitsBack` 186 + `numFormatI64` 90 + `numParseMagGo` 157 + `numParseI64Trap` 39 |
| `safe sort_map` | 664 | `numPutDigitsBack` 327 + `numFormatI64` 141 + `numParseMagGo` 157 + `numParseI64Trap` 39 |
| **B total** | **80823388** | 42.45% of the combined residual safe gap; 90.04% of the `json_filter` gap |

### L rows (workload-call external libc `memcpy`/`memcmp`/`memchr` self rows)

| row | libc row | self Ir | calls | notes |
|---|---|---:|---:|---|
| `safe json_filter` | `__memcpy_avx_unaligned_erms` | 10200059 | 700000 | called from `bufSetRangeFrom` |
| `safe json_filter` | `__memcmp_avx2_movbe` | 12175248 | 600001 | called from `bufRangeEq` |
| `safe json_filter` | `memchr` | 0 | 0 | no `bufFindByte` calls in the three rows |
| `safe expr_interp` | workload-call libc rows | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self excluded |
| `safe sort_map` | workload-call libc rows | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self excluded |
| **L total** | | **22375307** | | 11.75% of the combined residual safe gap |

Loader startup rows (37 `__memcpy_avx_unaligned_erms` self in `expr_interp`
and `sort_map`, and 12 loader ifunc-resolution `memchr`/`memcpy` self in all
rows) are outside workload-call L. B plus L is 103,198,695 Ir (54.20% of the
combined residual gap).

### Quiet-host status on 54026ae

The #121 quiet-host wall labels remain provisional pending a quiet-host repeat
at normal CPU frequency (owner: next quiet-host workload record; trigger: a
quiet host with normal CPU frequency). The auditor attempted a parent-mode N=9
quiet-host session on `54026ae` at loadavg `0.36 0.59 0.58`; the quiet check
passed and parent/child parity passed, but the recorded pre-run CPU frequency
was `3318.465 MHz` and `sort_map` medians were anomalous across all peers
(`0.689095 s` safe Talma, `0.386652 s` safe Rust, `0.283235 s` gcc C-O2,
`0.291562 s` clang C-O2, against the prior #121 session `0.261045`,
`0.260786`, `0.256124`, `0.234390`). That session was rejected: no label change
is claimed, no parity band is declared, S-W4 ahead 0.95x and S-W5 behind 1.00x
(strict ratio 1.0010x) remain provisional, and the pending repeat stays open.
The rejected session is recorded here and does not overwrite the preserved
#121 workload record.

### Instrument limits and falsifier

Callgrind guest `Ir` includes process startup and input generation, changes the
execution environment, and does not measure wall time, cache behavior, branch
prediction, or RSS. Self rows exclude callees and include inlined accessors;
whole-row B sums include non-guard work. One host, one session, two runs per
side, and one normalized pathname for every row. The falsifier for this
attribution is a repeat under the recorded conditions with a safe-row total
differing by more than 1,000 Ir from these Talma values beyond normalized
pathname length, a run-1/run-2 mismatch, a row output hash mismatch, or
different self rows for the listed symbols.

## waist-bulk-specialize tier outcome

Tier `waist-bulk-specialize` is a compiler/waist tier on parent
`tier/waist-field-hoist` at commit
`54026ae72d1e1cc077a0b85d47d9b36d553079a9`. It changes
`current/lib/cmp/bounds.talma` and `current/frozen.clif` only; `current/lib/cmp/emit.talma`,
`current/src/compiler.talma`, `assembler/**`, `stdlib/**`, `collections/**`, and workload
peer sources are unchanged. The typed core-IR pass above `cmp/emit` now admits
structurally checked definitions whose direct non-noreturn extern calls are
exclusively the existing extern symbols `memcpy` and `memcmp`, matched by extern
symbol identity (`irbIsBulkExternSymbol`, `irbTermExternOk`), under the existing
structural checkedness, nonrecursion, capture/closure, return-type, and
cost-model rules. It keeps out-of-line definitions and symbols, and it folds
pure literal comparisons, arithmetic, and boolean identities
(`ior false x -> x`, `iand true x -> x`, `ior true x -> 1`, `iand false x -> 0`
with sound 0/1 or pure-nontrapping guards) plus literal `TIf` branch selection
(`irbSelectLitIf`) on specialized inlined bulk-wrapper bodies whose callee makes
a direct bulk extern call or directly calls a local definition whose body makes
one. Loads, stores, calls, traps, and side-effecting terms are never dropped;
runtime bounds checks, overlap guards, the zero-length branch for runtime zero,
exit-136 traps, projection hoisting, signature extension, and `memcpy`/`memcmp`
order are preserved. The pass remains inside the existing `irbAnyTopGuard`
branch and adds no activation class, primitive, intrinsic, type, tag, recognizer,
or workload-specific helper; `irbCallerFirstParamOk` (F090),
`irbAnyTopGuard`, `irbLowerTrapChains`, and assembler
`MAX_CALLEE_INSTRUCTIONS = 64` are untouched. F096 cleanup remains resolved;
F095 and F090 remain open. The 54026ae attribution above is the pre-tier parent
measurement; the new seed and post-tier measurements follow.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,535,248
bytes, sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`).
Seven engine rows all pass `delta * 1000 <= parent` (+0.10%) with equal
parent/child output hashes and controlled-input output equal to the child seed:
controlled-input self-compile 4,540,946,030 -> 4,540,946,030 (0), single M=250
69,137,268 -> 69,137,268 (0), M=500 142,952,944 -> 142,952,944 (0), M=1000
303,712,145 -> 303,712,145 (0), modules K=10 62,024,674 -> 62,024,674 (0), K=20
130,930,325 -> 130,930,325 (0), K=40 278,955,078 -> 278,955,078 (0). Compiler
cost fields: `.text` 539,111 -> 552,399 bytes (+13,288, +2.46%), own-source
source 1,142,759 -> 1,160,006 bytes, own-source CLIF 2,483,027 -> 2,535,248
bytes, self-compile median wall 0.287500 -> 0.289794 s, controlled-input median
0.299377 -> 0.289794 s, peak RSS 203,604 -> 206,792 KiB, interposer child
malloc/free/live/requested 4,557,978/48,767/4,509,211/162,858,072 (parent
4,474,737/48,355/4,426,382/160,250,288).

Ten-row smallest-size Callgrind preflight (parent compiler built from
`tier/waist-field-hoist` seed `fd4d86c9...`, child compiler from the new seed;
one normalized pathname `/tmp/tbs-pre/norm/workload`, two runs per side,
byte-equal native/run-1/run-2 outputs, compile cap 4 GB, Callgrind cap 32 GB,
120 s wall timeout, no `RLIMIT_CPU`; instrument Callgrind guest `Ir`,
`PROGRAM TOTALS` from `callgrind_annotate --threshold=100 --inclusive=no`):

| row | profile | size | parent total Ir | child total Ir | delta Ir | relative | output sha256 |
|---|---|---:|---:|---:|---:|---:|---|
| `literal_search` 16000000 | raw | 16000000 | 198463904 | 198463904 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `dir_walk` 1024 | raw | 1024 | 795753 | 795753 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| `json_filter` 100000 | raw | 100000 | 69659461 | 69659461 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `expr_interp` 500000 | raw | 500000 | 127647173 | 127647173 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `sort_map` 200000 | raw | 200000 | 63530808 | 63530808 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `literal_search` 16000000 | safe | 16000000 | 19779997 | 19779997 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `dir_walk` 1024 | safe | 1024 | 1433197 | 1433197 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| `json_filter` 100000 | safe | 100000 | 180751514 | 165344765 | -15406749 | -8.5237% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `expr_interp` 500000 | safe | 500000 | 182154537 | 182154537 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `sort_map` 200000 | safe | 200000 | 140213847 | 140213847 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Threshold check: combined three safe rows reduce 15,406,749 Ir against the
predeclared 12,000,000 Ir minimum (3.06% of the 503,119,898 parent combined
reference total; 8.52% of the `json_filter` row); safe `json_filter` reduces
15,406,749 Ir against the predeclared 10,000,000 Ir minimum; safe
`expr_interp` and `sort_map` are non-increasing (delta 0); every raw row is
delta 0; every two-run total and output hash is identical. B-row self `Ir` on
safe `json_filter 100000`: `bufSetRangeFrom` 24,500,000 -> 0 (-24,500,000),
`bufRangeEq` 21,000,035 -> 0 (-21,000,035), `bufFindByte` 0 -> 0, `numFormatI64`
18,547,611 -> 18,547,611, `numPutDigitsBack` 16,774,410 -> 16,774,410,
`numParseMagGo` 157 -> 157, `numParseI64Trap` 39 -> 39, `numParseI64` 0 -> 0;
combined B 80,823,388 -> 35,323,353 (-45,500,035, 56.2956%). L rows are
disjoint and unchanged: workload-call `__memcpy_avx_unaligned_erms` 10,200,059
(700,000 calls), `__memcmp_avx2_movbe` 12,175,248 (600,001 calls), `memchr` 0;
`expr_interp` and `sort_map` workload-call libc rows 0; L total 22,375,307.
Loader startup rows are excluded from L as before. Instrument limits and
falsifier: Callgrind guest `Ir` includes process startup and input generation,
does not measure wall time, cache behavior, branch prediction, or RSS, and
Valgrind changes the execution environment; the falsifier is a repeat under the
recorded conditions showing any raw delta, any safe regression, any threshold
miss, non-identical runs, byte-unequal output, or fixed-point/engine/parity/
behavior failure.

Quiet-host workload record: the parent-mode N=9 session (quiet check passed,
loadavg 1.41 0.86 0.80 1/2043 20849, empty-process floor 0.000974 s, as recorded
in `BENCHMARKS.md` workload Conditions) recorded largest-size
raw medians `literal_search` 0.096936 s, `dir_walk` 0.011057 s, `json_filter`
0.050904 s, `expr_interp` 0.080840 s, `sort_map` 0.208649 s and safe medians
0.039166 s, 0.010665 s, 0.116927 s, 0.093719 s, 0.281421 s; mechanical strict
median outcomes are S-W1 ahead 0.46x, S-W2 ahead 0.86x, S-W3 behind 2.17x, S-W4
ahead 0.96x (provisional), S-W5 behind 1.07x (provisional), raw T-W1/T-W2/T-W3
not met, T-W4 beat both, T-W5 semi-met, safe C-reference S-W1 beat both and
S-W2/S-W3/S-W4/S-W5 not met; no target is marked `met`. The recorded pre-run
`cpu0/scaling_cur_freq` snapshot is 624.194 MHz, an anomalous idle scaling
sample rather than a measured timing frequency; medians are not a peer-wide
outlier, and the S-W4/S-W5 labels remain provisional pending a repeat on a
quiet host at normal operating frequency (owner: next quiet-host workload
record; trigger: a quiet host with normal CPU frequency). The rejected
54026ae attempt recorded above does not overwrite this record. The
`waist-bulk-specialize` suite adds 46 positive and 10 fire-on-fault arms over
arbitrary-name modules/fixtures for literal copy/compare specialization,
literal arithmetic and boolean identities, literal `TIf` branch selection,
negative/out-of-range/overlap/runtime-zero traps, guard-page canary,
store-before-trap, TLet/TLambda shadowing and changed-handle recursion,
identity setters, Buffer ownership interposer/Valgrind balance, and
fire-on-fault mutants for inlining, folding, boolean/guard fold, nonconstant
condition, shadowed substitution, trap/zero-length order, projection hoisting,
and literal branch selection; existing suites remain preserved.

## Current attribution at d93830f (tier waist-bulk-slice)

This section reports the twelve-row attribution measured on
`d93830f13786ab182c1104c099687a457f29ab10` (tier `waist-bulk-slice`) with
the parent compiler built from that commit's seed. The measurement is
diagnostic evidence, not a gate or timing threshold.

### Disposition and provenance

| item | value |
|---|---|
| repository commit | `d93830f13786ab182c1104c099687a457f29ab10` (tier `waist-bulk-slice`) |
| seed | `current/frozen.clif`, 2,328,069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb` |
| compiler source | `current/src/compiler.talma`, sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| pass source | `current/lib/cmp/bounds.talma`, sha256 `8fa33f4964f6c32cc1fbcff9d7506a5fdd57442fd736a7e5dcd6ba890fa48270` |
| emit source | `current/lib/cmp/emit.talma`, sha256 `e96c63a1310be291cf5a08ce5a0d7a617ce0d481c7541fdc60c9e392c3051090` |
| numeric library source | `collections/lib/std/num.talma`, sha256 `3b799c8841ef5867c1c61b54b3fb6dab843703033bf9d7bab196e7b5a8140e88` |
| assembler | `assembler/target/release/talma_assembler`, 7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223` |
| compiler binary | built from `current/frozen.clif` with that assembler as `/tmp/wfh-attr/compiler`, 659,384 bytes, sha256 `de9528e73a08fce362d08b98de431b36cd896d137520edc3b3da76e75cbf1e64`; matches the auditor build hash |
| rows measured | twelve: safe and raw Talma plus safe Rust and raw Rust for `json_filter 100000`, `expr_interp 500000`, `sort_map 200000` |
| reporting cut | symbol self share at least 5% of `PROGRAM TOTALS`, plus listed context rows and the separately measured libc `L` rows; inclusive rows overlap and are context only |
| source, seed, workload changes in the attribution measurement | none |

### Conditions and commands

| item | value |
|---|---|
| session date | 2026-12-31 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores |
| tool versions | rustc 1.99.1 (58cf8f9c3 2026-10-13); valgrind-3.28.1; callgrind_annotate-3.28.1; cc (Solus) 15.2.1 20260604; Python 3.14.11 |
| scratch directory | `/tmp/wfh-attr` (ephemeral) |
| normalized executable pathname | `/tmp/wfh-attr/norm/workload` (one pathname for every Callgrind run) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no `RLIMIT_CPU` cap |
| safe Talma build | `<compiler> -I stdlib/lib -I collections/lib <safe-workload-source>`; assemble and link with `cc` |
| raw Talma build | `<compiler> -I stdlib/lib <raw-workload-source>`; assemble and link with `cc` |
| safe/raw Rust build | `rustc -O` |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no`; inclusive rows from `--inclusive=yes`; call tree and counts from `--tree=calling --threshold=100` |
| two-run check | every row run twice from the same normalized pathname; run-1 and run-2 totals and self rows identical; native, run-1, and run-2 stdout hashes byte-equal |

Compiler build commands:

```sh
ASM=assembler/target/release/talma_assembler
( ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif /tmp/wfh-attr/compiler.o )
( ulimit -v 3906250; timeout 60 cc -o /tmp/wfh-attr/compiler /tmp/wfh-attr/compiler.o )
build_talma() { name=$1; src=$2; shift 2; \
  ( ulimit -v 3906250; timeout 60 /tmp/wfh-attr/compiler "$@" "$src" > "/tmp/wfh-attr/bin/$name.clif" ) && \
  ( ulimit -v 3906250; timeout 60 "$ASM" "/tmp/wfh-attr/bin/$name.clif" "/tmp/wfh-attr/bin/$name.o" ) && \
  ( ulimit -v 3906250; timeout 60 cc -o "/tmp/wfh-attr/bin/$name" "/tmp/wfh-attr/bin/$name.o" ); }
build_talma safe-json_filter benchmarks/workloads/json_filter/safe/json_filter.talma -I stdlib/lib -I collections/lib
build_talma raw-json_filter benchmarks/workloads/json_filter/json_filter.talma -I stdlib/lib
build_talma safe-expr_interp benchmarks/workloads/expr_interp/safe/expr_interp.talma -I stdlib/lib -I collections/lib
build_talma raw-expr_interp benchmarks/workloads/expr_interp/expr_interp.talma -I stdlib/lib
build_talma safe-sort_map benchmarks/workloads/sort_map/safe/sort_map.talma -I stdlib/lib -I collections/lib
build_talma raw-sort_map benchmarks/workloads/sort_map/sort_map.talma -I stdlib/lib
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/wfh-attr/bin/safe-rs-json_filter benchmarks/workloads/json_filter/safe/json_filter.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/wfh-attr/bin/raw-rs-json_filter benchmarks/workloads/json_filter/json_filter.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/wfh-attr/bin/safe-rs-expr_interp benchmarks/workloads/expr_interp/safe/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/wfh-attr/bin/raw-rs-expr_interp benchmarks/workloads/expr_interp/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/wfh-attr/bin/safe-rs-sort_map benchmarks/workloads/sort_map/safe/sort_map.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/wfh-attr/bin/raw-rs-sort_map benchmarks/workloads/sort_map/sort_map.rs )
```

Callgrind commands, repeated for each of the twelve rows and two runs:

```sh
cp -p /tmp/wfh-attr/bin/<row> /tmp/wfh-attr/norm/workload
( ulimit -v 31250000; timeout 120 \
  valgrind --tool=callgrind --callgrind-out-file=/tmp/wfh-attr/cg/<row>-<run>.cg --quiet \
  /tmp/wfh-attr/norm/workload <argv> > /tmp/wfh-attr/out/<row>-<run>.out )
callgrind_annotate --threshold=100 --inclusive=no  /tmp/wfh-attr/cg/<row>-<run>.cg
callgrind_annotate --threshold=100 --inclusive=yes /tmp/wfh-attr/cg/<row>-<run>.cg
callgrind_annotate --tree=calling --threshold=100 /tmp/wfh-attr/cg/<row>-<run>.cg
```

Args: `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`.

### Totals and output parity

| row | profile | size | Talma Ir | Rust Ir | Talma/Rust | Talma minus Rust | output sha256 |
|---|---|---:|---:|---:|---:|---:|---|
| `safe json_filter` | safe | 100000 | 183728040 | 90985786 | 2.0193x | 92742254 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `safe expr_interp` | safe | 500000 | 209154526 | 130992480 | 1.5967x | 78162046 | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `safe sort_map` | safe | 200000 | 171620094 | 90736440 | 1.8914x | 80883654 | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `raw json_filter` | raw | 100000 | 69659461 | 73011347 | 0.9541x | -3351886 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `raw expr_interp` | raw | 500000 | 127647173 | 102158942 | 1.2495x | 25488231 | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `raw sort_map` | raw | 200000 | 63530808 | 64755268 | 0.9811x | -1224460 | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Cross-check against the auditor tables: every Talma row total is +3 Ir from
the auditor value, and every Rust row is +12 Ir except safe Rust `json_filter`
which is -2,172 Ir; the self rows including safe Rust `json_filter::main`
90,662,532 Ir match the auditor table exactly. The differences are in loader
and startup rows from the 27-character normalized pathname here versus the
33-character auditor pathname; a rerun of safe Rust `json_filter` at a
33-character pathname gave 90,987,968 Ir, +10 Ir from the auditor value.
Combined residual safe gap on these measured totals is
`92742254 + 78162046 + 80883654 = 251787954 Ir`; the auditor combined gap
251,785,797 Ir differs by 2,157 Ir from the safe Rust `json_filter` startup
row and is the threshold reference. No run-1/run-2 mismatch or output hash
mismatch occurred.

### Self rows at least 5% of row totals

| row | symbol | self Ir | self share |
|---|---|---:|---:|
| `safe json_filter` | `jRec` | 47875617 | 26.06% |
| `safe json_filter` | `bufSetRangeFrom` | 24500000 | 13.33% |
| `safe json_filter` | `bufRangeEq` | 21000035 | 11.43% |
| `safe json_filter` | `numFormatI64` | 18547611 | 10.10% |
| `safe json_filter` | `numPutDigitsBack` | 16774410 | 9.13% |
| `safe json_filter` | `jStrGo` | 15600000 | 8.49% |
| `safe json_filter` | `genGo` | 14200017 | 7.73% |
| `safe json_filter` | `__memcmp_avx2_movbe` | 12175248 | 6.63% |
| `safe json_filter` | `__memcpy_avx_unaligned_erms` | 10200059 | 5.55% |
| `safe expr_interp` | `execGo` | 156500028 | 74.83% |
| `safe expr_interp` | `genGo` | 52500009 | 25.10% |
| `safe sort_map` | `sortI64Sift` | 156166137 | 91.00% |

Context rows below 5%: `safe sort_map` `runAll` 8,200,045 (4.78%),
`sortI64Extract` 6,199,984 (3.61%), `sortI64Build` 900,019 (0.52%). Raw
context rows at 5%: `raw json_filter` `jRec` 29,335,234, `appNum` 18,477,424,
`jStrGo` 10,100,000, `genGo` 9,700,017; `raw expr_interp` `execGo` 95,500,016,
`genGroup` 25,000,000, `genGo` 7,000,021; `raw sort_map` `extractGo` 54,166,539,
`main` 9,216,994. Safe Rust: `json_filter::main` 90,662,532;
`expr_interp::main` 130,666,919; `sort_map::sift` 84,110,266 and
`sort_map::main` 6,300,232. Raw Rust: `main` 72,688,189, 101,833,561, 64,429,374.

### Inclusive and call-tree context (overlapping, context only)

- `safe json_filter`: `jRec` is called 100,000x from `jArrayGo` (`jArrayGo` self
  2,700,018; inclusive edge 96,650,855) and calls `bufRangeEq` 600,000x (edge
  33,175,238) and `jStrGo` 100,000x (15,600,000). `genGo` calls `numFormatI64`
  500,000x (edge 35,321,817; inclusive row 35,322,021) and `bufSetRangeFrom`
  700,000x (edge 34,700,000; inclusive row 34,700,000). `bufSetRangeFrom` self
  24,500,000 calls `__memcpy_avx_unaligned_erms` 700,000x (self/inclusive
  10,200,059). `bufRangeEq` self 21,000,035 calls `__memcmp_avx2_movbe` 600,001x
  (self/inclusive 12,175,248; inclusive row 33,175,283). `numFormatI64` self
  18,547,611 calls `numPutDigitsBack` 500,002x (16,774,410). `runAll` calls
  `jArrayGo` 1x (99,350,873), `genGo` 1x (84,221,834), `emitOut` 1x (1,492).
- `safe expr_interp`: `execGo` self 156,500,028 and `genGo` self 52,500,009 have
  no separate callee rows; both are called 1x from `runAll` with inclusive edges
  156,500,028 and 52,500,009. Checked `arrGet`/`arrPut` are inlined into `execGo`
  and `genGo`; field accessor calls (`MkArrayLen`, `MkArrayData`) remain calls in
  emitted CLIF.
- `safe sort_map`: `sortI64Sift` self 156,166,137 is called 199,999x from
  `sortI64Extract` (edge 146,833,050) and 100,000x from `sortI64Build` (edge
  9,333,087); `runAll` self 8,200,045 calls `sortI64` 1x (163,266,187
  inclusive), which calls `sortI64Extract` 1x (153,033,034) and `sortI64Build`
  1x (10,233,106). `sortI64Sift` still calls `arrGet` in value positions at
  `0367fe3`/`d93830f`; the assembler inliner exposes the repeated field loads in
  machine code.

### B rows (whole self rows of named library functions)

`bufFindByte` is 0 in all three rows.

| row | B self Ir | components |
|---|---:|---|
| `safe json_filter` | 80822255 | `bufSetRangeFrom` 24,500,000 + `bufRangeEq` 21,000,035 + `numFormatI64` 18,547,611 + `numPutDigitsBack` 16,774,410 + `numParseMagGo` 164 + `numParseI64Trap` 35 |
| `safe expr_interp` | 475 | `numPutDigitsBack` 186 + `numFormatI64` 90 + `numParseMagGo` 164 + `numParseI64Trap` 35 |
| `safe sort_map` | 667 | `numPutDigitsBack` 327 + `numFormatI64` 141 + `numParseMagGo` 164 + `numParseI64Trap` 35 |
| **B total** | **80823397** | 32.10% of the combined residual safe gap; 87.15% of the `json_filter` gap |

### L rows (workload-call external libc `memcpy`/`memcmp`/`memchr` self rows)

| row | libc row | self Ir | calls | notes |
|---|---|---:|---:|---|
| `safe json_filter` | `__memcpy_avx_unaligned_erms` | 10200059 | 700000 | called from `bufSetRangeFrom` |
| `safe json_filter` | `__memcmp_avx2_movbe` | 12175248 | 600001 | called from `bufRangeEq` |
| `safe json_filter` | `memchr` | 0 | 0 | no `bufFindByte` calls in the three rows |
| `safe expr_interp` | workload-call libc rows | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self excluded |
| `safe sort_map` | workload-call libc rows | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self excluded |
| **L total** | | **22375307** | | 8.89% of the combined residual safe gap |

Loader startup rows (37 `__memcpy_avx_unaligned_erms` self in `expr_interp`
and `sort_map`, and 12 loader ifunc-resolution `memchr`/`memcpy` self in all
rows) are outside workload-call L.

Historical R counterfactual from `0367fe3` (measured source-hoisting diagnostic
in this document; not remeasured on `d93830f`): combined safe reduction
61,679,338 Ir (`json_filter` 2,373,176; `expr_interp` 26,999,910; `sort_map`
32,306,252). Applying those reductions to the `d93830f` gaps is a projection,
not a measurement: combined 24.50%, `expr_interp` 34.54%, `sort_map` 39.94%,
`json_filter` 2.56%. On `d93830f`, `execGo`, `genGo`, `sortI64Sift`,
`sortI64Extract`, and `sortI64Build` self rows are unchanged from `0367fe3`;
`json_filter` B rows changed under #120, so the `json_filter` R effect is not
assumed.

### Quiet-host confirmation at d93830f (child-only current record)

The auditor ran `bash benchmarks/workloads/run.sh --out /tmp/talma-attr-120/wl/confirm.md`
on 2026-12-31 UTC with 66.5 s wall. The quiet check passed with no process
above 5% CPU at start; loadavg 0.13 1.16 0.81; CPU 5522.536 MHz; host
`hakim-linux`, kernel 7.3.8-378.current, Ryzen 9 9950X3D, 32 cores; gcc
15.2.1, clang 22.1.8, rustc 1.99.1, python 3.14.11; seed 2,328,069 bytes
`901577e5...`; collections tree sha256
`83d7735b80b09023ad25ab9a3985952d4ba08238f7fe2c13346d1832d5914530`; stdlib
tree sha256 `9b3dd7e032a3398d11796bd36fb645a5b8726930308d1d792868890c2642ff27`;
N=9 timed runs after one warm-up; compile cap 4 GB, benchmark cap 32 GB, 60 s
per-process cap; empty-process floor 0.000863 s. Seven-way safe output parity
and five-way raw output parity were byte-equal before timing. Largest-size safe
medians: `literal_search` 0.038200 s vs safe Rust 0.086665 s (0.44x ahead),
`dir_walk` 0.010173 s vs 0.011408 s (0.89x ahead), `json_filter` 0.124205 s vs
0.053610 s (2.32x behind), `expr_interp` 0.098684 s vs 0.097886 s (1.01x
behind), `sort_map` 0.322913 s vs 0.260703 s (1.24x behind). This confirms
S-W4 behind 1.01x and S-W2 ahead 0.89x (near parity, still ahead); no label
changes and no target marked met. This is a child-only current record with no
parent-relative comparison; no pending quiet-host repeat for #120 is required
by this measurement.

### Instrument limits and falsifier

Callgrind guest `Ir` includes process startup and input generation, changes the
execution environment, and does not measure wall time, cache behavior, branch
prediction, or RSS. Self rows exclude callees and include inlined accessors;
whole-row B sums include non-guard work. One host, one session, two runs per
side, and one normalized pathname for every row. The falsifier for this
attribution is a repeat under the recorded conditions with a safe-row total
differing by more than 1,000 Ir from these Talma values beyond normalized
pathname length, a run-1/run-2 mismatch, a row output hash mismatch, or different
self rows for the listed symbols.


## waist-field-hoist tier outcome

Tier `waist-field-hoist` adds one general typed core-IR mechanism in
`current/lib/cmp/bounds.talma` above `cmp/emit`: value-position guard-top
checked-callee inlining, structural pure field-projection hoisting over stable
handle bindings with shadowing, compiler-generated fresh-binder `TVar` alias
`TLet` elimination, shadow-aware identity-return checked-setter admission, and
projection parameter extension for tail-recursive loops whose self-call extra
projection arguments are recomputed from each self call's actual unshadowed
handle arguments and whose external call-site projection reuse is gated by
shadowed actual and cached binder names (`irbSubstLensShadowed`). The original function symbol and definition are preserved; no wrapper
symbol, primitive, intrinsic, tag, type, recognizer, or workload-specific helper
is added. F096 cleanup removes the unused `wbsBiMemchr` constant and the
scan-recognition header comment. The pass stays inside the existing
`irbAnyTopGuard` branch; compiler source and raw workload CLIF are byte-identical
to the parent.

Fixed point: `clif_A == clif_B == clif_C == current/frozen.clif` (2,483,027
bytes, sha256 `fd4d86c95bfd6221aa3c65a0b878776610c716bf973774edfd59c348a5ba3358`).
The follow-up revision adds the changed-handle self-call recomputation fixture,
the shadowed-setter structural fixture, and the external-call-inside-shadowed-
handle fixture; the full local gate records 861 positive and 576 fault arms
(`restored` 671/189, `structural` 21/101, `waist-field-hoist` 25/9). The quiet-host workload record notes
that its 624.194 MHz pre-run CPU snapshot is an idle scaling sample, not a
measured timing frequency; the S-W4 ahead 0.95x and S-W5 behind 1.00x (strict ratio 1.0010x) wall
labels are provisional pending a quiet-host repeat at normal operating
frequency, while deterministic preflight supports the `expr_interp`
(-26,999,989 Ir) and `sort_map` (-31,406,247 Ir) reductions.

Ten-row smallest-size Callgrind preflight (parent compiler built from
`tier/waist-bulk-slice` seed `901577e5...`, child compiler from the new seed;
one normalized pathname `/tmp/wfh-preflight/norm/workload`, two runs per side,
byte-equal native/run-1/run-2 outputs, compile cap 4 GB, Callgrind cap 32 GB,
120 s wall timeout, no `RLIMIT_CPU`; instrument Callgrind guest `Ir`,
`PROGRAM TOTALS` from `callgrind_annotate --threshold=100 --inclusive=no`):

| row | profile | parent total Ir | child total Ir | delta Ir | relative | output sha256 |
|---|---|---:|---:|---:|---:|---|
| `literal_search` 16000000 | raw | 198463925 | 198463925 | 0 | +0.0000% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `dir_walk` 1024 | raw | 795746 | 795746 | 0 | +0.0000% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| `json_filter` 100000 | raw | 69659458 | 69659458 | 0 | +0.0000% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `expr_interp` 500000 | raw | 127647170 | 127647170 | 0 | +0.0000% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `sort_map` 200000 | raw | 63530805 | 63530805 | 0 | +0.0000% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `literal_search` 16000000 | safe | 19799945 | 19780018 | -19927 | -0.1006% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `dir_walk` 1024 | safe | 1442889 | 1433190 | -9699 | -0.6722% | `9d4dfbe0047faf9417a3838bb0b3926a4f366bc600a32253a311feb13bcd633f` |
| `json_filter` 100000 | safe | 183728037 | 180751511 | -2976526 | -1.6201% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `expr_interp` 500000 | safe | 209154523 | 182154534 | -26999989 | -12.9091% | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `sort_map` 200000 | safe | 171620091 | 140213844 | -31406247 | -18.2999% | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Threshold check: combined three safe rows reduce 61,382,762 Ir against the
predeclared 40,000,000 Ir minimum (15.89% of the 251,785,797 Ir residual gap;
64.85% of the historical 61,679,338 Ir R upper bound); safe `expr_interp`
reduces 26,999,989 Ir against 15,000,000; safe `sort_map` reduces 31,406,247 Ir
against 20,000,000; safe `json_filter` reduces 2,976,526 Ir against 1,000,000.
Every raw row is delta 0, every safe row is non-increasing, and all run-1/run-2
totals and outputs are identical. The mechanism fires on value-position checked
accessor calls (`useBox` zqGet calls to 0, field accessor bindings to one each),
shadowed inner handle reads, and tail-loop parameter caching; narrow-first
callers remain skipped by `irbCallerFirstParamOk`. Instrument limits and
falsifier: Callgrind guest `Ir` includes process startup and input generation,
does not measure wall time, cache behavior, branch prediction, or RSS, and
Valgrind changes the execution environment; the falsifier is a repeat under the
recorded conditions showing any raw delta, any safe regression, any threshold
miss, non-identical runs, byte-unequal output, or fixed-point/engine/parity/
behavior failure.

## B/L counterfactual for waist-bulk-slice (STOP)

This section records the pre-code scratch counterfactual for the `waist-bulk-slice` charter. The counterfactual tests whether a general checked slice/range and bulk-operation mechanism reduces the combined self `Ir` of the named B rows by at least 25% (26,721,878 Ir of the 106,887,512 Ir baseline B total) on the three smallest-size safe rows. The result is below threshold (24.3846%, shortfall 657,772 Ir), so the charter decision rule stops the tier before repository code changes: no code, seed, stdlib, collections, workload, or test source changed; no tier row, benchmark record, or code PR was created. This branch carries this record only.

### Conditions and provenance

| item | value |
|---|---|
| repository commit | `af43aa1e97df66326b6ef7d30c3ebd80b3daa735` (merged main with PR #119) |
| parent tier | `waist-checked-range` at `0367fe361e921c28230de5dd38e41f7dd1232cc4` (seed 2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49`) |
| compiler | built from `current/frozen.clif` with `assembler/target/release/talma_assembler` (7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`); binary 645,848 bytes, sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c` |
| baseline build roots | `stdlib/lib`, `collections/lib` |
| counterfactual build roots | `/tmp/talma-bulk-slice-cf8/stdlib/lib`, `/tmp/talma-bulk-slice-cf8/collections/lib` (scratch copies) |
| rows measured | `json_filter 100000`, `expr_interp 500000`, `sort_map 200000` (safe profile), two Callgrind runs per side |
| normalized executable pathname | `/tmp/talma-bulk-slice-cf8/norm/workload` for every baseline and counterfactual run (baseline binaries were copied there one at a time) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no `RLIMIT_CPU` cap |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no` |
| host and session | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores; valgrind-3.28.1, callgrind_annotate-3.28.1, rustc 1.99.1, cc 15.2.1; session 2026-12-31 UTC |

Workload builds used the baseline compiler binary with `-I <stdlib-root> -I <collections-root> <safe-workload-source>`, then the assembler and `cc` under `ulimit -v 3906250` and `timeout 60`. Each binary was copied alone to `/tmp/talma-bulk-slice-cf8/norm/workload` and run twice with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet /tmp/talma-bulk-slice-cf8/norm/workload <arg>`, where `<arg>` is `100000` for `json_filter`, `500000` for `expr_interp`, and `200000` for `sort_map`. Baseline and counterfactual runs used this same pathname and commands. Baseline B row self counts match the `0367fe3` attribution exactly; the baseline `PROGRAM TOTALS` differ from the recorded `0367fe3` totals by +24, +24, and +24 Ir because the normalized pathname differs in length from `/tmp/talma-attr-o-split/norm/workload`.

### Counterfactual mechanism prototype

The scratch prototype at `/tmp/talma-bulk-slice-cf8` models one checked-range contract: validate one range once, then perform the bulk write or comparison inside the validated range without per-element guards.

- `collections/lib/std/buffer.talma` `bufSetRangeFrom`: guard order and trap conditions are unchanged (negative `dpos`/`spos`/`n`, start past length, remaining-length check, overlap only when the data pointers are equal, and the zero-length branch before `memcpy`). The different-buffer path branches on `mkBufferData dst == mkBufferData src` before computing overlap arithmetic and duplicates the unchanged zero-length/`memcpy` tail in both arms, so the different-buffer path avoids the overlap arithmetic without a merge block. `bufRangeEq`: guards and zero-length branch are unchanged; the comparison result is returned directly from `(icmpEq (memcmp ...) 0)`.
- `collections/lib/std/num.talma`: `numFormatI64` keeps the `pos < 0`, `pos > len`, and `width > len - pos` guards and selects the sign path first; after the width guard it reads `mkBufferData` once and writes `-` directly inside `[pos, pos + width)`. `numPutDigitsBack` receives the storage pointer and writes digits with `storeI8` inside the validated range, removing the per-digit `bufPutByte` index and value guards. The `INT64_MIN` path uses direct stores inside the validated 20-byte range. The parse entrypoints use a combined sign guard that includes the buffer length; this raises `numParseI64Trap` self by 3 Ir in each row.
- `collections/lib/std/scan.talma` and `stdlib/lib/std/view.talma` are scratch copies in the counterfactual tree. The three measured rows execute zero self Ir in `bufFindByte` or the view helpers, so these files contribute 0 Ir to the measured B rows and no delta to L; the measured reduction comes from `buffer.talma` and `num.talma`.

Semantics check on the scratch tree: all 78 fixtures in `tests/fixtures/checked-bulk/` and `tests/fixtures/views-bulk/` compiled, assembled, linked, and returned the expected codes (positive 0; traps 136; `trap_view_invalid_utf8`, `trap_view_continuation_start`, and `trap_view_truncated_tail` 137) with 0 failures under the baseline compiler and the scratch roots.

### B row self Ir: baseline and counterfactual

Both runs per side have identical totals and self rows; every parent/child and run-1/run-2 output hash is byte-equal. B sums the whole self rows of the named library functions; `bufFindByte` is 0 in all three rows.

| row | size | baseline B self Ir | counterfactual B self Ir | B reduction Ir | relative to baseline B |
|---|---:|---:|---:|---:|---:|
| `safe json_filter` | 100000 | 106,885,942 | 80,822,258 | 26,063,684 | 24.3852% |
| `safe expr_interp` | 500000 | 633 | 478 | 155 | 24.4866% |
| `safe sort_map` | 200000 | 937 | 670 | 267 | 28.4952% |
| **combined** | | **106,887,512** | **80,823,406** | **26,064,106** | **24.3846%** |

Per-row components:

| row | component | baseline self Ir | counterfactual self Ir | reduction Ir |
|---|---|---:|---:|---:|
| `safe json_filter` | `bufSetRangeFrom` | 31,500,000 | 24,500,000 | 7,000,000 |
| `safe json_filter` | `bufRangeEq` | 21,000,035 | 21,000,035 | 0 |
| `safe json_filter` | `bufFindByte` | 0 | 0 | 0 |
| `safe json_filter` | `numFormatI64` | 25,047,637 | 18,547,611 | 6,500,026 |
| `safe json_filter` | `numPutDigitsBack` | 29,338,071 | 16,774,410 | 12,563,661 |
| `safe json_filter` | `numParseMagGo` | 164 | 164 | 0 |
| `safe json_filter` | `numParseI64Trap` | 35 | 38 | -3 |
| `safe expr_interp` | `numFormatI64` | 116 | 90 | 26 |
| `safe expr_interp` | `numPutDigitsBack` | 318 | 186 | 132 |
| `safe expr_interp` | `numParseMagGo` | 164 | 164 | 0 |
| `safe expr_interp` | `numParseI64Trap` | 35 | 38 | -3 |
| `safe sort_map` | `numFormatI64` | 180 | 141 | 39 |
| `safe sort_map` | `numPutDigitsBack` | 558 | 327 | 231 |
| `safe sort_map` | `numParseMagGo` | 164 | 164 | 0 |
| `safe sort_map` | `numParseI64Trap` | 35 | 38 | -3 |

`json_filter` is the largest row contributor (26,063,684 of 26,064,106 Ir; 99.998%); `bufFindByte` and the view helpers execute 0 times in these rows.

### L rows and output parity

L sums workload-call external libc `memcpy`/`memcmp`/`memchr` self rows over the three rows and is recorded separately from B. L is unchanged between baseline and counterfactual.

| row | libc row | calls | baseline self Ir | counterfactual self Ir | notes |
|---|---|---:|---:|---:|---|
| `safe json_filter` | `__memcpy_avx_unaligned_erms` | 700,000 | 10,200,059 | 10,200,059 | called from `bufSetRangeFrom` |
| `safe json_filter` | `__memcmp_avx2_movbe` | 600,001 | 12,175,248 | 12,175,248 | called from `bufRangeEq` |
| `safe json_filter` | `memchr` | 0 | 0 | 0 | no `bufFindByte` calls in the three rows |
| `safe expr_interp` | workload-call libc rows | 0 | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self excluded |
| `safe sort_map` | workload-call libc rows | 0 | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self excluded |
| **L total** | | | **22,375,307** | **22,375,307** | reduction 0 |

Loader startup rows (37 `__memcpy_avx_unaligned_erms` self in `expr_interp` and `sort_map`, and 12 loader ifunc-resolution `memchr`/`memcpy` self in all rows) are outside workload-call L and are not counted in B or L.

| row | output sha256 (native, baseline run 1, baseline run 2, counterfactual run 1, counterfactual run 2) | baseline total Ir | counterfactual total Ir | total delta |
|---|---|---|---:|---:|---:|
| `safe json_filter` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 209,791,744 | 183,728,050 | -26,063,694 |
| `safe expr_interp` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | 209,154,701 | 209,154,536 | -165 |
| `safe sort_map` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | 171,620,381 | 171,620,104 | -277 |

### Decision arithmetic and STOP

| item | value |
|---|---:|
| baseline combined B self Ir | 106,887,512 |
| counterfactual combined B self Ir | 80,823,406 |
| combined B reduction | 26,064,106 |
| reduction as share of baseline B | 24.3846% |
| required reduction (25% threshold) | 26,721,878 |
| shortfall below threshold | 657,772 (2.4615% of threshold) |
| `json_filter` largest row contributor | 26,063,684 Ir |
| L reduction (disjoint, not counted in B) | 0 |
| combined residual safe gap | 277,849,837 Ir; reduction is 9.3806%, leaving 251,785,731 Ir |
| `json_filter` residual gap | 118,803,741 Ir; reduction is 21.9384%, leaving 92,740,057 Ir |

The general checked slice/range and bulk-operation prototype reduces the named B rows by 24.3846%, below the charter's 25% threshold, with two-run identity, byte-equal outputs, and disjoint unchanged L rows. Per the charter decision rule, this is a STOP-AND-SURFACE outcome: B is not confirmed as the chosen mechanism at the required threshold, no repository code changed, no code PR was opened, and scope was not widened.

Diagnostic variants not used as the decision prototype:

- A variant replacing the guard branches with sign-bit OR/shift checks over parameters and length fields raised `bufRangeEq` self 21,000,035 -> 24,000,040 and `numParseI64Trap` 35 -> 38 on `json_filter`; the x86 guard sequence became longer than the ordered comparison branches, so the variant was rejected.
- Splitting `numFormatI64` into positive/negative helper functions raised the measured format self rows because the wrapper and tail-call boundaries added instructions; the variant was rejected.
- A diagnostic variant that source-inlined the `numWidth` comparison tree into `numFormatI64` reduced `json_filter` `numFormatI64` self from 18,547,611 to 15,547,599 and would push the B reduction above the threshold. That change alters numeric width code placement and register pressure rather than the checked slice/range and bulk-operation contract, and general helper inlining is the blocked `waist-general-inline` item; it is recorded as a diagnostic upper bound and was not used to confirm B.

### Instrument limits and falsifier

Callgrind guest `Ir` includes process startup and input generation, changes the execution environment, and does not measure wall time, cache behavior, branch prediction, or RSS. Self rows exclude callees and include inlined accessors; whole-row B sums include non-guard work. Counterfactual source edits are diagnostic scratch copies, not official source. One host, one session, two runs per side, and one normalized pathname for every row. The falsifier for the STOP decision is a repeat under the recorded conditions that yields a general checked slice/range and bulk-operation mechanism reducing the named B rows by at least 26,721,878 Ir with `json_filter` the largest row contributor, two-run identity, byte-equal outputs, and L rows kept disjoint, or a recorded arithmetic or output mismatch in this table. The falsifier for the recorded counterfactual reduction is a repeat with different B row self sums, different output hashes, non-identical runs, a fixture return-code mismatch, or an L row difference.

## waist-bulk-slice tier outcome

Tier `waist-bulk-slice` landed the checked-range and bulk-operation contract in the typed core-IR pass above `cmp/emit` (`current/lib/cmp/bounds.talma`, applied after `irbLowerTrapChains` inside the existing top-level-guard activation branch) and replaced the interim per-digit `bufPutByte` guard path in `collections/lib/std/num.talma` with one width guard per range, one buffer data read, and direct `storeI8` writes inside the validated range plus the 20-byte minimum path. The pass implements structural rewrites for checked copy and checked compare only: copy overlap hoists base identity so the different-base path skips overlap arithmetic while the equal-base path keeps the overlap trap, zero-length branch, and `memcpy` order; compare equality lowers to a direct return with range guards and the zero-length branch before `memcmp`. The pass matches extern bulk symbols `memcpy` and `memcmp` by extern symbol identity (`memchr` is declared but unused), has no user function, module, or path recognizer, and adds no new primitive, intrinsic, or recognizer and no workload-specific helper. Checked scan, fold, and sort remain existing one-guard-per-range stdlib shapes preserved by the contract with no pass rewrite or firing claim; checked scan keeps guard-before-bulk order and the zero-length branch before `memchr` in `collections/lib/std/scan.talma`. The checked compare lowering fires direct-return CLIF in `bufRangeEq` and the checked compare fixture with 0 Ir reduction measured, accepted as measured; a future compare-specific tier must show a counterfactual reduction before claiming one. Named cleanup follow-up F096 records removal of the unused `wbsBiMemchr` constant and scan-recognition header comment in `current/lib/cmp/bounds.talma`. The earlier `waist-bulk-slice` STOP record above is retained with its +24 pathname correction; this charter accepted the measured general prototype as the confirmation gate with a predeclared 24% threshold of baseline combined B self `Ir` (25,653,003 Ir).

Measured safe smallest-size Callgrind preflight (parent `tier/waist-checked-range` at `0367fe3`, parent compiler built from `/tmp/talma-bulk-slice-parent/current/frozen.clif`, child compiler from `current/frozen.clif`; one normalized pathname `/tmp/wbs/preflight/norm/workload`, two runs per side, byte-equal parent/child outputs, caps and exact commands in `BENCHMARKS.md`):

| row | parent total Ir | child total Ir | delta Ir | relative | B self Ir parent | B self Ir child | B reduction Ir |
|---|---:|---:|---:|---:|---:|---:|---:|
| `safe json_filter` | 209,791,724 | 183,728,037 | -26,063,687 | -12.4236% | 106,885,942 | 80,822,255 | 26,063,687 |
| `safe expr_interp` | 209,154,681 | 209,154,523 | -158 | -0.0001% | 633 | 475 | 158 |
| `safe sort_map` | 171,620,361 | 171,620,091 | -270 | -0.0002% | 937 | 667 | 270 |
| **combined B** | | | | | **106,887,512** | **80,823,397** | **26,064,115 (24.3846%)** |

`json_filter` is the largest B row contributor (-26,063,687 of 26,064,115 Ir). The pass reduced `bufSetRangeFrom` 31,500,000 -> 24,500,000 Ir (-7,000,000); `numFormatI64` 25,047,637 -> 18,547,611 (-6,500,026); `numPutDigitsBack` 29,338,071 -> 16,774,410 (-12,563,661); `bufRangeEq` is unchanged at 21,000,035 Ir (0 reduction measured, no compare reduction claimed); `numParseMagGo` 164 and `numParseI64Trap` 35 are unchanged. L libc workload-call rows are unchanged: `__memcpy_avx_unaligned_erms` 10,200,059 and `__memcmp_avx2_movbe` 12,175,248 in safe `json_filter` (22,375,307 total), 0 in safe `expr_interp` and `sort_map`; loader startup rows are outside L. Raw preflight rows are delta 0. Fixed point is `clif_A == clif_B == clif_C == current/frozen.clif` (2,328,069 bytes, sha256 `901577e5a96e65aa29352fee7a2f5222ec1e16c598f2bd335405c6138a3adacb`), seven engine rows have delta 0 within the +0.10% allowance, and the quiet-host parent-mode N=9 workload session gives raw medians `literal_search` 0.096715 s, `dir_walk` 0.010266 s, `json_filter` 0.050697 s, `expr_interp` 0.081032 s, `sort_map` 0.174652 s and safe medians 0.037789 s, 0.010527 s, 0.125199 s, 0.098204 s, 0.311703 s; no target is marked `met`.

Instrument limits and falsifier: Callgrind guest `Ir` includes process startup and input generation, does not measure wall time, cache behavior, branch prediction, or RSS, and Valgrind changes the execution environment; self rows exclude callees and include inlined accessors, and whole-row B sums include non-guard work. The falsifier for the tier's B claim is a repeat under the recorded conditions yielding combined B reduction below 25,653,003 Ir, `json_filter` not the largest contributor, a `bufRangeEq` change claimed without measurement, non-identical runs, byte-unequal outputs, changed L rows, or a fixed-point/engine/parity/trap/canary/memcheck/interposer failure. F094 remains open with this before/after evidence; F095 is unchanged.

## Current attribution at 0367fe3 (tier waist-checked-range)

This section reports the corrected twelve-row attribution measured on `0367fe361e921c28230de5dd38e41f7dd1232cc4` (tier `waist-checked-range`) with the attribution-only O-component split. Repository source, seed, assembler, stdlib, collections, and workloads were unchanged. The measurement is diagnostic evidence, not a gate or timing threshold.

### Disposition and provenance

| item | value |
|---|---|
| repository commit | `0367fe361e921c28230de5dd38e41f7dd1232cc4` (tier `waist-checked-range`) |
| seed | `current/frozen.clif`, 2,287,169 bytes, sha256 `992442aa3835d07c56d04b76dfef9a2d774d506f4be57d6a645472e4e58f7d49` |
| compiler source | `current/src/compiler.talma`, sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| assembler | `assembler/target/release/talma_assembler`, 7,367,112 bytes, sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223` |
| compiler binary | 645,848 bytes, sha256 `42a682418a4184d200b9b5ad42c7e4179c32ff33217959bd4101291513db047c` |
| rows measured | twelve: safe and raw Talma plus safe Rust and raw Rust context for `json_filter 100000`, `expr_interp 500000`, `sort_map 200000` |
| reporting cut | symbol self share at least 5% of `PROGRAM TOTALS`, plus listed context rows and the separately measured libc `L` rows; inclusive rows overlap and are context only |
| source, seed, workload changes in the attribution measurement | none; scratch counterfactual copies were diagnostic only |
| decision-rule result | STOP-AND-SURFACE: measured component G 176,406,621 Ir (63.49% of the combined gap) is the largest measured component and passes the literal share thresholds, but the derived remainder A is negative (-89,498,941 Ir, -32.21%) and U = L + A is negative (-67,123,634 Ir, -24.16%), so the measured guard-removal, bulk-row, libc-row, and repr counters exceed the gap and do not form a disjoint partition; G is also a diagnostic guard-removal upper bound without trap semantics, and the charter's F095/engine-gate condition is not met by the recorded evidence: no recorded candidate addresses F095 within the seven-row +0.10% engine allowance (four general nested-activation candidates converged at fixed point and all seven engine rows failed the allowance). No code branch was selected and no code PR was opened. |

### Conditions and commands

| item | value |
|---|---|
| session date | 2026-12-31 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity |
| tool versions | rustc 1.99.1; valgrind-3.28.1; callgrind_annotate-3.28.1; cc (Solus) 15.2.1 20260604 |
| scratch directory | `/tmp/talma-attr-o-split` (ephemeral) |
| normalized executable pathname | `/tmp/talma-attr-o-split/norm/workload` (one pathname for every Callgrind run) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no `RLIMIT_CPU` cap |
| safe Talma build | `<compiler> -I stdlib/lib -I collections/lib <safe-workload-source>`; assemble and link with `cc` |
| raw Talma build | `<compiler> -I stdlib/lib <raw-workload-source>`; assemble and link with `cc` |
| safe/raw Rust build | `rustc -O` |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no`; inclusive rows from `--inclusive=yes`; call tree and counts from `--tree=calling --threshold=100` |

Compiler, assembler, and workload build commands:

```sh
ASM=assembler/target/release/talma_assembler
( ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif /tmp/talma-attr-o-split/compiler.o )
( ulimit -v 3906250; timeout 60 cc -o /tmp/talma-attr-o-split/compiler /tmp/talma-attr-o-split/compiler.o )
build_talma() { name=$1; src=$2; shift 2; \
  ( ulimit -v 3906250; timeout 60 /tmp/talma-attr-o-split/compiler "$@" "$src" > "/tmp/talma-attr-o-split/bin/$name.clif" ) && \
  ( ulimit -v 3906250; timeout 60 "$ASM" "/tmp/talma-attr-o-split/bin/$name.clif" "/tmp/talma-attr-o-split/bin/$name.o" ) && \
  ( ulimit -v 3906250; timeout 60 cc -o "/tmp/talma-attr-o-split/bin/$name" "/tmp/talma-attr-o-split/bin/$name.o" ); }
build_talma safe-json_filter benchmarks/workloads/json_filter/safe/json_filter.talma -I stdlib/lib -I collections/lib
build_talma raw-json_filter benchmarks/workloads/json_filter/json_filter.talma -I stdlib/lib
build_talma safe-expr_interp benchmarks/workloads/expr_interp/safe/expr_interp.talma -I stdlib/lib -I collections/lib
build_talma raw-expr_interp benchmarks/workloads/expr_interp/expr_interp.talma -I stdlib/lib
build_talma safe-sort_map benchmarks/workloads/sort_map/safe/sort_map.talma -I stdlib/lib -I collections/lib
build_talma raw-sort_map benchmarks/workloads/sort_map/sort_map.talma -I stdlib/lib
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/talma-attr-o-split/bin/safe-rs-json_filter benchmarks/workloads/json_filter/safe/json_filter.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/talma-attr-o-split/bin/raw-rs-json_filter benchmarks/workloads/json_filter/json_filter.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/talma-attr-o-split/bin/safe-rs-expr_interp benchmarks/workloads/expr_interp/safe/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/talma-attr-o-split/bin/raw-rs-expr_interp benchmarks/workloads/expr_interp/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/talma-attr-o-split/bin/safe-rs-sort_map benchmarks/workloads/sort_map/safe/sort_map.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o /tmp/talma-attr-o-split/bin/raw-rs-sort_map benchmarks/workloads/sort_map/sort_map.rs )
```

Callgrind commands, repeated for each of the twelve rows and two runs:

```sh
cp -p /tmp/talma-attr-o-split/bin/<row> /tmp/talma-attr-o-split/norm/workload
( ulimit -v 31250000; timeout 120 \
  valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-attr-o-split/cg/<row>-<run>.cg --quiet \
  /tmp/talma-attr-o-split/norm/workload <argv> > /tmp/talma-attr-o-split/out/<row>-<run>.out )
callgrind_annotate --threshold=100 --inclusive=no  /tmp/talma-attr-o-split/cg/<row>-<run>.cg
callgrind_annotate --threshold=100 --inclusive=yes /tmp/talma-attr-o-split/cg/<row>-<run>.cg
callgrind_annotate --tree=calling --threshold=100 /tmp/talma-attr-o-split/cg/<row>-<run>.cg
```

Args: `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. All twelve rows produced byte-equal native, run 1, and run 2 stdout and identical run 1/run 2 totals and self rows.

Counterfactual scratch builds reused the same compiler, assembler, `cc`, normalized pathname, caps, and Callgrind commands with scratch include roots or scratch workload paths:

```sh
build_cf() { name=$1; src=$2; shift 2; \
  ( ulimit -v 3906250; timeout 60 /tmp/talma-attr-o-split/compiler "$@" "$src" > "/tmp/talma-attr-o-split/cf/$name.clif" ) && \
  ( ulimit -v 3906250; timeout 60 "$ASM" "/tmp/talma-attr-o-split/cf/$name.clif" "/tmp/talma-attr-o-split/cf/$name.o" ) && \
  ( ulimit -v 3906250; timeout 60 cc -o "/tmp/talma-attr-o-split/cf/$name" "/tmp/talma-attr-o-split/cf/$name.o" ); }
build_cf <name> <scratch-workload-source> -I <scratch-stdlib>/lib -I <scratch-collections>/lib
```

Scratch counterfactual edits are listed with each component below. Each counterfactual produced byte-equal stdout to the baseline hash, identical run 1/run 2 totals and self rows, and a second Callgrind run under the same normalized pathname.

### Totals and output parity

| row | profile | size | Talma Ir | Rust Ir | Talma/Rust | Talma minus Rust | output sha256 |
|---|---|---:|---:|---:|---:|---:|---|
| `safe json_filter` | safe | 100000 | 209791720 | 90987979 | 2.3057x | 118803741 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `safe expr_interp` | safe | 500000 | 209154677 | 130992489 | 1.5967x | 78162188 | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `safe sort_map` | safe | 200000 | 171620357 | 90736449 | 1.8914x | 80883908 | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `raw json_filter` | raw | 100000 | 69659454 | 73011356 | 0.9541x | -3351902 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `raw expr_interp` | raw | 500000 | 127647166 | 102158951 | 1.2495x | 25488215 | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `raw sort_map` | raw | 200000 | 63530801 | 64755277 | 0.9811x | -1224476 | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

Combined residual safe gap: `118803741 + 78162188 + 80883908 = 277849837 Ir`. Raw rows are context: raw `json_filter` and raw `sort_map` are below raw Rust, and raw `expr_interp` trails raw Rust by 25,488,215 Ir. The three safe rows are all above their safe Rust peers. The three output hashes are byte-equal across all twelve rows and native/run-1/run-2 captures.

### Self rows at least 5% of row totals

| row | total Ir | symbol | self Ir | self share | calls and edges |
|---|---:|---|---:|---:|---|
| `safe json_filter` | 209791720 | `jRec` | 47875617 | 22.82% | called 100,000x from `jArrayGo`; calls `bufRangeEq` 600,000x (33,175,238 inclusive) and `jStrGo` 100,000x |
| `safe json_filter` | 209791720 | `bufSetRangeFrom` | 31500000 | 15.01% | called 700,000x from inlined `appFragGo`; calls `__memcpy_avx_unaligned_erms` 700,000x (10,200,059 inclusive) |
| `safe json_filter` | 209791720 | `numPutDigitsBack` | 29338071 | 13.98% | called 500,002x from `numFormatI64`; `bufPutByte` guards inlined |
| `safe json_filter` | 209791720 | `numFormatI64` | 25047637 | 11.94% | called 500,000x from `genGo`; calls `numPutDigitsBack` 500,002x (29,338,071 inclusive) |
| `safe json_filter` | 209791720 | `bufRangeEq` | 21000035 | 10.01% | called 600,001x from inlined `jExpect`; calls `__memcmp_avx2_movbe` 600,001x (12,175,248 inclusive) |
| `safe json_filter` | 209791720 | `jStrGo` | 15600000 | 7.44% | called 100,000x from `jRec` |
| `safe json_filter` | 209791720 | `genGo` | 14200017 | 6.77% | calls `numFormatI64` 500,000x and `bufSetRangeFrom` 700,000x |
| `safe json_filter` | 209791720 | `__memcmp_avx2_movbe` | 12175248 | 5.80% | libc; 600,001 calls |
| `safe expr_interp` | 209154677 | `execGo` | 156500028 | 74.83% | called 1x from `runAll`; no separate callee rows; checked `arrGet`/`arrPut` inlined; tail loop jump |
| `safe expr_interp` | 209154677 | `genGo` | 52500009 | 25.10% | called 1x from `runAll`; no separate callee rows; checked `arrPut` inlined |
| `safe sort_map` | 171620357 | `sortI64Sift` | 156166137 | 91.00% | called 199,999x from `sortI64Extract` and 100,000x from `sortI64Build`; tail loop jump |
| `safe sort_map` | 171620357 | `runAll` | 8200045 | 4.78% | context row below 5%; calls `sortI64` 1x |
| `safe sort_map` | 171620357 | `sortI64Extract` | 6199984 | 3.61% | context row; calls `sortI64Sift` 199,999x |
| `safe sort_map` | 171620357 | `sortI64Build` | 900019 | 0.52% | context row; calls `sortI64Sift` 100,000x |

Safe Rust rows: `json_filter` total 90,987,979, `json_filter::main` 90,662,532 (99.64%); `expr_interp` total 130,992,489, `expr_interp::main` 130,666,919 (99.75%); `sort_map` total 90,736,449, `sort_map::sift` 84,110,266 (92.70%) and `sort_map::main` 6,300,232 (6.94%). Raw Talma rows: `json_filter` total 69,659,454 with `jRec` 29,335,234 (42.11%), `appNum` 18,477,424 (26.53%), `jStrGo` 10,100,000 (14.50%), `genGo` 9,700,017 (13.92%); `expr_interp` total 127,647,166 with `execGo` 95,500,016 (74.82%), `genGroup` 25,000,000 (19.59%), `genGo` 7,000,021 (5.48%); `sort_map` total 63,530,801 with `extractGo` 54,166,539 (85.26%) and `main` 9,216,994 (14.51%). Raw Rust rows: `json_filter` total 73,011,356, `main` 72,688,189 (99.56%); `expr_interp` total 102,158,951, `main` 101,833,561 (99.68%); `sort_map` total 64,755,277, `main` 64,429,374 (99.50%).

### G (guard) inventory and correction

Emitted CLIF of the three safe programs has no remaining unlowered literal-136 `ior` disjunction trap guard in any hot function: every exit-136 trap branch reaching a hot function is either an ordered primitive-comparison branch or a single-comparison guard, and no `bor` value feeds a literal-136 trap branch. Table columns: exit-136 trap blocks in the function, `bor` instructions, unlowered literal-136 `ior` guards top-level/nested, and remaining non-guard `bor` use.

| row | hot function | exit-136 trap blocks | `bor` instructions | unlowered 136-ior top-level / nested | remaining `bor` use |
|---|---|---:|---:|---|---|
| `safe json_filter` | `bufSetRangeFrom` | 4 | 0 | 0 / 0 | none; three ordered `ior` chains plus one `iand` overlap guard (outside the `ior` class) |
| `safe json_filter` | `bufRangeEq` | 3 | 0 | 0 / 0 | none |
| `safe json_filter` | `numPutDigitsBack` | 4 | 0 | 0 / 0 | none; inlined `bufPutByte` index and value guards ordered |
| `safe json_filter` | `numFormatI64` | 45 | 0 | 0 / 0 | none |
| `safe json_filter` | `jStrGo` | 2 | 0 | 0 / 0 | none; inlined `bufByte` guard ordered |
| `safe json_filter` | `jRec`, `genGo`, `jArrayGo` | 0 | 0 | 0 / 0 | none |
| `safe expr_interp` | `execGo` | 11 | 1 | 0 / 0 | value-position `bor` in `binOp` `ior` expression, not a guard |
| `safe expr_interp` | `genGo` | 8 | 0 | 0 / 0 | none |
| `safe sort_map` | `sortI64Sift` | 2 | 0 | 0 / 0 | none |
| `safe sort_map` | `sortI64Extract` | 2 | 0 | 0 / 0 | none |
| `safe sort_map` | `sortI64Build`, `runAll` | 0 / 1 | 0 | 0 / 0 | none |

Activation reason: each of the three safe programs contains a definition body that is itself a literal-136 guard `TIf`, so `irbAnyTopGuard` is true. `irbLowerTrapChains` then calls `irbSplitDefns` over every definition body and lowers every matching literal-136 `ior` guard in place, including nested guards under `TLet`, `TIf` else arms, or successive `if` arms, into ordered primitive-comparison trap branches that share one trap block per guard. Non-matching `iand` overlap guards, single-comparison guards, and non-guard `ior` value expressions keep their original form.

Source-level inventory of literal-136 `ior` guard conditions in the hot stdlib/collections sources: `array.talma` `arrNew` (top-level), `arrGet`/`arrSet`/`arrPut` (top-level guards), four conditions; `buffer.talma` `bufNew` (top-level), `bufByte` (top-level), `bufSetByte`/`bufPutByte` outer index guard (top-level) and nested value-range guard (nested under the outer `if`), `bufSetRangeFrom`/`bufRangeEq` guard chains (nested under successive `if` else arms), twelve conditions; `scan.talma` `bufFindByte` range and byte guards (nested under `let`/`if`, not executed in these three rows), two conditions; `num.talma` `numParseI64Trap`/`numParseI64` range guards (nested under `let`/`if`, executed once per row), two conditions. These are source conditions that the `0367fe3` compiler lowers to ordered trap branches; the emitted-CLIF inventory above is the post-lowering result.

Source-split correction: a scratch copy of `stdlib/lib` and `collections/lib` at `/tmp/talma-attr-o-split/cf/gsrc` rewrote all twenty listed literal-136 `ior` guard conditions into ordered nested single-comparison `TIf` guards (42 single comparisons total: `array.talma` 4 guards/8 comparisons, `buffer.talma` 12 guard conditions/26 comparisons, `scan.talma` 2/4, `num.talma` 2/4) and left all other files and guards unchanged. The `0367fe3` compiler emitted non-identical CLIF for all three safe programs: baseline `ior` lowering shares one trap block per guard, while the source-split form emits a separate trap block per single comparison in the affected guard functions. With byte-equal output and two-run identity, the source-split totals changed by `json_filter -700001 Ir` (209,091,719), `expr_interp +10000007 Ir` (219,154,684), and `sort_map +3 Ir` (171,620,360). The source-split rewrite is therefore not CLIF-equivalent to the lowered form and is not the G decision counterfactual.

The old G source-split counterfactual measured only unlowered literal-136 `ior` guards in the sources/emitted code and therefore does not measure the Ir cost of already-lowered ordered primitive trap branches. The new G counterfactual below measures guard-removal on those already-lowered ordered branches in the three safe rows.

### G (guard) counterfactual

Kind: diagnostic source-level guard removal on the already-lowered ordered primitive trap branches outside the B library rows. In scratch copies at `/tmp/talma-attr-o-split/cf/g-removal`, the literal-136 `ior` guard wrappers in `collections/lib/std/array.talma` `arrNew`, `arrGet`, `arrSet`, and `arrPut` were removed by keeping their success bodies, and the literal-136 `ior` guard wrapper in `collections/lib/std/buffer.talma` `bufByte` was removed by keeping its success body; `bufPutByte`, `bufSetByte`, `bufSetRangeFrom`, `bufRangeEq`, `num.talma`, and `scan.talma` were left unchanged so that B-bucket rows keep their whole self Ir. The only B-bucket change is 31 Ir per row across the `numParseMagGo` (164 -> 134) and `numParseI64Trap` (35 -> 34) rows, 93 Ir total overlap with B.

| row | baseline Ir | guard-removal Ir | reduction Ir | relative to row | share of row gap | note |
|---|---:|---:|---:|---:|---:|---|
| `safe json_filter` | 209791720 | 195447815 | 14343905 | -6.84% | 12.07% | `jRec` 47,875,617 -> 39,131,759; `jStrGo` 15,600,000 -> 10,500,000; `jArrayGo` 2,700,018 -> 2,200,018; B rows unchanged apart from 31 Ir across `numParseMagGo`/`numParseI64Trap` |
| `safe expr_interp` | 209154677 | 138654615 | 70050062 | -33.71% | 90.20% | `execGo` 156,500,028 -> 106,000,018; `genGo` 52,500,009 -> 32,500,009 |
| `safe sort_map` | 171620357 | 80057703 | 91562654 | -53.35% | 113.20% | `sortI64Sift` 156,166,137 -> 69,803,505; `sortI64Extract` 6,199,984 -> 3,399,998; `runAll` 8,200,045 -> 5,800,044 |
| **combined** | **590566754** | **414160133** | **176406621** | **-29.87%** | **63.49% of combined gap** | |

The json/sort/expr reductions drop the counterfactual below the safe Rust peer on `expr_interp` and `sort_map`; the reduction exceeds the `sort_map` gap because guard removal also removes work that safe Rust performs. Guard removal is a diagnostic upper bound on guard-branch cost and does not preserve trap semantics for out-of-range inputs. A dominance-hoisting counterfactual that preserves trap semantics was not feasible within this attribution increment, so G is the guard-removal upper bound with that limit. For completeness, a full removal that also strips the guards inside all B-bucket buffer functions gave combined reduction 202,175,275 Ir (`json_filter` 40,112,186, `expr_interp` 70,500,200, `sort_map` 91,562,889) and reduced B-row self Ir by 35,521,621 Ir; that variant overlaps B and is not used in the component arithmetic.

### B (bulk) library rows and external libc rows

B is the sum of self `Ir` of the interim checked bulk/scan/format library rows over the three safe rows: `bufSetRangeFrom`, `bufRangeEq`, `bufFindByte`, `numFormatI64`, `numPutDigitsBack`, `numParseI64*` (`numParseI64Trap`, `numParseMagGo`), and related helper rows. External libc `memcpy`/`memcmp`/`memchr` rows are measured separately as L and are not counted as B.

| row | B self Ir | components |
|---|---:|---|
| `safe json_filter` | 106885942 | `bufSetRangeFrom` 31,500,000 + `numPutDigitsBack` 29,338,071 + `numFormatI64` 25,047,637 + `bufRangeEq` 21,000,035 + `numParseMagGo` 164 + `numParseI64Trap` 35; `bufFindByte` 0 |
| `safe expr_interp` | 633 | `numPutDigitsBack` 318 + `numParseMagGo` 164 + `numFormatI64` 116 + `numParseI64Trap` 35 |
| `safe sort_map` | 937 | `numPutDigitsBack` 558 + `numFormatI64` 180 + `numParseMagGo` 164 + `numParseI64Trap` 35 |
| **B total** | **106887512** | 38.4695% of the combined gap; 89.9685% of the `json_filter` gap |

### L (libc) external rows

L is the sum of self `Ir` of the external libc `memcpy`/`memcmp`/`memchr` rows executed by the workloads over the three safe rows. It is measured separately and is not part of B.

| row | libc row | self Ir | calls | notes |
|---|---|---:|---:|---|
| `safe json_filter` | `__memcpy_avx_unaligned_erms` | 10200059 | 700,000 | called from `bufSetRangeFrom` |
| `safe json_filter` | `__memcmp_avx2_movbe` | 12175248 | 600,001 | called from `bufRangeEq` |
| `safe json_filter` | `memchr` | 0 | 0 | no `bufFindByte` calls in the three rows |
| `safe expr_interp` | workload-call libc rows | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self is outside workload-call L |
| `safe sort_map` | workload-call libc rows | 0 | 0 | loader startup `__memcpy_avx_unaligned_erms` 37 self is outside workload-call L |
| **L total** | | **22375307** | | 8.05% of the combined gap |

The 0367fe3 record text listed `memcpy` as 10,200,259; the measured `__memcpy_avx_unaligned_erms` self Ir is 10,200,059, and `10,200,059 + 12,175,248 + 0 = 22,375,307` matches the recorded L total.

### R (representation/codegen) counterfactual

Refined scratch counterfactual at `/tmp/talma-attr-o-split/cf/r-refined`: `collections/lib/std/sort.talma` caches `Array` `len`/`data` in `sortI64SiftGo`/`sortI64BuildGo`/`sortI64ExtractGo` parameters and uses direct guarded `loadI64`/`storeI64`; safe `expr_interp.talma` caches `Array` `len`/`data` for `code` and `stk` in an `execGo` wrapper plus `execGoGo` helper and in `genGo` parameters with direct guarded `arrGetAt`/`arrPutAt`; safe `json_filter.talma` caches the `Buffer` `p` length/data once per `jRec` call as local lets, keeps `jRec` at five parameters, and passes the cached values to `jNumGo`/`jHex4`/`jStrGo` with direct guarded `loadI8`; `jArrayGo` is unchanged. Guards and trap exit 136 are retained at each direct access; outputs are byte-equal to baseline and two runs are identical.

| row | baseline Ir | counterfactual Ir | delta Ir | relative to row | share of row gap | mechanism self rows |
|---|---:|---:|---:|---:|---:|---|
| `safe json_filter` | 209791720 | 207418544 | -2373176 | -1.13% | 2.00% | `jRec` 47,875,617 -> 45,302,441; `jStrGo` 15,600,000 -> 14,600,000; `jArrayGo` 2,700,018 unchanged; B rows unchanged |
| `safe expr_interp` | 209154677 | 182154767 | -26999910 | -12.91% | 34.54% | `execGo` 156,500,028 -> `execGoGo` 137,500,028; `genGo` 52,500,009 -> 44,500,009 |
| `safe sort_map` | 171620357 | 139314105 | -32306252 | -18.82% | 39.94% | `sortI64Sift` 156,166,137 -> `sortI64SiftGo` 124,359,869; `sortI64Extract` 6,199,984 -> `sortI64ExtractGo` 5,599,989; `sortI64Build` 900,019 -> `sortI64BuildGo` 1,000,019; `runAll` unchanged |
| **combined** | **590566754** | **528887416** | **-61679338** | **-10.44%** | **22.20% of combined gap** | |

R is signed; a reduction is positive reduction, so all three rows contribute positive reductions here. The prior `json_filter` regression at 89c293a was +2,937,574 Ir with `jRec` 47,875,617 -> `jRecGo` 51,213,156 (+3,337,539). That prior variant grew the `jRec` tail helper from five to seven integer parameters (adding the cached `Buffer` length and data). On the recorded x86-64 System V ABI only six integer arguments fit in registers, so the extra parameters move to the stack and raise the helper's self Ir; the refined variant keeps `jRec` at five parameters with local `let` bindings and turns the row into a reduction of 2,373,176 Ir (`jRec` 45,302,441). This is a source-level hoisting diagnostic, not a compiler pass or official safe workload source; it bounds the repeated field-load/accessor component on the tested paths and says nothing about layout/width changes outside the counterfactual.

### Component table and derived remainder

Disjointness check: the four measured terms overlap mechanically and exceed the combined residual safe gap. B counts whole self rows; G guard removal removes guard-condition length loads that R also hoists; G and R reductions in `sort_map` and `expr_interp` remove work that safe Rust also performs, so their reductions exceed the row gap. The subtraction is recorded exactly as required; A is derived by subtraction, not a direct measurement, and is not called a measured component in decision arithmetic.

| row | safe gap Ir | G Ir | B Ir | R Ir | L Ir | A derived Ir | U = L + A Ir |
|---|---:|---:|---:|---:|---:|---:|---:|
| `safe json_filter` | 118803741 | 14343905 | 106885942 | 2373176 | 22375307 | -27174589 | -4799282 |
| `safe expr_interp` | 78162188 | 70500062 | 633 | 26999910 | 0 | -19338417 | -19338417 |
| `safe sort_map` | 80883908 | 91562654 | 937 | 32306252 | 0 | -42985935 | -42985935 |
| **combined** | **277849837** | **176406621** | **106887512** | **61679338** | **22375307** | **-89498941** | **-67123634** |

Exact combined subtraction: `G + B + R + L = 176406621 + 106887512 + 61679338 + 22375307 = 367348778`; `A = 277849837 - 367348778 = -89498941`; `U = L + A = 22375307 - 89498941 = -67123634`, equivalently `U = 277849837 - (176406621 + 106887512 + 61679338) = -67123634`. Combined shares of the combined gap: G 63.49%, B 38.47%, R 22.20%, L 8.05%, A -32.21%, U -24.16%; the signed shares sum to 100.00%. Per-row shares of row gap: `json_filter` G 12.07%, B 89.97%, R 2.00%, L 18.83%, A -22.87%, U -4.04%; `expr_interp` G 90.20%, B 0.00%, R 34.54%, L 0.00%, A -24.74%, U -24.74%; `sort_map` G 113.20%, B 0.00%, R 39.94%, L 0.00%, A -53.15%, U -53.15%.

### Decision-rule result

Measured components are G 176,406,621 (63.49% of the combined gap), B 106,887,512 (38.47%), R 61,679,338 (22.20%), and L 22,375,307 (8.05%). The largest measured component is G. Under the literal thresholds G is at least 30% of the combined gap (63.49%), is at least 30% of at least one safe row gap (`expr_interp` 90.20%, `sort_map` 113.20%; `json_filter` 12.07%), and U is negative (-24.16%, below 25%). The literal inequalities therefore point to G, but the measurement is inconclusive: the derived remainder A is negative (-32.21%) and the measured terms sum to 367,348,778 Ir against a 277,849,837 Ir gap, so G, B, R, and L do not partition the gap and the negative U is an overlap artifact rather than an unnamed remainder below the threshold. G is also a diagnostic guard-removal upper bound that does not preserve trap semantics; no dominance-hoisting counterfactual was measured. Mapping G to `waist-guard-lowering` requires a tier that addresses F095 (remove the per-program activation walk or retire the bounded class with recorded evidence) and passes the seven-row +0.10% engine allowance; that charter condition is not met by the recorded evidence: no recorded candidate addresses F095 within the allowance (four general nested-activation candidates converged at fixed point and all seven engine rows failed the allowance, best controlled-input +7,086,782 Ir / +0.1733%, minimum row +0.1284%), and retaining or widening `irbAnyTopGuard` is out of scope. STOP-AND-SURFACE with this table and counterfactual evidence: no branch was selected, no code PR was opened, and no code, seed, stdlib, collections, or workload source changed.

### Instrument limits and falsifiers

Callgrind guest `Ir` includes process startup and input generation, changes the execution environment, and does not measure wall time, cache behavior, branch prediction, or RSS. Function self rows exclude callees and mix guard branches, field loads, and inlined accessor code; inclusive rows overlap; symbol absence is an inlining limit rather than zero work; counterfactual scratch source changes are diagnostic and not official source. The normalized pathname is one scratch path; totals are not compared across different pathnames. One host, one session, two runs per row. B counts whole self rows of the named library functions, including their non-guard work; L counts workload-call external libc rows separately; G is a guard-removal upper bound that does not preserve trap semantics for out-of-range inputs; R is a source-level hoisting diagnostic whose `json_filter` result depends on helper arity and register pressure; A is derived by subtraction. The component terms overlap mechanically, as the negative derived A and U show; the table is a recorded counterfactual subtraction, not a disjoint partition of the gap.

Falsifiers for the corrected attribution claim: a repeat under the recorded conditions yields missing `PROGRAM TOTALS`, non-positive totals, run 1/run 2 total or self-row mismatch, Callgrind stdout mismatch with native stdout, a different row ordering, or a non-reproducible counterfactual delta; a hot function retains an unlowered literal-136 `ior` trap guard in emitted CLIF; the B row sum, L row sum, combined gap, or subtraction arithmetic fails; the source-split scratch rewrite does not change emitted CLIF or produces different per-row deltas; the refined R counterfactual fails byte-equal output or two-run identity, or its `json_filter` delta does not reproduce; or a fresh source/CLIF audit finds an omitted listed literal-136 `ior` guard. Falsifier for the STOP decision: a dominance-hoisting counterfactual that preserves trap semantics and byte-equal output gives a G component that, together with measured B, R, and L, yields a nonnegative derived A and U below 25% of the combined gap with a branch-mapped largest measured component, and the mapped branch tier addresses F095 while passing the seven-row +0.10% engine allowance.

## Current attribution at 46cc986 (tier views-bulk-api)

This section is historical evidence retained for the structural schema; the current attribution is the `0367fe3` section above.

This section reports the refreshed six-row attribution measured on parent `46cc986797c51cbf11926aa57a243f53bb9880a4` (tier `views-bulk-api`) before tier `waist-checked-range`. It replaces the `799af19` section below, which remains as historical evidence. The measurement is diagnostic evidence for the ordered primitive trap-chain tier, not a gate or timing threshold.

### Disposition and provenance

| item | value |
|---|---|
| repository commit | `46cc986797c51cbf11926aa57a243f53bb9880a4` (tier `views-bulk-api`) |
| seed | `current/frozen.clif`, 2,257,284 bytes, sha256 `e3fb11831b1fe1cb2a83cbec9e3117b60c699acfbd734c0823c7601f1c5ca992` |
| compiler source | `current/src/compiler.talma`, sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` |
| compiler source, assembler source, and seed identity | byte-identical to tier `waist-checked-inline` (`339c24cf`) |
| rows measured | six: `safe json_filter`, `safe expr_interp`, `safe sort_map`, `raw json_filter`, `raw expr_interp`, `raw sort_map` |
| reporting cut | symbol self share at least 5% of `PROGRAM TOTALS`, plus listed context rows; inclusive rows overlap and are context only |
| source, seed, workload changes in the attribution measurement | none; scratch counterfactual source copies were diagnostic only |

### Conditions and commands

| item | value |
|---|---|
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity |
| tool versions | rustc 1.99.1; valgrind-3.28.1; callgrind_annotate-3.28.1 |
| scratch directory | `/tmp/talma-attr-preflight-H0EHXN` (ephemeral) |
| normalized executable pathname | `/tmp/talma-attr-preflight-H0EHXN/norm/workload` (one pathname for every Callgrind run) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no `RLIMIT_CPU` cap |
| safe Talma build | `<compiler> -I stdlib/lib -I collections/lib <safe-workload-source>`; assemble and link with `cc` |
| raw Talma build | `<compiler> -I stdlib/lib <raw-workload-source>`; assemble and link with `cc` |
| safe/raw Rust build | `rustc -O` |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no`; inclusive rows from `--inclusive=yes`; call tree and counts from `--tree=calling --threshold=100` |

Build commands used parent seed `current/frozen.clif` at `46cc986`; raw and safe Talma binaries were built with the same include roots and flags for every row. Callgrind commands, repeated for each of the twelve row/side combinations and two runs:

```sh
cp -p /tmp/talma-attr-preflight-H0EHXN/bin/<row> /tmp/talma-attr-preflight-H0EHXN/norm/workload
( ulimit -v 31250000; timeout 120 \
  valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-attr-preflight-H0EHXN/cg/<row>-<run>.cg --quiet \
  /tmp/talma-attr-preflight-H0EHXN/norm/workload <argv> > /tmp/talma-attr-preflight-H0EHXN/out/<row>-<run>.out )
callgrind_annotate --threshold=100 --inclusive=no /tmp/talma-attr-preflight-H0EHXN/cg/<row>-<run>.cg
```

Args: `json_filter 100000`, `expr_interp 500000`, `sort_map 200000`. `literal_search` and `dir_walk` were not part of this six-row attribution refresh. Outputs matched native stdout and each other byte-for-byte; run 1 and run 2 totals and self rows were equal on all twelve rows. Output parity hashes are recorded in the table below.

### Totals and output parity

| row | profile | size | Talma Ir | Rust Ir | Talma/Rust | Talma minus Rust |
|---|---|---:|---:|---:|---:|---:|
| `safe json_filter` | safe | 100000 | 239271135 | 90988350 | 2.6297x | 148282785 |
| `safe expr_interp` | safe | 500000 | 252154829 | 130992860 | 1.9250x | 121161969 |
| `safe sort_map` | safe | 200000 | 212541250 | 90736820 | 2.3424x | 121804430 |
| `raw json_filter` | raw | 100000 | 69659468 | 73011543 | 0.9541x | -3352075 |
| `raw expr_interp` | raw | 500000 | 127647180 | 102159322 | 1.2495x | 25487858 |
| `raw sort_map` | raw | 200000 | 63530815 | 64755648 | 0.9811x | -1224833 |

| row | Talma stdout sha256 | Rust stdout sha256 |
|---|---|---|
| `safe json_filter` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `safe expr_interp` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `safe sort_map` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |
| `raw json_filter` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| `raw expr_interp` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` |
| `raw sort_map` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` |

The raw Talma/Rust ratios are 0.9541x on `json_filter`, 1.2495x on `expr_interp`, and 0.9811x on `sort_map`; the safe rows are all above 1.9x. The two raw rows below 1.0x and the raw `json_filter`/`sort_map` ordering rule out an algorithm-only cause for the safe gaps.

### Self rows

| row | total Ir | symbol | self Ir | self share | calls and edges |
|---|---:|---|---:|---:|---|
| `safe json_filter` | 239271135 | `jRec` | 52202046 | 21.82% | calls `bufRangeEq` 600,000x, `jStrGo` 100,000x; `jExpect`/`jNumGo` inlined |
| `safe json_filter` | 239271135 | `bufSetRangeFrom` | 37800000 | 15.80% | called 700,000x from inlined `appFragGo`; calls `__memcpy_avx_unaligned_erms` 700,000x (10,200,059) |
| `safe json_filter` | 239271135 | `numPutDigitsBack` | 36190977 | 15.13% | called 500,002x from `numFormatI64`; `bufPutByte` guards inlined |
| `safe json_filter` | 239271135 | `numFormatI64` | 27047645 | 11.30% | called 500,000x from `genGo` |
| `safe json_filter` | 239271135 | `bufRangeEq` | 27000045 | 11.28% | called 600,000x from inlined `jExpect`; calls `__memcmp_avx2_movbe` 600,001x (12,175,248) |
| `safe json_filter` | 239271135 | `jStrGo` | 18900000 | 7.90% | called 100,000x from `jRec` |
| `safe json_filter` | 239271135 | `genGo` | 14600014 | 6.10% | calls `numFormatI64` 500,000x and `bufSetRangeFrom` 700,000x |
| `safe json_filter` | 239271135 | `__memcmp_avx2_movbe` | 12175248 | 5.09% | libc |
| `safe json_filter` | 239271135 | `__memcpy_avx_unaligned_erms` | 10200059 | 4.26% | libc |
| `safe json_filter` | 239271135 | `jArrayGo` | 3000018 | 1.25% | calls `jRec` 100,000x |
| `safe expr_interp` | 252154829 | `execGo` | 187500038 | 74.36% | no separate callee rows; checked `arrGet`/`arrPut` inlined; tail loop jump |
| `safe expr_interp` | 252154829 | `genGo` | 64500013 | 25.58% | no separate callee rows; checked `arrPut` inlined |
| `safe sort_map` | 212541250 | `sortI64Sift` | 194886839 | 91.69% | no separate callee rows; checked `arrGet`/`arrSet`/`sortSetSlot` inlined; tail recursion emitted as loop jump |
| `safe sort_map` | 212541250 | `runAll` | 9400045 | 4.42% | - |
| `safe sort_map` | 212541250 | `sortI64Extract` | 7199979 | 3.39% | calls `sortI64Sift` 199,999x |
| `safe sort_map` | 212541250 | `sortI64Build` | 900019 | 0.42% | calls `sortI64Sift` 100,000x |

| safe Rust row | total Ir | symbol | self Ir | self share |
|---|---:|---|---:|---:|
| `safe json_filter` | 90988350 | `json_filter::main` | 90662532 | 99.64% |
| `safe expr_interp` | 130992860 | `expr_interp::main` | 130666919 | 99.75% |
| `safe sort_map` | 90736820 | `sort_map::sift` | 84110266 | 92.70% |
| `safe sort_map` | 90736820 | `sort_map::main` | 6300232 | 6.94% |

| raw Talma row | total Ir | symbol | self Ir | self share |
|---|---:|---|---:|---:|
| `raw json_filter` | 69659468 | `jRec` | 29335234 | 42.11% |
| `raw json_filter` | 69659468 | `appNum` | 18477424 | 26.53% |
| `raw json_filter` | 69659468 | `jStrGo` | 10100000 | 14.50% |
| `raw json_filter` | 69659468 | `genGo` | 9700017 | 13.92% |
| `raw json_filter` | 69659468 | `jArrayGo` | 1900014 | 2.73% |
| `raw expr_interp` | 127647180 | `execGo` | 95500016 | 74.82% |
| `raw expr_interp` | 127647180 | `genGroup` | 25000000 | 19.59% |
| `raw expr_interp` | 127647180 | `genGo` | 7000021 | 5.48% |
| `raw sort_map` | 63530815 | `extractGo` | 54166539 | 85.26% |
| `raw sort_map` | 63530815 | `main` | 9216994 | 14.51% |

### Counterfactual guard evidence

Scratch copies only; byte-equal outputs; two-run identical; no repository source change. Removing array guards in a scratch `collections/lib/std/array.talma` copy (`arrGet`/`arrSet`/`arrPut`) is the guard-removal arm; splitting each `ior(icmpLt i 0, icmpGe i len)` guard in that copy is the source-split arm. For `json_filter`, the guard-removal copy removed guard branches in `bufByte`, `bufPutByte`, `bufSetRangeFrom`, and `bufRangeEq`, keeping `memcpy`/`memcmp` and `numFormatI64` guards; the source-split copy split the same disjunction guards into ordered nested trap branches.

| row | parent total Ir | safe Rust Ir | gap Ir | guard-removal total Ir | guard-removal delta Ir | guard-removal delta percent | split total Ir | split delta Ir | split delta percent | split gap reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `safe sort_map` | 212541250 | 90736820 | 121804430 | 80057934 | -132483316 | -62.33% | 171620553 | -40920697 | -19.25% | 33.60% |
| `safe expr_interp` | 252154829 | 130992860 | 121161969 | 138654792 | -113500037 | -45.01% | 219154816 | -33000013 | -13.09% | 27.24% |
| `safe json_filter` | 239271135 | 90988350 | 148282785 | 173970599 | -65300536 | -27.29% | 209091750 | -30179385 | -12.61% | 20.35% |

| row | component | component Ir | row total Ir | gap Ir | share of row | share of gap |
|---|---|---:|---:|---:|---:|---:|
| `safe json_filter` | checked bulk copy/compare rows | 87175352 | 239271135 | 148282785 | 36.43% | 58.79% |
| `safe json_filter` | number formatting rows | 63238622 | 239271135 | 148282785 | 26.43% | 42.65% |

On `safe sort_map`, `sortI64Sift` self is 194,886,839 Ir (91.69% of the row), the gap to safe Rust `sift` is 110,776,573 Ir (91.0% of the total gap), and raw Talma is below raw Rust by 1,224,833 Ir, so the heapsort algorithm is not the cause. Disassembly of `sortI64Sift` shows six two-sided signed guard sequences per sift iteration plus repeated length/data field loads. Removing array guards drops total Ir to 80,057,934 (-132,483,316, -62.33%), below safe Rust by 10,677,886; splitting the guard disjunctions drops total Ir to 171,620,553 (-40,920,697, -19.25%), reducing the gap by 33.60%.

On `safe expr_interp`, `execGo` self 187,500,038 plus `genGo` self 64,500,013 is 99.94% of the row; raw Talma trails raw Rust by 25,487,858 and safe Talma pays +124,506,649 over raw Talma. Disassembly of `execGo` shows a two-sided checked guard and length/data reload at each array access. Removing array guards drops total Ir to 138,654,792 (-113,500,037, -45.01%), leaving 7,661,932 above safe Rust; splitting the guard disjunctions drops total Ir to 219,154,816 (-33,000,013, -13.09%), reducing the gap by 27.24%.

On `safe json_filter`, raw Talma is below raw Rust by 3,352,075, so the gap is safety overhead. Checked bulk copy/compare rows sum to 87,175,352 Ir (36.43% of the row, 58.79% of the gap: `bufSetRangeFrom` 37,800,000 + `__memcpy` 10,200,059 + `bufRangeEq` 27,000,045 + `__memcmp` 12,175,248). Number formatting rows sum to 63,238,622 Ir (26.43% of the row, 42.65% of the gap: `numFormatI64` 27,047,645 + `numPutDigitsBack` 36,190,977). Removing guards in the four buffer/bulk functions drops total Ir to 173,970,599 (-65,300,536, -27.29%), leaving 82,982,249 above safe Rust; splitting the same disjunction guards drops total Ir to 209,091,750 (-30,179,385, -12.61%), reducing the gap by 20.35%. RC/ownership and allocation rows are absent from the 5% self cut (drop rows are 0.01% or less; no hot `malloc`/`free` rows).

### Assertion-correction provenance

The lowering applies to the injected string-prelude guard in `talmaStrCopy` because that function's definition body is itself a top-level literal-136 guard `TIf`; `tw3_shape_temp` child CLIF differs from the immediate parent only in that prelude function, and the architect-authorized provenance correction keeps marker and output-parity assertions, requires function-level identity for every other function, and verifies the ordered primitive signed-comparison trap chain inside `talmaStrCopy`. The checked-bulk and views-bulk guard-removal arms update measured bulk-path guard counts from 4 to 8 (`bufSetRangeFrom`) and from 4 to 6 (`bufFindByte`) and assert mutant counts strictly below both the positive count and updated threshold. The activation class is bounded: nested-only literal-136 disjunction guards under a `TLet` or other term keep the combined `bor` guard (F095).

The same shared prelude transition helper also covers `tests/legacy.py` U9 `view_only.talma`, where the view prelude co-injects `talmaStrCopy`; `view_nontrigger.talma` remains byte-identical and U9 behavior/output and injection-fault checks are unchanged.

### Instrument limits and falsifiers

Callgrind guest `Ir` includes process startup and input generation, changes the execution environment, and does not measure wall time, cache behavior, branch prediction, or RSS. Function-level self rows exclude callees and mix guard branches, field reloads, and inlined accessor code; inclusive rows overlap; symbol absence is an inlining limit rather than zero work; counterfactual scratch source changes are diagnostic and not official source.

Falsifiers for the attribution claim: a repeat under the recorded conditions yields different row ordering or non-reproducible counterfactual reductions; guard removal changes output or fails parity; raw Talma and raw Rust differ by more than 5% on `sort_map`/`json_filter`; or a hot RC/drop/allocation row reaches the 5% self cut. The remaining uncertainty is the internal split among guard branches, field reloads, and out-of-line call overhead inside mixed self rows, plus `json_filter`'s residual formatting and libc-call cost; testing that split requires a bounded guard-removal or disassembly-count variant with byte-equal output and this attribution re-run.

## Historical attribution at 799af19 (tier ir-bounds-inline)

This section reports the mandatory attribution refresh measured before designing tier `ir-bounds-inline`. It is a diagnostic and documentation increment: it changes no compiler, assembler, runtime, stdlib, collections, workload, peer, seed, or gate source, adds no tier tag or `TIERS.md` row by itself, and adds no timing threshold or CI assertion. The pre-#112 `f8620fe` tables below are historical and superseded by this section.

### Disposition and provenance

| item | value |
|---|---|
| repository commit | `799af19986e97d900b5995a2db81b9e00e0e855d` (PR #114, tier `borrow-cleanup`) |
| seed | `current/frozen.clif`, 1,951,735 bytes, sha256 `a03fb79e592553e3adf422f5b473aa3c5f206948d4bfce77db2cd9355c600836` |
| compiler source | `current/src/compiler.talma`, sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| compiler object | 811,208 bytes, sha256 `65d3cde019ae6d0d3574f64a588a064efce8949389d6595f2f8b149c3050d2dc` |
| compiler binary | 559,056 bytes, sha256 `ae0f7c5d109c9dad52ce30327d265691e1e7673d3364534eb32a923e8d0e1cf0` |
| assembler binary | 7,364,064 bytes, sha256 `4ca3657a4c8034092c80ca3dafe9ff5073dd6e9911aea19e4c4983239e215f55` |
| stdlib tree sha256 | `420acc52e3917bc191347669460226918fe27c2012ca197a538bd1f0b51770da` (workload-runner tree format over `stdlib/lib`) |
| collections tree sha256 | `13ac4fa66808139b5dce1a8e3eefd0a5842073fd64e502f894f5e873a6457a99` (workload-runner tree format over `collections/lib`) |
| rows measured | six: `safe-literal`, `safe-json`, `safe-expr`, `raw-literal`, `raw-json`, `raw-expr` |
| reporting cut | symbol self share at least 5% of `PROGRAM TOTALS`, plus callee/caller rows at least 1% needed to explain a mechanism; this cut is a reporting convention, not a gate |
| grouping and share rule | disjoint self `Ir` when rows isolate the mechanism; safe/raw total gap as an upper bound when rows do not isolate it; inclusive rows are context only and are not used as mechanism shares when they include non-mechanism work |
| source, seed, workload changes | none |
| tier tag or ledger row | none for this diagnostic section |

### Conditions and commands

| item | value |
|---|---|
| session date | 2026-12-31 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity |
| Valgrind tools | `valgrind-3.28.1`; `callgrind_annotate-3.28.1` |
| scratch directory | `/tmp/talma-ir-bounds-prof-LPvoCy` (ephemeral) |
| normalized executable pathname | `/tmp/talma-ir-bounds-prof-LPvoCy/norm/workload` (one pathname for every Callgrind run) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no `RLIMIT_CPU` cap |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no`; inclusive rows from `--inclusive=yes`; call tree and counts from `--tree=calling --threshold=100` |

Baseline and build commands:

```sh
cd /home/hakim/Projects/talma-public
git rev-parse HEAD
git status --short
sha256sum current/frozen.clif current/src/compiler.talma
cargo build --release --locked --manifest-path assembler/Cargo.toml
ASM=assembler/target/release/talma_assembler
( ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif /tmp/talma-ir-bounds-prof-LPvoCy/compiler.o )
( ulimit -v 3906250; timeout 60 cc -o /tmp/talma-ir-bounds-prof-LPvoCy/compiler /tmp/talma-ir-bounds-prof-LPvoCy/compiler.o )
```

Workload build commands (raw used `-I stdlib/lib`; safe used `-I stdlib/lib -I collections/lib`):

```sh
build() { name=$1; src=$2; shift 2; \
  ( ulimit -v 3906250; timeout 60 /tmp/talma-ir-bounds-prof-LPvoCy/compiler "$@" "$src" > "/tmp/talma-ir-bounds-prof-LPvoCy/bin/$name.clif" ) && \
  ( ulimit -v 3906250; timeout 60 "$ASM" "/tmp/talma-ir-bounds-prof-LPvoCy/bin/$name.clif" "/tmp/talma-ir-bounds-prof-LPvoCy/bin/$name.o" ) && \
  ( ulimit -v 3906250; timeout 60 cc -o "/tmp/talma-ir-bounds-prof-LPvoCy/bin/$name" "/tmp/talma-ir-bounds-prof-LPvoCy/bin/$name.o" ); }
build safe-literal benchmarks/workloads/literal_search/safe/literal_search.talma -I stdlib/lib -I collections/lib
build safe-json benchmarks/workloads/json_filter/safe/json_filter.talma -I stdlib/lib -I collections/lib
build safe-expr benchmarks/workloads/expr_interp/safe/expr_interp.talma -I stdlib/lib -I collections/lib
build raw-literal benchmarks/workloads/literal_search/literal_search.talma -I stdlib/lib
build raw-json benchmarks/workloads/json_filter/json_filter.talma -I stdlib/lib
build raw-expr benchmarks/workloads/expr_interp/expr_interp.talma -I stdlib/lib
```

Callgrind and annotation commands, repeated for each of the six rows and two runs:

```sh
cp -p "/tmp/talma-ir-bounds-prof-LPvoCy/bin/<row>" /tmp/talma-ir-bounds-prof-LPvoCy/norm/workload
( ulimit -v 31250000; timeout 120 \
  valgrind --tool=callgrind --callgrind-out-file="/tmp/talma-ir-bounds-prof-LPvoCy/cg/<row>-<run>.cg" --quiet \
  /tmp/talma-ir-bounds-prof-LPvoCy/norm/workload <argv> > "/tmp/talma-ir-bounds-prof-LPvoCy/out/<row>-<run>.out" )
callgrind_annotate --threshold=100 --inclusive=no  /tmp/talma-ir-bounds-prof-LPvoCy/cg/<row>-<run>.cg
callgrind_annotate --threshold=100 --inclusive=yes /tmp/talma-ir-bounds-prof-LPvoCy/cg/<row>-<run>.cg
callgrind_annotate --tree=calling --threshold=100 /tmp/talma-ir-bounds-prof-LPvoCy/cg/<row>-<run>.cg
```

Args: `safe-literal`/`raw-literal` `16000000`; `safe-json`/`raw-json` `100000`; `safe-expr`/`raw-expr` `500000`.

### Artifact and source identities

| row | Talma source | source sha256 | CLIF bytes / sha256 | binary bytes / sha256 |
|---|---|---|---:|---|
| `safe-literal` | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4011f9845b6da3b494411f51263664de5d7751898bf8345771a13411e4c6ed5d` | 132,228 / `d892284886cf47443008044a62712d2dc71aa6566e29581efd8ec761c55d5726` | 50,920 / `72fcd58f2da3e57556c33e727f5d9e7c0bc492eea9c1349b697f1329b913fb3f` |
| `safe-json` | `benchmarks/workloads/json_filter/safe/json_filter.talma` | `5babfdfdb62276fe8b9c18a66ef3db635c1d27f010086747f032a57b5a512dc5` | 136,913 / `c73d859ade55e1c0fd44d695814ade2d43d39338e8fb306d6edec4a0fde72dbd` | 51,096 / `29c05db65606aadc3859b6e8b935e4e80518242d7bf534cd8c88b39024928e41` |
| `safe-expr` | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `0806f85527eb5e8380373f843e5066325b6a121bd34c67c03a674aab6e695eb8` | 129,913 / `4b663c993d64bd414d28fe7ce79e140a86872242ebcad056aa2a556806bc55fc` | 46,560 / `ccea032f1df117a364e83dfd837c44ef3622bf6d8afea2ebec9edf8c33eb70c1` |
| `raw-literal` | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` | 36,971 / `657298c625c6640c27b4dce405c29f495448bcdda2ab87babfde17a5eb428892` | 23,720 / `e5c1ec256fd1bed820b8a5bd5ff3fdaa056e16d6a9fccaf01d88380fdc7ba9c0` |
| `raw-json` | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` | 68,782 / `ae6a6226fd4e47b4880abc8de34c2548bc39671cce4949914369f2695fdc256a` | 28,696 / `e5b84452fda684fcbbc449f238879025f4f971864b56e4027685f300115506f0` |
| `raw-expr` | `benchmarks/workloads/expr_interp/expr_interp.talma` | `1d150244444e6ed033b5c99de5e9daf61b3fbcad1e5e6341c3617a42ba6e2c5e` | 38,863 / `41748b5527893613e0cf634770b2567ec989b9e7bc92e997f22f5538661e73cf` | 23,560 / `2db7b63dd5ac325e4855c775e76f0ae1a056e86a99cc17f580592584d7e12459` |

### Output parity and repeat evidence

Native stdout was captured with the same caps and matched every Callgrind stdout byte-for-byte. For each row, run 1 and run 2 have equal `PROGRAM TOTALS`, equal self rows, and equal inclusive rows; the annotation files differ only in the header profile pathname and PID line.

| row | argv | stdout bytes / sha256 | run 1 total `Ir` | run 2 total `Ir` | repeat status | recorded baseline preflight | difference from baseline |
|---|---:|---|---:|---:|---|---:|---:|
| `safe-literal` | `16000000` | 30 / `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | 503,752,816 | 503,752,816 | equal totals, self rows, inclusive rows | 503,752,835 | -19 |
| `safe-json` | `100000` | 10 / `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 265,224,726 | 265,224,726 | equal totals, self rows, inclusive rows | 265,224,717 | +9 |
| `safe-expr` | `500000` | 14 / `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | 264,654,850 | 264,654,850 | equal totals, self rows, inclusive rows | 264,654,841 | +9 |
| `raw-literal` | `16000000` | 30 / `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | 198,463,911 | 198,463,911 | equal totals, self rows, inclusive rows | 198,463,930 | -19 |
| `raw-json` | `100000` | 10 / `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | 69,659,468 | 69,659,468 | equal totals, self rows, inclusive rows | 69,659,459 | +9 |
| `raw-expr` | `500000` | 14 / `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | 127,647,180 | 127,647,180 | equal totals, self rows, inclusive rows | 127,647,171 | +9 |

The refreshed totals reconcile with the recorded `borrow-cleanup` preflight to within 19 `Ir` on all six rows, and all six output hashes equal the recorded hashes. The residual offset is consistent with the changed normalized pathname and environment string lengths; attribution of each individual offset remains a hypothesis because the earlier run did not record its full environment string block.

### Safe/raw gaps

| workload pair | safe total `Ir` | raw total `Ir` | safe minus raw `Ir` | gap as share of safe total |
|---|---:|---:|---:|---:|
| `literal_search` | 503,752,816 | 198,463,911 | 305,288,905 | 60.60% |
| `json_filter` | 265,224,726 | 69,659,468 | 195,565,258 | 73.74% |
| `expr_interp` | 264,654,850 | 127,647,180 | 137,007,670 | 51.77% |

### Per-symbol rows

All numbers come from run 1; run 2 produced identical self, inclusive, and call-tree rows. Self and inclusive columns are measured `Ir` values and shares; inclusive rows overlap and are not summed. The cut is symbol self share at least 5%, plus callee/caller rows at least 1% needed to explain a mechanism.

#### `safe-literal` (503,752,816 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$literal_5fsearch$$matchAt` | 288,902,295 | 57.35% | 288,902,295 | 57.35% | called 15,999,995x from `scanGo` carrying 288,902,295 inclusive; `bufByte` is inlined into `matchAt` by the assembler inliner in the baseline build |
| `D$$literal_5fsearch$$scanGo` | 208,093,730 | 41.31% | 496,996,025 | 98.66% | called 1x from `runScan`; calls `matchAt` 15,999,995x (288,902,295); inclusive includes scan-loop self plus `matchAt` self |

Below the 5% cut, `__memcpy_avx_unaligned_erms` self is 4,378,149 (0.87%) and `main` self is 30 (0.00%, inclusive 503,603,173, 99.97%). The disjoint `matchAt` self share is 57.35%; the safe/raw total gap upper bound is 60.60%. The split of `matchAt` self among call overhead, six inlined `bufByte` guards, six byte loads, and Buffer field reads is a hypothesis because function rows do not separate them; test: a bounded guard-removal or forced-matchAt-inline variant with byte-equal output and this attribution re-run.

#### `safe-json` (265,224,726 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$json_5ffilter$$jRec` | 43,855,299 | 16.54% | 120,530,537 | 45.44% | called 100,000x from `jArrayGo`; calls `jExpect` 600,000x (57,775,238) and `jStrGo` 100,000x (18,900,000) |
| `D$$std_2fbuffer$$bufSetRangeFrom` | 37,800,000 | 14.25% | 48,000,000 | 18.10% | called 700,000x from `appFragGo`; calls `__memcpy_avx_unaligned_erms` 700,000x (10,200,000) |
| `D$$json_5ffilter$$putDigits` | 36,190,977 | 13.65% | 36,190,977 | 13.65% | called 500,000x from `putNumAt` and 2x from `fmtNum` |
| `D$$std_2fbuffer$$bufRangeEq` | 27,000,045 | 10.18% | 39,175,293 | 14.77% | called 600,001x from `jExpect`; calls `__memcmp_avx2_movbe` 600,001x (12,175,248) |
| `D$$json_5ffilter$$jStrGo` | 18,900,000 | 7.13% | 18,900,000 | 7.13% | called 100,000x from `jRec` |
| `D$$json_5ffilter$$jExpect` | 18,600,031 | 7.01% | 57,775,324 | 21.78% | called 600,000x from `jRec` and 1x from `runAll`; calls `bufRangeEq` 600,001x (39,175,293) |
| `D$$json_5ffilter$$appFragGo` | 15,400,000 | 5.81% | 63,400,000 | 23.90% | called 700,000x from `genGo`; calls `bufSetRangeFrom` 700,000x (48,000,000) |
| `D$$json_5ffilter$$putNumAt` | 15,000,000 | 5.66% | 64,538,578 | 24.33% | called 500,000x from `genGo`; calls `putDigits` 500,000x (36,190,719) and `countDigits` 500,000x (13,347,859) |
| `D$$json_5ffilter$$genGo` | 13,600,016 | 5.13% | 141,538,594 | 53.37% | called 1x from `runAll`; calls `putNumAt` 500,000x (64,538,578) and `appFragGo` 700,000x (63,400,000) |
| `D$$json_5ffilter$$countDigits` | 13,347,957 | 5.03% | 13,347,957 | 5.03% | called 500,000x from `putNumAt` and 2x from `fmtNum` |

Below the 5% cut, `jArrayGo` self is 3,000,018 (1.13%, inclusive 123,530,555, 46.58%), `main` self is 100 (0.00%, inclusive 265,071,841, 99.94%), `__memcmp_avx2_movbe` self is 12,175,248 (4.59%), and `__memcpy_avx_unaligned_erms` self is 10,200,059 (3.85%). The checked accessors and their callers have a disjoint self sum of 117,700,076 (44.38%: `bufSetRangeFrom` 37,800,000 + `bufRangeEq` 27,000,045 + `jExpect` 18,600,031 + `appFragGo` 15,400,000 + `jStrGo` 18,900,000), and `jRec`/`jExpect`/`appFragGo` inclusive rows show the call-graph path; the safe/raw total gap upper bound is 73.74%.

#### `safe-expr` (264,654,850 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$expr_5finterp$$execGo` | 200,000,036 | 75.57% | 200,000,036 | 75.57% | called 1x from `runAll`; self contains loop dispatch plus assembler-inlined `arrGet`/`arrPut` bounds guards and loads/stores; no separate callee row |
| `D$$expr_5finterp$$genGo` | 64,500,009 | 24.37% | 64,500,009 | 24.37% | called 1x from `runAll`; self contains generation loop plus eight assembler-inlined `arrPut` bounds guards per record |

Below the 5% cut, `main` self is 53 (0.00%, inclusive 264,505,193, 99.94%). The two rows are both hot loops with inlined bounds-check accessors; function-level rows do not separate guard cost from loop logic. The bounds-check/inliner mechanism is the only measured residual family on this row; the safe/raw total gap is 51.77% (137,007,670 `Ir`). The guard share inside `execGo`/`genGo` self is a hypothesis; test: a bounded guard-removal variant with byte-equal output and this attribution re-run.

#### `raw-literal` (198,463,911 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$literal_5fsearch$$scanGo` | 192,273,403 | 96.88% | 192,273,403 | 96.88% | called 1x from `main`; `matchAt` work is assembler-inlined into `scanGo` and has no executed self row |

Below the 5% cut, `main` self is 6,043,059 (3.04%, inclusive 198,319,861, 99.93%). `matchAt` exists in the binary symbol table but has no executed annotation row; absence is an inlining limit and is not zero work. This row has no bounds-guard source shape and is the raw diagnostic.

#### `raw-json` (69,659,468 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$json_5ffilter$$jRec` | 29,335,234 | 42.11% | 39,435,234 | 56.61% | called 100,000x from `jArrayGo`; calls `jStrGo` 100,000x (10,100,000) |
| `D$$json_5ffilter$$appNum` | 18,477,424 | 26.53% | 18,477,424 | 26.53% | called 500,000x from `genGo` and 2x from `main` |
| `D$$json_5ffilter$$jStrGo` | 10,100,000 | 14.50% | 10,100,000 | 14.50% | called 100,000x from `jRec` |
| `D$$json_5ffilter$$genGo` | 9,700,017 | 13.92% | 28,177,323 | 40.45% | called 1x from `main`; calls `appNum` 500,000x (18,477,306) |

Below the 5% cut, `jArrayGo` self is 1,900,014 (2.73%, inclusive 41,335,248, 59.34%), `main` self is 79 (0.00%, inclusive 69,515,404, 99.79%), and `jExpect`, `jNumGo`, `jHex4`, and `jb` have no executed annotation rows because their work is assembler-inlined into `jRec`, `jStrGo`, and `jArrayGo`.

#### `raw-expr` (127,647,180 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$expr_5finterp$$execGo` | 95,500,016 | 74.82% | 95,500,016 | 74.82% | called 1x from `main`; no callee rows |
| `D$$expr_5finterp$$genGroup` | 25,000,000 | 19.59% | 25,000,000 | 19.59% | called 500,000x from `genGo` |
| `D$$expr_5finterp$$genGo` | 7,000,021 | 5.48% | 32,000,021 | 25.07% | called 1x from `main`; calls `genGroup` 500,000x (25,000,000) |

Below the 5% cut, `main` self is 48 (0.00%, inclusive 127,503,116, 99.89%). This row has no bounds-guard source shape.

### Mechanism classification

| structural family | row | measured basis | share / bound | label |
|---|---|---|---:|---|
| inliner cost model and bounds-check guards | `safe-literal` | `matchAt` self 288,902,295, called 15,999,995x from `scanGo`; six `bufByte` guards inlined into `matchAt` in the baseline binary | 57.35% disjoint self; safe/raw gap 60.60% upper bound | measured share; internal split among call overhead, guards, loads, and field reads is a hypothesis |
| inliner cost model and bounds-check guards | `safe-json` | checked accessor/caller disjoint self sum `bufSetRangeFrom` 37,800,000 + `bufRangeEq` 27,000,045 + `jExpect` 18,600,031 + `appFragGo` 15,400,000 + `jStrGo` 18,900,000 = 117,700,076; call edges 600,000x `jRec->jExpect`, 600,001x `jExpect->bufRangeEq`, 700,000x `appFragGo->bufSetRangeFrom` | 44.38% disjoint self; safe/raw gap 73.74% upper bound | measured share from disjoint accessor/caller self rows plus call-tree edges; guard share inside `jRec`/`jStrGo` self mixed and not attributed |
| inliner cost model and bounds-check guards | `safe-expr` | `execGo` self 200,000,036 and `genGo` self 64,500,009 contain assembler-inlined `arrGet`/`arrPut` guards and loop logic; no separate callee rows | safe/raw gap 51.77% upper bound; no isolated guard row | function rows mix guard and loop cost; guard dominance inside the two rows is a hypothesis with a bounded guard-removal test |
| representation and codegen (raw backend gap) | `raw-literal` | `scanGo` self 192,273,403 (96.88%) | raw row, no safe bounds-guard shape | raw diagnostic only |
| representation and codegen (raw backend gap) | `raw-json` | `jRec` 29,335,234 + `appNum` 18,477,424 + `jStrGo` 10,100,000 + `genGo` 9,700,017; no bounds-guard shape | raw row | raw diagnostic only |
| representation and codegen (raw backend gap) | `raw-expr` | `execGo` 95,500,016 + `genGroup` 25,000,000 + `genGo` 7,000,021; no bounds-guard shape | raw row | raw diagnostic only |

The bounds-check/inliner mechanism is a dominant measured residual on all three refreshed safe rows: `safe-literal` 57.35% disjoint self and 60.60% safe/raw gap, `safe-json` 44.38% disjoint accessor/caller self and 73.74% safe/raw gap, and `safe-expr` the only two hot rows with 51.77% safe/raw gap and inlined accessors. This is the refreshed design input for tier `ir-bounds-inline`; the old `f8620fe` selection below is historical.

### Instrument limits and falsifier

Callgrind guest `Ir` includes process startup and input generation, and Valgrind changes the execution environment. It does not measure wall time, cycles, cache behavior, branch prediction, RSS, or line-level cost. Self rows exclude callees; inclusive rows overlap; function-level rows do not separate inlined accessor boundaries from enclosing loop self. The normalized pathname is one scratch path. One host and one session are measured. Reference binaries were not rebuilt for this refresh; the refreshed rows are current-tree absolute totals and safe/raw gaps, not reference ratios.

Claim falsifiers: a nonzero Callgrind or annotation exit, missing `PROGRAM TOTALS`, run 1/run 2 total, self-row, or inclusive-row mismatch, Callgrind stdout mismatch with native stdout, or a source/seed/binary hash mismatch. The mechanism classification is falsified if a repeat under the recorded conditions yields different row ordering or if a named mechanism has no measured share on its named row; the mixed-row hypotheses are falsified by a bounded guard-removal variant with byte-equal output showing no reduction in the named self rows.

### Post-change safe-expr evidence (tier waist-checked-inline)

The six-row attribution above remains the baseline measured at `799af19`. Tier `waist-checked-inline` re-measured the smallest safe `expr_interp` row at the normalized pathname `/tmp/talma-waist-checked-preflight/norm/workload` with two identical Callgrind runs per side; totals are parent 264,654,836 `Ir` and child 252,154,842 `Ir` (-12,499,994, -4.7231%), with byte-equal output sha256 `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f`. Parent self rows are `execGo` 200,000,036 and `genGo` 64,500,009; child self rows are `execGo` 187,500,038 (-12,499,998) and `genGo` 64,500,013 (+4). Parent `execGo` CLIF has 8 `arrGet` and 7 `arrPut` calls and parent `genGo` has 8 `arrPut` calls; child `execGo` and `genGo` have 0 `arrGet` and 0 `arrPut` calls with out-of-line definitions and symbols preserved. This closes F091; the 51.77% safe/raw gap remains a whole-row upper bound, and the function rows no longer separate an out-of-line checked accessor row because `arrGet`/`arrPut` are inlined at the direct tail `TLet` sites and dominated repeated-index guards are eliminated. Callgrind measures guest `Ir` only, includes process startup, changes the execution environment, and does not measure wall time, cache behavior, or RSS.

## Historical pre-#112 profile (f8620fe)

The tables below are the superseded pre-#112 structural profile measured on `f8620fe` with seed `7ebdd459...` and a different 1,759,195-byte baseline. They are retained as historical evidence and are not current attribution inputs. Their intro text and `## At a glance` selection follow unchanged.


This record reports a function-level Callgrind profile of the current
`f8620fee01b3845914233305cb9cb30377155e8a` binaries at the six documented
preflight rows. It is a diagnostic and documentation-only increment. It changes
no compiler, assembler, runtime, stdlib, collections, workload, peer, seed, or
gate source, adds no tier tag or `TIERS.md` row, and adds no timing threshold or
CI assertion.

The profile measured six Talma rows twice each and ten matching reference rows
twice each on one normalized executable pathname. Talma totals match the
recorded `#110` preflight child totals minus 5 `Ir` at each of the six rows; all
outputs match native stdout byte-for-byte, and all repeats have identical totals
and identical self rows.

## At a glance

| row | Talma total `Ir` | matching safe/raw Rust `Ir` | matching Clang `Ir` | dominant mechanism group | like-for-like measured share or gap upper bound |
|---|---:|---:|---:|---|---|
| `safe-literal` | 502,907,658 | 153,873,800 (safe Rust) | 89,352,651 | inliner cost model and bounds-check elimination | `matchAt` disjoint self 57.45%; safe/raw gap upper bound 60.54% (304,443,747 / 502,907,658) |
| `safe-expr` | 435,155,673 | 130,992,670 (safe Rust) | 95,982,078 | inliner cost model and bounds-check elimination | disjoint self sum 42.97% (`putA` 51,000,012 + `arrPut` 136,000,032) |
| `safe-sort` | 1,489,632,214 | 90,736,630 (safe Rust) | 59,890,949 | borrow and ownership convention (RC and drop) | disjoint self sum 66.29% (987,449,298 / 1,489,632,214) |
| `raw-literal` | 198,463,911 | 121,529,899 (raw Rust) | 89,352,651 | representation and codegen (raw backend gap) | gap upper bound 54.98% vs Clang; 38.76% vs raw Rust; `scanGo` self 96.88% is whole hot-function share |
| `raw-sort` | 63,530,815 | 64,755,458 (raw Rust) | 59,890,949 | representation and codegen (raw backend gap) | gap upper bound 5.73% vs Clang; -1.93% vs raw Rust; `extractGo` self 85.26% is whole hot-function share |
| `raw-json` | 69,659,468 | 73,011,532 (raw Rust) | 72,857,343 | none: Talma total is below both references | no positive gap (-4.81% vs raw Rust, -4.59% vs Clang) |

Derived safe/raw total `Ir` ratios: `literal_search` is 2.5340x (safe minus raw
304,443,747 `Ir`, 60.54% of the safe row); `sort_map` is 23.4474x (safe minus
raw 1,426,101,399 `Ir`).

Recommended next structural tier by like-for-like measured share: the general
borrow and ownership convention tier for alias-returning functions and
non-escaping handles, at 66.29% disjoint self share on `safe-sort`. The measured
share evidence, ranking rule, source references, expected waist/core-IR
destination, and falsifier are in `## Mechanism classification and selection`.

## Disposition and classification

| item | value |
|---|---|
| increment kind | diagnostic and documentation-only; no source or seed change |
| repository commit | `f8620fee01b3845914233305cb9cb30377155e8a` |
| seed | `current/frozen.clif`, 1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` |
| compiler source | `current/src/compiler.talma`, sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| rows measured | six: `safe-literal`, `safe-expr`, `safe-sort`, `raw-literal`, `raw-sort`, `raw-json` |
| reporting cut | symbol self share at least 5% of `PROGRAM TOTALS`, plus callee or caller rows at least 1% needed to explain a dominant mechanism; this cut is a reporting convention, not a repository gate |
| grouping and share rule | one like-for-like rule across all families: use disjoint self `Ir` when rows isolate the mechanism; when rows do not isolate the split, report the measured gap to the matching reference as an upper bound and label the internal split as a hypothesis; inclusive rows are reported for context and are not used as mechanism shares when they include non-mechanism work; name the symbols and method per group |
| selection rule | rank families by their like-for-like measured share or reference-gap upper bound on each gap row where Talma trails the matching Rust or Clang reference; apply the goal's general-mechanism rule; name one recommended next tier from measured share, with its source references and waist/core-IR destination; the ranking rule is a reporting convention and not a gate |
| selected mechanism | borrow and ownership convention for alias-returning functions and non-escaping handles (RC/drop overhead) |
| selected per-row shares | `safe-sort` 66.29% (disjoint self sum 987,449,298 / 1,489,632,214: `Array` drop 644,584,898 + `talmaIncRc` 342,864,400); below it `safe-literal` `matchAt` disjoint self 57.45% and safe/raw gap upper bound 60.54% (304,443,747 / 502,907,658), `raw-literal` Clang gap upper bound 54.98% (38.76% vs raw Rust), `safe-expr` disjoint self sum 42.97% (`putA` + `arrPut`), and `raw-sort` Clang gap upper bound 5.73% (-1.93% vs raw Rust) |
| tracked findings | F088 is the tracker reference for the selected borrow/ownership mechanism; no new finding row was added and F088 is not claimed closed; the measured share quantifies the alias-returning `arrSet`/`sortSetSlot` RC and drop cost |
| source, seed, workload changes | none |
| tier tag or ledger row | none; this increment is not a tier |

## Conditions and provenance

| item | value |
|---|---|
| session date | 2026-12-30 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity |
| compiler | `cc (Solus) 15.2.1 20260604`; `clang version 22.1.8 (Solus 22.1.8-141)`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `cargo 1.99.1 (5f94df478 2026-08-27)`; `Python 3.14.11` |
| Valgrind tools | `valgrind-3.28.1`; `callgrind_annotate-3.28.1` |
| scratch directory | `/tmp/talma-structural-vcoo8Y` (ephemeral) |
| normalized executable pathname | `/tmp/talma-structural-vcoo8Y/norm/workload` (one pathname for every native and Callgrind run) |
| compile caps | `RLIMIT_AS=4000000000` bytes via `ulimit -v 3906250` KiB; 60 s wall cap via `timeout 60`; no `RLIMIT_CPU` cap |
| Callgrind caps | `RLIMIT_AS=32000000000` bytes via `ulimit -v 31250000` KiB; 120 s wall cap via `timeout 120`; no CPU cap |
| instrument | Callgrind guest `Ir`; `PROGRAM TOTALS` and self rows from `callgrind_annotate --threshold=100 --inclusive=no`; inclusive rows from `callgrind_annotate --threshold=100 --inclusive=yes`; call tree and call counts from `callgrind_annotate --tree=calling --threshold=100` |
| stdlib tree sha256 | `bbb6ce449055f595f2e99fd94a10d27b114f689944dfd416b06174570129ea68` (sha256 of sorted `sha256sum` lines for files under `stdlib/lib`) |
| collections tree sha256 | `9b77f0f92d14d01282646f9105da5dbce643150e59157679091072a7c5b77b2f` (sha256 of sorted `sha256sum` lines for files under `collections/lib`) |

Assembler source files (byte-identical to the baseline commit; `git status`
was clean before edits):

| path | sha256 |
|---|---|
| `assembler/Cargo.toml` | `f0f7342052017bc8ffce0d78967e39f7f64d77b4dc05d363c66ba1883f4c3c5c` |
| `assembler/Cargo.lock` | `8ae9eb9163bf7fa3f1f4f18125e38b7ae6f4a0f6aff21dc1e49d3657572357c6` |
| `assembler/src/main.rs` | `32d0ceb486cf63ed45feaa92ff84c0bef3c642ec198dd132e9b42faeb2f6956f` |
| `assembler/src/inline_pass.rs` | `3988fe62ca4c0731ad160b750fc3669ba84e1a5296707a64ae2c14d0ff0b464e` |

Built compiler and assembler artifacts:

| artifact | bytes | sha256 |
|---|---:|---|
| assembler binary `asm-target/release/talma_assembler` | 7,363,984 | `43cd33d526fc2b88704280ac4d5010ae3ae8cdfcd0997d2b86b557aeadf66882` |
| compiler object `compiler.o` | 735,656 | `624701f612674371fd37ca9c2bd806cea4cabfd11fcd2b0e4c178dc3e1255a5e` |
| compiler binary `compiler` | 508,752 | `4fb3a2ee86a76440daadca9bb7b48b6861c55a610827ae398bc2079c9217fc63` |

Workload and peer source identities:

| row | Talma source | sha256 | matching references and sha256 |
|---|---|---|---|
| `safe-literal` | `benchmarks/workloads/literal_search/safe/literal_search.talma` | `4d0aa238a20141bd5735b7f0a4637308c9f070b3c2db502ccd0a19f2573d656c` | safe Rust `literal_search/safe/literal_search.rs` `4f6b33c3bf07dae8dc458113ab1bbfc267e2168f907ac992a08c9caea593924c`; Clang `literal_search/literal_search.c` `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| `safe-expr` | `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `4890a73bb4f767b09cf78006cbff9fcf86d7a6e43b1a611c115af21ab21cc2ec` | safe Rust `expr_interp/safe/expr_interp.rs` `2b6749a50821309abeaa55d619d75e84ee7f5ee14da6f6afd2c7c5baa8cdb187`; Clang `expr_interp/expr_interp.c` `14708439d23245dec00b1bae7433e8787000775cc38757edf3441c76d9500669` |
| `safe-sort` | `benchmarks/workloads/sort_map/safe/sort_map.talma` | `662188df8e811bac8781f9ba4d33bb64dc214cb445c213afc54eabbdd7cd62cc` | safe Rust `sort_map/safe/sort_map.rs` `f0642c9ada6a25eb3ccbfd01081f9c87404451b2b633e256d393e1d3804bccff`; Clang `sort_map/sort_map.c` `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |
| `raw-literal` | `benchmarks/workloads/literal_search/literal_search.talma` | `f8d8b2486d9bfd277c0c66941a8b19a595f3eea0545908ff9db06962bdc416f3` | raw Rust `literal_search/literal_search.rs` `810c1155640477ba9dcb2b40fad76f62206764a2c41b9dc0d04edff8033f18c9`; Clang `literal_search/literal_search.c` `084c5c316bdf15ef3f0b84298be1b3ec91d2cb55b552a1ee2d1506ebf2ca2de9` |
| `raw-sort` | `benchmarks/workloads/sort_map/sort_map.talma` | `9683690c94a9c77bb9245744ed8f3defa7ee0d55853c0dcb32d152b54942d035` | raw Rust `sort_map/sort_map.rs` `f124847695cf6f5a5c9e579c95f39179293378c551b7e69aa0154457617cef79`; Clang `sort_map/sort_map.c` `8bb010d47dae978ea1b6a2733141045b084c1895afe7b8c586e38c9ded83a442` |
| `raw-json` | `benchmarks/workloads/json_filter/json_filter.talma` | `e97c367ccdc8efe941d0af7c2a3abab004620f9f05706bd2ce31c3e11e11ae9d` | raw Rust `json_filter/json_filter.rs` `e7c537fa46ad8ed45f457a0fa5620c8ce322cceaa84cf7473118c8d94cb70e4f`; Clang `json_filter/json_filter.c` `eb935560503fe948a259214abd2e327c408fa60fdac69efcf13799f2fdcbaa07` |

Talma CLIF and binary artifacts:

| row | argv | CLIF bytes / sha256 | binary bytes / sha256 |
|---|---|---|---|
| `safe-literal` | `16000000` | 134,939 / `512666953da07848fc703fa6fcfdfcb7467df5321339b83eeee1166ceb39612c` | 51,024 / `6e2554bdb2cbc301e053af36b7c9a296ecccd0cd8c32fc78901bf0a361895678` |
| `safe-expr` | `500000` | 132,632 / `68ef466ea624ecaa53779c1a2788866458659006f81354507dce2b2739d6fe25` | 46,648 / `e070a24da36a6d5c22250fd2891412a47eede455130499d6a34aa4e788ab5e89` |
| `safe-sort` | `200000` | 135,795 / `a3daabc8c6d8f8c96b358d0e795571f64dd77624e44909f1ec34f96f2e14eddb` | 46,928 / `f218e5fb0e67d888f3de7e047986c282401634fb63e6cfa6bbd502c3a0594627` |
| `raw-literal` | `16000000` | 36,971 / `657298c625c6640c27b4dce405c29f495448bcdda2ab87babfde17a5eb428892` | 23,720 / `e5c1ec256fd1bed820b8a5bd5ff3fdaa056e16d6a9fccaf01d88380fdc7ba9c0` |
| `raw-sort` | `200000` | 33,226 / `6d4aaca20a4826e98eeec4a63a98cb8c2749ef828412176574f2c285fee4df7d` | 23,576 / `9e9ee1f00fa68b21936b9b35318b35475e6517ff602a785459046f93d0c39747` |
| `raw-json` | `100000` | 68,782 / `ae6a6226fd4e47b4880abc8de34c2548bc39671cce4949914369f2695fdc256a` | 28,696 / `e5b84452fda684fcbbc449f238879025f4f971864b56e4027685f300115506f0` |

Reference binaries, flags, sizes, and sha256 values:

| reference | flags | bytes | sha256 |
|---|---|---:|---|
| Clang `literal_search` | `clang -O2` | 9,624 | `2304a5c8620d8a0a3c629200204b6d5bf092a432e3bd7f033d40d0f557207b9e` |
| Clang `expr_interp` | `clang -O2` | 9,536 | `18ba2aa5a385f5a504f33cad044c91af72b7ea5faadc9f7cd2bb663d6907d96f` |
| Clang `sort_map` | `clang -O2` | 9,632 | `bab1215b6fd28675e39593edd5dfef177aadbe949d9af98660246420e013245c` |
| Clang `json_filter` | `clang -O2` | 12,216 | `0c04e5e4a846cb8a3d87fad92dddab3f125e9c22d404bf0b9c7ce6e2d6397842` |
| safe Rust `literal_search` | `rustc -O` | 4,546,320 | `15899ff9272eb2f9a614af761a5fa914779e5bc8a366635edaf381456c351c2d` |
| safe Rust `expr_interp` | `rustc -O` | 4,546,152 | `160e2d7fc3923e3fbbd9e1f8e2860959bb785afa8c0fe3747554f39c29d2692d` |
| safe Rust `sort_map` | `rustc -O` | 4,545,248 | `84deab95935ef46bdd8f326ff2866eb693f7619d6fa7c774b4ac1e201b7b6a1a` |
| raw Rust `literal_search` | `rustc -O` | 4,545,328 | `664682607bd5ed0870def66d02945400aacfc982d8e4b491a7368b4ab446c5b5` |
| raw Rust `sort_map` | `rustc -O` | 4,544,904 | `19c3520c4d120cff5801f63c47e00b44a6d3d0a9cacd9487c3b4828722bc473a` |
| raw Rust `json_filter` | `rustc -O` | 4,547,416 | `99e4c2bcce968295dac20fd970a6afe7b20529bfab9dbf02b6be9502482d0ac5` |

## Commands

Baseline and provenance commands:

```sh
cd /home/hakim/Projects/talma-public
git rev-parse HEAD
git status --short
stat -c '%s' current/frozen.clif
sha256sum current/frozen.clif current/src/compiler.talma
sha256sum assembler/Cargo.toml assembler/Cargo.lock assembler/src/main.rs assembler/src/inline_pass.rs
find stdlib/lib -type f | sort | xargs sha256sum | sha256sum
find collections/lib -type f | sort | xargs sha256sum | sha256sum
```

Assembler and compiler build commands (`S=/tmp/talma-structural-vcoo8Y`):

```sh
CARGO_TARGET_DIR="$S/asm-target" cargo build --release --locked --manifest-path assembler/Cargo.toml
ASM="$S/asm-target/release/talma_assembler"
( ulimit -v 3906250; timeout 60 "$ASM" current/frozen.clif "$S/compiler.o" )
( ulimit -v 3906250; timeout 60 cc -o "$S/compiler" "$S/compiler.o" )
```

Workload build commands (raw Talma used `-I stdlib/lib`; safe Talma used
`-I stdlib/lib -I collections/lib`):

```sh
build() { name=$1; src=$2; shift 2; \
  ( ulimit -v 3906250; timeout 60 "$S/compiler" "$@" "$src" > "$S/bin/$name.clif" ) && \
  ( ulimit -v 3906250; timeout 60 "$ASM" "$S/bin/$name.clif" "$S/bin/$name.o" ) && \
  ( ulimit -v 3906250; timeout 60 cc -o "$S/bin/$name" "$S/bin/$name.o" ); }
build raw-literal benchmarks/workloads/literal_search/literal_search.talma -I stdlib/lib
build safe-literal benchmarks/workloads/literal_search/safe/literal_search.talma -I stdlib/lib -I collections/lib
build safe-expr benchmarks/workloads/expr_interp/safe/expr_interp.talma -I stdlib/lib -I collections/lib
build safe-sort benchmarks/workloads/sort_map/safe/sort_map.talma -I stdlib/lib -I collections/lib
build raw-sort benchmarks/workloads/sort_map/sort_map.talma -I stdlib/lib
build raw-json benchmarks/workloads/json_filter/json_filter.talma -I stdlib/lib
```

Reference build commands:

```sh
( ulimit -v 3906250; timeout 60 clang -O2 -o "$S/ref/clang_literal_search" benchmarks/workloads/literal_search/literal_search.c )
( ulimit -v 3906250; timeout 60 clang -O2 -o "$S/ref/clang_expr_interp" benchmarks/workloads/expr_interp/expr_interp.c )
( ulimit -v 3906250; timeout 60 clang -O2 -o "$S/ref/clang_sort_map" benchmarks/workloads/sort_map/sort_map.c )
( ulimit -v 3906250; timeout 60 clang -O2 -o "$S/ref/clang_json_filter" benchmarks/workloads/json_filter/json_filter.c )
( ulimit -v 3906250; timeout 60 rustc -O -o "$S/ref/rust_safe_literal_search" benchmarks/workloads/literal_search/safe/literal_search.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o "$S/ref/rust_safe_expr_interp" benchmarks/workloads/expr_interp/safe/expr_interp.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o "$S/ref/rust_safe_sort_map" benchmarks/workloads/sort_map/safe/sort_map.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o "$S/ref/rust_raw_literal_search" benchmarks/workloads/literal_search/literal_search.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o "$S/ref/rust_raw_sort_map" benchmarks/workloads/sort_map/sort_map.rs )
( ulimit -v 3906250; timeout 60 rustc -O -o "$S/ref/rust_raw_json_filter" benchmarks/workloads/json_filter/json_filter.rs )
```

Native parity and independent check commands:

```sh
( ulimit -v 31250000; timeout 120 "$S/bin/<row-binary>" <argv> > "$S/native/<row>.talma.out" )
( ulimit -v 31250000; timeout 120 "$S/ref/<matching-reference>" <argv> > "$S/native/<row>.<peer>.out" )
cmp "$S/native/<row>.talma.out" "$S/native/<row>.<peer>.out"
sha256sum "$S/native/<row>.talma.out"
bash benchmarks/workloads/run.sh --check --profile all --workload literal_search,expr_interp,sort_map,json_filter
```

Callgrind and annotation commands, repeated for each row and reference:

```sh
cp -p "$S/bin/<binary>" "$S/norm/workload"
( ulimit -v 31250000; timeout 120 \
  valgrind --tool=callgrind --callgrind-out-file="$S/cg/<prefix>.cg" --quiet \
  "$S/norm/workload" <argv> > "$S/out/<prefix>.out" )
cmp "$S/out/<prefix>.out" "$S/native/<matching-native>.out"
callgrind_annotate --threshold=100 --inclusive=no "$S/cg/<prefix>.cg" > "$S/out/<prefix>.annot_self.txt"
callgrind_annotate --threshold=100 --inclusive=yes "$S/cg/<prefix>.cg" > "$S/out/<prefix>.annot_incl.txt"
callgrind_annotate --tree=calling --threshold=100 "$S/cg/<prefix>.cg" > "$S/out/<prefix>.annot_tree.txt"
```

Each Talma row was copied to `/tmp/talma-structural-vcoo8Y/norm/workload` and
run twice. Each of the ten reference rows was run twice; repeat runs are used
because the reference totals are cited as selection inputs.

## Output parity and repeat evidence

| row | profile / argv | native stdout bytes / sha256 | Callgrind run 1 and run 2 stdout sha256 | run 1 total `Ir` | run 2 total `Ir` | repeat status | minus `#110` preflight |
|---|---|---|---:|---:|---:|---|---:|
| `safe-literal` | safe / `16000000` | 30 / `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` (both) | 502,907,658 | 502,907,658 | equal totals and self rows | -5 |
| `safe-expr` | safe / `500000` | 14 / `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` | `0daab9820a8c6684b1457cc27e017ade7e2f6a916c8af1b4521caaa6d981b75f` (both) | 435,155,673 | 435,155,673 | equal totals and self rows | -5 |
| `safe-sort` | safe / `200000` | 24 / `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` (both) | 1,489,632,214 | 1,489,632,214 | equal totals and self rows | -5 |
| `raw-literal` | raw / `16000000` | 30 / `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` (both) | 198,463,911 | 198,463,911 | equal totals and self rows | -5 |
| `raw-sort` | raw / `200000` | 24 / `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` | `5273acd03dbc904fb267b72657c03aa17c15e32a214d49335459c8750284e2ce` (both) | 63,530,815 | 63,530,815 | equal totals and self rows | -5 |
| `raw-json` | raw / `100000` | 10 / `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` (both) | 69,659,468 | 69,659,468 | equal totals and self rows | -5 |

Native stdout matched every matching reference byte-for-byte with `cmp` exit 0
for all six rows: safe Talma against safe Rust and Clang for the three safe
rows; raw Talma against raw Rust and Clang for the three raw rows. Every
Callgrind stdout matched native stdout byte-for-byte, and every Callgrind and
annotation command exited 0 with `PROGRAM TOTALS` present in all three
annotations per run. The six Talma rows also have identical inclusive rows
between run 1 and run 2.

The independent check command returned exit 0 and printed
`WORKLOAD BENCHMARK CHECK OK: workloads=4 sizes=3 profile=all output=byte-equal no timing performed no record written`
for `literal_search`, `expr_interp`, `sort_map`, and `json_filter` at their
three sizes and both profiles; wall duration was 11.9 s on this host.

The -5 `Ir` offset from the recorded `#110` preflight total is identical at all
six rows, including rows with different total magnitudes. The recorded
preflight used pathname `/tmp/talma-checked-bulk-preflight-OTtq8M/norm/workload`
and this run used `/tmp/talma-structural-vcoo8Y/norm/workload`. Attribution of
the -5 offset to pathname or environment string length remains a hypothesis;
the size-invariant offset is a measured fact.

## Measured totals and reference rows

| row | Talma total `Ir` | matching reference | reference total `Ir` | Talma/reference ratio | Talma minus reference `Ir` | gap as share of Talma total |
|---|---:|---|---:|---:|---:|---:|
| `safe-literal` | 502,907,658 | safe Rust | 153,873,800 | 3.2683x | +349,033,858 | 69.40% |
| `safe-literal` | 502,907,658 | Clang `-O2` | 89,352,651 | 5.6283x | +413,555,007 | 82.23% |
| `safe-expr` | 435,155,673 | safe Rust | 130,992,670 | 3.3220x | +304,163,003 | 69.90% |
| `safe-expr` | 435,155,673 | Clang `-O2` | 95,982,078 | 4.5337x | +339,173,595 | 77.94% |
| `safe-sort` | 1,489,632,214 | safe Rust | 90,736,630 | 16.4171x | +1,398,895,584 | 93.91% |
| `safe-sort` | 1,489,632,214 | Clang `-O2` | 59,890,949 | 24.8724x | +1,429,741,265 | 95.98% |
| `raw-literal` | 198,463,911 | raw Rust | 121,529,899 | 1.6330x | +76,934,012 | 38.76% |
| `raw-literal` | 198,463,911 | Clang `-O2` | 89,352,651 | 2.2211x | +109,111,260 | 54.98% |
| `raw-sort` | 63,530,815 | raw Rust | 64,755,458 | 0.9811x | -1,224,643 | -1.93% |
| `raw-sort` | 63,530,815 | Clang `-O2` | 59,890,949 | 1.0608x | +3,639,866 | 5.73% |
| `raw-json` | 69,659,468 | raw Rust | 73,011,532 | 0.9541x | -3,352,064 | -4.81% |
| `raw-json` | 69,659,468 | Clang `-O2` | 72,857,343 | 0.9561x | -3,197,875 | -4.59% |

Reference self rows at or above the 5% cut, from the fresh
`callgrind_annotate --threshold=100 --inclusive=no` output:

| reference | total `Ir` | self row at least 5% | self `Ir` | self share | symbol/inlining limit |
|---|---:|---|---:|---:|---|
| safe Rust `literal_search` | 153,873,800 | `literal_search::main` | 153,547,105 | 99.79% | workload work is inlined into `main`; no separate loop symbol row |
| safe Rust `expr_interp` | 130,992,670 | `expr_interp::main` | 130,666,919 | 99.75% | workload work is inlined into `main`; no separate loop symbol row |
| safe Rust `sort_map` | 90,736,630 | `sort_map::sift`; `sort_map::main` | 84,110,266; 6,300,232 | 92.70%; 6.94% | separate `sift` row exists; `main` includes fill, extract, fold, and output |
| raw Rust `literal_search` | 121,529,899 | `literal_search::main` | 121,203,337 | 99.73% | workload work is inlined into `main`; no separate loop symbol row |
| raw Rust `sort_map` | 64,755,458 | `sort_map::main` | 64,429,374 | 99.50% | workload work is inlined into `main`; no separate `sift` symbol row |
| raw Rust `json_filter` | 73,011,532 | `json_filter::main` | 72,688,189 | 99.56% | workload work is inlined into `main`; no separate parse symbol row |
| Clang `literal_search` | 89,352,651 | `main` | 89,203,197 | 99.83% | `-O2` inlines workload functions into `main`; the remaining loader and libc helper rows are below 0.1% each |
| Clang `expr_interp` | 95,982,078 | `main` | 95,833,432 | 99.85% | `-O2` inlines workload functions into `main`; the remaining loader and libc helper rows are below 0.1% each |
| Clang `sort_map` | 59,890,949 | `main` | 59,741,894 | 99.75% | `-O2` inlines workload functions into `main`; the remaining loader and libc helper rows are below 0.1% each |
| Clang `json_filter` | 72,857,343 | `main` | 72,708,765 | 99.80% | `-O2` inlines workload functions into `main`; the remaining loader and libc helper rows are below 0.1% each |

Absence of a named function row in a reference annotation is a symbol or
inlining limit and is not counted as zero work. Clang and Rust totals are
whole-process Callgrind totals, including startup and input generation.

## Per-symbol rows

All numbers in this section come from the fresh annotations of run 1 at
`/tmp/talma-structural-vcoo8Y/cg/<row>-1.cg`; run 2 produced identical rows.
Self and inclusive columns come from
`callgrind_annotate --threshold=100 --inclusive=no` and
`callgrind_annotate --threshold=100 --inclusive=yes`; call counts and edges come
from `callgrind_annotate --tree=calling --threshold=100`. The reporting cut is
symbol self share at least 5%, plus callee or caller rows at least 1% needed to
explain a dominant mechanism. The cut is a reporting convention, not a gate.
Self rows exclude callees; inclusive rows overlap and are not summed.

### `safe-literal` (502,907,658 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$literal_5fsearch$$matchAt` | 288,902,295 | 57.45% | 288,902,295 | 57.45% | called 15,999,995x from `scanGo` (carrying 288,902,295 inclusive); no recorded callee rows because `bufByte` is inlined |
| `D$$literal_5fsearch$$scanGo` | 208,097,644 | 41.38% | 497,171,963 | 98.86% | called 1x from `runScan`; calls `matchAt` 15,999,995x (288,902,295), `putA` 7,815x (171,930), Buffer drop 1x (47), Array drop 1x (47) |

Below the 5% cut, `__memcpy_avx_unaligned_erms` self is 4,378,149 (0.87%) and
`main` self is 30 (0.00%, inclusive 502,758,015, 99.97%). `scanGo` inclusive is
497,171,963 (98.86%), but that row includes `scanGo` self 208,097,644 (41.38%),
which is scan loop work also present in raw `scanGo`, plus `matchAt` self
288,902,295 (57.45%, 15,999,995 calls). Under the like-for-like share rule,
the isolated out-of-line `matchAt` self is 57.45% and the safe/raw gap
304,443,747 `Ir` (60.54% of the safe row) is the upper bound for the mechanism;
the `scanGo` inclusive 98.86% is not used as a mechanism share.

### `safe-expr` (435,155,673 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$expr_5finterp$$execGo` | 210,000,051 | 48.26% | 309,000,167 | 71.01% | called 1x from `runAll`; calls `putA` 4,500,001x (99,000,022) and Array drop 2x (94) |
| `D$$std_2farray$$arrPut` | 136,000,032 | 31.25% | 136,000,032 | 31.25% | called 8,500,002x from `putA`; no recorded callee rows |
| `D$$expr_5finterp$$putA` | 51,000,012 | 11.72% | 187,000,044 | 42.97% | called 4,500,001x from `execGo`, 4,000,000x from `genGo`, and 1x from `runAll`; calls `arrPut` 8,500,002x (136,000,032) |
| `D$$expr_5finterp$$genGo` | 38,000,026 | 8.73% | 126,000,073 | 28.96% | called 1x from `runAll`; calls `putA` 4,000,000x (88,000,000) and Array drop 1x (47) |

Below the 5% cut, `main` self is 53 (inclusive 435,006,016, 99.97%), and the
Buffer and Array drop rows other than the `execGo` and `genGo` edges are below
0.1%. The `putA` inclusive row encloses `arrPut` self; the two inclusive rows
are not added. `execGo` self 48.26% and `genGo` self 8.73% contain loop
dispatch and inlined `arrGet` bounds-check and field-read code; function-level
rows do not separate those components.

### `safe-sort` (1,489,632,214 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `talmaDropT$$std_2farray$$Array` | 644,584,898 | 43.27% | 644,585,046 | 43.27% | called 13,414,568x from `sortSetSlot` (630,484,696), 299,999x from `sortI64Sift` (14,099,953), and 6x from other callers (397); calls `talmaFree` 2x (148) |
| `talmaIncRc` | 342,864,400 | 23.02% | 342,864,400 | 23.02% | called 6,707,284x from `sortSetSlot` (167,682,100), 6,307,286x from `sortI64Sift` (157,682,150), 599,997x from `sortI64Extract` (14,999,925), 100,000x from `sortI64Build` (2,500,000), and 9x from other callers (150) |
| `D$$std_2fsort$$sortSetSlot` | 248,169,508 | 16.66% | 1,046,336,304 | 70.24% | called 6,307,286x from `sortI64Sift` and 399,998x from `sortI64Extract`; calls Array drop 13,414,568x (630,484,696) and `talmaIncRc` 6,707,284x (167,682,100) |
| `D$$std_2fsort$$sortI64Sift` | 232,258,219 | 15.59% | 1,387,976,938 | 93.18% | called 199,999x from `sortI64Extract` and 100,000x from `sortI64Build`; calls `sortSetSlot` 6,307,286x (983,936,616), `talmaIncRc` 6,307,286x (157,682,150), and Array drop 299,999x (14,099,953) |

Below the 5% cut, `sortI64Extract` self is 8,999,980 (0.60%, inclusive
1,399,710,722, 93.96%), `runAll` self is 7,000,058 (0.47%, inclusive
1,489,480,231, 99.99%), `arrPut` self is 3,200,000 (0.21%), `sortI64Build` self
is 1,200,022 (0.08%, inclusive 78,365,925, 5.26%), `putA` self is 1,200,000
(0.08%), and `sortI64` inclusive is 1,478,076,750 (99.22%). The `Array` drop
and `talmaIncRc` rows are disjoint leaf rows and are summed by the method stated
in `## Mechanism classification and selection`.

### `raw-literal` (198,463,911 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$literal_5fsearch$$scanGo` | 192,273,403 | 96.88% | 192,273,403 | 96.88% | called 1x from `main` (192,273,403); no recorded callee rows |

Below the 5% cut, `main` self is 6,043,059 (3.04%, inclusive 198,319,861,
99.93%). `matchAt` is present in the binary symbol table, has no executed
annotation row, and has no occurrence in the raw Callgrind output; the inliner
placed its work in `scanGo`, so its absence is not zero work.

### `raw-sort` (63,530,815 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$sort_5fmap$$extractGo` | 54,166,539 | 85.26% | 54,166,539 | 85.26% | called 1x from `main` (54,166,539); no recorded callee rows |

Below the 5% cut, `main` self is 9,216,994 (14.51%, inclusive 63,386,751,
99.77%). `sift` is present in the binary symbol table, has no executed
annotation row, and has no occurrence in the raw Callgrind output; its work is
inlined into `extractGo` and `main`/`buildGo`, so its absence is not zero work.

### `raw-json` (69,659,468 `Ir`)

| symbol | self `Ir` | self share | inclusive `Ir` | inclusive share | calls and edges |
|---|---:|---:|---:|---:|---|
| `D$$json_5ffilter$$jRec` | 29,335,234 | 42.11% | 39,435,234 | 56.61% | called 100,000x from `jArrayGo` (39,435,234); calls `jStrGo` 100,000x (10,100,000) |
| `D$$json_5ffilter$$appNum` | 18,477,424 | 26.53% | 18,477,424 | 26.53% | called 500,000x from `genGo` (18,477,306) and 2x from `main` (118); no recorded callee rows |
| `D$$json_5ffilter$$jStrGo` | 10,100,000 | 14.50% | 10,100,000 | 14.50% | called 100,000x from `jRec` (10,100,000); no recorded callee rows |
| `D$$json_5ffilter$$genGo` | 9,700,017 | 13.92% | 28,177,323 | 40.45% | called 1x from `main`; calls `appNum` 500,000x (18,477,306) |
| `D$$json_5ffilter$$jArrayGo` | 1,900,014 | 2.73% | 41,335,248 | 59.34% | called 1x from `main`; calls `jRec` 100,000x (39,435,234); included below the 5% self cut as the enclosing parse/filter caller |

Below the 5% cut, `main` self is 79 (inclusive 69,515,404, 99.79%).
`jExpect`, `jNumGo`, `jHex4`, and `jb` are present in the binary symbol table,
have no executed annotation rows, and have no occurrence in the raw Callgrind
output; their work is inlined into `jRec`, `jStrGo`, and `jArrayGo`, so absence
is not zero work. Parse/filter at the highest enclosing measured symbol
`jArrayGo` is 41,335,248 inclusive (59.34%); generation at `genGo` is 28,177,323
inclusive (40.45%).

## Mechanism classification and selection

Mechanism groups use the structural families from the goal's Next work item 2.
One like-for-like share rule applies across all families: use disjoint self `Ir`
when rows isolate the mechanism; when rows do not isolate the split, report the
measured gap to the matching reference as an upper bound and label the internal
split as a hypothesis. Inclusive rows are reported for context; an inclusive
row that contains non-mechanism work is not used as a mechanism share. The
matching references are safe Rust for safe rows and raw Rust or Clang for raw
rows. Rows whose self cost mixes families that function-level rows do not
separate are labeled as mixed or hypothesis, not attributed to a single family.
The share rule is a reporting convention, not a repository gate.

| structural family | row | symbols and call-tree edges | measured share | method | source references | label |
|---|---|---|---:|---|---|---|
| inliner cost model and bounds-check elimination | `safe-literal` | `matchAt` self 288,902,295, called 15,999,995x from `scanGo`; `bufByte` inlined into `matchAt`; `scanGo` self 208,097,644 (41.38%) is scan loop work also present in raw `scanGo`; `scanGo` inclusive 497,171,963 (98.86%) is shown for context and not used as a mechanism share | 57.45% disjoint self (`matchAt` 288,902,295 / 502,907,658); safe/raw gap upper bound 60.54% (304,443,747 / 502,907,658) | disjoint self of the out-of-line `matchAt` row; safe/raw gap as upper bound; inclusive `scanGo` not used because it includes non-mechanism loop self | `benchmarks/workloads/literal_search/safe/literal_search.talma:86-110`; `collections/lib/std/buffer.talma:55-58`; `assembler/src/inline_pass.rs:36-39,352-363` | measured shares under the like-for-like rule; the split of `matchAt` self among call overhead, `bufByte` guards, and Buffer field reads is a hypothesis because function rows do not separate them; test: compile a bounds-check-removal or forced-inline variant and compare `matchAt` self |
| inliner cost model and bounds-check elimination | `safe-expr` | `putA` self 51,000,012 plus `arrPut` self 136,000,032; `arrPut` called 8,500,002x from `putA`; `putA` inclusive 187,000,044 (42.97%) shown for context | 42.97% disjoint self sum (187,000,044 / 435,155,673) | disjoint self sum of wrapper and callee rows; whole-row safe Rust gap 304,163,003 (69.90%) is an upper bound, not attributed | `benchmarks/workloads/expr_interp/safe/expr_interp.talma:16-17,101-137`; `collections/lib/std/array.talma:51-55`; `assembler/src/inline_pass.rs:36-39,352-363` | measured share for the out-of-line `putA`/`arrPut` path; `execGo` self 48.26% and `genGo` self 8.73% mix loop dispatch with inlined `arrGet` guards and are not separated by function rows; test: line-level or guard-removal counterfactual |
| borrow and ownership convention (alias-returning functions, non-escaping handles, RC/drop) | `safe-sort` | `talmaDropT$$std_2farray$$Array` self 644,584,898 plus `talmaIncRc` self 342,864,400; call edges from `sortSetSlot` (13,414,568 drops, 6,707,284 increments) and `sortI64Sift` (299,999 drops, 6,307,286 increments) | 66.29% of row (disjoint self sum 987,449,298 / 1,489,632,214) | sum of self `Ir` for two non-nested leaf symbols; `sortSetSlot` inclusive 1,046,336,304 (70.24%) and `sortI64` inclusive 1,478,076,750 (99.22%) are not used as the group share because they also contain sort logic and checked access self cost | `collections/lib/std/sort.talma:4-8,10-27,35-43`; `collections/lib/std/array.talma:45-49`; `benchmarks/workloads/sort_map/safe/sort_map.talma:89-101`; `docs/FINDINGS.md` F088 | measured share and measured call-tree attribution; the mechanism is the alias-returning `arrSet`/`sortSetSlot` handle convention and the per-call RC increment and drop; source reading ties the two leaf rows to those calls |
| representation and codegen (raw backend gap) | `raw-literal` | `scanGo` self 192,273,403 (96.88%), called 1x from `main`; `matchAt` inlined; no callee rows; `scanGo` self is a whole hot-function share, not a mechanism share | gap upper bound 54.98% vs Clang (109,111,260 / 198,463,911); 38.76% vs raw Rust (76,934,012 / 198,463,911) | measured gap to each matching reference as upper bound; internal codegen split not isolated | `benchmarks/workloads/literal_search/literal_search.talma:51-73` | measured reference gaps; the exact codegen cause inside `scanGo` is a hypothesis; test: emitted-code inspection or a bounded codegen variant with identical output |
| representation and codegen (raw backend gap) | `raw-sort` | `extractGo` self 54,166,539 (85.26%), called 1x from `main`; `sift` inlined; no callee rows; `main` self 9,216,994 (14.51%) includes fill, build, and sift; `extractGo` self is a whole hot-function share, not a mechanism share | gap upper bound 5.73% vs Clang (3,639,866 / 63,530,815); -1.93% vs raw Rust (Talma ahead by 1,224,643) | measured gap to each matching reference as upper bound; internal codegen split not isolated | `benchmarks/workloads/sort_map/sort_map.talma:36-73` | measured reference gaps; exact codegen cause is a hypothesis with the same emitted-code test |
| views or slices and general bulk stdlib operations | none of the six rows | no bulk `bufSetRangeFrom`/`bufRangeEq` or slice path is dominant in the six rows | no measured share in the six rows | not ranked | `collections/lib/std/buffer.talma:183-214` | no share claimed from these six rows |
| representation and codegen (boxed `Buffer`/`Array` field and access cost) | safe rows | boxed field reads exist inside `matchAt`/`scanGo`/`execGo`/`sortSetSlot` self rows | not separable by the six function-level annotations | mixed inside self rows; whole-row safe Rust gaps 69.40% (`safe-literal`), 69.90% (`safe-expr`), and 93.91% (`safe-sort`) are upper bounds and not attributed to this family | `collections/lib/std/buffer.talma:55-58`; `collections/lib/std/array.talma:40-55` | hypothesis; test: line-level annotation or a layout-variant binary with identical output |

Safe/raw per-symbol differences for `literal_search` and `sort_map`:

| workload | symbol | safe self `Ir` | raw self `Ir` | difference | note |
|---|---|---:|---:|---:|---|
| `literal_search` | `D$$literal_5fsearch$$scanGo` | 208,097,644 | 192,273,403 | +15,824,241 | present at least 5% in both rows; raw `scanGo` also contains inlined `matchAt` work |
| `literal_search` | `D$$literal_5fsearch$$matchAt` | 288,902,295 | no executed row | not comparable | symbol is present in the raw binary and inlined into `scanGo`; absence is not zero work |
| `sort_map` | `talmaDropT$$std_2farray$$Array` | 644,584,898 | no executed row | not comparable | safe-only drop row; raw source uses `malloc`/`free` directly |
| `sort_map` | `talmaIncRc` | 342,864,400 | no executed row | not comparable | safe-only RC row; raw binary has `talmaIncRc` symbol but no executed row |
| `sort_map` | `D$$std_2fsort$$sortSetSlot` | 248,169,508 | no executed row | not comparable | safe stdlib sort row; raw source uses pointer `sift`/`extractGo` |
| `sort_map` | `D$$std_2fsort$$sortI64Sift` | 232,258,219 | no executed row | not comparable | safe stdlib sort row; raw `sift` inlined into `extractGo` and `main` |
| `sort_map` | `D$$sort_5fmap$$extractGo` | no executed row | 54,166,539 | not comparable | raw-only row; safe source uses `std/sort` |
| `sort_map` | `main` | 36 | 9,216,994 | -9,216,958 | raw `main` contains inlined fill, build, and `sift`; safe `main` calls `std/sort` |

Selection rule and ranking:

| rank | structural mechanism group | gap row | like-for-like measured share or gap upper bound | matching reference gap | source references | general-mechanism and destination assessment |
|---:|---|---|---:|---:|---|---|
| 1 | borrow and ownership convention (alias-returning functions, non-escaping handles, RC/drop) | `safe-sort` | 66.29% disjoint self sum (987,449,298 / 1,489,632,214) | +1,398,895,584 vs safe Rust (93.91% of row) | `collections/lib/std/sort.talma:4-8,10-27,35-43`; `collections/lib/std/array.talma:45-49`; `benchmarks/workloads/sort_map/safe/sort_map.talma:89-101`; `docs/FINDINGS.md` F088 | general borrow/ownership mechanism; top like-for-like measured share; destination is the compiler ownership/RC pass and borrow calling convention in the narrow waist/core IR above the Cranelift CLIF backend; F088 is the tracker reference and is not claimed closed |
| 2 | inliner cost model and bounds-check elimination | `safe-literal` | `matchAt` disjoint self 57.45% (288,902,295 / 502,907,658); safe/raw gap upper bound 60.54% (304,443,747 / 502,907,658) | +349,033,858 vs safe Rust (69.40% of row) | `assembler/src/inline_pass.rs:36-39,352-363`; `benchmarks/workloads/literal_search/safe/literal_search.talma:86-110`; `collections/lib/std/buffer.talma:55-58` | general inliner/bounds mechanism across safe rows; `scanGo` inclusive 98.86% is not used because it includes scan loop work also present in raw `scanGo`; destination is the core-IR/waist inliner with a size/replication cost model and bounds-check hoisting/elimination above the Cranelift CLIF backend, replacing the 64-instruction post-expansion assembler cap |
| 3 | representation and codegen (raw backend gap) | `raw-literal` | gap upper bound 54.98% vs Clang (109,111,260 / 198,463,911); 38.76% vs raw Rust (76,934,012 / 198,463,911) | raw row is the compiler diagnostic | `benchmarks/workloads/literal_search/literal_search.talma:51-73` | general codegen mechanism; `scanGo` self 96.88% is a whole hot-function share, not a mechanism share; destination is core-IR loop/instruction-selection work above the Cranelift backend |
| 4 | inliner cost model and bounds-check elimination | `safe-expr` | 42.97% disjoint self sum (51,000,012 + 136,000,032 = 187,000,044 / 435,155,673) | +304,163,003 vs safe Rust (69.90% of row) | `benchmarks/workloads/expr_interp/safe/expr_interp.talma:16-17,101-137`; `collections/lib/std/array.talma:51-55` | same family as rank 2; `execGo`/`genGo` self also contains inlined `arrGet` guards mixed with loop logic |
| 5 | representation and codegen (raw backend gap) | `raw-sort` | gap upper bound 5.73% vs Clang (3,639,866 / 63,530,815); -1.93% vs raw Rust (Talma ahead by 1,224,643) | raw row is the compiler diagnostic | `benchmarks/workloads/sort_map/sort_map.talma:36-73` | same family as rank 3; `extractGo` self 85.26% is a whole hot-function share, not a mechanism share |
| — | views or slices and general bulk stdlib operations | none | no measured share in the six rows | — | `collections/lib/std/buffer.talma:183-214` | no share measured from these six rows |
| — | boxed `Buffer`/`Array` representation and access cost | safe rows | not separable by these function rows; whole-row safe Rust gaps 69.40% (`safe-literal`), 69.90% (`safe-expr`), and 93.91% (`safe-sort`) are upper bounds, not attributed | — | `collections/lib/std/buffer.talma:55-58`; `collections/lib/std/array.talma:40-55` | hypothesis; test: line-level annotation or layout-variant binary with identical output |
| — | `raw-json` | no positive gap | Talma 69,659,468 is 3,352,064 below raw Rust and 3,197,875 below Clang (-4.81% and -4.59%) | — | `benchmarks/workloads/json_filter/json_filter.talma:59-194` | not a gap row; parse/filter is 59.34% inclusive at `jArrayGo` and generation is 40.45% inclusive at `genGo` |

Ranking method: one like-for-like share rule applies across all families. Use
disjoint self `Ir` when rows isolate the mechanism; when rows do not isolate the
split, report the measured gap to the matching reference as an upper bound and
label the internal split as a hypothesis. Inclusive rows that contain
non-mechanism work are not used as mechanism shares. Rank families by this
like-for-like share or upper bound on each gap row where Talma trails the
matching Rust or Clang reference; the safe profile is the product target and raw
rows are the compiler diagnostic. Under this rule the borrow/ownership family
ranks first at 66.29% on `safe-sort`. The candidates that rank below it are
`safe-literal` `matchAt` at 57.45% disjoint self and the safe/raw gap at 60.54%
(304,443,747 / 502,907,658), `raw-literal` raw codegen at 54.98% vs Clang
(38.76% vs raw Rust), `safe-expr` inliner/bounds at 42.97%, and `raw-sort` raw
codegen at 5.73% vs Clang (-1.93% vs raw Rust). The shares distinguish these
groups; no tie is reported. The ranking rule's consistency is a reporting
convention, not a gate.

Recommended next structural tier: the general borrow and ownership convention
tier for alias-returning functions and non-escaping handles. The measured share
is 66.29% of `safe-sort`: disjoint self `Ir` of `Array` drop 644,584,898 and
`talmaIncRc` 342,864,400 (sum 987,449,298 / 1,489,632,214), with 13,414,568
drop calls and 6,707,284 `talmaIncRc` calls from `sortSetSlot`, and 299,999
drop calls and 6,307,286 `talmaIncRc` calls from `sortI64Sift`. Source
references are `collections/lib/std/sort.talma:4-8,10-27,35-43`
(`sortSetSlot`, `sortI64Sift`, `sortI64Extract`),
`collections/lib/std/array.talma:45-49` (`arrSet` returns an `Array` alias),
`benchmarks/workloads/sort_map/safe/sort_map.talma:89-101`, and
`docs/FINDINGS.md` F088. The general mechanism is a borrow calling convention
or ownership rule for alias-returning functions and non-escaping handles that
removes per-call RC increments and drops for owned handle aliases and the
identity-drop workaround. The expected waist or core-IR destination is the
compiler ownership/RC pass and borrow calling convention in the narrow
waist/core IR above the Cranelift CLIF backend (goal items 2 and 4, which place
borrow conventions in the waist design). F088 is the tracker reference; this
diagnostic does not claim F088 closed. No code is written in this increment.

Candidates below rank 1: inliner cost model and bounds-check elimination at
`safe-literal` `matchAt` 57.45% disjoint self with a safe/raw gap upper bound of
60.54% and 42.97% disjoint self sum on `safe-expr`; raw backend codegen at
54.98% Clang gap (38.76% raw Rust gap) on `raw-literal` and 5.73% Clang gap
(-1.93% raw Rust gap) on `raw-sort`. `raw-json` has no positive gap.
`views/slices` and boxed `Buffer`/`Array` layout have no separable measured
share in these six rows.

## Instrument limits and falsifier

Callgrind guest `Ir` includes process startup and input generation, and
Valgrind changes the execution environment. It does not measure wall time,
cycles, cache behavior, branch prediction, RSS, or line-level cost. Self rows
exclude callees; inclusive rows overlap; function-level rows do not separate
inlining boundaries, source call sites inside one function, or the components
inside a self row. The normalized pathname is one scratch path; totals are not
compared across different pathnames. One host and one session are measured.
Reference Clang and Rust binaries inline workload functions into `main`, so
symbol absence is a limit and is not counted as zero work. The -5 `Ir` offset
from the recorded `#110` preflight is size-invariant; attribution to pathname or
environment remains a hypothesis. Callgrind `Ir` below a reference total does
not establish a wall-time result.

Profile claim falsifiers: a nonzero Callgrind or annotation exit, missing
`PROGRAM TOTALS`, repeat total or self-row mismatch, Callgrind stdout mismatch
with native stdout, provenance mismatch for seed, source, binary, or flags,
a share not derived from the fresh annotation, a reference built at different
source or flags, symbol absence treated as zero work, or a claimed mechanism
not accounted for in the call tree.

Selection falsifier: the recommendation is refuted if a repeat under the
recorded conditions yields a different row share ordering, if a named mechanism
has no measured share on its named row, if a selection names a workload-specific
helper or recognizer, or if another named structural mechanism has a larger
measured share under the stated ranking rule. The ranking rule itself is a
selection convention for this diagnosis; it adds no gate or threshold.
