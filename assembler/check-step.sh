#!/usr/bin/env bash
# Fast regression checks for talma_assembler: dependency resolution, toolchain
# pin, opt-level override, verifier error format, and rejection fault arms.

set -u
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(cd "$(dirname "$0")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
FROZEN="$ROOT/current/frozen.clif"
VERIFY_FIXTURE="$ROOT/assembler/tests/verify_error.clif"

for f in "$ROOT" "$ASM" "$FROZEN" "$VERIFY_FIXTURE"; do
  if [ ! -e "$f" ]; then
    printf 'assembler check: missing required path: %s\n' "$f" >&2
    exit 2
  fi
done
if [ ! -x "$ASM" ]; then
  printf 'assembler check: assembler is not executable: %s\n' "$ASM" >&2
  exit 2
fi

TMP=$(mktemp -d "${TMPDIR:-/tmp}/talma-assembler-check.XXXXXX") || {
  printf 'assembler check: cannot create temporary directory\n' >&2
  exit 2
}

cleanup() {
  rm -rf "$TMP" 2>/dev/null || true
}
trap cleanup EXIT HUP INT TERM

step() { printf '  %-55s' "$1"; }
ok()   { printf 'ok\n'; }
fail() { printf 'FAIL\n'; }
bad()  { printf '    %s\n' "$1" >&2; }

FAILED=0
run_check() { # $1=name $2=function [args...]
  local name=$1 fn=$2
  shift 2
  step "$name"
  if "$fn" "$@"; then
    ok
  else
    fail
    FAILED=$((FAILED + 1))
  fi
}

cranelift_version() { # $1=Cargo.toml path
  python3 - "$1" <<'PY'
import re
import sys

path = sys.argv[1]
try:
    text = open(path, encoding="utf-8").read()
except OSError as exc:
    raise SystemExit(f"cannot read {path}: {exc}")
parts = text.split("[dependencies]", 1)
if len(parts) != 2:
    raise SystemExit(f"{path}: missing [dependencies] table")
dependencies = parts[1].split("\n[", 1)[0]
required = (
    "cranelift-codegen",
    "cranelift-module",
    "cranelift-native",
    "cranelift-object",
    "cranelift-reader",
)
versions = []
for crate in required:
    match = re.search(
        rf'(?m)^[ \t]*{re.escape(crate)}[ \t]*=[ \t]*"([^"]+)"',
        dependencies,
    )
    if not match:
        raise SystemExit(f"{path}: missing direct dependency {crate}")
    version = match.group(1)
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.-]+)?", version):
        raise SystemExit(f"{path}: {crate} has malformed version {version!r}")
    versions.append(version)
if len(set(versions)) != 1:
    raise SystemExit(f"{path}: direct cranelift versions disagree: {versions}")
print(versions[0])
PY
}

deps_check() { # $1=Cargo.toml path $2=Cargo.lock path
  local expected
  if ! expected=$(cranelift_version "$1"); then
    return 1
  fi
  python3 - "$2" "$expected" <<'PY'
import re
import sys

path, expected = sys.argv[1:3]
try:
    text = open(path, encoding="utf-8").read()
except OSError as exc:
    raise SystemExit(f"cannot read {path}: {exc}")
blocks = text.split("[[package]]")[1:]
crane = []
for block in blocks:
    name = re.search(r'^name = "([^"]+)"', block, re.M)
    version = re.search(r'^version = "([^"]+)"', block, re.M)
    if name and name.group(1).startswith("cranelift"):
        if not version:
            raise SystemExit(f"cranelift package {name.group(1)} has no version")
        crane.append((name.group(1), version.group(1)))
required = {
    "cranelift-codegen",
    "cranelift-module",
    "cranelift-native",
    "cranelift-object",
    "cranelift-reader",
}
missing = sorted(required - {name for name, _ in crane})
if missing:
    raise SystemExit("missing direct cranelift packages: " + ", ".join(missing))
bad = [(name, version) for name, version in crane if version != expected]
if bad:
    raise SystemExit(
        f"cranelift packages not at {expected}: "
        + ", ".join(f"{name} {version}" for name, version in bad)
    )
PY
}

mutate_dependency_manifest() { # $1=source $2=destination $3=mismatch|malformed
  python3 - "$1" "$2" "$3" <<'PY'
import re
import sys

src, dst, mode = sys.argv[1:4]
text = open(src, encoding="utf-8").read()
required = (
    "cranelift-codegen",
    "cranelift-module",
    "cranelift-native",
    "cranelift-object",
    "cranelift-reader",
)
crates = required if mode == "mismatch" else ("cranelift-codegen",)
replacement = "0.0.0" if mode == "mismatch" else "not-a-version"
if mode not in {"mismatch", "malformed"}:
    raise SystemExit(f"unknown manifest mutation mode: {mode}")
for crate in crates:
    pattern = rf'(?m)^([ \t]*{re.escape(crate)}[ \t]*=[ \t]*")[^"]+(")'
    text, count = re.subn(pattern, rf'\g<1>{replacement}\g<2>', text, count=1)
    if count != 1:
        raise SystemExit(f"manifest fault mutation matched nothing for {crate}")
open(dst, "w", encoding="utf-8").write(text)
PY
}

corrupt_lock() { # $1=source lock $2=destination corrupted copy
  python3 - "$1" "$2" <<'PY'
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
new, count = re.subn(
    r'(name = "cranelift-codegen"\nversion = ")[^"]+(")',
    r'\g<1>0.0.0\g<2>',
    text,
    count=1,
)
if count != 1:
    raise SystemExit("lock fault mutation matched nothing")
open(dst, "w", encoding="utf-8").write(new)
PY
}

toolchain_file_check() { # $1=rust-toolchain.toml path
  python3 - "$1" <<'PY'
import re
import sys

path = sys.argv[1]
try:
    text = open(path, encoding="utf-8").read()
except OSError as exc:
    raise SystemExit(f"cannot read {path}: {exc}")
if not re.search(r'^\s*\[toolchain\]\s*$', text, re.M):
    raise SystemExit(f"{path}: missing [toolchain] table")
match = re.search(r'^\s*channel\s*=\s*"([^"]+)"\s*$', text, re.M)
if not match:
    raise SystemExit(f"{path}: missing channel setting")
if match.group(1) != "1.99.1":
    raise SystemExit(
        f"{path}: channel is {match.group(1)!r}, expected '1.99.1'"
    )
PY
}

ci_file_check() { # $1=ci.yml path
  local path=$1
  if [ ! -f "$path" ]; then
    bad "missing CI file: $path"
    return 1
  fi
  if grep -Fq 'dtolnay/rust-toolchain@stable' "$path"; then
    bad "$path uses dtolnay/rust-toolchain@stable"
    return 1
  fi
  if ! grep -Eq 'toolchain:[[:space:]]*"?1\.99\.1"?[[:space:]]*$' "$path"; then
    bad "$path does not select toolchain 1.99.1"
    return 1
  fi
  return 0
}

corrupt_toolchain() { # $1=source $2=destination corrupted copy
  python3 - "$1" "$2" <<'PY'
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
new, count = re.subn(
    r'(^\s*channel\s*=\s*")[^"]+(")',
    r'\g<1>1.98.0\g<2>',
    text,
    count=1,
    flags=re.M,
)
if count != 1:
    raise SystemExit("toolchain fault mutation matched nothing")
open(dst, "w", encoding="utf-8").write(new)
PY
}

corrupt_ci() { # $1=source $2=destination corrupted copy
  python3 - "$1" "$2" <<'PY'
import sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
new = text.replace("dtolnay/rust-toolchain@master", "dtolnay/rust-toolchain@stable")
new = new.replace("toolchain: 1.99.1", "toolchain: 1.98.0")
if new == text:
    raise SystemExit("CI fault mutation matched nothing")
open(dst, "w", encoding="utf-8").write(new)
PY
}

check_dependencies() {
  local rc=0
  local manifest="$ROOT/assembler/Cargo.toml"
  local lock="$ROOT/assembler/Cargo.lock"
  if ! deps_check "$manifest" "$lock"; then
    bad "assembler/Cargo.lock dependency resolution check failed"
    rc=1
  fi
  if [ "$rc" -eq 0 ]; then
    if ! corrupt_lock "$lock" "$TMP/Cargo.lock.bad"; then
      bad "could not build corrupted Cargo.lock copy"
      rc=1
    elif deps_check "$manifest" "$TMP/Cargo.lock.bad" >/dev/null 2>&1; then
      bad "dependency check did not reject corrupted Cargo.lock copy"
      rc=1
    fi
  fi
  if [ "$rc" -eq 0 ]; then
    if ! mutate_dependency_manifest "$manifest" "$TMP/Cargo.toml.mismatch" mismatch; then
      bad "could not build Cargo.toml/lock mismatch copy"
      rc=1
    elif deps_check "$TMP/Cargo.toml.mismatch" "$lock" >/dev/null 2>&1; then
      bad "dependency check did not reject Cargo.toml/lock version mismatch"
      rc=1
    fi
    if ! mutate_dependency_manifest "$manifest" "$TMP/Cargo.toml.malformed" malformed; then
      bad "could not build malformed Cargo.toml copy"
      rc=1
    elif deps_check "$TMP/Cargo.toml.malformed" "$lock" >/dev/null 2>&1; then
      bad "dependency check did not reject malformed expected version"
      rc=1
    fi
  fi
  return "$rc"
}

check_toolchain() {
  local rc=0
  if ! toolchain_file_check "$ROOT/rust-toolchain.toml"; then
    bad "root rust-toolchain.toml does not request 1.99.1"
    rc=1
  fi
  if ! ci_file_check "$ROOT/.github/workflows/ci.yml"; then
    bad "CI toolchain selection check failed"
    rc=1
  fi
  local rustc_out rustc_rc=0
  rustc_out=$( cd "$ROOT" && rustc --version 2>&1 ) || rustc_rc=$?
  if [ "$rustc_rc" -ne 0 ] || ! printf '%s\n' "$rustc_out" | grep -Eq '^rustc 1\.99\.1 '; then
    bad "rustc --version from repository root reported: $rustc_out"
    rc=1
  fi
  if [ "$rc" -eq 0 ]; then
    if ! corrupt_toolchain "$ROOT/rust-toolchain.toml" "$TMP/rust-toolchain.toml.bad"; then
      bad "could not build corrupted rust-toolchain.toml copy"
      rc=1
    elif toolchain_file_check "$TMP/rust-toolchain.toml.bad" >/dev/null 2>&1; then
      bad "toolchain check did not reject corrupted rust-toolchain.toml copy"
      rc=1
    fi
    if ! corrupt_ci "$ROOT/.github/workflows/ci.yml" "$TMP/ci.yml.bad"; then
      bad "could not build corrupted ci.yml copy"
      rc=1
    elif ci_file_check "$TMP/ci.yml.bad" >/dev/null 2>&1; then
      bad "toolchain check did not reject corrupted ci.yml copy"
      rc=1
    fi
  fi
  return "$rc"
}

check_opt_positive() {
  local rc=0
  local r_default r_speed r_none r_sas
  ( unset TALMA_ASM_OPT_LEVEL; ulimit -v 4000000; \
      "$ASM" "$FROZEN" "$TMP/default.o" ) \
      >"$TMP/default.stdout" 2>"$TMP/default.stderr"
  r_default=$?
  if [ "$r_default" -ne 0 ]; then
    bad "default assembly exited $r_default: $(head -1 "$TMP/default.stderr")"
    rc=1
  fi
  ( ulimit -v 4000000; env TALMA_ASM_OPT_LEVEL=speed \
      "$ASM" "$FROZEN" "$TMP/speed.o" ) \
      >"$TMP/speed.stdout" 2>"$TMP/speed.stderr"
  r_speed=$?
  if [ "$r_speed" -ne 0 ]; then
    bad "TALMA_ASM_OPT_LEVEL=speed exited $r_speed: $(head -1 "$TMP/speed.stderr")"
    rc=1
  fi
  if [ "$r_default" -eq 0 ] && [ "$r_speed" -eq 0 ]; then
    if ! cmp -s "$TMP/default.o" "$TMP/speed.o"; then
      bad "default object differs from TALMA_ASM_OPT_LEVEL=speed object"
      rc=1
    fi
  fi
  ( ulimit -v 4000000; env TALMA_ASM_OPT_LEVEL=none \
      "$ASM" "$FROZEN" "$TMP/none.o" ) \
      >"$TMP/none.stdout" 2>"$TMP/none.stderr"
  r_none=$?
  if [ "$r_none" -ne 0 ]; then
    bad "TALMA_ASM_OPT_LEVEL=none exited $r_none: $(head -1 "$TMP/none.stderr")"
    rc=1
  fi
  if [ "$r_default" -eq 0 ] && [ "$r_none" -eq 0 ]; then
    if cmp -s "$TMP/default.o" "$TMP/none.o"; then
      bad "TALMA_ASM_OPT_LEVEL=none object is byte-identical to default object"
      rc=1
    fi
  fi
  ( ulimit -v 4000000; env TALMA_ASM_OPT_LEVEL=speed_and_size \
      "$ASM" "$FROZEN" "$TMP/sas.o" ) \
      >"$TMP/sas.stdout" 2>"$TMP/sas.stderr"
  r_sas=$?
  if [ "$r_sas" -ne 0 ]; then
    bad "TALMA_ASM_OPT_LEVEL=speed_and_size exited $r_sas: $(head -1 "$TMP/sas.stderr")"
    rc=1
  fi
  return "$rc"
}

check_opt_failure() {
  local rc=0
  local status
  ( ulimit -v 4000000; env TALMA_ASM_OPT_LEVEL=bogus \
      "$ASM" "$FROZEN" "$TMP/bogus.o" ) \
      >"$TMP/bogus.stdout" 2>"$TMP/bogus.stderr"
  status=$?
  if [ "$status" -eq 0 ]; then
    bad "TALMA_ASM_OPT_LEVEL=bogus exited 0"
    rc=1
  fi
  if ! grep -Fq 'TALMA_ASM_OPT_LEVEL' "$TMP/bogus.stderr"; then
    bad "bogus stderr does not name TALMA_ASM_OPT_LEVEL: $(head -1 "$TMP/bogus.stderr")"
    rc=1
  fi
  if ! grep -Fq 'must be none, speed, or speed_and_size' "$TMP/bogus.stderr"; then
    bad "bogus stderr does not name the accepted values: $(head -1 "$TMP/bogus.stderr")"
    rc=1
  fi
  return "$rc"
}

check_error_format() {
  local rc=0
  local status
  ( ulimit -v 4000000; \
      "$ASM" "$VERIFY_FIXTURE" "$TMP/verify_error.o" ) \
      >"$TMP/verify.stdout" 2>"$TMP/verify.stderr"
  status=$?
  if [ "$status" -eq 0 ]; then
    bad "verifier-failure fixture exited 0"
    rc=1
  fi
  if ! grep -Fq 'VerifierError' "$TMP/verify.stderr"; then
    bad "verifier-failure stderr lacks VerifierError: $(head -1 "$TMP/verify.stderr")"
    rc=1
  fi
  if ! grep -Fq 'result 0 has type i32, must match function signature of i64' "$TMP/verify.stderr"; then
    bad "verifier-failure stderr lacks the typed result detail"
    rc=1
  fi
  return "$rc"
}

HOST_S=$(uname -s 2>/dev/null || echo unknown)
HOST_M=$(uname -m 2>/dev/null || echo unknown)
case "$HOST_S:$HOST_M" in
  Linux:x86_64)
    HOST_ID=linux-glibc-x86_64
    OTHER_ID=linux-glibc-aarch64
    ;;
  Linux:aarch64)
    HOST_ID=linux-glibc-aarch64
    OTHER_ID=linux-glibc-x86_64
    ;;
  *)
    HOST_ID=
    OTHER_ID=
    ;;
esac

asm_base_text() {
  cat <<'CEOF'
;@data msg "ok"
function %main() -> i32 system_v {
block0:
    v0 = iconst.i32 0
    return v0
}
CEOF
}

asm_write_base() { # $1=path
  asm_base_text > "$1"
}

asm_write_marked() { # $1=path $2=target-id
  { printf ';@target %s\n' "$2"; asm_base_text; } > "$1"
}

asm_prep_pre() { # $1=file
  printf 'KEEP\n' > "$1"
  chmod 600 "$1"
}

asm_check_pre() { # $1=file
  [ -f "$1" ] && [ "$(cat "$1")" = "KEEP" ] && [ "$(stat -c '%a' "$1")" = "600" ]
}

asm_fail_arm() { # label pre n1 n2 n3 args...
  local label=$1 pre=$2 n1=$3 n2=$4 n3=$5
  shift 5
  local so="$TMP/${label}.stdout" se="$TMP/${label}.stderr"
  ( ulimit -v 4000000; timeout 10 "$ASM" "$@" ) >"$so" 2>"$se"
  local rc=$?
  [ "$rc" -ne 0 ] || { bad "$label unexpectedly exited 0"; return 1; }
  grep -Fq -- "$n1" "$se" || { bad "$label stderr missing '$n1': $(head -1 "$se")"; return 1; }
  if [ -n "$n2" ]; then
    grep -Fq -- "$n2" "$se" || { bad "$label stderr missing '$n2': $(head -1 "$se")"; return 1; }
  fi
  if [ -n "$n3" ]; then
    grep -Fq -- "$n3" "$se" || { bad "$label stderr missing '$n3': $(head -1 "$se")"; return 1; }
  fi
  if [ -n "$pre" ]; then
    asm_check_pre "$pre" || { bad "$label pre-existing output changed"; return 1; }
  fi
  return 0
}

asm_scratch_build() { # $1=source $2=dir $3=bin-name
  local src=$1 dir=$2 bin=$3
  rm -rf "$dir"
  mkdir -p "$dir/src"
  cp "$src" "$dir/src/main.rs"
  if [ -f "$ROOT/assembler/src/inline_pass.rs" ]; then
    cp "$ROOT/assembler/src/inline_pass.rs" "$dir/src/inline_pass.rs"
  fi
  sed "s/^name = \"talma_assembler\"\$/name = \"$bin\"/" "$ROOT/assembler/Cargo.toml" > "$dir/Cargo.toml"
  if cmp -s "$ROOT/assembler/Cargo.toml" "$dir/Cargo.toml"; then
    bad "scratch manifest bin rename matched nothing"
    return 1
  fi
  cp "$ROOT/assembler/Cargo.lock" "$dir/Cargo.lock"
  if ! ( cd "$ROOT" && CARGO_TARGET_DIR="$TMP/asm_cargo_target" timeout 180 cargo build --release --locked --offline --manifest-path "$dir/Cargo.toml" ) >"$TMP/cargo_${bin}.log" 2>&1; then
    bad "scratch cargo build failed for $bin: $(tail -2 "$TMP/cargo_${bin}.log" | tr '\n' ' ')"
    return 1
  fi
  cp "$TMP/asm_cargo_target/release/$bin" "$dir/$bin"
  chmod 755 "$dir/$bin"
  [ -x "$dir/$bin" ] || { bad "scratch binary missing: $dir/$bin"; return 1; }
  return 0
}

check_target_positive() {
  if [ -z "$HOST_ID" ]; then
    printf '    skip host-dependent target positive arms: unsupported host %s %s\n' "$HOST_S" "$HOST_M"
    return 0
  fi
  local d="$TMP/positive"
  rm -rf "$d"
  mkdir -p "$d"
  local clif="$d/t.clif"
  asm_write_base "$clif"
  ( ulimit -v 4000000; "$ASM" --target "$HOST_ID" "$clif" "$d/flag.o" ) >"$d/flag.out" 2>"$d/flag.err"
  [ $? -eq 0 ] || { bad "positive --target $HOST_ID failed: $(head -1 "$d/flag.err")"; return 1; }
  asm_write_marked "$clif" "$HOST_ID"
  ( ulimit -v 4000000; "$ASM" "$clif" "$d/dir.o" ) >"$d/dir.out" 2>"$d/dir.err"
  [ $? -eq 0 ] || { bad "positive ;@target $HOST_ID failed: $(head -1 "$d/dir.err")"; return 1; }
  ( ulimit -v 4000000; "$ASM" --target "$HOST_ID" "$clif" "$d/both.o" ) >"$d/both.out" 2>"$d/both.err"
  [ $? -eq 0 ] || { bad "positive --target + ;@target $HOST_ID failed: $(head -1 "$d/both.err")"; return 1; }
  cmp -s "$d/flag.o" "$d/dir.o" || { bad "positive flag object differs from directive object"; return 1; }
  cmp -s "$d/flag.o" "$d/both.o" || { bad "positive flag object differs from flag+directive object"; return 1; }
  cc -o "$d/prog" "$d/flag.o" >/dev/null 2>&1 || { bad "positive object link failed"; return 1; }
  ( ulimit -v 4000000; timeout 10 "$d/prog" ) >/dev/null 2>"$d/prog.err"
  [ $? -eq 0 ] || { bad "positive linked program failed: $(head -1 "$d/prog.err")"; return 1; }
  return 0
}

check_target_failures() {
  local d="$TMP/failures"
  rm -rf "$d"
  mkdir -p "$d"
  local base="$d/base.clif"
  asm_write_base "$base"
  local marked="$d/marked.clif"
  asm_write_marked "$marked" "linux-glibc-x86_64"
  local marked_other="$d/marked_aarch64.clif"
  asm_write_marked "$marked_other" "linux-glibc-aarch64"
  local pre="$d/pre.o"

  # unknown id via flag and directive
  asm_prep_pre "$pre"
  asm_fail_arm f_unknown_flag "$pre" "--target" "linux-glibc-riscv64" "" \
    --target linux-glibc-riscv64 "$base" "$pre" || return 1
  local fresh="$d/fresh_unknown.o"
  rm -f "$fresh"
  asm_fail_arm f_unknown_fresh "" "linux-glibc-riscv64" "" "" \
    --target linux-glibc-riscv64 "$base" "$fresh" || return 1
  [ ! -e "$fresh" ] || { bad "unknown id wrote object despite failure"; return 1; }
  local unkdir="$d/unknown_dir.clif"
  { printf ';@target linux-glibc-riscv64\n'; asm_base_text; } > "$unkdir"
  asm_prep_pre "$pre"
  asm_fail_arm f_unknown_dir "$pre" ";@target" "linux-glibc-riscv64" "" \
    "$unkdir" "$pre" || return 1

  # malformed ids via flag
  local bad_ids='Linux-glibc-x86_64 linux-glibc-x86.64 linux/glibc/x86_64 linux-x86_64 linux-glibc-x86-64 -linux-glibc-x86_64 linux-glibc-x86_64- linux--glibc-x86_64'
  local n=0
  for badid in $bad_ids; do
    n=$((n + 1))
    local p="$d/pre_bad_$n.o"
    asm_prep_pre "$p"
    asm_fail_arm "f_bad_$n" "$p" "--target" "$badid" "" \
      --target "$badid" "$base" "$p" || return 1
  done
  asm_prep_pre "$pre"
  asm_fail_arm f_empty_id "$pre" "--target" "empty target id" "" \
    --target "" "$base" "$pre" || return 1
  asm_prep_pre "$pre"
  asm_fail_arm f_miss_val "$pre" "--target" "" "" --target || return 1
  asm_prep_pre "$pre"
  asm_fail_arm f_dup_flag "$pre" "--target" "duplicate" "" \
    --target linux-glibc-x86_64 --target linux-glibc-x86_64 "$base" "$pre" || return 1

  # wrong argc / placement
  asm_fail_arm f_noargs "" "--target" "usage" "" || return 1
  asm_fail_arm f_onearg "" "--target" "usage" "" "$base" || return 1
  asm_fail_arm f_three_pos "" "--target" "usage" "" "$base" "$base" "$d/out_pos.o" || return 1
  asm_fail_arm f_missing_out "" "--target" "usage" "" --target linux-glibc-x86_64 "$base" || return 1
  asm_fail_arm f_extra_arg "" "--target" "usage" "" --target linux-glibc-x86_64 "$base" "$d/out_extra.o" extra || return 1
  asm_fail_arm f_nonleading "" "--target" "usage" "" "$base" "$d/out_nl.o" --target linux-glibc-x86_64 || return 1

  # duplicate directive (same and different ids)
  local dup="$d/dup_dir.clif"
  { printf ';@target linux-glibc-x86_64\n;@target linux-glibc-x86_64\n'; asm_base_text; } > "$dup"
  asm_prep_pre "$pre"
  asm_fail_arm f_dup_dir "$pre" "duplicate ;@target" "line 2" "" "$dup" "$pre" || return 1
  local dup2="$d/dup_dir2.clif"
  { printf ';@target linux-glibc-x86_64\n;@target linux-glibc-aarch64\n'; asm_base_text; } > "$dup2"
  asm_prep_pre "$pre"
  asm_fail_arm f_dup_dir2 "$pre" "duplicate ;@target" "line 2" "" "$dup2" "$pre" || return 1

  # malformed / empty directive
  local baddir="$d/bad_dir.clif"
  { printf ';@target Bad\n'; asm_base_text; } > "$baddir"
  asm_prep_pre "$pre"
  asm_fail_arm f_bad_dir "$pre" ";@target" "Bad" "" "$baddir" "$pre" || return 1
  local emptydir="$d/empty_dir.clif"
  { printf ';@target \n'; asm_base_text; } > "$emptydir"
  asm_prep_pre "$pre"
  asm_fail_arm f_empty_dir "$pre" ";@target" "empty target id" "" "$emptydir" "$pre" || return 1

  # flag/directive mismatch names both ids
  asm_prep_pre "$pre"
  asm_fail_arm f_conflict "$pre" "linux-glibc-aarch64" "linux-glibc-x86_64" "" \
    --target linux-glibc-aarch64 "$marked" "$pre" || return 1

  # non-host target via flag and via directive
  if [ -z "$HOST_ID" ]; then
    printf '    skip non-host target failure arms: unsupported host %s %s\n' "$HOST_S" "$HOST_M"
  else
    asm_prep_pre "$pre"
    asm_fail_arm f_nonhost_flag "$pre" "$OTHER_ID" "$HOST_ID" "" \
      --target "$OTHER_ID" "$base" "$pre" || return 1
    local otherdir="$d/marked_other.clif"
    asm_write_marked "$otherdir" "$OTHER_ID"
    asm_prep_pre "$pre"
    asm_fail_arm f_nonhost_dir "$pre" "$OTHER_ID" "$HOST_ID" ";@target" \
      "$otherdir" "$pre" || return 1
  fi
  return 0
}

check_parent_and_default() {
  local snap="$ROOT/tests/fixtures/assembler_parent/assembler_main.rs"
  [ -f "$snap" ] || { bad "parent snapshot missing: $snap"; return 1; }
  if command -v sha256sum >/dev/null 2>&1; then
    local got
    got=$(sha256sum "$snap" | awk '{print $1}')
    [ "$got" = "9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419" ] \
      || { bad "parent snapshot sha256 is $got"; return 1; }
  fi
  local pdir="$TMP/parent_build"
  asm_scratch_build "$snap" "$pdir" "talma_assembler_parent" || return 1
  local PARENT="$pdir/talma_assembler_parent"
  local d="$TMP/parent_arms"
  rm -rf "$d"
  mkdir -p "$d"
  local base="$d/t.clif"
  asm_write_base "$base"
  ( ulimit -v 4000000; timeout 10 "$PARENT" "$base" "$d/parent.o" ) >"$d/parent.out" 2>"$d/parent.err"
  [ $? -eq 0 ] || { bad "parent default assembly failed: $(head -1 "$d/parent.err")"; return 1; }
  ( ulimit -v 4000000; timeout 10 "$ASM" "$base" "$d/new.o" ) >"$d/new.out" 2>"$d/new.err"
  [ $? -eq 0 ] || { bad "new default assembly failed: $(head -1 "$d/new.err")"; return 1; }
  cmp -s "$d/parent.o" "$d/new.o" || { bad "default object differs from parent assembler"; return 1; }

  local pre="$d/pre.o"
  asm_prep_pre "$pre"
  ( ulimit -v 4000000; timeout 10 "$PARENT" --target linux-glibc-x86_64 "$base" "$pre" ) >"$d/pf.out" 2>"$d/pf.err"
  local rc=$?
  [ "$rc" -ne 0 ] || { bad "parent assembler accepted --target"; return 1; }
  asm_check_pre "$pre" || { bad "parent --target arm altered pre-existing output"; return 1; }
  local marked="$d/marked.clif"
  asm_write_marked "$marked" "linux-glibc-x86_64"
  asm_prep_pre "$pre"
  ( ulimit -v 4000000; timeout 10 "$PARENT" "$marked" "$pre" ) >"$d/pd.out" 2>"$d/pd.err"
  rc=$?
  [ "$rc" -ne 0 ] || { bad "parent assembler accepted ;@target"; return 1; }
  grep -Fq 'unknown directive' "$d/pd.err" || { bad "parent directive rejection missing unknown directive: $(head -1 "$d/pd.err")"; return 1; }
  grep -Fq ';@target' "$d/pd.err" || { bad "parent directive rejection missing ;@target: $(head -1 "$d/pd.err")"; return 1; }
  asm_check_pre "$pre" || { bad "parent directive arm altered pre-existing output"; return 1; }
  return 0
}

inline_symbols_and_relocs() { # $1=label $2=clif $3=obj [inlined-callee...]
  local label=$1 clif=$2 obj=$3
  shift 3
  if ! command -v nm >/dev/null 2>&1; then
    bad "nm is required for the inline symbol-preservation arm"
    return 1
  fi
  if ! command -v objdump >/dev/null 2>&1; then
    bad "objdump is required for the inline relocation arm"
    return 1
  fi
  local defined
  defined=$(nm -g --defined-only "$obj" 2>/dev/null | awk '{print $NF}') \
    || { bad "$label nm failed"; return 1; }
  local sym
  while IFS= read -r sym; do
    [ -n "$sym" ] || continue
    printf '%s\n' "$defined" | grep -qx -- "$sym" \
      || { bad "$label defined symbol $sym is missing"; return 1; }
  done < <(sed -n 's/^function %\([^ (]*\).*/\1/p' "$clif")
  local relocs
  relocs=$(objdump -r "$obj" 2>/dev/null) \
    || { bad "$label objdump -r failed"; return 1; }
  for sym in "$@"; do
    if printf '%s\n' "$relocs" | awk '{print $NF}' \
        | grep -Eq "^${sym}(-0x[0-9a-f]+)?$"; then
      bad "$label object has relocation to inlined callee $sym"
      return 1
    fi
  done
  return 0
}

inline_relocation_present() { # $1=label $2=obj $3=symbol
  if objdump -r "$2" 2>/dev/null | awk '{print $NF}' \
      | grep -Eq "^$3(-0x[0-9a-f]+)?$"; then
    return 0
  fi
  bad "$1 object is missing the expected out-of-line relocation to $3"
  return 1
}

inline_runtime_check() { # $1=prog $2=mode(exit|signal) $3=expected-rc $4=expected-stdout-hex
  python3 - "$1" "$2" "$3" "$4" <<'PY'
import resource
import subprocess
import sys

prog, mode, expected_rc, expected_hex = sys.argv[1:5]

def cap():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_AS, (4_000_000_000, 4_000_000_000))
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))

proc = subprocess.run(
    [prog], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    preexec_fn=cap, timeout=10, check=False,
)
if mode == "exit":
    if proc.returncode != int(expected_rc):
        raise SystemExit(f"expected exit {expected_rc}, got {proc.returncode}")
else:
    if proc.returncode >= 0:
        raise SystemExit(f"expected signal termination, got exit {proc.returncode}")
if proc.stdout.hex() != expected_hex:
    raise SystemExit(
        f"expected stdout {expected_hex!r}, got {proc.stdout.hex()!r}"
    )
PY
}

inline_stats_check() { # $1=label $2=clif $3=expected-counts-expression
  local label=$1 clif=$2 expected=$3
  local d="$TMP/inline-$label"
  rm -rf "$d"
  mkdir -p "$d"
  ( ulimit -v 4000000; timeout 10 env TALMA_ASM_INLINE_STATS=1 \
      "$ASM" "$clif" "$d/obj.o" ) >"$d/asm.out" 2>"$d/asm.err"
  local rc=$?
  [ "$rc" -eq 0 ] || { bad "$label assembly exited $rc: $(head -1 "$d/asm.err")"; return 1; }
  grep -Eq "$expected" "$d/asm.err" \
    || { bad "$label inline stats unexpected: $(head -1 "$d/asm.err")"; return 1; }
  return 0
}

inline_repeat_check() { # $1=label $2=clif
  local label=$1 clif=$2
  local d="$TMP/inline-$label"
  mkdir -p "$d"
  local n
  for n in 1 2; do
    ( ulimit -v 4000000; timeout 10 env TALMA_ASM_INLINE_STATS=1 \
        "$ASM" "$clif" "$d/repeat$n.o" ) >"$d/repeat$n.out" 2>"$d/repeat$n.err"
    local rc=$?
    [ "$rc" -eq 0 ] || { bad "$label repeat $n assembly exited $rc: $(head -1 "$d/repeat$n.err")"; return 1; }
  done
  cmp -s "$d/repeat1.o" "$d/repeat2.o" \
    || { bad "$label repeat objects differ"; return 1; }
  cmp -s "$d/repeat1.err" "$d/repeat2.err" \
    || { bad "$label repeat stats differ"; return 1; }
  return 0
}

inline_positive_build() { # $1=label $2=clif $3=stats-regex [inlined-callee...]
  local label=$1 clif=$2 expected=$3
  shift 3
  [ -f "$clif" ] || { bad "inline fixture missing: $clif"; return 1; }
  local d="$TMP/inline-$label"
  inline_stats_check "$label" "$clif" "$expected" || return 1
  inline_symbols_and_relocs "$label" "$clif" "$d/obj.o" "$@" || return 1
  cc -o "$d/prog" "$d/obj.o" >"$d/link.out" 2>"$d/link.err" \
    || { bad "$label object link failed: $(head -1 "$d/link.err")"; return 1; }
  return 0
}

check_inline_positive() {
  local clif="$ROOT/assembler/tests/inline_positive.clif"
  local d="$TMP/inline-positive"
  rm -rf "$d"
  mkdir -p "$d"
  ( ulimit -v 4000000; timeout 10 "$ASM" "$clif" "$d/silent.o" ) \
    >"$d/silent.out" 2>"$d/silent.err"
  local rc=$?
  [ "$rc" -eq 0 ] || { bad "inline positive default assembly exited $rc: $(head -1 "$d/silent.err")"; return 1; }
  if [ -s "$d/silent.err" ]; then
    bad "default assembler stderr is not silent: $(head -1 "$d/silent.err")"
    return 1
  fi
  inline_positive_build positive "$clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=5 rounds=1' \
    addone || return 1
  inline_runtime_check "$d/prog" exit 0 "" \
    || { bad "inline positive run mismatch"; return 1; }
  return 0
}

check_inline_call_tail() {
  local clif="$ROOT/assembler/tests/inline_call_tail.clif"
  inline_positive_build call_tail "$clif" \
    'eligible_callees=1 inlined_call_sites=2 preserved_export_roots=4 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=6 rounds=1' \
    || return 1
  local d="$TMP/inline-call_tail"
  inline_relocation_present call_tail "$d/obj.o" helper || return 1
  inline_relocation_present call_tail "$d/obj.o" hastail || return 1
  inline_runtime_check "$d/prog" exit 0 "" \
    || { bad "inline call/tail call run mismatch"; return 1; }
  inline_repeat_check call_tail "$clif" || return 1
  return 0
}

check_inline_multi_caller() {
  local clif="$ROOT/assembler/tests/inline_multi_caller.clif"
  inline_positive_build multi_caller "$clif" \
    'eligible_callees=1 inlined_call_sites=2 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=6 rounds=1' \
    addone || return 1
  inline_runtime_check "$TMP/inline-multi_caller/prog" exit 0 "" \
    || { bad "inline multi-caller run mismatch"; return 1; }
  return 0
}

check_inline_store_rc() {
  local clif="$ROOT/assembler/tests/inline_store_rc.clif"
  inline_positive_build store_rc "$clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=4 rounds=1' \
    storeone || return 1
  inline_runtime_check "$TMP/inline-store_rc/prog" exit 0 "" \
    || { bad "inline store leaf run mismatch"; return 1; }
  return 0
}

check_inline_trap_positive() {
  local clif="$ROOT/assembler/tests/inline_trap.clif"
  inline_positive_build trap "$clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=1 rounds=1' \
    f || return 1
  inline_runtime_check "$TMP/inline-trap/prog" signal "" "" \
    || { bad "inline trap leaf did not terminate by signal"; return 1; }
  return 0
}

check_inline_trap_order() {
  local clif="$ROOT/assembler/tests/inline_trap_order.clif"
  inline_positive_build trap_order "$clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=3 rounds=1' \
    leaforder || return 1
  inline_runtime_check "$TMP/inline-trap_order/prog" signal "" "41" \
    || { bad "inline trap ordering marker or signal mismatch"; return 1; }
  return 0
}

check_inline_noreturn_exit() {
  local clif="$ROOT/assembler/tests/inline_noreturn_exit.clif"
  inline_positive_build noreturn_exit "$clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=3 rounds=1' \
    bail || return 1
  inline_runtime_check "$TMP/inline-noreturn_exit/prog" exit 136 "" \
    || { bad "inline noreturn exit(136) ordering mismatch"; return 1; }
  return 0
}

check_inline_cost_rejected() { # $1=name
  local name=$1
  local clif="$ROOT/assembler/tests/inline_${name}.clif"
  [ -f "$clif" ] || { bad "inline fixture missing: $clif"; return 1; }
  inline_stats_check "$name" "$clif" \
    'eligible_callees=0 inlined_call_sites=0 preserved_export_roots=[0-9]+ dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=1 cap_rejected_sites=0 inlined_instructions=0 rounds=0' \
    || return 1
  local d="$TMP/inline-$name"
  inline_symbols_and_relocs "$name" "$clif" "$d/obj.o" || return 1
  cc -o "$d/prog" "$d/obj.o" >"$d/link.out" 2>"$d/link.err" \
    || { bad "inline $name object link failed: $(head -1 "$d/link.err")"; return 1; }
  inline_runtime_check "$d/prog" exit 0 "" \
    || { bad "inline $name run mismatch"; return 1; }
  return 0
}

check_inline_cap_sites() {
  local name=cap_sites
  local clif="$ROOT/assembler/tests/inline_${name}.clif"
  [ -f "$clif" ] || { bad "inline fixture missing: $clif"; return 1; }
  inline_stats_check "$name" "$clif" \
    'eligible_callees=1 inlined_call_sites=256 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=1 inlined_instructions=768 rounds=1' \
    || return 1
  local d="$TMP/inline-$name"
  inline_symbols_and_relocs "$name" "$clif" "$d/obj.o" || return 1
  inline_relocation_present "$name" "$d/obj.o" addone || return 1
  cc -o "$d/prog" "$d/obj.o" >"$d/link.out" 2>"$d/link.err" \
    || { bad "inline $name object link failed: $(head -1 "$d/link.err")"; return 1; }
  inline_runtime_check "$d/prog" exit 0 "" \
    || { bad "inline $name run mismatch"; return 1; }
  return 0
}

check_inline_cap_instructions() {
  local name=cap_instructions
  local clif="$ROOT/assembler/tests/inline_${name}.clif"
  [ -f "$clif" ] || { bad "inline fixture missing: $clif"; return 1; }
  inline_stats_check "$name" "$clif" \
    'eligible_callees=5 inlined_call_sites=64 preserved_export_roots=6 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=1 inlined_instructions=4096 rounds=1' \
    || return 1
  local d="$TMP/inline-$name"
  inline_symbols_and_relocs "$name" "$clif" "$d/obj.o" f1 f2 f3 f4 || return 1
  inline_relocation_present "$name" "$d/obj.o" f5 || return 1
  cc -o "$d/prog" "$d/obj.o" >"$d/link.out" 2>"$d/link.err" \
    || { bad "inline $name object link failed: $(head -1 "$d/link.err")"; return 1; }
  inline_runtime_check "$d/prog" exit 0 "" \
    || { bad "inline $name run mismatch"; return 1; }
  return 0
}

check_inline_fault() { # $1=name $2=expected-run (zero|trap) [$3=stdout-hex]
  local name=$1 mode=$2 expected_out=${3:-}
  local clif="$ROOT/assembler/tests/inline_${name}.clif"
  [ -f "$clif" ] || { bad "inline fixture missing: $clif"; return 1; }
  inline_stats_check "$name" "$clif" \
    'eligible_callees=0 inlined_call_sites=0 preserved_export_roots=[0-9]+ dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=0 rounds=0' \
    || return 1
  local d="$TMP/inline-$name"
  inline_symbols_and_relocs "$name" "$clif" "$d/obj.o" || return 1
  cc -o "$d/prog" "$d/obj.o" >"$d/link.out" 2>"$d/link.err" \
    || { bad "inline $name object link failed: $(head -1 "$d/link.err")"; return 1; }
  if [ "$mode" = zero ]; then
    inline_runtime_check "$d/prog" exit 0 "$expected_out" \
      || { bad "inline $name run mismatch"; return 1; }
  else
    inline_runtime_check "$d/prog" signal "" "$expected_out" \
      || { bad "inline $name trap run did not terminate by signal"; return 1; }
  fi
  return 0
}

check_inline_multiround_caller() {
  local clif="$ROOT/assembler/tests/inline_multiround_caller.clif"
  inline_positive_build multiround_caller "$clif" \
    'eligible_callees=2 inlined_call_sites=2 preserved_export_roots=3 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=8 rounds=2' \
    leaf wrapper || return 1
  inline_runtime_check "$TMP/inline-multiround_caller/prog" exit 0 "" \
    || { bad "inline multiround caller run mismatch"; return 1; }
  inline_repeat_check multiround_caller "$clif" || return 1
  return 0
}

check_inline_multiround_exit() {
  local clif="$ROOT/assembler/tests/inline_multiround_exit.clif"
  inline_positive_build multiround_exit "$clif" \
    'eligible_callees=2 inlined_call_sites=2 preserved_export_roots=3 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=8 rounds=2' \
    leafexit wrapexit || return 1
  inline_runtime_check "$TMP/inline-multiround_exit/prog" exit 136 "" \
    || { bad "inline multiround exit(136) ordering mismatch"; return 1; }
  inline_repeat_check multiround_exit "$clif" || return 1
  return 0
}

check_inline_multiround_trap_order() {
  local clif="$ROOT/assembler/tests/inline_multiround_trap_order.clif"
  inline_positive_build multiround_trap_order "$clif" \
    'eligible_callees=2 inlined_call_sites=2 preserved_export_roots=3 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=8 rounds=2' \
    leaforder wraporder || return 1
  inline_runtime_check "$TMP/inline-multiround_trap_order/prog" signal "" "41" \
    || { bad "inline multiround store/trap ordering marker or signal mismatch"; return 1; }
  inline_repeat_check multiround_trap_order "$clif" || return 1
  return 0
}

check_inline_cost_rejected_multiround() {
  local clif="$ROOT/assembler/tests/inline_cost_rejected_multiround.clif"
  inline_positive_build cost_rejected_multiround "$clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=4 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=1 cap_rejected_sites=0 inlined_instructions=3 rounds=1' \
    small || return 1
  inline_relocation_present cost_rejected_multiround "$TMP/inline-cost_rejected_multiround/obj.o" big || return 1
  inline_runtime_check "$TMP/inline-cost_rejected_multiround/prog" exit 0 "" \
    || { bad "inline cost rejected multiround run mismatch"; return 1; }
  inline_repeat_check cost_rejected_multiround "$clif" || return 1
  return 0
}

check_inline_cap_across_rounds() {
  local clif="$ROOT/assembler/tests/inline_cap_across_rounds.clif"
  inline_positive_build cap_across_rounds "$clif" \
    'eligible_callees=2 inlined_call_sites=256 preserved_export_roots=3 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=1 inlined_instructions=768 rounds=1' \
    addone || return 1
  inline_relocation_present cap_across_rounds "$TMP/inline-cap_across_rounds/obj.o" wrapper || return 1
  inline_runtime_check "$TMP/inline-cap_across_rounds/prog" exit 0 "" \
    || { bad "inline cap across rounds run mismatch"; return 1; }
  inline_repeat_check cap_across_rounds "$clif" || return 1
  return 0
}

check_inline_noinline_positive() {
  local clif="$ROOT/assembler/tests/inline_noinline.clif"
  inline_stats_check noinline "$clif" \
    'eligible_callees=0 inlined_call_sites=0 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=0 rounds=0' \
    || return 1
  local d="$TMP/inline-noinline"
  inline_symbols_and_relocs noinline "$clif" "$d/obj.o" || return 1
  inline_relocation_present noinline "$d/obj.o" addone || return 1
  cc -o "$d/prog" "$d/obj.o" >"$d/link.out" 2>"$d/link.err" \
    || { bad "inline noinline object link failed: $(head -1 "$d/link.err")"; return 1; }
  inline_runtime_check "$d/prog" exit 0 "" \
    || { bad "inline noinline run mismatch"; return 1; }
  return 0
}

check_inline_noinline_fault() {
  local src="$ROOT/assembler/tests/inline_noinline.clif"
  local d="$TMP/inline-noinline-fault"
  rm -rf "$d"
  mkdir -p "$d"
  sed '/^;@noinline addone$/d' "$src" > "$d/no_marker.clif"
  inline_stats_check noinline_fault "$d/no_marker.clif" \
    'eligible_callees=1 inlined_call_sites=1 preserved_export_roots=2 dce_removed_functions=0 dce_removed_data=0 cost_rejected_callees=0 cap_rejected_sites=0 inlined_instructions=5 rounds=1' \
    || return 1
  return 0
}

check_table_fault() {
  if [ -z "$HOST_ID" ]; then
    printf '    skip table-swap fire-on-fault arm: unsupported host %s %s\n' "$HOST_S" "$HOST_M"
    return 0
  fi
  local msrc="$TMP/mutant_main.rs"
  sed -e 's/"x86_64-unknown-linux-gnu"/"__O5_SWAP__"/' \
      -e 's/"aarch64-unknown-linux-gnu"/"x86_64-unknown-linux-gnu"/' \
      -e 's/"__O5_SWAP__"/"aarch64-unknown-linux-gnu"/' \
      "$ROOT/assembler/src/main.rs" > "$msrc"
  if cmp -s "$ROOT/assembler/src/main.rs" "$msrc"; then
    bad "mutant triple table sed matched nothing"
    return 1
  fi
  local mdir="$TMP/mutant_build"
  asm_scratch_build "$msrc" "$mdir" "talma_assembler_mutant" || return 1
  local MUT="$mdir/talma_assembler_mutant"
  local d="$TMP/mutant_arm"
  rm -rf "$d"
  mkdir -p "$d"
  local base="$d/t.clif"
  asm_write_base "$base"
  ( ulimit -v 4000000; timeout 10 "$MUT" --target "$HOST_ID" "$base" "$d/mut.o" ) >"$d/mut.out" 2>"$d/mut.err"
  local rc=$?
  if [ "$rc" -eq 0 ]; then
    bad "mutant table swap still passed positive --target $HOST_ID arm"
    return 1
  fi
  return 0
}

echo "talma_assembler step check"
EXPECTED_CRANE=$(cranelift_version "$ROOT/assembler/Cargo.toml" 2>/dev/null) || EXPECTED_CRANE="invalid"
run_check "(1) dependency resolution at $EXPECTED_CRANE" check_dependencies
run_check "(2) Rust 1.99.1 toolchain and CI pin" check_toolchain
run_check "(3) TALMA_ASM_OPT_LEVEL positive arm" check_opt_positive
run_check "(4) TALMA_ASM_OPT_LEVEL failure arm" check_opt_failure
run_check "(5) verifier error format" check_error_format
run_check "(6) host-aware --target/directive positive arms" check_target_positive
run_check "(7) target failure matrix, no object/pre-existing preserved" check_target_failures
run_check "(8) parent before-failing and default byte-identity" check_parent_and_default
run_check "(9) target table swap fire-on-fault" check_table_fault
run_check "(10) inline pure arithmetic+load positive arm" check_inline_positive
run_check "(11) inline multi-caller pure positive arm" check_inline_multi_caller
run_check "(12) inline store leaf positive arm" check_inline_store_rc
run_check "(13) inline explicit trap positive arm" check_inline_trap_positive
run_check "(14) inline store/trap ordering positive arm" check_inline_trap_order
run_check "(15) inline noreturn exit(136) ordering arm" check_inline_noreturn_exit
run_check "(16) inline fire-on-fault address-taken" check_inline_fault address_taken zero
run_check "(17) inline call/tail call positive arm" check_inline_call_tail
run_check "(18) inline fire-on-fault excluded ops" check_inline_fault excluded_ops zero
run_check "(19) inline fire-on-fault excluded store property" check_inline_fault store_excluded zero
run_check "(20) inline fire-on-fault non-noreturn extern call" check_inline_fault noreturn_non_noreturn zero 420a
run_check "(21) inline cost single 65-instruction leaf" check_inline_cost_rejected cost_single
run_check "(22) inline cost replication over 1024" check_inline_cost_rejected cost_replication
run_check "(23) inline global site cap" check_inline_cap_sites
run_check "(24) inline global instruction cap" check_inline_cap_instructions
run_check "(25) inline fire-on-fault self-recursive" check_inline_fault self_recursive zero
run_check "(26) inline fire-on-fault mutual-recursive" check_inline_fault mutual_recursive zero
run_check "(27) inline fixpoint later-round caller" check_inline_multiround_caller
run_check "(28) inline fixpoint noreturn exit(136) chain" check_inline_multiround_exit
run_check "(29) inline fixpoint store/trap ordering chain" check_inline_multiround_trap_order
run_check "(30) inline fixpoint rejected callee stays rejected" check_inline_cost_rejected_multiround
run_check "(31) inline fixpoint cross-round site cap" check_inline_cap_across_rounds
run_check "(32) inline fire-on-fault callee body tail call" check_inline_fault body_tail_call zero
run_check "(33) inline fire-on-fault return-call-targeted recursive" check_inline_fault return_target_recursive zero
run_check "(34) inline compiler noinline marker positive arm" check_inline_noinline_positive
run_check "(35) inline compiler noinline marker fire-on-fault" check_inline_noinline_fault

if [ "$FAILED" -ne 0 ]; then
  echo "assembler checks failed: $FAILED step(s)" >&2
  exit 1
fi
echo "assembler checks passed"
