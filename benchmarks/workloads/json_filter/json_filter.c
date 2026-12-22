/* json_filter -- C peer.
 *
 * Generates a deterministic JSON array of m objects:
 *   {"id":i,"score":s,"tag":"t\"<d>\u0030","nest":{"x":x,"y":y}}
 * with s=(i*37+11)%1000, d=i%10, x=(i*13+5)%17, y=(i*7+9)%13.
 * Parses it with a fixture-local parser (handles \" and \uXXXX ASCII escapes
 * and the fixed nested object schema), selects score % 11 == 3, and folds
 * id+score+x+y+decoded-tag-length into acc = (acc*31+sum)&65535.
 *
 * Output: "<count> <acc>\n". Size is argv[1] record count.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static size_t app_num(char *buf, size_t at, unsigned long long n) {
    char tmp[32];
    int len = 0;
    if (n == 0) {
        buf[at++] = '0';
        return at;
    }
    while (n > 0) {
        tmp[len++] = (char)('0' + (n % 10));
        n /= 10;
    }
    while (len > 0) buf[at++] = tmp[--len];
    return at;
}

static size_t app_str(char *buf, size_t at, const char *s) {
    while (*s) buf[at++] = *s++;
    return at;
}

static int expect_lit(const char *p, size_t *i, const char *lit) {
    size_t k = 0;
    while (lit[k]) {
        if ((unsigned char)p[*i + k] != (unsigned char)lit[k]) return 0;
        k++;
    }
    *i += k;
    return 1;
}

static int parse_num(const char *p, size_t *i, unsigned long long *out) {
    unsigned long long v = 0;
    size_t digits = 0;
    while (p[*i] >= '0' && p[*i] <= '9') {
        v = v * 10 + (unsigned long long)(p[*i] - '0');
        (*i)++;
        digits++;
    }
    if (digits == 0) return 0;
    *out = v;
    return 1;
}

static int hex4(const char *p, size_t i) {
    for (size_t k = 0; k < 4; k++) {
        unsigned char b = (unsigned char)p[i + k];
        int ok = (b >= '0' && b <= '9') || (b >= 'a' && b <= 'f') || (b >= 'A' && b <= 'F');
        if (!ok) return 0;
    }
    return 1;
}

static int parse_str(const char *p, size_t *i, unsigned long long *decoded) {
    unsigned long long n = 0;
    for (;;) {
        unsigned char b = (unsigned char)p[*i];
        if (b == '"') {
            (*i)++;
            *decoded = n;
            return 1;
        }
        if (b == '\\') {
            unsigned char e = (unsigned char)p[*i + 1];
            if (e == 'u') {
                if (!hex4(p, *i + 2)) return 0;
                *i += 6;
                n++;
            } else if (e == 0) {
                return 0;
            } else {
                *i += 2;
                n++;
            }
        } else if (b == 0) {
            return 0;
        } else {
            (*i)++;
            n++;
        }
    }
}

static int parse_record(const char *p, size_t *i, unsigned long long *count,
                        unsigned long long *acc) {
    unsigned long long id, score, x, y, taglen;
    if (!expect_lit(p, i, "{\"id\":")) return 0;
    if (!parse_num(p, i, &id)) return 0;
    if (!expect_lit(p, i, ",\"score\":")) return 0;
    if (!parse_num(p, i, &score)) return 0;
    if (!expect_lit(p, i, ",\"tag\":\"")) return 0;
    if (!parse_str(p, i, &taglen)) return 0;
    if (!expect_lit(p, i, ",\"nest\":{\"x\":")) return 0;
    if (!parse_num(p, i, &x)) return 0;
    if (!expect_lit(p, i, ",\"y\":")) return 0;
    if (!parse_num(p, i, &y)) return 0;
    if (!expect_lit(p, i, "}}")) return 0;
    if (score % 11 == 3) {
        (*count)++;
        *acc = (*acc * 31 + id + score + x + y + taglen) & 65535ULL;
    }
    return 1;
}

int main(int argc, char **argv) {
    unsigned long long m = argc > 1 ? strtoull(argv[1], 0, 10) : 0;
    if (m == 0) return 2;
    size_t cap = (size_t)m * 128 + 64;
    char *buf = malloc(cap);
    if (!buf) return 2;
    size_t at = 0;
    buf[at++] = '[';
    for (unsigned long long i = 0; i < m; i++) {
        if (i > 0) buf[at++] = ',';
        at = app_str(buf, at, "{\"id\":");
        at = app_num(buf, at, i);
        at = app_str(buf, at, ",\"score\":");
        at = app_num(buf, at, (i * 37 + 11) % 1000);
        at = app_str(buf, at, ",\"tag\":\"t\\\"");
        at = app_num(buf, at, i % 10);
        at = app_str(buf, at, "\\u0030\"");
        at = app_str(buf, at, ",\"nest\":{\"x\":");
        at = app_num(buf, at, (i * 13 + 5) % 17);
        at = app_str(buf, at, ",\"y\":");
        at = app_num(buf, at, (i * 7 + 9) % 13);
        at = app_str(buf, at, "}}");
    }
    buf[at++] = ']';
    size_t pos = 0;
    if (!expect_lit(buf, &pos, "[")) return 1;
    unsigned long long count = 0, acc = 0;
    for (unsigned long long i = 0; i < m; i++) {
        if (i > 0) {
            if (buf[pos] != ',') return 1;
            pos++;
        }
        if (!parse_record(buf, &pos, &count, &acc)) return 1;
    }
    if (pos + 1 != at || buf[pos] != ']') return 1;
    printf("%llu %llu\n", count, acc);
    free(buf);
    return 0;
}
