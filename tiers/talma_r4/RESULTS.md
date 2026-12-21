# talma_r4 results: collection failure channel probes

As-built measurement record for `talma_r4/PROPOSAL.md` and the `talma_r4` row
of `talma_prereqs/ARC-PROPOSAL.md` §8.2. The compiler source and frozen seed
are byte-identical to `talma_r3`: `talma_r4/src/compiler.talma` is 12208 lines,
629075 bytes, sha256
`f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`;
`talma_r4/frozen.clif` is 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`.
`talma_r4` makes no performance claim and no compile-time scaling claim.

## Host conditions and commands

Host measurements: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc
(Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus)
2.44`; `Python 3.14.11`; `valgrind-3.28.1`; `perf 7.3.9`; no `heaptrack`.
The host is a shared development host, not a quiet measurement machine; no
timing number is claimed.

Seed build and compile commands (run from the repository root):

```
( ulimit -c 0; ulimit -v 4000000; assembler/target/release/talma_assembler talma_r4/frozen.clif /tmp/r4work/B.o )
cc -o /tmp/r4work/B /tmp/r4work/B.o
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r4work/B -I talma_collections/lib -I talma_stdlib/lib talma_r4/test/<fixture>.talma > /tmp/r4work/<fixture>.clif )
assembler/target/release/talma_assembler /tmp/r4work/<fixture>.clif /tmp/r4work/<fixture>.o
cc -o /tmp/r4work/<fixture> /tmp/r4work/<fixture>.o
( ulimit -c 0; ulimit -v 4000000; timeout 10 /tmp/r4work/<fixture> )
```

The scratch interposer counts libc `malloc` and `free` and prints
`MFL <malloc> <free> <live>`:

```
cc -shared -fPIC -o /tmp/r4work/r4mc.so /tmp/r4work/r4mc.c -ldl
timeout 10 env LD_PRELOAD=/tmp/r4work/r4mc.so /tmp/r4work/<fixture>
```

Fixture-specific run conditions:

- `fallible_args_bytes` passes `alpha beta` so `argc = 3`.
- `fallible_env` runs with `env -u C7UNSET C7VAL=v C7EMPTY=`.
- `fallible_dir` runs in a scratch directory containing only `alpha` and
  `beta`.
- all other positive fixtures run in an empty scratch directory.
- trap fixtures run with `ulimit -c 0` and `timeout 10`.

Valgrind memcheck command:

```
valgrind --leak-check=full --error-exitcode=99 /tmp/r4work/<fixture>
```

All positive fixtures exited 0 under the 60 s compile cap, 4 GB virtual memory
compile cap, and 10 s run cap. Each positive fixture was compiled with both
`-I talma_collections/lib` and `-I talma_stdlib/lib`. No probe binary, object,
`.clif` output, core file, or interposer source is committed.

## Probe matrix

The `MFL` column is the observed interposer line. Every positive fixture has
`MALLOC > 0`, `MALLOC == FREE`, `LIVE == 0`, and a clean Valgrind memcheck
summary (`ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`),
with no `Invalid read`, no `Invalid write`, and no `definitely lost: [1-9]`.

| fixture | kind | `MFL` line | Valgrind summary | probe result |
|---|---|---|---|---|
| `option_result_accessors.talma` | positive | `MFL 15 15 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `Option`/`Result` pattern-match consumption and drop, nested values, `Option String`/`Result String Error`, `argCountR` `Ok` and `Err` |
| `map_channels.talma` | positive | `MFL 21 21 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; empty map lookup `None`, absent remove unchanged, equal-key single entry and value replacement, persistent old binding valid |
| `set_channels.talma` | positive | `MFL 9 9 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; empty set membership 0, absent remove unchanged, duplicate insert single entry, remove and membership |
| `error_variants.talma` | positive | `MFL 12 12 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; all eight `Error` variants with `IoError` payloads 0, 9, 13, `Result`/`Option` wrappers, drop |
| `fallible_args_bytes.talma` | positive | `MFL 35 35 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `argCountR`, `argIntoR`, `stringToBytesR` success, sentinels, bad pointers/lengths, capacity, output unchanged |
| `fallible_io.talma` | positive | `MFL 82 82 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `readOnceR`, `writeAllR`, `open*R`, `closeFdR` success, invalid handles, precheck order, NUL before length cap, errno mapping |
| `fallible_env.talma` | positive | `MFL 45 45 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `envGetR`/`envGetIntoR` unset, empty, value, argument rules, NUL, length cap, capacity error, output unchanged |
| `fallible_path.talma` | positive | `MFL 74 74 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; all five path wrappers success and error variants with output snapshots unchanged |
| `fallible_stat.talma` | positive | `MFL 37 37 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `statPathR`/`lstatPathR` success fields, preconditions, NUL, length cap, ENOENT error, old `Stat` drop |
| `fallible_dir.talma` | positive | `MFL 52 52 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `dirOpenR`, `dirNextIntoR`, `dirCloseR` scratch-cwd success, end `Ok None`, invalid handles, output/cap checks, missing path errno |
| `no_partial_write.talma` | positive | `MFL 101 101 0` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | exit 0; `stringToBytesR` capacity/invalid argument, all five path wrapper errors, `writeAllR` invalid handle/argument, closed-fd `Err IoError` errno 9 `EBADF`, output snapshots unchanged |

Trap fixtures exit `136` with `ulimit -c 0`:

| fixture | trap boundary | observed exit |
|---|---|---|
| `trap_arr_get_oob.talma` | `arrGet` index equal to length | `136` |
| `trap_arr_set_oob.talma` | `arrSet` index equal to length | `136` |
| `trap_arr_new_neg.talma` | `arrNew` negative capacity | `136` |
| `trap_arr_new_cap_big.talma` | `arrNew` capacity `1152921504606846976` | `136` |
| `trap_buf_byte_oob.talma` | `bufByte` index equal to length | `136` |
| `trap_buf_set_byte_oob.talma` | `bufSetByte` index equal to length | `136` |
| `trap_buf_new_neg.talma` | `bufNew` negative capacity | `136` |
| `trap_buf_push_maxlen.talma` | `bufPushByte` at fabricated length `4294967287` | `136` |
| `trap_buf_append_neg.talma` | `bufAppendBytes` negative length | `136` |
| `trap_buf_append_nullsrc.talma` | `bufAppendBytes` null source with positive length | `136` |
| `trap_buf_append_overflow.talma` | `bufAppendBytes` length overflow past `4294967287` | `136` |

## Wrapper mapping and precondition results

The six `fallible_*` fixtures cover all 21 wrappers:

- args/bytes: `argCountR`, `argIntoR`, `stringToBytesR`; `argCountR` `-1` -> `InvalidArgument`, `argIntoR` index `-1` -> `OutOfRange` and bad pointer/cap -> `InvalidArgument`, capacity -> `InsufficientCapacity`; `stringToBytesR` bad pointer/cap -> `InvalidArgument`, capacity -> `InsufficientCapacity`.
- io: `readOnceR`, `writeAllR`, `openReadR`, `openCreateR`, `openAppendR`, `closeFdR`; `readOnceR -1 0 -1` -> `InvalidHandle`; `writeAllR` handle precheck before buffer/length; `open*R` order is invalid argument, embedded NUL, length limit 4095; missing path and closed fd map to `IoError` errno 2 and 9.
- env: `envGetR`, `envGetIntoR`; unset returns `Ok None`, empty value returns `Ok (Some 0)`, value returns `Ok (Some len)`, bad name rules -> `InvalidArgument`, NUL -> `EmbeddedNul`, length cap -> `InsufficientCapacity`, capacity error -> `InsufficientCapacity`.
- path: `pathJoinR`, `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR`; old sentinels `-1`, `-2`, `-3` map to `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` with validation order as recorded.
- stat: `statPathR`, `lstatPathR`; status 0 transfers `Stat`, missing path maps `IoError` errno 2 and drops the old `Stat` cell, preconditions follow argument, NUL, length cap.
- dir: `dirOpenR`, `dirNextIntoR`, `dirCloseR`; handles `d <= 0` -> `InvalidHandle` before output checks for `dirNextIntoR`, end returns `Ok None`, missing path maps `IoError` errno 2, invalid output/cap -> `InvalidArgument`, small output cap -> `InsufficientCapacity`.

No-partial-write results: `stringToBytesR` leaves all 64 output bytes unchanged on `-105` (capacity) and `-101` (invalid argument); all five path wrappers leave the output unchanged on invalid argument, embedded NUL, and insufficient capacity; `writeAllR` invalid handle `-103`, invalid argument `-101`, and closed-fd `Err IoError` `-1009` (`EBADF` errno 9) arms were observed; no bytes-written count or partial-write variant exists.

## Emitted symbol evidence

The compiled `.clif` files emit:

```
%talmaDropString
%talmaDropT$$std_2ferror$$Error
%talmaDropT$$std_2foption$$Option$i64
%talmaDropT$$std_2foption$$Option$String
%talmaDropT$$std_2foption$$Option$T$$std_2foption$$Option$i64
%talmaDropT$$std_2fresult$$Result$i64$T$$std_2ferror$$Error
%talmaDropT$$std_2fresult$$Result$String$T$$std_2ferror$$Error
%talmaDropT$$std_2fstat$$Stat
%talmaDropT$$std_2fresult$$Result$T$$std_2fstat$$Stat$T$$std_2ferror$$Error
%D$$std_2ffallible$$argCountR
%D$$std_2ffallible$$stringToBytesR
%D$$std_2ffallible$$readOnceR
%D$$std_2ffallible$$writeAllR
%D$$std_2ffallible$$pathJoinR
%D$$std_2ffallible$$statPathR
%D$$std_2ffallible$$dirNextIntoR
%v$$std_2fstat$$MkStat
```

The `fallible_*` fixtures emit the wrapper symbols for their domain, and
`fallible_dir` emits `%D$$std_2ffallible$$dirOpenR`,
`%D$$std_2ffallible$$dirNextIntoR`, and `%D$$std_2ffallible$$dirCloseR`.

## Fire-on-fault and before-failing evidence

The r4 gate runs scratch mutations with match-nonempty edits and requires
failure: `stringToBytesR` capacity mapping to `invalidArgument`,
`readOnceR` fd precheck removal, a `fallible_io` sentinel assertion mutation,
`array.talma` `arrGet` guard `icmpGe` to `icmpGt`, `buffer.talma` `bufByte`
guard `icmpGe` to `icmpGt`, and a `fallible.talma` `pathJoinR` error-path
partial write. Observed failures are recorded in
`talma_r4/FREEZE_READINESS.md`.

## Instrument limits

- The interposer counts libc `malloc` and `free` only. It cannot attribute a
  leak to a field; a matching total count does not identify which cell leaked.
- Valgrind memcheck cannot see an RC imbalance that nets to zero; a clean
  memcheck summary does not prove RC balance, and the interposer count is the
  balance check.
- Trap fixtures exit by design with `136` and are not memcheck-clean arms.
- Poison covers dropped Talma cells and not raw libc backing stores.
- `envGetR` returns a libc-owned pointer whose lifetime is not measured by the
  heap interposer.
- The `Stat` cell is allocated per call and is transferred or dropped by the
  stat wrappers.
- The fixed point is blind to library-only modules. `talma_r4` changes no
  compiler source or seed, so gate (5) reports `same` and gate (8) requires
  `clif_B == clif_C`.
- No `heaptrack`, callgrind, or `perf stat` timing measurement was taken;
  `talma_r4` makes no performance claim and no compile-time scaling claim.
