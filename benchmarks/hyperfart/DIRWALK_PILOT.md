# Hyperfart dir_walk wall and peak RSS pilot

Status: pilot record for the extended `dir_walk` protocol. It adds no timing
threshold, no CI timing assertion, and no runner replacement; `current/`,
`tiers/`, policies, baselines, and the hyperfart and Fungal repositories are
unchanged.

## Provenance and conditions

- base commit: `3759281033d6fb1fc071036cac7466a8da37f462` on branch `bench/hyperfart-dirwalk-pilot`
- host: `hakim-linux`, kernel `Linux 7.3.8-378.current`, cpu `AMD Ryzen 9 9950X3D 16-Core Processor`, cores 32, distro `Solus 4.9 Serenity`
- python `3.14.11`, gcc `gcc (Solus) 15.2.1 20260604`, rustc `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, cc `cc (Solus) 15.2.1 20260604`
- tools: `prlimit from util-linux 2.42.4`
- hyperfart: path `/home/hakim/Projects/ai/vibe/hyperfart/bin/hyperfart`, version `hyperfart 0.1.0`, size 390192 B, sha256 `66b3a36ab7f9c9b738ac7f7f056f96e05739d747f2709937239ce1ae53c6c1ba`
- hyperfart provenance check: path, version, size, and sha256 recorded from the binary used
- seed: `current/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`)
- dir_walk Talma source: `benchmarks/workloads/dir_walk/dir_walk.talma`, sha256 `03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7`; C source sha256 `ed74f71ee4537ed5aeb66c057c260832f2e708b0ab2b7ee535c658d957e2c8f2`; Rust source sha256 `29974c91ad83761137ed7c2354f613e9bb429606102b9a42503d9d43ccf21fc4`
- emitted dir_walk CLIF: 65593 bytes, sha256 `0cc99241f5ba5f60640d0b6a19e7d24f233594763df613e4bf585c656af30b27`
- files 16384, N=21, warm-up 1, expected output `16384 40 802777`
- caps: `RLIMIT_AS=32000000000` bytes and `RLIMIT_CPU=60` s per run; compile cap `RLIMIT_AS=4000000000` bytes and `60` s wall
- peer flags: `gcc -O0`, `gcc -O2`, `rustc -O`; Talma compiled by the seed-built compiler with `-I stdlib/lib`
- quiet check: machine quiet at start (no process above 5% CPU)
- pre-timing output equality: `talma`, `c0`, `c2`, `rust` raw stdout is byte-equal with `cmp` exit 0 and equals `'16384 40 802777'`; checked before timing
- fixed measurement order: for each impl in `talma, c0, c2, rust, noop`: Python `measure_times` then Python `peak_rss_kib` then one hyperfart invocation
- session window (UTC): `2026-12-23T21:08:32Z` to `2026-12-23T21:08:34Z`
- scratch root: `/tmp/talma-dirwalk-hf-pilot-tk6gnn8u` (removed on exit)

## Exact commands and JSON fields

Python instrument (existing `current/test/dir_walk_extended.py` functions,
reused unchanged by module import):

- `measure_times(cmd)`: one warm-up then N=21 timed runs; each run is
  `run_capped(cmd, cap=32000000000, timeout=60)` with `time.perf_counter`
  around a blocking `Popen.wait` and a one-shot 60 s `SIGALRM` watchdog.
- `peak_rss_kib(cmd)`: one `os.fork`/`os.wait4` run with `RLIMIT_AS=32000000000`, `RLIMIT_CPU=60`, reporting `ru_maxrss` in KiB.
- measured command for `talma`, `c0`, `c2`, `rust`: `<scratch>/dir_walk_* <scratch>/tree_16384`; for `noop`: `<scratch>/noop`.

Hyperfart instrument (one invocation per impl):

```text
/home/hakim/Projects/ai/vibe/hyperfart/bin/hyperfart -N -w 1 -r 21 --style none --metrics time_wall_clock,memory_peak_resident --export-json=<json> '<command>'
```

- outer wall timeout on each hyperfart invocation: 1380 s (`(WARMUP + N) * TIME_CAP + TIME_CAP`), because hyperfart has no per-run wall timeout or RLIMIT; the workload caps are applied by `prlimit`.
- `prlimit` path: `/usr/bin/prlimit`; workload command form: `prlimit --as=32000000000 --cpu=60 -- <bin> <tree>` (`noop` omits `<tree>` so the same command shape as the Python floor is used); `prlimit` sets both soft and hard `RLIMIT_AS`/`RLIMIT_CPU` then execs the workload, so the timed process is the workload and the extra `prlimit` exec appears in the floor.
- JSON export paths (per impl, under the removed scratch root):
  - `talma`: `/tmp/talma-dirwalk-hf-pilot-tk6gnn8u/hyperfart_talma.json`
  - `c0`: `/tmp/talma-dirwalk-hf-pilot-tk6gnn8u/hyperfart_c0.json`
  - `c2`: `/tmp/talma-dirwalk-hf-pilot-tk6gnn8u/hyperfart_c2.json`
  - `rust`: `/tmp/talma-dirwalk-hf-pilot-tk6gnn8u/hyperfart_rust.json`
  - `noop`: `/tmp/talma-dirwalk-hf-pilot-tk6gnn8u/hyperfart_noop.json`
- JSON fields read: `schema_version` (2); `results[0].measurements[*].time_wall_clock.value` (seconds, unit `second`); `results[0].measurements[*].memory_peak_resident.value` (bytes, unit `byte`); `results[0].measurements[*].exit_code` (required 0). The optional Linux hardware counters present in the JSON are not read, used, or claimed.

Preparation uses the unchanged `prepare` from `current/test/dir_walk_extended.py`: assemble the seed with `assembler/target/release/talma_assembler`, link the compiler with `cc`, compile `benchmarks/workloads/dir_walk/dir_walk.talma` with the seed-built compiler and `-I stdlib/lib`, assemble/link it, build `gcc -O0`, `gcc -O2`, and `rustc -O` peers, and generate the 16384-file tree once outside timing.

Actual workload commands for this session:

```text
python talma: /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_talma /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
hyperfart talma: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_talma /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
python c0: /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_c0 /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
hyperfart c0: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_c0 /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
python c2: /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_c2 /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
hyperfart c2: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_c2 /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
python rust: /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_rs /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
hyperfart rust: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/dir_walk_rs /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/tree_16384
python noop: /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/noop
hyperfart noop: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-tk6gnn8u/noop
```

## Python instrument results

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|---:|
| talma | 0.011372 | 0.011665 | 0.013174 | 1.679e-07 | 17776 |
| c0 | 0.009415 | 0.009762 | 0.010252 | 6.435e-08 | 17976 |
| c2 | 0.009308 | 0.009574 | 0.012583 | 4.697e-07 | 17976 |
| rust | 0.010995 | 0.011265 | 0.013976 | 4.185e-07 | 17976 |

Empty-process floor (`noop`, one C process under the same Python path):

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|---:|
| noop | 0.000835 | 0.000847 | 0.001058 | 2.078e-09 | 17976 |

Ratios (medians): T/C-O0 1.19x, T/C-O2 1.22x, T/Rust 1.04x. Floor separation: Talma median divided by Python floor median is 13.77x and divided by Python floor min is 13.98x.

## Hyperfart instrument results

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (B) | median (B) | max (B) | median (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| talma | 0.010906 | 0.011146 | 0.024854 | 8.475e-06 | 4386816 | 4521984 | 4534272 | 4416.0 |
| c0 | 0.009027 | 0.009097 | 0.009905 | 5.360e-08 | 4489216 | 4521984 | 4534272 | 4416.0 |
| c2 | 0.008822 | 0.009179 | 0.009754 | 6.679e-08 | 4444160 | 4526080 | 4534272 | 4420.0 |
| rust | 0.010357 | 0.010462 | 0.011042 | 3.500e-08 | 4464640 | 4530176 | 4530176 | 4424.0 |

Empty-process floor (`noop`, through `prlimit --as=32000000000 --cpu=60 -- <noop>`):

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (B) | median (B) | max (B) | median (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| noop | 0.000404 | 0.000420 | 0.000469 | 2.343e-10 | 4505600 | 4530176 | 4534272 | 4424.0 |

Ratios (medians): T/C-O0 1.23x, T/C-O2 1.21x, T/Rust 1.07x. Floor separation: Talma median divided by hyperfart floor median is 26.55x and divided by hyperfart floor min is 27.57x.

## Difference table (hyperfart vs Python)

| impl | wall median Python (s) | wall median hyperfart (s) | delta median (s) | delta median (%) | delta min (s) | delta min (%) | RSS Python (KiB) | RSS hyperfart median (B) | delta RSS (B) | delta RSS (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| talma | 0.011665 | 0.011146 | -0.000519 | -4.45% | -0.000466 | -4.10% | 17776 | 4521984 | -13680640 | -75.16% |
| c0 | 0.009762 | 0.009097 | -0.000665 | -6.81% | -0.000387 | -4.11% | 17976 | 4521984 | -13885440 | -75.43% |
| c2 | 0.009574 | 0.009179 | -0.000395 | -4.12% | -0.000486 | -5.22% | 17976 | 4526080 | -13881344 | -75.41% |
| rust | 0.011265 | 0.010462 | -0.000803 | -7.13% | -0.000638 | -5.80% | 17976 | 4530176 | -13877248 | -75.39% |
| noop | 0.000847 | 0.000420 | -0.000428 | -50.47% | -0.000430 | -51.56% | 17976 | 4530176 | -13877248 | -75.39% |

The Python instrument reports peak RSS in KiB from one `os.fork`/`os.wait4`
pass; the hyperfart instrument reports peak RSS in bytes per recorded run
from `wait4` (min/median/max across N=21 shown above).

## Empty-process floor and separation

- Python floor: min 0.000835 s, median 0.000847 s, max 0.001058 s, variance 2.078e-09 s^2; floor peak RSS 17976 KiB.
- Hyperfart floor: min 0.000404 s, median 0.000420 s, max 0.000469 s, variance 2.343e-10 s^2; floor peak RSS median 4530176 B (4424.0 KiB).
- Floor separation (Talma median divided by floor):
  - Python: median separation 13.77x, min separation 13.98x.
  - Hyperfart: median separation 26.55x, min separation 27.57x.

## Overhead explanation

Hyperfart brackets `posix_spawnp` and `wait4` plus its own small work and
reports peak RSS in bytes per run from `wait4`. The Python timed path brackets
`run_capped` with `time.perf_counter`; Python's timed path includes its
cap/watchdog setup, and its peak RSS is measured in a separate one-run
`os.fork`/`os.wait4` pass in KiB. Hyperfart's timed path includes the extra
`prlimit` exec that applies the same `RLIMIT_AS` and `RLIMIT_CPU` caps (and
hyperfart itself has no per-run wall timeout or RLIMIT; the pilot wrapper puts
an outer wall timeout around the whole invocation). The noop floor through
each path makes the difference visible:

- wall median delta at the floor (hyperfart minus Python): -0.000428 s (-50.47%).
- peak RSS median delta at the floor (hyperfart minus Python): -13877248 B (-75.39%).
- workload wall median deltas range from -0.000803 s to -0.000395 s.
- workload peak RSS median deltas range from -13885440 B to -13680640 B.

The peak-RSS difference is consistent with the Linux inherited-parent RSS
floor: the child inherits the parent's resident pages until `exec` replaces
the address space, and the Python and hyperfart parent resident sets differ;
the noop floor exposes that inherited-parent contribution rather than a
workload working-set difference. Wall-time differences are read against the
observed variance and the noop floor above; no value is tuned or used as a
threshold.

## Instrument limits

- Linux inherited-parent RSS floor: pages inherited from the parent at spawn
  count toward the child's `ru_maxrss` until `exec` replaces the address
  space, so small commands (and the floor) report a parent-dominated peak.
- One-run versus per-run RSS: the Python path measures peak RSS once in a
  separate `os.fork`/`os.wait4` pass in KiB, while hyperfart reports bytes
  per recorded run from `wait4` (`ru_maxrss` of its child, not a separate
  descendant peak).
- No per-run wall timeout in hyperfart: `prlimit` applies `RLIMIT_AS` and
  `RLIMIT_CPU` and execs the workload, but hyperfart has no per-run wall
  timeout; only the pilot wrapper's outer wall timeout covers the whole
  hyperfart invocation.
- Counters unused: the hyperfart JSON may contain optional Linux hardware
  counters; this pilot reads only wall time and peak RSS and makes no counter
  claim.
- Timing includes process start and `prlimit` exec and cannot separate
  phases or user from system time; `dir_walk` is filesystem and page-cache
  sensitive and the 16384-file tree is prepared once outside timing.
- Single-host, single-session measurement; no timing value is a pass/fail
  rule and no CI job gains a timing assertion.

## Verdict and follow-up

Verdict: the timing/RSS comparison does not support replacing the Python loop in a later tier without further investigation: largest floor-adjusted peak-RSS difference (196608 B) exceeds the observed hyperfart RSS spread (147456 B). Observed wall spread is the largest max-minus-min range across the N=21 workload runs on either instrument (0.013948 s); observed hyperfart RSS spread is the largest max-minus-min range across its N=21 workload runs (147456 B), and the Python RSS instrument takes one run and has no measured spread. The noop floor deltas are -0.000428 s wall and -13877248 B peak RSS; floor-adjusted workload peak-RSS deltas are talma +196608 B, c0 -8192 B, c2 -4096 B, rust +0 B. A difference beyond the floor and spread is a stop condition. Falsifier for this refusal: a repeat measurement where the floor-adjusted wall median difference and floor-adjusted peak-RSS difference are within their observed spreads, with unchanged ordering and output equality and equivalent caps/timeout. Follow-up changes are listed below.

A later tier that switched the runner to hyperfart would need to change the
runner's timing/RSS code in `current/test/dir_walk_extended.py`, the
`dir_walk_extended.py` token expectations in
`current/test/workload_benchmark_policy.py` and
`current/test/milestone_policy.py`, the token/hash pins in
`current/check-step.sh`, and add a tier record. None of those changes is made
in this pilot; no existing recorded baseline or policy token is altered.
