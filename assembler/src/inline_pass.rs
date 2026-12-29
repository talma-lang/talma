//! Conservative one-caller CLIF inlining.
//!
//! The pass keeps every function definition and every symbol. It only inlines
//! a direct ordinary `call` when the callee has exactly one direct call site in
//! the whole input, is never referenced by `func_addr`, and has a body limited
//! to arithmetic/CFG and ordinary load instructions, with no calls, stores,
//! explicit traps, trapping integer division/remainder, atomics, stack slots,
//! or globals. The out-of-line exported callee remains present, so this pass
//! does not perform DCE or change native linkage.
//!
//! Trap and reference-count ordering: an eligible callee has no calls, stores,
//! explicit trap instructions, atomics, stack operations, global values, or
//! RC-mutating operations. Its loads and arithmetic stay at the call site with
//! the same arguments and flags, and the out-of-line callee remains present.

use std::borrow::Cow;
use std::collections::{HashMap, HashSet};

use cranelift_codegen::ir::{
    ExternalName, FuncRef, Function, InstructionData, Opcode, TrapCode,
};
use cranelift_codegen::inline::{Inline, InlineCommand};
use cranelift_codegen::Context;

#[derive(Debug, Default)]
pub struct Stats {
    pub functions: usize,
    pub eligible_callees: usize,
    pub inlined_call_sites: usize,
    pub preserved_export_roots: usize,
    pub dce_removed_functions: usize,
    pub dce_removed_data: usize,
}

#[derive(Default)]
struct Info {
    normal_direct_calls: usize,
    pure: bool,
}

fn local_index(
    func: &Function,
    func_ref: FuncRef,
    extern_count: usize,
    local_count: usize,
) -> Option<usize> {
    let ExternalName::User(user_ref) = &func.dfg.ext_funcs[func_ref].name else {
        return None;
    };
    let user = &func.params.user_named_funcs()[*user_ref];
    if user.namespace != 0 {
        return None;
    }
    let index = (user.index as usize).checked_sub(extern_count)?;
    (index < local_count).then_some(index)
}

fn pure_load_flags(func: &Function, data: &InstructionData) -> bool {
    let Some(flags) = data.memflags_data(&func.dfg) else {
        return false;
    };
    // Ordinary default loads carry the HeapOutOfBounds trap code and stay at
    // the call site with the same arguments. Aligned and volatile flags and
    // explicit non-default trap codes are outside the ordinary load form.
    if flags.aligned() || flags.volatile() {
        return false;
    }
    matches!(flags.trap_code(), None | Some(TrapCode::HEAP_OUT_OF_BOUNDS))
}

fn pure_instruction(func: &Function, data: &InstructionData) -> bool {
    // This opcode allowlist excludes stores, calls, tail calls, indirect
    // calls, func_addr, explicit traps, trapping integer division/remainder,
    // trapping float-to-int conversions, atomics, stack operations, global
    // values, fences, sequence points, and pinned registers. Ordinary loads
    // remain at the same program point; candidate 1's arithmetic/CFG-only
    // restriction is relaxed only for those reads.
    let opcode = data.opcode();
    match data {
        InstructionData::Binary { .. } => !matches!(
            opcode,
            Opcode::Udiv | Opcode::Sdiv | Opcode::Urem | Opcode::Srem
        ),
        InstructionData::BinaryImm8 { .. } => {
            matches!(opcode, Opcode::Extractlane | Opcode::ExtractVector)
        }
        InstructionData::Brif { .. } => opcode == Opcode::Brif,
        InstructionData::FloatCompare { .. } => opcode == Opcode::Fcmp,
        InstructionData::IntCompare { .. } => opcode == Opcode::Icmp,
        InstructionData::Jump { .. } => opcode == Opcode::Jump,
        InstructionData::Load { .. } => {
            matches!(
                opcode,
                Opcode::Load
                    | Opcode::Uload8
                    | Opcode::Sload8
                    | Opcode::Uload16
                    | Opcode::Sload16
                    | Opcode::Uload32
                    | Opcode::Sload32
                    | Opcode::Uload8x8
                    | Opcode::Sload8x8
                    | Opcode::Uload16x4
                    | Opcode::Sload16x4
                    | Opcode::Uload32x2
                    | Opcode::Sload32x2
            ) && pure_load_flags(func, data)
        }
        InstructionData::LoadNoOffset { .. } => opcode == Opcode::Bitcast,
        InstructionData::MultiAry { .. } => opcode == Opcode::Return,
        InstructionData::NullAry { .. } => opcode == Opcode::Nop,
        InstructionData::Shuffle { .. } => opcode == Opcode::Shuffle,
        InstructionData::Ternary { .. } => opcode != Opcode::StackSwitch,
        InstructionData::TernaryImm8 { .. } => opcode == Opcode::Insertlane,
        InstructionData::Unary { .. } => !matches!(
            opcode,
            Opcode::SetPinnedReg | Opcode::FcvtToUint | Opcode::FcvtToSint
        ),
        InstructionData::UnaryConst { .. } => {
            matches!(opcode, Opcode::F128const | Opcode::Vconst)
        }
        InstructionData::UnaryIeee16 { .. } => opcode == Opcode::F16const,
        InstructionData::UnaryIeee32 { .. } => opcode == Opcode::F32const,
        InstructionData::UnaryIeee64 { .. } => opcode == Opcode::F64const,
        InstructionData::UnaryImm { .. } => opcode == Opcode::Iconst,
        _ => false,
    }
}

fn analyze(
    functions: &[Function],
    extern_count: usize,
) -> (Vec<Info>, HashSet<usize>, HashMap<usize, usize>) {
    let local_count = functions.len();
    let mut infos = Vec::with_capacity(local_count);
    let mut call_counts = HashMap::<usize, usize>::new();
    let mut address_targets = HashSet::new();

    for func in functions {
        let mut info = Info { pure: true, ..Info::default() };
        if !func.global_values.is_empty()
            || !func.sized_stack_slots.is_empty()
            || !func.dynamic_stack_slots.is_empty()
        {
            info.pure = false;
        }
        for block in func.layout.blocks() {
            for inst in func.layout.block_insts(block) {
                let data = &func.dfg.insts[inst];
                match data {
                    InstructionData::Call { opcode, func_ref, .. } => {
                        info.pure = false;
                        if *opcode == Opcode::Call {
                            info.normal_direct_calls += 1;
                        }
                        if let Some(index) =
                            local_index(func, *func_ref, extern_count, local_count)
                        {
                            *call_counts.entry(index).or_insert(0) += 1;
                        }
                    }
                    InstructionData::CallIndirect { .. }
                    | InstructionData::TryCall { .. }
                    | InstructionData::TryCallIndirect { .. } => {
                        info.pure = false;
                    }
                    InstructionData::FuncAddr { func_ref, .. } => {
                        info.pure = false;
                        if let Some(index) =
                            local_index(func, *func_ref, extern_count, local_count)
                        {
                            address_targets.insert(index);
                        }
                    }
                    _ => {
                        if !pure_instruction(func, data) {
                            info.pure = false;
                        }
                    }
                }
            }
        }
        infos.push(info);
    }
    (infos, address_targets, call_counts)
}

struct OneCallerInliner<'a> {
    functions: &'a [Function],
    eligible: &'a HashSet<usize>,
    extern_count: usize,
    inlined: usize,
}

impl<'a> Inline for OneCallerInliner<'a> {
    fn inline(
        &mut self,
        caller: &Function,
        _call_inst: cranelift_codegen::ir::Inst,
        opcode: Opcode,
        callee: FuncRef,
        _call_args: &[cranelift_codegen::ir::Value],
    ) -> InlineCommand<'_> {
        if opcode != Opcode::Call {
            return InlineCommand::KeepCall;
        }
        let Some(index) =
            local_index(caller, callee, self.extern_count, self.functions.len())
        else {
            return InlineCommand::KeepCall;
        };
        if !self.eligible.contains(&index) {
            return InlineCommand::KeepCall;
        }
        self.inlined += 1;
        InlineCommand::Inline {
            callee: Cow::Owned(self.functions[index].clone()),
            visit_callee: false,
        }
    }
}

pub fn inline_one_caller(
    functions: Vec<Function>,
    extern_count: usize,
) -> Result<(Vec<Function>, Stats), String> {
    let (infos, address_targets, call_counts) = analyze(&functions, extern_count);
    let mut eligible = HashSet::new();
    for (index, info) in infos.iter().enumerate() {
        // A pure callee has no outgoing calls, so it is non-recursive. Requiring
        // one normal call and no other direct call excludes tail-call and
        // multi-caller cases before Cranelift sees them.
        if info.pure
            && info.normal_direct_calls == 0 // the callee's own body has no calls
            && call_counts.get(&index).copied().unwrap_or(0) == 1
            && !address_targets.contains(&index)
        {
            // Check that the sole caller uses an ordinary Call, not ReturnCall.
            let mut ordinary_call_sites = 0;
            for caller in &functions {
                for block in caller.layout.blocks() {
                    for inst in caller.layout.block_insts(block) {
                        if let InstructionData::Call { opcode, func_ref, .. } =
                            &caller.dfg.insts[inst]
                        {
                            if *opcode == Opcode::Call
                                && local_index(
                                    caller,
                                    *func_ref,
                                    extern_count,
                                    functions.len(),
                                ) == Some(index)
                            {
                                ordinary_call_sites += 1;
                            }
                        }
                    }
                }
            }
            if ordinary_call_sites == 1 {
                eligible.insert(index);
            }
        }
    }

    let mut stats = Stats {
        functions: functions.len(),
        eligible_callees: eligible.len(),
        preserved_export_roots: functions.len(),
        ..Stats::default()
    };
    let mut output = Vec::with_capacity(functions.len());
    for func in functions.iter().cloned() {
        let mut ctx = Context::new();
        ctx.func = func;
        let mut inliner = OneCallerInliner {
            functions: &functions,
            eligible: &eligible,
            extern_count,
            inlined: 0,
        };
        ctx.inline(&mut inliner)
            .map_err(|e| format!("Context::inline: {e}"))?;
        stats.inlined_call_sites += inliner.inlined;
        output.push(ctx.func);
    }
    Ok((output, stats))
}
