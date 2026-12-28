# Design

Talma is a pure, immutable functional language with algebraic data types and
pattern matching. The current surface uses s-expressions. The compiler inserts
reference counts, elides redundant operations, and emits native code through
Cranelift.

The current direction is in `docs/TOOL_LANGUAGE_PLAN.md`. Measurement rules are
in `docs/PERFORMANCE_DISCIPLINE.md`. The compiler source is under `current/`;
the live library roots are `stdlib/`, `collections/`, and `platform/`.

The design does not claim general-purpose polymorphism, floating-point support,
or a completed downstream tool. A feature requires the named-tool-need rule and
a recorded decision before it enters the plan.
