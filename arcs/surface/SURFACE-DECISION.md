# Surface decision

Status: current decision restored and trimmed from
`pre-cleanup:arcs/surface/SURFACE-DECISION.md`. The full historical proposal and
tradeoff record remain at that path. The phase order and named-tool-need rule
are in `docs/TOOL_LANGUAGE_PLAN.md`.

## Decision

Keep s-expressions for the first tools. Do not schedule a parser or surface
rewrite. The historical brace-scoped target remains a deferred design option at
`pre-cleanup:DESIGN.md`; it is not the current syntax.

The first tools are `tadu`, `tafind`, `tajq`, and `tagrep`, in that order. They live
in separate repositories and start only after the pre-application performance
milestone and a recorded external toolchain contract.

## Scope

In scope:

- the current s-expression reader and printer behavior;
- the current modules and library roots;
- the forms needed by the named tool workloads;
- regression fixtures for reader, printer, and compiler behavior;
- an explicit record when a named tool needs a new form.

Out of scope for this decision:

- a brace-scoped parser or a simultaneous surface migration;
- a new general-purpose type system;
- WASM, direct object emission, a Talma-written assembler, or a second backend;
- downstream application source in this repository.

## Options and tradeoffs

| option | decision | reason and falsifier |
|---|---|---|
| keep s-expressions | selected | preserves the current reader and compiler path; a named tool that cannot express its input or output with the current forms reopens the decision |
| adopt brace-scoped syntax | deferred | requires a parser, printer, diagnostics, fixtures, and migration plan; a named tool requirement without that plan is incomplete |
| add a second surface for one tool | deferred | requires a compatibility and module-boundary decision; a tool-specific parser without a recorded consumer contract is rejected |
| rewrite the compiler surface now | rejected | the current fixed point and behavioral gates provide no named requirement for a rewrite |

The tradeoff is between preserving the current toolchain and supporting a new
syntax. Keeping s-expressions minimizes the current change surface. A future
surface change must pay for reader, printer, diagnostics, library, fixture, and
fixed-point work rather than assuming that only the parser changes.

## First-tool shape requirements

| tool | required input and output shapes | surface consequence |
|---|---|---|
| `tadu` | directory traversal, file metadata, sizes, sorting, and text output | existing s-expression forms and library modules are sufficient unless a named input requires a new form |
| `tafind` | the next named tool's recorded input and output contract | reopen only if the named contract needs a form not present in the current surface |
| `tajq` | JSON input, object member ordering, filtering, and output | JSON parsing and number modeling remain library work; no parser surface rewrite is implied |
| `tagrep` | text input, pattern matching, and output | the current forms remain the default; a new pattern syntax is a named tool library decision |

A tool requirement is recorded with its input corpus, expected output, and the
current form that handles it. A requirement that needs a new form names the
form, its precedence, its diagnostics, and the affected fixtures.

## Implementation path

1. Record the named tool and its required shapes.
2. Check the current s-expression forms and library modules against those shapes.
3. Add only the missing library operation or form with a regression test.
4. Run the current fixed-point, behavioral, and relevant benchmark checks.
5. Update `docs/TOOL_LANGUAGE_PLAN.md`, `docs/ARCHITECTURE.md`, and the structure
   registry when a public type or module changes.

A surface change also requires a reader and printer update, diagnostics tests,
library migration notes, and a fixed-point comparison when compiler source or
`current/frozen.clif` changes. A documentation-only decision does not require a
new tier row or tag.

## Falsifiers

- A named tool cannot express a required input or output with the current forms
  and no library-only contract handles it.
- A brace-scoped or second-surface proposal lacks a parser, printer, diagnostics,
  fixture, and migration plan.
- A surface change breaks current reader, printer, behavioral, or fixed-point
  checks.
- A tool starts before the performance milestone and external toolchain contract
  are recorded.

## Non-claims

This decision does not add a parser, a brace-scoped syntax, a new type system, a
backend, or a downstream application. It does not change compiler source, the
seed, benchmark numbers, or CI configuration.
