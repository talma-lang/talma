/* sort_map -- C peer.
 *
 * Size argv[1] is n. Element i is ((i*1103515245+12345)>>8)&65535. Sort
 * ascending with in-place heapsort, map y=(x*3+7)&65535, fold sum and
 * h=(h*31+y)&65535. Output: "<n> <sum> <hash>\n".
 */
#include <stdio.h>
#include <stdlib.h>

static void sift(unsigned long long *a, size_t end, size_t root) {
    for (;;) {
        size_t child = 2 * root + 1;
        if (child >= end) return;
        size_t c2 = child + 1;
        size_t best = child;
        if (c2 < end && a[child] < a[c2]) best = c2;
        if (a[best] > a[root]) {
            unsigned long long t = a[root];
            a[root] = a[best];
            a[best] = t;
            root = best;
        } else {
            return;
        }
    }
}

int main(int argc, char **argv) {
    unsigned long long n = argc > 1 ? strtoull(argv[1], 0, 10) : 0;
    if (n == 0) return 2;
    unsigned long long *a = malloc((size_t)n * sizeof(*a));
    if (!a) return 2;
    for (unsigned long long i = 0; i < n; i++) {
        a[i] = ((i * 1103515245ULL + 12345ULL) >> 8) & 65535ULL;
    }
    for (long long i = (long long)(n / 2) - 1; i >= 0; i--) {
        sift(a, (size_t)n, (size_t)i);
    }
    for (size_t end = (size_t)n - 1; end > 0; end--) {
        unsigned long long t = a[0];
        a[0] = a[end];
        a[end] = t;
        sift(a, end, 0);
    }
    unsigned long long sum = 0;
    unsigned long long h = 0;
    for (unsigned long long i = 0; i < n; i++) {
        unsigned long long y = (a[i] * 3 + 7) & 65535ULL;
        sum += y;
        h = (h * 31 + y) & 65535ULL;
    }
    printf("%llu %llu %llu\n", n, sum, h);
    free(a);
    return 0;
}
