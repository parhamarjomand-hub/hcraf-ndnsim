"""One protected compile and fixed isolated provider checks. Never dispatch a study."""
import hashlib,importlib.util,json,os,re,subprocess,sys,tempfile
from pathlib import Path
P=Path(__file__).resolve().parent
REF='parhamarjomand-hub/hcraf-ndnsim/.github/workflows/hcraf-stage1am-f3-p12r-native-diagnostic-v0.55.41.yml@refs/heads/main'
BASE='a53443232fe8cf2a4543bb7c5dbbbea35a0a32babfaa2cca838208a7c30401e6'
RT='scratch/hcraf-runtime121.cc'
BEFORE='0ec0fa10d0bba3ae6391a9d7dd37db03fc6f84854b497eec362f0858a312fca0'
AFTER='c9bdc7774c2fcac92ec6d1ebd84790b679a216fc5f051ff42c7a5da16c63f6c5'
LOCKS={'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0,'study_invocations':0,'train_invocations':0,'native_execution_authorized':False,'Congestion':None,'FutureCongestion':None}
FIXTURES={
 'hcraf-dnl-collision290':('fixtures','HCRAF290_FIXTURE_RELEASED','ec419d1ba2752a3c72ecb1d4dd92924a7a288355279ec741f660a039fc2044d1'),
 'hcraf-dnl-fixture279':('fixtures','HCRAF279_FIXTURE_RELEASED','9405817dd979022a766bb502819a8d88eec509b410be5e43fa4559f7a8888acd'),
 'hcraf-rib-fib-fixture281':('fixtures','HCRAF281_FIXTURE_RELEASED','7a32979f6959428829cb7853327aa3c58127eb3eb69cc72ea65fcb2743e28c18'),
 'hcraf-ns3-owner300':('fixtures300',None,'b25aa52301a018a62c5b499b70ab164520bf7f50637daa8bfef6bfa601c2ea65'),
 'hcraf-security-scope300':('fixtures300',None,'f7bda21b08e3c82c69f7d3169804f02cfef55fd885b252610c5f3e558b49f27a')}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(p,x):
 with p.open('x') as f:json.dump(x,f,sort_keys=True,separators=(',',':'));f.write('\n')
def load(p):return json.loads(p.read_bytes())
def replace(s,a,b):
 need(s.count(a)==1,'unique build anchor');return s.replace(a,b)
def context():
 e=os.environ;req={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'parhamarjomand-hub/hcraf-ndnsim','GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_RUN_ATTEMPT':'1','DIAGNOSTIC_ONLY':'true','GITHUB_WORKFLOW_REF':REF,'GITHUB_WORKSPACE':str(Path.cwd())}
 need(all(e.get(k)==v for k,v in req.items()),'PRE-DERIVATION CONTEXT')
 need(re.fullmatch('[1-9][0-9]*',e.get('GITHUB_RUN_ID','')) and re.fullmatch('[a-f0-9]{40}',e.get('GITHUB_SHA','')) and e.get('GITHUB_WORKFLOW_SHA')==e['GITHUB_SHA'],'RUN ID')
def derive():
 # Derive exactly the known v335 pre-stage; never fake an older workflow context.
 context()
 q=Path('hcraf-v05533/derive335.py');need(digest(q)=='29ee5a1f68ad20c883cec6f36799ebce27754a11473b0a4ea63eea07813d81eb','prior derivation pin')
 s=importlib.util.spec_from_file_location('derive335',q);old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
 a,b,checks=old.partition();subprocess.run(['/bin/bash'],input=a,text=True,check=True);subprocess.run([sys.executable,'-B','-'],input=b,text=True,check=True)
 r=Path('v282_source');mf=r/'MANIFEST278.json';m=load(mf)
 membership=lambda:{str(f.relative_to(r)):digest(f) for f in r.rglob('*') if f.is_file() and f!=mf and '__pycache__' not in f.parts}
 need(m['version']=='0.55.33' and membership()==m['files'] and (r/'WORKFLOW_REF282.txt').read_text()==old.REF+'\n','exact previous release')
 need(m['execution_authorized'] is False and m['study_execution_authorized'] is False,'study locks')
 p=r/'build282.sh';t=p.read_text()
 t=replace(t,'python3 -B /release282/queue334.py install episode_sources/ns-3 v282_result/QUEUE334_SOURCE.json','python3 -B /release282/queue337.py install episode_sources/ns-3 v282_result/OVERLAY329.json v282_result/QUEUE337_SOURCE.json\npython3 -B /release282/native345.py install episode_sources/ns-3 v282_result/QUEUE337_SOURCE.json v282_result/SOURCE345.json')
 prev='''# Preserve exact old source inventory for the hard-denial study ELF check.
fixture=episode_sources/ns-3/scratch/hcraf-queue334.cc
test -f "$fixture"
mv "$fixture" "$fixture.v334hold"
python3 -B /release282/overlay331.py verify episode_sources/ns-3 v282_result/OVERLAY329.json v282_result/COMPILE329.json
mv "$fixture.v334hold" "$fixture"
# Only the fixed, input-free, non-study fixture is invoked.
python3 -B /release282/queue334.py run episode_sources/ns-3 v282_result/QUEUE334_NATIVE.json'''
 t=replace(t,prev,'python3 -B /release282/native345.py verify episode_sources/ns-3 v282_result/SOURCE345.json v282_result')
 need('queue334.py' not in t and 'queue337.py verify-run' not in t and 'run-suite' not in t and 'stage-pool episode_sources' not in t,'no study or repeated Queue fixture')
 p.write_text(t);subprocess.run(['/bin/bash','-n',str(p)],check=True)
 d=r/'diagnostic282.py';s=d.read_text();need(s.count('queue334_input_free_fixture_only')==4,'scope anchors');d.write_text(s.replace('queue334_input_free_fixture_only','integrated345_fixed_provider_fixtures_only'))
 for n,h in {'queue337.py':'c62da0d5c828a430335d9b903c4229f8e5243abc01faf2acc1f8be40d00c01e4','queue-binding337.hpp':'3ea5ace83b1799b56c09b1e8334166bba36aaaced45894f5fad994e89071923e','hcraf-queue337.cc':'826eb8fb467d814086d5ab116232373d0d2a223eaf63d892098f0610a2df6f79'}.items():
  # Exact prior fixture pins are also enforced by Workflow sha256sum.
  f=Path('hcraf-v05534')/n;need(digest(f)==h,'prior Queue source pin '+n)
  need(not (r/n).exists(),'Queue source collision');(r/n).write_bytes(f.read_bytes())
 for n in ('native345.py','runtime-binding345.patch'):
  need(not (r/n).exists(),'new source collision');(r/n).write_bytes((P/n).read_bytes())
 (r/'WORKFLOW_REF282.txt').write_text(REF+'\n')
 m.update(version='0.55.41',status='PROTECTED_COMPILE_AND_FIXED_PROVIDER_WITNESSES_ONLY');m['files']=membership();mf.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 # Keep prior structural/transport/admission checks. Skip only the previous Queue parser fixture.
 need(checks.count('python3 -B v282_source/queue334.py test\n')==1,'prior test anchor')
 checks=checks.replace('python3 -B v282_source/queue334.py test\n','')
 return checks
def source_map(tree):
 from gap291.rng_inventory291 import inventory
 from common278 import canon
 x=inventory(tree);return x['source_files'],sha(canon(x['source_files'])),len(x['candidate_sites'])
def patch_runtime(tree):
 p=tree/RT;need(digest(p)==BEFORE,'exact v337 runtime preimage')
 q=subprocess.run(['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(P/'runtime-binding345.patch')],cwd=tree,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 need(q.returncode==0 and digest(p)==AFTER,'exact v340 runtime postimage')
 need(p.read_text().endswith(' return 86;\n}\n'),'main denial retained')
def providers(tree,files):
 # Tokens are candidate locations only; no automatic equivalence or N/A.
 tokens={'management':('V275_MGMT','V160_MGMT'),'rib':('V275_RIB_ITEM','RibUpdate'),'fib_child':('V291','FibUpdater'),'fib':('FIB_','Fib::'),'pit':('PIT_','Pit::'),'cs':('CS_','Cs::'),'dnl':('V200_DNL','V276_DNL'),'face':('FACE_ADD_COMMIT198','V198_FACE'),'pending':('V204_PENDING','V205_PENDING'),'scheduler':('V204_EVENT','V204_SCHED'),'clock':('steady_clock','Simulator::Now'),'rng':('V165_NDN_DRAW','V186_MT_INIT'),'ns3_rng':('V165_STREAM','V297_ERROR_USE'),'boundary':('V232_NATIVE_TERMINAL','V168_BOUNDARY'),'observer':('V340_BINDING','V337_QUEUE_COMMIT')}
 report={k:{'source_files':{},'anchor_hits':0,'full_coverage_proved':False} for k in tokens}
 for n,h in files.items():
  if not n.startswith(('src/','scratch/')):continue
  b=(tree/n).read_bytes()
  for k,ts in tokens.items():
   count=sum(b.count(t.encode()) for t in ts)
   if count:report[k]['source_files'][n]=h;report[k]['anchor_hits']+=count
 dnl={n:files.get(n) for n in ('src/ndnSIM/NFD/daemon/table/dead-nonce-list.cpp','src/ndnSIM/NFD/daemon/table/dead-nonce-list.hpp')}
 need(all(dnl.values()),'actual DNL CPP/header unavailable')
 a='src/ndnSIM/NFD/daemon/rib/fib-updater.cpp';b='src/ndnSIM/ndn-cxx/ndn-cxx/mgmt/dispatcher.cpp'
 same={n:files.get(n)==digest(P/'evidence/repair290'/(short+'.proposed.cpp')) for n,short in ((a,'fib-updater'),(b,'dispatcher'))}
 return {'domains':report,'dnl_exact_compiled_sources':dnl,'per_entry_expiry_na_approved':False,'diagnostic_retry_overlay_matches_current':same,'retry_fixture_not_run_with_unapproved_replacement':True}
def install(tree,receipt,out):
 old=load(receipt);files,h,_=source_map(tree)
 need(len(files)==old['source_count']==4017 and h==old['source_sha256']==BASE,'same v34 compiled source inventory')
 patch_runtime(tree);changes={RT:AFTER}
 for name,(folder,macro,pin) in FIXTURES.items():
  n=name+'.cc';src=P/folder/n;need(digest(src)==pin,'fixed fixture source pin')
  rel='scratch/'+n;dest=tree/rel
  if macro:
   need(rel not in files and not dest.exists(),'fixture collision')
   raw=('#define '+macro+' 1\n').encode()+src.read_bytes()
   with dest.open('xb') as f:f.write(raw)
   changes[rel]=sha(raw)
  else:need(files.get(rel)==pin and digest(dest)==pin,'existing fixture source drift')
 # No study provider replacement; only runtime binding patch and fixed fixture mains.
 new,nh,sitecount=source_map(tree);need(new==dict(files,**changes),'new source inventory mismatch')
 write(out,{'version':'0.55.41','status':'SEALED_COMPILE_ONLY_WITH_FIXED_FIXTURES','source_count':len(new),'source_sha256':nh,'changes':changes,'rng_candidate_sites':sitecount,'fixture_count':len(FIXTURES),'scope':'fixed_isolated_provider_diagnostics_only',**LOCKS})
def fixture_check(name,raw):
 if name=='hcraf-dnl-collision290':
  from gap291.verify290 import verify_dnl
  x=verify_dnl(raw);need(x['native_collision_fixture_covered'],'collision evidence');return {'native_collision_verified':True}
 if name=='hcraf-dnl-fixture279':
  from verify_fixture279 import verify
  from city281 import hash64
  x=verify(raw,hash64)
  from clock286 import verify as clocks
  need(len(clocks(raw,'DNL'))==3,'DNL clock join')
  return {'native_dnl_lifecycle_verified':True,'clock_witnesses':3}
 if name=='hcraf-rib-fib-fixture281':
  from verify_rib281 import verify
  x=verify(raw);need(x['linked_timer_cancel'] and x['linked_expiry'],'RIB timer join')
  return {'normal_rib_fib_and_timer_verified':True,'native_timeout_retry_verified':False}
 if name=='hcraf-ns3-owner300':
  from verify300 import verify_rng
  x=verify_rng(raw);need(x['joined_packet_decisions']==128,'ns3 RNG joins')
  return {'native_error_rng_decisions_joined':128,'all_study_streams_verified':False}
 if name=='hcraf-security-scope300':
  from security303 import verify_security
  x=verify_security(raw);need(len(x['cases'])==9,'native auth case count')
  return {'native_security_fixture_cases':9,'study_signed_envelopes_verified':False}
 raise ValueError('unapproved fixture')
def verify(tree,receipt,out):
 from elf_guard331 import inspect
 import diagnostic282
 need(os.geteuid()==0 and P==Path('/release282'),'protected sealed build runner');ctx=diagnostic282.diagnostic_context()
 diagnostic282.remaining(diagnostic282.WORK,120)
 prior=load(receipt);files,h,_=source_map(tree);need(h==prior['source_sha256'] and len(files)==prior['source_count'],'postbuild source drift')
 g=inspect(tree/'build/scratch/hcraf-runtime121')
 write(out/'COMPILE345.json',{'status':'PASS_COMPILE_AND_STATIC_HARD_DENIAL_ONLY','source_sha256':h,'elf_guard':g,**LOCKS})
 a=providers(tree,files);write(out/'PROVIDER345.json',{'source_sha256':h,'rng_candidate_sites':prior['rng_candidate_sites'],**a,**LOCKS})
 # Bind fixture results to all actual build-library file digests, not just paths.
 lib=tree/'build/lib';need(lib.is_dir(),'build libs')
 paths=sorted({p.resolve() for p in lib.iterdir() if p.is_file() and '.so' in p.name})
 need(bool(paths) and all((tree/'build').resolve() in p.parents for p in paths),'library inventory')
 libs={p.relative_to((tree/'build').resolve()).as_posix():digest(p) for p in paths};write(out/'LIBS345.json',{'source_sha256':h,'libraries':libs,**LOCKS})
 with (diagnostic282.WORK/'NATIVE345_INTENT.json').open('x') as f:json.dump({'run':ctx,'scope':'five_fixed_provider_diagnostics','fixture_names':list(FIXTURES),'source_sha256':h,**LOCKS},f)
 env={'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C','LC_ALL':'C','LD_LIBRARY_PATH':str(lib.resolve()),'LD_DEBUG':'libs','LD_BIND_NOW':'1'}
 for i,name in enumerate(FIXTURES,1):
  diagnostic282.remaining(diagnostic282.WORK,120)
  p=tree/'build/scratch'/name;need(p.is_file() and not p.is_symlink(),'fixture ELF missing')
  with p.open('rb') as f:need(f.read(4)==b'\x7fELF','fixture not ELF')
  eid=digest(p);result={'fixture':name,'fixture_elf_sha256':eid,'source_sha256':h,'library_inventory_sha256':digest(out/'LIBS345.json'),'status':'FAILED_OR_UNKNOWN',**LOCKS}
  # No credentials or raw trace in public output; one bounded launch each, stop on first failure.
  try:
   with tempfile.TemporaryDirectory(prefix='hcraf345-') as w:
    os.chmod(w,0o755);log=Path(w)/'stderr.log'
    with log.open('wb') as l:
     q=subprocess.run(['/usr/sbin/runuser','-u','nobody','--','/usr/bin/env','-i',*[f'{k}={v}' for k,v in env.items()],str(p.resolve())],cwd=w,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=l,timeout=60,check=False)
    need(q.returncode==0 and 0<log.stat().st_size<=64*1024*1024,'fixture failed or trace missing/oversized')
    raw=log.read_bytes()
    # Actual loader init records from this very fixture invocation; no inference
    # from a source file or mere library presence. Only publish counts/hashes.
    actual={}
    for line in raw.decode('utf-8','strict').splitlines():
     match=re.search(r'calling init:\s+(/[^\s]+)\s*$',line)
     if not match:continue
     f=Path(match.group(1)).resolve()
     if (tree/'build').resolve() in f.parents:
      rel=f.relative_to((tree/'build').resolve()).as_posix()
      need(rel in libs and digest(f)==libs[rel],'actual loaded build provider drift');actual[rel]=libs[rel]
     elif 'libns3' in f.name or 'libndn-cxx' in f.name:raise ValueError('external simulation provider')
    need(bool(actual),'no actual build-provider loader init evidence')
    result.update(fixture_check(name,raw),status='PASS_ISOLATED_NATIVE_FIXTURE_ONLY',trace_sha256=sha(raw),loaded_build_provider_count=len(actual),loaded_build_provider_hashes=actual)
  except Exception as e:
   result['error_class']=type(e).__name__
   write(out/f'FIXTURE345_{i}.json',result)
   raise RuntimeError('fixed fixture verification failed: '+name) from None
  write(out/f'FIXTURE345_{i}.json',result)
 need(source_map(tree)[1]==h and all(digest(p)==libs[p.relative_to((tree/'build').resolve()).as_posix()] for p in paths),'post-fixture source or provider drift')
 write(out/'COMPLETE345.json',{'status':'FIVE_FIXED_NATIVE_FIXTURES_VERIFIED_NOT_G3','fixtures_passed':5,'source_sha256':h,'study_invocations':0,'full_domain_registry_released':False,**LOCKS})
if __name__=='__main__':
 cmd,*args=sys.argv[1:]
 if cmd=='derive' and not args:
  checks=derive();subprocess.run(['/bin/bash','-euo','pipefail'],input=checks,text=True,check=True)
 elif cmd=='install' and len(args)==3:install(*map(Path,args))
 elif cmd=='verify' and len(args)==3:verify(*map(Path,args))
 else:raise ValueError('invalid command')
