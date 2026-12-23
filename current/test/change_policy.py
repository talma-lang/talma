#!/usr/bin/env python3
"""Changed-file classifier for the talma_k1 CI fast path.

The fast path applies only when every changed path is in the static
documentation and ledger allowlist and the event is not a repository merge
commit. Any unreadable diff, missing base or parent, unknown event, empty
change set, or unrecognized path classifies as heavy=true.
"""

import argparse
import json
import os
import subprocess
import sys

ALLOWLIST = {
    "README.md",
    "BENCHMARKS.md",
    "archive/README.md",
    "docs/PERFORMANCE_DISCIPLINE.md",
    "docs/BACKEND_ASSEMBLER_NOTE.md",
    "docs/TOOL_LANGUAGE_PLAN.md",
    "docs/FINDINGS.md",
    "docs/START_HERE.md",
    "docs/TIERS.md",
    "docs/INDEX.md",
    "docs/ARCHITECTURE.md",
    "docs/PERFORMANCE_MILESTONE.md",
    "docs/PERFORMANCE_BASELINE.md",
    "docs/PERFORMANCE_PROGRESS.md",
    "docs/PROVENANCE.md",
    "benchmarks/compiler/README.md",
    "benchmarks/compiler/RESULTS.md",
    "STATE.md",
}


def is_light_path(path):
    if not path or path.startswith("/") or "\\" in path:
        return False
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return False
    return path in ALLOWLIST


def classify_paths(paths):
    if not paths:
        return True
    return not all(is_light_path(path) for path in paths)


def git(repo, args):
    try:
        proc = subprocess.run(
            ["git", "-C", repo] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


def commit_parents(repo, commit):
    out = git(repo, ["rev-list", "--parents", "-n", "1", commit])
    if out is None:
        return None
    fields = out.split()
    if not fields or fields[0] != commit:
        return None
    return len(fields) - 1


def classify_ci(repo, event_path):
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    if event_name not in ("push", "pull_request"):
        return True
    if not event_path:
        event_path = os.environ.get("GITHUB_EVENT_PATH", "")
    if not event_path:
        return True
    try:
        with open(event_path, encoding="utf-8") as handle:
            event = json.load(handle)
    except (OSError, ValueError):
        return True
    if not isinstance(event, dict):
        return True

    if event_name == "push":
        after = event.get("after") or os.environ.get("GITHUB_SHA", "")
        before = event.get("before") or ""
        if not after or not before:
            return True
        if all(ch == "0" for ch in before):
            return True
        parents = commit_parents(repo, after)
        if parents is None or parents < 1:
            return True
        if parents > 1:
            return True
        diff = git(repo, ["diff", "--name-only", before, after])
        if diff is None:
            return True
        paths = [line.strip() for line in diff.splitlines() if line.strip()]
        return classify_paths(paths)

    pr = event.get("pull_request")
    if not isinstance(pr, dict):
        return True
    base = ((pr.get("base") or {}).get("sha")) or ""
    head = ((pr.get("head") or {}).get("sha")) or ""
    if not base or not head:
        return True
    parents = commit_parents(repo, head)
    if parents is None or parents < 1:
        return True
    if parents > 1:
        return True
    diff = git(repo, ["diff", "--name-only", base, head])
    if diff is None:
        return True
    paths = [line.strip() for line in diff.splitlines() if line.strip()]
    return classify_paths(paths)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--event-path", default=None)
    ap.add_argument("--files", default=None)
    ap.add_argument("--github-output", default=None)
    args = ap.parse_args()

    try:
        if args.files is not None:
            raw = args.files.replace(",", "\n").splitlines()
            paths = [part.strip() for part in raw if part.strip()]
            heavy = classify_paths(paths)
        else:
            heavy = classify_ci(args.repo, args.event_path)
    except Exception:
        heavy = True

    value = "true" if heavy else "false"
    print(f"heavy={value}")
    if args.github_output:
        try:
            with open(args.github_output, "a", encoding="utf-8") as handle:
                handle.write(f"heavy={value}\n")
        except OSError as exc:
            print(f"CHANGE POLICY FAIL: cannot write {args.github_output}: {exc}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
