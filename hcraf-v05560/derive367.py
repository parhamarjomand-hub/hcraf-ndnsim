import importlib.util,json,subprocess,hashlib,os
from pathlib import Path
REPO='parhamarjomand-hub/hcraf-ndnsim'
REF=REPO+'/.github/workflows/hcraf-stage1am-f3-p12r-g3-v0.55.60.yml@refs/heads/main'
def need(x,m):
 if not x:raise ValueError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rep(s,a,b,n=1):
 need(s.count(a)==n,'unique derivation anchor: '+a[:45]);return s.replace(a,b)
def run():
 p=Path('hcraf-v05555/derive348.py');need(sha(p)=='ca69f551eb8505f8e6b722458ad190e68cece6f07cc9fa3d0b52707177157db3','prior successful derivation')
 spec=importlib.util.spec_from_file_location('derive348',p);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old);old.REF=REF
 checks=old.derive()
 r=Path('v282_source');mf=r/'MANIFEST278.json';m=json.loads(mf.read_bytes())
 member=lambda:{str(f.relative_to(r)):sha(f) for f in r.rglob('*') if f.is_file() and f!=mf and '__pycache__' not in f.parts}
 need(m['version']=='0.55.55' and member()==m['files'] and m['execution_authorized'] is False,'exact v55.55 derived input')
 d=r/'diagnostic282.py';t=d.read_text();t=rep(t,"'budget_minutes':150","'budget_minutes':360",2);t=rep(t,"b['budget_minutes']==150","b['budget_minutes']==360");t=rep(t,"init_budget(STATE/'budget.json',ctx,150)","init_budget(STATE/'budget.json',ctx,360)");d.write_text(t)
 d=r/'common278.py';d.write_text(rep(d.read_text(),'(90,120,150)','(90,120,150,360)',2))
 b=r/'build282.sh';t=b.read_text();t=rep(t,'/work282/g3release/control/build348.py install','/work282/g3release/control/build367.py install');t=rep(t,'/work282/g3release/control/build348.py stage','/work282/g3release/control/build367.py stage');b.write_text(t)
 subprocess.run(['/bin/bash','-n',str(b)],check=True)
 m.update(version='0.55.60',status='PROTECTED_ONE_BUILD_TRAIN84_RAW_ONLY_REQUIRES_SIGNED_REVIEW',files=member());mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
if __name__=='__main__':run()
