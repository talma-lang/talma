/* Byte and word count over a buffer -- C peer.
 *
 * Same buffer construction as the Talma fixture: byte i is
 * ((i * 37) + 11) & 255, filled into a malloc'd buffer. Same single pass:
 * bytes are the length, words are maximal runs of non-separator bytes, a
 * separator being 0x20 or 0x0A.
 *
 * Output "<bytes> <words>\n". Length is argv[1] so the scaling runs use one
 * binary (the Talma fixture uses one binary per size, because tier23 has no
 * argv access).
 *
 * Built at -O0 and -O2; run.sh records both.
 */
#include <stdio.h>
#include <stdlib.h>

static int is_sep(int b) { return b == 32 || b == 10; }

static void fill(unsigned char *p, size_t n) {
    for (size_t i = 0; i < n; i++) p[i] = (unsigned char)(((i * 37) + 11) & 255);
}

static size_t count_words(const unsigned char *p, size_t n) {
    size_t w = 0;
    int inw = 0;
    for (size_t i = 0; i < n; i++) {
        int b = (int)p[i];
        if (!is_sep(b)) {
            if (!inw) w++;
            inw = 1;
        } else {
            inw = 0;
        }
    }
    return w;
}

int main(int argc, char **argv) {
    size_t n = argc > 1 ? (size_t)strtoull(argv[1], 0, 10) : 1000000;
    unsigned char *p = malloc(n);
    if (!p) return 2;
    fill(p, n);
    size_t w = count_words(p, n);
    printf("%zu %zu\n", n, w);
    free(p);
    return 0;
}
