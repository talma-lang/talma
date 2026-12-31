//! Conservative bounded CLIF inlining.
//!
//! The pass keeps every function definition and every symbol. It inlines
//! direct ordinary `call` sites whose local callee is never address-taken,
//! has no outgoing local or indirect call, and has a body limited to
//! arithmetic/CFG, ordinary loads, ordinary stores, explicit unconditional
//! traps, and calls to imported `noreturn` externs. Self-recursion and mutual
//! recursion are rejected because any local call in the callee body makes the
//! callee structurally ineligible. A `return_call` site is never rewritten and
//! keeps its relocation to the out-of-line callee symbol; a function whose own
//! body contains `return_call` or `return_call_indirect` stays structurally
//! rejected.
//!
//! Inlining runs to a bounded deterministic fixpoint. Each round analyzes the
//! current function list, plans and accepts eligible call sites in current
//! input order under cumulative site and instruction caps, and inlines those
//! accepted sites with `visit_callee: false`. A wrapper whose local call was
//! inlined in an earlier round can therefore become eligible in a later round.
//! The out-of-line exported callees remain present, so this pass does not
//! perform DCE or change native linkage.
//!
//! Trap and exit ordering: the callee body is cloned at the call site in its
//! original block and instruction order, so stores before loads or traps,
//! explicit traps, and calls to imported `noreturn` externs (such as
//! `exit(136)`) stay at the call site with the same arguments and flags.

use std::borrow::Cow;
use std::collections::HashSet;

use cranelift_codegen::ir::{
    ExternalName, FuncRef, Function, Inst, InstructionData, Opcode, TrapCode,
};
use cranelift_codegen::inline::{Inline, InlineCommand};
use cranelift_codegen::Context;

const MAX_CALLEE_INSTRUCTIONS: usize = 64;
const MAX_CALLEE_REPLICATION_INSTRUCTIONS: usize = 1024;
const MAX_TOTAL_INLINED_SITES: usize = 256;
const MAX_TOTAL_INLINED_INSTRUCTIONS: usize = 4096;
const MAX_PROGRESS_ROUNDS: usize = 256;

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
    pub rounds: usize,
}

#[derive(Default)]
struct Info {
    structurally_eligible: bool,
    instruction_count: usize,
}

struct Analysis {
    infos: Vec<Info>,
    address_targets: HashSet<usize>,
    call_counts: Vec<usize>,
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

fn analyze(functions: &[Function], extern_count: usize, extern_noreturn: &[bool]) -> Analysis {
    let local_count = functions.len();
    let mut infos = Vec::with_capacity(local_count);
    let mut call_counts = vec![0usize; local_count];
    let mut address_targets = HashSet::new();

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
                                call_counts[index] += 1;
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
    Analysis {
        infos,
        address_targets,
        call_counts,
    }
}

struct Inliner<'a> {
    functions: &'a [Function],
    eligible: &'a [bool],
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
        if !self.eligible[index] {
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

fn inline_round(
    functions: &[Function],
    eligible: &[bool],
    callee_instructions: &[usize],
    accepted_sites: &[HashSet<Inst>],
    planned_sites: usize,
    planned_instructions: usize,
    extern_count: usize,
) -> Result<(Vec<Function>, usize, usize), String> {
    let mut output = Vec::with_capacity(functions.len());
    let mut inlined_sites = 0usize;
    let mut inlined_instructions = 0usize;
    for (caller_index, func) in functions.iter().cloned().enumerate() {
        let mut ctx = Context::new();
        ctx.func = func;
        let mut inliner = Inliner {
            functions,
            eligible,
            accepted: &accepted_sites[caller_index],
            callee_instructions,
            extern_count,
            inlined_sites: 0,
            inlined_instructions: 0,
        };
        ctx.inline(&mut inliner)
            .map_err(|e| format!("Context::inline: {e}"))?;
        inlined_sites += inliner.inlined_sites;
        inlined_instructions += inliner.inlined_instructions;
        output.push(ctx.func);
    }
    if inlined_sites != planned_sites || inlined_instructions != planned_instructions {
        return Err(format!(
            "inlined site count {} ({} instructions) differs from selection {} ({} instructions)",
            inlined_sites, inlined_instructions, planned_sites, planned_instructions
        ));
    }
    Ok((output, inlined_sites, inlined_instructions))
}

pub fn inline_calls(
    mut functions: Vec<Function>,
    extern_count: usize,
    extern_noreturn: &[bool],
    noinline: &[bool],
) -> Result<(Vec<Function>, Stats), String> {
    let input_functions = functions.len();
    let mut eligible_seen = vec![false; input_functions];
    let mut cost_rejected_seen = vec![false; input_functions];
    let mut total_sites = 0usize;
    let mut total_instr = 0usize;
    let mut progress_rounds = 0usize;

    let final_cap_rejected_sites = loop {
        let analysis = analyze(&functions, extern_count, extern_noreturn);
        let local_count = functions.len();
        let callee_instructions: Vec<usize> = analysis
            .infos
            .iter()
            .map(|info| info.instruction_count)
            .collect();
        let mut eligible = vec![false; local_count];
        for index in 0..local_count {
            let info = &analysis.infos[index];
            let sites = analysis.call_counts[index];
            let structurally_eligible =
                info.structurally_eligible && !analysis.address_targets.contains(&index);
            let compiler_noinline = noinline.get(index).copied().unwrap_or(false);
            if !structurally_eligible || sites == 0 || compiler_noinline {
                continue;
            }
            let instructions = info.instruction_count;
            if instructions > MAX_CALLEE_INSTRUCTIONS
                || instructions.saturating_mul(sites)
                    > MAX_CALLEE_REPLICATION_INSTRUCTIONS
            {
                cost_rejected_seen[index] = true;
                continue;
            }
            eligible_seen[index] = true;
            eligible[index] = true;
        }

        let mut accepted_sites = vec![HashSet::new(); local_count];
        let mut round_sites = 0usize;
        let mut round_instructions = 0usize;
        let mut round_cap_rejected_sites = 0usize;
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
                        local_index(caller, *func_ref, extern_count, local_count)
                    else {
                        continue;
                    };
                    if !eligible[target] {
                        continue;
                    }
                    let instructions = callee_instructions[target];
                    let next_sites = total_sites + 1;
                    let next_instructions = total_instr + instructions;
                    if next_sites > MAX_TOTAL_INLINED_SITES
                        || next_instructions > MAX_TOTAL_INLINED_INSTRUCTIONS
                    {
                        round_cap_rejected_sites += 1;
                        continue;
                    }
                    accepted_sites[caller_index].insert(inst);
                    total_sites = next_sites;
                    total_instr = next_instructions;
                    round_sites += 1;
                    round_instructions += instructions;
                }
            }
        }

        if round_sites == 0 {
            break round_cap_rejected_sites;
        }

        let (next_functions, inlined_sites, inlined_instructions) = inline_round(
            &functions,
            &eligible,
            &callee_instructions,
            &accepted_sites,
            round_sites,
            round_instructions,
            extern_count,
        )?;
        debug_assert_eq!(inlined_sites, round_sites);
        debug_assert_eq!(inlined_instructions, round_instructions);
        progress_rounds += 1;
        if progress_rounds > MAX_PROGRESS_ROUNDS {
            return Err(format!(
                "inline fixpoint exceeded {MAX_PROGRESS_ROUNDS} progress rounds"
            ));
        }
        functions = next_functions;
    };

    let stats = Stats {
        functions: input_functions,
        eligible_callees: eligible_seen.iter().filter(|seen| **seen).count(),
        inlined_call_sites: total_sites,
        preserved_export_roots: input_functions,
        dce_removed_functions: 0,
        dce_removed_data: 0,
        cost_rejected_callees: cost_rejected_seen
            .iter()
            .filter(|seen| **seen)
            .count(),
        cap_rejected_sites: final_cap_rejected_sites,
        inlined_instructions: total_instr,
        rounds: progress_rounds,
    };
    Ok((functions, stats))
}
