# talma_r1 proposal: structure and mutability policy, registry, and module-root decision

As-built record for the first tier of the representation and sequencing
prerequisite arc (`talma_prereqs/ARC-PROPOSAL.md` §8.2, `talma_r1`). Baseline
`main`: `a1aef8b52a6594e26f54e9192488b7f678926e5e`, working tree clean;
`talma_prereqs/ARC-PROPOSAL.md` is the staged objective 4 arc proposal at
sha256 `cc7fee881ed072b7ffa6531204f461ed3ab2b6c144a97ace38cf84fade09d6a3`.
Parent seed: `talma_o6/frozen.clif`, 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`. Parent
compiler source: `talma_o6/src/compiler.talma`, 12208 lines, 629075 bytes,
sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and decision

`talma_r1` freezes the structure and mutability policy, the structure registry
contract and initial rows, the classification of existing public types and
handles, and the prerequisite module root and namespace decision. It copies
`talma_o6/src/compiler.talma` and `talma_o6/frozen.clif` byte-identically,
changes no compiler, library, assembler, driver, or platform behavior, and
makes no performance claim. It settles no algorithm verdict, storage contract,
failure channel, view semantics, numeric or float model, deep-stack strategy,
or ownership decision assigned to a later tier.

Scope as built: `talma_r1/{src/compiler.talma,frozen.clif,PROPOSAL.md,
FREEZE_READINESS.md,check-step.sh,test/}`,
`talma_prereqs/{POLICY.md,STRUCTURE-REGISTRY.md,lib/std/pre/README.md}`,
`.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, `archive/README.md`,
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and
`docs/TOOL_LANGUAGE_PLAN.md`. `talma_prereqs/ARC-PROPOSAL.md`, `talma_o6/*`,
the three pinned old roots, older tier directories, `talma_build.sh`,
`assembler/`, and `docs/history/` are unchanged.

## 2. Frozen policy and classification

`talma_prereqs/POLICY.md` freezes the policy draft in
`talma_prereqs/ARC-PROPOSAL.md` §4. It states that public collections are
immutable by default, internal transients that never escape are allowed behind
module boundaries, exposed mutable types are named with frozen mutability and
mutating-operation rules in the registry, persistent APIs and transient
builders stay behind module boundaries, and the arc does not assume lifetimes
or type-level linearity solve reuse or alias safety soon. One ownership model
is single-sourced across the compiler and libraries, and the compiler is a
customer of the same policy. Compiler self-modularization and region or
bulk-lifetime work remain separate arcs.

The classification covers `Array`, `Buffer`, `Map`, `Set`, `String`,
`StringView`, `Option`, `Result`, `Error`, `Stat`, `fd` and `dir` handles, raw
`ptr` fields and `extern` declarations, compiler internals and `buf*` helpers,
and module-private static scratch. `Array` and `Buffer` are exposed mutable
types with explicit frozen mutability, mutating-operation, release, and
compatibility rules. Their existing APIs in `talma_collections/lib/std/` are
gate-pinned and remain unchanged; migration is a later bounded tier. A future
public mutable type requires a registry row before implementation, a module
boundary and namespace outside the pinned roots, a frozen mutability rule, an
ownership/release rule, instrument obligations, and a named tool requirement.

## 3. Frozen registry

`talma_prereqs/STRUCTURE-REGISTRY.md` freezes the registry contract and gives
one row per public type and per exported symbol or operation group in the
pinned old roots, plus the planned rows. The row fields are role, name
contract, algorithm verdict, evidence, and replacement trigger; the name
contract states type and operation names, module path or namespace, public
mutability classification, and additive versus replacement compatibility.
Duplicate structures, duplicate public type declarations, and collisions with
existing `std/*` module names are registry or compile errors.

Initial rows cover the collections modules (`Array`, `Buffer`, `Map`, `Set`,
`String`, `StringView`, `Option`, `Result`, `Error`, `compare`, `sort`,
`fallible wrappers`), the old stdlib operation groups (`args`, `bytes`, `dir`,
`env`, `io`, `path`, `Stat`, `sys`), the portable platform groups (`env`,
`io`, `dir`, `fallible`, `Stat`), both target `std/os` modules with all 72
exports each, and the planned prototype and consumer rows (map/set B-tree,
map/set CHAMP, provisional JSON/object key storage, provisional `bdu`
entry and hard-link key structures). Evidence carries explicit labels:
`(measured)`, `(derived)`, `(hypothesis)`, `(deferred)`, `(pending)`.
`Map` and `Set` stay immutable persistent with provisional AVL verdicts
pending `talma_r5` measurement; the B-tree, CHAMP, JSON, and `bdu` rows stay
provisional with `talma_r5` measurement triggers.

## 4. Module root and namespace

`talma_r1` chooses `talma_prereqs/lib/` with namespace `std/pre/`. The root is
outside `talma_stdlib/lib/std/`, `talma_collections/lib/std/`, and
`talma_platform/`, has no module-name collision with existing `std/*`
modules, and needs no `talma_build.sh` change in this tier. Future modules use
explicit `-I talma_prereqs/lib` roots. In this tier
`talma_prereqs/lib/std/pre/README.md` reserves the namespace and no `.talma`
module file exists under the root. The inherited old-root exact lists and
hashes remain unchanged.

## 5. Gate plan and evidence

`talma_r1/check-step.sh` copies the `talma_o6/check-step.sh` body with the
inherited changes recorded in `talma_r1/FREEZE_READINESS.md` and appends the
R1 block. The standard chain builds parent `P` from `talma_o6/frozen.clif`,
`P` emits r1 source to `clif_A`, `A` emits to `clif_B`, and `B` emits to
`clif_C`; gate (5) reports `same` and gate (8) requires the fixed point
`clif_B == clif_C`.
The R1 block checks source and seed identity, `cmp -s` mutation detection,
seed equality to the converged B emit, self-reproduction, zero marker and
prelude, no top-level `use` or `export`, policy and registry validation with
`talma_r1/test/registry_check.py`, before-failing against the parent o6 tree,
match-nonempty boundary and failure arms on scratch copies, old-root manifest
drift detection while the real old roots remain untouched, the adapted CI
policy positive and fault arms, and pinned hashes.

The validator runs mechanically over the old-root module exports and data
types, the registry rows, the policy tokens, the root marker, the manifest,
and the proposal hash. Each fire-on-fault arm uses a scratch copy and a
match-nonempty sed mutation; the required failure is recorded in
`talma_r1/FREEZE_READINESS.md`.

Falsifier for the scope claim: any diff to `talma_prereqs/ARC-PROPOSAL.md`,
`talma_o6/*`, a pinned old root, an older tier gate or fixture,
`talma_build.sh`, the assembler, compiler behavior, or the seed hash. Falsifier
for the policy and registry claim: a public type or export in the pinned old
roots without a covering row, an exposed mutable row without its freeze rule,
or a registry mutation that passes the validator.

## 6. Measurement and non-claims

`talma_r1` is a decision, policy, and registry tier. It changes no runtime or
compiler-pass complexity; the compiler source and seed are byte-identical to
`talma_o6`, so no compile-time scaling set applies and no runtime benchmark
row is added. It makes no performance claim. The registry records provisional
algorithm verdicts and replacement triggers for later measurement tiers; a
proxy `bdu` or `bjq` workload remains a measurement plan in
`talma_prereqs/ARC-PROPOSAL.md` §6 and is not a phase-2 tool benchmark.

## 7. Findings disposition

No finding is deleted. Carried findings remain in
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers. New
evidence for `talma_r1` is limited to the static inventory, the policy and
registry validator results, the before-failing and fault arms, and the
old-root pin verification. No algorithm verdict, storage contract, failure
channel, view semantics, numeric or float model, deep-stack strategy, or
compiler ownership decision is claimed settled.
