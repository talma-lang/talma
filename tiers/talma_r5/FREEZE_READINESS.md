# talma_r5 freeze-readiness

Built from `talma_r4/frozen.clif` byte-identically; inherited r1-r4 and o1-o6 gates remain green. Prototype-construction notes: initial B-tree draft comparison-local child shadowing (`c0` shadowed a child binder), non-tail `let nl` constructor leak, wrapper post-call drops, nested set adapter closure compiler crash avoided by key-only `btMapFoldKeys`, and lambda alias-capture fixture constraint using non-colliding `qk`/`qv`/`ck`/`cv` names. These were fixed in prototype modules before timing and are not new compiler findings. CHAMP fail-closed distinct full-hash collision `exit 136` retained; arbitrary collision bucket deferred finding owner `compiler/RC ownership tier` with conditional `talma_r9` trigger and `talma_r10` registry amendments. Carried r3/r4 notes preserved: OWNED-STORAGE empty Array/Buffer wording, raw_array_buffer growth assertion overstatement, r3 gate facts, c1/c2 helper/drop-placement, vtFindByTag root separation, Map String (Result String Error) monomorphization depth, writeAllR partial-write, envGetR lifetime, closed-handle, c7 shapes, G5 Valgrind host condition, Stat allocation, T18 reuse non-fire.

## Frozen file hashes

| file | sha256 |
|---|---|
| `talma_prereqs/FAILURE-CHANNEL.md` | `e543680ef9fefaf80e072e8a3d84047136e551731faac46afd8301c24a47a9c2` |
| `talma_prereqs/MAP-SET-VERDICT.md` | `c288aab2f59cfe106df9f4140a9c250e0c4e3b0296ce3acf61026636cbae0457` |
| `talma_prereqs/lib/std/pre/btree_map.talma` | `077a2832ab7a4da73ed2eb53eaa5431ff9283e387249f5fec3ac3094b0a96ab7` |
| `talma_prereqs/lib/std/pre/btree_set.talma` | `6fb947f031a6a6c3f95a5521c177cc7c063fdc2ef2c3e968735767d410c79fa3` |
| `talma_prereqs/lib/std/pre/champ_map.talma` | `fb2364259e96faa3f7fa3873afdc53be889ec9cdb22af4bf57cec9fd078ea561` |
| `talma_prereqs/lib/std/pre/champ_set.talma` | `17f4e6118462dd7dcfec58500822be69d033e015148ef74ca5cbe2c792dce26b` |
| `talma_prereqs/lib/std/pre/hash.talma` | `1f36f5acaa742de8d6c20aaa8e51e90109d0cbde110896c09f553417a64d2bc0` |
| `talma_r4/FREEZE_READINESS.md` | `c4ba3fadacdbb53e7074b25ca4dfa639f36c89643b1e91938ca6b76977aeb92d` |
| `talma_r4/PROPOSAL.md` | `da147f40d4dc9bd3b30f29ae6c46afc507b7f4fc4d7449acaae81d87eeae141a` |
| `talma_r4/RESULTS.md` | `44e0e1752e84ecf2b608cd3749b50c221d40a2ce46b50220c2ac1dbd451b44ef` |
| `talma_r4/check-step.sh` | `e980475d020b50b2c969fb83976f6d0952f6c5906b39fce3dd87d173db960013` |
| `talma_r4/test/ci_policy.py` | `1597d54ceb74f4bd112e6521dd1b3ea1b7eb292a099732cf3d15ec5c46b72e33` |
| `talma_r5/PROPOSAL.md` | `7e2da96d1e5056f8bc5e4046f507a23325dfda9a471bf9ea5c29e31ef421f099` |
| `talma_r5/RESULTS.md` | `3b6547fff4de641ff69f7e4ea02e899129affc4d7b9f6380b1720349122b7aaf` |
| `talma_r5/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_r5/run.sh` | `83bddeb44b9ba61f1f60eadd3ff8d74b8ad06f7a445bc645b5b20e700207dc49` |
| `talma_r5/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_r5/test/bt3.talma` | `2b4187c2084cc997b958ae0c625093bf83c9af55c83f9562d4514c85d7445ad6` |
| `talma_r5/test/btree_fold_order.talma` | `a01779d67064d7fd9c22acbf3d41f7fc7000580d49a0d8f232678b2b67619ede` |
| `talma_r5/test/champ_collision_trap.talma` | `92742ca12727c5c2356799c95a29f55b30d0b25eb362d0ad5475a9bd31c2a824` |
| `talma_r5/test/champ_map_ops.talma` | `d00e28d678c9a854e0533646fd68c176980c2273e0173ec537ba4e21da2ad8be` |
| `talma_r5/test/champ_n12.talma` | `cf34a7cb850231b4c74febfd44046d69b1d5588c5c83ca00366217e67c408096` |
| `talma_r5/test/champ_set_ops.talma` | `fb111e09dee08fc2db7591798169a0b1cab0cdd3db187c29c3298cc958826d63` |
| `talma_r5/test/champ_set_t5.talma` | `ba1d79d61fee51601065419c2d97ed19736e5278eebb87c0276ceb1c1687fb18` |
| `talma_r5/test/champ_t5.talma` | `906fb59b89d0c6fe1185302d10fa6fcb828eea76cec4be2e0be1bffd5891ee0c` |
| `talma_r5/test/ci_policy.py` | `863959f4809bca7d8ccae42dada552f59ad2653e8116016a822ca3f8360f39ed` |
| `talma_r5/test/decision_check.py` | `0adbab5f3aafcbefd9b5640c4aaed8323528c7595829498d8f17bd417364d8cf` |
| `talma_r5/test/diagnostics/champ_collision_leak/README.md` | `3ccfefbaa64c275422a6b01e199a20c405082a93429c5174fd52f5e5c6c0818d` |
| `talma_r5/test/diagnostics/champ_collision_leak/bs3.talma` | `fbd63dc4090786e5362e15ceb1f6fe540e60ab918a692bd2269e86fb5c81ce49` |
| `talma_r5/test/diagnostics/champ_collision_leak/champ_map_draft.talma` | `8c4c5bb6ba634d5971a00b586b9a619cacf9bf08ac7a9e711b8729b266ad58ba` |
| `talma_r5/test/hash_contract.talma` | `ef4f9c17e042652adbb4b06cc7bb3e33460dd25073d1706fe6adbc24628ae272` |
| `talma_r5/test/i64_64.talma` | `87eda4967bae5dbbfe95cc493a8de73846e2a83dfb9c24ec91a583c9ee8eb3c6` |
| `talma_r5/test/miss_lookup.talma` | `9e960be5e955fd91307866c855c115e81bc259e1b6f5c4b2197f4690524ce7a3` |
| `talma_r5/test/pre_root_check.py` | `4d39a886f955030da0d27c7ab0ec7917e7676312c6e8d399c55c513913c88c51` |
| `talma_r5/test/proxy/avl_map_bench.talma` | `efcb2ebb323e1e52a3546d6c0453b7f24da2aba7e963a92fef9e0fc7031d0d02` |
| `talma_r5/test/proxy/avl_set_bench.talma` | `468c3f3566a287aed59ddb7e6b75b3f9df0b70459ce07dcdaafeeaaa2a4ed41d` |
| `talma_r5/test/proxy/btree_map_bench.talma` | `e4d84d2b1ea43059e87d6a38c41dd4632dee5e4dc10b0c88230b2d65e59ba9e9` |
| `talma_r5/test/proxy/btree_set_bench.talma` | `a1c93b1921488fbb53022f7c349f64dd5c6033e516e3ab3da6e864f8922a9cb2` |
| `talma_r5/test/proxy/champ_map_bench.talma` | `3f4639bba4265420e687d7ba4835a53582b1d77de4c635622f3215f508491735` |
| `talma_r5/test/proxy/champ_set_bench.talma` | `8b7ce007a105e4ea02d9ae7b2bb089ac77747dd19a6d1295890e556374674686` |
| `talma_r5/test/proxy/control_bench.talma` | `74af5d9966e67d755f55f7849c1650e33b3b737ba91b669c7c48fc57bed9690c` |
| `talma_r5/test/proxy/lib/std/r5gen.talma` | `ed9aec159732dfd27d699b2877f4af948a4108cc72684aee81a2e6b9fd360b7e` |
| `talma_r5/test/remove.talma` | `e9278997a88fe9d27f8e3b486f753f33a22e7189becd83f4c721d34160c03b0d` |
| `talma_r5/test/set_fold12.talma` | `5bd2bef840788eaee058760647d1c860deb84be029c57b44551d4efa5fa38a32` |
| `talma_r5/test/set_ins64.talma` | `ea49918e77f2a668bb3912735f30133c170271ca15f00434d6db5734727a6b6d` |
| `talma_r5/test/set_ins64_fold.talma` | `adb2256e0149e16fa4cab78c9852eac26934e2dea1014db7d5da3032aa9b1c6d` |
| `talma_r5/test/set_small.talma` | `c79a37e6e9888f2c13b35c8419d8d6747caa476f2cf875b31d073ed05b9c00c1` |
| `talma_r5/test/set_v64.talma` | `357b967900492702192f186387f66a8edb5ef67d4c95ed9f88262ffea6202235` |
| `talma_r5/test/update.talma` | `47f2347def3955ae9a284b767fde0aabdb5bda2d1bafed575f920c5861f8b260` |
| `talma_r5/test/v64_asc.talma` | `71f22a76a2a15d62ce39b666596020fa3b57c07e40283918199bd9e03ea78c44` |
| `talma_r5/test/v64_desc.talma` | `20c2b208a9d6edb5632d84ab277d08ddfdfc9792f051a348391138e882e9dfd0` |
| `talma_r5/test/v64_mix.talma` | `5b87f1728c498456150a340dd1229b7b6334319476460bbc159e66433a3bb1af` |
| `talma_r5/test/v64_str.talma` | `cf66d0bc92fbd178a717b57b44084598c33d081b8c0c10baa0f5d227b13f0d47` |
| `talma_r5/test/verify_empty.talma` | `02ac049a1f88bf8b3fffa3e79cdc2a36d65ed98765b76a9fb0f78709c80c33e7` |
| `talma_r5/test/verify_i64_12.talma` | `6f5d1bd07b1372119bfb111e45600484bad9a56d559da0c8fbc9d0eadf438d69` |
| `talma_r5/test/verify_i64_64.talma` | `c0ef0594f497757e1b1b46e366f65bd86428b79680db3770c15a0ee184b7fe4d` |
| `talma_r5/test/verify_seq.talma` | `01b9aba325ec22f6c63ff6d09275ee30a41473b8628a6331a4b9e4ae0fdc0e1b` |
| `talma_r5/timing.tsv` | `fe17370782368d162264f3e186a0888a336679bbdb0fb3c6e1ac3708f64016b8` |

r5 makes no compiler source or behavior change; fixed point (5)/(8) and self-reproduction hold. The R5e fire-on-fault and R5d before-failing arms, plus prototype-construction notes, are recorded in the fire-on-fault table below.

## Exact inherited gate adaptations in `talma_r5/check-step.sh`

1. Header/labels corrected to actual lines: `SRC="$ROOT/talma_r5/src/compiler.talma"`, `PARENT_FROZEN="$ROOT/talma_r4/frozen.clif"`, banner `talma_r5 step check (measured map/set alternatives and T18 reuse re-probe; bootstrap from talma_r4/frozen.clif)`, step (1) `build P (r4) from talma_r4/frozen.clif`, steps (2)-(7) r5 child/r4 parent labels; gate (5) reports `same`.
2. 37 seed comparisons retargeted from `talma_r4/frozen.clif` to `talma_r5/frozen.clif`; R1SEED/R2SEED/R3SEED/R4SEED/O5SEED/O6SEED keep tier paths; r4 block identity checks intact.
3. Current-doc/CI retargets in O5d/R1e/R2f/R3f/R4f: README/BENCHMARKS/PERFORMANCE_DISCIPLINE/BACKEND_ASSEMBLER_NOTE/archive README/CI positive gate tokens moved to r5; negative CI check carries no `bash talma_r4/check-step.sh`; frozen-record tokens (`linux-glibc-aarch64`, POLICY/STRUCTURE-REGISTRY/NUMERIC-COMPARATOR/OWNED-STORAGE/FAILURE-CHANNEL, `talma_prereqs/lib/`, `std/pre/`) kept.
4. O6d and inherited R2f/R3f/R4f `ci_policy.py` invocations retargeted to `talma_r5/test/ci_policy.py`; r5 hash added after unchanged r4 line; stale-gate mutation replaces r5 gate with r4 gate.
5. R1b/R1d registry invocations use scratch empty root `$SCRATCH/r1_emptyroot` and copied marker `$SCRATCH/r1_emptyroot/std/pre/README.md`; old-root/module-name collision arms keep existing scratch paths.
6. Inherited R2c/R3c/R3f/R4c/R4f no-`.talma` find checks replaced by `python3 "$ROOT/talma_r5/test/pre_root_check.py" --root "$ROOT"` pinning exact five prototype modules and unchanged README marker; affected info strings updated.
7. All inherited R2/R3/R4 checks, R2_HASHES/R3_HASHES/R4_HASHES, old-root 33-entry manifest pins, model corpus, platform gate, and closure checks remain unchanged and green.

## Fire-on-fault and before-failing table

| arm | mechanism | required failure | observed |
|---|---|---|---|
| R5b decision record | scratch mutation of fail-closed/collision/B-tree/hash/margin/r10/tools/falsifier/non-claims tokens | `DECISION CHECK FAIL` | all record mutations rejected |
| R5c proxy canonical equality | scratch `r5gen.talma` checksum constant mutation compiled into AVL bench only | `R5-CANON` mismatch vs control | mutated `R5-CANON` differed from control and arm rejected it |
| R5c B-tree fold order | scratch `btree_map.talma` `btFoldNode` leaf arm skips callback | `btree_fold_order` nonzero | fixture failed under module mutation |
| R5c B-tree lookup/query | scratch `btree_map.talma` leaf hit returns `none` | `bt3` nonzero | fixture failed under query mutation |
| R5c B-tree split | scratch `btree_map.talma` root split promotes wrong median key/value | `verify_i64_12` nonzero | fixture failed under split mutation |
| R5c B-tree remove | scratch `btree_map.talma` remove leaf does not clear live bit | `remove.talma` nonzero | fixture failed under remove mutation |
| R5c CHAMP occupancy/bitmap | scratch `champ_map.talma` rank popcount branch forced 0 | `champ_n12` nonzero | fixture failed under occupancy mutation |
| R5c CHAMP remove | scratch `champ_map.talma` presence check forced absent | `champ_map_ops` nonzero | fixture failed under remove mutation |
| R5c hash contract | scratch `hash.talma` prime constant mutated | `hash_contract` nonzero | fixture failed under hash constant mutation |
| R5c CHAMP collision trap | scratch `champ_map.talma` `exit 136` changed to `exit 0` | trap fixture not exit 136 | trap arm rejected mutated guard |
| R5d before-failing | scratch parent-like path set lacks r5 records/modules/validators | `R5 PRESENCE FAIL`, `PRE ROOT CHECK FAIL`, `DECISION CHECK FAIL: missing decision record` | all three diagnostics observed |
| R5e pre_root validator | scratch extra/missing module, hash drift, `map.talma` name collision | `PRE ROOT CHECK FAIL` | all four mutations rejected |
| R5e decision validator | scratch fail-closed token removal | `DECISION CHECK FAIL` | mutated record rejected |
| R5e CI policy | scratch stale r5 gate replaced by r4 gate | `CI POLICY FAIL` | stale-gate mutation rejected |

## Gate and CI evidence

- `bash talma_r5/check-step.sh`: exit 0, final line `all checks passed (.clif size: 1111902 bytes)`; gate artifact 15603 lines, 897996 bytes, sha256 `0dfeb2fdc0f23004bca5d108ae8f2a3aa08bc401cf57ec83e69d832ef3293baa`, mode 755, `bash -n` clean; R5c T18 control observed `store.i64=2 exit=7`; R5e named fault arms observed rejected; R5f exact-row hash pins and docs/CI tokens observed green.
- `bash assembler/check-step.sh`: exit 0, `assembler checks passed`.
- `bash talma_o6/check-platform.sh`: exit 0, `check-platform: all checks passed host=linux-glibc-x86_64`.
- `decision_check.py` `DECISION CHECK OK`; `pre_root_check.py --root .` `PRE ROOT CHECK OK`; `ci_policy.py` `CI POLICY OK`.
- `talma_r4/check-step.sh` facts: 15212 lines, 863112 bytes, sha256 `e980475d020b50b2c969fb83976f6d0952f6c5906b39fce3dd87d173db960013`; `talma_r4/FREEZE_READINESS.md` sha256 `c4ba3fadacdbb53e7074b25ca4dfa639f36c89643b1e91938ca6b76977aeb92d`.
- CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler check, `bash talma_r5/check-step.sh`; `platform-arm64` on `ubuntu-24.04-arm` runs `bash talma_o6/check-platform.sh`; both 15-minute timeouts, correctness only, no quiet-machine timing assertion.

