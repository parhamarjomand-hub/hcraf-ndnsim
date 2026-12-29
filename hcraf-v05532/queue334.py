"""One fixed input-free Native fixture. Logs remain local; output aggregate only."""
from pathlib import Path
import collections, hashlib, json, os, re, sys, tempfile, subprocess
P=Path(__file__).resolve().parent
def need(b,m):
    if not b: raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
DEV='PointToPointNetDevice::'; OBJ='ObjectBase::'; Q='QueueBase::'; C='PointToPointChannel::'
# Expected ordered entries for the exact legacy implementation.
EXPECT={
 'QUIESCENT':[],
 'DIRECT_REPLACE_RESTORE':[DEV+'SetQueue']*2,
 'ATTRIBUTE_REPLACE_RESTORE':[OBJ+'SetAttribute',OBJ+'DoSet',OBJ+'SetAttributeFailSafe',OBJ+'DoSet'],
 'RAW_ACCESSOR_REPLACE_RESTORE':[],
 'DIRECT_CAPACITY_RESTORE':[Q+'SetMaxSize']*2,
 'ATTRIBUTE_CAPACITY_RESTORE':[OBJ+'SetAttribute',OBJ+'DoSet',Q+'SetMaxSize',OBJ+'SetAttributeFailSafe',OBJ+'DoSet',Q+'SetMaxSize'],
 'OBSERVER_OWNER_REPLACEMENT':[DEV+'SetQueue']*2,
 'CHANNEL_REATTACH':[DEV+'Attach',C+'Attach',DEV+'NotifyLinkUp']*2,
 'DISPOSE':[DEV+'DoDispose']*2}
PIN={
 'src/network/utils/queue.cc':'42c8e5f6063dcbbc5a6d5e367ceaccfb5358ae62173bfb893d9f5ad2b1f6795a',
 'src/network/utils/queue.h':'d96c9ed6785b7f347e373e52edeccc57cd347d068713873fe1b6b2f4fca70c92',
 'src/point-to-point/model/point-to-point-net-device.cc':'e2a8b966a986586658c2144dc76e6bbf27dd23e7034954baae0263199b508e86',
 'src/point-to-point/model/point-to-point-channel.cc':'b4bb776c8187c66ffb6cb2490d54eaac366defb39abe28689a44613402b03486',
 'src/core/model/object-base.cc':'46af9ad4d0cde13f64c5ccef4454e8559780af64eecbd3b241b39c2bd911aebf',
 'src/core/model/pointer.h':'2e4b3e6fe583a01a656ca688206921ae2d0af97bba9486c82382301e8f2beb62',
 'src/core/model/attribute-accessor-helper.h':'9d37fdc1af7fe3bb7a2df9e3654c0dc1992588d253103a2e04de9d76f1dfa38c',
 'src/core/model/type-id.h':'855a8a9258ff424112fce64add02366d2d02754a066678f79a8e4751460883e0',
 'src/core/model/attribute.h':'f4c2a03a92aa41204d8e5bf8b6d503612804ef6592fd8cfb957a6b1d3b9cb493',
 'scratch/hcraf-trace194.hpp':'711332dd58866027e9a22a03a9741e5554984eddadb2c21012086d125e9e9a1c'}
LOCKS={'G3_accepted':False,'G3_pairs_accepted':0,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'official_dataset_rows':0,'Congestion':None,'FutureCongestion':None,'historical_full_lifetime_verified':False,'study_invocations':0,'train_invocations':0}
def source_pins(tree):
    for n,h in PIN.items():
        p=tree/n
        need(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,'provider pin '+n)
    return dict(PIN)
def parse(b):
    pos=0; stage=None; entries=[]; gates=[]; result={}; done=False
    for line in b.splitlines():
        if line.startswith(b'V334_BEGIN,'):
            name=line[len(b'V334_BEGIN,'):].decode('ascii')
            need(not done and stage is None and pos<len(EXPECT) and name==list(EXPECT)[pos],'stage order')
            stage=name; entries=[];gates=[]
        elif line.startswith(b'V334_END,'):
            name=line[len(b'V334_END,'):].decode('ascii')
            need(stage is not None and name==stage,'end order')
            need(entries==gates==EXPECT[stage],'hook coverage differs from frozen expectation '+stage)
            result[stage]={'entry_count':len(entries),'gated_count':len(gates)};stage=None;pos+=1
        elif line.startswith(b'V163_MUTATOR_ENTRY'):
            m=re.fullmatch(rb'V163_MUTATOR_ENTRY,([A-Za-z0-9_:]+),(0x[0-9a-fA-F]+)',line)
            need(m is not None and int(m[2],16)>0,'entry format')
            if stage is not None:entries.append(m[1].decode())
        elif line.startswith(b'V123_MUTATION'):
            m=re.fullmatch(rb'V123_MUTATION,([A-Za-z0-9_:]+)',line)
            need(m is not None and stage is not None,'gated event outside stage')
            gates.append(m[1].decode())
        elif line==b'V334_FIXTURE_PASS':
            need(not done and stage is None and pos==len(EXPECT),'premature or duplicate pass');done=True
        elif line.startswith(b'V334_') or b'V194_BLOCKED_UNRESOLVED_TRACE' in line:
            raise ValueError('failure or unknown fixture marker')
    need(done and len(result)==len(EXPECT),'incomplete fixture')
    return {'version':'0.55.32','status':'PASS_NATIVE_LEGACY_BLIND_SPOT_DIAGNOSTIC_ONLY','stages':result,'stages_passed':len(result),'silent_raw_accessor_replacement_demonstrated':True,'observer_retains_old_queue_diagnostic':True,'native_fixture_invocations':1,'event_loop_invocations':0,**LOCKS}
def parser_tests():
    # Synthetic parser controls: not Native evidence.
    a=[]
    for n,hooks in EXPECT.items():
        a.append('V334_BEGIN,'+n)
        for h in hooks:a.extend(['V163_MUTATOR_ENTRY,'+h+',0x1','V123_MUTATION,'+h])
        a.append('V334_END,'+n)
    a.append('V334_FIXTURE_PASS'); b='\n'.join(a)+'\n';need(parse(b.encode())['stages_passed']==9,'positive parser')
    negatives=[
     b.replace('V334_END,QUIESCENT\n','',1),
     b.replace('V334_FIXTURE_PASS','V334_FIXTURE_FAIL',1),
     b.replace('V163_MUTATOR_ENTRY,PointToPointNetDevice::SetQueue,0x1\n','',1),
     b.replace('V123_MUTATION,PointToPointNetDevice::SetQueue\n','',1),
     b.replace('0x1','not-a-pointer',1),
     b.replace('V334_BEGIN,QUIESCENT','V334_BEGIN,MISSING',1),
     b.replace('V334_END,RAW_ACCESSOR_REPLACE_RESTORE','V123_MUTATION,ObjectBase::DoSet\nV334_END,RAW_ACCESSOR_REPLACE_RESTORE',1),
     b+'V334_FIXTURE_PASS\n',
     b.replace('V334_BEGIN,DISPOSE','V334_BEGIN,DISPOSE\nV194_BLOCKED_UNRESOLVED_TRACE 1',1)]
    for x in negatives:
        try:parse(x.encode())
        except ValueError:pass
        else:raise AssertionError('unsafe parser acceptance')
    return {'synthetic_parser_positive':1,'synthetic_parser_negative':len(negatives),'native_fixture_invocations':0}
def install(tree,receipt):
    p=tree/'scratch/hcraf-queue334.cc';need(not p.exists(),'fixture collision')
    pins=source_pins(tree)
    raw=(P/'hcraf-queue334.cc').read_bytes();p.write_bytes(raw)
    receipt.write_text(json.dumps({'source_pins':pins,'fixture_sha256':sha(raw),**LOCKS},sort_keys=True)+'\n')
def run(tree,out):
    p=tree/'build/scratch/hcraf-queue334'
    fixture=tree/'scratch/hcraf-queue334.cc'
    need(p.is_file() and not p.is_symlink() and p.read_bytes()[:4]==b'\x7fELF','fixture ELF')
    pins=source_pins(tree)
    need(sha(fixture.read_bytes())==sha((P/'hcraf-queue334.cc').read_bytes()),'fixture source drift')
    # Direct ELF, not waf --run. No inherited token/approval variables.
    env={'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C','LC_ALL':'C',
         'LD_LIBRARY_PATH':str((tree/'build/lib').resolve())}
    # Called only by the sealed protected job. Running as nobody inside the
    # already isolated container; only aggregate evidence leaves it.
    need(os.geteuid()==0 and P==Path('/release282'),'protected sealed build runner required')
    import diagnostic282
    ctx=diagnostic282.diagnostic_context()
    diagnostic282.remaining(diagnostic282.WORK,60)
    # A fail-closed one-shot marker on the root-owned protected state mount.
    intent=diagnostic282.WORK/'QUEUE334_FIXTURE_INTENT.json'
    with intent.open('x') as f:
        json.dump({'scope':'queue334_input_free_fixture_only','run':ctx,'study_invocations':0,'fixture_elf_sha256':sha(p.read_bytes())},f,sort_keys=True)
    with tempfile.TemporaryDirectory(prefix='hcraf334-') as w:
        os.chmod(w,0o755)
        log=Path(w)/'stderr.log'
        with log.open('wb') as l:
            r=subprocess.run(['/usr/sbin/runuser','-u','nobody','--','/usr/bin/env','-i',*[f'{k}={v}' for k,v in env.items()],str(p.resolve())],cwd=w,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=l,timeout=30,check=False)
        need(r.returncode==0 and log.stat().st_size<1_000_000,'fixture failed or oversized')
        result=parse(log.read_bytes())
    result.update(source_pins=pins,fixture_sha256=sha(fixture.read_bytes()),fixture_elf_sha256=sha(p.read_bytes()))
    out.write_text(json.dumps(result,sort_keys=True)+'\n')
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='test' and not args:print(json.dumps(parser_tests(),sort_keys=True))
    elif cmd=='install' and len(args)==2:install(*map(Path,args))
    elif cmd=='run' and len(args)==2:run(*map(Path,args))
    else:raise ValueError('arguments')
