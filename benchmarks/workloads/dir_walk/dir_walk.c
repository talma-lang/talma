/* dir_walk -- C peer.
 *
 * Recursively walks argv[1], counting directories including the root,
 * counting regular files, and summing st_size of regular files. Output is
 * independent of the root path: "<files> <dirs> <bytes>\n".
 */
#define _POSIX_C_SOURCE 200809L
#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

typedef struct {
    unsigned long long dirs;
    unsigned long long files;
    unsigned long long bytes;
} Stats;

static int walk(const char *path, Stats *st) {
    DIR *d = opendir(path);
    if (!d) return -1;
    st->dirs++;
    struct dirent *ent;
    while ((ent = readdir(d)) != NULL) {
        if (strcmp(ent->d_name, ".") == 0 || strcmp(ent->d_name, "..") == 0) {
            continue;
        }
        size_t plen = strlen(path);
        size_t nlen = strlen(ent->d_name);
        char *child = malloc(plen + nlen + 2);
        if (!child) {
            closedir(d);
            return -1;
        }
        memcpy(child, path, plen);
        child[plen] = '/';
        memcpy(child + plen + 1, ent->d_name, nlen + 1);
        struct stat sb;
        if (stat(child, &sb) != 0) {
            free(child);
            closedir(d);
            return -1;
        }
        if (S_ISDIR(sb.st_mode)) {
            if (walk(child, st) != 0) {
                free(child);
                closedir(d);
                return -1;
            }
        } else if (S_ISREG(sb.st_mode)) {
            st->files++;
            st->bytes += (unsigned long long)sb.st_size;
        }
        free(child);
    }
    closedir(d);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    Stats st = {0, 0, 0};
    if (walk(argv[1], &st) != 0) return 1;
    printf("%llu %llu %llu\n", st.files, st.dirs, st.bytes);
    return 0;
}
