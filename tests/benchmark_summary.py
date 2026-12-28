"""Merge compiler and workload sections into the root benchmark summary."""

from __future__ import annotations

import os
from pathlib import Path

SECTIONS = {"compiler", "workloads"}


def section_block(section: str, body: str) -> str:
    if section not in SECTIONS:
        raise ValueError(f"unknown benchmark section: {section}")
    body = body.strip("\n")
    return (
        f"<!-- benchmark-section:{section} -->\n"
        f"{body}\n"
        f"<!-- endbenchmark-section:{section} -->"
    )


def write_section(out: Path, section: str, body: str) -> None:
    """Replace one marked section without discarding the other current record."""
    out = Path(out)
    text = out.read_text(encoding="utf-8") if out.exists() else "# Talma benchmarks\n"
    start = f"<!-- benchmark-section:{section} -->"
    end = f"<!-- endbenchmark-section:{section} -->"
    block = section_block(section, body)
    if start in text and end in text:
        before, rest = text.split(start, 1)
        _, after = rest.split(end, 1)
        text = before + block + after
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, out)
