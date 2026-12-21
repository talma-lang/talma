# T16K drop-completion pre-flight probes (fired instruments)

Run with the churn probe's heaptrack instrument:
  TALMAC=<t16i binary> ; ASM=<assembler> ; HT=talma_probe_churn/instrument/heaptrack.so
  $TALMAC < prog.talma > o.clif && $ASM o.clif o.o && cc -o o.bin o.o
  LD_PRELOAD=$HT ./o.bin   # -> HEAPTRACK mallocs=.. frees=.. live_final=.. peak=..

| probe | what it fires | result |
|---|---|---|
| handdrop  | source-level (talmaDropLst xs) at frame end | frees=0 — arg-inc cancels the drop (Finding 1) |
| nodeproc  | inline rc of head vs interior node, fresh build(3) | head=1, interior=2 (Finding 2: construction over-inc) |
| buildonly | build(5), no consumer, scope-end drop | frees=1 only — walker stalls at rc2->1 on interiors |
| twonode   | build(2), drop head | frees=1 — interior leaks |
| min2      | inline rc around one match consumer | +2 per consumer (arg-inc + scrutinee-inc) (Finding 3) |
| m_nontail | consumer match forced non-tail | scrutinee-inc balances (3->2); arg-inc remains |
| full_close| consumer-match non-tail + caller binding non-tail | frees=0 still (Finding 4: sites 1+3 remain) |
| transfer  | tail-transferred box (must NOT be dropped) | sound (no double-free) but also leaks (Finding 5) |

See ../PREFLIGHT_FINDING.md for the full accounting.
