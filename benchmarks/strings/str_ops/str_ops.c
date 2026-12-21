/* str_ops -- C peer (talma_s1 strings workload).
 *
 * Per iteration: construct a 16-byte owned copy of the base buffer with
 * malloc+memcpy, fold its bytes, construct an 8-byte literal copy, fold it,
 * and free both. h = (h*31 + byte) & 65535. Output "<total-bytes> <h>\n".
 * Size is argv[1]; built at -O0 and -O2.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned fold(const unsigned char *p, size_t len, unsigned h) {
    for (size_t i = 0; i < len; i++) h = (h * 31u + (unsigned)p[i]) & 65535u;
    return h;
}

int main(int argc, char **argv) {
    unsigned long long n = argc > 1 ? strtoull(argv[1], 0, 10) : 20000ULL;
    unsigned char *base = malloc(16);
    if (!base) return 2;
    for (int i = 0; i < 16; i++) base[i] = (unsigned char)(((i * 37) + 11) & 255);

    unsigned h = 0;
    for (unsigned long long it = 0; it < n; it++) {
        unsigned char *s1 = malloc(16);
        unsigned char *s2 = malloc(8);
        if (!s1 || !s2) return 2;
        memcpy(s1, base, 16);
        memcpy(s2, "talma-s1", 8);
        h = fold(s1, 16, h);
        h = fold(s2, 8, h);
        free(s1);
        free(s2);
    }
    printf("%llu %u\n", n * 24ULL, h);
    free(base);
    return 0;
}
