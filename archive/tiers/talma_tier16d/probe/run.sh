#!/usr/bin/env bash
# run.sh <program.talma> : compile via parent P, assemble, run, print exit code
set -uo pipefail
ASM="${TALMA_ASSEMBLER:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null || pwd)/assembler/target/release/talma_assembler}"
P=/tmp/t16d_probe/P
prog="$1"
out=/tmp/t16d_probe/work
"$P" < "$prog" > "$out.clif" 2>"$out.err"
if [ ! -s "$out.clif" ]; then echo "COMPILE-FAIL: $(head -3 $out.err)"; exit 99; fi
"$ASM" "$out.clif" "$out.o" >/dev/null 2>"$out.aerr" || { echo "ASM-FAIL: $(head -3 $out.aerr)"; exit 98; }
cc -o "$out.bin" "$out.o" >/dev/null 2>&1 || { echo "CC-FAIL"; exit 97; }
"$out.bin"; echo "EXIT=$?"
