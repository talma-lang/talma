# talma_r5 results: measured map and set alternatives and T18 reuse re-probe

Measurement and probe record for `talma_r5/PROPOSAL.md` and the `talma_r5` row of `talma_prereqs/ARC-PROPOSAL.md` §8.2. Compiler source and frozen seed are byte-identical to `talma_r4`. No compiler pass changed. Proxy workloads are prerequisite structure measurements, not phase-2 tool benchmarks and make no performance claim for `bdu` or `bjq`.

## At a glance

- Full quiet-machine protocol completed on `Linux 7.3.8-378.current x86_64` (AMD Ryzen 9 9950X3D, 32 logical CPUs, Solus 4.9 Serenity) with optimized seed-derived compiler, `N = 9`, 4 GB/60 s compile caps and 32 GB/60 s run caps; timing used bash `EPOCHREALTIME` with no Python process spawn inside the measured interval.
- Byte-for-byte `R5-CANON` equality held across AVL, B-tree, CHAMP, and control for all four workloads, all distributions, and all three sizes; no proxy corpus triggered the CHAMP fail-closed collision trap (`exit 136`).
- The committed table shows `btree_set_bench` faster than `avl_set_bench` at the largest set size in four of six set configurations (deltas below -10%): wl `1` d`0` -16.26%, wl `1` d`1` -23.74%, wl `3` d`0` -15.87%, wl `3` d`1` -15.34%. `champ_set_bench` is faster than AVL on some smaller set rows. The map rows retain AVL/B-tree mixes and CHAMP is slower in median than AVL/B-tree on the recorded map mixes.
- The pre-stated 10% margin is exceeded by B-tree set at the largest recorded size in four of six set configurations. Retaining AVL as the r5 baseline is deliberate because the pre-stated replacement trigger requires a later measurement on a named tool workload at three or more sizes, not a proxy corpus alone; the proxy margin result records where B-tree set wins and does not silently replace pinned `std/set`. No pinned `std/map`/`std/set` replacement occurs in r5; the replacement trigger remains a later named-tool measurement under this protocol where the chosen shape fails its derived bound, is slower by more than the 10% median margin at the largest size with output equality, or the T18 reuse/allocation outcome changes the cost model.
- T18 re-probe and deferred collision-bucket disposition are recorded in `talma_prereqs/MAP-SET-VERDICT.md` and `talma_r5/FREEZE_READINESS.md`; CHAMP collision-bucket code is fail-closed and not claimed.

## Host conditions and flags

```
host: Linux 7.3.8-378.current x86_64
distro: Solus 4.9 Serenity
cores: 32
cc: cc (Solus) 15.2.1 20260604
rustc: rustc 1.99.1 (58cf8f9c3 2026-10-13)
valgrind: valgrind-3.28.1
perf: perf version 7.3.9
heaptrack: absent
quiet_check: no process above 5% CPU at start
loadavg: 0.24 0.86 0.84 1/2398 261
seed: talma_r5/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compiler_source: talma_r5/src/compiler.talma size=629075 sha256=f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77
TALMA_ASM_OPT_LEVEL: speed
compile_caps: RLIMIT_AS=4000000KB timeout=60s
run_caps: RLIMIT_AS=32000000KB timeout=60s
N: 9 best-of-N; variance=population variance (sum((x-mean)^2)/N)
linker: cc (cc (Solus) 15.2.1 20260604)
compiler_cmd: assembler/target/release/talma_assembler talma_r5/frozen.clif B.o; cc -o B B.o; env TALMA_ASM_OPT_LEVEL=speed
```

## Output equality

- 39 configurations checked; canonical lines were byte-identical across shapes and control before timing. Representative lines:

```
wl=0 d=0 n=1024 R5-CANON workload=0 n=1024 dist=0 survive=922 sum=1595918 checksum=5166627021570022313
wl=0 d=0 n=16384 R5-CANON workload=0 n=16384 dist=0 survive=14746 sum=387788955 checksum=3519518935106939374
wl=0 d=0 n=262144 R5-CANON workload=0 n=262144 dist=0 survive=235930 sum=98977085262 checksum=2324456955255676961
wl=0 d=1 n=1024 R5-CANON workload=0 n=1024 dist=1 survive=922 sum=1642602 checksum=4511891081828084385
wl=0 d=1 n=16384 R5-CANON workload=0 n=16384 dist=1 survive=14746 sum=400741523 checksum=-8517948998234908038
wl=0 d=1 n=262144 R5-CANON workload=0 n=262144 dist=1 survive=235930 sum=102275761592 checksum=-1010237821526090825
...
```

## Measurement tables

Population variance is `sum((x - mean)^2) / N` over the 9 best-of-N runs. Raw rows are committed at `talma_r5/timing.tsv` (also written by `talma_r5/run.sh` under its scratch output directory). The table includes control floor, second baseline, and CHAMP mode-2 iteration runs.

| workload | dist | size | shape | mode | min (s) | median (s) | population variance |
|---|--:|--:|---|--:|--:|--:|--:|
| `0` | `0` | 1024 | `avl_map_bench` | `1` | 0.003421068 | 0.003507137 | 0.000000017553 |
| `0` | `0` | 1024 | `btree_map_bench` | `1` | 0.003221035 | 0.003276825 | 0.000000011634 |
| `0` | `0` | 1024 | `champ_map_bench` | `1` | 0.004276037 | 0.004394054 | 0.000000027556 |
| `0` | `0` | 1024 | `control_bench` | `1` | 0.001020193 | 0.001050949 | 0.000000004333 |
| `0` | `0` | 1024 | `champ_map_bench` | `2` | 0.004289865 | 0.004328012 | 0.000000001481 |
| `0` | `0` | 16384 | `avl_map_bench` | `1` | 0.058477879 | 0.059021950 | 0.000000373794 |
| `0` | `0` | 16384 | `btree_map_bench` | `1` | 0.054260015 | 0.054668188 | 0.000000085274 |
| `0` | `0` | 16384 | `champ_map_bench` | `1` | 0.079142094 | 0.079576969 | 0.000000669742 |
| `0` | `0` | 16384 | `control_bench` | `1` | 0.005171061 | 0.005316019 | 0.000000003016 |
| `0` | `0` | 16384 | `champ_map_bench` | `2` | 0.078553915 | 0.079074144 | 0.000000326246 |
| `0` | `0` | 262144 | `avl_map_bench` | `1` | 1.226777077 | 1.235140085 | 0.000028750646 |
| `0` | `0` | 262144 | `btree_map_bench` | `1` | 1.125688076 | 1.130792856 | 0.000076559670 |
| `0` | `0` | 262144 | `champ_map_bench` | `1` | 1.846059084 | 1.851799011 | 0.000047719728 |
| `0` | `0` | 262144 | `control_bench` | `1` | 0.073195934 | 0.073817968 | 0.000000299509 |
| `0` | `0` | 262144 | `champ_map_bench` | `2` | 1.840920925 | 1.848156929 | 0.000231128419 |
| `0` | `0` | 262144 | `second_baseline` | `1` | 1.222980022 | 1.232171059 | 0.000024208445 |
| `0` | `1` | 1024 | `avl_map_bench` | `1` | 0.003612041 | 0.003691912 | 0.000000029406 |
| `0` | `1` | 1024 | `btree_map_bench` | `1` | 0.003575087 | 0.003707886 | 0.000000023616 |
| `0` | `1` | 1024 | `champ_map_bench` | `1` | 0.004333973 | 0.004435062 | 0.000000021815 |
| `0` | `1` | 1024 | `control_bench` | `1` | 0.001044035 | 0.001121998 | 0.000000002509 |
| `0` | `1` | 1024 | `champ_map_bench` | `2` | 0.004290104 | 0.004436970 | 0.000000015066 |
| `0` | `1` | 16384 | `avl_map_bench` | `1` | 0.061493874 | 0.061929226 | 0.000000164272 |
| `0` | `1` | 16384 | `btree_map_bench` | `1` | 0.060112000 | 0.061638832 | 0.000000792544 |
| `0` | `1` | 16384 | `champ_map_bench` | `1` | 0.079257011 | 0.080303192 | 0.000001383562 |
| `0` | `1` | 16384 | `control_bench` | `1` | 0.005980015 | 0.006118059 | 0.000000004734 |
| `0` | `1` | 16384 | `champ_map_bench` | `2` | 0.080452919 | 0.081207037 | 0.000001785202 |
| `0` | `1` | 262144 | `avl_map_bench` | `1` | 1.224969864 | 1.231247902 | 0.000052507003 |
| `0` | `1` | 262144 | `btree_map_bench` | `1` | 1.205106020 | 1.234407902 | 0.000119221795 |
| `0` | `1` | 262144 | `champ_map_bench` | `1` | 1.836910009 | 1.880664110 | 0.000598466196 |
| `0` | `1` | 262144 | `control_bench` | `1` | 0.084935904 | 0.085556984 | 0.000000168645 |
| `0` | `1` | 262144 | `champ_map_bench` | `2` | 1.859651089 | 1.876291990 | 0.000217316903 |
| `0` | `1` | 262144 | `second_baseline` | `1` | 1.225747824 | 1.231335878 | 0.000071368952 |
| `0` | `2` | 1024 | `avl_map_bench` | `1` | 0.003598928 | 0.003648996 | 0.000000001830 |
| `0` | `2` | 1024 | `btree_map_bench` | `1` | 0.003196955 | 0.003477812 | 0.000000036769 |
| `0` | `2` | 1024 | `champ_map_bench` | `1` | 0.004257917 | 0.004331112 | 0.000000023672 |
| `0` | `2` | 1024 | `control_bench` | `1` | 0.000970125 | 0.001039028 | 0.000000001125 |
| `0` | `2` | 1024 | `champ_map_bench` | `2` | 0.004203081 | 0.004351139 | 0.000000010537 |
| `0` | `2` | 16384 | `avl_map_bench` | `1` | 0.058371067 | 0.060558081 | 0.000000610972 |
| `0` | `2` | 16384 | `btree_map_bench` | `1` | 0.057359934 | 0.058019876 | 0.000000164959 |
| `0` | `2` | 16384 | `champ_map_bench` | `1` | 0.077764034 | 0.079233170 | 0.000001170476 |
| `0` | `2` | 16384 | `control_bench` | `1` | 0.005255938 | 0.005340815 | 0.000000010125 |
| `0` | `2` | 16384 | `champ_map_bench` | `2` | 0.076942921 | 0.079148054 | 0.000000922465 |
| `0` | `2` | 262144 | `avl_map_bench` | `1` | 1.194433212 | 1.220371008 | 0.000137374178 |
| `0` | `2` | 262144 | `btree_map_bench` | `1` | 1.155984879 | 1.172358990 | 0.000043748029 |
| `0` | `2` | 262144 | `champ_map_bench` | `1` | 1.841890812 | 1.854772806 | 0.000037309967 |
| `0` | `2` | 262144 | `control_bench` | `1` | 0.073049068 | 0.073596954 | 0.000000243116 |
| `0` | `2` | 262144 | `champ_map_bench` | `2` | 1.841751099 | 1.847882032 | 0.000053984294 |
| `0` | `2` | 262144 | `second_baseline` | `1` | 1.188720226 | 1.213857174 | 0.000216759865 |
| `1` | `0` | 1024 | `avl_set_bench` | `1` | 0.004530907 | 0.004587889 | 0.000000009101 |
| `1` | `0` | 1024 | `btree_set_bench` | `1` | 0.003659010 | 0.003873110 | 0.000000013659 |
| `1` | `0` | 1024 | `champ_set_bench` | `1` | 0.003759861 | 0.003813028 | 0.000000008013 |
| `1` | `0` | 1024 | `control_bench` | `1` | 0.000828981 | 0.000852823 | 0.000000000231 |
| `1` | `0` | 1024 | `champ_set_bench` | `2` | 0.003552914 | 0.003813982 | 0.000000038975 |
| `1` | `0` | 16384 | `avl_set_bench` | `1` | 0.082636118 | 0.083323002 | 0.000000093042 |
| `1` | `0` | 16384 | `btree_set_bench` | `1` | 0.069752932 | 0.069876194 | 0.000000059427 |
| `1` | `0` | 16384 | `champ_set_bench` | `1` | 0.070744991 | 0.071000099 | 0.000001552243 |
| `1` | `0` | 16384 | `control_bench` | `1` | 0.002069950 | 0.002182961 | 0.000000005848 |
| `1` | `0` | 16384 | `champ_set_bench` | `2` | 0.070188999 | 0.070943117 | 0.000001075726 |
| `1` | `0` | 262144 | `avl_set_bench` | `1` | 1.650294781 | 1.661964178 | 0.000054939658 |
| `1` | `0` | 262144 | `btree_set_bench` | `1` | 1.376731157 | 1.391762018 | 0.000060063495 |
| `1` | `0` | 262144 | `champ_set_bench` | `1` | 1.677202940 | 1.692775965 | 0.000096935493 |
| `1` | `0` | 262144 | `control_bench` | `1` | 0.022341013 | 0.022606134 | 0.000000192130 |
| `1` | `0` | 262144 | `champ_set_bench` | `2` | 1.665477991 | 1.685130119 | 0.000120733840 |
| `1` | `0` | 262144 | `second_baseline` | `1` | 1.656715870 | 1.666349173 | 0.000015844801 |
| `1` | `1` | 1024 | `avl_set_bench` | `1` | 0.004495144 | 0.004705906 | 0.000000013554 |
| `1` | `1` | 1024 | `btree_set_bench` | `1` | 0.003581047 | 0.003695965 | 0.000000010734 |
| `1` | `1` | 1024 | `champ_set_bench` | `1` | 0.003649950 | 0.003846884 | 0.000000007315 |
| `1` | `1` | 1024 | `control_bench` | `1` | 0.000842094 | 0.000862122 | 0.000000000159 |
| `1` | `1` | 1024 | `champ_set_bench` | `2` | 0.003708124 | 0.003801823 | 0.000000003527 |
| `1` | `1` | 16384 | `avl_set_bench` | `1` | 0.083034992 | 0.084243059 | 0.000000774885 |
| `1` | `1` | 16384 | `btree_set_bench` | `1` | 0.060092926 | 0.063908100 | 0.000001632431 |
| `1` | `1` | 16384 | `champ_set_bench` | `1` | 0.070425987 | 0.071040869 | 0.000000911537 |
| `1` | `1` | 16384 | `control_bench` | `1` | 0.002114058 | 0.002298117 | 0.000000053207 |
| `1` | `1` | 16384 | `champ_set_bench` | `2` | 0.070313931 | 0.070775986 | 0.000000313027 |
| `1` | `1` | 262144 | `avl_set_bench` | `1` | 1.640548944 | 1.674131870 | 0.000166060143 |
| `1` | `1` | 262144 | `btree_set_bench` | `1` | 1.262310982 | 1.276731968 | 0.000075739909 |
| `1` | `1` | 262144 | `champ_set_bench` | `1` | 1.667983055 | 1.681815863 | 0.000183584709 |
| `1` | `1` | 262144 | `control_bench` | `1` | 0.024450064 | 0.025490046 | 0.000000539435 |
| `1` | `1` | 262144 | `champ_set_bench` | `2` | 1.672298908 | 1.693710089 | 0.000221620458 |
| `1` | `1` | 262144 | `second_baseline` | `1` | 1.636179924 | 1.674817085 | 0.000160288456 |
| `1` | `2` | 1024 | `avl_set_bench` | `1` | 0.003993034 | 0.004015923 | 0.000000020815 |
| `1` | `2` | 1024 | `btree_set_bench` | `1` | 0.003601074 | 0.003737926 | 0.000000007406 |
| `1` | `2` | 1024 | `champ_set_bench` | `1` | 0.003690004 | 0.003785133 | 0.000000012500 |
| `1` | `2` | 1024 | `control_bench` | `1` | 0.000843048 | 0.000878811 | 0.000000008727 |
| `1` | `2` | 1024 | `champ_set_bench` | `2` | 0.003679991 | 0.003717899 | 0.000000008705 |
| `1` | `2` | 16384 | `avl_set_bench` | `1` | 0.071397066 | 0.071888924 | 0.000000064039 |
| `1` | `2` | 16384 | `btree_set_bench` | `1` | 0.066044092 | 0.067383051 | 0.000000599045 |
| `1` | `2` | 16384 | `champ_set_bench` | `1` | 0.068982124 | 0.069473982 | 0.000000079199 |
| `1` | `2` | 16384 | `control_bench` | `1` | 0.002198935 | 0.002387047 | 0.000000015672 |
| `1` | `2` | 16384 | `champ_set_bench` | `2` | 0.068842888 | 0.069355965 | 0.000000140292 |
| `1` | `2` | 262144 | `avl_set_bench` | `1` | 1.415964127 | 1.429151058 | 0.000040430714 |
| `1` | `2` | 262144 | `btree_set_bench` | `1` | 1.301484823 | 1.339690924 | 0.000220212549 |
| `1` | `2` | 262144 | `champ_set_bench` | `1` | 1.546262026 | 1.559222937 | 0.000060951579 |
| `1` | `2` | 262144 | `control_bench` | `1` | 0.025586128 | 0.026525021 | 0.000000561720 |
| `1` | `2` | 262144 | `champ_set_bench` | `2` | 1.542075157 | 1.560745955 | 0.000165529106 |
| `1` | `2` | 262144 | `second_baseline` | `1` | 1.405995131 | 1.431262016 | 0.000081995708 |
| `2` | `0` | 512 | `avl_map_bench` | `1` | 0.001904011 | 0.001960993 | 0.000000002977 |
| `2` | `0` | 512 | `btree_map_bench` | `1` | 0.001797915 | 0.001893044 | 0.000000001732 |
| `2` | `0` | 512 | `champ_map_bench` | `1` | 0.002091885 | 0.002200127 | 0.000000006592 |
| `2` | `0` | 512 | `control_bench` | `1` | 0.000776052 | 0.000809908 | 0.000000001654 |
| `2` | `0` | 512 | `champ_map_bench` | `2` | 0.002146006 | 0.002208948 | 0.000000001561 |
| `2` | `0` | 8192 | `avl_map_bench` | `1` | 0.026163816 | 0.026484013 | 0.000000033167 |
| `2` | `0` | 8192 | `btree_map_bench` | `1` | 0.026015997 | 0.026320934 | 0.000000035183 |
| `2` | `0` | 8192 | `champ_map_bench` | `1` | 0.033715963 | 0.034471989 | 0.000000338704 |
| `2` | `0` | 8192 | `control_bench` | `1` | 0.001431942 | 0.001472950 | 0.000000019735 |
| `2` | `0` | 8192 | `champ_map_bench` | `2` | 0.033583879 | 0.034270048 | 0.000000185490 |
| `2` | `0` | 131072 | `avl_map_bench` | `1` | 0.524971008 | 0.528148174 | 0.000003385137 |
| `2` | `0` | 131072 | `btree_map_bench` | `1` | 0.521838903 | 0.530741930 | 0.000028791053 |
| `2` | `0` | 131072 | `champ_map_bench` | `1` | 0.740363121 | 0.746975183 | 0.000012224821 |
| `2` | `0` | 131072 | `control_bench` | `1` | 0.011759043 | 0.011811972 | 0.000000002704 |
| `2` | `0` | 131072 | `champ_map_bench` | `2` | 0.718842983 | 0.743102074 | 0.000121285587 |
| `2` | `0` | 131072 | `second_baseline` | `1` | 0.525949001 | 0.527976990 | 0.000001783603 |
| `2` | `1` | 512 | `avl_map_bench` | `1` | 0.001999140 | 0.002173901 | 0.000000010912 |
| `2` | `1` | 512 | `btree_map_bench` | `1` | 0.001894951 | 0.001998901 | 0.000000004369 |
| `2` | `1` | 512 | `champ_map_bench` | `1` | 0.002270937 | 0.002331018 | 0.000000014390 |
| `2` | `1` | 512 | `control_bench` | `1` | 0.000850916 | 0.000867128 | 0.000000002172 |
| `2` | `1` | 512 | `champ_map_bench` | `2` | 0.002206087 | 0.002313137 | 0.000000011949 |
| `2` | `1` | 8192 | `avl_map_bench` | `1` | 0.027975082 | 0.028198957 | 0.000000032544 |
| `2` | `1` | 8192 | `btree_map_bench` | `1` | 0.025768042 | 0.027987957 | 0.000000686546 |
| `2` | `1` | 8192 | `champ_map_bench` | `1` | 0.036068916 | 0.036695957 | 0.000000062663 |
| `2` | `1` | 8192 | `control_bench` | `1` | 0.002639055 | 0.002681017 | 0.000000002215 |
| `2` | `1` | 8192 | `champ_map_bench` | `2` | 0.036093950 | 0.036664009 | 0.000000371575 |
| `2` | `1` | 131072 | `avl_map_bench` | `1` | 0.556725025 | 0.558016062 | 0.000000710316 |
| `2` | `1` | 131072 | `btree_map_bench` | `1` | 0.545165062 | 0.560532093 | 0.000038249993 |
| `2` | `1` | 131072 | `champ_map_bench` | `1` | 0.796961784 | 0.800365925 | 0.000077372905 |
| `2` | `1` | 131072 | `control_bench` | `1` | 0.031111002 | 0.031270981 | 0.000000043184 |
| `2` | `1` | 131072 | `champ_map_bench` | `2` | 0.789978981 | 0.802473068 | 0.000046523774 |
| `2` | `1` | 131072 | `second_baseline` | `1` | 0.556517124 | 0.559721947 | 0.000002000933 |
| `2` | `2` | 512 | `avl_map_bench` | `1` | 0.006240129 | 0.006347179 | 0.000000043470 |
| `2` | `2` | 512 | `btree_map_bench` | `1` | 0.006403923 | 0.006470919 | 0.000000002779 |
| `2` | `2` | 512 | `champ_map_bench` | `1` | 0.007873774 | 0.008131981 | 0.000000026302 |
| `2` | `2` | 512 | `control_bench` | `1` | 0.003603935 | 0.003636837 | 0.000000013244 |
| `2` | `2` | 512 | `champ_map_bench` | `2` | 0.007824898 | 0.008246899 | 0.000000066534 |
| `2` | `2` | 8192 | `avl_map_bench` | `1` | 0.095327854 | 0.096194029 | 0.000000353346 |
| `2` | `2` | 8192 | `btree_map_bench` | `1` | 0.099792004 | 0.100611925 | 0.000000139583 |
| `2` | `2` | 8192 | `champ_map_bench` | `1` | 0.126572132 | 0.130954981 | 0.000002614390 |
| `2` | `2` | 8192 | `control_bench` | `1` | 0.046409130 | 0.046582937 | 0.000000120844 |
| `2` | `2` | 8192 | `champ_map_bench` | `2` | 0.127800226 | 0.130030870 | 0.000001766077 |
| `2` | `2` | 131072 | `avl_map_bench` | `1` | 1.673393965 | 1.681790113 | 0.000019276477 |
| `2` | `2` | 131072 | `btree_map_bench` | `1` | 1.753981829 | 1.759675026 | 0.000021063047 |
| `2` | `2` | 131072 | `champ_map_bench` | `1` | 2.359677076 | 2.374423027 | 0.000076006890 |
| `2` | `2` | 131072 | `control_bench` | `1` | 0.729103088 | 0.732522011 | 0.000007767005 |
| `2` | `2` | 131072 | `champ_map_bench` | `2` | 2.351197958 | 2.375352144 | 0.000117753276 |
| `2` | `2` | 131072 | `second_baseline` | `1` | 1.667861938 | 1.674393892 | 0.000032975644 |
| `2` | `3` | 512 | `avl_map_bench` | `1` | 0.001799822 | 0.001888037 | 0.000000001611 |
| `2` | `3` | 512 | `btree_map_bench` | `1` | 0.001722097 | 0.001847982 | 0.000000023589 |
| `2` | `3` | 512 | `champ_map_bench` | `1` | 0.002038002 | 0.002109051 | 0.000000020034 |
| `2` | `3` | 512 | `control_bench` | `1` | 0.000777960 | 0.000805140 | 0.000000001706 |
| `2` | `3` | 512 | `champ_map_bench` | `2` | 0.002071857 | 0.002126932 | 0.000000006364 |
| `2` | `3` | 8192 | `avl_map_bench` | `1` | 0.025235176 | 0.025485992 | 0.000000064396 |
| `2` | `3` | 8192 | `btree_map_bench` | `1` | 0.023643017 | 0.025226116 | 0.000000385720 |
| `2` | `3` | 8192 | `champ_map_bench` | `1` | 0.032185078 | 0.032971144 | 0.000000156128 |
| `2` | `3` | 8192 | `control_bench` | `1` | 0.001464128 | 0.001473188 | 0.000000007315 |
| `2` | `3` | 8192 | `champ_map_bench` | `2` | 0.032591105 | 0.033005953 | 0.000000081603 |
| `2` | `3` | 131072 | `avl_map_bench` | `1` | 0.496371984 | 0.512853146 | 0.000029463536 |
| `2` | `3` | 131072 | `btree_map_bench` | `1` | 0.465859175 | 0.512248039 | 0.000230013203 |
| `2` | `3` | 131072 | `champ_map_bench` | `1` | 0.701908112 | 0.705693007 | 0.000067628263 |
| `2` | `3` | 131072 | `control_bench` | `1` | 0.012140989 | 0.012399912 | 0.000000031349 |
| `2` | `3` | 131072 | `champ_map_bench` | `2` | 0.679544926 | 0.703947067 | 0.000090515483 |
| `2` | `3` | 131072 | `second_baseline` | `1` | 0.511178017 | 0.512218952 | 0.000002143249 |
| `3` | `0` | 512 | `avl_set_bench` | `1` | 0.002106905 | 0.002121925 | 0.000000005066 |
| `3` | `0` | 512 | `btree_set_bench` | `1` | 0.001811981 | 0.001915932 | 0.000000002149 |
| `3` | `0` | 512 | `champ_set_bench` | `1` | 0.002094030 | 0.002099991 | 0.000000001901 |
| `3` | `0` | 512 | `control_bench` | `1` | 0.000774860 | 0.000795126 | 0.000000000223 |
| `3` | `0` | 512 | `champ_set_bench` | `2` | 0.002072811 | 0.002104044 | 0.000000001686 |
| `3` | `0` | 8192 | `avl_set_bench` | `1` | 0.027898073 | 0.031045914 | 0.000001182083 |
| `3` | `0` | 8192 | `btree_set_bench` | `1` | 0.025614023 | 0.026189089 | 0.000000081195 |
| `3` | `0` | 8192 | `champ_set_bench` | `1` | 0.031728983 | 0.031989098 | 0.000000068119 |
| `3` | `0` | 8192 | `control_bench` | `1` | 0.001381874 | 0.001392841 | 0.000000003195 |
| `3` | `0` | 8192 | `champ_set_bench` | `2` | 0.031719923 | 0.031920910 | 0.000000016376 |
| `3` | `0` | 131072 | `avl_set_bench` | `1` | 0.618885994 | 0.624405146 | 0.000006684316 |
| `3` | `0` | 131072 | `btree_set_bench` | `1` | 0.474620104 | 0.525341034 | 0.000276931608 |
| `3` | `0` | 131072 | `champ_set_bench` | `1` | 0.675918102 | 0.697602987 | 0.000106357416 |
| `3` | `0` | 131072 | `control_bench` | `1` | 0.010977030 | 0.011018038 | 0.000000021229 |
| `3` | `0` | 131072 | `champ_set_bench` | `2` | 0.695582151 | 0.704973221 | 0.000041646532 |
| `3` | `0` | 131072 | `second_baseline` | `1` | 0.615949869 | 0.623816013 | 0.000007181608 |
| `3` | `1` | 512 | `avl_set_bench` | `1` | 0.002182961 | 0.002249002 | 0.000000011650 |
| `3` | `1` | 512 | `btree_set_bench` | `1` | 0.001953125 | 0.002015114 | 0.000000022626 |
| `3` | `1` | 512 | `champ_set_bench` | `1` | 0.002167940 | 0.002232075 | 0.000000010287 |
| `3` | `1` | 512 | `control_bench` | `1` | 0.000805855 | 0.000881910 | 0.000000003856 |
| `3` | `1` | 512 | `champ_set_bench` | `2` | 0.002123117 | 0.002186060 | 0.000000008315 |
| `3` | `1` | 8192 | `avl_set_bench` | `1` | 0.032395124 | 0.032653093 | 0.000000060016 |
| `3` | `1` | 8192 | `btree_set_bench` | `1` | 0.027446985 | 0.027718067 | 0.000000182035 |
| `3` | `1` | 8192 | `champ_set_bench` | `1` | 0.033823967 | 0.033922911 | 0.000000011597 |
| `3` | `1` | 8192 | `control_bench` | `1` | 0.002430916 | 0.002460003 | 0.000000005182 |
| `3` | `1` | 8192 | `champ_set_bench` | `2` | 0.033612013 | 0.033972979 | 0.000000030564 |
| `3` | `1` | 131072 | `avl_set_bench` | `1` | 0.640246153 | 0.648666143 | 0.000014729589 |
| `3` | `1` | 131072 | `btree_set_bench` | `1` | 0.546882868 | 0.549172878 | 0.000007539715 |
| `3` | `1` | 131072 | `champ_set_bench` | `1` | 0.735694885 | 0.747205973 | 0.000046690163 |
| `3` | `1` | 131072 | `control_bench` | `1` | 0.027820110 | 0.027853966 | 0.000000007611 |
| `3` | `1` | 131072 | `champ_set_bench` | `2` | 0.729864120 | 0.739397049 | 0.000055473079 |
| `3` | `1` | 131072 | `second_baseline` | `1` | 0.642799854 | 0.649175882 | 0.000008534948 |
| `3` | `2` | 512 | `avl_set_bench` | `1` | 0.001788139 | 0.001899004 | 0.000000035501 |
| `3` | `2` | 512 | `btree_set_bench` | `1` | 0.001774073 | 0.001832962 | 0.000000008509 |
| `3` | `2` | 512 | `champ_set_bench` | `1` | 0.001929045 | 0.002028942 | 0.000000001879 |
| `3` | `2` | 512 | `control_bench` | `1` | 0.000775099 | 0.000808954 | 0.000000001823 |
| `3` | `2` | 512 | `champ_set_bench` | `2` | 0.001976967 | 0.002014875 | 0.000000004429 |
| `3` | `2` | 8192 | `avl_set_bench` | `1` | 0.026345015 | 0.026516914 | 0.000000012664 |
| `3` | `2` | 8192 | `btree_set_bench` | `1` | 0.024494886 | 0.024858952 | 0.000000046140 |
| `3` | `2` | 8192 | `champ_set_bench` | `1` | 0.030504942 | 0.030912876 | 0.000000228358 |
| `3` | `2` | 8192 | `control_bench` | `1` | 0.001396894 | 0.001422167 | 0.000000009510 |
| `3` | `2` | 8192 | `champ_set_bench` | `2` | 0.030519009 | 0.030748129 | 0.000000030288 |
| `3` | `2` | 131072 | `avl_set_bench` | `1` | 0.523594856 | 0.528012037 | 0.000008628361 |
| `3` | `2` | 131072 | `btree_set_bench` | `1` | 0.490966082 | 0.504169941 | 0.000028997033 |
| `3` | `2` | 131072 | `champ_set_bench` | `1` | 0.655090094 | 0.664574862 | 0.000058589289 |
| `3` | `2` | 131072 | `control_bench` | `1` | 0.011269093 | 0.011441946 | 0.000000008357 |
| `3` | `2` | 131072 | `champ_set_bench` | `2` | 0.650730133 | 0.660612106 | 0.000054589978 |
| `3` | `2` | 131072 | `second_baseline` | `1` | 0.468736887 | 0.527513027 | 0.000346591537 |

## CHAMP iteration versus canonicalization split

Mode 1 median minus mode 2 median at the largest size per workload/distribution (dense-code buffer/scan cost only):

| workload | dist | size | CHAMP mode1 median (s) | CHAMP mode2 iter median (s) | canonicalization delta (s) |
|---|--:|--:|--:|--:|--:|
| `0` | `0` | 262144 | 1.851799 | 1.848157 | 0.003642 |
| `0` | `1` | 262144 | 1.880664 | 1.876292 | 0.004372 |
| `0` | `2` | 262144 | 1.854773 | 1.847882 | 0.006891 |
| `1` | `0` | 262144 | 1.692776 | 1.685130 | 0.007646 |
| `1` | `1` | 262144 | 1.681816 | 1.693710 | -0.011894 |
| `1` | `2` | 262144 | 1.559223 | 1.560746 | -0.001523 |
| `2` | `0` | 131072 | 0.746975 | 0.743102 | 0.003873 |
| `2` | `1` | 131072 | 0.800366 | 0.802473 | -0.002107 |
| `2` | `2` | 131072 | 2.374423 | 2.375352 | -0.000929 |
| `2` | `3` | 131072 | 0.705693 | 0.703947 | 0.001746 |
| `3` | `0` | 131072 | 0.697603 | 0.704973 | -0.007370 |
| `3` | `1` | 131072 | 0.747206 | 0.739397 | 0.007809 |
| `3` | `2` | 131072 | 0.664575 | 0.660612 | 0.003963 |

## Pre-stated 10% margin comparison

Largest-size median difference against AVL baseline (negative means alternative faster):

| workload | dist | size | alternative | median delta vs AVL (%) |
|---|--:|--:|---|--:|
| `0` | `0` | 262144 | `btree_map_bench` | -8.45% |
| `0` | `0` | 262144 | `champ_map_bench` | +49.93% |
| `0` | `1` | 262144 | `btree_map_bench` | +0.26% |
| `0` | `1` | 262144 | `champ_map_bench` | +52.74% |
| `0` | `2` | 262144 | `btree_map_bench` | -3.93% |
| `0` | `2` | 262144 | `champ_map_bench` | +51.98% |
| `1` | `0` | 262144 | `btree_set_bench` | -16.26% |
| `1` | `0` | 262144 | `champ_set_bench` | +1.85% |
| `1` | `1` | 262144 | `btree_set_bench` | -23.74% |
| `1` | `1` | 262144 | `champ_set_bench` | +0.46% |
| `1` | `2` | 262144 | `btree_set_bench` | -6.26% |
| `1` | `2` | 262144 | `champ_set_bench` | +9.10% |
| `2` | `0` | 131072 | `btree_map_bench` | +0.49% |
| `2` | `0` | 131072 | `champ_map_bench` | +41.43% |
| `2` | `1` | 131072 | `btree_map_bench` | +0.45% |
| `2` | `1` | 131072 | `champ_map_bench` | +43.43% |
| `2` | `2` | 131072 | `btree_map_bench` | +4.63% |
| `2` | `2` | 131072 | `champ_map_bench` | +41.18% |
| `2` | `3` | 131072 | `btree_map_bench` | -0.12% |
| `2` | `3` | 131072 | `champ_map_bench` | +37.60% |
| `3` | `0` | 131072 | `btree_set_bench` | -15.87% |
| `3` | `0` | 131072 | `champ_set_bench` | +11.72% |
| `3` | `1` | 131072 | `btree_set_bench` | -15.34% |
| `3` | `1` | 131072 | `champ_set_bench` | +15.19% |
| `3` | `2` | 131072 | `btree_set_bench` | -4.52% |
| `3` | `2` | 131072 | `champ_set_bench` | +25.86% |

## Verdict per role and replacement trigger

- `bdu_entry_map` and `bjq_object_map` / `Map K V`: AVL remains the r5 baseline; B-tree and CHAMP proxy results vary by distribution; CHAMP map is slower in median on the recorded map mixes. No pinned `std/map` replacement in r5.
- `bdu_hardlink_set` and `bjq_schema_set` / `Set K`: AVL remains the pinned r5 baseline. The committed set table shows B-tree set faster than AVL beyond the pre-stated 10% margin at the largest size in four of six set configurations, and CHAMP set faster than AVL on some smaller rows; retaining AVL is allowed because the replacement trigger requires a later named tool workload measurement, not a proxy alone, and this record states the proxy margin result explicitly rather than claiming AVL wins every proxy row.
- Derived bounds: operations meet the derived `O(log_4 n)` B-tree, expected `O(1)` collision-free CHAMP, and `O(log n)` AVL bounds on the recorded corpora; this is a derived/inferred bound comparison from recorded runs, not an instruction or comparator-count instrumented boundedness proof.
- A labeled hypothesis about proxy-to-tool transfer and the falsifier/test for any replacement are recorded in `MAP-SET-VERDICT.md`; r5 also carries the CHAMP occupancy/bitmap and CHAMP remove fire-on-fault arms and the R5d before-failing diagnostics, plus the `talma_r10` registry amendments. Replacement margin: 10% median on the full operation mix at the largest recorded size with output equality. Replacement trigger: a later measurement under this protocol on a named tool workload at three or more sizes where the chosen shape fails its derived bound, is slower by more than the pre-stated margin, or the T18 reuse/allocation outcome changes the cost model; any replacement requires a new verdict with evidence and a falsifier.
- CHAMP collision contract is fail-closed on distinct equal-full-hash keys (`exit 136`); arbitrary collision buckets are deferred to the compiler ownership finding with owner `compiler/RC ownership tier` and conditional `talma_r9` trigger. No collision-bucket timing is recorded and no performance claim is made from a collision corpus.

## Instrument availability, results, and limits

```
instrument_limits: interposer counts libc malloc/free only and cannot attribute a missing free to a field; memcheck cannot see RC imbalance that nets to zero; poison does not cover raw libc backing stores; perf samples miss shorter phases; fixed point measures correctness only; heaptrack absent if reported above.
interposer at N=64 verified by gate fixtures; representative runs:
MFL avl_map_bench: MFL 642 642 0
MFL btree_map_bench: MFL 538 538 0
MFL champ_map_bench: MFL 1112 1112 0
MFL avl_set_bench: MFL 607 607 0
MFL btree_set_bench: MFL 663 663 0
MFL champ_set_bench: MFL 904 904 0
MFL control_bench: MFL 141 141 0
Valgrind avl_map_bench: ==7639== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
Valgrind btree_map_bench: ==7645== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
Valgrind champ_map_bench: ==7651== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
Valgrind avl_set_bench: ==7657== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
Valgrind btree_set_bench: ==7663== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
Valgrind champ_set_bench: ==7669== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
Valgrind control_bench: ==7675== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0) 
perf stat available:   Performance counter stats for 'timeout 10 /tmp/r5_run/avl_map_bench 1 0 0 64':             1244412      cycles:u
```

- Interposer counts libc `malloc`/`free` only and cannot attribute a missing free to a field; Valgrind memcheck cannot see RC imbalance that nets to zero; poison does not cover raw libc backing stores; perf samples miss shorter phases; the fixed point measures correctness only; `heaptrack` is absent.
- Quiet rule: the driver verified no process above 5% CPU at start and recorded load conditions; timing was not recorded on a busy host.

## Prototype-construction notes

- B-tree initial draft comparison-local child shadowing and non-tail `let nl` constructor leak and wrapper post-call drops were prototype construction defects fixed before timing; `o0`/`o1`/`o2` comparison locals avoid child shadowing; all constructors are in tail position and per-arm move-once or alias-drop-once ownership holds.
- B-tree leaf ordered fold ascending order, CHAMP path-copy/drop and Option lookup leaks, and CHAMP set absent-remove UAF were corrected before timing; fixture callback alias names use non-colliding names (`qk`/`qv`, `ck`/`cv`).
- The set fold adapter nested-closure compiler crash was avoided by the key-only `btMapFoldKeys` helper; those are prototype-construction notes, not new compiler findings in r5. The CHAMP collision/list path-copy finding remains the recorded open finding with owner `compiler/RC ownership tier`; minimal non-gate reproducer is committed under `talma_r5/test/diagnostics/champ_collision_leak/`.

## Non-claims

No item 5 library, no JSON parser or serializer, no float type or operation, no phase-2 tool benchmark or performance claim, no quiet-machine gate timing assertion, no compiler or pinned-root change, and no arbitrary distinct full-hash collision bucket claim in r5.

## T18 reuse re-probe

Control `talma_tier18/test/reuse/reuse_fires_clean.talma` compiled through the seed-derived compiler `/tmp/r5_run/B` (from `talma_r5/frozen.clif`, byte-identical to `talma_r4`): `mapId` function emitted exactly 2 `store.i64`; binary exited 7. Control valid.

Candidate static CLIF counts from the compiled proxy fixtures (`avl_map_bench`, `btree_map_bench`, `champ_map_bench`, `avl_set_bench`, `btree_set_bench`, `champ_set_bench`), counts of textual `store.i64`, `talmaIncRc`, `talmaDrop`, and shape constructor references:

| shape | store.i64 | talmaIncRc refs | talmaDrop refs | constructor refs |
|---|--:|--:|--:|--:|
| AVL map | 18 | 22 | 48 | 53 |
| B-tree map | 88 | 43 | 45 | 345 |
| CHAMP map | 25 | 28 | 55 | 84 |
| AVL set | 15 | 20 | 42 | 43 |
| B-tree set | 91 | 48 | 61 | 352 |
| CHAMP set | 23 | 26 | 47 | 73 |

Interposer allocation counts at N=64 verify mode: AVL map `MFL 642 642 0`, B-tree map `538 538 0`, CHAMP map `1112 1112 0`, AVL set `607 607 0`, B-tree set `663 663 0`, CHAMP set `904 904 0`, control `141 141 0`; all `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`. Valgrind memcheck reported `ERROR SUMMARY: 0 errors from 0 contexts` for all seven fixtures; poison/dec-below-zero and header-guard inherited arms run unchanged in the gate.

Disposition: T18 reuse did not fire as a fired allocation change on the proxy shape operations; no reuse claim is made for any shape. Static emitted evidence is recorded above; owner of reuse eligibility/rewrite is `compiler/reuse tier`. The deferred CHAMP arbitrary collision-bucket code is not probed or claimed; CHAMP fail-closed collision trap remains `exit 136`. Instrument limits: interposer counts libc malloc/free only and cannot attribute a missing free to a field; memcheck cannot see RC imbalance that nets to zero; static textual counts are not runtime allocation claims.

