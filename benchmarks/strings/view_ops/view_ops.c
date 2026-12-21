/* view_ops -- C peer (talma_s2 view workload).
 * Fill base, copy to a String-equivalent buffer, take pointer+length nested
 * slice (offset 2, length n-4) without another copy, fold bytes, print
 * "<folded-bytes> <hash>\n". n is argv[1]. Built at -O0 and -O2.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void fill(unsigned char *p, size_t n) {
    for (size_t i = 0; i < n; i++) p[i] = (unsigned char)(((i * 37) + 11) & 255);
}

int main(int argc, char **argv) {
    size_t n = argc > 1 ? (size_t)strtoull(argv[1], 0, 10) : 200000UL;
    unsigned char *base = malloc(n);
    unsigned char *str = malloc(n);
    if (!base || !str) return 2;
    fill(base, n);
    memcpy(str, base, n);
    unsigned h = 0;
    size_t len = n - 4;
    const unsigned char *bytes = str + 2;
    for (size_t i = 0; i < len; i++) h = (h * 31u + (unsigned)bytes[i]) & 65535u;
    printf("%zu %u\n", len, h);
    free(str);
    free(base);
    return 0;
}
