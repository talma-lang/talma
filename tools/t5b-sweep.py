#!/usr/bin/env python3
"""T5b sweep: kebab-case → camelCase across talma_tier5b/src/compiler.talma.

Reproduces the kebab-to-camelCase rename described in
talma_tier5b/MIGRATION.md. The sweep operates token-by-token using the same
lexer rules as T1 (parens, line comments with `;`, string literals with the
four escapes), so identifiers inside strings or comments are not touched.

Mechanical rule (covers ~420 of 452 distinct kebab idents):
  hyphen is the only word boundary; lowercase first segment as-is; first
  letter of each subsequent segment uppercased; digits do NOT introduce a
  word boundary within a segment.

Overrides (~30 idents): variant-accessor and printed-form-name families
where the kebab encoding loses internal structure. Listed explicitly below
so the sweep does not fall back to mechanical for any of them.

Usage:
  tools/t5b-sweep.py talma_tier5b/src/compiler.talma

Writes the transformed source back to the same path. Run tools/check.py
afterwards to verify structural balance is preserved.
"""

import re
import sys
from pathlib import Path

# --- Override map. Mechanical rule does NOT apply to these. -----------------

OVERRIDES: dict[str, str] = {
    # Token tag accessors (lines 203-210 in T5a source).
    "tag-tlparen":   "tagTLParen",
    "tag-trparen":   "tagTRParen",
    "tag-tlbracket": "tagTLBracket",
    "tag-trbracket": "tagTRBracket",
    "tag-tint":      "tagTInt",
    "tag-tstring":   "tagTString",
    "tag-tident":    "tagTIdent",
    "tag-teof":      "tagTEof",

    # Surface tag accessors (lines 213-217).
    "tag-sint":      "tagSInt",
    "tag-sident":    "tagSIdent",
    "tag-sstring":   "tagSString",
    "tag-sbytelist": "tagSByteList",
    "tag-slist":     "tagSList",

    # Term tag accessors (lines 220-230).
    "tag-tlitint":   "tagTLitInt",
    "tag-tvar":      "tagTVar",
    "tag-tlet":      "tagTLet",
    "tag-tif":       "tagTIf",
    "tag-tcall":     "tagTCall",
    "tag-ttailcall": "tagTTailCall",
    "tag-tswitch":   "tagTSwitch",
    "tag-ttuple":    "tagTTuple",
    "tag-tgetfield": "tagTGetField",
    "tag-taddrof":   "tagTAddrOf",
    "tag-tbuiltin":  "tagTBuiltin",

    # Term short accessors (parallel to the term tags).
    "t-litint":   "tLitInt",
    "t-var":      "tVar",
    "t-let":      "tLet",
    "t-if":       "tIf",
    "t-call":     "tCall",
    "t-tailcall": "tTailCall",
    "t-switch":   "tSwitch",
    "t-tuple":    "tTuple",
    "t-getfield": "tGetField",
    "t-addrof":   "tAddrOf",
    "t-builtin":  "tBuiltin",

    # Token-name printed-form constants (multi-segment LParen/RParen/etc.).
    "name-lparen":   "nameLParen",
    "name-rparen":   "nameRParen",
    "name-lbracket": "nameLBracket",
    "name-rbracket": "nameRBracket",

    # Surface-name printed-form constant.
    "sname-bytelist": "snameByteList",
}


def mechanical(name: str) -> str:
    parts = name.split("-")
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])


def camelize(name: str) -> str:
    if name in OVERRIDES:
        return OVERRIDES[name]
    if "-" in name:
        return mechanical(name)
    return name


# --- String-content rewrites for kw-* and bi-* declarations -----------------

# These are surface keyword/builtin names the parser/elaborator looks up.
# Their string contents are part of the language T5b accepts.
SURFACE_STRING_RENAMES: dict[str, str] = {
    "extern-data": "externData",
    "get-field":   "getField",
    "addr-of":     "addrOf",
    "icmp-eq":     "icmpEq",
    "icmp-ne":     "icmpNe",
    "icmp-lt":     "icmpLt",
    "icmp-le":     "icmpLe",
    "icmp-gt":     "icmpGt",
    "icmp-ge":     "icmpGe",
    "load-i8":     "loadI8",
    "load-i32":    "loadI32",
    "load-i64":    "loadI64",
    "load-ptr":    "loadPtr",
    "store-i8":    "storeI8",
    "store-i32":   "storeI32",
    "store-i64":   "storeI64",
    "store-ptr":   "storePtr",
}

# Identifier names of the bi-*/kw-* constants whose STRING contents must be
# rewritten via SURFACE_STRING_RENAMES. Used so the sweep only touches the
# string contents of these specific declarations (not arbitrary "icmp-eq"
# literals elsewhere -- there shouldn't be any, but explicit is safer).
SURFACE_DECL_KEBAB_NAMES = {
    "kw-extern-d", "kw-getfield", "kw-addrof",
    "bi-icmp-eq", "bi-icmp-ne", "bi-icmp-lt", "bi-icmp-le",
    "bi-icmp-gt", "bi-icmp-ge",
    "bi-load-i8", "bi-load-i32", "bi-load-i64", "bi-load-ptr",
    "bi-store-i8", "bi-store-i32", "bi-store-i64", "bi-store-ptr",
}


# --- Tokenizer (mirrors T1's lexer for parens, comments, strings). ----------

def transform(src: str) -> str:
    out = []
    i = 0
    n = len(src)
    # We need to track: are we currently in the payload position of a
    # (bytes <name> "...") declaration whose <name> is in SURFACE_DECL_KEBAB_NAMES?
    # If so, the string literal we encounter next is rewritten via
    # SURFACE_STRING_RENAMES.
    pending_string_rewrite: bool = False

    while i < n:
        ch = src[i]

        if ch == "\n":
            out.append(ch)
            i += 1

        elif ch == ";":
            # Line comment to end of line. Pass through verbatim.
            j = i
            while j < n and src[j] != "\n":
                j += 1
            out.append(src[i:j])
            i = j

        elif ch == '"':
            # String literal. Pass through, possibly rewriting if pending.
            j = i + 1
            while j < n and src[j] != '"':
                if src[j] == "\\" and j + 1 < n:
                    j += 2
                else:
                    j += 1
            literal = src[i:j + 1]  # includes both quote chars
            if pending_string_rewrite:
                # Strip "...\0" wrapper, look up, re-wrap.
                inner = literal[1:-1]
                # Each entry in SURFACE_STRING_RENAMES is the surface name
                # without the trailing \0.
                stripped = inner[:-2] if inner.endswith("\\0") else inner
                if stripped in SURFACE_STRING_RENAMES:
                    new_inner = SURFACE_STRING_RENAMES[stripped] + "\\0"
                    literal = '"' + new_inner + '"'
                pending_string_rewrite = False
            out.append(literal)
            i = j + 1

        elif ch == "(" or ch == ")" or ch == "[" or ch == "]":
            out.append(ch)
            i += 1

        elif ch.isspace():
            out.append(ch)
            i += 1

        elif ch.isalpha() or ch == "_":
            # Identifier (or keyword). Read while [a-zA-Z0-9_-].
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_" or src[j] == "-"):
                j += 1
            ident = src[i:j]

            # If this identifier is the NAME being declared in a
            # (bytes <name> "...") form whose name is in
            # SURFACE_DECL_KEBAB_NAMES, mark the next string for rewrite.
            if ident in SURFACE_DECL_KEBAB_NAMES:
                pending_string_rewrite = True

            out.append(camelize(ident))
            i = j

        elif ch == "-" or ch.isdigit():
            # Numeric literal: optional minus + digits (decimal or hex).
            j = i
            if src[j] == "-":
                j += 1
            while j < n and (src[j].isalnum()):
                # consume 0x... and decimal
                j += 1
            out.append(src[i:j])
            i = j

        else:
            out.append(ch)
            i += 1

    return "".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write("usage: t5b-sweep.py <compiler.talma>\n")
        return 2
    path = Path(argv[1])
    src = path.read_text()
    new_src = transform(src)
    path.write_text(new_src)
    print(f"{path}: rewritten {sum(1 for _ in src.splitlines())} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
