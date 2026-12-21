import re,sys
path=sys.argv[1]
try: text=open(path,encoding='utf-8').read()
except OSError as e: print(f'CI POLICY FAIL: cannot read {path}: {e}'); sys.exit(1)
def fail(m): print(f'CI POLICY FAIL: {m}'); sys.exit(1)
lower=text.lower()
for bad in ('continue-on-error','qemu','emulat','cross-compil','perf_counter','date +%s','wall-clock','wall clock'):
    if bad in lower: fail(f'forbidden token present: {bad}')
lines=text.splitlines()
for line in lines:
    if re.match(r'^\s*if\s*:',line): fail(f'disabled or conditional step: {line.strip()}')
if not any(l.strip()=='on:' for l in lines): fail('missing on: trigger block')
if not any(re.match(r'^  push:\s*$',l) for l in lines): fail('missing push trigger')
if not any(re.match(r'^  pull_request:\s*$',l) for l in lines): fail('missing pull_request trigger')
try: ji=next(i for i,l in enumerate(lines) if l.rstrip()=='jobs:')
except StopIteration: fail('missing jobs: block')
jobs={}; cur=None; buf=[]
for line in lines[ji+1:]:
    if not line.strip() or line.lstrip().startswith('#'): continue
    if not line.startswith(' '): break
    m=re.match(r'^  ([A-Za-z0-9_-]+):\s*$',line)
    if m:
        if cur is not None: jobs[cur]=buf
        cur=m.group(1); buf=[]
    elif cur is not None: buf.append(line)
if cur is not None: jobs[cur]=buf
want={'check':('ubuntu-latest','bash talma_x7/check-step.sh'),'platform-arm64':('ubuntu-24.04-arm','bash talma_o6/check-platform.sh')}
if set(jobs)!=set(want): fail(f'jobs differ: got {sorted(jobs)}, expected {sorted(want)}')
for job,(runner,gate) in want.items():
    block=jobs[job]
    runs=[m.group(1).strip() for l in block for m in [re.match(r'^    runs-on:\s*(.+?)\s*$',l)] if m]
    if runs!=[runner]: fail(f'job {job} runs-on is {runs}')
    tos=[m.group(1).strip() for l in block for m in [re.match(r'^    timeout-minutes:\s*(.+?)\s*$',l)] if m]
    expected_timeout='20' if job=='check' else '15'
    if tos!=[expected_timeout]: fail(f'job {job} timeout-minutes is {tos}')
    steps=[]; cur=None
    for l in block:
        if l.startswith('      - '):
            if cur is not None: steps.append(cur)
            cur=[l[len('      - '):]]
        elif cur is not None: cur.append(l.strip())
    if cur is not None: steps.append(cur)
    norm=[' '.join(p.strip() for p in s if p.strip()) for s in steps]
    exp=['uses: actions/checkout@v4','uses: dtolnay/rust-toolchain@master with: toolchain: 1.99.1','run: cargo build --release --locked --manifest-path assembler/Cargo.toml','run: bash assembler/check-step.sh',f'run: {gate}']
    if norm!=exp: fail(f'job {job} steps differ: got {norm}')
print(f"CI POLICY OK: jobs={','.join(sorted(jobs))} runners={','.join(want[j][0] for j in sorted(want))}")
