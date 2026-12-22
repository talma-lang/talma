# Public snapshot provenance

This repository is the public Talma repository and the active development tree.
The source tree, tier records, closure records, fixed-point seeds, gates,
benchmarks, and measurement artifacts are public and inspectable. The private
pre-public commit history is not published.

Public history begins with the initial public import. Recorded merge commits,
pull-request numbers, action-run links, and local measurement paths in older
tier records refer to the pre-public development history. STATE.md starts an
empty public development ledger rather than carrying pre-public ledger rows. In
sanitized records, `<repo>` denotes the checkout root. The public snapshot
layout uses `current/` for the current tier, `stdlib/`, `collections/`,
`platform/`, and `benchmarks/` for live library and benchmark roots, `arcs/`
for arc records, `tiers/` for previous retained tiers, and `archive/` for
retired material; frozen records may retain old root-relative paths.

## Sanitization applied to this snapshot

- Historical prompt files and internal handover records were removed.
- Agent-specific role/process references and local agent configuration paths were removed.
- Absolute personal paths were replaced with `<repo>` or neutral placeholders.
- Live documentation references to an unpublished reference project were
  replaced with neutral wording. Pinned historical tier and source records
  retain their frozen hashes and may still mention that reference project.
