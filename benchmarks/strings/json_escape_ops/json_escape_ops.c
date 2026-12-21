/* json_escape_ops -- C peer (talma_s3 JSON \u parse/join + UTF-8 encode). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned char pat[30] =
    "\\u0041\\u00e9\\ud83d\\ude00\\u20ac";

static int hexval(unsigned char b) {
    if (b >= '0' && b <= '9') return b - '0';
    if (b >= 'A' && b <= 'F') return b - 'A' + 10;
    if (b >= 'a' && b <= 'f') return b - 'a' + 10;
    return -1;
}

static long long u4(const unsigned char *p, long long n, long long at) {
    if (n < 0 || at < 0 || at > n || (n - at) < 4) return -1;
    int h0 = hexval(p[at]), h1 = hexval(p[at+1]), h2 = hexval(p[at+2]), h3 = hexval(p[at+3]);
    if (h0 < 0 || h1 < 0 || h2 < 0 || h3 < 0) return -1;
    return (h0 << 12) | (h1 << 8) | (h2 << 4) | h3;
}

/* returns (scalar << 8) | consumed, or -1 */
static long long esc(const unsigned char *p, long long n, long long at) {
    if (n < 0 || at < 0 || at > n || (n - at) < 6) return -1;
    if (p[at] != '\\' || p[at+1] != 'u') return -1;
    long long hi = u4(p, n, at + 2);
    if (hi < 0) return -1;
    if (hi >= 0xD800 && hi <= 0xDBFF) {
        if ((n - at) < 12) return -1;
        if (p[at+6] != '\\' || p[at+7] != 'u') return -1;
        long long lo = u4(p, n, at + 8);
        if (lo < 0xDC00 || lo > 0xDFFF) return -1;
        long long sc = 0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00);
        return (sc << 8) | 12;
    }
    if (hi >= 0xDC00 && hi <= 0xDFFF) return -1;
    return (hi << 8) | 6;
}

static int enc(unsigned long long sc, unsigned char *out) {
    if (sc > 0x10FFFF || (sc >= 0xD800 && sc <= 0xDFFF)) return 0;
    if (sc < 0x80) { out[0] = (unsigned char)sc; return 1; }
    if (sc < 0x800) {
        out[0] = (unsigned char)(0xC0 | (sc >> 6));
        out[1] = (unsigned char)(0x80 | (sc & 63));
        return 2;
    }
    if (sc < 0x10000) {
        out[0] = (unsigned char)(0xE0 | (sc >> 12));
        out[1] = (unsigned char)(0x80 | ((sc >> 6) & 63));
        out[2] = (unsigned char)(0x80 | (sc & 63));
        return 3;
    }
    out[0] = (unsigned char)(0xF0 | (sc >> 18));
    out[1] = (unsigned char)(0x80 | ((sc >> 12) & 63));
    out[2] = (unsigned char)(0x80 | ((sc >> 6) & 63));
    out[3] = (unsigned char)(0x80 | (sc & 63));
    return 4;
}

int main(int argc, char **argv) {
    long long n = argc > 1 ? strtoll(argv[1], 0, 10) : 200000LL;
    long long m = n * 6;
    unsigned char *base = malloc((size_t)m);
    if (!base) return 2;
    for (long long i = 0; i < m; i++) base[i] = pat[i % 30];
    unsigned long long cnt = 0;
    unsigned h = 0;
    long long at = 0;
    unsigned char out[4];
    while (at < m) {
        long long packed = esc(base, m, at);
        if (packed < 0) { free(base); return 1; }
        unsigned long long sc = (unsigned long long)(packed >> 8);
        long long cons = packed & 255;
        int k = enc(sc, out);
        if (k == 0) { free(base); return 1; }
        for (int j = 0; j < k; j++) h = (h * 31u + out[j]) & 65535u;
        cnt++;
        at += cons;
    }
    printf("%llu %u\n", cnt, h);
    free(base);
    return 0;
}
