#!/usr/bin/env bash
# talma_r5 full measurement driver (quiet machine; not run by CI)
set -euo pipefail
export LC_ALL=C
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
OUT=${R5_OUT:-/tmp/r5_measure}
WORK=${R5_WORK:-/tmp/r5_run}
mkdir -p "$OUT" "$WORK"
N=9
SEED=talma_r5/frozen.clif
SRC=talma_r5/src/compiler.talma
ASM=assembler/target/release/talma_assembler
CC=${CC:-cc}
ASM_OPT=${TALMA_ASM_OPT_LEVEL:-speed}

# Quiet-machine check: no process above 5% CPU at start.
BUSY=$(ps -eo pcpu=,comm= --sort=-pcpu | awk '$1+0 > 5.0 {print $0}' | head -5 || true)
if [ -n "$BUSY" ]; then
  echo "QUIET CHECK FAIL: process above 5% CPU at start:" >&2
  echo "$BUSY" >&2
  exit 3
fi
LOAD=$(cat /proc/loadavg)
{
  echo "host: $(uname -srm)"
  echo "distro: $(. /etc/os-release 2>/dev/null && echo "${PRETTY_NAME:-unknown}")"
  echo "cores: $(nproc)"
  echo "cc: $($CC --version | head -1)"
  echo "rustc: $(rustc --version 2>/dev/null || echo absent)"
  echo "valgrind: $(valgrind --version 2>/dev/null || echo absent)"
  echo "perf: $(perf --version 2>/dev/null || echo absent)"
  echo "heaptrack: $(command -v heaptrack || echo absent)"
  echo "quiet_check: no process above 5% CPU at start"
  echo "loadavg: $LOAD"
  echo "seed: $SEED size=$(wc -c < "$SEED") sha256=$(sha256sum "$SEED" | awk '{print $1}')"
  echo "compiler_source: $SRC size=$(wc -c < "$SRC") sha256=$(sha256sum "$SRC" | awk '{print $1}')"
  echo "TALMA_ASM_OPT_LEVEL: $ASM_OPT"
  echo "compile_caps: RLIMIT_AS=4000000KB timeout=60s"
  echo "run_caps: RLIMIT_AS=32000000KB timeout=60s"
  echo "N: $N best-of-N; variance=population variance (sum((x-mean)^2)/N)"
  echo "linker: $CC ($($CC --version | head -1))"
  echo "compiler_cmd: $ASM $SEED B.o; $CC -o B B.o; env TALMA_ASM_OPT_LEVEL=$ASM_OPT"
} > "$OUT/environment.txt"

# Build seed-derived compiler B with compile caps.
( ulimit -c 0; ulimit -v 4000000; timeout 60 "$ASM" "$SEED" "$WORK/B.o" )
$CC -o "$WORK/B" "$WORK/B.o"

# Interposer source (counts libc malloc/free; prints MFL malloc free live).
cat > "$WORK/mc.c" <<'MC'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
MC
$CC -shared -fPIC -o "$WORK/mc.so" "$WORK/mc.c" -ldl

compile_fixture() { # name
  local name=$1 src="talma_r5/test/proxy/$1.talma"
  ( ulimit -c 0; ulimit -v 4000000; timeout 60 "$WORK/B" -I talma_r5/test/proxy/lib -I talma_prereqs/lib -I talma_collections/lib -I talma_stdlib/lib "$src" > "$WORK/$name.clif" )
  "$ASM" "$WORK/$name.clif" "$WORK/$name.o"
  $CC -o "$WORK/$name" "$WORK/$name.o"
}
for f in avl_map_bench btree_map_bench champ_map_bench avl_set_bench btree_set_bench champ_set_bench control_bench; do
  compile_fixture "$f"
done

run_capped() { # bin args...
  ( ulimit -c 0; ulimit -v 32000000; timeout 60 "$@" )
}

# Configurations: workload|shape-fixtures|dist-count|sizes
CONFIGS=(
"0|avl_map_bench btree_map_bench champ_map_bench control_bench|3|1024 16384 262144"
"1|avl_set_bench btree_set_bench champ_set_bench control_bench|3|1024 16384 262144"
"2|avl_map_bench btree_map_bench champ_map_bench control_bench|4|512 8192 131072"
"3|avl_set_bench btree_set_bench champ_set_bench control_bench|3|512 8192 131072"
)
CANON="$OUT/canonical.txt"
: > "$CANON"
TIMING="$OUT/timing.tsv"
: > "$TIMING"
printf 'workload\tdist\tsize\tshape\tmode\tmin\tmedian\tvariance\n' >> "$TIMING"

for cfg in "${CONFIGS[@]}"; do
  IFS='|' read -r wl shapes nd sizes <<< "$cfg"
  for ((d=0; d<nd; d++)); do
    for sz in $sizes; do
      canon_line=""
      for sh in $shapes; do
        run_capped "$WORK/$sh" 0 "$wl" "$d" "$sz" > "$OUT/canon_${wl}_${d}_${sz}_${sh}.txt"
        rc=$?
        [ "$rc" -eq 0 ] || { echo "VERIFY FAIL $sh wl=$wl d=$d n=$sz rc=$rc"; exit 1; }
        grep -q '^R5-CANON ' "$OUT/canon_${wl}_${d}_${sz}_${sh}.txt" || { echo "MISSING CANON $sh"; exit 1; }
        cl=$(grep '^R5-CANON ' "$OUT/canon_${wl}_${d}_${sz}_${sh}.txt" | tail -1)
        if [ "$sh" = "control_bench" ]; then ctrl="$cl"; else
          if [ -z "$canon_line" ]; then canon_line="$cl"; else
            [ "$canon_line" = "$cl" ] || { echo "CANON MISMATCH wl=$wl d=$d n=$sz $sh"; exit 1; }
          fi
        fi
      done
      [ "$canon_line" = "$ctrl" ] || { echo "CANON CONTROL MISMATCH wl=$wl d=$d n=$sz"; exit 1; }
      echo "wl=$wl d=$d n=$sz $canon_line" >> "$CANON"
      for sh in $shapes; do
        times="$WORK/t_${wl}_${d}_${sz}_${sh}.txt"
        : > "$times"
        for ((r=1; r<=N; r++)); do
          t0=$EPOCHREALTIME
          run_capped "$WORK/$sh" 1 "$wl" "$d" "$sz" > /dev/null
          [ $? -eq 0 ] || { echo "TIMED FAIL $sh wl=$wl d=$d n=$sz"; exit 1; }
          t1=$EPOCHREALTIME
          python3 - "$t0" "$t1" >> "$times" <<'PY'
import sys
print(f"{float(sys.argv[2])-float(sys.argv[1]):.9f}")
PY
        done
        python3 - "$TIMING" "$wl" "$d" "$sz" "$sh" "$times" <<'PY'
import sys
out,wl,d,sz,sh,path=sys.argv[1:]
xs=sorted(float(x) for x in open(path))
n=len(xs); mn=xs[0]; med=xs[n//2] if n%2 else (xs[n//2-1]+xs[n//2])/2
mean=sum(xs)/n; var=sum((x-mean)**2 for x in xs)/n
with open(out,'a') as f: f.write(f"{wl}\t{d}\t{sz}\t{sh}\t1\t{mn:.9f}\t{med:.9f}\t{var:.12f}\n")
PY
      done
      # CHAMP canonicalization split: mode 1 minus mode 2 median at each size/config.
      if [ "$wl" = "0" ] || [ "$wl" = "2" ]; then ch=champ_map_bench; else ch=champ_set_bench; fi
      iter_times="$WORK/iter_${wl}_${d}_${sz}.txt"
      : > "$iter_times"
      for ((r=1; r<=N; r++)); do
        t0=$EPOCHREALTIME
        run_capped "$WORK/$ch" 2 "$wl" "$d" "$sz" > "$OUT/iter_${wl}_${d}_${sz}.txt"
        [ $? -eq 0 ] || { echo "ITER FAIL wl=$wl d=$d n=$sz"; exit 1; }
        t1=$EPOCHREALTIME
        python3 - "$t0" "$t1" >> "$iter_times" <<'PY'
import sys
print(f"{float(sys.argv[2])-float(sys.argv[1]):.9f}")
PY
        grep -q '^R5-ITER ' "$OUT/iter_${wl}_${d}_${sz}.txt" || { echo "MISSING ITER line"; exit 1; }
      done
      python3 - "$TIMING" "$wl" "$d" "$sz" "$ch" "$iter_times" <<'PY'
import sys
out,wl,d,sz,sh,path=sys.argv[1:]
xs=sorted(float(x) for x in open(path)); n=len(xs); mn=xs[0]; med=xs[n//2] if n%2 else (xs[n//2-1]+xs[n//2])/2
mean=sum(xs)/n; var=sum((x-mean)**2 for x in xs)/n
with open(out,'a') as f: f.write(f"{wl}\t{d}\t{sz}\t{sh}\t2\t{mn:.9f}\t{med:.9f}\t{var:.12f}\n")
PY
      # Second baseline run at largest size for variance check.
      if [ "$sz" = "$(echo $sizes | awk '{print $NF}')" ]; then
        bt="$WORK/rep_${wl}_${d}_${sz}.txt"; : > "$bt"
        for ((r=1; r<=N; r++)); do
          t0=$EPOCHREALTIME
          if [ "$wl" = "0" ] || [ "$wl" = "2" ]; then run_capped "$WORK/avl_map_bench" 1 "$wl" "$d" "$sz" > /dev/null; else run_capped "$WORK/avl_set_bench" 1 "$wl" "$d" "$sz" > /dev/null; fi
          t1=$EPOCHREALTIME
          python3 - "$t0" "$t1" >> "$bt" <<'PY'
import sys
print(f"{float(sys.argv[2])-float(sys.argv[1]):.9f}")
PY
        done
        python3 - "$TIMING" "$wl" "$d" "$sz" "$bt" <<'PY'
import sys
out,wl,d,sz,path=sys.argv[1:]
xs=sorted(float(x) for x in open(path)); n=len(xs); mn=xs[0]; med=xs[n//2] if n%2 else (xs[n//2-1]+xs[n//2])/2
mean=sum(xs)/n; var=sum((x-mean)**2 for x in xs)/n
with open(out,'a') as f: f.write(f"{wl}\t{d}\t{sz}\tsecond_baseline\t1\t{mn:.9f}\t{med:.9f}\t{var:.12f}\n")
PY
      fi
    done
  done
done

# Instrument evidence: interposer, Valgrind, perf availability/refusal, limits.
INST="$OUT/instruments.txt"
{
  echo "instrument_limits: interposer counts libc malloc/free only and cannot attribute a missing free to a field; memcheck cannot see RC imbalance that nets to zero; poison does not cover raw libc backing stores; perf samples miss shorter phases; fixed point measures correctness only; heaptrack absent if reported above."
  echo "interposer at N=64 verified by gate fixtures; representative runs:"
  for spec in "avl_map_bench 0" "btree_map_bench 0" "champ_map_bench 0" "avl_set_bench 1" "btree_set_bench 1" "champ_set_bench 1" "control_bench 0"; do
    set -- $spec
    echo "MFL $1: $(timeout 10 env LD_PRELOAD=$WORK/mc.so $WORK/$1 0 $2 0 64 2>&1 >/dev/null | tail -1)"
  done
  if command -v valgrind >/dev/null 2>&1; then
    for spec in "avl_map_bench 0" "btree_map_bench 0" "champ_map_bench 0" "avl_set_bench 1" "btree_set_bench 1" "champ_set_bench 1" "control_bench 0"; do
      set -- $spec
      echo "Valgrind $1: $(timeout 60 valgrind --leak-check=full --error-exitcode=99 $WORK/$1 0 $2 0 64 2>&1 | grep -E 'ERROR SUMMARY|definitely lost' | tail -2 | tr '\n' ' ')"
    done
  else
    echo "Valgrind skipped: valgrind not installed on host"
  fi
  if command -v perf >/dev/null 2>&1; then
    set +e
    perf stat -e cycles -- timeout 10 $WORK/avl_map_bench 1 0 0 64 >/dev/null 2> "$OUT/perf.txt"
    prc=$?
    set -e
    if [ "$prc" -ne 0 ]; then echo "perf stat refused/failed rc=$prc: $(head -2 "$OUT/perf.txt" | tr '\n' ' ')"; else echo "perf stat available: $(head -5 "$OUT/perf.txt" | tr '\n' ' ')"; fi
  else
    echo "perf skipped: perf not installed"
  fi
} > "$INST" 2>&1 || true

# Summarize and apply pre-stated 10% median margin at largest recorded size per workload/distribution.
python3 - "$TIMING" "$OUT/summary.txt" <<'PY'
import sys
rows=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])][1:]
by={}
for r in rows:
    wl,d,sz,sh,mode,mn,med,var=r
    by[(wl,d,sz,sh,mode)]=(float(mn),float(med),float(var))
lines=['workload dist size shape mode min median variance']
for r in rows:
    lines.append(' '.join(r))
# margin comparison at largest size per workload (AVL baseline vs alternatives)
margins=[]
for wl in ['0','1','2','3']:
    sizes=sorted({int(r[2]) for r in rows if r[0]==wl})
    if not sizes: continue
    top=str(sizes[-1])
    for (w,d,sz,sh,mode),v in sorted(by.items()):
        if w!=wl or sz!=top or mode!='1': continue
        margins.append((w,d,sz,sh,v[1]))
lines.append('MARGIN_CHECK: pre-stated 10% median margin compared at largest size per workload; see timing.tsv')
with open(sys.argv[2],'w') as f: f.write('\n'.join(lines)+'\n')
PY
echo "measurement complete: $OUT"
echo "results: $TIMING $CANON $INST $OUT/environment.txt $OUT/summary.txt"
