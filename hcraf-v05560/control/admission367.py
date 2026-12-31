"""New capture-only admission; existing scientific release gate is unchanged.
No signed permit or root-provisioned release is shipped. Never self-issue one.
"""
import os,time,urllib.request,stat,re
from pathlib import Path
from authorization340 import *
from authorization340 import signature
R=Path(__file__).resolve().parents[1]
PUB='e965117d405a25c83dd5ede501308a3bf8e2e479b6f6d748dc62d5053dc50063'
SCOPE='TRAIN84_ACTIVE_RAW_QUARANTINE_ONLY_V05560'
FIXED_CAPTURE={'scope':SCOPE,'repository':REPO,'branch':'main','environment':ENV,'plan_sha256':'7cd2dd58f16fe69139747f462cb6258ecdea1808ce3878c0b9a0078a6b2386e0','recipient_sha256':CERT,'rows':84,'blocks':12,'stop_ns':20000000000,'case_timeout_seconds':120,'grace_seconds':10,'budget_minutes':360,'no_retry':True,'same_session_abi':True,'encrypted_raw_only':True,'no_heldout':True,'private_independent_reviews':3,'stop_on_structural_failure':True,'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'official_dataset_rows':0,'no_data_release':True}
ROLES=('independent_scope_review','environment_review','pi_confirmation_authorization')
PINS_CAPTURE=('release_manifest_sha256','capture_protocol_sha256','previous_scientific_scope_sha256','workflow_sha256','source_inventory_prepatch_sha256','candidate_runtime_sha256','public_key_sha256','native_evidence_sha256')
POLICY=Path('/etc/hcraf/v367')
def trusted(p):
    p=Path(p);need(p.is_absolute(),'absolute trust path')
    for q in (p,*p.parents):
        st=q.lstat();need(st.st_uid==0 and not stat.S_ISLNK(st.st_mode) and not st.st_mode&0o022,'untrusted root-controlled path')
    return p
def expected(release,workflow):
    # All paths and bytes are from the independently provisioned immutable release,
    # never from fields of the permit.
    release=trusted(release);workflow=trusted(workflow)
    m=obj(release.read_bytes())
    need(set(m)=={'scope','files','workflow_file','run_title'} and m['scope']==SCOPE,'release scope')
    need(re.fullmatch(r'hcraf-stage1am-f3-p12r-g3-v[0-9.]+\.yml',m['workflow_file']) and workflow.name==m['workflow_file'],'workflow pin')
    fs={str(f.relative_to(R)):digest(trusted(f)) for f in R.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
    need(fs==m['files'],'exact immutable release inventory')
    return {'release_manifest_sha256':digest(release),'capture_protocol_sha256':digest(R/'evidence/CAPTURE_PROTOCOL367.json'),'previous_scientific_scope_sha256':'490ee3fd6eee623b601f440f5d51b3063e42b6347f8fb2a892eb3f8318cbd972','workflow_sha256':digest(workflow),'source_inventory_prepatch_sha256':'80362fc09f4575ede5be13b1b361c97435c45d40a96c7c457b9dc824db526c08','candidate_runtime_sha256':'1c2d391e52517cb85bc6f3e341bbda70b83d14e4978d833463159d67bb6c7396','public_key_sha256':digest(R/'keys/g3-verification340.pem'),'native_evidence_sha256':digest(R/'evidence/NATIVE_REBIND367.json'),'workflow_file':m['workflow_file'],'run_title':m['run_title']}
def verify_permit(permit,pub,ex,now=None):
    need(set(ex)==set(PINS_CAPTURE)|{'workflow_file','run_title'} and all(h(ex[k]) for k in PINS_CAPTURE),'pins')
    need(ex['public_key_sha256']==digest(pub)==PUB,'pinned independent signer')
    need(permit.stat().st_size<=32000,'permit size')
    e=obj(permit.read_bytes());need(set(e)=={'payload','signature_base64'},'permit structure')
    p=e['payload'];need(set(p)==set(FIXED_CAPTURE)|set(ex)|{'issued_at_unix','expires_at_unix','reviews_authenticated','review_receipts_sha256','decryption_recovery_receipt_sha256'},'payload structure')
    need(all(canon(p[k])==canon(v) for k,v in {**FIXED_CAPTURE,**ex}.items()),'exact scope')
    need(h(p['decryption_recovery_receipt_sha256']) and p['decryption_recovery_receipt_sha256']!='0'*64,'authenticated recipient recovery receipt')
    rr=p['review_receipts_sha256'];need(p['reviews_authenticated'] is True and set(rr)==set(ROLES) and len(set(rr.values()))==3 and all(h(v) and v!='0'*64 for v in rr.values()),'three fresh independently authenticated approvals')
    i,x=p['issued_at_unix'],p['expires_at_unix'];t=time.time() if now is None else now
    need(type(i) is type(x) is int and i<=t<x and 0<x-i<=7*86400,'permit expiry')
    signature(p,e['signature_base64'],pub)
    return sha(canon(p))
def admit(workflow):
    need(os.geteuid()==0 and __import__('sys').flags.optimize==0,'protected root only')
    # Fresh signed authorization and immutable exact source provision are independent prerequisites.
    need((POLICY/'RELEASE367.json').is_file() and (POLICY/'PERMIT367.json').is_file(),'BLOCKED: exact reviewed release / signed capture permit missing')
    ex=expected(POLICY/'RELEASE367.json',workflow)
    permit_sha=verify_permit(trusted(POLICY/'PERMIT367.json'),trusted(R/'keys/g3-verification340.pem'),ex)
    e=os.environ;need(e.get('GITHUB_ACTIONS')=='true' and e.get('GITHUB_REPOSITORY')==REPO and e.get('GITHUB_REF')=='refs/heads/main' and e.get('GITHUB_EVENT_NAME')=='workflow_dispatch' and e.get('GITHUB_RUN_ATTEMPT')=='1' and e.get('GITHUB_WORKFLOW_REF')==REPO+'/.github/workflows/'+ex['workflow_file']+'@refs/heads/main','GitHub context')
    commit=e.get('GITHUB_SHA','');run=e.get('GITHUB_RUN_ID','')
    need(re.fullmatch('[a-f0-9]{40}',commit) and e.get('GITHUB_WORKFLOW_SHA')==commit and re.fullmatch('[1-9][0-9]*',run),'commit/run')
    ctx={'run_id':int(run),'commit':commit,'attempt':1}
    token=e.get('GH_TOKEN','');need(bool(token),'authenticated actions history required')
    url='https://api.github.com/repos/'+REPO+'/actions/workflows/'+ex['workflow_file']+'/runs?per_page=100'
    request=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
    with urllib.request.urlopen(request,timeout=20) as res:
        need(res.status==200 and res.geturl()==url,'authenticated history')
        body=res.read(16*1024*1024+1);need(len(body)<=16*1024*1024,'history size')
    check_first_dispatch(obj(body),ctx,ex)
    return ctx,permit_sha,ex
if __name__=='__main__':raise SystemExit('Run only via exact protected workflow and signed permit')
