# Strings benchmark corpus

The corpus serves the strings arc stages. `benchmarks/strings/RESULTS.md`
is the committed pre-feature baseline measured against `tiers/talma_p1b/frozen.clif`
using the raw-buffer fixtures (`wc_bytes/wc.talma`, `build_fmt/build_fmt.talma`)
and their C and Rust peers. `tiers/talma_s1/RESULTS.md` is the s1
String/stringByte measurement. `tiers/talma_s2/RESULTS.md` is the s2 view
measurement. `tiers/talma_s3/RESULTS.md` is the s3 scalar-iteration / validation /
JSON-escape measurement. `tiers/talma_s4/RESULTS.md` is the s4 formatting
measurement.

Workloads:

| workload | source | what it exercises |
|---|---|---|
| `wc_bytes` (baseline) | `wc_bytes/wc.talma` | byte and word count over a raw `(ptr, i64)` buffer (baseline floor; kept for A6) |
| `wc_bytes` (s1) | `wc_bytes/wc_str.talma` | the same count over `String` via `stringCopy` and checked `stringByte` |
| `build_fmt` (baseline) | `build_fmt/build_fmt.talma` | pre-feature raw-buffer baseline for string building and formatting (unchanged) |
| `str_ops` | `str_ops/str_ops.{talma,c,rs}` | construct `String` values with `stringCopy` and literals, fold through `stringByte`, drop |
| A7 JSON corpus (s1) | `a7/shape_{b,a,b_raw}.talma` | shape (b) `String` cell vs shape (a) `(len, ptr)` cell on short strings |
| `view_ops` (s2) | `view_ops/view_ops.{talma,c,rs}` | `stringCopy` once, `stringSlice` + nested `viewSlice`, fold with checked `viewByte`, drop |
| `view_ops_raw` (s2) | `view_ops/view_ops_raw.talma` | same view corpus with raw `loadI8` at the view `bytes` field via `rawV` (A6/A7 control) |
| `view_drop_live` / `view_drop_last` (s2) | `view_ops/view_drop_{live,last}.talma` | M9b drop observations: owner-live view drop vs last-owner drop |
| `utf8_ops` (s3) | `utf8_ops/utf8_ops.{talma,c,rs}` | deterministic well-formed UTF-8 corpus; `bytesValid` + `stringCopyValid`, iterate with `utf8DecodeAt`, fold scalars and drop |
| `utf8_ops_raw` (s3) | `utf8_ops/utf8_ops_raw.talma` | same corpus with raw `loadI8` scalar decode and no s3 decode helper (A6/A7 control) |
| `json_escape_ops` (s3) | `json_escape_ops/json_escape_ops.{talma,c,rs}` | deterministic `\uXXXX` + surrogate-pair corpus; parse/join with the spliced JSON library, encode with `utf8Encode`, fold bytes |
| `build_fmt_s4` (s4) | `build_fmt/build_fmt_s4.talma` | the `build_fmt` shape using `formatInt`; `build_fmt/build_fmt.talma` stays unchanged as the baseline source, and both share the unchanged C and Rust peers |
| `format_ops` (s4) | `format_ops/format_ops.{talma,c,rs}` | six scalars (ASCII, 2/3/4-byte, NUL, U+FFFE) plus five signed integers (including runtime i64 min), appended with `formatScalar`/`formatInt` into one fixed buffer and folded |
| `format_ops_raw` (s4) | `format_ops_raw.talma` | pattern-specific raw control for `format_ops`: inline `storeI8`/`idiv`/`irem` writes, no format builtins |

Each Talma workload has committed C (`-O0`, `-O2`) and Rust (`-O`) peers where
applicable. The C peers take the size as `argv[1]`; Talma has no argument access
yet, so `run.sh` compiles one Talma binary per size from a source constant.

```
bash benchmarks/strings/run.sh [seed.clif]
```

Seed selection: `run.sh` defaults to `tiers/talma_s4/frozen.clif`; `SEED=<path>` or
the first argument selects another `.clif` seed. It records the seed path, byte
size, and `sha256sum` in `tiers/talma_s4/RESULTS.md`.

Run rules: the script checks for a process above 5% CPU and exits nonzero before
timing or writing results when the machine is busy; captures raw stdout for
Talma, C -O0, C -O2, and Rust and compares byte-for-byte with `cmp` before
timing; times best-of-9 with min, median, and population variance; applies a
32 GB vmem cap and a 60 s per-process cap to runs (4 GB vmem to compiles);
records an empty-process instrument floor; runs a separate peak RSS pass with
`wait4`/`ru_maxrss`; records interposer allocation counts and requested bytes
for the format-only, String-conversion, bjq, `format_ops`, `build_fmt_s4`, and
`format_ops_raw` fixtures; runs the A6/A7-style helper vs raw-control
instruction and wall comparison; records `perf stat`/`perf record` outcomes;
and runs valgrind memcheck over the s4 fixture set when valgrind is on `PATH`.
It writes `tiers/talma_s4/RESULTS.md` and leaves `tiers/talma_s1/RESULTS.md`,
`tiers/talma_s2/RESULTS.md`, `tiers/talma_s3/RESULTS.md`, and the committed baseline
`benchmarks/strings/RESULTS.md` unchanged.

Results, conditions, instrument limits, and observations are in
`tiers/talma_s4/RESULTS.md`.
