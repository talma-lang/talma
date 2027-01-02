#!/bin/sh
# talma_build.sh: compile, assemble, link, and atomically install a Talma root.
set -u

REPO=$(cd "$(dirname "$0")" && pwd) || {
  printf '%s\n' "talma_build.sh: usage: cannot resolve script directory" >&2
  exit 2
}

usage() {
  if [ "$#" -gt 0 ]; then
    printf '%s\n' "talma_build.sh: usage: $1" >&2
  else
    printf '%s\n' "talma_build.sh: usage: talma_build.sh [--target <id>] <root.talma> [-I <module-root>]... [-o <output>]" >&2
  fi
  exit 2
}

target_id_valid() {
  case "$1" in
    ''|*[!a-z0-9_-]*|-*|*-|*--*) return 1 ;;
  esac
  _tid_h=0
  _tid_r=$1
  while :; do
    case "$_tid_r" in
      *-*) _tid_h=$((_tid_h + 1)); _tid_r=${_tid_r#*-} ;;
      *) break ;;
    esac
  done
  [ "$_tid_h" -eq 2 ]
}

ROOT=
HAVE_ROOT=0
OUT=
HAVE_OUT=0
I_LIST=
TARGET=
HAVE_TARGET=0

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target)
      shift
      [ "$#" -gt 0 ] || usage "option --target requires an argument"
      [ -n "$1" ] || usage "empty --target argument"
      if [ "$HAVE_TARGET" -eq 1 ]; then
        usage "duplicate --target option"
      fi
      if ! target_id_valid "$1"; then
        usage "malformed --target identifier: $1"
      fi
      TARGET=$1
      HAVE_TARGET=1
      shift
      ;;
    -I)
      shift
      [ "$#" -gt 0 ] || usage "option -I requires an argument"
      [ -n "$1" ] || usage "empty -I argument"
      I_LIST="${I_LIST}-I
${1}
"
      shift
      ;;
    -o)
      shift
      [ "$#" -gt 0 ] || usage "option -o requires an argument"
      [ -n "$1" ] || usage "empty -o argument"
      if [ "$HAVE_OUT" -eq 1 ]; then
        usage "duplicate -o option"
      fi
      OUT=$1
      HAVE_OUT=1
      shift
      ;;
    -*)
      usage "unknown option: $1"
      ;;
    *)
      if [ "$HAVE_ROOT" -eq 1 ]; then
        usage "extra positional argument: $1"
      fi
      [ -n "$1" ] || usage "empty root argument"
      ROOT=$1
      HAVE_ROOT=1
      shift
      ;;
  esac
done

[ "$HAVE_ROOT" -eq 1 ] || usage "missing root file"

if [ "$HAVE_OUT" -eq 0 ]; then
  OUT="./$(basename "$ROOT" .talma)"
fi

if [ "$HAVE_TARGET" -eq 1 ]; then
  ARG_LIST="--target
$TARGET
-I
$REPO/platform/lib/targets/$TARGET
-I
$REPO/platform/lib
${I_LIST}-I
$REPO/collections/lib
-I
$REPO/stdlib/lib
"
  OLD_IFS=$IFS
  IFS='
'
  set -f
  # shellcheck disable=SC2086
  set -- $ARG_LIST
  IFS=$OLD_IFS
  set +f
  set -- "$@" "$ROOT"
else
  OLD_IFS=$IFS
  IFS='
'
  set -f
  # shellcheck disable=SC2086
  set -- $I_LIST
  IFS=$OLD_IFS
  set +f
  set -- "$@" -I "$REPO/collections/lib" -I "$REPO/stdlib/lib" "$ROOT"
fi

WORK=
INSTALL_TMP=

cleanup() {
  if [ -n "${INSTALL_TMP:-}" ]; then
    rm -f "$INSTALL_TMP" 2>/dev/null || true
  fi
  if [ -n "${WORK:-}" ]; then
    rm -rf "$WORK" 2>/dev/null || true
  fi
}

trap 'cleanup' EXIT
trap 'cleanup; exit 1' HUP INT TERM

if ! WORK=$(mktemp -d "${TMPDIR:-/tmp}/talma-build.XXXXXX"); then
  printf '%s\n' "talma_build.sh: output stage failed: cannot create temp directory in ${TMPDIR:-/tmp}" >&2
  exit 1
fi

if [ "$HAVE_TARGET" -eq 1 ]; then
  TRG_ROOT="$REPO/platform/lib/targets/$TARGET"
  if [ ! -f "$TRG_ROOT/target-id" ]; then
    printf '%s\n' "talma_build.sh: compile stage failed: target $TARGET missing $TRG_ROOT/target-id" >&2
    exit 1
  fi
  if [ ! -f "$TRG_ROOT/std/os.talma" ]; then
    printf '%s\n' "talma_build.sh: compile stage failed: target $TARGET missing $TRG_ROOT/std/os.talma" >&2
    exit 1
  fi
  TRG_ID=$(cat "$TRG_ROOT/target-id")
  TRG_LINES=$(wc -l < "$TRG_ROOT/target-id" | tr -d ' ')
  if [ "$TRG_ID" != "$TARGET" ] || [ "$TRG_LINES" -ne 1 ]; then
    printf '%s\n' "talma_build.sh: compile stage failed: target $TARGET target-id mismatch in $TRG_ROOT/target-id" >&2
    exit 1
  fi
  PROBE_SRC="$REPO/platform/probe/host_id.c"
  if ! command -v cc >/dev/null 2>&1; then
    printf '%s\n' "talma_build.sh: compile stage failed: host probe failed for target $TARGET: cc not found ($PROBE_SRC)" >&2
    exit 1
  fi
  if ! cc -o "$WORK/host_id" "$PROBE_SRC" >"$WORK/host_id.cc.out" 2>"$WORK/host_id.cc.err"; then
    printf '%s\n' "talma_build.sh: compile stage failed: host probe compile failed for target $TARGET: $PROBE_SRC" >&2
    exit 1
  fi
  HOST_ID=$("$WORK/host_id" 2>"$WORK/host_id.err")
  PROBE_RC=$?
  if [ "$PROBE_RC" -ne 0 ]; then
    printf '%s\n' "talma_build.sh: compile stage failed: host probe failed for target $TARGET: $PROBE_SRC (status $PROBE_RC)" >&2
    exit 1
  fi
  case "$HOST_ID" in
    '')
      printf '%s\n' "talma_build.sh: compile stage failed: host probe returned empty output for target $TARGET: $PROBE_SRC" >&2
      exit 1
      ;;
    *'
'*)
      printf '%s\n' "talma_build.sh: compile stage failed: host probe returned multi-line output for target $TARGET: $PROBE_SRC" >&2
      exit 1
      ;;
  esac
  if [ "$HOST_ID" != "$TARGET" ]; then
    printf '%s\n' "talma_build.sh: compile stage failed: host=$HOST_ID target=$TARGET host probe $PROBE_SRC" >&2
    exit 1
  fi
fi

if [ -n "${TALMA_COMPILER:-}" ]; then
  COMPILER=$TALMA_COMPILER
else
  COMPILER="$REPO/assembler/target/release/talma_compiler"
fi

if [ ! -f "$COMPILER" ] || [ ! -x "$COMPILER" ]; then
  printf '%s\n' "talma_build.sh: compile stage failed: compiler missing or not executable: $COMPILER" >&2
  exit 1
fi

( ulimit -v 4000000; "$COMPILER" "$@" ) > "$WORK/out.clif"
COMPILE_RC=$?
if [ "$COMPILE_RC" -ne 0 ]; then
  printf '%s\n' "talma_build.sh: compile stage failed: $COMPILER (status $COMPILE_RC)" >&2
  exit 1
fi

ASM="$REPO/assembler/target/release/talma_assembler"
if [ ! -f "$ASM" ] || [ ! -x "$ASM" ]; then
  printf '%s\n' "talma_build.sh: assemble stage failed: assembler missing or not executable: $ASM" >&2
  exit 1
fi

if [ "$HAVE_TARGET" -eq 1 ]; then
  ( ulimit -v 4000000; "$ASM" --target "$TARGET" "$WORK/out.clif" "$WORK/out.o" )
else
  ( ulimit -v 4000000; "$ASM" "$WORK/out.clif" "$WORK/out.o" )
fi
ASSEMBLE_RC=$?
if [ "$ASSEMBLE_RC" -ne 0 ]; then
  printf '%s\n' "talma_build.sh: assemble stage failed: $ASM (status $ASSEMBLE_RC)" >&2
  exit 1
fi

if ! command -v cc >/dev/null 2>&1; then
  printf '%s\n' "talma_build.sh: link stage failed: cc not found on PATH" >&2
  exit 1
fi

cc -o "$WORK/prog" "$WORK/out.o"
LINK_RC=$?
if [ "$LINK_RC" -ne 0 ]; then
  printf '%s\n' "talma_build.sh: link stage failed: cc (status $LINK_RC)" >&2
  exit 1
fi

OUT_PARENT=$(dirname "$OUT")
case "$OUT" in
  "") printf '%s\n' "talma_build.sh: output stage failed: empty output path" >&2; exit 1 ;;
  */) printf '%s\n' "talma_build.sh: output stage failed: output path ends in /: $OUT" >&2; exit 1 ;;
esac
if [ -d "$OUT" ]; then
  printf '%s\n' "talma_build.sh: output stage failed: output is a directory: $OUT" >&2
  exit 1
fi
if [ ! -d "$OUT_PARENT" ]; then
  printf '%s\n' "talma_build.sh: output stage failed: output parent does not exist: $OUT" >&2
  exit 1
fi
if ! INSTALL_TMP=$(mktemp "$OUT_PARENT/.talma-build-install.XXXXXX"); then
  printf '%s\n' "talma_build.sh: output stage failed: cannot create install temp for $OUT" >&2
  exit 1
fi
if ! cp -p "$WORK/prog" "$INSTALL_TMP"; then
  printf '%s\n' "talma_build.sh: output stage failed: cannot copy program to install temp for $OUT" >&2
  exit 1
fi
if ! mv -f "$INSTALL_TMP" "$OUT"; then
  printf '%s\n' "talma_build.sh: output stage failed: cannot install output: $OUT" >&2
  exit 1
fi
INSTALL_TMP=
exit 0
