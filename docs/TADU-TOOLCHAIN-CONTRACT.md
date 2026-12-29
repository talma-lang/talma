# Tadu toolchain contract

## Location and authority

This file is the authoritative external toolchain contract required by
`docs/TOOL_LANGUAGE_PLAN.md`. It is recorded in the Talma repository
(`talma-public`). The downstream `/home/hakim/Projects/tadu` repository
consumes the Talma toolchain at pinned commit
`598a9666c9381cdff89692deeccda174c8f54944`.

Any later Talma commit whose changes leave the five pinned toolchain file
hashes and the seed in "Pinned toolchain identity" unchanged remains valid
toolchain input. The commit identifier names the recorded baseline; the hashes
and seed identify the toolchain inputs.

## Pinned toolchain identity

The pinned toolchain files and values were measured in the Talma checkout with
`sha256sum` and `wc -c` at commit
`598a9666c9381cdff89692deeccda174c8f54944`.

| item | pinned value |
|---|---|
| Talma commit | `598a9666c9381cdff89692deeccda174c8f54944` |
| Rust channel | `1.99.1` from `rust-toolchain.toml` |
| Cranelift crates | `cranelift-codegen`, `cranelift-module`, `cranelift-native`, `cranelift-object`, `cranelift-reader` at `0.138.2` from `assembler/Cargo.toml` and `assembler/Cargo.lock` |
| `target-lexicon` | `0.13` from `assembler/Cargo.toml`, resolved to `0.13.6` in `assembler/Cargo.lock` |
| seed `current/frozen.clif` | 1,594,736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` |
| `talma_build.sh` | sha256 `af27bf3eb00111322dcdffd46531764c2773d32cefa62547c598b25d98c13c5b` |
| target identifier | `linux-glibc-x86_64` |

Pinned file hashes:

| path | sha256 |
|---|---|
| `rust-toolchain.toml` | `5a7b7b624394e3ece3fb4c9e0391aa400eeebf7a7a1efd18e74c5b68b71cd65e` |
| `assembler/Cargo.toml` | `f0f7342052017bc8ffce0d78967e39f7f64d77b4dc05d363c66ba1883f4c3c5c` |
| `assembler/Cargo.lock` | `8ae9eb9163bf7fa3f1f4f18125e38b7ae6f4a0f6aff21dc1e49d3657572357c6` |
| `current/frozen.clif` | `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` |
| `talma_build.sh` | `af27bf3eb00111322dcdffd46531764c2773d32cefa62547c598b25d98c13c5b` |

## Build, assemble, and link commands

Run the build sequence from the pinned Talma checkout root:

1. Build the assembler:

   ```sh
   cargo build --release --locked --manifest-path assembler/Cargo.toml
   ```

2. Assemble `current/frozen.clif` to a scratch object with
   `assembler/target/release/talma_assembler`, then link the compiler with
   `cc`. This is the sequence in `tests/check.sh`, with `<scratch>` naming its
   temporary directory:

   ```sh
   assembler/target/release/talma_assembler current/frozen.clif <scratch>/child.o
   cc -o assembler/target/release/talma_compiler <scratch>/child.o
   ```

3. Compile, assemble, and link a Talma root:

   ```sh
   bash talma_build.sh --target linux-glibc-x86_64 <root.talma> -o <output>
   ```

`talma_build.sh` adds `platform/lib/targets/linux-glibc-x86_64`,
`platform/lib`, `collections/lib`, and `stdlib/lib` as include roots when
`--target linux-glibc-x86_64` is given. It applies `ulimit -v 4000000` to the
compiler and assembler invocations. It links the object file with `cc`
dynamically.

## How tadu consumes the Talma toolchain

`tadu` lives in a separate repository. Its build script reads the pinned Talma
checkout from `TALMA_ROOT`, default `/home/hakim/Projects/talma-public`. It
verifies the five file hashes and the seed size recorded in "Pinned toolchain
identity", then invokes
`bash talma_build.sh --target linux-glibc-x86_64 <root.talma> -o <output>`.
The hash verification does not require `TALMA_ROOT` `HEAD` to equal
`598a9666c9381cdff89692deeccda174c8f54944`, so any later Talma commit whose
changes leave the five pinned toolchain file hashes and the seed unchanged
remains valid toolchain input. `tadu` copies no Talma source and adds no
compiler, library, or platform source to either repository.

## Deterministic output contract for the first functional slice

The first functional slice is increment 2. It is not implemented in increment
1.

- Invocation: `tadu <root>` with one existing generated-tree root path argument
  without a trailing slash. The walk is single-threaded and recursive.
- Generated trees contain only directories and regular files, with no
  symlinks, hard links, or unreadable entries.
- Stdout is exactly `<apparent_bytes>\t<root>\n`: the decimal sum of `st_size`
  over regular files below the root, then one tab, then the root argument bytes
  as given, then a newline. Stderr is empty on success and the exit status is
  0.
- On the generated trees this stdout equals `du -sb -- <root>` byte-for-byte.
- The first slice has no per-directory aggregation, sorting, or error-reporting
  mode. Those wait until the first slice passes parity.

## Increment 3 per-directory listing contract

- Summary mode `tadu <root>` is unchanged from increment 2: exactly one root
  argument, stdout `<apparent_bytes>\t<root>\n`, exit 0, and empty stderr. Any
  failure exits 1 with empty stdout and empty stderr.
- Listing mode `tadu -d <root>` takes exactly two arguments after the program
  (`-d` and a root without a trailing slash). It performs a single-threaded
  recursive walk over generated trees. Stdout has one line per directory,
  including the root, formatted `<subtree_bytes>\t<path>\n`. `<subtree_bytes>`
  is the sum of `st_size` over regular files recursively below that directory;
  directory entry sizes are excluded. `<path>` is the root argument bytes as
  given for the root and root + `/` + relative components for descendants.
  Lines are sorted ascending by full path bytes using unsigned byte order
  (`LC_ALL=C` bytewise). Stderr is empty and the exit status is 0.
- GNU `du` parity for `-d` is exact byte equality against
  `du -b -- <root> | LC_ALL=C sort -t $'\t' -k2,2` on generated trees. Summary
  parity remains `du -sb -- <root>`.
- The Rust peer `peers/tadu.rs` supports both summary and `-d` with the same
  stdout, stderr, and exit contracts. It is compiled with `rustc -O` using
  Rust `1.99.1` (`RUSTUP_TOOLCHAIN=1.99.1`).
- Error reporting: in `-d` mode an invocation error (missing or extra operand)
  writes empty stdout and exactly `tadu: usage\n` to stderr and exits 1. Any
  walk, input, IO, path, or depth error detected before output writes empty
  stdout and exactly `tadu: walk error <root>\n` to stderr and exits 1.
  Summary mode retains its empty-stderr failure contract. GNU `du` is compared
  on success trees; `tadu` and the Rust peer must match the error contract on
  error fixtures.
- Limits: path length limit 4095 bytes and depth guard 16 as in increment 2.
  Exceeding either is a walk error. Output may use `Buffer`; allocated arrays
  and buffers are freed on success and failure to keep live counts visible.
- Allocation finding: the `dir_scan` allocation-free label stays falsified and
  recorded; it is not relabeled. `dir_agg` uses existing allocating collections
  where needed; interposer counts are recorded for child and parent where
  measured, and a nonzero count is recorded, not hidden. No timing threshold
  or CI timing assertion applies to the `dir_agg` record.

## Increment 4 raw directory iteration contract

- Talma main commit `3cf3d4db97b68256a3b8cfca5becf68e4865ad9e` adds
  `stdlib/lib/std/dirraw.talma`; `tadu` consumes that module, which provides
  `dirOpenRaw`, `dirNextIntoRaw`, and `dirCloseRaw`.
- The summary walk (`tadu <root>`) and the listing walk (`tadu -d <root>`) both
  use `dirOpenRaw`, `dirNextIntoRaw`, and `dirCloseRaw`. `tadu` removes the
  `std/dir` import. Output bytes, bytewise path sorting, error lines, exit
  statuses, the 4095-byte path limit, the depth guard 16, `statPathInto`, and
  static buffers are unchanged from increment 3.
- The immediate parent `tadu` commit for increment 4 is
  `f7ca4052755609bd47ff18e3e89e14591548b629`. The increment 2/3 falsified
  40-malloc `dir_scan` result stays historical at that parent commit and is not
  relabeled.
- Increment 4 `dir_scan` interposer result: the expected child summary
  interposer counts are `0/0/0/0` (malloc/free/live/requested bytes) if the raw
  walk path holds. A nonzero child summary count is recorded as a falsifying
  result and is not hidden.
- `dir_agg` still records nonzero `Buffer` and `Array` allocations for the
  listing walk; its interposer malloc/free/live/requested counts are recorded for
  child and parent separately, and a nonzero count is recorded, not hidden.
- No timing threshold or CI timing assertion applies to the increment 4 record.

## Peers and parity protocol

`tadu` and its peers are measured on the same host and in the same session.

- GNU `du`: `du -sb -- <root>`. Record `du --version` from the host.
- Rust peer: one Rust source compiled with `rustc -O` using Rust `1.99.1`,
  with the same walk semantics and the same exact stdout bytes. Record the
  peer source path when increment 2 lands and record any flag difference.
- Generated trees match the fixed layout and sizes recorded for `dir_walk` in
  `benchmarks/workloads/README.md`: layout `a0..a2/b0..b3/c0..c1`, file sizes
  `1+((i*37+11)%97)`, sizes 1024, 4096, and 16384 files, generated outside the
  timed region.
- Before timing, compare `tadu`, GNU `du`, and Rust peer stdout byte-for-byte
  with `cmp` at every size. Any mismatch aborts before timing.
- Measurement protocol: quiet-host check with no process above 5% CPU; one
  warm-up and N=9 timed runs with `python3 time.perf_counter` around one process
  lifecycle; 60 s `SIGALRM` watchdog; `RLIMIT_AS` 32 GB for runs and 4 GB for
  compiles; `RLIMIT_CPU` 60 s; report every trial, minimum, median, maximum, and
  population variance; ratios use medians; record host, kernel, CPU, peer
  versions, commands, caps, output equality, and instrument limits.

## Benchmark row definitions for the first slice

No timing threshold, CI timing assertion, or waiver applies.

- `dir_scan`: wall time of the raw recursive directory/stat walk over the
  generated trees at the three sizes, plus `LD_PRELOAD` malloc/free/live counts
  from the interposer described in `docs/PERFORMANCE_DISCIPLINE.md`. A nonzero
  allocation count falsifies the allocation-free label and is recorded as a
  result.
- `startup_size`: cold-start wall time of `tadu <empty-root>` under the same
  warm-up and N=9 protocol, plus linked executable `.text` and `.rodata` bytes
  from `size -A build/tadu` and dynamic-linkage evidence from `ldd build/tadu`
  showing no static glibc.

## Non-claims and falsifiers

Increment 1 records this contract and a minimal scaffold only. It implements no
walk, records no benchmark measurements, and makes no performance claim.

Falsifiers:

- A first-slice output mismatch against GNU `du` or the Rust peer falsifies the
  output contract label.
- A nonzero `dir_scan` allocation count falsifies the allocation-free label and
  is recorded as a result.
- Static glibc linkage falsifies the dynamic-linkage label for `startup_size`.
