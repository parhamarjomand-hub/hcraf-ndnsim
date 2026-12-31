"""Reproduce the exact previously successful v41 compile derivation; capture is separate."""
import os,sys,json,hashlib,subprocess,importlib.util,re
from pathlib import Path
REPO='parhamarjomand-hub/hcraf-ndnsim'
LABEL='hcraf-stage1am-f3-p12r-g3-v0.55.55.yml'
REF=REPO+'/.github/workflows/'+LABEL+'@refs/heads/main'
def need(x,m):
 if not x:raise ValueError(m)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def replace(s,a,b):
 need(s.count(a)==1,'unique derivation anchor');return s.replace(a,b)
def context():
 e=os.environ;need(all(e.get(k)==v for k,v in {'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':REPO,'GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','DIAGNOSTIC_ONLY':'true','G3_CAPTURE_ONLY':'true','GITHUB_WORKFLOW_REF':REF,'GITHUB_WORKSPACE':str(Path.cwd())}.items()),'exact v43 compile context')
 need(re.fullmatch('[1-9][0-9]*',e.get('GITHUB_RUN_ID','')) and re.fullmatch('[a-f0-9]{40}',e.get('GITHUB_SHA','')) and e.get('GITHUB_WORKFLOW_SHA')==e['GITHUB_SHA'],'run context')
def fix_cs_use(r):
 # Native Cs::findImpl calls hcrafEvent201("USE", key201) with default
 # entry=nullptr; fields are both -1, not the earlier INSERT metadata.
 # Historical v205 source and replay201 agree. Retain every other verifier test.
 f=r/'gap291/verify290.py'
 need(sha(f)=='de47e1d425fde37a8e1216632f80a099b422a7d6f86fb7e8921943a591d66ba5','exact prior CS verifier')
 t=replace(f.read_text(),"mutation('USE','c',0,1000000000);check('fifo_use')","mutation('USE','c');check('fifo_use')")
 f.write_text(t)
def derive():
 context()
 q=Path('hcraf-v05541/native345.py');need(sha(q)=='9ef3564a004e1868f60e1b90c57c94a5ac077c2df0f97415281b28be405f0855','v41 derivation pin')
 s=importlib.util.spec_from_file_location('native345',q);old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
 # New actual workflow identity, not a forged older environment.
 old.REF=REF;old.context=context
 checks=old.derive()
 r=Path('v282_source');mf=r/'MANIFEST278.json';m=json.loads(mf.read_bytes())
 member=lambda:{str(f.relative_to(r)):sha(f) for f in r.rglob('*') if f.is_file() and f!=mf and '__pycache__' not in f.parts}
 need(m['version']=='0.55.41' and member()==m['files'] and m['execution_authorized'] is False,'exact v41 derivation')
 d=r/'diagnostic282.py';t=d.read_text()
 t=replace(t,"LABEL=f'hcraf-stage1am-f3-p12r-native-diagnostic-v{VERSION}.yml'","LABEL=f'hcraf-stage1am-f3-p12r-g3-v{VERSION}.yml'")
 need(t.count("'budget_minutes':90")==2 and t.count("b['budget_minutes']==90")==1 and t.count("init_budget(STATE/'budget.json',ctx,90)")==1,'budget anchors')
 t=t.replace("'budget_minutes':90","'budget_minutes':150").replace("b['budget_minutes']==90","b['budget_minutes']==150").replace("init_budget(STATE/'budget.json',ctx,90)","init_budget(STATE/'budget.json',ctx,150)")
 d.write_text(t)
 f=r/'build_context288.sh';f.write_text(replace(f.read_text(),'hcraf-stage1am-f3-p12r-native-diagnostic-v0','hcraf-stage1am-f3-p12r-g3-v0'))
 f=r/'build282.sh';t=f.read_text()
 i='python3 -B /release282/native345.py install episode_sources/ns-3 v282_result/QUEUE337_SOURCE.json v282_result/SOURCE345.json'
 t=replace(t,i,i+'\npython3 -B /work282/g3release/control/build348.py install episode_sources/ns-3')
 t=replace(t,'python3 -B /release282/native345.py verify episode_sources/ns-3 v282_result/SOURCE345.json v282_result','python3 -B /work282/g3release/control/build348.py stage episode_sources/ns-3')
 # No fixture execution, only exact admitted compile + stage.
 need('native345.py verify ' not in t and 'queue337.py verify-run' not in t and 'run-suite' not in t,'no repeated native fixture')
 f.write_text(t);subprocess.run(['/bin/bash','-n',str(f)],check=True)
 fix_cs_use(r)
 m.update(version='0.55.55',status='PROTECTED_COMPILE_THEN_SEPARATELY_ADMITTED_G3_CAPTURE_ONLY',files=member())
 mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 return checks
if __name__=='__main__':
 checks=derive();subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
