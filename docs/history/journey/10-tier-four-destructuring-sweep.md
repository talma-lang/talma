# Chapter 10. Tier four, destructuring sweep

T4 is the dogfood half of the pair T3 began.

T3 introduced positional destructuring let and used it in one site, the existence proof. T4 walks the rest of the compiler and converts every multi-return-unpack to use the new form. No new feature. No surface change. No IR change. The same shape T2 had against T1's `switch` introduction, applied this time to T3's destructuring introduction.

This is the second instance of the introducer-then-dogfood rhythm in the chain, and the first time the rhythm shows up the way the methodology imagines it (T2's introducer was T1, which carried so much else that "T1 introduces switch" did not feel like a feature). With T3 and T4, the pattern is naked: one tier adds a feature; the next tier spreads it.

## The before-and-after, qualitatively

T1's emitter threads its `CodeWriter` as a value, so any operation that needs a fresh value-id has to unpack a tuple-of-state-and-result. The shape T1 introduced and that lived through T2 and most of T3:

```talma
(let p (cw-fresh-v cw)
  (let cw0 (get-field p 0)
    (let r (get-field p 1)
      ... body using cw0 and r)))
```

Three lines of bookkeeping per multi-return call. The `p` binding exists only to be destructured by hand. T3 introduced the form that collapses this to:

```talma
(let (cw0 r) (cw-fresh-v cw)
  ... body using cw0 and r)
```

T4 sweeps the codebase and converts every site where the pattern applies. The `p` intermediate disappears; the two-line manual unpack disappears; what remains is one line per fresh-value step.

## How many sites is "every site"

Different ways of counting give different answers, and the journey has no incentive to pick one. The commit message names roughly twenty-five *structural* sites, the distinct functions in which the pattern occurs. The code-shape count is closer to eighty: instances of the manual three-step unpack across the whole emitter and parser. The README quoted the larger number when it framed the work; the commit message reported the smaller one when it tallied what got touched. Both are accurate at their level of granularity.

What the source after T4 freeze records:

- Eleven instances of `(let p (cw-fresh-v ...))` in T3's source. One in T4's. The remaining one is in a place where the `p` intermediate is read by name later (not destructured), which is the explicit out-of-scope case the README named.
- Two destructuring uses in T3's source. Eighty-two in T4's.
- `get-field` calls drop from 269 to 129. About half disappear with the conversion, because each manual three-step unpack contained two `get-field`s that become implicit in the destructure.

The numbers are reported here only because the disappearance of `get-field` calls is a concrete trace of what changed. None of these counts are a measure of T4's size or success. The success criterion is that fixed-point holds and the smoke tests pass; the numbers are texture.

## A side benefit the implementer noticed during the sweep

The mechanical conversion was not the whole story. While walking the parser and lexer, the implementer noticed that several conversions could go further than the rule of thumb suggested, by removing not just the `p` intermediate but also a layer of accessor calls.

The pattern in question shows up in `parse-list-go`, `parse-unit-go`, and `tokenize-go`. T1's source threads parser results as a `(pp ...)` tuple, with `pp-node` and `pp-next` as the accessors. The pre-T4 shape:

```talma
(let p (parse-expr toks i)
  (let next (pp-next p)
    (let node (pp-node p)
      ... body)))
```

The straight conversion under T4's rule would have been:

```talma
(let (next node) (... an accessor pair...) ...)
```

But there is no helper that returns `(next, node)`. The accessors `pp-next` and `pp-node` exist as separate functions wrapping `(get-field p 1)` and `(get-field p 2)`. The conversion that fell out of T4 was different:

```talma
(let (parse-status next node) (parse-expr toks i)
  ... body)
```

The destructure binds the tuple's slots directly, dropping the `pp-next` and `pp-node` calls entirely. Three sites came out this way. The CLIF output is a few lines shorter as a result, because the eliminated wrapper-accessor calls do not appear in the lowered output.

This is worth flagging not because the .clif win matters (six lines on a 9000-line file is nothing) but because it is the kind of opportunity a mechanical conversion does not see. The rule of thumb said "convert manual unpacks to destructures." The deeper observation said "and notice when a destructure makes wrapper accessors redundant." T4's source is shorter than T1's source, despite T3 having added the destructuring machinery to the compiler and T4 not removing it. The shorter version is the one you get when the sweep is done with eyes open rather than as a `sed` script.

## Out of scope, and one site that stayed manual

T4 deliberately left some sites alone. The README names two categories:

**Sites that read the intermediate by name.** If the code is `(let p (foo) (let cw0 (get-field p 0) ...some-call-using-p... ))`, the `p` binding is load-bearing on its own; throwing it away after destructuring would change the program. T4 only converts sites where every reference to the intermediate is `(get-field p N)`.

**Patterns that are not multi-return unpacks at all.** Some `let` chains look syntactically similar but bind successive values in a small computation. Those are fine as they are; destructuring would not apply.

In both cases the principle is the same as T2's: convert a site only when destructuring is unambiguously the better shape. If the conversion changes the meaning, leave it.

## What did not break, again

T4 surfaced no byte-identicality bugs and no logic bugs. The reasons are the same as T2's, almost word for word:

- The conversion is mechanical. Each site has one canonical rewrite.
- The IR did not change. T3 already produced the right `TLet` chains for destructuring; T4 just makes more of them.
- The fixed-point check is sensitive to compiler-disagreement-with-itself, not to whether the source uses destructuring or manual unpacks.

The one thing T4 *did* surface, mildly, was that the side-benefit accessor elimination on three parser sites required the implementer to look at each conversion individually rather than globally. That is texture, not a bug. A mechanical sweep run blind would have produced a correct but slightly worse-shaped T4; the actual T4 caught the additional cleanup because the implementer was reading every site, which is what tier discipline is supposed to enforce.

## The fixed-point check

Standard shape:

1. T3.A compiles `talma_tier4/src/compiler.talma` to T4's CLIF.
2. The assembler turns that CLIF into T4.A.
3. T4.A compiles the same source to a second CLIF, building T4.B.
4. The two CLIFs are byte-identical.

The bootstrap wrinkle from Chapter 9 does not apply. T3 already accepts every form T4's source uses, because T4 introduces no new form. T3.A can compile T4's source directly. This is the normal shape for a dogfood tier.

When step 4 holds, T4 freezes. Snapshot `frozen.clif`. Tag `tier4-frozen`. T3 stays in tree alongside T4, accumulating like every other tier from T2 onward.

## What the rhythm looks like once you have seen it twice

Two introducer-dogfood pairs are now in tree. T1 and T2: switch in the IR, then bulk source rewrite to use it. T3 and T4: destructuring let in the surface, then bulk source rewrite to use it.

The pairs do not have identical shapes. T1's introduction was tangled with T1 being the first tier of the language at all; the "introducer" half was huge. T3's introduction was small and clean: a single localized desugaring. T2's sweep covered seven structural sites; T4's covered roughly twenty-five. T2 had a borderline case that revealed a documented disagreement between README and source (the 2-way if-chain conversions, named in Chapter 8); T4 has no such case but did have an opportunistic deeper cleanup.

What is consistent across both pairs:

- The introducer tier proves the feature works at a single dogfood site.
- The sweep tier exercises the feature across the codebase, and is mechanical to the extent the rewrite is a known transformation.
- Both tiers freeze independently; neither subsumes the other.
- The fixed-point check is sensitive to compiler self-disagreement, not to source shape, so a clean mechanical sweep tends to be quiet.

The rhythm is now visible enough to refer to without re-explaining each time. The next chapter watches a much messier arc: T5 was not one tier, did not stay one feature, and split twice while in flight. The neat rhythm of T1/T2 and T3/T4 is the calm part of the chain. The rest is more interesting.

---

The next chapter takes on T5a, T5b, T5c, and T6 as one arc: a renaming, a vocabulary migration, the reintroduction of `data` in a new role, and the bulk dogfood that follows. The mid-arc reframings are part of the story.
