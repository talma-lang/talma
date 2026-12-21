/* heaptrack.c — LD_PRELOAD malloc/free interposer for the Talma churn probe.
 *
 * Talma's RC runtime allocates every `data` node via libc malloc (emitTuple ->
 * malloc) and frees it via talmaFree -> free. So interposing malloc/free gives
 * an exact, fired-instrument view of heap behaviour with zero compiler changes.
 *
 * We track, with no per-block bookkeeping (so the shim itself adds no heap):
 *   - total malloc calls / total bytes requested
 *   - total free calls
 *   - current live byte count (sum of requested sizes still un-freed)
 *   - peak live byte count
 *
 * To attribute a size to each free() we keep an 8-byte size header in front of
 * every block we hand out (transparent to the program). This is the only way to
 * know how many bytes a free() reclaims. The header is our own bookkeeping and
 * is excluded from the reported live count.
 *
 * Output is written to stderr at process exit (a destructor) as a single
 * machine-parseable line:  HEAPTRACK mallocs=.. frees=.. live_final=.. peak=..
 *
 * Build:  cc -shared -fPIC -O2 -o heaptrack.so heaptrack.c -ldl
 * Use:    LD_PRELOAD=./heaptrack.so ./program
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>

static void *(*real_malloc)(size_t) = NULL;
static void  (*real_free)(void *)   = NULL;
static void *(*real_calloc)(size_t, size_t) = NULL;
static void *(*real_realloc)(void *, size_t) = NULL;

/* Counters. Single-threaded probe, so plain globals are fine; the churn
 * benchmark runs on one thread. */
static long long n_malloc   = 0;
static long long n_free     = 0;
static long long bytes_req  = 0;   /* cumulative requested bytes */
static long long live_bytes = 0;   /* currently-live requested bytes */
static long long peak_bytes = 0;   /* high-water mark of live_bytes */

/* A tiny static arena to satisfy the first allocations dlsym() itself makes
 * while we are resolving real_malloc — avoids infinite recursion at startup. */
static char  boot_arena[65536];
static size_t boot_off = 0;
static int   in_init = 0;

#define HDR 16   /* 16-byte header to keep 16-byte alignment for the payload */

static void init_real(void) {
    in_init = 1;
    real_malloc  = dlsym(RTLD_NEXT, "malloc");
    real_free    = dlsym(RTLD_NEXT, "free");
    real_calloc  = dlsym(RTLD_NEXT, "calloc");
    real_realloc = dlsym(RTLD_NEXT, "realloc");
    in_init = 0;
}

static int from_boot(void *p) {
    return (char *)p >= boot_arena && (char *)p < boot_arena + sizeof(boot_arena);
}

void *malloc(size_t size) {
    if (in_init || !real_malloc) {
        if (!real_malloc && !in_init) init_real();
        if (in_init) {
            /* bump-allocate from the boot arena during dlsym resolution */
            size_t a = (size + 15) & ~((size_t)15);
            if (boot_off + a > sizeof(boot_arena)) return NULL;
            void *p = boot_arena + boot_off;
            boot_off += a;
            return p;
        }
    }
    void *base = real_malloc(size + HDR);
    if (!base) return NULL;
    *(size_t *)base = size;
    n_malloc++;
    bytes_req  += (long long)size;
    live_bytes += (long long)size;
    if (live_bytes > peak_bytes) peak_bytes = live_bytes;
    return (char *)base + HDR;
}

void free(void *ptr) {
    if (!ptr) return;
    if (from_boot(ptr)) return;            /* boot-arena block, never real-freed */
    if (!real_free) init_real();
    void *base = (char *)ptr - HDR;
    size_t size = *(size_t *)base;
    n_free++;
    live_bytes -= (long long)size;
    real_free(base);
}

void *calloc(size_t nmemb, size_t size) {
    /* glibc's dlsym path may call calloc; route through our malloc + zero. */
    size_t total = nmemb * size;
    void *p = malloc(total);
    if (p) memset(p, 0, total);
    return p;
}

void *realloc(void *ptr, size_t size) {
    if (!real_realloc) init_real();
    if (!ptr) return malloc(size);
    if (from_boot(ptr)) {
        void *np = malloc(size);
        if (np) memcpy(np, ptr, size);     /* over-copies but boot blocks are small */
        return np;
    }
    void *base = (char *)ptr - HDR;
    size_t old = *(size_t *)base;
    void *nb = real_realloc(base, size + HDR);
    if (!nb) return NULL;
    *(size_t *)nb = size;
    live_bytes += (long long)size - (long long)old;
    bytes_req  += (long long)size;
    if (live_bytes > peak_bytes) peak_bytes = live_bytes;
    return (char *)nb + HDR;
}

__attribute__((destructor))
static void report(void) {
    char buf[256];
    int len = snprintf(buf, sizeof(buf),
        "HEAPTRACK mallocs=%lld frees=%lld bytes_req=%lld live_final=%lld peak=%lld\n",
        n_malloc, n_free, bytes_req, live_bytes, peak_bytes);
    /* write directly: stdio may already be torn down at destructor time */
    write(2, buf, (size_t)len);
}
