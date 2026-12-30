"""RSA verification for one prospectively reviewed G3 batch; no private key/secret.
Draft only: no releasable manifest or signed permit exists.
"""
import base64,hashlib,json,re,subprocess,tempfile,time
from pathlib import Path
REPO='parhamarjomand-hub/hcraf-ndnsim'
ENV='hcraf-v251-warmup'
PLAN='d8a92d8405707fe1ae73d17064c575218c886775dae256bcc2aae5022e34f857'
CERT='492af1b4d61a5c0b77144fa1d91f9082ada7f9e34d5532d7cf235d559a5eba4c'
DOMAINS=('management','rib','fib_child','fib','pit','cs','dnl','face','pending','scheduler','clock','rng','ns3_rng','boundary','observer')
FIXED={'scope':'G3_FROZEN_15_PAIRS_30_WARMUP_ONLY','repository':REPO,'branch':'main','environment':ENV,'plan_sha256':PLAN,'recipient_sha256':CERT,'pairs':15,'rows':30,'stop_ns':900000000,'case_timeout_seconds':120,'grace_seconds':10,'budget_minutes':150,'no_retry':True,'same_session_abi':True,'encrypted_raw_only':True,'no_research_sends':True,'no_background_sends':True,'private_independent_reviews':3}
PINS=('release_manifest_sha256','reviewed_scope_sha256','domain_registry_sha256','workflow_sha256','source_inventory_sha256','public_key_sha256','candidate_runtime_sha256')
def need(x,m):
    if not x:raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(p):return sha(p.read_bytes())
def canon(v):return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def obj(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            need(k not in d,'duplicate key');d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite')))
def h(v):return type(v) is str and re.fullmatch('[a-f0-9]{64}',v)
def signature(p,sig,pub):
    need(type(sig) is str and len(sig)==512,'signature length')
    b=base64.b64decode(sig,validate=True);need(len(b)==384,'RSA3072 signature bytes')
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);(d/'p').write_bytes(canon(p));(d/'s').write_bytes(b)
        r=subprocess.run(['/usr/bin/openssl','dgst','-sha256','-verify',str(pub.resolve()),'-signature',str(d/'s'),str(d/'p')],capture_output=True,timeout=10)
        need(r.returncode==0,'signature verification')
def verify(permit,pub,expected,pinned_pub_sha,now=None):
    """expected is derived from actual exact files by independently reviewed host, never from permit."""
    need(set(expected)==set(PINS)|{'workflow_file','run_title'},'release context incomplete')
    need(all(h(expected[x]) for x in PINS),'malformed release pin')
    need(h(pinned_pub_sha) and digest(pub)==pinned_pub_sha==expected['public_key_sha256'],'pinned new signer')
    need(re.fullmatch(r'hcraf-stage1am-f3-p12r-g3-v[0-9.]+\.yml',expected['workflow_file']),'workflow name')
    need(permit.stat().st_size<=32000,'permit size')
    e=obj(permit.read_bytes());need(type(e) is dict and set(e)=={'payload','signature_base64'},'permit schema')
    p=e['payload'];need(type(p) is dict and set(p)==set(FIXED)|set(expected)|{'issued_at_unix','expires_at_unix','reviews_authenticated'},'payload schema')
    need(all(canon(p[k])==canon(v) for k,v in {**FIXED,**expected}.items()),'scope/release mismatch')
    need(p['reviews_authenticated'] is True,'review attestation missing')
    i,x=p['issued_at_unix'],p['expires_at_unix'];t=time.time() if now is None else now
    need(type(i) is type(x) is int and i<=t<x and 0<x-i<=7*86400,'expiry')
    signature(p,e['signature_base64'],pub)
    return sha(canon(p))
def check_first_dispatch(api_result,context,expected):
    """Input requires authenticated API response (read-only GH_TOKEN). No deleted history assumption can be verified here."""
    rs=api_result['workflow_runs'];need(type(rs) is list and 1<=len(rs)<=100 and api_result['total_count']==len(rs),'complete dispatch history required')
    need(all(type(r['run_number']) is int and r['run_number']>0 and type(r['id']) is int for r in rs),'run identity')
    need(len({r['run_number'] for r in rs})==len({r['id'] for r in rs})==len(rs),'duplicate history')
    r=min(rs,key=lambda r:r['run_number'])
    path='.github/workflows/'+expected['workflow_file']
    need(r['run_number']==1 and r['id']==context['run_id'] and r['head_sha']==context['commit'] and r['run_attempt']==context['attempt']==1,'first dispatch only')
    need(r['event']=='workflow_dispatch' and r['head_branch']=='main' and r['path'] in (path,path+'@refs/heads/main') and r['display_title']==expected['run_title'],'run scope')
    need(r['repository']['full_name']==r['head_repository']['full_name']==REPO,'repository context')
    return True
