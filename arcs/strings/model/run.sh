#!/usr/bin/env bash
# Model corpus for the strings arc.
#
# Compiles each fixture in cases/ against the current compiler, splices it
# behind model/utf8.talma, and reports the verdict the fixture's exit code
# carries. The splice keeps the model corpus independent of module search;
# the fixtures do not declare a name utf8.talma declares.
#
# Stage 2 is a fire-on-fault arm. A case that passes is not evidence that the
# case discriminates; a case that FAILS under a decoder with the rule removed
# is. Three rule-drops are applied with sed to a copy of utf8.talma and each
# must be caught by a named case, with a match-nonempty assertion on the sed.
#
# Usage: bash arcs/strings/model/run.sh
# Exit: 0 iff every case passes and every mutation is caught.

set -euo pipefail

HERE=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SEED="$ROOT/current/frozen.clif"
SRC="$ROOT/current/src/compiler.talma"
LIB="$HERE/utf8.talma"

for f in "$ASM" "$SEED" "$SRC" "$LIB"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
done

SCRATCH=$(mktemp -d -t talma-strings-model-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

# Compile caps: the charter fixes 4 GB vmem for compiler and fixture compiles.
COMPILE_CAP=4000000

echo "strings model corpus (decoder: utf8.talma; compiler: current)"

# Use the compiler built by the consolidated gate when supplied. Standalone
# runs fall back to assembling and linking the current seed.
if [ -n "${TALMA_COMPILER:-}" ]; then
  [ -x "$TALMA_COMPILER" ] || { echo "TALMA_COMPILER is not executable" >&2; exit 2; }
  COMPILER=$TALMA_COMPILER
else
  ( ulimit -v $COMPILE_CAP; "$ASM" "$SEED" "$SCRATCH/P1B.o" ) >/dev/null 2>&1 \
    || { echo "assembler on current/frozen.clif failed" >&2; exit 2; }
  cc -o "$SCRATCH/P1B" "$SCRATCH/P1B.o" >/dev/null 2>&1 \
    || { echo "cc current compiler failed" >&2; exit 2; }
  COMPILER=$SCRATCH/P1B
fi

# Compile one source through the current compiler and link it.
# $1 = source, $2 = output binary. Returns nonzero on a compile failure.
build() {
  ( ulimit -v $COMPILE_CAP; "$COMPILER" < "$1" > "$SCRATCH/p.clif" 2>"$SCRATCH/p.err" )
  [ -s "$SCRATCH/p.clif" ] || return 1
  ( ulimit -v $COMPILE_CAP; "$ASM" "$SCRATCH/p.clif" "$SCRATCH/p.o" ) >/dev/null 2>&1 || return 1
  cc -o "$2" "$SCRATCH/p.o" >/dev/null 2>&1 || return 1
}

# run_case <fixture> <lib-or-mutated-lib> -> prints the exit code
run_case() {
  local fixture=$1 lib=$2 bin=$SCRATCH/case
  { printf '(trusted)\n'; cat "$lib"; echo; cat "$fixture"; } > "$SCRATCH/joined.talma"
  build "$SCRATCH/joined.talma" "$bin" || { echo "BUILD"; return; }
  set +e
  "$bin" >/dev/null 2>&1
  local rc=$?
  set -e
  echo "$rc"
}

fails=0

echo
echo "stage 1: model cases"
for f in "$HERE"/cases/c*.talma; do
  name=$(basename "$f" .talma)
  rc=$(run_case "$f" "$LIB")
  if [ "$rc" = "0" ]; then
    printf '  %-24s PASS\n' "$name"
  elif [ "$rc" = "BUILD" ]; then
    printf '  %-24s FAIL (did not compile)\n' "$name"
    fails=$((fails + 1))
  else
    printf '  %-24s FAIL (exit %s: case %s failed)\n' "$name" "$rc" "$rc"
    fails=$((fails + 1))
  fi
done

# Stage 2: fire-on-fault. Each entry is (label, sed expression, expected case
# name). The sed must change the file (match-nonempty), and the named case must
# fail under the mutated decoder. A mutation caught by nothing means the corpus
# has a dead case for that rule.
echo
echo "stage 2: fire-on-fault (each rule-drop must be caught by its case)"

fault() { # $1 label, $2 sed expr, $3 case file, $4 lib source to mutate
  local label=$1 expr=$2 casef=$3 base=$4
  sed "$expr" "$base" > "$SCRATCH/mut.talma"
  if cmp -s "$base" "$SCRATCH/mut.talma"; then
    printf '  %-24s FAIL (sed matched nothing; the rule text changed)\n' "$label"
    fails=$((fails + 1)); return
  fi
  local rc
  rc=$(run_case "$HERE/cases/$casef" "$SCRATCH/mut.talma")
  if [ "$rc" = "BUILD" ]; then
    printf '  %-24s FAIL (mutated decoder did not compile)\n' "$label"
    fails=$((fails + 1)); return
  fi
  if [ "$rc" = "0" ]; then
    printf '  %-24s FAIL (%s passed under the rule-drop; case is dead)\n' "$label" "$casef"
    fails=$((fails + 1))
  else
    printf '  %-24s ok (caught by %s, exit %s)\n' "$label" "$casef" "$rc"
  fi
}

# Overlong two-byte leads: 0x80..0xC1 must be rejected, so the lead test for a
# two-byte sequence is `< 194`, not `< 128`.
fault "overlong lead dropped" \
      's/(if (icmpLt b0 194)/(if (icmpLt b0 128)/' \
      c2_overlong.talma "$LIB"

# Surrogate range: ED must take only 80..9F as its second byte.
fault "surrogate bound dropped" \
      's/(iand (icmpGe b1 128) (icmpLe b1 159))/(isCont b1)/' \
      c3_surrogate.talma "$LIB"

# Truncation: with every per-sequence length check forced off, a truncated
# slice decodes as if the missing bytes were present.
fault "truncation check dropped" \
      's/(if (icmpGe (iadd i \([123]\)) n)/(if 0/' \
      c5_truncated.talma "$LIB"

echo
if [ "$fails" -eq 0 ]; then
  echo "model corpus: all cases pass, all rule-drops caught"
else
  echo "model corpus: $fails failure(s)" >&2
  exit 1
fi
