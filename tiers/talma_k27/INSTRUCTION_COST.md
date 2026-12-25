# Fixed-input instruction cost record

## Status

This record documents a record-only fixed-input compiler cost instrument named
`talma_k17` and the first measurement on the `talma_k16` transition. The
instrument is not a gate, asserts no threshold, and adds no CI timing assertion.
Wall time is an environment signal and is not the cost metric.

## Cited inspiration

The protocol is inspired by Fungal `talma/bench-cost.sh` and the section
`Deterministic same-input cost measurement` in Fungal
`docs/plans/performance.md`, read at `/home/hakim/Projects/fungal-lang/fungal`
on 2026-12-24. The source is read-only and non-binding; this repository has no
runtime dependency on it and copies none of its project-specific paths, seeds,
or guard script.

## Protocol

The instrument is `current/test/perf_instructions.py`. It compares two
seed-built compilers on the same fixed input, records every per-run
instruction count, and reports per-side min/median/max and relative spread, a
same-binary control spread, and the old-versus-new delta.

- Fixed input and includes: default input `current/src/compiler.talma` with
  `-I current/lib`; `--input` and repeated `--include` accept a named fixed
  module set.
- Seeds: parent and child seeds are passed explicitly. The first record uses
  parent `tiers/talma_k14/frozen.clif` and child `current/frozen.clif`.
- Environment: every probe, build, and measured run runs under `LC_ALL=C`.
- Event: one single event only, `perf stat -e instructions:u`. The parser
  rejects a missing count, a non-single-event line, a scaling percentage, or an
  unsupported event marker. Multiplex-scaled output is rejected.
- Perf probe and skip: `perf stat -e instructions:u -- true` runs before any
  build or measurement. When perf is missing or the probe fails, the script
  prints one skip line containing `perf instructions:u unavailable`, the probe
  reason, and the paranoid value, and exits 0 unless `--require-perf` is passed.
  It never substitutes wall time for the instruction count.
- Caps and scratch: the assembler and `cc` runs use 4 GB vmem and 60 s per
  process, compiler runs use 32 GB vmem and 60 s, core dumps are disabled
  (`ulimit -c 0`), and scratch lives in a temporary directory removed on exit.
- Warm-up and runs: one warm-up per compiler before the measured runs; the
  default is 3 measured runs per side and the minimum is 2.
- Ordering and pin: measured runs are interleaved per round as
  old, new, control_a, control_b. The script pins with `taskset -c <cpu>` when
  `taskset` is available, accepts `--cpu`, and records the unpinned condition
  explicitly when `taskset` is missing.
- Determinism and equality: each compiler's repeated compiles must exit 0 with
  empty stderr and emit byte-identical CLIF across runs. Old and new emitted
  CLIF bytes are compared and reported as byte-identical or different with both
  byte sizes. A delta is described as emission-neutral only when old and new
  CLIF are byte-identical.
- Same-binary control: the same seed-built binary runs on both control sides in
  the same interleaved session with the same input, and the control spread is
  reported beside the per-side spreads.
- Environment context: emitted CLIF bytes, peak RSS, and wall/user/sys time are
  recorded only as environment context beside the instruction counts. Wall is
  not the cost metric and no value is a pass/fail threshold.
- Self-test: `--self-test` uses a stub perf binary to check parsing, event
  shape, `LC_ALL=C`, warm-up count, interleaved ordering, fixed input and
  include flags, spread computation, control spread, determinism fault
  rejection, and context fields without depending on host perf.

## First record: talma_k16 transition

Host `hakim-linux`, kernel `7.3.8-378.current`, perf version `7.3.9`,
`perf_event_paranoid=2`, probe `perf stat -e instructions:u -- true` returned
`161482 instructions:u`. CPU pin: `cpu 0 (taskset -c 0)`, `LC_ALL=C`, one
warm-up per compiler, 3 measured runs per side, single event `instructions:u`.

Exact command:

```sh
python3 -B current/test/perf_instructions.py \
  --old-seed tiers/talma_k14/frozen.clif \
  --new-seed current/frozen.clif \
  --input current/src/compiler.talma \
  --include current/lib \
  --runs 3 --cpu 0
```

Input `current/src/compiler.talma` is 5271 bytes with sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; parent
seed `tiers/talma_k14/frozen.clif` is 1338739 bytes with sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`;
child seed `current/frozen.clif` is 1351823 bytes with sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`.

Warm-up counts: old `3646226151`, new `2913376606`.

| side | run | instructions:u | wall_s | user_s | sys_s | peak rss KiB | clif bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| old | 1 | 3646226148 | 0.190000 | 0.160000 | 0.030000 | 118928 | 1350425 |
| new | 1 | 2913376594 | 0.170000 | 0.150000 | 0.010000 | 118728 | 1351823 |
| control_a | 1 | 2913376596 | 0.170000 | 0.150000 | 0.010000 | 118672 | 1351823 |
| control_b | 1 | 2913376626 | 0.170000 | 0.150000 | 0.010000 | 118744 | 1351823 |
| old | 2 | 3646226133 | 0.190000 | 0.170000 | 0.010000 | 118920 | 1350425 |
| new | 2 | 2913376615 | 0.170000 | 0.160000 | 0.010000 | 118744 | 1351823 |
| control_a | 2 | 2913376611 | 0.170000 | 0.150000 | 0.020000 | 118744 | 1351823 |
| control_b | 2 | 2913376618 | 0.170000 | 0.140000 | 0.020000 | 118744 | 1351823 |
| old | 3 | 3646226141 | 0.190000 | 0.170000 | 0.020000 | 118988 | 1350425 |
| new | 3 | 2913376611 | 0.170000 | 0.150000 | 0.010000 | 118744 | 1351823 |
| control_a | 3 | 2913376610 | 0.170000 | 0.160000 | 0.010000 | 118744 | 1351823 |
| control_b | 3 | 2913376626 | 0.170000 | 0.150000 | 0.010000 | 118744 | 1351823 |

Per-side summary: old min `3646226133`, median `3646226141`, max `3646226148`,
spread `0.000000%`; new min `2913376594`, median `2913376611`, max
`2913376615`, spread `0.000001%`; control_a spread `0.000001%`; control_b
spread `0.000000%`; same-binary control spread `0.000001%`. Relative spread is
`(max - min) / median * 100`.

Old-versus-new delta: `-732849530 instructions:u` (`-20.0989%`), new median
minus old median relative to old median.

Emitted CLIF: old `1350425` bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`; new
`1351823` bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`;
`clif_A != clif_B`, so the comparison is not emission-neutral and the
instruction delta is measured context for different emitted CLIF, not an
emission-neutral code-cost delta.

Environment context medians: wall `0.190000` s old and `0.170000` s new, user
`0.170000` s old and `0.150000` s new, sys `0.020000` s old and `0.010000` s
new, peak RSS `118928` KiB old and `118744` KiB new. The k16 compiler benchmark
record `current/COMPILER_BENCHMARK.md` gives the same-session parent
`0.193249` s to child `0.177639` s self-compile median wall delta of `-8.08%`
(peak RSS `118140` to `117884` KiB). The instruction delta `-20.0989%` and that
wall delta are reported side by side under the same seeds; the wall delta is an
environment signal and not a code-cost claim.

## Reading rule

This rule is interpretation recorded from Fungal `docs/plans/performance.md`,
not a CI pass/fail rule and not enforced by a threshold. Compare the
instruction delta to the within-binary repeat spread and the same-binary
control spread. On this protocol a delta within about 10 times the spread or
below about `0.05%` is not a finding; a delta above about `0.1%` is measurable
and needs an attribution; a delta above about `0.5%` on an emission-neutral
change is a finding. A wall delta below about `5%` is not a code-cost claim.
The first record delta `-20.0989%` is above these bands, but `clif_A != clif_B`,
so the measured delta is not an emission-neutral code-cost finding and needs
attribution to the emitted-CLIF difference rather than to a pure code-cost
change.

## Instrument limits

- `instructions:u` counts user-space retired instructions only; it excludes
  kernel and syscall work.
- It does not see memory footprint, emitted-code size, processor frequency, or
  cache state.
- It includes process loader startup and has no phase attribution. It cannot
  attribute work to compiler phases or source functions.
- It does not measure wall time; wall/user/sys are environment context only.
- Peak RSS includes the loader and runtime and has no phase attribution.
- Measurements are single-host single-session; a skip condition is a missing
  perf binary or a failed `perf stat -e instructions:u -- true` probe, which
  prints the explicit skip line and never substitutes wall time.

## Falsifier

The instrument's determinism and parsing claims are refuted by a probe failure,
a missing `instructions:u` parse, a nondeterministic repeat CLIF, a failed
single-event parse, a CLIF mismatch hidden behind a claimed emission-neutral
delta, a wall-as-cost substitution, or a claimed threshold that CI enforces.
Repeated same-binary runs whose control spread exceeds the recorded reading
band or a per-run CLIF difference would refute the instrument's determinism
claim.
