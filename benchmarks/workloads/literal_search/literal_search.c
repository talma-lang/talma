/* literal_search -- C peer.
 *
 * Buffer byte i is ((i * 37) + 11) & 255. The literal "needle" is written
 * at offsets 123 + 4096*k while the full literal fits. A naive byte search
 * over offsets 0..n-6 counts matches, records the first offset, and sums
 * all match offsets.
 *
 * Output: "<n> <matches> <first> <sum-positions>\n". Size is argv[1].
 */
#include <stdio.h>
#include <stdlib.h>

static void fill(unsigned char *buf, size_t n) {
    for (size_t i = 0; i < n; i++) {
        buf[i] = (unsigned char)(((i * 37) + 11) & 255);
    }
}

static void overlay(unsigned char *buf, size_t n) {
    static const unsigned char needle[6] = {110, 101, 101, 100, 108, 101};
    for (size_t p = 123; p + 6 <= n; p += 4096) {
        for (size_t j = 0; j < 6; j++) buf[p + j] = needle[j];
    }
}

int main(int argc, char **argv) {
    size_t n = argc > 1 ? (size_t)strtoull(argv[1], 0, 10) : 0;
    if (n < 6) return 2;
    unsigned char *buf = malloc(n);
    if (!buf) return 2;
    fill(buf, n);
    overlay(buf, n);

    unsigned long long matches = 0;
    long long first = -1;
    unsigned long long sumpos = 0;
    for (size_t off = 0; off + 6 <= n; off++) {
        if (buf[off] == 110 && buf[off + 1] == 101 && buf[off + 2] == 101 &&
            buf[off + 3] == 100 && buf[off + 4] == 108 && buf[off + 5] == 101) {
            if (first < 0) first = (long long)off;
            matches++;
            sumpos += (unsigned long long)off;
        }
    }
    printf("%zu %llu %lld %llu\n", n, matches, first, sumpos);
    free(buf);
    return 0;
}
