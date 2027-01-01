"""Exact source extraction only, study main hard-denied.
Diagnostic-only FIB repair and fixture plan checks are DRY RUN only. No WAF, native fixture or G3.
"""
import json,os,sys,stat,re,hashlib,subprocess,tempfile,zipfile,importlib.util,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
REPO='parhamarjomand-hub/hcraf-ndnsim'
LABEL='hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.70.yml'
REF=REPO+'/.github/workflows/'+LABEL+'@refs/heads/main'
BASE='80362fc09f4575ede5be13b1b361c97435c45d40a96c7c457b9dc824db526c08'
MAIN='scratch/hcraf-runtime121.cc'
MAIN_SHA='c9bdc7774c2fcac92ec6d1ebd84790b679a216fc5f051ff42c7a5da16c63f6c5'
LOCKS={'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0,'study_invocations':0,'train_invocations':0,'study_execution_authorized':False,'native_execution_authorized':False,'Congestion':None,'FutureCongestion':None}
PATCHES={
 'src/ndnSIM/NFD/daemon/rib/fib-updater.cpp':('fib-updater','ad25055de42e2aebe1fd96db86447163067fcf20d82a77b0ea698420a3baf631','9f30d621652f757103c6034ca1e1b16ae9b281fac8109e9c6d26af25924e6f19'),
 'src/ndnSIM/ndn-cxx/ndn-cxx/mgmt/dispatcher.cpp':('dispatcher','93b8d1e7f20de79d694dcbce3b32b27a0ec76f5f18d2a5988c76ad5475c53803','f03370966dfee75fc2ceb5c6627ffe9fdd2b47969702a117d0acfe3c7956980a')}
ADDED={
 'hcraf-cs-fixture279':('HCRAF279_FIXTURE_RELEASED','0ad38512ee834df85afd3395fdbeb4ea5011be3fcf3228b1760a38c8b245d084'),
 'hcraf-cs-priority290':('HCRAF290_FIXTURE_RELEASED','4530ef477cf45ea2dc606e209dc8d421b65095156e37738fadacb1f342f2597d'),
 'hcraf-rib-remove-retry291':('HCRAF291_FIXTURE_RELEASED','da70f611b43813fa63ced3f4c113fcf38419ce19b889b7ca0eab2e6e9310af1a')}
OLD=('hcraf-dnl-collision290','hcraf-dnl-fixture279','hcraf-rib-fib-fixture281','hcraf-ns3-owner300','hcraf-security-scope300')
NAMES=OLD+tuple(ADDED)
def need(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    p=Path(p);need(p.is_file() and not p.is_symlink(),'regular file')
    with p.open('rb') as f:
        H=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b''):H.update(b)
        return H.hexdigest()
def write(p,x):
    with p.open('x') as f:json.dump(x,f,sort_keys=True,separators=(',',':'));f.write('\n')
def load(p):return json.loads(Path(p).read_bytes())
def replace(s,a,b):
    need(s.count(a)==1,'unique build anchor '+a[:75]);return s.replace(a,b)
def context():
    e=os.environ;req={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':REPO,'GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','DIAGNOSTIC_ONLY':'true','GITHUB_WORKFLOW_REF':REF,'GITHUB_WORKSPACE':str(Path.cwd())}
    need(all(e.get(k)==v for k,v in req.items()),'exact diagnostic context')
    need(re.fullmatch('[1-9][0-9]*',e.get('GITHUB_RUN_ID','')) and re.fullmatch('[a-f0-9]{40}',e.get('GITHUB_SHA','')) and e.get('GITHUB_WORKFLOW_SHA')==e['GITHUB_SHA'],'run context')
def derive():
    context();q=Path('hcraf-v05541/native345.py')
    need(digest(q)=='9ef3564a004e1868f60e1b90c57c94a5ac077c2df0f97415281b28be405f0855','v41 derivation')
    spec=importlib.util.spec_from_file_location('native345',q);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    old.REF=REF;old.context=context
    checks=old.derive()
    r=Path('v282_source');mf=r/'MANIFEST278.json';m=load(mf)
    def member():return {f.relative_to(r).as_posix():digest(f) for f in r.rglob('*') if f.is_file() and f!=mf and '__pycache__' not in f.parts}
    need(m['version']=='0.55.41' and member()==m['files'] and m['execution_authorized'] is False and m['study_execution_authorized'] is False,'exact v41 derivation')
    f=r/'build282.sh';t=f.read_text()
    # Restore the exact v41 source base but do not modify either retry
    # provider, compile WAF or execute any of the drafted native fixtures.
    anchor='(cd episode_sources/ns-3 && python3 ./waf -v -j 2)'
    end="printf '%s\\n' WAF_BUILD_RETURNED_ZERO > v282_result/native_build.exit0"
    need(t.count(anchor)==1 and t.count(end)==1,'unique compile boundary')
    i=t.index(anchor);j=t.index(end,i)+len(end)
    t=t[:i]+'python3 -B /release282/suite377.py source-review episode_sources/ns-3 v282_result/SOURCE345.json v282_result\n'+t[j:]
    need('run-suite' not in t and 'host_capture' not in t and 'native345.py verify' not in t and 'python3 ./waf -v -j 2' not in t,'source-review only')
    f.write_text(t);subprocess.run(['/bin/bash','-n',str(f)],check=True)
    d=r/'diagnostic282.py';s=d.read_text()
    need(s.count('integrated345_fixed_provider_fixtures_only')==4,'scope anchors')
    d.write_text(s.replace('integrated345_fixed_provider_fixtures_only','integrated377_exact_source_review_only'))
    need(not(r/'suite377.py').exists(),'suite collision')
    (r/'suite377.py').write_bytes(Path(__file__).read_bytes())
    m.update(version='0.55.70',status='PROTECTED_EXACT_SOURCE_REVIEW_ONLY_NO_WAF',files=member())
    mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
    return checks
def source_map(tree):
    from native345 import source_map as scan
    return scan(tree)
def overlay_delta(files):
    need(len(files)==4020 and files.get(MAIN)==MAIN_SHA,'base source inventory count/main')
    for n,(_,before,_) in PATCHES.items():need(files.get(n)==before,'exact provider preimage '+n)
    delta={}
    for n,(short,before,after) in PATCHES.items():
        a=P/'evidence/repair290'/(short+'.before.cpp');b=P/'evidence/repair290'/(short+'.proposed.cpp')
        need(digest(a)==before and digest(b)==after,'retained repair bytes')
        delta[n]=b.read_bytes()
    for name,(macro,pin) in ADDED.items():
        src=P/'fixtures'/(name+'.cc');need(digest(src)==pin,'fixed fixture source')
        rel='scratch/'+src.name;need(rel not in files,'fixture collision')
        delta[rel]=('#define '+macro+' 1\n').encode()+src.read_bytes()
    return delta
CERT_PIN='492af1b4d61a5c0b77144fa1d91f9082ada7f9e34d5532d7cf235d559a5eba4c'
LIMIT=256*1024*1024
PRIVATE='source377-private'
STAGE_ZIP='source.zip'
STAGE_RECEIPT='pending.json'
STAGE_CMS='source.cms'
PUBLIC_CERT='hcraf-v05543/keys/capture-recipient315.pem'
def secure_dir(p):
    st=p.lstat()
    need(stat.S_ISDIR(st.st_mode) and st.st_uid==0 and stat.S_IMODE(st.st_mode)==0o700,'root-owned private handoff directory')
def secure_file(p):
    st=p.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_uid==0 and stat.S_IMODE(st.st_mode)==0o600 and st.st_nlink==1 and 0<st.st_size<=LIMIT,'root-owned private handoff file')
def private_write(p,data):
    with os.fdopen(os.open(str(p),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),'wb') as f:f.write(data)
def run_identity():
    return {'run_id':os.environ['GITHUB_RUN_ID'],'commit':os.environ['GITHUB_SHA'],'attempt':1}
def crypto_version():
    ver=subprocess.run(['/usr/bin/openssl','version'],check=True,timeout=10,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True).stdout.strip()
    need(re.match(r'^OpenSSL 3\.',ver) is not None,'OpenSSL 3 host required')
    return ver.split()[1]
def encrypt_gcm(src,dst,cert):
    # No -stream: make an authenticated CMS DER object on OpenSSL 3.
    # This function fails closed; no CBC or alternate recipient fallback.
    cmd=['/usr/bin/openssl','cms','-encrypt','-binary','-aes-256-gcm','-outform','DER','-in',str(src),'-out',str(dst),str(cert)]
    res=subprocess.run(cmd,check=False,timeout=240,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    if res.returncode:
        # Only the numeric code is surfaced, not paths or the input content.
        raise RuntimeError('OpenSSL 3 CMS encryption failed; exit='+str(res.returncode))
    need(dst.is_file() and not dst.is_symlink() and 0<dst.stat().st_size<=LIMIT,'ciphertext size')
    res=subprocess.run(['/usr/bin/openssl','cms','-cmsout','-inform','DER','-in',str(dst),'-noout'],check=False,timeout=30,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    need(res.returncode==0,'CMS DER parse')
def crypto_preflight(cert):
    need(digest(cert)==CERT_PIN,'exact recipient certificate')
    version=crypto_version()
    with tempfile.TemporaryDirectory(prefix='hcraf377-crypto-') as td:
        d=Path(td);src=d/'dummy';dst=d/'dummy.cms'
        src.write_bytes(b'HCRAF377 public dummy bytes only')
        encrypt_gcm(src,dst,cert)
    return version
def canonical_inventory_hash(files):
    return sha((json.dumps(files,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode())
def exact_code_path(n):
    p=Path(n)
    return (isinstance(n,str) and (n.startswith('src/') or n.startswith('scratch/')) and
            not p.is_absolute() and '..' not in p.parts and p.as_posix()==n and
            '\\' not in n and p.suffix in ('.cc','.cpp','.cxx','.h','.hpp','.c','.ipp'))
def select_sources(tree,files):
    # Exact full v41 code inventory; no input CSV, user data, seed CSV, key,
    # archive, binary, execution result, or Git metadata.
    need(len(files)==4020 and canonical_inventory_hash(files)==BASE,'full exact source inventory')
    need(set(PATCHES)<=set(files) and all(exact_code_path(n) and re.fullmatch('[a-f0-9]{64}',h) for n,h in files.items()),'exact code-only path set')
    for n in files:
        p=tree/n
        need(p.is_file() and not p.is_symlink() and tree.resolve() in p.resolve().parents,'regular in-tree source')
    return dict(sorted(files.items()))
def exact_source_targets(tree,files,out):
    r=select_sources(tree,files)
    d=Path('/work282')/PRIVATE
    d.mkdir(mode=0o700);secure_dir(d)
    zpath=d/STAGE_ZIP
    with os.fdopen(os.open(str(zpath),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),'wb') as f:
        with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
            for n,h in r.items():
                data=(tree/n).read_bytes();need(sha(data)==h,'actual source review drift')
                z.writestr(n,data)
            z.writestr('SOURCE_MANIFEST377.json',json.dumps({'source_sha256':r,'full_inventory_sha256':BASE},sort_keys=True))
    secure_file(zpath)
    need(source_map(tree)[1]==BASE,'post-source-review source drift')
    # Container writes no plaintext to /repo or any artifact staging path.
    pending={'identity':run_identity(),'full_inventory_sha256':BASE,'source_sha256':r,'source_zip_sha256':digest(zpath)}
    private_write(d/STAGE_RECEIPT,json.dumps(pending,sort_keys=True).encode())
    secure_file(d/STAGE_RECEIPT)
def verify_zip(zpath,pending):
    need(digest(zpath)==pending['source_zip_sha256'],'private archive SHA')
    r=pending['source_sha256']
    need(isinstance(r,dict) and len(r)==4020 and set(PATCHES)<=set(r) and canonical_inventory_hash(r)==BASE,'complete exact source count and inventory')
    for n,h in r.items():
        p=Path(n)
        need(exact_code_path(n) and re.fullmatch('[a-f0-9]{64}',h),'full code-only path and hash')
    with zipfile.ZipFile(zpath) as z:
        infos=z.infolist();names=[v.filename for v in infos]
        need(len(names)==len(set(names)) and set(names)==set(r)|{'SOURCE_MANIFEST377.json'},'exact ZIP membership')
        need(all(not v.is_dir() for v in infos) and sum(v.file_size for v in infos)<=LIMIT,'bounded ZIP')
        m=json.loads(z.read('SOURCE_MANIFEST377.json'))
        need(m=={'source_sha256':r,'full_inventory_sha256':BASE},'manifest exactness')
        for n,h in r.items():need(sha(z.read(n))==h,'source member digest')
    return r
def host_seal():
    context()
    need(os.geteuid()==0 and P==Path('/hcraf-v282/release'),'root sealed host only')
    d=Path('/hcraf-v282/state')/PRIVATE;secure_dir(d)
    zpath=d/STAGE_ZIP;pr=d/STAGE_RECEIPT;secure_file(zpath);secure_file(pr)
    pending=load(pr)
    need(pending['identity']==run_identity() and pending['full_inventory_sha256']==BASE,'same run source handoff')
    out=Path('v282_result')
    need(out.is_dir() and not out.is_symlink(),'result directory')
    sr=load(out/'SOURCE377.json')
    need(str(sr['run_id'])==run_identity()['run_id'] and sr['commit']==run_identity()['commit'] and sr['attempt']==1 and sr['source_sha256']==BASE and sr['source_count']==4020 and sr['source_only'] is True and sr['native_fixture_invocations']==0 and sr['diagnostic_overlay_applied'] is False and all(sr.get(k)==v for k,v in LOCKS.items()),'same source receipt and locked scope')
    r=verify_zip(zpath,pending)
    cert=Path(PUBLIC_CERT);need(digest(cert)==CERT_PIN,'exact recipient certificate')
    version=crypto_version()
    cipher=d/STAGE_CMS
    # Reserve private output; openssl will truncate this regular file, not follow an externally supplied name.
    private_write(cipher,b'')
    encrypt_gcm(zpath,cipher,cert);secure_file(cipher)
    cipher_out=out/'source-review377.cms'
    with cipher.open('rb') as f,cipher_out.open('xb') as g:shutil.copyfileobj(f,g)
    need(digest(cipher_out)==digest(cipher),'ciphertext copy exactness')
    write(out/'SOURCE_REVIEW377.json',{'source_count':len(r),'full_inventory_sha256':BASE,'source_ciphertext_sha256':digest(cipher_out),'source_bytes_released_plaintext':False,'openssl_host_version':version,'cms_cipher':'AES-256-GCM','producer_rule_approved':False,'semantic_owner_coverage_proved':False,**LOCKS})
    write(out/'COMPLETE377.json',{'run_id':int(run_identity()['run_id']),'commit':run_identity()['commit'],'attempt':1,'status':'EXACT_SOURCE_REVIEW_CAPTURED_NO_WAF_OR_NATIVE','source_sha256':BASE,'fixture_invocations':0,'native_compilation':False,**LOCKS})
    # Explicit cleanup also backed by the workflow trap, including failures.
    for p in (zpath,pr,cipher):p.unlink()
    d.rmdir()
    print('PASS: authenticated CMS DER exported on OpenSSL 3; no native run')
def source_review(tree,receipt,out):
    import diagnostic282
    need(os.geteuid()==0 and P==Path('/release282'),'protected exact source review only')
    ctx=diagnostic282.diagnostic_context()
    diagnostic282.remaining(diagnostic282.WORK,120)
    prior=load(receipt);files,h,_=source_map(tree)
    need(h==BASE==prior['source_sha256'] and len(files)==prior['source_count']==4020,'full actual v41 inventory')
    # Check all proposed retry/CS bytes in dry-run only. No provider patch applied.
    delta=overlay_delta(files)
    need(MAIN not in delta and len(delta)==5,'exact unapplied draft delta')
    write(out/'SOURCE377.json',{**ctx,'version':'0.55.70','source_count':4020,'source_sha256':h,'unapplied_draft_delta':{n:sha(b) for n,b in delta.items()},'source_only':True,'native_fixture_invocations':0,'diagnostic_overlay_applied':False,**LOCKS})
    exact_source_targets(tree,files,out)
    need(source_map(tree)[1]==h,'post-source-review source drift')
    # Completion is exclusively emitted by the protected host seal.
if __name__=='__main__':
    cmd,*a=sys.argv[1:]
    if cmd=='derive' and not a:
        checks=derive();subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
    elif cmd=='source-review' and len(a)==3:source_review(*map(Path,a))
    elif cmd=='crypto-preflight' and not a:
        context();print('PASS: OpenSSL '+crypto_preflight(Path(PUBLIC_CERT))+' exact recipient dummy CMS')
    elif cmd=='host-seal' and not a:host_seal()
    else:raise SystemExit('invalid fixed operation')
