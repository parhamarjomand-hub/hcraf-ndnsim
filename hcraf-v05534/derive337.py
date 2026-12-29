"""Derive from exact verified v0.55.33 release, replace only Queue repair."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys,importlib.util
PIN='29ee5a1f68ad20c883cec6f36799ebce27754a11473b0a4ea63eea07813d81eb'
REF='parhamarjomand-hub/hcraf-ndnsim/.github/workflows/hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.34.yml@refs/heads/main'
def need(b,m):
 if not b:raise ValueError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def seal():
 p=Path('hcraf-v05533/derive335.py');need(sha(p)==PIN,'v335 derivation pin')
 spec=importlib.util.spec_from_file_location('derive335',p);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 e=os.environ;req={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'parhamarjomand-hub/hcraf-ndnsim','GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','DIAGNOSTIC_ONLY':'true','GITHUB_WORKFLOW_REF':REF,'GITHUB_WORKSPACE':str(Path.cwd())}
 need(all(e.get(k)==v for k,v in req.items()),'PRE-DERIVATION CONTEXT');need(re.fullmatch('[1-9][0-9]*',e.get('GITHUB_RUN_ID','')) and re.fullmatch('[a-f0-9]{40}',e.get('GITHUB_SHA','')) and e.get('GITHUB_WORKFLOW_SHA')==e['GITHUB_SHA'],'PRE-DERIVATION RUN IDENTITY')
 prefix,body,checks=old.partition();subprocess.run(['/bin/bash'],input=prefix,text=True,check=True);subprocess.run([sys.executable,'-B','-'],input=body,text=True,check=True)
 r=Path('v282_source');m=r/'MANIFEST278.json';obj=json.loads(m.read_bytes());actual={str(p.relative_to(r)):sha(p) for p in r.rglob('*') if p.is_file() and p!=m and '__pycache__' not in p.parts}
 need(obj['version']=='0.55.33' and actual==obj['files'] and (r/'WORKFLOW_REF282.txt').read_text()==old.REF+'\n','exact previous release membership')
 need(obj['execution_authorized'] is False and obj['study_execution_authorized'] is False,'study locks')
 p=r/'build282.sh';t=p.read_text();a='python3 -B /release282/queue334.py install episode_sources/ns-3 v282_result/QUEUE334_SOURCE.json';b='''# Preserve exact old source inventory for the hard-denial study ELF check.
fixture=episode_sources/ns-3/scratch/hcraf-queue334.cc
test -f "$fixture"
mv "$fixture" "$fixture.v334hold"
python3 -B /release282/overlay331.py verify episode_sources/ns-3 v282_result/OVERLAY329.json v282_result/COMPILE329.json
mv "$fixture.v334hold" "$fixture"
# Only the fixed, input-free, non-study fixture is invoked.
python3 -B /release282/queue334.py run episode_sources/ns-3 v282_result/QUEUE334_NATIVE.json'''
 need(t.count(a)==t.count(b)==1,'exact prior build anchors');t=t.replace(a,'python3 -B /release282/queue337.py install episode_sources/ns-3 v282_result/OVERLAY329.json v282_result/QUEUE337_SOURCE.json').replace(b,'python3 -B /release282/queue337.py verify-run episode_sources/ns-3 v282_result/QUEUE337_SOURCE.json v282_result/QUEUE337_NATIVE.json');need('queue334.py' not in t and 'run-suite' not in t and 'stage-pool episode_sources' not in t,'no legacy fixture or study path');p.write_text(t)
 d=r/'diagnostic282.py';s=d.read_text();need(s.count('queue334_input_free_fixture_only')==4,'exact previous intent scope');d.write_text(s.replace('queue334_input_free_fixture_only','queue337_input_free_fixture_only'))
 for n in ('queue337.py','queue-binding337.hpp','hcraf-queue337.cc'):
  need(not (r/n).exists(),'source collision');(r/n).write_bytes((Path('hcraf-v05534')/n).read_bytes())
 (r/'WORKFLOW_REF282.txt').write_text(REF+'\n');obj.update(version='0.55.34',status='PROTECTED_INPUT_FREE_QUEUE_REPAIR_ONLY');obj['files']={str(p.relative_to(r)):sha(p) for p in r.rglob('*') if p.is_file() and p!=m and '__pycache__' not in p.parts};m.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n');print('SEALED V337 DIAGNOSTIC RELEASE',sha(m))
 need(checks.count('python3 -B v282_source/queue334.py test\n')==1,'prior parser anchor');return checks.replace('python3 -B v282_source/queue334.py test\n','python3 -B v282_source/queue337.py test\n')
def main():
 checks=seal();subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
if __name__=='__main__':main()
