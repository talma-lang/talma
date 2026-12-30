//! Conservative bounded CLIF inlining.
//!
//! The pass keeps every function definition and every symbol. It inlines
//! direct ordinary `call` sites whose local callee is never address-taken or
//! tail-called, has no outgoing local or indirect call, and has a body limited
//! to arithmetic/CFG, ordinary loads, ordinary stores, explicit unconditional
//! traps, and calls to imported `noreturn` externs. Self-recursion and mutual
//! recursion are rejected because any local call in the callee body makes the
//! callee structurally ineligible. The out-of-line exported callee remains
//! present, so this pass does not perform DCE or change native linkage.
//!
//! Trap and exit ordering: the callee body is cloned at the call site in its
//! original block and instruction order, so stores before loads or traps,
//! explicit traps, and calls to imported `noreturn` externs (such as
//! `exit(136)`) stay at the call site with the same arguments and flags.

use std::borrow::Cow;
use std::collections::{HashMap, HashSet};

use cranelift_codegen::ir::{
    ExternalName, FuncRef, Function, Inst, InstructionData, Opcode, TrapCode,
};
use cranelift_codegen::inline::{Inline, InlineCommand};
use cranelift_codegen::Context;

const MAX_CALLEE_INSTRUCTIONS: usize = 64;
const MAX_CALLEE_REPLICATION_INSTRUCTIONS: usize = 1024;
const MAX_TOTAL_INLINED_SITES: usize = 256;
const MAX_TOTAL_INLINED_INSTRUCTIONS: usize = 4096;

#[derive(Debug, Default)]
pub struct Stats {
    pub functions: usize,
    pub eligible_callees: usize,
    pub inlined_call_sites: usize,
    pub preserved_export_roots: usize,
    pub dce_removed_functions: usize,
    pub dce_removed_data: usize,
    pub cost_rejected_callees: usize,
    pub cap_rejected_sites: usize,
    pub inlined_instructions: usize,
}

#[derive(Default)]
struct Info {
    structurally_eligible: bool,
    instruction_count: usize,
}

fn user_function_index(func: &Function, func_ref: FuncRef) -> Option<usize> {
    let ExternalName::User(user_ref) = &func.dfg.ext_funcs[func_ref].name else {
        return None;
    };
    let user = &func.params.user_named_funcs()[*user_ref];
    (user.namespace == 0).then_some(user.index as usize)
}

fn local_index(
    func: &Function,
    func_ref: FuncRef,
    extern_count: usize,
    local_count: usize,
) -> Option<usize> {
    let index = user_function_index(func, func_ref)?.checked_sub(extern_count)?;
    (index < local_count).then_some(index)
}

fn external_index(
    func: &Function,
    func_ref: FuncRef,
    extern_count: usize,
) -> Option<usize> {
    let index = user_function_index(func, func_ref)?;
    (index < extern_count).then_some(index)
}

fn ordinary_mem_flags(func: &Function, data: &InstructionData) -> bool {
    let Some(flags) = data.memflags_data(&func.dfg) else {
        return false;
    };
    // Ordinary default loads and stores carry at most the HeapOutOfBounds trap
    // code and stay at the call site with the same arguments. Aligned and
    // volatile flags and explicit non-default trap codes are outside the
    // ordinary form.
    if flags.aligned() || flags.volatile() {
        return false;
    }
    matches!(flags.trap_code(), None | Some(TrapCode::HEAP_OUT_OF_BOUNDS))
}

fn pure_instruction(func: &Function, data: &InstructionData) -> bool {
    // This opcode allowlist excludes calls, implicit/conditional traps,
    // func_addr, trapping integer division/remainder, trapping float-to-int
    // conversions, atomics, stack operations, global values, fences, sequence
    // points, and pinned registers. Ordinary loads and stores remain at the
    // same program point. Explicit unconditional `trap` is allowed.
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
            ) && ordinary_mem_flags(func, data)
        }
        InstructionData::LoadNoOffset { .. } => opcode == Opcode::Bitcast,
        InstructionData::MultiAry { .. } => opcode == Opcode::Return,
        InstructionData::NullAry { .. } => opcode == Opcode::Nop,
        InstructionData::Shuffle { .. } => opcode == Opcode::Shuffle,
        InstructionData::Store { .. } => {
            matches!(
                opcode,
                Opcode::Store | Opcode::Istore8 | Opcode::Istore16 | Opcode::Istore32
            ) && ordinary_mem_flags(func, data)
        }
        InstructionData::Ternary { .. } => opcode != Opcode::StackSwitch,
        InstructionData::TernaryImm8 { .. } => opcode == Opcode::Insertlane,
        InstructionData::Trap { .. } => opcode == Opcode::Trap,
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
    extern_noreturn: &[bool],
) -> (
    Vec<Info>,
    HashSet<usize>,
    HashSet<usize>,
    HashMap<usize, usize>,
) {
    let local_count = functions.len();
    let mut infos = Vec::with_capacity(local_count);
    let mut call_counts = HashMap::<usize, usize>::new();
    let mut address_targets = HashSet::new();
    let mut return_call_targets = HashSet::new();

    for func in functions {
        let mut info = Info {
            structurally_eligible: true,
            instruction_count: 0,
        };
        if !func.global_values.is_empty()
            || !func.sized_stack_slots.is_empty()
            || !func.dynamic_stack_slots.is_empty()
        {
            info.structurally_eligible = false;
        }
        for block in func.layout.blocks() {
            for inst in func.layout.block_insts(block) {
                info.instruction_count += 1;
                let data = &func.dfg.insts[inst];
                match data {
                    InstructionData::Call { opcode, func_ref, .. } => {
                        let local =
                            local_index(func, *func_ref, extern_count, local_count);
                        if *opcode == Opcode::Call {
                            if let Some(index) = local {
                                *call_counts.entry(index).or_insert(0) += 1;
                                info.structurally_eligible = false;
                            } else if let Some(index) =
                                external_index(func, *func_ref, extern_count)
                            {
                                if !extern_noreturn
                                    .get(index)
                                    .copied()
                                    .unwrap_or(false)
                                {
                                    info.structurally_eligible = false;
                                }
                            } else {
                                info.structurally_eligible = false;
                            }
                        } else {
                            info.structurally_eligible = false;
                            if *opcode == Opcode::ReturnCall {
                                if let Some(index) = local {
                                    return_call_targets.insert(index);
                                }
                            }
                        }
                    }
                    InstructionData::CallIndirect { .. }
                    | InstructionData::TryCall { .. }
                    | InstructionData::TryCallIndirect { .. } => {
                        info.structurally_eligible = false;
                    }
                    InstructionData::FuncAddr { func_ref, .. } => {
                        info.structurally_eligible = false;
                        if let Some(index) =
                            local_index(func, *func_ref, extern_count, local_count)
                        {
                            address_targets.insert(index);
                        }
                    }
                    _ => {
                        if !pure_instruction(func, data) {
                            info.structurally_eligible = false;
                        }
                    }
                }
            }
        }
        infos.push(info);
    }
    (
        infos,
        address_targets,
        return_call_targets,
        call_counts,
    )
}

struct Inliner<'a> {
    functions: &'a [Function],
    eligible: &'a HashSet<usize>,
    accepted: &'a HashSet<Inst>,
    callee_instructions: &'a [usize],
    extern_count: usize,
    inlined_sites: usize,
    inlined_instructions: usize,
}

impl<'a> Inline for Inliner<'a> {
    fn inline(
        &mut self,
        caller: &Function,
        call_inst: Inst,
        opcode: Opcode,
        callee: FuncRef,
        _call_args: &[cranelift_codegen::ir::Value],
    ) -> InlineCommand<'_> {
        if opcode != Opcode::Call || !self.accepted.contains(&call_inst) {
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
        self.inlined_sites += 1;
        self.inlined_instructions += self.callee_instructions[index];
        InlineCommand::Inline {
            callee: Cow::Owned(self.functions[index].clone()),
            visit_callee: false,
        }
    }
}

pub fn inline_calls(
    functions: Vec<Function>,
    extern_count: usize,
    extern_noreturn: &[bool],
) -> Result<(Vec<Function>, Stats), String> {
    let (infos, address_targets, return_call_targets, call_counts) =
        analyze(&functions, extern_count, extern_noreturn);

    let mut eligible = HashSet::new();
    let mut callee_instructions = vec![0usize; functions.len()];
    let mut cost_rejected_callees = 0usize;
    for (index, info) in infos.iter().enumerate() {
        let sites = call_counts.get(&index).copied().unwrap_or(0);
        let structurally_eligible = info.structurally_eligible
            && sites > 0
            && !address_targets.contains(&index)
            && !return_call_targets.contains(&index);
        if !structurally_eligible {
            continue;
        }
        let instructions = info.instruction_count;
        if instructions > MAX_CALLEE_INSTRUCTIONS
            || instructions.saturating_mul(sites) > MAX_CALLEE_REPLICATION_INSTRUCTIONS
        {
            cost_rejected_callees += 1;
            continue;
        }
        callee_instructions[index] = instructions;
        eligible.insert(index);
    }

    let mut accepted_sites = vec![HashSet::new(); functions.len()];
    let mut planned_sites = 0usize;
    let mut planned_instructions = 0usize;
    let mut cap_rejected_sites = 0usize;
    for (caller_index, caller) in functions.iter().enumerate() {
        for block in caller.layout.blocks() {
            for inst in caller.layout.block_insts(block) {
                let InstructionData::Call { opcode, func_ref, .. } =
                    &caller.dfg.insts[inst]
                else {
                    continue;
                };
                if *opcode != Opcode::Call {
                    continue;
                }
                let Some(target) =
                    local_index(caller, *func_ref, extern_count, functions.len())
                else {
                    continue;
                };
                if !eligible.contains(&target) {
                    continue;
                }
                let instructions = callee_instructions[target];
                let next_sites = planned_sites + 1;
                let next_instructions = planned_instructions + instructions;
                if next_sites > MAX_TOTAL_INLINED_SITES
                    || next_instructions > MAX_TOTAL_INLINED_INSTRUCTIONS
                {
                    cap_rejected_sites += 1;
                    continue;
                }
                accepted_sites[caller_index].insert(inst);
                planned_sites = next_sites;
                planned_instructions = next_instructions;
            }
        }
    }

    let mut stats = Stats {
        functions: functions.len(),
        eligible_callees: eligible.len(),
        preserved_export_roots: functions.len(),
        cost_rejected_callees,
        cap_rejected_sites,
        ..Stats::default()
    };
    let mut output = Vec::with_capacity(functions.len());
    for (caller_index, func) in functions.iter().cloned().enumerate() {
        let mut ctx = Context::new();
        ctx.func = func;
        let mut inliner = Inliner {
            functions: &functions,
            eligible: &eligible,
            accepted: &accepted_sites[caller_index],
            callee_instructions: &callee_instructions,
            extern_count,
            inlined_sites: 0,
            inlined_instructions: 0,
        };
        ctx.inline(&mut inliner)
            .map_err(|e| format!("Context::inline: {e}"))?;
        stats.inlined_call_sites += inliner.inlined_sites;
        stats.inlined_instructions += inliner.inlined_instructions;
        output.push(ctx.func);
    }
    if stats.inlined_call_sites != planned_sites
        || stats.inlined_instructions != planned_instructions
    {
        return Err(format!(
            "inlined site count {} ({} instructions) differs from selection {} ({} instructions)",
            stats.inlined_call_sites,
            stats.inlined_instructions,
            planned_sites,
            planned_instructions
        ));
    }
    Ok((output, stats))
}
