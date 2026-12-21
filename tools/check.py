#!/usr/bin/env python3
"""Balance checker for .talma source.

Walks the file with a tokenizer that mirrors T1's lexer behaviour for the
three things that affect bracket depth: parens, line comments (`;` to end
of line), and string literals with the four legal escapes (\\n, \\0, \\\\,
\\"). Reports either "balanced" or the line numbers of unclosed opens
(end-of-file with depth > 0) or extra closes (depth went negative).

Usage:
    tools/check.py path/to/file.talma

Exits 0 on balanced, 1 on imbalance. Designed to be cheap to invoke after
every Edit so structural mistakes are caught immediately, not at compile
time after the fact.
"""

import sys


def check(src: str) -> tuple[bool, str]:
    """Return (ok, message). On failure, message names the offending line(s)."""
    i = 0
    line = 1
    n = len(src)
    open_stack: list[int] = []  # line numbers of unclosed (
    extras: list[int] = []      # line numbers of unmatched )

    while i < n:
        ch = src[i]
        if ch == '\n':
            line += 1
            i += 1
        elif ch == ';':
            # Line comment: skip to newline.
            while i < n and src[i] != '\n':
                i += 1
        elif ch == '"':
            # String literal: skip to matching unescaped ".
            i += 1
            while i < n and src[i] != '"':
                if src[i] == '\\' and i + 1 < n:
                    # Escape: skip both bytes. T1's lexer accepts \n, \0,
                    # \\, \"; we don't validate the escape, just step over
                    # it so '\"' doesn't terminate the string prematurely.
                    if src[i + 1] == '\n':
                        line += 1
                    i += 2
                else:
                    if src[i] == '\n':
                        line += 1
                    i += 1
            i += 1  # consume closing "
        elif ch == '(':
            open_stack.append(line)
            i += 1
        elif ch == ')':
            if open_stack:
                open_stack.pop()
            else:
                extras.append(line)
            i += 1
        else:
            i += 1

    if not open_stack and not extras:
        return True, 'balanced'

    parts = []
    if extras:
        # Show first few extras; usually one bug accounts for many.
        shown = extras[:5]
        suffix = f' (+{len(extras) - 5} more)' if len(extras) > 5 else ''
        parts.append(f'extra ) at lines {shown}{suffix}')
    if open_stack:
        # Show last few unclosed (the deepest, most likely the offender).
        shown = open_stack[-5:]
        prefix = f'(+{len(open_stack) - 5} earlier) ' if len(open_stack) > 5 else ''
        parts.append(f'unclosed ( from lines {prefix}{shown}')
    return False, '; '.join(parts)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write('usage: check.py <file.talma>\n')
        return 2
    path = argv[1]
    try:
        with open(path) as f:
            src = f.read()
    except OSError as e:
        sys.stderr.write(f'check.py: cannot read {path}: {e}\n')
        return 2
    ok, msg = check(src)
    if ok:
        print(f'{path}: balanced')
        return 0
    print(f'{path}: UNBALANCED -- {msg}', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
