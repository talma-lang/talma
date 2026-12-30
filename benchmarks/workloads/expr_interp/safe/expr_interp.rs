#![forbid(unsafe_code)]
// expr_interp -- safe Rust peer.
//
// Size argv[1] is the number of 8-instruction groups. The stream has one
// prefix PUSH 0 plus 8 words per group. Word low 8 bits are the opcode and
// bits 8..23 are a 16-bit immediate. Per group g:
//   PUSH a, PUSH b, op1(g), PUSH c, op2(g), SWAP, ADD, XORI imm(g)
// with a=(g*37+11)&65535, b=(g*17+3)&65535, c=(g*13+7)&65535,
// op1=1+(g%6), op2=1+((g+2)%6), imm=(g*53+19)&65535. Results are masked to
// 16 bits. Storage and stack use bounds-checked indexing.
// Output: "<instruction-count> <stack-top>\n".

use std::env;

fn mkword(op: u64, imm: u64) -> u64 {
    op | (imm << 8)
}

fn binop(op: u64, a: u64, b: u64) -> u64 {
    match op {
        1 => (a + b) & 65535,
        2 => (a + 65536 - b) & 65535,
        3 => (a * b) & 65535,
        4 => (a ^ b) & 65535,
        5 => a & b,
        6 => (a | b) & 65535,
        _ => 0,
    }
}

fn main() {
    let m: u64 = env::args()
        .nth(1)
        .and_then(|s| s.parse().ok())
        .unwrap_or(0);
    let nwords = 1 + 8 * m;
    let mut code: Vec<u64> = vec![0; nwords as usize];
    code[0] = mkword(0, 0);
    for g in 0..m {
        let base = (1 + 8 * g) as usize;
        code[base] = mkword(0, (g * 37 + 11) & 65535);
        code[base + 1] = mkword(0, (g * 17 + 3) & 65535);
        code[base + 2] = mkword(1 + (g % 6), 0);
        code[base + 3] = mkword(0, (g * 13 + 7) & 65535);
        code[base + 4] = mkword(1 + ((g + 2) % 6), 0);
        code[base + 5] = mkword(8, 0);
        code[base + 6] = mkword(1, 0);
        code[base + 7] = mkword(10, (g * 53 + 19) & 65535);
    }

    let mut stk = [0u64; 16];
    let mut sp: usize = 0;
    for &w in &code {
        let op = w & 255;
        let imm = (w >> 8) & 65535;
        if op == 0 {
            stk[sp] = imm;
            sp += 1;
        } else if (1..=6).contains(&op) {
            let b = stk[sp - 1];
            let a = stk[sp - 2];
            stk[sp - 2] = binop(op, a, b);
            sp -= 1;
        } else if op == 7 {
            stk[sp] = stk[sp - 1];
            sp += 1;
        } else if op == 8 {
            let t = stk[sp - 1];
            stk[sp - 1] = stk[sp - 2];
            stk[sp - 2] = t;
        } else if op == 9 {
            sp -= 1;
        } else if op == 10 {
            stk[sp - 1] = (stk[sp - 1] ^ imm) & 65535;
        } else if op == 11 {
            stk[sp - 1] = (stk[sp - 1] + imm) & 65535;
        } else {
            std::process::exit(3);
        }
    }
    if sp == 0 {
        std::process::exit(3);
    }
    println!("{} {}", nwords, stk[sp - 1]);
}
