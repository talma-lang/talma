#!/usr/bin/env python3
import pathlib,re,sys
if len(sys.argv)!=2: print('DECISION CHECK FAIL: usage'); sys.exit(1)
p=pathlib.Path(sys.argv[1])
if not p.is_file(): print(f'DECISION CHECK FAIL: missing decision record: {p}'); sys.exit(1)
t=p.read_text(encoding='utf-8'); n=re.sub(r'\s+',' ',t).lower()
req=['## 1. status and scope','## 2. named tool requirements','## 3. prototype name contracts and talma_r10 registry amendments','## 4. b-tree contract','## 5. champ contract','## 6. proxy workloads and record','## 7. t18 reuse re-probe record','## 8. verdict and replacement trigger','## 9. compiler-change trigger and falsifiers','## 10. non-claims','frozen by `talma_r5`','no compiler change','fail-closed','exit 136','full hash','collision','talma_r9','compiler/rc ownership tier','b = 4','tombstone','fnv-1a','4-bit','occupancy','10%','replacement trigger','talma_r10','output equality','no phase-2 tool benchmark','falsifier','measured','derived','hypothesis','contract','arbitrary collision bucket','bdu','bjq','named tool requirement']
for tok in req:
    if tok.lower() not in n: print(f'DECISION CHECK FAIL: missing required token: {tok}'); sys.exit(1)
if 'arbitrary collision bucket' in n and 'not implemented in r5' not in n:
    print('DECISION CHECK FAIL: arbitrary bucket claim without deferral'); sys.exit(1)
print(f'DECISION CHECK OK: {p} ({len(t.encode())} bytes)')
