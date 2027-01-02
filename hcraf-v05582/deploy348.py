"""Provision exact signed root release; host execution and ciphertext-only export."""
import hashlib,json,os,sys,stat,shutil,re,pwd,subprocess
from pathlib import Path
BASE=Path('/hcraf-v282/state')
ROOT=BASE/'g3release'
POLICY=Path('/etc/hcraf/v400')
LABEL='hcraf-stage1am-f3-p12r-g3-v0.55.82.yml'
WORKFLOW=POLICY/LABEL
def need(x,m):
 if not x:raise ValueError(m)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_bytes())
def valid(n):return isinstance(n,str) and re.fullmatch(r'[A-Za-z0-9_.\-/]+',n) and not n.startswith('/') and all(x not in ('','.','..') for x in n.split('/'))
def copy(a,b,h=None):
 need(a.is_file() and not a.is_symlink() and (h is None or digest(a)==h),'release file integrity')
 b.parent.mkdir(parents=True,exist_ok=True)
 with a.open('rb') as f,b.open('xb') as g:shutil.copyfileobj(f,g,1024*1024)
 b.chmod(0o400);need(digest(b)==digest(a),'copy integrity')
def imports():
 sys.path.insert(0,str(ROOT/'control'))
def provision(repo):
 need(os.geteuid()==0 and not ROOT.exists() and not POLICY.exists(),'fresh root release')
 public=repo/'hcraf-v05582';derived=Path('/hcraf-v282/release')
 m=load(public/'RELEASE400.json');need(set(m)=={'scope','files','workflow_file','run_title'} and m['workflow_file']==LABEL,'release manifest')
 ROOT.mkdir(mode=0o700);POLICY.mkdir(mode=0o700,parents=True)
 for n,h in m['files'].items():
  need(valid(n),'release path')
  if n.startswith('retained/prior/'):a=derived/'prior'/n.split('/')[-1]
  elif n.startswith('retained/'):a=derived/n.split('/')[-1]
  elif n in ('evidence/BINDING265.json','evidence/FROZEN_CONFIRMATION277.json'):a=derived/n
  elif n in ('source/ALL18.patch','source/INTEGRATED_PINS.json'):
   a=repo/'hcraf-v05578'/Path(n).name
  else:
   a=public/n
   if not a.is_file():a=repo/'hcraf-v05581'/n
   if not a.is_file():a=repo/'hcraf-v05579'/n
   if not a.is_file():a=repo/'hcraf-v05555'/n
  copy(a,ROOT/n,h)
 copy(public/'RELEASE400.json',POLICY/'RELEASE400.json')
 copy(public/'PERMIT400.json',POLICY/'PERMIT400.json')
 copy(repo/'.github/workflows'/LABEL,WORKFLOW)
 imports();from admission348 import admit
 ctx,ah,ex=admit(WORKFLOW)
 from frozen_batch340 import write_once
 write_once(BASE/'G3_ADMISSION348.json',{**ctx,'permit_sha256':ah,'release_manifest_sha256':ex['release_manifest_sha256']})
 print('ADMITTED: signed capture-only release; no study invocation')
def run():
 imports();from host_capture348 import capture
 u=pwd.getpwnam('hcraf282diagnostic')
 capture(WORKFLOW,BASE/'g3stage',BASE/'g3capture',BASE/'g3cipher',u.pw_uid,u.pw_gid,BASE/'budget.json')
 print('CAPTURE: encrypted 30-row batch; scientific acceptance not granted')
def export(out):
 # Only exact CMS files from protected root; no logs, manifests, keys or raw paths.
 out.mkdir(mode=0o755,exist_ok=False);cipher=BASE/'g3cipher';root=BASE/'g3capture'
 verified=0;rows=0;start=False;complete=False
 if cipher.is_dir() and not cipher.is_symlink():
  for i in range(1,31):
   f=cipher/f'row-{i:02}.cms';q=root/f'{i:02}'/'encrypted_receipt.json'
   if not f.is_file() or f.is_symlink() or not q.is_file() or q.is_symlink():continue
   h=load(q)['ciphertext_sha256'];copy(f,out/f.name,h);(out/f.name).chmod(0o444);rows+=1
   v=root/f'{i:02}'/'capture-verified.json'
   if v.is_file() and not v.is_symlink() and load(v)['ciphertext_sha256']==h:verified+=1
  for n,receipt in (('batch-start.cms','BATCH_START_RECEIPT.json'),('batch-metadata.cms','BATCH_METADATA_RECEIPT.json')):
   f=cipher/n;q=root/receipt
   if f.is_file() and not f.is_symlink() and q.is_file() and not q.is_symlink():
    copy(f,out/n,load(q)['ciphertext_sha256']);(out/n).chmod(0o444)
    if n=='batch-start.cms':start=True
    else:complete=True
 # Authorized diagnostic failure logs are ciphertext only, allowing private debugging
 # without disclosing source snippets, paths, or raw observations.
 encrypted_diagnostic=False
 dependency_stage=False;dependency_abi=False
 if (BASE/'G3_ADMISSION348.json').is_file() and (ROOT/'keys/capture-recipient315.pem').is_file():
  cert=ROOT/'keys/capture-recipient315.pem'
  need(digest(cert)=='492af1b4d61a5c0b77144fa1d91f9082ada7f9e34d5532d7cf235d559a5eba4c','diagnostic recipient')
  for tag,f in (('stage',BASE/'g3stage/DEPENDENCY_TRANSITION400.json'),('abi',root/'ABI_DEPENDENCY400.json')):
   if not f.is_file() or f.is_symlink():continue
   st=f.lstat();need(stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1 and not st.st_mode&0o022 and 0<st.st_size<=2*1024*1024,'dependency diagnostic receipt')
   q=out/('dependency-'+tag+'-diagnostic.cms')
   subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-in',str(f),'-out',str(q),str(cert)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=60)
   need(q.is_file() and q.stat().st_size>0,'dependency diagnostic cipher')
   if tag=='stage':dependency_stage=True
   else:dependency_abi=True
  for phase,n in (('build','g3_build_private.log'),('capture','g3_capture_private.log')):
   f=BASE/n
   if not f.is_file() or f.is_symlink() or f.stat().st_size==0:continue
   # Only bounded tail, never output plaintext to the workflow log.
   with f.open('rb') as g:
    g.seek(max(0,f.stat().st_size-2*1024*1024));data=g.read()
   q=out/(phase+'-diagnostic.cms')
   subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-out',str(q),str(cert)],input=data,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=60)
   need(q.is_file() and q.stat().st_size>0,'diagnostic cipher');encrypted_diagnostic=True
  # Preserve exact fixed-fixture stderr only on incomplete build staging. It
  # may be used for private parser diagnosis, never as scientific acceptance.
  fd=BASE/'g3stage'/'fixture-evidence'
  if fd.is_dir() and not fd.is_symlink() and not (BASE/'g3stage'/'BUILD348.json').exists():
   candidates=[]
   for i in range(1,14):
    f=fd/f'{i:02}.stderr'
    if not f.is_file() or f.is_symlink():continue
    st=f.lstat()
    if stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1 and 0<st.st_size<=64*1024*1024:candidates.append((i,f))
   if candidates:
    i,f=candidates[-1];q=out/f'fixture-{i:02}-diagnostic.cms'
    subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-in',str(f),'-out',str(q),str(cert)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=180)
    need(q.is_file() and q.stat().st_size>0,'fixture diagnostic cipher');encrypted_diagnostic=True
 result={'version':'0.55.82','encrypted_diagnostic':encrypted_diagnostic,'encrypted_dependency_stage_report':dependency_stage,'encrypted_dependency_abi_report':dependency_abi,'run_id':os.environ.get('GITHUB_RUN_ID'),'commit':os.environ.get('GITHUB_SHA'),'encrypted_rows':rows,'structurally_verified_rows':verified,'encrypted_start_provenance':start,'encrypted_complete_metadata':complete,'capture_complete':rows==verified==30 and start and complete,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0,'Congestion':None,'FutureCongestion':None}
 (out/'STATUS348.json').write_text(json.dumps(result,sort_keys=True)+'\n')
 for f in out.iterdir():f.chmod(0o444)
 print('Encrypted artifacts and aggregate status exported')
if __name__=='__main__':
 need(os.geteuid()==0,'protected root only')
 if len(sys.argv)==3 and sys.argv[1]=='provision':provision(Path(sys.argv[2]))
 elif len(sys.argv)==2 and sys.argv[1]=='capture':run()
 elif len(sys.argv)==3 and sys.argv[1]=='export':export(Path(sys.argv[2]))
 else:raise SystemExit('invalid fixed operation')
