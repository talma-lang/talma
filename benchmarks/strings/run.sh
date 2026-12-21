#!/usr/bin/env bash
# talma_s4 strings benchmark run: scalar and integer formatting.
#
# Workloads:
#   build_fmt_s4     -- formatInt for decimal i and i*3 in the fixed buffer
#   format_ops       -- formatScalar + formatInt corpus, fold bytes
#   format_ops_raw   -- pattern-specific raw-control for format_ops (A6/A7-style)
#   fixtures         -- interposer, valgrind, no-allocation observables
#
# Run rules (docs/PERFORMANCE_DISCIPLINE.md): quiet check before timing or
# writing; best-of-9 with N recorded; min/median/population variance; C -O0/-O2
# and Rust -O; raw stdout equality checked with cmp before timing; 32 GB vmem /
# 60 s run cap; 4 GB compile cap; separate peak RSS pass; perf stat/record;
# interposer; valgrind.
#
# Seed selection: default tiers/talma_s4/frozen.clif; SEED=<path> or first arg.
# Writes tiers/talma_s4/RESULTS.md; prior RESULTS.md files are not modified.

set -euo pipefail
HERE=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SEED="${1:-${SEED:-$ROOT/tiers/talma_s4/frozen.clif}}"
S4T="$ROOT/tiers/talma_s4/test"
S3LIB="$ROOT/tiers/talma_s3/lib/json_escape.talma"
BF="$HERE/build_fmt"
FO="$HERE/format_ops"

for f in "$ASM" "$SEED" "$S3LIB"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-s4-bench-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

COMPILE_CAP_KB=4000000
COMPILE_CAP=4000000000
RUN_CAP=32000000000
RUN_CAP_KB=32000000
TIME_CAP=60
N=9
SEED_SHA=$(sha256sum "$SEED" | awk '{print $1}')
SEED_SIZE=$(wc -c < "$SEED")
echo "talma_s4 strings benchmark (seed: $SEED, $SEED_SIZE bytes, sha256 $SEED_SHA; best-of-$N)"

MACHINE=$(lscpu | awk -F': +' '/^Model name/{print $2; exit}')
CORES=$(nproc)
KERNEL=$(uname -sr)
DISTRO=$(. /etc/os-release && echo "$PRETTY_NAME")
GCCV=$(gcc --version | head -1)
RUSTV=$(rustc --version)
VGV=$(valgrind --version 2>/dev/null || echo "not installed")
PERFV=$(perf version 2>&1 || true)

BUSY=$(ps aux --sort=-%cpu | awk 'NR>1 && $3+0 > 5.0 {printf "%s(%s%%) ", $11, $3}' | head -c 200)
if [ -n "$BUSY" ]; then
  echo "ERROR: processes above 5% CPU at start: $BUSY" >&2
  exit 1
fi
echo "machine quiet at start (no process above 5% CPU)" | tee "$SCRATCH/quiet"

( ulimit -v $COMPILE_CAP_KB; "$ASM" "$SEED" "$SCRATCH/S4.o" ) >/dev/null 2>&1 \
  || { echo "assembler on seed failed" >&2; exit 2; }
cc -o "$SCRATCH/S4" "$SCRATCH/S4.o" >/dev/null 2>&1 \
  || { echo "cc seed failed" >&2; exit 2; }
echo "s4 compiler built from $SEED ($SEED_SIZE bytes, sha256 $SEED_SHA)"

build_talma() { # $1=source $2=out
  ( ulimit -v $COMPILE_CAP_KB; "$SCRATCH/S4" < "$1" > "$SCRATCH/b.clif" 2>"$SCRATCH/b.err" ) \
    || { echo "talma compile failed: $(head -2 "$SCRATCH/b.err")" >&2; return 1; }
  [ -s "$SCRATCH/b.clif" ] || { echo "talma compile empty" >&2; return 1; }
  ( ulimit -v $COMPILE_CAP_KB; "$ASM" "$SCRATCH/b.clif" "$SCRATCH/b.o" ) >/dev/null 2>&1 || return 1
  cc -o "$2" "$SCRATCH/b.o" >/dev/null 2>&1 || return 1
}
build_talma_splice() { # $1=fixture $2=out (spliced behind JSON library)
  cat "$S3LIB" "$1" > "$SCRATCH/splice.talma"
  build_talma "$SCRATCH/splice.talma" "$2"
}
best9() {
  python3 - "$RUN_CAP" "$TIME_CAP" "$N" "$@" <<'PY'
import subprocess, sys, time, statistics, resource
cap=int(sys.argv[1]); tcap=int(sys.argv[2]); n=int(sys.argv[3]); cmd=sys.argv[4:]
def pre():
    resource.setrlimit(resource.RLIMIT_AS,(cap,cap))
    resource.setrlimit(resource.RLIMIT_CPU,(tcap,tcap))
times=[]
for _ in range(n):
    t=time.perf_counter()
    try:
        r=subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                         preexec_fn=pre,timeout=tcap)
    except subprocess.TimeoutExpired:
        print("RUNFAIL timeout"); raise SystemExit(3)
    d=time.perf_counter()-t
    if r.returncode!=0:
        print("RUNFAIL",r.returncode); raise SystemExit(3)
    times.append(d)
print("%.6f %.6f %.6e %d"%(min(times),statistics.median(times),statistics.pvariance(times),n))
PY
}
peakrss() {
  python3 - "$RUN_CAP" "$TIME_CAP" "$@" <<'PY'
import os, resource, sys
cap=int(sys.argv[1]); tcap=int(sys.argv[2]); cmd=sys.argv[3:]
pid=os.fork()
if pid==0:
    resource.setrlimit(resource.RLIMIT_AS,(cap,cap))
    resource.setrlimit(resource.RLIMIT_CPU,(tcap,tcap))
    dn=os.open(os.devnull,os.O_WRONLY); os.dup2(dn,1); os.dup2(dn,2)
    os.execvp(cmd[0],cmd)
_,status,ru=os.wait4(pid,0)
if not os.WIFEXITED(status) or os.WEXITSTATUS(status)!=0:
    print("RUNFAIL"); raise SystemExit(3)
print(ru.ru_maxrss)
PY
}
instr3() {
  local bin=$1; shift
  local i out
  : > "$SCRATCH/instrs"
  for i in 1 2 3; do
    ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" perf stat -e instructions:u -x, \
        -o "$SCRATCH/perf.out" -- "$bin" "$@" >/dev/null 2>&1 ) || return 1
    out=$(awk -F, '/instructions:u/ {print $1}' "$SCRATCH/perf.out" | tr -d ' ')
    [ -n "$out" ] || return 1
    echo "$out" >> "$SCRATCH/instrs"
  done
  sort -n "$SCRATCH/instrs" | head -1
}

cat > "$SCRATCH/noop.c" <<'EOF'
int main(void){ return 0; }
EOF
cc -O2 -o "$SCRATCH/noop" "$SCRATCH/noop.c"
FLOOR=$(best9 "$SCRATCH/noop" | cut -d' ' -f1)
echo "instrument floor (empty process, best of $N): ${FLOOR}s"

cat > "$SCRATCH/mcb.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0,b=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; b+=(long)s; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MB %ld %ld %ld %ld\n",n,f,n-f,b); }
EOF
cc -shared -fPIC -o "$SCRATCH/mcb.so" "$SCRATCH/mcb.c" -ldl >/dev/null 2>&1 || exit 2
mb_run() {
  ( ulimit -v $RUN_CAP_KB; LD_PRELOAD="$SCRATCH/mcb.so" "$1" >/dev/null 2>"$SCRATCH/mb.mem" ) || return 1
  grep '^MB ' "$SCRATCH/mb.mem" | awk '{print $2,$3,$4,$5}'
}

FORMFILE="$SCRATCH/formrows"; : > "$FORMFILE"
BFFILE="$SCRATCH/bfrows"; : > "$BFFILE"
RSSFILE="$SCRATCH/rssrows"; : > "$RSSFILE"
A6FILE="$SCRATCH/a6rows"; : > "$A6FILE"
MBFILE="$SCRATCH/mbrows"; : > "$MBFILE"
VGFILE="$SCRATCH/vgsummary"; : > "$VGFILE"
PERFSTAT_OK=0; PERFREC_OK=0; PERFREC_MSG=""
SIZES="200000 2000000 20000000"
TOP=$(echo $SIZES | awk '{print $NF}')

# --- build_fmt_s4 ---------------------------------------------------------
echo
echo "build_fmt_s4: C -O0 / -O2, Rust -O"
gcc -O0 -o "$SCRATCH/bf_c0" "$BF/build_fmt.c"
gcc -O2 -o "$SCRATCH/bf_c2" "$BF/build_fmt.c"
rustc -O -o "$SCRATCH/bf_rs" "$BF/build_fmt.rs"
for size in $SIZES; do
  sed "s/(let m 200000$/(let m $size/" "$BF/build_fmt_s4.talma" > "$SCRATCH/bf_$size.talma"
  grep -q "(let m $size" "$SCRATCH/bf_$size.talma" || { echo "size substitution failed build_fmt_s4 $size" >&2; exit 1; }
  build_talma "$SCRATCH/bf_$size.talma" "$SCRATCH/bf_$size" || { echo "talma build_fmt_s4 size=$size build failed" >&2; exit 1; }
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/bf_$size" > "$SCRATCH/bf.t.out" )
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/bf_c0" "$size" > "$SCRATCH/bf.c0.out" )
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/bf_c2" "$size" > "$SCRATCH/bf.c2.out" )
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/bf_rs" "$size" > "$SCRATCH/bf.rs.out" )
  cmp -s "$SCRATCH/bf.t.out" "$SCRATCH/bf.c0.out" || { echo "build_fmt_s4 mismatch C-O0 size=$size" >&2; exit 1; }
  cmp -s "$SCRATCH/bf.t.out" "$SCRATCH/bf.c2.out" || { echo "build_fmt_s4 mismatch C-O2 size=$size" >&2; exit 1; }
  cmp -s "$SCRATCH/bf.t.out" "$SCRATCH/bf.rs.out" || { echo "build_fmt_s4 mismatch Rust size=$size" >&2; exit 1; }
  echo "  build_fmt_s4 size=$size output equal: $(cat "$SCRATCH/bf.t.out")"
  t=$(best9 "$SCRATCH/bf_$size"); c0=$(best9 "$SCRATCH/bf_c0" "$size"); c2=$(best9 "$SCRATCH/bf_c2" "$size"); rr=$(best9 "$SCRATCH/bf_rs" "$size")
  echo "$size|$t|$c0|$c2|$rr" >> "$BFFILE"
  echo "build_fmt_s4|$size|talma|$(peakrss "$SCRATCH/bf_$size")" >> "$RSSFILE"
  echo "build_fmt_s4|$size|c0|$(peakrss "$SCRATCH/bf_c0" "$size")" >> "$RSSFILE"
  echo "build_fmt_s4|$size|c2|$(peakrss "$SCRATCH/bf_c2" "$size")" >> "$RSSFILE"
  echo "build_fmt_s4|$size|rust|$(peakrss "$SCRATCH/bf_rs" "$size")" >> "$RSSFILE"
done

# --- format_ops -----------------------------------------------------------
echo
echo "format_ops: C -O0 / -O2, Rust -O"
gcc -O0 -o "$SCRATCH/fo_c0" "$FO/format_ops.c"
gcc -O2 -o "$SCRATCH/fo_c2" "$FO/format_ops.c"
rustc -O -o "$SCRATCH/fo_rs" "$FO/format_ops.rs"
for size in $SIZES; do
  sed "s/(let m 200000$/(let m $size/" "$FO/format_ops.talma" > "$SCRATCH/fo_$size.talma"
  grep -q "(let m $size" "$SCRATCH/fo_$size.talma" || { echo "size substitution failed format_ops $size" >&2; exit 1; }
  build_talma "$SCRATCH/fo_$size.talma" "$SCRATCH/fo_$size" || { echo "talma format_ops size=$size build failed" >&2; exit 1; }
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/fo_$size" > "$SCRATCH/fo.t.out" )
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/fo_c0" "$size" > "$SCRATCH/fo.c0.out" )
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/fo_c2" "$size" > "$SCRATCH/fo.c2.out" )
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/fo_rs" "$size" > "$SCRATCH/fo.rs.out" )
  cmp -s "$SCRATCH/fo.t.out" "$SCRATCH/fo.c0.out" || { echo "format_ops mismatch C-O0 size=$size" >&2; exit 1; }
  cmp -s "$SCRATCH/fo.t.out" "$SCRATCH/fo.c2.out" || { echo "format_ops mismatch C-O2 size=$size" >&2; exit 1; }
  cmp -s "$SCRATCH/fo.t.out" "$SCRATCH/fo.rs.out" || { echo "format_ops mismatch Rust size=$size" >&2; exit 1; }
  cp "$SCRATCH/fo.t.out" "$SCRATCH/fo_$size.out"
  echo "  format_ops size=$size output equal: $(cat "$SCRATCH/fo.t.out")"
  t=$(best9 "$SCRATCH/fo_$size"); c0=$(best9 "$SCRATCH/fo_c0" "$size"); c2=$(best9 "$SCRATCH/fo_c2" "$size"); rr=$(best9 "$SCRATCH/fo_rs" "$size")
  echo "$size|$t|$c0|$c2|$rr" >> "$FORMFILE"
  echo "format_ops|$size|talma|$(peakrss "$SCRATCH/fo_$size")" >> "$RSSFILE"
  echo "format_ops|$size|c0|$(peakrss "$SCRATCH/fo_c0" "$size")" >> "$RSSFILE"
  echo "format_ops|$size|c2|$(peakrss "$SCRATCH/fo_c2" "$size")" >> "$RSSFILE"
  echo "format_ops|$size|rust|$(peakrss "$SCRATCH/fo_rs" "$size")" >> "$RSSFILE"
done

# --- format_ops_raw control ----------------------------------------------
echo
echo "format_ops_raw (pattern-specific raw control) and perf stat instruction delta"
for size in $SIZES; do
  sed "s/(let m 200000$/(let m $size/" "$HERE/format_ops_raw.talma" > "$SCRATCH/for_$size.talma"
  grep -q "(let m $size" "$SCRATCH/for_$size.talma" || { echo "size substitution failed format_ops_raw $size" >&2; exit 1; }
  build_talma "$SCRATCH/for_$size.talma" "$SCRATCH/for_$size" || { echo "talma format_ops_raw size=$size build failed" >&2; exit 1; }
  ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" "$SCRATCH/for_$size" > "$SCRATCH/for.out" )
  cmp -s "$SCRATCH/for.out" "$SCRATCH/fo_$size.out" || { echo "format_ops_raw output mismatch size=$size" >&2; exit 1; }
  ins_s=$(instr3 "$SCRATCH/fo_$size") || exit 1
  ins_r=$(instr3 "$SCRATCH/for_$size") || exit 1
  tw_s=$(best9 "$SCRATCH/fo_$size"); tw_r=$(best9 "$SCRATCH/for_$size")
  echo "$size|$ins_s|$ins_r|$tw_s|$tw_r" >> "$A6FILE"
  echo "  size=$size format_ops_ins=$ins_s raw_ins=$ins_r"
done

# --- perf stat / record ---------------------------------------------------
if ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o "$SCRATCH/perf4.out" -- "$SCRATCH/fo_$TOP" >/dev/null 2>&1 ); then
  PERFSTAT_OK=1
fi
if ( ulimit -v $RUN_CAP_KB; timeout "$TIME_CAP" perf record -g -o "$SCRATCH/perf.data" -- "$SCRATCH/fo_$TOP" >/dev/null 2>"$SCRATCH/perf.err" ); then
  PERFREC_OK=1
else
  PERFREC_MSG=$(grep -m1 -E 'Failure to open|Access to performance|Permission' "$SCRATCH/perf.err" | head -c 160 || true)
fi

# --- interposer observables ----------------------------------------------
build_talma "$S4T/w8_format_pure.talma" "$SCRATCH/mb_pure" || exit 1
build_talma "$S4T/w8_conv.talma" "$SCRATCH/mb_conv" || exit 1
build_talma_splice "$S4T/w4_bjq.talma" "$SCRATCH/mb_bjq" || exit 1
echo "w8_format_pure|$(mb_run "$SCRATCH/mb_pure")" >> "$MBFILE"
echo "w8_conv|$(mb_run "$SCRATCH/mb_conv")" >> "$MBFILE"
echo "w4_bjq|$(mb_run "$SCRATCH/mb_bjq")" >> "$MBFILE"
echo "format_ops_200000|$(mb_run "$SCRATCH/fo_200000")" >> "$MBFILE"
echo "build_fmt_s4_200000|$(mb_run "$SCRATCH/bf_200000")" >> "$MBFILE"
echo "format_ops_raw_200000|$(mb_run "$SCRATCH/for_200000")" >> "$MBFILE"

# --- valgrind memcheck ----------------------------------------------------
if command -v valgrind >/dev/null 2>&1; then
  for fx in w1_scalar w2_int w3_nontrap w8_conv; do
    build_talma "$S4T/$fx.talma" "$SCRATCH/vg_$fx" || exit 1
    valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/vg_$fx" >/dev/null 2>"$SCRATCH/vg_$fx.log" \
      || { echo "valgrind failed on $fx" >&2; exit 1; }
    sum=$(grep 'ERROR SUMMARY' "$SCRATCH/vg_$fx.log" | sed 's/^==[0-9]*== //')
    echo "$fx: $sum" >> "$VGFILE"
  done
  build_talma_splice "$S4T/w4_bjq.talma" "$SCRATCH/vg_w4" || exit 1
  valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/vg_w4" >/dev/null 2>"$SCRATCH/vg_w4.log" \
    || { echo "valgrind failed on w4_bjq" >&2; exit 1; }
  sum=$(grep 'ERROR SUMMARY' "$SCRATCH/vg_w4.log" | sed 's/^==[0-9]*== //')
  echo "w4_bjq: $sum" >> "$VGFILE"
  for fx in fo_200000 bf_200000; do
    valgrind --leak-check=full --error-exitcode=99 "$SCRATCH/$fx" >/dev/null 2>"$SCRATCH/vg_$fx.log" \
      || { echo "valgrind failed on $fx" >&2; exit 1; }
    sum=$(grep 'ERROR SUMMARY' "$SCRATCH/vg_$fx.log" | sed 's/^==[0-9]*== //')
    echo "$fx: $sum" >> "$VGFILE"
  done
else
  echo "valgrind not installed — memcheck arm skipped on this host" >> "$VGFILE"
fi

# --- write tiers/talma_s4/RESULTS.md -------------------------------------------
REPORT="$ROOT/tiers/talma_s4/RESULTS.md"
{
  echo "# talma_s4 results"
  echo
  echo "## Summary"
  echo
  echo "Measured with the \`talma_s4\` compiler built from \`$SEED\`"
  echo "(\`$SEED_SIZE\` bytes, sha256 \`$SEED_SHA\`): \`format_ops\` and"
  echo "\`build_fmt_s4\` at 200000, 2000000, and 20000000 records, plus the"
  echo "\`format_ops_raw\` pattern-specific raw control, against C (\`-O0\`, \`-O2\`)"
  echo "and Rust (\`-O\`) peers. Full tables, conditions, and limits are below."
  echo
  echo "| workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |"
  echo "|---|--:|--:|--:|--:|--:|--:|--:|--:|"
  python3 - "$FORMFILE" "$BFFILE" <<'PYS'
import sys
def v(s):
    p=s.split(); return float(p[0]),float(p[1]),float(p[2])
def rat(a,b): return "%.2fx"%(a/b)
def emit(name,path,bh):
    rows=[l.rstrip("\n").split("|") for l in open(path)]
    size,t,c0,c2,rr=rows[-1]
    tm=v(t)[1]; a0=v(c0)[1]; a2=v(c2)[1]; rsm=v(rr)[1]
    print("| %s | %s | %.6f | %.6f | %.6f | %.6f | %s | %s | %s |"%(name,size,tm,a0,a2,rsm,rat(tm,a0),rat(tm,a2),rat(tm,rsm)))
    return (size,tm,a0,a2,rsm,rat(tm,a0),rat(tm,a2),rat(tm,rsm))
emit("format_ops",sys.argv[1],0)
emit("build_fmt_s4",sys.argv[2],1)
PYS
  echo
  python3 - "$FORMFILE" "$BFFILE" "$A6FILE" <<'PYREAD'
import sys
def med(line):
    p=line.rstrip("\n").split("|")
    def v(s): return float(s.split()[1])
    return p[0],v(p[1]),v(p[2]),v(p[3]),v(p[4])
def rat(a,b): return "%.2fx"%(a/b)
f=med(open(sys.argv[1]).read().splitlines()[-1])
b=med(open(sys.argv[2]).read().splitlines()[-1])
a=open(sys.argv[3]).read().splitlines()[-1].split("|")
size=f[0]
print("At %s records, `format_ops` is %s C-O0, %s C-O2, and %s Rust; `build_fmt_s4` is %s C-O0, %s C-O2, and %s Rust. The raw control records a constant %.3f instructions/record delta and a %.2fx raw/helper wall ratio at %s records."%(
    size,rat(f[1],f[2]),rat(f[1],f[3]),rat(f[1],f[4]),
    rat(b[1],b[2]),rat(b[1],b[3]),rat(b[1],b[4]),
    (int(a[1])-int(a[2]))/int(a[0]), float(a[4].split()[1])/float(a[3].split()[1]), a[0]))
PYREAD
  echo
  echo "Caveats: the smallest rows can be floor-influenced; compare each median"
  echo "with the reported instrument floor ($FLOOR s). Timing includes process"
  echo "start; the table is best-of-9 on one machine in one session; ratios use"
  echo "medians; peak RSS, interposer, perf, and Valgrind runs are separate passes;"
  echo "and Valgrind cannot see RC imbalance."
  echo
  echo "## Conditions"
  echo
  echo "| item | value |"
  echo "|---|---|"
  echo "| machine | $MACHINE |"
  echo "| cores | $CORES |"
  echo "| kernel | $KERNEL |"
  echo "| distro | $DISTRO |"
  echo "| C compiler | $GCCV |"
  echo "| Rust compiler | $RUSTV |"
  echo "| Valgrind | $VGV |"
  echo "| perf | $PERFV |"
  echo "| seed | \`$SEED\` ($SEED_SIZE bytes, sha256 \`$SEED_SHA\`) |"
  echo "| compiler build | \`talma_assembler $SEED S4.o; cc -o S4 S4.o\` |"
  echo "| best-of | $N |"
  echo "| C flags | \`-O0\`, \`-O2\` |"
  echo "| Rust flags | \`-O\` |"
  echo "| benchmark run cap | $RUN_CAP bytes vmem (\`RLIMIT_AS\`, 32 GB) |"
  echo "| compile cap | $COMPILE_CAP bytes vmem (\`ulimit -v\`, 4 GB) |"
  echo "| benchmark time cap | $TIME_CAP s per process (\`RLIMIT_CPU\` and wall timeout) |"
  echo "| timing instrument | \`python3 time.perf_counter\` around one exec, best of $N |"
  echo "| quiet check | \`$(cat "$SCRATCH/quiet")\` |"
  echo "| instrument floor | $FLOOR s (empty C process, best of $N) |"
  echo "| peak RSS instrument | separate \`os.fork\`/\`os.wait4\` pass, \`ru_maxrss\` (KiB) |"
  echo
  echo "The timing instrument sees process start plus run and cannot separate user"
  echo "from system time. Peak RSS is the kernel's maximum resident set including"
  echo "loader/runtime and does not attribute RSS to a phase. The interposer counts"
  echo "malloc/free calls and requested bytes; it cannot attribute a missing free to"
  echo "a site or see an overread inside an allocation. Valgrind cannot see RC"
  echo "imbalance; its slowdown bars timing claims. perf stat counts retired user"
  echo "instructions; perf record samples hot sites and misses short phases."
  echo "Smallest-size rows can be floor-influenced: compare each median with the"
  echo "reported instrument floor ($FLOOR s) before reading ratios."
  echo
  echo "## Results (format_ops)"
  echo
  echo "Sizes are record counts; each record is 59 bytes (6 scalars + 5 signed"
  echo "integers, including runtime-constructed i64 min). Times in seconds; min,"
  echo "median, population variance over $N runs; ratios use medians."
  echo
  echo "| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |"
  echo "|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|"
  python3 - "$FORMFILE" <<'PY'
import sys
def v(s):
    p=s.split(); return float(p[0]),float(p[1]),float(p[2])
def rat(a,b): return "%.2fx"%(a/b)
for line in open(sys.argv[1]):
    size,t,c0,c2,rr=line.rstrip("\n").split("|")
    tmin,tmed,tvar=v(t); a0,a0m,a0v=v(c0); a2,a2m,a2v=v(c2); rmin,rmed,rvar=v(rr)
    print("| %s | %.6f | %.6f | %.3e | %.6f | %.6f | %.3e | %.6f | %.6f | %.3e | %.6f | %.6f | %.3e | %s | %s | %s |"
      %(size,tmin,tmed,tvar,a0,a0m,a0v,a2,a2m,a2v,rmin,rmed,rvar,rat(tmed,a0m),rat(tmed,a2m),rat(tmed,rmed)))
PY
  echo
  echo "## Results (build_fmt_s4)"
  echo
  echo "Sizes are record counts. The unchanged baseline source"
  echo "\`build_fmt/build_fmt.talma\` uses the raw \`appNum\` loop; this source uses"
  echo "\`formatInt\`. Times in seconds; min, median, population variance over $N"
  echo "runs; ratios use medians."
  echo
  echo "| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |"
  echo "|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|"
  python3 - "$BFFILE" <<'PY'
import sys
def v(s):
    p=s.split(); return float(p[0]),float(p[1]),float(p[2])
def rat(a,b): return "%.2fx"%(a/b)
for line in open(sys.argv[1]):
    size,t,c0,c2,rr=line.rstrip("\n").split("|")
    tmin,tmed,tvar=v(t); a0,a0m,a0v=v(c0); a2,a2m,a2v=v(c2); rmin,rmed,rvar=v(rr)
    print("| %s | %.6f | %.6f | %.3e | %.6f | %.6f | %.3e | %.6f | %.6f | %.3e | %.6f | %.6f | %.3e | %s | %s | %s |"
      %(size,tmin,tmed,tvar,a0,a0m,a0v,a2,a2m,a2v,rmin,rmed,rvar,rat(tmed,a0m),rat(tmed,a2m),rat(tmed,rmed)))
PY
  echo
  echo "## Scaling"
  echo
  python3 - "$FORMFILE" "$BFFILE" <<'PY'
import sys
for name,path in [("format_ops",sys.argv[1]),("build_fmt_s4",sys.argv[2])]:
    rows=[]
    for line in open(path):
        size,t,*_=line.rstrip("\n").split("|")
        rows.append((int(size),float(t.split()[1])))
    rows.sort()
    parts=["%d->%d: %.2fx"%(rows[i-1][0],rows[i][0],rows[i][1]/rows[i-1][1]) for i in range(1,len(rows))]
    print("%s Talma median ratio per size step: %s"%(name,"; ".join(parts)))
PY
  echo
  echo "## Raw control vs helper (A6/A7-style)"
  echo
  echo "\`format_ops\` formats the corpus with \`formatScalar\` and \`formatInt\`"
  echo "(direct helper calls); \`format_ops_raw\` writes the same fixed scalar"
  echo "pattern bytes and decimal digits with inline \`storeI8\`/\`idiv\`/\`irem\`"
  echo "code. The raw control is pattern-specific, not a general formatter."
  echo "\`perf stat -e instructions:u\` is min of 3; wall is best-of-$N. Output"
  echo "equality is checked with \`cmp\` before timing. Falsifier: delta per record"
  echo "varying with record count. Instrument limits: perf stat counts the full"
  echo "process including loader startup; wall time includes process start; neither"
  echo "isolates microarchitecture effects."
  echo
  echo "| records | format_ops instr | raw instr | delta instr | delta/record | format_ops wall med (s) | raw wall med (s) | raw/helper wall |"
  echo "|--:|--:|--:|--:|--:|--:|--:|--:|"
  python3 - "$A6FILE" <<'PY'
import sys
for line in open(sys.argv[1]):
    size,ins_s,ins_r,tw_s,tw_r=line.rstrip("\n").split("|")
    n=int(size); is_=int(ins_s); ir=int(ins_r)
    smed=float(tw_s.split()[1]); rmed=float(tw_r.split()[1])
    d=is_-ir
    print("| %d | %d | %d | %d | %.3f | %.6f | %.6f | %.2fx |"%(n,is_,ir,d,d/n,smed,rmed,rmed/smed))
PY
  echo
  if [ "$PERFSTAT_OK" -eq 1 ]; then
    echo "perf stat at largest format_ops size: \`perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- format_ops\` succeeded:"
    echo
    awk -F, '/cycles:u|instructions:u|cache-misses:u|branch-misses:u/ {gsub(/^ +| +$/, "", $1); printf "- %s %s\n", $3, $1}' "$SCRATCH/perf4.out"
    echo
  else
    echo "perf stat full event set at largest size: unavailable/failed on this host."
    echo
  fi
  echo "perf record at largest size: $([ "$PERFREC_OK" -eq 1 ] && echo 'succeeded (perf.data produced)' || echo "unavailable on this host ($PERFREC_MSG)")"
  echo "Limits: perf stat counts the full process including loader startup; neither"
  echo "perf instrument sees RC or heap correctness. perf record samples hot sites"
  echo "and misses short phases."
  echo
  echo "## Peak RSS (KiB)"
  echo
  echo "| workload | size | talma | c0 | c2 | rust |"
  echo "|---|--:|--:|--:|--:|--:|"
  python3 - "$RSSFILE" <<'PY'
import sys
from collections import OrderedDict
d=OrderedDict()
for line in open(sys.argv[1]):
    wl,size,impl,rss=line.rstrip("\n").split("|")
    d.setdefault((wl,size),{})[impl]=rss
for (wl,size),v in d.items():
    print("| %s | %s | %s | %s | %s | %s |"%(wl,size,v.get("talma","-"),v.get("c0","-"),v.get("c2","-"),v.get("rust","-")))
PY
  echo
  echo "## Allocation observables (interposer)"
  echo
  echo "\`LD_PRELOAD\` interposer reports \`M F LIVE BYTES\` (malloc count, free count,"
  echo "live count, requested bytes). Expected: w8_format_pure 0 0 0 0 (format"
  echo "helpers allocate nothing); w8_conv 1 1 0 26 (one 24+2 String cell);"
  echo "w4_bjq 1 1 0 48 (one 24+24 String cell); format_ops and format_ops_raw"
  echo "2 2 0 14400128 at 200000 records (buffer 14400064 + output 64);"
  echo "build_fmt_s4 2 2 0 9600128 at 200000 records (buffer 9600064 + output 64)."
  echo
  echo "| fixture | M F LIVE BYTES |"
  echo "|---|---|"
  while IFS='|' read -r name mb; do
    echo "| $name | $mb |"
  done < "$MBFILE"
  echo
  echo "## Valgrind memcheck"
  echo
  echo "Command: \`valgrind --leak-check=full --error-exitcode=99 <fixture>\`."
  echo "Version: \`$VGV\`. Fixture set: w1_scalar, w2_int, w3_nontrap, w8_conv,"
  echo "w4_bjq (spliced), format_ops at 200000 records, build_fmt_s4 at 200000"
  echo "records."
  echo
  sed 's/^/- /' "$VGFILE"
  echo
  echo "Valgrind cannot see RC imbalance (the interposer and dec-below-zero traps"
  echo "cover that) and its slowdown bars timing claims."
  echo
  echo "## Output equality"
  echo
  echo "Every format_ops and build_fmt_s4 size was checked before timing: raw"
  echo "stdout of Talma, C -O0, C -O2, and Rust compared byte-for-byte with \`cmp\`."
  echo "The raw control output matched format_ops at each size before timing."
} > "$REPORT"
echo
echo "wrote $REPORT"
