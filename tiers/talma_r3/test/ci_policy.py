import re
import sys

path = sys.argv[1]
try:
    text = open(path, encoding="utf-8").read()
except OSError as exc:
    print(f"CI POLICY FAIL: cannot read {path}: {exc}")
    sys.exit(1)
lines = text.splitlines()


def fail(message):
    print(f"CI POLICY FAIL: {message}")
    sys.exit(1)


lower_text = text.lower()
for bad in ("continue-on-error", "qemu", "emulat", "cross-compil", "perf_counter", "date +%s", "wall-clock", "wall clock"):
    if bad in lower_text:
        fail(f"forbidden token present: {bad}")
for line in lines:
    if re.match(r"^\s*if\s*:", line):
        fail(f"disabled or conditional step: {line.strip()}")

if not any(line.strip() == "on:" for line in lines):
    fail("missing on: trigger block")
if not any(re.match(r"^  push:\s*$", line) for line in lines):
    fail("missing push trigger")
if not any(re.match(r"^  pull_request:\s*$", line) for line in lines):
    fail("missing pull_request trigger")

try:
    jobs_i = next(i for i, line in enumerate(lines) if line.rstrip() == "jobs:")
except StopIteration:
    fail("missing jobs: block")

jobs = {}
current = None
buf = []
for line in lines[jobs_i + 1:]:
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if not line.startswith(" "):
        break
    m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
    if m:
        if current is not None:
            jobs[current] = buf
        current = m.group(1)
        buf = []
    else:
        if current is None:
            fail(f"unexpected content before first job: {line.strip()}")
        buf.append(line)
if current is not None:
    jobs[current] = buf

want_jobs = {
    "check": ("ubuntu-latest", "bash talma_r3/check-step.sh"),
    "platform-arm64": ("ubuntu-24.04-arm", "bash talma_o6/check-platform.sh"),
}
if set(jobs) != set(want_jobs):
    fail(f"jobs differ: got {sorted(jobs)}, expected {sorted(want_jobs)}")

for job, (runner, gate) in want_jobs.items():
    block = jobs[job]
    runs = [m.group(1).strip() for line in block for m in [re.match(r"^    runs-on:\s*(.+?)\s*$", line)] if m]
    if runs != [runner]:
        fail(f"job {job} runs-on is {runs}, expected [{runner}]")
    timeouts = [m.group(1).strip() for line in block for m in [re.match(r"^    timeout-minutes:\s*(.+?)\s*$", line)] if m]
    if timeouts != ["15"]:
        fail(f"job {job} timeout-minutes is {timeouts}, expected ['15']")
    names = [m.group(1).strip() for line in block for m in [re.match(r"^    name:\s*(.+?)\s*$", line)] if m]
    if names and names != [job]:
        fail(f"job {job} name is {names}, expected [{job}]")
    extra = [line.strip() for line in block
             if re.match(r"^    [A-Za-z0-9_-]+:", line)
             and not re.match(r"^    (name|runs-on|timeout-minutes):", line)
             and not line.startswith("    steps:")]
    if extra:
        fail(f"job {job} has unexpected job keys: {extra}")
    steps = []
    cur = None
    for line in block:
        if line.startswith("      - "):
            if cur is not None:
                steps.append(cur)
            cur = [line[len("      - "):]]
        elif cur is not None:
            cur.append(line.strip())
    if cur is not None:
        steps.append(cur)
    normalized = [" ".join(part.strip() for part in step if part.strip()) for step in steps]
    expected = [
        "uses: actions/checkout@v4",
        "uses: dtolnay/rust-toolchain@master with: toolchain: 1.99.1",
        "run: cargo build --release --locked --manifest-path assembler/Cargo.toml",
        "run: bash assembler/check-step.sh",
        f"run: {gate}",
    ]
    if normalized != expected:
        fail(f"job {job} steps differ: got {normalized}, expected {expected}")

print(f"CI POLICY OK: jobs={','.join(sorted(jobs))} runners={','.join(want_jobs[j][0] for j in sorted(want_jobs))}")
