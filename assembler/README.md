# talma_assembler

Reads a `.clif` text file with optional `;@` directives, produces a linkable object file.

```
talma_assembler [--target <id>] <input.clif> <output.o>
```

## What this tool is for

The Talma compiler chain emits Cranelift IR text. This assembler turns that text into a `.o` file that the system linker (`ld`, `cc`) can consume. It is the bridge between Talma's frontend (currently `talma_tier0` in Dart) and a runnable executable.

The crate name is `assembler`; the binary name is `talma_assembler`. The crate is permanent in the chain — or as permanent as anything in this project. Eventually some far-future tier may emit object files directly and retire this tool, but that is not on any current roadmap.

## Input format

The input is a `.clif` text file as accepted by `cranelift-reader::parse_functions`, plus four optional comment-prefixed directives the assembler scans before invoking the parser:

| Directive | Effect |
|---|---|
| `;@data <name> "<bytes>"` | Register a static data symbol containing the given bytes. Supports the four escapes `\n`, `\0`, `\\`, `\"`. |
| `;@externfunc <name> (<arg-types>) -> <ret-type>` | Declare an imported function symbol with the given C ABI signature (argument types comma-separated; types are `i8`/`i16`/`i32`/`i64`/`f32`/`f64`). |
| `;@externdata <name>` | Declare an imported data symbol (e.g., libc's `stdout`). |
| `;@target <id>` | Select the target identifier for the explicit ISA path. At most one such line is allowed; a second line is an error naming `;@target` and the line. |

### Target selection

An identifier matches `^[a-z0-9_]+-[a-z0-9_]+-[a-z0-9_]+$` (three
nonempty components separated by single hyphens; lowercase ASCII letters,
digits, and underscores only). The assembler maps the two canonical
identifiers:

| target id | target-lexicon triple |
|---|---|
| `linux-glibc-x86_64` | `x86_64-unknown-linux-gnu` |
| `linux-glibc-aarch64` | `aarch64-unknown-linux-gnu` |

The optional `--target <id>` flag may appear only in the leading position
before the two positional paths. A malformed id, an empty id, a missing
value, a duplicate flag, or any other argument shape exits nonzero with a
diagnostic naming `--target`; the usage line carries the accepted grammar.

If both `--target` and a `;@target` directive are present they must match.
A mismatch exits nonzero naming both ids and writes no object. Equal values
are accepted. Target resolution validates the id and table membership,
parses the triple, checks the triple's architecture and OS against the host
triple, and only then calls `cranelift_codegen::isa::lookup`. An unknown id,
a malformed id, an unmapped triple, a non-host architecture or OS, or a
lookup failure exits nonzero naming the id and writes no object; a
pre-existing output path is left untouched. The explicit path uses baseline
target features, `is_pic=true`, `preserve_frame_pointers=true`, and the
`TALMA_ASM_OPT_LEVEL` behavior; it need not produce bytes identical to the
default host-native path.

With neither flag nor directive, the assembler keeps the inherited
two-positional-argument grammar and `cranelift_native::builder()` path, and
produces byte-identical objects to the parent assembler for the same
unmarked `.clif`.

Within the `.clif` text, references to functions and data symbols use **human-readable `%name` form** in directives and function-list entries; the assembler rewrites these to Cranelift's required `u0:N`/`u1:N` form before parsing. This is a quirk of how `cranelift-reader` and `cranelift-module` interface — see the implementation comments in `src/main.rs`.

## Optimisation level

The ISA is built with Cranelift `opt_level=speed` by default. `TALMA_ASM_OPT_LEVEL`
(`none`, `speed`, `speed_and_size`) overrides it. Any other value exits nonzero
with an error naming `TALMA_ASM_OPT_LEVEL` and the accepted values. The CLIF
text is the input and does not change; the default is the shipped setting and
every gate uses it.

## Linkage

All locally-defined functions and data symbols are emitted with `Linkage::Export`. Externs declared via `;@externfunc` / `;@externdata` are emitted with `Linkage::Import`. This is adequate for T1; tighter symbol visibility can be added later.

## Smoke test

The end-to-end test for the assembler lives at `../talma_tier0/test/golden/` and is hand-written `.clif` initially (so we can verify the backend independently of the Dart frontend). See `tests/` once it exists.
