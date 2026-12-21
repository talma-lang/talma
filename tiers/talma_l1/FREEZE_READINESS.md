# talma_l1 freeze-readiness: module loader same-name type/variant fix

Built from `talma_x1/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, and x1 gates, the model corpus, old-root hashes, frozen records, and
fixed point stay green on the x86_64 host. This is the as-built record for
`talma_l1/PROPOSAL.md`, the ladder amendment in
`talma_compiler/ARC-AMENDMENT.md`, and the inserted `talma_l1` tier between
`talma_x1` and `talma_x2`. The tier changes only bounded loader functions,
produces a new single-file seed, adds positive and genuine-duplicate loader
fixtures plus fire-on-fault and before-failing arms, and makes no performance
claim. `STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `aabe566dcf0379606f9b72164dc67a9a392e1d4f` on `main`, clean
  tree; no `talma_l1/` and no `talma_compiler/ARC-AMENDMENT.md` existed.
- Parent source: `talma_x1/src/compiler.talma`, 12208 lines, 629075 bytes,
  sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.
- Parent seed: `talma_x1/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`.
- Approved arc proposal: `talma_compiler/ARC-PROPOSAL.md`, sha256
  `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`;
  read-only and unchanged in this tier.
- `(measured)` Baseline defect: x1 seed file-root compile of
  `(data Box (Box (x i64)))` plus `malloc` extern exits 1 with
  `duplicate local name: Box`; file-root compile of
  `talma_x1/src/compiler.talma` exits 1 with
  `talma_x1/src/compiler.talma:642:4: duplicate local name: FnSig`; stdin
  compile of the x1 source exits 0 and emits `talma_x1/frozen.clif`
  byte-identically; stdin compile of the same-name fixture with `malloc` exits
  0 and emits 5649 bytes.
- Parent gate facts pinned: `talma_x1/check-step.sh` 17804 lines, 1065738
  bytes, sha256 `4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4`;
  `talma_r10/check-step.sh` 17384 lines, 1034262 bytes, sha256
  `c2122d6d97ea03de52972cfca7d0ef9e31e58938600c5dcb089866050e79c2bb`;
  `talma_r8/check-step.sh` 16959 lines, 1004978 bytes, sha256
  `cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989`;
  `talma_r7/check-step.sh` 16459 lines, 964521 bytes, sha256
  `a013581acaf638906f3458176e23182d20086b7f9407123a2952af9bc68f5067`; all
  unchanged.
- Old-root manifest: `talma_r1/test/old_roots_manifest.tsv`, 33 entries;
  frozen prerequisite records: 11 hashes; model corpus:
  `bash talma_strings/model/run.sh` exits 0 with 6 `PASS` lines and 3
  rule-dropped faults. Pinned prerequisite root: five prototype modules plus
  `README.md` under `talma_prereqs/lib/std/pre/`.
- CI file `.github/workflows/ci.yml` has two jobs with 15-minute timeouts:
  `check` on `ubuntu-latest` runs `bash talma_l1/check-step.sh`;
  `platform-arm64` on `ubuntu-24.04-arm` runs
  `bash talma_o6/check-platform.sh`. Recent main `check` durations before
  this tier: 10m04s and 12m41s.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; 32 logical CPUs;
  `Python 3.14.11`; `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1
  (58cf8f9c3 2026-10-13)`. Compile commands use `ulimit -c 0; ulimit -v
  4000000; timeout 60`.
- Gate artifacts: `talma_l1/check-step.sh`, 18259 lines, 1104677 bytes,
  mode 755, `bash -n` exit 0, sha256 `876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee`; `talma_l1/test/l1_check.py`
  and `talma_l1/test/ci_policy.py` executable.

## Frozen file hashes

`talma_l1/L1_HASHES` has 26 rows (`L1_HASHES rows=26`) and pins
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_l1/PROPOSAL.md`, `talma_l1/FREEZE_READINESS.md`,
`talma_l1/check-step.sh`, `talma_l1/src/compiler.talma`,
`talma_l1/frozen.clif`, `talma_l1/test/l1_check.py`,
`talma_l1/test/ci_policy.py`, `talma_l1/test/modsame/manifest.tsv`, and every
committed `talma_l1/test/modsame/**` fixture file (26 rows).
`talma_l1/L1_HASHES` is self-pinning-exempt: its own sha256 row is absent.
`talma_l1/FREEZE_READINESS.md` is pinned by `L1_HASHES`
(`pinned by \`L1_HASHES\``); its own hash row lives in `L1_HASHES` because a
file cannot contain its own sha256 row, and this table records exact rows for
every other pinned file. L1a checks the row count and L1f checks every
`L1_HASHES` row against the tree and requires the exact row in this table for
every pinned file except `FREEZE_READINESS.md`.

| file | sha256 |
|---|---|
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_l1/PROPOSAL.md` | `5cdee9e20fd84a551489cde9898d22f95c0ab4822c7e3554017892b9a8b9a20b` |
| `talma_l1/check-step.sh` | `876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee` |
| `talma_l1/frozen.clif` | `b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024` |
| `talma_l1/src/compiler.talma` | `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b` |
| `talma_l1/test/ci_policy.py` | `dc329b4ee90d25c23bb6eeb2d5fa35557c1cd0c7d11d564d0c3324cb1dabce13` |
| `talma_l1/test/l1_check.py` | `23d926bcc666884273f2d7820f2d8d06ac264e3975034cc5a37b2c93028ed520` |
| `talma_l1/test/modsame/faults/defn_data.talma` | `114d416cde29a882f718e2a755bdf1e4c2582a596a72c46644f892b16d07e8ad` |
| `talma_l1/test/modsame/faults/defn_import_type/lib/cmp/a.talma` | `fa46ac6b840a74a1968b8bfd155a5451ca8d640efc6fbc1dc07d0bfc6bd83751` |
| `talma_l1/test/modsame/faults/defn_import_type/src/main.talma` | `a609b0f08cda93d7c6cc744c54c785724654fbecd9f0eb7d3003947a7ca60fe9` |
| `talma_l1/test/modsame/faults/dup_data.talma` | `970525f545517ea3eb798b4e3d5e4ab3dd5556883d63670c6cae22f982348155` |
| `talma_l1/test/modsame/faults/dup_defn.talma` | `01f73cd36b81709bab333dc23bdaba3170878c8ad09019e7dc17b6ff35128ebd` |
| `talma_l1/test/modsame/faults/dup_variant.talma` | `e8f140be6106ccd91ea78759cb6baef5301e9437cced9cd271c7a669cffb8001` |
| `talma_l1/test/modsame/faults/import_collision/lib/cmp/a.talma` | `76bdd5957cb3d3de0f9bf2085d957ae3b2524f917393b8b84d5b5e115af4a7de` |
| `talma_l1/test/modsame/faults/import_collision/lib/cmp/b.talma` | `c934b1c8b409c9d93648a98d23ba3b3eed9faac83368faa09b864f0cfc634027` |
| `talma_l1/test/modsame/faults/import_collision/src/main.talma` | `034cf7739c909dad7eaf4d0b92c6a68faa18b9889dbe68736f55972b3b8651c9` |
| `talma_l1/test/modsame/faults/variant_other.talma` | `4fb7e50ecc5a5cf8f71d2b2755ab457acf4f789be09bf60454d37e0eaa1ecbd5` |
| `talma_l1/test/modsame/manifest.tsv` | `f71c7dc084057b6a4691b5a38cfc576cec79a4265f095475bd20a09ed7a874eb` |
| `talma_l1/test/modsame/reexport/lib/cmp/t.talma` | `c3b1958993bb4ec56a5eb1f51c38f615bdca59043411815da7bdc265cff02d48` |
| `talma_l1/test/modsame/reexport/lib/cmp/u.talma` | `37763029b6b1844f914a5e7aec9e3cd249354568df48f985291c2fb37bb5a9da` |
| `talma_l1/test/modsame/reexport/src/main.talma` | `890d3e8269b7afe1cc9c594dd80c947d4ed10ea6c48afa6607d77c1842a26d85` |
| `talma_l1/test/modsame/single/box.talma` | `21c60579446bcca1d02f7aa0fd4cf017acc301a1a63561c6ecd798e926348c37` |
| `talma_l1/test/modsame/tree/lib/cmp/t.talma` | `c3b1958993bb4ec56a5eb1f51c38f615bdca59043411815da7bdc265cff02d48` |
| `talma_l1/test/modsame/tree/src/main.talma` | `a318711e36bb6b0de86ae4502375d4ca414551e80b4d24c2e600fdc45b8a66aa` |

## Loader structural diff

`(measured)` `talma_l1/src/compiler.talma` is 12282 lines, 632261 bytes,
sha256 `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`; `talma_l1/frozen.clif` is 1120553 bytes, sha256
`b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024` (8651 bytes larger than the x1 seed). The new seed has 1133
`^function %` declarations (1124 x1 + 9 added helper functions); `grep -c
'function %'` reports 1134 (1125 x1 token count + 9).

Changed existing functions and line counts: `mlAddLocal` (20 -> 22 lines,
allowance branch before `duplicate local name`), `mlMergeEntryList` (12 -> 16,
import allowance branch), `mlBuildExportMap` (19 -> 19, type-preferring export
lookup), `mlResolveGlobal` (18 -> 3, value wrapper), `mlRewriteTypeExpr`
(20 -> 20, type-position kind lookup), `mlRewritePatternBinders` (12 -> 12,
value lookup for type-parameter count), `mlRewritePattern` (28 -> 28, value
lookup for type-parameter count), `mlTargetIdentFor` (7 -> 3, value wrapper),
and `mlRewriteDataForm` (15 -> 15, type-preferring data head lookup).

Added helper functions: `mlNsFindKindMatch` (15 lines), `mlNsFindType` (5),
`mlNsFindValue` (5), `mlNsCountNameList` (8), `mlNsCountName` (4),
`mlSameUnitPair` (15), `mlDupAllow` (5), `mlResolveGlobalKind` (21), and
`mlTargetIdentForKind` (9).

`(measured)` `python3 talma_l1/test/l1_check.py --root .` reports:
`L1 CHECK OK: <repo>/talma_l1/src/compiler.talma changed=9 added=9 diff_minus=10 diff_plus=84 added_helpers=mlDupAllow,mlNsCountName,mlNsCountNameList,mlNsFindKindMatch,mlNsFindType,mlNsFindValue,mlResolveGlobalKind,mlSameUnitPair,mlTargetIdentForKind fixtures=16 no_top_level_use_export`.
`(measured)` Scratch fire-on-fault: renaming unrelated `toLowerByte` in a
scratch source and running `python3 talma_l1/test/l1_check.py --root .
--source-l1 <scratch>` exits 1 with `L1 CHECK FAIL: removed forms not
allowed: ['defn:toLowerByte']`; L1a also checks this arm.

Complete unified diff `diff -u talma_x1/src/compiler.talma talma_l1/src/compiler.talma`:

```
--- talma_x1/src/compiler.talma	2026-12-20 17:37:39.222965882 +0100
+++ talma_l1/src/compiler.talma	2026-12-20 18:00:46.668559017 +0100
@@ -11049,6 +11049,63 @@
             e
             (mlNsFindList ns p l (iadd i 1) n)))))
 
+(defn mlNsFindKindMatch ((ns i64) (p i64) (l i64) (wantType i64)
+                           (i i64) (n i64)) i64
+  (if (icmpEq i n)
+      0
+      (let e (listGet ns i)
+        (if (sliceEq p l (loadI64 e) (loadI64 (iadd e 8)))
+            (if (icmpEq wantType 1)
+                (if (icmpEq (loadI64 (iadd e 48)) 2)
+                    e
+                    (mlNsFindKindMatch ns p l wantType (iadd i 1) n))
+                (if (icmpNe (loadI64 (iadd e 48)) 2)
+                    e
+                    (mlNsFindKindMatch ns p l wantType (iadd i 1) n)))
+            (mlNsFindKindMatch ns p l wantType (iadd i 1) n)))))
+
+(defn mlNsFindType ((mod i64) (p i64) (l i64)) i64
+  (let ns (loadI64 (iadd mod 56))
+    (let e (mlNsFindKindMatch ns p l 1 0 (listLen ns))
+      (if (icmpEq e 0) (mlNsFind mod p l) e))))
+
+(defn mlNsFindValue ((mod i64) (p i64) (l i64)) i64
+  (let ns (loadI64 (iadd mod 56))
+    (let e (mlNsFindKindMatch ns p l 0 0 (listLen ns))
+      (if (icmpEq e 0) (mlNsFind mod p l) e))))
+
+(defn mlNsCountNameList ((ns i64) (p i64) (l i64) (i i64) (n i64)) i64
+  (if (icmpEq i n)
+      0
+      (let e (listGet ns i)
+        (if (sliceEq p l (loadI64 e) (loadI64 (iadd e 8)))
+            (iadd 1 (mlNsCountNameList ns p l (iadd i 1) n))
+            (mlNsCountNameList ns p l (iadd i 1) n)))))
+
+(defn mlNsCountName ((mod i64) (p i64) (l i64)) i64
+  (let ns (loadI64 (iadd mod 56))
+    (mlNsCountNameList ns p l 0 (listLen ns))))
+
+(defn mlSameUnitPair ((a i64) (b i64)) i64
+  (if (icmpEq (loadI64 (iadd a 72)) (loadI64 (iadd b 72)))
+      (let ka (loadI64 (iadd a 48))
+        (let kb (loadI64 (iadd b 48))
+          (if (iand (icmpEq ka 3) (icmpEq kb 2))
+              (if (sliceEq (loadI64 (iadd a 32)) (loadI64 (iadd a 40))
+                           (loadI64 b) (loadI64 (iadd b 8)))
+                  1 0)
+              (if (iand (icmpEq ka 2) (icmpEq kb 3))
+                  (if (sliceEq (loadI64 (iadd b 32)) (loadI64 (iadd b 40))
+                               (loadI64 a) (loadI64 (iadd a 8)))
+                      1 0)
+                  0))))
+      0))
+
+(defn mlDupAllow ((mod i64) (entry i64) (dup i64)) i64
+  (if (icmpEq (mlNsCountName mod (loadI64 entry) (loadI64 (iadd entry 8))) 1)
+      (mlSameUnitPair entry dup)
+      0))
+
 (defn mlAddLocal ((mod i64) (entry i64) (line i64) (col i64)) i64
   (let op (loadI64 entry)
     (let ol (loadI64 (iadd entry 8))
@@ -11066,7 +11123,9 @@
                               (mlPushLocalThen mod entry line col))
                           (mlDie line col (addrOf mlErrReservedMain) op ol))))))
             (if (icmpNe (mlNsFind mod op ol) 0)
-                (mlDie line col (addrOf mlErrDupLocal) op ol)
+                (if (icmpEq (mlDupAllow mod entry (mlNsFind mod op ol)) 1)
+                    (mlPushLocalThen mod entry line col)
+                    (mlDie line col (addrOf mlErrDupLocal) op ol))
                 (mlPushLocalThen mod entry line col)))))))
 
 (defn mlPushLocalThen ((mod i64) (entry i64) (line i64) (col i64)) i64
@@ -11231,7 +11290,11 @@
         (let op (loadI64 e)
           (let ol (loadI64 (iadd e 8))
             (if (icmpNe (mlNsFind mod op ol) 0)
-                (mlDie (sLine iform) (sCol iform) (addrOf mlErrCollision) op ol)
+                (if (icmpEq (mlDupAllow mod e (mlNsFind mod op ol)) 1)
+                    (let _ (storeI64 (listPush (loadI64 (iadd mod 56)) (mlEntryCopy e))
+                                     (iadd mod 56))
+                      (mlMergeEntryList mod entries (iadd i 1) n iform))
+                    (mlDie (sLine iform) (sCol iform) (addrOf mlErrCollision) op ol))
                 (let _ (storeI64 (listPush (loadI64 (iadd mod 56)) (mlEntryCopy e))
                                  (iadd mod 56))
                   (mlMergeEntryList mod entries (iadd i 1) n iform))))))))
@@ -11281,7 +11344,7 @@
               (if (iand (icmpEq (loadI64 (iadd mod 96)) 0)
                         (icmpEq (sliceEqCstr np nl (addrOf kwMain)) 1))
                   (mlDie line col (addrOf mlErrNonRootMain) np nl)
-                  (let e (mlNsFind mod np nl)
+                  (let e (mlNsFindType mod np nl)
                     (if (icmpEq e 0)
                         (mlDie line col (addrOf mlErrUnknownExport) np nl)
                         (let _ (if (icmpEq (loadI64 (iadd e 48)) 2)
@@ -11375,9 +11438,15 @@
                 (mlOtherLocalHasGo ctx cur p l mods (iadd i 1) n))))))
 
 (defn mlResolveGlobal ((ctx i64) (mod i64) (node i64) (allowCurExtern i64)) i64
+  (mlResolveGlobalKind ctx mod node allowCurExtern 0))
+
+(defn mlResolveGlobalKind ((ctx i64) (mod i64) (node i64)
+                             (allowCurExtern i64) (isType i64)) i64
   (let p (sIdentPtr node)
     (let l (sIdentLen node)
-      (let e (mlNsFind mod p l)
+      (let e (if (icmpEq isType 1)
+                 (mlNsFindType mod p l)
+                 (mlNsFindValue mod p l))
         (if (icmpNe e 0)
             (sIdent (sLine node) (sCol node)
                     (loadI64 (iadd e 16)) (loadI64 (iadd e 24)))
@@ -11399,7 +11468,7 @@
             node
             (if (icmpEq (mlListHasPair tenv (sIdentPtr node) (sIdentLen node)) 1)
                 node
-                (mlResolveGlobal ctx mod node 0)))
+                (mlResolveGlobalKind ctx mod node 0 1)))
         (if (icmpEq tg (tagSList))
             (let n (sListCount node)
               (let items (sListItems node)
@@ -11613,7 +11682,7 @@
 (defn mlRewritePatternBinders ((mod i64) (ctx i64) (pat i64) (venv i64)) i64
   (let vn (loadI64 (sListItems pat))
     (if (icmpEq (sTag vn) (tagSIdent))
-        (let e (mlNsFind mod (sIdentPtr vn) (sIdentLen vn))
+        (let e (mlNsFindValue mod (sIdentPtr vn) (sIdentLen vn))
           (let tpc (if (icmpEq e 0) 0 (loadI64 (iadd e 64)))
             (let cnt (sListCount pat)
               (let startB (iadd 1 tpc)
@@ -11635,7 +11704,7 @@
                       (makeSList (sLine pat) (sCol pat)
                         (mlRewriteExprTailGo mod ctx (sListItems pat) 1 n a1 venv tenv))))
                   (let vn2 (mlResolveGlobal ctx mod vn 0)
-                    (let e (mlNsFind mod (sIdentPtr vn) (sIdentLen vn))
+                    (let e (mlNsFindValue mod (sIdentPtr vn) (sIdentLen vn))
                       (let tpc (if (icmpEq e 0) 0 (loadI64 (iadd e 64)))
                         (let startB (iadd 1 tpc)
                           (if (icmpGt startB n)
@@ -11774,7 +11843,12 @@
 ; --- Top-level form rewriting ---
 
 (defn mlTargetIdentFor ((mod i64) (node i64)) i64
-  (let e (mlNsFind mod (sIdentPtr node) (sIdentLen node))
+  (mlTargetIdentForKind mod node 0))
+
+(defn mlTargetIdentForKind ((mod i64) (node i64) (isType i64)) i64
+  (let e (if (icmpEq isType 1)
+             (mlNsFindType mod (sIdentPtr node) (sIdentLen node))
+             (mlNsFindValue mod (sIdentPtr node) (sIdentLen node)))
     (if (icmpEq e 0)
         node
         (sIdent (sLine node) (sCol node)
@@ -11856,9 +11930,9 @@
     (let nameE (formItem form 1)
       (let tenv (mlTypeParamEnvList nameE)
         (let name2 (if (icmpEq (sTag nameE) (tagSIdent))
-                       (mlTargetIdentFor mod nameE)
+                       (mlTargetIdentForKind mod nameE 1)
                        (let head (loadI64 (sListItems nameE))
-                         (mlReplaceListHead nameE (mlTargetIdentFor mod head))))
+                         (mlReplaceListHead nameE (mlTargetIdentForKind mod head 1))))
           (let acc0 (listNew (sListCount form))
             (let acc1 (listPush acc0 (loadI64 (sListItems form)))
               (let acc2 (listPush acc1 name2)
```

## Inherited gate adaptations

Compared with `talma_x1/check-step.sh` (17804 lines, 1065738 bytes, sha256
`4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4`),
`diff -u talma_x1/check-step.sh talma_l1/check-step.sh` reports 193 deleted
lines and 648 inserted lines, including the appended L1a-L1f block. The new
gate is 18259 lines and 1104677 bytes, sha256 `876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee`. All
other inherited assertions, old-root lists, model-corpus call, fixtures, and
fixed-point checks are unchanged; gate (5) reports `same` and gate (8) is the
hard `clif_B == clif_C` fixed point.

1. Header/chain: `SRC="$ROOT/talma_l1/src/compiler.talma"`,
   `PARENT_FROZEN="$ROOT/talma_x1/frozen.clif"`, banner `talma_l1 step check
   (module loader same-name type/variant fix; bootstrap from
   talma_x1/frozen.clif)`, step (1) `build P (x1) from talma_x1/frozen.clif`
   with failure message naming `talma_x1/frozen.clif`, steps (2)-(7) l1
   child/x1 parent labels, gate (5) expected same, and the gate (5) else
   message names the x1 emit path.
2. Seed comparisons: 19 inherited clif_B comparisons
   `cmp -s "$ROOT/talma_x1/frozen.clif" "$SCRATCH/clif_B"` and 18 inherited
   current-source self-emit comparisons `cmp -s "$SCRATCH/<tier>_self.clif"
   "$ROOT/talma_x1/frozen.clif"` retargeted to `$ROOT/talma_l1/frozen.clif`
   (37 lines with the literal path); the 12 old-tier clif_B comparisons
   `cmp -s "$<tier>SEED" "$SCRATCH/clif_B"` in O5d/O6a/R1a-R10a/X1a retargeted
   to `$ROOT/talma_l1/frozen.clif` while the 12 adjacent `"$SCRATCH/B" <
   "$<tier>SRC"` old-tier source self-emit reproduction lines and their old-seed
   comparisons stay unchanged. The l1 gate therefore has 49 literal
   `talma_l1/frozen.clif` `cmp -s` lines (19 clif_B + 18 self-emit + 12
   retargeted old-tier clif_B); the old-tier reproduction lines remain covered
   for the later ladder.
3. Other inherited source reads: 56 top-level `use`/`export` token lines, 19
   current-source `grep -qE` module-form scan sites, 42 current-source `$SRC`
   sed lines plus 17 historical sed lines, 67 fault-helper invocations (44
   `s1faultcomp`, 23 `m1_fault_comp`). All 42 inherited sed literals still
   match nonempty, including the preserved lines in `mlAddLocal` and
   `mlMergeEntryList`; none lies in a changed line except those preserved
   guards.
4. Doc/CI retargets in inherited O5d, R1e, R2f, R3f, R4f, R5f, R6f, R7f, R8h,
   R10e, X1f: README current gate/seed and l1 records, BENCHMARKS current gate
   and l1 record pointer, PERFORMANCE_DISCIPLINE current gate,
   BACKEND_ASSEMBLER_NOTE current gate/seed, TOOL_LANGUAGE_PLAN l1 status,
   archive README current gate and l1 root, CI positive gate; 10 inherited
   negative checks keep the r10 rejection and 11 negative checks including X1f
   reject `bash talma_x1/check-step.sh`; 26 changed `ci_policy.py` invocation
   lines retargeted to `$ROOT/talma_l1/test/ci_policy.py` in `diff -u
   talma_x1/check-step.sh talma_l1/check-step.sh` (24 from
   `$ROOT/talma_x1/test/ci_policy.py` plus the two X1f lines from
   `$X1T/ci_policy.py`); one l1 validator hash row added to `O6_FIXTURE_HASHES`
   after the unchanged x1 row
   (`dc329b4ee90d25c23bb6eeb2d5fa35557c1cd0c7d11d564d0c3324cb1dabce13 talma_l1/test/ci_policy.py`); two new L1f
   invocations via `$L1T/ci_policy.py`; 12 stale-gate mutation arms replace
   `bash talma_l1/check-step.sh` with `bash talma_x1/check-step.sh`;
   ledger-rule scans retargeted to `$ROOT/talma_l1/check-step.sh`. Retained
   r5-r10 and x1 record tokens stay.
5. Appended L1a-L1f block before the final size line: identity/file list/fixed
   point/self-reproduction/mutations/function counts/stdin equality/12
   old-tier self-emits; positive single-file, two-module, re-export, and
   compiler self-file-root arms; seven genuine-duplicate faults plus inherited
   M1d duplicates; four fire-on-fault loader-bound arms; before-failing parent
   presence and parent-seed diagnostics; docs/CI/pins/frozen-record/old-root/
   closure/gate-fact checks. The gate has no wall-clock timing assertion.

## Seed, functions, old-tier reproduction, and stdin equality

- `(measured)` New seed: 1120553 bytes, sha256 `b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024`; delta from x1
  seed 1111902 bytes is +8651 bytes; fixed point (5)/(8) both same; build
  chain P (x1 seed) -> A -> B -> C over the l1 source in stdin mode gives
  `cmp -s clif_B clif_C` exit 0; self-reproduction to
  `talma_l1/frozen.clif` exit 0.
- `(measured)` Emitted function declarations: 1133 `^function %` lines (1124
  x1 + 9 added helper functions); `grep -c 'function %'` gives 1134 (1125 x1
  matching lines due to the `clFnPct` data literal + 9). Zero prelude/marker
  functions; no top-level `use`/`export` forms.
- `(measured)` The 12 old-tier source self-emit reproductions
  (`"$SCRATCH/B" < "$O5SRC"` through `"$SCRATCH/B" < "$X1SRC"` in the inherited
  blocks) reproduce `O5SEED`..`X1SEED` byte-identically: 12/12 `cmp -s` exit 0.
- `(measured)` Single-file stdin emit equality: x1 seed and l1 seed compiling
  `talma_l1/test/modsame/single/box.talma` through stdin both exit 0 and emit
  identical CLIF (`cmp -s` exit 0); the loader is not involved in stdin mode.

## Fire-on-fault and before-failing table

| arm | mechanism | required failure | observed |
|---|---|---|---|
| L1b positive single | l1 seed compiles `single/box.talma` file-root | exit 0, output `ok` | compile/link/run exit 0, out `ok` |
| L1b positive tree | l1 seed compiles `tree/src/main.talma` with `-I tree/lib` | exit 0, output `ok` | compile/link/run exit 0, out `ok` |
| L1b positive re-export | l1 seed compiles `reexport/src/main.talma` with `-I reexport/lib` | exit 0, output `ok` | compile/link/run exit 0, out `ok` |
| L1b generic observation | single-file stdin compiles generic same-name pattern usage | rejected (`wrong number of type arguments for generic type`) | exit 1, diagnostic observed; module fixture omitted |
| L1b selfroot | l1 seed compiles l1 source file-root, selfroot binary compiles single fixture | exit 0, T/V targets, output `ok` | compile/link exit 0, `T$$compiler$$FnSig` and `V$$compiler$$FnSig` present, constructor/accessor present, fixture run exit 0 out `ok` |
| L1c dup_defn | l1 seed compiles `faults/dup_defn.talma` | nonzero, `duplicate local name: f` | exit 1, `duplicate local name: f` |
| L1c dup_data | l1 seed compiles `faults/dup_data.talma` | nonzero, `duplicate local name: T` | exit 1, `duplicate local name: T` |
| L1c defn_data | l1 seed compiles `faults/defn_data.talma` | nonzero, `duplicate local name: T` | exit 1, `duplicate local name: T` |
| L1c dup_variant | l1 seed compiles `faults/dup_variant.talma` | nonzero, `duplicate local name: T` | exit 1, `duplicate local name: T` |
| L1c variant_other | l1 seed compiles `faults/variant_other.talma` | nonzero, `duplicate local name: B` | exit 1, `duplicate local name: B` |
| L1c import_collision | l1 seed compiles `faults/import_collision/src/main.talma` with `-I` | nonzero, `import name collides with local or earlier import: V` | exit 1, `import name collides with local or earlier import: V` |
| L1c defn_import_type | l1 seed compiles `faults/defn_import_type/src/main.talma` with `-I` | nonzero, `import name collides with local or earlier import: A` | exit 1, `import name collides with local or earlier import: A` |
| L1c inherited M1d | l1 seed compiles m1 `err_dup_defn`, `err_dup_data`, `err_dup_bytes`, `err_collision` | nonzero, recorded diagnostics | 4/4 observed, plus inherited M1d block green |
| L1d i | revert `mlAddLocal` allowance in scratch source | fault compiler builds; tree fixture fails `duplicate local name` | fault compiler compile/assemble/link ok; tree exit 1, `cmp/t.talma:3:14: duplicate local name: FnSig` |
| L1d ii | both lookups use generic `mlNsFind` | fault compiler builds; tree fixture wrong variant target fails | fault compiler build ok; fixture compile exit 1, `5:22: unknown function` (clean elaboration diagnostic from wrong target; no fixture binary, see deviation note) |
| L1d iii | revert `mlMergeEntryList` allowance | fault compiler builds; re-export fixture fails collision diagnostic | fault compiler build ok; re-export exit 1, `cmp/u.talma:1:1: import name collides with local or earlier import: FnSig` |
| L1d iv | `mlBuildExportMap` uses value-preferring lookup instead of type-preferring | fault compiler builds; re-export fixture fails export/compile diagnostic | fault compiler build ok; re-export exit 1, `reexport/src/main.talma:5:22: private or unimported name: fnSig` |
| L1e parent box | x1 seed compiles single `(data Box (Box ...))` file-root | nonzero, `duplicate local name: Box` | exit 1, `single/box.talma:5:12: duplicate local name: Box` |
| L1e parent tree | x1 seed compiles two-module `(data FnSig (FnSig ...))` | nonzero, `duplicate local name: FnSig` | exit 1, `cmp/t.talma:3:14: duplicate local name: FnSig` |
| L1e presence | parent-like path set | `L1 PRESENCE FAIL` | observed; x1 gate has no `talma_l1` references |

## Gate and CI evidence

- `bash talma_l1/check-step.sh`: exit 0, final line `all checks passed
  (.clif size: 1120553 bytes)`; `/usr/bin/time -p` observed `real 222.67s`,
  `user 289.60s`, `sys 18.94s` on the recorded x86_64 host. No timing
  assertion is present in the gate.
- `bash -n talma_l1/check-step.sh`: exit 0.
- `python3 talma_l1/test/l1_check.py --root .`: `L1 CHECK OK: <repo>/talma_l1/src/compiler.talma changed=9 added=9 diff_minus=10 diff_plus=84 added_helpers=mlDupAllow,mlNsCountName,mlNsCountNameList,mlNsFindKindMatch,mlNsFindType,mlNsFindValue,mlResolveGlobalKind,mlSameUnitPair,mlTargetIdentForKind fixtures=16 no_top_level_use_export`.
- `python3 talma_l1/test/ci_policy.py .github/workflows/ci.yml`: `CI POLICY
  OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`.
- `python3 talma_r10/test/closure_check.py --root . --record
  talma_prereqs/ARC-CLOSURE.md`: `CLOSURE CHECK OK: talma_prereqs/ARC-CLOSURE.md
  (113558 bytes; 35 registry rows, 29 base rows, 7 policy rules, 10 ownership
  rules, 9 decisions, 51 findings, 33 old-root hashes, 11 frozen records)`.
- `python3 talma_r5/test/pre_root_check.py --root .`: `PRE ROOT CHECK OK`.
- `bash assembler/check-step.sh`: exit 0, `assembler checks passed`.
- `bash talma_o6/check-platform.sh`: exit 0, `check-platform: all checks passed
  host=linux-glibc-x86_64`.
- CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler
  build/check, `bash talma_l1/check-step.sh`; `platform-arm64` on
  `ubuntu-24.04-arm` runs Rust 1.99.1, assembler build/check,
  `bash talma_o6/check-platform.sh`; both 15-minute timeouts, correctness only,
  no quiet-machine timing assertion. PR head check-run conclusions are recorded
  by CI on the pull request.
- No compiler change beyond the bounded loader functions, no new `.talma`
  under `talma_prereqs/lib/`, no old-tier, archived-path, or `talma_prereqs/`
  change, no performance claim and no phase-2 tool benchmark. `STATE.md` is not
  edited.

## Carried notes and tracked findings

- `(measured)` Generic same-name full usage (`(data (BoxG A) (BoxG (x A)))`
  with a generic pattern) is rejected by single-file stdin mode with `wrong
  number of type arguments for generic type`; the module fixture is omitted
  rather than extending single-file semantics. Recorded in the amendment and
  observed in L1b.
- `(measured)` Cross-declaration module scope stays as m1 recorded: single-file
  mode accepts a `defn` sharing a name with a type or variant while the module
  loader keeps `duplicate local name` / `import name collides with local or
  earlier import`. The fix relaxes only the same-unit type/own-variant pair.
- `(measured)` Fire arm (ii) disables the discriminator by replacing both
  kind-aware lookup calls with generic `mlNsFind`. The fault compiler builds
  compile/assemble/link successfully; the tree fixture is then rejected at
  elaboration with `unknown function` because the variant declaration and
  constructor/pattern targets diverge under the generic lookup. The elaborated
  pattern check exits 1 before a fixture binary exists. The arm is retained as
  a fire-on-fault check.
- `(measured)` Fire arm (iv) uses value-preferring lookup in
  `mlBuildExportMap` to remove type preference; the re-export fixture fails
  with `private or unimported name: fnSig`. Reverting to original generic
  `mlNsFind` does not fail in this fixture because the type entry is first in
  the namespace order; this observation is recorded for a later ladder note.
- The approved `talma_compiler/ARC-PROPOSAL.md` is read-only; `talma_x2`
  through `talma_x7` are not created in this tier.
- No performance claim is made; the gate has no quiet-machine timing assertion
  and the l1 fixtures are correctness-only.
