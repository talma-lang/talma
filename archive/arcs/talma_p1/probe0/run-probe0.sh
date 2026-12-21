#!/usr/bin/env bash
# Probe-0 runner — the header-consumer probe (polymorphism arc, pre-P1).
#
# Builds the COMMITTED T23.A from talma_tier23/frozen.clif (the frozen tier
# binary — the probe modifies no compiler source; source stays byte-identical
# to tier23-frozen), compiles the three fixtures, and fires them under the
# standing instruments in CAGED runs (hard ulimit -v):
#
#   (P0-1) probe0_dispatch        -> exit 42, interposer MFL live == 1
#          (tag values 100/101/102, sizes 16/8/16, nil == immediate 1,
#           LSB-skip leg, walker dispatch reclaims all cells)
#   (P0-2) probe0_decguard_fires  -> exit 135 (dec-below-zero fires THROUGH
#          the dispatch — fire-on-fault, gate-is-live)
#   (P0-3) probe0_closure_default -> exit 66, interposer MFL live == 2
#          (CLOSURE tag 1 takes the default leg on a live cell; closure
#           record intentionally leaks)
#
# ACHIEVED-VS-SIMULATED: green here validates the MECHANISM (type_tag/Size
# values + the talmaDropAny dispatch shape) on hand-erased cells. It does NOT
# prove existential RC — no skolem, no generics-produced shape, no static gate
# is exercised. See PROBE0_HEADER_CONSUMER_FINDING.md.

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
FROZEN="$ROOT/talma_tier23/frozen.clif"
FIX="$ROOT/talma_p1/probe0"
CAGE_KB=524288   # 512 MB hard vmem cap per run (caged-run discipline)

for f in "$ASM" "$FROZEN"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-probe0-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

step() { printf '  %-58s' "$1"; }
ok()   { printf '\033[32mok\033[0m\n'; }
fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }

echo "Probe-0 (header-consumer probe; compiler = committed T23.A from tier23/frozen.clif)"

step "(0) build T23.A from tier23/frozen.clif"
"$ASM" "$FROZEN" "$SCRATCH/T.o" >/dev/null 2>&1 || fail "assembler on tier23/frozen.clif"
cc -o "$SCRATCH/T" "$SCRATCH/T.o" >/dev/null 2>&1 || fail "cc T23.A"
ok

# malloc/free interposer (the R1 MFL pattern from check-step.sh)
cat > "$SCRATCH/mc.c" <<'EOF'
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
static long n=0,f=0; static void*(*rm)(size_t); static void(*rf)(void*);
void* malloc(size_t s){ if(!rm) rm=dlsym(RTLD_NEXT,"malloc"); n++; return rm(s); }
void free(void*p){ if(!rf) rf=dlsym(RTLD_NEXT,"free"); if(p)f++; rf(p); }
__attribute__((destructor)) static void rep(){ fprintf(stderr,"MFL %ld %ld %ld\n",n,f,n-f); }
EOF
cc -shared -fPIC -o "$SCRATCH/mc.so" "$SCRATCH/mc.c" -ldl >/dev/null 2>&1 || fail "interposer build failed"

# compile fixture -> binary; sets BIN
buildfix() { # $1 = fixture path, $2 = name
  "$SCRATCH/T" < "$1" > "$SCRATCH/$2.clif" 2>"$SCRATCH/$2.err" || fail "$2: compile failed: $(head -3 "$SCRATCH/$2.err")"
  [ -s "$SCRATCH/$2.clif" ] || fail "$2: empty clif: $(head -3 "$SCRATCH/$2.err")"
  "$ASM" "$SCRATCH/$2.clif" "$SCRATCH/$2.o" >/dev/null 2>&1 || fail "$2: assembler"
  cc -o "$SCRATCH/$2" "$SCRATCH/$2.o" >/dev/null 2>&1 || fail "$2: cc"
}

# run caged with interposer; sets EC and LIVE
cagedrun() { # $1 = binary name
  set +e
  ( ulimit -v $CAGE_KB; LD_PRELOAD="$SCRATCH/mc.so" "$SCRATCH/$1" ) 2>"$SCRATCH/$1.run"
  EC=$?
  set -e
  LIVE=$(grep '^MFL' "$SCRATCH/$1.run" | awk '{print $4}')
  MALLOCS=$(grep '^MFL' "$SCRATCH/$1.run" | awk '{print $2}')
  FREES=$(grep '^MFL' "$SCRATCH/$1.run" | awk '{print $3}')
}

step "(P0-1a) dispatch fixture: tags/sizes/LSB/dispatch -> exit 42"
buildfix "$FIX/probe0_dispatch.talma" "p1"
cagedrun "p1"
[ "$EC" -eq 42 ] || fail "probe0_dispatch exited $EC, expected 42 (81-83 tag, 84 nil, 85-87 size, 91 LSB, 92-94 dispatch)"
ok

step "(P0-1b) dispatch fixture: MFL mallocs=6 frees=5 live=1"
[ "$MALLOCS" -eq 6 ] || fail "probe0_dispatch mallocs=$MALLOCS, expected 6 (zero-alloc Nil broken, or extra hidden alloc)"
[ "$FREES" -eq 5 ] || fail "probe0_dispatch frees=$FREES, expected 5 (walker dispatch did not reclaim every cell)"
[ "$LIVE" -eq 1 ] || fail "probe0_dispatch live=$LIVE, expected 1 (the raw buf only)"
ok

step "(P0-2) dec-guard fires THROUGH dispatch -> exit 135"
buildfix "$FIX/probe0_decguard_fires.talma" "p2"
cagedrun "p2"
[ "$EC" -eq 135 ] || fail "probe0_decguard_fires exited $EC, expected 135 (exit 9 = instrument did NOT fire under the dispatch entry — dead boundary)"
ok

step "(P0-3a) closure default leg (live cell, tag 1) -> exit 66"
buildfix "$FIX/probe0_closure_default.talma" "p3"
cagedrun "p3"
[ "$EC" -eq 66 ] || fail "probe0_closure_default exited $EC, expected 66 (71 size, 72 default leg not taken)"
ok

step "(P0-3b) closure fixture: MFL live=2 (buf + intentionally-leaked record)"
[ "$LIVE" -eq 2 ] || fail "probe0_closure_default live=$LIVE, expected 2"
ok

echo "Probe-0 green. Scope of the claim: MECHANISM validated (tag/Size values +"
echo "dispatch shape) on hand-erased cells — NOT existential RC proven. See"
echo "PROBE0_HEADER_CONSUMER_FINDING.md."
