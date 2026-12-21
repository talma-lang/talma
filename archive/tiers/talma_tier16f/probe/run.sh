#!/usr/bin/env bash
# BIN=<compiler> ./run.sh prog.talma — compile/assemble/run, print exit.
set -uo pipefail
ASM="${TALMA_ASSEMBLER:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null || pwd)/assembler/target/release/talma_assembler}"
BIN="${BIN:?set BIN to a compiler binary}"
prog="$1"; out=$(mktemp -d)/w
"$BIN" < "$prog" > "$out.clif" 2>"$out.err" || { echo "COMPILE-FAIL: $(head -3 $out.err)"; exit 99; }
[ -s "$out.clif" ] || { echo "COMPILE-EMPTY: $(head -3 $out.err)"; exit 99; }
"$ASM" "$out.clif" "$out.o" >/dev/null 2>&1 || { echo "ASM-FAIL"; exit 98; }
cc -o "$out.bin" "$out.o" >/dev/null 2>&1 || { echo "CC-FAIL"; exit 97; }
"$out.bin"; echo "EXIT=$?"
