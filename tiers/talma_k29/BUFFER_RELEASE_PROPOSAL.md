# talma_k18 buffer release proposal

## Baseline and conditions

The `talma_k18` tier is the measurement and proposal tier for the `F049`/`F070`
process-lifetime compiler-buffer tradeoff. It makes no compiler source, seed,
or ownership-behavior change: `current/src/compiler.talma`, all 19
`current/lib/cmp/*.talma` modules, and `current/frozen.clif` are byte-identical
to retained `tiers/talma_k17/` (copy identity 20/20, seed delta 0). Seed
`current/frozen.clif` is 1351823 bytes with sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; source
`current/src/compiler.talma` sha256 is
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`;
`current/lib/cmp/rc.talma` sha256 is
`32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`; and
`current/lib/cmp/borrow.talma` sha256 is
`f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`.
The fixed point stays `clif_B == clif_C == current/frozen.clif` with `clif_A`
1350425 bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and
`clif_A != clif_B` against parent `tiers/talma_k14/frozen.clif` (1338739 bytes
sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`).

Host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Solus 4.9 Serenity, Python 3.14.11, `cc`/`gcc`
`(Solus) 15.2.1 20260604`, assembler
`assembler/target/release/talma_assembler`. Caps are 4 GB vmem and 60 s per
compile process and 32 GB vmem and 60 s per run process, with `ulimit -c 0`.
Exact baseline command: `python3 -B current/test/heap_attribution.py --root "$PWD"`.
The helper builds the current seed compiler in scratch and runs the
self-compile under its libc `malloc`/`free` interposer without Valgrind; it
creates a fixed-length 33-character scratch root symlink so the compiler
argument lengths (lib 45, source 60) match the recorded compiler benchmark
protocol. Scratch files and the symlink are removed on exit.

`(measured)` Interposer totals from the run above: `malloc=2468649 free=56
live=2468593 requested_bytes=88864584 freed_requested_bytes=2240
live_requested_bytes=88862344`. Two consecutive runs produce byte-identical
reports. The helper verifies that `live == malloc - free`, that every live
block and live requested byte appears in exactly one size class and one caller
symbol bucket, and that both partitions sum to `2468593` blocks and
`88862344` bytes.

Compiler-binary Valgrind evidence uses `--leak-check=no`. On the inherited
`current/test/k14_select_probe.talma` probe, parent `tiers/talma_k14/frozen.clif`
and child `current/frozen.clif` compilers both report the host-skip pin
`ERROR SUMMARY: 21 errors from 5 contexts` when host skip occurs, and the
compiled probe program is Valgrind clean with `--leak-check=full` and
`ERROR SUMMARY: 0 errors from 0 contexts`. On the self-compile itself,
`--leak-check=no` reports `ERROR SUMMARY: 30729 errors from 52 contexts`
(pre-existing invalid reads in compiler field-read paths, identical parent and
child context) and cannot assert leak cleanliness because leak checking is
disabled. No compiler source or seed byte changed in this increment.

## Exit-heap attribution

Complete exact requested-size-class partition from
`current/test/heap_attribution.py` (every live block appears in exactly one
class; live bytes are requested bytes, not allocator usable sizes):

| size | blocks | bytes | block share | byte share |
|---:|---:|---:|---:|---:|
| 32 | 723783 | 23161056 | 29.3197% | 26.0640% |
| 40 | 703789 | 28151560 | 28.5097% | 31.6800% |
| 16 | 562058 | 8992928 | 22.7684% | 10.1201% |
| 48 | 209296 | 10046208 | 8.4784% | 11.3054% |
| 24 | 195682 | 4696368 | 7.9269% | 5.2850% |
| 64 | 38489 | 2463296 | 1.5591% | 2.7720% |
| 80 | 13364 | 1069120 | 0.5414% | 1.2031% |
| 8 | 8640 | 69120 | 0.3500% | 0.0778% |
| 88 | 6333 | 557304 | 0.2565% | 0.6272% |
| 56 | 2028 | 113568 | 0.0822% | 0.1278% |
| 96 | 1790 | 171840 | 0.0725% | 0.1934% |
| 128 | 1187 | 151936 | 0.0481% | 0.1710% |
| 72 | 467 | 33624 | 0.0189% | 0.0378% |
| 0 | 384 | 0 | 0.0156% | 0.0000% |
| 256 | 194 | 49664 | 0.0079% | 0.0559% |
| 112 | 179 | 20048 | 0.0073% | 0.0226% |
| 104 | 133 | 13832 | 0.0054% | 0.0156% |
| 512 | 102 | 52224 | 0.0041% | 0.0588% |
| 120 | 89 | 10680 | 0.0036% | 0.0120% |
| 1024 | 75 | 76800 | 0.0030% | 0.0864% |
| 2048 | 65 | 133120 | 0.0026% | 0.1498% |
| 4096 | 60 | 245760 | 0.0024% | 0.2766% |
| 144 | 56 | 8064 | 0.0023% | 0.0091% |
| 8192 | 43 | 352256 | 0.0017% | 0.3964% |
| 136 | 36 | 4896 | 0.0015% | 0.0055% |
| 160 | 32 | 5120 | 0.0013% | 0.0058% |
| 16384 | 28 | 458752 | 0.0011% | 0.5163% |
| 65536 | 27 | 1769472 | 0.0011% | 1.9913% |
| 152 | 24 | 3648 | 0.0010% | 0.0041% |
| 192 | 19 | 3648 | 0.0008% | 0.0041% |
| 168 | 17 | 2856 | 0.0007% | 0.0032% |
| 176 | 17 | 2992 | 0.0007% | 0.0034% |
| 32768 | 13 | 425984 | 0.0005% | 0.4794% |
| 184 | 12 | 2208 | 0.0005% | 0.0025% |
| 200 | 10 | 2000 | 0.0004% | 0.0023% |
| 208 | 9 | 1872 | 0.0004% | 0.0021% |
| 131072 | 7 | 917504 | 0.0003% | 1.0325% |
| 216 | 6 | 1296 | 0.0002% | 0.0015% |
| 224 | 6 | 1344 | 0.0002% | 0.0015% |
| 232 | 3 | 696 | 0.0001% | 0.0008% |
| 248 | 3 | 744 | 0.0001% | 0.0008% |
| 264 | 3 | 792 | 0.0001% | 0.0009% |
| 262144 | 3 | 786432 | 0.0001% | 0.8850% |
| 240 | 2 | 480 | 0.0001% | 0.0005% |
| 392 | 2 | 784 | 0.0001% | 0.0009% |
| 9728 | 2 | 19456 | 0.0001% | 0.0219% |
| 272 | 1 | 272 | 0.0000% | 0.0003% |
| 280 | 1 | 280 | 0.0000% | 0.0003% |
| 288 | 1 | 288 | 0.0000% | 0.0003% |
| 296 | 1 | 296 | 0.0000% | 0.0003% |
| 304 | 1 | 304 | 0.0000% | 0.0003% |
| 312 | 1 | 312 | 0.0000% | 0.0004% |
| 320 | 1 | 320 | 0.0000% | 0.0004% |
| 328 | 1 | 328 | 0.0000% | 0.0004% |
| 336 | 1 | 336 | 0.0000% | 0.0004% |
| 344 | 1 | 344 | 0.0000% | 0.0004% |
| 352 | 1 | 352 | 0.0000% | 0.0004% |
| 360 | 1 | 360 | 0.0000% | 0.0004% |
| 368 | 1 | 368 | 0.0000% | 0.0004% |
| 376 | 1 | 376 | 0.0000% | 0.0004% |
| 384 | 1 | 384 | 0.0000% | 0.0004% |
| 400 | 1 | 400 | 0.0000% | 0.0005% |
| 408 | 1 | 408 | 0.0000% | 0.0005% |
| 416 | 1 | 416 | 0.0000% | 0.0005% |
| 424 | 1 | 424 | 0.0000% | 0.0005% |
| 432 | 1 | 432 | 0.0000% | 0.0005% |
| 440 | 1 | 440 | 0.0000% | 0.0005% |
| 448 | 1 | 448 | 0.0000% | 0.0005% |
| 131088 | 1 | 131088 | 0.0000% | 0.1475% |
| 524288 | 1 | 524288 | 0.0000% | 0.5900% |
| 1048576 | 1 | 1048576 | 0.0000% | 1.1800% |
| 2097152 | 1 | 2097152 | 0.0000% | 2.3600% |
| total | 2468593 | 88862344 | 100.0000% | 100.0000% |

Top caller symbols by live block count (complete 169-row caller table,
including the explicit `<unknown>` bucket at 0 blocks and 0 bytes, is printed
by the helper):

| symbol | blocks | bytes | block share | byte share |
|---|---:|---:|---:|---:|
| `D$$cmp_2flexer$$lsAdvance` | 685492 | 27419680 | 27.7685% | 30.8564% |
| `D$$cmp_2femit$$cwWithBuf` | 522554 | 16721728 | 21.1681% | 18.8176% |
| `D$$cmp_2fbase$$listNew` | 199556 | 5960784 | 8.0838% | 6.7079% |
| `D$$cmp_2fparser$$pp` | 73818 | 1181088 | 2.9903% | 1.3291% |
| `v$$cmp_2ftypes$$SList` | 63679 | 3056592 | 2.5796% | 3.4397% |
| `v$$cmp_2ftypes$$SIdent` | 58384 | 2802432 | 2.3651% | 3.1537% |
| `D$$cmp_2femit$$cwFreshV` | 51920 | 1246080 | 2.1032% | 1.4023% |
| `D$$cmp_2flexer$$lexIdent` | 47080 | 753280 | 1.9072% | 0.8477% |
| `v$$cmp_2ftypes$$TIdent` | 47080 | 2259840 | 1.9072% | 2.5431% |
| `D$$cmp_2flexer$$lexOneGo` | 45114 | 721824 | 1.8275% | 0.8123% |
| `D$$cmp_2fbase$$bufNew` | 43220 | 1846536 | 1.7508% | 2.0780% |
| `D$$cmp_2fprelude$$lowerExpr` | 39682 | 634912 | 1.6075% | 0.7145% |
| `D$$cmp_2frc$$crwTerm` | 38702 | 619232 | 1.5678% | 0.6968% |
| `v$$cmp_2ftypes$$Prim` | 38490 | 923760 | 1.5592% | 1.0395% |
| `v$$cmp_2ftypes$$Long` | 35485 | 567760 | 1.4375% | 0.6389% |
| `v$$cmp_2ftypes$$TLParen` | 22557 | 721824 | 0.9138% | 0.8123% |
| `v$$cmp_2ftypes$$TRParen` | 22557 | 721824 | 0.9138% | 0.8123% |
| `D$$cmp_2femit$$collectRefs` | 22492 | 359872 | 0.9111% | 0.4050% |
| `D$$cmp_2frc$$collectLambdas` | 22491 | 359856 | 0.9111% | 0.4050% |
| `D$$cmp_2fnames$$synthAccessorName` | 18681 | 298896 | 0.7567% | 0.3364% |
| `v$$cmp_2ftypes$$TVar` | 17139 | 548448 | 0.6943% | 0.6172% |
| `D$$cmp_2femit$$emitTVarValue` | 17135 | 274160 | 0.6941% | 0.3085% |
| `D$$cmp_2fprelude$$lowerExprList` | 16562 | 264992 | 0.6709% | 0.2982% |
| `D$$cmp_2femit$$cwiCoerceFromI64` | 15713 | 251408 | 0.6365% | 0.2829% |
| `D$$cmp_2ftypes$$tEnvExtend` | 15078 | 482496 | 0.6108% | 0.5430% |
| `D$$cmp_2fprelude$$externName` | 14173 | 226768 | 0.5741% | 0.2552% |
| `v$$cmp_2ftypes$$TCall` | 13970 | 670560 | 0.5659% | 0.7546% |
| `D$$cmp_2floader$$mlAlloc` | 12758 | 1021416 | 0.5168% | 1.1494% |
| `D$$cmp_2femit$$collectRefsArgs` | 12668 | 202688 | 0.5132% | 0.2281% |
| `D$$cmp_2frc$$collectLambdasArgs` | 12668 | 202688 | 0.5132% | 0.2281% |

Top 30 caller symbols cover `2246898` live blocks (`91.02%`) and `73323424`
live bytes (`82.51%`); the remaining 138 resolved symbols cover `221695`
blocks and `15538920` bytes; the explicit `<unknown>` bucket records `0`
blocks and `0` bytes. The helper's 90% prefixes cover 5 size classes for
`97.0029%` of blocks and 8 size classes for `91.5776%` of bytes; 29 caller
symbols cover `90.5062%` of blocks and 24 caller symbols cover `90.1162%` of
bytes.

Structural mapping of major classes and caller families:

| family | live blocks | live bytes | representative size classes and caller symbols |
|---|---:|---:|---|
| `Token` cells | 96395 | 3875096 | 48-byte `TIdent` (`47080`), 32-byte `TLParen`/`TRParen` (`22557` each), 40-byte `TInt` (`3715`), 48-byte `TString` (`466`), 32-byte `TEof` (`20`) |
| `Surface` cells | 126549 | 6042192 | 48-byte `SList` (`63679`) and `SIdent` (`58384`), 40-byte `SInt` (`4020`), 48-byte `SString` (`466`) |
| `Term` cells | 63039 | 2584056 | 32-byte `TVar` (`17139`), 48-byte `TCall` (`13970`), 48-byte `TLet` (`10051`), 48-byte `TBuiltin` (`8884`), 40-byte `TIf` (`3745`), 24-byte `TLitInt` (`3756`), 48-byte `TTailCall` (`2360`) |
| `FnSig`, `FnEntry`, `DataEntry`, `DefnEntry`, `Program` cells | 9270 | 674152 | 40-byte `FnSig` (`1228`), 48-byte `FnEntry` (`1226`), 56-byte `DataEntry` (`728`), 88-byte `DefnEntry` (`6082`), 40-byte `Program` (`5`) |
| `Type`, `CoreType`, `CallConv` cells | 80244 | 1604960 | 24-byte `Prim` (`38490`), 32-byte `DataType` (`811`), 48-byte `FnType` (`5`), 16-byte `Long` (`35485`), 16-byte `Ptr` (`2917`), 16-byte `CcTail` (`2437`), 16-byte `CcSysv` (`11`) |
| `buf*`/`list*` raw backing and state cells | 251956 | 15706648 | 24-byte state cells (`listNew` 104522, `bufNew` 21611), 64-byte and larger backing from `listNew` (199556 blocks total), `listGrow` (8875), `bufNew` (43220), `bufGrow` (305) |
| source buffer and growth copies | 41 | 1638704 | `readAll` 19 x 65536-byte source buffers (`1245184` bytes), `readAllGo` 3 x 131072-byte growth copies plus 19 x 16-byte result tuples |
| output buffer | subset of `bufNew`/`bufGrow` | subset of `bufNew`/`bufGrow` | one 4096-byte `bufNew` backing block and the `bufGrow` doubling chain up to 2097152 bytes; helper attribution cannot separate the output buffer from other `buf*` callers |
| borrow-signature masks and entries | 2343 | 78752 | 32-byte `borrowSigEntry` (`1216`), 1126 `buildBorrowSigsZero` mask/list blocks (8 to 112 bytes), one 9728-byte `sortBorrowSigs` array |
| reuse/transmute tables | 0 direct | 0 direct | no direct `cmp/reuse` malloc in the self-compile; table storage is built through `base$$listNew`/`listGrow`/`listPush` and is counted in the base helper rows |
| strings/views | 0 runtime | 0 runtime | compiler self-compile allocates no `talmaStrCopy`/`talmaStrView` cells; slice fields are raw `ptr`/`len` into the source buffer; 466 `lexStringStep` 16-byte tuples and 466 `TString`/`SString` 48-byte ADT cells are counted in tuple and ADT rows |
| raw tuple scratch and other | 1838757 | 56647784 | 40-byte `lexer$$lsAdvance` tuples (`685492`), 32-byte `emit$$cwWithBuf` tuples (`522554`), 16-byte `parser$$pp` tuples (`73818`), 32-byte `emit$$cwFreshV` (`51920`), `rc$$crwTerm` (`38702`), `loader$$mlAlloc` 80/96/120-byte records (`12758`), rc/prelude/names/elab data |
| unknown bucket | 0 | 0 | explicit `<unknown>` row; no unresolved or out-of-executable return addresses on this run |

## Ownership constraints

`arcs/prereqs/OWNERSHIP-MODEL.md` §3 rule 10 records compiler-local
process-lifetime exceptions: compiler raw `buf*`/`list*`/source/output
allocations are not freed at process exit, and `bufGrow`/`listGrow` allocate a
new backing block without freeing the old block. Rule 3 gives raw backing
handles single-owner explicit release; rule 4 makes raw `ptr`/`len` source
slices unowned and requires the source buffer to outlive every token, surface
node, and term slice; rule 5 gives String and StringView RC ownership; rule 8
makes raw `ptr` fields unowned; and rule 9 requires a transient builder to be
converted or explicitly freed.

The current compiler families are:

- Raw process-lifetime storage: `buf*`/`list*` 24-byte state cells and backing
  blocks, source buffers from `readAll`, growth copies from `readAllGo`, and
  the output buffer. These have explicit ownership handles only as raw values;
  no generated drop walker reaches them, and no current root drop path frees
  them at exit.
- RC-drop-tracked cells: `Token`, `Surface`, `Term`, `FnSig`, `FnEntry`,
  `DataEntry`, `DefnEntry`, `Program`, `Type`, `CoreType`, and `CallConv` are
  A4 header cells with field drop chains. Generated `talmaDrop<T>` walkers
  exist for the `(data ...)` types, and the runtime prelude supplies
  `talmaDropString`, `talmaDropStringView`, and `talmaDropClosure`, but no
  current root drop path invokes walkers on compiler roots at main exit.
- Raw tuple scratch cells: generated tuple lowering allocates headerless
  word arrays at caller sites such as `lexer$$lsAdvance` (5-word 40-byte
  tuple), `emit$$cwWithBuf` (4-word 32-byte tuple), `parser$$pp` (2-word
  16-byte tuple), `rc$$crwTerm`, `prelude$$lowerExpr`, and `emit$$cwFreshV`.
  These have no RC header and no generated drop walker; they have no current
  root drop path.
- Borrow-signature masks and entries (`cmp/borrow`): raw `malloc` arrays and
  entries (`borrowSigEntry` 32 bytes, `buildBorrowSigsZero` masks/lists,
  `sortBorrowSigs` 9728 bytes) with no drop path.
- Reuse/transmute tables (`cmp/reuse`): direct malloc count 0 in this
  self-compile; list storage is allocated by `base$$listNew`/`listGrow`, with
  no drop path.
- Strings and views: the compiler self-compile builds no runtime String or
  StringView cell; source slices are raw `ptr`/`len`; string/view prelude
  allocation applies only to emitted child programs.
- Other: loader module/context arrays via `loader$$mlAlloc` (80/96/120 bytes),
  rc argument buffers/arrays, unroll leaf tables, and analysis tuples; raw
  process-lifetime storage with no root drop path.

## Release candidate ladder

### Candidate 1: free old backing blocks in bufGrow and listGrow

Expected blocks released: up to `9180` blocks (`305` from `bufGrow` plus `8875`
from `listGrow`); final backing blocks of surviving buffers and lists remain
live, and the live-only interposer cannot separate old from final blocks, so
the actual released count is lower.
Expected bytes released: up to `7899328` bytes (`4250624` from `bufGrow` plus
`3648704` from `listGrow`), bounded by the same old-versus-final limit.
Ownership change required: add `free(old_backing)` after the growth copy and
state-cell store in `current/lib/cmp/base.talma`; preserve single-owner raw
backing release and confirm no raw `bufData`/`listData` pointer survives a
growth.
Risk of use-after-free or double-free: medium; a raw data alias read after
growth would use freed memory, and freeing twice or freeing a state cell would
double-free.
Self-compile fixed-point risk: medium; the change edits `base.talma`, so the
compiler source changes, `clif_A != clif_B` is expected, and `clif_B == clif_C`
must be re-established with a regenerated seed.
T-C3 feasibility: not feasible alone; at most `9180` blocks is far below the
required `2467593` freed live blocks.
T-C4 feasibility: not feasible; `free` count cannot exceed `malloc` count and
`3600000` exceeds measured `malloc` `2468649`.
Falsifier: measured release outside the upper bound, Valgrind invalid access or
interposer imbalance, double free, `clif_B != clif_C`, or T-C3/T-C4 not met.
Bounded tier fit: fits one bounded tier as a small `base.talma` change plus
seed refresh if the raw-alias audit is clean.

### Candidate 2: release source/output buffers and non-escaped transient builders

Expected blocks released: upper bound `251997` blocks across the base raw
helper set (`41` source blocks from `readAll`/`readAllGo`, output state/backing
subset of `bufNew`/`bufGrow`, and non-escaping transient builders within
`bufNew`/`bufGrow`/`listNew`/`listGrow`); most helpers escape into stored
trees or lists, so actual release is lower.
Expected bytes released: upper bound `17345352` bytes across the base set, of
which source buffers are `1638704` bytes; output and transient builders share
the remaining base bytes and are not separable by symbol with this instrument.
Ownership change required: explicit release or lifetime proof for source
buffers after all slice readers finish, output buffer after the final write,
and transient builders only where escape analysis proves no stored alias.
Risk of use-after-free or double-free: high; freeing a source buffer while a
token, surface node, or term slice is live is a use-after-free, and a
misclassified escaping builder can be freed while referenced.
Self-compile fixed-point risk: medium-high; source/lifetime edits affect
loader, parser, and emit paths and require seed regeneration.
T-C3 feasibility: not feasible alone; upper bound `251997` blocks is far below
`2467593`.
T-C4 feasibility: not feasible; `free` count cannot exceed `malloc` count and
`3600000` exceeds measured `malloc` `2468649`.
Falsifier: slice read after release, leaked or double-freed builder, output
mismatch, fixed-point mismatch, or measured release outside the base-helper
bound.
Bounded tier fit: requires multiple tiers for source lifetime, output release,
and escape analysis to be separated and verified.

### Candidate 3: releasing compiler root structures through generated drop walkers

Expected blocks released: up to `375496` RC-tracked ADT cells (`14790456`
bytes) if every reachable root is dropped and every walker reference count
balances; raw tuples, base helpers, borrow arrays, and other raw storage are
not reached by these walkers.
Expected bytes released: up to `14790456` bytes matching the `Token`,
`Surface`, `Term`, `FnSig`, `FnEntry`, `DataEntry`, `DefnEntry`, `Program`,
`Type`, `CoreType`, and `CallConv` constructor cells.
Ownership change required: add a compiler root drop sequence at main exit that
calls the generated `talmaDrop<T>` walkers on reachable roots and respects
borrow increments, raw `ptr` fields, shared nodes, and process-lifetime raw
buffers.
Risk of use-after-free or double-free: high; unbalanced `incIfBorrow` or shared
DAG roots can double-free, and dropping shared nodes while borrowed is a
use-after-free.
Self-compile fixed-point risk: high; root ownership changes touch compiler
source and likely several modules, requiring multi-stage seed validation.
T-C3 feasibility: not feasible alone; `375496` blocks is below the required
`2467593` freed live blocks, and raw tuples remain outside the walkers.
T-C4 feasibility: not feasible; `free` count cannot exceed `malloc` count and
`3600000` exceeds measured `malloc` `2468649`.
Falsifier: dec-below-zero or poison trap, Valgrind invalid access, unbalanced
interposer live count, fixed-point mismatch, or measured release outside the
ADT-cell bound.
Bounded tier fit: requires multiple tiers; root drop is a cross-module
ownership change with high verification cost.

### Candidate 4: explicit process-exit allocation registry or arena release path

Expected blocks released: up to `2468593` live blocks at process exit; to
satisfy T-C3 with `malloc > free`, the registry must leave `1..1000` live
blocks, so it must free between `2467593` and `2468592` of the current live
blocks (`2467649` to `2468648` total free count including the baseline `56`).
Expected bytes released: up to `88862344` live requested bytes if all tracked
live blocks are released; any added wrapper allocations change both `malloc`
and requested bytes and must be included in the partition.
Ownership change required: wrap or replace raw libc `malloc`/`free` in the
compiler runtime with a tracked registry or arena; free tracked blocks after
output is written while preserving the process-lifetime sentinel or other
non-zero live window.
Risk of use-after-free or double-free: medium-high; freeing allocator blocks
must exclude already-freed blocks, loader/runtime blocks, and any block used
by destructors or shutdown, or double-free occurs.
Self-compile fixed-point risk: high; the allocator wrapper or arena changes
compiler source/runtime behavior and requires a new seed and multi-stage fixed
point.
T-C3 feasibility: feasible only with the `1..1000` live window; a registry that
frees every block gives `live=0` and `free==malloc`, which fails the `malloc >
free` conjunct.
T-C4 feasibility: not feasible; `free` count cannot exceed `malloc` count and
`3600000` exceeds measured `malloc` `2468649`.
Falsifier: registry misses or double-frees a block, frees a live sentinel to
zero, Valgrind/interposer imbalance, fixed-point mismatch, or T-C3 live/free
window not met.
Bounded tier fit: requires multiple tiers for registry/arena infrastructure,
wiring, fixed-point validation, and T-C3 window calibration.

### Candidate 5: raw tuple scratch lifetime tracking and release

Expected blocks released: up to `1838757` blocks (`56647784` bytes) in the
non-ADT, non-base-helper, non-borrow remainder, dominated by tuple scratch
cells such as `lexer$$lsAdvance` (`685492` 40-byte tuples) and
`emit$$cwWithBuf` (`522554` 32-byte tuples), plus loader records and analysis
arrays.
Expected bytes released: up to `56647784` bytes matching the remainder bound;
loader `mlAlloc` records alone are `12758` blocks and `1021416` bytes.
Ownership change required: add caller-visible tuple scratch ownership or a
bounded scratch arena and free returned tuples after field consumption;
current tuple lowering has no RC header or drop walker.
Risk of use-after-free or double-free: high; tuple cells are passed across
call boundaries and consumers may retain fields or aliases.
Self-compile fixed-point risk: high; tuple lowering and call-site ownership
touch many compiler modules and require multi-stage seed validation.
T-C3 feasibility: not feasible alone; `1838757` blocks is below `2467593`;
combined with candidates 1, 2, and 3 the sum reaches all live blocks only if
every family is released and the T-C3 live window is maintained.
T-C4 feasibility: not feasible; `free` count cannot exceed `malloc` count and
`3600000` exceeds measured `malloc` `2468649`.
Falsifier: tuple read after free, alias double-free, fixed-point mismatch,
Valgrind/interposer imbalance, or measured release outside the remainder bound.
Bounded tier fit: requires multiple tiers; tuple lifetime tracking is a
language/runtime ownership change across all compiler modules.

## T-C3 and T-C4 feasibility arithmetic

`(derived)` T-C3 requires exit live count at or below `1000` with `malloc >
free`. Measured baseline: `live=2468593`, `malloc=2468649`, `free=56`. A
release must free at least `2467593` of the `2468593` live blocks; with
`malloc > free`, it must also leave at least one live block, so the T-C3 live
window is `1..1000` and the total free count must be at least `2467649`. A
registry that frees all `2468593` live blocks yields `live=0` and `free=2468649`,
which fails the `malloc > free` conjunct.

`(derived)` T-C4 requires free count at or above `3600000`. For a sound
process, `free` count cannot exceed `malloc` count. Measured `malloc` count is
`2468649`, so `3600000` exceeds the maximum possible free count by `1131351`.
No release mechanism can make T-C4 hold at the measured malloc count; the
derived allocator bound is `free <= malloc`, and `3600000 > 2468649`.

Exact target correction needed: revise T-C4 from `free count at or above
3600000` to a bound consistent with the measured malloc count, such as `free
count at or above 2467649` aligned with the T-C3 live window, or another
explicitly recorded value at or below `2468649`; and authorize a release tier
(or tiers) that can deliver the T-C3 live window. Evidence that would change
this conclusion: a sound instrument run whose free count exceeds its malloc
count (which would refute the allocator bound or the instrument), or a measured
malloc count at or above `3600000` under a human-approved target change (which
alone does not satisfy T-C3 without releasing at least `malloc - 1000` blocks).
Neither `T-C3` nor `T-C4` is marked met here; the target table and goal text
stay unchanged.

## Instrument limits

- The libc `malloc`/`free` interposer sees only libc `malloc` and `free` calls
  and requested bytes; it does not intercept `calloc`, `realloc`, `mmap`, or
  other allocation paths, cannot see non-libc storage, overreads, or
  reference-count imbalance, and cannot measure phase time.
- Caller-symbol attribution uses the return address of the intercepted call
  resolved to the nearest preceding ELF text symbol in the main executable;
  inlined or tail-called sites can merge, helper-internal allocations are
  attributed to the helper symbol rather than the ultimate caller, and there
  is no call-stack or DWARF attribution. Unresolved or external return
  addresses go to the explicit `<unknown>` bucket (0 blocks and 0 bytes here).
- Size classes are exact requested byte sizes reported to `malloc`, not
  allocator usable sizes, headers, alignment, or fragmentation.
- Peak RSS includes the loader and runtime and has no phase attribution; the
  interposer's tracking table is an `mmap` region outside the malloc counts and
  affects process RSS, so peak RSS is not a heap total.
- Valgrind on the compiler binary uses `--leak-check=no` with host skips: the
  inherited k14 probe pin is `21 errors from 5 contexts` when host skip occurs,
  the compiled probe is Valgrind clean, and the compiler self-compile reports
  `30729 errors from 52 contexts` pre-existing invalid reads while leak
  checking is disabled; compiler-binary Valgrind is not leak-clean evidence.
  `heaptrack` is absent. The attribution helper uses no Valgrind.
- Measurements are single-host single-session; the compiler output path length
  affects buffer growth counts, so the helper uses the fixed 33-character
  scratch root and records `argv_root_length=33`; a run with different
  argument lengths yields different totals.

## Falsifier and decision

Falsifier: a sound instrument run with free count exceeding malloc count, a
measured malloc count at or above `3600000`, a partition whose size-class or
caller-symbol sums differ from `2468593` live blocks or `88862344` live bytes,
a non-deterministic repeated report, a release candidate with use-after-free or
double-free evidence, a fixed-point mismatch `clif_B != clif_C`, or a claim
that either target is met without the recorded measurement and correction.

Decision request: the human is asked to choose either
(1) revise `T-C4` to a bound consistent with the current malloc count (for
example `free count at or above 2467649` aligned with T-C3, or another recorded
value at or below `2468649`) and authorize a bounded release tier or multi-tier
release plan for the candidate ladder, or (2) record a different explicit
resolution. The existing `T-C3`/`T-C4` goals, `F049`/`F070` carried
dispositions, and compiler ownership behavior stay unchanged until that
decision is recorded. This proposal does not mark `T-C3` or `T-C4` met, does
not edit the target table, and does not accept or waive the existing
process-lifetime tradeoff.
