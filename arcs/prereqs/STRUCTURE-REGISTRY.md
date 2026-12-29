# Structure registry

Status: current registry summary restored from
`pre-cleanup:arcs/prereqs/STRUCTURE-REGISTRY.md`. Each row records the role,
name contract, public mutability, and replacement trigger. The full historical
record remains at `pre-cleanup:arcs/prereqs/STRUCTURE-REGISTRY.md`.

## Registry contract

A structure row is required before a new public type, module, or ownership
contract enters the live roots. The row names:

- the public structure and its module;
- its role and constructor or accessor names;
- whether it is immutable, borrowed, boundary-owned, or explicitly mutable;
- its resource-release and compatibility rule;
- the evidence or derivation that supports the row;
- the trigger that requires a replacement row.

Evidence is labeled `(measured)`, `(derived)`, `(hypothesis)`, `(deferred)`,
or `(pending)`. A row is provisional when its verdict depends on a later
measurement or decision. Replacement triggers name the observation, owner, or
workload that requires a new verdict; they are not empty labels.

A row is replaced when a type shape, variant, field layout, module, signature,
ownership rule, or public name changes. Additive operations that preserve the
existing shape extend the row without replacing it.

## Registry rows

| structure | role and name contract | public mutability | replacement trigger |
|---|---|---|---|
| `Array` | growable `i64` sequence; `MkArray`, `arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, `arrPush`, `arrFree` | exposed mutable; caller-owned handle | field layout, alias rule, signature, or release rule changes |
| `Buffer` | growable byte storage; `MkBuffer`, `bufNew`, `bufEmpty`, `bufLen`, `bufCap`, `bufByte`, `bufSetByte`, `bufPushByte`, `bufAppendBytes`, `bufAppendString`, `bufFromString`, `bufClear`, `bufToBytes`, `bufCopyRange`, `bufToString`, `bufFree` | exposed mutable; caller-owned handle | field layout, alias rule, signature, or release rule changes |
| `Map K V` | persistent ordered key/value map; `MapEmpty`, `MapNode`, `mapEmpty`, `mapNode`, `mapNodeKey`, `mapNodeVal`, `mapNodeLeft`, `mapNodeRight`, `mapNodeHeight`, `mapLookup`, `mapInsert`, `mapRemove` | immutable persistent | comparator, variant, value shape, or module changes |
| `Set K` | persistent membership set; `SetEmpty`, `SetNode`, `setEmpty`, `setNode`, `setNodeKey`, `setNodeLeft`, `setNodeRight`, `setNodeHeight`, `setContains`, `setInsert`, `setRemove` | immutable persistent | comparator, variant, value shape, or module changes |
| `String` | immutable UTF-8 byte string; builtins `stringLen`, `stringByte`, `stringSlice`, `stringCopy`, `stringCopyValid`, `stringValid`, `bytesValid`, `utf8DecodeAt`, `utf8ScalarLen`, `utf8Encode`, `formatInt`, `formatScalar` | immutable | representation, validation, or builtin signature changes |
| `StringView` | immutable borrowed byte range over a `String` owner; builtins `stringSlice`, `viewSlice`, `viewLen`, `viewByte`, `viewDecodeAt`, `viewValid`; boundary-aware helper rules are in `arcs/prereqs/VIEW-SEMANTICS.md` | immutable borrowed view | owner, lifetime, cell shape, or slice rule changes |
| `Option A` | optional value and missing-key result; `Some`, `None` | immutable | variant or value shape changes |
| `Result A E` | fallible return value; `Ok`, `Err` | immutable | variant, payload, or wrapper signature changes |
| `Error` | structured failure kind; `IoError`, `InvalidArgument`, `EmbeddedNul`, `InvalidHandle`, `OutOfRange`, `InsufficientCapacity`, `InvalidUtf8`, `SizeLimit` | immutable | variant or payload changes |
| `Stat` | file metadata result cell; `MkStat`, `statPath`, `lstatPath`, `statIsDir`, `statIsReg`, `statIsLink` | immutable data cell | field layout, allocation rule, or module changes |
| `compare` | `cmpI64`, `cmpBytes`, `cmpString` in `collections/lib/std/compare.talma` | pure functions | total-order or argument contract changes |
| `sort` | `sortI64` and `sortBy` in `collections/lib/std/sort.talma` | caller-owned `Array` reordering | comparator, bounds, or array mutability changes |
| fallible wrappers | `Result`, `Option`, and `Error` wrappers in `collections/lib/std/fallible.talma` and `platform/lib/std/plat/fallible.talma` | boundary contract | sentinel mapping or wrapper signature changes |
| stdlib args/bytes | `argCount`, `argInto` in `stdlib/lib/std/args.talma`; `stringToBytes` in `stdlib/lib/std/bytes.talma` | sentinel scalar result or caller-owned buffer; byte conversion validates UTF-8 at the boundary | signature, sentinel, validation, or buffer ownership changes |
| stdlib dir/env/io/path/sys | `dirOpen`, `dirNextInto`, `dirClose`, additive `dirOpenRaw`, `dirNextIntoRaw`, `dirCloseRaw` over fixed 17-slot module-static raw handle/buffer storage; `envGet`, `envGetInto`; `readOnce`, `writeAll`, `openRead`, `openCreate`, `openAppend`, `closeFd`; `pathJoin`, `pathNormalize`, `pathBase`, `pathDir`, `pathToCString`; `lastError`, errno, open-flag, and mode constants in `stdlib/lib/std/` | boundary handle, libc-owned pointer lifetime, module-static raw slot storage, or caller-owned buffer | host constant, handle, sentinel, pointer lifetime, raw slot layout, or signature changes |
| platform env/io/dir/stat | portable `envGet`, `envGetInto`, descriptor stream/open/close, `dirOpen`, `dirNextInto`, `dirClose`, `statPath`, `lstatPath`, and stat predicates over `std/os` in `platform/lib/std/plat/` | module-private scratch or boundary handle | platform ABI, entry encoding, or scratch ownership changes |
| target os | Linux/glibc x86-64 and aarch64 descriptor constants, libc extern wrappers, layout accessors, stat and directory operations in `platform/lib/targets/`; private `osPathScratch` and `osStatScratch` | immutable target data with module-private single-threaded scratch; raw `ptr` returns are unowned | target layout, constant, extern, or scratch changes |
| map/set prototypes | B-tree and CHAMP alternatives under `arcs/prereqs/lib/std/pre/`; no collision with `std/map` or `std/set` | planned, private until admitted; names and hash/collision policy require a row before implementation | a named consumer or replacement verdict |
| JSON and `tadu` keys | provisional object-key and directory-entry structures; `std/pre/` namespace reservation | planned; no public name selected; hard-link dedup requires a named workload that counts hard links once | a named tool requirement and registry row |

## Evidence and falsifiers

Current implementations are in `collections/lib/std/`, `stdlib/lib/std/`, and
`platform/lib/`. Current behavioral fixtures are under `tests/`. Historical
prototype measurements remain at `pre-cleanup:arcs/prereqs/MAP-SET-VERDICT.md`.

Falsifier: a live public structure lacks a row, a row names a different module
or mutability rule than the source, or a shape change lacks a replacement row
and the affected regression checks.
