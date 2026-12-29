"""Repair ordering only: compose pinned derivation stages, then check final identity.
No environment spoofing, no removed security checks, no new study permissions.
The fixed input-free Queue334 source and parser are unchanged.
"""
from pathlib import Path
import hashlib, json, os, re, subprocess, sys
OLD=Path('hcraf-v05529/derive331.sh')
MID=Path('hcraf-v05532/derive334.sh')
OLD_SHA='09e0aee4f63cb58d72abbc3eef3731c22946be004f7a0796a478ce2712d52e92'
MID_SHA='1b35a12207ec5ec0d8a52a5e50c678436f230e964de1d2824551a9cb9e44af46'
REF='parhamarjomand-hub/hcraf-ndnsim/.github/workflows/hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.33.yml@refs/heads/main'
GATE='/bin/bash "$GITHUB_WORKSPACE/v282_source/build_context288.sh" "$GITHUB_WORKSPACE/v282_source"\n'
def need(x,m):
    if not x:raise ValueError(m)
def pinned(p,h):
    b=p.read_bytes();need(hashlib.sha256(b).hexdigest()==h,'DERIVATION PIN '+str(p));return b.decode('utf-8')
def partition():
    old=pinned(OLD,OLD_SHA);mid=pinned(MID,MID_SHA)
    need(old.count(GATE)==1 and mid.count(GATE)==1,'EXACT GATE ANCHORS')
    prefix,tail=old.split(GATE)
    need(prefix.endswith('\nPY329\n') and tail.startswith('python3 -B v282_source/preflight282.py\n'),'V331 EXACT BOUNDARY')
    a="python3 -B - <<'PY334'\n";b='\nPY334\n'
    need(mid.count(a)==mid.count(b)==1,'V334 EXACT BOUNDARY')
    body=mid.split(a,1)[1].split(b,1)[0]
    need(body.count('v0.55.32.yml@refs/heads/main')==1 and body.count("version='0.55.32'")==1,'V334 IDENTITY ANCHORS')
    body=body.replace('v0.55.32.yml@refs/heads/main','v0.55.33.yml@refs/heads/main').replace("version='0.55.32'","version='0.55.33'")
    need(mid.split(GATE)[1]=='python3 -B v282_source/queue334.py test\n','V334 TEST TAIL')
    return prefix,body,GATE+tail+mid.split(GATE)[1]
def context():
    e=os.environ
    req={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'parhamarjomand-hub/hcraf-ndnsim','GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','DIAGNOSTIC_ONLY':'true','GITHUB_WORKFLOW_REF':REF}
    need(all(e.get(k)==v for k,v in req.items()),'PRE-DERIVATION CONTEXT')
    need(re.fullmatch('[1-9][0-9]*',e.get('GITHUB_RUN_ID','')) and re.fullmatch('[a-f0-9]{40}',e.get('GITHUB_SHA','')) and e.get('GITHUB_WORKFLOW_SHA')==e['GITHUB_SHA'],'PRE-DERIVATION RUN IDENTITY')
    need(e.get('GITHUB_WORKSPACE')==str(Path.cwd()),'PRE-DERIVATION WORKSPACE')
def seal():
    context()
    prefix,body,checks=partition()
    subprocess.run(['/bin/bash'],input=prefix,text=True,check=True)
    subprocess.run([sys.executable,'-B','-'],input=body,text=True,check=True)
    r=Path('v282_source');m=json.loads((r/'MANIFEST278.json').read_bytes())
    need(m['version']=='0.55.33' and (r/'WORKFLOW_REF282.txt').read_text()==REF+'\n','FINAL SEALED IDENTITY')
    need(m['execution_authorized'] is False and m['study_execution_authorized'] is False,'STUDY LOCKS')
    return checks
def main():
    checks=seal()
    # Execute every previous final check, with the *final* honest workflow ref.
    subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
if __name__=='__main__':main()
