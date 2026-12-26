# talma_k23 live-heap classification and root-drop readiness ledger

## Scope and measurement

`talma_k23` is the live-heap classification and root-drop readiness tier. It rotates `talma_k22` into retained `tiers/talma_k22/` (76 files, copy identity 76/76, 76 pinned sha256 rows; the map holds 76 retained tiers) and keeps 78 files in `current/`. The compiler source has 18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`). There are 0 changed compiler-source files versus `tiers/talma_k22/` and the seed is unchanged: `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`, and `current/src/compiler.talma` sha256 is `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`. The immediate-parent protocol from `tiers/talma_k22/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`; the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. The two new files are `current/LIVE_HEAP_CLASSIFICATION.md` and `current/test/k23_heap_classification.py`; the checker emits `K23 HEAP CLASSIFICATION OK` or `K23 HEAP CLASSIFICATION FAIL`. This tier makes no compiler source, seed, translator, runtime, or drop implementation change and claims no release or target met.

Measured condition: fresh child heap attribution from `python3 -B current/test/heap_attribution.py --root "$PWD"` on host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Python 3.14.11, `cc` `(Solus) 15.2.1 20260604`, fixed 33-character scratch root, libc `malloc`/`free` LD_PRELOAD interposer, no Valgrind. Fresh report totals: `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384`; partition `size_classes=69 size_class_blocks=2469148 size_class_bytes=81516384 caller_symbols=168 caller_blocks=2469148 caller_bytes=81516384 unknown_blocks=0 unknown_bytes=0`; derived line `t_c3_required_frees=2468148`, `t_c4_infeasible=ok`. The report classifies 2469148 live blocks and 81516384 live requested bytes across 168 caller symbols and 69 exact requested-size classes; the explicit `<unknown>` row is 0 blocks and 0 bytes.

No target is marked met: F049 and F070 remain carried with k1/k18/k19/k20/k21/k22 history preserved, F079 stays resolved with closure:3, rows=79 and closure=3 remain, T-C3 remains not met, and T-C4 stays dropped from the active target table. This tier makes no release claim.

Tier-rotation document list: `README.md`, `BENCHMARKS.md`, `archive/README.md`, `docs/ARCHITECTURE.md`, `docs/FINDINGS.md`, `docs/INDEX.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_PROGRESS.md`, `docs/START_HERE.md`, `docs/TIERS.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/MULTI_COMPILE_BASELINE.md`, and `tools/root_hygiene.py`. Historical k18/k19/k20/k21/k22 paragraphs stay unchanged.

## Classification scheme

The fixed family set is `adt_token`, `adt_surface`, `adt_term`, `adt_type_core_callconv`, `adt_entries_program`, `raw_buf_list`, `raw_tuple_scratch`, `borrow_reuse_tables`, `loader_records`, `vt_tables`, `source_output_released`, `other_raw`. Every one of the 168 caller-symbol rows is assigned exactly once to one of these 12 families; the ADT constructor families use the declared `(data ...)` parent type, the module families use the allocation owner module, and `other_raw` holds direct `malloc` arrays or records not owned by another family plus the zero-sized explicit `<unknown>` bucket. The ADT constructor sums are 377239 blocks and 14857960 bytes across 38 constructor symbols: Token 96865 blocks / 3894064 bytes, Surface 127128 / 6069656, Term 63358 / 2596488, Type/CoreType/CallConv 80598 / 1612016, and FnSig/FnEntry/DataEntry/DefnEntry/Program 9290 / 685736. Non-constructor callers account for 2091909 blocks and 66658424 bytes across 130 rows. Family rows and caller rows both sum to 2469148 blocks and 81516384 bytes.

## Caller-symbol classification

| symbol | blocks | bytes | family | kind | disposition | owner | trigger |
|---|---:|---:|---|---|---|---|---|
| D$$cmp_2flexer$$lsAdvance | 688628 | 27545120 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lsAdvance | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwWithBuf | 524541 | 16785312 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwWithBuf | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fbase$$listNew | 192993 | 5736368 | raw_buf_list | raw buffer/list state or backing | (f) process-lifetime raw owner contract not yet defined | cmp/base.talma listNew | final backing and state cells remain process-lifetime; k20/k21 released old backing and source/output buffers |
| D$$cmp_2fparser$$pp | 74186 | 1186976 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/parser.talma pp | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$SList | 63971 | 3070608 | adt_surface | adt-cell Surface | (c) blocked by raw-list traversal | cmp/types.talma Surface constructor SList | SList items/count are raw i64 list handles and source slices point into srcs buffers |
| v$$cmp_2ftypes$$SIdent | 58628 | 2814144 | adt_surface | adt-cell Surface | (c) blocked by raw-list traversal | cmp/types.talma Surface constructor SIdent | SList items/count are raw i64 list handles and source slices point into srcs buffers |
| D$$cmp_2femit$$cwFreshV | 52124 | 1250976 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwFreshV | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2flexer$$lexIdent | 47303 | 756848 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lexIdent | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TIdent | 47303 | 2270544 | adt_token | adt-cell Token | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructor TIdent | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| D$$cmp_2flexer$$lexOneGo | 45318 | 725088 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lexOneGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fbase$$bufNew | 43690 | 1867440 | raw_buf_list | raw buffer/list state or backing | (f) process-lifetime raw owner contract not yet defined | cmp/base.talma bufNew | final backing and state cells remain process-lifetime; k20/k21 released old backing and source/output buffers |
| D$$cmp_2fprelude$$lowerExpr | 39917 | 638672 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/prelude.talma lowerExpr | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$crwTerm | 38914 | 622624 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma crwTerm | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$Prim | 38664 | 927936 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma Type constructor Prim | Type cells are shared through raw env/param/signature fields without incs |
| v$$cmp_2ftypes$$Long | 35648 | 570368 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CoreType constructor Long | Type cells are shared through raw env/param/signature fields without incs |
| v$$cmp_2ftypes$$TLParen | 22659 | 725088 | adt_token | adt-cell Token | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructor TLParen | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| v$$cmp_2ftypes$$TRParen | 22659 | 725088 | adt_token | adt-cell Token | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructor TRParen | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| D$$cmp_2femit$$collectRefs | 22621 | 361936 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma collectRefs | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$collectLambdas | 22620 | 361920 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma collectLambdas | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fnames$$synthAccessorName | 19004 | 304064 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/names.talma synthAccessorName | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TVar | 17223 | 551136 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TVar | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2femit$$emitTVarValue | 17219 | 275504 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitTVarValue | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fprelude$$lowerExprList | 16647 | 266352 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/prelude.talma lowerExprList | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwiCoerceFromI64 | 15764 | 252224 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiCoerceFromI64 | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2ftypes$$tEnvExtend | 15140 | 484480 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/types.talma tEnvExtend | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TCall | 14011 | 672528 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TCall | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2floader$$mlAlloc | 12765 | 1021984 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlAlloc | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$collectRefsArgs | 12707 | 203312 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma collectRefsArgs | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$collectLambdasArgs | 12707 | 203312 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma collectLambdasArgs | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fprelude$$externName | 12632 | 202112 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/prelude.talma externName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$crwTermArgs | 11215 | 299560 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma crwTermArgs | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$cwFreshB | 10614 | 254736 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwFreshB | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$wrapLitCall | 10295 | 247080 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma wrapLitCall | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TLet | 10120 | 485760 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TLet | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2frc$$litCollect | 9829 | 157264 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma litCollect | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$eenvExtend | 9306 | 297792 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma eenvExtend | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TBuiltin | 8893 | 426864 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TBuiltin | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2floader$$mlPair | 8186 | 130976 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlPair | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2ftypes$$param | 7560 | 181440 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/types.talma param | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fbase$$listGrow | 7361 | 2073600 | raw_buf_list | raw buffer/list state or backing | (f) process-lifetime raw owner contract not yet defined | cmp/base.talma listGrow | final backing and state cells remain process-lifetime; k20/k21 released old backing and source/output buffers |
| D$$cmp_2felab$$scopeExtend | 7310 | 175440 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma scopeExtend | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitCallArgs | 7219 | 124176 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitCallArgs | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitCallArgsGo | 7219 | 115504 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitCallArgsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitCallValue | 6473 | 103568 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitCallValue | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$DefnEntry | 6097 | 536536 | adt_entries_program | adt-cell entries/Program | (c) blocked by raw-list traversal | cmp/types.talma DefnEntry constructor DefnEntry | Program fns/data/defns, FnSig params, and DefnEntry captures are raw i64 handles |
| D$$cmp_2femit$$nameref | 6001 | 96016 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma nameref | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwiIconst | 5577 | 89232 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiIconst | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$allocParamVids | 4880 | 99376 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma allocParamVids | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$SInt | 4061 | 162440 | adt_surface | adt-cell Surface | (c) blocked by raw-list traversal | cmp/types.talma Surface constructor SInt | SList items/count are raw i64 list handles and source slices point into srcs buffers |
| v$$cmp_2ftypes$$TIf | 3802 | 152080 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TIf | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| v$$cmp_2ftypes$$TLitInt | 3797 | 91128 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TLitInt | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2flexer$$lexIntFinish | 3756 | 60096 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lexIntFinish | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TInt | 3756 | 150240 | adt_token | adt-cell Token | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructor TInt | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| D$$cmp_2frc$$m2Decide | 3587 | 57392 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma m2Decide | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$Ptr | 2928 | 46848 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CoreType constructor Ptr | Type cells are shared through raw env/param/signature fields without incs |
| v$$cmp_2ftypes$$CcTail | 2443 | 39088 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CallConv constructor CcTail | Type cells are shared through raw env/param/signature fields without incs |
| v$$cmp_2ftypes$$TTailCall | 2372 | 113856 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TTailCall | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2femit$$cwiBinop | 2325 | 37200 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiBinop | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2floader$$mlDefnName | 1938 | 62016 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlDefnName | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$cwiLoadOff | 1883 | 30128 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiLoadOff | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwiUnop | 1722 | 27552 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiUnop | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwiIcmp | 1719 | 27504 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiIcmp | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2felab$$collectHeaderGo | 1592 | 25472 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma collectHeaderGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fprelude$$lowerStringLitsGo | 1574 | 50352 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/prelude.talma lowerStringLitsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TGetField | 1561 | 49952 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TGetField | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2femit$$emitCtx | 1520 | 145920 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitCtx | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2floader$$mlMangleName | 1398 | 22368 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlMangleName | loader records and tuples have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$FnSig | 1231 | 49240 | adt_entries_program | adt-cell entries/Program | (c) blocked by raw-list traversal | cmp/types.talma FnSig constructor FnSig | Program fns/data/defns, FnSig params, and DefnEntry captures are raw i64 handles |
| v$$cmp_2ftypes$$FnEntry | 1229 | 58992 | adt_entries_program | adt-cell entries/Program | (c) blocked by raw-list traversal | cmp/types.talma FnEntry constructor FnEntry | Program fns/data/defns, FnSig params, and DefnEntry captures are raw i64 handles |
| D$$cmp_2femit$$allocRawVidsGo | 1220 | 19520 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma allocRawVidsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$bindParamVidsGo | 1220 | 19520 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma bindParamVidsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$collectParamSigsGo | 1220 | 19520 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma collectParamSigsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwReset | 1220 | 39040 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwReset | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitFunction | 1220 | 19520 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitFunction | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fborrow$$borrowSigEntry | 1219 | 39008 | borrow_reuse_tables | borrow signature table or mask | (f) process-lifetime raw owner contract not yet defined | cmp/borrow.talma borrowSigEntry | raw malloc arrays live for the compiler pass without a release owner |
| D$$cmp_2funroll$$substArgs | 1143 | 14000 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/unroll.talma substArgs | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2fborrow$$buildBorrowSigsZero | 1129 | 30152 | borrow_reuse_tables | borrow signature table or mask | (f) process-lifetime raw owner contract not yet defined | cmp/borrow.talma buildBorrowSigsZero | raw malloc arrays live for the compiler pass without a release owner |
| D$$cmp_2ftypes$$caseCell | 995 | 15920 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/types.talma caseCell | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2floader$$mlRewriteParams | 991 | 15856 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlRewriteParams | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlRewriteParamsGo | 991 | 15856 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlRewriteParamsGo | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitAddrof | 832 | 13312 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitAddrof | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TAddrOf | 832 | 26624 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TAddrOf | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| v$$cmp_2ftypes$$DataType | 811 | 25952 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma Type constructor DataType | Type cells are shared through raw env/param/signature fields without incs |
| D$$cmp_2floader$$mlBytesName | 728 | 23296 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlBytesName | loader records and tuples have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$DataEntry | 728 | 40768 | adt_entries_program | adt-cell entries/Program | (c) blocked by raw-list traversal | cmp/types.talma DataEntry constructor DataEntry | Program fns/data/defns, FnSig params, and DefnEntry captures are raw i64 handles |
| D$$cmp_2felab$$buildMatchBinds | 677 | 5416 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma buildMatchBinds | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2funroll$$inlineRewriteArgsScan | 621 | 13376 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/unroll.talma inlineRewriteArgsScan | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$TTuple | 585 | 18720 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TTuple | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2flexer$$lexStringStep | 468 | 7488 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lexStringStep | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$SString | 468 | 22464 | adt_surface | adt-cell Surface | (c) blocked by raw-list traversal | cmp/types.talma Surface constructor SString | SList items/count are raw i64 list handles and source slices point into srcs buffers |
| v$$cmp_2ftypes$$TString | 468 | 22464 | adt_token | adt-cell Token | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructor TString | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| D$$cmp_2femit$$emitTuple | 459 | 5288 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitTuple | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlBuildExportMap | 452 | 7232 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlBuildExportMap | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlCollectExportNamesGo | 452 | 14464 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlCollectExportNamesGo | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitSelfJumpArgs | 398 | 16232 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitSelfJumpArgs | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitSelfJumpArgsGo | 398 | 6368 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitSelfJumpArgsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$incIfBorrow | 376 | 3008 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma incIfBorrow | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2fnames$$synthDropName | 312 | 4992 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/names.talma synthDropName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$allocLoopVids | 300 | 12192 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma allocLoopVids | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$allocLoopVidsGo | 300 | 4800 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma allocLoopVidsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$buildDropCall | 282 | 2256 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma buildDropCall | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2felab$$gensymName | 274 | 4384 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma gensymName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitValueList | 257 | 5416 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitValueList | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitValueListGo | 257 | 4112 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitValueListGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$borrowEnvAdd | 232 | 5568 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma borrowEnvAdd | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fnames$$synthTagName | 220 | 3520 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/names.talma synthTagName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fbase$$bufGrow | 184 | 36000 | raw_buf_list | raw buffer/list state or backing | (f) process-lifetime raw owner contract not yet defined | cmp/base.talma bufGrow | final backing and state cells remain process-lifetime; k20/k21 released old backing and source/output buffers |
| D$$cmp_2fnames$$synthCtorName | 165 | 2640 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/names.talma synthCtorName | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TSwitch | 156 | 7488 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TSwitch | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2femit$$emitBuiltinStore | 140 | 2240 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitBuiltinStore | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitValueIf | 123 | 1968 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitValueIf | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fdata$$emitTagReadTerm | 96 | 1152 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/data.talma emitTagReadTerm | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlExtractUsePath | 81 | 1296 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlExtractUsePath | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$allocBlocksGo | 63 | 1008 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma allocBlocksGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$collectRefsCases | 63 | 1008 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma collectRefsCases | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2floader$$mlExternNameOf | 63 | 1008 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlExternNameOf | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2frc$$collectLambdasCases | 63 | 1008 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma collectLambdasCases | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$Byte | 61 | 976 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CoreType constructor Byte | Type cells are shared through raw env/param/signature fields without incs |
| D$$cmp_2fdata$$expandVariant | 55 | 880 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/data.talma expandVariant | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2ftypes$$vEntry | 55 | 3080 | vt_tables | raw vEntry record | (b) candidate for next bounded drop with proof-obligation checklist | cmp/types.talma vEntry | variant-table records are raw 56-byte malloc cells held by the vt raw list through emit |
| D$$cmp_2felab$$elabMatchArms | 48 | 768 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma elabMatchArms | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$dropIncVarArgs | 39 | 1368 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma dropIncVarArgs | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlTryReadZ | 37 | 888 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlTryReadZ | loader records and tuples have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$Int | 24 | 384 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CoreType constructor Int | Type cells are shared through raw env/param/signature fields without incs |
| D$$cmp_2floader$$mlDataTypeName | 22 | 880 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlDataTypeName | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2frc$$ownedTempEntry | 22 | 704 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma ownedTempEntry | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$ownedTempName | 22 | 352 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma ownedTempName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2floader$$mlCollectExternName | 21 | 336 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlCollectExternName | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2flexer$$lexOne | 20 | 320 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lexOne | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2flexer$$lsMake | 20 | 800 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/lexer.talma lsMake | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TEof | 20 | 640 | adt_token | adt-cell Token | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructor TEof | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| D$$cmp_2fbase$$readAllGo | 19 | 304 | source_output_released | source-buffer growth result tuple | (f) residual live result tuples under a raw owner contract; source buffers and growth copies were released in k21 | cmp/base.talma readAllGo | source buffers and growth copies were released in k21, but the 19 live readAllGo result tuples remain under a raw owner contract not yet defined |
| D$$cmp_2floader$$mlEncodeId | 19 | 304 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlEncodeId | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlLoadModule | 19 | 304 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlLoadModule | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$cwiSelect | 16 | 256 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwiSelect | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitValueSwitch | 15 | 240 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitValueSwitch | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2fdata$$expandDataVariants | 11 | 176 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/data.talma expandDataVariants | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$CcSysv | 11 | 176 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CallConv constructor CcSysv | Type cells are shared through raw env/param/signature fields without incs |
| D$$cmp_2floader$$mlMergeExternForm | 9 | 216 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlMergeExternForm | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2funroll$$inlineRewriteCasesScan | 8 | 552 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/unroll.talma inlineRewriteCasesScan | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$FnType | 5 | 240 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma Type constructor FnType | Type cells are shared through raw env/param/signature fields without incs |
| v$$cmp_2ftypes$$Program | 5 | 200 | adt_entries_program | adt-cell entries/Program | (c) blocked by raw-list traversal | cmp/types.talma Program constructor Program | Program fns/data/defns, FnSig params, and DefnEntry captures are raw i64 handles |
| v$$cmp_2ftypes$$TCallIndirect | 4 | 160 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TCallIndirect | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2ftypes$$fnSigToFnType | 3 | 24 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/types.talma fnSigToFnType | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| v$$cmp_2ftypes$$Noreturn | 3 | 48 | adt_type_core_callconv | adt-cell Type/CoreType/CallConv | (e) blocked by shared/borrowed aliases | cmp/types.talma CoreType constructor Noreturn | Type cells are shared through raw env/param/signature fields without incs |
| D$$cmp_2felab$$parseFnTypeForm | 2 | 16 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma parseFnTypeForm | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$feenvExtend | 2 | 80 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma feenvExtend | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$feenvLookup | 2 | 32 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma feenvLookup | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$prependVidToList | 2 | 32 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma prependVidToList | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$recoverIndirectCallSig | 2 | 32 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma recoverIndirectCallSig | no header, refcount, or drop walker; no raw owner handle is defined |
| v$$cmp_2ftypes$$TLambda | 2 | 192 | adt_term | adt-cell Term | (c) blocked by raw-list traversal | cmp/types.talma Term constructor TLambda | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| D$$cmp_2fborrow$$sortBorrowSigs | 1 | 9752 | borrow_reuse_tables | borrow signature table or mask | (f) process-lifetime raw owner contract not yet defined | cmp/borrow.talma sortBorrowSigs | raw malloc arrays live for the compiler pass without a release owner |
| D$$cmp_2fdata$$expandDataDeclsGo | 1 | 16 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/data.talma expandDataDeclsGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2felab$$elaboratePass1 | 1 | 16 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma elaboratePass1 | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2felab$$lambdaName | 1 | 16 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/elab.talma lambdaName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$cwMake | 1 | 32 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma cwMake | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitCaptureValueList | 1 | 8 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitCaptureValueList | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitCaptureValueListGo | 1 | 16 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitCaptureValueListGo | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2femit$$emitClosurePtr | 1 | 8 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitClosurePtr | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| D$$cmp_2femit$$emitFnRefByName | 1 | 16 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/emit.talma emitFnRefByName | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2floader$$mlCollectDefnEntry | 1 | 16 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlCollectDefnEntry | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlFinishRoot | 1 | 40 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlFinishRoot | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2floader$$mlLoadProgram | 1 | 32 | loader_records | loader raw record or tuple | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlLoadProgram | loader records and tuples have no typed walker or process-lifetime owner contract |
| D$$cmp_2fprelude$$lowerStringLits | 1 | 32 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/prelude.talma lowerStringLits | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2frc$$liftWalkDefns | 1 | 16 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | cmp/rc.talma liftWalkDefns | no header, refcount, or drop walker; no raw owner handle is defined |
| D$$cmp_2funroll$$leafTableBuild | 1 | 131088 | other_raw | raw array, record, or buffer | (f) process-lifetime raw owner contract not yet defined | cmp/unroll.talma leafTableBuild | raw malloc arrays or records have no typed walker or process-lifetime owner contract |
| main | 1 | 32 | raw_tuple_scratch | raw tuple scratch | (f) process-lifetime raw owner contract not yet defined | src/compiler.talma main | no header, refcount, or drop walker; no raw owner handle is defined |
| <unknown> | 0 | 0 | other_raw | explicit unknown bucket | (f) process-lifetime raw owner contract not yet defined | libc interposer unknown-address bucket | unresolved return address bucket; zero blocks and zero bytes |

## Size-class classification

Exact requested-size classes from the fresh report; bytes are requested bytes, not allocator usable sizes. All 69 classes sum to 2469148 blocks and 81516384 bytes. The family assignment in the caller table crosses size classes because the same requested size is used by tuple scratch, raw records, and ADT cells (for example 32-byte and 40-byte classes); this table records the size partition and the caller table records the family partition, so neither table is collapsed into the other.

| size | blocks | bytes |
|---:|---:|---:|
| 32 | 719232 | 23015424 |
| 40 | 707082 | 28283280 |
| 16 | 563152 | 9010432 |
| 48 | 210200 | 10089600 |
| 24 | 196713 | 4721112 |
| 64 | 37795 | 2418880 |
| 80 | 13374 | 1069920 |
| 8 | 8670 | 69360 |
| 88 | 6351 | 558888 |
| 56 | 2030 | 113680 |
| 96 | 1793 | 172128 |
| 128 | 1001 | 128128 |
| 72 | 473 | 34056 |
| 0 | 384 | 0 |
| 112 | 179 | 20048 |
| 104 | 134 | 13936 |
| 256 | 110 | 28160 |
| 120 | 89 | 10680 |
| 144 | 56 | 8064 |
| 136 | 36 | 4896 |
| 160 | 32 | 5120 |
| 512 | 28 | 14336 |
| 152 | 24 | 3648 |
| 192 | 19 | 3648 |
| 168 | 17 | 2856 |
| 176 | 17 | 2992 |
| 4096 | 17 | 69632 |
| 8192 | 15 | 122880 |
| 16384 | 15 | 245760 |
| 184 | 12 | 2208 |
| 200 | 10 | 2000 |
| 1024 | 10 | 10240 |
| 208 | 9 | 1872 |
| 216 | 6 | 1296 |
| 224 | 6 | 1344 |
| 2048 | 6 | 12288 |
| 32768 | 5 | 163840 |
| 65536 | 4 | 262144 |
| 232 | 3 | 696 |
| 248 | 3 | 744 |
| 264 | 3 | 792 |
| 240 | 2 | 480 |
| 272 | 2 | 544 |
| 392 | 2 | 784 |
| 9752 | 2 | 19504 |
| 262144 | 2 | 524288 |
| 280 | 1 | 280 |
| 288 | 1 | 288 |
| 296 | 1 | 296 |
| 304 | 1 | 304 |
| 312 | 1 | 312 |
| 320 | 1 | 320 |
| 328 | 1 | 328 |
| 336 | 1 | 336 |
| 344 | 1 | 344 |
| 352 | 1 | 352 |
| 360 | 1 | 360 |
| 368 | 1 | 368 |
| 376 | 1 | 376 |
| 384 | 1 | 384 |
| 400 | 1 | 400 |
| 408 | 1 | 408 |
| 416 | 1 | 416 |
| 424 | 1 | 424 |
| 432 | 1 | 432 |
| 440 | 1 | 440 |
| 448 | 1 | 448 |
| 131072 | 1 | 131072 |
| 131088 | 1 | 131088 |

## Family summary

| family | blocks | bytes | share | kind | disposition | owner | trigger |
|---|---:|---:|---:|---|---|---|---|
| adt_token | 96865 | 3894064 | 3.9230% blocks / 4.7770% bytes | Token ADT cells | (e) blocked by shared/borrowed aliases | cmp/types.talma Token constructors and raw token list owners | root drop would free cells aliased by the raw token list and parser tokAt borrows |
| adt_surface | 127128 | 6069656 | 5.1487% blocks / 7.4459% bytes | Surface ADT cells | (c) blocked by raw-list traversal | cmp/types.talma Surface constructors and loader parseUnit list | SList items/count are raw i64 list handles and source slices point into srcs buffers |
| adt_term | 63358 | 2596488 | 2.5660% blocks / 3.1852% bytes | Term ADT cells | (c) blocked by raw-list traversal | cmp/types.talma Term constructors and rc/elab transforms | raw args/cases/els/params/captures lists hold Term and Type pointers outside walker reach |
| adt_type_core_callconv | 80598 | 1612016 | 3.2642% blocks / 1.9775% bytes | Type, CoreType, CallConv ADT cells | (e) blocked by shared/borrowed aliases | cmp/types.talma Type/CoreType/CallConv constructors and env/signature storage | Type cells are shared through raw env/param/signature fields without incs |
| adt_entries_program | 9290 | 685736 | 0.3762% blocks / 0.8412% bytes | FnSig, FnEntry, DataEntry, DefnEntry, Program ADT cells | (c) blocked by raw-list traversal | cmp/types.talma entry and Program constructors and elaboration stages | Program fns/data/defns, FnSig params, and DefnEntry captures are raw i64 handles |
| raw_buf_list | 244228 | 9713408 | 9.8912% blocks / 11.9159% bytes | raw buf/list state cells and backing blocks | (f) process-lifetime raw owner contract not yet defined | cmp/base.talma bufNew, bufGrow, listNew, listGrow | final backing and state cells remain process-lifetime; k20/k21 released old backing and source/output buffers |
| raw_tuple_scratch | 1789103 | 54808808 | 72.4583% blocks / 67.2366% bytes | raw headerless tuple cells | (f) process-lifetime raw owner contract not yet defined | caller tuple lowering across cmp modules and src/compiler.talma | no header, refcount, or drop walker; no raw owner handle is defined |
| borrow_reuse_tables | 2349 | 78912 | 0.0951% blocks / 0.0968% bytes | borrow signature entries, masks, and sort array | (f) process-lifetime raw owner contract not yet defined | cmp/borrow.talma borrowSigEntry, buildBorrowSigsZero, sortBorrowSigs | raw malloc arrays live for the compiler pass without a release owner |
| loader_records | 28175 | 1319368 | 1.1411% blocks / 1.6185% bytes | loader module/context records and tuples | (f) process-lifetime raw owner contract not yet defined | cmp/loader.talma mlAlloc and loader tuple functions | loader records and tuples have no typed walker or process-lifetime owner contract |
| vt_tables | 55 | 3080 | 0.0022% blocks / 0.0038% bytes | raw vEntry variant-table records | (b) candidate for next bounded drop with proof-obligation checklist | cmp/types.talma vEntry | variant-table records are raw 56-byte malloc cells held by the vt raw list through emit |
| source_output_released | 19 | 304 | 0.0008% blocks / 0.0004% bytes | source-buffer growth result tuples (source buffers and growth copies released in k21; 19 residual live tuples unreleased) | (f) residual live result tuples under a raw owner contract; source buffers and growth copies were released in k21 | cmp/base.talma readAllGo and k21 mlFreeSourceBuffers | source buffers and growth copies were released in k21, but the 19 live readAllGo result tuples remain under a raw owner contract not yet defined |
| other_raw | 27980 | 734544 | 1.1332% blocks / 0.9011% bytes | raw malloc arrays, records, buffers, and explicit unknown bucket | (f) process-lifetime raw owner contract not yet defined | emit, rc, elab, unroll, types, and data raw allocations | raw malloc arrays or records have no typed walker or process-lifetime owner contract |

Family block sums and byte sums equal the caller-symbol totals 2469148 blocks and 81516384 bytes. Every family has at least one caller row and a nonempty owner, disposition, and trigger.

## ADT walker and root-drop readiness

### Data-type walker table

The generated `talmaDrop<T>` walkers exist for all 11 declared data types; `data.talma` `synthDropWalker` and `appendDropWalkers` emit the walker per distinct parent type, `synthVariantDropChain` emits nested `talmaDrop<FT>` calls only for fields whose declared type name is heap by `isHeapTypeName` (`names.talma:93-100`), and raw `i64`/`ptr`/`i8`/`i32`/`noreturn` fields are skipped. Walker existence is static in `current/frozen.clif`; the reference count is the number of `fnN = %talmaDropT$$cmp_2ftypes$$<type>` signature references in that file. Live blocks and bytes are the constructor rows for that type from the fresh report.

| type | live blocks | live bytes | walker | walker references | typed fields traversed | raw i64 fields not traversed | blocker | disposition |
|---|---:|---:|---|---:|---|---|---|---|
| Token | 96865 | 3894064 | present | 3 | none | all fields: line, col, value, ptr, len | blocked by shared/borrowed aliases | (e) blocked by shared/borrowed aliases |
| Surface | 127128 | 6069656 | present | 3 | none | all fields: line, col, value, ptr, len, items, count | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| Term | 63358 | 2596488 | present | 28 | TLet val/body, TIf cond/th/el, TSwitch scr/def, TGetField tup, TCallIndirect callee, TTailCallIndirect callee, TLambda ret/body | np/nl slices, args/n, cases/n, els/n, idx, params, captures, line/col, selfNp/selfNl, value | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| FnSig | 1231 | 49240 | present | 14 | ret Type, conv CallConv | params i64 list | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| FnEntry | 1229 | 58992 | present | 0 | sig FnSig | np, nl, isExtern | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| DataEntry | 728 | 40768 | present | 0 | none | np, nl, bp, bl, isExtern | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| DefnEntry | 6097 | 536536 | present | 0 | body Term | np, nl, line, col, captures, takesClosure, selfNp, selfNl | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| Program | 5 | 200 | present | 0 | none | fns, data, defns raw i64 list handles | blocked by raw-list traversal | (c) blocked by raw-list traversal |
| Type | 39480 | 954128 | present | 13 | Prim.kind CoreType, FnType.ret Type, FnType.conv CallConv | DataType.np/nl, FnType.params/nParams | blocked by shared/borrowed aliases | (e) blocked by shared/borrowed aliases |
| CoreType | 38664 | 618624 | present | 2 | none | none (nullary variants) | blocked by shared/borrowed aliases | (e) blocked by shared/borrowed aliases |
| CallConv | 2454 | 39264 | present | 15 | none | none (nullary variants) | blocked by shared/borrowed aliases | (e) blocked by shared/borrowed aliases |

The 11 data types together account for 377239 live blocks and 14857960 live bytes. The walker bodies are generated to decrement the refcount, switch on the constructor tag, call `talmaDrop<FT>` on heap-typed fields only, and free the cell with `talmaFree`; no compiler path invokes a walker on a compiler root at process exit. `FnEntry`, `DataEntry`, `DefnEntry`, and `Program` walkers exist but have 0 signature references in `current/frozen.clif`; `Token` has 3, `Surface` 3, `Term` 28, `FnSig` 14, `Type` 13, `CoreType` 2, and `CallConv` 15, summing to 78 references. Static presence of a walker is not a root-drop safety argument: the raw fields and aliases below are outside the walker path.

### Main root bindings

Roots in `current/src/compiler.talma` `main` from `mlLoadProgram` through emit. The table lists each let-bound handle or value, its kind, owner path, aliases, whether a typed walker or raw list reaches it, and whether later stages read it. `forms` appears twice because the source shadows the initial loader list with the post-`appendDropWalkers` list.

| binding | type or handle kind | owner | aliases | typed or raw reachability | later-stage reads |
|---|---|---|---|---|---|
| `forms (mlLoadProgram)` | raw i64 list handle of Surface roots | loader mlLoadProgram / parseUnit | shares Surface cells with forms0/formsL/formsP0..formsF and nested SList items | raw list only; no typed root walker | read by expandDataDecls and lowerStringLits through the let chain |
| `tgtP` | raw i64 target pointer slice | loader mlLoadProgram from argv | none (CLI target slice) | neither; scalar slice into argv | read by emitTargetMarker |
| `tgtL` | raw i64 target length | loader mlLoadProgram from argv | none (CLI target length) | neither; scalar | read by emitTargetMarker |
| `srcs` | raw i64 list handle of source buffer base pointers | loader mlLoadProgram (mlCtx field 96) | source buffers also pointed to by Surface/Token/vEntry raw ptr/len slices | raw list only; freed by mlFreeSourceBuffers | read by mlFreeSourceBuffers after emit |
| `depth` | scalar i64 | src/compiler.talma main literal 42 | none | neither | captured by sumAcc closure |
| `_c2Sum` | scalar i64 result | src/compiler.talma main applyI64Fn | none | neither | discarded after closure test |
| `forms0` | raw i64 list handle of Surface forms after data expansion | expandDataDecls | shares Surface cells with forms and later formsL/formsP lists | raw list only | read by lowerStringLits |
| `vt` | raw i64 list handle of raw vEntry 56-byte malloc records | expandDataDecls (listNew 16) | vEntry records hold raw slices and raw fields list; list backing/state in raw_buf_list | raw list only; vEntry records are family vt_tables | read by monoForms, appendDropWalkers, elaborate, unrollDefns, captureRewriteDefns, inlineLeafCalls, liftLambdas, typeCheck, cwMake path, emitProgram |
| `formsL` | raw i64 list handle of Surface forms after literal lowering | lowerStringLits | shares Surface cells with forms0 and later formsP lists | raw list only | read by formsUse* predicates and injectRcPrelude |
| `litUsed` | scalar i64 flag | lowerStringLits | none | neither | read by uses computation |
| `usesView` | scalar i64 predicate | formsUseView | none | neither | read by view prelude branch |
| `usesS3` | scalar i64 predicate | formsUseS3 | none | neither | read by utf8/fmt prelude branches |
| `usesFmt` | scalar i64 predicate | formsUseFmt | none | neither | read by fmt/utf8 prelude branches |
| `uses` | scalar i64 flag | main | none | neither | read by str prelude branch |
| `formsP0` | raw i64 list handle of Surface forms after Rc prelude injection | injectRcPrelude | shares Surface cells with formsL and later lists | raw list only | read by injectStrPrelude |
| `formsP` | raw i64 list handle after optional str prelude | main | shares Surface cells with formsP0 and later lists | raw list only | read by view/utf8/fmt prelude chain |
| `formsV` | raw i64 list handle after optional view prelude | main | shares Surface cells with formsP and later lists | raw list only | read by utf8 prelude chain |
| `formsU` | raw i64 list handle after optional utf8 prelude | main | shares Surface cells with formsV and later lists | raw list only | read by fmt/utf8 prelude chain |
| `formsUF` | raw i64 list handle after optional fmt utf8 prelude | main | shares Surface cells with formsU and later lists | raw list only | read by fmt prelude chain |
| `formsF` | raw i64 list handle after optional fmt prelude | main | shares Surface cells with formsUF and later lists | raw list only | read by appendDropWalkers |
| `forms (appendDropWalkers)` | raw i64 list handle of Surface forms with 11 walker defns appended | appendDropWalkers | shares Surface cells with earlier lists and owns new synthesized Surface walker forms | raw list only | read by elaborate |
| `u0e` | Program ADT handle (headered cell; fields fns/data/defns raw i64 list handles) | elaborate | shares FnEntry/DataEntry/DefnEntry cells and raw lists with later Program stages | typed Program cell; fields not traversed by walker | read by unrollDefns |
| `u0` | Program ADT handle | unrollDefns | new Program cell with shared fns/data lists and new or shared defn list/entries | typed Program cell; fields not traversed | read by captureRewriteDefns |
| `uA` | Program ADT handle | captureRewriteDefns | new Program cell and new defn entries; shares fns/data lists and Terms where pass copies | typed Program cell; fields not traversed | read by inlineLeafCalls |
| `uI` | Program ADT handle | inlineLeafCalls | new Program cell with rewritten defn list; shares fns/data lists and unchanged Terms | typed Program cell; fields not traversed | read by liftLambdas |
| `u1` | Program ADT handle | liftLambdas | new Program cell with lifted entries appended; shares fns/data lists and Terms | typed Program cell; fields not traversed | read by typeCheck |
| `u` | Program ADT handle | typeCheck | returns program unchanged on success; shares defn entries with u1 | typed Program cell; fields not traversed | read by emitProgram |
| `out0` | raw i64 buffer state cell from bufNew 4096 | main (base bufNew) | output buffer handle also held in cw tuples via cwBuf | raw buffer list family; no typed walker | written by emitter through cwM/cwf |
| `cw0` | raw tuple (nv, nb, conv, buf) | emit cwMake | shares out0 buffer handle and CallConv value | raw tuple scratch only | read by emitTargetMarker/emitProgram |
| `cwM` | raw tuple code-writer state | emitTargetMarker or cw0 | shares out0 buffer handle and conv | raw tuple scratch only | read by emitProgram |
| `cwf` | raw tuple code-writer state returned by emitProgram | emitProgram | shares out0 buffer handle and conv | raw tuple scratch only | read by cwBuf for terminal write |
| `buf` | raw i64 buffer state handle alias from cwBuf cwf | main via cwBuf | alias of out0 buffer state cell and backing | raw buffer list family; released once by mlFreeOutputBuffer | read by write and mlFreeOutputBuffer |
| `_ (write result)` | scalar i64 | main write | none | neither | discarded |
| `_ (mlFreeOutputBuffer)` | scalar i64 result | mlFreeOutputBuffer | frees buf backing and state cell | raw released output buffer | discarded |
| `_ (mlFreeSourceBuffers)` | scalar i64 result | mlFreeSourceBuffers | frees srcs buffer pointers, backing, and state cell | raw released source buffers | discarded; Surface/vEntry slices remain in dead live cells but are not read after this point |

All Program stages share raw `fns`/`data` lists and parts of the defn lists; the six binding occurrences `u0e`,`u0`,`uA`,`uI`,`u1`,`u` cover five distinct Program cells (`u` aliases `u1`), and their list backings remain live until process exit because `Program` has no typed walker invocation and no process-exit lease or owner registry is implemented. `mlFreeSourceBuffers` frees `srcs` after emit, so any later read of a Surface/Token/vEntry raw pointer slice would be a use-after-free; the current post-free path performs only the two frees and returns 0.

### Shared and borrowed reference hazards

Raw-i64 fields and lists that hold ADT pointers without a typed walker path:

- `Program.fns`, `Program.data`, and `Program.defns` are raw `i64` list handles (`types.talma` `(data Program ...)`); `talmaDropProgram` visits no fields. The lists hold `FnEntry`, `DataEntry`, and `DefnEntry` pointers.
- `FnSig.params` is a raw `i64` list of `Param` tuples (`types.talma` `(data FnSig ...)`); `Param` is a raw 3-tuple from `param` / `pNp` / `pNl` / `pTy` and stores a Type pointer in raw slot 2 without a refcount header.
- `DefnEntry.captures` is a raw `i64` list of capture 3-tuples (`types.talma` `(data DefnEntry ...)`); `DefnEntry.body` is typed `Term` and traversed by `talmaDropDefnEntry`, while `captures` is not traversed.
- `Term` raw fields and lists: `TLitInt.value`; `TVar.np/nl`; `TLet.np/nl`; `TCall`/`TTailCall` `np,nl,args,n`; `TSwitch.cases,n`; `TTuple.els,n`; `TGetField.idx`; `TAddrOf.np/nl`; `TBuiltin` `np,nl,args,n`; `TFnRef.np/nl`; `TCallIndirect.args,n`; `TTailCallIndirect.args,n`; `TLambda` `np,nl,line,col,params,captures,selfNp,selfNl` (`types.talma` `(data Term ...)`). `args`, `cases`, `els`, `params`, and `captures` are raw list handles whose elements are Term, caseCell, Param, or Type pointers. `talmaDropTerm` traverses only the typed fields `TLet.val/body`, `TIf.cond/th/el`, `TSwitch.scr/def`, `TGetField.tup`, `TCallIndirect.callee`, `TTailCallIndirect.callee`, `TLambda.ret/body`.
- `Surface.SList.items` and `SList.count` are raw `i64` values (`types.talma` `(data Surface ...)`); `items` is a raw list handle to child Surface cells, so `talmaDropSurface` visits no fields and cannot reach the tree.
- `Token` fields `line,col,value,ptr,len` are all raw `i64` (`types.talma` `(data Token ...)`); the token list from `parseUnit` is a raw base list and `tokAt` borrows a token with an inline refcount bump (`parser.talma:41-47`).
- `Type.DataType.np/nl`, `FnType.params`, and `FnType.nParams` are raw `i64` (`types.talma` `(data Type ...)`); `FnType.params` is a raw `malloc` array of Type pointers from `fnSigToFnType` (`types.talma` `fnSigToFnType`), and `talmaDropType` traverses `Prim.kind`, `FnType.ret`, and `FnType.conv` only.
- `tEnvExtend` stores `(tuple parent np nl ty)` with the Type pointer in raw tuple slot 3 (`types.talma` `tEnvExtend`); `tEnvFind` reads it back through `getField`, with no refcount inc or typed walker path.
- `vEntry` raw 56-byte records hold raw slices `vNp/vNl`, tag, arity, `tNp/tNl`, and raw `fields` list handle (`types.talma` `vEntry` and `expandVariant` / `collectVariantFields`); `fields` is a flat list of Surface SIdent cells shared with the Surface tree.
- `loader.talma` module/context records `mlModNew` (15 words), `mlCtxNew` (13 words), `mlEntryNew` (10 words), and loader lists hold raw forms, source pointers, import/export name lists, and raw slices (`loader.talma:23-78`, `mlCtxNew`, `mlEntryNew`); they are family `loader_records` with no typed walker.
- `borrowSigEntry` stores a raw mask pointer `maskPtr`, `buildBorrowSigsZero` allocates masks, and `sortBorrowSigs` allocates a raw pointer array (`borrow.talma:80`, `322-337`, `436-448`); family `borrow_reuse_tables` with no typed walker.

Typed helper parameter sites and RC/borrow mechanisms with source references:

- `isHeapTypeName` (`names.talma:93-100`) treats only declared type names `i8`, `i32`, `i64`, `ptr`, and `noreturn` as non-heap; data fields typed as a declared type name are heap and get accessor incs and walker child drops.
- Accessor inc synthesis (`data.talma:161-188`) wraps a heap-typed accessor body in `(talmaIncRc (getField v slot))`; constructor bodies (`data.talma:76-99`) emit `(tuple (tagV) fields...)` and the emitter writes `rc=1` in the ObjectHeader (`emit.talma:1211-1228`, `emitHeaderStores`).
- `buildDropCall` (`rc.talma:353-372`) selects `talmaDropClosure` for `FnType`, `talmaDropString`/`talmaDropStringView` for primitive `String`/`StringView`, and `talmaDrop<TypeName>` for `DataType`; it allocates a raw 8-byte arg buffer with `malloc` (family `other_raw`).
- `incIfBorrow` (`rc.talma:868-875`) wraps only a heap-typed `TVar` in a generated `(talmaIncRc var)` call, allocating a raw 8-byte arg buffer.
- `wrapScopeEndDrop` (`rc.talma:853-859`) emits `(let __t-drop body (let _ (talmaDrop<Type> (tVar np nl)) (tVar __t-drop)))`; `crwTerm` TLet arm (`rc.talma:1042-1117`) calls `incIfBorrow` and then `wrapScopeEndDrop` or `placeDeadDropPT`.
- `placeDeadDrop` (`rc.talma:722-756`) and `placeDeadDropPT` (`rc.talma:673-709`) place drops only at dead paths; `placeDeadDropPT` stops at `paramEscapesFix` transfer steps to avoid double-free, and `placeDeadDrop` recurses through `TLet`, `TIf`, and `TSwitch`.
- `paramDropOwned` (`rc.talma:309-340`) drops only owned tracked params (`tyIsDropTracked` and `calleeParamEscapes == 1`), excludes borrow-classified params (`calleeParamEscapes == 0`), calls `tailMoveParam` for self tail-call transfers, and then calls `placeDeadDrop`.
- `crwTermArgs` (`rc.talma:1250-1293`) applies `incIfBorrow` to call arguments based on callee borrow signatures and `tyIsDropTracked`; `crwTerm` call arms (`rc.talma:1125-1145`) pass the callee escape mask.
- `tokAt` (`parser.talma:41-47`) performs an inline refcount increment at `p-16` and returns the borrowed token; callers `parseExpr`, `parseListGo`, `parseByteListGo`, and `parseUnitGo` (`parser.talma:64-148`) bind the token and rely on generated `talmaIncRc`/`talmaDropToken` paths.

Aliases that make dropping one node without the others unsafe:

- Surface cells are shared across the initial `forms` list, later `forms0`/`formsL`/`formsP0`/`formsP`/`formsV`/`formsU`/`formsUF`/`formsF`/final `forms` lists, and nested `SList.items` raw lists. Dropping a Surface root without the owning list and all list aliases frees a cell still referenced by an older raw list; dropping from one alias while another alias retains the cell can double-free.
- Token cells are owned by the raw token list `toks` and borrowed by `tokAt` with an inline increment, while parser functions also carry generated `talmaIncRc` and `talmaDropToken` calls. A later stage or raw token list can still hold a token cell whose alias was dropped; dropping the list without clearing its elements or dropping a borrowed alias without the caller inc frees a live cell.
- Term cells are shared across `DefnEntry.body`, `TLambda.captures` and `params` raw lists, `caseCell` raw lists, and successive Program stages from `elaborate` through `unrollDefns`, `captureRewriteDefns`, `inlineLeafCalls`, `liftLambdas`, and `typeCheck`. `transmuteBody` in `reuse.talma` overwrites a consume-transfer cell in place and returns the same cell, so two program stages can alias the same Term cell. Dropping one Program root walker would traverse shared Terms and free cells still referenced by the older Program root, raw arg/case lists, or transmuted alias; it can also double-free a shared child.
- Type and CoreType cells are stored in raw `tEnv` tuples, raw `Param` tuples, `FnSig.ret`, `FnType.ret`, `FnType.params` raw arrays, and `DefnEntry`/`Term` typed fields without matching increments along every raw path. Dropping one typed `ret Type` path frees a Type cell still referenced by an env tuple, a param tuple, or a second signature.
- Program cells and entry lists are shared across `u0e`,`u0`,`uA`,`uI`,`u1`,`u`: each new `Program` cell keeps the old `fns` and `data` raw lists and old defn entries remain live through earlier bindings. `Program` walkers do not traverse `fns/data/defns`; dropping one Program root would leave raw list and entry aliases in older roots, while walking shared entries or Terms twice would double-free.
- `vt` entries hold raw slices into the source buffers and `fields` lists of Surface nodes shared with the Surface tree; every pipeline stage and the emit context reads `vt`. Freeing one `vEntry` while another stage or emit context reads it is a use-after-free; freeing its `fields` list or Surface children would corrupt the Surface tree.
- `cw0`, `cwM`, `cwf`, and `buf` share the single output buffer handle `out0`; `mlFreeOutputBuffer` frees `buf` backing and state once, leaving the `cwf` tuple with a dangling `cwBuf` field. Dropping a `cw` tuple alias as if it owned the buffer would double-free the output buffer.
- `srcs` source buffers are freed by `mlFreeSourceBuffers` after emit while Surface, Token, and `vEntry` cells still contain raw `ptr`/`len` slices into those buffers. A later traversal that dereferences those slices after `mlFreeSourceBuffers` would read freed memory.

### Static RC evidence

Static scan of `current/frozen.clif` (derived counts, not runtime measurements):

```sh
python3 - <<'PY'
import re
s = open('current/frozen.clif').read()
print('talmaDropT_defs', len(re.findall(r'(?m)^function %talmaDropT', s)))
print('talmaDropT_refs', len(re.findall(r'= %talmaDropT', s)))
print('talmaIncRc_refs', len(re.findall(r'= %talmaIncRc ', s)))
from collections import Counter
print('per_type', sorted(Counter(re.findall(r'= %talmaDropT\$\$cmp_2ftypes\$\$(\w+) ', s)).items()))
PY
```

Exact counts: 11 `talmaDropT` walker definitions, 78 walker function-signature references, and 153 `talmaIncRc` function-signature references in `current/frozen.clif`. Per-type walker references: Token 3, Surface 3, Term 28, FnSig 14, FnEntry 0, DataEntry 0, DefnEntry 0, Program 0, Type 13, CoreType 2, CallConv 15. The 78 signature references sum from those per-type counts.

Per-parser-function `tokAt` caller static counts from the same file (`%talmaIncRc` signature references, `%talmaDropT$$cmp_2ftypes$$Token` signature references, call sites to those functions, and the callee inline bump):

| function | `%talmaIncRc` signature refs | Token drop walker signature refs | inc call sites | Token drop call sites | tokAt inline bump in callee | inc mechanisms including inline bump |
|---|---:|---:|---:|---:|---:|---:|
| `D$$cmp_2fparser$$tokAt` | 0 | 0 | 0 | 0 | 1 | 1 |
| `D$$cmp_2fparser$$parseUnitGo` | 1 | 0 | 1 | 0 | 1 | 2 |
| `D$$cmp_2fparser$$parseExpr` | 1 | 1 | 1 | 9 | 1 | 2 |
| `D$$cmp_2fparser$$parseListGo` | 1 | 1 | 1 | 4 | 1 | 2 |
| `D$$cmp_2fparser$$parseByteListGo` | 1 | 1 | 1 | 5 | 1 | 2 |

The four `tokAt` callers each have one `%talmaIncRc` signature reference and one inline bump in the callee, giving two increment mechanisms per caller; `parseExpr`, `parseListGo`, and `parseByteListGo` each also have one Token drop walker signature reference (call sites 9, 4, and 5), while `parseUnitGo` has no Token drop walker reference and no drop call site. `tokAt` itself has the inline bump and no `%talmaIncRc` or drop write reference. These are static counts; runtime heap totals and walker invocation are not measured by this scan.

### Family dispositions

| family | disposition | blocker or proof obligation | evidence |
|---|---|---|---|
| adt_token | (e) blocked by shared/borrowed aliases | token list ownership and tokAt borrow inc/drop accounting must be closed before any token cell drop | token list owners loader/parser; parser statistics above; Token walker refs 3 |
| adt_surface | (c) blocked by raw-list traversal | SList items/count raw list and source slices need a bounded list traversal and owner contract | Surface fields in types.talma; Surface walker traverses no fields |
| adt_term | (c) blocked by raw-list traversal | args/cases/els/params/captures raw lists and reuse/transmute aliases need a complete owner/increment proof | Term fields in types.talma; Term walker refs 28; reuse/transmute sites in reuse.talma |
| adt_type_core_callconv | (e) blocked by shared/borrowed aliases | structurally shared Type cells in raw env/param/FnType arrays need alias accounting | Type tags in types.talma; tEnvExtend/param/fnSigToFnType raw storage |
| adt_entries_program | (c) blocked by raw-list traversal | Program fns/data/defns, FnSig params, and DefnEntry captures need list owners and root traversal | Program/DefnEntry/FnSig declarations; entry walker refs 0/0/0/0 |
| raw_buf_list | (f) process-lifetime raw owner contract not yet defined | final backing/state cells need a process-lifetime owner and release boundary; k20/k21 released old backing and source/output buffers | current/OWNERSHIP_RELEASE.md k20/k21 evidence; base.talma buf/list functions |
| raw_tuple_scratch | (f) process-lifetime raw owner contract not yet defined | headerless tuples have no rc header or walker; a raw owner must identify live tuple ranges and aliases | caller table raw_tuple_scratch rows; tuple lowering in emitter |
| borrow_reuse_tables | (f) process-lifetime raw owner contract not yet defined | borrow mask/entry/sort arrays need a pass-lifetime owner and release point after crwTerm | borrow.talma borrowSigEntry/buildBorrowSigsZero/sortBorrowSigs |
| loader_records | (f) process-lifetime raw owner contract not yet defined | loader module/context/entry records need a loader owner contract distinct from source buffer release | loader.talma mlAlloc/mlModNew/mlCtxNew/mlEntryNew |
| vt_tables | (b) candidate for next bounded drop with proof-obligation checklist | free vEntry records only after emit, never free fields lists or Surface children; checklist in next-rung proposal | types.talma vEntry; main vt root; 55 blocks / 3080 bytes |
| source_output_released | (f) residual live result tuples under a raw owner contract; source buffers and growth copies were released in k21 | source buffers/growth copies were released in k21; the 19 live readAllGo result tuples need a raw owner contract | base.talma readAllGo; loader.talma mlFreeSourceBuffers; k21 evidence |
| other_raw | (f) process-lifetime raw owner contract not yet defined | raw malloc arrays/records need per-pass owners; unknown bucket is zero | direct malloc rows in other_raw; interposer unknown row 0/0 |

No family is called provably drop-safe in this tier. Evidence marked derived or static is labeled above; the runtime heap totals are measured by the interposer report under the stated conditions.

## Next-rung proposal

The smallest candidate family whose proof obligations can be bounded first is `vt_tables`: 55 live blocks and 3080 live bytes in one caller row `D$$cmp_2ftypes$$vEntry` (raw 56-byte `vEntry` records held by the `vt` raw list). `source_output_released` has source buffers and growth copies released in k20/k21/k22, while its 19 residual live result tuples remain unreleased under the raw owner contract; it is not a new candidate. The expected release bound is at most 55 blocks and at most 3080 requested bytes from `vEntry` cells; the `vt` list backing and state cell are family `raw_buf_list` and are excluded from this bound. No release implementation is written in this tier.

Required source files and changes for a later tier: `current/lib/cmp/types.talma` adds a raw `free` extern and an exported `freeVtEntries` helper that walks the `vt` list and frees each `vEntry` cell once without touching `veFields` lists or slices; `current/src/compiler.talma` calls that helper in `main` after `emitProgram` and the terminal write, before or after `mlFreeSourceBuffers` only after the no-later-read proof, without changing the emitted CLIF. Expected allowed files for the later tier are `current/lib/cmp/types.talma` and `current/src/compiler.talma` plus its record and test files; any other compiler-source change halts that tier.

Ownership and RC proof obligations for `vt_tables`: (1) enumerate every read of `vt` after `emitProgram` and prove the returned `cwf` and terminal write do not read `vt`; (2) prove the `vt` list contains each `vEntry` pointer exactly once and free each cell once; (3) prove no persistent pointer to a `vEntry` escapes into `Program`, `Term`, `FnType`, `cwf`, or any later-used tuple (audit every `vtFind`/`vtFindByTag`/`vtFindParent` result); (4) never free `vEntry.fields`, Surface children, or source slices, and never dereference a slice during free; (5) `vEntry` is a raw `malloc` record, not an A4 header cell, so the free uses the raw base pointer and does not call `talmaIncRc`/`talmaDecRc`/`talmaDropT`; (6) the `vt` list backing/state remains owned by `raw_buf_list` and is not freed by this slice; (7) `mlFreeSourceBuffers` ordering must not create a use-after-free on any slice accessed by the free walk.

Required instruments for that later tier: libc `malloc`/`free` interposer self-compile heap attribution before and after with expected live block/byte drop at or below 55 blocks and 3080 bytes; poison and dec-below-zero arms on inherited RC fixtures to show no RC regression; Valgrind `--leak-check=no` on the compiler self-compile expecting the child `0 errors from 0 contexts` pin; fixed-input multi-compile series with output equality, zero invalid/double free, and `OUTCOME T-C3=not met`; a fault compiler that double-frees a `vEntry` or frees before emit (expect interposer double-free/invalid-free or Valgrind invalid-read failure); a fault compiler that removes the free (expect release assertion failure and unchanged live total); and the full inherited gate arms. Halt conditions: any compiler-source change outside the allowed files, any seed change or fixed-point failure, a live reduction outside the bound, any post-free `vt` read, any Valgrind invalid access, any lost inherited pin or fault arm, or any positive `T-C3` met claim. `T-C3` remains not met and no target is marked met.

## Instrument limits and falsifier

The interposer observes libc `malloc`/`free` only; it cannot see non-libc storage, `mmap`, `calloc`, `realloc`, overreads, or unusable allocator padding. Caller symbols use return-address resolution (`ELF` symbol lookup); requested bytes are not allocator usable sizes. Peak RSS is not attributed by phase by this instrument. The compiler heap report uses a fixed 33-character scratch root, host `hakim-linux`, single host and session, and no Valgrind; Valgrind `--leak-check=no` cannot assert leak cleanliness, Valgrind deduplicates stack contexts, and context/error counts depend on source text size and traversal path. The static CLIF scan counts textual function definitions and signature references, not runtime invocation counts, and the heap-attribute classification does not prove ownership or absence of use-after-free.

Falsifier for this classification: any caller-symbol row, block/byte value, or size-class row that differs from the fresh heap report; a missing or duplicate symbol row; a family sum differing from 2469148 blocks or 81516384 bytes; an unclassified or empty family; a non-zero unknown bucket; a static RC or ownership claim without cited source/CLIF evidence or a stated falsifier; or any family called provably drop-safe without a complete argument and matching evidence. The checker `current/test/k23_heap_classification.py --report <heap report>` rejects those cases with `K23 HEAP CLASSIFICATION FAIL`.

## talma_k24 vt_tables release

`talma_k24` rotates `talma_k23` into retained `tiers/talma_k23/` (78 files,
copy identity 78/78, 78 pinned sha256 rows; 77 retained tiers), keeps 80 files
in `current/`, and changes exactly 2 compiler-source files versus
`tiers/talma_k23/`: `current/lib/cmp/types.talma` (sha256
`1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16`) adds the
raw `free` extern and `freeVtEntries`, and `current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) calls
`freeVtEntries vt` after the terminal write; the other 17
`current/lib/cmp/*.talma` modules are unchanged. `current/frozen.clif` is
1358090 bytes sha256
`7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`.

The k23 tables and baseline totals above remain the k23 record:
`malloc=2478444 free=9296 live=2469148 requested_bytes=89205616
freed_requested_bytes=7689232 live_requested_bytes=81516384`, 69 size classes,
168 caller symbols, and `D$$cmp_2ftypes$$vEntry 55 3080`. The k24 child
self-compile heap attribution is `malloc=2480936 free=9354 live=2471582
requested_bytes=89288864 freed_requested_bytes=7692632
live_requested_bytes=81596232`, 69 size classes, 167 caller symbols,
`unknown_blocks=0 unknown_bytes=0`, `t_c3_required_frees=2470582`, and
`t_c4_infeasible=ok`. The `D$$cmp_2ftypes$$vEntry` row moves from 55 blocks /
3080 bytes to 0 blocks / 0 bytes; no other caller row loses blocks.

Cross-pair isolation on identical source: child k24 runtime on retained k23
source reports `malloc=2478444 free=9351 live=2469093 requested_bytes=89205616
freed_requested_bytes=7692312 live_requested_bytes=81513304` with 0/0 `vEntry`;
parent k23 runtime on current k24 source reports `malloc=2480936 free=9299
live=2471637 requested_bytes=89288864 freed_requested_bytes=7689552
live_requested_bytes=81599312` with `vEntry` 55/3080. The isolated release is 55
blocks / 3080 bytes inside the at-most bound (measured by
`current/test/k24_release.py`), parent release assertion fails
before-failing (vEntry 55/3080, release 0/0), and child release assertion passes
after-passing (vEntry 0/0, release 55/3080).

Fault isolation: the removed-free fault keeps `vEntry 55 3080` (release delta
0/0, assertion failed as expected); the double-free fault fails heap
attribution on `free(): double free detected` and Valgrind `--leak-check=no`
reports 55 errors from 1 contexts; the free-before-emit fault reports 31684
errors from 4 contexts under Valgrind. Child self-compile and fixed-input
Valgrind report `0 errors from 0 contexts`; the k14 probe parent pin remains
`21 errors from 5 contexts`; the k22 reverted-fix comparison remains `30811
errors from 52 contexts`. Leak checking is disabled and no leak-clean claim is
made; the libc interposer sees only libc `malloc`/`free` and requested bytes
and cannot separate escaping from non-escaping raw handles.

Updated `vt_tables` disposition: the raw `vEntry` records are released once
after the terminal write; the `vt` list backing block and state cell remain
unreleased in family `raw_buf_list`. candidate 2 slice 2
(`non-escaping transient builders` and escape analysis) is explicitly deferred
in `current/OWNERSHIP_RELEASE.md` with owner, trigger, and remaining-debt note;
candidate 2 is not closed, and candidate 3 root-drop implementation has not
started. `OUTCOME T-C3=not met` remains and no target is marked met.

## talma_k25 borrow-signature release

`talma_k25` rotates `talma_k24` into retained `tiers/talma_k24/` (80 files,
copy identity 80/80, 80 pinned sha256 rows; 78 retained tiers), keeps 82 files
in `current/`, and makes 2 changed compiler-source files versus
`tiers/talma_k24/`: `current/lib/cmp/borrow.talma` (sha256
`819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) adds the
raw `free` extern, exports `freeBorrowSigs`, adds `freeBorrowSigs` and
`freeBorrowSigsGo`, and frees the `arr` sort pointer array in `sortBorrowSigs`;
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) calls
`freeBorrowSigs borrows` in `captureRewriteDefns` after `crwDefns` returns and
before the program returns. The other 16 `current/lib/cmp/*.talma` modules and
`current/src/compiler.talma` are unchanged from `tiers/talma_k24/`.
`current/frozen.clif` is 1359508 bytes sha256
`a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`.

The k23 caller, family, and size-class tables above remain the k23 historical
record unchanged: `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616
freed_requested_bytes=7689232 live_requested_bytes=81516384`, 69 size classes,
168 caller symbols, and `D$$cmp_2ftypes$$vEntry 55 3080`. The k24 section above
remains unchanged as the k24 record. For k25, parent k24 self-compile heap
attribution is `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864
freed_requested_bytes=7692632 live_requested_bytes=81596232` with rows
`borrowSigEntry` 1221/39072, `buildBorrowSigsZero` 1131/30184, and
`sortBorrowSigs` 1/9768. Child k25 self-compile heap attribution is
`malloc=2484236 free=11714 live=2472522 requested_bytes=89395592
freed_requested_bytes=7771896 live_requested_bytes=81623696` with 69 size
classes, 164 caller symbols, `unknown_blocks=0 unknown_bytes=0`, and
`t_c3_required_frees=2471522`.

The three caller rows move to 0 blocks / 0 bytes: `borrowSigEntry`,
`buildBorrowSigsZero`, and `sortBorrowSigs` all report 0 blocks / 0 bytes, and
family `borrow_reuse_tables` moves from 2353/79024 to 0 blocks / 0 bytes.
Cross-pair x1 reports `malloc=2480936 free=11707 live=2469229
requested_bytes=89288864 freed_requested_bytes=7771656
live_requested_bytes=81517208` with zero borrow rows; cross-pair x2 reports
`malloc=2484236 free=9357 live=2474879 requested_bytes=89395592
freed_requested_bytes=7692760 live_requested_bytes=81702832` with rows
`borrowSigEntry` 1223/39136, `buildBorrowSigsZero` 1133/30216, and
`sortBorrowSigs` 1/9784. The isolated current-source release is 2357/79136 and
the isolated good-versus-fault moved-release delta is 2356/69352; these k25
figures are measured by current/test/k25_release.py and current/test/k25_release_policy.py.

Remaining debt: the two `listNew` list backings in `buildBorrowSigsFix` and
`sortBorrowSigs` stay in family `raw_buf_list`; after the entry tuples are
freed those backings contain stale element pointers, and no code reads them.
Owner is the `raw_buf_list` process-lifetime owner contract; trigger is a later
raw-buffer/list owner tier. candidate 2 slice 2 (`non-escaping transient
builders` and escape analysis) remains explicitly deferred and is not closed;
candidate 3 root-drop implementation has not started. `OUTCOME T-C3=not met`
remains and no target is marked met.

## talma_k26 borrow-signature list release

`talma_k26` rotates `talma_k25` into retained `tiers/talma_k25/` (82 files,
copy identity 82/82, 82 pinned sha256 rows; 79 retained tiers), keeps 84 files
in `current/`, adds `current/test/k26_release.py` and
`current/test/k26_release_policy.py`, and changes exactly 1 changed
compiler-source file versus `tiers/talma_k25/`: `current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`). The other
16 `current/lib/cmp/*.talma` modules, `current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` are byte-identical to `tiers/talma_k25/`.
`current/frozen.clif` is 1359822 bytes sha256
`eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`.

The k23 caller, family, and size-class tables above remain the k23 historical
record unchanged. The k24 and k25 sections above remain unchanged as their
records. For k26, parent k25 self-compile heap attribution is
`malloc=2484236 free=11714 live=2472522 requested_bytes=89395592
freed_requested_bytes=7771896 live_requested_bytes=81623696` with caller rows
`listNew` 193455/5749512 and `listGrow` 7365/2074176. Child k26 self-compile
heap attribution is `malloc=2485215 free=11718 live=2473497
requested_bytes=89426544 freed_requested_bytes=7798112
live_requested_bytes=81628432` with 68 size classes, 164 caller symbols,
`unknown_blocks=0 unknown_bytes=0`, caller rows `listNew` 193544/5742432 and
`listGrow` 7364/2057792, and zero borrow rows. Cross-pair x1 reports
`malloc=2484236 free=11718 live=2472518 requested_bytes=89395592
freed_requested_bytes=7798112 live_requested_bytes=81597480` with rows `listNew`
193452/5739680 and `listGrow` 7364/2057792; cross-pair x2 reports
`malloc=2485215 free=11714 live=2473501 requested_bytes=89426544
freed_requested_bytes=7771896 live_requested_bytes=81654648` with rows
`listNew` 193547/5752264 and `listGrow` 7365/2074176. The isolated
parent-source release and current-source release are both 4/26216; the
good-versus-fault isolated deltas are 4/26216 removed all, 2/16408 removed
original, and 2/9808 removed returned.

The two borrow-signature `listNew` list backings and state cells no longer
carry stale element pointers; that closes the k25 `raw_buf_list` debt item for
those two lists only. The remaining `raw_buf_list` allocations, including
`bufNew`, `bufGrow`, other `listNew`/`listGrow` allocations, the `vt` list, the
`transmutes` list, and loader lists, stay open debt with owner the
`raw_buf_list` process-lifetime owner contract and trigger a later
raw-buffer/list owner tier. candidate 2 slice 2 (`non-escaping transient
builders` and escape analysis) remains explicitly deferred and is not closed;
candidate 3 root-drop implementation has not started. `OUTCOME T-C3=not met`
remains and no target is marked met.

## talma_k27 readAll tuple release

`talma_k27` rotates `talma_k26` into retained `tiers/talma_k26/` (84 files,
copy identity 84/84, 84 pinned sha256 rows; 80 retained tiers), keeps 86 files
in `current/`, adds `current/test/k27_release.py` and
`current/test/k27_release_policy.py`, and changes exactly 1 changed
compiler-source file versus `tiers/talma_k26/`: `current/lib/cmp/loader.talma`
(sha256 `23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`).
`current/lib/cmp/base.talma` (sha256
`bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) are
byte-identical to `tiers/talma_k26/`. `current/frozen.clif` is 1359982 bytes
sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`.

The k23 caller, family, and size-class tables above remain the k23 historical
record unchanged. The k24, k25, and k26 sections above remain unchanged as
their records. For k27, parent k26 self-compile heap attribution is
`malloc=2485215 free=11718 live=2473497 requested_bytes=89426544
freed_requested_bytes=7798112 live_requested_bytes=81628432` with row
`readAllGo` 19/304 (`D$$cmp_2fbase$$readAllGo`). Child k27 self-compile heap
attribution is `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584
freed_requested_bytes=7798448 live_requested_bytes=81672136` with 68 size
classes, 163 caller symbols, `unknown_blocks=0 unknown_bytes=0`, and `readAllGo`
row 0/0. Cross-pair x1 reports `malloc=2485215 free=11737 live=2473478
requested_bytes=89426544 freed_requested_bytes=7798416
live_requested_bytes=81628128` with row 0/0; cross-pair x2 reports
`malloc=2486446 free=11719 live=2474727 requested_bytes=89470584
freed_requested_bytes=7798144 live_requested_bytes=81672440` with row 19/304.
The isolated parent-source release and current-source release are both 19/304
(19 blocks / 304 bytes); isolated good-versus-fault deltas are 19/304 removed
all, 19/304 removed file, and 0/0 removed stdin. The k26 `source_output_released`
row `D$$cmp_2fbase$$readAllGo` (19 blocks / 304 bytes) moves to 0 blocks / 0
bytes and family `source_output_released` moves to 0 blocks / 0 bytes.

The remaining `raw_buf_list` allocations, `loader_records` including the
`mlTryReadZ` 3-tuples and loader module and context records, `transmutes` list
and `ctNameCell` tuples, `raw_tuple_scratch`, `other_raw`, residual source
buffer and other tuples, and all ADT families stay open debt with owner the
`raw_buf_list` process-lifetime owner contract and the relevant loader or
process-lifetime owner contract and trigger a later raw-buffer/list or loader
ownership tier; stale element pointers remain in the open `raw_buf_list`
allocations. candidate 2 slice 2 (`non-escaping transient builders` and escape
analysis) remains explicitly deferred and is not closed; candidate 3 root-drop
implementation has not started. `OUTCOME T-C3=not met` remains and no target is
marked met.

## talma_k28 mlTryReadZ tuple release

`talma_k28` rotates `talma_k27` into retained `tiers/talma_k27/` (86 files,
copy identity 86/86, 86 pinned sha256 rows; 81 retained tiers), keeps 88 files
in `current/`, adds `current/test/k28_release.py` and
`current/test/k28_release_policy.py`, and changes exactly 1 changed
compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma`
(sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`).
`current/lib/cmp/base.talma` (sha256
`bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain
byte-identical to retained `tiers/talma_k27/`; `current/frozen.clif` is 1360245
bytes sha256
`fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`. The k23
caller, family, and size-class tables and the k24 through k27 sections remain
unchanged. Parent k27 self-compile heap attribution totals are
`malloc=2486446 free=11738 live=2474708 requested_bytes=89470584
freed_requested_bytes=7798448 live_requested_bytes=81672136` with
`mlTryReadZ` row 37/888 and `mlLoadProgram` row 1/32; child k28 totals are
`malloc=2488148 free=11777 live=2476371 requested_bytes=89532712
freed_requested_bytes=7799496 live_requested_bytes=81733216` with `mlTryReadZ`
row 0/0 and `mlLoadProgram` row 1/32. Cross-pair x1 totals are
`malloc=2486446 free=11775 live=2474671 requested_bytes=89470584
freed_requested_bytes=7799336 live_requested_bytes=81671248` with row 0/0;
cross-pair x2 totals are `malloc=2488148 free=11740 live=2476408
requested_bytes=89532712 freed_requested_bytes=7798608
live_requested_bytes=81734104` with row 37/888. The `mlTryReadZ` row 37/888
moves to 0 blocks / 0 bytes with isolated good-versus-fault deltas 37/888
removed all, 19/456 removed success-path, and 18/432 removed failed-path; fixed
input releases 1/24 per cycle; `mlLoadProgram` 4-tuples remain 1/32 open debt.
Remaining open debt includes `mlLoadProgram` 4-tuples, `mlAlloc` records,
`mlPair` tuples, `mlLoadModule` return records, other `loader_records`, the rest
of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner
is the `raw_buf_list` process-lifetime owner contract and the relevant loader or
process-lifetime owner contract, and trigger is a later raw-buffer/list or
loader ownership tier; stale element pointers remain in the open `raw_buf_list`
allocations. The candidate 2 slice 2 deferral stays explicitly deferred and candidate 3
root-drop implementation has not started. `OUTCOME T-C3=not met`; no target is
marked met.

## talma_k30 mlLoadModule label-tuple release

`talma_k30` rotates `talma_k29` into retained `tiers/talma_k29/` (90 files,
copy identity 90/90, 90 pinned sha256 rows; 83 retained tiers), keeps 92 files
in `current/`, and changes 1 changed compiler-source file
`current/lib/cmp/loader.talma` (sha256
`b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`) among 19
compiler source files; `current/frozen.clif` is 1360269 bytes sha256
`0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`. The k23
caller, family, and size-class tables and the k24 through k29 sections remain
unchanged. Parent k29 self-compile heap totals are
`malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216`
with `mlLoadModule` row 19/304 and `mlLoadProgram` 1/32; child k30 totals are
`malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360`
with `mlLoadModule` row 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 totals are
`malloc=2488148 free=11796 live=2476352 requested_bytes=89532712 freed_requested_bytes=7799800 live_requested_bytes=81732912`
with row 0/0; cross-pair x2 totals are
`malloc=2489044 free=11777 live=2477267 requested_bytes=89567160 freed_requested_bytes=7799496 live_requested_bytes=81767664`
with row 19/304. The `mlLoadModule` label row 19/304 moves to 0 blocks / 0
bytes with isolated good-versus-fault deltas 19/304 removed all, 1/16 removed
direct-root only, and 18/288 removed searched/import only; fixed input
releases 1/16 per cycle. Remaining open debt includes `mlLoadProgram` 4-tuples
1/32, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, other
`loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`,
and all ADT families; owner is the `raw_buf_list` process-lifetime owner
contract and the relevant loader or process-lifetime owner contract, and
trigger is a later raw-buffer/list or loader ownership tier; stale element
pointers remain in the open `raw_buf_list` allocations. The candidate 2 slice 2
deferral (`non-escaping transient builders` and escape analysis) stays
explicitly deferred with rationale, owner, trigger, and remaining-debt note and
candidate 3 root-drop implementation has not started; no process-exit registry
or arena is introduced. `OUTCOME T-C3=not met`; no target is marked met.

## talma_k31 mlEncodeId result-tuple release

The `talma_k31` tier is the `mlEncodeId` result-tuple release tier. It rotates `talma_k30` into retained `tiers/talma_k30/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 84 retained tiers), keeps 94 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835`) frees the caller-owned raw 2-tuple `enc` at its single `mlLoadModule` call site; `current/frozen.clif` is 1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`; immediate-parent fixed point from `tiers/talma_k30/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358895 bytes sha256 `e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd`. Parent k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlEncodeId` row 19/304 and `mlLoadProgram` 1/32; child k31 totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlEncodeId` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2489044 free=11815 live=2477229 requested_bytes=89567160 freed_requested_bytes=7800104 live_requested_bytes=81767056` with row 0/0 and x2 `malloc=2489876 free=11796 live=2478080 requested_bytes=89598240 freed_requested_bytes=7799800 live_requested_bytes=81798440` with row 19/304. The `mlEncodeId` row 19 blocks / 304 bytes moves to 0 blocks / 0 bytes with isolated good-versus-fault delta 19/304 removed all; fixed input releases 1/16 per cycle. Remaining open debt includes `mlLoadProgram` 4-tuples 1/32, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, `mlFinishRoot`, `mlCollectDefnEntry`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. The candidate 2 slice 2 deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note and candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; no target is marked met.

## talma_k32 loader mangle result-tuple release

The `talma_k32` tier is the loader mangle result-tuple release tier. It rotates `talma_k31` into retained `tiers/talma_k31/` (94 files, copy identity 94/94, 94 pinned sha256 rows; the repository holds 85 retained tiers), keeps 96 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071`) frees the caller-owned raw 2-tuple returned by `mlMangleName` at its four loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, and `mlCollectDataVariants`, and frees the root-main raw 2-tuple at the same `mlCollectDefnEntry` binding; `current/frozen.clif` is 1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`; immediate-parent fixed point from `tiers/talma_k31/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359210 bytes sha256 `4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5`. Parent k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlMangleName` row 1402/22432, `mlCollectDefnEntry` row 1/16, and `mlLoadProgram` row 1/32; child k32 totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with `mlMangleName` row 0/0, `mlCollectDefnEntry` row 0/0, and `mlLoadProgram` row 1/32. Cross-pairs are x1 `malloc=2489876 free=13218 live=2476658 requested_bytes=89598240 freed_requested_bytes=7822552 live_requested_bytes=81775688` with rows 0/0 and x2 `malloc=2491833 free=11816 live=2480017 requested_bytes=89667112 freed_requested_bytes=7800136 live_requested_bytes=81866976` with rows 1402/22432 and 1/16. The `mlMangleName` row 1402 blocks / 22432 bytes and `mlCollectDefnEntry` row 1 block / 16 bytes move to 0 blocks / 0 bytes with isolated good-versus-fault deltas 1403/22448 removed all, 973/15568 removed_defn, 364/5824 removed_bytes, 11/176 removed_data_type, and 55/880 removed_variant; fixed input releases 22/352 per cycle. Remaining open debt includes `mlLoadProgram` 4-tuples 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. The candidate 2 slice 2 deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note and candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; no target is marked met.



## talma_k33 loader name-extractor result-tuple release

The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

`raw_buf_list` retains stale element pointers in the open process-lifetime allocations; owner is the `raw_buf_list` process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier.

## talma_k34 loader rewrite-parameter result-tuple release

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

## talma_k35 loader helper result-tuple release

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

`loader_records` open debt remains with `raw_buf_list` stale element pointers and owner the `raw_buf_list` process-lifetime owner contract.


## talma_k37 stored loader record tuple cell release

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; 90 retained tiers), keeps 83 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`) adds `mlFreeStoredCellsGo`, `mlFreeStoredCells`, `mlFreeModuleStoredCellsGo`, and `mlReleaseStoredRecords` and calls `mlReleaseStoredRecords ctx` at the end of `mlLoadProgram` after the returned fields are captured. The other 18 compiler source files, including `current/lib/cmp/base.talma` sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/src/compiler.talma` sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`, remain byte-identical to `tiers/talma_k36/`. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`, immediate-parent fixed point from `tiers/talma_k36/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and `current/test/loader_stored_records_release.py` emits `K37 RELEASE OK`.

The three stored loader record rows move to 0 blocks / 0 bytes: export-name 4-tuple cells `D$$cmp_2floader$$mlCollectExportNamesGo` move from 454 blocks / 14,528 bytes (454/14528) to 0/0, extern-name 2-tuple cells `D$$cmp_2floader$$mlCollectExternName` move from 23 blocks / 368 bytes (23/368) to 0/0, and external-table 3-tuple cells `D$$cmp_2floader$$mlMergeExternForm` move from 9 blocks / 216 bytes (9/216) to 0/0, for a total of 486 blocks / 15,112 bytes (486/15112) released on self-compile. Parent k36 self-compile totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704`; child k37 totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`. The isolated same-input good-versus-fault release is 486/15112 with per-site deltas 454/14528, 23/368, and 9/216, no other caller row changes, and fault compilers `removed_all`, `removed_export_names`, `removed_extern_names`, `removed_extern_table`, `double_free`, and `before_read` fail as expected. Fixed-input `current/test/k14_select_probe.talma` releases 6 blocks / 120 bytes per cycle (6/120; site deltas 0/0, 3/48, 3/72), the data-bearing k9 arm is 32/840, the inline k11 arm is 31/816, and the stdin control is 0/0, with output equality sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met`.

The stored `mlCollectExternName` and `mlMergeExternForm` tuples are now released; remaining open debt includes `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other loader records, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and ADT families. The cleanup frees only fresh distinct per-entry tuple cells and never reads tuple fields, never frees list backing blocks, list state cells, module or context records, form pointers, or source slices; stale element pointers must never be read after cleanup. Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts on self-compile, fixed-input, stdin, k9, and k11; k14 parent pin 21/5, k22 reverted-fix pin 30811/52, double_free 1/1, before_read 2270/5; leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation and pre-cleanup snapshot limitation hold: k14 is the only fixed multi-compile input, k9 and k11 are single-compile file arms, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, candidate 2 slice 2 stays explicitly deferred with remaining-debt note, candidate 3 root-drop implementation has not started, no timing threshold is asserted, and no CI timing assertion is added.

## talma_k38 loader allocation record release

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; 91 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`). `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`; immediate-parent fixed point from `tiers/talma_k37/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The `mlAlloc` caller row moves from parent k37 12792 blocks / 1,024,144 bytes (12792/1024144) to child k38 0 blocks / 0 bytes (0/0) on the parent-source cross-pair and from 12797/1024544 (5 added loader definition entry records) on the current source to 0/0; the three record classes are 1 context record / 104 bytes, 19 module records / 2,280 bytes, and fresh mapping entry records 12,777 blocks / 1,022,160 bytes on current source, summing to 12797/1024544. Parent k37 self-compile totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`; child k38 totals are `malloc=2515635 free=31868 live=2483767 requested_bytes=90486688 freed_requested_bytes=8992288 live_requested_bytes=81494400`. The isolated same-input good-versus-fault release is 12797/1024544 with per-class deltas `removed_modules` 19/2280, `removed_entries` 12777/1022160, and `removed_context` 1/104, no other caller row changes, and fault compilers `removed_all`, `removed_modules`, `removed_entries`, `removed_context`, `double_free`, and `before_read` fail as expected. Fixed-input `current/test/k14_select_probe.talma` releases 24 blocks / 1984 bytes per cycle (24/1984; class deltas 1/120, 22/1760, 1/104), the data-bearing k9 arm is 80/6504, the inline k11 arm is 87/7064, and the stdin control is 1/104, with output equality sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met`. Remaining open debt includes `mlPair` 8,267/132,272 on the current row (parent row 8,249/131,984), `mlLoadProgram` 1/32, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and ADT families. Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts on self-compile, fixed-input, stdin, k9, and k11; k14 parent pin 21/5, k22 reverted-fix pin 30811/52, double_free 1/1, before_read 1/1; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation and pre-cleanup snapshot limitation hold: k14 is the only fixed multi-compile input, k9 and k11 are single-compile file arms, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, candidate 2 slice 2 stays explicitly deferred with remaining-debt note, candidate 3 root-drop implementation has not started, no timing threshold is asserted, and no CI timing assertion is added.

## talma_k40 mlLoadProgram return tuple release

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) adds the raw `free` extern and binds the fresh raw 4-tuple returned by `mlLoadProgram`, copies fields 0 through 3 with `getField`, and frees the cell once with raw `free` after the four reads and before the compile body, with the caller-owns-return contract documented in a comment; `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k39/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) applies the same bind, field-copy, free sequence in `compileOnce` with the same contract comment. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) as the capability-named runner carried by `B-LOADER-RETURN-TUPLE` and current-tier certification `K40a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`; the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13`, `clif_B == clif_C == current/frozen.clif`. Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 (source-level loader env pair growth from the compiler main binding split), while `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected; fixed-input multi-compile per-cycle 1/32, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` 1/32, and the stdin control 1/32 preserve output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed. The k23 hazard inventory argument for the release is that each `mlLoadProgram` call returns one fresh raw 4-tuple cell, the tuple cell pointer is never stored in the payload, callers copy scalar fields and lists, no tuple field is read after the free, the cell is freed once per call with raw `free`, and the cell is not a header or RC cell. Remaining open debt is `mlPair` 8,269/132,304 with transient env-list aliases, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k40 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k41 per-module localAll pair and list release

The `talma_k41` tier is the per-module localAll pair and list release tier. It rotates `talma_k40` into retained `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows; the repository holds 94 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`) releases the per-module `mod + 72` `localAll` pair cells, final list backing block, and list state cell with `mlFreeLocalPairsGo` and `mlFreeLocalPairsList` called from `mlFreeModuleAllocRecordsGo` after `mlValidateRootMain` and after `mlReleaseStoredRecords`; the parent `tiers/talma_k40/lib/cmp/loader.talma` sha256 is `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k40/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_local_pairs_release.py` (emitting `K41 RELEASE OK`) as the capability-named runner carried by `B-LOADER-LOCAL-PAIRS` and current-tier certification `K41a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`; the immediate-parent fixed point from `tiers/talma_k40/frozen.clif` (1367066 bytes, sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1367005 bytes sha256 `51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69`, `clif_B == clif_C == current/frozen.clif`.

Parent k40 self-compile rows are `mlPair` 8,269/132,304, `listNew` 195,598/5,803,184, and `listGrow` 7,372/2,062,784; child k41 rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 1,683 blocks / 46,200 bytes (1683/46200): `removed_pair_frees` 1,645/26,320 on `mlPair`, `removed_list_frees` 38/19,880 with `listNew` 20/488 and `listGrow` 18/19392, and `removed_both` 1,683/46,200; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_list_frees`, `removed_both`, `double_free`, and `before_read` are rejected as expected; the pair fields are unowned source slices that are never freed. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 632 bytes per cycle (24/632), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 47/1120, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 54/1360, and the stdin control is 0/0 with no modules; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 19/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k41 self-compile median 0.224035 s to 0.211851 s (`-5.44%`), peak RSS 120700 KiB to 114124 KiB, malloc 2531914 to 2521020, `self-compile free` 55 to 33577 (`+60949.09%`) under the single `self-compile free` exemption, live 2531859 to 2487443, and requested bytes 90725448 to 90680472, with no non-free metric above 10%; no compiler pass or translation rule changed. The ownership and escape contract (`local_all_ownership`) is that each module created by `mlModNew` owns one fresh `localAll` list at `mod + 72` from `(listNew 4)`, each `mlPushLocalThen` pair cell is stored only in that distinct per-module list, `op` and `ol` are unowned source slices and are never freed, no list copy or `mlPushCopy` aliases these pairs, no pair or list escapes into Surface, `Program`, an emitted CLIF tuple, or a returned structure, the last read of `mod + 72` is `mlOtherLocalHasGo` during module rewriting, cleanup runs after `mlValidateRootMain` and after `mlReleaseStoredRecords`, and cleanup reads no module, pair, list state, or list backing field after its free. Remaining open debt includes the other `mlPair` sites: `mlParseCliArgs` include-dir pairs, `mlFinishRoot` root pairs, `mlEnvAdd` environment pairs, and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern; and the rest of `raw_buf_list` (other list backings/state cells, `bufNew`/`bufGrow` final buffers), plus `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k40 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k41 occurs, and the k31 workload record preserved values and conditions stay unchanged.
