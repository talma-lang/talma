# Talma backend and assembler note

## Current status

The upgrade described below is delivered: `assembler/` pins Cranelift 0.137.1,
root `rust-toolchain.toml` pins Rust 1.99.1, `TALMA_ASM_OPT_LEVEL` and the
`define_function` error format are implemented, and `assembler/check-step.sh`
runs in CI. The current correctness gate is `bash current/check-step.sh` and
the current tier is `talma_k4` with frozen seed `current/frozen.clif` (1275431
bytes, sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`),
byte-identical to retained `tiers/talma_k3/frozen.clif` (copy identity 20/20
for compiler sources and seed, seed delta 0); `talma_k4` changes no compiler
source, loader, or seed, adds `benchmarks/workloads/`, resolves `F037` and
`F051`, and adds gate arms `K4a`, `K4b`, `K4c`, `K4d` and
`current/test/workload_benchmark_policy.py`. Retained `tiers/talma_k3/` is the
literal, tuple, and F3 defect closure tier: it resolves `F069`, `F077`, `F013`,
and `F061` with gate arms `K3a`-`K3f` and records the parent-versus-child delta
in `tiers/talma_k3/COMPILER_BENCHMARK.md`, byte-identical to
`current/COMPILER_BENCHMARK.md`. Retained `tiers/talma_k2/` has frozen seed
`tiers/talma_k2/frozen.clif` (1266105 bytes, sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`) and its
compiler RC and drop-placement closure resolves `F020`, `F027`, `F045`, and
`F065` with gate arms `K2a`-`K2f`. The tier map holds 58 previous retained tiers including `tiers/talma_k3/`, `tiers/talma_k2/`, and `tiers/talma_k1/` (retained `tiers/talma_k3/` keeps the 57 previous retained tiers count). Retained `tiers/talma_k1/` preserves the
prior seed chain with 1232448 bytes and sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, a
byte-identical copy of `tiers/talma_h1/frozen.clif`, `tiers/talma_d1/frozen.clif`
(1232448 bytes, same sha256), a
byte-identical copy of `tiers/talma_x7/frozen.clif` (`talma_x7` closure record seed),
`tiers/talma_x6/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), and
`tiers/talma_x5/frozen.clif` (1232448 bytes, same sha256), the retained complete-DAG
loader extraction seed from the `talma_x4` parent seed. The CI `check` job has
a 20-minute timeout and `platform-arm64` has a 15-minute timeout. The current
h2 seed is byte-identical to `tiers/talma_d1/frozen.clif`, byte-identical to `tiers/talma_x7/frozen.clif`,
byte-identical to `tiers/talma_x6/frozen.clif`,
and byte-identical to `tiers/talma_x5/frozen.clif`; it is not byte-identical to
`tiers/talma_x4/frozen.clif` (1230571 bytes, sha256
`60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`, the
retained x4 middle/back-end seed and `tiers/talma_x4/check-step.sh` gate),
`tiers/talma_x3/frozen.clif` (1227801 bytes, the retained x3 front-end seed and
`tiers/talma_x3/check-step.sh` gate), `tiers/talma_x2/frozen.clif` (1225483 bytes, the
retained x2 modular seed), `tiers/talma_l1/frozen.clif`, `tiers/talma_x1/frozen.clif`,
`tiers/talma_r10/frozen.clif`, `tiers/talma_r8/frozen.clif`, `tiers/talma_r7/frozen.clif`,
`tiers/talma_r6/frozen.clif`, `tiers/talma_r5/frozen.clif`, `tiers/talma_r4/frozen.clif`,
`tiers/talma_r3/frozen.clif`, `tiers/talma_r2/frozen.clif`, `tiers/talma_r1/frozen.clif`, or
`tiers/talma_o6/frozen.clif`. The current tier records are
`current/PROPOSAL.md` and `current/FREEZE_READINESS.md`; retained records
include `tiers/talma_h1/PROPOSAL.md`, `tiers/talma_h1/FREEZE_READINESS.md`,
`tiers/talma_h1/check-step.sh`, `tiers/talma_h1/frozen.clif`, the retained `tiers/talma_h1/`
tier, `tiers/talma_d1/PROPOSAL.md`, `tiers/talma_d1/FREEZE_READINESS.md`, and the decision record
`arcs/surface/SURFACE-DECISION.md`; retained records also include
`tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`,
`tiers/talma_x7/check-step.sh`, `tiers/talma_x7/frozen.clif`,
`arcs/compiler/ARC-CLOSURE.md`,
`tiers/talma_x6/PROPOSAL.md`, `tiers/talma_x6/FREEZE_READINESS.md`,
`tiers/talma_x6/check-step.sh`, `tiers/talma_x6/frozen.clif`, `tiers/talma_x5/PROPOSAL.md`,
`tiers/talma_x5/FREEZE_READINESS.md`, `tiers/talma_x5/check-step.sh`, `tiers/talma_x4/PROPOSAL.md`,
`tiers/talma_x4/FREEZE_READINESS.md`,
`tiers/talma_x3/PROPOSAL.md`, `tiers/talma_x3/FREEZE_READINESS.md`,
`tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`,
`tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`,
`tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The
"Current state at baseline" and "Upgrade plan" sections below are the
pre-upgrade decision record.

## Status, authority, and boundary

This note records the plan for the cross-cutting arc "Backend, Cranelift, and
assembler maintenance (Talma side)" in `docs/TOOL_LANGUAGE_PLAN.md`
(cross-cutting arcs section). It is the note the plan requires before any implementation.
This increment creates only this file; it changes no assembler source, Cargo
manifest or lock, toolchain file, CI, compiler source, frozen seed, README, or
tier gate.

`assembler/` is Talma's canonical `talma_assembler` crate (binary name
`talma_assembler`). It reads Cranelift IR text plus optional `;@` directives
and writes a linkable object file:

```
talma_assembler <input.clif> <output.o>
```

The input contract is the `.clif` text accepted by
`cranelift-reader::parse_functions` plus three optional comment-prefixed
directives scanned before parsing (`assembler/README.md`, `assembler/src/main.rs`):

- `;@data <name> "<bytes>"` defines static data bytes with escapes `\n`, `\0`,
  `\\`, and `\"`.
- `;@externfunc <name> (<arg-types>) -> <ret-type>` declares an imported
  function with a C ABI signature.
- `;@externdata <name>` declares an imported data symbol.

Function and data references use `%name` form in directives and function
lists. The assembler rewrites `%name` to Cranelift's numeric form `u0:N` for
functions and `u1:N` for data before parsing. Externs are declared before
locals in each namespace, in directive order; locals follow in source order,
and the indices match the `declare_function` and `declare_data` call order
(`assembler/src/main.rs:1-26`).

The build chain is compiler to CLIF text, `talma_assembler` to object file, and
`cc` to executable (`README.md` Build section). The assembler fails closed with
nonzero exit and a `talma_assembler: <error>` line on stderr. The error variants
are `Argv`, `Io`, `Directive`, `Symbol`, `Parse`, and `Cranelift`
(`assembler/src/main.rs:54-87`).

No the reference project change is made. `<reference-checkout>/talma/assembler`
is read-only reference for this work.

## Current state at baseline

Baseline commit: `861fb15a8cf793e8d64fd384eba161ff4248aedd`.

Measured from the tree at baseline:

- `assembler/Cargo.toml` pins `cranelift-codegen`, `cranelift-module`,
  `cranelift-native`, `cranelift-object`, and `cranelift-reader` at `"0.132"`
  (lines 13-17), `target-lexicon = "0.13"` (line 18), and release profile
  `opt-level = 3`, `lto = "thin"` (lines 20-22).
- No `rust-toolchain.toml` exists in the Talma tree.
  `find . -name 'rust-toolchain*' -not -path './assembler/target/*'` returned no
  output.
- `.github/workflows/ci.yml` uses `dtolnay/rust-toolchain@stable` (line 15),
  runs `cargo build --release --locked --manifest-path assembler/Cargo.toml`
  (line 16), then runs `bash tiers/talma_m8/check-step.sh` (line 17).
- The current correctness gate is `bash tiers/talma_m8/check-step.sh`.
- `tiers/talma_m8/frozen.clif` is 1104842 bytes with sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`
  (`wc -c tiers/talma_m8/frozen.clif`, `sha256sum tiers/talma_m8/frozen.clif`).

Measured MSRV from the crate manifests in the local cargo registry
(`<cargo-registry>/index.crates.io-1949cf8c6b5b557f/`):

```
$ grep -n '^rust-version' .../cranelift-codegen-0.132.1/Cargo.toml
14:rust-version = "1.93.0"
$ grep -n '^rust-version' .../cranelift-codegen-0.137.1/Cargo.toml
14:rust-version = "1.97.0"
```

Local toolchain state measured with `rustc --version` and
`rustup toolchain list`: active rustc is 1.93.0, and rustup has 1.99.1
installed. the reference project's root `<reference-checkout>/rust-toolchain.toml`
contains:

```toml
[toolchain]
channel = "1.99.1"
```

## Reference copy delta

Measured with:

```
$ diff -ru --exclude=target --exclude=Cargo.lock \
    assembler <reference-checkout>/talma/assembler
$ diff -u assembler/Cargo.lock \
    <reference-checkout>/talma/assembler/Cargo.lock
$ diff -rq assembler/tests/golden \
    <reference-checkout>/talma/assembler/tests/golden
```

The reference copy differs from the Talma copy in four files: `Cargo.toml`,
`Cargo.lock`, `src/main.rs`, and `README.md`. `tests/golden` is unchanged
(`diff -rq` exit 0). The changes are:

- `Cargo.toml`: the five Cranelift dependencies change from `"0.132"` to
  `"0.137.1"` (reference lines 13-17); `target-lexicon = "0.13"` is unchanged;
  an empty `[workspace]` table is added at line 24.
- `Cargo.lock`: package count changes from 48 to 49
  (`grep -c '^name = '`), all 15 `cranelift*` packages resolve to `0.137.1`,
  `mach2` 0.6.0 is the added package, and many transitive package versions
  change.
- `src/main.rs` has exactly two hunks. In `make_isa`, the reference reads
  `FUNGAL_ASM_OPT_LEVEL` (default `speed`; accepts `none`, `speed`, and
  `speed_and_size`; an invalid value returns
  `AssemblerError::Directive { line: 0, ... }`) and passes it to
  `flag_builder.set("opt_level", ...)` (reference lines 494-512; Talma
  baseline `opt_level` is at `assembler/src/main.rs:494`). In
  `define_local_functions`, the `define_function` error formats with
  `{e:#?}` instead of `{e}` (reference line 668; Talma baseline line 651).
- `README.md`: adds an "Optimisation level" section (reference line 27) that
  names `FUNGAL_ASM_OPT_LEVEL` and the reference project's `talma/bet-measure.sh`.

Talma carries the Cranelift 0.137.1 dependency change and regenerated
`Cargo.lock`. Talma adapts the opt-level override to `TALMA_ASM_OPT_LEVEL` and
adapts the README section to Talma names without the the reference project instrument path.
Talma carries the `{e:#?}` change only at the `define_function` site. Talma
omits the `[workspace]` table.

Reference-binary behavior measured with the existing reference build
`<reference-checkout>/talma/assembler/target/release/talma_assembler`
(the environment variable below is the reference name; the Talma-side name is
recorded in the upgrade plan):

```
$ $NEW <repo>/tiers/talma_m8/frozen.clif new.o          # exit 0, 539472 bytes
$ FUNGAL_ASM_OPT_LEVEL=none $NEW .../frozen.clif new_none.o            # exit 0, 550024 bytes
$ FUNGAL_ASM_OPT_LEVEL=speed $NEW .../frozen.clif new_speed.o          # exit 0, 539472 bytes
$ FUNGAL_ASM_OPT_LEVEL=speed_and_size $NEW .../frozen.clif new_sas.o   # exit 0, 539472 bytes
$ FUNGAL_ASM_OPT_LEVEL=bogus $NEW .../frozen.clif new_bogus.o          # exit 1
talma_assembler: line 0: FUNGAL_ASM_OPT_LEVEL must be none, speed, or speed_and_size (got bogus)
$ cmp new.o new_speed.o                                                 # exit 0
```

The 0.132.1 source has no environment read, and measured with
`FUNGAL_ASM_OPT_LEVEL=bogus` the old binary exits 0 and produces an object
byte-identical to its default output.

## Upgrade plan (delivered in the upgrade increment)

Settled decisions recorded for the upgrade increment:

- Upgrade target is Cranelift 0.137.1, the reference-validated version. A later
  version is not chosen without a new MSRV check and a new CLIF drift check.
- Toolchain pin is Rust 1.99.1 at repository root (`rust-toolchain.toml`),
  matching the the reference project reference toolchain and satisfying the 1.97.0 MSRV of
  `cranelift-codegen-0.137.1`. CI names 1.99.1 explicitly instead of using
  `dtolnay/rust-toolchain@stable`.
- The opt-level environment variable on the Talma side is
  `TALMA_ASM_OPT_LEVEL`. Accepted values are `none`, `speed`, and
  `speed_and_size`; the default is `speed`; any other value exits nonzero with
  a fail-closed error naming the variable and accepted values. The the reference project
  environment name and the the reference project `talma/bet-measure.sh` path are not carried.
- The error-format change applies only to the `define_function` error site in
  `define_local_functions`. Other error sites remain unchanged; reconsidering
  them is an open finding.
- The empty `[workspace]` table is a the reference project root-workspace accommodation and is
  not carried into Talma. Revisit only if Talma gains a root Cargo workspace.
- `tiers/talma_m8/check-step.sh` remains the correctness gate at the upgrade
  increment and stays unchanged. No new tier directory is chartered. The
  upgrade increment adds `assembler/check-step.sh`, run by CI after the
  assembler build.
- The README update in the upgrade increment documents `TALMA_ASM_OPT_LEVEL`
  without the the reference project instrument path.

## CLIF drift and gate obligation

Measured with the reference 0.137.1 binary:

```
$ $NEW <repo>/tiers/talma_m8/frozen.clif new.o      # exit 0, 539472 bytes
$ cc -o newM8 new.o                                                # exit 0
$ ( ulimit -v 4000000; ./newM8 < <repo>/tiers/talma_m8/src/compiler.talma > out.clif )  # exit 0
$ wc -c out.clif                                                   # 1104842
$ cmp out.clif <repo>/tiers/talma_m8/frozen.clif    # exit 0, byte-identical
$ sha256sum out.clif
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  out.clif
```

The compiler was invoked in stdin mode, matching the invocation used by
`tiers/talma_m8/check-step.sh`. The reference 0.137.1 binary assembled the seed,
`cc` linked the object, the resulting compiler compiled
`tiers/talma_m8/src/compiler.talma`, and its output matched `tiers/talma_m8/frozen.clif`
byte for byte at 1104842 bytes.

The old 0.132.1 binary emitted a 539680-byte object for the same seed; the
reference 0.137.1 binary emitted 539472 bytes. That 208-byte size difference is
a Cranelift version difference and not a performance claim.

The full `bash tiers/talma_m8/check-step.sh` run under the 0.137.1 assembler remains
an acceptance gate for the upgrade increment. It was not run for this
documentation-only increment because this increment changes no compiled
artifact.

## Regression test plan

Each planned test has a before-failing arm against the baseline state and a
fire-on-fault arm that corrupts or removes the guarded behavior.

- Dependency check: `assembler/Cargo.lock` resolves the five direct Cranelift
  dependencies and all 15 `cranelift*` packages to `0.137.1`. Before-failing on
  baseline: the lock resolves them to `0.132.1`. Fire-on-fault: revert one
  Cranelift dependency to `0.132` and regenerate the lock; the version check
  fails.
- Toolchain check: root `rust-toolchain.toml` requests `1.99.1` and CI names
  `1.99.1`. Before-failing on baseline: no file exists and CI uses `stable`.
  Fire-on-fault: change the channel to another version, or change CI back to
  `stable`; the check fails.
- Opt-level positive arm: with the upgraded assembler,
  `TALMA_ASM_OPT_LEVEL=none` exits 0 and produces an object byte-different from
  the default on `tiers/talma_m8/frozen.clif`; the default equals `speed`;
  `speed_and_size` is accepted. Before-failing on baseline: the old binary
  ignores the variable, and measured reference behavior confirms the old binary
  produces the same object for default and bogus settings. Fire-on-fault:
  remove the environment override so `opt_level` is always `speed`; the `none`
  object equals the default object and the test fails.
- Opt-level failure arm: `TALMA_ASM_OPT_LEVEL=bogus` exits nonzero and stderr
  names `TALMA_ASM_OPT_LEVEL` and the accepted values. Before-failing on
  baseline: the old binary exits 0. Fire-on-fault: remove the validation; the
  message no longer names the variable and accepted values, and the test fails.
- Error-format arm: a CLIF verifier-failure fixture exits nonzero and stderr
  contains the expanded `VerifierError` detail. The measured fixture is:

  ```
  function %f() -> i64 system_v {
  block0:
      v0 = iconst.i32 1
      return v0
  }
  ```

  Old stderr is
  `talma_assembler: define_function: in %f: Compilation error: Verifier errors`
  (exit 1). Reference stderr is multi-line and contains `VerifierError` and
  `message: "result 0 has type i32, must match function signature of i64"`
  (exit 1). Before-failing on baseline: old stderr lacks the detail.
  Fire-on-fault: revert `{e:#?}` to `{e}`; the detail check fails.

## Measurement statement

This increment changes no runtime or compiler pass. It checked the reference
copy diff, the MSRV fields, local toolchain facts, the reference-binary CLIF
drift result, object sizes, and the error-format fixture. No performance
measurement applies to this increment.

The upgrade increment makes no performance claim unless measured under
`docs/PERFORMANCE_DISCIPLINE.md` with the instrument, command, and conditions
recorded. Gates use the default `speed` setting.

## Banked options and open items

Banked options from `docs/TOOL_LANGUAGE_PLAN.md` (cross-cutting arcs and open
items sections), with no schedule:

- Direct emission.
- A Talma-written assembler or object writer.
- A second backend.
- WASM.

Open items:

- Positional root path finding is pre-existing and not fixed in this increment.
  Measured with the 0.137.1 assembler-built `M8` under `ulimit -v 4000000` from
  the repository root, `./M8 tiers/talma_m8/src/compiler.talma` exits 1 with
  `tier11: tiers/talma_m8/src/compiler.talma:642:4: duplicate local name: FnSig`,
  while stdin mode (`./M8 < tiers/talma_m8/src/compiler.talma`) exits 0 and
  reproduces `tiers/talma_m8/frozen.clif` byte for byte (1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`). Compiler
  source is unchanged in this increment.
- The `[workspace]` omission stays settled unless Talma gains a root Cargo
  workspace.
- Error sites outside `define_function` remain unchanged in the upgrade
  increment and are an open finding if reconsidered.
- A later, separate assessment may consider the reference project consuming the Talma
  assembler. No the reference project edit, dependency, or sync is made now.

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k36` tier is the gate architecture tier. It rotates `talma_k35` into retained `tiers/talma_k35/` as an exact copy with copy identity 102/102 and 102 pinned sha256 rows, leaving 89 retained tiers in `tiers/`, and keeps 82 files in `current/`. It changes 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma`), and keeps `current/frozen.clif` at 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; `current/src/compiler.talma` sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`, `current/lib/cmp/base.talma` sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/lib/cmp/loader.talma` sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f` stay byte-identical to `tiers/talma_k35/`, so no compiler source or seed changed and no compiler pass or translation rule changed. The tier adds `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`; the active gate runs the current behavioral regression suite, the frozen-history manifest audit `current/frozen_history_audit.py` with fixed-record evidence, the consolidated live policy suite, mechanism self-test `B-GATE-MECH`, and current-tier certification arm `K36a`; retired historical per-tier K1a-K35d arms leave the active path with one-to-one replacements recorded in `current/GATE_ARCHITECTURE.md`, and there is no ownership release rung. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, `OUTCOME T-C3=not met`, and no timing threshold and no CI timing assertion are added.

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 90 retained tiers), keeps 83 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`) adds `mlFreeStoredCellsGo`, `mlFreeStoredCells`, `mlFreeModuleStoredCellsGo`, and `mlReleaseStoredRecords` and calls `mlReleaseStoredRecords ctx` at the end of `mlLoadProgram` after the `tp`, `tl`, and `srcs` captures; the parent `tiers/talma_k36/lib/cmp/loader.talma` sha256 is `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k36/`; the tier adds `current/test/loader_stored_records_release.py` (emitting `K37 RELEASE OK`), the capability-named runner carried by `B-STORED-RECORDS`, and gate certification `K37a`, with no per-tier release policy copy. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`; the immediate-parent fixed point from `tiers/talma_k36/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. The stored export-name 4-tuple cells (`mlCollectExportNamesGo`) at `mod + 48`, extern-name 2-tuple cells (`mlCollectExternName`) at `mod + 80`, and external-table 3-tuple cells (`mlMergeExternForm`) at `ctx + 56` move from parent rows `454/14528`, `23/368`, and `9/216` (454 blocks / 14,528 bytes, 23 blocks / 368 bytes, 9 blocks / 216 bytes; 486 blocks / 15,112 bytes, compact 486/15112) to 0/0 with isolated same-input good-versus-fault delta 486/15112 and per-site deltas 454/14528, 23/368, and 9/216; parent self-compile totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` and child totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`. Fixed-input `current/test/k14_select_probe.talma` releases 6 blocks / 120 bytes per cycle (compact 6/120; `mlCollectExternName` 3/48 and `mlMergeExternForm` 3/72; it exercises no export-name forms), the data-bearing k9 arm is 32/840, the inline k11 arm is 31/816, and the stdin control is 0/0; output equality is `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) for k14, `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) for stdin, `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) for k9, and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) for k11, with zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. Fault compilers removed_all, removed_export_names, removed_extern_names, removed_extern_table, double_free (Valgrind 1/1), and before_read (Valgrind 2270/5) fail as expected; child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 parent pin is 21/5, and the k22 reverted-fix pin is 30811/52; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak cleanliness is asserted. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k37 self-compile median 0.188478 s to 0.170555 s (`-9.51%`), peak RSS 120788 KiB to 115636 KiB, malloc 2519788 to 2508929, `self-compile free` 55 to 19031 (`+34501.82%`) under the single `self-compile free` exemption, live 2519733 to 2489898, and requested bytes 90309592 to 90264696, with no non-free metric above 10%; no compiler pass or translation rule changed. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md`; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k37 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; stale element pointers remain in the open `raw_buf_list` debt under the `raw_buf_list` process-lifetime owner contract; no timing threshold and no CI timing assertion are added.

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; the repository holds 91 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) adds `mlFreeEntryCellsGo`, `mlFreeEntryCells`, `mlFreeModuleAllocRecordsGo`, `mlFreeContextRecord`, and `mlReleaseAllocRecords`, frees each fresh mapping entry cell once from `mod + 56` and `mod + 64`, frees each module record once through the `ctx + 16` order list, and frees the context record once in both the file and stdin branches; the parent `tiers/talma_k37/lib/cmp/loader.talma` sha256 is `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k37/`; the tier adds `current/test/loader_alloc_records_release.py` (emitting `K38 RELEASE OK`), the capability-named runner carried by `B-LOADER-ALLOC-RECORDS`, and gate certification `K38a`, with no per-tier release policy copy. `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`; the immediate-parent fixed point from `tiers/talma_k37/frozen.clif` (1364180 bytes, sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. Parent k37 stored loader record rows remain 0/0 and parent k37 `mlAlloc` row is 12792/1024144; child k38 `mlAlloc` row is 0/0 on the current source. The isolated same-input good-versus-fault release is 12797 blocks / 1024544 bytes (compact 12797/1024544), explained by 12792 parent-source entries plus 5 added loader definition entries (5 blocks / 400 bytes; `source_entry_growth=5/400`); per-class deltas are `removed_modules` 19/2280, `removed_entries` 12777/1022160, and `removed_context` 1/104, summing to 12797/1024544. Parent self-compile totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`; child totals are `malloc=2515635 free=31868 live=2483767 requested_bytes=90486688 freed_requested_bytes=8992288 live_requested_bytes=81494400`; cross-pairs x1 are `malloc=2508929 free=31823 live=2477106 requested_bytes=90264696 freed_requested_bytes=8990856 live_requested_bytes=81273840` and x2 are `malloc=2515635 free=19071 live=2496564 requested_bytes=90486688 freed_requested_bytes=7967744 live_requested_bytes=82518944`. Fixed-input `current/test/k14_select_probe.talma` releases 24 blocks / 1984 bytes per cycle (24/1984; per-class deltas removed_modules 1/120, removed_entries 22/1760, removed_context 1/104), the data-bearing k9 arm is 80/6504, the inline k11 arm is 87/7064, and the stdin control is 1/104; output equality is `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) for k14, `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) for stdin, `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) for k9, and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) for k11, with zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. Fault compilers removed_all, removed_modules, removed_entries, removed_context, double_free (Valgrind 1/1), and before_read (Valgrind 1/1) fail as expected; child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 parent pin is 21/5, and the k22 reverted-fix pin is 30811/52; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak cleanliness is asserted. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k38 self-compile median 0.188823 s to 0.172013 s (`-8.90%`), peak RSS 120980 KiB to 114668 KiB, malloc 2526516 to 2515635, `self-compile free` 55 to 31868 (`+57841.82%`) under the single `self-compile free` exemption, live 2526461 to 2483767, and requested bytes 90531640 to 90486688, with no non-free metric above 10%; no compiler pass or translation rule changed. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md`; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k38 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; stale element pointers remain in the open `raw_buf_list` debt under the `raw_buf_list` process-lifetime owner contract; no timing threshold and no CI timing assertion are added.

## talma_k39 workload measurement record tier

The `talma_k39` tier is the measurement and docs tier that rotates `talma_k38` into retained `tiers/talma_k38/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 92 retained tiers), keeps 84 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files; all 19 compiler source files and `current/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) stay byte-identical to `tiers/talma_k38/`, so there is no compiler source or seed change, no compiler pass or translation rule changed, and no ownership release rung. `talma_k39` performs no workload rerun and no compiler benchmark rerun (only `bash benchmarks/compiler/run.sh --check`); `K39a` certifies the rotation copy, exact 84-file current list, unchanged source and seed, immediate-parent fixed point, and fire-on-fault arms. `K38a` is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k38/` with its one-to-one replacement `K39a` and the consolidated policy suite.

The fresh k31 workload rerun is recorded in `benchmarks/workloads/RESULTS.md` and was measured on the merged `talma_k31` tree with seed `tiers/talma_k31/frozen.clif` (1360293 bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`), not on the `talma_k39` or `talma_k38` seed; no later workload rerun through `talma_k39` exists. Conditions: host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, N=9, one warm-up, quiet host, 4 GB compile and 32 GB run vmem caps, 60 s watchdog, output equality checked with `cmp` before timing. Largest-size Talma medians: `literal_search` 0.163000 s with T/C-O0 0.71x, T/C-O2 1.77x, and T/Rust 0.82x; `dir_walk` 0.011635 s with T/C-O0 1.22x, T/C-O2 1.22x, and T/Rust 1.04x; `json_filter` 0.140291 s with T/C-O0 0.58x, T/C-O2 1.98x, and T/Rust 2.81x; `expr_interp` 0.087715 s with T/C-O0 0.52x, T/C-O2 0.96x, and T/Rust 0.89x; `sort_map` 0.192703 s with T/C-O0 0.48x, T/C-O2 0.75x, and T/Rust 0.74x. Extended `dir_walk` N=21 at 16384 files: Talma min 0.011099 s, median 0.011309 s, max 0.012926 s, variance 2.067e-07 s^2, peak RSS 15764 KiB, C-O0 median 0.009567 s, C-O2 median 0.009406 s, Rust median 0.010974 s, ratios T/C-O0 1.18x, T/C-O2 1.20x, T/Rust 1.03x, empty-process floor min 0.000814 s and median 0.000827 s, floor separation 13.67x median and 13.90x min, output `16384 40 802777`, N=21 with one warm-up, quiet host, caps, and output equality.

Target outcomes under the unchanged protocol: `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, and `T-D3` remain met; `T-W1` and `T-W2` remain met under their recorded thresholds while trailing C-O2 at 1.77x and 1.22x, and `T-W4` and `T-W5` beat C-O2 at 0.96x and 0.75x; `T-W3` is not met at 0.140291 s with ratios 1.98x/2.81x; `T-C3` is not met; `T-C4` stays dropped. No new target is marked met, no target is changed, no timing threshold is added, and no CI timing assertion is added. Instrument limits: timing includes process start and cannot separate generation, parsing, scanning, or transformation phases; `dir_walk` is filesystem and page-cache sensitive; peak RSS includes loader/runtime; the empty-process floor bounds the smallest rows; output equality is checked with `cmp` before timing; no phase-2 tool claim is made.

`OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k38 evidence; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` remain. `mlPair` 8,267/132,272, `mlLoadProgram` 1/32, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families remain open debt. `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. Commands: `bash benchmarks/workloads/run.sh --seed tiers/talma_k31/frozen.clif`, `python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k31/frozen.clif`, `bash benchmarks/workloads/run.sh --check`, and `bash benchmarks/compiler/run.sh --check`.

## talma_k40 mlLoadProgram return tuple release

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) adds the raw `free` extern and binds the fresh raw 4-tuple returned by `mlLoadProgram`, copies fields 0 through 3 with `getField`, and frees the cell once with raw `free` after the four reads and before the compile body, with the caller-owns-return contract documented in a comment; `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k39/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) applies the same bind, field-copy, free sequence in `compileOnce` with the same contract comment. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) as the capability-named runner carried by `B-LOADER-RETURN-TUPLE` and current-tier certification `K40a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`; the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13`, `clif_B == clif_C == current/frozen.clif`.

Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 (source-level loader env pair growth from the compiler main binding split), while `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected; fixed-input multi-compile per-cycle 1/32, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` 1/32, and the stdin control 1/32 preserve output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed. The k23 hazard inventory argument for the release is that each `mlLoadProgram` call returns one fresh raw 4-tuple cell, the tuple cell pointer is never stored in the payload, callers copy scalar fields and lists, no tuple field is read after the free, the cell is freed once per call with raw `free`, and the cell is not a header or RC cell. Remaining open debt is `mlPair` 8,269/132,304 with transient env-list aliases, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k40 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k41 per-module localAll pair and list release

The `talma_k41` tier is the per-module localAll pair and list release tier. It rotates `talma_k40` into retained `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows; the repository holds 94 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`) releases the per-module `mod + 72` `localAll` pair cells, final list backing block, and list state cell with `mlFreeLocalPairsGo` and `mlFreeLocalPairsList` called from `mlFreeModuleAllocRecordsGo` after `mlValidateRootMain` and after `mlReleaseStoredRecords`; the parent `tiers/talma_k40/lib/cmp/loader.talma` sha256 is `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k40/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_local_pairs_release.py` (emitting `K41 RELEASE OK`) as the capability-named runner carried by `B-LOADER-LOCAL-PAIRS` and current-tier certification `K41a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`; the immediate-parent fixed point from `tiers/talma_k40/frozen.clif` (1367066 bytes, sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1367005 bytes sha256 `51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69`, `clif_B == clif_C == current/frozen.clif`.

Parent k40 self-compile rows are `mlPair` 8,269/132,304, `listNew` 195,598/5,803,184, and `listGrow` 7,372/2,062,784; child k41 rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 1,683 blocks / 46,200 bytes (1683/46200): `removed_pair_frees` 1,645/26,320 on `mlPair`, `removed_list_frees` 38/19,880 with `listNew` 20/488 and `listGrow` 18/19392, and `removed_both` 1,683/46,200; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_list_frees`, `removed_both`, `double_free`, and `before_read` are rejected as expected; the pair fields are unowned source slices that are never freed. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 632 bytes per cycle (24/632), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 47/1120, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 54/1360, and the stdin control is 0/0 with no modules; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 19/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k41 self-compile median 0.224035 s to 0.211851 s (`-5.44%`), peak RSS 120700 KiB to 114124 KiB, malloc 2531914 to 2521020, `self-compile free` 55 to 33577 (`+60949.09%`) under the single `self-compile free` exemption, live 2531859 to 2487443, and requested bytes 90725448 to 90680472, with no non-free metric above 10%; no compiler pass or translation rule changed. The ownership and escape contract (`local_all_ownership`) is that each module created by `mlModNew` owns one fresh `localAll` list at `mod + 72` from `(listNew 4)`, each `mlPushLocalThen` pair cell is stored only in that distinct per-module list, `op` and `ol` are unowned source slices and are never freed, no list copy or `mlPushCopy` aliases these pairs, no pair or list escapes into Surface, `Program`, an emitted CLIF tuple, or a returned structure, the last read of `mod + 72` is `mlOtherLocalHasGo` during module rewriting, cleanup runs after `mlValidateRootMain` and after `mlReleaseStoredRecords`, and cleanup reads no module, pair, list state, or list backing field after its free. Remaining open debt includes the other `mlPair` sites: `mlParseCliArgs` include-dir pairs, `mlFinishRoot` root pairs, `mlEnvAdd` environment pairs, and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern; and the rest of `raw_buf_list` (other list backings/state cells, `bufNew`/`bufGrow` final buffers), plus `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k40 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k41 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k42 loader root and include-dir pair and list release

The `talma_k42` tier is the loader root and include-dir pair and list release tier. It rotates `talma_k41` into retained `tiers/talma_k41/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 95 retained tiers), keeps 87 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`) releases the roots-list pair cells and the `idirs` and roots list state cells and final backing blocks; the parent `tiers/talma_k41/lib/cmp/loader.talma` sha256 is `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k41/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_root_pairs_release.py` (emitting `K42 RELEASE OK`) as the capability-named runner carried by `B-LOADER-ROOT-PAIRS` and current-tier certification `K42a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1369806 bytes sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`; the immediate-parent fixed point from `tiers/talma_k41/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368408 bytes sha256 `d22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

The ownership and escape contract (`root_pairs_ownership`) is that `mlParseCliArgs` creates one fresh `mlPair` cell per `-I` include-dir entry and `mlFinishRoot` creates one fresh root `mlPair` cell; `mlAppendPairs` copies pair pointers by reference from the `idirs` list into the roots list, and after `mlAppendPairs` returns `mlFinishRoot` frees the `idirs` list state cell and final backing block once with `mlFreeListStateAndBacking`; pair cells are never freed through `idirs`; `ctx + 0` owns the roots list, which `mlFreeContextRecord` cleans after `mlReleaseStoredRecords` by freeing each roots pair cell once with `mlFreeRootPairsGo`, then reading `listData` and freeing the roots final backing block and state cell, then freeing the context record; the last roots reads are `mlRootsToDetail` and `mlSearchRoots` before `mlValidateRootMain`; pair fields are unowned source/argv slices and are never freed; the argc==1 stdin path has an empty roots list from `(listNew 4)` with zero pair cells and releases its backing and state cell; cleanup does not read a pair, roots list, or context field after its free. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes` list and `ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k42 occurs; the k31 workload record preserved values and conditions stay unchanged.

Parent k41 self-compile rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520; child k42 rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 6 blocks / 208 bytes (6/208): `removed_pair_frees` 2/32 on `mlPair`, `removed_idirs_list_free` 2/88 on `listNew`, `removed_roots_list_free` 2/88 on `listNew`, and `removed_all` 6/208; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_idirs_list_free`, `removed_roots_list_free`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 2/1 and the before-read Valgrind pin is 1/1. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 208 bytes per cycle (6/208), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 6/208, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 6/208, the single-file k14 arm releases 6/208, and the stdin control releases 2 blocks / 56 bytes (2/56) with zero `mlPair` delta; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k42 self-compile median 0.192757 s to 0.175919 s (`-8.74%`), peak RSS 120968 KiB to 114564 KiB, malloc 2538298 to 2527392, `self-compile free` 55 to 33603 (`+60996.36%`) under the single `self-compile free` exemption, live 2538243 to 2493789, and requested bytes 90954320 to 90909336, with no non-free metric above 10%; no compiler pass or translation rule changed.
