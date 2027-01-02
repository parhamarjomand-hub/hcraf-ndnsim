"""One prospective batch, capture only. No scientific verdict or upload here.
No actual release manifest, signature, authenticated approvals or workflow are shipped.
The previous scientific gate remains hard-denied.
"""
import os,sys,re,stat,zipfile,shutil,pwd,grp,subprocess
from pathlib import Path
from authorization340 import need,sha,digest,canon,PLAN,CERT,obj
from frozen_batch340 import read_plan,write_once
from admission348 import admit,trusted
from capture_io348 import seal_files,encrypt_row,same_session_abi,safe,sync_dir,LOCKS
from capture_gate341 import inspect
from boundary348 import boundary
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'retained'),str(R/'retained/prior')]
from common278 import budget_remaining
from stage278 import verify,tool
from abi278 import trace
import dependency_transition400 as dep
def verified_parent(dest):
    p=R/'retained/prior/parent249.zip'
    need(digest(p)=='b2c27b1162867c9ac6bf7db0949e2455635e02688cb1487f098a972d48ec0d27','parent pin')
    dest.mkdir(mode=0o700,exist_ok=False)
    with zipfile.ZipFile(p) as z:
        ns=z.namelist();need(len(ns)==len(set(ns)),'parent inventory')
        for n in ns:
            q=safe(n);f=dest/q;f.parent.mkdir(parents=True,exist_ok=True)
            with f.open('xb') as o:o.write(z.read(n))
            f.chmod(0o400)
    sys.path.insert(0,str(dest))
    import runner249
    need(Path(runner249.__file__).resolve()==dest/'runner249.py','runner path')
    return runner249
def dedicated(uid,gid):
    need(type(uid) is type(gid) is int and uid>0 and gid>0,'nonroot dedicated uid/gid')
    u=pwd.getpwuid(uid);need(u.pw_gid==gid and u.pw_shell in ('/usr/sbin/nologin','/sbin/nologin','/bin/false'),'nonlogin account')
    for p in Path('/proc').iterdir():
        if p.name.isdecimal():
            try:s=(p/'status').read_text()
            except (FileNotFoundError,ProcessLookupError):continue
            m=re.search(r'^Uid:\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)',s,re.M)
            need(m is None or uid not in map(int,m.groups()),'dedicated UID busy')
def encrypt_batch_metadata(root,cipherdir,cert,start=False):
    # Archive only explicit provenance files; exclude raw row directories,
    # input files, signer material and the jail.
    need(digest(cert)==CERT,'recipient pin')
    tag='batch-start' if start else 'batch-metadata'
    plain=root/(tag+'.zip');out=cipherdir/(tag+'.cms')
    files=['BATCH_INTENT.json','stage.json','BUILD348.json','abi/no-permit.json','abi/no-permit.out','abi/no-permit.err','abi/ABI341.json','DEPENDENCY_TRANSITION400.json','ABI_DEPENDENCY400.json','abi/list.out','abi/list.err','abi/probe.out','abi/probe.err','dnl-source/DNL_CURRENT_SOURCE343.json','dnl-source/dead-nonce-list.cpp','dnl-source/dead-nonce-list.hpp']
    if start:
        files+=['fixture-evidence/FIXTURES358.json']+[f'fixture-evidence/{i:02}.stderr' for i in range(1,14)]+[f'fixture-evidence/{i:02}.stdout' for i in range(9,14)]
    if not start:
        files.append('CAPTURE_COMPLETE.json')
        for i in range(1,31):files.append(f'{i:02}/capture-verified.json')
    with zipfile.ZipFile(plain,'x',zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for n in files:
            f=root/safe(n);need(f.is_file() and not f.is_symlink(),'batch provenance')
            z.write(f,n)
    plain.chmod(0o400)
    temp=root/(tag+'.tmp.cms')
    subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-in',str(plain),'-out',str(temp),str(cert)],check=True,timeout=180,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    need(temp.is_file() and temp.stat().st_size>0,'batch ciphertext')
    with out.open('xb') as f,temp.open('rb') as g:
        shutil.copyfileobj(g,f,1024*1024);f.flush();os.fsync(f.fileno())
    out.chmod(0o444);sync_dir(cipherdir);need(digest(out)==digest(temp),'batch ciphertext readback')
    plain.unlink();temp.unlink();sync_dir(root)
    return digest(out)
def capture(workflow,staged,root,cipherdir,uid,gid,budget_path):
    ctx,admission_sha,ex=admit(workflow) # must precede all launches
    need(not root.exists() and not cipherdir.exists(),'one attempt only')
    trusted(root.parent);trusted(cipherdir.parent);trusted(staged);dedicated(uid,gid)
    budget=obj(trusted(budget_path).read_bytes());need(budget['budget_minutes']==150,'fixed budget')
    budget_remaining(budget,ctx,360,free=shutil.disk_usage(root.parent).free)
    root.mkdir(mode=0o700,exist_ok=False);cipherdir.mkdir(mode=0o700,exist_ok=False)
    rows=read_plan(R/'evidence/FROZEN_CONFIRMATION277.json');cert=R/'keys/capture-recipient315.pem'
    need(digest(cert)==CERT,'recipient pin')
    write_once(root/'BATCH_INTENT.json',{**ctx,'plan_sha256':PLAN,'admission_sha256':admission_sha,'planned_rows':30,'no_retry':True,**LOCKS})
    parent_dir=root/'parent';r=verified_parent(parent_dir)
    jail=staged/'jail';st=obj(trusted(staged/'stage.json').read_bytes())
    proof=obj(trusted(staged/'BUILD348.json').read_bytes())
    need(all(proof[k]==v and st[k]==v for k,v in ctx.items()),'stage run binding')
    need(proof['candidate_runtime_sha256']==ex['candidate_runtime_sha256']==st['candidate_runtime_sha256'] and proof['stage_sha256']==digest(staged/'stage.json') and proof['candidate_sha256']==st['candidate_sha256'] and proof['source_inventory_sha256']==st['source_inventory_sha256'] and proof['waf_returned_zero'] is True and proof['permit_sha256']==admission_sha,'exact same-session build proof')
    need(proof['provider_source_inventory_sha256']=='e7d5151709e2e68d8c3ac2885a511022b10a425eb8c7d1b5920e3ddf7f29b344' and proof['source_count']==4026,'exact v78 provider with three new scratch fixtures')
    policy=dep.load_policy()
    tp=trusted(staged/'DEPENDENCY_TRANSITION400.json')
    transition=obj(tp.read_bytes())
    need(digest(tp)==st['dependency_snapshot_sha256'] and digest(dep.POLICY_FILE)==ex['dependency_policy_sha256']==st['dependency_policy_sha256']==transition['policy_sha256'],'bound dependency policy and report')
    need(all(transition[k]==v for k,v in ctx.items()) and transition['inventory']==st['files'] and transition['current_dynamic']==st['dynamic'],'exact staged dependency evidence')
    old_dynamic=obj((R/'retained/prior/DYNAMIC264.json').read_bytes())['current']
    prior=obj((R/'retained/prior/STAGING_POLICY265.json').read_bytes())['fixed_plan_fields']
    need(st['aliases']==prior['aliases'] and st['closure']==prior['closure'],'historical graph closure')
    changes=dep.validate(transition,old_dynamic,st['aliases'],st['closure'])
    need(len(changes)==st['dependency_changed_member_count'],'changed member count')
    shutil.copyfile(tp,root/'DEPENDENCY_TRANSITION400.json')
    from fixtures358 import NAMES,libraries,EXTENDED
    fd=staged/'fixture-evidence';fp=trusted(fd/'FIXTURES358.json')
    fr=obj(fp.read_bytes());need(digest(fp)==proof['fixtures_sha256'] and fr['permit_sha256']==admission_sha and fr['stage_sha256']==digest(staged/'stage.json') and fr['source_inventory_sha256']==st['source_inventory_sha256'] and all(fr[k]==v for k,v in ctx.items()),'same session fixture binding')
    need(fr['fixture_count']==8 and tuple(x['fixture'] for x in fr['fixtures'])==NAMES,'fixed fixture set')
    for i,x in enumerate(fr['fixtures'],1):
        need(x['loaded_build_provider_hashes']==libraries(st) and digest(trusted(fd/f'{i:02}.stderr'))==x['trace_sha256'],'fixture provider/raw proof')
    ne=fr['extended_fixtures']
    need(fr['extended_fixture_invocations']==5 and [(x['fixture'],x['mode']) for x in ne]==[(n,m) for n,m,_ in EXTENDED],'new isolated fixture scope')
    for i,x in enumerate(ne,9):
        need(x['loaded_build_provider_hashes']==libraries(st) and digest(trusted(fd/f'{i:02}.stderr'))==x['trace_sha256'] and digest(trusted(fd/f'{i:02}.stdout'))==x['stdout_sha256'],'new fixture provenance')
    need(all('semantic_checks' in ne[i] for i in (1,2,4)),'new fixture validator receipts')
    shutil.copytree(fd,root/'fixture-evidence')
    verify(jail,st)
    shutil.copyfile(staged/'stage.json',root/'stage.json');shutil.copyfile(staged/'BUILD348.json',root/'BUILD348.json')
    need(not any(r.ROOT.glob('hcraf249-*')),'residual cgroup')
    abi=same_session_abi(r,jail,st,uid,gid,root/'abi',ctx)
    ap=trusted(root/'abi/ABI341.json');ar=obj(ap.read_bytes())
    tr=trusted(root/'abi/probe.err')
    need(digest(ap)==abi and digest(tr)==ar['loader_debug_sha256'],'exact same-session ABI trace')
    hits,_,_=trace(tr.read_bytes(),st['aliases'])
    versions={}
    for row in changes:
        if row['added']:
            n='binary/'+row['member']
            versions[n]=dep.version_needs(tool('/usr/bin/readelf','-W','--version-info',str(jail/n)))
    edge=dep.eager_evidence(transition,hits,st['aliases'],ar,ctx,digest(staged/'stage.json'),versions)
    write_once(root/'ABI_DEPENDENCY400.json',edge)
    need(edge['all_added_edges_explained'],'unexplained added DT_NEEDED edge; no Warmup')
    verify(jail,st)
    # Exact current DNL source bytes retained for offline review; never published as raw row.
    for n,h in proof['dnl_files'].items():need(digest(trusted(staged/'dnl-source'/safe(n)))==h,'DNL source capture binding')
    shutil.copytree(staged/'dnl-source',root/'dnl-source')
    # No permit: exact row arguments cannot reach a simulator. Required same-ELF gate.
    neg=r.launch(jail,r.loader_argv(rows[0]['argument_vector_template']),None,root/'abi'/'no-permit.out',root/'abi'/'no-permit.err',uid,gid)
    need(neg['exit_code']==86 and neg['reaped'] and neg['empty_after_exit'] and not neg['timed_out'] and not neg['live_after_main'] and neg['descendants_reaped']==0,'no-permit denial')
    need(b'WARMUP173_SIMULATION_NOT_AUTHORIZED' in (root/'abi'/'no-permit.err').read_bytes(),'no-permit marker')
    write_once(root/'abi'/'no-permit.json',neg);verify(jail,st)
    start=encrypt_batch_metadata(root,cipherdir,cert,start=True)
    write_once(root/'BATCH_START_RECEIPT.json',{'ciphertext_sha256':start,'scientific_acceptance':False,**LOCKS})
    need('HCRAF_G3_NATIVE_OBSERVER' not in r.ENV,'no inherited observer toggle')
    for row in rows:
        seq=row['sequence'];budget_remaining(budget,ctx,(31-seq)*130+360,free=shutil.disk_usage(root).free)
        need(not any(r.ROOT.glob('hcraf249-*')),'residual cgroup')
        dedicated(uid,gid);verify(jail,st)
        if seq>1:need((root/f'{seq-1:02}'/'capture-verified.json').is_file(),'prior capture gate')
        work=root/f'{seq:02}';work.mkdir(mode=0o700,exist_ok=False)
        write_once(work/'intent.json',{**ctx,'frozen_row_sha256':sha(canon(row)),'sequence':seq,'argv':row['argument_vector_template'],'candidate_elf_sha256':st['candidate_sha256'],'abi_sha256':abi,'dependency_abi_sha256':digest(root/'ABI_DEPENDENCY400.json'),'admission_sha256':admission_sha,'observer_mode':'1'})
        dest=jail/'case'/safe(row['output_relative'])
        dest.mkdir(mode=0o700,parents=True,exist_ok=False)
        for par in (dest.parent,dest.parent.parent):par.chmod(0o755)
        os.chown(dest,uid,gid)
        # Exactly the same observer-on mode for both frozen A/B arms.
        # Never set this in the no-permit check, startup ABI or isolated legacy fixtures.
        r.ENV['HCRAF_G3_NATIVE_OBSERVER']='1'
        try:
            proc=r.launch(jail,r.loader_argv(row['argument_vector_template']),seq,dest/'stdout.log',dest/'stderr.log',uid,gid)
        finally:
            del r.ENV['HCRAF_G3_NATIVE_OBSERVER']
        write_once(work/'process.json',proc)
        need(proc['reaped'] is True and proc['empty_after_exit'] is True,'uncontained output')
        m=seal_files(dest,uid);dest.rename(work/'raw');sync_dir(dest.parent);sync_dir(work)
        write_once(work/'raw_manifest.json',m)
        cipher=encrypt_row(work,cipherdir,seq,m,cert)
        write_once(work/'encrypted_receipt.json',{'ciphertext_sha256':cipher,'raw_manifest_sha256':digest(work/'raw_manifest.json')})
        raw={n:(work/'raw'/n).read_bytes() for n in m}
        need(all({'size':len(b),'sha256':sha(b)}==m[n] for n,b in raw.items()),'sealed raw drift')
        structural=inspect(seq,raw,proc,rows,parent_dir)
        endpoint=boundary(raw,row)
        verify(jail,st)
        # Merely confirms capture; no domain scientific acceptance.
        write_once(work/'capture-verified.json',{'sequence':seq,'ciphertext_sha256':cipher,'raw_manifest_sha256':digest(work/'raw_manifest.json'),'structural_capture_sha256':sha(canon(structural)),'boundary_sha256':sha(canon(endpoint)),'observer_trace_transport':structural['observer_trace_transport'],'capture_complete':True,'scientific_acceptance':False,**LOCKS})
        shutil.rmtree(work/'raw');sync_dir(work)
    write_once(root/'CAPTURE_COMPLETE.json',{'rows':30,'pairs_planned':15,'status':'RAW_CAPTURE_ONLY_INDEPENDENT_15_DOMAIN_REVIEW_REQUIRED','scientific_acceptance':False,**LOCKS})
    meta=encrypt_batch_metadata(root,cipherdir,cert)
    write_once(root/'BATCH_METADATA_RECEIPT.json',{'ciphertext_sha256':meta,'rows':30,'scientific_acceptance':False,**LOCKS})
    return {'ciphertext_rows':30,'structurally_captured_rows':30,'encrypted_batch_provenance':True,'scientific_acceptance':False,**LOCKS}
if __name__=='__main__':raise SystemExit('Run only via exact protected workflow and signed permit')
