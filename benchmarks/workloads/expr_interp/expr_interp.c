/* expr_interp -- C peer.
 *
 * Size argv[1] is the number of 8-instruction groups. The stream has one
 * prefix PUSH 0 plus 8 words per group. Word low 8 bits are the opcode and
 * bits 8..23 are a 16-bit immediate. Per group g:
 *   PUSH a, PUSH b, op1(g), PUSH c, op2(g), SWAP, ADD, XORI imm(g)
 * with a=(g*37+11)&65535, b=(g*17+3)&65535, c=(g*13+7)&65535,
 * op1=1+(g%6), op2=1+((g+2)%6), imm=(g*53+19)&65535. Results are masked to
 * 16 bits. Output: "<instruction-count> <stack-top>\n".
 */
#include <stdio.h>
#include <stdlib.h>

static unsigned long long mkword(unsigned long long op, unsigned long long imm) {
    return op | (imm << 8);
}

static unsigned long long binop(unsigned long long op, unsigned long long a,
                                unsigned long long b) {
    switch (op) {
        case 1: return (a + b) & 65535ULL;
        case 2: return (a + 65536ULL - b) & 65535ULL;
        case 3: return (a * b) & 65535ULL;
        case 4: return (a ^ b) & 65535ULL;
        case 5: return a & b;
        case 6: return (a | b) & 65535ULL;
        default: return 0;
    }
}

int main(int argc, char **argv) {
    unsigned long long m = argc > 1 ? strtoull(argv[1], 0, 10) : 0;
    unsigned long long nwords = 1 + 8 * m;
    unsigned long long *code = malloc((size_t)nwords * sizeof(*code));
    if (!code) return 2;
    code[0] = mkword(0, 0);
    for (unsigned long long g = 0; g < m; g++) {
        unsigned long long base = 1 + 8 * g;
        code[base + 0] = mkword(0, (g * 37 + 11) & 65535ULL);
        code[base + 1] = mkword(0, (g * 17 + 3) & 65535ULL);
        code[base + 2] = mkword(1 + (g % 6), 0);
        code[base + 3] = mkword(0, (g * 13 + 7) & 65535ULL);
        code[base + 4] = mkword(1 + ((g + 2) % 6), 0);
        code[base + 5] = mkword(8, 0);
        code[base + 6] = mkword(1, 0);
        code[base + 7] = mkword(10, (g * 53 + 19) & 65535ULL);
    }

    unsigned long long stk[16];
    size_t sp = 0;
    for (unsigned long long pc = 0; pc < nwords; pc++) {
        unsigned long long w = code[pc];
        unsigned long long op = w & 255ULL;
        unsigned long long imm = (w >> 8) & 65535ULL;
        if (op == 0) {
            stk[sp++] = imm;
        } else if (op >= 1 && op <= 6) {
            unsigned long long b = stk[sp - 1];
            unsigned long long a = stk[sp - 2];
            stk[sp - 2] = binop(op, a, b);
            sp--;
        } else if (op == 7) {
            stk[sp] = stk[sp - 1];
            sp++;
        } else if (op == 8) {
            unsigned long long t = stk[sp - 1];
            stk[sp - 1] = stk[sp - 2];
            stk[sp - 2] = t;
        } else if (op == 9) {
            sp--;
        } else if (op == 10) {
            stk[sp - 1] = (stk[sp - 1] ^ imm) & 65535ULL;
        } else if (op == 11) {
            stk[sp - 1] = (stk[sp - 1] + imm) & 65535ULL;
        } else {
            return 3;
        }
    }
    if (sp == 0) return 3;
    printf("%llu %llu\n", nwords, stk[sp - 1]);
    free(code);
    return 0;
}
