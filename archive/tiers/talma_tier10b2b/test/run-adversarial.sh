#!/usr/bin/env bash
# T10b2b adversarial test: verify the post-T10b2b checker rejects
# a deliberate type mismatch between two unrelated user-defined
# data types with the expected diagnostic.
#
# Three assertions:
#   (a) compilation fails (non-zero exit).
#   (b) stderr contains the expected error prefix and diagnostic.
#   (c) stdout has no complete `function %main` block — i.e. the
#       rejection happened before emit completed (compile-time,
#       not runtime).
#
# Pure exit-code-only check would pass for runtime crashes;
# substring-only check would pass for unrelated rejections (parse
# error, OOM); stdout-empty check ensures the rejection is
# genuinely from the type checker, not a later phase.

set -uo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/../assembler/target/release/talma_assembler"
FROZEN="$ROOT/frozen.clif"
TEST="$ROOT/test/typeerror.talma"

for f in "$ASM" "$FROZEN" "$TEST"; do
  if [[ ! -f "$f" ]]; then
    echo "missing: $f" >&2
    exit 2
  fi
done

SCRATCH=$(mktemp -d -t "talma-adv-XXXXXX")
trap 'rm -rf "$SCRATCH"' EXIT

# Build T10b2b.A from frozen.clif.
"$ASM" "$FROZEN" "$SCRATCH/t.o" >/dev/null 2>&1 || { echo "FAIL: assembler" >&2; exit 1; }
cc -o "$SCRATCH/t" "$SCRATCH/t.o" >/dev/null 2>&1 || { echo "FAIL: cc" >&2; exit 1; }

# Run on the test program.
set +e
"$SCRATCH/t" < "$TEST" > "$SCRATCH/out.clif" 2> "$SCRATCH/err"
exit_code=$?
set -e

# (a) compilation failed.
if [[ $exit_code -eq 0 ]]; then
  echo "FAIL: expected non-zero exit, got 0" >&2
  echo "stdout:" >&2
  cat "$SCRATCH/out.clif" >&2
  exit 1
fi

# (b) stderr contains expected substrings.
if ! grep -q "tier10b2b:" "$SCRATCH/err"; then
  echo "FAIL: stderr missing 'tier10b2b:' prefix" >&2
  echo "stderr was:" >&2
  cat "$SCRATCH/err" >&2
  exit 1
fi
if ! grep -q "argument type mismatch" "$SCRATCH/err"; then
  echo "FAIL: stderr missing 'argument type mismatch' diagnostic" >&2
  echo "stderr was:" >&2
  cat "$SCRATCH/err" >&2
  exit 1
fi

# (c) stdout has no complete function %main block.
if grep -q "^function %main" "$SCRATCH/out.clif"; then
  echo "FAIL: stdout contains 'function %main'; compilation did not stop early" >&2
  exit 1
fi

echo "ok: T10b2b adversarial test rejected with expected diagnostic"
