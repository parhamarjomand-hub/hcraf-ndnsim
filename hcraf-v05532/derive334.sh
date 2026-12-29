#!/bin/bash
set -euo pipefail
# Exact verified v0.55.29 chain; no study program is executable by this release.
echo '09e0aee4f63cb58d72abbc3eef3731c22946be004f7a0796a478ce2712d52e92  hcraf-v05529/derive331.sh' | sha256sum -c -
/bin/bash hcraf-v05529/derive331.sh
python3 -B - <<'PY334'
import hashlib,json,pathlib
r=pathlib.Path('v282_source');s=pathlib.Path('hcraf-v05532');m=r/'MANIFEST278.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
obj=json.loads(m.read_bytes())
actual={str(p.relative_to(r)):sha(p) for p in r.rglob('*') if p.is_file() and p!=m and '__pycache__' not in p.parts}
need(obj['version']=='0.55.29' and actual==obj['files'],'EXACT V331 RELEASE MEMBERS')
p=r/'build282.sh';need(sha(p)=='839441c2fec5200c5abb3705050ea08ec36e88f93a0ed225de3a7e6a005aff77','V331 BUILD SCRIPT PIN')
t=p.read_text()
a='python3 -B /release282/overlay329.py install episode_sources/ns-3 "$PWD" v282_result/OVERLAY329.json'
b='python3 -B /release282/overlay331.py verify episode_sources/ns-3 v282_result/OVERLAY329.json v282_result/COMPILE329.json'
need(t.count(a)==t.count(b)==1,'EXACT BUILD ANCHORS')
t=t.replace(a,a+'\npython3 -B /release282/queue334.py install episode_sources/ns-3 v282_result/QUEUE334_SOURCE.json')
t=t.replace(b,'''# Preserve exact old source inventory for the hard-denial study ELF check.
fixture=episode_sources/ns-3/scratch/hcraf-queue334.cc
test -f "$fixture"
mv "$fixture" "$fixture.v334hold"
''' + b + '''
mv "$fixture.v334hold" "$fixture"
# Only the fixed, input-free, non-study fixture is invoked.
python3 -B /release282/queue334.py run episode_sources/ns-3 v282_result/QUEUE334_NATIVE.json
'''.rstrip())
need(t.count('queue334.py run')==1 and 'run-suite' not in t and 'stage-pool episode_sources' not in t,'NO STUDY PATH')
p.write_text(t)
diag=r/'diagnostic282.py';d=diag.read_text()
need(d.count('train84_compile_only_319')==4,'PREVIOUS DIAGNOSTIC INTENT SCOPE')
diag.write_text(d.replace('train84_compile_only_319','queue334_input_free_fixture_only'))
for n in ('queue334.py','hcraf-queue334.cc'):
 need(not (r/n).exists(),'SOURCE COLLISION');(r/n).write_bytes((s/n).read_bytes())
(r/'WORKFLOW_REF282.txt').write_text('parhamarjomand-hub/hcraf-ndnsim/.github/workflows/hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.32.yml@refs/heads/main\n')
obj.update(version='0.55.32',status='PROTECTED_INPUT_FREE_LEGACY_QUEUE_FIXTURE_ONLY')
obj['files']={str(p.relative_to(r)):sha(p) for p in r.rglob('*') if p.is_file() and p!=m and '__pycache__' not in p.parts}
m.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
print('SEALED V334 DIAGNOSTIC RELEASE',sha(m))
PY334
/bin/bash "$GITHUB_WORKSPACE/v282_source/build_context288.sh" "$GITHUB_WORKSPACE/v282_source"
python3 -B v282_source/queue334.py test
