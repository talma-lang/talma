#!/usr/bin/env python3
"""Validate the talma_r8 read-only compiler inventory against the pinned compiler source."""

import hashlib
import pathlib
import re
import sys

EXPECT_SHA = "f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77"
EXPECT_LINES = 12208
EXPECT_BYTES = 629075

REQUIRED_SYMBOLS = """Token Surface Term FnSig FnEntry DataEntry DefnEntry Program Type CoreType CallConv
bufNew bufCap bufLen bufData bufGrow bufGrowCap bufPush bufPushBytes bufPushCstr bufPushCstrGo bufPushDec bufPushDecGo
listNew listLen listCap listData listGrow listPush listGet listAppendAll listAppendAllGo
rcPrelude strPrelude viewPrelude utf8Prelude fmtPrelude
talmaRcGuard talmaPoison talmaFree talmaIncRc talmaDecRc talmaDropClosure
talmaStrCopy talmaStrByte talmaStrPoisonTail talmaDropString
talmaStrView talmaViewSlice talmaViewByte talmaDropStringView
injectRcPrelude injectStrPrelude injectViewPrelude injectUtf8Prelude injectFmtPrelude
formsUseString formsUseStringList formsUseView formsUseViewList formsUseS3 formsUseS3List formsUseFmt formsUseFmtList
synthDropName synthDropCases synthDropSwitch synthDropBody synthDropWalker appendDropWalkers appendDropWalkersGo
tyIsDropTracked buildDropCall placeDeadDropPT placeDeadDrop placeDeadDropCases placeDeadDropPTCases wrapScopeEndDrop incIfBorrow
paramEscapesFix paramEscapesFixArgs paramEscapesFixArgsAny paramEscapesFixArgsBorrow paramEscapesFixCases calleeParamEscapes
borrowSigEntry borrowSigFind borrowSigFindGo borrowMaskFor buildBorrowSigsFix fixConverge fixIterate fixUpdateMask
defnConsumeTransfers ctBodyShape armsTransmute armTransmutes defArmOk resultIsCtorOf stripArmBinds
transmuteBody transmuteArm transmuteDefault transmuteDefaultGo transmuteCases buildTransmuteStores
consumedByTransmute gateBHolds gateBInBody gateBArgOk gateBInBodyArgs gateBInBodyCases
isImmediateTagExpr typeHasImmediateVariant vtFindByTag vtFindByTagGo
buildTransmuteSet buildTransmuteSetGo transmuteSetHas transmuteSetHasGo ctorCallOk countVarUses
immediateTagExpr emitTagReadTerm isTagGetField isTagReadA4 matchScrutineeMaybeImmediate scrIsTagReadOnly
tokenize parseUnit mergePreludeForms externDeclared externName readAll readAllGo main malloc free memcpy""".split()

REQUIRED_TOKENS = (
    "## Ownership classification and policy mapping",
    "## Structure, helper, drop, borrow, and reuse inventory",
    "## Mapping to policy rows and rules",
    "## Conformance gaps, exceptions, and triggers",
    "## Verification",
    "structure or symbol",
    "form and role",
    "ownership class",
    "allocation, increment, drop, free responsibility",
    "readers, consumers, mirror sites",
    "policy mapping",
    "known gap or falsifier",
    "process-lifetime",
    "bufGrow",
    "old backing block",
    "bufPushDec",
    "i64-min",
    "source slice",
    "vtFindByTag",
    "A4 tag-read",
    "Array`/`Buffer",
    "c1/c2",
    "compiler/RC ownership tier",
    "compiler/reuse tier",
    "compiler/monomorphization",
    "prelude-scan",
    "no compiler source change",
    "falsifier",
)


def fail(message):
    print(f"INVENTORY CHECK FAIL: {message}")
    sys.exit(1)


def main():
    if len(sys.argv) != 3:
        fail("usage: inventory_check.py <COMPILER-INVENTORY.md> <compiler-source>")
    inv_path = pathlib.Path(sys.argv[1])
    src_path = pathlib.Path(sys.argv[2])
    if not inv_path.is_file():
        fail(f"missing inventory: {inv_path}")
    if not src_path.is_file():
        fail(f"missing compiler source: {src_path}")
    try:
        inv = inv_path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read inventory {inv_path}: {exc}")
    try:
        src_bytes = src_path.read_bytes()
    except OSError as exc:
        fail(f"cannot read compiler source {src_path}: {exc}")
    if not inv.strip():
        fail(f"empty inventory: {inv_path}")
    if len(src_bytes) != EXPECT_BYTES:
        fail(f"compiler source byte count is {len(src_bytes)}, expected {EXPECT_BYTES}")
    got_sha = hashlib.sha256(src_bytes).hexdigest()
    if got_sha != EXPECT_SHA:
        fail(f"compiler source sha256 is {got_sha}, expected {EXPECT_SHA}")
    src_lines = src_bytes.decode("utf-8").splitlines()
    if len(src_lines) != EXPECT_LINES:
        fail(f"compiler source line count is {len(src_lines)}, expected {EXPECT_LINES}")

    tokens = REQUIRED_TOKENS
    inv_l = inv.lower()
    for section in ("## Ownership classification and policy mapping",
                    "## Structure, helper, drop, borrow, and reuse inventory",
                    "## Mapping to policy rows and rules",
                    "## Conformance gaps, exceptions, and triggers",
                    "## Verification"):
        if section.lower() not in inv_l:
            fail(f"missing required section: {section}")
    for token in tokens:
        if token.lower() not in inv_l:
            fail(f"missing required token: {token}")

    # Parse main inventory table rows (8 columns, second cell carries file:line refs).
    rows = {}
    line_ref_re = re.compile(r"talma_r7/src/compiler\.talma:(\d+)(?:-(\d+))?")
    row_count = 0
    for raw in inv.splitlines():
        line = raw.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [c.strip() for c in line[1:-1].split("|")]
        if len(cells) != 8:
            continue
        if "talma_r7/src/compiler.talma:" not in cells[1]:
            continue
        row_count += 1
        for i, cell in enumerate(cells):
            if not cell:
                fail(f"inventory row has empty field {i}: {line[:120]}")
        for idx in (0, 2, 3, 4, 5, 6, 7):
            if cells[idx] in ("-", "none", "N/A"):
                fail(f"inventory row field {idx} is not populated: {line[:120]}")
        m = re.search(r"`([^`]+)`", cells[0])
        if not m:
            fail(f"inventory row first cell missing backticked symbol: {cells[0]}")
        sym = m.group(1)
        refs = line_ref_re.findall(cells[1])
        if not refs:
            fail(f"inventory row {sym} missing line reference: {cells[1]}")
        rows.setdefault(sym, []).append((raw, cells, refs))

    if row_count == 0:
        fail("no inventory rows parsed")
    for sym in REQUIRED_SYMBOLS:
        if sym not in rows:
            fail(f"missing required inventory row for symbol: {sym}")
        found_in_source = False
        for raw, cells, refs in rows[sym]:
            for a, b in refs:
                start = int(a)
                end = int(b) if b else start
                if start < 1 or end < start or end > EXPECT_LINES:
                    fail(f"unresolved line reference for {sym}: {start}-{end}")
                for ln in range(start, end + 1):
                    if sym in src_lines[ln - 1]:
                        found_in_source = True
                        break
            if not found_in_source:
                # Try all references for this symbol row before failing.
                continue
        if not found_in_source:
            fail(f"line reference for {sym} does not resolve to symbol in pinned source")

    # Every full file:line reference in the document must resolve within the source.
    for raw in inv.splitlines():
        for a, b in line_ref_re.findall(raw):
            start = int(a)
            end = int(b) if b else start
            if start < 1 or end < start or end > EXPECT_LINES:
                fail(f"unresolved line reference in inventory: {start}-{end}")

    print(f"INVENTORY CHECK OK: {inv_path} ({len(REQUIRED_SYMBOLS)} symbols, {row_count} rows, source {EXPECT_LINES} lines sha256 {got_sha})")


if __name__ == "__main__":
    main()
