#!/usr/bin/env bash
# run.sh — compile + run the churn benchmark across a depth ladder, measuring
# throughput (wall time) and memory (heaptrack live/peak + /usr/bin/time RSS).
#
# Usage: run.sh <fixture.talma>
# Env:   TALMAC (compiler binary), ASM (assembler), HT (heaptrack.so)
set -uo pipefail
ROOT="${TALMA_ROOT:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null || pwd)}"
TALMAC=${TALMAC:-/tmp/probe_churn/talmac}
ASM=${ASM:-$ROOT/assembler/target/release/talma_assembler}
HT=${HT:-$ROOT/talma_probe_churn/instrument/heaptrack.so}
FIX=${1:?usage: run.sh fixture.talma}
W=$(mktemp -d -t churn-XXXXXX)
trap 'rm -rf "$W"' EXIT

# the (churn ITERS N 0) call site; sed rewrites the two literals per rung.
# ladder rungs: "ITERS N" pairs
LADDER=${LADDER:-"1000 100
10000 100
100000 100
1000000 100"}

compile() { # iters n -> $W/b.bin
  local it=$1 n=$2
  sed -E "s/\(churn [0-9]+ [0-9]+ 0\)/(churn $it $n 0)/" "$FIX" > "$W/c.talma"
  "$TALMAC" < "$W/c.talma" > "$W/c.clif" 2>"$W/c.err" || return 1
  [ -s "$W/c.clif" ] || { echo "COMPILE-FAIL: $(head -2 $W/c.err)"; return 1; }
  "$ASM" "$W/c.clif" "$W/c.o" >/dev/null 2>"$W/a.err" || { echo "ASM-FAIL"; return 1; }
  cc -O0 -o "$W/b.bin" "$W/c.o" 2>/dev/null || { echo "CC-FAIL"; return 1; }
}

printf '%-9s %-5s %-12s %-14s %-14s %-10s\n' ITERS N "wall(s)" "live_final(B)" "peak(B)" "maxRSS(KB)"
printf '%-9s %-5s %-12s %-14s %-14s %-10s\n' ----- - ------- ------------- ------- ----------
while read -r IT N; do
  [ -z "${IT:-}" ] && continue
  compile "$IT" "$N" || { echo "  (compile failed at $IT $N)"; continue; }
  # wall time (3 runs, take min) — no instrument, real throughput
  best=99999
  for r in 1 2 3; do
    t0=$(date +%s.%N); "$W/b.bin"; ec=$?; t1=$(date +%s.%N)
    dt=$(awk "BEGIN{print $t1-$t0}")
    awk "BEGIN{exit !($dt<$best)}" && best=$dt
  done
  # heaptrack run (separate; instrument adds overhead so not used for timing)
  htline=$(LD_PRELOAD=$HT "$W/b.bin" 2>&1 >/dev/null)
  lf=$(echo "$htline" | sed -E 's/.*live_final=([0-9-]+).*/\1/')
  pk=$(echo "$htline" | sed -E 's/.*peak=([0-9]+).*/\1/')
  # maxRSS via /usr/bin/time
  rss=$(\/usr/bin/time -v "$W/b.bin" 2>&1 >/dev/null | awk '/Maximum resident/{print $NF}')
  printf '%-9s %-5s %-12s %-14s %-14s %-10s\n' "$IT" "$N" "$best" "$lf" "$pk" "$rss"
done <<< "$LADDER"
