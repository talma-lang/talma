# Deep-stack safety strategy

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/DEEP-STACK.md`. The full historical record is at that
path. Current compiler modules are under `current/lib/cmp/`.

## Named tool requirements and surrogate shapes

Deep recursion is required when a named tool processes a JSON tree, parser
input, directory tree, or ADT whose depth is not bounded by a small constant.
The requirement names the input shape and the expected depth or failure behavior.

Surrogate shapes cover nested ADT construction and release, parser recursion,
JSON nesting, and directory-tree traversal. A shape that only uses a fixed small
depth does not establish deep-stack safety.

## Options and selected strategy

The selected strategy is an explicit heap worklist or a flat walker with explicit
release. A bounded-recursion alternative requires a recorded depth bound and a
guard. A compiler continuation transform is a separate decision and requires a
named consumer and a fixed-point plan.

The worklist owns each pending node or frame. It releases frames after their
children are processed and does not rely on the native call stack for the
recursive depth.

The named tool requirements are `tadu` deep directory walks, `tajq` deeply nested
JSON objects/arrays, `tafind` deep path and error data, and `tagrep` deep input
boundaries. The historical probes use one surrogate shape per requirement;
these are fixture shapes, not JSON, parser, or phase-2 tool implementations.

| shape | surrogate and payload formula | count and sum |
|---|---|---|
| `tadu` | directory/entry chain; `size(i) = 1000 + (i mod 8)`, `plen(i) = 1 + (i mod 5)` | `d`; sum of `size(i) + plen(i)` |
| `tajq` | alternating object/array wrapper chain; `value(i) = 10 + (i mod 13)`, `klen(i) = 1 + (i mod 3)` | `d`; sum of `value(i)` |
| `tafind` | path-segment/error-record chain; `segLen(i) = 2 + (i mod 5)`, `errCode(i) = 3 + (i mod 4)` | `d`; sum of `segLen(i) + errCode(i)` |
| `tagrep` | match/chunk boundary chain; even `matchFlag(i) = 1`, odd `0`, `checksum(i) = 1 + (i mod 251)` | sum of `matchFlag(i)`; sum of `checksum(i)` |

The `work` and `bounded` representations use 32-byte raw heap nodes with
`a`, `b`, `next`, and `kind` fields; `kind = 0` is the end sentinel. The `flat`
representation stores three `i64` slots `(a, b, kind)` per depth in one
`(3*d + 1)`-slot allocation. `build` and `drop` use per-shape recursive ADTs
with non-nullary end variants to exercise automatic drop walkers. Success,
limit, build, and drop lines are respectively `RESULT`, `LIMIT`, `BUILD`, and
`DROPPED`, followed by shape, depth, count, and sum where applicable.

The selected strategy is an explicit heap worklist or flat iterative walker
with explicit release, plus bounded recursion for nested ADT operations.
Frame-eliminated continuations remain deferred to a named compiler requirement.

## Depth ladder and caps

The restored probe ladder is `0, 1, 16, 256, 4096, 4097, 65536, 262144,
1048576`. The required coverage includes the limit rung 4096 and limit+1 rung
4097; the two largest rungs are escalation probes, not assumptions about
unbounded input safety.

The historical caged compile cap is 4 GB virtual memory and 60 seconds per
compile. The historical run cap is 32 GB virtual memory, an 8 MB stack, and 60
seconds per process. The default host stack limit was 16384 KB before the run
cap lowered it to 8192 KB. These are recorded probe conditions, not new
measurements.

Each rung names its input, expected output or failure, and instrument. A cap is
a recorded resource limit, not a claim that every input is safe. A timeout is a
cap failure class, not a stack measurement. The complete historical matrix and
host metadata are at `pre-cleanup:tiers/talma_r7/RESULTS.md`.

## Worklist and bounded-recursion contracts

- A worklist item names the node or frame, its owner, and the next child or
  release step.
- A move transfers the worklist item to the next phase. A drop releases the old
  frame exactly once.
- A flat walker keeps explicit state for the current node and remaining children.
  It does not hide an unbounded native recursive call.
- A bounded-recursion alternative records the maximum depth, the guard condition,
  and the error or trap produced when the bound is exceeded.
- A compiler continuation transform preserves output equality and the ownership
  of every frame. It requires positive and fire-on-fault tests and the immediate
  parent fixed-point check.

The derived bounds are separate from the measured probe rows. `work` is O(n)
time and O(n) heap/auxiliary space with explicit release; `flat` is O(n) time
and O(n) flat storage with one explicit free; bounded recursion uses O(limit)
stack and O(d) heap, with `limit = 4096`; the unguarded recursive baseline uses
O(depth) stack. The bounded guard checks the end sentinel first and compares
`depth >= limit` without overflowing the depth counter. Its failure channel is
the recorded sentinel `-1`, the `LIMIT` line, and exit 64. No `work`, `flat`, or
`bounded` driver uses non-tail recursion on input depth.

The fixture-local `std/deepwork` helper keeps its probe API private. Its
entry points include `dwRunRaw`, `dwBuildRaw`, `dwFreeRaw`, `dwPackRec`,
`dwWorkWalk`, `dwRunWork`, `dwFlatFill`, `dwFlatWalk`, `dwRunFlat`,
`dwPackBound`, `dwRunBounded`, and the deterministic payload/count/sum and
output helpers. These names belong to the historical probe module, not a new
public library API.

## Probe matrix and output bounds

The historical methods are `rec`, `work`, `flat`, `bounded`, `build`, and
`drop`, selected by argument. `rec` is the unguarded non-tail recursive
baseline. `work` uses an explicit heap worklist and iterative release; `flat`
uses a depth-indexed table and one explicit free; `bounded` checks the depth
guard before descending and releases iteratively. `build` and `drop` isolate
nested ADT construction from automatic release.

| method | recorded output and failure bound |
|---|---|
| `rec` | exact `RESULT` and exit 0 through depth 65536; historical exit 139 stack failure at depths 262144 and 1048576 under the 8 MB cap; other cap failures are not clean runs |
| `work` | exact `RESULT` and exit 0 at every recorded rung, including the escalation rungs |
| `flat` | exact `RESULT` and exit 0 at every recorded rung, with one allocation/free pair per run |
| `bounded` | exact `RESULT` and exit 0 through depth 4096; `LIMIT <shape> <depth> 4096` and exit 64 at 4097 and deeper, without a crash |
| `build` | exact `BUILD` and exit 0 through depth 65536; historical exit 139 construction failure at depths 262144 and 1048576 |
| `drop` | exact `DROPPED` and exit 0 through depth 65536; historical exit 139 construction failure before the release line at depths 262144 and 1048576 |

Positive equality requires `work` and `flat` to match the count and sum formula
where `rec` or `bounded` succeeds. Instrument-positive runs require
`MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`; representative Valgrind runs
require no invalid read, invalid write, or definite loss. Crash and guard-failure
arms are exit-code checks, not clean interposer or Valgrind claims.

## Nested ADT construction and release observation

The nested ADT probe records construction, drop, and release order. It checks
that a deep value is released through the worklist or flat walker and that no
frame is dropped twice. A leak or invalid access is a failed probe even when the
final output matches.

The historical observation found construction and automatic drop successful
through depth 65536 and construction failure at the two deepest rungs. All
arithmetic in the surrogate formulas remained `i64`-safe through depth
1048576. It did
not isolate an automatic recursive-drop overflow at a rung where construction
succeeded. A clean iterative construction at depth at least 262144 followed by a
drop overflow would falsify that observation. The memory instruments are the
malloc/free interposer for allocation counts and Valgrind for a bounded
invalid-access or leak reproduction when available. A clean timing run does not
establish non-leakage.

## Compiler-change trigger and falsifiers

A compiler change is required when a named deep input cannot be handled by the
existing library worklist contract and the missing condition is in the compiler's
ownership, drop, or tail-call path. The change record names the affected modules,
the depth ladder, the parent seed, and the expected failure behavior.

Falsifiers are native stack growth proportional to the deep input, a missing
release, a double release, an output mismatch, a guard that accepts an
over-bound input, or a compiler change without the required fixed-point and
memory checks.

## Non-claims

This decision adds no parser rewrite, JSON parser, regex or glob library, and no
phase-2 tool benchmark. It makes no timing claim and does not change compiler
source or the seed.
