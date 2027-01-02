"""One protected WAF compile of the exact G3 observer candidate; no simulated episodes."""
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys
from pathlib import Path

P = Path(__file__).resolve().parent
REPO = 'parhamarjomand-hub/hcraf-ndnsim'
VERSION = '0.55.78'
LABEL = 'hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.78.yml'
REF = REPO + '/.github/workflows/' + LABEL + '@refs/heads/main'
BASE = '80362fc09f4575ede5be13b1b361c97435c45d40a96c7c457b9dc824db526c08'
WARMUP = 'e55bf6b8b463be03b73e592307d78bff00f1a69eb02acd84826de3df076c4cb4'
POST = 'e7d5151709e2e68d8c3ac2885a511022b10a425eb8c7d1b5920e3ddf7f29b344'
LOCKS = dict(G3_accepted=False, F3_ready=False, GO_FREEZE=False, training_ready=False,
             official_dataset_rows=0, study_invocations=0, train_invocations=0,
             fixture_invocations=0, native_execution_authorized=False,
             Congestion=None, FutureCongestion=None)
SOURCE55 = {
 'PROPOSED_G3_MAIN_ONLY_REVIEW.patch':'d49bb5fc201b66eb30238a5bb0c777b3fd1173a742ac3790f2774720133853ce',
 'samebuild/fib-updater.patch':'c0ca54cc3e78db2ffa97a4b37d00966ea6a14511b80ed7a2fce3277d9d78a889',
 'samebuild/dispatcher.patch':'1013c57c289cd2dde893b394a973c7d581f34226e718aaa303cd52ffc2dec092',
 'samebuild/hcraf-cs-fixture279.cc':'d1ac0b524595ab60a59fa8da1d52c231043971993ccc68b23421bb2d1ae9f650',
 'samebuild/hcraf-cs-priority290.cc':'a3548c0bc2d6c9a0372ae34233242e533ce317cf767cc751b00a0710cdc47e18',
 'samebuild/hcraf-rib-remove-retry291.cc':'e156cde4f9fd22bce542ba648d7e0f57b8fbd4ccd8c85edf52a82a15fcf6fb30',
}
PATCH55 = {
 'PROPOSED_G3_MAIN_ONLY_REVIEW.patch':('scratch/hcraf-runtime121.cc','c9bdc7774c2fcac92ec6d1ebd84790b679a216fc5f051ff42c7a5da16c63f6c5','d7a2b23c4595b17b3aede92d39b68534a55e7752b8ba6ab1600d07ab6f672861'),
 'samebuild/fib-updater.patch':('src/ndnSIM/NFD/daemon/rib/fib-updater.cpp','ad25055de42e2aebe1fd96db86447163067fcf20d82a77b0ea698420a3baf631','9f30d621652f757103c6034ca1e1b16ae9b281fac8109e9c6d26af25924e6f19'),
 'samebuild/dispatcher.patch':('src/ndnSIM/ndn-cxx/ndn-cxx/mgmt/dispatcher.cpp','93b8d1e7f20de79d694dcbce3b32b27a0ec76f5f18d2a5988c76ad5475c53803','357df89996b0a2d5cfe96383f88db06ad2edc77924e504de8a4bbc4d3c596a9b'),
}
def need(ok, msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def digest(p):
    p=Path(p)
    need(p.is_file() and not p.is_symlink(), 'regular file expected')
    with p.open('rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def canonical(x):
    return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode()
def load(p): return json.loads(p.read_bytes())
def write(p,x):
    with p.open('xb') as f: f.write(canonical(x))
def change(s,a,b,count=1):
    need(s.count(a)==count,'derivation boundary: '+a[:65])
    return s.replace(a,b)
def identity():
    return dict(run_id=os.environ['GITHUB_RUN_ID'],commit=os.environ['GITHUB_SHA'],attempt=1)
def context():
    e=os.environ
    must={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':REPO,'GITHUB_REF':'refs/heads/main',
          'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','DIAGNOSTIC_ONLY':'true',
          'GITHUB_WORKFLOW_REF':REF,'GITHUB_WORKSPACE':str(Path.cwd())}
    need(all(e.get(k)==v for k,v in must.items()),'exact compile-only context')
    need(re.fullmatch('[1-9][0-9]*',e.get('GITHUB_RUN_ID','')) and
         re.fullmatch('[a-f0-9]{40}',e.get('GITHUB_SHA','')) and e.get('GITHUB_WORKFLOW_SHA')==e['GITHUB_SHA'],'run identity')
def inventory(tree):
    files={}
    for d in ('src','scratch'):
        for f in (tree/d).rglob('*'):
            if f.is_file() and f.suffix in ('.cc','.cpp','.cxx','.h','.hpp','.c','.ipp'):
                need(tree.resolve() in f.resolve().parents,'external source')
                files[f.relative_to(tree).as_posix()]=digest(f)
    return files,sha(canonical(files))
def patch(tree,path):
    cmd=['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(path.resolve())]
    for a in ('--dry-run',None):
        subprocess.run(cmd+([a] if a else []),cwd=tree,check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def prepare_tree(tree,release):
    files,h=inventory(tree)
    need(len(files)==4020 and h==BASE,'exact v41 preimage')
    old=release/'warmup55'
    for n,h in SOURCE55.items(): need(digest(old/n)==h,'prior overlay pin')
    expected=dict(files)
    for n,(target,before,after) in PATCH55.items():
        need(files.get(target)==before,'warmup preimage')
        patch(tree,old/n)
        need(digest(tree/target)==after,'warmup postimage')
        expected[target]=after
    for n,h in SOURCE55.items():
        if n.endswith('.cc'):
            rel='scratch/'+Path(n).name
            need(rel not in expected,'fixture collision')
            with (tree/rel).open('xb') as f: f.write((old/n).read_bytes())
            expected[rel]=h
    actual,h=inventory(tree)
    need(actual==expected and len(actual)==4023 and h==WARMUP,'exact Warmup overlay')
    pins=load(release/'INTEGRATED_PINS.json')
    need(len(pins)==18 and all(actual.get(n)==v['before'] for n,v in pins.items()),'integrated preimages')
    patch(tree,release/'ALL18.patch')
    expected.update({n:v['after'] for n,v in pins.items()})
    actual,h=inventory(tree)
    need(actual==expected and h==POST and len(actual)==4023,'all18 postimage')
    return {'source_count':len(actual),'source_sha256':h,'patched_files':18}
WAF='(cd episode_sources/ns-3 && python3 ./waf -v -j 2)'
END="printf '%s\\n' WAF_BUILD_RETURNED_ZERO > v282_result/native_build.exit0"
OLD_VERIFY='python3 -B /release282/native345.py verify episode_sources/ns-3 v282_result/SOURCE345.json v282_result'
PREP='python3 -B /release282/compile398.py prepare episode_sources/ns-3 v282_result'
FINISH='python3 -B /release282/compile398.py finish episode_sources/ns-3 v282_result'
def transform_build(t):
    need(t.count(WAF)==1 and t.count(END)==1 and t.count(OLD_VERIFY)==1,'exact v41 boundaries')
    i=t.index(WAF);j=t.index(END,i)+len(END)
    need(i<t.index(OLD_VERIFY)<j,'verify is after WAF and before success marker')
    t=change(t,WAF,PREP+'\n'+WAF)
    t=change(t,OLD_VERIFY,FINISH)
    need(t.count(WAF)==1 and OLD_VERIFY not in t and 'run-suite' not in t and
         'host_capture' not in t and 'queue337.py verify-run' not in t and
         'stage-pool episode_sources' not in t,'compile-only boundary')
    return t
def derive():
    context()
    q=Path('hcraf-v05541/native345.py')
    need(digest(q)=='9ef3564a004e1868f60e1b90c57c94a5ac077c2df0f97415281b28be405f0855','v41 control pin')
    spec=importlib.util.spec_from_file_location('native345',q)
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    old.REF=REF;old.context=context
    checks=old.derive()
    r=Path('v282_source');mf=r/'MANIFEST278.json';m=load(mf)
    def member():
        return {f.relative_to(r).as_posix():digest(f) for f in r.rglob('*') if f.is_file() and f!=mf and '__pycache__' not in f.parts}
    need(m['version']=='0.55.41' and member()==m['files'] and m['execution_authorized'] is False and m['study_execution_authorized'] is False,'exact previous sealed source')
    f=r/'build282.sh';f.write_text(transform_build(f.read_text()))
    subprocess.run(['/bin/bash','-n',str(f)],check=True)
    d=r/'diagnostic282.py';t=d.read_text()
    t=change(t,'integrated345_fixed_provider_fixtures_only','integrated398_compile_only_no_invocations',4)
    t=change(t,"'budget_minutes':90","'budget_minutes':150",2)
    t=change(t,"b['budget_minutes']==90","b['budget_minutes']==150")
    t=change(t,"init_budget(STATE/'budget.json',ctx,90)","init_budget(STATE/'budget.json',ctx,150)")
    d.write_text(t)
    for n in ('compile398.py','ALL18.patch','INTEGRATED_PINS.json'):
        need(not (r/n).exists(),'release collision');shutil.copyfile(P/n,r/n)
    for n,h in SOURCE55.items():
        a=Path('hcraf-v05555/source')/n;b=r/'warmup55'/n
        need(digest(a)==h,'existing Warmup source pin');b.parent.mkdir(parents=True,exist_ok=True)
        need(not b.exists(),'release collision');shutil.copyfile(a,b)
    m.update(version=VERSION,status='PROTECTED_INTEGRATED_OBSERVER_COMPILE_ONLY_NO_SIMULATION',files=member())
    mf.write_bytes(canonical(m))
    subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
def admitted_compile():
    import diagnostic282
    need(os.geteuid()==0 and P==Path('/release282'),'root-sealed compilation only')
    diagnostic282.diagnostic_context()
    diagnostic282.remaining(diagnostic282.WORK,120)
def prepare(tree,out):
    admitted_compile()
    prior=load(out/'SOURCE345.json')
    need(prior['source_count']==4020 and prior['source_sha256']==BASE,'v41 receipt')
    meta=prepare_tree(tree.resolve(),P)
    write(out/'PREP398.json',{**identity(),**meta,**LOCKS})
def finish(tree,out):
    admitted_compile()
    expected={**identity(),'source_count':4023,'source_sha256':POST,'patched_files':18,**LOCKS}
    need(load(out/'PREP398.json')==expected,'same-run exact prebuild receipt')
    files,h=inventory(tree)
    need(len(files)==4023 and h==POST,'postbuild source inventory')
    binary=tree/'build/scratch/hcraf-runtime121'
    need(binary.is_file() and not binary.is_symlink(),'compiled expected ELF')
    with binary.open('rb') as f: need(f.read(4)==b'\x7fELF','ELF magic')
    lib=tree/'build/lib'
    libs=sorted({p.resolve() for p in lib.iterdir() if p.is_file() and '.so' in p.name})
    build=(tree/'build').resolve()
    need(libs and all(build in p.parents for p in libs),'compiled library inventory')
    h={p.relative_to(build).as_posix():digest(p) for p in libs}
    write(out/'COMPLETE398.json',{**expected,'status':'FULL_NDNSIM_WAF_COMPILE_ONLY_PASS','binary_sha256':digest(binary),'library_count':len(h),'library_inventory_sha256':sha(canonical(h)),'waf_success':True,'abi_exercised':False})
if __name__=='__main__':
    cmd,*a=sys.argv[1:]
    if cmd=='derive' and not a: derive()
    elif cmd=='prepare' and len(a)==2: prepare(*map(Path,a))
    elif cmd=='finish' and len(a)==2: finish(*map(Path,a))
    else: raise SystemExit('invalid operation')
