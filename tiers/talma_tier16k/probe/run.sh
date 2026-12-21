#!/usr/bin/env bash
set -uo pipefail
ASM="${TALMA_ASSEMBLER:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null || pwd)/assembler/target/release/talma_assembler}"
BIN="${BIN:-/tmp/t16i_probe/P}"
prog="$1"; out=/tmp/t16i_probe/work
"$BIN" < "$prog" > "$out.clif" 2>"$out.err"
[ -s "$out.clif" ] || { echo "COMPILE-FAIL: $(head -3 $out.err)"; exit 99; }
"$ASM" "$out.clif" "$out.o" >/dev/null 2>"$out.aerr" || { echo "ASM-FAIL: $(head -3 $out.aerr)"; exit 98; }
cc -o "$out.bin" "$out.o" >/dev/null 2>&1 || { echo "CC-FAIL"; exit 97; }
"$out.bin"; echo "EXIT=$?"
