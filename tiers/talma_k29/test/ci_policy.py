#!/usr/bin/env python3
"""Policy checker for the talma_k1 CI workflow."""

import pathlib
import re
import sys

ALLOWED_IF = "if: steps.classify.outputs.heavy == 'true'"
ALLOWED_GROUP = "${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.ref || github.sha }}"
FORBIDDEN_TOKENS = (
    "continue-on-error",
    "qemu",
    "emulat",
    "cross-compil",
    "perf_counter",
    "date +%s",
    "wall-clock",
    "wall clock",
)

CHECK_STEPS = [
    ("uses: actions/checkout@v4\nwith:\nfetch-depth: 0", False),
    (
        "name: Classify changed files\n"
        "id: classify\n"
        "run: python3 current/test/change_policy.py --github-output \"$GITHUB_OUTPUT\"",
        False,
    ),
    (
        "name: Static docs policy\n"
        "run: bash current/check-docs.sh",
        False,
    ),
    (
        "uses: actions/cache@v4\n"
        f"{ALLOWED_IF}\n"
        "with:\n"
        "path: |\n"
        "~/.cargo/registry\n"
        "assembler/target\n"
        "key: cargo-1.99.1-${{ runner.os }}-${{ runner.arch }}-${{ hashFiles('assembler/Cargo.lock') }}",
        True,
    ),
    (
        "uses: dtolnay/rust-toolchain@master\n"
        f"{ALLOWED_IF}\n"
        "with:\n"
        "toolchain: 1.99.1",
        True,
    ),
    (
        "name: Build assembler\n"
        f"{ALLOWED_IF}\n"
        "run: cargo build --release --locked --manifest-path assembler/Cargo.toml",
        True,
    ),
    (
        "name: Assembler gate\n"
        f"{ALLOWED_IF}\n"
        "run: bash assembler/check-step.sh",
        True,
    ),
    (
        "name: Tier gate\n"
        f"{ALLOWED_IF}\n"
        "run: bash current/check-step.sh",
        True,
    ),
]

PLATFORM_STEPS = [
    ("uses: actions/checkout@v4\nwith:\nfetch-depth: 0", False),
    (
        "name: Classify changed files\n"
        "id: classify\n"
        "run: python3 current/test/change_policy.py --github-output \"$GITHUB_OUTPUT\"",
        False,
    ),
    (
        "name: Static docs policy\n"
        "run: bash current/check-docs.sh",
        False,
    ),
    (
        "uses: actions/cache@v4\n"
        f"{ALLOWED_IF}\n"
        "with:\n"
        "path: |\n"
        "~/.cargo/registry\n"
        "assembler/target\n"
        "key: cargo-1.99.1-${{ runner.os }}-${{ runner.arch }}-${{ hashFiles('assembler/Cargo.lock') }}",
        True,
    ),
    (
        "uses: dtolnay/rust-toolchain@master\n"
        f"{ALLOWED_IF}\n"
        "with:\n"
        "toolchain: 1.99.1",
        True,
    ),
    (
        "name: Build assembler\n"
        f"{ALLOWED_IF}\n"
        "run: cargo build --release --locked --manifest-path assembler/Cargo.toml",
        True,
    ),
    (
        "name: Assembler gate\n"
        f"{ALLOWED_IF}\n"
        "run: bash assembler/check-step.sh",
        True,
    ),
    (
        "name: Platform gate\n"
        f"{ALLOWED_IF}\n"
        "run: bash tiers/talma_o6/check-platform.sh",
        True,
    ),
]

EXPECTED_STEPS = {
    "check": CHECK_STEPS,
    "platform-arm64": PLATFORM_STEPS,
}

EXPECTED_RUNNERS = {
    "check": "ubuntu-latest",
    "platform-arm64": "ubuntu-24.04-arm",
}
EXPECTED_TIMEOUTS = {"check": "20", "platform-arm64": "15"}


def fail(message):
    print(f"CI POLICY FAIL: {message}")
    sys.exit(1)


def parse_top_level(lines):
    entries = []
    for i, line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            m = re.match(r"^([A-Za-z0-9_-]+):(?:\s*(.*?))?\s*$", line)
            if not m:
                fail(f"unexpected top-level line: {line}")
            entries.append((i, m.group(1), m.group(2) or ""))
    return entries


def block_after(lines, top_entries, key):
    for pos, (lineno, name, value) in enumerate(top_entries):
        if name != key:
            continue
        end = top_entries[pos + 1][0] if pos + 1 < len(top_entries) else len(lines)
        return lineno, value, lines[lineno + 1:end]
    return None, None, None


def parse_concurrency(lines, top_entries):
    lineno, _value, block = block_after(lines, top_entries, "concurrency")
    if lineno is None:
        fail("missing top-level concurrency block")
    values = {}
    for line in block:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^  ([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if not m:
            fail(f"unexpected concurrency line: {line}")
        key, val = m.group(1), m.group(2)
        if key in values:
            fail(f"duplicate concurrency key: {key}")
        values[key] = val
    extra = sorted(set(values) - {"group", "cancel-in-progress"})
    if extra:
        fail(f"unknown concurrency key: {extra[0]}")
    if "group" not in values:
        fail("missing concurrency group")
    group = values["group"]
    if group != ALLOWED_GROUP:
        fail(
            "concurrency group must use the per-push-commit PR-grouped expression: "
            f"{group}"
        )
    if "cancel-in-progress" not in values:
        fail("missing cancel-in-progress")
    cancel = values["cancel-in-progress"]
    allowed_cancel = "${{ github.event_name == 'pull_request' }}"
    if cancel != allowed_cancel:
        fail(f"cancel-in-progress must be pull-request-only: {cancel}")


def parse_triggers(lines, top_entries):
    lineno, value, block = block_after(lines, top_entries, "on")
    if lineno is None:
        fail("missing on: trigger block")
    if value.strip() != "":
        fail(f"on trigger block must be a mapping, got: {value}")
    triggers = {}
    cur = None
    for line in block:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  ") and not line.startswith("   "):
            m = re.match(r"^  ([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
            if not m:
                fail(f"unexpected on trigger line: {line}")
            key, val = m.group(1), m.group(2)
            if key in triggers:
                fail(f"duplicate or nested trigger key: {key}")
            if val != "":
                fail(f"trigger key must have a mapping block: {key}")
            triggers[key] = []
            cur = key
        elif line.startswith("    "):
            if cur is None:
                fail(f"trigger filter before trigger key: {line}")
            triggers[cur].append(line.strip())
        else:
            fail(f"unexpected on trigger line: {line}")
    if not triggers:
        fail("empty on trigger block")
    allowed = {"push", "pull_request"}
    extra = sorted(set(triggers) - allowed)
    if extra:
        fail(f"unexpected trigger key: {extra[0]}")
    missing = sorted(allowed - set(triggers))
    if missing:
        fail(f"missing trigger: {missing[0]}")
    if triggers["push"] != ["branches: [main]"]:
        fail(f"push trigger filters differ: {triggers['push']}")
    if triggers["pull_request"] != []:
        fail(f"pull_request trigger has filters: {triggers['pull_request']}")


def parse_jobs(lines, top_entries):
    lineno, _value, block = block_after(lines, top_entries, "jobs")
    if lineno is None:
        fail("missing jobs: block")
    jobs = {}
    cur = None
    for offset, line in enumerate(block):
        absno = lineno + 1 + offset
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            fail(f"unexpected line in jobs block: {line}")
        m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
        if m:
            cur = m.group(1)
            if cur in jobs:
                fail(f"duplicate job: {cur}")
            jobs[cur] = []
            continue
        if cur is None:
            fail(f"job content before job name: {line}")
        jobs[cur].append((absno, line))
    return jobs


def parse_steps(job, entries):
    steps = []
    cur = None
    for absno, line in entries:
        if not line.startswith("      "):
            if cur is None and re.match(r"^    (name|runs-on|timeout-minutes|steps):", line):
                continue
            if re.match(r"^    (name|runs-on|timeout-minutes):", line):
                fail(f"job {job} header line after steps: {line.strip()}")
            fail(f"job {job} unexpected line: {line}")
        if line.startswith("      - "):
            if cur is not None:
                steps.append(cur)
            cur = {
                "lines": [line[len("      - "):].strip()],
                "linenos": [absno],
            }
        elif line.startswith("      "):
            if cur is None:
                fail(f"job {job} step continuation before step")
            cur["lines"].append(line.strip())
            cur["linenos"].append(absno)
        else:
            fail(f"job {job} unexpected line: {line}")
    if cur is not None:
        steps.append(cur)
    return steps


def check_job(job, entries):
    runner_lines = []
    timeout_lines = []
    name_lines = []
    for _absno, line in entries:
        m = re.match(r"^    runs-on:\s*(.+?)\s*$", line)
        if m:
            runner_lines.append(m.group(1))
            continue
        m = re.match(r"^    timeout-minutes:\s*(.+?)\s*$", line)
        if m:
            timeout_lines.append(m.group(1))
            continue
        m = re.match(r"^    name:\s*(.+?)\s*$", line)
        if m:
            name_lines.append(m.group(1))
            continue
    if runner_lines != [EXPECTED_RUNNERS[job]]:
        fail(f"job {job} runs-on is {runner_lines}")
    if timeout_lines != [EXPECTED_TIMEOUTS[job]]:
        fail(f"job {job} timeout-minutes is {timeout_lines}")
    if name_lines != [job]:
        fail(f"job {job} name is {name_lines}")

    steps = parse_steps(job, entries)
    texts = ["\n".join(step["lines"]) for step in steps]

    cache_steps = [i for i, t in enumerate(texts) if "uses: actions/cache@v4" in t]
    if len(cache_steps) != 1:
        fail(f"job {job} Cargo cache step count is {len(cache_steps)}")
    cache_lines = steps[cache_steps[0]]["lines"]
    cache_text = texts[cache_steps[0]]
    if "~/.cargo/registry" not in cache_lines:
        fail(f"job {job} cache missing path ~/.cargo/registry")
    if "assembler/target" not in cache_lines:
        fail(f"job {job} cache missing path assembler/target")
    if "path: |" not in cache_lines:
        fail(f"job {job} cache missing path block")
    key_lines = [l for l in cache_lines if l.startswith("key:")]
    if len(key_lines) != 1:
        fail(f"job {job} cache key count is {len(key_lines)}")
    key = key_lines[0]
    for token, label in (
        ("assembler/Cargo.lock", "lock file"),
        ("1.99.1", "Rust version"),
        ("runner.os", "runner OS"),
        ("runner.arch", "runner architecture"),
    ):
        if token not in key:
            fail(f"job {job} cache key missing {label}: {key}")
    if f"{ALLOWED_IF}\n" not in cache_text:
        fail(f"job {job} cache step missing allowed heavy condition")

    classify_steps = [i for i, t in enumerate(texts) if "\nid: classify\n" in "\n" + t + "\n"]
    if len(classify_steps) != 1:
        fail(f"job {job} classification step count is {len(classify_steps)}")
    if "current/test/change_policy.py" not in texts[classify_steps[0]]:
        fail(f"job {job} classification step missing change_policy.py")
    if "$GITHUB_OUTPUT" not in texts[classify_steps[0]]:
        fail(f"job {job} classification step missing GITHUB_OUTPUT")
    docs_steps = [i for i, t in enumerate(texts) if "bash current/check-docs.sh" in t]
    if len(docs_steps) != 1:
        fail(f"job {job} static docs check step count is {len(docs_steps)}")

    expected_gate = (
        "bash current/check-step.sh" if job == "check" else "bash tiers/talma_o6/check-platform.sh"
    )
    gate_lines = [
        l
        for t in texts
        for l in t.splitlines()
        if re.match(r"^run: bash (?:current/check-step\.sh|tiers/talma_[a-z0-9]+/check-platform\.sh)$", l)
    ]
    if gate_lines != [f"run: {expected_gate}"]:
        fail(f"job {job} gate commands differ: {gate_lines}")
    if "run: cargo build --release --locked --manifest-path assembler/Cargo.toml" not in "\n".join(texts):
        fail(f"job {job} missing cargo build command")
    if "run: bash assembler/check-step.sh" not in "\n".join(texts):
        fail(f"job {job} missing assembler check command")

    expected = [text for text, _heavy in EXPECTED_STEPS[job]]
    if texts != expected:
        for i in range(max(len(texts), len(expected))):
            got = texts[i] if i < len(texts) else "<missing>"
            want = expected[i] if i < len(expected) else "<extra>"
            if got != want:
                fail(f"job {job} steps differ at index {i}: got {got!r} expected {want!r}")
    return steps


def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--root":
        path = pathlib.Path(args[1]) / ".github" / "workflows" / "ci.yml"
    elif len(args) == 1 and not args[0].startswith("-"):
        path = pathlib.Path(args[0])
    else:
        fail("usage: ci_policy.py [--root <root>] | <workflow>")
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")

    lower = text.lower()
    for bad in FORBIDDEN_TOKENS:
        if bad in lower:
            fail(f"forbidden token present: {bad}")

    lines = text.splitlines()
    top_entries = parse_top_level(lines)
    names = [name for _lineno, name, _value in top_entries]
    if len(names) != len(set(names)):
        fail("duplicate top-level key")
    allowed_top = {"name", "on", "concurrency", "jobs"}
    extra = sorted(set(names) - allowed_top)
    if extra:
        fail(f"unknown top-level key: {extra[0]}")
    for required in ("name", "on", "jobs"):
        if required not in names:
            fail(f"missing top-level key: {required}")

    parse_triggers(lines, top_entries)
    jobs = parse_jobs(lines, top_entries)
    want_jobs = {"check", "platform-arm64"}
    if set(jobs) != want_jobs:
        fail(f"jobs differ: got {sorted(jobs)}, expected {sorted(want_jobs)}")
    parse_concurrency(lines, top_entries)

    all_steps = {}
    for job in ("check", "platform-arm64"):
        all_steps[job] = check_job(job, jobs[job])

    line_to_step = {}
    for job, steps in all_steps.items():
        for idx, step in enumerate(steps):
            for lineno in step["linenos"]:
                line_to_step[lineno] = (job, idx)

    heavy_by_job = {
        job: {i for i, (_text, heavy) in enumerate(EXPECTED_STEPS[job]) if heavy}
        for job in EXPECTED_STEPS
    }
    for lineno, line in enumerate(lines, start=1):
        if re.match(r"^\s*if\s*:", line):
            stripped = line.strip()
            if lineno not in line_to_step:
                fail(f"conditional line outside a job step: {stripped}")
            job, idx = line_to_step[lineno]
            if idx not in heavy_by_job[job]:
                fail(f"conditional line on non-heavy step in job {job}: {stripped}")
            if stripped != ALLOWED_IF:
                fail(f"conditional line differs from the allowed condition: {stripped}")

    print("CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm")


if __name__ == "__main__":
    main()
