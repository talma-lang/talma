# json_filter profile record

## Summary

- The preserved wall medians give Talma/C-O2 ratios of 1.313942x, 1.354085x,
  and 1.374476x at sizes 100000, 400000, and 1600000 (approximately 1.31-1.37x).
  These are wall-time ratios under the recorded host and protocol.
- At size 1600000, Callgrind attributes 50.421266% of `Ir` to generation and
  49.573224% to parse/filter, with 0.005510% other. This is an approximately
  50/50 instruction split, not a wall-clock phase attribution.
- H1: literal expectation matching in `jExpect`/`jRec` is a parse/filter cost
  driver. H2: digit and append helpers in `digGo`/`appNum`/`revRange` are a
  generation cost driver.
- Current stopped-run decisions: H1 is closed as tested for K47; the bounded
  K47 literal-matching attempt is refuted. H2 remains open/unproven for
  `appStr`/`digGo` after the K49 `revRange` mechanism refutation. The
  boolean-fold experiment stays refuted. Historical records and numerical
  tables below are unchanged.
- Falsifier: a parity mismatch, non-quiet host, missing required instrument
  output, unreadable Callgrind annotation, unreproducible repeated counts, or an
  inconsistent measurement falsifies the affected claim. A later hotspot claim
  also fails if a bounded change does not reduce matched medians, fails output
  parity, or fails the deterministic Callgrind `Ir` engine check.
- Next decision: keep T-W3 `not met`. H1 is closed as tested for K47; H2 remains
  open/unproven for `appStr`/`digGo` after the K49 `revRange` mechanism
  refutation; the boolean-fold experiment stays refuted. The AST-level
  static-bytes call-site specialization scratch experiment and the bounded
  static-bytes refinement scratch experiment remain historical records below.
  The bounded current-tier static-bytes V3 parent/child Callgrind record is
  below; T-W3 remains `not met` because the recorded workload session trails
  both peers. This record marks no target met.
- `perf record` disclosure: exactly three executions were denied (two rejected
  setup attempts and one successful attempt). No sampling data was obtained and
  no fourth execution or further probe is permitted. Raw logs for the rejected
  attempts were not retained; the no-effect statement rests on the recorded
  implementer disclosure and is not independently verified.

## Scope and run history
- Input revision: `origin/main` `fa655d084f58f4421fdac6bfc1a391a75c9bb8eb`; `pre-cleanup:current/` tree `034b6d7af28bc1ceba1772830a2d30c7be7bac89`.
- Seed: 1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`. The workload and peer sources are the protected files under `pre-cleanup:benchmarks/workloads/json_filter/`.
- This was an ad hoc profile outside `tests/check.sh` and CI. It does not create a compiler benchmark row or a new ledger row.
- T-W3 remains not met. The preserved old record (`0.140291 s`, `1.98x` C-O2, `2.81x` Rust) is not a current-main measurement and is not used as a baseline or comparison.
- Successful scratch directory: `/tmp/talma-json-filter-profile-89taz5ah`. It was removed after the run. Profile wall time: 18.666380673 s; Callgrind run wall total: 9.055163450 s; Callgrind annotation wall total: 0.150191195 s.
- Probe history: exactly two rejected setup attempts plus one successful attempt, three denied `perf record` executions total. Setup attempt 1 ran one denied execution and was rejected for dot-formatted perf-count parsing. Setup attempt 2 ran one denied execution and was rejected because `callgrind_annotate --threshold=0` emitted no function rows. The successful attempt ran one denied execution. All three executions were denied; no fourth execution or further probe is permitted, and no further probe will be run.
- Implementer disclosure: no partial probe output was used as profile data, and no `sysctl`, `sudo`, or host-permission change was made. Raw logs for rejected setup attempts 1 and 2 are not retained. The no-effect claim for those two probes rests on this implementer disclosure and is not independently verified from retained raw logs. This missing-log case is not a passed arm or an independently verified check. Falsifier: any successful probe or any use of probe output rejects the PR.

## Host conditions and caps

| item | value |
|---|---|
| hostname | `hakim-linux` |
| kernel | `Linux 7.3.8-378.current` |
| CPU model | `AMD Ryzen 9 9950X3D 16-Core Processor` |
| core count | `32` |
| distro | `Solus 4.9 Serenity` |
| gcc | `gcc (Solus) 15.2.1 20260604` |
| rustc | `rustc 1.99.1 (58cf8f9c3 2026-10-13)` |
| Python | `3.14.11` |
| Valgrind | `valgrind-3.28.1` |
| callgrind_annotate | `callgrind_annotate-3.28.1` |
| perf | `perf version 7.3.9` |
| load average | `2.76 2.42 2.64 3/4937 3341` |
| perf_event_paranoid | `2` |
| cpu0 scaling_cur_freq (kHz) | `5424987` |
| CPU max MHz (lscpu) | `5756,4521` |
| CPU min MHz (lscpu) | `624,1940` |
| /proc/cpuinfo cpu MHz | 5399.335, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 5387.569, 624.194, 5452.228, 5298.538, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 624.194, 5388.443, 624.194, 624.194, 5402.632, 5379.749, 5402.705, 5391.443, 5516.948, 5302.962, 5399.215, 624.194 |
| quiet-host check | Quiet-check loop iteration 1 inside the successful runner: `passed: true`, `busy: []`, 4 process rows; own ancestry skipped; no unrelated process above 5% CPU. This is not setup attempt 1. |
| compile cap | `RLIMIT_AS=4000000000` bytes; 60 s CPU and wall watchdog for build processes. |
| normal run cap | `RLIMIT_AS=32000000000` bytes; `RLIMIT_CPU=60` and 60 s wall watchdog. |
| Callgrind cap | `RLIMIT_AS=32000000000` bytes and 120 s wall cap per run; no 60 s CPU cap on Callgrind. |
| wall protocol | One warm-up followed by N=9 timed process lifecycles per size and implementation, using Python `time.perf_counter` with blocking wait. |
| perf protocol | One warm-up followed by N=5 measured `perf stat` runs per implementation at size 1600000. |
| RSS protocol | One separate `os.fork`/`os.wait4` pass per implementation at size 1600000. |
| interposer protocol | One `LD_PRELOAD` libc malloc/free pass on Talma at size 1600000. |

The retained quiet-check result is `passed: true`, `busy: []`, four process rows, and own ancestry skipped. Here, "attempt: 1" in the quiet-check result means "quiet-check loop iteration 1", the first iteration of the quiet-check loop inside the successful runner; it is distinct from "setup attempt 1." No raw `ps` stdout, timestamp, or separate session id was retained.

## Build and output parity
The following commands ran with the successful scratch directory for generated artifacts; repository commands ran from `/home/hakim/Projects/talma-public`. The compiler include roots were `current/lib`, `stdlib/lib`, `collections/lib`, and `arcs/prereqs/lib`.

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
/home/hakim/Projects/talma-public/assembler/target/release/talma_assembler /home/hakim/Projects/talma-public/current/frozen.clif /tmp/talma-json-filter-profile-89taz5ah/compiler.o
cc -o /tmp/talma-json-filter-profile-89taz5ah/compiler /tmp/talma-json-filter-profile-89taz5ah/compiler.o
/tmp/talma-json-filter-profile-89taz5ah/compiler -I /home/hakim/Projects/talma-public/current/lib -I /home/hakim/Projects/talma-public/stdlib/lib -I /home/hakim/Projects/talma-public/collections/lib -I /home/hakim/Projects/talma-public/arcs/prereqs/lib /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.talma
/home/hakim/Projects/talma-public/assembler/target/release/talma_assembler /tmp/talma-json-filter-profile-89taz5ah/json_filter.talma.clif /tmp/talma-json-filter-profile-89taz5ah/json_filter.o
cc -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma /tmp/talma-json-filter-profile-89taz5ah/json_filter.o
gcc -O0 -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_c0 /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.c
gcc -O2 -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_c2 /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.c
rustc -O -o /tmp/talma-json-filter-profile-89taz5ah/json_filter_rust /home/hakim/Projects/talma-public/benchmarks/workloads/json_filter/json_filter.rs
```

Raw stdout was captured before timing. `cmp -s` compared Talma with C-O0, C-O2, and Rust at every size; every comparison returned 0.

| size | implementation | bytes | sha256 |
|---:|---|---:|---|
| 100000 | talma | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | c0 | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | c2 | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 100000 | rust | 10 | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | talma | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | c0 | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | c2 | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 400000 | rust | 12 | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | talma | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | c0 | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | c2 | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| 1600000 | rust | 13 | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

| size | Talma vs C-O0 | Talma vs C-O2 | Talma vs Rust |
|---:|---:|---:|---:|
| 100000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |
| 400000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |
| 1600000 | `cmp` rc=0 | `cmp` rc=0 | `cmp` rc=0 |

## Wall timing
Times are seconds. Each row lists the warm-up and all nine timed trials; minimum, median, maximum, and population variance use the nine timed trials only. Displayed times are rounded to nine decimal places; variance is computed before rounding. No timing threshold or pass/fail timing rule is asserted.

| size | implementation | warm-up | timed trials (s) | min | median | max | population variance (s^2) |
|---:|---|---:|---|---:|---:|---:|---:|
| 100000 | talma | 0.007555683 | 0.006876655, 0.006963025, 0.006910745, 0.007133945, 0.006796585, 0.006979866, 0.006870416, 0.006744656, 0.007279734 | 0.006744656 | 0.006910745 | 0.007279734 | 2.473e-08 |
| 100000 | c0 | 0.017112439 | 0.016135242, 0.016268562, 0.017277728, 0.016402392, 0.016062432, 0.015978473, 0.016242072, 0.016369402, 0.016102143 | 0.015978473 | 0.016242072 | 0.017277728 | 1.333e-07 |
| 100000 | c2 | 0.005605840 | 0.005720730, 0.005389531, 0.005262211, 0.005117211, 0.005214572, 0.005166921, 0.005259551, 0.005254861, 0.005290941 | 0.005117211 | 0.005259551 | 0.005720730 | 2.762e-08 |
| 100000 | rust | 0.004132515 | 0.003991486, 0.003596917, 0.004068495, 0.004028636, 0.003773416, 0.003988396, 0.003832906, 0.003622698, 0.004346435 | 0.003596917 | 0.003988396 | 0.004346435 | 4.969e-08 |
| 400000 | talma | 0.024656012 | 0.025015840, 0.025191990, 0.028065340, 0.024787651, 0.028207079, 0.025592779, 0.024980601, 0.025010451, 0.025139090 | 0.024787651 | 0.025139090 | 0.028207079 | 1.634e-06 |
| 400000 | c0 | 0.062760016 | 0.062364878, 0.062079508, 0.062588666, 0.062816056, 0.062911835, 0.061596200, 0.061839769, 0.061873719, 0.061287171 | 0.061287171 | 0.062079508 | 0.062911835 | 2.768e-07 |
| 400000 | c2 | 0.018267885 | 0.018575833, 0.018720993, 0.018237585, 0.018654114, 0.019255941, 0.018234215, 0.017825996, 0.018452784, 0.018565374 | 0.017825996 | 0.018565374 | 0.019255941 | 1.389e-07 |
| 400000 | rust | 0.013613782 | 0.013639972, 0.015024476, 0.013895790, 0.014032520, 0.013647451, 0.013674731, 0.014122180, 0.013790860, 0.013561242 | 0.013561242 | 0.013790860 | 0.015024476 | 1.812e-07 |
| 1600000 | talma | 0.097857001 | 0.098520238, 0.098822737, 0.103839339, 0.097701571, 0.097158543, 0.098203139, 0.098492319, 0.102253764, 0.099232986 | 0.097158543 | 0.098520238 | 0.103839339 | 4.348e-06 |
| 1600000 | c0 | 0.249759538 | 0.249866967, 0.247164888, 0.246887028, 0.247966865, 0.247313496, 0.248126214, 0.248968671, 0.246113221, 0.246932849 | 0.246113221 | 0.247313496 | 0.249866967 | 1.196e-06 |
| 1600000 | c2 | 0.071644574 | 0.071651824, 0.071450495, 0.071527734, 0.071856874, 0.071678384, 0.071460245, 0.072968980, 0.071782403, 0.071822364 | 0.071450495 | 0.071678384 | 0.072968980 | 1.910e-07 |
| 1600000 | rust | 0.051554706 | 0.051015148, 0.054720535, 0.058381052, 0.050528510, 0.050530639, 0.051101028, 0.052055654, 0.052448202, 0.051371887 | 0.050528510 | 0.051371887 | 0.058381052 | 5.878e-06 |

Ratios below are arithmetic over the measured medians.

| size | Talma median (s) | T/C-O0 | T/C-O2 | T/Rust |
|---:|---:|---:|---:|---:|
| 100000 | 0.006910745 | 0.425484x | 1.313942x | 1.732713x |
| 400000 | 0.025139090 | 0.404950x | 1.354085x | 1.822881x |
| 1600000 | 0.098520238 | 0.398362x | 1.374476x | 1.917785x |

## perf stat
The exact commands at size 1600000, each run once as a warm-up and five times for measurements, are:

```sh
perf stat -e instructions:u,cycles:u /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000
perf stat -e instructions:u,cycles:u /tmp/talma-json-filter-profile-89taz5ah/json_filter_c2 1600000
perf stat -e instructions:u,cycles:u /tmp/talma-json-filter-profile-89taz5ah/json_filter_rust 1600000

```

The host formats integer counts with dot thousands separators; the runner removed grouping separators before arithmetic. `:u` counts user instructions and cycles and excludes kernel time; the counts include process startup and loader work.

| implementation | run | instructions:u | cycles:u | wall (s) |
|---|---|---:|---:|---:|
| talma | warm-up (excluded) | 2672355743 | 499069681 | 0.113302035 |
| talma | 1 | 2672355740 | 503944537 | 0.109693278 |
| talma | 2 | 2672355756 | 494435979 | 0.107347977 |
| talma | 3 | 2672355743 | 512795320 | 0.111091064 |
| talma | 4 | 2672355747 | 498705151 | 0.105294574 |
| talma | 5 | 2672355741 | 495146293 | 0.103032972 |
| c2 | warm-up (excluded) | 2090895916 | 361904378 | 0.081513239 |
| c2 | 1 | 2090895909 | 359482691 | 0.078828649 |
| c2 | 2 | 2090895917 | 359652834 | 0.078299230 |
| c2 | 3 | 2090895908 | 369552919 | 0.080676162 |
| c2 | 4 | 2090895914 | 359539729 | 0.080612663 |
| c2 | 5 | 2090895908 | 360423168 | 0.082791915 |
| rust | warm-up (excluded) | 1397727462 | 250009125 | 0.061908879 |
| rust | 1 | 1397727682 | 250274965 | 0.059303839 |
| rust | 2 | 1397726639 | 249664939 | 0.059328539 |
| rust | 3 | 1397727239 | 249613132 | 0.059520868 |
| rust | 4 | 1397726363 | 251947022 | 0.061407321 |
| rust | 5 | 1397727013 | 254055701 | 0.061904139 |

| implementation | event | min | median | max | population variance |
|---|---|---:|---:|---:|---:|
| talma | instructions:u | 2672355740 | 2672355743 | 2672355756 | 33.840 |
| talma | cycles:u | 494435979 | 498705151 | 512795320 | 46083662494036.000 |
| c2 | instructions:u | 2090895908 | 2090895909 | 2090895917 | 13.360 |
| c2 | cycles:u | 359482691 | 359652834 | 369552919 | 15413634916721.359 |
| rust | instructions:u | 1397726363 | 1397727013 | 1397727682 | 211536.960 |
| rust | cycles:u | 249613132 | 250274965 | 254055701 | 2880770426207.760 |

### Denied perf record probe
Command: `perf record -g -o /tmp/talma-json-filter-profile-89taz5ah/perf.data -- /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 100000`
Return code: `255`; `perf_event_paranoid=2`; output file exists: `true`; output size: `0` bytes; wall: 0.024289233 s. This is the successful attempt's denied result and a host constraint, not a passed arm. The exact stderr text is retained in this Markdown record. No separate raw probe log or `perf.data` output file is retained after scratch cleanup; no independent raw-log verification is claimed. No further `perf record` variant was attempted in the successful profile, and no further probe will be run.
Exact stderr:

```text
Error:
Failure to open event 'cpu/cycles/Pu' on PMU 'cpu' which will be removed.
Access to performance monitoring and observability operations is limited.
Consider adjusting /proc/sys/kernel/perf_event_paranoid setting to open
access to performance monitoring and observability operations for processes
without CAP_PERFMON, CAP_SYS_PTRACE or CAP_SYS_ADMIN Linux capability.
More information can be found at 'Perf events and tool security' document:
https://www.kernel.org/doc/html/latest/admin-guide/perf-security.html
perf_event_paranoid setting is 2:
  -1: Allow use of (almost) all events by all users
      Ignore mlock limit after perf_event_mlock_kb without CAP_IPC_LOCK
>= 0: Disallow raw and ftrace function tracepoint access
>= 1: Disallow CPU event access
>= 2: Disallow kernel profiling
To make the adjusted perf_event_paranoid setting permanent preserve it
in /etc/sysctl.conf (e.g. kernel.perf_event_paranoid = <setting>)
Error:
Failure to open any events for recording.

```

## Callgrind positive control
The control was compiled with `cc -O2 -g` in the scratch directory. Its named function is `profile_control_loop`. Normal and Callgrind runs had the same exit code and byte-identical stdout (`cmp` rc=0).

| run | exit code | wall (s) | stdout sha256 | output file |
|---|---:|---:|---|---|
| normal | 0 | 0.058315601 | `1633715e5907ba95a1e67918b4489b361fa5fb7b106b988731b5e06deec248ce` | stdout `2040` |
| Callgrind | 0 | 1.014669087 | `1633715e5907ba95a1e67918b4489b361fa5fb7b106b988731b5e06deec248ce` | `/tmp/talma-json-filter-profile-89taz5ah/control.callgrind` (81880 bytes) |

Callgrind/normal wall overhead: 17.399616x. `profile_control_loop` Ir: 1500000011; annotation row: `1,500,000,011 (99.99%)  /tmp/talma-json-filter-profile-89taz5ah/control.c:profile_control_loop [/tmp/talma-json-filter-profile-89taz5ah/control]`.
Exact control commands:

```sh
cc -O2 -g -o /tmp/talma-json-filter-profile-89taz5ah/control /tmp/talma-json-filter-profile-89taz5ah/control.c
/tmp/talma-json-filter-profile-89taz5ah/control
valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/control.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/control
cmp -s /tmp/talma-json-filter-profile-89taz5ah/control.normal.out /tmp/talma-json-filter-profile-89taz5ah/control.callgrind.out
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/control.callgrind

```

`callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/control.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 100032294
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/control (PID 3593, part 1)
Thresholds:       99
1,500,145,306 (100.0%)  PROGRAM TOTALS
Ir                      file:function
1,500,000,011 (99.99%)  /tmp/talma-json-filter-profile-89taz5ah/control.c:profile_control_loop [/tmp/talma-json-filter-profile-89taz5ah/control]
-- Auto-annotated source: /tmp/talma-json-filter-profile-89taz5ah/control.c
            .           #include <stdio.h>
            .           __attribute__((noinline)) unsigned long profile_control_loop(unsigned long n) {
            1 ( 0.00%)      volatile unsigned long acc = 0;
1,500,000,008 (99.99%)      for (unsigned long i = 0; i < n; ++i) acc = (acc + (i % 17)) & 0xffff;
            1 ( 0.00%)      return acc;
            1 ( 0.00%)  }
           15 ( 0.00%)  int main(void) { printf("%lu\n", profile_control_loop(100000000UL)); return 0; }
1,500,000,011 (99.99%)  => /tmp/talma-json-filter-profile-89taz5ah/control.c:profile_control_loop (1x)
        1,226 ( 0.00%)  => /home/build/YPKG/root/glibc/build-avx2/glibc-mirror.git/stdio-common/printf.c:printf (1x)
          626 ( 0.00%)  => /home/build/YPKG/root/glibc/build/glibc-mirror.git/elf/../sysdeps/x86_64/dl-trampoline.h:_dl_runtime_resolve_xsave (1x)
1,500,000,026 (99.99%)  events annotated

```

## Callgrind json_filter profile
Each size ran once under Valgrind with a 120 s wall cap. Overhead ratios use the successful attempt's normal Talma median wall time for the same size. Callgrind wall time is an instrumentation-overhead measurement, not a production performance trial. Annotation code blocks preserve counts and rows; trailing padding whitespace is removed for Markdown.

### Size 100000
Command: `valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 100000`

```sh
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind
callgrind_annotate --threshold=100 /tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind

```

- Exit code: `0`; Callgrind wall: 0.457342547 s; overhead versus normal median: 66.178472x.
- Total `Ir`: 162484122 (`summary: 162484122`). Output file size: 79320 bytes.
- stdout: 10 bytes, sha256 `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`; normal stdout sha256 `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`; `cmp` rc=0.
- Required `callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/json_filter_100000.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 33446508
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 100000 (PID 3597, part 1)
Thresholds:       99
162,484,122 (100.0%)  PROGRAM TOTALS
32,600,016 (20.06%)  ???:D$$json_5ffilter$$jExpect [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
28,200,000 (17.36%)  ???:D$$json_5ffilter$$appStr [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
20,421,934 (12.57%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
20,347,859 (12.52%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
14,786,985 ( 9.10%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
12,509,200 ( 7.70%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
10,900,034 ( 6.71%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 8,100,000 ( 4.99%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 7,070,839 ( 4.35%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 5,600,000 ( 3.45%)  ???:D$$json_5ffilter$$jHex4 [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 1,800,011 ( 1.11%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]

```

Complete workload-symbol rows from `callgrind_annotate --threshold=100` (the 99% table above is the required coverage view):

| symbol | Ir | percent |
|---|---:|---:|
| `jExpect` | 32,600,016 | 20.06% |
| `appStr` | 28,200,000 | 17.36% |
| `digGo` | 20,421,934 | 12.57% |
| `jNumGo` | 20,347,859 | 12.52% |
| `appNum` | 14,786,985 | 9.10% |
| `jRec` | 12,509,200 | 7.70% |
| `genGo` | 10,900,034 | 6.71% |
| `jStrGo` | 8,100,000 | 4.99% |
| `revRange` | 7,070,839 | 4.35% |
| `jHex4` | 5,600,000 | 3.45% |
| `jArrayGo` | 1,800,011 | 1.11% |
| `argGo` | 154 | 0.00% |
| `main` | 83 | 0.00% |
| `jb` | 36 | 0.00% |
| `parseSize` | 18 | 0.00% |
| `write (sysdep-cancel)` | 12 | 0.00% |
| `write (write.c)` | 6 | 0.00% |

### Size 400000
Command: `valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 400000`

```sh
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind
callgrind_annotate --threshold=100 /tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind

```

- Exit code: `0`; Callgrind wall: 1.544106237 s; overhead versus normal median: 61.422519x.
- Total `Ir`: 661221156 (`summary: 661221156`). Output file size: 79195 bytes.
- stdout: 12 bytes, sha256 `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`; normal stdout sha256 `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`; `cmp` rc=0.
- Required `callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/json_filter_400000.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 134991085
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 400000 (PID 3603, part 1)
Thresholds:       99
661,221,156 (100.0%)  PROGRAM TOTALS
130,400,016 (19.72%)  ???:D$$json_5ffilter$$jExpect [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
112,800,000 (17.06%)  ???:D$$json_5ffilter$$appStr [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 86,354,040 (13.06%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 85,724,752 (12.96%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 59,147,769 ( 8.95%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 50,036,800 ( 7.57%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 43,600,034 ( 6.59%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 32,400,000 ( 4.90%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 31,010,496 ( 4.69%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 22,400,000 ( 3.39%)  ???:D$$json_5ffilter$$jHex4 [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
  7,200,011 ( 1.09%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]

```

Complete workload-symbol rows from `callgrind_annotate --threshold=100` (the 99% table above is the required coverage view):

| symbol | Ir | percent |
|---|---:|---:|
| `jExpect` | 130,400,016 | 19.72% |
| `appStr` | 112,800,000 | 17.06% |
| `digGo` | 86,354,040 | 13.06% |
| `jNumGo` | 85,724,752 | 12.96% |
| `appNum` | 59,147,769 | 8.95% |
| `jRec` | 50,036,800 | 7.57% |
| `genGo` | 43,600,034 | 6.59% |
| `jStrGo` | 32,400,000 | 4.90% |
| `revRange` | 31,010,496 | 4.69% |
| `jHex4` | 22,400,000 | 3.39% |
| `jArrayGo` | 7,200,011 | 1.09% |
| `argGo` | 154 | 0.00% |
| `main` | 83 | 0.00% |
| `jb` | 36 | 0.00% |
| `parseSize` | 18 | 0.00% |
| `write (sysdep-cancel)` | 12 | 0.00% |
| `write (write.c)` | 6 | 0.00% |

### Size 1600000
Command: `valgrind --tool=callgrind --callgrind-out-file=/tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind --quiet /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000`

```sh
callgrind_annotate --threshold=99 /tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind
callgrind_annotate --threshold=100 /tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind

```

- Exit code: `0`; Callgrind wall: 6.039045579 s; overhead versus normal median: 61.297513x.
- Total `Ir`: 2672369158 (`summary: 2672369158`). Output file size: 79377 bytes.
- stdout: 13 bytes, sha256 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`; normal stdout sha256 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`; `cmp` rc=0.
- Required `callgrind_annotate --threshold=99` output:

```text
Profile data file '/tmp/talma-json-filter-profile-89taz5ah/json_filter_1600000.callgrind' (creator: callgrind-3.28.1)
I1 cache:
D1 cache:
Timerange: Basic block 0 - 542969388
Trigger: Program termination
Profiled target:  /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000 (PID 3609, part 1)
Thresholds:       99
2,672,369,158 (100.0%)  PROGRAM TOTALS
521,600,016 (19.52%)  ???:D$$json_5ffilter$$jExpect [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
451,200,000 (16.88%)  ???:D$$json_5ffilter$$appStr [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
358,482,324 (13.41%)  ???:D$$json_5ffilter$$digGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
355,032,285 (13.29%)  ???:D$$json_5ffilter$$jNumGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
236,590,905 ( 8.85%)  ???:D$$json_5ffilter$$appNum [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
200,147,200 ( 7.49%)  ???:D$$json_5ffilter$$jRec [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
174,400,034 ( 6.53%)  ???:D$$json_5ffilter$$genGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
129,600,000 ( 4.85%)  ???:D$$json_5ffilter$$jStrGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
126,769,106 ( 4.74%)  ???:D$$json_5ffilter$$revRange [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 89,600,000 ( 3.35%)  ???:D$$json_5ffilter$$jHex4 [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]
 28,800,011 ( 1.08%)  ???:D$$json_5ffilter$$jArrayGo [/tmp/talma-json-filter-profile-89taz5ah/json_filter_talma]

```

Complete workload-symbol rows from `callgrind_annotate --threshold=100` (the 99% table above is the required coverage view):

| symbol | Ir | percent |
|---|---:|---:|
| `jExpect` | 521,600,016 | 19.52% |
| `appStr` | 451,200,000 | 16.88% |
| `digGo` | 358,482,324 | 13.41% |
| `jNumGo` | 355,032,285 | 13.29% |
| `appNum` | 236,590,905 | 8.85% |
| `jRec` | 200,147,200 | 7.49% |
| `genGo` | 174,400,034 | 6.53% |
| `jStrGo` | 129,600,000 | 4.85% |
| `revRange` | 126,769,106 | 4.74% |
| `jHex4` | 89,600,000 | 3.35% |
| `jArrayGo` | 28,800,011 | 1.08% |
| `argGo` | 176 | 0.00% |
| `main` | 83 | 0.00% |
| `jb` | 42 | 0.00% |
| `parseSize` | 18 | 0.00% |
| `write (sysdep-cancel)` | 12 | 0.00% |
| `write (write.c)` | 6 | 0.00% |

The Talma symbol rows have `???` source locations because this generated binary has no debug line mapping for those symbols. The C control has debug source lines. Function attribution therefore uses binary symbols; source-line attribution exists only where debug line information maps to generated code.

## Peak RSS and allocation interposer
Peak RSS uses a separate `os.fork`/`os.wait4` pass and reports `ru_maxrss` in KiB at size 1600000. It includes loader and runtime and has no phase attribution.

| implementation | peak RSS (KiB) |
|---|---:|
| talma | 107300 |
| c0 | 107560 |
| c2 | 107728 |
| rust | 107984 |

Interposer command: `env LD_PRELOAD=/tmp/talma-json-filter-profile-89taz5ah/malloc_interposer.so /tmp/talma-json-filter-profile-89taz5ah/json_filter_talma 1600000`. Exit code `0`; wall 0.098039150 s; stdout `cmp` rc=0; stdout sha256 `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.

| malloc count | free count | live count | requested bytes |
|---:|---:|---:|---:|
| 2 | 2 | 0 | 204800128 |

The interposer sees only libc malloc/free. It cannot attribute allocation sites, see overreads, or detect RC imbalance. The zero live count in this pass is not a general leak-cleanliness or memory-safety claim.

## Instrument limits
- Callgrind reports dynamic instruction counts (`Ir`) under Valgrind instrumentation, not production hardware instructions or cycles. Function-level attribution uses binary symbols; source-line attribution exists only where debug line information maps to generated code. Inlining and compiler-generated function boundaries can merge or shift attribution. Valgrind slowdown is large and bars wall-time performance claims from Callgrind runs. Callgrind does not model full cache hierarchy or branch prediction by default and cannot see RC imbalance.
- Wall time includes process startup and cannot separate generation, parsing, and output phases. `perf stat :u` excludes kernel time and includes loader startup. RSS has no phase attribution. The interposer is libc-only and cannot see overreads or RC imbalance.
- The denied `perf record` probe leaves no sampling data. Callgrind provides symbol attribution within the limits above. No general memory-safety or leak-cleanliness claim is made.

## Derived findings
These findings are arithmetic over the measured tables above; they are not causal phase measurements.

| size | Talma/C-O2 median ratio | Talma/Rust median ratio | Talma/C-O0 median ratio |
|---:|---:|---:|---:|
| 100000 | 1.313942x | 1.732713x | 0.425484x |
| 400000 | 1.354085x | 1.822881x | 0.404950x |
| 1600000 | 1.374476x | 1.917785x | 0.398362x |

For source-symbol grouping, generation contains `genGo`, `appStr`, `appNum`, `digGo`, and `revRange`; parse/filter contains `jExpect`, `jNumGo`, `jStrGo`, `jHex4`, `jRec`, `jArrayGo`, and `jb`. The append and digit helpers also serve the small output path, so these groups are explicit symbol groupings, not wall-clock phase attribution.

| size | generation Ir | generation % | parse/filter Ir | parse/filter % | other Ir | other % |
|---:|---:|---:|---:|---:|---:|---:|
| 100000 | 81379792 | 50.084766% | 80957122 | 49.824636% | 147208 | 0.090598% |
| 400000 | 332912339 | 50.348108% | 328161615 | 49.629630% | 147202 | 0.022262% |
| 1600000 | 1347442369 | 50.421266% | 1324779554 | 49.573224% | 147235 | 0.005510% |

At size 1600000, `jExpect` has the largest named-symbol share (19.52%), followed by `appStr` (16.88%), `digGo` (13.41%), and `jNumGo` (13.29%). These are measured `Ir` shares under Callgrind, not production cycle shares.

## Hypotheses
H1: literal expectation matching in `jExpect`/`jRec` is a parse/filter cost driver. Test: in a separate bounded increment, change only that path and compare matched `json_filter` medians and symbol `Ir` at all three sizes. Falsifier: no matched median reduction, an output-parity failure, or a deterministic Callgrind `Ir` engine regression.
H2: digit and append helpers in `digGo`/`appNum`/`revRange` are a generation cost driver. Test: in a separate bounded increment, change only that path and compare matched medians and symbol `Ir`. Falsifier: the generation group does not decrease reproducibly, output parity fails, or a deterministic Callgrind `Ir` engine regression.
H1 status: closed as tested for K47; the result is recorded below. H2 status:
open/unproven for `appStr`/`digGo` after the bounded K49 reverse-range
base-offset mechanism refutation, and H2's hypothesis and falsifier remain
unchanged. The boolean-fold experiment stays refuted. The measurements above do
not assign wall time to those phases. The AST-level static-bytes scratch and
refinement results are recorded below; they do not settle either hypothesis or
authorize implementation.

## H1 bounded attempt result

### Scratch evidence and conditions

The bounded attempt used the retained scratch evidence at
`/tmp/tw3-h1-evidence.Zq7Kj2`: `COMMANDS.md`, `results.tsv`, raw
`parent.md` / `v16.md` / `vstate.md` / `v4.md` / `vfallback.md` / `vi32.md`,
logs, `parity.log`, Callgrind files/annotations/`callgrind.log`,
`interleaved-parent-v16.md`, and `interleaved-conditions.log`. This is an
ephemeral scratch path. The record uses the numbers, commands, conditions, and
instrument limits recorded here; the scratch path does not need to remain live.

Each variant used a scratch copy of `current/` with K47-only source changes and
the parent-seed compiler per `COMMANDS.md`.

| variant | K47-only change |
|---|---|
| `v16` | 16-lane K47 unroll; block counts and back-edge stride are 16. |
| `vstate` | Carried derived pointers `i+k`, `lit+k`, and `p+(i+k)` through the loop and updated them on the back edge. |
| `v4` | 4-lane K47 unroll; block counts and back-edge stride are 4. |
| `vfallback` | Generic-emission fallback with the K47 recognizer result replaced by `0`. |
| `vi32` | K47 literal/input loads used `uload8.i32`; literal zero used `iconst.i32`. |

With `EVIDENCE=/tmp/tw3-h1-evidence.Zq7Kj2`, `VARIANT` set to each tested name,
and `ASM` set to the release assembler, the command pattern was:

```sh
"$EVIDENCE/parent-compiler" -I "$EVIDENCE/VARIANT/lib" -I stdlib/lib -I collections/lib -I arcs/prereqs/lib current/src/compiler.talma > "$EVIDENCE/VARIANT-compiler.clif"
"$ASM" "$EVIDENCE/VARIANT-compiler.clif" "$EVIDENCE/VARIANT-compiler.o"
cc -o "$EVIDENCE/VARIANT-compiler" "$EVIDENCE/VARIANT-compiler.o"
bash benchmarks/workloads/run.sh --seed "$EVIDENCE/VARIANT-compiler.clif" --workload json_filter --out "$EVIDENCE/VARIANT.md"
```

Runner conditions were hakim-linux, AMD Ryzen 9 9950X3D 16-Core Processor,
32 cores, Linux 7.3.8-378.current, Solus 4.9 Serenity, gcc 15.2.1, rustc 1.99.1,
and Python 3.14.11. Each runner used one warm-up and N=9 timed trials, a quiet
check at start, and `time.perf_counter` around the process lifecycle with a
blocking wait. Run `RLIMIT_AS` was 32 GB (`32000000000` bytes); compile
`RLIMIT_AS` was 4 GB (`4000000000` bytes); process caps were 60 s CPU and wall.

Before timing, raw stdout was captured and compared with `cmp`. Talma versus
C-O0, C-O2, and Rust returned `cmp=0` at 100000, 400000, and 1600000; parent
versus each variant also returned `cmp=0` at all three sizes. `parity.log`
ends with `PARITY_ALL parent-and-variants cmp=0`.

`interleaved-conditions.log` is the raw source for the interleaved diagnostic
control's post-run load, CPU scaling, and frequency conditions. The recorded
numbers and conditions are used in this document.

### Runner wall medians

Times are seconds. Median and population variance use the nine timed trials
after one warm-up. Values and parity are from `results.tsv`, derived from the
raw runner records. These are runner measurements with C/Rust peers, not final
tier acceptance records. For variant rows, parity includes parent-vs-variant
stdout; for parent rows, parity is Talma versus the C/Rust peers.

| size | variant | median (s) | population variance (s^2) | parity |
|---:|---|---:|---:|---|
| 100000 | parent | 0.006362 | 9.129e-08 | `cmp=0` |
| 100000 | `v16` | 0.006456 | 2.658e-08 | `cmp=0` |
| 100000 | `vstate` | 0.006819 | 3.664e-08 | `cmp=0` |
| 100000 | `v4` | 0.006831 | 2.444e-08 | `cmp=0` |
| 100000 | `vfallback` | 0.007775 | 1.632e-07 | `cmp=0` |
| 100000 | `vi32` | 0.006702 | 2.252e-08 | `cmp=0` |
| 400000 | parent | 0.024751 | 6.411e-08 | `cmp=0` |
| 400000 | `v16` | 0.024764 | 6.958e-08 | `cmp=0` |
| 400000 | `vstate` | 0.024585 | 5.060e-08 | `cmp=0` |
| 400000 | `v4` | 0.026348 | 2.536e-07 | `cmp=0` |
| 400000 | `vfallback` | 0.029929 | 8.028e-07 | `cmp=0` |
| 400000 | `vi32` | 0.024492 | 2.383e-07 | `cmp=0` |
| 1600000 | parent | 0.097703 | 2.942e-07 | `cmp=0` |
| 1600000 | `v16` | 0.096978 | 1.217e-06 | `cmp=0` |
| 1600000 | `vstate` | 0.098392 | 5.197e-07 | `cmp=0` |
| 1600000 | `v4` | 0.102791 | 1.121e-06 | `cmp=0` |
| 1600000 | `vfallback` | 0.116083 | 9.733e-07 | `cmp=0` |
| 1600000 | `vi32` | 0.097756 | 1.087e-06 | `cmp=0` |

### Callgrind parent and v16

Parent and `v16` each ran once under Valgrind at 100000, 400000, and 1600000
with a 120 s wall cap and `RLIMIT_AS=32000000000` bytes, matching the profile
record's Callgrind cap. The table copies `PROGRAM TOTALS`, `jExpect`, and `jRec`
from the retained annotations and `callgrind.log`.

| size | implementation | total `Ir` | `jExpect` `Ir` | `jRec` `Ir` | parity |
|---:|---|---:|---:|---:|---|
| 100000 | parent | 162,483,763 | 32,600,016 | 12,509,200 | `cmp=0` |
| 100000 | `v16` | 161,683,759 | 31,800,016 | 12,509,200 | `cmp=0` |
| 400000 | parent | 661,220,797 | 130,400,016 | 50,036,800 | `cmp=0` |
| 400000 | `v16` | 658,020,793 | 127,200,016 | 50,036,800 | `cmp=0` |
| 1600000 | parent | 2,672,368,799 | 521,600,016 | 200,147,200 | `cmp=0` |
| 1600000 | `v16` | 2,659,568,809 | 508,800,016 | 200,147,200 | `cmp=0` |

Relative to parent, `v16` decreases `jExpect` by 800,000 / 3,200,000 /
12,800,000 `Ir` at 100000 / 400000 / 1600000; `jRec` is unchanged at each size.
Callgrind stdout parity is `cmp=0` at each size. Dynamic `Ir` under Valgrind
instrumentation includes process startup and is not production hardware cycles;
Callgrind wall time is instrumentation overhead, not a production performance
trial.

### Falsifier result

Falsifier result: `v16` lowers `jExpect` `Ir` at every size but shows no
consistent three-size wall-median improvement: 1.48% higher at 100000, 0.05%
higher at 400000, and 0.74% lower at 1600000 within trial spread. The
interleaved diagnostic control did not use the runner's quiet-check acceptance
path and was mixed across sizes. Its post-run raw `interleaved-conditions.log`
recorded load average 1.55/1.57/1.56, CPU scaling 43%, and
`cpu0 scaling_cur_freq: 4324770` (4.324770 GHz). H1 is **closed as refuted as
tested for the bounded K47 literal-matching attempt**; this is not a claim that
every possible H1 mechanism is impossible. AST-level static-literal
specialization is a separate optimization-layer item and is not authorized by
this record.

## H2 bounded attempt result

### Scratch evidence and conditions

The bounded H2 attempt used retained scratch evidence at
`/tmp/tw3-h2.FDw5Bq`, indexed by `EVIDENCE-INDEX.md`: `h2-candidate.patch`,
`clif_A_candidate2.clif`, `clif_B_candidate2.clif`, `clif_C_candidate2.clif`,
`tw3-h2-compiler.md`, `tw3-h2-workloads-parent.md`,
`tw3-h2-workloads-child.md`, Callgrind files/annotations/JSON, and candidate gate
logs. This is ephemeral scratch. The record below uses the retained numbers,
conditions, commands, and instrument limits; no new measurement is added by this
record.

The chosen mechanism was K49 reverse-range base-offset emission using signed
constant memory offsets `aI+k`/`aJ-k` while preserving the index recurrence,
comparisons, load/store order, and fallback dispatch. The digit path was
untouched because parent CLIF already uses `qV=p+i` with constant store offsets.
At size 1600000, `revRange` is 4.74% of total `Ir`, `appStr` is 16.88%, and
`digGo` is 13.41%. The retained parent and child assembly records have identical
instruction counts. `appStr` and `digGo` were not tested.
Scope was `current/lib/cmp/emit.talma` K49 reverse-range only plus the candidate
seed; `h2-candidate.patch` is the exact source diff.

The compiler and workload records use hakim-linux, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Linux 7.3.8-378.current, Solus 4.9 Serenity,
gcc 15.2.1, rustc 1.99.1, and Python 3.14.11. Both require a quiet-host check
(no process above 5% CPU), one warm-up, and N=9 timed trials. The compiler record
uses 4 GB compiler `RLIMIT_AS` (`4000000000` bytes; `ulimit -v 4000000`) and
60 s per-process CPU and wall caps. The workload records use 32 GB `RLIMIT_AS`
(`32000000000` bytes) for benchmark runs and 4 GB `RLIMIT_AS`
(`4000000000` bytes) for compilation, with 60 s per-process CPU and wall caps.
Wall timing uses
`python3 time.perf_counter` around a blocking `Popen` wait with a 60 s watchdog
kill and no timeout polling. The compiler record's host load average is
`1.60 1.62 1.54 2/4707 625`, CPU frequency is `5368.621 MHz`, and its
empty-process floor is `0.000870 s` (best of 9). The workload records' corresponding
floors are `0.000550 s` (parent) and `0.000542 s` (child), best of 9.

Peak RSS used a separate `os.fork`/`os.wait4` pass with `ru_maxrss`; the compiler
allocation pass used an `LD_PRELOAD` malloc/free interposer. Workload peers used
C `-O0`/`-O2` and Rust `-O`, with raw stdout compared using `cmp` before timing.

### Candidate fixed point and parity

The candidate fixed point was
`clif_A_candidate2.clif == clif_B_candidate2.clif == clif_C_candidate2.clif`,
byte-identical to the candidate seed at 1,539,281 bytes, sha256
`1c401b721921498e5ffe9d5ea841bf294ed7fa81b79c45862b88e7c0c4b67ee1`. The candidate
source change is in `current/lib/cmp/emit.talma`. The candidate `json_filter` CLIF
changed from parent 38,712 bytes, sha256
`5e6aa03b805c7884882969ca710857b8b62ba6421bfe7c06a51236189570f7d5`, to candidate
38,446 bytes, sha256
`946d82d052469bbe18a057c90c6d4b9e6767dd2eaebbf2132ada74104e87efb2`.

The retained `bash benchmarks/workloads/run.sh --check` passed with
Talma/C-O0/C-O2/Rust output byte-equal for all five workloads at all three sizes.
Callgrind
stdout matched normal stdout for `json_filter` at 100000, 400000, and 1600000;
`callgrind-run.log` records `stdout_equal: true` for parent and child at each size.

### Immediate-parent compiler record

| metric | parent | child |
|---|---:|---:|
| self-compile median wall time (s) | 0.212439 | 0.212465 |
| self-compile peak RSS (KiB) | 128236 | 128288 |
| malloc/free/live/requested bytes | 2828225/35879/2792346/100658600 | 2834276/35912/2798364/100848816 |

Delta (child-parent) is +0.000026 s (+0.01%), so the strict child-below-parent
precondition fails.

The six scaling-summary rows from `tw3-h2-compiler.md` are:

| fixture | parent median (s) | child median (s) | delta (s) | relative |
|---|---:|---:|---:|---:|
| single M=250 | 0.005214 | 0.005336 | +0.000122 | +2.34% |
| single M=500 | 0.012636 | 0.012320 | -0.000315 | -2.50% |
| single M=1000 | 0.034508 | 0.033807 | -0.000701 | -2.03% |
| modules K=10 per=25 | 0.005135 | 0.005116 | -0.000019 | -0.37% |
| modules K=20 per=25 | 0.010577 | 0.010399 | -0.000178 | -1.68% |
| modules K=40 per=25 | 0.025961 | 0.025876 | -0.000085 | -0.33% |

### Callgrind generation counts

Parent and child `Ir` are identical at all three required sizes. The
threshold-100 annotations give the following rows; one set applies to both
implementations. The generation group is `genGo`, `appStr`, `appNum`, `digGo`,
and `revRange`, matching the existing profile grouping.

| row | 100000 `Ir` | 400000 `Ir` | 1600000 `Ir` |
|---|---:|---:|---:|
| PROGRAM TOTALS | 162,483,777 | 661,220,811 | 2,672,368,813 |
| generation group | 81,379,792 | 332,912,339 | 1,347,442,369 |
| `genGo` | 10,900,034 | 43,600,034 | 174,400,034 |
| `appStr` | 28,200,000 | 112,800,000 | 451,200,000 |
| `appNum` | 14,786,985 | 59,147,769 | 236,590,905 |
| `digGo` | 20,421,934 | 86,354,040 | 358,482,324 |
| `revRange` | 7,070,839 | 31,010,496 | 126,769,106 |

These are dynamic `Ir` counts under Valgrind Callgrind, including process
startup, not production hardware cycles. Callgrind used 32 GB `RLIMIT_AS`
(`32000000000` bytes), a 120 s wall cap, no CPU cap, and annotation threshold
100; threshold 99 annotations were retained. Callgrind wall time is
instrumentation overhead and cannot support production wall-time claims.
Function attribution uses binary symbols, and inlining or compiler-generated
function boundaries can merge or shift attribution. Callgrind does not model
full cache hierarchy or branch prediction by default.

### Explanation and wall-time limitation

The candidate did change emitted `json_filter` CLIF (size and hash above), and
the `revRange` address form changed from explicit `iadd` address values to
constant-offset loads/stores. The retained `parent-revRange.asm` and
`child2-revRange.asm` show that Cranelift had already folded the parent address
computations into x86 addressing/`lea`/`sub` instructions. The retained assembly
and Callgrind records show that, for the tested `revRange` mechanism, the
machine-code instruction count and dynamic `Ir` did not decrease.

The parent and child workload runs were separate invocations with substantial
peer-median drift. For `json_filter` at size 1600000, the recorded peer medians
were:

| peer | parent invocation (s) | child invocation (s) |
|---|---:|---:|
| C-O2 | 0.088444 | 0.071567 |
| Rust | 0.067757 | 0.051832 |

These medians support no performance claim. The lower child-invocation peer
medians are not an H2 win. For the tested K49 mechanism, the unchanged `Ir` and
failed strict self-compile decide the mechanism-level refutation. They do not
settle H2 as a whole.

### Falsifier result

Falsifier result: The chosen K49 reverse-range base-offset mechanism is refuted
as tested: generation `Ir` did not decrease at any required size
(100000, 400000, and 1600000), output parity held, and strict child-below-parent
self-compile failed. This refutes only that mechanism; H2 remains open/unproven.
The digit path was untouched, `revRange` is 4.74% of total `Ir` at 1600000,
parent and child assembly have identical instruction counts, and `appStr`
(16.88%) and `digGo` (13.41%) were not tested. The refutation does not establish
that every possible H2 mechanism is impossible.

## AST-level static-bytes call-site specialization scratch experiment

The ephemeral scratch path `/tmp/talma-tw3-static-1600` contains the report,
candidate patch, and retained artifacts. This record stands on the recorded
numbers, commands, conditions, and limits; the scratch path need not remain live.
No tracked implementation was changed by this experiment.

### Mechanism and preconditions

The scratch recognizer specializes AST/emission-level direct call sites when the
literal argument has top-level static `(bytes ...)` provenance through direct
`TAddrOf`. It requires a non-external bytes entry, first-NUL effective length, and
literal `k=0` for `jExpect`. An exact-one-occurrence guard for that literal address
across the elaborated compilation unit rejects repeated addresses and unknown `Term`
shapes. The provenance guard is syntactic and closed-world within the elaborated
compilation unit; absolute-address writes or aliases created outside the unit are
not modeled.

Accepted `appStr` sites emit direct payload stores and return `at+L`; accepted
`jExpect` sites load input bytes in order, compare against the known payload, and
return `i+L` or `-1`. Argument evaluation/fallback uses `emitCallValueGeneric`;
generic `appStr`/`jExpect` definitions remain. Rejected/unknown/indirect/repeated/
writable/external/no-NUL cases fall back.

### Counts and fallback evidence

- `json_filter`: 7/7 `appStr` and 7/7 `jExpect` sites specialized. The other four
  workloads have zero specialized sites and byte-identical CLIF.
- `tw3_fixture`: 6 direct-literal `appStr` fallbacks plus 1 indirect-source fallback;
  2 of 3 direct-literal `jExpect` sites fall back.
- Writable, backward-alias, and `externData` probes stay generic. Unique,
  `__strlit0`, temporary-String, and empty probes specialize with parity.
- Both trap probes return `139` from base and candidate.

### Fixed point and parity

The scratch fixed point is `A == B == C`; each CLIF is `1567413` bytes with sha256
`f15350ade6168fe16964ffe11834ccb94ee391d879851e2182287f02f4d441c0`. Base
self-compile equals official seed `e5a6c6c4...`; base and candidate self-compiles
equal `A`. `json_filter` native output is byte-identical at `100000`, `400000`, and
`1600000`. Largest-size native parity passes for `literal_search` (`256000000`
bytes), `dir_walk` (`16384` generated files), `expr_interp` (`8000000` groups),
`sort_map` (`3200000` elements), and `json_filter` (`1600000` records). Data
directives are byte-identical.

Memcheck with `--leak-check=full --error-exitcode=99` reports
`ERROR SUMMARY: 0 errors` and `in use at exit: 0 bytes in 0 blocks` for base and
candidate on `json_filter 100000`, `tw3_unique`, `tw3_writable`, and `tw3_unique_rc`. These runs
cover the executed fixtures only; they do not prove memory safety for unexecuted
inputs.

### Measurements

Callgrind `Ir` for `json_filter`:

| records | base Ir | candidate Ir | change |
|---:|---:|---:|---:|
| 100000 | 162,483,778 | 113,092,837 | -30.397% |
| 400000 | 661,220,812 | 463,657,171 | -29.879% |
| 1600000 | 2,672,368,814 | 1,882,114,359 | -29.571% |

The candidate has no executed `appStr`/`jExpect` symbol rows at the specialized
sites; `genGo`/`jRec` absorb attribution. `json_filter` object `.text` is
`6091 -> 6963` (`+872`); the other four workloads' `.text` is unchanged. Compiler
self-compile `Ir` is `3,513,883,058 -> 3,516,115,219` (`+0.0635%`), and compiler
`.text` is `323,271 -> 329,999` (`+6,728`).

Scratch patch `tw3-candidate.patch` has sha256
`938f2058921b1d1c71817d283c0abd8ee117ee93a0bb32d0d79d6cb39f271cf5` and 254
added lines when the `+++` header is counted (253 source additions). Only the
scratch copy `/tmp/talma-tw3-static-1600/current/lib/cmp/emit.talma` was changed.

### Instrument limits and limitations

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, or production instruction count.
No wall or RSS claim is made; wall was not measured on the loaded host.

High-byte byte-list probe limitation: the existing CLIF writer emitted non-UTF-8
data, so the high-byte probe could not be assembled; no high-byte runtime claim is
made. No `perf` or CI claim is made.

### Falsifier and status

Falsifier result: the `json_filter` `Ir` reduction falsifier did not fire for the
tested sites. The code-size-reduction claim fires (`json_filter` `.text` +872),
while self-compile `Ir` and `.text` regress. The result is approved as a scratch
experiment and is not promoted. Refinement is required before any T-W3 tier:
reduce/remove self-compile overhead, resolve or bound the high-byte limitation,
and strengthen provenance/trap/RC arms. T-W3 remains `not met`; no goal-target
label change, no performance/wall claim, and no implementation is authorized.

## Static-bytes refinement scratch experiment

The approved refinement scratch report is retained at
`/home/hakim/Projects/talma-public-artifacts-2026-12-29/talma-tw3-static-refine-1625/REPORT.md`,
with the predeclared hypothesis and baseline annotation in `NOTE.md`. The report
records scratch work in `/tmp/talma-tw3-static-refine-1625` against charter base
`c1a13df156b4f5a850e46ce2b8a2b28e6db2e304`. No tracked file was changed by that
scratch run. This record copies the retained numbers, conditions, commands, and
limits and claims no new run. It adds no ledger row and no tag request. Compiler
source and `current/frozen.clif` remain byte-identical to the parent, so the
docs-only tier rule applies.

### Hypothesis, variants, and fixed point

The hypothesis was labeled before variant code was written: the prior
candidate's compiler self-compile cost (`Ir` 3,513,883,058 -> 3,516,115,219,
+2,232,161, +0.0635%; compiler `.text` 323,271 -> 329,999, +6,728) comes from
per-call recognition overhead (`staticCallSpec`/`staticNameKind`/`cstrLen` and
whole-unit address-count walks on non-literal sites) and/or specialization of
static literal call sites inside the compiler source inflating compiler code. A
cheaper guard and/or bounded specialization scope could remove or reduce the
self-compile regression while retaining the `json_filter` Callgrind `Ir` gain
(162,483,778 -> 113,092,837 at 100000; 661,220,812 -> 463,657,171 at 400000;
2,672,368,814 -> 1,882,114,359 at 1600000). The falsifier was no trigger on real
`appStr`/`jExpect` sites, no retained `json_filter` `Ir` reduction, a remaining
self-compile `Ir`/`.text` regression, a parity/fixed-point/memcheck/trap/provenance
failure, or an improvement only in cold code.

The prior candidate source is preserved as `variants/v1/emit.prior.talma`. The
three incremental variants were:

- V1: check the argument count and pattern-match the literal as `TAddrOf` before
  call-name and function-body recognition (`variants/v1/v1-incremental.patch`,
  sha256 `b8b683a445f4130e2fbce96963a0e8599f1eeab879066070a12150cb38d30775`;
  full patch sha256 `9dfbe4143c83fe27615cb65764b1a4a17b929a69fc919fc525ab453b2092306e`).
- V2: replace the two repeated `cstrLen` calls in `staticNameKind` with the
  constant lengths 6 and 7 (`variants/v2/v2-incremental.patch`, sha256
  `3924539d7fcd7b2e6dd6ab90b3fa0c92479cb99df6071a6a51ae05d6d8d8f183`;
  full patch sha256 `4878f0bdc5ea67de5a3822c96eb4f8834533d72edaacc00e704ef01b9d252dd1`).
- V3: build on V2 and add an early `tagOf`/`tagTAddrOf` guard before name
  recognition (`variants/v3/v3-incremental.patch`, sha256
  `84591017fd6718682dfcdd5520c5119f14bd28288d5100cfe614bd16d89c7466`;
  full patch sha256 `744f393397ebcc2e00a6934ff7744ef1a983b9817e8766f6ca1cf18b98783394`).

Each prior/V1/V2/V3 bootstrap reached `A=B=C`. The fixed-point CLIF hashes are:

| Implementation | CLIF bytes | sha256 |
|---|---:|---|
| prior | 1,567,413 | `f15350ade6168fe16964ffe11834ccb94ee391d879851e2182287f02f4d441c0` |
| V1 | 1,568,199 | `36f17fdef84cdc4b27bcca18f4cb2f3a342f3865afa30ff705242b0841118382` |
| V2 | 1,567,281 | `a630a95b9d9214ee8155b0bf5c8aea0c1396f3d5c3a6769436f8b0f84dd17788` |
| V3 | 1,567,877 | `ec5b7de98e7ccd6e159549ceaf8c1d01bcc69125fcf3f866163b0afb3c32b369` |

The base self-compilation equals the official seed, 1,535,983 bytes with sha256
`e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`. The
normalized own-source self-compilation outputs also match these `A=B=C` files.

### Measurement conditions and commands

Measurements use Valgrind 3.28.1 Callgrind and guest `Ir`, including process
startup. They are not wall-time, cache, or RSS measurements. Compile commands
used a 4,000,000,000-byte address-space cap and a 60-second cap. The normalized
Callgrind commands used a 32,000,000,000-byte address-space cap and a
120-second cap. The host was not established to be quiet, so no wall-time claim
is made.

For the normalized workload and self-compile comparisons, each executable was
copied to one common pathname before its run. This controls pathname-dependent
startup differences. Repeated base and V2 runs at the same pathname produced
identical totals. Raw logs and annotations are under `normalized-json/results`,
`normalized-self-own/results`, and `normalized-self/results`.

Two self-compile views are reported because they answer different questions:

1. Own-source self-compile: each compiler reads its own source/include root.
   This checks the actual fixed point and includes the source growth of the
   recognizer.
2. Controlled-input self-compile: every compiler reads the same V3
   source/include root and emits the same V3 CLIF. This isolates compiler
   execution overhead on one input.

The pre-variant fresh profile used the then-current scratch include root and
measured base 3,513,946,181 `Ir` and prior 3,516,178,356 `Ir`, a delta of
+2,232,175. Both emitted the same 1,567,413-byte CLIF with sha256
`f15350ade6168fe16964ffe11834ccb94ee391d879851e2182287f02f4d441c0`; compiler
`.text` was 323,271 versus 329,999 bytes. The later normalized tables use
explicitly labeled own-source or controlled inputs and common pathnames, so
their totals are not interchangeable with that raw profile or with the raw
`json_filter` `Ir` totals in the preceding static-bytes section.

Set `S=/tmp/talma-tw3-static-refine-1625` and run from
`/home/hakim/Projects/talma-public`. The fixed-point check was:

```sh
cmp "$S/bootstrap/prior/base/self.clif" "$S/bootstrap/prior/official-seed.clif"
for v in prior v1 v2 v3; do
  if [ "$v" = prior ]; then d="$S/bootstrap/prior"; else d="$S/variants/$v"; fi
  cmp "$d/A/compiler.clif" "$d/B/compiler.clif"
  cmp "$d/B/compiler.clif" "$d/C/compiler.clif"
done
```

The normalized `json_filter` runs used the same pathname for each
implementation. The executable paths were
`artifacts/workloads/json_filter/base`, `artifacts/workloads/json_filter/C`, and
`variants/v1/workloads/json_filter/C`, `variants/v2/workloads/json_filter/C`,
`variants/v3/workloads/json_filter/C` under `$S`, for labels `base`, `prior`,
`v1`, `v2`, and `v3`. The command form was:

```sh
cp <implementation-executable> "$S/normalized-json/run/json_filter"
(ulimit -v 31250000; timeout 120 valgrind --tool=callgrind \
  --callgrind-out-file="$S/normalized-json/results/<label>-<n>.callgrind" --quiet \
  "$S/normalized-json/run/json_filter" <n> \
  > "$S/normalized-json/results/<label>-<n>.out")
callgrind_annotate --threshold=100 \
  "$S/normalized-json/results/<label>-<n>.callgrind" \
  > "$S/normalized-json/results/<label>-<n>.annotate"
```

Here `<n>` was 100000, 400000, or 1600000, and
`<implementation-executable>` was the full path for the corresponding label.

The own-source self-compile runs used these compiler/include-root pairs: base
`bootstrap/prior/base/compiler` with the repository's `current/lib`; prior
`bootstrap/prior/A/compiler` with `$S/bootstrap/prior/lib`; and each variant's
`$S/variants/<v>/C/compiler` with `$S/variants/<v>/lib`. The command form was:

```sh
cp <compiler> "$S/normalized-self-own/run/compiler"
(ulimit -v 31250000; timeout 120 valgrind --tool=callgrind \
  --callgrind-out-file="$S/normalized-self-own/results/<label>.callgrind" --quiet \
  "$S/normalized-self-own/run/compiler" -I <own-lib> \
  -I stdlib/lib -I collections/lib -I arcs/prereqs/lib \
  "$S/current/src/compiler.talma" > "$S/normalized-self-own/results/<label>.clif")
```

The controlled-input form substituted `-I "$S/variants/v3/lib"` and wrote
under `normalized-self/results`. Workload builds used the compiler followed by
`assembler/target/release/talma_assembler <clif> <object>` and
`cc -o <executable> <object>`. Native peer builds used `gcc -O0`, `gcc -O2`,
and `rustc -O`; each peer received the input argument listed in the workload
table.

The baseline annotation runs recorded in `NOTE.md` used the same Callgrind
form on `$S/artifacts/base/compiler` and `$S/artifacts/C/compiler` with
`-I "$S/current/lib"` and the other three include roots, writing
`base.callgrind`/`base.clif` and `C.callgrind`/`C.clif` under
`$S/artifacts/callgrind/self/refine/`.

A representative memcheck command was:

```sh
(ulimit -v 31250000; timeout 180 valgrind --tool=memcheck \
  --leak-check=full --show-leak-kinds=definite \
  --errors-for-leak-kinds=definite --error-exitcode=99 \
  --log-file="$S/memcheck/json/base-100000.log" \
  "$S/artifacts/workloads/json_filter/base" 100000 \
  > "$S/memcheck/json/base-100000.out")
```

The other memcheck runs substituted the implementation executable and output
paths under `memcheck/`. The fixture matrix is retained in
`fixtures/run_matrix.sh` and `fixtures/matrix.log`; additional shape probes and
their outputs are under `fixtures/tw3_shape_*`. Full Callgrind, annotation,
memcheck, peer, and native-output logs are under the corresponding scratch
subdirectories.

### Self-compile measurements

| Implementation | Own-source `Ir` | Delta from base | Controlled-input `Ir` | Delta from base | Compiler `.text` | `.text` delta |
|---|---:|---:|---:|---:|---:|---:|
| base | 3,433,746,472 | 0 | 3,514,801,637 | 0 | 323,271 | 0 |
| prior | 3,516,189,425 | +82,442,953 | 3,517,033,193 | +2,231,556 | 329,999 | +6,728 |
| V1 | 3,516,273,709 | +82,527,237 | 3,515,696,100 | +894,463 | 330,207 | +6,936 |
| V2 | 3,515,174,435 | +81,427,963 | 3,516,226,048 | +1,424,411 | 329,943 | +6,672 |
| V3 | 3,515,620,908 | +81,874,436 | 3,515,620,908 | +819,271 | 330,095 | +6,824 |

The controlled-input runs emitted the same V3 CLIF hash
`ec5b7de98e7ccd6e159549ceaf8c1d01bcc69125fcf3f866163b0afb3c32b369` for base,
prior, V1, V2, and V3. Thus the controlled totals compare compiler execution on
one input rather than different emitted source.

The fresh baseline annotation recorded these selected rows:

| symbol | base `Ir` | prior candidate `Ir` | delta |
|---|---:|---:|---:|
| `cstrLenGo` | 314,940,932 | 315,555,713 | +614,781 |
| `cstrLen` | 43,141,266 | 43,244,964 | +103,698 |
| `sliceEq` | 149,537,494 | 149,573,642 | +36,148 |
| `staticNameKind` | 0 | 296,280 | +296,280 |
| `staticSuffix` | 0 | 240,584 | +240,584 |
| `staticCallKind` | 0 | 207,396 | +207,396 |
| `staticCallSpec` | 0 | 170,361 | +170,361 |
| `emitCallValue` | 753,748 | 294,112 | -459,636 |
| `emitCallValue'2` | 234,634 | 91,052 | -143,582 |
| `emitCallValueGeneric` | 0 | 753,748 | +753,748 |
| `emitCallValueGeneric'2` | 0 | 234,634 | +234,634 |
| `TCallNp`, `TCallNl`, `TCallArgs`, `TCallN` (each) | 2,424,156 / 2,424,156 / 2,648,004 / 2,657,208 | 2,468,598 / 2,468,598 / 2,692,446 / 2,701,650 | +44,442 each |

The initial annotation profile showed `staticNameKind`, `staticSuffix`,
`staticCallKind`, and `staticCallSpec` execution in the prior candidate, with
no `staticAddrCount`, `staticAddrData`, `staticNulLen`, or specialized-emitter
entries. The self-compile CLIF had zero `; tw3-static-app` and zero
`; tw3-static-expect` emission lines. The normalized annotations show the same
absence of specialized/address entries for the variants. The report states
that this supports recognizer execution and helper-code growth; the partition
of the total cost among individual helpers remains a hypothesis. The 21 new
`static` helper symbols total 6,339 bytes by `nm -S`; `emitCallValueGeneric` is
854 bytes and the old `emitCallValue` is 854 bytes in base versus 385 bytes in
the candidate.

On the controlled V3 input, V2's annotation contains `staticNameKind` 207,340
`Ir`, `staticSuffix` 240,516, `staticCallKind` 207,340, and `staticCallSpec`
170,315. V1 reduces the name/suffix/call-kind rows to 18,160, 15,016, and
12,712 respectively, but its total controlled-input `Ir` remains 894,463 above
base. V3 reduces those rows to 15,016, 15,016, and 12,712, with
`staticCallSpec` 212,635; its total remains 819,271 above base. These rows do
not close the total-`Ir` or `.text` gap.

### `json_filter` Callgrind results

The following are same-path normalized Callgrind totals. Prior, V1, V2, and V3
have identical totals at each size.

| Records | Base `Ir` | Candidate `Ir` | Delta | Delta % |
|---:|---:|---:|---:|---:|
| 100,000 | 162,483,764 | 113,092,823 | -49,390,941 | -30.397% |
| 400,000 | 661,220,798 | 463,657,157 | -197,563,641 | -29.879% |
| 1,600,000 | 2,672,368,800 | 1,882,114,359 | -790,254,441 | -29.571% |

The candidate CLIF has seven `; tw3-static-app` and seven
`; tw3-static-expect` lines; base has zero of each. At 100,000 records, base
annotation rows include `jExpect` 32,600,016 `Ir` and `appStr` 28,200,000,
while the V2 annotation has no executed rows for those two symbols. The
candidate object `.text` is 6,963 bytes versus 6,091 for base, an increase of
872 bytes. Candidate CLIF sha256 is
`5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242`; the
V1/V2/V3 workload objects and executables are byte-identical to the prior
candidate's workload artifacts.

### Other workloads and output parity

The other four workload CLIF files are byte-identical between base, prior, V1,
V2, and V3. Their object `.text` sizes are unchanged:

| Workload | Largest input | Base/candidate `.text` |
|---|---|---:|
| `literal_search` | 256,000,000 bytes | 3,291 |
| `dir_walk` | 16,384 generated files | 10,296 |
| `expr_interp` | 8,000,000 groups | 3,915 |
| `sort_map` | 3,200,000 elements | 3,227 |

Native stdout matched base for prior and each variant at those largest inputs.
Native stdout also matched the C `-O0`, C `-O2`, and Rust `-O` peers for those
inputs and for `json_filter` at 100,000, 400,000, and 1,600,000 records.
Callgrind stdout matched native stdout for the normalized `json_filter` runs.

### Fixed point, traps, RC, and memcheck

The fixed-point comparisons passed for prior and every variant. The base seed
comparison passed. Native and Callgrind output parity passed for the measured
`json_filter` inputs.

Memcheck with `--leak-check=full`, `--show-leak-kinds=definite`,
`--errors-for-leak-kinds=definite`, and `--error-exitcode=99` reported
`ERROR SUMMARY: 0 errors` and `in use at exit: 0 bytes in 0 blocks` for base and
each variant on
`json_filter 100000`, `tw3_strlit`, `tw3_unique`, `tw3_unique_rc`, `tw3_empty`,
`tw3_fixture`, `tw3_writable`, `tw3_alias_back`, `tw3_shape_call`,
`tw3_shape_tuple`, `tw3_shape_branch`, `tw3_shape_repeat`, `tw3_shape_temp`,
and `tw3_shape_lambda_dead`. The `tw3_unique_rc` run covers the
temporary-String/RC arm.

The executing `tw3_shape_lambda` probe has a 24-byte closure leak in base and
in prior/V1/V2/V3; the leak is present in the base control and does not differ
between implementations. The dead-branch lambda probe is memcheck-clean and
covers the lambda/indirect-call Term shape without that fixture leak.

`tw3_trap_app` and `tw3_trap_expect` return 139 for base, prior, V1, V2, and V3.
The specialized trap sites therefore preserve the observed trap behavior in
these probes.

### Provenance and fallback probes

The marker counts and CLIF comparisons are:

| Probe | Specialized markers | Result |
|---|---|---|
| `json_filter` | app 7, expect 7 | output and memcheck parity; `.text` grows |
| `tw3_unique`, `tw3_strlit`, `tw3_empty` | app 1, expect 1 | output and memcheck parity |
| `tw3_fixture` | app 0, expect 1 | repeated-address, mutation, alias, indirect-source, and side-effect fallbacks retain output parity |
| `tw3_writable`, `tw3_alias_back`, `tw3_external` | 0 | CLIF is byte-identical to base; external link has the expected unresolved `extLit` |
| `tw3_shape_call`, `tw3_shape_tuple`, `tw3_shape_branch`, `tw3_shape_lambda`, `tw3_shape_lambda_dead`, `tw3_shape_repeat`, `tw3_shape_temp` | app 0 | CLIF is byte-identical to base; native output parity |
| `tw3_trap_app`, `tw3_trap_expect` | app 1/expect 0 and app 0/expect 1 respectively | return code 139 in base and candidates |

The shape probes cover address escape through a direct call, tuple/`getField`,
executing and dead-branch lambda/indirect-call forms, both outcomes of a
branch, repeated address occurrences, and temporary `String` arguments. The
ASCII no-NUL and `externData` probes also remain generic. The compiler's
wildcard for malformed or future Term nodes was not directly injectable through
these Talma source fixtures; that specific wildcard path remains untested.

The high-byte byte-list boundary probe could not be assembled by base or any
candidate: the assembler reports `stream did not contain valid UTF-8`. The
emitted boundary CLIF contains raw `0x80 0xff` bytes. No high-byte runtime
claim is made. Empty and embedded-NUL ASCII byte-list probes passed.

### Instrument limits and limitations

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, or production instruction
count. Function-level attribution uses binary symbols, and inlining or
compiler-generated function boundaries can merge or shift attribution. The
host was not established to be quiet, so no wall-time claim is made and no
RSS claim is made. The malformed/future Term wildcard and high-byte runtime
behavior remain untested for the reasons above. No `perf` or CI claim is made.

### Falsifier and current-gate interpretation

The main claim was that a cheaper guard or constant name lengths could retain
the workload gain while removing the self-compile and compiler-size
regressions. The falsifiers fired: the workload gain remained, but own-source
and controlled-input self-compile `Ir` remained above base, and compiler
`.text` grew for prior and every variant. No output, fixed-point, trap, or
candidate-specific memcheck divergence was observed in the reported
base/candidate comparisons. The executing lambda fixture's base leak is
recorded rather than hidden; it is not evidence of a candidate regression.
The variant budget ended after the permitted three variants, and no further
compiler variant was tried. The first acceptance divergence is self-compile
`Ir`, with V2 compiler `.text` also 6,672 bytes above base.

Under the current gate, the deterministic Callgrind `Ir` engine gate applies
to controlled-input self-compile and the six fixed scaling fixtures with a
+0.10% per-row allowance (`delta * 1000 <= parent`), while wall medians,
own-source self-compile, compiler `.text` growth, source/CLIF bytes, and peak
RSS are recorded cost. This record therefore records the own-source and `.text`
growth as cost and the controlled-input Callgrind results as engine data. No
implementation is authorized; T-W3 remains `not met`. V2 has the lowest
own-source self-compile `Ir` and the smallest compiler `.text` among the three
variants, and V3 has the lowest controlled-input delta among them. V2 and V3
are candidates for a later bounded T-W3 tier.

## Falsifier
A parity mismatch, non-quiet host, missing required instrument output, unreadable Callgrind annotation, unreproducible repeated counts, or an inconsistent measurement falsifies the affected profile claim. For the next-decision recommendation, a later T-W3 attempt targeting a named hotspot fails its claim if a bounded change does not reduce matched `json_filter` medians, fails output parity, or fails the deterministic Callgrind `Ir` engine check in its own bounded increment.

## Concrete next decision
Keep T-W3 `not met`. H1 is closed as tested for K47; the bounded K47
literal-matching attempt is refuted. H2 remains open/unproven for `appStr`/`digGo`
after the K49 `revRange` mechanism refutation. The boolean-fold experiment stays
refuted. The AST-level static-bytes call-site specialization scratch experiment
and the bounded static-bytes refinement scratch experiment are historical records
above. The landed V3 static-bytes tier with byte-list high-byte data rejection and
non-ASCII string literal support has a bounded current-tier parent/child
Callgrind measurement below; T-W3 remains `not met`
because the recorded workload session trails both peers. This record marks no
target met. No timing threshold or CI timing assertion is added.

The original H2 candidate test and falsifier wording below is retained as the
open H2 hypothesis/test; it does not itself authorize an implementation.

1. Generation digit/append path: reduce the `digGo`/`appNum`/`revRange` path. Expected cost is one bounded function-level change plus one immediate-parent measurement, with the wall effect unknown until measured. Precondition: output parity at 100000, 400000, and 1600000, a passing deterministic Callgrind `Ir` engine check, and recorded own-source cost. Test: matched N=9 medians and the generation symbol group against the immediate parent. Falsifier: no reproducible generation-count or matched-median reduction, parity failure, or Callgrind `Ir` engine regression.
If H2 does not receive a separate bounded charter and matched before/after measurements, the missing evidence is a controlled phase-resolved wall measurement and a reproducible hotspot-count change; this profile does not authorize an implementation or mark T-W3 met.

## Current-tier static-bytes V3 parent/child Callgrind record

This is the bounded current-tier measurement for the V3 static-bytes tier with
byte-list high-byte data rejection and non-ASCII string literal support. It is
a new measurement under the deterministic Callgrind `Ir` conditions; the
historical scratch records above are unchanged.

### Conditions and build

Measured on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Solus 4.9 Serenity), Valgrind 3.28.1,
`callgrind_annotate` 3.28.1, load average `0.88 0.99 0.87 1/4618 2846` at
session start. The session ran from `2026-12-29T08:58:20+01:00` to
`2026-12-29T08:58:33+01:00`. The host was not used for a wall-time claim.

The parent compiler was built from the materialized
`tier/compiler-gate-ir` parent seed `/tmp/tw3-parent/current/frozen.clif`
(1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`);
the child compiler was built from `current/frozen.clif` (1569191 bytes, sha256
`18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`). Both
compilations of `benchmarks/workloads/json_filter/json_filter.talma` used the
child stdlib root `stdlib/lib`. The commands were:

```sh
S=/tmp/tw3-json-callgrind
ASM=assembler/target/release/talma_assembler
"$ASM" /tmp/tw3-parent/current/frozen.clif "$S/parent/compiler.o"
cc -o "$S/parent/compiler" "$S/parent/compiler.o"
"$ASM" current/frozen.clif "$S/child/compiler.o"
cc -o "$S/child/compiler" "$S/child/compiler.o"
"$S/parent/compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/parent/json_filter.clif"
"$S/child/compiler" -I stdlib/lib benchmarks/workloads/json_filter/json_filter.talma > "$S/child/json_filter.clif"
for side in parent child; do
  "$ASM" "$S/$side/json_filter.clif" "$S/$side/json_filter.o"
  cc -o "$S/$side/json_filter" "$S/$side/json_filter.o"
done
```

The parent `json_filter` CLIF is 38712 bytes with sha256
`5e6aa03b805c7884882969ca710857b8b62ba6421bfe7c06a51236189570f7d5` and has
0 `; tw3-static-app` and 0 `; tw3-static-expect` markers. The child CLIF is
49969 bytes with sha256
`5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242` and has 7
`; tw3-static-app` and 7 `; tw3-static-expect` markers.

### Output parity and normalized Callgrind runs

Native stdout was captured for parent and child at 100000, 400000, and 1600000
records and compared byte-for-byte (`cmp` exit 0). For each implementation and
size, the executable was copied to the one normalized pathname
`$S/run/json_filter` before the run. Each Callgrind run used
`ulimit -v 31250000` (32000000000 bytes) and a 120 s wall cap:

```sh
cp -f "$S/$side/json_filter" "$S/run/json_filter"
( ulimit -v 31250000; timeout 120 valgrind --tool=callgrind \
  --callgrind-out-file="$S/$side/callgrind-$n.out" --quiet \
  "$S/run/json_filter" "$n" > "$S/$side/cg-$n.out" 2> "$S/$side/cg-$n.err" )
callgrind_annotate --threshold=100 "$S/$side/callgrind-$n.out"
```

Callgrind stdout matched native stdout byte-for-byte for both parent and child
at every size, and parent and child stdout were byte-identical. Output hashes:
100000 records, 10 bytes, sha256
`e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8`; 400000
records, 12 bytes, sha256
`d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77`; 1600000
records, 13 bytes, sha256
`cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e`.

| records | parent total `Ir` | child total `Ir` | delta `Ir` | delta % | parent output sha256 | child output sha256 |
|---:|---:|---:|---:|---:|---|---|
| 100000 | 162483773 | 113092832 | -49390941 | -30.3975% | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` | `e972bfdee5f1a25464f4055a767079ffedae11bcc088e356a867515f795e6ae8` |
| 400000 | 661220807 | 463657166 | -197563641 | -29.8786% | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` | `d68c8c978efcb13d03196714505df7cb73a7817d28bcdd50579ca47866425a77` |
| 1600000 | 2672368795 | 1882114354 | -790254441 | -29.5713% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |

The prior V3 report expected roughly 30% `json_filter` `Ir` reduction; the new
measured reduction is -29.5713% to -30.3975% across the three sizes. The
measured `json_filter` workload session in `BENCHMARKS.md` records 0.073063 s
at 1600000 records and trails both C-O2 (1.03x) and Rust (1.46x), so T-W3
remains `not met`.

### Instrument limits

Callgrind measures guest `Ir` including process startup and instrumentation
overhead, not wall time, cycles, cache behavior, or production instruction
count. Each workload executable was copied to one normalized pathname before
its runs; the result does not measure pathname-dependent startup differences.
Memcheck results and native parity cover the executed inputs and fixtures only.
No wall-time, RSS, or CI timing assertion is made by this record.
