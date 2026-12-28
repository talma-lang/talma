"""Merge compiler and workload sections into the root benchmark summary."""

from __future__ import annotations

import os
from pathlib import Path

SECTIONS = {"compiler", "workloads", "maintenance"}
HEADINGS = {
    "compiler": "## Compiler",
    "workloads": "## Workloads",
    "maintenance": "## Maintenance",
}


def section_block(section: str, body: str) -> str:
    if section not in SECTIONS:
        raise ValueError(f"unknown benchmark section: {section}")
    body = body.strip("\n")
    return (
        f"<!-- benchmark-section:{section} -->\n"
        f"{body}\n"
        f"<!-- endbenchmark-section:{section} -->"
    )


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def validate_tables(body: str) -> None:
    """Reject malformed generated Markdown table rows before they are recorded."""
    lines = body.splitlines()
    index = 0
    while index < len(lines):
        if not lines[index].startswith("|"):
            index += 1
            continue
        end = index
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        table = lines[index:end]
        if len(table) < 2:
            raise ValueError("generated benchmark table has no separator row")
        width = len(_cells(table[0]))
        if width < 2:
            raise ValueError("generated benchmark table row has fewer than two cells")
        for line in table:
            cells = _cells(line)
            if len(cells) != width or any(cell == "" for cell in cells):
                raise ValueError(f"malformed generated benchmark row: {line}")
        separator = _cells(table[1])
        if any(not cell or set(cell) - set("-: ") for cell in separator):
            raise ValueError("generated benchmark table has a malformed separator row")
        index = end


def validate_section(section: str, body: str) -> None:
    if section not in SECTIONS:
        raise ValueError(f"unknown benchmark section: {section}")
    lines = body.strip("\n").splitlines()
    if not lines or lines[0] != HEADINGS[section]:
        raise ValueError(f"generated {section} section must start with {HEADINGS[section]}")
    validate_tables(body)


def write_section(out: Path, section: str, body: str) -> None:
    """Validate and replace one marked section without discarding the other record."""
    validate_section(section, body)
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
