"""All 84 frozen cases; root-only sealed memfd, one attempt, encrypted quarantine."""
import os,sys,stat,fcntl,shutil,zipfile,subprocess,re,time
from pathlib import Path
from authorization340 import need,digest,sha,canon,obj,CERT
from admission367 import admit,trusted
from frozen_batch340 import read_plan,write_once
from capture_io367 import seal_files,encrypt_row,same_session_abi,safe,sync_dir,LOCKS
from host_capture348 import verified_parent,dedicated
from inputs367 import verify as inputs
from capture320 import check_structure
from active_queue366 import verify as check_queue
from face367 import verify as check_face
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'retained'),str(R/'retained/prior')]
from stage278 import verify,copy
from input_probe368 import verify_input_probe,private_failure
from common278 import budget_remaining
PLAN='7cd2dd58f16fe69139747f462cb6258ecdea1808ce3878c0b9a0078a6b2386e0'
def mint(row,ctx,elf,approval):
 need(type(row) is int and 1<=row<=84 and os.geteuid()==0 and re.fullmatch('[a-f0-9]{40}',ctx['commit']) and re.fullmatch('[a-f0-9]{64}',elf) and re.fullmatch('[a-f0-9]{64}',approval),'sealed scope')
 b=f"HCRAF367_TRAIN84_RAW_ONLY:{row}:{ctx['commit']}:{elf}:{ctx['run_id']}:{approval}\n".encode()
 fd=os.memfd_create('hcraf367-train84-raw-only',os.MFD_ALLOW_SEALING|os.MFD_CLOEXEC)
 try:
  need(os.write(fd,b)==len(b),'permit write')
  fcntl.fcntl(fd,fcntl.F_ADD_SEALS,fcntl.F_SEAL_WRITE|fcntl.F_SEAL_GROW|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_SEAL);return fd
 except BaseException:os.close(fd);raise
def seal_meta(root,cipher,cert,name,files):
 need(digest(cert)==CERT,'recipient')
 plain=root/(name+'.zip');q=cipher/(name+'.cms')
 with zipfile.ZipFile(plain,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for n in files:
   f=root/safe(n);need(f.is_file() and not f.is_symlink(),'provenance file');z.write(f,n)
 subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-in',str(plain),'-out',str(q),str(cert)],check=True,timeout=60,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 need(q.is_file() and q.stat().st_size>0,'encrypted provenance');q.chmod(0o444);plain.unlink()
 write_once(root/(name+'-receipt.json'),{'ciphertext_sha256':digest(q)})
def capture(workflow,staged,root,cipher,uid,gid,budget_path,input_root):
 ctx,permit,ex=admit(workflow)
 need(not root.exists() and not cipher.exists(),'no retry')
 for p in (root.parent,cipher.parent,staged,input_root):trusted(p)
 dedicated(uid,gid);budget=obj(trusted(budget_path).read_bytes());need(budget['budget_minutes']==360,'budget pin')
 def remaining(n):return budget_remaining(budget,ctx,n,free=shutil.disk_usage(root.parent).free)
 remaining(16980)
 rows,fs,configs=inputs(input_root);cert=R/'keys/capture-recipient315.pem';need(digest(cert)==CERT,'recipient pin')
 root.mkdir(mode=0o700);cipher.mkdir(mode=0o700)
 write_once(root/'BATCH_INTENT.json',{**ctx,'plan_sha256':PLAN,'permit_sha256':permit,'planned_rows':84,'no_retry':True,**LOCKS})
 r=verified_parent(root/'parent')
 jail=staged/'jail';st=obj(trusted(staged/'stage.json').read_bytes());proof=obj(trusted(staged/'BUILD367.json').read_bytes())
 need(all(st[k]==v and proof[k]==v for k,v in ctx.items()) and st['candidate_runtime_sha256']==proof['candidate_runtime_sha256']==ex['candidate_runtime_sha256'] and st['candidate_sha256']==proof['candidate_sha256'] and st['source_inventory_sha256']==proof['source_inventory_sha256'] and proof['stage_sha256']==digest(staged/'stage.json') and proof['permit_sha256']==permit and proof['waf_returned_zero'] is True,'same-session build proof')
 from fixtures358 import NAMES,libraries
 fd=staged/'fixture-evidence';fr=obj(trusted(fd/'FIXTURES358.json').read_bytes())
 need(digest(fd/'FIXTURES358.json')==proof['fixtures_sha256'] and fr['permit_sha256']==permit and fr['stage_sha256']==digest(staged/'stage.json') and fr['source_inventory_sha256']==st['source_inventory_sha256'] and all(fr[k]==v for k,v in ctx.items()) and fr['fixture_count']==8 and tuple(x['fixture'] for x in fr['fixtures'])==NAMES,'fixture bind')
 for i,x in enumerate(fr['fixtures'],1):need(x['loaded_build_provider_hashes']==libraries(st) and digest(trusted(fd/f'{i:02}.stderr'))==x['trace_sha256'],'fixture trace')
 verify(jail,st)
 for n in ('stage.json','BUILD367.json'):shutil.copyfile(staged/n,root/n)
 shutil.copytree(fd,root/'fixture-evidence')
 need(not any(r.ROOT.glob('hcraf249-*')),'residual cgroup')
 abi=same_session_abi(r,jail,st,uid,gid,root/'abi',ctx)
 first=rows[0];argv=first['argv_review_only'];elf=st['candidate_sha256']
 def negative(tag,args,row,marker,train=False):
  prev=r.sealed
  if train:r.sealed=lambda x:mint(x,ctx,elf,permit)
  try:x=r.launch(jail,r.loader_argv(args),row,root/'abi'/f'{tag}.out',root/'abi'/f'{tag}.err',uid,gid)
  finally:r.sealed=prev
  need(x['exit_code']==86 and x['reaped'] and x['empty_after_exit'] and not x['timed_out'] and not x['live_after_main'] and x['descendants_reaped']==0 and marker in (root/'abi'/f'{tag}.err').read_bytes(),'negative guard')
  write_once(root/'abi'/f'{tag}.json',x);verify(jail,st)
 negative('no-train-permit',argv,None,b'TRAIN367_SIMULATION_NOT_AUTHORIZED')
 negative('warmup-permit-in-train',argv,1,b'TRAIN367_SIMULATION_NOT_AUTHORIZED')
 warm=read_plan(R/'evidence/FROZEN_CONFIRMATION277.json')[0]['argument_vector_template']
 negative('train-permit-in-warmup',warm,first['native_table_row'],b'WARMUP173_SIMULATION_NOT_AUTHORIZED',train=True)
 # 16 frozen train files: overlaps with old warmup inputs must have identical bytes.
 for n,h in fs.items():
  k='case/inputs/'+n
  if k in st['files']:need(st['files'][k]==h,'overlap collision')
  else:st['files'][k]=copy(input_root/'bound/inputs'/n,jail/k,h)
 verify(jail,st);write_once(root/'ACTIVE_STAGE367.json',st)
 for i,c in enumerate(rows,1):
  remaining(84*195+300)
  out=root/'abi'/f'input-{i:02}.out';err=out.with_suffix('.err')
  x=None
  try:
   x=r.launch(jail,r.loader_argv(['--train319InputCheck',c['plan_id']]),None,out,err,uid,gid)
   write_once(root/'abi'/f'input-{i:02}.process.json',x);r.validate_exit(x)
   bg=sum(1 for _ in (input_root/'bound/inputs'/c['background_file']).open('rb'))-1
   # Same ELF, same loader and same historical pre-main ObjectBase::DoSet trace
   # as the just-passed ABI probe. No other stderr is accepted.
   receipt=verify_input_probe(out,err,bg)
   write_once(root/'abi'/f'input-{i:02}.verified.json',{'sequence':i,**receipt})
   verify(jail,st)
  except BaseException:
   # This reaches only the root-private capture log; deploy exports it as CMS.
   private_failure(i,x,out,err)
   raise
 write_once(root/'PRECHECK367.json',{'input_checks':84,'input_probe_policy':'V368_EXACT_SINGLE_V252_STARTUP_TRACE','negative_guards':3,'same_session_startup_abi':True,'abi_sha256':abi,**LOCKS})
 files=['BATCH_INTENT.json','stage.json','ACTIVE_STAGE367.json','BUILD367.json','PRECHECK367.json','abi/ABI341.json','fixture-evidence/FIXTURES358.json']
 files += [f'fixture-evidence/{i:02}.stderr' for i in range(1,9)]
 files += [str(p.relative_to(root)) for p in sorted((root/'abi').iterdir()) if p.is_file() and str(p.relative_to(root)) not in files]
 seal_meta(root,cipher,cert,'batch-start',files)
 binding=obj((R/'evidence/BINDING265.json').read_bytes())
 # No retry. First structural, temporal, process or encryption error halts.
 for i,c in enumerate(rows,1):
  remaining((85-i)*195+300)
  _,ah,_=admit(workflow);need(ah==permit,'permit drift')
  dedicated(uid,gid);verify(jail,st);need(not any(r.ROOT.glob('hcraf249-*')),'residual cgroup')
  work=root/f'{i:02}';work.mkdir(mode=0o700)
  write_once(work/'intent.json',{**ctx,'sequence':i,'row_sha256':sha(canon(c)),'native_table_row':c['native_table_row'],'candidate_elf_sha256':elf,'abi_sha256':abi,'permit_sha256':permit,'argv':c['argv_review_only']})
  dest=jail/'case'/safe('evidence/train-draft/'+c['plan_id']);dest.mkdir(mode=0o700,parents=True,exist_ok=False)
  for p in (dest.parent,dest.parent.parent):p.chmod(0o755)
  os.chown(dest,uid,gid);original=r.sealed
  def sealed(row):
   need(row==c['native_table_row'],'host row binding');return mint(row,ctx,elf,permit)
  r.sealed=sealed
  try:x=r.launch(jail,r.loader_argv(c['argv_review_only']),c['native_table_row'],dest/'stdout.log',dest/'stderr.log',uid,gid)
  finally:r.sealed=original
  write_once(work/'process.json',x);need(x['reaped'] and x['empty_after_exit'],'containment')
  manifest=seal_files(dest,uid);dest.rename(work/'raw');sync_dir(dest.parent);sync_dir(work)
  write_once(work/'raw_manifest.json',manifest);ch=encrypt_row(work,cipher,i,manifest,cert)
  write_once(work/'encrypted_receipt.json',{'ciphertext_sha256':ch,'raw_manifest_sha256':digest(work/'raw_manifest.json')})
  r.validate_exit(x)
  expected=next(set(v['known_minimum_capture_files']) for v in binding['rows'] if v['topology']==c['topology'])
  need(set(manifest)==expected,'raw inventory')
  raw={n:(work/'raw'/n).read_bytes() for n in manifest}
  need(all(sha(b)==manifest[n]['sha256'] for n,b in raw.items()),'sealed raw drift')
  stc=check_structure(raw,c,configs[c['plan_id']],input_root/'bound/inputs')
  q=check_queue(*(raw[n] for n in ('stderr.log','identities.csv','epoch_maps.csv','selection147.csv')))
  f=check_face(raw['stderr.log'],raw['epoch_mutations.csv'])
  verify(jail,st)
  write_once(work/'capture-verified.json',{'sequence':i,'ciphertext_sha256':ch,'structural_sha256':sha(canon(stc)),'queue_observation_sha256':sha(canon(q)),'face_observation_sha256':sha(canon(f)),'capture_complete':True,**LOCKS})
  shutil.rmtree(work/'raw');sync_dir(work)
 write_once(root/'CAPTURE_COMPLETE.json',{'rows':84,'scientific_acceptance':False,**LOCKS})
 seal_meta(root,cipher,cert,'batch-metadata',['CAPTURE_COMPLETE.json']+[f'{i:02}/capture-verified.json' for i in range(1,85)])
