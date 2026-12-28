# Talma tool-language plan

## Direction

Performance work comes before downstream applications. The planned external
command-line data tools are `bdu`, `bfd`, `bjq`, and `bgrep`, in that order. They
live in separate repositories and start only after the pre-application
performance milestone or an explicit recorded waiver. This repository keeps the
compiler, libraries, workloads, and benchmark protocol.

The named-tool-need rule applies to every feature: a feature enters the plan
with a named tool requirement or as a prerequisite for a phase-1 item. Resuming
parked features requires a new decision naming the tool and the requirement.
The first tools keep s-expressions; no parser or surface rewrite is scheduled.

## Phase order

1. Runtime strings and bytes, modules, the small standard library, collections,
   error paths, and the Linux/glibc platform layer.
2. Representation, sequencing, ownership, numeric, storage, map/set, view,
   deep-stack, and failure-channel prerequisites.
3. Compiler modularization and the discriminating self-host fixed point.
4. The surface decision for the first tools: keep s-expressions.
5. Tool libraries only when a named consumer needs them.

Phase 2 remains ordered `bdu`, `bfd`, `bjq`, `bgrep`. General-purpose ML features
outside the named need, including GADTs, typeclasses, typed effects, and
refinement types, remain deferred. The current backend is Cranelift with the
pinned assembler toolchain. The detailed current decisions are in `arcs/` and
the source bytes remain under `current/`, `stdlib/`, `collections/`, and
`platform/`.
