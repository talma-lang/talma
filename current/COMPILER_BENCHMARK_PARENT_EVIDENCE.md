# Compiler benchmark immediate-parent evidence

record_mode=copy-identity
immediate_parent_tier=talma_k53
parent_seed_path=tiers/talma_k53/frozen.clif
child_seed_path=current/frozen.clif
parent_seed_size=1535983
parent_seed_sha256=e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641
child_seed_size=1535983
child_seed_sha256=e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641
compiler_sources_identical=19/19
changed_compiler_sources=0
immediate_parent_delta=0 (derived by copy identity)
no_timing_run_required=yes
k14_record_byte_identical=yes
compiler_benchmark_parent_byte_identical=yes
no_compiler_source_or_seed_change=yes
repeated_runs_minimum=3
interleaved_pairs_minimum=21
no_timing_threshold=yes
no_ci_timing_assertion=yes
no_live_timing_run=yes

Copy-identity evidence: `current/COMPILER_BENCHMARK.md` is byte-identical to
`tiers/talma_k53/COMPILER_BENCHMARK.md`, all 19 compiler source files and
`current/frozen.clif` are byte-identical to `tiers/talma_k53/`, and the
immediate-parent delta is `0 (derived by copy identity)`. No timing run is
required or recorded for this record-only STOP tier.

The numeric mode evidence requirements for future compiler-changing tiers are
at least three independent same-session `run.sh` parent-vs-child runs with all
runs reported including failures, every run child self-compile median strictly
below parent, non-free metrics at or below 10%, scaling rows at or below 10%,
quiet-host condition, and run order; at least 21 alternating parent/child
interleaved pairs with parent and child medians, means, variances or intervals,
a negative median pair delta, median child below median parent, and conditions;
and a variance/layout note naming seed size delta, compiler `.text` size delta,
layout sensitivity, and instrument limits, with the required layout fields
`layout_method=`, `layout_address_shift_bytes=`, `layout_variants=`,
`layout_output_equality=`, `layout_instructions_note=`,
`layout_wall_spread_percent=`, `layout_cycles_spread_percent=`,
`layout_seed_delta_bytes=`, `layout_text_delta_bytes=`, and
`layout_instrument_limits=`. A sub-noise or positive result is
STOP, not waived.

## Historical audit of k44-k49 and k50

Committed records k16 through k43 carry only the k14 comparison. Report-only
same-session immediate-parent evidence records k44 `+0.40%` versus k43 with a
retrospective 21-pair mixed result of `-0.09%` median delta, `+1.24%` mean pair,
and `+0.54%` median pair, which is noise-level and unproven; k45 and k48 are
record-only tiers that derive 0 by copy identity; k46 report `-1.59%` with
retrospective median `-0.64%` and mean `-0.95%` negative; k47 report `-0.83%`
with retrospective median `+0.89%` and mean `+1.55%` (a sign flip within noise,
not robust); k49 report `-0.07%` with retrospective median `-0.54%` and mean
`-0.28%` negative; k50 failed strict. Retrospective measurement limits are the
current host/session, both compilers compiling the child source/lib, 21
alternating pairs, one warm-up, and no quiet-host gating or layout control.
This record-only STOP tier's own immediate-parent delta is derived `0` by copy
identity, and the immediate-parent rule applies to all future compiler-changing
tiers. The historical audit is recorded here without rewriting historical tiers
or claiming a tradeoff.
