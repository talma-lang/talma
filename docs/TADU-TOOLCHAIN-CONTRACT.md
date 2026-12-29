# Tadu toolchain contract

## Location and authority

This file is the authoritative external toolchain contract required by
`docs/TOOL_LANGUAGE_PLAN.md`. It is recorded in the Talma repository
(`talma-public`). The downstream `/home/hakim/Projects/tadu` repository
consumes the Talma toolchain at pinned commit
`598a9666c9381cdff89692deeccda174c8f54944`.

A later Talma commit whose `docs/` changes leave the toolchain file hashes in
"Pinned toolchain identity" unchanged still matches the pinned toolchain
inputs. The commit identifier names the recorded baseline; the hashes identify
the toolchain inputs.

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
`598a9666c9381cdff89692deeccda174c8f54944`, so a descendant commit with
unchanged toolchain file hashes remains valid. `tadu` copies no Talma source
and adds no compiler, library, or platform source to either repository.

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
