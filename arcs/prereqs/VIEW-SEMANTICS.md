# View semantics decision: StringView, slices, and boundary-aware views

**Status:** frozen by `talma_r6`. This decision and probe tier settles the `StringView`/slice and boundary-aware view semantics for `talma_prereqs/ARC-PROPOSAL.md` §7. `talma_r6/src/compiler.talma` (12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`) and `talma_r6/frozen.clif` (1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`) are byte-identical copies of the `talma_r5` compiler source and frozen seed. No compiler source, seed, pinned root, runtime, assembler, driver, or old tier changes in this decision. No item 5 library, JSON parser or serializer, float type or operation, regex or glob library, item 6 performance primitive, phase-2 tool benchmark, or performance claim is made.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Every load-bearing claim carries a falsifier.

**Selected option: option (a).** Keep the inherited s2 `stringSlice`/`viewSlice` byte-range behavior unchanged and define boundary-aware scalar helpers over `viewDecodeAt`/`viewValid` in a library prototype. Rejected option (b) adds a boundary-aware slice builtin or representation change and would require a compiler change and break inherited V1-V14 byte views. Rejected option (c) adds a deep or partial view representation with explicit owner/offset/length fields and would change the 40-byte flat view cell that inherited s2/s3 fixtures and the fixed point pin. Option (a) needs no compiler change; the helper prototype is fixture-local under `talma_r6/test/lib/std/` and no new `.talma` module under `talma_prereqs/lib/` is added.

---

## 1. Status and scope

This record is frozen by `talma_r6`, the third probe and decision tier of the prerequisite arc (`talma_prereqs/ARC-PROPOSAL.md` §8.2 `talma_r6` row). It records the inherited byte-view contract, borrowed view lifetime and alias rules, checked bounds and overflow safety, the boundary-aware scalar slicing contract, copy-versus-view rules, deep and partial view representation, the fixture-local helper name contract with `talma_r10` registry amendment fields, the compiler-change trigger, falsifiers, and non-claims.

Scope as built: `talma_r6/{src/compiler.talma,frozen.clif,PROPOSAL.md,RESULTS.md,FREEZE_READINESS.md,check-step.sh,test/}`, this record, `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, and `STATE.md` open findings only when a new unfixed issue is found. `talma_r5/*`, `talma_prereqs/lib/std/pre/`, the frozen prerequisite records, old roots, `assembler/`, `talma_build.sh`, and archived paths are unchanged. No performance claim and no compile-time scaling set are recorded. The recorded source and seed are byte-identical to `talma_r5`; fixed point (5)/(8) and self-reproduction hold.

Falsifier for scope: a diff to compiler source, seed, `talma_prereqs/lib/std/pre/`, frozen prerequisite records, old roots, or archived paths; or a new public API outside the helper contract in §9.

---

## 2. Named tool requirements

- **`bjq`** needs UTF-8 scalar boundaries for JSON string values and `\uXXXX` escape parsing, and JSON value slices that locate string and escape ranges without copying the whole input. A boundary helper must reject a slice that starts or ends inside a scalar or on invalid UTF-8, and must not read past the view length.
- **`bdu`** and **`bfd`** need path and name byte ranges over directory entry names and path buffers, including deep path boundaries. They use the inherited byte views for raw ranges and boundary-aware helpers where a scalar boundary is required.
- **`bgrep`** needs byte and string views over read input and deep input boundaries. It uses `viewValid`, `viewDecodeAt`, `viewBoundaryAt`, `viewBoundaryScan`, and `viewBoundarySlice` without copying the input.

These are the named tool requirements for the helper contract. No named requirement in r6 selects a new `CoreType`/`Type` cell, a view representation or tag change, view reuse or transmute, an inline `viewByte` change, or a new shared `std/pre` module.

---

## 3. Inherited s2/s3 byte-view contract preserved

The inherited s2/s3 byte-view contract is preserved without change.

- **Layout `(measured)`:** `StringView` is a 40-byte A4-headered cell. The header fields at payload `-16`, `-12`, `-8`, `-4` are `rc` (`u32 = 1`), `type_tag` (`u32 = 0`), `size` (`u32 = 24`), and `ctor_id` (`u32 = 0`); the three i64 payload fields at payload `+0`, `+8`, `+16` are the owner pointer (the `String` payload pointer with its own RC reference), the bytes pointer (`owner + 8 + offset`), and the view length. `type_tag = 0` is defined and unread; no dispatcher consumes it. Inherited V2 (`talma_s2/test/view_layout.talma`) measures `1 0 24 0 2 0 0`.
- **Construction `(measured)` and `(derived)`:** `stringSlice` and `viewSlice` check in this order: `off < 0`, `len < 0`, `off > owner_len`, `len > owner_len - off`, each trapping `exit 136` before `talmaIncRc` or allocation; a failing precondition allocates nothing and increments no owner reference count. The comparisons use the remaining length and never compute `off + len`. `viewSlice` applies the same order against the parent `view_len`, stores the same root owner pointer, adds `off` to the parent bytes pointer, and increments the root owner reference count. Inherited V3/V5 and `talma_r6` trap fixtures confirm `exit 136` for negative, over-owner, past-remaining, `i64` maximum/minimum, and overflow-shaped inputs.
- **Byte access `(measured)`:** `viewByte` checks `i < 0` or `i >= view_len` and traps `exit 136` otherwise; in-range access returns the byte masked to `0..255` after sign-extension, so byte `195` returns `195`. `viewLen` returns the view length without trapping for a valid view.
- **Scalar and validation behavior `(measured)`:** `viewDecodeAt` treats a view as an independent byte range and returns the packed `(scalar << 3) | nbytes` value for a well-formed scalar or `-1` for a continuation start, a truncated tail, an invalid sequence, a negative index, or an index at or past `view_len`; it does not read past `view_len`. `viewValid` returns `1` for a well-formed byte range and `0` for an invalid range, including a split scalar start or truncated tail; it does not trap or allocate. `stringValid`, `bytesValid`, and `stringCopyValid` keep their s3 behavior; `stringCopy` remains unchecked and unchanged.
- **Inherited gates and exclusions:** inherited s2 V1-V14 and s3 U1-U13 run unchanged and green in the `talma_r6` gate. View reuse and transmute stay excluded by the inherited `defnConsumeTransfers` `tagDataType` guard and `tyIsDropTracked` unroll exclusion; no new view cell is created or reused. The view poison extent is fixed at 40 bytes (a multiple of 8), inherited V13 covers it, and r6 adds no poison or runtime change. The inherited byte views may split UTF-8 scalars; r6 keeps that behavior and provides boundary-aware helpers as library functions instead of changing `stringSlice`/`viewSlice`.

Falsifier: a layout field, trap code, or `viewDecodeAt`/`viewValid` result differs from the inherited values; any V1-V14 or U1-U13 case changes; or a byte view no longer splits a scalar while `viewSlice`/`stringSlice` accept the inherited split offsets.

---

## 4. Borrowed view lifetime and alias rules

**Owner reference `(derived)`:** every view holds one owning RC reference to the root `String`. `stringSlice` increments the root owner after the bounds pass; nested `viewSlice` loads the root owner from the parent and increments the root owner, not the parent view cell. A child view holds its own direct owner reference, so dropping the parent view releases only the parent's owner reference and parent cell.

**Lifetime `(measured)`:** a view can outlive a local owner binding because the view's owner RC keeps the `String` cell alive. `talma_r6/test/view_lifetime_owner.talma` constructs a view inside a `let` whose owner binding ends, then reads the view bytes and scalar; it exits 0 with `MALLOC == FREE`, `LIVE == 0`, and a clean Valgrind summary. `view_lifetime_parent.talma` drops both the owner binding and the parent view binding before reading the child view; it exits 0 with clean instruments. `view_lifetime_owner_first.talma` drops the view binding while the owner binding remains live and then reads the owner; it exits 0 clean.

**Drop orders `(derived)` and `(measured)`:** owner-first, view-first, and child-after-parent binding scopes are all safe. On the last view reference drop, `talmaDropStringView` decrements the view RC, drops the root owner once, and frees the 40-byte view cell; while another view or the owner binding holds a reference, no owner free occurs. Alias bindings of a view and overlapping views over the same owner each hold an owner reference; the alias bindings balance, the overlap reads, and both drop orders exit 0 under the interposer and Valgrind in `view_alias_overlap.talma`.

**Overflow-safe comparisons (derived):** no guard computes `off + len` or `i + width`; rules 1-4 and the boundary checks compare against the remaining length.

**No safe write path `(derived)`:** a `String` is immutable after construction; `stringSlice`, `viewSlice`, `viewLen`, `viewByte`, `viewDecodeAt`, `viewValid`, and the boundary helpers only read. No surface operation exposes a view payload pointer or writes a `String` cell. Raw `extern` writes through an arbitrary pointer are outside the safe surface and are the caller's responsibility. Therefore no safe write path can invalidate a live view or alias.

**No-leak and no-UAF claims:** the positive lifetime, alias, boundary, copy, and deep fixtures run under the heap interposer (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`) and Valgrind memcheck (`ERROR SUMMARY: 0 errors`, no `Invalid read/write`, no `definitely lost`), as recorded in `talma_r6/RESULTS.md`. The claim is `(measured)` on that fixture set and `(derived)` from the reference rules for the covered operations. Falsifier: a positive fixture reports `LIVE > 0`, `MALLOC != FREE`, a Valgrind error, or an owner free while a live view reads unpoisoned bytes; a duplicate drop or owner-free while live view exists refutes the no-UAF claim.

---

## 5. Checked bounds and overflow safety

**`stringSlice` and `viewSlice` (derived, inherited measured in s2/s3 and re-probed in r6):** exact precondition order is:

1. `off < 0` -> `exit 136`;
2. `len < 0` -> `exit 136`;
3. `off > owner_or_parent_len` -> `exit 136`;
4. `len > owner_or_parent_len - off` -> `exit 136`;
5. otherwise construct the view.

Premises and step: after rules 1-3, `0 <= off <= length` and `length <= 4294967287` for a String (parent view length is likewise bounded by the root owner length), so `length - off` is a nonnegative i64 subtraction without wrap; rule 4 compares `len` against that remainder and never forms `off + len`. `off = 9223372036854775807` traps at rule 3; `len = 9223372036854775807` traps at rule 4; negative and `i64` minimum values trap at rules 1 or 2; overflow-shaped pairs trap before any addition. Bounds checks run before `talmaIncRc` and before `malloc(40)`, so a failed precondition allocates nothing and increments no owner RC. Falsifier: an `i64` minimum/maximum, negative, past-remaining, or overflow-shaped input yields a valid view, exits with a code other than `136`, or shows an allocation/owner increment on the trap path.

**Boundary helpers (derived and measured in r6):** the prototype helper contract in §6 uses the same remaining-length rule:

- `viewBoundaryAt(v, i)` first rejects `i < 0` or `i > viewLen(v)` and invalid UTF-8 (`viewValid(v) != 1`) with `0`; for a valid view it returns `1` at `0`, at `viewLen`, and at scalar starts (`viewDecodeAt(v, i) >= 0`), otherwise `0`. It reads no byte past `view_len` because `viewDecodeAt` bounds-checks `i` and every continuation against `view_len`.
- `viewBoundaryScan(v)` returns `-1` for an invalid view; otherwise it walks `i` from `0` while `i < view_len`, decodes with `viewDecodeAt`, rejects `packed < 0`, extracts `n = packed & 7`, checks `1 <= n <= view_len - i` using the remaining length, and advances by `n`. It terminates at `view_len` or returns `-1`; no `i + width` comparison is formed.
- `viewBoundarySlice(v, off, len)` checks in order: `off < 0` -> `exit 136`; `len < 0` -> `exit 136`; `off > viewLen(v)` -> `exit 136`; `len > viewLen(v) - off` -> `exit 136`; invalid UTF-8 (`viewValid(v) != 1`) -> `exit 137`; `off` or the end boundary is not a scalar boundary -> `exit 136`. The end index is computed as `viewLen - ((viewLen - off) - len)` after the remaining-length guard, so no `off + len` arithmetic is used in a guard or end computation. All failure checks precede `viewSlice` and allocation/owner increment.

`exit 136` is the inherited out-of-range/negative/overflow and boundary-index trap; `exit 137` is the inherited invalid UTF-8 trap used by `stringCopyValid`. The r6 trap fixtures cover negative offset/length, offset past owner/parent/view, length past remaining, `i64` maximum/minimum, overflow-shaped `(off, len)`, continuation index, non-boundary end, and invalid UTF-8/continuation-start/truncated-tail inputs. Falsifier: any boundary helper reads past `view_len`, accepts a continuation start, truncated tail, or invalid UTF-8, uses wrapping `off + len`/`i + width` arithmetic, or allocates/increments on a rejected precondition.

---

## 6. Boundary-aware scalar slicing contract

The inherited byte views stay unchanged; the boundary-aware helpers are library functions over `viewDecodeAt`/`viewValid` in the fixture-local prototype module `talma_r6/test/lib/std/viewprobe.talma` (module path `std/viewprobe`). They are not new builtins, not exported from the compiler, and not placed under `talma_prereqs/lib/`.

| helper | signature | failure channel | behavior |
|---|---|---|---|
| `viewBoundaryAt` | `(v StringView) (i i64) -> i64` | predicate `1`/`0`, no trap, no allocation | `1` iff `v` is well-formed UTF-8 (`viewValid(v) == 1`) and `i` is a scalar boundary (`0`, `viewLen`, or a position where `viewDecodeAt(v, i) >= 0`); `0` for negative, past-length, continuation-start, truncated-tail, invalid UTF-8, or non-boundary index |
| `viewBoundaryScan` | `(v StringView) -> i64` | `-1` sentinel, no trap, no allocation | scalar count for a valid view, `0` for empty, `-1` for invalid UTF-8, continuation-start, truncated, or any decode failure; walks only within `view_len` |
| `viewBoundarySlice` | `(v StringView) (off i64) (len i64) -> StringView` | `exit 136` for range/negative/overflow/boundary-index failure; `exit 137` for invalid UTF-8 | checks bounds in §5 order, requires both endpoints as scalar boundaries, then calls the inherited `viewSlice`; rejects continuation-start and truncated-tail views and invalid UTF-8; accepts noncharacters per inherited RFC 3629 policy; performs no normalization or collation |

Noncharacters such as U+FFFE and U+FFFF are accepted because `viewValid` and `viewDecodeAt` follow the inherited RFC 3629 policy; `talma_r6/test/boundary_scalar_valid.talma` checks runtime-built `EF BF BE` and `EF BF BF` bytes, scalar count 2, boundary positions, and a valid slice. Split views built from `C3 A9` (continuation start or truncated tail) and runtime-built invalid `C0 AF` bytes are rejected by `viewValid`, return `0`/`-1` from the predicates, and trap `exit 137` in `viewBoundarySlice`. No normalization, case folding, locale comparison, or collation is implemented.

Falsifier: a helper returns a scalar at a continuation start, accepts truncated or invalid bytes, reads past the view length (including under a Valgrind exact-allocation fixture), uses mapping that changes inherited byte-view behavior, or performs normalization/collation.

---

## 7. Copy-versus-view contract

- **View creation `(measured)` and `(derived)`:** `stringSlice` and `viewSlice` return a view in O(1): the result is one 40-byte view cell plus a root-owner RC increment; no payload byte is copied and no new `String` cell is allocated. `view_no_copy_small.talma` (owner length 16) measures `MFL 3 3 0` with 96 requested bytes (raw buffer 16 plus String `24+16` plus view 40); `view_no_copy_large.talma` (owner length 256) measures `MFL 3 3 0` with 576 requested bytes (raw buffer 256 plus String `24+256` plus view 40). The allocation count is constant and the byte delta is `2 * (256 - 16) = 480`, the two copies of owner bytes for the raw buffer and `String`; the view contributes the constant 40-byte cell and no payload copy. Falsifier: view construction requests bytes proportional to the owner length, adds an allocation, or allocates a second `String`/payload copy.
- **Copy operations `(measured)`:** `stringCopy` remains unchecked and unchanged (`stringValid` returns `0` for a copy of runtime `C0 AF` bytes without trapping); `stringCopyValid` is the validating boundary copy and traps `exit 136` for negative/above-maximum length and `exit 137` for invalid UTF-8 before allocation/copy. `Buffer`/`Array` copies (for example `bufFromString`, `bufCopyRange`, and the explicit buffer backing copy) produce independent storage and do not retain the owner. `copy_view_contract.talma` copies raw bytes with both `stringCopy` and `stringCopyValid`, frees the raw source, and reads the copied Strings; it copies a String into a `Buffer`, frees the inner owner binding, reads the `Buffer` after the source scope ends, copies a `Buffer` range into an output buffer, frees the `Buffer`, and reads the output; view and source bytes are unchanged after the copy calls. It exits 0 under interposer (`MFL 15 15 0`) and Valgrind.
- **Materialization and validation status `(derived)`:** view-to-`String` materialization is explicit through a copy operation (`stringCopy` unchecked or `stringCopyValid` validating); it is not implicit and not a view operation. A literal `String` is compile-time validated; a `stringCopyValid` result is validated; a raw `stringCopy` result has unknown validation status until `stringValid`/`bytesValid` returns `1`; a view inherits its owner bytes without a validation flag. Copy and view operations are not conflated: slicing is O(1) borrowing with owner RC, and copying allocates independent storage with no owner retention. The carried `stringCopy` API reconciliation remains open for a later boundary/API tier and `stringCopy` keeps its unchecked behavior.

Falsifier: a slice copies payload bytes or retains no owner reference; a copy operation shares or retains the source owner after the source binding ends; view-to-`String` materialization is implicit or conflates copy with view; `stringCopy` behavior changes.

---

## 8. Deep and partial view representation

**Representation `(derived)`:** nested `viewSlice` uses the inherited flat representation. Every view holds the root owner pointer, its own bytes pointer, and its own length; there is no parent-view chain. Each nested view increments the root owner RC directly. Dropping a view releases only that view's owner reference and its own 40-byte cell; drop does not recurse through views.

**Derived bounds `(derived)`:** premises: owner length `L`, view length `n <= L`, scalar count `k`, and each view cell is a fixed 40-byte cell with constant-time construction. Step: `stringSlice`/`viewSlice` perform a constant number of comparisons and one allocation/owner increment independent of `n`, so slice construction is O(1) time and O(1) space per view. `viewBoundaryScan` validates the view once and visits each scalar once, advancing 1 to 4 bytes, so it is O(n) time and O(1) auxiliary space; `viewBoundaryAt` is O(n) in the general case because it validates the whole view through `viewValid`, and the boundary-aware `viewBoundarySlice` is O(n) for validation plus O(1) slicing. The derived O(1) slice bound holds for `stringSlice`/`viewSlice`, and the derived O(n) boundary-scan bound holds for `viewBoundaryScan`/`viewBoundaryAt`/`viewBoundarySlice` (plus O(1) slice after validation). Deep nesting of `d` views allocates `d` 40-byte cells over the run and holds `d` owner references, O(d) cumulative allocations, with no per-level payload copy. Falsifier: a slice cost grows with `n`, a boundary scan exceeds linear time across three sizes, a view stores a parent pointer or drop recurses per level in emitted code, or deep release leaks/clobbers cells.

**Deep probe `(measured)`:** `talma_r6/test/view_deep_nested.talma` builds a bounded tail-recursive chain of depth 4096 (`viewSlice v 0 4` per step) over one 4-byte owner, checks the final view length, all four bytes, `viewDecodeAt` on the first scalar, and `viewValid`, and releases the chain. It exits 0 with `MFL 4098 4098 0` (one String cell, one initial view, 4096 nested view cells, all freed) under the interposer, and Valgrind memcheck reports `ERROR SUMMARY: 0 errors` with no invalid read/write and no definite loss. Run caps are 32 GB vmem and 60 s per process; the compile cap is 4 GB vmem and 60 s. A representative Valgrind run of the depth-4096 fixture is recorded in `talma_r6/RESULTS.md`. Partial/deep view representation needs no compiler change; the inherited flat cell covers bounded depth.

Falsifier: the depth-4096 fixture leaks a view or owner, reports a Valgrind error, returns wrong final bytes, or requires a parent-chain or compiler change not stated in the trigger in §10.

---

## 9. Boundary-helper name contract and `talma_r10` registry amendments

Prototype module: `talma_r6/test/lib/std/viewprobe.talma` (fixture-local test support, module path `std/viewprobe`, not under `talma_prereqs/lib/`). Exports: `viewBoundaryAt`, `viewBoundaryScan`, `viewBoundarySlice`. Public mutability: none; pure read-only helpers over an immutable `StringView`; no new type, cell, drop walker, or mutator. Compatibility: additive helper operations extend this contract; a changed signature, failure channel, module path, or boundary rule requires a new verdict. No module-name collision with existing `std/*` modules occurs.

| structure | role | name contract | algorithm verdict | evidence | replacement trigger |
|---|---|---|---|---|---|
| `StringView boundary helpers` | boundary-aware scalar checks and slices over `viewDecodeAt`/`viewValid` for `bjq`, `bdu`/`bfd`, and `bgrep` | fixture-local module `talma_r6/test/lib/std/viewprobe.talma` (`std/viewprobe`); future public module path candidate `talma_prereqs/lib/std/pre/viewprobe.talma` (`std/pre/viewprobe`) only in a later tier with a registry row; operations `viewBoundaryAt` `(v StringView) (i i64) -> i64` (1/0 predicate), `viewBoundaryScan` `(v StringView) -> i64` (scalar count or -1), `viewBoundarySlice` `(v StringView) (off i64) (len i64) -> StringView` (trap exit 136 for bounds/boundary and exit 137 for invalid UTF-8); public mutability: none, read-only pure helpers; compatibility: additive operations extend this row, a signature, failure-channel, module-path, or boundary change requires replacement | provisional library contract over unchanged byte views: boundary check O(n) with view validation, boundary scan O(n), boundary slice O(n) validation plus O(1) slice; rejects continuation-start, truncated-tail, and invalid UTF-8; accepts noncharacters; no normalization/collation; no per-scalar allocation | `(measured)` `talma_r6` fixtures and MFL/Valgrind records in `talma_r6/RESULTS.md`; `(derived)` bounds in §8; `(measured)` inherited s2/s3 byte-view behavior in §3 | a named tool workload needs boundary slicing that the helper cannot express within a constant-factor scan, a compiler-level boundary operation is selected, a new shared module is admitted, or a later API tier changes the failure channel or module path; owner `talma_r10`/later boundary API tier |

**`talma_r10` registry amendment fields (not applied in r6):** add the helper row above to `talma_prereqs/STRUCTURE-REGISTRY.md`; amend the existing `StringView` row to name the proposed additive boundary helpers `viewBoundaryAt`, `viewBoundaryScan`, and `viewBoundarySlice`, their signatures, their failure channels (`exit 136`/`exit 137`, `-1` sentinel, `0`/`1` predicate), the preserved 40-byte flat cell, the preserved `stringSlice`/`viewSlice` byte-range contract, the excluded view reuse/transmute and inline `viewByte` change, the `type_tag=0` unread rule, and the boundary-helper replacement trigger. `talma_prereqs/STRUCTURE-REGISTRY.md` is not edited in r6. The five r5 prototype modules and `README.md` under `talma_prereqs/lib/std/pre/` stay byte-identical and pinned by `talma_r5/test/pre_root_check.py`.

Falsifier: a helper name, signature, or failure channel differs from this table; a fixture imports a nonexistent or colliding module; or a shared module under `talma_prereqs/lib/` changes the pinned root.

---

## 10. Compiler-change trigger and falsifiers

**Compiler-change trigger:** no compiler change occurs in `talma_r6`. The trigger for the conditional `talma_r9` compiler tier is a named tool requirement (`bjq`, `bdu`, `bfd`, or `bgrep`) that cannot be met with the inherited byte views plus the library helper contract within the recorded derived bounds and failure channels, for example a measured need for a builtin boundary slice, a new view cell/field/tag, view reuse/transmute, or an inline `viewByte` contract. If such a requirement appears, record the minimal reproducer and named tool requirement, then enter `talma_r9` with one bounded compiler contract change and the standard fixed-point chain. No such trigger fires in r6.

**Falsifiers from `ARC-PROPOSAL.md` §7 and the r6 probe plan:**

- a boundary-aware helper reads past the view length, including under exact-allocation Valgrind or a canary/truncated fixture;
- a helper returns a scalar at a continuation start, accepts a truncated tail or invalid UTF-8, or traps with a wrong code;
- inherited V1-V14 or U1-U13 byte-view behavior changes, or `stringSlice`/`viewSlice` reject inherited split offsets;
- a view outlives its owner without an owner reference, double-drops the owner, uses freed bytes (UAF), or leaks on a positive fixture;
- copy and view operations are conflated (slicing copies bytes or allocates a String, a copy retains the owner, or view-to-String materialization is implicit);
- a deep or partial view representation cannot be bounded without an unstated compiler change;
- a required fixture trap fails to exit with its recorded code, or a fire-on-fault mutation is not detected by its fixture or validator;
- the decision record omits a required section, token, option, evidence label, or falsifier.

---

## 11. Non-claims

- No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, and no phase-2 tool benchmark.
- No performance claim or timing result; r6 is correctness-only and records no quiet-machine timing assertion in the gate.
- No compiler, seed, pinned-root, runtime, assembler, driver, old-tier, or archived-path change.
- No new shared module under `talma_prereqs/lib/std/pre/`, no new `CoreType`/`Type` cell, no `StringView` representation/tag/field change, no view reuse or transmute, and no inline `viewByte` change.
- No new public API beyond the recorded helper contract; the helper prototype is fixture-local test support.
- No normalization, case folding, locale comparison, or collation; RFC 3629 noncharacters are accepted per the inherited policy.
- No arbitrary capability beyond the recorded helper contract and no claim that the helper covers every future boundary operation; replacement needs a new verdict and registry row.
