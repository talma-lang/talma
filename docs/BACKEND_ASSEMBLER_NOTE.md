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
