#!/usr/bin/env bash
# Standalone platform correctness gate for the Talma OS/platform layer.
# Runs on any host whose canonical id is in the supported target table:
# linux-glibc-x86_64 or linux-glibc-aarch64. Fails closed on unsupported
# hosts and never falls back to another target.

set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
ASM="$ROOT/assembler/target/release/talma_assembler"
SEED="$ROOT/current/frozen.clif"
HOST_PROBE="$ROOT/platform/probe/host_id.c"
SUPPORTED_TARGETS="linux-glibc-x86_64 linux-glibc-aarch64"

fail() { printf 'check-platform: FAIL: %s\n' "$1" >&2; exit 1; }
info() { printf '%s\n' "$1"; }

[ -x "$ASM" ] || fail "assembler missing or not executable: $ASM"
[ -f "$SEED" ] || fail "frozen seed missing: $SEED"
[ -f "$HOST_PROBE" ] || fail "host id probe missing: $HOST_PROBE"
command -v cc >/dev/null 2>&1 || fail "host cc not found"
command -v python3 >/dev/null 2>&1 || fail "python3 not found"
command -v sha256sum >/dev/null 2>&1 || fail "sha256sum not found"

SCRATCH=$(mktemp -d -t talma-platform-XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT

# (7) Supported table entries must all have a target root and probes.
for t in $SUPPORTED_TARGETS; do
  tdir="$ROOT/platform/lib/targets/$t"
  [ -d "$tdir" ] || fail "supported host=$t target=$t missing target root $tdir"
  [ -f "$tdir/target-id" ] || fail "supported host=$t target=$t missing target root file $tdir/target-id"
  [ -f "$tdir/std/os.talma" ] || fail "supported host=$t target=$t missing target root file $tdir/std/os.talma"
  [ -f "$tdir/probe/target_abi.c" ] || fail "supported host=$t target=$t missing target probe $tdir/probe/target_abi.c"
  [ -f "$ROOT/tests/fixtures/platform/os_abi_probe_$t.talma" ] \
    || fail "supported host=$t target=$t missing host-specific Talma ABI probe tests/fixtures/platform/os_abi_probe_$t.talma"
done

# (1) Host id from the native C probe, fail closed on unsupported markers.
if ! cc -o "$SCRATCH/host_id" "$HOST_PROBE" >"$SCRATCH/host_id.cc.out" 2>"$SCRATCH/host_id.cc.err"; then
  fail "host id probe compile failed: $HOST_PROBE: $(head -1 "$SCRATCH/host_id.cc.err")"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/host_id" ) >"$SCRATCH/host_id.out" 2>"$SCRATCH/host_id.err"
HOST_RC=$?
set -e
if [ "$HOST_RC" -ne 0 ]; then
  fail "UNSUPPORTED_HOST probe=$HOST_PROBE rc=$HOST_RC markers=$(head -1 "$SCRATCH/host_id.err" || true)"
fi
if printf 'linux-glibc-x86_64\n' | cmp -s - "$SCRATCH/host_id.out"; then
  HOST_ID=linux-glibc-x86_64
elif printf 'linux-glibc-aarch64\n' | cmp -s - "$SCRATCH/host_id.out"; then
  HOST_ID=linux-glibc-aarch64
else
  fail "UNSUPPORTED_HOST probe=$HOST_PROBE output=$(tr '\n' '|' < "$SCRATCH/host_id.out") markers=$(head -1 "$SCRATCH/host_id.err" || true)"
fi
case "$HOST_ID" in
  linux-glibc-x86_64) OTHER_ID=linux-glibc-aarch64 ;;
  linux-glibc-aarch64) OTHER_ID=linux-glibc-x86_64 ;;
  *) fail "UNSUPPORTED_HOST host=$HOST_ID target table has no entry";;
esac
TGT_ROOT="$ROOT/platform/lib/targets/$HOST_ID"
[ -d "$TGT_ROOT" ] || fail "supported host=$HOST_ID target=$HOST_ID missing target root $TGT_ROOT"
[ -f "$TGT_ROOT/target-id" ] || fail "supported host=$HOST_ID target=$HOST_ID missing $TGT_ROOT/target-id"
[ -f "$TGT_ROOT/std/os.talma" ] || fail "supported host=$HOST_ID target=$HOST_ID missing $TGT_ROOT/std/os.talma"
[ -f "$TGT_ROOT/probe/target_abi.c" ] || fail "supported host=$HOST_ID target=$HOST_ID missing $TGT_ROOT/probe/target_abi.c"
[ -f "$ROOT/tests/fixtures/platform/os_abi_probe_$HOST_ID.talma" ] \
  || fail "supported host=$HOST_ID target=$HOST_ID missing host-specific Talma ABI probe"
info "(platform host) ok ($HOST_ID)"

# Fire-on-fault: disable both positive host_id.c branches; require UNSUPPORTED_HOST.
sed -e 's/^#if defined(__linux__) && defined(__GLIBC__) && defined(__x86_64__)$/#if 0/' \
    -e 's/^#elif defined(__linux__) && defined(__GLIBC__) && defined(__aarch64__)$/#elif 0/' \
    "$HOST_PROBE" > "$SCRATCH/host_id_unsupported.c"
if cmp -s "$HOST_PROBE" "$SCRATCH/host_id_unsupported.c"; then
  fail "host id unsupported-fault sed matched nothing"
fi
cc -o "$SCRATCH/host_id_unsupported" "$SCRATCH/host_id_unsupported.c" >/dev/null 2>&1 \
  || fail "mutated host id probe compile failed"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/host_id_unsupported" ) \
  >"$SCRATCH/host_id_unsupported.out" 2>"$SCRATCH/host_id_unsupported.err"
HOST_FAULT_RC=$?
set -e
[ "$HOST_FAULT_RC" -ne 0 ] || fail "unsupported host id probe exited 0"
grep -Fq 'UNSUPPORTED_HOST' "$SCRATCH/host_id_unsupported.err" \
  || fail "unsupported host id probe missing UNSUPPORTED_HOST: $(head -1 "$SCRATCH/host_id_unsupported.err")"
info "(platform host fault) unsupported host id arm exited $HOST_FAULT_RC with $(head -1 "$SCRATCH/host_id_unsupported.err")"

# (2) Static contract for both targets and pinned pre-existing platform hashes.
while read -r want file; do
  got=$(sha256sum "$ROOT/$file" | awk '{print $1}')
  [ "$got" = "$want" ] || fail "platform hash changed for $file: $got"
done <<'PLATFORM_HASHES'
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d platform/lib/std/plat/dir.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7 platform/lib/std/plat/env.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6 platform/lib/std/plat/io.talma
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52 platform/lib/std/plat/stat.talma
68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94 platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c
38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477 platform/lib/targets/linux-glibc-aarch64/std/os.talma
afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d platform/lib/targets/linux-glibc-aarch64/target-id
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6 platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3 platform/lib/targets/linux-glibc-x86_64/std/os.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5 platform/lib/targets/linux-glibc-x86_64/target-id
9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25 platform/probe/host_id.c
PLATFORM_HASHES

LIB="$ROOT/platform/lib"
[ "$(ls "$LIB" | sort | tr '\n' ' ')" = "std targets " ] \
  || fail "platform/lib entries differ: $(ls "$LIB" | sort | tr '\n' ' ')"
[ "$(ls "$LIB/std" | sort | tr '\n' ' ')" = "plat " ] \
  || fail "platform/lib/std entries differ: $(ls "$LIB/std" | sort | tr '\n' ' ')"
[ "$(ls "$LIB/targets" | sort | tr '\n' ' ')" = "linux-glibc-aarch64 linux-glibc-x86_64 " ] \
  || fail "platform/lib/targets entries differ: $(ls "$LIB/targets" | sort | tr '\n' ' ')"
[ "$(ls "$LIB/std/plat" | sort | tr '\n' ' ')" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] \
  || fail "portable module set differs: $(ls "$LIB/std/plat" | sort | tr '\n' ' ')"
X86="$LIB/targets/linux-glibc-x86_64"
ARM="$LIB/targets/linux-glibc-aarch64"
[ "$(cd "$ROOT" && find platform/lib/targets/linux-glibc-x86_64 -type f | sort | tr '\n' ' ')" \
  = "platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c platform/lib/targets/linux-glibc-x86_64/std/os.talma platform/lib/targets/linux-glibc-x86_64/target-id " ] \
  || fail "x86_64 target root file set differs"
[ "$(cd "$ROOT" && find platform/lib/targets/linux-glibc-aarch64 -type f | sort | tr '\n' ' ')" \
  = "platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c platform/lib/targets/linux-glibc-aarch64/std/os.talma platform/lib/targets/linux-glibc-aarch64/target-id " ] \
  || fail "aarch64 target root file set differs"
printf 'linux-glibc-x86_64\n' | cmp -s - "$X86/target-id" \
  || fail "x86_64 target-id content differs from one line linux-glibc-x86_64"
printf 'linux-glibc-aarch64\n' | cmp -s - "$ARM/target-id" \
  || fail "aarch64 target-id content differs from one line linux-glibc-aarch64"

python3 - "$X86" "$ARM" <<'PY' || fail "static contract for both targets failed"
import re, sys
xdir, adir = sys.argv[1:3]
xos = open(xdir + '/std/os.talma').read()
aos = open(adir + '/std/os.talma').read()

def exports(text):
    m = re.findall(r'^\(export ([^)]*)\)$', text, re.M)
    if len(m) != 1:
        raise SystemExit('expected one export form')
    return m[0].split()

xe, ae = exports(xos), exports(aos)
if xe != ae or len(ae) != 72:
    raise SystemExit('export list differs or length not 72')

def lines_pref(text, pref):
    return [l for l in text.splitlines() if l.startswith(pref)]

if lines_pref(xos, '(extern ') != lines_pref(aos, '(extern '):
    raise SystemExit('extern lines differ')
if len(lines_pref(aos, '(extern ')) != 14:
    raise SystemExit('extern count not 14')
xb = re.findall(r'^\(bytes ([A-Za-z0-9_]+) ', xos, re.M)
ab = re.findall(r'^\(bytes ([A-Za-z0-9_]+) ', aos, re.M)
if xb != ab or ab != ['osPathScratch', 'osStatScratch']:
    raise SystemExit('bytes names differ')

def const(text, name):
    m = re.search(r'^\(defn ' + re.escape(name) + r' \(\) i64 (-?\d+)\)$', text, re.M)
    if not m:
        raise SystemExit('missing constant ' + name)
    return int(m.group(1))

def scratch_len(text, name):
    m = re.search(r'^\(bytes ' + re.escape(name) + r' "([^"]*)"\)$', text, re.M)
    if not m:
        raise SystemExit('missing scratch ' + name)
    return len(m.group(1))

for text, label in ((xos, 'x86_64'), (aos, 'aarch64')):
    if scratch_len(text, 'osPathScratch') != const(text, 'osPathMax'):
        raise SystemExit(label + ' osPathScratch length != osPathMax')
    if scratch_len(text, 'osStatScratch') != const(text, 'osStatSize'):
        raise SystemExit(label + ' osStatScratch length != osStatSize')

def defns(text):
    return re.findall(r'^\(defn ([A-Za-z0-9_]+)', text, re.M)

xd, ad = defns(xos), defns(aos)
if xd != ad or len(ad) != 73:
    raise SystemExit('defn names/order differ or length not 73')

xconsts = {}
aconsts = {}
for name in xd:
    mx = re.search(r'^\(defn ' + re.escape(name) + r' \(\) i64 (-?\d+)\)$', xos, re.M)
    ma = re.search(r'^\(defn ' + re.escape(name) + r' \(\) i64 (-?\d+)\)$', aos, re.M)
    if mx and ma:
        xconsts[name] = int(mx.group(1))
        aconsts[name] = int(ma.group(1))
if len(xconsts) != 52 or len(aconsts) != 52:
    raise SystemExit('constant count not 52')
if xconsts.get('osStatSize') != 144 or aconsts.get('osStatSize') != 128:
    raise SystemExit('osStatSize staged values wrong')
if xconsts.get('osStatOffMode') != 24 or aconsts.get('osStatOffMode') != 16:
    raise SystemExit('osStatOffMode staged values wrong')
for name in xconsts:
    if name in ('osStatSize', 'osStatOffMode'):
        continue
    if xconsts[name] != aconsts[name]:
        raise SystemExit('constant differs unexpectedly: ' + name)

def normalize(text):
    out = []
    for line in text.splitlines():
        line = re.sub(r'^(\(defn [A-Za-z0-9_]+ \(\) i64 )-?\d+\)$', r'\1<C>)', line)
        if line.startswith('(bytes osPathScratch "'):
            line = '(bytes osPathScratch "<PATHSCRATCH>")'
        if line.startswith('(bytes osStatScratch "'):
            line = '(bytes osStatScratch "<STATSCRATCH>")'
        out.append(line)
    return '\n'.join(out)
if normalize(xos) != normalize(aos):
    raise SystemExit('wrapper bodies differ after stripping constants/scratch literals')

def probe_keys(text):
    return re.findall(r'printf\("(os[A-Za-z0-9]+)=', text)

xp = open(xdir + '/probe/target_abi.c').read()
ap = open(adir + '/probe/target_abi.c').read()
xk, ak = probe_keys(xp), probe_keys(ap)
if xk != ak or len(ak) != 52:
    raise SystemExit('probe os* keys differ or count not 52')
for marker in ('#ifdef __linux__', '#ifdef __GLIBC__', '#ifdef __x86_64__',
               'host=linux-glibc-x86_64', 'UNSUPPORTED_HOST target=linux-glibc-x86_64'):
    if marker not in xp:
        raise SystemExit('x86_64 probe missing marker: ' + marker)
if '__aarch64__' in xp or 'aarch64' in xp:
    raise SystemExit('x86_64 probe contains aarch64 marker')
for marker in ('#ifdef __linux__', '#ifdef __GLIBC__', '#ifdef __aarch64__',
               'host=linux-glibc-aarch64', 'UNSUPPORTED_HOST target=linux-glibc-aarch64'):
    if marker not in ap:
        raise SystemExit('aarch64 probe missing marker: ' + marker)
if '__x86_64__' in ap or 'x86_64' in ap:
    raise SystemExit('aarch64 probe contains x86_64 marker')
print('static-contract-ok')
PY
info "(platform static) both targets 72 exports/14 externs/2 scratch bytes/73 defns/52 constants, wrapper bodies, 52 probe keys/markers, pinned 13 platform hashes ok"

# (3) Build the compiler in scratch from the current frozen seed and run host-target fixtures.
if ! ( ulimit -v 4000000; timeout 120 "$ASM" "$SEED" "$SCRATCH/C.o" ) >"$SCRATCH/C.asm.out" 2>"$SCRATCH/C.asm.err"; then
  fail "assembler on o6 frozen seed failed: $(head -1 "$SCRATCH/C.asm.err")"
fi
if ! ( ulimit -v 4000000; timeout 120 cc -o "$SCRATCH/C" "$SCRATCH/C.o" ) >"$SCRATCH/C.cc.out" 2>"$SCRATCH/C.cc.err"; then
  fail "linking scratch compiler failed: $(head -1 "$SCRATCH/C.cc.err")"
fi
mkdir -p "$SCRATCH/run" "$SCRATCH/tmp"
set +e
( cd "$SCRATCH/run" && TALMA_COMPILER="$SCRATCH/C" TMPDIR="$SCRATCH/tmp" timeout 120 "$ROOT/talma_build.sh" --target "$HOST_ID" "$ROOT/tests/fixtures/platform/platform.talma" -o "$SCRATCH/run/platform" ) \
  >"$SCRATCH/plat.build.out" 2>"$SCRATCH/plat.build.err"
BUILD_RC=$?
set -e
[ "$BUILD_RC" -eq 0 ] || fail "host-target platform fixture driver build failed (rc=$BUILD_RC): $(head -1 "$SCRATCH/plat.build.err")"
set +e
( cd "$SCRATCH/run" && ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/run/platform" ) \
  >"$SCRATCH/plat.out" 2>"$SCRATCH/plat.err"
RUN_RC=$?
set -e
[ "$RUN_RC" -eq 0 ] || fail "host-target platform fixture exited $RUN_RC: $(head -1 "$SCRATCH/plat.err")"
printf 'o6 platform ok\n' | cmp -s - "$SCRATCH/plat.out" \
  || fail "host-target platform fixture output differs: $(cat "$SCRATCH/plat.out")"

set +e
( cd "$SCRATCH/run" && TALMA_COMPILER="$SCRATCH/C" TMPDIR="$SCRATCH/tmp" timeout 120 "$ROOT/talma_build.sh" --target "$HOST_ID" "$ROOT/tests/fixtures/platform/tailcall.talma" -o "$SCRATCH/run/tailcall" ) \
  >"$SCRATCH/tail.build.out" 2>"$SCRATCH/tail.build.err"
TAIL_BUILD_RC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/run/tailcall" ) \
  >"$SCRATCH/tail.out" 2>"$SCRATCH/tail.err"
TAIL_RUN_RC=$?
set -e
[ "$TAIL_BUILD_RC" -eq 0 ] || fail "host-target tail-call fixture driver build failed (rc=$TAIL_BUILD_RC): $(head -1 "$SCRATCH/tail.build.err")"
[ "$TAIL_RUN_RC" -eq 0 ] || fail "host-target tail-call fixture exited $TAIL_RUN_RC: $(head -1 "$SCRATCH/tail.err")"
info "(platform fixtures) host-target platform and direct tail-call fixtures built and ran ok"

# (4) Host-target C header probe against the Talma std/os probe.
if ! cc -o "$SCRATCH/target_abi_c" "$TGT_ROOT/probe/target_abi.c" >"$SCRATCH/cprobe.cc.out" 2>"$SCRATCH/cprobe.cc.err"; then
  printf 'ABI MISMATCH target=%s host=unknown field=probe_compile actual=compile_failed expected=ok\n' "$HOST_ID" >&2
  fail "C target header probe compile failed: $(head -1 "$SCRATCH/cprobe.cc.err")"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/target_abi_c" ) \
  >"$SCRATCH/cprobe.out" 2>"$SCRATCH/cprobe.err"
CPROBE_RC=$?
set -e
if [ "$CPROBE_RC" -ne 0 ]; then
  printf 'ABI MISMATCH target=%s host=unknown field=host actual=probe_failed expected=%s\n' "$HOST_ID" "$HOST_ID" >&2
  fail "C target header probe exited $CPROBE_RC: $(head -1 "$SCRATCH/cprobe.err")"
fi

KEYS='osWordSize osPointerSize osPointerAlign osLongSize osLongAlign osIntSize osIntAlign osSizeTSize osSsizeTSize osOffTSize osOffTAlign osInoTSize osDevTSize osModeTSize osModeTAlign osTimeTSize osTimeTAlign osEndianLittle osPathMax osNameMax osPipeBuf osPageSize osErrnoIntr osErrnoNoEnt osErrnoBadFd osErrnoAcces osErrnoEio osORdOnly osOWrOnly osORdWr osOCreat osOTrunc osOAppend osMode0644 osSIfmt osSIfdir osSIfreg osSIfsym osDtUnknown osDtDir osDtReg osDtLnk osStatSize osStatOffDev osStatOffIno osStatOffMode osStatOffSize osStatOffBlksize osStatOffBlocks osDirentSize osDirentOffType osDirentOffName'
cat > "$SCRATCH/abi_compare.py" <<'PY'
import sys, re
c_path, t_path, tid_path, keys_arg = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
keys = keys_arg.split()
raw = open(tid_path, 'rb').read()
if raw.endswith(b'\n'):
    raw = raw[:-1]
if len(raw) == 0 or b'\n' in raw or b'\r' in raw:
    print(f"TARGET-ID INVALID rejected={raw!r}")
    sys.exit(2)
try:
    tid = raw.decode('ascii')
except Exception:
    print(f"TARGET-ID INVALID rejected={raw!r}")
    sys.exit(2)
if not re.fullmatch(r'[a-z0-9_]+-[a-z0-9_]+-[a-z0-9_]+', tid):
    print(f"TARGET-ID INVALID rejected={tid}")
    sys.exit(2)

def parse(path):
    m = {}
    dups = []
    bad = []
    with open(path, 'r', errors='replace') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            if '=' not in line:
                bad.append(line)
                continue
            k, v = line.split('=', 1)
            if k in m:
                dups.append(k)
            m[k] = v
    return m, dups, bad

cm, cdups, cbad = parse(c_path)
tm, tdups, tbad = parse(t_path)
if cbad:
    print(f"ABI MISMATCH target={tid} host=missing field=parse actual={cbad[0]} expected=key=value")
    sys.exit(1)
host = cm.get('host')
if host is None:
    print(f"ABI MISMATCH target={tid} host=missing field=host_missing actual=missing expected={tid}")
    sys.exit(1)
if host != tid:
    print(f"ABI MISMATCH target={tid} host={host} field=host actual={host} expected={tid}")
    sys.exit(1)
if tbad:
    print(f"ABI MISMATCH target={tid} host={host} field=parse actual={tbad[0]} expected=key=value")
    sys.exit(1)
ttarget = tm.get('target')
if ttarget is None:
    print(f"ABI MISMATCH target={tid} host={host} field=target_missing actual=missing expected={tid}")
    sys.exit(1)
if ttarget != tid:
    print(f"ABI MISMATCH target={tid} host={host} field=target actual={ttarget} expected={tid}")
    sys.exit(1)
allowed = set(keys) | {'host', 'target'}
for k in sorted(set(cm) - allowed):
    print(f"ABI MISMATCH target={tid} host={host} field={k}_unexpected actual={cm[k]} expected=absent")
    sys.exit(1)
for k in sorted(set(tm) - allowed):
    print(f"ABI MISMATCH target={tid} host={host} field={k}_unexpected actual={tm[k]} expected=absent")
    sys.exit(1)
if 'host' in cdups:
    print(f"ABI MISMATCH target={tid} host={host} field=host_duplicate actual=duplicate expected={host}")
    sys.exit(1)
if 'target' in tdups:
    print(f"ABI MISMATCH target={tid} host={host} field=target_duplicate actual=duplicate expected={tid}")
    sys.exit(1)
for k in keys:
    if k not in cm or k not in tm:
        print(f"ABI MISMATCH target={tid} host={host} field={k}_missing actual={cm.get(k, 'missing')} expected={tm.get(k, 'missing')}")
        sys.exit(1)
    if k in cdups or k in tdups:
        print(f"ABI MISMATCH target={tid} host={host} field={k}_duplicate actual=duplicate expected={tm.get(k, 'missing')}")
        sys.exit(1)
    cv = cm[k]
    tv = tm[k]
    try:
        ci = int(cv, 10)
        ti = int(tv, 10)
    except ValueError:
        print(f"ABI MISMATCH target={tid} host={host} field={k} actual={cv} expected={tv}")
        sys.exit(1)
    if ci != ti:
        print(f"ABI MISMATCH target={tid} host={host} field={k} actual={cv} expected={tv}")
        sys.exit(1)
print(f"ABI MATCH target={tid} host={host}")
sys.exit(0)
PY

TALMA_PROBE="$ROOT/tests/fixtures/platform/os_abi_probe_$HOST_ID.talma"
if ! ( ulimit -c 0; ulimit -v 4000000; timeout 120 "$SCRATCH/C" --target "$HOST_ID" \
    -I "$TGT_ROOT" -I "$LIB" -I "$ROOT/collections/lib" -I "$ROOT/stdlib/lib" \
    "$TALMA_PROBE" ) > "$SCRATCH/talma_probe.clif" 2>"$SCRATCH/talma_probe.cc.err"; then
  printf 'ABI MISMATCH target=%s host=%s field=probe_compile actual=compile_failed expected=ok\n' "$HOST_ID" "$HOST_ID" >&2
  fail "Talma ABI probe compile failed: $(head -1 "$SCRATCH/talma_probe.cc.err")"
fi
if ! ( ulimit -c 0; ulimit -v 4000000; timeout 120 "$ASM" --target "$HOST_ID" "$SCRATCH/talma_probe.clif" "$SCRATCH/talma_probe.o" ) \
  >"$SCRATCH/talma_probe.asm.out" 2>"$SCRATCH/talma_probe.asm.err"; then
  printf 'ABI MISMATCH target=%s host=%s field=probe_assemble actual=assemble_failed expected=ok\n' "$HOST_ID" "$HOST_ID" >&2
  fail "Talma ABI probe assemble failed: $(head -1 "$SCRATCH/talma_probe.asm.err")"
fi
if ! ( ulimit -c 0; ulimit -v 4000000; timeout 120 cc -o "$SCRATCH/talma_probe" "$SCRATCH/talma_probe.o" ) \
  >"$SCRATCH/talma_probe.link.out" 2>"$SCRATCH/talma_probe.link.err"; then
  printf 'ABI MISMATCH target=%s host=%s field=probe_link actual=link_failed expected=ok\n' "$HOST_ID" "$HOST_ID" >&2
  fail "Talma ABI probe link failed: $(head -1 "$SCRATCH/talma_probe.link.err")"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/talma_probe" ) \
  >"$SCRATCH/talma_probe.out" 2>"$SCRATCH/talma_probe.err"
TPROBE_RC=$?
set -e
if [ "$TPROBE_RC" -ne 0 ]; then
  printf 'ABI MISMATCH target=%s host=%s field=probe_run actual=probe_failed expected=0\n' "$HOST_ID" "$HOST_ID" >&2
  fail "Talma ABI probe exited $TPROBE_RC: $(head -1 "$SCRATCH/talma_probe.err")"
fi
set +e
python3 "$SCRATCH/abi_compare.py" "$SCRATCH/cprobe.out" "$SCRATCH/talma_probe.out" "$TGT_ROOT/target-id" "$KEYS" \
  > "$SCRATCH/abi_pos.out" 2>&1
ABI_RC=$?
set -e
if [ "$ABI_RC" -ne 0 ]; then
  cat "$SCRATCH/abi_pos.out" >&2
  fail "positive ABI compare failed (rc=$ABI_RC)"
fi
grep -Fxq "ABI MATCH target=$HOST_ID host=$HOST_ID" "$SCRATCH/abi_pos.out" \
  || fail "positive ABI compare line differs: $(cat "$SCRATCH/abi_pos.out")"
cat "$SCRATCH/abi_pos.out"
info "(platform ABI measured) $(grep -E '^(osWordSize|osPointerSize|osLongSize|osIntSize|osPageSize|osPathMax|osNameMax|osPipeBuf|osStatSize|osStatOffDev|osStatOffIno|osStatOffMode|osStatOffSize|osStatOffBlksize|osStatOffBlocks|osDirentSize|osDirentOffType|osDirentOffName)=' "$SCRATCH/cprobe.out" | tr '\n' ' ')"

# (5) Injected expected-value mismatch arm via a scratch std/os copy.
MUT_ROOT="$SCRATCH/mut_root"
rm -rf "$MUT_ROOT"
cp -R "$TGT_ROOT" "$MUT_ROOT"
sed 's/(defn osPathMax () i64 4096)/(defn osPathMax () i64 4095)/' \
  "$TGT_ROOT/std/os.talma" > "$MUT_ROOT/std/os.talma"
if cmp -s "$TGT_ROOT/std/os.talma" "$MUT_ROOT/std/os.talma"; then
  fail "mismatch arm sed matched nothing"
fi
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 120 "$SCRATCH/C" --target "$HOST_ID" \
    -I "$MUT_ROOT" -I "$LIB" -I "$ROOT/collections/lib" -I "$ROOT/stdlib/lib" \
    "$TALMA_PROBE" ) > "$SCRATCH/talma_probe_mut.clif" 2>"$SCRATCH/talma_probe_mut.cc.err"
MUT_CC_RC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 120 "$ASM" --target "$HOST_ID" \
    "$SCRATCH/talma_probe_mut.clif" "$SCRATCH/talma_probe_mut.o" ) \
  >"$SCRATCH/talma_probe_mut.asm.out" 2>"$SCRATCH/talma_probe_mut.asm.err"
MUT_ASM_RC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 120 cc -o "$SCRATCH/talma_probe_mut" "$SCRATCH/talma_probe_mut.o" ) \
  >"$SCRATCH/talma_probe_mut.link.out" 2>"$SCRATCH/talma_probe_mut.link.err"
MUT_LINK_RC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$SCRATCH/talma_probe_mut" ) \
  >"$SCRATCH/talma_probe_mut.out" 2>"$SCRATCH/talma_probe_mut.err"
MUT_RUN_RC=$?
set -e
[ "$MUT_CC_RC" -eq 0 ] || fail "mutated Talma ABI probe compile failed: $(head -1 "$SCRATCH/talma_probe_mut.cc.err")"
[ "$MUT_ASM_RC" -eq 0 ] || fail "mutated Talma ABI probe assemble failed: $(head -1 "$SCRATCH/talma_probe_mut.asm.err")"
[ "$MUT_LINK_RC" -eq 0 ] || fail "mutated Talma ABI probe link failed: $(head -1 "$SCRATCH/talma_probe_mut.link.err")"
[ "$MUT_RUN_RC" -eq 0 ] || fail "mutated Talma ABI probe exited $MUT_RUN_RC: $(head -1 "$SCRATCH/talma_probe_mut.err")"
set +e
python3 "$SCRATCH/abi_compare.py" "$SCRATCH/cprobe.out" "$SCRATCH/talma_probe_mut.out" "$MUT_ROOT/target-id" "$KEYS" \
  > "$SCRATCH/abi_mut.out" 2>&1
ABI_MUT_RC=$?
set -e
[ "$ABI_MUT_RC" -ne 0 ] || fail "mismatch arm compare exited 0 under mutated osPathMax"
EXPECT_MUT="ABI MISMATCH target=$HOST_ID host=$HOST_ID field=osPathMax actual=4096 expected=4095"
grep -Fxq "$EXPECT_MUT" "$SCRATCH/abi_mut.out" \
  || fail "mismatch arm diagnostic differs: $(cat "$SCRATCH/abi_mut.out")"
info "(platform ABI fault) $(head -1 "$SCRATCH/abi_mut.out")"

# (6) Fail-closed arms: driver unknown id, driver host mismatch, assembler.
make_spy() { # path log
  cat > "$1" <<EOF
#!/bin/sh
printf 'CALLED\\n' > "$2"
exit 1
EOF
  chmod 755 "$1"
}
FC="$SCRATCH/fc"
mkdir -p "$FC/unknown/cwd" "$FC/unknown/tmp" "$FC/unknown/out" \
         "$FC/mismatch/cwd" "$FC/mismatch/tmp" "$FC/mismatch/out"
make_spy "$FC/unknown/spy" "$FC/unknown/compiler.log"
make_spy "$FC/mismatch/spy" "$FC/mismatch/compiler.log"

set +e
( cd "$FC/unknown/cwd" && TALMA_COMPILER="$FC/unknown/spy" TMPDIR="$FC/unknown/tmp" \
    timeout 30 "$ROOT/talma_build.sh" --target linux-glibc-riscv64 \
    "$ROOT/tests/fixtures/platform/platform.talma" -o "$FC/unknown/out/prog" ) \
  >"$FC/unknown/stdout" 2>"$FC/unknown/stderr"
DRV_UNK_RC=$?
set -e
[ "$DRV_UNK_RC" -ne 0 ] || fail "driver unknown target exited 0"
grep -Fq 'linux-glibc-riscv64' "$FC/unknown/stderr" \
  || fail "driver unknown target stderr missing id: $(head -1 "$FC/unknown/stderr")"
grep -Fq 'linux-glibc-riscv64/target-id' "$FC/unknown/stderr" \
  || fail "driver unknown target stderr missing target root: $(head -1 "$FC/unknown/stderr")"
grep -Fq 'missing' "$FC/unknown/stderr" \
  || fail "driver unknown target stderr missing missing: $(head -1 "$FC/unknown/stderr")"
[ ! -e "$FC/unknown/compiler.log" ] || fail "driver unknown target invoked compiler"
[ ! -e "$FC/unknown/out/prog" ] || fail "driver unknown target created output"
info "(platform fail-closed driver unknown) $(head -1 "$FC/unknown/stderr")"

set +e
( cd "$FC/mismatch/cwd" && TALMA_COMPILER="$FC/mismatch/spy" TMPDIR="$FC/mismatch/tmp" \
    timeout 30 "$ROOT/talma_build.sh" --target "$OTHER_ID" \
    "$ROOT/tests/fixtures/platform/platform.talma" -o "$FC/mismatch/out/prog" ) \
  >"$FC/mismatch/stdout" 2>"$FC/mismatch/stderr"
DRV_MIS_RC=$?
set -e
[ "$DRV_MIS_RC" -ne 0 ] || fail "driver host mismatch exited 0"
grep -Fq "host=$HOST_ID" "$FC/mismatch/stderr" \
  || fail "driver host mismatch stderr missing host=: $(head -1 "$FC/mismatch/stderr")"
grep -Fq "target=$OTHER_ID" "$FC/mismatch/stderr" \
  || fail "driver host mismatch stderr missing target=: $(head -1 "$FC/mismatch/stderr")"
[ ! -e "$FC/mismatch/compiler.log" ] || fail "driver host mismatch invoked compiler"
[ ! -e "$FC/mismatch/out/prog" ] || fail "driver host mismatch created output"
info "(platform fail-closed driver mismatch) $(head -1 "$FC/mismatch/stderr")"

ASMDIR="$FC/asm"
mkdir -p "$ASMDIR"
cat > "$ASMDIR/a.clif" <<'CEOF'
function %main() -> i32 system_v {
block0:
    v0 = iconst.i32 0
    return v0
}
CEOF
prep_pre() {
  printf 'KEEP\n' > "$1"
  chmod 600 "$1"
}
check_pre() {
  [ -f "$1" ] && [ "$(cat "$1")" = "KEEP" ] && [ "$(stat -c '%a' "$1")" = "600" ]
}
as_unknown="$ASMDIR/unknown.o"
prep_pre "$as_unknown"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$ASM" --target linux-glibc-riscv64 "$ASMDIR/a.clif" "$as_unknown" ) \
  >"$ASMDIR/unknown.out" 2>"$ASMDIR/unknown.err"
ASM_UNK_RC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$ASM" --target linux-glibc-riscv64 "$ASMDIR/a.clif" "$ASMDIR/unknown_fresh.o" ) \
  >"$ASMDIR/unknown_fresh.out" 2>"$ASMDIR/unknown_fresh.err"
ASM_UNK_FRESH_RC=$?
set -e
[ "$ASM_UNK_RC" -ne 0 ] || fail "assembler unknown id exited 0"
[ "$ASM_UNK_FRESH_RC" -ne 0 ] || fail "assembler unknown id fresh output exited 0"
grep -Fq 'linux-glibc-riscv64' "$ASMDIR/unknown.err" \
  || fail "assembler unknown id stderr missing id: $(head -1 "$ASMDIR/unknown.err")"
grep -Fq -- '--target' "$ASMDIR/unknown.err" \
  || fail "assembler unknown id stderr missing --target: $(head -1 "$ASMDIR/unknown.err")"
check_pre "$as_unknown" || fail "assembler unknown id changed pre-existing output"
[ ! -e "$ASMDIR/unknown_fresh.o" ] || fail "assembler unknown id wrote fresh object"
info "(platform fail-closed assembler unknown) $(head -1 "$ASMDIR/unknown.err")"

as_other="$ASMDIR/other.o"
prep_pre "$as_other"
set +e
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$ASM" --target "$OTHER_ID" "$ASMDIR/a.clif" "$as_other" ) \
  >"$ASMDIR/other.out" 2>"$ASMDIR/other.err"
ASM_OTH_RC=$?
( ulimit -c 0; ulimit -v 4000000; timeout 10 "$ASM" --target "$OTHER_ID" "$ASMDIR/a.clif" "$ASMDIR/other_fresh.o" ) \
  >"$ASMDIR/other_fresh.out" 2>"$ASMDIR/other_fresh.err"
ASM_OTH_FRESH_RC=$?
set -e
[ "$ASM_OTH_RC" -ne 0 ] || fail "assembler non-host target exited 0"
[ "$ASM_OTH_FRESH_RC" -ne 0 ] || fail "assembler non-host target fresh output exited 0"
grep -Fq "$OTHER_ID" "$ASMDIR/other.err" \
  || fail "assembler non-host stderr missing target id: $(head -1 "$ASMDIR/other.err")"
grep -Fq "$HOST_ID" "$ASMDIR/other.err" \
  || fail "assembler non-host stderr missing host id: $(head -1 "$ASMDIR/other.err")"
check_pre "$as_other" || fail "assembler non-host changed pre-existing output"
[ ! -e "$ASMDIR/other_fresh.o" ] || fail "assembler non-host wrote fresh object"
info "(platform fail-closed assembler non-host) $(head -1 "$ASMDIR/other.err")"

info "(platform fail-closed) unknown target, host mismatch, and assembler arms ok"
info "check-platform: all checks passed host=$HOST_ID"
