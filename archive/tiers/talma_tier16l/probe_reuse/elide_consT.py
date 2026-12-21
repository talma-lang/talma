#!/usr/bin/env python3
# Simulate M2-elision extended to the consT tail accessor: rewrite consT's body
# from `load v0+16 ; return_call talmaIncRc(v1)` to `load v0+16 ; return v1`.
import sys, re
src = open(sys.argv[1]).read()
start = src.index("function %consT(")
end = src.index("\n}", start)
span = src[start:end]
span2 = span.replace("    return_call fn0(v1)", "    return v1")
assert span2 != span, "consT body not matched"
open(sys.argv[2], "w").write(src[:start] + span2 + src[end:])
print("consT inc elided")
