/* Host identifier probe for the Talma build driver.
 * Prints exactly the canonical host target id on supported hosts.
 * Fails closed on unsupported host markers; no default id on failure. */
#include <stdio.h>

#if defined(__linux__) && defined(__GLIBC__) && defined(__x86_64__)
int main(void) {
  printf("linux-glibc-x86_64\n");
  return 0;
}
#elif defined(__linux__) && defined(__GLIBC__) && defined(__aarch64__)
int main(void) {
  printf("linux-glibc-aarch64\n");
  return 0;
}
#else
int main(void) {
  int linux_marker =
#ifdef __linux__
      1;
#else
      0;
#endif
  int glibc_marker =
#ifdef __GLIBC__
      1;
#else
      0;
#endif
  int x86_marker =
#ifdef __x86_64__
      1;
#else
      0;
#endif
  int arm_marker =
#ifdef __aarch64__
      1;
#else
      0;
#endif
  fprintf(stderr,
          "UNSUPPORTED_HOST markers: __linux__=%d __GLIBC__=%d "
          "__x86_64__=%d __aarch64__=%d\n",
          linux_marker, glibc_marker, x86_marker, arm_marker);
  return 1;
}
#endif
