//! talma_assembler — turn `.clif` text into a linkable object file.
//!
//! See `../README.md` for the directive grammar and invocation contract.
//!
//! # Why the symbol table is non-trivial
//!
//! `cranelift-reader::parse_functions` accepts function/data names in two
//! forms: `%name` (human-readable) and `uN:M` (numeric). Only the numeric
//! form survives into the object backend — `cranelift-module` panics on
//! `ExternalName::TestCase`, which is what `%name` parses to. So the
//! assembler does a text-level rewrite of `%foo` → `u0:N` (functions) or
//! `u1:N` (data), where the index `N` matches the `FuncId`/`DataId` returned
//! by the module's `declare_function`/`declare_data` calls.
//!
//! The contract is:
//!
//! * Externs are declared before local symbols within each namespace, in
//!   directive order. Locals follow in source order.
//! * `declare_function` and `declare_data` return ids that increment from 0
//!   in call order, so call order must match the indices used by the rewrite.
//!
//! Reference: `bytecodealliance/wasmtime/cranelift/src/compile.rs` follows
//! the same pattern in `clif-util`.

use std::collections::HashMap;
use std::env;
use std::fmt;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

use cranelift_codegen::ir::{AbiParam, Function, Signature, UserFuncName, types};
use cranelift_codegen::isa::{CallConv, OwnedTargetIsa};
use cranelift_codegen::settings::{self, Configurable, Flags};
use cranelift_codegen::Context;
use cranelift_module::{DataDescription, DataId, FuncId, Linkage, Module};
use cranelift_object::{ObjectBuilder, ObjectModule};
use target_lexicon::Triple;

mod inline_pass;

const USAGE: &str = "usage: talma_assembler [--target <id>] <input.clif> <output.o>";

/// Calling convention for Talma-internal functions. Talma `defn`s use this
/// so tail calls can lower to `return_call`. Currently advisory — the
/// assembler accepts whatever conv the parsed .clif declares — but
/// documents the policy Dart-side emitters should target. Mirrors fungal's
/// `INTERNAL_CALL_CONV` constant.
#[allow(dead_code)]
const INTERNAL_CALL_CONV: CallConv = CallConv::Tail;

/// Calling convention for libc and other foreign imports/exports. Talma's
/// `extern` declarations and the program's `main` entry both use this.
const FFI_CALL_CONV: CallConv = CallConv::SystemV;

// --- Errors -----------------------------------------------------------------

#[derive(Debug)]
enum AssemblerError {
    Argv,
    Target { reason: String },
    Io { path: PathBuf, source: io::Error },
    Directive { line: usize, reason: String },
    Symbol { reason: String },
    Parse { reason: String },
    Cranelift { stage: &'static str, reason: String },
}

impl fmt::Display for AssemblerError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            AssemblerError::Argv => f.write_str(USAGE),
            AssemblerError::Target { reason } => f.write_str(reason),
            AssemblerError::Io { path, source } => {
                write!(f, "{}: {source}", path.display())
            }
            AssemblerError::Directive { line, reason } => {
                write!(f, "line {line}: {reason}")
            }
            AssemblerError::Symbol { reason } => write!(f, "symbol: {reason}"),
            AssemblerError::Parse { reason } => write!(f, "parse: {reason}"),
            AssemblerError::Cranelift { stage, reason } => {
                write!(f, "{stage}: {reason}")
            }
        }
    }
}

impl std::error::Error for AssemblerError {}

type Result<T> = std::result::Result<T, AssemblerError>;

fn io_err<P: AsRef<Path>>(path: P, source: io::Error) -> AssemblerError {
    AssemblerError::Io { path: path.as_ref().to_path_buf(), source }
}

fn cranelift_err<E: fmt::Display>(stage: &'static str) -> impl FnOnce(E) -> AssemblerError {
    move |e| AssemblerError::Cranelift { stage, reason: e.to_string() }
}

fn dir_err(line: usize, reason: impl Into<String>) -> AssemblerError {
    AssemblerError::Directive { line, reason: reason.into() }
}

// --- Newtype indices --------------------------------------------------------

/// Index into Cranelift's user namespace 0 (functions). The numeric form
/// in rewritten `.clif` text is `u0:N` where `N` is this value.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
struct FuncIdx(u32);

/// Index into Cranelift's user namespace 1 (data symbols). The numeric form
/// in rewritten `.clif` text is `u1:N` where `N` is this value.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
struct DataIdx(u32);

/// A resolved name. The newtypes prevent accidentally writing a function
/// reference into the data namespace or vice versa during text rewriting.
#[derive(Clone, Copy, Debug)]
enum Symbol {
    Function(FuncIdx),
    Data(DataIdx),
}

impl Symbol {
    fn rewrite(&self) -> String {
        match self {
            Symbol::Function(FuncIdx(n)) => format!("u0:{n}"),
            Symbol::Data(DataIdx(n)) => format!("u1:{n}"),
        }
    }
}

// --- Main / run -------------------------------------------------------------

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("talma_assembler: {e}");
            ExitCode::FAILURE
        }
    }
}

fn run() -> Result<()> {
    let (cli_target, input_path, output_path) = parse_args()?;
    let source = fs::read_to_string(&input_path).map_err(|e| io_err(&input_path, e))?;

    let directive_target = scan_target_directive(&source)?;
    let resolved_target = resolve_target(cli_target, directive_target)?;

    let directives = scan_directives(&source)?;
    let local_function_names = scan_function_names(&source)?;
    let noinline_names = scan_noinline_names(&source)?;
    let noinline_flags = resolve_noinline_flags(&noinline_names, &local_function_names)?;
    let symbols = build_symbol_table(&directives, &local_function_names)?;
    let rewritten = rewrite_names(&source, &symbols)?;

    let isa = match resolved_target {
        Some((id, label)) => make_isa_target(&id, label)?,
        None => make_isa_native()?,
    };
    let module_name = input_path
        .file_stem()
        .and_then(|s| s.to_str())
        .unwrap_or("module");
    let builder = ObjectBuilder::new(
        isa,
        module_name,
        cranelift_module::default_libcall_names(),
    )
    .map_err(cranelift_err("ObjectBuilder"))?;
    let mut module = ObjectModule::new(builder);

    let data_ids = declare_data(&mut module, &directives)?;
    declare_extern_functions(&mut module, &directives)?;

    let parsed = cranelift_reader::parse_functions(&rewritten)
        .map_err(|e| AssemblerError::Parse { reason: e.to_string() })?;
    if parsed.len() != local_function_names.len() {
        return Err(AssemblerError::Symbol {
            reason: format!(
                "parsed {} functions but scanned {} headers",
                parsed.len(),
                local_function_names.len()
            ),
        });
    }

    let extern_noreturn: Vec<bool> = directives
        .iter()
        .filter_map(|d| match d {
            Directive::ExternFunc { ret, .. } => {
                Some(matches!(ret, CType::Noreturn))
            }
            _ => None,
        })
        .collect();
    let extern_func_count = extern_noreturn.len();
    let (parsed, inline_stats) =
        inline_pass::inline_calls(parsed, extern_func_count, &extern_noreturn, &noinline_flags)
            .map_err(|reason| AssemblerError::Cranelift {
                stage: "inline_calls",
                reason,
            })?;
    if env::var_os("TALMA_ASM_INLINE_STATS").is_some() {
        eprintln!(
            "inline-pass input={} functions={} eligible_callees={} inlined_call_sites={} preserved_export_roots={} dce_removed_functions={} dce_removed_data={} cost_rejected_callees={} cap_rejected_sites={} inlined_instructions={} rounds={}",
            input_path.display(),
            inline_stats.functions,
            inline_stats.eligible_callees,
            inline_stats.inlined_call_sites,
            inline_stats.preserved_export_roots,
            inline_stats.dce_removed_functions,
            inline_stats.dce_removed_data,
            inline_stats.cost_rejected_callees,
            inline_stats.cap_rejected_sites,
            inline_stats.inlined_instructions,
            inline_stats.rounds,
        );
    }

    let local_func_ids =
        declare_local_functions(&mut module, &parsed, &local_function_names)?;

    define_data(&mut module, &directives, &data_ids)?;
    define_local_functions(&mut module, parsed, &local_func_ids, &local_function_names)?;

    let bytes = module.finish().emit().map_err(cranelift_err("emit"))?;
    fs::write(&output_path, bytes).map_err(|e| io_err(&output_path, e))?;
    Ok(())
}

fn parse_args() -> Result<(Option<String>, PathBuf, PathBuf)> {
    let args: Vec<String> = env::args().skip(1).collect();
    let target_count = args.iter().filter(|a| a.as_str() == "--target").count();
    if target_count > 1 {
        return Err(AssemblerError::Target {
            reason: "duplicate --target option".to_string(),
        });
    }
    if args.first().map(String::as_str) == Some("--target") {
        if args.len() < 2 {
            return Err(AssemblerError::Target {
                reason: "option --target requires a target id".to_string(),
            });
        }
        let id = args[1].clone();
        if id.is_empty() {
            return Err(AssemblerError::Target {
                reason: "--target: empty target id: ''".to_string(),
            });
        }
        if !valid_target_id(&id) {
            return Err(AssemblerError::Target {
                reason: format!("--target: malformed target id: {id}"),
            });
        }
        return match args.get(2..) {
            Some([input, output]) => {
                Ok((Some(id), PathBuf::from(input), PathBuf::from(output)))
            }
            _ => Err(AssemblerError::Argv),
        };
    }
    match args.as_slice() {
        [input, output] => Ok((None, PathBuf::from(input), PathBuf::from(output))),
        _ => Err(AssemblerError::Argv),
    }
}

fn target_id_byte(b: u8) -> bool {
    b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_'
}

fn valid_target_id(id: &str) -> bool {
    let bytes = id.as_bytes();
    if bytes.is_empty() {
        return false;
    }
    let mut comps = 0usize;
    let mut in_comp = false;
    for &b in bytes {
        if b == b'-' {
            if !in_comp || comps >= 2 {
                return false;
            }
            comps += 1;
            in_comp = false;
        } else if target_id_byte(b) {
            in_comp = true;
        } else {
            return false;
        }
    }
    comps == 2 && in_comp
}

fn triple_for_target_id(id: &str) -> Option<&'static str> {
    match id {
        "linux-glibc-x86_64" => Some("x86_64-unknown-linux-gnu"),
        "linux-glibc-aarch64" => Some("aarch64-unknown-linux-gnu"),
        _ => None,
    }
}

fn host_target_id(host: &Triple) -> Option<&'static str> {
    match (
        host.operating_system.to_string().as_str(),
        host.architecture.to_string().as_str(),
    ) {
        ("linux", "x86_64") => Some("linux-glibc-x86_64"),
        ("linux", "aarch64") => Some("linux-glibc-aarch64"),
        _ => None,
    }
}

fn resolve_target(
    cli: Option<String>,
    directive: Option<String>,
) -> Result<Option<(String, &'static str)>> {
    match (cli, directive) {
        (Some(c), Some(d)) => {
            if c != d {
                return Err(AssemblerError::Target {
                    reason: format!(
                        "--target {c} conflicts with ;@target {d}"
                    ),
                });
            }
            Ok(Some((c, "--target/;@target")))
        }
        (Some(c), None) => Ok(Some((c, "--target"))),
        (None, Some(d)) => Ok(Some((d, ";@target"))),
        (None, None) => Ok(None),
    }
}

fn scan_target_directive(source: &str) -> Result<Option<String>> {
    let mut found: Option<(usize, String)> = None;
    for (idx, raw) in source.lines().enumerate() {
        let trimmed = raw.trim_start();
        let Some(after) = trimmed.strip_prefix(";@target") else {
            continue;
        };
        if !after.is_empty() && !after.starts_with(char::is_whitespace) {
            continue;
        }
        let line = idx + 1;
        let rest = after.trim();
        if rest.is_empty() {
            return Err(dir_err(line, ";@target: empty target id: ''"));
        }
        if !valid_target_id(rest) {
            return Err(dir_err(line, format!(";@target: malformed target id: {rest}")));
        }
        if let Some((prev, _)) = &found {
            return Err(dir_err(
                line,
                format!("duplicate ;@target directive (previous line {prev})"),
            ));
        }
        found = Some((line, rest.to_string()));
    }
    Ok(found.map(|(_, id)| id))
}

// --- Symbol table -----------------------------------------------------------

fn build_symbol_table(
    directives: &[Directive],
    local_function_names: &[String],
) -> Result<HashMap<String, Symbol>> {
    let mut table = HashMap::new();
    let mut next_func: u32 = 0;
    let mut next_data: u32 = 0;

    for d in directives {
        match d {
            Directive::ExternFunc { name, .. } => {
                insert_unique(&mut table, name, Symbol::Function(FuncIdx(next_func)))?;
                next_func += 1;
            }
            Directive::Data { name, .. } | Directive::ExternData { name } => {
                insert_unique(&mut table, name, Symbol::Data(DataIdx(next_data)))?;
                next_data += 1;
            }
        }
    }

    for name in local_function_names {
        insert_unique(&mut table, name, Symbol::Function(FuncIdx(next_func)))?;
        next_func += 1;
    }

    Ok(table)
}

fn insert_unique(
    table: &mut HashMap<String, Symbol>,
    name: &str,
    sym: Symbol,
) -> Result<()> {
    if table.contains_key(name) {
        return Err(AssemblerError::Symbol {
            reason: format!("duplicate symbol: {name}"),
        });
    }
    table.insert(name.to_string(), sym);
    Ok(())
}

// --- Directive scanning -----------------------------------------------------

#[derive(Debug)]
enum Directive {
    Data { name: String, bytes: Vec<u8> },
    ExternFunc { name: String, params: Vec<CType>, ret: CType },
    ExternData { name: String },
}

#[derive(Clone, Copy, Debug)]
enum CType {
    I8,
    I16,
    I32,
    I64,
    F32,
    F64,
    Noreturn,
    Void,
}

fn scan_directives(source: &str) -> Result<Vec<Directive>> {
    source
        .lines()
        .enumerate()
        .filter_map(|(idx, raw)| {
            let trimmed = raw.trim_start();
            let rest = trimmed.strip_prefix(";@")?;
            let rest = rest.trim();
            if rest == "noinline" || rest.starts_with("noinline ") {
                return None;
            }
            let after = trimmed.strip_prefix(";@target");
            if let Some(after) = after {
                if after.is_empty() || after.starts_with(char::is_whitespace) {
                    return None;
                }
            }
            Some((idx + 1, rest))
        })
        .map(|(line, rest)| parse_directive(rest, line))
        .collect()
}

fn parse_directive(rest: &str, line: usize) -> Result<Directive> {
    if let Some(rest) = rest.strip_prefix("data") {
        parse_data_directive(rest, line)
    } else if let Some(rest) = rest.strip_prefix("externfunc") {
        parse_externfunc_directive(rest, line)
    } else if let Some(rest) = rest.strip_prefix("externdata") {
        parse_externdata_directive(rest, line)
    } else {
        Err(dir_err(line, format!("unknown directive: ;@{rest}")))
    }
}

fn parse_data_directive(rest: &str, line: usize) -> Result<Directive> {
    let rest = rest.trim_start();
    let (name, after) =
        take_ident(rest).ok_or_else(|| dir_err(line, "expected name after ;@data"))?;
    let after = after.trim_start();
    let bytes = parse_string_literal(after).ok_or_else(|| {
        dir_err(line, format!("expected quoted bytes after ;@data {name}"))
    })?;
    Ok(Directive::Data { name: name.to_string(), bytes })
}

fn parse_externfunc_directive(rest: &str, line: usize) -> Result<Directive> {
    let rest = rest.trim_start();
    let (name, after) = take_ident(rest)
        .ok_or_else(|| dir_err(line, "expected name after ;@externfunc"))?;
    let after = after
        .trim_start()
        .strip_prefix('(')
        .ok_or_else(|| dir_err(line, "expected `(` in ;@externfunc"))?;
    let (params_text, after) = after
        .split_once(')')
        .ok_or_else(|| dir_err(line, "missing `)` in ;@externfunc"))?;
    let params = parse_param_list(params_text, line)?;
    let after = after
        .trim_start()
        .strip_prefix("->")
        .ok_or_else(|| dir_err(line, "expected `->` in ;@externfunc"))?
        .trim_start();
    let ret = parse_ctype(after, line)?;
    Ok(Directive::ExternFunc { name: name.to_string(), params, ret })
}

fn parse_externdata_directive(rest: &str, line: usize) -> Result<Directive> {
    let rest = rest.trim_start();
    let (name, _) = take_ident(rest)
        .ok_or_else(|| dir_err(line, "expected name after ;@externdata"))?;
    Ok(Directive::ExternData { name: name.to_string() })
}

fn parse_param_list(text: &str, line: usize) -> Result<Vec<CType>> {
    let text = text.trim();
    if text.is_empty() {
        return Ok(Vec::new());
    }
    text.split(',').map(|s| parse_ctype(s.trim(), line)).collect()
}

fn parse_ctype(text: &str, line: usize) -> Result<CType> {
    match text.trim() {
        "i8" => Ok(CType::I8),
        "i16" => Ok(CType::I16),
        "i32" => Ok(CType::I32),
        "i64" => Ok(CType::I64),
        "f32" => Ok(CType::F32),
        "f64" => Ok(CType::F64),
        "noreturn" => Ok(CType::Noreturn),
        "void" => Ok(CType::Void),
        // `ptr` is sugar for i64 on the platforms we target.
        "ptr" => Ok(CType::I64),
        other => Err(dir_err(line, format!("unknown C type: {other}"))),
    }
}

fn take_ident(s: &str) -> Option<(&str, &str)> {
    let end = s.find(|c: char| !is_ident_char(c)).unwrap_or(s.len());
    if end == 0 {
        None
    } else {
        Some((&s[..end], &s[end..]))
    }
}

fn is_ident_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_' || c == '-' || c == '$'
}

fn parse_string_literal(s: &str) -> Option<Vec<u8>> {
    let s = s.strip_prefix('"')?;
    let mut out = Vec::with_capacity(s.len());
    let mut bytes = s.bytes();
    while let Some(b) = bytes.next() {
        match b {
            b'"' => return Some(out),
            b'\\' => match bytes.next()? {
                b'n' => out.push(b'\n'),
                b'0' => out.push(0),
                b'\\' => out.push(b'\\'),
                b'"' => out.push(b'"'),
                _ => return None,
            },
            other => out.push(other),
        }
    }
    None
}

// --- Function-header scan ---------------------------------------------------

fn scan_function_names(source: &str) -> Result<Vec<String>> {
    source
        .lines()
        .enumerate()
        .filter_map(|(idx, raw)| {
            let rest = raw.trim_start().strip_prefix("function")?;
            let rest = rest.trim_start().strip_prefix('%')?;
            Some((idx + 1, rest))
        })
        .map(|(line, rest)| {
            take_ident(rest)
                .map(|(name, _)| name.to_string())
                .ok_or_else(|| dir_err(line, "malformed function header"))
        })
        .collect()
}

// --- Compiler no-inline marker scan ----------------------------------------

fn scan_noinline_names(source: &str) -> Result<Vec<(usize, String)>> {
    source
        .lines()
        .enumerate()
        .filter_map(|(idx, raw)| {
            let trimmed = raw.trim_start();
            let rest = trimmed.strip_prefix(";@noinline")?;
            if !rest.starts_with(char::is_whitespace) {
                return None;
            }
            Some((idx + 1, rest.trim()))
        })
        .map(|(line, rest)| {
            let (name, after) =
                take_ident(rest).ok_or_else(|| dir_err(line, "expected function name after ;@noinline"))?;
            if !after.trim().is_empty() {
                return Err(dir_err(line, format!("trailing text after ;@noinline {name}")));
            }
            Ok((line, name.to_string()))
        })
        .collect()
}

fn resolve_noinline_flags(
    noinline_names: &[(usize, String)],
    local_function_names: &[String],
) -> Result<Vec<bool>> {
    let mut flags = vec![false; local_function_names.len()];
    for (line, name) in noinline_names {
        let Some(index) = local_function_names.iter().position(|n| n == name) else {
            return Err(dir_err(*line, format!(";@noinline names unknown function: {name}")));
        };
        if flags[index] {
            return Err(dir_err(*line, format!("duplicate ;@noinline for function: {name}")));
        }
        flags[index] = true;
    }
    Ok(flags)
}

// --- Name rewriting ---------------------------------------------------------

fn rewrite_names(source: &str, symbols: &HashMap<String, Symbol>) -> Result<String> {
    let bytes = source.as_bytes();
    let mut out = String::with_capacity(source.len());
    let mut i = 0;
    while i < bytes.len() {
        i = match bytes[i] {
            b'"' => copy_string_literal(bytes, i, &mut out),
            b';' => copy_to_eol(bytes, i, &mut out),
            b'%' => write_symbol_ref(source, i, symbols, &mut out)?,
            c => {
                out.push(c as char);
                i + 1
            }
        };
    }
    Ok(out)
}

/// Copy a string literal verbatim through its closing quote. Escapes
/// (`\\`, `\"`, ...) consume the following byte without re-interpretation.
/// Returns the cursor positioned just past the closing quote.
fn copy_string_literal(bytes: &[u8], mut i: usize, out: &mut String) -> usize {
    out.push('"');
    i += 1;
    while i < bytes.len() {
        let c = bytes[i];
        out.push(c as char);
        i += 1;
        if c == b'\\' && i < bytes.len() {
            out.push(bytes[i] as char);
            i += 1;
        } else if c == b'"' {
            break;
        }
    }
    i
}

/// Copy a line comment verbatim. `cranelift-reader` ignores comments and
/// directives are scanned in a separate pass before rewriting, so leaving
/// them in place is correct.
fn copy_to_eol(bytes: &[u8], mut i: usize, out: &mut String) -> usize {
    while i < bytes.len() && bytes[i] != b'\n' {
        out.push(bytes[i] as char);
        i += 1;
    }
    i
}

/// Resolve a `%name` reference, write the corresponding `uN:M` form, and
/// return the new cursor. A bare `%` followed by no identifier is copied
/// verbatim — the parser will surface that as a syntax error.
fn write_symbol_ref(
    source: &str,
    i: usize,
    symbols: &HashMap<String, Symbol>,
    out: &mut String,
) -> Result<usize> {
    let bytes = source.as_bytes();
    let start = i + 1;
    let mut end = start;
    while end < bytes.len() && is_ident_char(bytes[end] as char) {
        end += 1;
    }
    if end == start {
        out.push('%');
        return Ok(i + 1);
    }
    let name = &source[start..end];
    let sym = symbols.get(name).ok_or_else(|| AssemblerError::Symbol {
        reason: format!("undefined name: %{name}"),
    })?;
    out.push_str(&sym.rewrite());
    Ok(end)
}

// --- Cranelift wiring -------------------------------------------------------

fn build_flags() -> Result<Flags> {
    let mut flag_builder = settings::builder();
    // Cranelift defaults opt_level to "none". "speed" enables its optimization
    // pipeline (GVN, load/store elimination, alias analysis, better regalloc).
    // Measured ~2x on the RC churn benchmark (10s -> ~4.8s), free, and the
    // self-host fixed point holds under it. See talma_tier17/BENCHMARK_BASELINE.md.
    // The conservative bounded CLIF inliner runs before module declaration
    // and keeps every out-of-line function and symbol. Set
    // TALMA_ASM_INLINE_STATS to print its per-input counts to stderr; it is off
    // by default so normal assembly stays silent.
    //
    // TALMA_ASM_OPT_LEVEL is the measurement override (default "speed"), with
    // accepted values "none", "speed", and "speed_and_size". It is an env knob,
    // not a build mode: every shipped gate and artifact uses the default, and
    // the CLIF text is unchanged either way.
    let opt = std::env::var("TALMA_ASM_OPT_LEVEL").unwrap_or_else(|_| "speed".to_string());
    match opt.as_str() {
        "none" | "speed" | "speed_and_size" => {}
        other => {
            return Err(AssemblerError::Directive {
                line: 0,
                reason: format!(
                    "TALMA_ASM_OPT_LEVEL must be none, speed, or speed_and_size (got {other})"
                ),
            })
        }
    }
    flag_builder
        .set("opt_level", &opt)
        .map_err(cranelift_err("set opt_level"))?;
    // Modern Linux toolchains link PIE by default; without is_pic the
    // emitted object triggers DT_TEXTREL warnings (or, on stricter ld
    // configs, an outright failure).
    flag_builder
        .set("is_pic", "true")
        .map_err(cranelift_err("set is_pic"))?;
    // Cranelift's x86_64 tail-call lowering panics in emit.rs unless frame
    // pointers are preserved. Talma defns use CallConv::Tail whenever they
    // can, so this is mandatory rather than optional for our backend. Whether
    // aarch64 tail calls need the same setting is an o6 native-arm hypothesis.
    flag_builder
        .set("preserve_frame_pointers", "true")
        .map_err(cranelift_err("set preserve_frame_pointers"))?;
    Ok(Flags::new(flag_builder))
}

fn make_isa_native() -> Result<OwnedTargetIsa> {
    let flags = build_flags()?;
    let isa_builder = cranelift_native::builder().map_err(|e| AssemblerError::Cranelift {
        stage: "host ISA detection",
        reason: e.to_string(),
    })?;
    isa_builder.finish(flags).map_err(cranelift_err("ISA finish"))
}

fn make_isa_target(target_id: &str, label: &str) -> Result<OwnedTargetIsa> {
    let triple_str = triple_for_target_id(target_id).ok_or_else(|| AssemblerError::Target {
        reason: format!("{label}: unknown target id: {target_id}"),
    })?;
    let triple: Triple = triple_str.parse().map_err(|e| AssemblerError::Target {
        reason: format!(
            "{label}: invalid triple {triple_str} for target id {target_id}: {e}"
        ),
    })?;
    let host = Triple::host();
    if triple.architecture != host.architecture
        || triple.operating_system != host.operating_system
    {
        let host_id = host_target_id(&host).unwrap_or("unknown");
        return Err(AssemblerError::Target {
            reason: format!(
                "{label}: target {target_id} ({triple}) does not match host {host_id} ({host})"
            ),
        });
    }
    let flags = build_flags()?;
    let isa_builder = cranelift_codegen::isa::lookup(triple).map_err(|e| {
        AssemblerError::Target {
            reason: format!(
                "{label}: ISA lookup failed for target {target_id} ({triple_str}): {e}"
            ),
        }
    })?;
    isa_builder.finish(flags).map_err(cranelift_err("ISA finish"))
}

fn declare_data(
    module: &mut ObjectModule,
    directives: &[Directive],
) -> Result<HashMap<String, DataId>> {
    let mut ids = HashMap::new();
    for d in directives {
        let (name, linkage) = match d {
            Directive::Data { name, .. } => (name, Linkage::Export),
            Directive::ExternData { name } => (name, Linkage::Import),
            Directive::ExternFunc { .. } => continue,
        };
        let id = module
            .declare_data(name, linkage, true, false)
            .map_err(cranelift_err("declare_data"))?;
        ids.insert(name.clone(), id);
    }
    Ok(ids)
}

fn declare_extern_functions(
    module: &mut ObjectModule,
    directives: &[Directive],
) -> Result<()> {
    for d in directives {
        if let Directive::ExternFunc { name, params, ret } = d {
            let sig = build_signature(params, *ret);
            module
                .declare_function(name, Linkage::Import, &sig)
                .map_err(cranelift_err("declare_function (import)"))?;
        }
    }
    Ok(())
}

fn build_signature(params: &[CType], ret: CType) -> Signature {
    let mut sig = Signature::new(FFI_CALL_CONV);
    for p in params {
        sig.params.push(AbiParam::new(ctype_to_clif(*p)));
    }
    if let Some(t) = ret_to_clif(ret) {
        sig.returns.push(AbiParam::new(t));
    }
    sig
}

fn ctype_to_clif(t: CType) -> cranelift_codegen::ir::Type {
    match t {
        CType::I8 => types::I8,
        CType::I16 => types::I16,
        CType::I32 => types::I32,
        CType::I64 => types::I64,
        CType::F32 => types::F32,
        CType::F64 => types::F64,
        // Filtered out by parse_param_list / ret_to_clif before we get here.
        // Reached only via a logic error in the assembler itself.
        CType::Noreturn | CType::Void => unreachable!("noreturn/void are return-only"),
    }
}

/// Returns `None` for `void` and `noreturn` (no return slot), else the
/// Cranelift type for the return value.
fn ret_to_clif(t: CType) -> Option<cranelift_codegen::ir::Type> {
    match t {
        CType::Void | CType::Noreturn => None,
        other => Some(ctype_to_clif(other)),
    }
}

fn declare_local_functions(
    module: &mut ObjectModule,
    parsed: &[Function],
    names: &[String],
) -> Result<Vec<FuncId>> {
    parsed
        .iter()
        .zip(names)
        .map(|(func, name)| {
            module
                .declare_function(name, Linkage::Export, &func.signature)
                .map_err(cranelift_err("declare_function"))
        })
        .collect()
}

fn define_data(
    module: &mut ObjectModule,
    directives: &[Directive],
    data_ids: &HashMap<String, DataId>,
) -> Result<()> {
    for d in directives {
        if let Directive::Data { name, bytes } = d {
            let id = *data_ids.get(name).ok_or_else(|| AssemblerError::Symbol {
                reason: format!("define_data: missing id for {name}"),
            })?;
            let mut desc = DataDescription::new();
            desc.define(bytes.clone().into_boxed_slice());
            module.define_data(id, &desc).map_err(cranelift_err("define_data"))?;
        }
    }
    Ok(())
}

fn define_local_functions(
    module: &mut ObjectModule,
    parsed: Vec<Function>,
    ids: &[FuncId],
    names: &[String],
) -> Result<()> {
    for ((func, &id), name) in parsed.into_iter().zip(ids).zip(names) {
        match &func.name {
            UserFuncName::User(u) if u.namespace == 0 && u.index == id.as_u32() => {}
            UserFuncName::User(u) => {
                return Err(AssemblerError::Symbol {
                    reason: format!(
                        "function index mismatch: parsed u{}:{} but FuncId is {}",
                        u.namespace,
                        u.index,
                        id.as_u32()
                    ),
                });
            }
            other => {
                return Err(AssemblerError::Symbol {
                    reason: format!(
                        "function name not in user form after rewrite: {other:?}"
                    ),
                });
            }
        }

        let mut ctx = Context::new();
        ctx.func = func;
        module.define_function(id, &mut ctx).map_err(|e| {
            AssemblerError::Cranelift {
                stage: "define_function",
                reason: format!("in %{name}: {e:#?}"),
            }
        })?;
    }
    Ok(())
}
