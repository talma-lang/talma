/* C header ABI probe for linux-glibc-aarch64.
 * Prints one key=value line per descriptor constant derived from C headers,
 * then host=<canonical-id>. Fails closed on unsupported host markers. */
#include <stdio.h>
#include <stddef.h>

#ifdef __linux__
#define O1_HAS_LINUX 1
#else
#define O1_HAS_LINUX 0
#endif
#ifdef __GLIBC__
#define O1_HAS_GLIBC 1
#else
#define O1_HAS_GLIBC 0
#endif
#ifdef __aarch64__
#define O1_HAS_AARCH64 1
#else
#define O1_HAS_AARCH64 0
#endif

#if O1_HAS_LINUX && O1_HAS_GLIBC && O1_HAS_AARCH64

#include <sys/types.h>
#include <sys/stat.h>
#include <dirent.h>
#include <limits.h>
#include <fcntl.h>
#include <errno.h>
#include <unistd.h>
#include <time.h>

int main(void) {
  int one = 1;
  int little = (*(unsigned char *)&one == 1) ? 1 : 0;
  long page = sysconf(_SC_PAGESIZE);
  printf("osWordSize=%zu\n", sizeof(void *) * 8);
  printf("osPointerSize=%zu\n", sizeof(void *));
  printf("osPointerAlign=%zu\n", _Alignof(void *));
  printf("osLongSize=%zu\n", sizeof(long));
  printf("osLongAlign=%zu\n", _Alignof(long));
  printf("osIntSize=%zu\n", sizeof(int));
  printf("osIntAlign=%zu\n", _Alignof(int));
  printf("osSizeTSize=%zu\n", sizeof(size_t));
  printf("osSsizeTSize=%zu\n", sizeof(ssize_t));
  printf("osOffTSize=%zu\n", sizeof(off_t));
  printf("osOffTAlign=%zu\n", _Alignof(off_t));
  printf("osInoTSize=%zu\n", sizeof(ino_t));
  printf("osDevTSize=%zu\n", sizeof(dev_t));
  printf("osModeTSize=%zu\n", sizeof(mode_t));
  printf("osModeTAlign=%zu\n", _Alignof(mode_t));
  printf("osTimeTSize=%zu\n", sizeof(time_t));
  printf("osTimeTAlign=%zu\n", _Alignof(time_t));
  printf("osEndianLittle=%d\n", little);
  printf("osPathMax=%d\n", PATH_MAX);
  printf("osNameMax=%d\n", NAME_MAX);
  printf("osPipeBuf=%d\n", PIPE_BUF);
  printf("osPageSize=%ld\n", page);
  printf("osErrnoIntr=%d\n", EINTR);
  printf("osErrnoNoEnt=%d\n", ENOENT);
  printf("osErrnoBadFd=%d\n", EBADF);
  printf("osErrnoAcces=%d\n", EACCES);
  printf("osErrnoEio=%d\n", EIO);
  printf("osORdOnly=%d\n", O_RDONLY);
  printf("osOWrOnly=%d\n", O_WRONLY);
  printf("osORdWr=%d\n", O_RDWR);
  printf("osOCreat=%d\n", O_CREAT);
  printf("osOTrunc=%d\n", O_TRUNC);
  printf("osOAppend=%d\n", O_APPEND);
  printf("osMode0644=%d\n", (int)0644);
  printf("osSIfmt=%d\n", S_IFMT);
  printf("osSIfdir=%d\n", S_IFDIR);
  printf("osSIfreg=%d\n", S_IFREG);
  printf("osSIfsym=%d\n", S_IFLNK);
  printf("osDtUnknown=%d\n", DT_UNKNOWN);
  printf("osDtDir=%d\n", DT_DIR);
  printf("osDtReg=%d\n", DT_REG);
  printf("osDtLnk=%d\n", DT_LNK);
  printf("osStatSize=%zu\n", sizeof(struct stat));
  printf("osStatOffDev=%zu\n", offsetof(struct stat, st_dev));
  printf("osStatOffIno=%zu\n", offsetof(struct stat, st_ino));
  printf("osStatOffMode=%zu\n", offsetof(struct stat, st_mode));
  printf("osStatOffSize=%zu\n", offsetof(struct stat, st_size));
  printf("osStatOffBlksize=%zu\n", offsetof(struct stat, st_blksize));
  printf("osStatOffBlocks=%zu\n", offsetof(struct stat, st_blocks));
  printf("osDirentSize=%zu\n", sizeof(struct dirent));
  printf("osDirentOffType=%zu\n", offsetof(struct dirent, d_type));
  printf("osDirentOffName=%zu\n", offsetof(struct dirent, d_name));
  printf("host=linux-glibc-aarch64\n");
  return 0;
}

#else

int main(void) {
  printf("UNSUPPORTED_HOST target=linux-glibc-aarch64 "
         "markers: __linux__=%d __GLIBC__=%d __aarch64__=%d\n",
         O1_HAS_LINUX, O1_HAS_GLIBC, O1_HAS_AARCH64);
  return 1;
}

#endif
