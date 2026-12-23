# Pre-application performance milestone progress record

## Summary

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

## Conditions and commands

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

## Compiler fixed point and source allowlist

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

## Before and after compiler self-compile measurements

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

## Target outcomes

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

## Probe, helper, and instrument evidence

`(measured)` `current/test/k9_compiler_probe.talma` (sha256
`175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0`) has
expected stdout `K9 PROBE\n` (9 bytes) and exit 0. Parent and child compilers
emit byte-identical CLIF (29096 bytes, sha256
`d0f9cb1a0bb5f0e5119a42525ebcd66475178d74887f15f79af021d77bf0519b`);
compiled and linked probe binaries exit 0 and print the expected 9 bytes. Under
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

## Fire-on-fault and gate evidence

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

## talma_k8 history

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

## Remaining gaps and next step

The bounded increment meets `T-C1`, `T-C2`, and `T-C5`, meets the bounded
median target at or below 0.620 s, and records the unchanged unmet
`T-C3`/`T-C4` process-lifetime tradeoff. No new primitive, workload source,
codegen rule, or CI timing assertion is added. The next step is a separate
compiler-buffer release design that reopens `F049`/`F070` with recorded
evidence, or a bounded phase measurement for the remaining lexer/parser/emit
costs.

## Non-claims

No timing value in this record is a shared-CI pass/fail rule and no CI job
gains a timing assertion. No timing threshold is asserted. The increment adds
no new primitive; no workload-source change or phase-2 tool claim is made. No
performance claim is made beyond these measured single-host, single-session
conditions and instrument limits. No frozen record or finding row is changed,
and no claim is made that the pre-application milestone as a whole is
complete.
