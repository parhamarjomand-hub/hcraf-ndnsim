"""Exact source extraction only, study main hard-denied.
Diagnostic-only FIB repair and fixture plan checks are DRY RUN only. No WAF, native fixture or G3.
"""
import json,os,sys,stat,re,hashlib,subprocess,tempfile,zipfile,importlib.util
from pathlib import Path
P=Path(__file__).resolve().parent
REPO='parhamarjomand-hub/hcraf-ndnsim'
LABEL='hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.49.yml'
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
    t=t[:i]+'python3 -B /release282/suite354.py source-review episode_sources/ns-3 v282_result/SOURCE345.json v282_result\n'+t[j:]
    need('run-suite' not in t and 'host_capture' not in t and 'native345.py verify' not in t and 'python3 ./waf -v -j 2' not in t,'source-review only')
    f.write_text(t);subprocess.run(['/bin/bash','-n',str(f)],check=True)
    d=r/'diagnostic282.py';s=d.read_text()
    need(s.count('integrated345_fixed_provider_fixtures_only')==4,'scope anchors')
    d.write_text(s.replace('integrated345_fixed_provider_fixtures_only','integrated354_exact_source_review_only'))
    need(not(r/'suite354.py').exists(),'suite collision')
    (r/'suite354.py').write_bytes(Path(__file__).read_bytes())
    m.update(version='0.55.49',status='PROTECTED_EXACT_SOURCE_REVIEW_ONLY_NO_WAF',files=member())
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
def exact_source_targets(tree,files,out):
    # Source fingerprints, no raw trace, seed or input data in aggregate export.
    # Preserve exact code as encrypted private artifact only when approved.
    names=set(PATCHES)
    for name in files:
        if not name.startswith('src/ndnSIM/'):continue
        if name.endswith(('/security/interest-signer.cpp','/security/interest-signer.hpp','/mgmt/nfd/controller.cpp','/mgmt/command-authenticator.cpp','/security/validation-policy-command-interest.cpp','/util/scheduler.cpp','/table/dead-nonce-list.cpp','/table/dead-nonce-list.hpp')):names.add(name)
        data=(tree/name).read_bytes()
        if any(m in data for m in (b'hcrafBindOwner173',b'V258_IMS_TIMER',b'V258_IMS_END',b'V204_SCHED',b'makeCommandInterest')):names.add(name)
    need(all(n in files for n in names),'source target')
    r={n:files[n] for n in sorted(names)}
    # Exact selected code, sealed to the existing public recipient, not a raw
    # research log or a key. This is the only private code artifact.
    cert=Path('/repo/hcraf-v05543/keys/capture-recipient315.pem')
    need(digest(cert)=='492af1b4d61a5c0b77144fa1d91f9082ada7f9e34d5532d7cf235d559a5eba4c','public capture recipient pin')
    cipher=out/'source-review354.cms'
    need(not cipher.exists(),'fresh source archive')
    with tempfile.TemporaryDirectory(prefix='hcraf354-source-') as td:
        zpath=Path(td)/'source.zip'
        with zipfile.ZipFile(zpath,'x',zipfile.ZIP_DEFLATED) as z:
            for n,h in r.items():
                data=(tree/n).read_bytes();need(sha(data)==h,'actual source review drift')
                z.writestr(n,data)
            z.writestr('SOURCE_MANIFEST354.json',json.dumps({'source_sha256':r,'full_inventory_sha256':source_map(tree)[1]},sort_keys=True))
        subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-in',str(zpath),'-out',str(cipher),str(cert)],check=True,timeout=120,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    need(cipher.is_file() and 0<cipher.stat().st_size<=128*1024*1024,'source ciphertext size')
    write(out/'SOURCE_REVIEW354.json',{'source_count':len(r),'source_sha256':r,'source_ciphertext_sha256':digest(cipher),'source_bytes_released_plaintext':False,'producer_rule_approved':False,'semantic_owner_coverage_proved':False,**LOCKS})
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
    write(out/'SOURCE354.json',{**ctx,'version':'0.55.49','source_count':4020,'source_sha256':h,'unapplied_draft_delta':{n:sha(b) for n,b in delta.items()},'source_only':True,'native_fixture_invocations':0,'diagnostic_overlay_applied':False,**LOCKS})
    exact_source_targets(tree,files,out)
    need(source_map(tree)[1]==h,'post-source-review source drift')
    write(out/'COMPLETE354.json',{**ctx,'status':'EXACT_SOURCE_REVIEW_CAPTURED_NO_WAF_OR_NATIVE','source_sha256':h,'fixture_invocations':0,'native_compilation':False,**LOCKS})
if __name__=='__main__':
    cmd,*a=sys.argv[1:]
    if cmd=='derive' and not a:
        checks=derive();subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
    elif cmd=='source-review' and len(a)==3:source_review(*map(Path,a))
    else:raise SystemExit('invalid fixed operation')
