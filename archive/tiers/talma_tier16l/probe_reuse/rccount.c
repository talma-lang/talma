/* rccount.c — runtime inc/dec/free counters for the reuse-fork probe.
 * Linked into the probe binary; the emitted CLIF prelude is patched to call
 * talmaCountInc() at the top of talmaIncRc and talmaCountDec() at the top of
 * talmaDecRc. These are compiler-injected call sites (CLIF level), so they
 * bypass the source-level self-cancel the arc warns about. */
#include <stdio.h>
#include <unistd.h>

static long long n_inc = 0;
static long long n_dec = 0;

long long talmaCountInc(void) { n_inc++; return 0; }
long long talmaCountDec(void) { n_dec++; return 0; }

__attribute__((destructor))
static void rcreport(void) {
    char buf[128];
    int len = snprintf(buf, sizeof(buf),
        "RCCOUNT inc=%lld dec=%lld\n", n_inc, n_dec);
    write(2, buf, (size_t)len);
}
