# Pre-application performance milestone progress record

## Summary

This record covers the `talma_k10` bounded stdlib `dir_walk`
direct-load/store optimization increment, preserving the `talma_k9` and
`talma_k8` history below. The baseline on `main` is commit
`459a619c32fdbaac05dbba304fa39a6b7ac9065e`. The parent compiler is built from
retained `tiers/talma_k9/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`); the
child compiler is built from `current/frozen.clif`, which is byte-identical to
the parent seed (1281727 bytes, same sha256).

The retained baseline tree has 48 files with copy identity 48/48 against
`tiers/talma_k9/`; the new current tree has 49 files and `tiers/` has 64
previous retained tiers. The bounded change edits only three live stdlib modules:
`stdlib/lib/std/dir.talma` removes the per-byte `dirByteAt` helper calls from
`dirHasNul`, `dirCopyPath`, `dirNameLen`, and `dirCopyName`;
`stdlib/lib/std/path.talma` removes the per-byte `pathByteAt` helper calls
from `pathHasNul`, `pathCopyRange`, `pathStripTrailSlash`,
`pathSegStartBack`, `pathSegIsDot`, `pathSegIsDotDot`, `pathLastSlash`,
`pathJoin`, and `pathNormalize`; and `stdlib/lib/std/stat.talma` removes the
per-byte `statByteAt` helper calls from `statHasNul` and `statCopyPath`. Each
loop uses direct `(loadI8 (iadd ...))`/`storeI8` expressions with the same
bounds, NUL, capacity, error-code, scratch-size, export, signature, and
one-cell 48-byte `Stat` behavior. No compiler source, seed, workload source,
or CI timing assertion changes.

Target outcomes: `T-W2`, `T-D1`, and `T-D2` met; `T-D3` not met because the
N=21 Talma median 0.016682 s is 9.01x the N=21 empty-process floor median
0.001851 s, below the 10x floor-separation goal. No timing value is a CI
pass/fail rule and no CI job gains a timing assertion.

## Conditions and commands

Measurements use the workload protocol in `docs/PERFORMANCE_MILESTONE.md`:
host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Solus 4.9 Serenity, gcc `(Solus) 15.2.1
20260604`, rustc `1.99.1 (58cf8f9c3 2026-10-13)`, Python `3.14.11`,
assembler `assembler/target/release/talma_assembler`, caps 32 GB vmem and 60 s
per run, 4 GB vmem compile cap, one warm-up, N=9 for `dir_walk`, N=21 for the
extended `dir_walk`, output equality with `cmp` before timing, and a quiet
host check. The quiet checks passed before every run (`machine quiet at start
(no process above 5% CPU)`).

Exact commands:

```sh
bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload dir_walk --out /tmp/k10_before_dirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k10_before_extdirwalk.md
bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload dir_walk --out /tmp/k10_after_dirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k10_after_extdirwalk.md
bash benchmarks/workloads/run.sh --check
bash benchmarks/compiler/run.sh --check
```

## Compiler fixed point and source allowlist

`(measured)` The nineteen compiler sources (`current/src/compiler.talma` plus
eighteen `current/lib/cmp/*.talma`) and `current/frozen.clif` are
byte-identical to `tiers/talma_k9/` (copy identity 20/20, seed delta 0). The
fixed-point chain `clif_A == clif_B == clif_C == current/frozen.clif` has `cmp`
exit 0 for every comparison; `current/frozen.clif` is 1281727 bytes with
sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`.
Falsifier: any `cmp` difference between the compiler sources, seeds, or
emitted CLIF.

Changed stdlib allowlist relative to baseline `main`
`459a619c32fdbaac05dbba304fa39a6b7ac9065e`:

| path | baseline sha256 | new sha256 |
|---|---|---|
| `stdlib/lib/std/dir.talma` | `0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553` | `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0` |
| `stdlib/lib/std/path.talma` | `8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667` | `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e` |
| `stdlib/lib/std/stat.talma` | `8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392` | `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd` |

The other five stdlib modules stay byte-identical to baseline:
`args.talma` `fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8`,
`bytes.talma` `23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d`,
`env.talma` `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`,
`io.talma` `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`,
`sys.talma` `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`.
`M3c`, `M6c`, and `M7c` contracts remain active: `std/path` has no `use`,
`extern`, `data`, `malloc`, or `free` declarations; `std/stat` keeps exports
`Stat statPath lstatPath statIsDir statIsReg statIsLink`, externs `malloc`,
`stat`, `lstat`, one `Stat` data with `MkStat`, and scratch buffers 4096 and
144 bytes; `std/dir` keeps exports `dirOpen dirNextInto dirClose`, externs
`opendir`, `readdir`, `closedir`, `__errno_location`, and one 4096-byte
scratch buffer. Falsifier: any other module hash changes or any contract check
fails.

## Before and after compiler self-compile measurements

`(derived)` Compiler source and seed are byte-identical to `tiers/talma_k9/`
(20/20 copy identity, seed delta 0), so the parent-versus-child compiler
benchmark delta is 0 and no compiler benchmark timing rerun is needed.
Falsifier: any compiler source or seed byte difference, any emitted CLIF sha
difference, or any measured matched-metric delta above 0. The k9 compiler
self-compile record is preserved in the `talma_k9` history below: median
0.214759 s, peak RSS 110696 KiB, interposer
2320927/55/2320872/83488752, `T-C1`, `T-C2`, `T-C5` met and `T-C3`/`T-C4` not
met under the unchanged `F049`/`F070` tradeoff. `bash
benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal to
the seed and fixture two-run equality.

## Target outcomes

Each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.032215 s, C-O2 0.016098 s, Rust 0.016100 s, T/C-O2 2.00x, T/Rust 2.00x | 0.016018 s, C-O2 0.016028 s, Rust 0.016090 s, T/C-O2 1.00x, T/Rust 1.00x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.032218 s | 0.016682 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 2.01x, T/Rust 2.00x | T/C-O2 1.05x, T/Rust 1.05x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 17.85x floor median (0.032218 s / 0.001805 s) | 9.01x floor median (0.016682 s / 0.001851 s) | Talma N=21 median at least 10x the N=21 empty-process floor | not met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

`(measured)` Full N=9 before/after values: at 16384 files Talma median
0.032215 s before and 0.016018 s after, C-O2 0.016098 s to 0.016028 s, Rust
0.016100 s to 0.016090 s, peak RSS 16304 to 16456 KiB, floor 0.001811 s to
0.001783 s, output `16384 40 802777`; at 4096 files Talma 0.007969 s to
0.003874 s with output `4096 40 200677`; at 1024 files Talma 0.003875 s to
0.001889 s with output `1024 40 50200`. Full N=21 before/after values at
16384 files: C-O0 median 0.016084 s before and 0.016363 s after, C-O2
0.016052 s before and 0.015843 s after, Rust 0.016086 s before and 0.015900 s
after, Talma peak RSS 15736 to 15540 KiB, output `16384 40 802777` with `cmp`
exit 0. The recorded k7 N=21 baseline was Talma median 0.020448 s, C-O0
0.011302 s, C-O2 0.010797 s, Rust 0.012367 s with floor separation 26.37x.

`T-D3` remaining gap and ownership: N=21 median 0.016682 s is 9.01x floor
median 0.001851 s (9.23x floor min 0.001807 s), below the 10x goal boundary
0.018510 s; gap 0.001828 s. This is a floor-separation guard made tight by the
speedup toward peer time, not a regression; owner later workload/instrument
tier; trigger floor-separation re-evaluation or a larger-size `dir_walk`
protocol; closure criterion measured N=21 median at or above 10x floor with
output equality; falsifier measured N=21 median below 10x the N=21
empty-process floor under the protocol. `T-D3` is not claimed met.

## Probe, helper, and instrument evidence

`(measured)` `current/test/k10_dir_walk_probe.talma` (sha256
`6cd80047707fcabd0d5cb455c6c304725e61344e1d89aee09bf1f66fa9854aa4`) has
expected stdout `K10 PROBE\n` (10 bytes) and exit 0. It exercises `pathJoin`
normal, trailing-slash, absolute-b, empty, cap-failure, negative-length, and
embedded-NUL cases; `pathNormalize`, `pathBase`, `pathDir`, and
`pathToCString` boundary cases; `statPath` on a missing path and an
embedded-NUL path returning status `-1`; and `dirOpen`/`dirNextInto`/
`dirClose` invalid-handle, embedded-NUL, and capacity cases. Compiled CLIF is
97489 bytes sha256
`8f7987af13e5593f3a10a447931e9dd87a3c138b366b2e1eaeab34354ae1c417`; the
compiled program exits 0 with the expected 10 bytes; Valgrind 3.28.1 reports
`ERROR SUMMARY: 0 errors from 0 contexts` with 4 allocs and 4 frees (192
bytes); interposer compile counts are 162802/1/162801/5800152. The
compiler-binary Valgrind host skip names the unchanged pre-existing compiler
field-read pattern and `F049`/`F070` process-lifetime buffers while the
compiled probe arm is clean.

`(measured)` `K10b` compiles `benchmarks/workloads/dir_walk/dir_walk.talma`
and the k10 probe with the current compiler and current stdlib and checks 13
hot functions (`dirHasNul`, `dirCopyPath`, `dirNameLen`, `dirCopyName`,
`statHasNul`, `statCopyPath`, `pathHasNul`, `pathCopyRange`,
`pathStripTrailSlash`, `pathSegStartBack`, `pathSegIsDot`, `pathSegIsDotDot`,
`pathLastSlash`) for direct `load.i8`/`store.i8` and no call instructions; no
`pathByteAt`, `statByteAt`, or `dirByteAt` function or symbol is emitted. A
scratch baseline-style helper-call stdlib and a scratch single reverted loop
both compile and are rejected. `(measured)` `K10c` builds two fault stdlibs
(corrupted `pathCopyRange` destination offset and dropped `dirOpen` NUL
check); both compile, link, and run the probe and fail its expected
output/exit. `current/test/dir_walk_extended.py` is statically syntax-checked
in K10c/K10d without a timing run in CI; `bash benchmarks/workloads/run.sh
--check` exits 0 with five workloads at three sizes byte-equal.

## Fire-on-fault and gate evidence

K10a checks rotation and pins (`tiers/talma_k9/` 48/48 copy identity, 48
pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 /
k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48), the exact 49-file
current list, current seed size/hash, compiler source and seed identity to
`tiers/talma_k9/` 20/20, the stdlib allowlist pins (three changed modules with
new hashes and five unchanged baseline hashes; changed files differ from
baseline), fixed point `clif_A == clif_B == clif_C == current/frozen.clif`,
and `bash benchmarks/workloads/run.sh --check`, with six fire-on-fault arms
(extra current file, missing current file, changed compiler source, changed
seed, unexpected stdlib change including `env.talma` and extra module,
retained k9 pin drift). K10b checks the structural direct-load/store guard
positive on dir_walk and the probe, a before-failing baseline-style
helper-call stdlib compiled before rejection, and a fire-on-fault single
reverted loop compiled before rejection. K10c checks k10 probe
compile/output/exit, interposer counts, compiled-probe Valgrind, the named
compiler-binary host skip, `dir_walk` outputs `1024 40 50200` and
`16384 40 802777`, and two fault stdlibs compiled, linked, run, and rejected.
K10d checks findings/docs/root/milestone/progress/workload policies positive
with `rows=79 sources=prereqs=51,compiler=25,closure=3`, `tiers=64 arcs=5`,
and `k9_pins=48`, and eight fire-on-fault arms (wrong `F079` status, mutated
progress value, mutated target outcome, mutated baseline value, forbidden
role token, stale token, mutated frozen record pin, root layout token).
Recorded adaptations: current file count 48 -> 49 in K2a through K10a and
exact lists in K7a/K8a/K9a/K10a add `test/k10_dir_walk_probe.talma`;
root-hygiene tier count 63 -> 64 in K2f/K3f/K4d/K5c/K6d/K7d/K8d/K9d/K10d;
current-tier aliases `talma_k9` -> `talma_k10`; parent seed
`tiers/talma_k9/frozen.clif`; old stdlib hash checks in 24 inherited blocks
plus the O3A old-root block updated to the three new pinned hashes while the
five unchanged module hashes stay baseline; R1/R2/R10 old-root manifest checks
and R10/X/L/D closure validator invocations use scratch copies of the frozen
R1 manifest and R10 closure record with only the three updated stdlib hashes
substituted while the frozen manifest, closure record, and R10_HASHES pins
stay byte-identical; and `M3b` path fault seds adapted to direct-load
expressions with the same assertions. `(measured)` Local final gate:
`/usr/bin/time -p bash current/check-step.sh` exits 0 with final line
`all checks passed (.clif size: 1281727 bytes)` and `real 264.49` s against the
recorded k9 local `260.01` s (+4.48 s, at or below the 30 s local addition
target); `bash current/check-docs.sh` exits 0 and reports `real 0.32` s.
`bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal
to seed and fixture two-run equality; `bash benchmarks/workloads/run.sh
--check` exits 0 with `workloads=5 sizes=3 output=byte-equal no timing
performed no record written`. `(derived)` Projection from observed post-merge
main merge `check` 485 s (05:35:27Z–05:43:32Z) plus the 4.48 s local addition
is 489.48 s, below the 13-minute (780 s) projected target and the 16-minute
(960 s) 80% ceiling; `platform-arm64` 107 s (05:35:26Z–05:37:13Z) plus under
one second of static docs work stays far below the 12-minute (720 s) ceiling;
the docs-only ledger fast path stays at 7 s check and 6 s platform-arm64. No
CI job gains a timing assertion.

## Remaining gaps and next step

`T-D3` remains not met for the recorded floor-separation guard with gap
0.001828 s to 10x floor median; owner later workload/instrument tier, trigger
floor-separation re-evaluation or a larger-size `dir_walk` protocol. `T-W2`,
`T-D1`, and `T-D2` are met. No new primitive, compiler pass, workload source,
or CI timing assertion is added. `docs/FINDINGS.md` stays unchanged at
`rows=79` and `closure=3`; `F079` stays open and the seven `talma_k6` rows
stay resolved with unchanged carried dispositions. Frozen records stay
unchanged with sha256: `arcs/closure/ARC-PROPOSAL.md`
`3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35`,
`arcs/closure/ARC-AMENDMENT.md`
`8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8`,
`benchmarks/workloads/RESULTS.md`
`10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e`,
`benchmarks/workloads/dir_walk/dir_walk.talma`
`03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7`, and
`benchmarks/compiler/RESULTS.md`
`4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b`.

## Non-claims

No timing threshold is asserted and no CI job gains a timing assertion. No
timing value in this record is a shared-CI pass/fail rule. The increment adds
no new primitive, compiler pass, workload source, or library module, and makes
no performance claim beyond these measured single-host, single-session
conditions and instrument limits. No frozen record or finding row is changed.

## talma_k9 history

### talma_k9 summary

This record covers the `talma_k9` bounded compiler hot-accessor and call-overhead
reduction increment, preserving the `talma_k8` history below. The baseline on
`main` is commit `f18a2f7d55120df8db69815e7fc100cdcaa9dfee`. The parent
compiler is built from retained `tiers/talma_k8/frozen.clif` (1278610 bytes,
sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`); the child
compiler is built from `current/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`).

The bounded change is compiler-internal helper and call-site simplification in
four allowed modules: `current/lib/cmp/base.talma` makes `listGet` a direct
load through the three-word raw list state cell, adds a first-byte mismatch
fast path to `sliceEq`, and adds a length check before dereference plus a
first-byte mismatch fast path to `sliceEqCstr`; `current/lib/cmp/types.talma`
reads `tagOf` and payload-slot fields directly for the final A4 layout and
inlines the hot linear-table lookup loops (`fnFindGo`, `dataFindGo`, `vtFindGo`,
`vtFindParentGo`, `vtFindByTagGo`, and the variant-table scans) with a
length-plus-first-byte filter before `sliceEq`; `current/lib/cmp/borrow.talma`
reads raw borrow-signature entry fields directly in its lookup and fixpoint
summary paths; and `current/lib/cmp/reuse.talma` short-circuits GATE-B so
`gateBHolds` runs only for defns that pass GATE-A instead of eagerly for all
1164 defns under strict `iand`, and reads `DefnEntry` fields directly in the
gate walk. Emitted codegen rules and user-program codegen are unchanged.

Target outcomes: `T-C1` (median wall time), `T-C2` (peak RSS), and `T-C5`
(requested bytes) are met; `T-C3` (live count) and `T-C4` (free count) remain
not met under the unchanged process-lifetime `F049`/`F070` tradeoff. The
bounded increment target at or below `0.620 s` is met. No timing value is a CI
pass/fail rule, and no CI job gains a timing assertion.

### talma_k9 conditions and commands

Measurements use the compiler self-compile protocol in
`docs/PERFORMANCE_MILESTONE.md`: host `hakim-linux`, kernel
`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores,
Solus 4.9 Serenity, gcc `(Solus) 15.2.1 20260604`, rustc `1.99.1
(58cf8f9c3 2026-10-13)`, Python `3.14.11`, assembler
`assembler/target/release/talma_assembler`, caps 4 GB vmem and 60 s per compile,
one warm-up and N=9 timed runs with `python3 time.perf_counter`, separate
`os.fork`/`os.wait4` peak-RSS pass, and separate `LD_PRELOAD` malloc/free
interposer. The quiet check passed before the recorded run (no process above 5%
CPU at start). The empty-process floor was 0.001781 s (empty C process, best of
9). Emitted CLIF equality was checked with `cmp` before timing.

Exact commands:

```sh
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k8/frozen.clif --out current/COMPILER_BENCHMARK.md
python3 -B /tmp/k9_parent_selfcompile.py
bash benchmarks/workloads/run.sh --check
perf record -q -o /tmp/k9_before.data -e cycles:u -F 999 <parent-compiler> -I current/lib current/src/compiler.talma
perf record -q -o /tmp/k9_after.data -e cycles:u -F 999 <child-compiler> -I current/lib current/src/compiler.talma
```

The parent full-statistics helper `/tmp/k9_parent_selfcompile.py` has sha256
`e44d65dddcf23e642ad0566665108ee2195897fcdd00db848ddf08d46e2b06f5`; it is a
scratch script outside the repository that mirrors the runner's caps, warm-up,
N=9 timing, peak-RSS pass, interposer pass, and output equality check for the
parent compiler built from `tiers/talma_k8/frozen.clif` compiling
`current/src/compiler.talma` with `-I current/lib`. Its quiet check reported
`machine quiet at start (no process above 5% CPU)`.

Profile evidence before the change (parent compiler built from
`tiers/talma_k8/frozen.clif`, `perf 7.3.9`, one profiled self-compile, about
`3.20e9` cycles) reported top functions `sliceEq` 19.38%, `listGet` 10.98%,
`bsNl` 9.65%, `gateBInBody` 7.23%, `FnEntryNl` 5.42%, `FnEntryNp` 5.03%,
`memcmp` 4.49%, `bsNp` 4.13%, `gateBInBodyArgs` 3.78%, `listData` 2.91%,
`talmaRcGuard` 2.40%, and `layoutA4` 1.70%. After the change on the child
compiler (about `9.82e8` cycles; same command, flags, and source), the top
functions are `borrowSigFindGo` 12.08%, `listGet` 10.44%, `sliceEq` 9.23%,
`fnFindGo` 8.05%, `memcmp` 5.87%, allocation floor 5.87%, `talmaIncRc` 3.87%,
`sliceEqCstr` 3.78%, `paramEscapesFix` 3.29%, and `bufLen` 2.98%; `gateBInBody`,
`listData`, `bsNp`, `bsNl`, `FnEntryNp`, and `FnEntryNl` leave the top list.
Falsifier for the call-overhead mechanism: if inlining and call-site
simplification did not reduce self-compile cycles or median wall time, the
call-overhead hypothesis is refuted; both the profiled cycle count and median
wall time fell.

### talma_k9 compiler fixed point and source allowlist

`(measured)` The fixed-point chain from parent seed `tiers/talma_k8/frozen.clif`
is `P -> clif_A -> A -> clif_B -> B -> clif_C`. `P` is built from the parent
seed, `A` from `clif_A`, and `B` from `clif_B`; `P`, `A`, and `B` each compile
`current/src/compiler.talma` with `-I current/lib`. All three emits equal
`current/frozen.clif` byte-for-byte: 1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, with
`clif_B == clif_C` (`cmp` exit 0) and `A`/`B` self-emit equal to
`current/frozen.clif`. Falsifier: any `cmp` difference between `clif_A`,
`clif_B`, `clif_C`, or `current/frozen.clif`.

Changed compiler source allowlist relative to `tiers/talma_k8/`:

| path | sha256 | role |
|---|---|---|
| `current/lib/cmp/base.talma` | `d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6` | direct `listGet`; first-byte `sliceEq` and length-checked first-byte `sliceEqCstr`; section 6 comment |
| `current/lib/cmp/borrow.talma` | `afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79` | direct borrow-signature fields in hot lookup and fixpoint paths |
| `current/lib/cmp/reuse.talma` | `daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711` | short-circuit GATE-B and direct `DefnEntry` reads |
| `current/lib/cmp/types.talma` | `26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb` | direct A4 `tagOf`/field reads and hot table lookups |

`current/src/compiler.talma` and the other fourteen compiler modules are
byte-identical to `tiers/talma_k8/`; the source root keeps sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`. The
layout-dependent direct reads assume the stage-3 final A4 read and emit layout;
the K9a gate asserts `layoutA4` returns 1, `readLayout` and `emitLayout` return
`layoutA4`, and `current/lib/cmp/base.talma` keeps the three-word raw state-cell
offsets and the updated section 6 comment.

`(measured)` Parent and child compilers emitted byte-identical CLIF for the
committed probes `current/test/k8_compiler_probe.talma` and
`current/test/k9_compiler_probe.talma`, for all five workload sources
(`literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`), and
for the 18 fixture compiles; all comparisons had zero differences. Because
codegen did not change, no workload timing run was repeated;
`bash benchmarks/workloads/run.sh --check` exits 0 with five workloads at three
sizes byte-equal across Talma, C-O0, C-O2, and Rust (`WORKLOAD BENCHMARK CHECK
OK: workloads=5 sizes=3 output=byte-equal no timing performed no record
written`).

### talma_k9 before and after compiler self-compile measurements

Pre-change k8 recorded values are preserved in the `talma_k8` history section
below and in `docs/PERFORMANCE_BASELINE.md`: median 0.716012 s, peak RSS
109680 KiB, interposer malloc/free/live/requested bytes
2308582/55/2308527/83115760.

Same-session parent and child self-compile measurements from
`current/COMPILER_BENCHMARK.md`:

| metric | parent (`tiers/talma_k8/frozen.clif`) | child (`current/frozen.clif`) |
|---|---:|---:|
| median wall time (s) | 0.615349 | 0.214759 |
| minimum wall time (s) | 0.615028 (separate parent run) | 0.214512 |
| maximum wall time (s) | 0.615267 (separate parent run) | 0.214906 |
| population variance (s^2) | 7.216e-09 (separate parent run) | 1.127e-08 |
| peak RSS (KiB) | 110716 | 110696 |
| interposer malloc | 2320927 | 2320927 |
| interposer free | 55 | 55 |
| interposer live | 2320872 | 2320872 |
| interposer requested bytes | 83488752 | 83488752 |
| single M=250 median (s) | 0.016097 | 0.008018 |
| single M=500 median (s) | 0.032186 | 0.016108 |
| single M=1000 median (s) | 0.114527 | 0.064460 |
| modules K=10 per=25 median (s) | 0.016218 | 0.008065 |
| modules K=20 per=25 median (s) | 0.032292 | 0.016128 |
| modules K=40 per=25 median (s) | 0.114572 | 0.032342 |

The separate parent run recorded minimum 0.615028 s, median 0.615107 s, maximum
0.615267 s, population variance 7.216e-09 s^2, peak RSS 110460 KiB, and
interposer 2320927/55/2320872/83488752; its median differs from the
same-invocation parent median 0.615349 s by 0.000120 s. Parent-versus-child
relative deltas from `current/COMPILER_BENCHMARK.md`: self-compile median wall
time -65.10%, peak RSS +0.00%, malloc +0.00%, free +0.00%, live +0.00%,
requested bytes +0.00%; scaling single M=250 -50.19%, single M=500 -49.95%,
single M=1000 -43.72%, modules K=10 -50.27%, modules K=20 -50.06%, modules K=40
-71.77%. No matched metric increases above the pre-stated 10% margin; the
largest relative increase is +0.00%. The interposer counts are equal for parent
and child because the change adds no allocation; the wall-time reduction is the
measured effect of removing call and accessor overhead. Falsifier: any matched
metric relative increase above 10%, a child median not below the parent, or any
`cmp` mismatch before timing.

### talma_k9 target outcomes

Each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.
Target outcomes under the protocol:

| id | metric | pre-change baseline | same-session parent | child | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| T-C1 | self-compile median wall time | 0.716012 s | 0.615349 s | 0.214759 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| T-C2 | self-compile peak RSS | 109680 KiB | 110716 KiB | 110696 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| T-C3 | self-compile live count | 2308527 | 2320872 | 2320872 | at or below 1000 | not met | measured live count above 1000 under the protocol |
| T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| T-C5 | self-compile requested bytes | 83115760 | 83488752 | 83488752 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C1` bounded target outcome: child median 0.214759 s is at or below the
bounded target 0.620 s and at or below the `T-C1` goal 0.550 s; the measured
reduction is 0.400590 s (-65.10%) against the same-session parent and
0.501253 s (-70.01%) against the recorded k8 median 0.716012 s. Falsifier: a
measured median above the bounded target or `T-C1` goal under the protocol.

`T-C3` and `T-C4` tradeoff and remaining gap: the live count is 2320872 and the
free count is 55 because the compiler buffer and list backing blocks remain
process-lifetime by the closed `F049`/`F070` design; the parent and child
allocation counts are equal because the increment adds no allocation and frees
no process-lifetime block. Owner: later compiler-buffer release tier or broader
compiler ownership/RC tier. Trigger: named tool compile-memory bound, a
measured self-compile peak RSS or live-bytes increase beyond the recorded
bound, or an explicit compiler-buffer release tier. Closure criterion:
after-passing `T-C3` live at or below 1000 and `T-C4` free at or above 3600000
under the protocol with output equality, recorded with the release design and
`F049`/`F070` reopen evidence. Falsifier: measured live count above 1000 or
free count below 3600000 under the protocol. These targets are not claimed met,
and `F049` and `F070` remain closed and unchanged.

### talma_k9 probe, helper, and instrument evidence

`(measured)` `current/test/k9_compiler_probe.talma` (sha256
`175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0`) has
expected stdout `K9 PROBE\n` (9 bytes) and exit 0. Parent and child compilers
emit byte-identical CLIF (29096 bytes, sha256
`d0f9cb1a0bb5f0e5119a42525ebcd66475178d74887f15f79af021d77bf0519b`);
compiled and linked probe binaries exit 0 and print the expected 10 bytes. Under
the `LD_PRELOAD` interposer compiling the probe, parent and child compilation
counts are equal: malloc 55314, free 2, live 55312, requested bytes 1988912;
child is not above parent (equality recorded). Falsifier: child malloc count
above parent for the same probe and flags. Valgrind 3.28.1 on the compiled
probe program runs with `--leak-check=full --error-exitcode=99` and exits 0
with `ERROR SUMMARY: 0 errors from 0 contexts`, `in use at exit: 0 bytes in 0
blocks`, and `total heap usage: 5 allocs, 5 frees, 125 bytes allocated`.
Compiler-binary Valgrind host skip: `--leak-check=no` on the parent and child
compilers compiling the K9 probe reports identical output and `133 errors from
17 contexts` in both binaries (pre-existing invalid reads in the compiler
field-read paths, measured identically on the parent compiler); the compiler
binary also retains process-lifetime buffers (`F049`/`F070`), so
compiler-binary invalid-access-only and leak-clean Valgrind arms are a named
host skip for this increment, while the compiled probe program arm is clean.

`(measured)` The committed helper `current/test/dir_walk_extended.py` (sha256
`bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167`) remains
statically syntax-checked in K9c and K9d; no timing run occurs in CI, and
`N=21` output `16384 40 802777` remains recorded in the k8 history.

### talma_k9 fire-on-fault and gate evidence

K9a checks rotation and pins (`tiers/talma_k8/` 47/47 copy identity and 47
pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3
39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47), the exact 48-file current list,
the new child seed size and sha256, the four-module changed source allowlist
with pinned hashes and all other sources unchanged, the layout assertion, fixed
point, parent/child emitted CLIF parity for 25 cases (two probes, five workload
sources, and 18 fixtures), with five fire-on-fault arms (extra current file,
missing current file, changed seed byte, unexpected changed source such as
`emit.talma`, retained k8 pin drift). K9b checks compiler benchmark policy
positive, a before-failing k8-like baseline tree, the 10% parent-versus-child
margin, and 11 fire-on-fault arms (parent seed file, parent hash in record,
record row, delta row, record source hash, changed source outside the
allowlist, unchanged allowed source, frozen baseline, timing threshold
injection, parent-equals-child, margin regression). K9c checks K9 probe
parent/child CLIF equality, compile/run output and exit, interposer counts not
above parent with equality recorded, before-failing parent-as-child assertion,
Valgrind clean compiled probe, compiler-binary host skip, and two fault
compilers actually compiled, assembled, linked, and run: a corrupted inlined
accessor offset fails probe correctness, and a tree reverting the four sources
to `tiers/talma_k8/` emits the parent seed and is rejected by the
seed/fixed-point/allowlist assertion. K9d checks findings, docs, root hygiene
`tiers=63 arcs=5`, milestone policy with this progress record, and eight
fire-on-fault arms (wrong `F079` status, mutated progress value, mutated target
outcome, mutated after-baseline value, forbidden role token, stale token,
mutated frozen record pin, root layout token).

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1281727 bytes)` and
`real 260.01` s against the recorded k8 local `292.26` s (-32.25 s; at most
30 s addition satisfied); `bash current/check-docs.sh` reports `real 0.31` s.
`bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal
to the seed and fixture two-run equality; `bash benchmarks/workloads/run.sh
--check` exits 0 with `workloads=5 sizes=3 output=byte-equal no timing
performed no record written`. `(derived)` Projection from observed post-merge
`check` 719 s plus the bounded static gate addition stays below the 13-minute
(780 s) projected target and the 16-minute (960 s) 80% ceiling;
`platform-arm64` observed 71 s plus under two seconds of static work stays
below the 12-minute (720 s) 80% ceiling; no CI job runs a timing assertion.

`docs/FINDINGS.md` stays unchanged at `rows=79` and `closure=3`; `F079` stays
open; the seven `talma_k6` rows stay resolved with unchanged carried
dispositions; `F049` and `F070` stay closed and unchanged. Frozen records stay
unchanged with sha256: `arcs/closure/ARC-PROPOSAL.md`
`3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35`,
`arcs/closure/ARC-AMENDMENT.md`
`8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8`,
`benchmarks/workloads/RESULTS.md`
`10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e`,
`benchmarks/workloads/dir_walk/dir_walk.talma`
`03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7`, and
`benchmarks/compiler/RESULTS.md`
`4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b`.

### talma_k8 history

The previous bounded increment, `talma_k8`, used baseline commit
`0cb5ed7fc8173d9a7a61b6e67e2e12114481416e`, parent seed
`tiers/talma_k7/frozen.clif` (1277522 bytes, sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), and child
seed `current/frozen.clif` (1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`). Its
changed compiler source allowlist was `current/lib/cmp/base.talma` sha256
`5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4`,
`current/lib/cmp/loader.talma` sha256
`2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381`, and
`current/lib/cmp/prelude.talma` sha256
`ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160`; the
source root kept sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`. The
recorded k7 pre-change baseline was median 0.765880 s (parent live 3849328),
same-session parent median 0.765946 s, child median 0.716012 s (min 0.715829 s, max 0.716514 s,
variance 5.991e-08 s^2), peak RSS 109680 KiB, interposer
2308582/55/2308527/83115760. `T-C1` was not met by 0.166012 s against `0.550`
s; `T-C2` met at 109680 KiB against 140000 KiB; `T-C5` met at 83115760 bytes
against 100000000 bytes; `T-C3` live 2308527 and `T-C4` free 55 were not met
under the process-lifetime `F049`/`F070` tradeoff (live at or below 1000, free
at or above 3600000). The k8 probe `current/test/k8_compiler_probe.talma` had
expected stdout `K8 PROBE\n` and CLIF sha256
`4f1268fc5931f4e77197a81bcc3d0704a143ca6cce800d21ca320b9cb42fac28`; interposer
compile counts were malloc 31434, free 1, live 31433, requested bytes 980624
(parent) and malloc 17881, free 1, live 17880, requested bytes 655216 (child);
compiled-probe Valgrind was `ERROR SUMMARY: 0 errors`; the compiler-binary
host skip reported `51 errors from 12 contexts`; `workloads=5 sizes=3` output
was byte-equal; gate arms were `K8a`, `K8b`, `K8c`, `K8d`; `N=21` extended
`dir_walk` output was `16384 40 802777`.

### talma_k9 remaining gaps and next step

The bounded increment meets `T-C1`, `T-C2`, and `T-C5`, meets the bounded
median target at or below 0.620 s, and records the unchanged unmet
`T-C3`/`T-C4` process-lifetime tradeoff. No new primitive, workload source,
codegen rule, or CI timing assertion is added. The next step is a separate
compiler-buffer release design that reopens `F049`/`F070` with recorded
evidence, or a bounded phase measurement for the remaining lexer/parser/emit
costs.

### talma_k9 non-claims

No timing value in this record is a shared-CI pass/fail rule and no CI job
gains a timing assertion. No timing threshold is asserted. The increment adds
no new primitive; no workload-source change or phase-2 tool claim is made. No
performance claim is made beyond these measured single-host, single-session
conditions and instrument limits. No frozen record or finding row is changed,
and no claim is made that the pre-application milestone as a whole is
complete.
