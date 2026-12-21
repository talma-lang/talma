# Strings arc

`ARC-PROPOSAL.md` is the arc-shape proposal for runtime strings and bytes
(`docs/TOOL_LANGUAGE_PLAN.md` phase 1, item 1). It decides the Unicode model
and the runtime cell shape, plans the tier ladder, and records the findings
that constrain both. It builds nothing.

The arc is closed at `talma_s4`. The closure record is `ARC-CLOSURE.md`. The
four frozen tiers and seeds:

| tier | frozen seed | bytes | sha256 |
|---|---|---:|---|
| `talma_s1` | `talma_s1/frozen.clif` | 862819 | `59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d` |
| `talma_s2` | `talma_s2/frozen.clif` | 878773 | `947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d` |
| `talma_s3` | `talma_s3/frozen.clif` | 904689 | `00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60` |
| `talma_s4` | `talma_s4/frozen.clif` | 916453 | `bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b` |

Results and as-built records: `talma_benchmarks/strings/RESULTS.md`
(pre-feature baseline), `talma_s1/RESULTS.md`, `talma_s2/RESULTS.md`,
`talma_s3/RESULTS.md`, `talma_s4/RESULTS.md`, and
`talma_s4/FREEZE_READINESS.md`.

`model/` is the executable test corpus for the model the proposal decides:
a scalar-level UTF-8 decoder and validator, and six fixtures covering a
multi-byte sequence, an overlong encoding, a surrogate code point, a lone
continuation byte, a truncated sequence, and JSON `\u` escapes with a
surrogate pair. The corpus still compiles against the P1b compiler from
`talma_p1b/frozen.clif`.

```
bash model/run.sh
```

The script compiles each fixture with the P1b compiler and prints one line
per fixture with its verdict. It also runs a fire-on-fault stage: three rule
drops are applied to the decoder with `sed`, and each must be caught by a named
fixture. The script exits nonzero on a failure.

The fixtures write their bytes with `storeI8` at runtime rather than as source
literals. A non-UTF-8 literal cannot reach the assembler: the compiler emits
payload bytes verbatim and `assembler/src/main.rs` reads the `.clif` with
`fs::read_to_string`. See section 2.2 of the proposal.
