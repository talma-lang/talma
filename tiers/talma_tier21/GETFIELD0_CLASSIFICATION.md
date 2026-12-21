# R2′ (tier21) — getField-0 ground-truth classification (the build's first artifact, audit-gated)

**Classify by the GROUND TRUTH** (does the operand's producer hit `emitTuple`'s hdr gate — a
DataType/closure ctor → **headered**, value carries the ObjectHeader, `getField 0` is the tag; a
`(tuple …)`-returning-i64 → **headerless**, `getField 0` is real field data). **S1∨S2 is the
syntactic cross-check.** Disagreement set must be EMPTY; the ground-truth column is the arbiter.
This is audit-gated *before* step 1 — step-1's no-op fixed point does NOT catch a misclassification
(a misrouted raw read is still a no-op under A5; it breaks only at step-3 after the move).

- **S1** = operand declared a header-carrying type (`Type`/`CallConv`/a `(data…)` type).
- **S2** = the `(getField x 0)` result is **inline**-compared against a `tag*` constant (narrow:
  the inline expression, not value-flow — `caseTag`'s bind-then-compare-at-call-site is NOT S2).
- **GT** = headered (tag-read → route through `tagOf`) | headerless (raw → stays `getField`).

## TAG-READS (GT=headered → tagOf). All are S1 and/or S2; producer is a DataType/CallConv/Term value.

| site | op | S1 | S2 | GT | producer / note |
|---|---|---|---|---|---|
| :1286 tokenizeGo | tok | – | S2 | headered | Token ctor (headered); ==tagTEof |
| :1442 parseUnitGo | t | – | S2 | headered | Token; ==tagTEof |
| :2480 parseOneParam | ty | S1 | S2 | headered | Type; ==tagPrim |
| :3257 callOrTailcallIndirect | curConv | S1 | S2 | headered | CallConv; ==tagCcTail |
| :3277 callOrTailcall | curConv | S1 | S2 | headered | CallConv |
| :3404 tIsLong | ty | S1 | S2 | headered | Type; ==tagPrim |
| :3410 tIsNoreturn | ty | S1 | S2 | headered | Type |
| :3449/:3451/:3454/:3457 tEq | a/b | **S1** | (3449 tag-to-tag) | headered | Type×2. **:3449 is the S2-misses-it edge case** — `(icmpNe (getField a 0)(getField b 0))` compares two tag-reads to each other; S1 (a/b:Type) classifies it. Both a AND b getField-0 → tagOf. |
| :3661/:3692/:3717 paramEscapesFix(Args) | val/tup/a | – | S2 | headered | Term via i64 bridge; ==tagTVar etc. (bulk walker) |
| :3959 stripArmBinds | body | – | S2 | headered | Term; ==tagTLet |
| :3968/:3969 resultIsCtorOf | result | – | S2 | headered | Term; ==tagTCall/TTailCall |
| :4016/:4019/:4024 ctBodyShape | body/val/inner | – | S2 | headered | Term |
| :4043/:4045/:4046 defArmOk | r | – | S2 | headered | Term |
| :4178 gateBArgOk | a | – | S2 | headered | Term |
| :4223 cbtCallHit | a | – | S2 | headered | Term |
| :4353/:4355 transmuteBody | body/inner | – | S2 | headered | Term |
| :4378/:4382/:4383 transmuteDefaultGo | d | – | S2 | headered | Term |
| :4404/:4410/:4411 transmuteArm | armBody | – | S2 | headered | Term |
| :4468/:4472 m2Decide | val | – | S2 | headered | Term |
| :4490 m2AccessorArg | a | – | S2 | headered | Term |
| :4565/:4566 tyIsDropTracked | ty | S1 | S2 | headered | Type; ==tagDataType/tagFnType |
| :4580 buildDropCall | ty | S1 | S2 | headered | Type |
| :4701 tpboArgs | a | – | S2 | headered | Term |
| :5121 incIfBorrow | valTerm | – | S2 | headered | Term; ==tagTVar |
| :5276/:5283 crwTerm | cTy | S1 | S2 | headered | Type (cTy) |
| :5976 tcCallIndirect | cTy | S1 | S2 | headered | Type |
| :6394/:6395 typeToEmitTag | ty | S1 | S2 | headered | Type |
| :6419/:6420 cwAnyTy | ty | S1 | S2 | headered | Type |
| :6427 cwConvName | cv | S1 | S2 | headered | CallConv |
| :7306 emitTuple | retTy | S1 | S2 | headered | Type (fnSigRet); ==tagDataType |
| :7743 recoverIndirectCallSig | callee | S1 | S2 | headered | Term (callee); ==tagTFnRef |
| :7903 emitTailCallIndirect | myConv | S1 | S2 | headered | CallConv |
| :8034 collectParamSigsGo | ty | S1 | S2 | headered | Type; ==tagFnType |

## RAW FIELD-0 READS (GT=headerless → stays getField). None S1 (op is an aux i64 struct), none inline-S2.

| site | op | producer (all `(tuple …)`-built, return i64 → no header) |
|---|---|---|
| :829 bufCap | b | `bufNew = (tuple cap 0 (malloc cap))` — field0 = capacity |
| :982 listLen | l | list struct (len/cap/data) |
| :1022 lsSrc | s | lexer-state tuple |
| ~~:1316 sTag~~ | s | **MOVED to tag-reads — see Surface-RESOLVED below. sTag IS a tag-read (Surface is headered).** |
| :1363 ppNext | p | `pp = (tuple next node)` |
| :2255 pNp | p | Param `(tuple np nl ty)` |
| :2261 caseTag | c | `caseCell = (tuple tag body)` — headerless; bind-then-compare at call (not inline-S2) |
| :2437 scopeContains | s | scope-entry tuple |
| :3388 tEnvFind | env | tEnv list head |
| :3584 bsNp | e | borrow-sig entry tuple |
| :4272 transmuteSetHasGo | c | caseCell-like tuple |
| :4765 borrowEnvHas | be | borrowEnv list head |
| :6285 cwNv | cw | code-writer state tuple |
| :6634 nrNp | r | noreturn-rec tuple |
| :6784 ecSig | c | emitCtx tuple (8-elem) |
| :6805 eenvLookup | env | eenv list head |
| :6846 feenvLookup | fenv | feenv list head |
| :7179 allocBlocksGo | p | block-list tuple |

## Surface-RESOLVED (traced) — and it surfaces a SECOND scope item: hand-written headered-field accessors

Traced the Surface producer: **`sList`/`sInt`/`sIdent`/`sString`/`sByteList` have NO hand-written
defn — they are SYNTHESIZED constructors** of `(data Surface …)`, so they hit `emitTuple`'s hdr gate →
**Surface is HEADERED.** Therefore `sTag (getField s 0)` IS a tag-read (GT=headered) → routes through
`tagOf`. S1 agrees (operand declared `Surface`); no disagreement — but the naive "S1 = aux i64 struct
→ raw" reading would have mis-classified it. **Refined S1: a header-carrying type means its CTORS are
synthesized (hit the hdr gate), which Surface's are.** Resolved: sTag → tagOf.

**The second finding this surfaces (a step-3 scope item the §2 analysis didn't separate):** Surface
has **hand-written fixed-slot FIELD accessors** — `sLine` (:1317, slot 1), `sCol` (:1318, slot 2), and
the inline `(getField s 1)(getField s 2)` at :2435 — that are NEITHER tag-reads NOR headerless-raw.
They read *non-zero* fixed slots on a HEADERED value, so under A4-done-right (ctor_id leaves slot 0
into the header) **their field slots shift down by one**: line slot1→slot0, col slot2→slot1. This is
the same field-shift step 3 applies to SYNTHESIZED accessors — but these three are hand-written and
must be shifted by hand. (The deeper Surface fields — `sStringPtr`/`sIdentPtr`/`sIntValue`/
`sListItems`/`sListCount` — ARE synthesized accessors, so step 3's synthesized-accessor shift handles
them automatically; only sTag/sLine/sCol + the :2435 inline are hand-written.)

**Step-3 scope gains an explicit sub-item:** hand-written fixed-slot field accessors on headered
types. Enumerated set (swept): **`sLine`/`sCol` (:1317/:1318) + the :2435 inline** (Surface). Token
has no hand-written non-zero-slot accessors (its tokTag-style reads are all slot-0 tag-reads → tagOf).
No other headered type has hand-written non-zero-slot accessors (the synthesized ones all shift via
step 3). So the hand-written-field-shift set is exactly three sites, all Surface line/col.

## FIELD-SHIFT column (slot N≥1 reads) — COMPLETE producer-classified sweep

Swept EVERY `(getField x N)`, N≥1, classified by the operand's PRODUCER (headered = synthesized
ctor value → field-slot shifts down 1 under the move; headerless `(tuple…)` → no shift),
name-independent. The earlier "3 Surface sites" was undercounted (it swept hand-written accessor
*defns*, missing inline interior reads in tEq/buildDropCall/byte-parse and the let-bound retTy in
emitTuple). Complete set:

**SHIFT — hand-written N≥1 reads on HEADERED values (each must shift by hand at step 3):**

| site | op | producer (headered) | reads | shift |
|---|---|---|---|---|
| :1317 sLine | s | Surface (synth ctor) | slot 1 | → slot 0 |
| :1318 sCol | s | Surface | slot 2 | → slot 1 |
| :1434 parseByteListGo | t | Token (synth ctor) | slots 1,2 (line/col) | → slots 0,1 |
| :3455 tEq | a | Type | slots 1,2 (DataType np/nl) | → slots 0,1 |
| :3456 tEq | b | Type | slots 1,2 | → slots 0,1 |
| :4582 buildDropCall | ty | Type | slots 1,2 (synthDropName np/nl) | → slots 0,1 |
| :7309 emitTuple | retTy | Type (let `(fnSigRet (ecSig ctx))`) | slots 1,2 (for vtTypeTag) | → slots 0,1 |

**tEq is in BOTH columns** (the one such site): slot-0 reads (:3449/:3451/:3454/:3457) → tagOf;
slot-1,2 reads (:3455/:3456) → field-shift. Same value, both transforms.

**NO SHIFT — N≥1 reads on HEADERLESS aux tuples (stay getField):** `bufLen`/`bufData` (:830/831,
buffer), `listCap`/`listData` (:983/984), lexer-state `lsEnd/lsOff/lsLine/lsCol` (:1023–1026),
`ppNode` (:1364), `pNl`/`pTy` (:2256/2257, Param tuple), `caseBody` (:2262), `scopeContains`
(:2435, scope cons-cell), `tEnvFind` (:3386/3387), `bsNl`/`bsMask`/`bsNParams` (:3585–3587),
`transmuteSetHasGo` (:4272), `borrowEnvHas` (:4763), `cwNb`/`cwConv`/`cwBuf` (:6286–6288),
`nrNl` (:6635), `ecProg`…`ecVt` (:6785–6792, emitCtx 8-tuple), `eenvLookup`/`feenvLookup`
(:6803/6804/6844/6845), `allocBlocksGo` (:7180, block-pair). All `(tuple…)`-built, return i64.

**Synthesized accessors (NOT hand-written, shift AUTOMATICALLY via step 3's synthFieldAccessor
change):** `primKind` (Prim.kind slot 1), `sStringPtr`/`sIdentPtr`/`sIntValue`/`sListItems`/
`sListCount` (Surface deep fields), all `(data…)` field accessors. Not in the hand-shift set.

## Disagreement set (S1∨S2 vs GT) — and final closed classification

**Empty on every site.** Final, complete:
- **TAG-READS (slot 0 → tagOf):** the §TAG-READS table + **sTag (:1316)** (Surface headered).
- **HAND-WRITTEN FIELD-SHIFTS (slot N≥1 → slot N−1 by hand, step 3):** sLine :1317, sCol :1318,
  parseByteListGo t :1434, tEq a/b :3455/:3456, buildDropCall ty :4582, emitTuple retTy :7309.
- **RAW (unchanged getField):** the §RAW slot-0 table + the NO-SHIFT N≥1 list above.
- **AUTO (synthesized, shift via step 3 machinery):** synthFieldAccessor outputs + primKind.
The ground-truth column (headered-producer = synthesized ctor) is the arbiter; resolved every site.
Enumeration CLOSED — both columns producer-complete.

---

## PRODUCER-TRACED column (R2′/A4 — the class that bit ~5 times; closed for good)

The declared-type sweep (operand `ty:Type` → headered) is **structurally blind** to operands whose
headered-ness comes from a PRODUCER, not a declaration. These bit repeatedly across A4-done-right
and are the real completeness bar — classify by *what produces the operand*, not how it's declared:

| producer kind | example sites | why declared-type sweep missed it |
|---|---|---|
| **function-call result** | `(getField (primKind ty) 0)` :2510/:6507; `(getField (fnSigConv sig\|csig) 0)` :3287/:3307/:8027; `(getField (fnTypeConv a\|b) 0)` :3564/:3565 | operand is a CALL; headered-ness = the call's RETURN type (CoreType/CallConv), no declared param |
| **let-bound expr** | `emitTuple` retTy = `(fnSigRet (ecSig ctx))` :7309 (now via readFieldBase) | bound by `let`, not a param; type from the producing expr |
| **slot recovery for a synthesized accessor** | `accessorSlotOf` :4727 (the M2-elision raw-getField slot) | not a getField at all — a slot CONSTANT that must match where the accessor (emit-side) reads; A5 base-1 → +16 vs A4 +8 |
| **the cell a synthesized walker frees** | drop-walker `minAlloc` :2110 | the free SIZE must match the cells this binary emits (emitLayout), not a read |

**Rule for any future layout change:** sweep every `(getField (<expr>) N)` AND every slot-CONSTANT
(initial-slot args, free sizes, in-place-store offsets), classified by the producer/emit-layout of
the operand — `getField (<ident>)` is the easy case the declared-type sweep covers; the producer
cases above are where the misses live. The emit-vs-read distinction (`emitFieldBase`/`readFieldBase`)
is which layout each producer tracks: code generated FOR the child or freeing this binary's cells →
emit; hand reads of this binary's own cells → read.
