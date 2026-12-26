# talma_k22 compiler invalid-read triage record

## k22 scope and rotation

`talma_k22` is the compiler invalid-read triage and guard-fix tier. It rotates
`talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73,
73 pinned sha256 rows; the map holds 75 retained tiers) and keeps 76 files in
`current/`. The compiler source has 18 `current/lib/cmp/*.talma` modules and
19 compiler source files including `current/src/compiler.talma`. Exactly 3
changed modules differ from `tiers/talma_k21/`: `current/lib/cmp/borrow.talma`
(sha256 `79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c`),
`current/lib/cmp/rc.talma` (sha256
`7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d`), and
`current/lib/cmp/reuse.talma` (sha256
`4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56`). The
15 unchanged `lib/cmp/*.talma` modules and `current/src/compiler.talma`
(sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`),
`current/lib/cmp/loader.talma` (sha256
`51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and
`current/lib/cmp/base.talma` (sha256
`bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) are
byte-identical to `tiers/talma_k21/`. The retained k21 seed is 1354548 bytes
sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`;
the k22 seed `current/frozen.clif` is 1357044 bytes sha256
`c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`. The
immediate-parent fixed point from `tiers/talma_k21/frozen.clif` holds
`clif_A == clif_B == clif_C == current/frozen.clif`; the inherited
active-pass pair from `tiers/talma_k14/frozen.clif` has `clif_A != clif_B`
with `clif_A` 1355646 bytes sha256
`618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and
`clif_B == clif_C == current/frozen.clif`. The three new files are
`current/INVALID_READ_TRIAGE.md`, `current/test/k22_valgrind_triage.py`, and
`current/test/k22_valgrind_policy.py`; the last emits `K22 INVALID READ POLICY
OK` and the triage runner emits `K22 VALGRIND TRIAGE OK`.

## Triage context groups

Instrument: `valgrind-3.28.1 --leak-check=no` on the compiler binary compiling
`current/src/compiler.talma` with `-I current/lib`. The parent k21 compiler on
the k21 source reports `30772 errors from 52 contexts`, all 52 contexts are
`Invalid read of size 8`, and all read the second field slot of a 2-field
variant from a 1-field variant cell through an unchecked generated accessor.
The parent k21 compiler on the k22 source reports `30811 errors from 52
contexts`, because the changed source text changes allocation and traversal
counts while the same 52 contexts remain.

| context group | contexts | accessor | caller | allocation site | root cause |
|---|---:|---|---|---|---|
| variant field read | 47 | `v$$cmp_2ftypes$$TVarNl` | `borrow.paramEscapesFixArgs` | `TLitInt` / `Prim` 24-byte cells | eager `iand` evaluates `tVarNp`/`tVarNl` before the tag test |
| variant field read | 2 | `v$$cmp_2ftypes$$TVarNl` | `borrow.paramEscapesFix` | `TLitInt` 24-byte cell | eager `iand` evaluates `tVarNp`/`tVarNl` before the tag test |
| variant field read | 2 | `v$$cmp_2ftypes$$TVarNl` | `rc.m2Decide` | `TLitInt` 24-byte cell | eager `iand` evaluates `tVarNp`/`tVarNl` before the tag test |
| variant field read | 1 | `v$$cmp_2ftypes$$DataTypeNl` | `reuse.defnConsumeTransfers` | `Prim` cell | eager `iand` evaluates `dataTypeNp`/`dataTypeNl` before the tag test |

The Valgrind log prints one block per distinct context and reports the total
error count in `ERROR SUMMARY`; the per-group error occurrence split is not
printed separately by Valgrind without changing suppression settings. The
measured group context counts are 47/2/2/1 and the measured total is 30772 errors from 52 contexts.

The caller symbols measured on the 52 contexts are
`borrow.paramEscapesFixArgs` 47, `borrow.paramEscapesFix` 2, `rc.m2Decide` 2,
and `reuse.defnConsumeTransfers` 1. The observed allocation sites are
`v$$cmp_2ftypes$$TLitInt` (24-byte cell) and `v$$cmp_2ftypes$$Prim`; the
message is `Address ... is 0 bytes after a block of size 24`.

## Root cause and source mapping

Talma evaluates function and primitive arguments eagerly. The guard shape
`(iand (icmpEq (tagOf x) (tagTVar)) (sliceEq ... (tVarNp x) (tVarNl x)))`
evaluates both operands, so the generated accessor `tVarNl` reads the second
field of the `TVar` variant before the tag test has established that `x` is a
`TVar`. When `x` is a 1-field variant such as `TLitInt` or `Prim`, the field
offset is past the 24-byte cell. The same shape appears with
`tagDataType` and `dataTypeNp`/`dataTypeNl`. Generated field accessors in
`data.talma` are raw slot reads with no tag guard, and `types.talma` defines
`tagOf` as `(loadI32 (isub x 4))`; `data.talma`, `emit.talma`, and `types.talma`
are unchanged in this tier. The source mapping of each observed caller is:
`incAliasOfVar` and the `TLet` arm in `paramEscapesFix` (`borrow.talma`),
`paramEscapesFixArgs` and `paramEscapesFixArgsBorrow` (`borrow.talma`),
`dropIncVar`, `m2Decide`, and `tpboArgs` (`rc.talma`), and
`defnConsumeTransfers`, `ctBodyShape`, and `cbtCallHit` (`reuse.talma`).

## Guard fix and audit

Each rewritten guard binds the term once and uses nested tag conditionals so
the accessor evaluates only after the tag check passes. The rewritten guards
keep the original 0/1 results and the original branch selection when the tag
test fails; the functions are pure, so short-circuiting the accessor after a
failed tag test is semantics-preserving. No allocation, free, ownership
classification, borrowed-parameter decision, or emitted CLIF changes; the accessor
is only reached after the variant tag has established that the field slot exists
within the cell. Fixed sites:

| module | function | site | rewrite |
|---|---|---|---|
| `borrow.talma` | `incAliasOfVar` | `TCall` argument tag guard | nested `tagTVar` if before `tVarNp`/`tVarNl` |
| `borrow.talma` | `paramEscapesFix` | `TLet` alias guard | `let isAlias` from nested tag if |
| `borrow.talma` | `paramEscapesFixArgs` | argument var guard | `let isArgVar` from nested tag if |
| `borrow.talma` | `paramEscapesFixArgsBorrow` | borrow-operand guard | `let isArgVar` from nested tag if |
| `rc.talma` | `dropIncVar` | `TCall` `talmaIncRc` guard | nested `sliceEqCstr`, `icmpEq n 1`, tag check |
| `rc.talma` | `m2Decide` | base-2 rebind and accessor-call guards | bound `vtag`, nested `tagTVar`/`tagTCall` if and `tagOf g` guard |
| `rc.talma` | `tpboArgs` | tail-call argument guard | nested tag if before `tVarNp`/`tVarNl` |
| `reuse.talma` | `defnConsumeTransfers` | parameter type guard | bound `pty`, nested `tagDataType` if before `dataTypeNp`/`dataTypeNl` |
| `reuse.talma` | `ctBodyShape` | let-val guard | nested `tagTVar` if before `tVarNp`/`tVarNl` |
| `reuse.talma` | `cbtCallHit` | call-argument guard | nested `tagTVar` if before `tVarNp`/`tVarNl` |
| `reuse.talma` | `transmuteDefaultGo` | nullary-ctor guard | bound `dtag`, nested `tagTCall`/`tagTTailCall` if before `tCallN` |

Audit of `(iand ...)` and `(ior ...)` expressions in the three allowed
modules:

| site class | modules/lines | disposition |
|---|---|---|
| fixed eager guard-plus-accessor | `borrow.talma` `incAliasOfVar`, `paramEscapesFix`, `paramEscapesFixArgs`, `paramEscapesFixArgsBorrow`; `rc.talma` `dropIncVar`, `m2Decide`, `tpboArgs`; `reuse.talma` `defnConsumeTransfers`, `ctBodyShape`, `cbtCallHit`, `transmuteDefaultGo` | rewritten with nested tag conditionals |
| scalar-only guard operands | `borrow.talma` `iand n==1`, `sliceEqCstr`, recursive `ior`; `rc.talma` `iand`/`ior` over `usedBelow`, `valueEmittable`, `tailEscapes`, `borrowEnv` flags, `sliceEqCstr`; `reuse.talma` `iand`/`ior` over recursive walkers and `sliceEq` names | safe; no unchecked variant field accessor is evaluated on a wrong variant |
| accessor after a `match`/`if` tag dispatch | `borrow.talma` `isTagGetFieldA5`, `isCtorIdSubA4`, `isBuiltin2VarLit`, `isImmediateTagExpr`; `rc.talma` `m2AccessorArg`; `reuse.talma` `resultIsCtorOf`, `defArmOk`, `transmuteArm`, `transmuteDefaultGo` outer `TLet` | safe; the accessor is in the branch selected only after the tag test or `match` arm |
| tag guaranteed by an earlier check | `rc.talma` `m2Decide` `g` from `m2AccessorArg` and the `g != 0` guard; `reuse.talma` `transmuteArm` result after `tagTCall`/`tagTTailCall` check | safe under the current control flow; the `m2Decide` `g` tag check is explicit in the fix |

Triage notes for eager guard-plus-accessor sites outside the allowlist, not
fixed in this tier:

| module/function | shape | owner | trigger |
|---|---|---|---|
| `data.talma` `ddirVariants` | `iand (icmpEq (sTag v) (tagSList)) (ddirFields (sListItems v) (sListCount v) ...)` reads `sListItems`/`sListCount` before the tag test | `cmp/data.talma` owner, loader/module rewrite tier | malformed or non-`SList` variant form reaching `expandDataDecl`; self-compile forms are `SList` |
| `data.talma` `ddirFields` | `iand` reads `sListCount` and then `sIdentPtr`/`sIdentLen` before the `SList`/`SIdent` tag test | `cmp/data.talma` owner, loader/module rewrite tier | malformed field form reaching `expandDataDecl`; parser validates field shape first on normal input |
| `loader.talma` `mlRewriteParamsGo` and `mlRewriteCasesGo` | `iand (icmpEq (sTag pair/c) (tagSList)) (icmpEq (sListCount ...) 2)` reads `sListCount` before the tag test | `cmp/loader.talma` owner, loader rewrite tier | non-`SList` parameter or case form reaching the loader; normal source forms are `SList` |
| `mono.talma` `monoForm` guard sites | `iand` of `sTag` and list-item reads on forms | `cmp/mono.talma` owner, later monomorphization tier | non-`SList` form reaching monomorphization |

## Before-after and fault evidence

`current/test/k22_valgrind_triage.py` measures the following same-source
pairs under `valgrind-3.28.1 --leak-check=no`; the report says
`K22 VALGRIND TRIAGE OK`.

| measurement | before (parent k21) | after (child k22) |
|---|---|---|
| compiler on k21 source | `30772 errors from 52 contexts` (`TVarNl`, `DataTypeNl`) | `0 errors from 0 contexts` |
| compiler on k22 source | `30811 errors from 52 contexts` (`TVarNl`, `DataTypeNl`) | `0 errors from 0 contexts` |
| fixed-input multi-compile driver | `63 errors from 5 contexts` | `0 errors from 0 contexts` |
| reverted-fix fault compiler on k22 source | `30811 errors from 52 contexts` (pre-fix pattern) | clean pin rejects (`0/0` expected) |
| compiler binaries on inherited probe inputs under `--leak-check=no` | retained parent pins k9 `133/17`, k11 `74/14`, k12 `70/14`, k13 `33/8`, k14/k16 `21/5` | child k22 `0 errors from 0 contexts` |
| compiled probe programs k8-k14 under `--leak-check=full` | inherited probe checks assert clean (`0 errors from 0 contexts`) | 7/7 probes `0 errors from 0 contexts` |

Permanent fault arms: K22a has 11 arms (clif_A != clif_B, clif_B != clif_C, inherited active-pass, changed module outside the allowlist, changed allowed-module hash, reverted old guard, extra/missing/swapped current files, changed seed byte, retained k21 pin drift); K22b has 10 policy arms (record token, false met claim, temporary record path, changed allowed source, reverted old guard, extra current file, changed seed byte, findings token, active T-C4 row, docs token); K22c includes the reverted-fix fault compiler and its clean-pin rejection; K22d has 5 arms (mutated k22 docs token, findings token, multi-compile baseline token, benchmark record path, root k22 token). Valgrind fault arms by comparison: K9c, K11c, K12c, K13c, K14c, K16c, K17c, K18c, and K21c each carry `+1 error`, `+1 context`, and reverted-child rejection arms when their comparison runs. K10c checks the child `0 errors from 0 contexts` compiler pin with `+1 error`, `+1 context`, and nonzero-child (`63 errors from 5 contexts`) fault arms. K14c also checks the inherited k13 child pin `0 errors from 0 contexts`. K17c and K18c reuse the inherited k14/k16 parent pin `21 errors from 5 contexts` and the child `0 errors from 0 contexts`. K20c compares retained-tier historical multi-compile reports from `tiers/talma_k19` and `tiers/talma_k20` with equality of error/context counts (`$vgb = $vga`); it is not a k22-child comparison and has no Valgrind fault arms.

The `reverted_fix` fault compiler is built in scratch from a copy of the
current source with `lib/cmp/borrow.talma`, `lib/cmp/rc.talma`, and
`lib/cmp/reuse.talma` restored from `tiers/talma_k21/`, which restores the
pre-fix eager `iand` guards at the observed caller functions. Its measured
count on the current source is `30811 errors from 52 contexts` with `TVarNl`
and `DataTypeNl` invalid reads, and the clean pin check accepts only
`0 errors from 0 contexts`, so the gate rejects it. The fixed-input output
equality is `16491` bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`;
the child series is deterministic with zero invalid and double frees, and its
outcome is `OUTCOME T-C3=not met` with reason
`live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`
(the previous `valgrind_invalid_access_reported` component is removed because
the measured child Valgrind result is 0/0).

Self-compile heap attribution: parent k21 totals are
`malloc=2474395 free=9276 live=2465119 requested_bytes=89077216
freed_requested_bytes=7688592 live_requested_bytes=81388624`; child k22 totals
are `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616
freed_requested_bytes=7689232 live_requested_bytes=81516384`, with partition
`size_classes=69 size_class_blocks=2469148 size_class_bytes=81516384
caller_symbols=168 caller_blocks=2469148 caller_bytes=81516384
unknown_blocks=0 unknown_bytes=0`. The source-text change from the larger
guard expressions and the changed AST allocation sizes accounts for the
parent-to-child delta.

Reproduction commands (scratch output outside the repository):

```sh
python3 -B current/test/k22_valgrind_triage.py --root "$PWD" --out "$SCRATCH/k22_triage.txt"
python3 -B current/test/k22_valgrind_triage.py --root "$PWD" --validate-report "$SCRATCH/k22_triage.txt"
python3 -B current/test/k22_valgrind_policy.py --root .
python3 -B current/test/multi_compile.py --root "$PWD" --seed tiers/talma_k21/frozen.clif --lib tiers/talma_k21/lib --out "$SCRATCH/mc_parent.txt"
python3 -B current/test/multi_compile.py --root "$PWD" --out "$SCRATCH/mc_child.txt"
python3 -B current/test/heap_attribution.py --root "$PWD" --seed tiers/talma_k21/frozen.clif --lib tiers/talma_k21/lib --source tiers/talma_k21/src/compiler.talma --expected-emit tiers/talma_k21/frozen.clif --out "$SCRATCH/heap_parent.txt"
python3 -B current/test/heap_attribution.py --root "$PWD" --out "$SCRATCH/heap_child.txt"
```

## Inherited pin adaptations

Retained compiler-binary parent pins under `--leak-check=no` on the inherited
probe inputs stay unchanged: k9 probe `133 errors from 17 contexts`, k11 probe
`74 errors from 14 contexts`, k12 probe `70 errors from 14 contexts`, k13 probe
`33 errors from 8 contexts`, k14/k16 probes `21 errors from 5 contexts`, k8
host-skip comparison, parent k20 self-compile `30729 errors from 52 contexts`
on k20 source and `30772 errors from 52 contexts` on k21 source, parent k21
self-compile `30772 errors from 52 contexts` on k21 source and `30811 errors
from 52 contexts` on k22 source, and parent fixed-input driver `63 errors from
5 contexts`. Child k22 pins are the measured `0 errors from 0 contexts` for k9,
k11, k12, k13, k14, k16 probes, both self-compile sources, and the fixed-input
driver. Compiled probe programs are checked separately under
`--leak-check=full` and assert `0 errors from 0 contexts`. Each adapted
k22-child Valgrind comparison (K9c, K10c, K11c, K12c, K13c, K14c, K16c, K17c,
K18c, K21c) keeps `+1 error` and `+1 context` fire-on-fault arms and rejects a
reverted-fix child when the clean pin is asserted, and each preserves its named
host-skip pattern when Valgrind is unavailable. K20c is a retained-tier
historical equality check between `tiers/talma_k19` and `tiers/talma_k20`
multi-compile reports; it has no k22-child comparison and no Valgrind fault
arms. The inherited k20/k21 current-tier source allowlist,
file-count, seed, policy, and fault-arm assertions are retargeted to retained
`tiers/talma_k20/` and `tiers/talma_k21/` copies so no assertion is lost; the
K22 arms check the current tree. K20a 11, K20b 8, K20c 12, K20d 9, K21a 14,
K21b 12, and K21d 11 fault arms remain, and the k21 release runner's
fault-assertion arms remain.

## Instrument limits and falsifier

Valgrind `--leak-check=no` is not leak-clean evidence; it detects invalid
reads/writes and cannot assert leak cleanliness. Valgrind deduplicates contexts
by stack shape, so 52 contexts and 30772/30811 errors count distinct stack
contexts and repeated executions, not distinct source sites. counts depend on
source size and traversal path: the k22 source text changes the parent k21
count from 30772 to 30811 while the 52 contexts are unchanged. Valgrind
`--leak-check=full` on the compiled probes covers those probes only. When
Valgrind is unavailable, the triage runner and K22c emit
`K22 VALGRIND TRIAGE SKIP: status=skip name=valgrind-not-installed
reason=valgrind_not_installed` and preserve the self-compile and probe pins by
named skip; the fixed-input driver records its own named skip line. The
triage runner's heap and multi-compile numbers use the same single-host
conditions and libc `malloc`/`free` interposer limits recorded in
`current/MULTI_COMPILE_BASELINE.md`.

Falsifier: any edited caller still reports an invalid read on a wrong-variant
cell, the child k22 compiler reports a nonzero invalid-access count on either
source, the fixed-input driver reports nonzero errors for the child, a
compiled probe reports nonzero errors or invalid access under
`--leak-check=full`, the reverted-fix fault compiler passes the clean pin, the
new compiler emits CLIF differing from parent k21 on a common input, or a
retained historical pin is dropped or loosened.

## Outcome and findings

The observed invalid reads are removed in the three allowed pass modules; no
translator or accessor module was changed. The new compiler emits the same CLIF
as parent k21 on the triage inputs, the fixed point holds under the
immediate-parent protocol, and the child Valgrind counts on k21 and k22 source
are `0 errors from 0 contexts`. `F049` and `F070` remain `carried` with their
historical k1/k18/k19/k20/k21 text and source keys plus k22 reproducer
pointers to `current/INVALID_READ_TRIAGE.md` and
`current/test/k22_valgrind_triage.py`; `F079` remains `resolved` with
`closure:3`; `rows=79` and `closure=3` remain; no target is marked met and
`OUTCOME T-C3=not met` remains.
