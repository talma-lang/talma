import sys

path = sys.argv[1]
try:
    text = open(path, encoding="utf-8").read()
except OSError as exc:
    print(f"PLATFORM POLICY FAIL: cannot read {path}: {exc}")
    sys.exit(1)

required = [
    'SUPPORTED_TARGETS="linux-glibc-x86_64 linux-glibc-aarch64"',
    'linux-glibc-x86_64)',
    'OTHER_ID=linux-glibc-aarch64 ;;',
    'linux-glibc-aarch64)',
    'OTHER_ID=linux-glibc-x86_64 ;;',
    'printf \'linux-glibc-x86_64\\n\' | cmp -s - "$SCRATCH/host_id.out"',
    'printf \'linux-glibc-aarch64\\n\' | cmp -s - "$SCRATCH/host_id.out"',
    'TALMA_PROBE="$ROOT/tiers/talma_o6/test/os_abi_probe_$HOST_ID.talma"',
    'grep -Fxq "ABI MATCH target=$HOST_ID host=$HOST_ID" "$SCRATCH/abi_pos.out"',
    'ABI MISMATCH target=$HOST_ID host=$HOST_ID field=osPathMax',
]

for snippet in required:
    if snippet not in text:
        print(f"PLATFORM POLICY FAIL: missing target-naming snippet: {snippet}")
        sys.exit(1)

print("PLATFORM POLICY OK: target naming table and expectations present")
