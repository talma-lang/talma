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
- fixed measurement order: for each impl in `talma, c0, c2, rust, noop`: Python `measure_times` then 21 Python `peak_rss_kib` samples then one hyperfart invocation
- session window (UTC): `2026-12-23T21:40:54Z` to `2026-12-23T21:40:57Z`
- scratch root: `/tmp/talma-dirwalk-hf-pilot-t12zb8a2` (removed on exit)

## Exact commands and JSON fields

Python instrument (existing `current/test/dir_walk_extended.py` functions,
reused unchanged by module import):

- `measure_times(cmd)`: one warm-up then N=21 timed runs; each run is
  `run_capped(cmd, cap=32000000000, timeout=60)` with `time.perf_counter`
  around a blocking `Popen.wait` and a one-shot 60 s `SIGALRM` watchdog.
- `peak_rss_kib(cmd)`: M=21 `os.fork`/`os.wait4` runs per impl (including `noop`) with `RLIMIT_AS=32000000000`, `RLIMIT_CPU=60`, each reporting `ru_maxrss` in KiB; the record reports min/median/max and the `max - min` spread.
- measured command for `talma`, `c0`, `c2`, `rust`: `<scratch>/dir_walk_* <scratch>/tree_16384`; for `noop`: `<scratch>/noop`.

Hyperfart instrument (one invocation per impl):

```text
/home/hakim/Projects/ai/vibe/hyperfart/bin/hyperfart -N -w 1 -r 21 --style none --metrics time_wall_clock,memory_peak_resident --export-json=<json> '<command>'
```

- outer wall timeout on each hyperfart invocation: 1380 s (`(WARMUP + N) * TIME_CAP + TIME_CAP`), because hyperfart has no per-run wall timeout or RLIMIT; the workload caps are applied by `prlimit`.
- `prlimit` path: `/usr/bin/prlimit`; workload command form: `prlimit --as=32000000000 --cpu=60 -- <bin> <tree>` (`noop` omits `<tree>` so the same command shape as the Python floor is used); `prlimit` sets both soft and hard `RLIMIT_AS`/`RLIMIT_CPU` then execs the workload, so the timed process is the workload and the extra `prlimit` exec appears in the floor.
- JSON export paths (per impl, under the removed scratch root):
  - `talma`: `/tmp/talma-dirwalk-hf-pilot-t12zb8a2/hyperfart_talma.json`
  - `c0`: `/tmp/talma-dirwalk-hf-pilot-t12zb8a2/hyperfart_c0.json`
  - `c2`: `/tmp/talma-dirwalk-hf-pilot-t12zb8a2/hyperfart_c2.json`
  - `rust`: `/tmp/talma-dirwalk-hf-pilot-t12zb8a2/hyperfart_rust.json`
  - `noop`: `/tmp/talma-dirwalk-hf-pilot-t12zb8a2/hyperfart_noop.json`
- JSON fields read: `schema_version` (2); `results[0].measurements[*].time_wall_clock.value` (seconds, unit `second`); `results[0].measurements[*].memory_peak_resident.value` (bytes, unit `byte`); `results[0].measurements[*].exit_code` (required 0). The optional Linux hardware counters present in the JSON are not read, used, or claimed.

Preparation uses the unchanged `prepare` from `current/test/dir_walk_extended.py`: assemble the seed with `assembler/target/release/talma_assembler`, link the compiler with `cc`, compile `benchmarks/workloads/dir_walk/dir_walk.talma` with the seed-built compiler and `-I stdlib/lib`, assemble/link it, build `gcc -O0`, `gcc -O2`, and `rustc -O` peers, and generate the 16384-file tree once outside timing.

Actual workload commands for this session:

```text
python talma: /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_talma /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
hyperfart talma: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_talma /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
python c0: /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_c0 /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
hyperfart c0: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_c0 /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
python c2: /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_c2 /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
hyperfart c2: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_c2 /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
python rust: /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_rs /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
hyperfart rust: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-t12zb8a2/dir_walk_rs /tmp/talma-dirwalk-hf-pilot-t12zb8a2/tree_16384
python noop: /tmp/talma-dirwalk-hf-pilot-t12zb8a2/noop
hyperfart noop: /usr/bin/prlimit --as=32000000000 --cpu=60 -- /tmp/talma-dirwalk-hf-pilot-t12zb8a2/noop
```

## Python instrument results

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (KiB) | median (KiB) | max (KiB) | RSS spread (B) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| talma | 0.011414 | 0.011741 | 0.015888 | 1.344e-06 | 17776 | 17776 | 17776 | 0 |
| c0 | 0.009535 | 0.009701 | 0.011469 | 3.190e-07 | 17780 | 17780 | 17780 | 0 |
| c2 | 0.009417 | 0.009654 | 0.014017 | 9.057e-07 | 17780 | 17780 | 17780 | 0 |
| rust | 0.011184 | 0.011391 | 0.013391 | 3.767e-07 | 17572 | 17780 | 17780 | 212992 |

Empty-process floor (`noop`, one C process under the same Python path, M=21 RSS samples):

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (KiB) | median (KiB) | max (KiB) | RSS spread (B) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| noop | 0.000746 | 0.000858 | 0.000902 | 1.085e-09 | 17784 | 17784 | 17784 | 0 |

Ratios (medians): T/C-O0 1.21x, T/C-O2 1.22x, T/Rust 1.03x. Floor separation: Talma median divided by Python floor median is 13.68x and divided by Python floor min is 15.73x.

## Hyperfart instrument results

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (B) | median (B) | max (B) | RSS spread (B) | median (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| talma | 0.010852 | 0.011143 | 0.022438 | 5.980e-06 | 4464640 | 4530176 | 4534272 | 69632 | 4424.0 |
| c0 | 0.009004 | 0.009357 | 0.011437 | 4.684e-07 | 4505600 | 4521984 | 4534272 | 28672 | 4416.0 |
| c2 | 0.008876 | 0.009067 | 0.018476 | 4.238e-06 | 4505600 | 4530176 | 4534272 | 28672 | 4424.0 |
| rust | 0.010788 | 0.011100 | 0.013444 | 6.084e-07 | 4452352 | 4530176 | 4534272 | 81920 | 4424.0 |

Empty-process floor (`noop`, through `prlimit --as=32000000000 --cpu=60 -- <noop>`):

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS min (B) | median (B) | max (B) | RSS spread (B) | median (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| noop | 0.000407 | 0.000422 | 0.000531 | 1.334e-09 | 4505600 | 4521984 | 4530176 | 24576 | 4416.0 |

Ratios (medians): T/C-O0 1.19x, T/C-O2 1.23x, T/Rust 1.00x. Floor separation: Talma median divided by hyperfart floor median is 26.40x and divided by hyperfart floor min is 27.37x.

## Difference table (hyperfart vs Python)

| impl | wall median Python (s) | wall median hyperfart (s) | delta median (s) | delta median (%) | delta min (s) | delta min (%) | RSS Python median (KiB) | RSS hyperfart median (B) | delta median RSS (B) | delta median RSS (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| talma | 0.011741 | 0.011143 | -0.000599 | -5.10% | -0.000562 | -4.93% | 17776 | 4530176 | -13672448 | -75.11% |
| c0 | 0.009701 | 0.009357 | -0.000344 | -3.54% | -0.000531 | -5.57% | 17780 | 4521984 | -13684736 | -75.16% |
| c2 | 0.009654 | 0.009067 | -0.000587 | -6.08% | -0.000541 | -5.75% | 17780 | 4530176 | -13676544 | -75.12% |
| rust | 0.011391 | 0.011100 | -0.000292 | -2.56% | -0.000396 | -3.54% | 17780 | 4530176 | -13676544 | -75.12% |
| noop | 0.000858 | 0.000422 | -0.000436 | -50.82% | -0.000339 | -45.46% | 17784 | 4521984 | -13688832 | -75.17% |

The Python instrument reports peak RSS in KiB from M=21 `os.fork`/`os.wait4` samples per impl (median shown in the difference table; min/median/max and spread shown above); the hyperfart instrument reports peak RSS in bytes per recorded run from `wait4` (min/median/max and spread across N=21 shown above).

## Empty-process floor and separation

- Python floor: min 0.000746 s, median 0.000858 s, max 0.000902 s, variance 1.085e-09 s^2; floor peak RSS median 17784 KiB (min 17784 KiB, max 17784 KiB, spread 0 B).
- Hyperfart floor: min 0.000407 s, median 0.000422 s, max 0.000531 s, variance 1.334e-09 s^2; floor peak RSS median 4521984 B (4416.0 KiB, min 4505600 B, max 4530176 B, spread 24576 B).
- Floor separation (Talma median divided by floor):
  - Python: median separation 13.68x, min separation 15.73x.
  - Hyperfart: median separation 26.40x, min separation 27.37x.

## Overhead explanation

Hyperfart brackets `posix_spawnp` and `wait4` plus its own small work and
reports peak RSS in bytes per run from `wait4`. The Python timed path brackets
`run_capped` with `time.perf_counter`; Python's timed path includes its
cap/watchdog setup, and its peak RSS is measured in a separate series of
M=21 `os.fork`/`os.wait4` passes in KiB. Hyperfart's timed path includes the extra
`prlimit` exec that applies the same `RLIMIT_AS` and `RLIMIT_CPU` caps (and
hyperfart itself has no per-run wall timeout or RLIMIT; the pilot wrapper puts
an outer wall timeout around the whole invocation). The noop floor through
each path makes the difference visible:

- wall median delta at the floor (hyperfart minus Python): -0.000436 s (-50.82%).
- peak RSS median delta at the floor (hyperfart minus Python): -13688832 B (-75.17%); Python floor RSS spread 0 B, hyperfart floor RSS spread 24576 B.
- workload wall median deltas range from -0.000599 s to -0.000292 s.
- workload peak RSS median deltas range from -13684736 B to -13672448 B.

The peak-RSS median difference is read against the noop floor delta and
the measured Python and hyperfart RSS spreads above; the Linux
inherited-parent RSS floor contributes to both paths because the child
inherits the parent's resident pages until `exec` replaces the address
space, and the Python and hyperfart parent resident sets differ. Wall-time
differences are read against the observed spread and the noop floor above;
no value is tuned or used as a threshold.

## Instrument limits

- Linux inherited-parent RSS floor: pages inherited from the parent at spawn
  count toward the child's `ru_maxrss` until `exec` replaces the address
  space, so small commands (and the floor) report a parent-dominated peak.
- RSS sampling: the Python path calls `peak_rss_kib` M=21 times
  per impl in separate `os.fork`/`os.wait4` passes in KiB, so its spread is
  measured; hyperfart reports bytes per recorded run from `wait4`
  (`ru_maxrss` of its child, not a separate descendant peak).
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

Verdict: the timing/RSS comparison supports replacing the Python loop for this runner in a later tier, subject to carrying the `prlimit` caps, the outer wall timeout, and the inherited-parent RSS floor caveat into that tier's record. The pre-timing output equality held and the measurement order is fixed. Observed wall spread is the largest max-minus-min range across the N=21 workload runs on either instrument (0.011586 s); the largest single-instrument wall range is hyperfart talma (min 0.010852 s, median 0.011143 s, max 0.022438 s). Observed RSS spread is the larger of the largest Python per-instance RSS max-minus-min range across the four workloads (M=21 samples per impl, 212992 B) and the largest hyperfart per-run RSS max-minus-min range across the four workloads (N=21 runs per impl, 81920 B): 212992 B. The largest floor-adjusted wall median difference is 0.000162 s, within the observed wall spread (0.011586 s). The noop floor median peak-RSS delta is -13688832 B; the largest floor-adjusted workload median peak-RSS difference is 16384 B (talma +16384 B, c0 +4096 B, c2 +12288 B, rust +12288 B), within the observed RSS spread (212992 B), consistent with the measured inherited-parent floor reading. Falsifier: a repeat measurement with a floor-adjusted wall median difference or floor-adjusted median peak-RSS difference beyond its observed spread, changed ordering or output equality, or inability to preserve caps/timeout equivalence. Follow-up changes are listed below.

A later tier that switched the runner to hyperfart would need to change the
runner's timing/RSS code in `current/test/dir_walk_extended.py`, the
`dir_walk_extended.py` token expectations in
`current/test/workload_benchmark_policy.py` and
`current/test/milestone_policy.py`, the token/hash pins in
`current/check-step.sh`, and add a tier record. None of those changes is made
in this pilot; no existing recorded baseline or policy token is altered.
