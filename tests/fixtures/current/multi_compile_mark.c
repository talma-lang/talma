#define _GNU_SOURCE
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <sys/resource.h>

typedef const long *(*snap_fn_t)(long);

static snap_fn_t snap_fn = 0;
static const char *out_dir = 0;
static const char *report_path = 0;
static long cycle_limit = 6;

static const char *env_get(const char *name) {
  return getenv(name);
}

static long parse_long(const char *s, long fallback) {
  long v = 0;
  int seen = 0;
  if (!s) return fallback;
  while (*s >= '0' && *s <= '9') {
    v = v * 10 + (*s - '0');
    s++;
    seen = 1;
  }
  return seen ? v : fallback;
}

static char *append_str(char *p, const char *s) {
  while (*s) *p++ = *s++;
  return p;
}

static char *append_dec(char *p, long v) {
  char tmp[32];
  int n = 0;
  unsigned long u;
  if (v < 0) { *p++ = '-'; u = (unsigned long)(-(v + 1)) + 1UL; }
  else u = (unsigned long)v;
  if (u == 0) { *p++ = '0'; return p; }
  while (u) { tmp[n++] = (char)('0' + (u % 10)); u /= 10; }
  while (n) *p++ = tmp[--n];
  return p;
}

static char *append_udec(char *p, unsigned long long u) {
  char tmp[32];
  int n = 0;
  if (u == 0) { *p++ = '0'; return p; }
  while (u) { tmp[n++] = (char)('0' + (u % 10)); u /= 10; }
  while (n) *p++ = tmp[--n];
  return p;
}

static void write_all(int fd, const char *p, long n) {
  long off = 0;
  while (off < n) {
    long w = (long)syscall(SYS_write, fd, p + off, (unsigned long)(n - off));
    if (w <= 0) break;
    off += w;
  }
}

long talma_mc_limit(void) {
  return cycle_limit;
}

long talma_mc_init(int32_t argc, const void *argv) {
  (void)argc;
  (void)argv;
  const char *lim = env_get("TALMA_MC_MAX_CYCLE");
  if (lim) cycle_limit = parse_long(lim, 6);
  out_dir = env_get("TALMA_MC_DIR");
  report_path = env_get("TALMA_MC_REPORT");
  snap_fn = (snap_fn_t)dlsym(RTLD_DEFAULT, "talma_mc_snapshot");
  if (report_path) {
    long fd = syscall(SYS_openat, AT_FDCWD, report_path,
                      O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd >= 0) syscall(SYS_close, fd);
  }
  return snap_fn ? 0 : 1;
}

long talma_mc_cycle(long cycle, const void *buf, long n) {
  const long *snap = 0;
  if (snap_fn) snap = snap_fn(cycle);
  if (!snap) {
    static const long zero[10] = {0,0,0,0,0,0,0,0,0,0};
    snap = zero;
  }
  if (out_dir) {
    char path[512];
    char *p = path;
    p = append_str(p, out_dir);
    p = append_str(p, "/cycle_");
    p = append_dec(p, cycle);
    p = append_str(p, ".clif");
    *p = 0;
    long fd = syscall(SYS_openat, AT_FDCWD, path,
                      O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd >= 0) {
      if (buf && n > 0) write_all((int)fd, (const char *)buf, n);
      syscall(SYS_close, fd);
    }
  }
  if (report_path) {
    char line[1024];
    char *p = line;
    p = append_str(p, "CYCLE ");
    p = append_dec(p, cycle);
    p = append_str(p, " malloc=");
    p = append_dec(p, snap[0]);
    p = append_str(p, " free=");
    p = append_dec(p, snap[1]);
    p = append_str(p, " live=");
    p = append_dec(p, snap[2]);
    p = append_str(p, " requested_bytes=");
    p = append_dec(p, snap[3]);
    p = append_str(p, " freed_requested_bytes=");
    p = append_dec(p, snap[4]);
    p = append_str(p, " live_requested_bytes=");
    p = append_dec(p, snap[5]);
    p = append_str(p, " peak_requested_bytes=");
    p = append_dec(p, snap[6]);
    p = append_str(p, " peak_rss_kib=");
    p = append_dec(p, snap[7]);
    p = append_str(p, " invalid_free=");
    p = append_dec(p, snap[8]);
    p = append_str(p, " double_free=");
    p = append_dec(p, snap[9]);
    p = append_str(p, " out_bytes=");
    p = append_dec(p, n);
    p = append_str(p, "\n");
    long fd = syscall(SYS_openat, AT_FDCWD, report_path,
                      O_WRONLY | O_CREAT | O_APPEND, 0644);
    if (fd >= 0) {
      write_all((int)fd, line, (long)(p - line));
      syscall(SYS_close, fd);
    }
  }
  return 0;
}
