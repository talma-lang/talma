# talma_r3 results: owned and drop-tracked element storage probes

As-built measurement record for `talma_r3/PROPOSAL.md` and the `talma_r3` row
of `talma_prereqs/ARC-PROPOSAL.md` §8.2. The compiler source and frozen seed
are byte-identical to `talma_r2`: `talma_r3/src/compiler.talma` is 12208 lines,
629075 bytes, sha256
`f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`;
`talma_r3/frozen.clif` is 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`.
`talma_r3` makes no performance claim and no compile-time scaling claim.

## Host conditions and commands

Host measurements: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc
(Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus)
2.44`; `Python 3.14.11`; `valgrind-3.28.1`; `perf 7.3.9`; no `heaptrack`.
The host is a shared development host, not a quiet measurement machine; no
timing number is claimed.

Seed build and compile commands (run from the repository root):

```
( ulimit -c 0; ulimit -v 4000000; assembler/target/release/talma_assembler talma_r3/frozen.clif /tmp/r3work/B.o )
cc -o /tmp/r3work/B /tmp/r3work/B.o
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r3work/B -I talma_collections/lib -I talma_stdlib/lib talma_r3/test/<fixture>.talma > /tmp/r3work/<fixture>.clif )
assembler/target/release/talma_assembler /tmp/r3work/<fixture>.clif /tmp/r3work/<fixture>.o
cc -o /tmp/r3work/<fixture> /tmp/r3work/<fixture>.o
( ulimit -c 0; ulimit -v 4000000; timeout 10 /tmp/r3work/<fixture> )
```

The scratch interposer is a shared object compiled from a local `malloc`/`free`
wrapper that counts libc calls and watches allocation size `24 + L` with
`L = 5` (size 29). It prints `MFL <malloc> <free> <live>` and `WATCH <count>`:

```
cc -shared -fPIC -o /tmp/r3work/mc2.so /tmp/r3work/mc2.c -ldl
LD_PRELOAD=/tmp/r3work/mc2.so /tmp/r3work/<fixture>
```

Valgrind memcheck command:

```
valgrind --leak-check=full --error-exitcode=99 /tmp/r3work/<fixture>
```

All positive fixtures exited 0 under the 60 s compile cap, 4 GB virtual
memory compile cap, and 10 s run cap. Each positive fixture was compiled with
both `-I talma_collections/lib` and `-I talma_stdlib/lib`. No probe binary,
object, `.clif` output, core file, or interposer source is committed.

## Probe matrix

The `MFL` column is the observed interposer line. `WATCH` is the size-29
allocation count. Every positive fixture has `MALLOC > 0`, `MALLOC == FREE`,
`LIVE == 0`, and a clean Valgrind memcheck summary (`ERROR SUMMARY: 0 errors
from 0 contexts (suppressed: 0 from 0)`), with no `Invalid read`, no `Invalid
write`, and no `definitely lost: [1-9]`.

| fixture | kind | `MFL` line | `WATCH` | Valgrind summary | probe result |
|---|---|---|---|---|---|
| `owned_map_keys.talma` | positive | `MFL 29 29 0` | 3 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; owned `String` keys, equal-key update with two distinct key values, old/new aliases, remove-absent |
| `owned_map_values.talma` | positive | `MFL 70 70 0` | 2 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; owned `String` values in `Map i64 String` and `Map String String`, hit wrapper consume, replace, remove, duplicate equal and shared values |
| `owned_set_string.talma` | positive | `MFL 14 14 0` | 2 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `Set String` duplicate equal insert keeps one key cell and three-node shape, aliases, remove-absent |
| `owned_map_adt.talma` | positive | `MFL 44 44 0` | 3 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `Map String (Option String)` and `Map String (Result String i64)` nested ownership, empty/nullary and `Ok`/`Err` values |
| `owned_wrapper_adt.talma` | positive | `MFL 20 20 0` | 1 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; local `Wrap` and `Pair` fields of `String`, `Option String`, `Result String Error`, `Error`; shared `String` in two fields; empty/nullary/`Err`/`IoError` values |
| `owned_node_list.talma` | positive | `MFL 6 6 0` | 1 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; local recursive `LstS` three nodes, traversal, shared tail alias while both bindings live, empty node, duplicate strings |
| `owned_alias_move.talma` | positive | `MFL 53 53 0` | 4 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; wrapper `Option`/`Result` aliases, persistent map update with old binding valid, remove with old binding live, duplicate equal key replacement, shared `String` in two map values |
| `raw_array_buffer.talma` | positive | `MFL 17 17 0` | 1 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; pinned `Array`/`Buffer` shared backing alias handles, growth, explicit single free, runtime bytes, empty containers |
| `transient_builder_probe.talma` | positive | `MFL 7 7 0` | 2 | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; transient `Buffer` converted by `bufToString`, `bufFree` before return, caller binds/matches/drops `Result String Error` |
| `owned_diag_helper_param.talma` | diagnostic | `MFL 5 1 4` | 1 | not a positive arm; leak expected | exit 0; carried c1/c2 helper-parameter and drop-placement behavior reproduces with `LIVE > 0` |

The diagnostic fixture is not a positive ownership arm. The gate checks that
it compiles, runs, and that its measured `MFL 5 1 4` line is recorded here, in
`talma_r3/FREEZE_READINESS.md`, and in `STATE.md` with owner `compiler/RC
ownership tier`.

Additional transient diagnostic: matching the helper-returned `Result String
Error` binding inside a non-tail `let` body yields `MFL 7 7 0`; matching the
same binding in a `let` initializer yields `MFL 7 5 2` (two live cells). The
positive fixture uses the non-tail body shape. That initializer shape is
consistent with the carried c1/c2 drop-placement finding and is recorded in
`STATE.md`; no compiler change is made.

## Emitted `.clif` symbol evidence

The positive fixtures emit `function %talmaDropString` where a `String` cell is
owned and dropped. Local data fixtures emit local tag/value constructor symbols
and local drop walkers:

```
owned_wrapper_adt.clif:
  function %talmaDropString
  function %talmaDropT$$owned_5fwrapper_5fadt$$Wrap
  function %talmaDropT$$owned_5fwrapper_5fadt$$Pair
  function %tagV$$owned_5fwrapper_5fadt$$MkWrap
  function %tagV$$owned_5fwrapper_5fadt$$MkPair
  function %v$$owned_5fwrapper_5fadt$$MkWrap
  function %v$$owned_5fwrapper_5fadt$$MkPair

owned_node_list.clif:
  function %talmaDropString
  function %talmaDropT$$owned_5fnode_5flist$$LstS
  function %tagV$$owned_5fnode_5flist$$ConsS
  function %tagV$$owned_5fnode_5flist$$NilS
  function %v$$owned_5fnode_5flist$$ConsS
  function %v$$owned_5fnode_5flist$$NilS
```

Map and set fixtures emit the instantiated drop walkers and String drop, for
example `%talmaDropString`, `%talmaDropT$$std_2fmap$$Map$String$i64`,
`%talmaDropT$$std_2fmap$$Map$String$String`,
`%talmaDropT$$std_2fset$$Set$String`, and the `Option`/`Result`/`Error`
walkers for `owned_map_adt` and `owned_alias_move`.

`raw_array_buffer.clif` emits
`%talmaDropT$$std_2farray$$Array` and
`%talmaDropT$$std_2fbuffer$$Buffer`. Both emitted walkers call only
`%talmaDecRc` and `%talmaFree` for the 40-byte handle cell; neither calls
`%talmaDropString` or an element drop walker. The `Array` and `Buffer` data
declarations store `i64` and byte elements only, so the public API cannot own a
`String` or ADT element. The fixture asserts that `arrPush` and `bufPushByte`
return handles with the same backing pointer and different length while
capacity remains, that growth replaces the backing pointer, and that
`arrFree`/`bufFree` is called once per final owning handle.

## Inherited poison and dec-below-zero arms

The inherited G5/G6, T22/T23, and sharing fault arms run unchanged in
`talma_r3/check-step.sh` under the seed-built compiler. They stay green and
printed no `135` or `170` failure. The r3 alias and shared-subtree probes run
under the same seed-built binary and exit 0, not 135 or 170. Poison covers
dropped Talma cells and not raw libc backing stores freed through `arrFree` or
`bufFree`.

## Carried findings and reproducers

- Carried c1/c2 heap-data helper parameter and drop-placement behavior: the
  diagnostic fixture `owned_diag_helper_param.talma` passes a let-bound local
  wrapper, `Option i64`, and `Error` to user helpers and includes the c1
  nested-let shape `(let s "hello" (if (icmpEq (stringLen s) 5) 0 1))`; it
  reports `MFL 5 1 4`, `LIVE > 0`. Owner: `compiler/RC ownership tier`.
  Minimal c1 reproducer remains the `errCode` helper with `(let e (ioError 2)
  ...)` reporting `MFL 1 0 1`. The initializer match transient shape reports
  `MFL 7 5 2`; owner: `compiler/RC ownership tier`.
- Carried `vtFindByTag` cross-type tag collision, extended reproducer: a root
  that imports `std/error` together with `std/map` or `std/set`, or that
  declares a fixture-local non-generic `data` type alongside `std/map`, loses
  the immediate-aware `MapEmpty`/`SetEmpty` tag guard. `Map String Error`
  insert crashes with invalid read at `0xfffffffffffffffd` under Valgrind
  (`MFL` not produced); importing `std/error` alongside `std/map` also crashes
  the `Map String (Option String)` fixture; a local `(data MapErr ...)` or
  `(data Pair ...)` with `std/map` crashes the same way. The r3 fixtures keep
  map/set roots separate from `std/error` and from fixture-local `data`
  declarations, consistent with the carried root-separation constraint. Owner:
  `compiler/monomorphization` tag lookup tier; no compiler change in r3.
- `Map String (Result String Error)` as a map value type fails to compile with
  `polymorphic recursion in type parameters not supported -- deferred
  (type-expr nesting depth exceeded the monomorphization cap; applies to both
  generic data and generic defn)`. The r3 `owned_map_adt` fixture uses
  `Map String (Option String)` and `Map String (Result String i64)` instead;
  the Result-with-Error ownership shape is covered by `owned_wrapper_adt`.
  Recorded for the `compiler/monomorphization` tier.

## Instrument limits

- The interposer counts libc `malloc` and `free` only. It cannot attribute a
  leak to a field; a matching total count does not identify which cell leaked.
- Valgrind memcheck cannot see an RC imbalance that nets to zero; a clean
  memcheck summary does not prove RC balance, and the interposer count is the
  balance check.
- Poison covers dropped Talma cells and not raw libc backing stores freed
  through `arrFree` or `bufFree`.
- The fixed point is blind to library-only modules. `talma_r3` changes no
  compiler source or seed, so gate (5) reports `same` and gate (8) requires
  `clif_B == clif_C`.
- No `heaptrack`, callgrind, or `perf stat` timing measurement was taken;
  `talma_r3` makes no performance claim and no compile-time scaling claim.
