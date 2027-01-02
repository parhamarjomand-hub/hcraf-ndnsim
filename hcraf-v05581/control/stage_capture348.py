"""Private same-build stage candidate. No standalone execution or automatic admission."""
import os,sys,re,zipfile,stat,json
from pathlib import Path
from authorization340 import need,sha,digest,obj,PLAN
import source_capture348 as source_capture347
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'retained'),str(R/'retained/prior')]
import stage278 as old
from frozen_batch340 import write_once
import dependency_transition400 as dep
PARENT='b2c27b1162867c9ac6bf7db0949e2455635e02688cb1487f098a972d48ec0d27'
def stage(tree,root,report,ctx):
    need(os.geteuid()==0,'protected root')
    src=source_capture347.verify(tree)
    bfile=R/'evidence/BINDING265.json';need(digest(bfile)=='4a0ba7c389dc175d5518c22cb50e96d4485694dc152030d558a718572fc3c7a5','binding')
    b=obj(bfile.read_bytes());need(len(b['members'])==41 and len(b['system'])==32 and len(b['inputs'])==6,'binding counts')
    prior=obj((R/'retained/prior/STAGING_POLICY265.json').read_bytes())['fixed_plan_fields']
    old_d=obj((R/'retained/prior/DYNAMIC264.json').read_bytes())['current']
    root.mkdir(mode=0o755,exist_ok=False);bd=tree/'build';inventory={}
    actual={x.name for x in (bd/'lib').iterdir() if x.is_file() and '.so' in x.name}
    need(actual=={Path(n).name for n in b['members'] if n!='candidate.elf'},'build library members')
    for n in b['members']:
        f=bd/'scratch/hcraf-runtime121' if n=='candidate.elf' else bd/'lib'/Path(n).name
        inventory['binary/'+n]=old.copy(f,root/'binary'/old.safe(n))
    for n,h in b['system'].items():
        need(n.startswith('/usr/lib/x86_64-linux-gnu/'),'system pin')
        inventory['system'+n]=old.copy(Path(n),root/('system'+n),h)
    p=R/'retained/prior/parent249.zip';need(digest(p)==PARENT,'input archive pin')
    z=old.zipfiles(p)
    for n,h in b['inputs'].items():
        need(sha(z[n])==h,'frozen input pin')
        f=root/'case'/old.safe(n);f.parent.mkdir(parents=True,exist_ok=True)
        with f.open('xb') as o:o.write(z[n])
        f.chmod(0o444);inventory['case/'+n]=h
    dyn={}
    for n in inventory:
        if n.startswith(('binary/','system/')):
            hdr=old.tool('/usr/bin/readelf','-hW',str(root/n))
            need('ELF64' in hdr and 'little endian' in hdr and 'X86-64' in hdr,'ELF arch')
            dyn[n]=old.dynamic(root/n)
    dep.load_policy()
    transition=dep.snapshot(old_d,dyn,inventory,prior['aliases'],ctx,digest(dep.POLICY_FILE))
    transition_path=report.with_name('DEPENDENCY_TRANSITION400.json')
    write_once(transition_path,transition)
    aliases,order=old.graph(dyn)
    need(aliases==prior['aliases'] and sorted(order)==prior['closure'],'loader closure drift')
    interp=re.findall(r'\[Requesting program interpreter: ([^\]]+)\]',old.tool('/usr/bin/readelf','-lW',str(root/'binary/candidate.elf')))
    need(interp==[old.INTERP],'interpreter')
    changed=dep.validate(transition,old_d,aliases,prior['closure'])
    dis=old.tool('/usr/bin/objdump','--disassemble=main','--demangle',str(root/'binary/candidate.elf'))
    need('<main>:' in dis and 'nativeWarmupEntrypoint232' in dis and 'consumeHostFence' in dis and not any(s in dis for s in ('Simulator::Run','Simulator::Destroy')),'main fence structure')
    lib=root/'lib';lib.mkdir(mode=0o755)
    for n,f in aliases.items():(lib/n).symlink_to('../'+f)
    for f in (root,*root.rglob('*')):
        if not f.is_symlink() and f.is_dir():f.chmod(0o755)
    for n in ('binary/candidate.elf',old.LOADER):(root/n).chmod(0o555)
    need(len(inventory)==79 and len(aliases)==72 and len(order)==73,'stage shape')
    priorlibs=obj((R/'evidence/LIBS345.json').read_bytes())['libraries']
    newlibs={'lib/'+Path(n).name:inventory['binary/'+n] for n in b['members'] if n!='candidate.elf'}
    need(set(newlibs)==set(priorlibs),'same build provider membership')
    plan={'schema':'V347_CAPTURE_ONLY_SAME_BUILD_STAGE',**ctx,'source_inventory_sha256':src['source_inventory_sha256'],'candidate_runtime_sha256':src['candidate_runtime_sha256'],'plan_sha256':PLAN,'candidate_sha256':inventory['binary/candidate.elf'],'files':inventory,'aliases':aliases,'closure':sorted(order),'actual_dynamic_order':order,'dynamic':dyn,'main_disassembly_sha256':sha(dis.encode()),'loader':'/'+old.LOADER,'library_path':'/lib','interpreter':old.INTERP,'candidate':'/binary/candidate.elf','prior_fixture_provider_bytes_match':newlibs==priorlibs,'provider_drift_count':sum(newlibs[n]!=priorlibs[n] for n in newlibs),'dependency_snapshot_sha256':digest(transition_path),'dependency_policy_sha256':digest(dep.POLICY_FILE),'dependency_changed_member_count':len(changed),'runtime_abi_verified':False,'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0}
    old.verify(root,plan);need(source_capture347.verify(tree)==src,'source drift during staging')
    write_once(report,plan)
    return plan
