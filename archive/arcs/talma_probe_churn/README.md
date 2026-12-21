# talma_probe_churn — borrow-default RC memory/throughput probe

A **probe, not a tier.** Measures whether `tier16i-frozen`'s borrow-default RC
keeps heavy immutable-small-node churn memory-flat and fast, or bloats. See
`PROBE_FINDINGS.md` for the result, numbers, and recommendation.

## Layout
- `PROBE_FINDINGS.md` — the finding (read this).
- `instrument/heaptrack.c` — LD_PRELOAD malloc/free interposer (the memory
  instrument). Build: `cc -shared -fPIC -O2 -o heaptrack.so heaptrack.c -ldl`.
- `bench/*.talma` — churn fixtures (S-expression surface; compile through the
  frozen T16i compiler).
- `bench/run.sh` — depth-ladder runner (wall time + heaptrack live/peak + maxRSS).

## Reproduce
```sh
ROOT=<repo>
ASM=$ROOT/assembler/target/release/talma_assembler
# build the probe compiler from the verified-frozen T16i
$ASM $ROOT/talma_tier16i/frozen.clif /tmp/talmac.o && cc -o /tmp/talmac /tmp/talmac.o
# build the instrument
cc -shared -fPIC -O2 -o instrument/heaptrack.so instrument/heaptrack.c -ldl
# run the ladder (set TALMAC if not at the default)
TALMAC=/tmp/talmac HT=$PWD/instrument/heaptrack.so bench/run.sh bench/churn_list.talma
```

A single fixture by hand:
```sh
/tmp/talmac < bench/box_flat_control.talma > /tmp/o.clif
$ASM /tmp/o.clif /tmp/o.o && cc -o /tmp/o.bin /tmp/o.o
LD_PRELOAD=instrument/heaptrack.so /tmp/o.bin    # prints HEAPTRACK ... live_final=.. peak=..
```

`HEAPTRACK mallocs=.. frees=.. bytes_req=.. live_final=.. peak=..` is written to
stderr at exit. `live_final≈0, peak≈one-structure` = flat; `frees=0,
live_final=peak=bytes_req` = leaks every node.
