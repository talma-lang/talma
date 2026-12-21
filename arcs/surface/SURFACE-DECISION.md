# Phase 1 item 4 surface decision

**Status:** frozen by `talma_d1`. This is the decision record for phase 1 item 4
of `docs/TOOL_LANGUAGE_PLAN.md` (lines 108–110) and the open item `Surface
choice` (lines 402–403). It records the decision against the representative
first-tool source shapes for `bdu`, `bfd`, `bjq`, and `bgrep`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## 1. Status, authority, and scope

`(measured)` Authority is `docs/TOOL_LANGUAGE_PLAN.md` phase 1 item 4 (lines
108–110): "Brace-scoped surface, or an explicit later decision to keep
s-expressions for the first tools. The plan does not pre-decide the surface;
the arc makes the call against the first tools' source code." The plan's open
item `Surface choice` is at lines 402–403 and says the choice is decided at
phase 1 item 4.

`(measured)` The closed compiler self-modularization arc is
`talma_compiler/ARC-CLOSURE.md` (sha256
`9d5b4475d956219fdaf7bceba1b1d17bc79683366066a37436d42594353fe015`). The
approved arc proposal `talma_compiler/ARC-PROPOSAL.md` (sha256
`b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`) and
amendment `talma_compiler/ARC-AMENDMENT.md` (sha256
`e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`) stay
unchanged. `talma_x7` is the parent tier; `talma_d1` copies all 19 `talma_x7`
source files and `talma_x7/frozen.clif` byte-identically and changes no
compiler source, parser, lexer, loader, runtime, assembler, or build-driver
behavior. The current compiler surface is s-expressions:

- `(measured)` The lexer `talma_x7/lib/cmp/lexer.talma` produces `TLParen`,
  `TRParen`, `TLBracket`, `TRBracket`, `TInt`, `TString`, `TIdent`, and `TEof`
  tokens (`tokenize` at line 301, `lexOne` at line 143, `lexString` at line
  259). There is no brace token.
- `(measured)` The parser `talma_x7/lib/cmp/parser.talma` is
  `parseUnit`/`parseUnitGo` (lines 136–144), `parseExpr` (line 64),
  `parseList`/`parseListGo` (lines 82–103), and
  `parseByteList`/`parseByteListGo` (lines 106–132); it reads parenthesized
  lists and bracket byte lists into `Surface` nodes.
- `(measured)` The elaborator `talma_x7/lib/cmp/elab.talma` dispatches the
  existing surface forms `(defn ...)`, `(extern ...)`, `(extern-data ...)`,
  `(bytes ...)`, `(let ...)`, `(if ...)`, `(switch ...)`, `(match ...)`,
  `(tuple ...)`, `(getfield ...)`, `(fn ...)`, and `(fn-rec ...)` (lines
  258–266, 318–334). Module headers are s-expression forms `(use "...")` and
  `(export ...)`, parsed and traversed by the loader
  `talma_x7/lib/cmp/loader.talma` (`mlLoadProgram` and the module header
  checks).
- `(measured)` The compiler source tree, its 18 modules, the standard library,
  test fixtures, and gates are written in the same s-expression surface. The
  parent x7 seed chain reproduces byte-identically (`talma_x7/frozen.clif`,
  1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).

`(derived)` The named-tool-need rule in `docs/TOOL_LANGUAGE_PLAN.md` is
retained. P2, GADTs, typeclasses, associated types, effect rows, and refinement
types stay deferred; no general-purpose feature is added without a named tool
requirement or a phase-1 prerequisite. This increment makes no performance
claim and no runtime timing measurement. Scope falsifier: any
`talma_d1` source or seed byte differs from `talma_x7`, any compiler or parser
behavior changes, or the record claims a language feature or performance
result that `talma_d1` does not implement or measure.

## 2. Options considered and decision

The two options in the plan are:

- **Option A, brace-scoped surface.** Add a brace-scoped reader, lexer tokens,
  parser production, `Surface` representation, diagnostics, tooling, and
  module-header or loader support for braces, with a compatibility, dual-reader
  or migration plan for the existing s-expression source and tiers.
- **Option B, keep s-expressions for the first tools.** Build `bdu`, `bfd`,
  `bjq`, and `bgrep` on the existing s-expression surface without a parser,
  reader, `Surface`, or loader change; reopen only on an observable trigger.

**Decision:** keep s-expressions for the first tools

`(derived)` Rationale from the measured shapes and tradeoff evaluation in
sections 3 and 4: all four representative shapes already compile, assemble,
link, and run with the existing seed-derived compiler in the s-expression
surface; the existing lexer, parser, `Surface`, module headers, elaborator,
type checker, reuse pass, RC pass, diagnostics, self-host bootstrap, and
fixed-point chain already accept that surface with zero parser change. Option
A would add a new reader surface and a second accepted syntax for the same
`Surface` tree, requiring lexer/parser/loader/elaborator diagnostics, a
compatibility or migration strategy for every existing tier, and a new
self-host bootstrap check, none of which a named first-tool requirement
currently requires. Option B keeps the inherited fixed point and old-tier
reproductions intact and leaves the measured ceremony and parenthesis counts
as a bounded cost rather than paying the parser and migration cost before the
first tool exists.

`(measured)` Alternatives considered and why not chosen: Option A was not
chosen because the brace sketches in section 3 are illustrative and
non-compiling on the current x7 parser/toolchain, and no bounded bridge or
parser probe has been measured to show that a brace reader can preserve the
inherited fixed point and old-tier reproductions within the first-tool
schedule; a direct brace rewrite of the 19-file compiler tree (1234 parent
forms, 99 module forms, 10 extern copies) would touch every tier, gate, and
frozen seed at once. Keeping s-expressions with no surface work was chosen
because the measured shapes compile without new machinery and the plan's
named-tool-need rule does not name a brace requirement.

`(derived)` Decision falsifier: a named first-tool requirement that cannot be
met in the s-expression surface within the recorded source-shape and gate
bounds, a measured s-expression parser or source-shape defect that blocks a
required tool shape, or a bounded brace-reader probe showing that the brace
path preserves the inherited fixed point and old-tier reproductions without a
migration cost beyond the named tool's needs. If any of those observations
occurs, this decision reopens under section 6.

## 3. First-tool code shapes

`(measured)` The phase-2 workload roles from `docs/TOOL_LANGUAGE_PLAN.md`
phase 2 are retained:

- `bdu` first: directory traversal, stat, sizes, sorting, and output. The
  workload is syscall-bound and needs no regex, floats, or JSON.
- `bfd` next: path and fallible traversal/result handling.
- `bjq` optional later: JSON-value parsing and filtering.
- `bgrep` last: byte/string matching over input views and chunks.

`(measured)` Four committed representative s-expression fixtures under
`talma_d1/test/shapes/` compile with the `talma_d1` B compiler under `ulimit
-c 0; ulimit -v 4000000; timeout 60`, assemble with
`assembler/target/release/talma_assembler`, link with `cc`, and run with exit
0 and the exact output line below. They use existing compiler/stdlib/platform
capabilities only (`extern` `malloc`/`exit`/`write`, `data`, `match`, `String`,
`StringView`, `stringSlice`, `stringByte`, `stringLen`, `viewByte`, `viewLen`)
and implement no tool, filesystem traversal, JSON parser/serializer, regex, or
glob library. Counts are `(measured)` with `wc -l`, `wc -c`, and the structural
count scan in `talma_d1/test/d1_check.py` (top-level forms, balanced `(` and
`)` pairs outside comments and string literals, and tokens where a string
literal is one token and comments are skipped):

| tool | committed fixture path | exact output line | lines | bytes | forms | `(` | `)` | tokens |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `bdu` | `talma_d1/test/shapes/bdu_shape.talma` | `BDU_SHAPE entries=3 total=22 max=12` | 88 | 2860 | 19 | 177 | 177 | 716 |
| `bjq` | `talma_d1/test/shapes/bjq_shape.talma` | `BJQ_SHAPE ints=2 sum=12 strs=1 chars=2` | 112 | 3926 | 20 | 244 | 244 | 980 |
| `bfd` | `talma_d1/test/shapes/bfd_shape.talma` | `BFD_SHAPE ok=1 errs=1 total=7 code=6` | 87 | 3184 | 19 | 193 | 193 | 789 |
| `bgrep` | `talma_d1/test/shapes/bgrep_shape.talma` | `BGREP_SHAPE lines=2 hits=5 bytes=15 sum=1477` | 93 | 3796 | 18 | 202 | 202 | 850 |

`(measured)` Shape contents in the s-expression surface:

- `bdu_shape.talma` defines a directory-entry record `(data BduEntry (BduEntry
  (path String) (size i64)))` and an entry list, accumulates entries and
  sizes, compares sizes for the largest entry, and emits the deterministic
  summary.
- `bjq_shape.talma` defines a JSON-value-shaped ADT `JVal` with `JNull`,
  `JBool`, `JInt`, `JStr`, `JArr`, and `JObj` variants plus array/member list
  types, traverses with pattern matches through an object and array, filters
  integer and string values, and emits the summary.
- `bfd_shape.talma` defines a segment record, a path record, and a result
  record `BfdResult` with `BfdOk` and `BfdErr`; its walk returns an explicit
  result record on success or on the first over-bound segment, and the summary
  reports both paths.
- `bgrep_shape.talma` defines a line/chunk record `BgrepChunk`, takes
  `StringView` slices with `stringSlice`, scans bytes with `viewByte`/`viewLen`
  for a match byte, computes a checksum, and emits the summary.

`(measured)` Illustrative brace-scoped sketches, labeled illustrative and
non-compiling: the brace sketches below are design sketches, not claims of
implemented syntax. They are not parsed or compiled by the existing compiler;
the current x7 lexer rejects `{`/`}` with `errBadByte` and the current parser
accepts only parenthesized lists. They show the equivalent source shapes only
for the tradeoff comparison. Sketch line counts are measured from these code
blocks (bdu 5 lines, bjq 6 lines, bfd 7 lines, bgrep 7 lines; brace pairs 8,
6, 7, 4).

```text
bdu: record Entry { path: String, size: i64 }
fn total(xs) { fold(xs, 0, fn (a, e) { a + e.size }) }
fn largest(xs) { fold(xs, 0, fn (a, e) { if e.size > a { e.size } else { a } }) }
fn main() { let xs = [Entry("src", 3), Entry("lib", 7), Entry("docs", 12)]
  print("BDU_SHAPE entries=3 total=22 max=12") }
```

```text
bjq: variant JVal { JNull, JBool(i64), JInt(i64), JStr(String), JArr(JList), JObj(JList) }
fn walk(v) { match v { JInt(n) => n, JStr(s) => len(s), JArr(xs) => sum(xs), _ => 0 } }
fn sum(xs) { fold(xs, 0, fn (a, x) { a + walk(x) }) }
fn main() { let obj = JObj([("a", JInt(7)), ("b", JArr([JInt(5), JStr("xy")]))])
  let st = summarize(obj)
  print("BJQ_SHAPE ints=2 sum=12 strs=1 chars=2") }
```

```text
bfd: record Seg { name: String, len: i64 }
variant Result { Ok(String, i64), Err(String, i64) }
fn walk(ps, path, acc) { match ps { [] => Ok(path, acc)
  [s, ..rest] => if s.len > 4 { Err(path, s.len) } else { walk(rest, path, acc + s.len) } } }
fn main() { let good = walk([Seg("a", 3), Seg("bb", 4)], "src", 0)
  let bad = walk([Seg("a", 3), Seg("cccccc", 6)], "src", 0)
  print("BFD_SHAPE ok=1 errs=1 total=7 code=6") }
```

```text
bgrep: record Chunk { line: i64, hits: i64, sum: i64 }
fn scan(v) { fold(view(v), Chunk(0, 0, 0), fn (c, b) { Chunk(c.line, c.hits + (b == 97), c.sum + b) }) }
fn main() { let c1 = scan("alpha beta"); let c2 = scan("gamma")
  let hits = c1.hits + c2.hits
  let bytes = len("alpha beta") + len("gamma")
  let sum = c1.sum + c2.sum
  print("BGREP_SHAPE lines=2 hits=5 bytes=15 sum=1477") }
```

`(derived)` The s-expression shapes and brace sketches cover the same four
workload shapes; neither sketch is parsed, compiled, or timed, and the brace
sketches are not a claim that brace syntax exists in the compiler. Falsifier:
a shape fixture fails to compile, link, run, or match its recorded output or
counts, or the record presents a brace sketch as compiling syntax.

## 4. Tradeoff evaluation

Each dimension below is stated with its evidence label and falsifier.

### (a) Ergonomics, readability, and ceremony

`(measured)` The four s-expression fixtures are 18–20 top-level forms, 716–980
tokens, and 177–244 balanced parenthesis pairs each; `bjq_shape.talma` is the
largest at 112 lines, 3926 bytes, 20 forms, 244 pairs, and 980 tokens. The
shapes show the ceremony sources: `(defn name ((p T) ...) Ret ...)` headers,
nested `(let x e ...)` bindings, explicit `(match e ((Ctor f...) body) (_
default))` arms, and parenthesized operator calls such as `(icmpGt s best)`.

`(derived)` Readability tradeoff: the s-expression syntax makes every form and
match arm an explicit list and makes nesting depth visible in indentation and
parentheses, at the cost of parenthesis ceremony and a required `_` default arm
for every `match` in the current T7 surface. The illustrative brace sketches
use 5–7 lines and 4–8 brace pairs each, showing lower delimiter ceremony for
the same shapes; that reduction is not available in the committed compiler
without Option A. Falsifier for the ceremony claim: a named first-tool shape
whose s-expression form count, token count, or nesting depth exceeds the
recorded bounds by an amount that a brace sketch removes while preserving the
same behavior and compiler invariants.

### (b) Error-proneness

`(derived)` Parenthesis balance is the primary surface failure mode for
s-expressions: the lexer reports `unexpected ')'` (`errUnmatchedRp`),
`unterminated '('` (`errUntermLp`), `expected ')'` (`errRbForLp`,
`errRpForLb`), and `unexpected ']'`/`unterminated '['` for byte lists
(`talma_x7/lib/cmp/lexer.talma`), and the parser calls `lexDie` on unbalanced
lists and malformed forms. A misplaced parenthesis in a deeply nested `(let
...)` shape can be caught by the lexer/parser at the first unmatched close or
unterminated open; the four committed shapes are balanced at 177/177, 244/244,
193/193, and 202/202 pairs, and the decision gate includes a paren-balance
structural check. Option A would replace delimiter balance with brace, scoping,
and statement/member separator failure modes; the existing compiler has no
brace diagnostics, and new brace rules for scoping, block boundaries, and
separators would need new parser and diagnostic tests. No bug-count claim is
made for either surface. Falsifier: a measured source-shape defect on a named
first tool that the existing s-expression diagnostics do not report at the
first malformed form, or a brace-reader probe showing fewer failure modes with
equal or better diagnostic coverage and no new ambiguity.

### (c) Parser and existing compiler reuse

`(measured)` The existing compiler accepts the four shapes with no parser,
lexer, `Surface`, elaborator, monomorphizer, typecheck, reuse, RC, emit,
diagnostic, or loader change: the B compiler is built from the byte-identical
`talma_d1` copy of `talma_x7` and compiles all four fixtures to exit 0. The
existing surface facts are the `Token`/`Surface` types and parser/elaborator
functions cited in section 1; module headers `(use ...)`/`(export ...)` and
the loader are s-expression forms too.

`(derived)` Option B has zero parser change and reuses the existing lexer,
parser, `Surface`, loader header forms, elaborator, module DAG, and emitted
CLIF path. Option A requires new lexer tokens for `{` and `}`, parser
productions for brace blocks/records/separators, a `Surface` representation
for the new forms, loader support for brace headers if module syntax changes,
diagnostics with new source positions, and new gate/fixture coverage; it also
requires a bootstrap plan because the self-host fixed point compiles the
compiler source with the parent seed. The cost is derived from the existing
s-expression-only token/parser/elaborator design, not a performance claim.
Falsifier: adding braces requires zero parser/Surface/loader changes, or the
s-expression path cannot express a named first-tool shape without parser work.

### (d) S-expression reader compatibility

`(measured)` Every committed `.talma` source, module header, compiler module,
stdlib module, fixture, and gate input in the repository uses the
s-expression surface. At baseline `6c2e8ce54efb02b7804507d31ea247e57336beb9`,
the repository holds 1280 `.talma` files (856579 lines, 42637105 bytes; command
and form scan in dimension (e)); the parent compiler tree holds 19 files with
1234 parent forms and 99 module forms. The current gate and CI invoke
`talma_d1/check-step.sh`, which compiles that tree and runs inherited
old-tier reproductions.

`(derived)` Keeping s-expressions requires no dual reader, no migration, no
compatibility shim, and no rewrite of existing `.talma` files, module headers,
compiler tree, tests, or gates. Choosing Option A would require either a
dual-reader bridge that accepts both surfaces during a transition or a
migration of compiler modules, stdlib modules, tests, gates, and frozen seeds;
the bridge must also keep the old tiers' frozen artifacts and fixed points
reproducible, and a migration must preserve the 1234 parent forms and 99
module forms or record explicit reassignments. Falsifier: a brace reader that
accepts the existing reader-compatible `.talma` corpus without a bridge or
migration, or an existing `.talma` file that the current reader cannot parse.

### (e) Migration cost from existing Talma-language code and tests

`(measured)` At baseline commit
`6c2e8ce54efb02b7804507d31ea247e57336beb9`, running `git ls-tree -r
--name-only 6c2e8ce` and counting `.talma` paths, `git show
6c2e8ce:<path>` line/byte counts, and a top-level `(` form scan (comments and
string literals skipped) gives:

| baseline scope | count | command |
|---|---:|---|
| `.talma` files | 1280 | `git ls-tree -r --name-only 6c2e8ce \| grep '\.talma$'` |
| `.talma` lines | 856579 | per-file `git show 6c2e8ce:<path>` newline count |
| `.talma` bytes | 42637105 | per-file `git show 6c2e8ce:<path>` byte length |
| `.talma` top-level forms | 94667 | per-file top-level `(` scan with comments/strings skipped |
| compiler tree files | 19 | `talma_x7/src/compiler.talma` plus 18 `talma_x7/lib/cmp/*.talma` |
| compiler parent forms | 1234 | `talma_x7/test/expected_module_forms.tsv` `form` rows and manifest form sum |
| compiler module forms | 99 | `talma_x7/test/expected_module_forms.tsv` `module_form` rows |
| compiler parent externs | 10 | `talma_x7/test/expected_module_forms.tsv` `extern` rows (19 copies) |

`(derived)` The counts are qualified by baseline `6c2e8ce` so later tiers do
not invalidate the record. Option B incurs zero migration for all 1280 files
and for the compiler tree's 19 files, 1234 parent forms, 99 module forms, and
10 extern copies; existing gates and old roots stay byte-identical. Option A
would need a migration or bridge for every `.talma` file, module header,
gate, test, compiler module, and frozen seed, with old-tier reproductions
preserved. Falsifier: a brace migration that touches no existing `.talma` file
while keeping the fixed point, or a baseline count that cannot be reproduced
at `6c2e8ce` by the recorded command.

### (f) Performance and size impact

`(measured)` No runtime performance claim and no timing measurement are made
by this decision record or `talma_d1`; `docs/PERFORMANCE_DISCIPLINE.md`
governs any future measurement. The gate is correctness-only with no wall-clock
timing assertion. `talma_d1` copies the parent source and seed byte-identically:
`talma_d1/frozen.clif` is 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, delta 0
from `talma_x7/frozen.clif`.

`(derived)` Source and compiler implications from the shapes: the four
s-expression fixtures contribute 18–20 forms and 716–980 tokens each, with
177–244 parenthesis pairs; the brace sketches contribute 5–7 lines and 4–8
brace pairs each but are not parsed, so no AST, compile-time, or code-size
measurement exists for them. Option B adds no lexer/parser/AST/compile-time
work to the compiler, so the self-hosted CLIF path and fixed point stay on the
inherited seed. Option A would add token/parse branches and diagnostics and
would require a new fixed-point and reproduction measurement before any
compile-time or code-size claim; without the full `docs/PERFORMANCE_DISCIPLINE.md`
record (command, machine, flags, caps, N, variance, baseline, and instrument
limits), no timing or performance claim is made. Falsifier: any timing or
performance statement not accompanied by the full discipline record, or a
measured parser/code-size regression caused by the chosen path.

### (g) Effect on language, tooling, and gates

`(measured)` `talma_d1` copies 20/20 files byte-identically (19 source files
plus `frozen.clif`); the chain from parent P (`talma_x7/frozen.clif`) with
`-I talma_d1/lib` gives `clif_A == clif_B` (signal `same`, expected for the
byte-identical copy) and `clif_B == clif_C` (hard fixed point); self-emission
equals `talma_d1/frozen.clif` and `talma_x7/frozen.clif`; the 19/19 old-tier
reproductions and inherited gates remain green. `talma_build.sh` and
`assembler/` are unchanged.

`(derived)` Under Option B the patch/lexer/parser/`Surface`/module loader/module
header/elaborator/typecheck/reuse/RC/emit chain, bootstrap chain, seed chain,
model corpus, frozen records, old-root hashes, tests, gates, CI/docs rules,
and `talma_build.sh`/assembler all stay unchanged; the only changes are the
decision record, the `talma_d1` tier files, and the required docs/CI pointers.
Under Option A the same chain would gain a second surface and new gates,
bootstrap checks, and compatibility/migration checks, with deferred scope
still limited by the named-tool-need rule (no P2, GADTs, typeclasses, effect
rows, or refinement types). Falsifier for the gate/language claim: an inherited
assertion, fixed point, old-tier reproduction, frozen record, or assembler
behavior changes without a recorded gate adaptation, or Option A is left
unimplemented while claiming brace support.

## 5. Implementation path for item 5, item 6, and phase 2

`(derived)` With the selected decision, `bdu`, `bfd`, `bjq`, and `bgrep` are
built on the existing s-expression surface. No parser/surface work is
scheduled: no lexer, reader, parser, `Surface`, loader, module-header,
elaborator, or diagnostic change is planned for the surface, and no dual
reader or migration is required. Phase 1 item 5 proceeds next under the
named-tool-need rule: add only the libraries a named tool needs (for example a
JSON parser/serializer when `bjq` needs it; floats only when a named tool
requires them; regex or glob only when `bgrep` or another named tool needs
them), each with its own bounded proposal and tier under the existing gate.
Item 6 performance primitives remain gated on a named tool and a measurement
showing the need. Phase 2 keeps the recorded order `bdu`, `bfd`, `bjq`,
`bgrep`, with `bdu` first.

`(derived)` The revisit trigger specification is: if a named first-tool
requirement cannot meet the recorded source/ergonomics/error-proneness bounds
on the s-expression surface, or a measured parser/source-shape defect blocks a
required tool shape, or a named tool need requires braces, reopen the surface
choice with the named tool, the concrete shape/bound failure, and the bounded
parser/bridge probe. A reopen does not authorize a compiler change by itself;
it requires a new bounded decision update and gate plan. Falsifier for the
implementation path: a surface/parser change is scheduled without a named
trigger, or item 5/6/phase-2 work is claimed as implemented in this increment.

## 6. Falsifiers and revisit triggers

`(derived)` Load-bearing falsifiers for the decision and tradeoffs:

- **Decision falsifier:** a named first-tool requirement cannot be expressed
  within the recorded s-expression source-shape, ergonomics, or error-proneness
  bounds, or a measured parser/source-shape defect blocks the required shape.
  Observation: the named tool fails to compile or requires a source shape not
  representable without a reader/parser change.
- **Ergonomics/error-proneness falsifier:** a measured first-tool shape exceeds
  the recorded form/token/paren bounds by an amount that changes the decision,
  or a malformed shape is not reported at the first malformed form.
- **Parser-reuse falsifier:** a required first-tool shape needs a new lexer
  token, parser production, `Surface` form, loader header change, or
  diagnostic change, or the existing parser rejects a valid required shape.
- **Compatibility/migration falsifier:** an existing `.talma` or module header
  is not reader-compatible, or a brace path is claimed to preserve the fixed
  point and old-tier reproductions without a bridge or migration.
- **Performance/size falsifier:** a timing or performance claim appears without
  the full `docs/PERFORMANCE_DISCIPLINE.md` record, or the chosen path causes a
  measured regression that is not recorded.
- **Gate/language falsifier:** an inherited assertion, fixed point, old-tier
  reproduction, frozen record, or assembler behavior changes without a
  recorded adaptation.

`(derived)` Revisit triggers, each observable and owned by the next surface
decision record:

1. A named first-tool requirement (`bdu`, `bfd`, `bjq`, or `bgrep`) cannot meet
   the recorded source/ergonomics/error-proneness bounds (for example, a
   required shape exceeds the recorded form/token/paren envelope or needs a
   missing source construct). Owner: the named tool's tier record. Condition:
   the failing source shape and measured counts are recorded.
2. A measured parser/source-shape defect blocks a required tool shape, with a
   minimal reproducer and first divergence. Owner: the parser or surface tier
   that owns the defect. Condition: the reproducer fails on the s-expression
   parser.
3. A named tool need requires braces, with a bounded brace-reader or bridge
   probe showing that the brace path preserves the inherited fixed point and
   old-tier reproductions without a migration cost beyond item 5. Owner: a new
   bounded surface decision. Condition: the probe and migration cost are
   measured.

The reopen condition is the decision falsifier above occurring with its
observation recorded; the decision stays in force until then. Falsifier for a
revisit claim: a reopen is asserted on general preference or an unmeasured
claim rather than an observable trigger.

## 7. Plan pointer and non-claims

`(measured)` Plan pointer: `docs/TOOL_LANGUAGE_PLAN.md` is the authority for
phase 1 item 4 and the surface-choice open item. This decision record resolves
the `Surface choice` open item with `keep s-expressions for the first tools`.
Phase 1 item 5 is next under the named-tool-need rule. The phase-2 order `bdu`,
`bfd`, `bjq`, `bgrep` is retained. The closed compiler arc remains
`talma_compiler/ARC-CLOSURE.md`; the representation and sequencing prerequisite
arc remains `talma_prereqs/ARC-CLOSURE.md`.

`(derived)` Non-claims for `talma_d1`: no compiler source, seed, parser, lexer,
loader, runtime, assembler, or build-driver change; no item 5 library, no JSON
parser or serializer, no float type or operation, no regex or glob library; no item
6 performance primitive; no phase-2 tool implementation; no P2, GADTs,
typeclasses, effect rows, or refinement types; no new `.talma` module under
`talma_prereqs/lib/`; `STATE.md` is not edited; `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-AMENDMENT.md`, and `talma_compiler/ARC-CLOSURE.md` are
unchanged; no `talma_x8/`; no performance claim without the full
`docs/PERFORMANCE_DISCIPLINE.md` record; no new language feature beyond this
bounded decision. Falsifier for the non-claims: any diff in `talma_d1` that
changes one of those artifacts, adds an item 5/6/phase-2 implementation, or
asserts a performance result without the full record.
