#define _GNU_SOURCE
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <link.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <fcntl.h>
#include <unistd.h>

#define CAP (1u << 23)
#define FCAP (1u << 22)
#define SCAP (1u << 13)
#define HCAP (1u << 12)
#define TOMB ((uintptr_t)1)

typedef struct { uintptr_t key; uint64_t size; uintptr_t ret; } slot_t;
typedef struct { uint64_t key; uint64_t blocks; uint64_t bytes; } hval_t;
typedef struct { uintptr_t key; uint64_t blocks; uint64_t bytes; } sval_t;

static slot_t *tab;
static uintptr_t *ftab;
static hval_t *halloc;
static hval_t *hlive;
static sval_t *salloc;
static sval_t *slive;
static long nmalloc = 0, nfree = 0, ninvalid = 0, ndouble = 0;
static unsigned long long total_bytes = 0, freed_bytes = 0, live_bytes_max = 0;
static long snap[10];
static void *(*rm)(size_t);
static void (*rf)(void *);
static int reporting = 0;
static int in_hook = 0;
static int hook_failed = 0;
static uintptr_t main_base = 0, main_low = (uintptr_t)-1, main_high = 0;

static void *map_slots(size_t n) {
  void *p = mmap(NULL, n, PROT_READ | PROT_WRITE,
                 MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  return p == MAP_FAILED ? NULL : p;
}

static void init_tab(void) {
  if (tab) return;
  tab = map_slots((size_t)CAP * sizeof(slot_t));
  ftab = map_slots((size_t)FCAP * sizeof(uintptr_t));
  halloc = map_slots((size_t)HCAP * sizeof(hval_t));
  hlive = map_slots((size_t)HCAP * sizeof(hval_t));
  salloc = map_slots((size_t)SCAP * sizeof(sval_t));
  slive = map_slots((size_t)SCAP * sizeof(sval_t));
  if (!tab || !ftab || !halloc || !hlive || !salloc || !slive) {
    tab = NULL; hook_failed = 1;
  }
}

static inline uintptr_t hashp(uintptr_t p) {
  p ^= p >> 33; p *= 0xff51afd7ed558ccdULL;
  p ^= p >> 33; p *= 0xc4ceb9fe1a85ec53ULL;
  p ^= p >> 33;
  return p;
}

static void put(uintptr_t key, uint64_t size, uintptr_t ret) {
  if (!tab) return;
  uintptr_t i = hashp(key) & (CAP - 1);
  for (unsigned long probes = 0; probes < CAP; probes++) {
    if (tab[i].key == 0 || tab[i].key == TOMB) {
      tab[i].key = key; tab[i].size = size; tab[i].ret = ret; return;
    }
    if (tab[i].key == key) { tab[i].size = size; tab[i].ret = ret; return; }
    i = (i + 1) & (CAP - 1);
  }
}

static int take(uintptr_t key, uint64_t *size, uintptr_t *ret) {
  if (!tab) return 0;
  uintptr_t i = hashp(key) & (CAP - 1);
  for (unsigned long probes = 0; probes < CAP; probes++) {
    if (tab[i].key == 0) return 0;
    if (tab[i].key == key) {
      *size = tab[i].size; *ret = tab[i].ret;
      tab[i].key = TOMB; return 1;
    }
    i = (i + 1) & (CAP - 1);
  }
  return 0;
}

static int freed_contains(uintptr_t key) {
  if (!ftab) return 0;
  uintptr_t i = hashp(key) & (FCAP - 1);
  for (unsigned long probes = 0; probes < FCAP; probes++) {
    if (ftab[i] == 0) return 0;
    if (ftab[i] == key) return 1;
    i = (i + 1) & (FCAP - 1);
  }
  return 0;
}

static void freed_insert(uintptr_t key) {
  if (!ftab) return;
  uintptr_t i = hashp(key) & (FCAP - 1);
  for (unsigned long probes = 0; probes < FCAP; probes++) {
    if (ftab[i] == 0) { ftab[i] = key; return; }
    if (ftab[i] == key) return;
    i = (i + 1) & (FCAP - 1);
  }
}

static void hist_add(hval_t *ht, uint64_t size) {
  if (!ht) return;
  uintptr_t i = hashp((uintptr_t)size) & (HCAP - 1);
  for (unsigned long probes = 0; probes < HCAP; probes++) {
    if (ht[i].blocks == 0) {
      ht[i].key = size; ht[i].blocks = 1; ht[i].bytes = size; return;
    }
    if (ht[i].key == size) {
      ht[i].blocks++; ht[i].bytes += size; return;
    }
    i = (i + 1) & (HCAP - 1);
  }
}

static void site_add(sval_t *st, uintptr_t key, uint64_t size) {
  if (!st) return;
  uintptr_t i = hashp(key) & (SCAP - 1);
  for (unsigned long probes = 0; probes < SCAP; probes++) {
    if (st[i].blocks == 0) {
      st[i].key = key; st[i].blocks = 1; st[i].bytes = size; return;
    }
    if (st[i].key == key) {
      st[i].blocks++; st[i].bytes += size; return;
    }
    i = (i + 1) & (SCAP - 1);
  }
}

void *malloc(size_t s) {
  if (!rm) rm = dlsym(RTLD_NEXT, "malloc");
  void *p = rm ? rm(s) : NULL;
  if (!reporting && rm && !in_hook) {
    in_hook = 1;
    init_tab();
    uintptr_t ret = (uintptr_t)__builtin_return_address(0);
    nmalloc++; total_bytes += (unsigned long long)s;
    if (p) put((uintptr_t)p, (uint64_t)s, ret);
    hist_add(halloc, (uint64_t)s);
    if (main_base && ret >= main_low && ret < main_high)
      site_add(salloc, ret - main_base, (uint64_t)s);
    else
      site_add(salloc, (uintptr_t)-1, (uint64_t)s);
    unsigned long long lb = total_bytes - freed_bytes;
    if (lb > live_bytes_max) live_bytes_max = lb;
    in_hook = 0;
  }
  return p;
}

void free(void *p) {
  if (!rf) rf = dlsym(RTLD_NEXT, "free");
  if (!reporting && !in_hook && p) {
    in_hook = 1;
    uint64_t sz = 0; uintptr_t ret = 0;
    if (take((uintptr_t)p, &sz, &ret)) {
      nfree++; freed_bytes += sz;
      freed_insert((uintptr_t)p);
      in_hook = 0;
      if (rf) rf(p);
      return;
    }
    if (freed_contains((uintptr_t)p)) ndouble++;
    else { ninvalid++; freed_insert((uintptr_t)p); }
    in_hook = 0;
    return;
  }
  if (rf) rf(p);
}

const long *talma_mc_snapshot(long cycle) {
  (void)cycle;
  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
  unsigned long long lb = total_bytes - freed_bytes;
  if (lb > live_bytes_max) live_bytes_max = lb;
  snap[0] = nmalloc;
  snap[1] = nfree;
  snap[2] = nmalloc - nfree;
  snap[3] = (long)total_bytes;
  snap[4] = (long)freed_bytes;
  snap[5] = (long)lb;
  snap[6] = (long)live_bytes_max;
  snap[7] = (long)ru.ru_maxrss;
  snap[8] = ninvalid;
  snap[9] = ndouble;
  return snap;
}

static int phdr_cb(struct dl_phdr_info *info, size_t size, void *data) {
  (void)size; (void)data;
  if (info->dlpi_name && info->dlpi_name[0] == 0) {
    main_base = (uintptr_t)info->dlpi_addr;
    for (int i = 0; i < info->dlpi_phnum; i++) {
      if (info->dlpi_phdr[i].p_type == PT_LOAD) {
        uintptr_t lo = main_base + (uintptr_t)info->dlpi_phdr[i].p_vaddr;
        uintptr_t hi = lo + (uintptr_t)info->dlpi_phdr[i].p_memsz;
        if (lo < main_low) main_low = lo;
        if (hi > main_high) main_high = hi;
      }
    }
    return 1;
  }
  return 0;
}

typedef struct { char *p; char *end; } out_t;
static void putc_o(out_t *o, char c) { if (o->p < o->end) *o->p++ = c; }
static void puts_o(out_t *o, const char *s) { while (*s) putc_o(o, *s++); }
static void putu_o(out_t *o, unsigned long long v) {
  char tmp[32]; int n = 0;
  if (v == 0) { putc_o(o, '0'); return; }
  while (v) { tmp[n++] = (char)('0' + (v % 10)); v /= 10; }
  while (n) putc_o(o, tmp[--n]);
}
static void putl_o(out_t *o, long v) {
  if (v < 0) { putc_o(o, '-'); putu_o(o, (unsigned long long)(-(v + 1)) + 1UL); }
  else putu_o(o, (unsigned long long)v);
}
static void putx_o(out_t *o, uintptr_t v) {
  static const char hex[] = "0123456789abcdef";
  char tmp[2 * sizeof(uintptr_t)];
  int n = 0;
  if (v == 0) { putc_o(o, '0'); return; }
  while (v) { tmp[n++] = hex[v & 15]; v >>= 4; }
  while (n) putc_o(o, tmp[--n]);
}
static void line_begin(out_t *o, const char *tag) { puts_o(o, tag); putc_o(o, ' '); }

__attribute__((destructor))
static void report_exit(void) {
  if (reporting) return;
  reporting = 1;
  dl_iterate_phdr(phdr_cb, NULL);
  const char *path = getenv("CLP_REPORT");
  if (!path || !path[0] || (path[0] == '0' && path[1] == 0)) return;
  long fd = syscall(SYS_openat, AT_FDCWD, path,
                    O_WRONLY | O_CREAT | O_TRUNC, 0644);
  if (fd < 0) return;
  static char buf[1 << 20];
  out_t o = { buf, buf + sizeof(buf) - 1024 };
  #define EMIT() do { long _n = (long)(o.p - buf); if (_n > 0) { \
    long _off = 0; while (_off < _n) { long _w = (long)syscall(SYS_write, fd, buf + _off, (unsigned long)(_n - _off)); \
      if (_w <= 0) break; _off += _w; } } o.p = buf; } while (0)
  line_begin(&o, "BASE"); putx_o(&o, main_base); putc_o(&o, ' '); putx_o(&o, main_low);
  putc_o(&o, ' '); putx_o(&o, main_high); putc_o(&o, '\n');
  line_begin(&o, "TOTAL");
  puts_o(&o, "malloc="); putl_o(&o, nmalloc);
  puts_o(&o, " free="); putl_o(&o, nfree);
  puts_o(&o, " live="); putl_o(&o, nmalloc - nfree);
  puts_o(&o, " invalid_free="); putl_o(&o, ninvalid);
  puts_o(&o, " double_free="); putl_o(&o, ndouble);
  puts_o(&o, " requested_bytes="); putu_o(&o, total_bytes);
  puts_o(&o, " freed_requested_bytes="); putu_o(&o, freed_bytes);
  puts_o(&o, " live_requested_bytes="); putu_o(&o, total_bytes - freed_bytes);
  puts_o(&o, " peak_live_requested_bytes="); putu_o(&o, live_bytes_max);
  putc_o(&o, '\n'); EMIT();
  for (unsigned long i = 0; i < HCAP; i++) {
    if (halloc[i].blocks) {
      line_begin(&o, "HIST_ALLOC"); putu_o(&o, halloc[i].key);
      putc_o(&o, ' '); putu_o(&o, halloc[i].blocks);
      putc_o(&o, ' '); putu_o(&o, halloc[i].bytes); putc_o(&o, '\n');
    }
  }
  if (tab) {
    for (unsigned long i = 0; i < CAP; i++) {
      if (tab[i].key && tab[i].key != TOMB) {
        hist_add(hlive, tab[i].size);
        if (main_base && tab[i].ret >= main_low && tab[i].ret < main_high)
          site_add(slive, tab[i].ret - main_base, tab[i].size);
        else
          site_add(slive, (uintptr_t)-1, tab[i].size);
      }
    }
  }
  for (unsigned long i = 0; i < HCAP; i++) {
    if (hlive[i].blocks) {
      line_begin(&o, "HIST_LIVE"); putu_o(&o, hlive[i].key);
      putc_o(&o, ' '); putu_o(&o, hlive[i].blocks);
      putc_o(&o, ' '); putu_o(&o, hlive[i].bytes); putc_o(&o, '\n');
    }
  }
  for (unsigned long i = 0; i < SCAP; i++) {
    if (salloc[i].blocks) {
      line_begin(&o, "SITE_ALLOC"); putx_o(&o, salloc[i].key);
      putc_o(&o, ' '); putu_o(&o, salloc[i].blocks);
      putc_o(&o, ' '); putu_o(&o, salloc[i].bytes); putc_o(&o, '\n');
    }
    if (slive[i].blocks) {
      line_begin(&o, "SITE_LIVE"); putx_o(&o, slive[i].key);
      putc_o(&o, ' '); putu_o(&o, slive[i].blocks);
      putc_o(&o, ' '); putu_o(&o, slive[i].bytes); putc_o(&o, '\n');
    }
  }
  EMIT();
  syscall(SYS_close, fd);
  #undef EMIT
}
