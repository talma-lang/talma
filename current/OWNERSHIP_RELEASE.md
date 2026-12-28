# talma_k20 candidate 1 ownership release record

## Scope and rotation

`talma_k20` is the candidate 1 release tier for the `F049`/`F070` long-lived
compiler-buffer tradeoff. It rotates `talma_k19` into retained
`tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; the
map holds 73 retained tiers) and keeps 71 files in `current/`. The
compiler-source change is limited to `current/lib/cmp/base.talma` (sha256
`3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`):
`bufGrow` and `listGrow` copy the old bytes to the new backing block, update
the state cell, and then call `free(oldData)`. The other 17
`current/lib/cmp/*.talma` modules and `current/src/compiler.talma` (sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) are
byte-identical to `tiers/talma_k19/`. Final backing blocks of surviving
buffers and lists, the 24-byte state cells, and source buffers stay
process-lifetime under the carried `F049`/`F070` debt.

New files are `current/OWNERSHIP_RELEASE.md`,
`current/test/k20_growth_ownership.talma`,
`current/test/k20_growth_release.py`, and
`current/test/k20_growth_policy.py`.

## Fixed-point protocols

The two fixed-point protocols are distinct and are recorded in the K20 gate as
separate arms.

Immediate-parent protocol (K20a, authoritative for k20):

- Baseline seed `tiers/talma_k19/frozen.clif` is 1351823 bytes sha256
  `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`.
- `P` compiles current source with `-I current/lib` to `clif_A`; build `A`
  from `clif_A`; `A` emits current source to `clif_B`; build `B` from
  `clif_B`; `B` emits current source to `clif_C`.
- Measured: `clif_A`, `clif_B`, `clif_C`, and `current/frozen.clif` are all
  1351978 bytes sha256
  `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`.
  `clif_A == clif_B == clif_C == current/frozen.clif`.
- Derivation: translator lowering rules in `src/compiler.talma` and the other
  18 modules are unchanged. A parent seed and a child built from the parent's
  emit translate the same source with the same rules, so a runtime-only
  `base.talma` change is expected to keep `clif_A == clif_B`. The K20a gate
  has fire-on-fault arms rejecting `clif_A != clif_B` and `clif_B != clif_C`.

Inherited shared bootstrap protocol (top of `current/check-step.sh`):

- Parent is `tiers/talma_k14/frozen.clif`, which lacks the k16 translator
  changes.
- Measured: `clif_A` is 1350580 bytes sha256
  `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92`;
  `clif_B` and `clif_C` equal `current/frozen.clif` at 1351978 bytes sha256
  `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`.
- The k14-bootstrap `clif_A != clif_B` pair is the inherited active-pass pair
  proving the k16 translator changes are present; the immediate-parent
  `clif_A == clif_B == clif_C` triple is the k20 runtime-only fixed-point pair.
- The shared bootstrap assertions and fault arms are preserved with updated
  k20 seed and source constants.

The base-only source allowlist remains enforced: only
`current/lib/cmp/base.talma` may change among `current/src/compiler.talma` and
`current/lib/cmp/*.talma`; a change to any translator module invalidates the
`clif_A == clif_B` premise and must fail K20a.

## Raw-alias audit

Audit scope is `current/src/compiler.talma` and all 18
`current/lib/cmp/*.talma` modules. Counts exclude export lists, definition
headers, and comments.

### `bufData` extraction sites (24)

| site | classification |
|---|---|
| `current/lib/cmp/base.talma:40` | old backing read inside `bufGrow` before copy and release; only local `oldData`, freed after copy/state store |
| `current/lib/cmp/base.talma:73` | post-growth state read in `bufPush`; new backing after growth |
| `current/lib/cmp/base.talma:83` | post-growth state read in `bufPushBytes`; new backing after growth |
| `current/src/compiler.talma:96` | terminal output write; handle not grown after extraction |
| `current/lib/cmp/diag.talma:55` | terminal diagnostic write; handle not grown after extraction |
| `current/lib/cmp/diag.talma:74` | terminal diagnostic write; handle not grown after extraction |
| `current/lib/cmp/elab.talma:351` | final buffer-to-tuple name extraction; handle not grown after extraction |
| `current/lib/cmp/elab.talma:367` | final buffer-to-tuple name extraction; handle not grown after extraction |
| `current/lib/cmp/lexer.talma:273` | final `TString` payload extraction at string close; handle not grown after extraction |
| `current/lib/cmp/loader.talma:119` | final encoded-id `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/loader.talma:135` | final mangled name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/loader.talma:415` | final error-detail `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/loader.talma:445` | terminal path read passed to `mlTryReadZ`; handle discarded after read |
| `current/lib/cmp/loader.talma:559` | final label `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/mono.talma:250` | final mangled name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/mono.talma:524` | final mangled constructor `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/names.talma:61` | final tag-name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/names.talma:73` | final drop-name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/names.talma:80` | final constructor-name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/names.talma:108` | final accessor-name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/parser.talma:114` | final `SByteList` payload extraction; handle not grown after extraction |
| `current/lib/cmp/prelude.talma:267` | terminal fresh-name check; on collision a new buffer is allocated in the recursive call, the old handle is not grown |
| `current/lib/cmp/rc.talma:886` | final temporary-name `(ptr,len)` tuple; handle not grown after extraction |
| `current/lib/cmp/rc.talma:906` | final temporary-name `(ptr,len)` tuple; handle not grown after extraction |

Counts: 3 base-internal sites (1 copy/release read, 2 post-growth reads) and 21
caller sites (4 terminal writes/reads, 17 escaped final pointer/slice
extractions). Every caller site is the terminal use of the handle; none keeps
the extracted pointer in a live variable across a later `bufPush`,
`bufPushBytes`, or `bufGrow` call on the same handle.

### `listData` extraction sites (19)

| site | classification |
|---|---|
| `current/lib/cmp/base.talma:246` | old backing read inside `listGrow` before copy and release; only local `oldData`, freed after copy/state store |
| `current/lib/cmp/base.talma:256` | post-growth state read in `listPush`; new backing after growth |
| `current/lib/cmp/elab.talma:544` | final switch-case list into `tSwitch`; handle not grown after extraction |
| `current/lib/cmp/elab.talma:801` | final match-case list into `tSwitch`; handle not grown after extraction |
| `current/lib/cmp/elab.talma:823` | final tuple-element list into `tTuple`; handle not grown after extraction |
| `current/lib/cmp/elab.talma:864` | final builtin-arg list into `tBuiltin`; handle not grown after extraction |
| `current/lib/cmp/elab.talma:935` | final indirect-call arg list; handle not grown after extraction |
| `current/lib/cmp/elab.talma:952` | final tail-indirect-call arg list; handle not grown after extraction |
| `current/lib/cmp/elab.talma:953` | final indirect-call arg list; handle not grown after extraction |
| `current/lib/cmp/elab.talma:973` | final tail-call arg list; handle not grown after extraction |
| `current/lib/cmp/elab.talma:974` | final call arg list; handle not grown after extraction |
| `current/lib/cmp/names.talma:114` | final `SList` payload extraction; handle not grown after extraction |
| `current/lib/cmp/parser.talma:91` | final `SList` payload extraction; handle not grown after extraction |
| `current/lib/cmp/rc.talma:190` | final rewritten case list; handle not grown after extraction |
| `current/lib/cmp/rc.talma:223` | final rewritten case list; handle not grown after extraction |
| `current/lib/cmp/rc.talma:705` | final rewritten case list; handle not grown after extraction |
| `current/lib/cmp/rc.talma:751` | final rewritten case list; handle not grown after extraction |
| `current/lib/cmp/rc.talma:1292` | final rewritten case list; handle not grown after extraction |
| `current/lib/cmp/reuse.talma:452` | final transmuted case list; handle not grown after extraction |

Counts: 2 base-internal sites (1 copy/release read, 1 post-growth read) and 17
caller finalization sites; no caller stores a `listData` pointer while the
list handle remains open for later growth.

### `bufPushBytes` source-alias sites (19 call sites)

| site | source pointer classification |
|---|---|
| `current/lib/cmp/diag.talma:39` | `mlDiagState` label pointer, distinct from destination diagnostic buffer |
| `current/lib/cmp/diag.talma:71` | error-detail pointer, distinct from destination diagnostic buffer |
| `current/lib/cmp/emit.talma:56` | wrapper forwarding caller slice; all 7 callers pass source-ident/data pointers, not `cwBuf` backing |
| `current/lib/cmp/loader.talma:131` | encoded-module-id slice, distinct from destination name buffer |
| `current/lib/cmp/loader.talma:134` | source identifier slice, distinct from destination name buffer |
| `current/lib/cmp/loader.talma:384` | root directory pointer from module context, distinct from destination path buffer |
| `current/lib/cmp/loader.talma:389` | module-id slice, distinct from destination path buffer |
| `current/lib/cmp/loader.talma:396` | module-id slice, distinct from fresh label buffer |
| `current/lib/cmp/loader.talma:412` | module-id slice, distinct from fresh detail buffer |
| `current/lib/cmp/loader.talma:426` | root directory slice, distinct from growing detail buffer |
| `current/lib/cmp/mono.talma:224` | `Surface` ident slice, distinct from destination mangling buffer |
| `current/lib/cmp/mono.talma:232` | `Surface` ident slice, distinct from destination mangling buffer |
| `current/lib/cmp/mono.talma:248` | source name slice, distinct from fresh mangling buffer |
| `current/lib/cmp/mono.talma:522` | source constructor-name slice, distinct from fresh mangling buffer |
| `current/lib/cmp/names.talma:45` | source slice tail after first byte, distinct from destination name buffer |
| `current/lib/cmp/names.talma:52` | source slice tail after first byte, distinct from destination name buffer |
| `current/lib/cmp/names.talma:60` | source variant-name slice, distinct from fresh tag-name buffer |
| `current/lib/cmp/names.talma:72` | source type-name slice, distinct from fresh drop-name buffer |
| `current/lib/cmp/rc.talma:885` | source name slice, distinct from fresh temporary-name buffer |

Counts: 19 call sites across 7 files. No call site passes
`(bufData b)` of the destination handle as `src`; therefore `bufPushBytes`
never reads a source slice that `bufGrow` just freed. Callers that pass a
previous synthesized buffer's final pointer (for example a name from
`mlEncodeId`) pass a different buffer's final backing, not the destination's
old backing.

### Conclusion

The audit conclusion is no live raw `bufData` or `listData` alias to old backing survives a growth on
the same handle. The 5 base-internal sites are the copy/release reads and
post-growth state reads; the 38 caller extraction sites are terminal
finalizations or reads after which the handle is not grown; the 19
`bufPushBytes` call sites use source pointers distinct from the destination
handle. The audit finds 0 live-alias sites and 0 source-alias sites. A live
alias would have required either a caller binding `bufData`/`listData` before a
later growth on the same handle, or a `bufPushBytes` call with `src` inside the
destination's old backing; neither pattern occurs in the audited source.

## Fixture and release evidence

Fixture `current/test/k20_growth_ownership.talma` exercises empty buffer, single
buffer, repeated buffer growth (20 single-byte pushes), repeated `bufPushBytes`
growth (3+3+3 bytes), empty list, single list, and repeated list growth (20
pushes). All initial capacities are at least 1; cap-0 growth is excluded. It
checks final content, `bufLen`/`listLen`, `listGet`, and same-handle equality
after growth, prints `K20 GROWTH OK`, and exits 0. The expected child totals
are malloc=26, free=12, live=14 (12 growth releases = 5 buffer + 2
`bufPushBytes` + 5 list growths).

Runner `current/test/k20_growth_release.py` builds the selected seed compiler,
compiles the fixture against the selected lib under an LD_PRELOAD malloc/free
interposer, and validates content, handle equality, release count, and zero
invalid/double free. It runs Valgrind `--leak-check=no` on the fixture binary.

`(measured)` Parent `tiers/talma_k19/frozen.clif` with
`tiers/talma_k19/lib` and `--expect-fail`: output `K20 GROWTH OK`, exit 0,
malloc=26 free=0 live=26 invalid_free=0 double_free=0, release assertion
failed as expected. Child `current/frozen.clif` with `current/lib` and
`--expect-pass`: output `K20 GROWTH OK`, exit 0, malloc=26 free=12 live=14
invalid_free=0 double_free=0, release assertion passed. Fault compiler built
from current compiler source with the two `(let _ (free oldData)` calls in
`base.talma` replaced by `(let _ 0)`: child fixture malloc=26 free=0 live=26,
release assertion failed as expected. Valgrind on the child fixture reports
`VALGRIND status=ran tool=valgrind-3.28.1 args=--leak-check=no
invalid_access=none errors=0 contexts=0 leak_check=no
leak_cleanliness=not_asserted`.

Exact commands:

```sh
python3 -B current/test/k20_growth_release.py --root "$PWD" --seed tiers/talma_k19/frozen.clif --lib tiers/talma_k19/lib --expect-fail
python3 -B current/test/k20_growth_release.py --root "$PWD" --seed current/frozen.clif --lib current/lib --expect-pass
```

## Before and after compiler evidence

### Multi-compile fixed-input series

Instrument: `current/test/multi_compile.py` with the fixed input
`current/test/k14_select_probe.talma` sha256
`c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`, one
warm-up plus N=6 measured cycles, two independent runs, fixed 33-character
scratch root, `LC_ALL=C`, libc malloc/free interposer, and bounded Valgrind
`--leak-check=no` on cycles 0..2.

`(measured)` Before, parent `tiers/talma_k19/frozen.clif` with
`tiers/talma_k19/lib`:

| cycle | malloc | free | live | live_delta | live_requested_bytes | live_bytes_delta | peak_requested_bytes | peak_rss_kib |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27169 | 0 | 27169 | 0 | 987664 | 0 | 987664 | 35628 |
| 1 | 54338 | 0 | 54338 | 27169 | 1975328 | 987664 | 1975328 | 36908 |
| 2 | 81507 | 0 | 81507 | 54338 | 2962992 | 1975328 | 2962992 | 38188 |
| 3 | 108676 | 0 | 108676 | 81507 | 3950656 | 2962992 | 3950656 | 39468 |
| 4 | 135845 | 0 | 135845 | 108676 | 4938320 | 3950656 | 4938320 | 40748 |
| 5 | 163014 | 0 | 163014 | 135845 | 5925984 | 4938320 | 5925984 | 42028 |
| 6 | 190183 | 0 | 190183 | 163014 | 6913648 | 5925984 | 6913648 | 43308 |

Before output equality all 7 cycles match production and cycle 1 sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes); zero invalid/double free; `series_identical=yes`; control peak RSS
spread 248 KiB; Valgrind `invalid_access=reported errors=63 contexts=5`
(`63 errors from 5 contexts`).

`(measured)` After, child `current/frozen.clif` with `current/lib`:

| cycle | malloc | free | live | live_delta | live_requested_bytes | live_bytes_delta | peak_requested_bytes | peak_rss_kib |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27169 | 62 | 27107 | 0 | 944240 | 0 | 958944 | 43940 |
| 1 | 54338 | 124 | 54214 | 27107 | 1888480 | 944240 | 1903184 | 45220 |
| 2 | 81507 | 186 | 81321 | 54214 | 2832720 | 1888480 | 2847424 | 46244 |
| 3 | 108676 | 248 | 108428 | 81321 | 3776960 | 2832720 | 3791664 | 47524 |
| 4 | 135845 | 310 | 135535 | 108428 | 4721200 | 3776960 | 4735904 | 48804 |
| 5 | 163014 | 372 | 162642 | 135535 | 5665440 | 4721200 | 5680144 | 50084 |
| 6 | 190183 | 434 | 189749 | 162642 | 6609680 | 5665440 | 6624384 | 51108 |

After output equality all 7 cycles match production and cycle 1 sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes); zero invalid/double free; `series_identical=yes`; control peak RSS
spread 40 KiB; Valgrind `invalid_access=reported errors=63 contexts=5`
(pre-existing compiler field-read paths, same context count as before).
Per-cycle release: free count rises by 62 blocks and freed requested bytes by
43424 bytes on every compile cycle (cycle 6 free=434 = 7 x 62 including
warm-up); live growth per cycle drops from 27169 to 27107 blocks and from
987664 to 944240 requested bytes. `OUTCOME T-C3=not met
reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread,valgrind_invalid_access_reported`.
The outcome records that no target is marked met.

### Self-compile exit-heap attribution

Instrument: `current/test/heap_attribution.py` with the fixed 33-character
scratch root, libc malloc/free interposer, no Valgrind.

| run | malloc | free | live | requested_bytes | freed_requested_bytes | live_requested_bytes | size classes | caller symbols |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| before `tiers/talma_k19/frozen.clif` + k19 lib/source | 2468649 | 56 | 2468593 | 88864584 | 2240 | 88862344 | 72 | 169 |
| after `current/frozen.clif` + current lib/source | 2468146 | 9239 | 2458907 | 88876856 | 3952256 | 84924600 | 70 | 169 |

Both runs partition live blocks and live requested bytes exactly across size
classes and caller symbols with `unknown_blocks=0 unknown_bytes=0`; the
changed run has caller live `listGrow` 7334 blocks (2071808 bytes) and
`bufGrow` 185 blocks (2133152 bytes) versus before 8875 (3648704 bytes) and
305 (4250624 bytes).

Cross-pair reconciliation (same instrument and conditions, fixed 33-character
root, `LC_ALL=C`, libc interposer, no Valgrind; the optional `--expected-emit`
argument checks emitted CLIF against the named expected seed and the default
without it keeps the strict emitted == selected `--seed` check):

| seed runtime | source/lib tree | malloc | free | live | requested_bytes | freed_requested_bytes | live_requested_bytes |
|---|---|---:|---:|---:|---:|---:|---:|
| k19 | k19 | 2468649 | 56 | 2468593 | 88864584 | 2240 | 88862344 |
| k20 | k19 | 2468649 | 9236 | 2459413 | 88864584 | 3951904 | 84912680 |
| k19 | k20 | 2468146 | 56 | 2468090 | 88876856 | 2240 | 88874616 |
| k20 | k20 | 2468146 | 9239 | 2458907 | 88876856 | 3952256 | 84924600 |

Exact cross-pair commands:

```sh
python3 -B current/test/heap_attribution.py --root "$PWD" --seed current/frozen.clif --lib tiers/talma_k19/lib --source tiers/talma_k19/src/compiler.talma --expected-emit tiers/talma_k19/frozen.clif --out /tmp/k20_heap_x1.txt
python3 -B current/test/heap_attribution.py --root "$PWD" --seed tiers/talma_k19/frozen.clif --lib current/lib --source current/src/compiler.talma --expected-emit current/frozen.clif --out /tmp/k20_heap_x2.txt
```

The expected emitted CLIF for the first command is `tiers/talma_k19/frozen.clif`
(1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`);
for the second it is `current/frozen.clif` (1351978 bytes sha256
`70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`).
K20c runs both commands, validates both reports, and checks the totals below
and the 9180/3949664 reconciliation.
Release count versus candidate 1 upper bound: the proposal bound is up to
9180 blocks (305 `bufGrow` + 8875 `listGrow`) and up to 7899328 bytes
(4250624 + 3648704). On identical k19 source, the k20 runtime frees
9236 - 56 = 9180 blocks (equal to the block upper bound) and
3951904 - 2240 = 3949664 requested bytes (below the byte upper bound). On the
current k20 source tree, the child frees 9239 - 56 = 9183 blocks and
3952256 - 2240 = 3950016 bytes; the extra 3 blocks are the measured source
text effect on growth calls (k20 runtime with current source 9239 free versus
k20 runtime with k19 source 9236 free), and both block and byte releases stay
inside the recorded bound once that source delta is stated. The before-to-after
live reduction is 2468593 - 2458907 = 9686 blocks = 9183 released blocks + 503
fewer net allocations; the 503 difference is measured from the source-text
cross-pair (k19 runtime with current source malloc 2468146 versus 2468649),
not attributed to release.

### Compiler benchmark regeneration and policy deviation

`current/COMPILER_BENCHMARK.md` records the regenerated k20 compiler benchmark
under parent `tiers/talma_k14/frozen.clif` (1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`) and child
`current/frozen.clif` (1351978 bytes sha256
`70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`) with
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k14/frozen.clif --out current/COMPILER_BENCHMARK.md`,
one warm-up, N=9, same host and session, 4 GB vmem and 60 s per process caps,
quiet check, and no timing pass/fail threshold. Measured self-compile values:
median wall time 0.187995 s to 0.171137 s (`-8.97%`), peak RSS 118380 KiB to
113632 KiB (`-4.01%`), malloc 2478907 to 2468146 (`-0.43%`), free 55 to 9239
(`+16698.18%`), live 2478852 to 2458907 (`-0.80%`), requested bytes 88921992
to 88876856 (`-0.05%`). The record path is `current/COMPILER_BENCHMARK.md`;
`current/test/compiler_benchmark_policy.py` requires that exact record row so
a temporary `--out` path cannot be committed.

Policy deviation: candidate 1 intentionally increases `self-compile free`
because `bufGrow`/`listGrow` release old backing blocks. The compiler benchmark
policy therefore special-cases only `self-compile free`: it requires the child
free count to exceed the parent free count and does not apply the 10% relative
increase margin to that row. Every other matched metric keeps the 10% margin,
the child self-compile median must remain below the parent, and the no-timing
threshold and no-CI-timing assertions and all benchmark policy fault arms stay
intact. This is the recorded accepted measured tradeoff, mirrored in
`current/FREEZE_READINESS.md`.

## Valgrind and instrument limits

Bounded Valgrind `--leak-check=no` on the growth fixture binary is clean
(0 errors from 0 contexts). Multi-compile Valgrind `--leak-check=no` on cycles
0..2 reports 63 errors from 5 contexts, the same pre-existing invalid-read
context count as k19, with no new invalid access or double-free in the changed
path; the interposer reports zero invalid free and zero double free on all 14
driver cycles (7 before, 7 after). Compiler-binary Valgrind is not a leak-check
instrument; `--leak-check=no` cannot assert leak cleanliness.

Instrument limits: the libc `malloc`/`free` interposer sees only libc
`malloc` and `free` calls and requested bytes; it does not intercept `calloc`,
`realloc`, `mmap`, or non-libc storage, cannot see overreads, and cannot
measure phase time. Caller attribution uses the nearest preceding ELF text
symbol, merges inlined or tail-called sites, and has no call stack or DWARF.
Peak RSS includes loader, runtime, and the interposer table. The compilers
carry pre-existing invalid field-read paths reported by Valgrind. Measurements
are single-host single-session; the fixed 33-character scratch root fixes
argument lengths so buffer-growth counts are comparable across runs. Cross-pair
runs use the same staged fixed-length paths and selected seed/lib/source args.

## Outcome, findings, and falsifier

`OUTCOME T-C3=not met`. The release is 9180 blocks on identical source and 9183
blocks on the current source tree, far below the replacement T-C3 requirement
of returning live blocks and live requested bytes to the post-warm-up baseline
with zero per-cycle growth, stable peaks, output equality, validity, positive
allocation, and closed persistent-state enumeration. `T-C4` remains dropped
from the active target table. `F049` and `F070` remain `carried` open debt with
their historical k1/k18 text, source keys, carried-disposition prefix,
instrument limits, falsifier, and decision request preserved; k20 adds the
measured release evidence. `F079` remains resolved with `closure:3`; `rows=79`
and `closure=3` are retained.

Falsifier: a live raw alias found by the audit or a new invalid access,
double-free, content mismatch, or output difference after release; a measured
release outside the candidate 1 bound after the stated source delta;
`clif_A != clif_B` under the immediate-parent protocol (runtime-only source
allowlist violation) or `clif_B != clif_C`; a fault compiler with the two
`free oldData` calls removed that passes the release assertion; an inherited
pin, assertion, or fault arm weakened; or any marked-met claim without the
recorded measurement and conditions.

# talma_k21 output and source-buffer release record

## k21 scope and rotation

`talma_k21` is candidate 2 rung 1 of the buffer release ladder. It rotates
`talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71,
71 pinned sha256 rows; 74 retained tiers after rotation), keeps 73 files in
`current/`, and adds `current/test/k21_release.py` and
`current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`). The
compiler source allowlist is exactly `current/src/compiler.talma` (sha256
`12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`),
`current/lib/cmp/loader.talma` (sha256
`51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and
`current/lib/cmp/base.talma` (sha256
`bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`).
There are 18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`;
19 compiler source files with `src/compiler.talma`); the other 16 modules are
byte-identical to `tiers/talma_k20/`. The retained k20 seed is 1351978 bytes sha256
`70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`, and the
retained k20 `current/lib/cmp/base.talma` sha256 is
`3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`.

The two releases happen after the terminal output `write` in
`current/src/compiler.talma` `main`: the output buffer state cell and final
backing block are freed by `mlFreeOutputBuffer`, and the final source buffers
and their loader-owned source list are freed by `mlFreeSourceBuffers`.
`current/lib/cmp/base.talma` `readAllGo` frees each abandoned growth buffer
after its copy. There is no process-exit registry, no arena, no ADT root drop,
no raw tuple scratch release, and no change to emit, elab, typecheck, parser,
lexer, rc, mono, unroll, prelude, names, types, borrow, or reuse.

## k21 fixed-point protocols

The immediate-parent protocol is authoritative for k21. Parent seed
`tiers/talma_k20/frozen.clif` compiles the current source with `-I current/lib`
to `clif_A`; `A` built from `clif_A` emits `clif_B`; `B` built from `clif_B`
emits `clif_C`. Measured `clif_A`, `clif_B`, `clif_C`, and
`current/frozen.clif` are all 1354548 bytes sha256
`46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`;
`clif_A == clif_B == clif_C == current/frozen.clif`. The translation rules are
byte-identical to k20, so the runtime-only release edits keep
`clif_A == clif_B` under the immediate-parent protocol. K21a fire-on-fault arms
reject `clif_A != clif_B` and `clif_B != clif_C`.

The inherited shared-bootstrap active-pass protocol from
`tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` because the k14 parent
lacks the k16 translator changes. Measured `clif_A` is 1353150 bytes sha256
`af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585`,
and `clif_B == clif_C == current/frozen.clif`. Both fixed-point protocols are
recorded distinctly and their existing fault arms are preserved.

## k21 lifetime proofs

Output buffer:

- Owner: `buf` is created once by `bufNew 4096` in `current/src/compiler.talma`
  `main`, threaded through `cwMake`, `cwWithBuf`, and `cwFreshV` as a raw tuple
  field, and `cwBuf` returns the same state cell throughout `emitProgram`.
- Last read: `(write 1 (bufData buf) (bufLen buf))` passes the backing bytes
  and length to the external `write`; after `write` returns, no code reads
  `buf`, `bufData buf`, `cwf`, or any `cw*` raw tuple. `mlFreeOutputBuffer`
  reads `bufData buf` once, frees the final backing block, then frees the
  state cell.
- No escaping pointer: `bufData` is not stored in any live field; `cw*` raw
  tuples are not freed in this tier and are not read after `write`; the
  released backing block and state cell are not referenced by return value
  `0`. The `cw*` raw tuples, `out0` tuple cells, and other allocations are not
  freed in this tier.

Source buffers:

- Owner: each final source pointer is the malloc result from `readAll` or
  `readAllGo`, registered once at the loader point after `r` is obtained in
  `mlLoadModule` (covering both the direct root path and `mlSearchModuleFile`)
  or after `readAll 0` in `mlLoadProgram`. The loader context is a 13-word
  record with the source list at offset 96 (`mlAlloc 13`, `(listNew 8)` at
  offset 96), and loaded modules are deduplicated by `mlFindModByIdentity`, so
  each buffer appears once. `readAllGo` owns and frees each abandoned growth
  buffer after its `memcpy`.
- Last read: tokens, surface nodes, terms, and loader slices hold raw `ptr`/
  `len` slices into the source buffers (ownership-model rule 4, unowned);
  their last reads occur during parse, elab, typecheck, and emit, before the
  terminal output `write`. Nothing reads a source slice after `write` returns,
  and `main` runs no destructor or diagnostic after `write`. `mlFreeSourceBuffers`
  frees each recorded final source pointer once, then the list backing block,
  then the state cell.
- No escaping pointer: the source list stores only base pointers; no raw slice
  is retained as an owned handle; `tgtP` and `tgtL` are consumed by
  `emitTargetMarker` before `write`. Module records, path and label buffers,
  `mlTryReadZ` and `readAll` result tuples, diagnostic buffers, ADT cells,
  borrow tables, and transient builders are not freed in this tier.
  `mlLoadProgram` returns a 4-tuple `(tuple forms tgtP tgtL srcs)` to its two
  callers, `current/src/compiler.talma` `main` and
  `current/test/multi_compile_driver.talma` `compileOnce`.

## k21 fixed-input release evidence

Instrument: `current/test/k21_release.py` driving `current/test/multi_compile.py`
on fixed input `current/test/k14_select_probe.talma` (3973 bytes, sha256
`c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`) with one
warm-up, N=6 measured cycles, two independent runs, `LC_ALL=C`, the libc
`malloc`/`free` interposer, and bounded Valgrind `--leak-check=no`. Output is
16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` on every
cycle and equals production output.

Parent `tiers/talma_k20/frozen.clif` with `tiers/talma_k20/lib` and its
retained driver has cycle 0 `malloc=27169 free=62 live=27107 requested_bytes=987664
freed_requested_bytes=43424 live_requested_bytes=944240`, and cycle 6
`malloc=190183 free=434 live=189749 live_delta=162642 freed_requested_bytes=303968
live_requested_bytes=6609680 live_bytes_delta=5665440`. Child `current/frozen.clif`
with `current/lib` has cycle 0 `malloc=27171 free=62 live=27109 requested_bytes=987768
freed_requested_bytes=43424 live_requested_bytes=944344`, cycle 1
`malloc=54342 free=129 live=54213 live_delta=27104 freed_requested_bytes=185264`,
and cycle 6 `malloc=190197 free=464 live=189733 live_delta=162624
freed_requested_bytes=894464 live_requested_bytes=6019912 live_bytes_delta=5075568`.
The marker snapshot precedes the release inside the same compile, so the cycle 0
snapshot records the pre-release `free=62`; the release of the preceding compile
appears in the next snapshot. On measured cycles 1 through 6 the child free
count increases by 5 blocks and the freed requested bytes increase by 98416
bytes per cycle relative to k20, matching the derived fixed-input release bound
of 5 blocks and 98416 bytes (source 65536 + output backing 32768 + output state
24 + list backing 64 + list state 24). Zero invalid free and zero double free
hold on all cycles, both runs are series-identical, each measured cycle performs
positive allocation, and `OUTCOME T-C3=not met` remains.

Three fault variants built from scratch copies of the current source fail the
child release assertion for the fixed input: output-only fault removes 3 blocks
and 65624 bytes per cycle (source plus list release remains), source-only fault
removes 2 blocks and 32792 bytes per cycle (output release remains), and
all-removed fault removes 0 blocks and 0 bytes beyond parent k20 growth release.
The runner records `fault_output`, `fault_source`, and `fault_all` with
`assertion=failed-as-expected`.

## k21 self-compile heap-attribution evidence

Instrument: `current/test/heap_attribution.py` with the fixed 33-character
scratch root, libc `malloc`/`free` interposer, and no Valgrind. Parent k20:
`malloc=2468146 free=9239 live=2458907 requested_bytes=88876856
freed_requested_bytes=3952256 live_requested_bytes=84924600`, partition 70 size
classes, 169 caller symbols, `unknown_blocks=0 unknown_bytes=0`. Child k21:
`malloc=2474395 free=9276 live=2465119 requested_bytes=89077216
freed_requested_bytes=7688592 live_requested_bytes=81388624`, partition 69 size
classes, 168 caller symbols, `unknown_blocks=0 unknown_bytes=0`; two consecutive
reports are byte-identical.

Cross-pairs separate source text from release. Child k21 runtime on retained k20
source (`--seed current/frozen.clif --lib tiers/talma_k20/lib --source
tiers/talma_k20/src/compiler.talma --expected-emit tiers/talma_k20/frozen.clif`)
gives `malloc=2468150 free=9267 live=2458883 requested_bytes=88877344
freed_requested_bytes=7688304 live_requested_bytes=81189040`, a release of 28
blocks and 3736048 bytes including the two source-list growth old backing
blocks (64 + 128 bytes) relative to k20 on identical source. Parent k20 runtime
on current k21 source (`--seed tiers/talma_k20/frozen.clif --lib current/lib
--source current/src/compiler.talma --expected-emit current/frozen.clif`) gives
`malloc=2474391 free=9248 live=2465143 requested_bytes=89076728
freed_requested_bytes=3952544 live_requested_bytes=85124184`; the current seed
emits the same CLIF and the extra mallocs are the source list state and backing
blocks.

Fault seeds built with the parent k20 compiler from mutated current source
measure, under `--expected-emit current/frozen.clif`:

| seed | malloc | free | live | freed_requested_bytes | live_requested_bytes |
|---|---:|---:|---:|---:|---:|
| output-only fault | 2474395 | 9274 | 2465121 | 5591416 | 83485800 |
| source-only fault (readAllGo free kept) | 2474395 | 9255 | 2465140 | 6246520 | 82830696 |
| all-removed fault | 2474395 | 9250 | 2465145 | 3952736 | 85124480 |

Child minus output-only fault is 2 blocks and 2097176 bytes (output backing
2097152 + state 24). Child minus source-only fault is 21 blocks and 1442072
bytes (19 final source buffers 1441792 + list backing 256 + list state 24).
Child minus all-removed fault is 26 blocks and 3735856 bytes (2 output + 19
final source + 3 readAllGo growth 196608 + 2 source list final), matching the
derived total release bound of 26 blocks and 3735856 bytes. Output-only fault
minus all-removed fault is 24 blocks and 1638680 bytes (19 final + 3 growth +
2 list). The all-removed fault free count is 9250 rather than k20's 9239: the
retained k20 runtime on the longer k21 source already has free=9248 (9 blocks,
288 bytes from source-text growth effects), and the retained source-registration
list growth adds 2 blocks and 192 bytes; this source-text difference is
measured by the cross-pairs and is not a release delta.

## k21 valgrind and instrument limits

Fixed-input driver Valgrind `--leak-check=no` cycles 0..2 reports `63 errors
from 5 contexts` for both parent k20 and child k21, matching the pre-existing
pin with no new invalid access, double-free, or context; the release path is
clean. Growth fixture Valgrind remains `0 errors from 0 contexts`.

Self-compile compiler-binary Valgrind `--leak-check=no`: parent k20 compiling
k20 source reports `30729 errors from 52 contexts`; child k21 compiling k20
source reports the same `30729 errors from 52 contexts`; parent k20 and child
k21 compiling current k21 source both report `30772 errors from 52 contexts`.
The 43-error difference is measured as a source-text effect: the invalid
field-read count scales with the compiled source text, the context count is
unchanged at 52, parent and child are identical on the same source, and no new
invalid access or double-free appears in the release path. Valgrind
`--leak-check=no` does not assert leak cleanliness. The interposer counts only
libc `malloc` and `free` and requested bytes; it does not intercept `calloc`,
`realloc`, or `mmap`, does not see overreads, and does not claim RSS or
allocator overhead.

## k21 compiler benchmark and policy deviation

`current/COMPILER_BENCHMARK.md` is regenerated with parent
`tiers/talma_k14/frozen.clif` and child `current/frozen.clif` under one warm-up
and N=9 on the same host and session. Measured parent to child: self-compile
median wall time 0.185792 s to 0.171022 s (`-7.95%`), peak RSS 118372 KiB to
114680 KiB, malloc 2485184 to 2474395, free 55 to 9276 (`+16765.45%`), live
2485129 to 2465119, and requested bytes 89122040 to 89077216. Only
`self-compile free` is exempt from the 10% relative-increase check and is
required to increase; every other metric stays at or below 10% relative
increase, the child self-compile median stays below the parent, no timing
pass/fail threshold is added, and all benchmark fault arms remain. The record
row is `| record | \`current/COMPILER_BENCHMARK.md\` |` and no `/tmp/` record
path is committed.

## k21 outcome, findings, and falsifier

`OUTCOME T-C3=not met` on both the self-compile and fixed-input evidence; no
target is marked met, and the active milestone target table is unchanged.
`F049` and `F070` remain `carried` with k21 release evidence and reproducer
pointers while preserving historical k1, k18, k19, and k20 text and source
keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are
retained. `T-C4` remains dropped from the active target table. K21a covers
rotation, 71 pinned sha256 rows, the three-file source allowlist, immediate
parent equality with both inequality fault arms, the inherited active-pass
guard, and allowed and disallowed source-change fault arms; K21b covers the
lifetime and policy record positive and fault arms; K21c covers fresh
self-compile heap attribution child versus parent and the three fault seeds,
fixed-input multi-compile child versus parent, output equality, zero invalid or
double free, and Valgrind; K21d covers policy, history, root, milestone,
findings, docs, and benchmark fault arms, including preserved k20 arms.

Falsifier: a new invalid access or double-free in the release path, any
Valgrind context count increase, a clif_A/clif_B/clif_C mismatch under either
protocol, a measured release outside 26 blocks or 3735856 bytes on self-compile
or outside 5 blocks or 98416 bytes per fixed-input cycle, a fault compiler that
passes the release assertion, a partition sum mismatch or non-deterministic
report, a compiler benchmark non-free metric above 10% relative increase or a
child median not below parent, a weakened inherited assertion or fault arm, or
a positive T-C3 marked-met claim without the recorded conditions.

# talma_k24 vt_tables raw-record release and candidate 2 slice 2 deferral

## k24 scope and rotation

`talma_k24` is the `vt_tables` raw-record release tier. It rotates
`talma_k23` into retained `tiers/talma_k23/` (78 files, copy identity 78/78,
78 pinned sha256 rows; the repository holds 77 retained tiers), keeps 80 files
in `current/`, and adds `current/test/k24_release.py` (emitting
`K24 RELEASE OK`) and `current/test/k24_release_policy.py` (emitting
`K24 RELEASE POLICY OK`). Among the 19 compiler source files (18
`current/lib/cmp/*.talma` modules, 17 others plus `base.talma`, and
`current/src/compiler.talma`) exactly 2 changed compiler-source files differ
from `tiers/talma_k23/`: `current/lib/cmp/types.talma` (sha256
`1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16`) and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`). The other
17 `current/lib/cmp/*.talma` modules are byte-identical to
`tiers/talma_k23/`. `current/test/multi_compile_driver.talma` calls the same
release helper once per compile cycle after `talma_mc_cycle` and the terminal
release calls. There is no change to translation, elaboration, type checking,
or emit lowering. `current/frozen.clif` is 1358090 bytes sha256
`7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`; the
retained k23 seed is 1357044 bytes sha256
`c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`.

## k24 candidate 2 slice 2 deferral

`candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) is
explicitly deferred, not completed and not waived. It is not closed by this
tier.

Rationale: candidate 2 slice 2 requires escape analysis over raw builder handles
across the compiler. The source has 174 call expressions matching
`(bufNew`/`(listNew` across the 19 compiler source files (175 including the
multi-compile driver's `bufNew`) and 206 source lines containing
`bufNew`/`bufGrow`/`listNew`/`listGrow` references across those 19 files. The
`raw_buf_list` family holds 244228 live blocks / 9713408 live bytes
(`current/LIVE_HEAP_CLASSIFICATION.md:275`) that combine surviving final
backing blocks, state cells, and transient builders. The libc interposer cannot
separate escaping from non-escaping handles or prove which handles reach stored
trees, `vt`, Program entries, loader records, or emitted output, so a bounded
release cannot pass its proof obligation without a compiler-side escape-analysis
and owner-handle mechanism. The `vt_tables` row is a single caller symbol with
one raw 56-byte record type (`current/lib/cmp/types.talma:307-316`) and a
closed proof checklist at `current/LIVE_HEAP_CLASSIFICATION.md:445`.

Owner: long-lived compiler ownership, cleanup, and memory safety objective
(carried `F049`/`F070`).

Trigger: a bounded charter that introduces compiler-side transient-builder
escape analysis or an explicit raw owner-handle contract, or a named consumer
requirement for transient-builder release.

Remaining-debt note: non-escaping transient builders from the base
`buf*`/`list*` helpers and their escape classification remain unreleased;
candidate 2 is not closed by this deferral, and `T-C3` remains not met.

Candidate 3 status: candidate 3 root-drop implementation has not started;
this tier does not implement candidate 3 root-drop paths. The next
candidate-3 charter may begin only after this audited deferral is landed.

## k24 vt_tables ownership contract and audit

- `vEntry` remains a raw `malloc 56` record (`current/lib/cmp/types.talma:307-316`),
  not an A4 header cell. `freeVtEntries` calls raw `free` on the base pointer
  once per record and does not call `talmaIncRc`, `talmaDecRc`, or any
  `talmaDrop<T>`.
- The `vt` list is created once by `expandDataDecls` at
  `current/lib/cmp/data.talma:309-310` with `(listNew 16)`, and each variant
  pushes one `vEntry` after the duplicate check at
  `current/lib/cmp/data.talma:230,257`. `vEntry` is called only at
  `current/lib/cmp/data.talma:257`; the duplicate-name check rejects an
  existing variant name before `listPush`, and each accepted push stores a
  freshly allocated 56-byte record pointer, so the list contains no duplicate
  pointer and no other `vEntry` allocation site exists.
- Every `vtFind`, `vtFindByTag`, `vtFindParent`, and `vtTypeTag` result and
  every `vt` use after `emitProgram` was audited. The call sites are:
  `current/lib/cmp/elab.talma:49` (`vtFindParent` returns 0/1),
  `elab.talma:712` (`vtFind` result read immediately for arity, parent slices,
  variant slices, fields list, and tag; `buildMatchBinds` turns the slices and
  fields into accessor slices and a `Term`; the `vEntry` pointer itself is not
  stored), `elab.talma:758` (reads `veTnp`/`veTnl` scalar slices),
  `elab.talma:813` (`vtFindByTag` result read for parent slices and reduced to
  a 0/1 immediate-variant predicate), `current/lib/cmp/reuse.talma:41`
  (`vtFindByTag` result read for variant slices and reduced by
  `resultIsCtorOf` to 0/1), `reuse.talma:73,164` (`listGet vt` results read for
  fields/constructor slices and reduced to 0/1), `current/lib/cmp/rc.talma:415`
  (`listGet vt` result read for variant slices and fields, reduced to an
  accessor slot integer), `current/lib/cmp/data.talma:432,485,574,591` (walker
  synthesis reads variant fields and slices into synthesized Surface forms),
  and `current/lib/cmp/types.talma:343,429,777,798,820,843,859` (internal `vt`
  traversals read scalar or slice fields). `current/lib/cmp/emit.talma:552-553`
  stores the `vt` list handle in `emitCtx`, not a `vEntry` pointer, and
  `emit.talma:1144` calls `vtTypeTag`, which returns an integer type tag.
- No `vEntry` pointer escapes into `Program`, `Term`, `FnType`, `cwf`, the emit
  context, or any later-used tuple. `emitContext` holds only the `vt` list
  handle; `emitProgram` returns the code-writer tuple with the output buffer
  state and no `vt` or `vEntry` pointer; `cwf` is read only by `cwBuf` for the
  terminal write at `current/src/compiler.talma:96`. Nothing reads `vt` after
  that terminal write.
- `freeVtEntries` never frees `vEntry.fields` lists, Surface children, or
  source slices, and never dereferences a slice during the free walk. It loads
  each element pointer from the `vt` list backing and calls `free` on the
  56-byte record address. The `vt` list backing block and state cell belong to
  `raw_buf_list` and stay unreleased in this tier.
- `mlFreeSourceBuffers` ordering: `current/src/compiler.talma` calls
  `freeVtEntries vt` in the post-write release block after `write`,
  `mlFreeOutputBuffer`, and `mlFreeSourceBuffers` (`:96-99`). Freeing `vEntry`
  records touches only the `vt` list element pointer array and the 56-byte
  record address, not source slices, so the ordering creates no slice read and
  no use-after-free on source buffers.
- Reset/repeat contract: `freeVtEntries` consumes the `vt` handle exactly once
  and the handle is not read afterward; each compile creates a fresh `vt` list
  and fresh `vEntry` records; the multi-compile driver calls the same helper
  once per compile cycle after `talma_mc_cycle`, preserving the
  snapshot-before-release behavior; there is no process-exit registry or arena
  and no escaping raw pointer.

## k24 fixed-point protocols

Immediate-parent protocol: parent seed `tiers/talma_k23/frozen.clif` sha256
`c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0` compiles
current source with `-I current/lib` to `clif_A`; `A` built from `clif_A`
emits `clif_B`; `B` built from `clif_B` emits `clif_C`. Measured `clif_A`,
`clif_B`, `clif_C`, and `current/frozen.clif` are all 1358090 bytes sha256
`7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`;
`clif_A == clif_B == clif_C == current/frozen.clif`. K24a rejects
`clif_A != clif_B` and `clif_B != clif_C` with fire-on-fault arms.

Inherited shared-bootstrap active-pass protocol from
`tiers/talma_k14/frozen.clif`: measured `clif_A` is 1356692 bytes sha256
`a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee`; `clif_B ==
clif_C == current/frozen.clif` and `clif_A != clif_B` active pass is preserved
with its fault arm.

## k24 release evidence and fault isolation

Before: parent k23 self-compile heap attribution
`malloc=2478444 free=9296 live=2469148 requested_bytes=89205616
freed_requested_bytes=7689232 live_requested_bytes=81516384`, with
`D$$cmp_2ftypes$$vEntry 55 3080` and 168 caller symbols, `unknown_blocks=0
unknown_bytes=0`. After: child k24 self-compile heap attribution
`malloc=2480936 free=9354 live=2471582 requested_bytes=89288864
freed_requested_bytes=7692632 live_requested_bytes=81596232`, with the
`vEntry` row reduced from 55 blocks / 3080 bytes to 0 blocks / 0 bytes, 167
caller symbols, 69 size classes, `unknown_blocks=0 unknown_bytes=0`, and
`t_c3_required_frees=2470582`, `t_c4_infeasible=ok`.

Cross-pair and source-text isolation: child k24 runtime on retained k23 source
reports `malloc=2478444 free=9351 live=2469093 requested_bytes=89205616
freed_requested_bytes=7692312 live_requested_bytes=81513304` with 0/0 `vEntry`
(the exact 55-block / 3080-byte release on identical source); parent k23
runtime on current k24 source reports `malloc=2480936 free=9299 live=2471637
requested_bytes=89288864 freed_requested_bytes=7689552 live_requested_bytes=81599312`
with `vEntry` 55/3080 (the source-text effect of the changed compiler source is
+2492 mallocs and +3 frees relative to parent source, and is not a release).
The isolated child release is 55 blocks / 3080 bytes, matching the bound of at
most 55 blocks and 3080 bytes; no other caller row loses blocks. Parent k23
release assertion fails before the change (vEntry 55/3080, release 0/0), child
k24 release assertion passes (vEntry 0/0, release 55/3080).

Fault compilers built from scratch copies of current source isolate three
failure modes:
- removed free: types.talma helper free replaced with `0`; self-compile heap
  attribution keeps `vEntry 55 3080` with `malloc=2480812 free=9299
  live=2471513 requested_bytes=89284808 freed_requested_bytes=7689552
  live_requested_bytes=81595256`, release delta 0/0, assertion failed as
  expected with unchanged `vEntry` live total;
- double free: second raw `free` on each `vEntry`; heap attribution fails on
  `free(): double free detected` (rc nonzero) and Valgrind `--leak-check=no`
  reports 55 errors from 1 contexts, assertion failed as expected;
- free before emit: `freeVtEntries` moved before `emitProgram` in
  `compiler.talma` and the driver; Valgrind `--leak-check=no` reports 31684
  errors from 4 contexts (invalid reads), assertion failed as expected.

The fixed-input multi-compile parent k23 and child k24 series both record cycle
0 `malloc=27171 free=62 live=27109`, cycle 6 `malloc=190197 free=464
live=189733`, every measured cycle `malloc_delta=27171` and
`requested_delta=987768`, zero invalid free and zero double free, positive
allocation, output equality at 16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, and
`OUTCOME T-C3=not met`. The fixed input contains 0 data declarations, so the
per-cycle `vEntry` release on that input is 0 blocks / 0 bytes; the `vEntry`
release measurement rests on the self-compile heap attribution above.

## k24 valgrind and instrument limits

Valgrind `--leak-check=no` child k24 self-compile reports `0 errors from 0
contexts`; child fixed-input driver reports `0 errors from 0 contexts`; the k14
probe host-skip pin preserves parent k13 `21 errors from 5 contexts` with child
k24 `0 errors from 0 contexts`; the k22 reverted-fix comparison preserves
`30811 errors from 52 contexts`; compiled probes remain clean. Leak checking is
disabled (`--leak-check=no`) and no leak-clean claim is made. The libc
`malloc`/`free` interposer sees only libc `malloc` and `free` and requested
bytes; it cannot separate escaping from non-escaping raw handles, see
overreads, `calloc`, `realloc`, `mmap`, or allocator padding, and does not
measure peak RSS by phase. Valgrind deduplicates contexts and error counts
depend on source text size and traversal path. When `valgrind` is not installed
on a check runner, the release runner emits a named skip
`VALGRIND status=skip reason=valgrind_not_installed pins=preserved-by-named-skip`
and preserves the recorded pins for environments where Valgrind is present.

## k24 compiler benchmark

`current/COMPILER_BENCHMARK.md` is regenerated with parent
`tiers/talma_k14/frozen.clif` and child `current/frozen.clif` under one warm-up,
N=9, 4 GB/60 s caps, and a quiet check on the same host/session. The record
Conditions row carries the host context for this accepted run:
`host loadavg` `2.51 6.20 7.12 2/4974 80` and `cpu frequency`
`5457.743 MHz`. Its empty-process floor is `0.000834 s` and its scaling
medians are `0.005088`/`0.011909`/`0.033626 s` (single-file) and
`0.004871`/`0.010055`/`0.025551 s` (modules), near the k23 reference context
`0.000784 s`, `0.005400`/`0.012244`/`0.033477 s`, and
`0.005134`/`0.010395`/`0.024459 s`. Measured parent to child: self-compile
median wall time 0.189606 s to 0.172033 s (`-9.27%`), peak RSS 118892 KiB to
114216 KiB, malloc 2491728 to 2480936, free 55 to 9354 (`+16907.27%`), live
2491673 to 2471582, and requested bytes 89333648 to 89288864. Only
`self-compile free` is exempt from the 10% relative increase check and is
required to increase; no non-free metric exceeds 10% relative increase (the
largest non-free relative change is -0.05%), the child self-compile median is
below parent, no timing threshold or CI timing assertion is added, and the
record row is `| record | \`current/COMPILER_BENCHMARK.md\` |`.

## k24 outcome, findings, and falsifier

`OUTCOME T-C3=not met` remains on both self-compile and fixed-input evidence;
no target is marked met. `F049` and `F070` remain `carried` with historical
k1/k18/k19/k20/k21/k22/k23 text and closure criteria plus k24 release and
deferral pointers; `F079` remains `resolved` with `closure:3`; `rows=79` and
`closure=3` are retained; no active `T-C4` row is present. K24a covers rotation,
78 pinned rows, the two-file compiler-source allowlist with 17 unchanged
modules, immediate-parent equality, inherited active-pass inequality, and
source/seed/rotation faults; K24b covers the static policy and explicit
deferral record with fire-on-fault arms; K24c covers the release runner,
cross-pairs, fault compilers, Valgrind pins, and fresh determinism rerun; K24d
covers inherited policies, docs, root, findings, benchmark, and license arms.

Falsifier: the `vEntry` row not reduced to 0/0, an isolated release outside 55
blocks / 3080 bytes, another caller row losing blocks, a fault compiler passing
the release assertion, a post-free `vt` or slice read, a child Valgrind error
above `0 errors from 0 contexts`, `clif_A != clif_B` under the immediate-parent
protocol, `clif_A == clif_B` under the inherited active-pass protocol, a
missing deferral field, a candidate 3 drop path, a magic-number or
process-exit registry/arena implementation, a positive T-C3 marked-met claim,
or a weakened inherited assertion or fault arm.

# talma_k25 borrow-signature table pass-lifetime release

## k25 scope and rotation

`talma_k25` is the borrow-signature table pass-lifetime release tier. It
rotates `talma_k24` into retained `tiers/talma_k24/` (80 files, copy identity
80/80, 80 pinned sha256 rows; the repository holds 78 retained tiers), keeps 82
files in `current/`, and adds `current/test/k25_release.py` (emitting
`K25 RELEASE OK`) and `current/test/k25_release_policy.py` (emitting
`K25 RELEASE POLICY OK`). Among the 19 compiler source files (18
`current/lib/cmp/*.talma` modules, 17 others plus `base.talma`, and
`current/src/compiler.talma`) exactly 2 changed compiler-source files differ
from `tiers/talma_k24/`: `current/lib/cmp/borrow.talma` (sha256
`819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) and
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`). The other
16 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` (17 `current/lib/cmp/*.talma` modules including `base.talma`, with 16 unchanged; sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) are
byte-identical to `tiers/talma_k24/`. `current/test/multi_compile_driver.talma`
is unchanged; the release occurs inside `captureRewriteDefns`, before the
existing `talma_mc_cycle` mark, so the existing pre-cleanup snapshot observes
it. There is no change to translation, elaboration, type checking, or emit
lowering. `current/frozen.clif` is 1359508 bytes sha256
`a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`; the
retained k24 seed is 1358090 bytes sha256
`7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`.

The single-input limitation is that `current/test/k14_select_probe.talma` is the
only fixed input; the release occurs inside `captureRewriteDefns` before the
existing `talma_mc_cycle` mark, so the pre-cleanup snapshot observes it, no
post-cleanup snapshot is added, and no claim is made for data-bearing or
multi-module fixed inputs beyond self-compile.

## k25 borrow-signature ownership and escape contract

The release is a pass-lifetime owner release of family `borrow_reuse_tables`:
the compiler-side borrow-signature entry tuples, their per-definition escape-mask arrays, and the
`sortBorrowSigs` pointer array. The audit precedes heap attribution; heap
attribution confirms the release and does not replace the escape argument.
Caller symbols are allocation helpers, not call sites; the release call is in
`captureRewriteDefns`/`freeBorrowSigs`.

- Allocation sites: `borrowSigEntry` constructs one raw `malloc 32` 4-tuple per
  definition found by `fnFind` in `buildBorrowSigsZero`
  (`current/lib/cmp/borrow.talma:81`, `323-336`); `buildBorrowSigsZero` calls
  raw `malloc 8` multiplication `malloc (imul np 8)` for each definition with
  `np > 0`, and stores mask pointer `0` when `np == 0`
  (`current/lib/cmp/borrow.talma:332-336`); `sortBorrowSigs` calls
  `malloc (imul n 8)` when `n > 1` (`current/lib/cmp/borrow.talma:437-448`). No
  other allocation belongs to the released set.
- Sole owner and last read: `buildBorrowSigsFix` is called only from
  `captureRewriteDefns` (`current/lib/cmp/rc.talma:23`), and the returned
  `borrows` list is used only by `buildTransmuteSet` (`rc.talma:28`,
  `current/lib/cmp/reuse.talma:370-384`) and `crwDefns` (`rc.talma:29-30`) plus
  the functions they call. Every occurrence of `borrows`, `sigs`, `escMask`,
  `maskPtr`, and `bsMask` in `borrow.talma`, `rc.talma`, and `reuse.talma` was
  audited: `seedBorrowEnv` (`rc.talma:289-306`), `crwTerm` and `crwTermArgs`
  (`rc.talma:1042-1292`), `paramDropOwned` (`rc.talma:327-340`),
  `m2Decide` (`rc.talma:255-272`), `placeDeadDropPT` (`rc.talma:1117`),
  `tailPassedToBorrowOnly` (`rc.talma:462-517`), `borrowConsumedOnly`
  (`rc.talma:551-552`), `litCollect` (`rc.talma:928-974`), `wrapLitCall`
  (`rc.talma:998-1001`), and `defnConsumeTransfers` (`reuse.talma:89-103`).
  `seedBorrowEnv` records only 0/1 values through `borrowEnvAdd`;
  `litCollect` and `wrapLitCall` copy mask-bit decisions into rewritten Term
  structure and do not store the mask pointer; `buildTransmuteSet` stores only
  `(np nl)` name tuples (`reuse.talma:370-389`). No entry pointer, mask pointer,
  or list handle is stored in the returned `Program`, `DefnEntry`, `Term`,
  `Type`, environment, or `transmutes` set.
- no escaping raw pointer: entry fields are `(np, nl, maskPtr, nParams)`
  (`borrow.talma:81-82`): `np` and `nl` are unowned source slices, `maskPtr` is
  the owned raw array, and `nParams` is a scalar. `freeBorrowSigs` and
  `freeBorrowSigsGo` (`borrow.talma:453-465`) free only a nonzero `maskPtr` and
  the entry tuple cell; they do not read or free slices, `veFields` lists,
  Surface children, or list backings. The walk never dereferences a slice.
- Exactly once: each definition with a `fnFind` hit pushes one fresh
  `borrowSigEntry` tuple and one fresh mask once into `sigs`
  (`borrow.talma:323-336`). `sigListToArr` copies each element once into `arr`
  (`borrow.talma:425-428`); `sigSortInsert`/`sigSortGo` permute pointers
  without duplication (`borrow.talma:405-423`); `sigArrToList` pushes each
  element once into a fresh list (`borrow.talma:430-433`). The returned list
  therefore contains each entry pointer once (for `n <= 1`, `sigs` itself is
  returned and its entries are freed by the same walk). There is no duplicate
  pointer and no zero mask is freed.
- Release point and ordering: `freeBorrowSigs borrows` runs after `crwDefns`
  returns `newDefns` and before `(program fns data newDefns)` returns
  (`rc.talma:29-32`). `sortBorrowSigs` frees `arr` after `sigArrToList` returns
  the new list and before returning (`borrow.talma:441-448`). No code reads
  `borrows`, an entry tuple, a mask pointer, or `arr` after these points. The
  unreleased `raw_buf_list` backings retain stale element pointers, and no code
  reads them.
- Reset/repeat contract: each compile calls `captureRewriteDefns` once; each
  compile builds fresh lists, entries, and masks; the multi-compile driver calls
  the same module function each cycle. There is no process-exit registry or arena and no cross-compile sharing.
- Slice safety: source slices in entry fields are unowned and remain valid until
  `mlFreeSourceBuffers` frees the source buffers after the terminal write.
  Freeing entry tuples earlier does not dereference or free a slice, and no
  later stage reads them from the released table.

`freeBorrowSigs` calls raw `free` and does not call `talmaIncRc`, `talmaDecRc`,
or any `talmaDrop<T>`. `crwTerm`, `crwDefns`, `crwTermArgs`, `paramDropOwned`,
`seedBorrowEnv`, `placeDeadDropPT`, `litCollect`, and `wrapLitCall` behavior and
signatures are unchanged.

## k25 fixed-point protocols

Immediate-parent protocol: parent seed `tiers/talma_k24/frozen.clif` sha256
`7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1` compiles
current source with `-I current/lib` to `clif_A`; `A` built from `clif_A`
emits `clif_B`; `B` built from `clif_B` emits `clif_C`. Measured `clif_A`,
`clif_B`, `clif_C`, and `current/frozen.clif` are all 1359508 bytes sha256
`a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`;
`clif_A == clif_B == clif_C == current/frozen.clif`. K25a rejects `clif_A !=
clif_B` and `clif_B != clif_C` with fire-on-fault arms.

Inherited shared-bootstrap active-pass protocol from
`tiers/talma_k14/frozen.clif`: measured `clif_A` is 1358110 bytes sha256
`23dcf2ed27a6fbc4694690b6b6fe2f4a605cdd8284df1366add0dfc6c5befd85`; `clif_B ==
clif_C == current/frozen.clif` and `clif_A != clif_B` active pass is preserved
with its fire-on-fault arm.

## k25 release evidence and fault isolation

Source-level lifetime proof precedes heap attribution. Before: parent k24
self-compile heap attribution `malloc=2480936 free=9354 live=2471582
requested_bytes=89288864 freed_requested_bytes=7692632
live_requested_bytes=81596232` with caller rows `borrowSigEntry` 1221/39072,
`buildBorrowSigsZero` 1131/30184, and `sortBorrowSigs` 1/9768. After: child k25
self-compile heap attribution `malloc=2484236 free=11714 live=2472522
requested_bytes=89395592 freed_requested_bytes=7771896
live_requested_bytes=81623696`, with all three caller rows 0 blocks / 0 bytes,
69 size classes, 164 caller symbols, `unknown_blocks=0 unknown_bytes=0`, and
`t_c3_required_frees=2471522`.

Cross-pairs: child k25 runtime on retained k24 source reports
`malloc=2480936 free=11707 live=2469229 requested_bytes=89288864
freed_requested_bytes=7771656 live_requested_bytes=81517208` with zero borrow
rows (isolated parent-source release 2353/79024); parent k24 runtime on current
k25 source reports `malloc=2484236 free=9357 live=2474879
requested_bytes=89395592 freed_requested_bytes=7692760
live_requested_bytes=81702832` with rows `borrowSigEntry` 1223/39136,
`buildBorrowSigsZero` 1133/30216, and `sortBorrowSigs` 1/9784. The isolated
current-source release is 2357/79136 (2357 blocks and 79136 bytes), equal to
entry tuples 1223 * 32 = 39136 bytes plus masks 30216 bytes plus sort array
1223 * 8 = 9784 bytes.

Isolated same-input good-versus-fault delta: the removed-release fault compiler
built from a scratch copy of current source with only `(let _ (freeBorrowSigs
borrows)` replaced by `(let _ 0` (same defn set and parameter counts) keeps
rows `borrowSigEntry` 1223/39136, `buildBorrowSigsZero` 1133/30216, and
`sortBorrowSigs` 0/0; the good compiler rows are 0/0; the good-minus-fault delta
is 2356/69352, exactly the entry tuple and mask allocations, and adding the
sort-array free 1/9784 gives the full 2357/79136 release. Emitted CLIF equals
`current/frozen.clif` on both runs.

Fault compilers built from scratch copies of current source built with the k24
parent seed, all fire-on-fault:
- removed release: `(let _ (freeBorrowSigs borrows)` replaced by `(let _ 0`;
  `borrowSigEntry` 1223/39136 and `buildBorrowSigsZero` 1133/30216 remain live,
  `sortBorrowSigs` 0/0, release delta 2356/69352, assertion failed as expected.
- removed sort-array free: `(let _ (free arr)` replaced by `(let _ 0` while
  entry and mask frees stay; `sortBorrowSigs` row 1/9784 remains live on
  self-compile, the fixed-input probe misses 1 block and 232 bytes per cycle
  (8*n for n=29 entries including 21 source probe definitions plus 8 injected
  prelude definitions), assertion failed as expected.
- double free: each entry cell freed twice; heap attribution fails on
  `free(): double free detected in tcache 2` and Valgrind `--leak-check=no`
  reports 1223 errors from 1 contexts, assertion failed as expected.
- free before last read: `freeBorrowSigs borrows` moved before `crwDefns`;
  Valgrind `--leak-check=no` reports 281822 errors from 100 contexts (invalid
  reads of freed mask and entry table), assertion failed as expected.

Fixed-input multi-compile on `current/test/k14_select_probe.talma` (3973 bytes
sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`):
parent k24 cycle 0 `malloc=27171 free=62 live=27109` and cycle 6
`malloc=190197 free=464 live=189733`; child k25 cycle 0 `malloc=27171 free=110
live=27061` and cycle 6 `malloc=190197 free=800 live=189397`, with output
equality at 16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, zero
invalid free and zero double free, positive allocation every measured cycle,
and `OUTCOME T-C3=not met`. Per-cycle release is 48 blocks / 1432 bytes
decomposed as 29 entries (928 bytes), 18 masks (272 bytes), and 1 sort array
(232 bytes); the isolated good-versus-fault removed-release delta is 47 blocks
/ 1200 bytes and the removed-sort-array delta is 1 block / 232 bytes.

## k25 valgrind, leak-check trigger, and instrument limits

Valgrind `--leak-check=no` child k25 self-compile reports `0 errors from 0
contexts`; child fixed-input driver reports `0 errors from 0 contexts`; the k14
probe host-skip pin preserves parent k13 `21 errors from 5 contexts` with child
k25 `0 errors from 0 contexts`; the k22 reverted-fix comparison preserves
`30811 errors from 52 contexts`; the free-before-read fault reports 281822
errors from 100 contexts. The leak-check trigger (`leak_check_trigger`) is a later charter or named
tool requirement that runs a leak-check-enabled instrument; `--leak-check=no`
cannot assert leak cleanliness and no leak-clean claim is made in k25. The
libc `malloc`/`free` interposer sees only libc malloc and free and requested
bytes; it cannot see overreads, `calloc`, `realloc`, `mmap`, or allocator
padding, and does not measure peak RSS by phase. Valgrind deduplicates contexts
and error counts depend on source text size and traversal path. When `valgrind`
is not installed on a check runner, the release runner emits a named skip
`VALGRIND status=skip reason=valgrind_not_installed pins=preserved-by-named-skip`
and preserves all recorded pins for hosts with Valgrind.

## k25 compiler benchmark

`current/COMPILER_BENCHMARK.md` is regenerated with parent
`tiers/talma_k14/frozen.clif` and child `current/frozen.clif` under one warm-up,
N=9, 4 GB/60 s caps, and a quiet check on the same host/session. Measured parent
to child: self-compile median wall time 0.196529 s to 0.179630 s (`-8.60%`),
peak RSS 118128 KiB to 114068 KiB, malloc 2495038 to 2484236, free 55 to 11714
(`+21198.18%`), live 2494983 to 2472522, and requested bytes 89440392 to
89395592. Only `self-compile free` is exempt from the 10% relative increase
check and is required to increase; no non-free metric exceeds 10% relative
increase (the largest non-free relative change is +5.80% on single M=250), the
child self-compile median is below parent, no timing threshold or CI timing
assertion is added, and the record row is
`| record | \`current/COMPILER_BENCHMARK.md\` |`. No compiler pass or
translation rule changed; the measured runtime change comes only from the
added free calls and the unchanged translation path.

## k25 outcome, findings, and falsifier

Allocation sites are the 32-byte `borrowSigEntry` tuple, the `malloc (imul np 8)`
mask when `np > 0`, and `malloc (imul n 8)` sort array when `n > 1`; the owner
is the borrow-signature table built by `buildBorrowSigsFix`, consumed by
`buildTransmuteSet` and `crwDefns`, and released at the recorded points after
`crwDefns` and after `sigArrToList`. The `raw_buf_list` debt remains: the two
`listNew` lists created in `buildBorrowSigsFix` and `sortBorrowSigs`
(`(listNew 16)` and `(listNew n)`) have backing blocks and state cells that stay
live, and after the entry tuples are freed those backings contain stale element
pointers; no code reads them. Owner is the `raw_buf_list` process-lifetime owner
contract; trigger is a later raw-buffer/list owner tier.

`candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) is
not completed and not waived; it stays explicitly deferred, and its k24
rationale, owner, trigger, and remaining-debt note remain recorded above in this
file. Candidate 2 is not closed.

Rationale: candidate 2 slice 2 requires escape analysis over raw builder handles;
the k24 deferral and remaining-debt note remain in force, and candidate 3
root-drop is blocked by the k23 hazard inventory.

Owner: long-lived compiler ownership, cleanup, and memory safety objective
(carried `F049`/`F070`), and the `raw_buf_list` process-lifetime owner contract
for the unreleased list backings.

Trigger: a later raw-buffer/list owner tier for the two unreleased list
backings, and a bounded charter that introduces compiler-side
transient-builder escape analysis or an explicit raw owner-handle contract for
candidate 2 slice 2.

Remaining-debt note: the `raw_buf_list` backings retain stale element pointers
after the entry tuples are freed and no code reads them; candidate 2 slice 2
remains explicitly deferred and is not closed; `T-C3` remains not met.

Candidate 2 status: candidate 2 slice 2 remains explicitly deferred with
rationale, owner, trigger, and remaining-debt note; candidate 2 is not closed.

Candidate 3 status: candidate 3 root-drop implementation has not started; this
tier does not implement candidate 3 root-drop paths.

`OUTCOME T-C3=not met` remains on both self-compile and fixed-input evidence; no
target is marked met. `F049` and `F070` remain `carried` with historical k1 and
k18 through k25 evidence and source keys `prereqs:7:49` and `compiler:7:19`;
`F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` are
retained; no active `T-C4` row is present. K25a covers rotation, 80 pinned rows,
the two-file compiler-source allowlist with 16 unchanged modules,
immediate-parent equality, inherited active-pass inequality, and
source/seed/rotation faults; K25b covers the static policy and record with
fire-on-fault arms; K25c covers the release runner, cross-pairs, fault
compilers, Valgrind pins, and fresh determinism rerun; K25d covers inherited
policies, docs, root, findings, benchmark, and license arms.

Falsifier: a borrow caller row not reduced to 0 blocks / 0 bytes, an isolated
release outside 2357/79136 blocks/bytes, another caller row losing blocks, a
fault compiler passing its release assertion, a post-free read of the list,
entry, mask, or sort array, a slice dereference during the free walk, a child
Valgrind error above `0 errors from 0 contexts`, `clif_A != clif_B` under the
immediate-parent protocol, `clif_A == clif_B` under the inherited active-pass
protocol, a missing deferral field, a candidate 3 drop path, a magic-number or
process-exit registry or arena implementation, a positive T-C3 marked-met
claim, or a weakened inherited assertion or fault arm.

# talma_k26 borrow-signature list backing and state release

## k26 scope and rotation

`talma_k26` is the borrow-signature list backing and state release tier. It
rotates `talma_k25` into retained `tiers/talma_k25/` (82 files, copy identity
82/82, 82 pinned sha256 rows; the repository holds 79 retained tiers), keeps 84
files in `current/`, and adds `current/test/k26_release.py` (emitting
`K26 RELEASE OK`) and `current/test/k26_release_policy.py` (emitting
`K26 RELEASE POLICY OK`). Among the 19 compiler source files (18
`current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other
than `borrow.talma` including `base.talma`, and `current/src/compiler.talma`)
exactly 1 changed compiler-source file differs from `tiers/talma_k25/`:
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`).
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) are
byte-identical to `tiers/talma_k25/`, and the other 16
`current/lib/cmp/*.talma` modules are byte-identical to `tiers/talma_k25/`.
The 82-file retained `tiers/talma_k25/` copy and 82 pinned sha256 rows are
recorded in `current/check-step.sh` and `current/test/k26_release_policy.py`.
`current/test/multi_compile_driver.talma` is unchanged; the release occurs
inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark, so the
existing pre-cleanup snapshot observes it. No pass is added and no translation
rule or emitted CLIF lowering rule changes. `current/frozen.clif` is 1359822
bytes sha256
`eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`; the
retained k25 seed is 1359508 bytes sha256
`a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`; the
retained k25 borrow module keeps its historical sha256
`819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`.

The single-input limitation is that `current/test/k14_select_probe.talma` is the
only fixed input; the release occurs inside `captureRewriteDefns` before the
existing `talma_mc_cycle` mark, so the existing pre-cleanup snapshot observes
it, no post-cleanup snapshot is added, and no claim is made for data-bearing or
multi-module fixed inputs beyond self-compile.

## k26 borrow-signature list ownership and escape contract

The release is a pass-lifetime owner release of two `raw_buf_list` list objects
created in the borrow-signature path. The source-level lifetime proof precedes
heap attribution; heap attribution confirms the release and does not replace
the escape argument. Caller symbols are allocation helpers, not call sites.

- Allocation sites: `buildBorrowSigsZero` (`current/lib/cmp/borrow.talma:323-337`)
  appends each `borrowSigEntry` raw 4-tuple (`borrow.talma:81`) and each
  nonzero mask array (`(malloc (imul np 8))`, `borrow.talma:332`) into the
  original list, which is created by `buildBorrowSigsFix` as `(listNew 16)`
  (`borrow.talma:473`). `listNew` (`current/lib/cmp/base.talma:224-230`)
  allocates one 24-byte state cell and one initial backing block; `listGrow`
  (`base.talma:240-252`) grows the backing by doubling from 16 to the final
  capacity and releases each earlier backing block (k20). For the measured 1223
  entries the original list reaches final capacity 2048 with a 16384-byte final
  backing block and one 24-byte state cell. `sortBorrowSigs`
  (`borrow.talma:437-448`) allocates the original sort array `arr`
  (`borrow.talma:441`), copies entry pointers through `sigListToArr`
  (`borrow.talma:425-429`), sorts them through `sigSortGo`, and, when `n > 1`,
  creates the sorted list with `(listNew n)` (`borrow.talma:444`), one 24-byte
  state cell and one `n * 8`-byte backing block (for self-compile n=1223, 9784
  bytes; for the fixed probe n=29, 232 bytes). For `n <= 1`, no sorted list
  exists and `sortBorrowSigs` returns `sigs`. No other allocation belongs to the
  two released list objects.
- Sole owner and last read: `buildBorrowSigsZero` creates the original list;
  `sortBorrowSigs` receives it and, for `n > 1`, copies entry pointers to `arr`
  via `sigListToArr`, sorts them, and creates the fresh `sorted` list via
  `sigArrToList` (`borrow.talma:431-435`). After `sigArrToList` returns and
  `arr` is freed, no code reads the original list handle, its backing, or its
  state cell; entry pointers remain live through `sorted`. For `n <= 1`,
  `sortBorrowSigs` returns the original list without freeing either handle.
  `buildBorrowSigsFix` (`borrow.talma:471-475`) returns the sorted list (or the
  original list for `n <= 1`) to `captureRewriteDefns`
  (`current/lib/cmp/rc.talma:20-33`), whose only uses of the `borrows` handle
  are `buildTransmuteSet` (`rc.talma:28`, `current/lib/cmp/reuse.talma:370-384`)
  and `crwDefns` (`rc.talma:29-30`) plus the functions they call.
  `freeBorrowSigs` (`borrow.talma:456-460`) walks entries with
  `freeBorrowSigsGo` (`borrow.talma:462-469`) using `listGet`/`listLen` before
  freeing the list backing block and state cell; no code reads the list after.
  Every occurrence of `sigs`, `borrows`, `listNew`, `listData`, `listLen`, and
  `listGet` in `borrow.talma`, `rc.talma`, and `reuse.talma` was audited:
  `borrowSigFind`/`borrowSigFindGo` (`borrow.talma:132-145`),
  `calleeParamEscapes`/`fixIterate` (`borrow.talma:164-165`, `352-367`),
  `sortBorrowSigs`/`freeBorrowSigs`/`buildBorrowSigsFix`
  (`borrow.talma:437-475`), `seedBorrowEnv` (`rc.talma:289-306`), `crwTerm`
  and `crwTermArgs` (`rc.talma:1042-1292`), `paramDropOwned`
  (`rc.talma:327-340`), `m2Decide` (`rc.talma:255-272`), `placeDeadDropPT`
  (`rc.talma:1117`), `tailPassedToBorrowOnly` (`rc.talma:462-517`),
  `borrowConsumedOnly` (`rc.talma:551-552`), `litCollect`
  (`rc.talma:928-974`), `wrapLitCall` (`rc.talma:998-1001`), and
  `defnConsumeTransfers` (`reuse.talma:89-103`). `buildTransmuteSet` stores
  only `(np nl)` name tuples (`reuse.talma:370-389`). No list handle, backing
  pointer, or state cell pointer is stored in the returned `Program`,
  `DefnEntry`, `Term`, `Type`, environment, or `transmutes` set.
- no escaping raw pointer: entry fields are `(np, nl, maskPtr, nParams)`
  (`borrow.talma:81`); `np` and `nl` are unowned source slices, `maskPtr` is the
  owned raw array, and `nParams` is a scalar. `freeBorrowSigs` and
  `freeBorrowSigsGo` (`borrow.talma:456-469`) free each nonzero mask pointer and
  each entry tuple cell, then the returned list backing block `(listData sigs)`
  and state cell `sigs`. The walk does not dereference or free source slices,
  `veFields` lists, Surface children, or other lists.
- Exactly once with no duplicate pointer: for `n > 1`, the original list backing block and state cell are
  freed once in `sortBorrowSigs` (`borrow.talma:446-447`), and the sorted list
  backing block and state cell are freed once in `freeBorrowSigs`
  (`borrow.talma:458-459`). For `n <= 1`, the single returned list backing block
  and state cell are freed once in `freeBorrowSigs`. Entry tuple pointers are
  shared between the original and sorted list backings when `n > 1`; freeing a
  list backing block does not free entries. No backing block or state cell is
  freed twice and no zero mask is freed.
- Release point and ordering: `sortBorrowSigs` frees `arr` (`borrow.talma:445`),
  then `(free (listData sigs))` (`borrow.talma:446`), then `(free sigs)`
  (`borrow.talma:447`), after `sigArrToList` has copied all entry pointers into
  the fresh list. `freeBorrowSigs` runs the entry and mask walk first
  (`borrow.talma:457`), then frees `(free (listData sigs))` (`borrow.talma:458`)
  and `(free sigs)` (`borrow.talma:459`), after `crwDefns` returns `newDefns` and before
  `(program fns data newDefns)` returns (`rc.talma:29-32`).
- Repeat contract: each compile calls `captureRewriteDefns` once; each compile
  creates fresh lists, entries, and masks; the multi-compile driver calls the
  same module function each cycle. There is no process-exit registry or arena
  and no cross-compile sharing.
- Slice safety: source slices in entry fields are unowned and remain valid until
  `mlFreeSourceBuffers` frees the source buffers after the terminal write.
  Freeing entries or list backings does not dereference or free a slice, and no
  later stage reads them from the released table.
- Debt closure note: the two borrow-signature list backing blocks and state
  cells no longer carry stale element pointers after the release; all three
  borrow caller rows remain at 0 blocks / 0 bytes and this closes the k25
  `raw_buf_list` debt item for those two lists only. All other `raw_buf_list` allocations
  remain open debt: `bufNew`, `bufGrow`, other `listNew` and `listGrow` backing
  blocks and state cells, including the `vt` list, the `transmutes` list, and
  loader lists; the `transmutes` list and its `ctNameCell` tuples, residual
  `readAllGo` result tuples, loader records, `raw_tuple_scratch`, `other_raw`,
  and the ADT families remain open debt with owner the `raw_buf_list`
  process-lifetime owner contract and trigger a later raw-buffer/list owner
  tier.

`freeBorrowSigs` and `sortBorrowSigs` call raw `free` and do not call
`talmaIncRc`, `talmaDecRc`, or any `talmaDrop<T>`. `rc.talma`, `crwTerm`,
`crwDefns`, and the emitted CLIF lowering rules are unchanged.

## k26 fixed-point protocols

Immediate-parent protocol: parent seed `tiers/talma_k25/frozen.clif` sha256
`a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90` compiles
current source with `-I current/lib` to `clif_A`; `A` built from `clif_A`
emits `clif_B`; `B` built from `clif_B` emits `clif_C`. Measured `clif_A`,
`clif_B`, `clif_C`, and `current/frozen.clif` are all 1359822 bytes sha256
`eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`;
`clif_A == clif_B == clif_C == current/frozen.clif`. K26a rejects `clif_A !=
clif_B` and `clif_B != clif_C` with fire-on-fault arms.

Inherited shared-bootstrap active-pass protocol from
`tiers/talma_k14/frozen.clif`: measured `clif_A` is 1358424 bytes sha256
`fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861`; `clif_B ==
clif_C == current/frozen.clif` and `clif_A != clif_B` active pass is preserved
with its fire-on-fault arm.

## k26 release evidence and fault isolation

Parent k25 self-compile heap attribution is `malloc=2484236 free=11714
live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896
live_requested_bytes=81623696` with caller rows `listNew` 193455/5749512 and
`listGrow` 7365/2074176, 69 size classes, 164 caller symbols,
`unknown_blocks=0 unknown_bytes=0`, and zero borrow rows. Child k26 self-compile
heap attribution is `malloc=2485215 free=11718 live=2473497
requested_bytes=89426544 freed_requested_bytes=7798112
live_requested_bytes=81628432` with caller rows `listNew` 193544/5742432 and
`listGrow` 7364/2057792, 68 size classes, 164 caller symbols,
`unknown_blocks=0 unknown_bytes=0`, and zero borrow rows. Source-text isolation
cross-pairs: x1 (child runtime on retained k25 source) reports
`malloc=2484236 free=11718 live=2472518 requested_bytes=89395592
freed_requested_bytes=7798112 live_requested_bytes=81597480` with rows
`listNew` 193452/5739680 and `listGrow` 7364/2057792; x2 (parent runtime on
current k26 source) reports `malloc=2485215 free=11714 live=2473501
requested_bytes=89426544 freed_requested_bytes=7771896
live_requested_bytes=81654648` with rows `listNew` 193547/5752264 and
`listGrow` 7365/2074176. The isolated parent-source release x1 minus parent is
4 blocks / 26216 bytes, and the isolated current-source release child minus x2
is 4 blocks / 26216 bytes; compact deltas are 4/26216, 2/16408, 2/9808, 4/536,
2/280, and 2/256.

Derived release bound for 1223 entries: the original list final backing block
is capacity 2048 times 8 = 16384 bytes (`listGrow` row loses 1 block / 16384
bytes), and `listNew` loses 3 blocks / 9832 bytes (original state 24 + sorted
state 24 + sorted backing 1223 times 8 = 9784), total 4 blocks / 26216 bytes;
the earlier 16-element backing of 128 bytes was already released by k20 and is
not part of the k26 delta. Isolated same-input good-versus-fault deltas from
scratch copies of current source built with the k25 parent seed are: removed
all four list frees 4 blocks / 26216 bytes with fault rows `listNew`
193547/5752264 and `listGrow` 7365/2074176; removed original-list free only
2 blocks / 16408 bytes with fault rows `listNew` 193545/5742456 and `listGrow`
7365/2074176; removed returned-list free only 2 blocks / 9808 bytes with fault
rows `listNew` 193546/5752240 and `listGrow` 7364/2057792. No other caller row
changes and emitted CLIF equals `current/frozen.clif` on all runs.

Fixed-input multi-compile on `current/test/k14_select_probe.talma` (3973 bytes
sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d2685df13470bac95a2`):
parent k25 cycle 0 `malloc=27171 free=110 live=27061` and cycle 6
`malloc=190197 free=800 live=189397`; child k26 cycle 0 `malloc=27171 free=114
live=27057` and cycle 6 `malloc=190197 free=828 live=189369`. Per-cycle release
is 4 blocks / 536 bytes (original final backing 32 times 8 = 256 bytes in
`listGrow` 1/256, `listNew` 3/280 for two 24-byte state cells and sorted backing
29 times 8 = 232 bytes) for the 29 entries; the earlier 16-element backing of
128 bytes was already released by k20. Good-versus-fault fixed-input deltas are
4 blocks / 536 bytes per cycle removed all, 2 blocks / 280 bytes removed
original, and 2 blocks / 256 bytes removed returned, with identical per-cycle
malloc counts, output equality at 16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, zero
invalid free and zero double free, positive allocation every measured cycle,
`series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, and
`OUTCOME T-C3=not met`.

Fault compilers, all built from scratch copies of current source with the k25
parent seed, all fire-on-fault: removed all four list frees keeps residual
`listNew` 193547/5752264 and `listGrow` 7365/2074176 with good-minus-fault delta
4/26216 and fails as expected; removed original-list free only keeps 2/16408
residual and fails as expected; removed returned-list free only keeps 2/9808
residual and fails as expected; double free fails heap attribution on
`double free` and Valgrind `--leak-check=no` reports 1 error from 1 context;
free before last read frees the original list before `sigListToArr` reads it,
reports 2446 errors from 3 contexts under Valgrind `--leak-check=no` on
`current/lib/cmp/borrow.talma`, and fails as expected.

## k26 valgrind, leak-check trigger, and instrument limits

Valgrind `--leak-check=no` child k26 self-compile reports `0 errors from 0
contexts`; child fixed-input driver reports `0 errors from 0 contexts`; the k14
probe host-skip pin preserves parent k13 `21 errors from 5 contexts` with child
k26 `0 errors from 0 contexts`; the k22 reverted-fix comparison preserves
`30811 errors from 52 contexts`; the k25 historical before-read pin remains 281822 errors from 100
contexts; the k26 free-before-read fault reports 2446 errors from 3 contexts;
the double-free fault reports 1 error from 1 context. The
leak-check trigger (`leak_check_trigger`) is a later charter or named tool
requirement that runs a leak-check-enabled instrument; `--leak-check=no` cannot
assert leak cleanliness and no leak-clean claim is made in k26. The libc
`malloc`/`free` interposer sees only libc malloc and free and requested bytes;
it cannot see overreads, `calloc`, `realloc`, `mmap`, or allocator padding, and
does not measure peak RSS by phase. Valgrind deduplicates contexts and error
counts depend on source text size and traversal path. When `valgrind` is not
installed on a check runner, the release runner emits a named skip
`VALGRIND status=skip reason=valgrind_not_installed pins=preserved-by-named-skip`
and preserves all recorded pins for hosts with Valgrind.

## k26 compiler benchmark

`current/COMPILER_BENCHMARK.md` is regenerated with parent
`tiers/talma_k14/frozen.clif` and child `current/frozen.clif` under one warm-up,
N=9, 4 GB/60 s caps, and a quiet check on the same host/session. Measured parent
to child: self-compile median wall time 0.193663 s to 0.177332 s (`-8.43%`),
peak RSS 118652 KiB to 113676 KiB, malloc 2496024 to 2485215, free 55 to 11718
(`+21205.45%`), live 2495969 to 2473497, and requested bytes 89471344 to
89426544. Only `self-compile free` is exempt from the 10% relative increase
check and is required to increase; no non-free metric exceeds 10% relative
increase (the largest non-free relative change is -0.43% on malloc), the child
self-compile median is below parent, no timing threshold or CI timing assertion
is added, and the record row is
`| record | \`current/COMPILER_BENCHMARK.md\` |`. No compiler pass or
translation rule changed; the measured runtime change comes only from the added
list free calls and the unchanged translation path.

## k26 outcome, findings, and falsifier

The two released list objects are the original borrow-signature list from
`(listNew 16)` in `buildBorrowSigsFix` (`borrow.talma:473`), grown by `listGrow`
to final capacity 2048, and the sorted list from `(listNew n)` in
`sortBorrowSigs` (`borrow.talma:444`) when `n > 1`; the owner is the
borrow-signature path in `captureRewriteDefns`, consumed by `buildTransmuteSet`
and `crwDefns`, and released in `sortBorrowSigs` after `sigArrToList` and in
`freeBorrowSigs` after the entry and mask walk. The `raw_buf_list` debt for the
two borrow-signature lists is closed; all other `raw_buf_list` allocations,
`bufNew`/`bufGrow` allocations, the `vt` list, the `transmutes` list and its
`ctNameCell` tuples, loader lists and records, residual `readAllGo` result
tuples, `raw_tuple_scratch`, `other_raw`, and the ADT families remain open debt
with owner the `raw_buf_list` process-lifetime owner contract and trigger a
later raw-buffer/list owner tier.

`candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) is
not completed and not waived; it stays explicitly deferred, and its k24
rationale, owner, trigger, and remaining-debt note remain recorded above in this
file. Candidate 2 is not closed.

Rationale: candidate 2 slice 2 requires escape analysis over raw builder handles;
the k24 deferral and remaining-debt note remain in force, and candidate 3
root-drop is blocked by the k23 hazard inventory.

Owner: long-lived compiler ownership, cleanup, and memory safety objective
(carried `F049`/`F070`), and the `raw_buf_list` process-lifetime owner contract
for the remaining open raw-buffer/list allocations.

Trigger: a later raw-buffer/list owner tier for the remaining open raw-buffer
and list allocations, and a bounded charter that introduces compiler-side
transient-builder escape analysis or an explicit raw owner-handle contract for
candidate 2 slice 2.

Remaining-debt note: the two borrow-signature list backings and state cells are
released and their stale element pointers are gone; all other `raw_buf_list`
allocations remain open with owner and trigger recorded; candidate 2 slice 2
remains explicitly deferred and is not closed; `T-C3` remains not met.

Candidate 2 status: candidate 2 slice 2 remains explicitly deferred with
rationale, owner, trigger, and remaining-debt note; candidate 2 is not closed.

Candidate 3 status: candidate 3 root-drop implementation has not started; this
tier does not implement candidate 3 root-drop paths.

`OUTCOME T-C3=not met` remains on both self-compile and fixed-input evidence; no
target is marked met. `F049` and `F070` remain `carried` with historical k1 and
k18 through k26 evidence and source keys `prereqs:7:49` and `compiler:7:19`;
`F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` are
retained; no active `T-C4` row is present. K26a covers rotation, 82 pinned rows,
the one-file compiler-source allowlist with 16 unchanged `lib/cmp` modules and
unchanged `rc.talma`/`compiler.talma`, immediate-parent equality, inherited
active-pass inequality, and source/seed/rotation faults; K26b covers the static
policy and record with fire-on-fault arms; K26c covers the release runner,
cross-pairs, fault compilers, Valgrind pins, and fresh determinism rerun; K26d
covers inherited policies, docs, root, findings, benchmark, and license arms.

Falsifier: a list backings or state cell free that does not release 4 blocks /
26216 bytes on self-compile or 4 blocks / 536 bytes per cycle on the fixed
input, another caller row changing, a fault compiler passing its release
assertion, a post-free read of either list backing or state cell, a slice
dereference during the free walk, a child Valgrind error above `0 errors from 0
contexts`, `clif_A != clif_B` under the immediate-parent protocol, `clif_A ==
clif_B` under the inherited active-pass protocol, a missing deferral field, a
candidate 3 drop path, a magic-number or process-exit registry or arena
implementation, a positive T-C3 marked-met claim, or a weakened inherited
assertion or fault arm.

# talma_k27 readAll result-tuple release

## k27 scope and rotation

`talma_k27` is the `readAll` result-tuple release tier. It rotates `talma_k26`
into retained `tiers/talma_k26/` (84 files, copy identity 84/84, 84 pinned
sha256 rows; 80 retained tiers), keeps 86 files in `current/`, adds
`current/test/k27_release.py` (emitting `K27 RELEASE OK`) and
`current/test/k27_release_policy.py` (emitting `K27 RELEASE POLICY OK`), and
changes exactly 1 changed compiler-source file among 19 compiler source files
(18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules
other than `loader.talma`, and `current/src/compiler.talma`):
`current/lib/cmp/loader.talma` (sha256
`23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`). The other
17 `current/lib/cmp/*.talma` modules, including `current/lib/cmp/base.talma`
(sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), are
byte-identical to `tiers/talma_k26/`. Records are in
`current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`,
`current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`.
`current/frozen.clif` is 1359982 bytes sha256
`7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`.

## k27 readAll tuple ownership and escape contract

1. Allocation site: `readAll` (`base.talma:278-281`) allocates the source
   buffer and calls `readAllGo`; `readAllGo` (`base.talma:284-296`) returns one
   raw `(tuple off buf)` 16-byte headerless tuple cell on its base case. No
   other tuple is allocated by `readAll` or `readAllGo` per call. Self-compile
   loads 19 source files and the k26 report records
   `D$$cmp_2fbase$$readAllGo 19 304`; the fixed input loads one source file per
   cycle and releases one tuple of 1 block / 16 bytes.
2. Call sites and sole owners: `readAll` has exactly two call sites in the
   current compiler source, both in `loader.talma`: `mlTryReadZ` (file and
   module reads, `loader.talma:407-416`, call `(readAll fd)`) and the stdin
   branch of `mlLoadProgram` (`loader.talma:1881-1889`, call `(readAll 0)`). An
   audit of `current/lib/cmp/*.talma`, `current/src/compiler.talma`, and
   `current/test/multi_compile_driver.talma` confirms no other call site. Each
   call site receives the tuple once, extracts both scalar fields, frees the
   tuple once, and never reads the tuple again. The returned tuple is not
   stored in a module record, surface form, `srcs` list, emitted tuple, or
   later-used structure.
3. No escaping pointer (`no escaping pointer`): the tuple fields are `off`
   (length) and `buf` (source buffer base pointer). `buf` is copied to `src`
   and stored in the loader source list for later `mlFreeSourceBuffers`;
   freeing the tuple cell does not free `buf`. `len` is a scalar. The separate
   `mlTryReadZ` 3-tuple and `mlLoadProgram` 4-tuple are different allocations
   and remain `loader_records` debt.
4. Exactly once (`no duplicate pointer`): each successful `readAll` call
   returns one fresh tuple; each call site frees it once. No tuple pointer is
   shared between the two call sites. Failed `open` in `mlTryReadZ` returns
   `(tuple 0 0 0)` without calling `readAll`; the exit path does not free that
   3-tuple. There is no double free.
5. Release point and ordering: in `mlTryReadZ`, `(free pair)` follows
   `(getField pair 0)` and `(getField pair 1)` and precedes `(close fd)` and
   the separate `(tuple 1 len src)` return. In the `mlLoadProgram` stdin
   branch, `(free pair)` follows both `getField` reads and precedes the source
   list push, `(tokenize src len)`, `mlCheckStdinUse`, and `mlValidateRootMain`.
   No code reads the tuple after either free. `mlFreeSourceBuffers` still frees
   each source buffer once after emit; freeing the tuple earlier does not touch
   the buffer.
6. Repeat contract: each compile calls the loader once; each `readAll` call
   creates and frees a fresh tuple. The multi-compile driver calls the same
   loader each cycle. There is `no process-exit registry or arena` and no
   cross-compile sharing.
7. Contract note (`caller-owns-return`): `readAll` returns a caller-owned raw
   2-tuple `(len, src)`; a future caller must extract both scalar fields and
   free the tuple cell once. Both current call sites document and follow the
   caller-owns-return contract in commented code at the call sites; `base.talma`
   is byte-identical to retained `tiers/talma_k26/lib/cmp/base.talma`.
8. Debt closure note: the k26 `source_output_released` row
   `D$$cmp_2fbase$$readAllGo` (19 blocks / 304 bytes) moves to 0 blocks / 0
   bytes and the `source_output_released` family moves to 0 blocks / 0 bytes
   (compact 0/0). All other `raw_buf_list`, `loader_records`,
   `raw_tuple_scratch`, and `other_raw` allocations remain open debt with owner
   the `raw_buf_list` process-lifetime owner contract and the relevant loader
   or process-lifetime owner contract and trigger a later ownership tier;
   stale element pointers remain in the open `raw_buf_list` allocations.

## k27 fixed-point protocols

Immediate-parent protocol: parent seed `tiers/talma_k26/frozen.clif` (1359822
bytes sha256
`eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`) compiles
current source with `-I current/lib` to `clif_A`; `A` built from `clif_A` emits
`clif_B`; `B` built from `clif_B` emits `clif_C`. Measured `clif_A == clif_B ==
clif_C == current/frozen.clif` at 1359982 bytes sha256
`7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`; fire-on-fault
arms reject `clif_A != clif_B` and `clif_B != clif_C`. Inherited shared-bootstrap
active-pass from `tiers/talma_k14/frozen.clif` measures `clif_A` at 1358584
bytes sha256
`f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e` with
`clif_A != clif_B` and `clif_B == clif_C == current/frozen.clif`.

## k27 release evidence and fault isolation

Self-compile heap attribution (`current/test/heap_attribution.py`): parent k26
heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544
freed_requested_bytes=7798112 live_requested_bytes=81628432` with row `readAllGo`
19/304 (`D$$cmp_2fbase$$readAllGo`); child k27 heap totals are
`malloc=2486446 free=11738 live=2474708 requested_bytes=89470584
freed_requested_bytes=7798448 live_requested_bytes=81672136` with `readAllGo`
row 0/0. Cross-pair x1 (child runtime on retained k26 source) totals are
`malloc=2485215 free=11737 live=2473478 requested_bytes=89426544
freed_requested_bytes=7798416 live_requested_bytes=81628128` with row 0/0;
cross-pair x2 (parent k26 runtime on current source) totals are
`malloc=2486446 free=11719 live=2474727 requested_bytes=89470584
freed_requested_bytes=7798144 live_requested_bytes=81672440` with row 19/304.
The isolated parent-source release is 19/304 and the current-source release is
19/304 (19 blocks / 304 bytes); the isolated good-versus-fault deltas are
19/304 removed all, 19/304 removed file, and 0/0 removed stdin, with
`no_other_caller_row_changed=yes` and `emitted_clif_equals_current=yes`. Fixed
input `current/test/k14_select_probe.talma` releases 1/16 per cycle (1 block /
16 bytes) with fault deltas 1/16 removed all, 1/16 removed file, and 0/0
removed stdin, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`,
output equality at sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free. The stdin arm output is sha256
`280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes)
with good-versus-fault output equality; stdin `readAllGo` rows are 0/0 good,
1/16 removed stdin, 1/16 removed all, and 0/0 removed file, with delta 1/16.
Fault compilers for removed all frees, removed file-site free, removed
stdin-site free, double free, and free before last read fail as expected; the
double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/4.
The single-input limitation applies: `current/test/k14_select_probe.talma` is
the only fixed input; the file-site release is exercised by the fixed input and
the stdin site is covered by the separate stdin arm; no post-cleanup snapshot is
added and no claim is made for data-bearing or multi-module fixed inputs beyond
self-compile. The benchmark host-row follow-up is fixed in k27: `run.sh`
measures `/proc/loadavg` and `scaling_cur_freq` with `/proc/cpuinfo` fallback and
emits both rows from the run that writes the record; the four new host-row fault
arms are covered by K27d and there is no finding row change.

## k27 valgrind, leak-check trigger, and instrument limits

Valgrind `--leak-check=no` pins: child k27 self-compile 0/0, child fixed-input
driver 0/0, and child stdin compile 0/0, each `0 errors from 0 contexts`; k14
probe parent pin 21 errors from 5 contexts; reverted k22 comparison pin 30811
errors from 52 contexts; fault free-before-read pin 38/4 and double-free pin
19/2. Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak
cleanliness; the leak-check trigger is a later charter or named tool
requirement for a leak-check-enabled instrument, and no leak-clean claim is
made. The libc malloc/free interposer cannot see non-libc storage, overreads,
or reference-count imbalance; counts depend on source size and this single host
and session.

## k27 compiler benchmark

`current/COMPILER_BENCHMARK.md` was regenerated by `benchmarks/compiler/run.sh`
with parent seed `tiers/talma_k14/frozen.clif` and child seed
`current/frozen.clif`, one warm-up, N=9, 4 GB vmem and 60 s per-process caps.
The runner measured and wrote the `host loadavg` and `cpu frequency` Conditions
rows from `/proc/loadavg` and `scaling_cur_freq` (with `/proc/cpuinfo` `cpu MHz`
fallback); no manual post-edit was made. Parent k14 to child k27 self-compile
median is 0.189790 s to 0.171655 s (`-9.56%`), peak RSS 119764 KiB to 114972
KiB, malloc 2497257 to 2486446, `self-compile free` 55 to 11738
(`+21241.82%`) under the single `self-compile free` exemption, live 2497202 to
2474708, and requested bytes 89515384 to 89470584; no non-free metric exceeds
the 10% margin, no compiler pass or translation rule changed, no timing
threshold is asserted, and no CI timing assertion is added.

## k27 outcome, findings, and falsifier

`OUTCOME T-C3=not met` remains on both self-compile and fixed-input evidence; no
target is marked met. Remaining open debt is the `transmutes` list and
`ctNameCell` tuples, `loader_records` including `mlTryReadZ` 3-tuples and loader
module and context records, the rest of `raw_buf_list`, the `vt` list,
`raw_tuple_scratch`, `other_raw`, residual source buffer and other tuples, and
all ADT families; owner is the `raw_buf_list` process-lifetime owner contract
and the relevant loader or process-lifetime owner contract, and trigger is a
later raw-buffer/list or loader ownership tier.

Rationale: candidate 2 slice 2 requires escape analysis over raw builder
handles; the k24 deferral and remaining-debt note remain in force, and candidate
3 root-drop is blocked by the k23 hazard inventory.

Owner: long-lived compiler ownership, cleanup, and memory safety objective
(carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and
the relevant loader or process-lifetime owner contract.

Trigger: a later raw-buffer/list or loader ownership tier for the remaining open
allocations, and a bounded charter that introduces compiler-side
transient-builder escape analysis or an explicit raw owner-handle contract for
candidate 2 slice 2.

Remaining-debt note: the readAll result tuple is released at both call sites and
the `source_output_released` row is 0 blocks / 0 bytes; `transmutes`,
`loader_records`, the rest of `raw_buf_list`, `vt` list backing and state,
`raw_tuple_scratch`, `other_raw`, residual tuples, and ADT families remain open
with owner and trigger recorded; candidate 2 slice 2 remains explicitly deferred
and is not closed; `T-C3` remains not met.

Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and
escape analysis) remains explicitly deferred with rationale, owner, trigger, and
remaining-debt note; candidate 2 is not completed and not waived and is not
closed.

Candidate 3 status: candidate 3 root-drop implementation has not started; this
tier does not implement candidate 3 root-drop paths.

`F049` and `F070` remain `carried` with historical k1 and k18 through k27
evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains
`resolved` with `closure:3`; `rows=79` and `closure:3` are retained; no active
`T-C4` row is present. K27a covers rotation, 84 pinned rows, the one-file
compiler-source allowlist with 17 unchanged `lib/cmp` modules and unchanged
`base.talma`, `borrow.talma`, `rc.talma`, and `compiler.talma`,
immediate-parent equality, inherited active-pass inequality, and
source/seed/rotation faults; K27b covers the static policy and record with
fire-on-fault arms; K27c covers the release runner, cross-pairs, fault compilers,
stdin arm, Valgrind pins, and fresh determinism rerun; K27d covers inherited
policies, docs, root, findings, benchmark host-row faults, and license arms.

Falsifier: a readAll tuple free that does not release 19 blocks / 304 bytes on
self-compile or 1 block / 16 bytes per cycle on the fixed input or 1 block / 16
bytes on the stdin arm, another caller row changing, a fault compiler passing
its release assertion, a post-free read of the readAll tuple, a source buffer
lifetime change, a child Valgrind error above `0 errors from 0 contexts`,
`clif_A != clif_B` under the immediate-parent protocol, `clif_A == clif_B`
under the inherited active-pass protocol, a missing deferral field, a candidate
3 drop path, a magic-number or process-exit registry or arena implementation, a
positive T-C3 marked-met claim, or a weakened inherited assertion or fault arm.

# talma_k28 mlTryReadZ result-tuple release

## k28 scope and rotation

`talma_k28` is the `mlTryReadZ` result-tuple release tier. It rotates `talma_k27`
into retained `tiers/talma_k27/` (86 files, copy identity 86/86, 86 pinned
sha256 rows; 81 retained tiers), keeps 88 files in `current/`, adds
`current/test/k28_release.py` (emitting `K28 RELEASE OK`) and
`current/test/k28_release_policy.py` (emitting `K28 RELEASE POLICY OK`), and
changes exactly 1 changed compiler-source file among 19 compiler source files
(18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules
other than `loader.talma`, and `current/src/compiler.talma`):
`current/lib/cmp/loader.talma` (sha256
`399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`). The other
17 `current/lib/cmp/*.talma` modules, including `current/lib/cmp/base.talma`
(sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), are
byte-identical to `tiers/talma_k27/`. Records are in
`current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`,
`current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`.
`current/frozen.clif` is 1360245 bytes sha256
`fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`.

## k28 mlTryReadZ tuple ownership and escape contract

1. Allocation site: `mlTryReadZ` (`loader.talma:403-420`; definition lines
   410-419) returns one raw 3-tuple cell on both branches: `(tuple 0 0 0)` on
   open failure and `(tuple 1 len src)` on success (24-byte headerless tuple).
   No other tuple is allocated by `mlTryReadZ` per call. The parent k27
   self-compile report records `D$$cmp_2floader$$mlTryReadZ 37 888`; 37
   allocations are 19 successful source or module reads plus 18 failed candidate
   path reads, each 24 bytes for 888 bytes; fixed input file mode performs one
   successful `mlTryReadZ` per cycle for 1 block / 24 bytes.
2. Call sites and owners: `mlTryReadZ` has exactly two call sites in the current
   compiler source, both in `loader.talma`: `mlSearchRoots`
   (`mlTryReadZ (bufData b)`, `loader.talma:443-468`) and the direct-root path
   of `mlLoadModule` (`mlTryReadZ directP`, `loader.talma:559-598`). An audit of
   `current/lib/cmp/*.talma`, `current/src/compiler.talma`, and
   `current/test/multi_compile_driver.talma` confirms no other call site. In
   `mlSearchRoots`, a failed tuple (`getField r 0 == 0`) is owned by that frame
   and freed once at `loader.talma:467` before recursing to the next root; a
   successful tuple is returned upward through `mlSearchModuleFile` to
   `mlLoadModule`. In `mlLoadModule`, the direct or searched `r` is owned by
   that frame; fields 1 and 2 are copied to `len` and `src`, and `r` is freed
   once at `loader.talma:580` before any later use. The handle is not returned
   (`mlLoadModule` returns `mod`). The all-roots-exhausted tuple is freed at
   `loader.talma:450` before `mlDie`, and a direct-open failure tuple is freed at
   `loader.talma:575` before `mlDie`; error exits through `mlDie` are process
   exit paths outside successful-compile release measurements and leave no
   tuple live on any successful compile.
3. No escaping pointer (`no escaping pointer`): the tuple fields are `found`
   (0 or 1), `len` (scalar), and `src` (source buffer base pointer). `src` is
   pushed into the loader source list at `loader.talma:588` and is freed later
   by `mlFreeSourceBuffers`; freeing the 3-tuple cell does not free or modify
   `src`. No 3-tuple pointer is stored in a module record, surface form, source
   list, emitted tuple, or later-used structure. The `mlTryReadZ` tuple is
   distinct from the `mlLoadProgram` 4-tuple and the `readAll` 2-tuple;
   `readAll` stays freed by k27.
4. Exactly once (`no duplicate pointer`): each `mlTryReadZ` call returns one
   fresh 3-tuple; each successful compile frees each successful tuple once in
   `mlLoadModule` and each failed candidate tuple once in `mlSearchRoots`. No
   tuple pointer is shared between callers and there is no double free.
5. Release point and ordering: in `mlSearchRoots`, `(free r)` follows the
   `(getField r 0)` check on the failure branch and precedes the recursive
   `mlSearchRoots` call. In `mlLoadModule`, `(free r)` follows `(getField r 1)`
   and `(getField r 2)` and precedes label extraction, the source-list push,
   tokenize and parse, module construction, and recursive dependency scan. No
   code reads `r` after either free.
6. Repeat contract: each compile calls the loader once; each `mlTryReadZ` call
   creates and frees a fresh tuple. The multi-compile driver calls the same
   loader each cycle. There is `no process-exit registry or arena` and no
   cross-compile sharing.
7. Contract note (`caller-owns-return`): `mlTryReadZ` returns a caller-owned raw
   3-tuple `(found, len, src)` whose cell every consumer must free once after
   extracting fields, while `src` remains owned by the loader source list until
   `mlFreeSourceBuffers`. The contract is documented at the definition and both
   consumer sites in `current/lib/cmp/loader.talma`; the existing `free` extern
   is kept and no new definition is added.
8. Debt closure note: the k27 `loader_records` row
   `D$$cmp_2floader$$mlTryReadZ` (37 blocks / 888 bytes) moves to 0 blocks / 0
   bytes. `mlLoadProgram` 4-tuples (1 block / 32 bytes), `mlAlloc` records
   (12788 blocks / 1023824 bytes), `mlPair` tuples, other loader records, and
   all other families remain open debt with owner the relevant loader or
   process-lifetime owner contract and trigger a later loader or ownership tier.

## k28 fixed-point protocols

Immediate-parent protocol: parent seed `tiers/talma_k27/frozen.clif` (1359982
bytes sha256
`7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`) compiles
current source with `-I current/lib` to `clif_A`; `A` built from `clif_A` emits
`clif_B`; `B` built from `clif_B` emits `clif_C`. Measured `clif_A == clif_B ==
clif_C == current/frozen.clif` at 1360245 bytes sha256
`fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`; fire-on-fault
arms reject `clif_A != clif_B` and `clif_B != clif_C`. Inherited shared-bootstrap
active-pass from `tiers/talma_k14/frozen.clif` measures `clif_A` at 1358847
bytes sha256
`b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5` with
`clif_A != clif_B` and `clif_B == clif_C == current/frozen.clif`.

## k28 release evidence and fault isolation

Self-compile heap attribution (`current/test/heap_attribution.py`): parent k27
heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584
freed_requested_bytes=7798448 live_requested_bytes=81672136` with row
`mlTryReadZ` 37/888 (`D$$cmp_2floader$$mlTryReadZ`) and `mlLoadProgram` 1/32;
child k28 heap totals are `malloc=2488148 free=11777 live=2476371
requested_bytes=89532712 freed_requested_bytes=7799496
live_requested_bytes=81733216` with `mlTryReadZ` row 0/0 and `mlLoadProgram`
1/32. Cross-pair x1 (child runtime on retained k27 source) totals are
`malloc=2486446 free=11775 live=2474671 requested_bytes=89470584
freed_requested_bytes=7799336 live_requested_bytes=81671248` with row 0/0;
cross-pair x2 (parent k27 runtime on current source) totals are
`malloc=2488148 free=11740 live=2476408 requested_bytes=89532712
freed_requested_bytes=7798608 live_requested_bytes=81734104` with row 37/888.
The isolated parent-source release is 37/888 and the current-source release is
37/888 (37 blocks / 888 bytes); the isolated good-versus-fault deltas are
37/888 removed all, 19/456 removed success-path (19 blocks / 456 bytes), and
18/432 removed failed-path (18 blocks / 432 bytes), with
`no_other_caller_row_changed=yes` and `emitted_clif_equals_current=yes`. Fixed
input `current/test/k14_select_probe.talma` releases 1/24 per cycle (1 block /
24 bytes) with fault deltas 1/24 removed all, 1/24 removed success-path, and 0/0
removed failed-path, per-cycle malloc equality
`fault_per_cycle_malloc_equality=yes`, output equality at sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free. The stdin control output is
sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441
bytes) with good-versus-fault output equality; stdin `mlTryReadZ` rows are 0/0
good and 0/0 for all faults with delta 0/0, stdin `readAllGo` is 0/0, and stdin
is a control only because the stdin path does not call `mlTryReadZ`. Fault
compilers for `fault_removed_all`, `fault_removed_success`, and
`fault_removed_failed`, plus `fault_double_free` and `fault_before_read`, fail as
expected; double-free Valgrind pin is 19/2 and free-before-read Valgrind pin is
38/6. The single-input limitation applies: `current/test/k14_select_probe.talma`
is the only fixed input; the release occurs in the loader before the existing
`talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made
for data-bearing or multi-module fixed inputs beyond self-compile.

## k28 valgrind, leak-check trigger, and instrument limits

Valgrind `--leak-check=no` pins: `valgrind_child_self=0/0`,
`valgrind_child_fixed_input=0/0`, and `valgrind_child_stdin=0/0`, each
`0 errors from 0 contexts`; `valgrind_k14_parent=21/5` (21 errors from 5
contexts); `valgrind_reverted_k22=30811/52` (30811 errors from 52 contexts);
fault free-before-read pin 38/6 and double-free pin 19/2. Valgrind deduplicates
contexts and `--leak-check=no` cannot assert leak cleanliness; the leak-check
trigger is a later charter or named tool requirement for a leak-check-enabled
instrument, and `no leak-clean claim` is made. The libc malloc/free interposer
cannot see non-libc storage, overreads, or reference-count imbalance; counts
depend on source size and this single host and session.

## k28 compiler benchmark

`current/COMPILER_BENCHMARK.md` was regenerated by `benchmarks/compiler/run.sh`
with parent seed `tiers/talma_k14/frozen.clif` and child seed
`current/frozen.clif`, one warm-up, N=9, 4 GB vmem and 60 s per-process caps.
The runner emitted both `host loadavg` and `cpu frequency` rows with no manual
post-edit. Parent k14 to child k28 self-compile median is 0.188849 s to 0.172731
s (`-8.53%`), peak RSS 118652 KiB to 114784 KiB, malloc 2498963 to 2488148,
`self-compile free` 55 to 11777 (`+21312.73%`) under the single `self-compile
free` exemption, live 2498908 to 2476371, and requested bytes 89577512 to
89532712; no non-free metric exceeds the 10% margin, no compiler pass or
translation rule changed, no timing threshold is asserted, and no CI timing
assertion is added.

## k28 outcome, findings, and falsifier

`OUTCOME T-C3=not met` remains on both self-compile and fixed-input evidence; no
target is marked met. Remaining open debt is `mlLoadProgram` 4-tuples, `mlAlloc`
records, `mlPair` tuples, `mlLoadModule` return records, other `loader_records`,
the `transmutes` list and `ctNameCell` tuples, the rest of `raw_buf_list`,
`raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the
`raw_buf_list` process-lifetime owner contract and the relevant loader or
process-lifetime owner contract, and trigger is a later raw-buffer/list or
loader ownership tier; stale element pointers remain in the open `raw_buf_list`
allocations.

Rationale: candidate 2 slice 2 (`non-escaping transient builders` and escape
analysis) requires escape analysis over raw builder handles; the k24 and k25
deferrals and remaining-debt note remain in force, and candidate 3 root-drop is
blocked by the k23 hazard inventory.

Owner: long-lived compiler ownership, cleanup, and memory safety objective
(carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and
the relevant loader or process-lifetime owner contract.

Trigger: a later raw-buffer/list or loader ownership tier for the remaining open
allocations, and a bounded charter that introduces compiler-side
transient-builder escape analysis or an explicit raw owner-handle contract for
candidate 2 slice 2.

Remaining-debt note: the `mlTryReadZ` result tuple is released at both consumer
paths and the `mlTryReadZ` row is 0 blocks / 0 bytes; `mlLoadProgram`
4-tuples, `mlAlloc` records, `mlPair`, `mlLoadModule` return records, other
`loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`,
residual tuples, and ADT families remain open with owner and trigger recorded;
candidate 2 slice 2 remains explicitly deferred and is not closed; `T-C3`
remains not met.

Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and
escape analysis) remains explicitly deferred with rationale, owner, trigger, and
remaining-debt note; candidate 2 is not completed and not waived and is not
closed.

Candidate 3 status: candidate 3 root-drop implementation has not started; this
tier does not implement candidate 3 root-drop paths.

`F049` and `F070` remain `carried` with historical k1 and k18 through k28
evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains
`resolved` with `closure:3`; `rows=79` and `closure:3` are retained; no active
`T-C4` row is present. `K28a` covers rotation, 86 pinned rows, the one-file
compiler-source allowlist with 17 unchanged `lib/cmp` modules and unchanged
`base.talma`, `borrow.talma`, `rc.talma`, and `compiler.talma`, immediate-parent
equality, inherited active-pass inequality, and source/seed/rotation faults;
`K28b` covers the static policy and record with fire-on-fault arms; `K28c`
covers the release runner, cross-pairs, fault compilers, stdin control, Valgrind
pins, immutable-pin cache-poison arms, and fresh determinism rerun; `K28d`
covers inherited policies, docs, root, findings, benchmark host-row faults, and
license arms.

Falsifier: an `mlTryReadZ` tuple free that does not release 37 blocks / 888
bytes on self-compile or 1 block / 24 bytes per cycle on the fixed input or
1 block / 24 bytes on the fixed-input faults, another caller row changing, a
fault compiler passing its release assertion, a post-free read of an
`mlTryReadZ` tuple, a source buffer lifetime change, a child Valgrind error above
`0 errors from 0 contexts`, `clif_A != clif_B` under the immediate-parent
protocol, `clif_A == clif_B` under the inherited active-pass protocol, a missing
deferral field, a candidate 3 drop path, a magic-number or process-exit registry
or arena implementation, a positive T-C3 marked-met claim, or a weakened
inherited assertion or fault arm.

# talma_k30 mlLoadModule label-tuple release

## k30 scope and rotation

`talma_k30` is the `mlLoadModule` label-tuple release tier with a bounded
gate-cost reduction. It rotates `talma_k29` into retained `tiers/talma_k29/`
(90 files, copy identity 90/90, 90 pinned sha256 rows; 83 retained tiers), keeps
92 files in `current/`, adds `current/test/k30_release.py` (emitting
`K30 RELEASE OK`) and `current/test/k30_release_policy.py` (emitting
`K30 RELEASE POLICY OK`), and changes exactly 1 changed compiler-source file
among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17
`current/lib/cmp/*.talma` modules other than `loader.talma`, and
`current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256
`b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`). The other
17 `current/lib/cmp/*.talma` modules, including `current/lib/cmp/base.talma`
(sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), remain
byte-identical to `tiers/talma_k29/`. Records are in
`current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`,
`current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and
`current/GATE_COST.md`. `current/frozen.clif` is 1360269 bytes sha256
`0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`.

## k30 mlLoadModule label-tuple ownership and escape contract

1. Definition and owner contract: `mlLoadModule` (`loader.talma:566-609`;
   contract comment `loader.talma:559-565`) returns the caller-owned module
   record `mod`. The parent k29 self-compile report records
   `D$$cmp_2floader$$mlLoadModule` 19 blocks / 304 bytes (19 allocations at 16
   bytes each: 1 direct root plus 18 imported modules), and fixed input file
   mode loads one direct-root module for 1 block / 16 bytes per cycle.
2. Allocation branches: `lab` is a frame-local raw 2-tuple allocated by exactly
   one of two branches at `loader.talma:588-591`: `(tuple directP directL)` when
   `directP` is nonzero (direct root) or `(tuple (bufData lb) (bufLen lb))`
   after `mlMakeLabel` (searched/imported module). The frame owns the raw
   2-tuple lab until release; no other tuple is allocated in `mlLoadModule`.
3. Release point: after both scalar field reads `(getField lab 0)` and
   `(getField lab 1)`, this frame calls `(free lab)` once at
   `loader.talma:592-597` before `mlDiagSet`, the source-list push,
   tokenize/parse, module construction, recursive scan, and module return.
   `labelP` and `labelL` are scalar copies; for direct mode they point into
   argv, and for searched mode they point into the `mlMakeLabel` buffer. Freeing
   the tuple cell does not free or modify that buffer or slice. No label-tuple
   pointer escapes: no escaping pointer is stored in a module record, surface
   form, source list, emitted tuple, or later-used structure, and no duplicate
   pointer is freed; each module load allocates one fresh label tuple and frees
   it once in its own frame. Cycle and direct-open error paths call `mlDie`
   before `lab` is allocated and are process-exit paths outside successful
   compile release measurements.
4. Debt closure note: the k29 `loader_records` row
   `D$$cmp_2floader$$mlLoadModule` (19 blocks / 304 bytes) moves to 0 blocks / 0
   bytes and the `mlLoadModule` label row is closed. `mlLoadProgram` 4-tuples
   remain 1/32; `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module
   records, other loader records, the rest of `raw_buf_list`,
   `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell`
   tuples, and all ADT families remain open debt with owner the `raw_buf_list`
   process-lifetime owner contract and the relevant loader or process-lifetime
   owner contract and trigger a later raw-buffer/list or loader ownership tier;
   stale element pointers remain in the open `raw_buf_list` allocations. No
   process-exit registry or arena is introduced.

## k30 fixed-point protocols

Immediate-parent protocol from parent seed `tiers/talma_k29/frozen.clif`
(1360245 bytes sha256
`fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`): `P` emits
current source to `clif_A`; `A` emits to `clif_B`; `B` emits to `clif_C`.
Measured `clif_A == clif_B == clif_C == current/frozen.clif` at 1360269 bytes
sha256 `0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`.
Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps
`clif_A != clif_B` with `clif_A` 1358871 bytes sha256
`f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628` and
`clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule
changed; `K30a` has fire-on-fault arms for `clif_A != clif_B`,
`clif_B != clif_C`, changed seed, changed source outside the one-file
allowlist, reverted allowed source, retained k29 pin drift, copy mode drift,
current extra/missing/swapped file, and changed module count.

## k30 release evidence and fault isolation

Parent k29 self-compile heap totals are
`malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216`
with `mlLoadModule` row 19/304 and `mlLoadProgram` row 1/32; child k30 totals
are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360`
with `mlLoadModule` row 0/0 and `mlLoadProgram` row 1/32. Cross-pair x1 totals
are `malloc=2488148 free=11796 live=2476352 requested_bytes=89532712 freed_requested_bytes=7799800 live_requested_bytes=81732912`
with row 0/0; cross-pair x2 totals are
`malloc=2489044 free=11777 live=2477267 requested_bytes=89567160 freed_requested_bytes=7799496 live_requested_bytes=81767664`
with row 19/304. The isolated parent-source and current-source release are both
19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault deltas are
19/304 removed all, 1/16 removed direct-root only (1 block / 16 bytes), and
18/288 removed searched/import only (18 blocks / 288 bytes). Other caller rows
do not change and emitted CLIF equals `current/frozen.clif`. Fault compilers
`fault_removed_all`, `fault_removed_direct`, `fault_removed_import`,
`fault_double_free`, and `fault_before_read` fail as expected. Fixed-input
multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault
deltas 1/16 removed all, 1/16 removed direct-root, and 0/0 removed
searched/import, per-cycle malloc equality
`fault_per_cycle_malloc_equality=yes`, output sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free, and `series_identical=yes`. The
stdin control with `current/test/k14_select_probe.talma` records output sha256
`280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441
bytes), `mlLoadModule` rows 0/0 for good and all faults, and `mlLoadProgram`
row 1/32; stdout and fault output equality hold. The single-input limitation is
that `current/test/k14_select_probe.talma` is the only fixed input; the release
occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no
post-cleanup snapshot is added, and no claim is made for data-bearing or
multi-module fixed inputs beyond self-compile.

## k30 valgrind, leak-check trigger, and instrument limits

Child k30 self-compile, child fixed-input, and child stdin Valgrind
`--leak-check=no` report 0 errors from 0 contexts (`valgrind_child_self=0/0`,
`valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`). The immutable k14
probe parent pin retains 21 errors from 5 contexts
(`valgrind_k14_parent=21/5`) and the k22 reverted-fix comparison retains 30811
errors from 52 contexts (`valgrind_reverted_k22=30811/52`) after immutable tier
and fixed-input hash checks. The double-free fault pin is 19/2 and the
free-before-read fault pin is 38/6. The interposer sees libc `malloc`/`free`
only and cannot attribute allocation sites or detect overreads; Valgrind
deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness. The
leak-check trigger is a later charter or named tool requirement for a
leak-check-enabled instrument; no leak-clean claim is made.

## k30 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k30
self-compile median 0.188042 s to 0.170889 s (`-9.12%`), peak RSS 118652 KiB to
114720 KiB, malloc 2499860 to 2489044, `self-compile free` 55 to 11796
(`+21347.27%`) under the single `self-compile free` exemption, live 2499805 to
2477248, and requested bytes 89611960 to 89567160. No non-free metric is above
10%; runner-written host rows are present with no manual post-edit; no compiler
pass or translation rule changed.

## k30 outcome, findings, and falsifier

`F049` and `F070` remain `carried` with historical k1 and k18 through k30
evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains
`resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not
met`; no target is marked met; no timing threshold is asserted; no CI timing
assertion is added. The k30 gate-cost reduction adds a `bounded parallel
doc-policy group` for K8d-K10d and K11d-K14d with deterministic output replay,
child failure propagation, fault counts carried through files, and a
`concurrency-safe policy cache`, while inherited k29 mechanisms remain intact;
`current/GATE_COST.md` records the timing arithmetic without a timing threshold.
Gate arms `K30a`, `K30b`, `K30c`, and `K30d` cover rotation, policy, mechanism,
and docs/root fault arms. Candidate 2 slice 2 (`non-escaping transient
builders` and escape analysis) stays explicitly deferred with rationale, owner,
trigger, and remaining-debt note and is not completed and not waived; candidate
3 root-drop implementation has not started; no process-exit registry or arena
is introduced.

Rationale: the label tuple is a non-escaping transient allocation owned by one
`mlLoadModule` frame; releasing it after both scalar reads closes the row
without changing record or buffer lifetime.
Owner: long-lived compiler ownership, cleanup, and memory safety objective
(carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and
the relevant loader or process-lifetime owner contract.
Trigger: a later raw-buffer/list or loader ownership tier.
Remaining-debt note: `mlLoadProgram` 4-tuples, `mlAlloc` records, `mlPair`,
`mlLoadModule` module records, other `loader_records`, the rest of
`raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes` list and
`ctNameCell`, and ADT families remain open with owner and trigger recorded;
candidate 2 slice 2 remains explicitly deferred and is not closed; `T-C3`
remains not met.
Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and
escape analysis) remains explicitly deferred with rationale, owner, trigger, and
remaining-debt note; candidate 2 is not completed and not waived and is not
closed.
Candidate 3 status: candidate 3 root-drop implementation has not started; this
tier does not implement candidate 3 root-drop paths.
Falsifier: a label tuple free that does not release 19 blocks / 304 bytes on
self-compile or 1 block / 16 bytes per cycle on fixed input or the branch
deltas, another caller row changing, a fault compiler passing its release
assertion, a post-free read or double free, a label buffer or slice lifetime
change, a child Valgrind error above `0 errors from 0 contexts`,
`clif_A != clif_B` under the immediate-parent protocol, `clif_A == clif_B`
under the inherited active-pass protocol, a missing deferral field, a candidate
3 drop path, a positive T-C3 marked-met claim, or a weakened inherited
assertion or fault arm.

# talma_k31 mlEncodeId result-tuple release

## k31 scope and rotation

The `talma_k31` tier rotates baseline `current/` into retained `tiers/talma_k30/` as an exact 92-file copy with copy identity 92/92, 92 pinned sha256 rows, and preserved executable modes; the repository then holds 84 retained tiers. `current/` holds 94 files and changes exactly 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` sha256 `a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835`. The other 17 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` are byte-identical to `tiers/talma_k30/`; `current/lib/cmp/base.talma` is `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` is `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` is `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/src/compiler.talma` is `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`. The tier adds `current/test/k31_release.py` emitting `K31 RELEASE OK` and `current/test/k31_release_policy.py` emitting `K31 RELEASE POLICY OK`, and records in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `F049` and `F070` remain `carried` with k31 evidence while preserving historical k1 and k18 through k30 text and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; no target is marked met; `OUTCOME T-C3=not met`.

## k31 mlEncodeId ownership and escape contract

`mlEncodeId` at `loader.talma:123-125` returns one fresh caller-owned raw 2-tuple cell with no escaping pointer and no duplicate pointer; the enclosing release frame spans `loader.talma:569-617` allocated at `(tuple (bufData b) (bufLen b))` after `mlEncodeIdGo` fills buffer `b`; the definition documents the caller-owns-return contract. Its single call site is inside `mlLoadModule` at `loader.talma:605`; `loader.talma:605-610` binds `encP` with `(getField enc 0)` and `encL` with `(getField enc 1)`, records the caller-owned raw 2-tuple contract, and frees `enc` once with `(free enc)` before `mlModNew` and before any later use. `mlModNew` stores scalar copies at module offsets 16/24, and no module record, surface form, source list, emitted tuple, or later-used structure stores the tuple cell; the buffer `b` backing pointer and length remain owned and alive for later mangle functions; `mlLoadModule` returns `mod`, not `enc`. Each `mlEncodeId` call returns one fresh tuple, each successful compile frees each tuple once at its call site, no tuple pointer is shared between calls, and no double free occurs. Error paths call `mlDie` before or without accepting a successful compile and are process-exit paths outside successful-compile release measurements. The existing `free` extern is kept, no new definition or extern is added, and the `mlEncodeId` definition count and call-site count remain 1 and 1. The k30 row `D$$cmp_2floader$$mlEncodeId` 19 blocks / 304 bytes moves to 0 blocks / 0 bytes. `mlLoadProgram` 4-tuples at 1/32, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, `mlFinishRoot`, `mlCollectDefnEntry`, `mlMergeExternForm`, other `loader_records`, `transmutes` list and `ctNameCell`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, and ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and trigger a later loader or ownership tier. `mlLoadProgram` 4-tuples are not released because that requires `current/src/compiler.talma` and `current/test/multi_compile_driver.talma` caller changes.

## k31 fixed-point protocols

Immediate-parent protocol from parent seed `tiers/talma_k30/frozen.clif` (1360269 bytes sha256 `0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`): `P` emits current source to `clif_A`; `A` emits to `clif_B`; `B` emits to `clif_C`. Measured `clif_A == clif_B == clif_C == current/frozen.clif` at 1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`. Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358895 bytes sha256 `e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd` and `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed; `K31a` has fire-on-fault arms for `clif_A != clif_B`, `clif_B != clif_C`, changed seed, changed source outside the one-file allowlist, reverted allowed source, retained k30 pin drift, copy mode drift, current extra/missing/swapped file, and changed module count.

## k31 release evidence and fault isolation

Parent k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlEncodeId` row 19/304 and `mlLoadProgram` row 1/32; child k31 totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlEncodeId` row 0/0 and `mlLoadProgram` row 1/32. Cross-pair x1 totals are `malloc=2489044 free=11815 live=2477229 requested_bytes=89567160 freed_requested_bytes=7800104 live_requested_bytes=81767056` with row 0/0; cross-pair x2 totals are `malloc=2489876 free=11796 live=2478080 requested_bytes=89598240 freed_requested_bytes=7799800 live_requested_bytes=81798440` with row 19/304. The isolated parent-source and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault delta is 19/304 removed all (19 blocks / 304 bytes). Other caller rows do not change and emitted CLIF equals `current/frozen.clif`. Fault compilers `fault_removed_all`, `fault_double_free`, and `fault_before_read` fail as expected. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault delta 1/16 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `mlEncodeId` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdout and fault output equality hold. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile.

## k31 valgrind, leak-check trigger, and instrument limits

Child k31 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts (`valgrind_child_self=0/0`, `valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`). The immutable k14 probe parent pin retains 21 errors from 5 contexts (`valgrind_k14_parent=21/5`) and the k22 reverted-fix comparison retains 30811 errors from 52 contexts (`valgrind_reverted_k22=30811/52`) after immutable tier and fixed-input hash checks. The double-free fault pin is 19/2 and the free-before-read fault pin is 38/6. The interposer sees libc `malloc`/`free` only and cannot attribute allocation sites or detect overreads; Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness. The leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument; no leak-clean claim is made and no leak-clean claim is asserted.

## k31 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k31 self-compile median 0.189392 s to 0.174710 s (`-7.75%`), peak RSS 118652 KiB to 114872 KiB, malloc 2500693 to 2489876, `self-compile free` 55 to 11815 (`+21381.82%`) under the single `self-compile free` exemption, live 2500638 to 2478061, and requested bytes 89643040 to 89598240. No non-free metric is above 10%; runner-written host rows are present with no manual post-edit; no compiler pass or translation rule changed.

## k31 outcome, findings, and falsifier

`F049` and `F070` remain `carried` with historical k1 and k18 through k31 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; no timing threshold is asserted; no CI timing assertion is added. The k31 gate-cost reduction adds a bounded parallel release-runner group for K27c, K28c, K30c, and K31c after the K24c-K26c group using immutable K26 report pins and file-propagated fault counts, while inherited k29 and k30 mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the timing arithmetic without a timing threshold. Gate arms `K31a`, `K31b`, `K31c`, and `K31d` cover rotation, policy, mechanism, and docs/root fault arms. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced.

Rationale: the `enc` result tuple is a non-escaping transient allocation owned by one `mlLoadModule` frame; releasing it after both scalar reads closes `mlEncodeId` without changing record or buffer lifetime.
Owner: long-lived compiler ownership, cleanup, and memory safety objective (carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and the relevant loader or process-lifetime owner contract.
Trigger: a later raw-buffer/list or loader ownership tier.
Remaining-debt note: `mlLoadProgram` 4-tuples remain 1/32, `mlAlloc` records, `mlPair`, `mlLoadModule` module records, `mlFinishRoot`, `mlCollectDefnEntry`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes` list and `ctNameCell`, and ADT families remain open with owner and trigger recorded; candidate 2 slice 2 remains explicitly deferred and is not closed; `T-C3` remains not met.
Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) remains explicitly deferred with rationale, owner, trigger, and remaining-debt note; candidate 2 is not completed and not waived and is not closed.
Candidate 3 status: candidate 3 root-drop implementation has not started; this tier does not implement candidate 3 root-drop paths.
Falsifier: an `enc` free that does not release 19 blocks / 304 bytes on self-compile or 1 block / 16 bytes per cycle on fixed input, another caller row changing, a fault compiler passing its release assertion, a post-free read or double free, an encoded-id buffer or slice lifetime change, a child Valgrind error above `0 errors from 0 contexts`, `clif_A != clif_B` under the immediate-parent protocol, `clif_A == clif_B` under the inherited active-pass protocol, a missing deferral field, a candidate 3 drop path, a positive T-C3 marked-met claim, or a weakened inherited assertion or fault arm.

# talma_k32 loader mangle result-tuple release

## k32 scope and rotation

This is the mlMangleName and root-main result-tuple release. The `talma_k32` tier rotates baseline `current/` into retained `tiers/talma_k31/` as an exact 94-file copy with copy identity 94/94, 94 pinned sha256 rows, and preserved executable modes; the repository then holds 85 retained tiers. `current/` holds 96 files and changes exactly 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` sha256 `fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071`. The other 17 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` are byte-identical to `tiers/talma_k31/`; `current/lib/cmp/base.talma` is `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` is `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` is `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/src/compiler.talma` is `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`. The tier adds `current/test/k32_release.py` emitting `K32 RELEASE OK` and `current/test/k32_release_policy.py` emitting `K32 RELEASE POLICY OK`, and records in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `F049` and `F070` remain `carried` with k32 evidence while preserving historical k1 and k18 through k31 text and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; no target is marked met; `OUTCOME T-C3=not met`.

## k32 mangle result-tuple ownership and escape contract

`mlMangleName` at `loader.talma:132-144` returns one fresh caller-owned raw 2-tuple cell with no escaping pointer and no duplicate pointer; the definition comment documents the caller-owns-return contract and `(tuple (bufData b7) (bufLen b7))` is the only cell allocation. The four loader call sites copy both scalar fields and free the cell once: `mlCollectDefnEntry` at `loader.talma:788-800` covers both the root-main `(tuple np nl)` branch and the `mlMangleDefn` branch with one `(free target)` before `mlEntryNew`; `mlCollectBytesEntry` at `loader.talma:803-812` frees `(free target)` once after both reads and before `mlEntryNew`; `mlCollectDataVariants` at `loader.talma:840-881` binds `vTarP` and `vTarL`, frees `(free vTar)` once after both reads and before `mlEntryNew`, `synthCtorName`, `synthTagName`, `mlCollectDataFields`, and the recursive call; `mlCollectDataEntry` at `loader.talma:884-894` frees `(free target)` once after both reads and before `mlEntryNew` and `mlCollectDataVariants`. No call site reads the tuple pointer after free, stores the tuple pointer, or frees a pointer that is not the freshly allocated 16-byte tuple cell. `mlEntryNew` copies scalar values only and `mlAddLocal` stores the entry record, not the tuple pointer; no entry, module record, list, Program, Surface, or emitted tuple stores the tuple cell. The field values point into the `mlMangleName` buffer backing block (`bufNew 64`/`bufPush`) and its length; freeing the 16-byte tuple cell does not touch that backing block, so entry target slices stay valid; the mangle buffer backing and state cell remain open `raw_buf_list` debt and are not freed in this rung. Each compile creates fresh tuples; replay and multi-compile create fresh tuples per call. The existing `(extern "free" ((p ptr)) ptr)` is used; no new extern or definition is added, and `mlMangleName` and the four wrapper call counts remain 1 each. The k31 rows `D$$cmp_2floader$$mlMangleName` 1402 blocks / 22432 bytes and `D$$cmp_2floader$$mlCollectDefnEntry` 1 block / 16 bytes move to 0 blocks / 0 bytes. `mlLoadProgram` 4-tuples at 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, `transmutes` list and `ctNameCell`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, and ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and trigger a later loader or ownership tier.

## k32 fixed-point protocols

Immediate-parent protocol from parent seed `tiers/talma_k31/frozen.clif` (1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`): `P` emits current source to `clif_A`; `A` emits to `clif_B`; `B` emits to `clif_C`. Measured `clif_A == clif_B == clif_C == current/frozen.clif` at 1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`. Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359210 bytes sha256 `4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5` and `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed; `K32a` has fire-on-fault arms for `clif_A != clif_B`, `clif_B != clif_C`, changed seed, changed source outside the one-file allowlist, reverted allowed source, retained k31 pin drift, copy mode drift, current extra/missing/swapped file, and changed module count.

## k32 release evidence and fault isolation

Parent k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlMangleName` row 1402/22432, `mlCollectDefnEntry` row 1/16, and `mlLoadProgram` row 1/32; child k32 totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with `mlMangleName` row 0/0, `mlCollectDefnEntry` row 0/0, and `mlLoadProgram` row 1/32. Cross-pair x1 totals are `malloc=2489876 free=13218 live=2476658 requested_bytes=89598240 freed_requested_bytes=7822552 live_requested_bytes=81775688` with rows 0/0; cross-pair x2 totals are `malloc=2491833 free=11816 live=2480017 requested_bytes=89667112 freed_requested_bytes=7800136 live_requested_bytes=81866976` with rows 1402/22432 and 1/16. The isolated parent-source and current-source release are both 1403 blocks / 22448 bytes (compact 1403/22448); isolated good-versus-fault delta is 1403/22448 removed all, 973/15568 removed_defn, 364/5824 removed_bytes, 11/176 removed_data_type, and 55/880 removed_variant; the per-site deltas sum to the full-good delta, no other caller row changes, and each fault emits CLIF equal to the good child on the same source with identical malloc counts. Fault compilers `fault_removed_all`, `fault_removed_defn`, `fault_removed_bytes`, `fault_removed_data_type`, `fault_removed_variant`, `fault_double_free`, and `fault_before_read` fail as expected. Fixed-input multi-compile releases 22 blocks / 352 bytes per cycle (compact 22/352) with fault delta 22/352 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good mangle rows 0/0, isolated deltas 36/576 removed_all, 31/496 removed_defn, 1/16 removed_bytes, 2/32 removed_data_type, and 2/32 removed_variant, and zero invalid/double free. The stdin control with `current/test/k14_select_probe.talma` records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `mlMangleName` and `mlCollectDefnEntry` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdout and fault output equality hold. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the data and bytes mangle sites for a single compile; the release occurs in `mlCollectLocalMappings` during `mlLoadProgram` before the existing `talma_mc_cycle` mark, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm.

## k32 valgrind, leak-check trigger, and instrument limits

Child k32 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts (`valgrind_child_self=0/0`, `valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`, `valgrind_child_k9=0/0`). The immutable k14 probe parent pin retains 21 errors from 5 contexts (`valgrind_k14_parent=21/5`) and the k22 reverted-fix comparison retains 30811 errors from 52 contexts (`valgrind_reverted_k22=30811/52`) after immutable tier and fixed-input hash checks. The double-free fault pin is 364/1 and the free-before-read fault pin is 728/2. The interposer sees libc `malloc`/`free` only and cannot detect overreads; Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness. The leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument; no leak-clean claim is made and no leak-clean claim is asserted.

## k32 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k32 self-compile median 0.188742 s to 0.171405 s (`-9.19%`), peak RSS 119404 KiB to 114916 KiB, malloc 2502654 to 2491833, `self-compile free` 55 to 13219 (`+23934.55%`) under the single `self-compile free` exemption, live 2502599 to 2478614, and requested bytes 89711912 to 89667112, with no non-free metric above 10%; runner-written host rows are present with no manual post-edit; no compiler pass or translation rule changed.

## k32 outcome, findings, and falsifier

`F049` and `F070` remain `carried` with historical k1 and k18 through k32 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; no timing threshold is asserted; no CI timing assertion is added. The k32 gate-cost reduction adds K32c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, and K31c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k32 timing arithmetic without a timing threshold. Gate arms `K32a`, `K32b`, `K32c`, and `K32d` cover rotation, policy, release, and docs/root fault arms. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced.

Rationale: the `mlMangleName` result tuple and the root-main tuple are non-escaping transient allocations owned by one loader frame each; releasing each after both scalar reads closes the mangle result cells without changing record or buffer lifetime.
Owner: long-lived compiler ownership, cleanup, and memory safety objective (carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and the relevant loader or process-lifetime owner contract.
Trigger: a later raw-buffer/list or loader ownership tier.
Remaining-debt note: `mlLoadProgram` 4-tuples remain 1/32, `mlAlloc` records, `mlPair`, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes` list and `ctNameCell`, and ADT families remain open with owner and trigger recorded; candidate 2 slice 2 remains explicitly deferred and is not closed; `T-C3` remains not met.
Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) remains explicitly deferred with rationale, owner, trigger, and remaining-debt note; candidate 2 is not completed and not waived and is not closed.
Candidate 3 status: candidate 3 root-drop implementation has not started; this tier does not implement candidate 3 root-drop paths.
Falsifier: a mangle result tuple free that does not release 1403 blocks / 22448 bytes on self-compile or 22 blocks / 352 bytes per cycle on fixed input or the per-site deltas, another caller row changing, a fault compiler passing its release assertion, a post-free read or double free, a mangle buffer or slice lifetime change, a child Valgrind error above `0 errors from 0 contexts`, `clif_A != clif_B` under the immediate-parent protocol, `clif_A == clif_B` under the inherited active-pass protocol, a missing deferral field, a candidate 3 drop path, a positive T-C3 marked-met claim, or a weakened inherited assertion or fault arm.



# talma_k33 loader name-extractor result-tuple release

## k33 scope and rotation

This is the mlDefnName, mlBytesName, and mlDataTypeName raw result-tuple release. The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

## k33 name-extractor result-tuple ownership and escape contract

`mlDefnName` at `loader.talma:741-757` returns one fresh caller-owned raw 4-tuple cell with no escaping pointer and no duplicate pointer; `mlBytesName` at `loader.talma:760-769` returns one fresh caller-owned raw 4-tuple cell; `mlDataTypeName` at `loader.talma:772-795` returns one fresh caller-owned raw 5-tuple cell. The definition comments document the caller-owns-return contract and each `(tuple ...)` is the only cell allocation. The six loader call sites bind the cell, copy or discard the scalar fields, and free `(free name)` once: `mlCollectDefnEntry` at `loader.talma:798-817` copies fields 0 through 3, frees once, then runs the mangle and entry path; `mlCollectBytesEntry` at `loader.talma:820-836` copies fields 0 through 3, frees once, then runs the mangle and entry path; `mlCollectDataEntry` at `loader.talma:908-926` copies fields 0 through 4 including `tpc`, frees once, then runs the mangle, entry, and variant path; `mlRewriteDefnForm` at `loader.talma:1590-1610` discards the result after validation and frees once before the rewrite path; `mlRewriteDataForm` at `loader.talma:1656-1672` discards the result after validation and frees once before the rewrite path; `mlRewriteBytesForm` at `loader.talma:1675-1686` discards the result after validation and frees once before the rewrite path. No call site reads the tuple pointer after free, stores the tuple pointer, or frees a pointer that is not the freshly allocated 32-byte or 40-byte tuple cell. `mlEntryNew` copies scalar values only and `mlAddLocal` stores the entry record, not the tuple pointer; no entry, module record, list, Program, Surface, or emitted tuple stores the tuple cell. The field values are scalars or source slices owned by the loader source list; freeing the tuple cell does not touch the source buffers. Each compile creates fresh tuples; replay and multi-compile create fresh tuples per call. The existing `(extern "free" ((p ptr)) ptr)` is used; no new extern, helper, or definition is added. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes. `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, `transmutes` list and `ctNameCell`, and ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and trigger a later loader or ownership tier.

## k33 fixed-point protocols

Immediate-parent protocol from parent seed `tiers/talma_k32/frozen.clif` (1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`): `P` emits current source to `clif_A`; `A` emits to `clif_B`; `B` emits to `clif_C`. Measured `clif_A == clif_B == clif_C == current/frozen.clif` at 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`. Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3` and `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed; `K33a` has fire-on-fault arms for `clif_A != clif_B`, `clif_B != clif_C`, changed seed, changed source outside the one-file allowlist, reverted allowed source, retained k32 pin drift, copy mode drift, current extra/missing/swapped file, and changed module count.

## k33 release evidence and fault isolation

Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with `mlDefnName` row 1946/62272, `mlBytesName` row 728/23296, `mlDataTypeName` row 22/880, and `mlLoadProgram` row 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with those three extractor rows 0/0 and `mlLoadProgram` row 1/32. Cross-pair x1 totals are `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0; cross-pair x2 totals are `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows 1946/62272, 728/23296, and 22/880. The isolated parent-source and current-source release are both 2696 blocks / 86448 bytes (compact 2696/86448); isolated good-versus-fault deltas are `fault_removed_all` 2696/86448, `fault_removed_defn_collect` 973/31136, `fault_removed_defn_rewrite` 973/31136, `fault_removed_bytes_collect` 364/11648, `fault_removed_bytes_rewrite` 364/11648, `fault_removed_data_collect` 11/440, and `fault_removed_data_rewrite` 11/440; the per-site deltas sum to the full-good delta, no other caller row changes, and each fault emits CLIF equal to the good child on the same source with identical malloc counts. Fault compilers `fault_removed_all`, `fault_removed_defn_collect`, `fault_removed_defn_rewrite`, `fault_removed_bytes_collect`, `fault_removed_bytes_rewrite`, `fault_removed_data_collect`, `fault_removed_data_rewrite`, `fault_double_free`, and `fault_before_read` fail as expected. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated deltas 68/2208 removed_all, 31/992 removed_defn_collect, 31/992 removed_defn_rewrite, 1/32 removed_bytes_collect, 1/32 removed_bytes_rewrite, 2/80 removed_data_collect, and 2/80 removed_data_rewrite, and zero invalid/double free. The stdin control with `current/test/k14_select_probe.talma` records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdout and fault output equality hold. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile; the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm.

## k33 valgrind, leak-check trigger, and instrument limits

Child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts (`valgrind_child_self=0/0`, `valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`, `valgrind_child_k9=0/0`). The immutable k14 probe parent pin retains 21 errors from 5 contexts (`valgrind_k14_parent=21/5`) and the k22 reverted-fix comparison retains 30811 errors from 52 contexts (`valgrind_reverted_k22=30811/52`) after immutable tier and fixed-input hash checks. The double-free fault pin is 364/1 and the free-before-read fault pin is 1456/4. The interposer sees libc `malloc`/`free` only and cannot detect overreads; Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness. The leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument; no leak-clean claim is made and no leak-clean claim is asserted.

## k33 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-written host rows are present with no manual post-edit; no compiler pass or translation rule changed.

## k33 outcome, findings, and falsifier

`F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; no timing threshold is asserted; no CI timing assertion is added. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced.

Rationale: the `mlDefnName`, `mlBytesName`, and `mlDataTypeName` result tuples are non-escaping transient allocations owned by one loader frame each; releasing each after copying or discarding the scalar fields closes the extractor result cells without changing record or buffer lifetime.
Owner: long-lived compiler ownership, cleanup, and memory safety objective (carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and the relevant loader or process-lifetime owner contract.
Trigger: a later raw-buffer/list or loader ownership tier.
Remaining-debt note: `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair`, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes` list and `ctNameCell`, and ADT families remain open with owner and trigger recorded; candidate 2 slice 2 remains explicitly deferred and is not closed; `T-C3` remains not met.
Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) remains explicitly deferred with rationale, owner, trigger, and remaining-debt note; candidate 2 is not completed and not waived and is not closed.
Candidate 3 status: candidate 3 root-drop implementation has not started; this tier does not implement candidate 3 root-drop paths.
Falsifier: a name-extractor tuple free that does not release 2696 blocks / 86448 bytes on self-compile or 44 blocks / 1408 bytes per cycle on fixed input or the per-site deltas, another caller row changing, a fault compiler passing its release assertion, a post-free read or double free, a source buffer or slice lifetime change, a child Valgrind error above `0 errors from 0 contexts`, `clif_A != clif_B` under the immediate-parent protocol, `clif_A == clif_B` under the inherited active-pass protocol, a missing deferral field, a candidate 3 drop path, a positive T-C3 marked-met claim, or a weakened inherited assertion or fault arm.

# talma_k34 loader rewrite-parameter result-tuple release

## k34 scope and rotation

This is the mlRewriteParamsGo and mlRewriteParams raw result-tuple release. The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus bounded groups for X5c-D1c, K1d-docs-faults, and K4c-K4d, plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, records the k34 timing arithmetic and per-group wall/serial-sum/saved rows, and records deterministic tagged replay and child-failure propagation evidence in `current/GATE_COST.md`; the K30a, K31a, K32a, and K33a diagnostic text prints the asserted shared-bootstrap and retained-tier clif sizes and hashes, with no assertion expression, pin, or fault count changed. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

## k34 rewrite-parameter result-tuple ownership and escape contract

`mlRewriteParamsGo` at `loader.talma:1198-1221` returns one fresh caller-owned raw 2-tuple cell at the base case; recursive frames return the same cell and do not free it. `mlRewriteParams` at `loader.talma:1222-1237` consumes the Go tuple at `loader.talma:1230-1236`, copies both scalar fields, frees the cell once, then builds the wrapper raw 2-tuple. The four wrapper call sites copy both scalar fields and free the cell once: `mlRewriteFn` at `loader.talma:1328-1345`, `mlRewriteFnRec` at `loader.talma:1352-1374`, `mlRewriteDefnForm` at `loader.talma:1620-1650`, and `mlRewriteExternForm` at `loader.talma:1718-1740`. The definition comments and all five consumer sites record the caller-owns-return contract. No call site reads the tuple pointer after free, stores the tuple pointer, frees before both reads, or frees a pointer that is not the freshly allocated tuple cell; there is no escaping pointer and no duplicate pointer. The field values are Surface list and environment list handles that remain live under existing list ownership. Each compile creates fresh tuples; the existing `(extern "free" ((p ptr)) ptr)` is used; no new extern, helper, or definition is added. The `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32 and the remaining `raw_buf_list` stale element pointers and other loader records remain open debt. The per-site faults `fault_removed_all`, `fault_removed_go`, `fault_removed_wrapper_fn`, `fault_removed_wrapper_fnrec`, `fault_removed_wrapper_defn`, `fault_removed_wrapper_extern`, `fault_double_free`, and `fault_before_read` are measured.

## k34 fixed-point protocols

Immediate-parent protocol from `tiers/talma_k33/frozen.clif` (1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`) yields `clif_A == clif_B == clif_C == current/frozen.clif` at 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`. Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259` and `clif_B == clif_C == current/frozen.clif`.

## k34 release evidence and fault isolation

The isolated self-compile delta is 1994 blocks / 31904 bytes with per-site splits `fault_removed_all` 1994/31904, `fault_removed_go` 997/15952, `fault_removed_wrapper_fn` 0/0 on self-compile, `fault_removed_wrapper_fnrec` 1/16, `fault_removed_wrapper_defn` 973/15568, and `fault_removed_wrapper_extern` 23/368; the four wrapper deltas sum to 997/15952 and the full set sums to 1994/31904. Fixed input releases 48 blocks / 768 bytes per cycle with splits removed_go 24/384, removed_wrapper_defn 21/336, removed_wrapper_extern 3/48, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms; no single-file fixture with fn-rec exists, so the mlRewriteFnRec wrapper site is covered by self-compile only; post-cleanup residual status is not measured by this rung and remains inherited from the k21-k24 evidence, because the existing pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries` and no post-cleanup snapshot is added.

## k34 valgrind, leak-check trigger, and instrument limits

Child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report `valgrind_child_self=0/0`, `valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`, `valgrind_child_k9=0/0`, and `valgrind_child_k11=0/0`; the immutable k14 parent pin is `valgrind_k14_parent=21/5` and the reverted k22 pin is `valgrind_reverted_k22=30811/52`. The double-free pin is 973/1 and the free-before-read pin is 1946/2. The leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made.

## k34 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records the parent k14 to child k34 self-compile and scaling comparison with runner-emitted host rows and no manual post-edit; no compiler pass or translation rule changed.

## k34 outcome, findings, and falsifier

`F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `T-C3 is not met`, `OUTCOME T-C3=not met`, and no target is marked met; no timing threshold is asserted and no CI timing assertion is added. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover the increment.

Rationale: the `mlRewriteParamsGo` and `mlRewriteParams` result tuples are non-escaping transient allocations owned by one loader frame each; releasing each after copying both scalar fields closes the rewrite-parameter result cells without changing record, list, or buffer lifetime.
Owner: long-lived compiler ownership, cleanup, and memory safety objective (carried `F049`/`F070`), the `raw_buf_list` process-lifetime owner contract, and the relevant loader or process-lifetime owner contract.
Trigger: a later raw-buffer/list or loader ownership tier.
Remaining-debt note: `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair`, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes` list and `ctNameCell`, and ADT families remain open with owner and trigger recorded; candidate 2 slice 2 remains explicitly deferred and is not closed; `T-C3` remains not met.
Candidate 2 status: candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) remains explicitly deferred with rationale, owner, trigger, and remaining-debt note; candidate 2 is not completed and not waived and is not closed.
Candidate 3 status: candidate 3 root-drop implementation has not started; this tier does not implement candidate 3 root-drop paths.
Falsifier: a rewrite-parameter tuple free that does not release 1994 blocks / 31904 bytes on self-compile or 48 blocks / 768 bytes per cycle on fixed input or the per-site deltas, another caller row changing, a fault compiler passing its release assertion, a post-free read or double free, a source list or buffer lifetime change, a child Valgrind error above `0 errors from 0 contexts`, `clif_A != clif_B` under the immediate-parent protocol, `clif_A == clif_B` under the inherited active-pass protocol, a missing deferral field, a candidate 3 drop path, a positive T-C3 marked-met claim, or a weakened inherited assertion or fault arm.

# talma_k35 loader helper result-tuple release

## k35 scope and rotation

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

## k35 helper result-tuple ownership and escape contract

The `loader_records` family release is the mlBuildExportMap and mlExtractUsePath and mlExternNameOf and mlFinishRoot raw result-tuple release. Each helper returns or allocates a fresh headerless raw tuple of scalar fields; each consumer copies the scalar fields and frees the cell once. no escaping pointer is stored in a module, export entry, extern list, external table, Surface, Program, or emitted tuple, and no duplicate pointer is freed. The two stored tuples (`mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216) remain open debt and are not freed in this rung. The loader contract uses `caller-owns-return` comments at the four definitions and six consumer sites, with no use after free and no pointer storage.
Rationale: release non-escaping helper result tuples at their consumers without changing compiler passes, translation, elaboration, type checking, or emit rules.
Owner: long-lived compiler ownership, cleanup, and memory safety objective.
Trigger: a later loader ownership tier for the remaining escaping stored tuples or other loader records.
Remaining-debt note: stored mlCollectExternName pairs, stored mlMergeExternForm triples, mlLoadProgram 1/32, mlAlloc records, mlPair tuples, other loader_records, the rest of raw_buf_list, raw_tuple_scratch, other_raw, and all ADT families remain open.
Candidate 2 status: non-escaping transient builders and escape analysis stay explicitly deferred and not waived.
Candidate 3 status: candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced.

## k35 fixed-point protocols

Immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif` at 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`.

## k35 release evidence and fault isolation

The isolated good-versus-fault delta is 605 blocks / 9704 bytes with per-site fault_removed_build_export 454/7264, fault_removed_extract_use 81/1296, fault_removed_extern_collect 23/368, fault_removed_extern_rewrite 23/368, fault_removed_extern_merge 23/368, fault_removed_finish_root 1/40, and fault_removed_all 605/9704; fault_double_free and fault_before_read fail as expected. Fixed-input releases 10 blocks / 184 bytes per cycle; k9 and k11 arms each show delta 43/712; stdin control delta is 0/0. The single-input limitation is that k14 is the only fixed multi-compile input and k9 and k11 are single-compile file arms.

## k35 valgrind, leak-check trigger, and instrument limits

Valgrind uses `--leak-check=no` only: valgrind_child_self=0/0, valgrind_child_fixed_input=0/0, valgrind_child_stdin=0/0, valgrind_child_k9=0/0, valgrind_child_k11=0/0, valgrind_k14_parent=21/5, valgrind_reverted_k22=30811/52, fault_double_free=23/1, fault_before_read=46/2. The leak-check trigger is later_charter_or_named_tool_requirement_for_leak_check_enabled_instrument; no leak-clean claim is made, leak_check=no and leak_cleanliness=not_asserted. Snapshot limitation: post-cleanup residual status is not measured by this rung because the existing snapshot occurs before mlFreeOutputBuffer, mlFreeSourceBuffers, and freeVtEntries.

## k35 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records the parent k14 to child k35 self-compile benchmark under the runner protocol; no compiler pass or translation rule changed and no performance claim is made.

## k35 outcome, findings, and falsifier

Falsifier: any call site reads a tuple pointer after free, stores the tuple pointer, frees before all required scalar reads, or frees a non-fresh pointer; a removed-free fault does not fail; the isolated good-versus-fault self-compile delta differs from 605/9704; a per-site split differs; a fault changes a caller row outside the four helper symbols; a fault emits CLIF different from the good child; fixed-input per-cycle delta differs from 10/184; output identities differ; invalid free or double free is reported; Valgrind invalid accesses are nonzero; fixed point fails; another compiler source changes; or any inherited assertion, pin, fault count, or policy is weakened. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, and `OUTCOME T-C3=not met`; no target is marked met.


# talma_k37 stored loader record tuple cell release

## k37 scope and rotation

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 90 retained tiers), keeps 83 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`) adds `mlFreeStoredCellsGo`, `mlFreeStoredCells`, `mlFreeModuleStoredCellsGo`, and `mlReleaseStoredRecords` and calls `mlReleaseStoredRecords ctx` in `mlLoadProgram` after `mlRewriteAllModules`, `mlValidateRootMain`, `mlDiagSet 0 0`, and the `tp`/`tl`/`srcs` field captures, returning the captured tuple unchanged. The parent `tiers/talma_k36/lib/cmp/loader.talma` sha256 is `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k36/`. The tier adds `current/test/loader_stored_records_release.py` (emitting `K37 RELEASE OK`), the capability-named runner carried by `B-STORED-RECORDS`, and gate certification `K37a`, with no per-tier release policy copy. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`; the immediate-parent fixed point from `tiers/talma_k36/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. No compiler pass or translation rule changed; no timing threshold and no CI timing assertion are added.

## k37 stored record ownership and escape contract

The three stored loader record families and their owner functions are:

| stored family | site | owner function | parent k36 row | child k37 row | isolated same-input release |
|---|---|---|---|---|---|
| export-name 4-tuple cells | `mod + 48` list | `D$$cmp_2floader$$mlCollectExportNamesGo` | 454 blocks / 14,528 bytes | 0 blocks / 0 bytes | 454 blocks / 14,528 bytes (454/14528) |
| extern-name 2-tuple cells | `mod + 80` list | `D$$cmp_2floader$$mlCollectExternName` | 23 blocks / 368 bytes | 0 blocks / 0 bytes | 23 blocks / 368 bytes (23/368) |
| external-table 3-tuple cells | `ctx + 56` list | `D$$cmp_2floader$$mlMergeExternForm` | 9 blocks / 216 bytes | 0 blocks / 0 bytes | 9 blocks / 216 bytes (9/216) |
| total | | | 486 blocks / 15,112 bytes | 0 / 0 | 486 blocks / 15,112 bytes (486/15112) |

`mlFreeStoredCellsGo` walks a stored list by index, reads the element pointer with `listGet`, and calls `(free e)` once per element without loading any tuple field; `mlFreeStoredCells` calls the walk from 0 to `listLen`. `mlFreeModuleStoredCellsGo` walks the module list and calls `mlFreeStoredCells` on the list at `mod + 48` and the list at `mod + 80`. `mlReleaseStoredRecords` walks the module list from `ctx + 8` and then frees the element cells of the list at `ctx + 56`. The cell pointer is the only pointer passed to `free`.

The source-level lifetime and escape argument is derived from the loader source: each collector allocates one fresh tuple cell per stored entry and stores that cell pointer as a list element; no collector stores the cell pointer in a module record, context record, form pointer, source slice, Program, Surface, or emitted tuple. The last reads of those cells are `mlBuildExportMap` during `mlBuildMappings` (export-name cells), name resolution in `mlRewriteAllModules` (export-name and extern-name cells), and `mlCollectExternsAll` (extern-name and external-table cells). `mlReleaseStoredRecords ctx` runs in `mlLoadProgram` after `mlRewriteAllModules`, `mlValidateRootMain`, `mlDiagSet 0 0`, and the `tp`, `tl`, and `srcs` captures, and returns the captured tuple unchanged.

The k23 hazard inventory argument is: cleanup frees only fresh distinct per-entry tuple cells, never reads tuple fields, never frees list backing blocks, list state cells, module or context records, form pointers, or source slices; stale element pointers remain in open `raw_buf_list` debt and must never be read after cleanup. Each cell is freed once, so no aliasing or double-free path exists in the good compiler; the `double_free` fault compiler proves the instrument rejects a second free of a stored cell (`fault_double_free` Valgrind pin 1/1), and the `before_read` fault compiler moves the cleanup before the extern-name last read and proves the read-after-free ordering is rejected (`fault_before_read` Valgrind pin 2270/5). Wrong-list or wrong-record frees are excluded by construction because the four helpers free only list element pointers from offsets `ctx + 8`, `mod + 48`, `mod + 80`, and `ctx + 56`; module records, context records, list backings, list state cells, form pointers, and source slices are never passed to `free`. The k23 live-heap classification and its static walker counts remain in `current/LIVE_HEAP_CLASSIFICATION.md` and remain audited.

## k37 fixed-point protocols

Immediate-parent fixed point from `tiers/talma_k36/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`): `P` emits current source to `clif_A`; `A` emits to `clif_B`; `B` emits to `clif_C`. Measured `clif_A == clif_B == clif_C == current/frozen.clif` at 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`. Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps its recorded behavior and pins. `K37a` has fire-on-fault arms for changed seed, changed source, extra or missing current files, changed mode, changed copy bytes, and immediate-parent mismatch.

## k37 release evidence and fault isolation

Parent k36 self-compile heap totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with stored rows `mlCollectExportNamesGo` 454/14528, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k37 totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984` with all three stored rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 totals are `malloc=2503394 free=18998 live=2484396 requested_bytes=90085344 freed_requested_bytes=7965752 live_requested_bytes=82119592` with stored rows 0/0; cross-pair x2 totals are `malloc=2508929 free=18545 live=2490384 requested_bytes=90264696 freed_requested_bytes=7951600 live_requested_bytes=82313096` with stored rows 454/14528, 23/368, and 9/216. Parent/child totals are context only; release proof is the same-source good-versus-fault isolation.

The isolated same-input good-versus-fault deltas on the same current source and input are 486 blocks / 15,112 bytes (486/15112) for `removed_all`, 454 blocks / 14,528 bytes (454/14528) for `removed_export_names`, 23 blocks / 368 bytes (23/368) for `removed_extern_names`, and 9 blocks / 216 bytes (9/216) for `removed_extern_table`; the per-site deltas sum to 486/15112, no caller row outside `mlCollectExportNamesGo`, `mlCollectExternName`, and `mlMergeExternForm` changes, and each fault emits current CLIF equal to the good child. Fault totals are `removed_all` free=18545 live=2490384, `removed_export_names` free=18577 live=2490352, `removed_extern_names` free=19008 live=2489921, and `removed_extern_table` free=19022 live=2489907 with malloc=2508929 unchanged. Fault compilers `removed_all`, `removed_export_names`, `removed_extern_names`, `removed_extern_table`, `double_free`, and `before_read` fail their release assertion as expected.

Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 120 bytes per cycle (6/120) with site deltas `removed_all` 6/120, `removed_export_names` 0/0, `removed_extern_names` 3/48, and `removed_extern_table` 3/72; it exercises extern-name and external-table cells and does not exercise export-name cells. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), 16,491 bytes, zero invalid free and zero double free, `series_identical=yes`, and `OUTCOME T-C3=not met`. The data-bearing k9 file arm `current/test/k9_compiler_probe.talma` is 32/840 (17/544, 8/128, 7/168) with output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes); the inline k11 file arm `current/test/k11_inline_probe.talma` is 31/816 (17/544, 8/128, 6/144) with output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes); both are single-compile file arms with good-versus-fault output equality and zero invalid/double free. The stdin control with `current/test/k14_select_probe.talma` on stdin is 0/0 with output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) and good-versus-fault output equality; it is a control only. No multi-module fixed multi-compile claim is made beyond self-compile and the k9 and k11 single-compile arms.

## k37 valgrind, leak-check trigger, and instrument limits

Valgrind runs with `--leak-check=no` only. Child self-compile, child fixed-input, child stdin, child k9, and child k11 report 0 errors from 0 contexts (`valgrind_child_self=0/0`, `valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`, `valgrind_child_k9=0/0`, `valgrind_child_k11=0/0`); the k14 parent pin is 21/5 and the k22 reverted-fix pin is 30811/52. `fault_double_free` is rejected with Valgrind 1/1 and `fault_before_read` with 2270/5. The interposer sees libc `malloc`/`free` only and cannot detect overreads; Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness. The leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument; `leak_check=no` and `leak_cleanliness=not_asserted` are recorded and no leak cleanliness is claimed. The heap-attribution limits are that caller symbols are allocation-helper symbols, not ultimate call sites or passes, and family tables do not prove escape or ownership; the source-level lifetime/escape argument and fault-arm evidence are required alongside the heap rows.

The pre-cleanup snapshot limitation is that the existing multi-compile snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`; the release runs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, so the pre-cleanup snapshot observes it. No separate post-cleanup residual snapshot is added; post-cleanup residual status is not measured and no one-time warm-up cleanup is inferred.

## k37 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k37 self-compile median 0.188478 s to 0.170555 s (`-9.51%`), peak RSS 120788 KiB to 115636 KiB, malloc 2519788 to 2508929, `self-compile free` 55 to 19031 (`+34501.82%`) under the single `self-compile free` exemption, live 2519733 to 2489898, and requested bytes 90309592 to 90264696, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit. No translation pass rule changed, but the loader source and seed changed.

## k37 outcome, findings, and falsifier

`OUTCOME T-C3=not met`; no target is marked met; `T-C3 is not met`; `T-C4` stays dropped. `F049` and `F070` remain `carried` open debt with historical k1 and k18 through k37 evidence preserved and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; no finding row is dropped. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in this record and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. The remaining open debt includes `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other loader records, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and ADT families, with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier.

Falsifier: any helper reads a tuple field, frees a list backing block, list state cell, module or context record, form pointer, or source slice, or frees a non-fresh or duplicate cell; a removed-release fault does not fail; the isolated good-versus-fault self-compile delta differs from 486/15112 or a per-site delta differs from 454/14528, 23/368, or 9/216; another caller row changes; a fault emits CLIF different from the good child; fixed-input per-cycle delta differs from 6/120 or its site deltas from 0/0, 3/48, 3/72; k9 differs from 32/840 or k11 from 31/816 or stdin from 0/0; an output identity differs; invalid free or double free is reported; child Valgrind invalid accesses are nonzero; fixed point fails; another compiler source changes; or an inherited assertion, pin, fault count, threshold, or policy is weakened.

# talma_k38 loader allocation record release

## k38 scope and rotation

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; the repository holds 91 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) adds `mlFreeEntryCellsGo`, `mlFreeEntryCells`, `mlFreeModuleAllocRecordsGo`, `mlFreeContextRecord`, and `mlReleaseAllocRecords`, freeing the mapping entry records, module records, and context record at the end of `mlLoadProgram`; the parent `tiers/talma_k37/lib/cmp/loader.talma` sha256 is `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k37/`. The tier adds `current/test/loader_alloc_records_release.py` (emitting `K38 RELEASE OK`), the capability-named runner carried by `B-LOADER-ALLOC-RECORDS`, and gate certification `K38a`, with no per-tier release policy copy; the existing `B-STORED-RECORDS` runner `current/test/loader_stored_records_release.py` stays active with all stored-cell fault arms and updated current-tree pins. `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`; the immediate-parent fixed point from `tiers/talma_k37/frozen.clif` (1364180 bytes, sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. No compiler pass or translation rule changed; the pending k31 workload measurement and docs item is scheduled as a separate bounded measurement/docs tier before any later workload or peer-codegen claim, and no workload docs change is mixed into `talma_k38`; no timing threshold and no CI timing assertion are added.

## k38 loader allocation record ownership and escape contract

The three released allocation record classes and their owner functions are:

| allocation class | source site | word count and size | parent k37 self-compile row | expected child k38 self-compile row | isolated same-input release |
|---|---|---|---|---|---|
| context record | `mlCtxNew`, `mlAlloc 13` | 13 words / 104 bytes | 1 block / 104 bytes | 0 blocks / 0 bytes | 1 block / 104 bytes (1/104) |
| module record | `mlModNew`, `mlAlloc 15` | 15 words / 120 bytes | 19 blocks / 2,280 bytes | 0 blocks / 0 bytes | 19 blocks / 2,280 bytes (19/2280) |
| mapping entry record | `mlEntryNew` and `mlEntryCopy`, `mlAlloc 10` | 10 words / 80 bytes | 12,772 blocks / 1,021,760 bytes | 0 blocks / 0 bytes | 12,777 blocks / 1,022,160 bytes (12777/1022160) on current source |
| total | | | 12,792 blocks / 1,024,144 bytes (12792/1024144) | 0 / 0 | 12,797 blocks / 1,024,544 bytes (12797/1024544) on current source |

The three `mlAlloc` call sites are `mlCtxNew`, `mlModNew`, and `mlEntryNew`/`mlEntryCopy`; no other site calls `mlAlloc`. `mlFreeEntryCellsGo` walks one entry list by index, reads the element pointer with `listGet`, and calls `(free e)` once per element without reading any entry field; `mlFreeEntryCells` calls the walk. `mlFreeModuleAllocRecordsGo` walks the module order list from `ctx + 16`, calls `mlFreeEntryCells` on the list at `mod + 56` (namespace/local entries) and the list at `mod + 64` (export map copies), and then frees the module record itself once. `mlFreeContextRecord` frees the context record once. `mlReleaseAllocRecords` walks the order list from `ctx + 16` and then frees the context record. In the file branch `mlLoadProgram` runs `mlReleaseStoredRecords ctx` first and then `mlReleaseAllocRecords ctx` after `mlRewriteAllModules`, `mlValidateRootMain`, `mlDiagSet 0 0`, and the `tp`, `tl`, and `srcs` captures, returning the captured tuple unchanged. In the stdin branch it captures `srcs` from `ctx + 96`, runs `mlFreeContextRecord ctx`, and returns `(tuple forms 0 0 srcs)`.

The k23 hazard inventory argument is: module records are created once in `mlLoadModule` and the same module pointer is shared across `ctx + 8` (`loaded`), `ctx + 16` (`order`), and other modules' `mod + 40` (`imports`) lists; modules are freed once by walking only the `ctx + 16` order list, never `ctx + 8` or `mod + 40`. Mapping entry records are fresh cells from `mlEntryNew` or `mlEntryCopy`; each entry cell is stored in exactly one module list (`mod + 56` or `mod + 64`) and no entry cell is shared between lists or modules, so each entry cell is freed once by walking both lists of each module. The context record is one `mlAlloc 13` cell from `mlCtxNew`, allocated in both the stdin branch and the file branch and freed once in each branch after all loader reads and field captures. No module, entry, or context pointer escapes into `forms2`, `tp`, `tl`, `srcs`, a Surface form, a `Program`, an emitted CLIF tuple, or a returned value; the existing stored-cell cleanup runs first because it reads `mod + 48`, `mod + 80`, and `ctx + 56`; no module, entry, or context field is read after its cell is freed. Cleanup frees only the `mlAlloc` record cells and does not free list backing blocks, list state cells, Surface forms, source slices, `srcs` buffers, stored record cells handled by k37, `mlPair` tuples, or the `mlLoadProgram` return tuple; stale element pointers remain in open `raw_buf_list` debt with stale element pointers under the `raw_buf_list` process-lifetime owner contract and must not be read after cleanup. The `double_free` fault compiler frees the context cell twice and the `before_read` fault compiler reads a freed module record through the stale order list; both are rejected as expected.

## k38 fixed-point protocols

Immediate-parent fixed point from `tiers/talma_k37/frozen.clif` (1364180 bytes, sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`): `P` emits current source to `clif_A`; `A` emits to `clif_B`; `B` emits to `clif_C`. Measured `clif_A == clif_B == clif_C == current/frozen.clif` at 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`. Inherited active-pass from `tiers/talma_k14/frozen.clif` keeps its recorded behavior and pins. `K38a` has fire-on-fault arms for changed seed, changed source, extra or missing current files, changed mode, changed copy bytes, and immediate-parent mismatch.

## k38 release evidence and fault isolation

Parent k37 stored loader record rows are 0/0 and the parent k37 `mlAlloc` row is 12,792 blocks / 1,024,144 bytes (12792/1024144); child k38 `mlAlloc` row is 0 blocks / 0 bytes (0/0) and stored rows remain 0/0, with `mlLoadProgram` 1/32 and `mlPair` 8267/132272. Parent self-compile totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`; child totals are `malloc=2515635 free=31868 live=2483767 requested_bytes=90486688 freed_requested_bytes=8992288 live_requested_bytes=81494400`. Cross-pair x1 totals are `malloc=2508929 free=31823 live=2477106 requested_bytes=90264696 freed_requested_bytes=8990856 live_requested_bytes=81273840` (parent-source release 12792/1024144); cross-pair x2 totals are `malloc=2515635 free=19071 live=2496564 requested_bytes=90486688 freed_requested_bytes=7967744 live_requested_bytes=82518944` (current-source release 12797/1024544). Parent/child totals across source versions are context only; release proof is same-input good-versus-fault isolation on the same current source. The measured breakdown is 1 context / 104 bytes, 19 modules / 2,280 bytes, and 12,777 current-source entries / 1,022,160 bytes; the difference from the 12,792/1,024,144 parent-source count is 5 added loader definition mapping entries (5 blocks / 400 bytes; `source_entry_growth=5/400`), verified by x2 `mlAlloc` 12797/1024544 and the fault deltas.

The isolated same-input good-versus-fault deltas are `removed_all` 12797/1024544, `removed_modules` 19/2280, `removed_entries` 12777/1022160, and `removed_context` 1/104; the per-class deltas sum to 12797/1024544, no caller row outside `mlAlloc` changes, the existing k37 stored-cell rows stay 0/0, and each fault emits current CLIF equal to the good child. Fault totals are `removed_all` free=19071 live=2496564, `removed_modules` free=31849 live=2483786, `removed_entries` free=19091 live=2496544, and `removed_context` free=31867 live=2483768 with malloc=2515635 unchanged. Fault compilers `removed_all`, `removed_modules`, `removed_entries`, `removed_context`, `double_free`, and `before_read` fail as expected; both `double_free` and `before_read` have Valgrind pins 1/1. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 1984 bytes per cycle (24/1984) with site deltas `removed_all` 24/1984, `removed_modules` 1/120, `removed_entries` 22/1760, and `removed_context` 1/104; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. The data-bearing k9 arm `current/test/k9_compiler_probe.talma` exercises a multi-module import graph (`use "cmp/base"`): good `mlAlloc` row 0/0, isolated deltas `removed_all` 80/6504, `removed_modules` 2/240, `removed_entries` 77/6160, `removed_context` 1/104, output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), zero invalid/double free. The inline k11 arm `current/test/k11_inline_probe.talma` exercises the root file path: good `mlAlloc` row 0/0, isolated deltas `removed_all` 87/7064, `removed_modules` 2/240, `removed_entries` 84/6720, `removed_context` 1/104, output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), zero invalid/double free. The stdin control with `current/test/k14_select_probe.talma` on stdin creates only a context record: good `mlAlloc` row 0/0, `removed_all` and `removed_context` deltas 1/104, `removed_modules` and `removed_entries` deltas 0/0, output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes); stdin is a control only, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made beyond self-compile and the single-compile k9/k11 arms.

## k38 valgrind, leak-check trigger, and instrument limits

Valgrind runs with `--leak-check=no` only. Child self-compile, child fixed-input, child stdin, child k9, and child k11 report 0 errors from 0 contexts (`valgrind_child_self=0/0`, `valgrind_child_fixed_input=0/0`, `valgrind_child_stdin=0/0`, `valgrind_child_k9=0/0`, `valgrind_child_k11=0/0`); the k14 parent pin is 21/5 and the k22 reverted-fix pin is 30811/52. `fault_double_free` is 1/1 and `fault_before_read` is 1/1. The interposer sees libc `malloc`/`free` only and cannot detect overreads; Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness. The leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument; `leak_check=no` and `leak_cleanliness=not_asserted` are recorded and no leak cleanliness is claimed. Heap-attribution caller symbols are allocation-helper symbols, not ultimate call sites or passes; all three record classes share `mlAlloc` as the caller symbol, so record-class splits rely on the allocation sizes, source-level count argument, and fault-specific deltas, and family tables do not prove escape or ownership. The source-level lifetime/escape argument and fault-arm evidence are recorded alongside the heap rows. The pre-cleanup snapshot limitation is that the existing multi-compile snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`; the loader cleanup runs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, so the pre-cleanup snapshot observes it. No separate post-cleanup residual snapshot is added; post-cleanup residual status is not measured and no one-time warm-up cleanup is inferred.

## k38 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k38 self-compile median 0.188823 s to 0.172013 s (`-8.90%`), peak RSS 120980 KiB to 114668 KiB, malloc 2526516 to 2515635, `self-compile free` 55 to 31868 (`+57841.82%`) under the single `self-compile free` exemption, live 2526461 to 2483767, and requested bytes 90531640 to 90486688, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit. No translation pass rule changed, while the loader source and seed changed.

## k38 outcome, findings, and falsifier

`OUTCOME T-C3=not met`; no target is marked met; `T-C3 is not met`; `T-C4` stays dropped. `F049` and `F070` remain `carried` open debt with historical k1 and k18 through k38 evidence preserved and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; no finding row is dropped. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in this record and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. Remaining open debt includes `mlPair` 8,249/131,984 parent row and 8,267/132,272 current row, `mlLoadProgram` 1/32, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and ADT families, with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier.

Falsifier: a module record freed twice through shared `ctx + 8`, `ctx + 16`, or `mod + 40` aliases; an entry cell shared between lists or modules or freed twice; a context record freed twice or a freed field read; a pointer escaping into returned `forms2`, `tp`, `tl`, `srcs`, Surface, `Program`, or emitted CLIF; a freed field read; a list backing or state cell freed; a removed-release fault not failing; the isolated good-versus-fault self-compile delta differing from 12797/1024544 or the per-class deltas from 19/2280, 12777/1022160, or 1/104; the parent-source release differing from 12792/1024144; another caller row changing; a fault emitting CLIF different from the good child; fixed-input per-cycle delta differing from 24/1984 or its class deltas from 1/120, 22/1760, 1/104; k9 differing from 80/6504 or k11 from 87/7064 or stdin from 1/104; an output identity differing; invalid free or double free reported; child Valgrind invalid accesses nonzero; fixed point fails; another compiler source changes; or an inherited assertion, pin, fault count, threshold, or policy is weakened.

# talma_k40 mlLoadProgram return tuple release

## k40 scope and rotation

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) adds the raw `free` extern and binds the fresh raw 4-tuple returned by `mlLoadProgram`, copies fields 0 through 3 with `getField`, and frees the cell once with raw `free` after the four reads and before the compile body, with the caller-owns-return contract documented in a comment; `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k39/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) applies the same bind, field-copy, free sequence in `compileOnce` with the same contract comment. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) as the capability-named runner carried by `B-LOADER-RETURN-TUPLE` and current-tier certification `K40a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`; the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13`, `clif_B == clif_C == current/frozen.clif`. Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 (source-level loader env pair growth from the compiler main binding split), while `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected; fixed-input multi-compile per-cycle 1/32, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` 1/32, and the stdin control 1/32 preserve output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed. The k23 hazard inventory argument for the release is that each `mlLoadProgram` call returns one fresh raw 4-tuple cell, the tuple cell pointer is never stored in the payload, callers copy scalar fields and lists, no tuple field is read after the free, the cell is freed once per call with raw `free`, and the cell is not a header or RC cell. Remaining open debt is `mlPair` 8,269/132,304 with transient env-list aliases, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k40 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## k40 ownership and escape contract

Each `mlLoadProgram` call returns one fresh raw 4-tuple cell in both the file branch `(tuple forms2 tp tl srcs)` and the stdin branch `(tuple forms 0 0 srcs)`. The tuple cell pointer is never stored in `forms2`, `tp`, `tl`, `srcs`, a Surface form, `Program`, an entry or module record, an emitted CLIF tuple, or any other structure. Both callers, `current/src/compiler.talma` `main` and `current/test/multi_compile_driver.talma` `compileOnce`, copy only scalar fields and lists, read no tuple field after the free, free the cell once per call with raw `free` after the four reads and before the compile body, and never free a non-fresh or shared pointer. On an error path `mlDie` exits the process before a successful compile is measured. The tuple is not a header or RC cell and is freed with raw `free`, not `talmaDecRc` or `talmaDropT`. The k23 hazard inventory argument is that the return cell is fresh and unshared, callers copy scalar fields and lists, no pointer is stored or escapes, one free runs per call, and raw `free` applies to the headerless tuple. Remaining debt stays open under the recorded owner contracts: `mlPair` 8,269/132,304 with transient env-list aliases shared across `mlPushCopy` lists, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families.

## k40 fixed-point protocols

The immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif` at 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`. The inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13` and `clif_B == clif_C == current/frozen.clif`. The 18 unchanged `current/lib/cmp/*.talma` modules, including `current/lib/cmp/loader.talma` sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`, remain byte-identical to `tiers/talma_k39/`; the single changed compiler source is `current/src/compiler.talma` sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`, and `current/test/multi_compile_driver.talma` sha256 is `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`.

## k40 release evidence and fault isolation

Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 from source-level loader env pair growth; `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 1/32 per cycle, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` is 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` is 1/32, and the stdin control is 1/32; output hashes are `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), and `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made. The pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`; the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it; no post-cleanup snapshot is added and post-cleanup residual status is not measured. Heap caller symbols are allocation-helper symbols, not ultimate call sites or passes; the release row is the loader allocation symbol, family tables do not prove escape or ownership, and the source-level lifetime and escape argument plus fault deltas supply that evidence.

## k40 valgrind, leak-check trigger, and instrument limits

Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; when Valgrind is absent the rows render as named skip reason=valgrind_not_installed. No leak cleanliness is claimed; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument. The interposer sees libc malloc and free only and cannot detect overreads; Valgrind deduplicates contexts.

## k40 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed while the compiler source and seed changed. Runner-emitted host rows are present with no manual post-edit.

## k40 outcome, findings, and falsifier

`OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence; `F079` remains `resolved` with `closure:3`; `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced; no timing threshold and no CI timing assertion are added; no workload rerun in k40 occurs and the k31 workload record preserved values and conditions stay unchanged. The falsifier is a non-fresh or shared tuple cell, a pointer stored or escaped from the tuple, a read after free, a caller fault delta other than 1/32, a fault compiler accepted, or a changed output hash.

# talma_k41 per-module localAll pair and list release

## k41 scope and rotation

The `talma_k41` tier is the per-module localAll pair and list release tier. It rotates `talma_k40` into retained `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows; the repository holds 94 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`) releases the per-module `mod + 72` `localAll` pair cells, final list backing block, and list state cell with `mlFreeLocalPairsGo` and `mlFreeLocalPairsList` called from `mlFreeModuleAllocRecordsGo` after `mlValidateRootMain` and after `mlReleaseStoredRecords`; the parent `tiers/talma_k40/lib/cmp/loader.talma` sha256 is `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k40/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_local_pairs_release.py` (emitting `K41 RELEASE OK`) as the capability-named runner carried by `B-LOADER-LOCAL-PAIRS` and current-tier certification `K41a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`; the immediate-parent fixed point from `tiers/talma_k40/frozen.clif` (1367066 bytes, sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1367005 bytes sha256 `51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

## k41 ownership and escape contract

The ownership and escape contract (`local_all_ownership`) is that each module created by `mlModNew` owns one fresh `localAll` list at `mod + 72` from `(listNew 4)`, each `mlPushLocalThen` pair cell is stored only in that distinct per-module list, `op` and `ol` are unowned source slices and are never freed, no list copy or `mlPushCopy` aliases these pairs, no pair or list escapes into Surface, `Program`, an emitted CLIF tuple, or a returned structure, the last read of `mod + 72` is `mlOtherLocalHasGo` during module rewriting, cleanup runs after `mlValidateRootMain` and after `mlReleaseStoredRecords`, and cleanup reads no module, pair, list state, or list backing field after its free. The k23 hazard inventory argument is that each `localAll` list state cell and backing block is fresh per module from `(listNew 4)`, each pair cell is fresh from `mlPair` and pushed once into only that `mod + 72` list, `listGrow` already frees earlier backing blocks so cleanup frees only the final `listData` backing block and the 24-byte list state cell, the pair fields remain unowned source slices, and no pointer is copied or returned. Remaining open debt includes the other `mlPair` sites: `mlParseCliArgs` include-dir pairs, `mlFinishRoot` root pairs, `mlEnvAdd` environment pairs, and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern; and the rest of `raw_buf_list` (other list backings/state cells, `bufNew`/`bufGrow` final buffers), plus `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families.

## k41 fixed-point protocols

The immediate-parent fixed point from `tiers/talma_k40/frozen.clif` (1367066 bytes, sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`) holds `clif_A == clif_B == clif_C == current/frozen.clif` at 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`. The inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1367005 bytes sha256 `51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69` and `clif_B == clif_C == current/frozen.clif`. `K41a` certifies rotation copy identity for `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows), exact current file list (86 files), one changed compiler source `current/lib/cmp/loader.talma` with 18 unchanged compiler source files, the new seed identity, immediate-parent fixed point, and 7 fire-on-fault arms.

## k41 release evidence and fault isolation

Parent k40 self-compile rows are `mlPair` 8,269/132,304, `listNew` 195,598/5,803,184, and `listGrow` 7,372/2,062,784; child k41 rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 1,683 blocks / 46,200 bytes (1683/46200): `removed_pair_frees` 1,645/26,320 on `mlPair`, `removed_list_frees` 38/19,880 with `listNew` 20/488 and `listGrow` 18/19392, and `removed_both` 1,683/46,200; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_list_frees`, `removed_both`, `double_free`, and `before_read` are rejected as expected; the pair fields are unowned source slices that are never freed. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 632 bytes per cycle (24/632), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 47/1120, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 54/1360, and the stdin control is 0/0 with no modules; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`.

## k41 valgrind, leak-check trigger, and instrument limits

Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 19/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. Heap caller symbols are allocation-helper symbols, not ultimate call sites or passes, and family tables do not prove escape or ownership.

## k41 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k41 self-compile median 0.224035 s to 0.211851 s (`-5.44%`), peak RSS 120700 KiB to 114124 KiB, malloc 2531914 to 2521020, `self-compile free` 55 to 33577 (`+60949.09%`) under the single `self-compile free` exemption, live 2531859 to 2487443, and requested bytes 90725448 to 90680472, with no non-free metric above 10%; no compiler pass or translation rule changed.

## k41 outcome, findings, and falsifier

`OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried` with historical k1 and k18 through k40 evidence; `F079` remains `resolved` with `closure:3`; `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced; no timing threshold and no CI timing assertion are added; no workload rerun in k41 occurs and the k31 workload record preserved values and conditions stay unchanged. Falsifier: any pair or list field read after free, any source slice freed, any shared or duplicate free, a fault compiler accepted, a good-versus-fault delta other than 1,645/26,320, 38/19,880, or 1,683/46,200, another caller row changed, a fault CLIF differing from the good child, an output hash changed, a fixed-point failure, or an inherited assertion, pin, fault count, threshold, or policy weakened.

# talma_k42 loader root and include-dir pair and list release

## k42 scope and rotation

The `talma_k42` tier is the loader root and include-dir pair and list release tier. It rotates `talma_k41` into retained `tiers/talma_k41/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 95 retained tiers), keeps 87 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`) releases the roots-list pair cells and the `idirs` and roots list state cells and final backing blocks; the parent `tiers/talma_k41/lib/cmp/loader.talma` sha256 is `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k41/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_root_pairs_release.py` (emitting `K42 RELEASE OK`) as the capability-named runner carried by `B-LOADER-ROOT-PAIRS` and current-tier certification `K42a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1369806 bytes sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`; the immediate-parent fixed point from `tiers/talma_k41/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368408 bytes sha256 `d22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

## k42 ownership and escape contract

The ownership and escape contract (`root_pairs_ownership`) is that `mlParseCliArgs` creates one fresh `mlPair` cell per `-I` include-dir entry and `mlFinishRoot` creates one fresh root `mlPair` cell; `mlAppendPairs` copies pair pointers by reference from the `idirs` list into the roots list, and after `mlAppendPairs` returns `mlFinishRoot` frees the `idirs` list state cell and final backing block once with `mlFreeListStateAndBacking`; pair cells are never freed through `idirs`; `ctx + 0` owns the roots list, which `mlFreeContextRecord` cleans after `mlReleaseStoredRecords` by freeing each roots pair cell once with `mlFreeRootPairsGo`, then reading `listData` and freeing the roots final backing block and state cell, then freeing the context record; the last roots reads are `mlRootsToDetail` and `mlSearchRoots` before `mlValidateRootMain`; pair fields are unowned source/argv slices and are never freed; the argc==1 stdin path has an empty roots list from `(listNew 4)` with zero pair cells and releases its backing and state cell; cleanup does not read a pair, roots list, or context field after its free. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes` list and `ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k42 occurs; the k31 workload record preserved values and conditions stay unchanged.

## k42 fixed-point protocols

The `talma_k42` tier is the loader root and include-dir pair and list release tier. It rotates `talma_k41` into retained `tiers/talma_k41/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 95 retained tiers), keeps 87 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`) releases the roots-list pair cells and the `idirs` and roots list state cells and final backing blocks; the parent `tiers/talma_k41/lib/cmp/loader.talma` sha256 is `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k41/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_root_pairs_release.py` (emitting `K42 RELEASE OK`) as the capability-named runner carried by `B-LOADER-ROOT-PAIRS` and current-tier certification `K42a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1369806 bytes sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`; the immediate-parent fixed point from `tiers/talma_k41/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368408 bytes sha256 `d22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

## k42 release evidence and fault isolation

Parent k41 self-compile rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520; child k42 rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 6 blocks / 208 bytes (6/208): `removed_pair_frees` 2/32 on `mlPair`, `removed_idirs_list_free` 2/88 on `listNew`, `removed_roots_list_free` 2/88 on `listNew`, and `removed_all` 6/208; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_idirs_list_free`, `removed_roots_list_free`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 2/1 and the before-read Valgrind pin is 1/1. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 208 bytes per cycle (6/208), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 6/208, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 6/208, the single-file k14 arm releases 6/208, and the stdin control releases 2 blocks / 56 bytes (2/56) with zero `mlPair` delta; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

## k42 valgrind, leak-check trigger, and instrument limits

Parent k41 self-compile rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520; child k42 rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 6 blocks / 208 bytes (6/208): `removed_pair_frees` 2/32 on `mlPair`, `removed_idirs_list_free` 2/88 on `listNew`, `removed_roots_list_free` 2/88 on `listNew`, and `removed_all` 6/208; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_idirs_list_free`, `removed_roots_list_free`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 2/1 and the before-read Valgrind pin is 1/1. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 208 bytes per cycle (6/208), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 6/208, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 6/208, the single-file k14 arm releases 6/208, and the stdin control releases 2 blocks / 56 bytes (2/56) with zero `mlPair` delta; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

## k42 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k42 self-compile median 0.192757 s to 0.175919 s (`-8.74%`), peak RSS 120968 KiB to 114564 KiB, malloc 2538298 to 2527392, `self-compile free` 55 to 33603 (`+60996.36%`) under the single `self-compile free` exemption, live 2538243 to 2493789, and requested bytes 90954320 to 90909336, with no non-free metric above 10%; no compiler pass or translation rule changed.

## k42 outcome, findings, and falsifier

The ownership and escape contract (`root_pairs_ownership`) is that `mlParseCliArgs` creates one fresh `mlPair` cell per `-I` include-dir entry and `mlFinishRoot` creates one fresh root `mlPair` cell; `mlAppendPairs` copies pair pointers by reference from the `idirs` list into the roots list, and after `mlAppendPairs` returns `mlFinishRoot` frees the `idirs` list state cell and final backing block once with `mlFreeListStateAndBacking`; pair cells are never freed through `idirs`; `ctx + 0` owns the roots list, which `mlFreeContextRecord` cleans after `mlReleaseStoredRecords` by freeing each roots pair cell once with `mlFreeRootPairsGo`, then reading `listData` and freeing the roots final backing block and state cell, then freeing the context record; the last roots reads are `mlRootsToDetail` and `mlSearchRoots` before `mlValidateRootMain`; pair fields are unowned source/argv slices and are never freed; the argc==1 stdin path has an empty roots list from `(listNew 4)` with zero pair cells and releases its backing and state cell; cleanup does not read a pair, roots list, or context field after its free. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes` list and `ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k42 occurs; the k31 workload record preserved values and conditions stay unchanged.


# talma_k43 loader context internal-list release

## k43 scope and rotation

The `talma_k43` tier is the loader context internal-list release tier. It rotates `talma_k42` into retained `tiers/talma_k42/` (87 files, copy identity 87/87, 87 pinned sha256 rows; the repository holds 96 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc`) releases the four internal context lists (`ctx + 8` loaded, `ctx + 16` order, `ctx + 56` extTable, and `ctx + 72` formsOut) state cells and final backing blocks in `mlFreeContextRecord`; the parent `tiers/talma_k42/lib/cmp/loader.talma` sha256 is `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k42/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_context_lists_release.py` (emitting `K43 RELEASE OK`) as the capability-named runner carried by `B-LOADER-CONTEXT-LISTS` and current-tier certification `K43a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1370177 bytes sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`; the immediate-parent fixed point from `tiers/talma_k42/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368779 bytes sha256 `f74f9203d6d05182409420cc2a6ff33960e1afb7aa97a8e7c8820124310f0167`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

## k43 ownership and escape contract

The ownership and escape contract (`context_lists_ownership`) is that `mlCtxNew` creates four fresh internal lists per context: `ctx + 8` loaded modules `(listNew 8)`, `ctx + 16` module order `(listNew 8)`, `ctx + 56` external table `(listNew 4)`, and `ctx + 72` formsOut `(listNew 16, unused)`. No list handle is copied to another context, module, entry, or returned structure. `ctx + 8` and `ctx + 16` hold shared module pointers and are never freed through these lists; `ctx + 56` element tuple cells are owned and freed once by `mlReleaseStoredRecords` through `mlFreeStoredCells`; `ctx + 72` has no elements. `ctx + 64 mergedExterns` is returned by `mlRewriteAllModules` as `forms2` and `ctx + 96 srcs` is returned and freed by `mlFreeSourceBuffers`; neither is freed by `mlFreeContextRecord`. Cleanup frees each of the four list state cells and final backing blocks once through `mlFreeListStateAndBacking`, never reads or frees element pointers, captures the handles from `ctx` before freeing `ctx`, and reads no list or context field after its free. The last reads of `ctx + 8` and `ctx + 56` are in `mlReleaseStoredRecords`, the last read of `ctx + 16` is in `mlReleaseAllocRecords`, and `ctx + 72` is never read. In the file branch `mlLoadProgram` runs `mlReleaseStoredRecords`, then `mlReleaseAllocRecords`, then `mlFreeContextRecord`; in the stdin branch `mlFreeContextRecord` runs directly. `listGrow` already freed earlier backing blocks. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module metadata list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes`/`ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k43 occurs; the k31 workload record preserved values and conditions stay unchanged.

## k43 fixed-point protocols

The immediate-parent fixed point from `tiers/talma_k42/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) holds `clif_A == clif_B == clif_C == current/frozen.clif` at 1370177 bytes sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`. The inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368779 bytes sha256 `f74f9203d6d05182409420cc2a6ff33960e1afb7aa97a8e7c8820124310f0167` and `clif_B == clif_C == current/frozen.clif`.

## k43 release evidence and fault isolation

Parent k42 self-compile rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648; child k43 rows are `mlPair` 6,640/106,240, `listNew` 196,251/5,822,112, and `listGrow` 7,355/2,043,008, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 8 blocks / 864 bytes (8/864): `removed_loaded_order_list_frees` 4/560 with `listNew` 2/48 and `listGrow` 2/512; `removed_ext_forms_list_frees` 4/304 with `listNew` 3/176 and `listGrow` 1/128; and `removed_all` 8/864 with `listNew` 5/224 and `listGrow` 3/640, equal to the sum of the two site deltas; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_loaded_order_list_frees`, `removed_ext_forms_list_frees`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 3/3 and the before-read Valgrind pin is 22/6. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 8 blocks / 384 bytes per cycle (8/384), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 8/416 with `listNew` 7/352 and `listGrow` 1/64, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 8/416, the single-file k14 arm releases 8/384, and the stdin control releases 8 blocks / 384 bytes (8/384) with only context list state/backing release and no module or pair cells; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

## k43 valgrind, leak-check trigger, and instrument limits

Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and reverted k22 pin 30811/52 are preserved; fault double-free pin 3/3 and before-read pin 22/6. The interposer sees libc `malloc`/`free` only and cannot detect overreads; Valgrind deduplicates contexts and `--leak-check=no` cannot assert leak cleanliness; heap caller symbols are allocation-helper symbols, not ultimate call sites, and family tables do not prove escape or ownership; no leak cleanliness is claimed. The pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`; the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it; no post-cleanup snapshot is added.

## k43 compiler benchmark

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k43 self-compile median 0.192666 s to 0.178312 s (`-7.45%`), peak RSS 121748 KiB to 114852 KiB, malloc 2541396 to 2530478, `self-compile free` 55 to 33611 (`+61010.91%`) under the single `self-compile free` exemption, live 2541341 to 2496867, and requested bytes 91067040 to 91021960, with no non-free metric above 10%; no compiler pass or translation rule changed.

## k43 outcome, findings, and falsifier

`OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced; no timing threshold and no CI timing assertion are added; no workload rerun in k43 occurs; the k31 workload record preserved values and conditions stay unchanged. Falsifier: a context list handle is shared, copied, returned, or read after its cleanup; an element pointer is read or freed by cleanup; a list state or backing is freed twice; a released list row changes outside `listNew` and `listGrow`; a release fault does not fail or emits CLIF different from the good child; the isolated deltas differ from 4/560, 4/304, or 8/864; another caller row changes; fixed-input per-cycle differs from 8/384; k9 or k11 differs from 8/416; stdin differs from 8/384; an output identity differs; invalid free or double free is reported; child Valgrind invalid accesses are nonzero; fixed point fails; another compiler source changes; or an inherited assertion, pin, fault count, threshold, or policy is weakened.

## talma_k44 L2 byte-induction fill peephole

The `talma_k44` tier is the L2 byte-induction fill peephole tier. It rotates `talma_k43` into retained `tiers/talma_k43/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 97 retained tiers), keeps 89 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`) adds the L2 byte-induction fill peephole in the T22 loop lowering; the parent `tiers/talma_k43/lib/cmp/emit.talma` sha256 is `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k43/`, so 18 unchanged compiler source files keep their recorded hashes. The tier adds `current/test/byte_induction_fill.py` (emitting `K44 BYTE-INDUCTION OK`) as the capability runner carried by `B-BYTE-INDUCTION-FILL` and current-tier certification `K44a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1408892 bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k43/frozen.clif` (1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`) holds `clif_A == clif_B == clif_C == current/frozen.clif`.

The L2 conditions attributed to the 2026-12-25 study are binding: the loop accumulator initial value derives from the loop entry index, a constant initial value or an accumulator that ignores a nonzero entry index is not L2; band removal is valid only where the masked value is consumed as low 8 bits; low-byte equality holds under i64 wrap for entry index i0, constant stride C, offset K, and iteration count k as `((i0*C + K) + k*C) mod 256 == ((i0 + k)*C + K) mod 256`; the refuted masked accumulator `c2` variant is not selected, and the carried accumulator is not masked when the sole consumer is an `i8` store or reduce. The pass recognizes the conservative fill-loop shape with one low-8-bit `storeI8` consumer, derives `acc0 = i0*C + K` once at loop entry, carries the unmasked accumulator as an extra loop-header parameter, increments it by C per iteration, and leaves any non-matching loop on the unchanged T22 path with its band. Fault compilers `band_retained`, `c2_masked_accumulator`, `constant_entry_index`, and `full_width_band_removed` are rejected as expected, and report mutation arms reject missing CLIF size, false L2 positive, band-present claim, masked-accumulator claim, and output-mismatch claim. The study prototype numbers attributed to the 2026-12-25 peer-codegen study, not re-measured in this repository, are `literal_search` full 0.162947 s to 0.138334 s (-15.1%), fill-only 0.078294 s to 0.054350 s (-30.6%), CLIF -77 B, `.text` -8 B, output parity at 16M/64M/256M bytes, about 1.52x C-O2, with self-compile and fixed-point unmeasured in the study.

On this tree `literal_search` CLIF bytes change from 21193 to 21211 (+18), fillGo CLIF bytes from 688 to 706 (+18), and host `size` `.text` bytes from 4007 to 3999 (-8); the host `.text` delta matches the study -8 B while this tree's CLIF total differs from the study -77 B. Same-session `literal_search` 256000000-byte N=9 median is 0.170755 s parent to 0.139730 s child (-18.17%), with child C-O2 0.095306 s, T/C-O2 1.47x, T/Rust 0.67x, and output parity exact at 16M/64M/256M bytes; `T-W1` remains met; falsifier: matched improvement below 10%, any T-W1 failure, or output mismatch. Emits target-independent CLIF and compiles for `linux-glibc-x86_64` and `linux-glibc-aarch64` with identical body excluding the marker; aarch64 execution is not measured on the x86_64 host. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k44 self-compile median 0.200397 s to 0.183567 s (-8.40%), peak RSS 123516 KiB to 118156 KiB, malloc 2606550 to 2595325, `self-compile free` 55 to 34105 (+61909.09%) under the single `self-compile free` exemption, live 2606495 to 2561220, and requested bytes 93093824 to 93047192, with no non-free metric above 10%; the same-session k43-parent to k44-child compiler self-compile median is 0.182881 s to 0.183620 s (+0.40%). Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts and `no leak cleanliness is claimed`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced; no timing threshold and no CI timing assertion are added; no committed workload record rewrite in k44 occurs; the matched parent/child literal_search rerun is recorded in this tier's evidence; the k31 workload record preserved values and conditions stay unchanged.

### K44 Phase 1 experiment table

| candidate or variant | mechanism | CLIF and .text delta | literal_search 256000000-byte N=9 median | output parity and guards | decision | warrant |
|---|---|---|---:|---|---|---|
| baseline k43 band-per-iteration fill (measured) | `fillGo` computes `(iand (iadd (imul i 37) 11) 255)` each iteration and stores `ireduce.i8`; parent seed `tiers/talma_k43/frozen.clif` | literal_search CLIF 21193 B, fillGo 688 B, host `.text` 4007 B | 0.170755 s, C-O2 0.094866 s, T/C-O2 1.80x, T/Rust 0.83x | exact at 16M/64M/256M bytes | baseline | measured in this session |
| refuted masked accumulator `c2` (derived and fault-compiler tested) | carries the accumulator with `band acc, 255` retained on it; study reports refuted and the invariant rejects carried band | fault compiler `c2_masked_accumulator` fails the invariant with band present in the fill loop; no timing claim | not selected for timing; study reports refutation | fails the carried-band invariant arm | rejected | 2026-12-25 study attribution plus measured fault-compiler rejection |
| selected L2 unmasked accumulator (measured) | derives `acc0 = i0*37 + 11` once at loop entry from the entry index, carries unmasked `acc` as an extra loop-header parameter, increments by 37 per iteration, and stores low 8 bits via `storeI8`'s `ireduce.i8`; non-matching loops keep T22 unchanged | literal_search CLIF 21211 B (+18 B), fillGo 706 B (+18 B), host `.text` 3999 B (-8 B) | 0.139730 s, C-O2 0.095306 s, T/C-O2 1.47x, T/Rust 0.67x | exact at 16M/64M/256M bytes; nonzero-entry-index probe exact; full-width consumer keeps band | selected | measured in this session; relative median change -18.17% |
| study prototype `c2b` (attributed to the 2026-12-25 peer-codegen study, not re-measured as landed evidence) | the study's hand-CLIF prototype reported the unmasked carried accumulator | study reported CLIF -77 B and `.text` -8 B | study reported full 0.162947 s to 0.138334 s (-15.1%) and fill-only 0.078294 s to 0.054350 s (-30.6%), about 1.52x C-O2 | study reported parity at 16M/64M/256M bytes; self-compile and fixed point unmeasured in the study | attributed target | 2026-12-25 peer-codegen study; this tree measured `.text` -8 B matching and CLIF +18 B differing, with median -18.17% |

Target implications: both `linux-glibc-x86_64` and `linux-glibc-aarch64` compiles succeeded with identical CLIF body excluding the `;@target` marker; aarch64 execution is not measured on the x86_64 host. Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts; no leak cleanliness is claimed. Falsifier for the main claim: matched improvement below 10%, any `T-W1` failure (`literal_search` child median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x), or output mismatch; none occurred in this session.

## talma_k45 L4 STOP record and json_filter profiling tier

The `talma_k45` tier is the L4 STOP record and json_filter profiling tier. It rotates `talma_k44` into retained `tiers/talma_k44/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 98 retained tiers), keeps 89 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), and `current/frozen.clif` (1408892 bytes, sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`) are byte-identical to `tiers/talma_k44/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k44/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K45a`, retires `K44a` with one-to-one replacement `K45a`, and keeps the three-layer gate architecture, `(B-BYTE-INDUCTION-FILL)`, the six `B-LOADER-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k44/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k45`; the `matched json_filter baseline is recorded in k45 evidence` and the `k31 workload record preserved` values and conditions stay unchanged. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

The L4 STOP Phase 1 evidence on `dir_walk` with output `16384 40 802777` is: baseline `v0` parent k44 CLIF `65,593` B, `.text` `11,387` B, matched N=9 median `0.011655` s, pinned interleaved median `10.591` ms, N=21 median `0.011534` s; `vA word-8 loops` CLIF `68,869` B (`+3,276 B`), `.text` `11,747` B (`+360 B`), matched N=9 median `0.010857` s (`-6.85%`), pinned median `10.081` ms (`-4.8%`), N=21 `0.010926` s (`-5.27%`), exact parity, rejected for missing the 10% payoff and for CLIF and `.text` moving opposite the study estimate; `vB` word loops with NUL scans disabled CLIF `+5,894 B`, `.text` `+152 B`, `-6.7%`, rejected for broken NUL semantics and still below 10%; `vC` 32-byte unrolled copies CLIF `+6,369 B`, `.text` `+568 B`, instruction count `25,826,253` vs `vA` `25,824,358`, unpinned `0.010337` s, rejected for no instruction reduction and no gain; `vH` skip stat copy CLIF `+2,966 B`, `.text` `+288 B`, pinned `10.080` vs `10.591` ms (`-4.8%`), rejected for API overreach and out-of-bounds write; `vMax` maximal broken diagnostic CLIF `+2,658 B`, `.text` `-8 B`, pinned `9.840` vs `10.738` ms (`-8.36%`), rejected as the semantics-breaking upper bound that still misses 10%; `vG` no-libc-stat floor CLIF `+2,074 B`, `.text` `+144 B`, pinned `1.964` ms, cycles `4.47M` vs `vA` `7.16M` and parent `9.68M`, instrument floor only with parity failing by construction. The `2026-12-25` study attribution records that `dir_walk` retires `12.3x` C-O2 user instructions (`44.7M` vs `3.63M`), identical libc call counts, warm-cache stat floor about `7.7 ms`, and the study gap decomposition; the study estimated CLIF `-2 to -5 KB` and `.text` `-150 to -400 B`, which the tested candidates did not reproduce. Falsifier result: matched `-6.85%` and pinned `-4.8%`, with the broken `vMax` upper bound at `-8.36%`, `refute` the pre-stated 10% payoff claim for the `tested stdlib-only candidates`. Conclusion: the tested stdlib-only candidates do not meet the `10% threshold` under the `M6/M7/API constraints` and `no talma_k45 performance tier landed`; this is `not a proof` that no stdlib-only design could ever pass. `untested legal candidates` are `Stat representation/allocation removal` (expected cost: a compiler data-layout/constructor or API change touching all callers and M6/M7 shape checks), `compiler-side RC/drop/accessor work` (expected cost: a compiler-source change with fixed-point and seed rebuild and possible effects on F049/F070 and other workloads), a `new stdlib API` (expected cost: a public export/API change with M6/M7/export guard updates and caller updates), and `relaxing M6/M7 declarations` (expected cost: a policy and structural-guard change with revalidation of the stat/dir fault tests); these require a `separate charter` and decision.

Fresh matched k44-tree `json_filter` baseline: commands `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k45_json_baseline.md` and `bash benchmarks/workloads/run.sh --check`; conditions host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, seed `current/frozen.clif`, N=9 with one warm-up, `quiet host` at start (no process above 5% CPU), caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, `output equality` checked with `cmp` before timing, empty-process floor `0.000798` s, peak RSS at 1600000 Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Largest size 1600000 medians: Talma `0.140644` s, C-O0 `0.243268` s, C-O2 `0.070222` s, Rust `0.050229` s, ratios T/C-O0 `0.58x`, T/C-O2 `2.00x`, T/Rust `2.80x`, output `145600 39028`; min and variance rows: Talma min `0.137152` var `2.902e-06`; C-O0 min `0.241427` var `1.984e-06`; C-O2 min `0.069819` var `9.927e-08`; Rust min `0.049507` var `1.023e-07`. Size 400000 medians: Talma `0.034968`, C-O0 `0.061321`, C-O2 `0.018250`, Rust `0.013184`, ratios `0.57x`, `1.92x`, `2.65x`, output `36400 16383`, mins `0.033932`, `0.060292`, `0.017804`, `0.012652`, variances `3.286e-07`, `2.157e-07`, `4.890e-08`, `1.283e-07`. Size 100000 medians: Talma `0.009274`, C-O0 `0.016015`, C-O2 `0.005059`, Rust `0.003915`, ratios `0.58x`, `1.83x`, `2.37x`, output `9100 8082`, mins `0.009036`, `0.015780`, `0.004954`, `0.003805`, variances `4.213e-08`, `1.815e-08`, `3.099e-08`, `1.971e-08`. Scaling step ratios `3.77x` and `4.02x`.

Profiling with `perf version 7.3.9` and `perf_event_paranoid=2`: `LC_ALL=C perf stat -e instructions:u,cycles:u -- <binary> 1600000` on `/tmp/k45_prof/json_talma`, `/tmp/k45_prof/json_c2`, and `/tmp/k45_prof/json_rs` (five runs each) had no skip and no scaling metadata. Median counts: Talma `instructions:u` `3,172,584,692` and `cycles:u` `742,556,370`; C-O2 `instructions:u` `2,090,897,343` and `cycles:u` `360,612,526`; Rust `instructions:u` `1,397,727,920` and `cycles:u` `251,576,501`; ratios Talma/C-O2 `1.52x` instructions and `2.06x` cycles, Talma/Rust `2.27x` instructions and `2.95x` cycles; user/sys medians Talma `0.136432`/`0.002003` s, C-O2 `0.065400`/`0.004279` s, Rust `0.045519`/`0.004035` s; `page-faults:u` `446`, `452`, `465`. `LC_ALL=C perf record -o /tmp/k45_prof/talma.perf.data -- /tmp/k45_prof/json_talma 1600000` captured `563 samples`, event count approx `752,742,585`, lost samples 0; `perf report --stdio --no-children` shares: `jExpect` `21.10%`, `jNumGo` `17.11%`, `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `jRec` `5.59%`, `revRange` `3.90%`, `jStrGo` `3.43%`, `genGo` `3.32%`, `jHex4` `3.07%`, `jArrayGo` `0.72%`, giving generation `48.52%` and parse/filter `51.02%`. A scratch phase clock copy `/tmp/k45_prof/json_filter_phase2.talma` is a scratch instrument whose totals are `not production timing`; output parity is exact `145600 39028`, production median `0.139842` s, scratch median `0.138417` s (`-1.02%`), and `instrumentation overhead` is `+3,325` instructions; phase medians over 11 runs: init `0.000240` ms, alloc `0.003080` ms, `generation` `69.658059` ms, `parse/filter` `68.607643` ms, `output` `0.016110` ms, dealloc `0.164919` ms, total inside main `137.908784` ms, process start/loader about `0.508` ms. The `heap interposer` `HEAPCOUNT` run reports Talma `2 malloc` and `2 free`, `204,800,128` malloc bytes, C-O2 malloc=2 free=1, Rust malloc=10 free=11 calloc=1 realloc=2; allocation/drop is about 0.12% and no RC samples appear, so `allocation/RC/drop` is small in the split; `libc` and `syscall` work is bounded by the measured user/sys split and the heap call counts. Instruments `cannot see`: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost without symbols and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer sees libc malloc/free only and cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`. Ranked `dominant` components are `generation` (about half; digit conversion and string append) and `parse/filter` (about half; literal match and number parse), while start/loader, allocation, drop, and output are small and `not separated` page-touch cost inside generation remains mixed with byte-loop work; a future `T-W3` charter should target those two dominant components, with candidates: digit conversion/append lowering in `T-W3` (expected cost compiler or stdlib helper work, modest CLIF/.text change; falsifier: below 10% json_filter median reduction or instruction-count gain with output mismatch); literal match and number parse optimization in `T-W3` (expected cost parser/codegen work, higher complexity; falsifier: below 10% json_filter median reduction, regression on another workload, or output mismatch); allocation/RC/drop removal is not a ranked T-W3 candidate because the measured share is about 0.12% and its upper bound is far below the dominant gap. `no T-W3 code change in k45`.

## talma_k46 T-W3 append-copy unroll peephole

The `talma_k46` tier is the T-W3 append-copy unroll peephole increment. It rotates `talma_k45` into retained `tiers/talma_k45/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 99 retained tiers), keeps 90 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99` replacing parent `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35` from parent `1408892` bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k45/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_digit_append.py` (emitting `K46 T-W3 DIGIT-APPEND OK`), adds the `B-DIGIT-APPEND-LOWERING` step, adds `K46a`, retires `K45a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. Phase 1 tested candidate 1 constant-divisor strength reduction (rejected: no measurable gain; multiply-high/shift was already strength-reduced by Cranelift), candidate 2 shared quotient/remainder (rejected: already merged by Cranelift GVN) and selected candidate 3 append-copy unroll (8 byte lanes, no word-size read, no out-of-bounds read); the matched N=9 `json_filter` median moved from `0.140971` s parent to `0.124945` s child (`-11.37%`) with output parity `9100 8082`, `36400 16383`, `145600 39028` at 100000/400000/1600000 records; the interleaved prototype median moved from `0.139005` s to `0.123478` s (`-11.17%`), instructions:u from `3,172,584,692` to `2,943,784,665`, cycles:u from `742,960,209` to `656,172,619`; json_filter CLIF bytes `29,379` to `30,934` (`+1,555`), appStr `631` to `2,186`, host `.text` `6,087` to `6,287` (`+200`). Guards cover empty, one-byte, embedded-escape, long, non-NUL, `INT64_MIN`, and `INT64_MAX` probes; `T-W3` remains `not met` with thresholds unchanged (`1.77x` T/C-O2, `2.49x` T/Rust, median above 0.080 s). Other workload targets remain met (`T-W1`, `T-W2`, `T-W4`, `T-W5`); matched `literal_search`, `dir_walk`, `expr_interp`, and `sort_map` deltas are recorded. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207853` s to `0.188251` s (`-9.43%`), peak RSS `126332` to `120452` KiB, malloc `2663086` to `2651623`, free `55` to `34517` (`self-compile free` exemption), live `2663031` to `2617106`, requested `95133680` to `95085944`, with no non-free metric above 10% and no scaling fixtures regression; the same-session k45 parent self-compile is `0.191173` s to `0.188135` s (`-1.59%`) with peak RSS `120216` to `120100` KiB. Valgrind `--leak-check=no` reports `0 errors from 0 contexts` and no leak cleanliness is claimed. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and aarch64 execution is not measured on the x86_64 host; CLIF is target-independent. The falsifier is a matched `json_filter` median reduction below the 10% payoff, output mismatch, semantic edge-case failure, another workload target regression, self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; no committed workload record rewrite in k46; matched parent/child json_filter rerun is recorded; k31 workload record preserved. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

## talma_k47 T-W3 literal-match lowering

The `talma_k47` tier is the T-W3 literal-match lowering increment. It rotates `talma_k46` into retained `tiers/talma_k46/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 100 retained tiers), keeps 91 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb` replacing parent `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1478585` bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46` from parent `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35`; the immediate-parent fixed point from `tiers/talma_k46/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_parse_lowering.py` (emitting `K47 T-W3 PARSE-LOWERING OK`), adds the `B-PARSE-LOWERING` step, adds `K47a`, retires `K46a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The selected `literal-match loop lowering` recognizes the `jExpect`-shaped NUL-terminated literal-match loop and emits `8 sequential byte lanes` with each lane testing the literal byte for zero before the corresponding input load and before any later lane load, `no word-size read`, and `no read past the literal terminator`; the load order keeps `overlapping literal/input` behavior exact, and any shape outside the preconditions falls back to the existing T22 emission unchanged. Guards cover `empty`, `one-byte`, `seven`, `eight`, `nine`, `sixteen`, `long`, `NUL terminator`, `mismatch at each lane`, `overlapping literal/input`, and `high-bit bytes` probes.

Step 0 profile refresh on the merged k46 tree used `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k47_prof/json_talma 1600000` five times and `LC_ALL=C perf record -o /tmp/k47_prof/talma.perf.data -- /tmp/k47_prof/json_talma 1600000`, with `perf version 7.3.9` and `perf_event_paranoid=2`. `488 samples` with `lost samples 0` gave `jExpect 23.09%`, `digGo 19.23%`, `jNumGo 15.68%`, `appStr 13.32%`, `jRec 7.84%`, `revRange 6.05%`, `appNum 5.06%`, `jStrGo 4.53%`, `genGo 2.95%`, `jHex4 2.04%`, and `jArrayGo 0.20%`, for `generation 46.61%` and `parse/filter 53.38%`; median instruction count was `2,943,784,662` and median cycle count was `657,411,682`. This profile is measurement evidence, not a production timing record; user instructions exclude kernel time, sampling has no line-level cost and inlines C peers, and the profile is x86_64 only.

| profile symbol | share |
|---|---:|
| jExpect | 23.09% |
| digGo | 19.23% |
| jNumGo | 15.68% |
| appStr | 13.32% |
| jRec | 7.84% |
| revRange | 6.05% |
| appNum | 5.06% |
| jStrGo | 4.53% |
| genGo | 2.95% |
| jHex4 | 2.04% |
| jArrayGo | 0.20% |
| generation total | 46.61% |
| parse/filter total | 53.38% |

The Step 0 profile refresh table is above.

The Phase 1 experiment table is:

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | instructions:u and cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k46 baseline | `tiers/talma_k46/frozen.clif` and pre-edit `current/` | `30,934` json_filter | `6,287` | `0.123934` s matched parent | `2,943,784,658` instructions, `656,693,281` cycles | output `9100 8082`, `36400 16383`, `145600 39028` exact | baseline |
| candidate 1 paired signed range-check lowering | exact `(isub x C1) ule (C2 - C1)` for `(iand (icmpGe x C1) (icmpLe x C2))`, signed constants in either operand order, `C1 <= C2` | `30,714` json_filter (`-220`) | `6,247` (`-40`) | `0.123876` s parent vs `0.125016` s variant (`+0.92%`) | `2,943,784,658` parent vs `2,836,020,884` variant instructions, `656,693,281` parent vs `662,776,876` variant cycles | exact output parity at all three sizes; wrap and boundary probes exact | rejected: `below 10%` payoff, median slightly above parent |
| candidate 2 literal-match loop lowering | 8-lane sequential byte unroll of the `jExpect`-shaped loop with literal zero test before input load and fallback unchanged | `33,228` json_filter (`+2,294`), jExpect `764` to `3,058` (`+2,294`) | `6,567` (`+280`) | `0.123836` s parent vs `0.105048` s variant (`-15.17%`) | `2,943,784,658` parent vs `2,759,784,624` variant instructions, `655,708,644` parent vs `547,536,074` variant cycles | exact output parity at all three sizes; empty/one-byte/seven/eight/nine/sixteen/long/mismatch/alias/high-bit probes exact; fallback unchanged | `selected` and landed |
| candidate 2 compiler-source lowering | conservative `k47mExpectLoopInfo` precondition matcher and `k47mEmitExpectLoop` emitter in `current/lib/cmp/emit.talma` with existing T22 fallback | `33,228` json_filter (`+2,294`) | `6,567` (`+280`) | `0.123934` s parent vs `0.104698` s child (`-15.52%`) | `2,943,784,662` parent vs `2,759,784,624` child instructions | exact output parity at 100000/400000/1600000 records; probes exact; fallback CLIF unchanged | `selected` and landed |


| matched run | parent k46 | child k47 | delta | note |
|---|---:|---:|---:|---|
| json_filter 1,600,000 Talma median | `0.123934` s | `0.104698` s | `-15.52%` | output byte-equal |
| json_filter 1,600,000 T/C-O2 | `1.78x` | `1.49x` | `-0.29x` | `T-W3` threshold `1.25x` |
| json_filter 1,600,000 T/Rust | `2.50x` | `2.10x` | `-0.40x` | `T-W3` threshold `1.50x` |
| json_filter CLIF bytes | `30,934` | `33,228` | `+2,294` | jExpect `764` to `3,058` |
| json_filter host .text bytes | `6,287` | `6,567` | `+280` | size command, host cc |

Matched N=9 `json_filter` runs at 1,600,000 records moved from `0.123934` s parent to `0.104698` s child (`-15.52%`) with byte-identical output `9100 8082`, `36400 16383`, and `145600 39028` at 100000/400000/1600000 records; ratios are `1.49x` T/C-O2 and `2.10x` T/Rust. `T-W3` remains `not met` with `thresholds unchanged`: median `0.104698` s is above `0.080` s, T/C-O2 is above `1.25x`, and T/Rust is above `1.50x`. The new runner emits `K47 T-W3 PARSE-LOWERING OK`, records before-failing parent evidence, checks the 8-lane positive invariant, covers the semantic edge probes above, runs the `json_filter` parity check at all three sizes, runs a `Valgrind` child `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`, and fires fault compilers `disabled`, `wrong_exit`, and `wrong_stride`. The other workload matched runs into `/tmp` showed `literal_search` `0.136083` s to `0.136874` s (`+0.58%`, `T-W1` met), `dir_walk` `0.011603` s to `0.011378` s (`-1.94%`, `T-W2` met), `expr_interp` `0.088066` s to `0.087268` s (`-0.91%`, `T-W4` met), and `sort_map` `0.184741` s to `0.246127` s (`+33.20%`) with a rerun `0.194925` s to `0.226564` s (`+16.23%`) and identical compiled CLIF; direct interleaved timing of the two identical-code binaries gave medians `0.208793` s and `0.204825` s, so the sort_map difference is session noise and `T-W5` remains met. The four non-json_filter workloads compile to byte-identical CLIF parent and child. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207305` s to `0.187963` s (`-9.33%`), peak RSS `130744` to `123964` KiB, malloc `2737170` to `2725402`, free `55` to `35088` under the `self-compile free` exemption, live `2737115` to `2690314`, requested bytes `97470960` to `97421840`, with `no non-free metric above 10%` and all scaling fixtures within the margin; maximum scaling fixture increase `+1.03%`; the same-session k46 parent comparison records `0.189011` s to `0.187436` s (`-0.83%`), peak RSS `123528` to `123704` KiB, identical allocation counts, and maximum scaling increase `+4.44%`. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and `aarch64 execution is not measured on the x86_64 host`; CLIF is target-independent. Instrument limits: workload timing includes process start and cannot separate generation, parsing, and output phases; the profile user instruction count excludes kernel time and sampling has no line-level cost and inlines C peers; Valgrind uses `--leak-check=no` and cannot assert leak cleanliness.

The falsifier is a matched `json_filter` median reduction below the `10% payoff`, output mismatch, semantic edge-case failure, another workload target regression, compiler self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k47`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

## talma_k48 STOP record and latency-bound analysis

The `talma_k48` tier is the record-only STOP record and latency-bound analysis tier. It rotates `talma_k47` into retained `tiers/talma_k47/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 101 retained tiers), keeps 91 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`), and `current/frozen.clif` (1478585 bytes, sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`) are byte-identical to `tiers/talma_k47/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k47/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K48a`, retires `K47a` with one-to-one replacement `K48a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `current/test/t_w3_parse_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k47/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k48`; the `k31 workload record preserved` values and conditions stay unchanged.

Step 0 accepted post-k47 profile refresh used `perf version 7.3.9`, `perf_event_paranoid=2`, x86_64, 32 logical CPUs; five `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k48_prof/json_talma 1600000` runs had median `instructions:u` `2,759,784,624` (runs `2759784614, 2759784620, 2759784624, 2759784626, 2759784638`) and median `cycles:u` `548,819,557` (runs `548466507, 548676009, 548819557, 552208950, 556215627`); `LC_ALL=C perf record -o /tmp/k48_prof/talma.perf.data -- /tmp/k48_prof/json_talma 1600000` captured `422 samples`, event count approx `551,152,856`, `Total Lost Samples: 0`. Accepted per-symbol shares are:

| profile symbol | share |
|---|---:|
| digGo | 21.07% |
| appStr | 17.40% |
| jNumGo | 16.57% |
| jExpect | 12.46% |
| jRec | 9.54% |
| appNum | 7.44% |
| revRange | 6.74% |
| jStrGo | 3.18% |
| jHex4 | 2.69% |
| genGo | 2.36% |
| jArrayGo | 0.49% |
| unknown | 0.06% |
| generation total | 55.01% |
| parse/filter total | 44.93% |

Sampling-noise caveat: per-symbol shares vary run-to-run at `422 samples`. An independent rerun with the same `422 samples` produced `digGo` `20.32%`, `appStr` `14.77%`, `jNumGo` `16.70%`, `jExpect` `12.99%`, `jRec` `6.17%`, `appNum` `11.08%`, `revRange` `5.43%`, `jStrGo` `3.93%`, `jHex4` `4.91%`, `genGo` `3.69%`, and `generation` about `55.3%` / `parse/filter` about `44.7%`. The robust conclusion is the ~55/45 generation/parse split and dominance of `digGo`, `appStr`, `jNumGo`, and `jExpect`, not individual percentages to 0.01%.

Parent baseline command `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k48_json_parent.md`; matched N=9 median `0.106065` s (min `0.105395`, var `8.392e-07`), T/C-O2 `1.48x`, T/Rust `2.06x`, byte-equal output `9100 8082`, `36400 16383`, `145600 39028` and byte-equal peers. The pre-stated 10% threshold corrected to `<= 0.0954585` s (`0.106065 * 0.9`); the rounded boundary `<= 0.095459` s differs by 0.5 µs and no decision changes.

| variant | mechanism | json_filter CLIF bytes | host `.text` bytes | matched N=9 median | instructions:u / cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k47 baseline | `current/frozen.clif` and pre-edit `current/` | `33,228` | `6,567` | `0.106065` s | `2,759,784,624` / `548,819,557` | output `9100 8082`, `36400 16383`, `145600 39028`, byte-equal peers | baseline |
| candidate 1 `jNumGo` 8-lane unroll | `k48nNumParseLoopInfo` matcher and `k48nEmitNumParseLoop` emitter in scratch `emit.talma`; 8 sequential lanes, masked byte load per lane, 48..57 test before accumulate, per-lane finish path with `storeI64` to matched address, T22 fallback unchanged | `36,588` (`+3,360`); `jNumGo` `1,088` -> `4,448` | `7,695` (`+1,128`) | `0.107000` s (`+0.88%`) | `2,818,161,791` / `553,338,347` | exact parity at all three sizes; only `jNumGo` changed in CLIF; assembler accepted | rejected: median above parent; objdump shows five callee-saved register spills and duplicated per-exit accumulate sequences; instructions +2.12% |
| candidate 2 `digGo` 8-lane + pointer carry | `k48dDigitLoopInfo` matcher and `k48dEmitDigitLoop` emitter; 8 sequential lanes carrying `q = p+i`, `n==0` test before each store, same `srem`/`sdiv` by 10, `ireduce.i8`/`store.i8`, T22 fallback unchanged | `35,159` (`+1,931`); `digGo` `615` -> `2,546` | `7,063` (`+496`) | `0.101238` s (`-4.55%`) | `2,686,757,175` / `523,334,891` | exact parity at all three sizes; only `digGo` changed in CLIF; assembler accepted | rejected: below the 10% payoff |
| candidate 3 `appStr` 8->16 lane extension | extend k46 append-copy unroll in scratch `emit.talma` from 8 to 16 lanes; same zero-before-store and later-load order, no word-size read, no out-of-bounds read, T22 fallback unchanged | `35,129` (`+1,901`); `appStr` `2,122` -> `4,023` | `6,807` (`+240`) | `0.103923` s (`-2.02%`) | `2,745,384,618` / `541,101,587` | exact parity at all three sizes; only `appStr` changed in CLIF; assembler accepted | rejected: below the 10% payoff |

Each candidate was a scratch compiler under `/tmp/talma-k48/` compiled from modified `emit.talma` with the k47 compiler, assembled with the unmodified `assembler/target/release/talma_assembler`, and timed via `bash benchmarks/workloads/run.sh --seed <candidate_clif_A> --workload json_filter --out /tmp/k48_json_candN.md`; parity was checked via `cmp` before timing at all three sizes, the quiet-host check passed, and caps were `32 GB run / 4 GB compile / 60 s watchdog`. Per-candidate synthetic edge-probe suites were not run because no candidate passed the payoff gate. The prototype scratch trees were discarded and `no /tmp evidence remains`; `no PR or branch from the k48 attempt exists`. The discarded prototype CLIF/instruction claims are recorded as reported and verified by internal consistency and arithmetic; independent verification confirmed the baseline, profile split, corrected arithmetic, and internal consistency, but could not re-derive the discarded prototype CLIF/instruction claims because the scratch trees were discarded.

Instrument limits: single-host `time.perf_counter` process-lifecycle timings, one warm-up, N=9; perf excludes kernel time, has no line-level cost, inlines C peers, and is x86_64 only; the workload timing includes process start and cannot separate generation, parsing, and output phases; no leak-check or semantic-probe claim is made for the unlanded prototypes.

Falsifier result: all three tested candidates missed the 10% threshold; best was candidate 2 at `-4.55%` (`0.106065` -> `0.101238` s), so the pre-stated 10% payoff claim is `refute`d for the tested single-shape prototypes; a differently structured emission or a combined increment was not tested. Labeled latency-bound hypothesis: the surviving hot loops are latency-bound (`jNumGo` accumulator multiply chain, `digGo` divide-by-10 chain about `4-6 cycles per digit`) or close to the per-byte branch/store floor (`appStr` about `1.1 cycles per byte`); falsifier: a chartered exact implementation reaching `<= 0.0954585` s with byte parity and semantic probes passing. Conclusion: `no talma_k48 performance tier landed`; no compiler source, stdlib, seed, or benchmark source/runner/record change occurred; T-W3 remains `not met` at `0.104698` s with `thresholds unchanged`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k48`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/FREEZE_READINESS.md`, `current/PROPOSAL.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k49 T-W3 combined lowering

The `talma_k49` tier is the T-W3 combined lowering tier. It rotates `talma_k48` into retained `tiers/talma_k48/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 102 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`, parent k48 sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`) adds `k49dDigitLoopInfo` and `k49dEmitDigitLoop` for the digGo 8 sequential lanes pointer-carry lowering, `k49rRevLoopInfo` and `k49rEmitRevLoop` for revRange 8-lane byte-swap loop unrolling, and extends the k46 append-copy unroll to 16 byte lanes; the other 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) are byte-identical to `tiers/talma_k48/`. `current/frozen.clif` is 1535983 bytes sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641` from parent seed `tiers/talma_k48/frozen.clif` (1478585 bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`); the immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_combined_lowering.py` emitting `K49 T-W3 COMBINED-LOWERING OK`, adds `B-COMBINED-LOWERING`, adds `K49a`, retires `K48a` one-to-one with replacement `K49a` (and preserves `K47a` ledger), keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `B-DIGIT-APPEND-LOWERING`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

Phase 1 selected the combined T-W3 digit-conversion and append-copy lowering at the 6% threshold: json_filter CLIF bytes moved from 33,228 to 38,712 (delta 5,484; digGo 678 to 2,571, appStr 2,186 to 4,087, revRange 821 to 2,511), and host .text bytes moved from 6,567 to 7,575 (delta 1,008). Candidate 1 combined digGo plus appStr moved matched N=9 json_filter from 0.104724 s parent to 0.099709 s variant (-4.79%), instructions:u 2,759,784,620 to 2,672,357,180, cycles:u 551,562,190 to 522,717,259; candidate 2 added revRange and moved 0.104131 s parent to 0.095428 s variant (-8.36%), cycles median 498,421,988; the landed matched parent/child run moved 0.105498 s parent to 0.095273 s child (-9.69%) with the 6% payoff boundary <= 0.09916812 s, parity exact 9100 8082, 36400 16383, and 145600 39028 at 100000/400000/1600000 records. `T-W3` remains `not met` with `thresholds unchanged`: 0.095273 s is above 0.080 s, T/C-O2 is 1.36x, and T/Rust is 1.92x. Other matched workloads were literal_search 0.138943 s to 0.135792 s, dir_walk 0.011423 s to 0.011356 s, expr_interp 0.087922 s to 0.087720 s, and sort_map 0.193686 s to 0.183559 s, all with byte-equal output and changed compiled CLIF from the digGo lowering.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile 0.217934 s to 0.197631 s (-9.32%), peak RSS 127872 KiB, no non-free metric above 10%, and scaling fixtures within the margin; the same-session k48 parent comparison records 0.198452 s to 0.198313 s (-0.07%). The runner covers positive digGo, appStr, and revRange invariants, k48 parent before-failing evidence, semantic edge probes, fallback guards, three fault compilers, json_filter parity, and a Valgrind `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`; emitted CLIF is target-independent for `linux-glibc-x86_64` and `linux-glibc-aarch64`, and `aarch64 execution is not measured on the x86_64 host`. Instrument limits: single-host process-lifecycle timing and size command; perf excludes kernel time and has no line-level cost; Valgrind cannot assert leak cleanliness; the falsifier is a matched reduction below 6%, output mismatch, semantic failure, another workload target regression, compiler self-compile failure, or fixed-point failure. `OUTCOME T-C3=not met`; `T-C3 is not met`; `no target is marked met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; `no committed workload record rewrite in k49`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k50 STOP record and root-cause analysis

The `talma_k50` tier is the record-only STOP record tier. It rotates `talma_k49` into retained `tiers/talma_k49/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 103 retained tiers), keeps 92 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k49/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k49/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K50a`, retires `K49a` with one-to-one replacement `K50a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k49/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k50`; the `k31 workload record preserved` values and conditions stay unchanged; `no matched parent/child json_filter rerun is recorded in k50`.

Root-cause experiment and STOP record. The rejected k50 implementation from unlanded PR #54 measured matched `json_filter` at 1,600,000 records from k49 parent `0.096175` s to candidate 3 `0.083319` s (`-13.37%`), with byte-equal output `9100 8082`, `36400 16383`, and `145600 39028`; candidate 1 `jNumGo` strength reduction measured `-0.61%` and candidate 2 with the 16-lane `jExpect` measured `-1.05%`; candidate 3 changed json_filter CLIF bytes from `38,712` to `53,486` and host `.text` bytes from `7,575` to `8,879`; matched other workloads were `literal_search` `0.135628` s to `0.134083` s, `dir_walk` `0.011482` s to `0.011441` s, `expr_interp` `0.088207` s to `0.088206` s, and `sort_map` `0.189516` s to `0.186513` s, all byte-equal with identical compiled CLIF and targets met. `T-W3` remains `not met` with `thresholds unchanged`: `0.083319` s is above `0.080` s, T/Rust is `1.68x` above `1.50x`, and T/C-O2 is `1.18x` below `1.25x`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met. The unlanded PR #54 `current/COMPILER_BENCHMARK.md` recorded parent k14 to child self-compile `0.232293` s to `0.209050` s (`-10.01%`), peak RSS `140180` to `133180` KiB, `no non-free metric above 10%`, and `scaling fixtures` within the margin; that cumulative k14 comparison does not discharge the charter's immediate-parent strict requirement. Same-session k49 strict child-below-parent checks failed: three benchmark-protocol runs measured `0.208568` s to `0.208361` s (`-0.10%`), `0.207700` s to `0.208862` s (`+0.56%`), and `0.208040` s to `0.210328` s (`+1.10%`); an interleaved 21-pair direct check measured `0.236475` s to `0.237635` s (`+0.49%`). The performance tier is not accepted or merged while this strict check fails, and `no talma_k50 performance tier landed`.

| variant | seed bytes | delta vs k49 | host `.text` bytes | `.text` delta vs k49 | benchmark protocol parent -> child median | interleaved 3-round deltas | overall interleaved |
|---|---:|---:|---:|---:|---|---|---|
| parent k49 | `1,535,983` | `0` | `323,551` | `0` | baseline | baseline | baseline |
| candidate 1 `jNumGo` only | `1,567,553` | `+31,570` | `332,055` | `+8,504` | `0.204296 -> 0.202712` s (`-0.78%`) | `-0.002%`, `-0.652%`, `-1.099%` | `-0.504%` |
| candidate 2 + 16-lane `jExpect` | `1,567,559` | `+31,576` (`+6` vs candidate 1) | `332,055` | `+8,504` (`+0` vs candidate 1) | `0.201480 -> 0.203102` s (`+0.81%`) | `-0.344%`, `+0.539%`, `-0.621%` | `-0.120%` |
| candidate 3 all three (`jRec`) | `1,599,409` | `+63,426` (`+31,850` vs candidate 2) | `338,983` | `+15,432` (`+6,928` vs candidate 2) | `0.206546 -> 0.208474` s (`+0.93%`) | `+1.676%`, `+1.247%`, `+0.752%` | `+1.146%` |
| compact emit-time `jRec` control | `1,582,591` | `+46,608` (`+15,032` vs candidate 2) | `335,247` | `+11,696` (`+3,192` vs candidate 2) | `0.206850 -> 0.207563` s (`+0.34%`) | `+0.729%`, `+0.716%`, `+0.047%` | `+0.348%` |

The k49 parent compiling each candidate source emits byte-identical compiler-source CLIF to that candidate seed (`cmp` exit 0; seed growth is helper source, not applied rewrites; growth splits `jNumGo +31,570`, `jExpect +6`, `jRec +31,850`). The `jRec` specialization layer adds `31,850` seed bytes and `6,928` host `.text` bytes and produces the `+0.93%` benchmark and `+1.146%` interleaved slowdown; the 16-lane `jExpect` layer adds 6 bytes and 0 `.text` bytes and is near parent at `-0.120%` interleaved; removing `jRec` drops the `json_filter` payoff to about 1%, below 6%; the compact `jRec` control still measures `+0.348%` interleaved because compiler-source codegen stays identical to k49 while the binary carries added helper code. No bounded precondition or emission change keeps the payoff at or above 6% while passing strict child-below-parent. Scope and uncertainty: a differently structured `jRec` implementation or another non-`jRec` combination reaching at least 6% is untested. Conclusion: `no talma_k50 performance tier landed`; compiler source, stdlib, seed, and benchmark corpus are unchanged from k49; `T-W3` remains `not met` with `thresholds unchanged`; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; objective 2 paused at `talma_k43`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k50`; `k31 workload record preserved`.

Human immediate-parent concern and retrospective audit. Committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 `+0.40%` versus k43 with a retrospective 21-pair mixed result of `-0.09%` median delta, `+1.24%` mean pair, and `+0.54%` median pair (noise-level, unproven); k45 and k48 are record-only tiers that derive 0 by copy identity; k46 report `-1.59%` with retrospective median `-0.64%` and mean `-0.95%` negative; k47 report `-0.83%` with retrospective median `+0.89%` and mean `+1.55%` (sign flip; historical single-session result within noise and not robust); k49 report `-0.07%` with retrospective median `-0.54%` and mean `-0.28%` negative; k50 fails the strict check. Retrospective measurement limits: current host and session, both compilers compiling the child source and library, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. The durable immediate-parent policy strengthening and the full audit record are a separate bounded gate and policy charter to be chartered immediately after this k50 STOP record tier and before any further compiler-changing performance tier. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k51 immediate-parent compiler benchmark policy

The `talma_k51` tier is a record-only gate/policy tier: an immediate-parent compiler benchmark policy tier that rotates `talma_k50` into retained `tiers/talma_k50/` (92 files, copy identity 92/92, 92 pinned sha256 rows; 104 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k50/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no live timing run, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k50/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` in copy-identity mode, adds current-tier certification `K51a`, retires `K50a` with one-to-one replacement `K51a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged.

The copy-identity mode records `immediate_parent_tier=talma_k50`, `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, and `current/test/compiler_benchmark_policy.py` verifies the actual byte identity of the 19 compiler sources and `current/frozen.clif` against `tiers/talma_k50/` plus the byte identity of the k14 record. The numeric mode for future compiler-changing tiers requires `current/COMPILER_BENCHMARK_PARENT.md` generated by the unmodified runner `benchmarks/compiler/run.sh --parent-seed tiers/<immediate-parent>/frozen.clif --out current/COMPILER_BENCHMARK_PARENT.md --lib current/lib` and the evidence record in `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` with at least three independent same-session runs, at least 21 alternating interleaved pairs, and a variance/layout note naming seed size delta, compiler `.text` size delta, layout sensitivity, and instrument limits; the policy enforces strict child median below parent, non-free metrics at or below 10%, scaling rows at or below 10%, and rejects a sub-noise or positive result with no waiver. The policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

The historical audit of k44-k49 and k50 records that committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 +0.40% versus k43 with retrospective -0.09% median delta, +1.24% mean pair, and +0.54% median pair (noise-level, unproven); k45 and k48 record-only derived 0 by copy identity; k46 report -1.59% with retrospective -0.64% median and -0.95% mean; k47 report -0.83% with retrospective +0.89% median and +1.55% mean pair (sign flip, within noise, not robust); k49 report -0.07% with retrospective -0.54% median and -0.28% mean; k50 failed strict. Retrospective measurement limits are current host/session, both compilers compiling the child source/lib, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. This policy tier's own immediate-parent delta is derived 0 by copy identity, and the rule applies to all future compiler-changing tiers. The historical audit is recorded without rewriting historical tiers or claiming a tradeoff.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k52 gate-cost reduction

The `talma_k52` tier is a record-only gate-cost tier that rotates `talma_k51` into retained `tiers/talma_k51/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 105 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k51/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k51/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k51/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K52a`, retires `K51a` with one-to-one replacement `K52a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The gate-cost reduction adds bounded background gate-cost groups inside `current/check-step.sh`: the existing loader parallel groups `B-LOADER-PAR-1` and `B-LOADER-PAR-2` run in an isolated background pipeline, and the independent policy suite and lowering runners run in the bounded `K52-BG-SECTIONS` group, replayed at their original gate positions with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths. the record-only timing instrumentation is env-gated by `TALMA_GATE_TIMING_DIR` and writes timestamps only to scratch, with no default output change; no CI workflow, job, command, runner, or timeout changed. The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k51`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers; the policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k53 layout-sensitivity policy tier

The `talma_k53` tier is a record-only layout-policy tier that rotates `talma_k52` into retained `tiers/talma_k52/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 106 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k52/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k52/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k52/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K53a`, retires `K52a` with one-to-one replacement `K53a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k52`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule.

The tier adds the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and the static checker `current/test/layout_policy.py` (emitting `LAYOUT POLICY OK`), selected the layout padding-function insertion mechanism, and records the measured Phase 1 layout evidence. The numeric immediate-parent evidence requires `layout_method=`, `layout_address_shift_bytes=`, `layout_variants=`, `layout_output_equality=`, `layout_instructions_note=`, `layout_wall_spread_percent=`, `layout_cycles_spread_percent=`, `layout_seed_delta_bytes=`, `layout_text_delta_bytes=`, and `layout_instrument_limits=`. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, and the k14 record checks remain unchanged. The layout measurement is report-only evidence outside CI with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k54 record-only STOP tier

The `talma_k54` tier is a record-only STOP tier: the stopped L3 vectorized-fill tier is not accepted and no talma_k54 performance tier landed. It rotates `talma_k53` into retained `tiers/talma_k53/` (95 files, copy identity 95/95, 95 pinned sha256 rows; 107 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k53/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k53/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k53/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K54a`, retires `K53a` with one-to-one replacement `K54a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active. The parked PR #59 (`talma_k54-l3-vector-fill`, head `9f59449c600264a6955093aa78fac698fe623d86`) remains parked draft, unmerged, and is not used; no code from PR #59 is merged, cherry-picked, rebased, or copied.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k53`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule and layout-field validation. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, the k14 record checks, and the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and `current/test/layout_policy.py` remain unchanged, with no live timing in CI. The tier records eight fire-on-fault arms including retired `K53a` rejection labelled `retired_k53a`.

The stopped `talma_k54` L3 vectorized-fill performance candidate was parked as PR #59; the L3 vectorized-fill performance candidate is not accepted under the active immediate-parent and layout-sensitivity policies. The Phase 1 candidate table is:

| candidate | shape | literal_search CLIF / fillGo / .text | compiler .text / seed | fill-only median | matched literal_search 256M N=9 median | parity and probes | targets | Valgrind | outcome |
|---|---|---:|---:|---:|---:|---|---|---|---|---|
| 1 | 16-byte single vector store + scalar tail | 24,794 -> 25,317 (+523) / 706 -> 1,229 (+523) / 4,775 -> 4,871 (+96) | compiler `.text` and new seed not recorded; scratch binary only; seed delta not recorded | 0.057190 -> 0.013753 s (-75.95%) | 0.139529 -> 0.132082 s (-5.34%; ratio 0.9465x); interleaved -6.46% | matched 256M output byte-equal to parent (`cmp` exit 0); full edge/canary/fallback suite not run after payoff rejection | x86_64 scratch assembly recorded; no arm64 claim | not run | rejected: below 10% payoff, layout-sensitive |
| 2 | 32-byte loop, two `store.i8x16` stores, two `vconst.i8x16`, `splat.i8x16` low-byte broadcast, wrapping `iadd.i8x16`, signed `(n-i) >= 32` guard, exact scalar tail | 24,794 -> 25,451 (+657) / 706 -> 1,363 (+657) / 4,775 -> 4,903 (+128) | 325,102 -> 331,038 (+5,936) / seed 1,535,983 -> 1,560,078 (+24,095) | 0.056455 -> 0.011312 s (-79.96%) | 0.140605 -> 0.099504 s (-29.23%; ratio 0.7077x); T/C-O2 1.06x; T/Rust 0.48x | byte-equal output at 16,000,000, 64,000,000 and 256,000,000 bytes; 13 edge cases with canary, unaligned, nonzero index, negative and constant probes passed; fallback `fillOther`/`fullGo` unchanged | x86_64 native and explicit targets accepted; aarch64 assembled in Phase 1 with a scratch arm64-enabled assembler; in-repo x86_64 host contract rejects aarch64 execution with named `host-match-rejected`; no aarch64 execution or performance claim | local five arms `self`/`fixed`/`stdin`/`k9`/`k11` 0 errors from 0 contexts with `--leak-check=no` and `leak_cleanliness=not_asserted`; CI hosts have no Valgrind and exercised named skips | selected and landed on PR branch; acceptance criterion not met under layout rule |

Candidate 2 limitation to record: the fill-only reduction proves the lowering changes executed work, but the charter acceptance criterion applies to the `literal_search` total-wall payoff. The raw -29.23% payoff and the controlled -24.00% comparison do not satisfy the pre-stated layout rule.

Complete observed same-session self-compile trials, all observed same-host N=9 baseline/child self-compile medians from the scratch session, including trials 3 and 6 as positive/failed rows:

| trial | artifact | parent median s | child median s | delta s | relative | row status |
|---:|---|---:|---:|---:|---:|---|
| 1 | initial `COMPILER_BENCHMARK_PARENT.md` | 0.238658 | 0.227361 | -0.011297 | -4.73% | observed, not in passing rows |
| 2 | `cb_run1.md` | 0.205627 | 0.204470 | -0.001157 | -0.56% | observed, not in passing rows |
| 3 | `cb_run2.md` (positive, disclosed) | 0.205012 | 0.206247 | +0.001235 | +0.60% | positive/failed row |
| 4 | `cb_run3.md` | 0.205863 | 0.205815 | -0.000048 | -0.02% | observed, not in passing rows |
| 5 | `cb_new1.md` | 0.206241 | 0.206187 | -0.000054 | -0.03% | observed, not in passing rows |
| 6 | `cb_new2.md` (positive, disclosed) | 0.206502 | 0.209211 | +0.002709 | +1.31% | positive/failed row |
| 7 | `cb_new3.md` | 0.206610 | 0.204416 | -0.002194 | -1.06% | observed, not in passing rows |
| 8 | `cb_new4.md` (recorded row 1) | 0.208520 | 0.207181 | -0.001339 | -0.64% | recorded passing row |
| 9 | `cb_new5.md` (recorded row 2) | 0.206927 | 0.205303 | -0.001624 | -0.78% | recorded passing row |
| 10 | `cb_new6.md` (recorded row 3) | 0.215041 | 0.206500 | -0.008541 | -3.97% | recorded passing row |

The parked PR #59 evidence record retained only trials 8, 9, and 10 as its three passing rows and disclosed trials 3 and 6 as positive noise. The recorded `all_runs_reported=yes` and `sub_noise_or_positive_is_stop=yes` fields were false as written because trials 3 and 6 were excluded from the passing-row set. The passing self-compile improvements range only -0.64% to -3.97%, are sign-inconsistent, and are within measured compiler layout spreads (parent 13.62%, child 18.39% wall); positive same-session trials are present. Under the k53 layout policy this is STOP/sub-noise.

Interleaved pair result recorded in the parked evidence: `pairs=61`, `alternating_order=parent-child`, `parent_median_s=0.223469`, `child_median_s=0.221631`, `parent_mean_s=0.224192`, `child_mean_s=0.222222`, `parent_variance_s2=1.452e-4`, `child_variance_s2=1.393e-4`, `parent_interval_s=0.020000`, `child_interval_s=0.020000`, `median_pair_delta_s=-0.001990`, `child_wins=39/61`, `negative_median_pair_delta=yes`.

Full layout evidence tables. Padding method: padding-function insertion. `instructions:u` is a single perf user-only event; cycles are perf `cycles:u`.

Compiler padding variants (18 run medians: three N=9 runs per padding level):

| pad bytes | parent .text | parent median s | parent instructions:u | parent cycles:u | child .text | child median s | child instructions:u | child cycles:u |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 325,102 | 0.219007 | 3,495,197,105 | 1,036,353,099 | 331,038 | 0.205812 | 3,495,197,100 | 974,544,165 |
| 2 | 325,118 | 0.211557 | 3,495,197,093 | 983,216,529 | 331,054 | 0.202042 | 3,495,197,091 | 970,797,926 |
| 8 | 325,142 | 0.216547 | 3,495,197,107 | 1,001,894,579 | 331,078 | 0.223380 | 3,495,197,128 | 1,091,998,724 |
| 16 | 325,174 | 0.217947 | 3,495,197,117 | 1,094,289,507 | 331,110 | 0.220316 | 3,495,197,124 | 1,169,169,652 |
| 32 | 325,286 | 0.234066 | 3,495,197,134 | 1,117,006,084 | 331,222 | 0.222696 | 3,495,197,115 | 1,057,445,982 |
| 64 | 325,510 | 0.220160 | 3,495,197,099 | 999,556,093 | 331,446 | 0.219562 | 3,495,197,100 | 1,026,140,687 |

Workload `literal_search` padding variants and symbol addresses (`fillGo / matchAt / scanGo / main`):

| pad bytes | parent .text | parent addresses | parent median s | parent cycles:u | child .text | child addresses | child median s | child cycles:u |
|---:|---:|---|---:|---:|---:|---|---:|---:|
| 0 | 4,775 | 0x1400 / 0x1476 / 0x1507 / 0x1ab2 | 0.141880 | 700,216,066 | 4,903 | 0x1400 / 0x14f2 / 0x1583 / 0x1b32 | 0.099877 | 490,528,096 |
| 1 | 4,791 | 0x1410 / 0x1486 / 0x1517 / 0x1ac2 | 0.166349 | 847,768,752 | 4,919 | 0x1410 / 0x1502 / 0x1593 / 0x1b42 | 0.123151 | 623,576,970 |
| 4 | 4,807 | 0x141f / 0x1495 / 0x1526 / 0x1ad2 | 0.170755 | 893,660,135 | 4,935 | 0x1420 / 0x1512 / 0x15a3 / 0x1b52 | 0.130352 | 655,821,108 |
| 8 | 4,831 | 0x1433 / 0x14a9 / 0x153a / 0x1aea | 0.165735 | 847,086,598 | 4,967 | 0x1440 / 0x1532 / 0x15c3 / 0x1b72 | 0.097738 | 473,803,568 |
| 16 | 4,871 | 0x145b / 0x14d1 / 0x1562 / 0x1b12 | 0.171511 | 894,717,237 | 4,999 | 0x1460 / 0x1552 / 0x15e3 / 0x1b92 | 0.130234 | 652,951,128 |
| 64 | 5,111 | 0x154b / 0x15c1 / 0x1652 / 0x1c02 | 0.161840 | 849,914,394 | 5,239 | 0x1550 / 0x1642 / 0x16d3 / 0x1c82 | 0.119578 | 593,268,024 |

Spreads recomputed across all 18 run medians (not the six displayed level medians): compiler parent 13.62% wall and 13.61% cycles, compiler child 18.39% wall and 20.43% cycles; workload parent 23.53% wall and 27.78% cycles, workload child 33.72% wall and 38.42% cycles; compiler instructions range parent 3,495,197,093 to 3,495,197,134, child 3,495,197,091 to 3,495,197,128; workload instructions range parent 4,613,198,295 to 4,613,198,366, child 3,181,198,214 to 3,181,198,273. The parked PR #59 evidence reports a 13.52% parent compiler wall spread; the discrepancy is recorded here and the recomputed 13.62% is used in the durable record with the all-18-medians basis stated.

Controlled slow-`scanGo` comparison: parent padding 16 (`fillGo=0x145b`, `matchAt=0x14d1`, `scanGo=0x1562`, `main=0x1b12`, N=16 median 0.171511 s) versus child padding 4 (`fillGo=0x1420`, `matchAt=0x1512`, `scanGo=0x15a3`, `main=0x1b52`, N=4 median 0.130352 s), ratio 0.130352 / 0.171511 = 0.7599 (-24.00%).

Why the layout criterion is not met: child workload layout spread 33.72% exceeds both the -29.23% raw payoff and the -24.00% controlled comparison; the control used a deliberately slow parent padding variant at a different `scanGo` address (`0x1562` vs `0x15a3`, 65 bytes apart) with `fillGo`, `matchAt`, and `main` also shifted, so it is neither a matched-address nor a bracketed-address comparison; the study's stated falsifier "keep `scanGo` address fixed and remeasure" was not performed. Fill-only -79.96% supports that the lowering reduces executed fill work but does not establish the `literal_search` total-wall payoff under the pre-stated k53 layout rule.

Future L3 protocol requirements: any future L3 attempt needs a separate pre-registered bounded protocol from a clean baseline, not a retroactive rerun or selection of this session:

1. Fixed same-session run count and a pre-stated schedule before any trial is executed.
2. Every same-session trial counted and reported in the primary table, including failures and positive deltas; no exclusion of "exploratory" trials.
3. Pre-stated STOP on any positive or equal child self-compile trial, with no run-until-three-passes behavior.
4. A matched or bracketed layout control that holds or brackets `scanGo`, `matchAt`, `fillGo`, and `main` addresses, and whose result passes the k53 layout rule rather than using an unmatched slow-layout comparison.
5. Separate evaluation of executed-work reduction versus total-wall payoff so fill-only evidence is not substituted for the total-wall acceptance criterion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `T-C4` dropped; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.
