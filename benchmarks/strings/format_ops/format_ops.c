/* format_ops -- C peer: scalar and signed integer formatting into a fixed buffer. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

static size_t app_byte(unsigned char *buf, size_t at, unsigned int b) {
    buf[at] = (unsigned char)b;
    return at + 1;
}

static size_t app_scalar(unsigned char *buf, size_t at, unsigned int sc) {
    if (sc < 0x80u) {
        buf[at++] = (unsigned char)sc;
    } else if (sc < 0x800u) {
        buf[at++] = (unsigned char)(0xC0u | (sc >> 6));
        buf[at++] = (unsigned char)(0x80u | (sc & 0x3Fu));
    } else if (sc < 0x10000u) {
        buf[at++] = (unsigned char)(0xE0u | (sc >> 12));
        buf[at++] = (unsigned char)(0x80u | ((sc >> 6) & 0x3Fu));
        buf[at++] = (unsigned char)(0x80u | (sc & 0x3Fu));
    } else {
        buf[at++] = (unsigned char)(0xF0u | (sc >> 18));
        buf[at++] = (unsigned char)(0x80u | ((sc >> 12) & 0x3Fu));
        buf[at++] = (unsigned char)(0x80u | ((sc >> 6) & 0x3Fu));
        buf[at++] = (unsigned char)(0x80u | (sc & 0x3Fu));
    }
    return at;
}

static size_t app_int(unsigned char *buf, size_t at, long long n) {
    unsigned long long mag;
    if (n < 0) {
        buf[at++] = '-';
        mag = 0ULL - (unsigned long long)n;
    } else {
        mag = (unsigned long long)n;
    }
    char tmp[24];
    int len = 0;
    if (mag == 0) {
        buf[at++] = '0';
        return at;
    }
    while (mag) {
        tmp[len++] = (char)('0' + (mag % 10));
        mag /= 10;
    }
    while (len) buf[at++] = (unsigned char)tmp[--len];
    return at;
}

int main(int argc, char **argv) {
    unsigned long long m = argc > 1 ? strtoull(argv[1], 0, 10) : 200000ULL;
    size_t cap = (size_t)m * 72 + 64;
    unsigned char *buf = malloc(cap);
    if (!buf) return 2;
    size_t at = 0;
    for (unsigned long long i = 0; i < m; i++) {
        at = app_scalar(buf, at, 65);
        at = app_scalar(buf, at, 233);
        at = app_scalar(buf, at, 8364);
        at = app_scalar(buf, at, 128512);
        at = app_scalar(buf, at, 0);
        at = app_scalar(buf, at, 65534);
        at = app_int(buf, at, 0);
        at = app_int(buf, at, 42);
        at = app_int(buf, at, -42);
        at = app_int(buf, at, LLONG_MAX);
        at = app_int(buf, at, LLONG_MIN);
    }
    unsigned h = 0;
    for (size_t i = 0; i < at; i++) h = ((h * 31u) + buf[i]) & 65535u;
    printf("%zu %u\n", at, h);
    free(buf);
    (void)app_byte;
    return 0;
}
