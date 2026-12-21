/* String building and formatting -- C peer.
 *
 * For each i in [0, m): append "key=" + decimal i + " sum=" + decimal (i*3)
 * + "\n" into one preallocated buffer with a cursor, then fold the whole
 * buffer: h = (h*31 + byte) & 65535.
 *
 * Output "<buffer-bytes> <checksum>\n". Record count is argv[1] so one
 * binary covers the scaling runs.
 *
 * Built at -O0 and -O2; run.sh records both.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static size_t app_cstr(char *buf, size_t at, const char *s) {
    while (*s) buf[at++] = *s++;
    return at;
}

static size_t app_num(char *buf, size_t at, unsigned long long n) {
    char tmp[24];
    int len = 0;
    if (n == 0) {
        buf[at++] = '0';
        return at;
    }
    while (n) {
        tmp[len++] = (char)('0' + (n % 10));
        n /= 10;
    }
    while (len) buf[at++] = tmp[--len];
    return at;
}

int main(int argc, char **argv) {
    unsigned long long m = argc > 1 ? strtoull(argv[1], 0, 10) : 200000ULL;
    size_t cap = (size_t)m * 40 + 64;
    char *buf = malloc(cap);
    if (!buf) return 2;

    size_t at = 0;
    for (unsigned long long i = 0; i < m; i++) {
        at = app_cstr(buf, at, "key=");
        at = app_num(buf, at, i);
        at = app_cstr(buf, at, " sum=");
        at = app_num(buf, at, i * 3ULL);
        at = app_cstr(buf, at, "\n");
    }

    unsigned long h = 0;
    for (size_t i = 0; i < at; i++) h = ((h * 31) + (unsigned char)buf[i]) & 65535UL;

    printf("%zu %lu\n", at, h);
    free(buf);
    return 0;
}
