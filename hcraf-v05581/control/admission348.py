"""New capture-only admission; existing scientific release gate is unchanged.
No signed permit or root-provisioned release is shipped. Never self-issue one.
"""
import os,time,urllib.request,stat,re
from pathlib import Path
from authorization340 import *
from authorization340 import signature
R=Path(__file__).resolve().parents[1]
PUB='e965117d405a25c83dd5ede501308a3bf8e2e479b6f6d748dc62d5053dc50063'
SCOPE='G3_V400_BOUNDED_DEPENDENCY_SAME_BUILD_11_FIXTURES_13_LAUNCHES_15_PAIRS_30_WARMUP_ENCRYPTED_ONLY'
FIXED_CAPTURE={**FIXED,'scope':SCOPE,'capture_then_independent_domain_review':True,'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'no_data_release':True,'stop_on_structural_failure':True,'same_build_fixture_count':11,'same_build_fixture_invocations':13,'observer_mode_for_both_arms':'1','provider_source_inventory_sha256':'e7d5151709e2e68d8c3ac2885a511022b10a425eb8c7d1b5920e3ddf7f29b344','retry_hook_fixture_only':True,'bounded_direct_dependency_transition':True,'require_dependency_abi_evidence_before_capture':True}
ROLES=('independent_scope_review','environment_review','pi_confirmation_authorization')
PINS_CAPTURE=('release_manifest_sha256','capture_protocol_sha256','previous_scientific_scope_sha256','workflow_sha256','source_inventory_prepatch_sha256','candidate_runtime_sha256','public_key_sha256','native_evidence_sha256','dependency_policy_sha256')
POLICY=Path('/etc/hcraf/v400')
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
    return {'release_manifest_sha256':digest(release),'capture_protocol_sha256':digest(R/'evidence/CAPTURE_PROTOCOL400.json'),'previous_scientific_scope_sha256':'83bce2d636e1ec118f81029bd6b4e3a0b8cc64dd6d0c919215048d91f0ead402','workflow_sha256':digest(workflow),'source_inventory_prepatch_sha256':'80362fc09f4575ede5be13b1b361c97435c45d40a96c7c457b9dc824db526c08','candidate_runtime_sha256':'5aa58caa418507427ab29a7de24abb13343930ab4c1d27ccf632f6dc3694ed83','public_key_sha256':digest(R/'keys/g3-verification340.pem'),'native_evidence_sha256':digest(R/'evidence/COMPILE398_STATUS.json'),'dependency_policy_sha256':digest(R/'evidence/DEPENDENCY_POLICY400.json'),'workflow_file':m['workflow_file'],'run_title':m['run_title']}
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
    need((POLICY/'RELEASE400.json').is_file() and (POLICY/'PERMIT400.json').is_file(),'BLOCKED: exact reviewed release / signed capture permit missing')
    ex=expected(POLICY/'RELEASE400.json',workflow)
    permit_sha=verify_permit(trusted(POLICY/'PERMIT400.json'),trusted(R/'keys/g3-verification340.pem'),ex)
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
