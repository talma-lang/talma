/* utf8_ops -- C peer (talma_s3 validation + scalar iteration workload). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned char pat[10] = {65,195,169,226,130,172,240,159,152,128};

static int valid_utf8(const unsigned char *p, size_t n) {
    size_t i = 0;
    while (i < n) {
        unsigned b0 = p[i];
        if (b0 < 0x80) { i += 1; continue; }
        if (b0 >= 0xC2 && b0 <= 0xDF) {
            if (n - i < 2) return 0;
            unsigned b1 = p[i+1];
            if (b1 < 0x80 || b1 > 0xBF) return 0;
            i += 2; continue;
        }
        if (b0 >= 0xE0 && b0 <= 0xEF) {
            if (n - i < 3) return 0;
            unsigned b1 = p[i+1], b2 = p[i+2];
            if (b0 == 0xE0) { if (b1 < 0xA0 || b1 > 0xBF) return 0; }
            else if (b0 == 0xED) { if (b1 < 0x80 || b1 > 0x9F) return 0; }
            else { if (b1 < 0x80 || b1 > 0xBF) return 0; }
            if (b2 < 0x80 || b2 > 0xBF) return 0;
            i += 3; continue;
        }
        if (b0 >= 0xF0 && b0 <= 0xF4) {
            if (n - i < 4) return 0;
            unsigned b1 = p[i+1], b2 = p[i+2], b3 = p[i+3];
            if (b0 == 0xF0) { if (b1 < 0x90 || b1 > 0xBF) return 0; }
            else if (b0 == 0xF4) { if (b1 < 0x80 || b1 > 0x8F) return 0; }
            else { if (b1 < 0x80 || b1 > 0xBF) return 0; }
            if (b2 < 0x80 || b2 > 0xBF) return 0;
            if (b3 < 0x80 || b3 > 0xBF) return 0;
            i += 4; continue;
        }
        return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    size_t n = argc > 1 ? (size_t)strtoull(argv[1], 0, 10) : 200000UL;
    unsigned char *base = malloc(n);
    unsigned char *str = malloc(n);
    if (!base || !str) return 2;
    for (size_t i = 0; i < n; i++) base[i] = pat[i % 10];
    memcpy(str, base, n);
    free(base);
    if (!valid_utf8(str, n)) { free(str); return 1; }
    unsigned long long cnt = 0;
    unsigned h = 0;
    size_t i = 0;
    while (i < n) {
        unsigned b0 = str[i];
        unsigned sc;
        size_t k;
        if (b0 < 0x80) { sc = b0; k = 1; }
        else if (b0 < 0xE0) { sc = ((b0 & 31u) << 6) | (str[i+1] & 63u); k = 2; }
        else if (b0 < 0xF0) { sc = ((b0 & 15u) << 12) | ((str[i+1] & 63u) << 6) | (str[i+2] & 63u); k = 3; }
        else { sc = ((b0 & 7u) << 18) | ((str[i+1] & 63u) << 12) | ((str[i+2] & 63u) << 6) | (str[i+3] & 63u); k = 4; }
        cnt++;
        h = (h * 31u + sc) & 65535u;
        i += k;
    }
    printf("%llu %u\n", cnt, h);
    free(str);
    return 0;
}
