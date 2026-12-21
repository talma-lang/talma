#!/usr/bin/env python3
import hashlib,pathlib,sys,argparse
MODULES={
 'hash.talma':'1f36f5acaa742de8d6c20aaa8e51e90109d0cbde110896c09f553417a64d2bc0',
 'btree_map.talma':'077a2832ab7a4da73ed2eb53eaa5431ff9283e387249f5fec3ac3094b0a96ab7',
 'btree_set.talma':'6fb947f031a6a6c3f95a5521c177cc7c063fdc2ef2c3e968735767d410c79fa3',
 'champ_map.talma':'fb2364259e96faa3f7fa3873afdc53be889ec9cdb22af4bf57cec9fd078ea561',
 'champ_set.talma':'17f4e6118462dd7dcfec58500822be69d033e015148ef74ca5cbe2c792dce26b',
}
README='8700ddb9488cdfcb3dbf509c43586a6fa30e43d83d38b379c175c2f4d0e6fd40'
ap=argparse.ArgumentParser(); ap.add_argument('--root',required=True); a=ap.parse_args()
root=pathlib.Path(a.root); pre=root/'talma_prereqs/lib/std/pre'
try:
    files=sorted(p.name for p in pre.iterdir() if p.is_file())
except Exception as e:
    print('PRE ROOT CHECK FAIL:',e); sys.exit(1)
expect=sorted(list(MODULES)+['README.md'])
if files!=expect:
    print('PRE ROOT CHECK FAIL: prototype module set differs:',files); sys.exit(1)
for n,h in MODULES.items():
    got=hashlib.sha256((pre/n).read_bytes()).hexdigest()
    if got!=h:
        print('PRE ROOT CHECK FAIL: hash drift',n,got); sys.exit(1)
got=hashlib.sha256((pre/'README.md').read_bytes()).hexdigest()
if got!=README:
    print('PRE ROOT CHECK FAIL: README marker hash drift',got); sys.exit(1)
existing={'args','bytes','dir','env','io','path','stat','sys','array','buffer','compare','error','fallible','map','option','result','set','sort','os'}
for n in MODULES:
    if n[:-6] in existing or n.split('.')[0] in existing:
        print('PRE ROOT CHECK FAIL: module-name collision',n); sys.exit(1)
print('PRE ROOT CHECK OK')
