#!/usr/bin/env python3
import sys, re
src = open(sys.argv[1]).read()

# add externfunc decls after the existing ones
decls = ";@externfunc talmaCountInc () -> i64\n;@externfunc talmaCountDec () -> i64\n"
# insert after last existing externfunc line
lines = src.split("\n")
out = []
inserted = False
for i, ln in enumerate(lines):
    out.append(ln)
    if not inserted and ln.startswith(";@externfunc") and (i+1 >= len(lines) or not lines[i+1].startswith(";@externfunc")):
        out.append(decls.rstrip("\n"))
        inserted = True
src = "\n".join(out)

def patch_fn(src, fn, counter):
    # find function header, inject sig/fn after the '{' and a call after 'block0(...):'
    pat = re.compile(r"(function %"+fn+r"\(i64\) -> i64 tail \{\n)")
    def repl(m):
        return m.group(1) + f"    sig90 = () -> i64 system_v\n    fn90 = %{counter} sig90\n"
    src, n = pat.subn(repl, src)
    assert n == 1, f"{fn} header not found ({n})"
    # inject call after first block0(v0: i64): in that function
    # do it positionally: find the function span
    start = src.index(f"function %{fn}(")
    end = src.index("\n}", start)
    span = src[start:end]
    span2 = re.sub(r"(block0\(v0: i64\):\n)", r"\1    v900 = call fn90()\n", span, count=1)
    assert span2 != span, f"{fn} block0 not found"
    return src[:start] + span2 + src[end:]

src = patch_fn(src, "talmaIncRc", "talmaCountInc")
src = patch_fn(src, "talmaDecRc", "talmaCountDec")
open(sys.argv[2], "w").write(src)
print("patched OK")
