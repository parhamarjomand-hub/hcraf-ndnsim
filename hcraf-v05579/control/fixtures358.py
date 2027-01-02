"""One fixed isolated fixture suite within the already admitted build.
Raw logs remain in protected root and enter encrypted batch provenance only.
"""
import os,sys,re,subprocess,tempfile
from pathlib import Path
from authorization340 import need,digest,sha
from frozen_batch340 import write_once
NAMES=('hcraf-dnl-collision290','hcraf-dnl-fixture279','hcraf-rib-fib-fixture281','hcraf-ns3-owner300','hcraf-security-scope300','hcraf-cs-fixture279','hcraf-cs-priority290','hcraf-rib-remove-retry291')
RETRY=NAMES[-1]
# Five fixed launches of three isolated mains: compare on/off without
# changing the 30 frozen Warmup rows.
EXTENDED=(
 ('hcraf-g3-teardown-fixture','off',{}),
 ('hcraf-g3-teardown-fixture','on',{'HCRAF_G3_TEARDOWN_FIXTURE':'1'}),
 ('hcraf-g3-physical-attribute-fixture','fixed',{}),
 ('hcraf-g3-cross-layer-fixture','off',{'HCRAF_G3_NATIVE_OBSERVER':'0'}),
 ('hcraf-g3-cross-layer-fixture','on',{'HCRAF_G3_NATIVE_OBSERVER':'1'}),
)

def fixture_check(name,raw):
    sys.path.insert(0,'/release282')
    from native345 import fixture_check as old
    if name in NAMES[:5]:return old(name,raw)
    if name==NAMES[5]:
        from verify_cs279 import verify
        r=verify(raw);need(r['status']=='ISOLATED_CS_LRU_FIXTURE_OBSERVED_CHECKS_ONLY','CS LRU terminal')
        return {'native_cs_lru_verified':True}
    if name==NAMES[6]:
        from gap291.verify290 import verify_cs
        r=verify_cs(raw);need(r['priority_fifo_covered'],'CS priority FIFO terminal')
        return {'native_cs_priority_fifo_verified':True}
    need(name==RETRY,'fixed fixture')
    from gap291.verify_retry291 import verify
    r=verify(raw);need(r['native_remove_timeout_retry'] and r['fault_before_handler'],'actual native retry terminal')
    return {'native_remove_timeout_retry_verified':True,'native_timeout_ms':r['native_timeout_ms'],'diagnostic_fault_injected':True,'study_provider_acceptance':False}
def libraries(stage):
    entries={n:v for n,v in stage['files'].items() if n.startswith('binary/') and '.so' in Path(n).name}
    normalized={Path(n).name:v for n,v in entries.items()}
    need(len(entries)==len(normalized)==40,'exact library inventory')
    return normalized
def loaded(raw,build,expected):
    lib=build/'lib';actual={}
    for line in raw.decode('utf-8','strict').splitlines():
        m=re.search(r'calling init:\s+(/[^\s]+)\s*$',line)
        if not m:continue
        f=Path(m.group(1)).resolve()
        if f.parent==lib:
            need(f.name in expected and f.name not in actual and digest(f)==expected[f.name],'fixture provider drift')
            actual[f.name]=expected[f.name]
        else:
            need(f.name not in expected and 'libns3' not in f.name and 'libndn-cxx' not in f.name,'external provider')
    need(actual==expected,'missing provider proof')
    return actual
def arm_ref(p):
    data=subprocess.run(['/usr/bin/nm','-D','--undefined-only',str(p)],capture_output=True,check=True,timeout=30).stdout
    return b'hcrafArmRemoveTimeout291' in data
# The retained capture modules and the derived diagnostic modules intentionally
# have identical module names but different root directories. Importing
# diagnostic282 in the capture interpreter would reuse retained common278.R.
# Keep the original admission, sealed manifest, context and budget checks in
# a fresh isolated Python process using only the root-owned derived release.
REMAINING_CODE = ("import sys; sys.path.insert(0,'/release282'); "
                  "import diagnostic282; diagnostic282.remaining(diagnostic282.WORK,4380)")
def fixture_remaining():
    subprocess.run(['/usr/bin/python3','-I','-B','-c',REMAINING_CODE],
                   stdin=subprocess.DEVNULL,check=True,timeout=120)
def run(tree,staged,stage,ctx,permit,source_sha):
    need(os.geteuid()==0,'protected root')
    build=(tree/'build').resolve();lib=build/'lib';expected=libraries(stage)
    need(not arm_ref(build/'scratch/hcraf-runtime121'),'capture ELF references diagnostic arm')
    need(all(not arm_ref(lib/n) for n in expected),'provider references diagnostic arm')
    d=staged/'fixture-evidence';d.mkdir(mode=0o700,exist_ok=False)
    env={'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C','LC_ALL':'C','LD_LIBRARY_PATH':str(lib),'LD_DEBUG':'libs','LD_BIND_NOW':'1'}
    records=[]
    for i,name in enumerate(NAMES,1):
        fixture_remaining()
        p=build/'scratch'/name;need(p.is_file() and not p.is_symlink() and arm_ref(p)==(name==RETRY),'fixture ELF scope')
        with p.open('rb') as f:need(f.read(4)==b'\x7fELF','not ELF')
        eh=digest(p);e=dict(env)
        if name==RETRY:e['HCRAF358_RETRY_FIXTURE']='isolated_retry_only'
        log=d/f'{i:02}.stderr'
        with tempfile.TemporaryDirectory(prefix='hcraf358-') as td,log.open('xb') as f:
            os.chmod(td,0o755)
            q=subprocess.run(['/usr/bin/timeout','--kill-after=5s','60s','/usr/sbin/runuser','-u','nobody','--','/usr/bin/env','-i',*[f'{k}={v}' for k,v in e.items()],str(p)],cwd=td,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=f,timeout=70)
        need(q.returncode==0 and 0<log.stat().st_size<=64*1024*1024,'fixture failed or trace missing')
        raw=log.read_bytes();actual=loaded(raw,build,expected);sem=fixture_check(name,raw)
        need(raw.count(b'V358_FAULT_ARM\n')==(1 if name==RETRY else 0),'fault arm scope')
        need(name==RETRY or b'V291_FAULT\t' not in raw,'unexpected fault')
        records.append({'fixture':name,'fixture_elf_sha256':eh,'trace_sha256':sha(raw),'loaded_build_provider_hashes':actual,'semantic_checks':sem})
    extension=run_extension(build,d,env,expected)
    need(all(digest(lib/n)==v for n,v in expected.items()),'post-fixture binary drift')
    out={**ctx,'permit_sha256':permit,'source_inventory_sha256':source_sha,'stage_sha256':digest(staged/'stage.json'),'fixtures':records,'fixture_count':8,'extended_fixtures':extension,'extended_fixture_invocations':5,'scientific_acceptance':False,'G3_accepted':False}
    write_once(d/'FIXTURES358.json',out)
    return digest(d/'FIXTURES358.json')

def run_extension(build,d,env,expected):
    from fixture_validator import validate as teardown_check
    from validate_physical_fixture import validate as physical_check
    from replay_cross_layer import validate as bridge_check
    from replay_native_events import replay as event_check
    rows=[]
    for i,(name,mode,settings) in enumerate(EXTENDED,9):
        fixture_remaining()
        p=build/'scratch'/name
        need(p.is_file() and not p.is_symlink() and not arm_ref(p),'new fixed fixture ELF')
        with p.open('rb') as f:need(f.read(4)==b'\x7fELF','fixture ELF magic')
        e=dict(env);e.update(settings);err=d/f'{i:02}.stderr';out=d/f'{i:02}.stdout'
        with tempfile.TemporaryDirectory(prefix='hcraf399-') as td,err.open('xb') as g,out.open('xb') as f:
            os.chmod(td,0o755)
            q=subprocess.run(['/usr/bin/timeout','--kill-after=5s','60s','/usr/sbin/runuser','-u','nobody','--','/usr/bin/env','-i',*[f'{k}={v}' for k,v in e.items()],str(p)],cwd=td,stdin=subprocess.DEVNULL,stdout=f,stderr=g,timeout=70)
        need(q.returncode==0 and 0<err.stat().st_size<=64*1024*1024 and out.stat().st_size<=1024*1024,'new fixture process/size')
        raw=err.read_bytes();actual=loaded(raw,build,expected)
        need(b'V358_FAULT_ARM' not in raw and b'V291_FAULT\t' not in raw,'no diagnostic fault in new fixtures')
        rows.append({'fixture':name,'mode':mode,'fixture_elf_sha256':digest(p),'trace_sha256':digest(err),'stdout_sha256':digest(out),'loaded_build_provider_hashes':actual})
        # After each complete pair, run its actual independent validator.
        if i==10:rows[-1]['semantic_checks']=teardown_check(d/'09.stderr',err)
        if i==11:rows[-1]['semantic_checks']=physical_check(raw,q.returncode)
        if i==13:
            off=(d/'12.stderr').read_bytes()
            need((d/'12.stdout').read_bytes()==out.read_bytes() and b'V390_NATIVE' not in off and b'V391_DOMAIN' not in off,'observer off/on stdout or off contamination')
            def legacy(b):return [l.split(b'\t')[:-1] for l in b.splitlines() if l.startswith((b'V168_EVENT\t',b'V171_CONTEXT_PUSH\t'))]
            need(legacy(off)==legacy(raw),'observer changed ordered fixture scheduler projection')
            a=event_check(raw.decode('utf-8','strict').splitlines(),True);b=bridge_check(raw.decode('utf-8','strict').splitlines(),'fixture')
            need(all(a[k]==0 for k in ('retained_event_owners','retained_pending','retained_context','retained_destroy','unframed_invocations')) and not b['limitations'] and b['sink_calls']=={'detached':2,'attached':4},'fixture recorded lifetime/sink completeness')
            rows[-1]['semantic_checks']={'native':a,'bridge':b,'fixture_stdout_equal':True,'ordered_legacy_projection_equal':True,'study_noninterference_proved':False}
    need(len(rows)==5,'fixed extension scope')
    return rows
