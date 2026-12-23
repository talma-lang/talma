# Pre-application performance milestone progress record

## Summary

This record covers the first bounded performance-improvement increment, `talma_k8`:
in-place compiler buffer and list state cells in `current/lib/cmp/base.talma` with
minimal call-site semantic adjustments. The baseline on `main` is commit
`0cb5ed7fc8173d9a7a61b6e67e2e12114481416e`. The parent compiler is built from
retained `tiers/talma_k7/frozen.clif` (1277522 bytes, sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`); the child
compiler is built from `current/frozen.clif` (1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`).

The change replaces per-push tuple allocation in the buffer and list helpers with
a single three-word raw state cell per buffer or list, updated in place with
`loadI64`/`storeI64`, and adjusts three call sites in `loader.talma` and
`prelude.talma` where the old immutable list value was observed after a push.
No new primitive is added, no workload source changes, and old backing blocks
remain process-lifetime per closed findings `F049` and `F070`.

Target outcomes: `T-C2` (peak RSS) and `T-C5` (requested bytes) are met;
`T-C1` (median wall time) is not met and records remaining gap 0.166012 s above
the 0.550 s goal; `T-C3` (live count) and `T-C4` (free count) are not met and carry
the explicit process-lifetime tradeoff below. No timing value is a CI pass/fail
rule, and no CI job gains a timing assertion.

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
CPU at start). The empty-process floor was 0.001856 s (empty C process, best of
9). Emitted CLIF equality was checked with `cmp` before timing.

Exact commands:

```sh
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k7/frozen.clif --out current/COMPILER_BENCHMARK.md
python3 -B /tmp/k8_parent_selfcompile.py
bash benchmarks/workloads/run.sh --check
python3 -B current/test/dir_walk_extended.py --check
```

The parent full-statistics helper `/tmp/k8_parent_selfcompile.py` has sha256
`f497c18b647578abe560d8728ea16a4d21603ea8707b315fdc31af88bd886dc3`; it is a
scratch script outside the repository that mirrors the runner's caps, warm-up,
N=9 timing, peak-RSS pass, and interposer pass for the parent compiler built
from `tiers/talma_k7/frozen.clif` compiling `current/src/compiler.talma` with
`-I current/lib`. Its quiet check reported `machine quiet at start (no process
above 5% CPU)`.

## Compiler fixed point and source allowlist

`(measured)` The fixed-point chain from parent seed `tiers/talma_k7/frozen.clif`
is `P -> clif_A -> A -> clif_B -> B -> clif_C`. `P` is built from the parent
seed, `A` from `clif_A`, and `B` from `clif_B`; `P`, `A`, and `B` each compile
`current/src/compiler.talma` with `-I current/lib`. All three emits equal
`current/frozen.clif` byte-for-byte: 1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, with
`clif_B == clif_C` (`cmp` exit 0) and `A`/`B` self-emit equal to
`current/frozen.clif`. Falsifier: any `cmp` difference between `clif_B`,
`clif_C`, or `current/frozen.clif`.

Changed compiler source allowlist relative to `tiers/talma_k7/`:

| path | sha256 | role |
|---|---|---|
| `current/lib/cmp/base.talma` | `5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4` | in-place raw state cells for buffer/list helpers |
| `current/lib/cmp/loader.talma` | `2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381` | copy-push for module stack and lexical env snapshots |
| `current/lib/cmp/prelude.talma` | `ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160` | read implicit/explicit alloc flags before prelude merge mutation |

`current/src/compiler.talma` and the other compiler modules are byte-identical
to `tiers/talma_k7/`; the source root keeps sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.

`(measured)` Call-site audit found three snapshot-dependent uses of list pushes:
`mlLoadModule` built the module-cycle stack by pushing onto a list that sibling
loads later observed, and `mlEnvAdd` extended a lexical environment list that
parent expressions observed after a nested let or pattern. `mlPushCopy` in
`loader.talma` copies the small list before the push for those two paths, and
`injectRcPrelude` computes `formsUseImplicitAlloc` and
`formsUseExplicitMalloc` before `mergePreludeForms` appends forms. All other
buffer and list call sites thread the returned value and showed no snapshot
dependence; no other call site changed.

`(measured)` Parent and child compilers emitted byte-identical CLIF for the
committed probe `current/test/k8_compiler_probe.talma` (`cmp` exit 0; 11772
bytes, sha256 `4f1268fc5931f4e77197a81bcc3d0704a143ca6cce800d21ca320b9cb42fac28`),
for all five workload sources (`literal_search`, `dir_walk`, `json_filter`,
`expr_interp`, `sort_map`), and for 18 test-fixture compiles; all comparisons
had zero differences. Because codegen did not change, no workload timing run
was repeated; `bash benchmarks/workloads/run.sh --check` exits 0 with five
workloads at three sizes byte-equal across Talma, C-O0, C-O2, and Rust
(`WORKLOAD BENCHMARK CHECK OK: workloads=5 sizes=3 output=byte-equal no timing
performed no record written`).

## Before and after compiler self-compile measurements

Pre-change k7 baseline values are preserved in `docs/PERFORMANCE_BASELINE.md`:
median 0.765880 s (min 0.715773 s, max 0.766346 s, variance 2.484e-04 s^2),
peak RSS 158624 KiB, interposer malloc/free/live/requested bytes
3849383/55/3849328/119980344, scaling medians single M=250/500/1000
0.016319/0.064004/0.114916 s and modules K=10/20/40 per=25
0.016340/0.032498/0.114684 s.

Same-session parent and child self-compile measurements from
`current/COMPILER_BENCHMARK.md`:

| metric | parent (`tiers/talma_k7/frozen.clif`) | child (`current/frozen.clif`) |
|---|---:|---:|
| median wall time (s) | 0.765946 | 0.716012 |
| minimum wall time (s) | 0.765831 (separate parent run) | 0.715829 |
| maximum wall time (s) | 0.818675 (separate parent run) | 0.716514 |
| population variance (s^2) | 4.575e-04 (separate parent run) | 5.991e-08 |
| peak RSS (KiB) | 156992 | 109680 |
| interposer malloc | 3856972 | 2308582 |
| interposer free | 55 | 55 |
| interposer live | 3856917 | 2308527 |
| interposer requested bytes | 120198960 | 83115760 |
| single M=250 median (s) | 0.016822 | 0.016862 |
| single M=500 median (s) | 0.065361 | 0.065353 |
| single M=1000 median (s) | 0.114838 | 0.115288 |
| modules K=10 per=25 median (s) | 0.016693 | 0.016706 |
| modules K=20 per=25 median (s) | 0.064321 | 0.032480 |
| modules K=40 per=25 median (s) | 0.115197 | 0.114702 |

The separate parent run recorded minimum 0.765831 s, median 0.766223 s, maximum
0.818675 s, population variance 4.575e-04 s^2, peak RSS 157312 KiB, and
interposer 3856972/55/3856917/120198960; its median differs from the
same-invocation parent median 0.765946 s by 0.000277 s. The parent maximum
0.818675 s is one slower run in the N=9 sample and accounts for the parent
variance; the recorded parent-versus-child delta uses the same-invocation
record medians.

Parent-versus-child relative deltas from `current/COMPILER_BENCHMARK.md`:
self-compile median wall time -6.52%, peak RSS -30.14%, malloc -40.15%, free
+0.00%, live -40.15%, requested bytes -30.85%; scaling single M=250 +0.24%,
single M=500 -0.01%, single M=1000 +0.39%, modules K=10 +0.07%, modules K=20
-49.50%, modules K=40 -0.43%. No matched metric increases above the pre-stated
10% margin; the largest relative increase is +0.39% on single M=1000. The
single M=500 and modules K=20 distributions contain values near 0.065 s and
0.032 s; the medians are recorded as measured. Falsifier: any matched metric
relative increase above 10%, or any `cmp` mismatch before timing.

## Target outcomes

Each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.
Target outcomes under the protocol:

| id | metric | pre-change baseline | same-session parent | child | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| T-C1 | self-compile median wall time | 0.765880 s | 0.765946 s | 0.716012 s | at or below 0.550 s | not met | measured median above 0.550 s under the protocol |
| T-C2 | self-compile peak RSS | 158624 KiB | 156992 KiB | 109680 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| T-C3 | self-compile live count | 3849328 | 3856917 | 2308527 | at or below 1000 | not met | measured live count above 1000 under the protocol |
| T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| T-C5 | self-compile requested bytes | 119980344 | 120198960 | 83115760 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C1` remaining gap: child median 0.716012 s is 0.166012 s above the 0.550 s
goal (30.18% above the goal); the change reduces the median by 0.049868 s
(6.51%) against the pre-change baseline and by 0.049934 s (-6.52%) against the
same-session parent. Owner: later compiler allocation and emit phase tier.
Trigger: a measured phase profile that attributes the remaining wall cost, or
a later compiler allocation-reduction increment. Closure criterion: a recorded
self-compile median at or below 0.550 s under the protocol with output equality.
No additional unrelated source change is stacked in this increment.

`T-C3` and `T-C4` tradeoff and remaining gap: the live count falls from 3849328
to 2308527 and the requested bytes fall from 119980344 to 83115760, while the
free count stays 55 because the compiler buffer and list backing blocks remain
process-lifetime by the closed `F049`/`F070` design. In-place state cells remove
1548390 allocations from the same-session parent run, but 2308527 live blocks
remain at exit and no process-lifetime block is freed. Owner: later compiler-buffer release tier or broader compiler ownership/RC tier. Trigger:
named tool compile-memory bound, a measured self-compile peak RSS or live-bytes
increase beyond the recorded bound, or an explicit compiler-buffer release tier.
Closure criterion: after-passing `T-C3` live at or below 1000 and `T-C4` free at
or above 3600000 under the protocol with output equality, recorded with the
release design and `F049`/`F070` reopen evidence. Falsifier: measured live
count above 1000 or free count below 3600000 under the protocol. These targets
are not claimed met, and `F049` and `F070` remain closed and unchanged.

## Probe, helper, and instrument evidence

`(measured)` `current/test/k8_compiler_probe.talma` has expected stdout
`K8 PROBE\n` (9 bytes) and exit 0. Parent and child compilers emit byte-identical
CLIF (11772 bytes, sha256
`4f1268fc5931f4e77197a81bcc3d0704a143ca6cce800d21ca320b9cb42fac28`); assembled
and linked probe binaries exit 0 and print the expected 9 bytes. Under the
`LD_PRELOAD` interposer compiling the probe, parent allocation counts are
malloc 31434, free 1, live 31433, requested bytes 980624; child counts are
malloc 17881, free 1, live 17880, requested bytes 655216. Child malloc count is
lower than parent (17881 < 31434); falsifier: child malloc count at or above
parent for the same probe and flags.

`(measured)` Valgrind 3.28.1 on the compiled probe program runs with
`--leak-check=full --error-exitcode=99` and exits 0 with
`ERROR SUMMARY: 0 errors from 0 contexts`, `in use at exit: 0 bytes in 0
blocks`, and `total heap usage: 2 allocs, 2 frees, 53 bytes allocated`.
Compiler-binary Valgrind host skip: `--leak-check=no` on the parent and child
compilers compiling the probe reports identical output and 51 errors from 12
contexts in both binaries (invalid reads of size 8 in the pre-existing
`borrow`/`elab` field-read path, measured identically on the parent compiler);
the compiler binary also retains process-lifetime buffers (`F049`/`F070`), so
compiler-binary invalid-access-only and leak-clean Valgrind arms are a named
host skip for this increment, while the compiled probe program arm is clean.

`(measured)` Committed helper `current/test/dir_walk_extended.py` (sha256
`bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167`) implements
the pre-stated extended `dir_walk` protocol: it generates
`a{i % 3}/b{(i // 3) % 4}/c{(i // 12) % 2}/f{i:05d}.bin` with size
`1 + ((i * 37 + 11) % 97)` bytes and byte `j` equal to `((j * 37) + 11) & 255`
for 0..16383 outside timing, builds the compiler and peers with `gcc -O0`,
`gcc -O2`, and `rustc -O`, applies 32 GB vmem and 60 s run caps, quiet check,
empty-process floor, N=21 with one warm-up, min/median/max/population variance,
and output equality with `cmp` before timing against expected output
`16384 40 802777`, with a `--check` mode that performs no timing or record
write. Local `--check` printed `DIR WALK EXTENDED CHECK OK: 16384 files output
'16384 40 802777' talma/c0/c2/rust byte-equal no timing performed no record
written`. The helper is statically syntax-checked in `K8c` and `K8d`; no timing
run of it occurs in CI, and no extended `dir_walk` timing measurement is added
in this increment.

## Fire-on-fault and gate evidence

Policy and gate coverage is static and deterministic except for the K8c fault
compiler builds, which compile and link before their assertions are judged.
`K8a` checks rotation and pins (45/45 copy identity and 45 pinned
`tiers/talma_k7/` hashes, file-count pins h1 27 / h2 28 / h3 29 / k1 30 / k2 35 /
k3 39 / k4 40 / k5 42 / k6 44 / k7 45), the exact 47-file current list, new
child seed size and sha256, changed compiler source allowlist, `clif_B ==
clif_C`, and self-emit equality, with five fire-on-fault arms (extra current
file, missing current file, changed seed byte, unexpected changed compiler
source, retained k7 pin drift). `K8b` checks compiler benchmark policy positive,
a before-failing baseline tree, and nine fire-on-fault arms (parent seed file,
parent hash in record, record row, delta row, source hash in record, changed
source file, frozen baseline, timing threshold injection, parent-equals-child).
`K8c` checks parent/child probe CLIF equality, probe output, interposer
allocation reduction child < parent, before-failing parent-as-child assertion,
Valgrind clean compiled probe, and two fault compilers built and run from
mutated helper source: a reverted old buffer/list helper whose allocation
regression assertion fails, and a corrupted length update whose CLIF/output
compile correctness assertion fails. `K8d` checks findings, docs, root hygiene
`tiers=62 arcs=5`, milestone policy with this progress record, and eight
fire-on-fault arms (wrong `F079` status, mutated progress value, mutated target
outcome, mutated after-baseline value, forbidden role token in a new doc, stale
token in a docs-policy doc, mutated root layout token, mutated frozen record
pin). The docs-policy live scan includes `docs/PERFORMANCE_MILESTONE.md`,
`docs/PERFORMANCE_BASELINE.md`, and this record.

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

## Remaining gaps and next step

The bounded increment meets `T-C2` and `T-C5`, misses `T-C1` by 0.166012 s, and
records the unmet `T-C3`/`T-C4` process-lifetime tradeoff. Next work is a bounded
compiler allocation and emit phase increment driven by a measured phase profile,
or a separate compiler-buffer release design that reopens `F049`/`F070` with
its recorded evidence; this increment adds no unrelated change.

## Non-claims

No timing value in this record is a shared-CI pass/fail rule and no CI job
gains a timing assertion. No timing threshold is asserted. The increment adds
no new primitive; no workload-source change or phase-2 tool claim is made. No performance claim is made beyond these
measured single-host, single-session conditions and instrument limits. No
frozen record or finding row is changed, and no claim is made that the
pre-application milestone as a whole is complete.
