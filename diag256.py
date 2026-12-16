"""v256: fixture-only host checks and bounded, non-following failure evidence.
Does not launch Candidate or authorize a run. Reissue records are declarations,
not independently authenticated signatures.
"""
import argparse,base64,hashlib,io,json,os,re,stat,subprocess,sys,zipfile
from pathlib import Path
BASE=Path('/hcraf-v2493/state'); RELEASE=BASE.parent/'release'; SIDE=BASE.parent/'sidecar251'
OLD_RUN=49787399662
SCOPE='NEW_WARMUP30_CAMPAIGN_AFTER_FAILED_ROW01_NO_AUTOMATIC_RETRY'

def need(ok,msg):
    if not ok: raise ValueError(msg)

def reissue(raw,run):
    d=json.loads(raw);need(d['github_run_id']==run and run!=OLD_RUN,'NEW_RUN_REQUIRED')
    roles={'independent_warmup_review','pi_warmup_authorization','environment_review'}
    need(set(d['evidence'])==roles,'REISSUE_ROLES')
    for role,entry in d['evidence'].items():
        data=base64.b64decode(entry['document_base64'],validate=True)
        need(hashlib.sha256(data).hexdigest()==entry['sha256'],'REISSUE_HASH')
        e=json.loads(data)
        expected=dict(role=role,decision='APPROVE',reissue_after_failed_run=OLD_RUN,new_run_id=run,scope=SCOPE)
        need(all(type(e.get(k)) is type(v) and e[k]==v for k,v in expected.items()),'REISSUE_SCOPE:'+role)
        need(isinstance(e.get('reported_text'),str) and bool(e['reported_text'].strip()) and isinstance(e.get('provenance'),str) and bool(e['provenance'].strip()),'REISSUE_EVIDENCE:'+role)
    return True

def fixture_code(src):
    # Extract the exact frozen row checker and host fence from pinned v246 source.
    with zipfile.ZipFile(src) as z:
        cpp=z.read('overlay/scratch/hcraf-runtime121.cc').decode()
        fence=z.read('overlay/scratch/hcraf-host-fence246.hpp')
    start=cpp.index('static unsigned lockedWarmupRow224('); end=cpp.index('\n// V243:',start)
    code=cpp[start:end]
    need(code.rstrip().endswith('}') and 'argc!=17' in code,'FIXTURE_SOURCE')
    main=r'''
#include <fstream>
#include <iostream>
#include <sys/prctl.h>
#include <sys/stat.h>
int main(int argc,char** argv){
 unsigned row=lockedWarmupRow224(argc,argv);
 if(!row||!hcraf246::consumeHostFence(row))return 86;
 if(prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1||access("/proc/self",F_OK)==0)return 21;
 std::string out;
 for(int i=1;i<argc;++i){std::string a=argv[i];
  for(const auto& key:{std::string("--schedule="),std::string("--backgroundFile=")})if(a.rfind(key,0)==0){auto p=a.substr(key.size());std::ifstream f(p);std::string line;if(!std::getline(f,line)||line.empty()||access(p.c_str(),W_OK)==0)return 25;}
  if(a.rfind("--output=",0)==0)out=a.substr(9);
 }
 if(out.empty())return 26;
 std::ofstream f(out+"/fixture.txt");if(!f)return 27;f<<"fixture\n";f.close();if(!f)return 28;
 std::cout<<"V256_FROZEN_FD_INPUT_OUTPUT_FIXTURE_ONLY:"<<row<<"\n";return 0;
}
'''
    return ('#include "hcraf-host-fence246.hpp"\n'+code+main).encode(),fence

def host_fixture():
    sys.path[:0]=[str(SIDE),str(RELEASE),str(RELEASE/'parent')]
    import hosted251 as s
    h,r,b,record,syncdir,verify=s.modules();s.sidecar();p,_=h.stage_check(b);uid,gid=s.dedicated(h,r)
    diag=BASE/'diagnostic256';diag.mkdir(mode=0o700);jail=diag/'jail';jail.mkdir(mode=0o755);case=jail/'case';case.mkdir(mode=0o755)
    code,fence=fixture_code(r.trusted(RELEASE/'parent/evidence/hcraf_stage1am_f3_p12r_proposed_host_candidate_v05446_sources.zip'))
    (diag/'fixture.cc').write_bytes(code);(diag/'hcraf-host-fence246.hpp').write_bytes(fence)
    subprocess.run(['/usr/bin/g++','-std=c++17','-static','-O2','-Wall','-Wextra','-o',str(jail/'probe'),str(diag/'fixture.cc')],check=True,timeout=60,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
    (jail/'probe').chmod(0o555)
    for n,digest in b['inputs'].items():
        data=r.trusted(h.JAIL/'case'/n).read_bytes();need(hashlib.sha256(data).hexdigest()==digest,'FIXTURE_INPUT_HASH');dst=case/n;dst.parent.mkdir(mode=0o755,exist_ok=True);dst.write_bytes(data);dst.chmod(0o444)
    results=[]
    for row in b['rows']:
        seq=row['sequence'];out=case/row['output_relative'];out.mkdir(parents=True,mode=0o700,exist_ok=False)
        for par in (out.parent,out.parent.parent):par.chmod(0o755)
        os.chown(out,uid,gid)
        stdout=diag/f'{seq:02d}.out';stderr=diag/f'{seq:02d}.err'
        x=r.launch(jail,['/probe']+row['argument_vector_template'],seq,stdout,stderr,uid,gid)
        record(diag/f'{seq:02d}.json',x);r.validate_exit(x)
        need(stdout.read_bytes()==f'V256_FROZEN_FD_INPUT_OUTPUT_FIXTURE_ONLY:{seq}\n'.encode() and stderr.read_bytes()==b'','FIXTURE_MARKER')
        need((out/'fixture.txt').read_bytes()==b'fixture\n','FIXTURE_OUTPUT');results.append(seq)
    verify(h.JAIL,p);need(not any(r.ROOT.glob('hcraf249-*')),'CGROUP_RESIDUAL')
    receipt=dict(status='V256_FIXTURE_ONLY_PASS',rows=results,new_simulator_invocations=0,scientific_acceptance=False)
    record(diag/'FIXTURE256.json',receipt);print(json.dumps(receipt),flush=True)

def read_safe(base,relative,limit=2*1024*1024):
    """No symlink traversal, no devices/FIFOs, no hardlinks. Bounded log excerpts."""
    parts=Path(relative).parts;need(parts and all(x not in ('..','/','.') for x in parts),'PATH')
    fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        for p in parts[:-1]:
            child=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);os.close(fd);fd=child
        st=os.stat(parts[-1],dir_fd=fd,follow_symlinks=False)
        need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size<=128*1024*1024,'UNSAFE_CAPTURE')
        f=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        with os.fdopen(f,'rb') as g:
            now=os.fstat(g.fileno());need((now.st_dev,now.st_ino,now.st_size)==(st.st_dev,st.st_ino,st.st_size) and stat.S_ISREG(now.st_mode) and now.st_nlink==1,'CAPTURE_CHANGED')
            h=hashlib.sha256();head=b'';tail=b'';size=0
            while True:
                chunk=g.read(1024*1024)
                if not chunk:break
                size+=len(chunk);need(size<=128*1024*1024,'SIZE');h.update(chunk)
                head+=(chunk[:max(0,limit//2-len(head))]);tail=(tail+chunk)[-limit//2:]
            need(size==st.st_size,'CAPTURE_CHANGED')
            if size<=limit:
                g.seek(0);data=g.read(limit+1);need(len(data)==size and hashlib.sha256(data).hexdigest()==h.hexdigest(),'CAPTURE_CHANGED')
            else:data=head+b'\n[... bounded excerpt; full SHA256 in INDEX256.json ...]\n'+tail
            return data,dict(size=size,sha256=h.hexdigest(),truncated=size>limit)
    finally:os.close(fd)

def failure_export(base,destination):
    # Read only fixed diagnostic filenames and frozen row output paths. No arbitrary recursive copy.
    base=Path(base);names=['control251/FAILED.json','control251/ack31.json','diagnostic256/FIXTURE256.json']
    try:
        failure=json.loads(read_safe(base,names[0])[0]);seq=failure.get('sequence')
    except (OSError,ValueError):seq=None
    # Also recover any row with intent but no terminal if failure occurred outside row().
    for i in range(1,31):
        folder=f'campaign251/{i:02d}'
        try: intent=json.loads(read_safe(base,folder+'/intent.json')[0])
        except (OSError,ValueError):continue
        try:read_safe(base,folder+'/terminal.json');terminal=True
        except (OSError,ValueError):terminal=False
        if i!=seq and terminal:continue
        names += [folder+'/intent.json',folder+'/process.json',folder+'/terminal.json']
        # Derive output path from independent frozen sequence pattern, not candidate-controlled argv.
        pair=(i+1)//2
        # Check both A/B without opening anything except known log names.
        for label in ('A','B'):
            for log in ('stdout.log','stderr.log'):names.append(f'jail/case/evidence/W168-{pair:02d}/{label}/{log}')
        names += [folder+'/raw/'+log for log in ('stdout.log','stderr.log')]
    for i in range(1,31):
        names.extend(f'diagnostic256/{i:02d}.{ext}' for ext in ('json','out','err'))
    index={};errors={}
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
        for name in dict.fromkeys(names):
            try:data,meta=read_safe(base,name);z.writestr(name,data);index[name]=meta
            except FileNotFoundError:continue
            except (OSError,ValueError) as e:errors[name]=str(e)
        z.writestr('INDEX256.json',json.dumps(dict(status='FAILURE_EVIDENCE_ONLY',files=index,read_errors=errors,failed_sequence=seq,scientific_acceptance=False,no_retry=True),sort_keys=True))

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['fixture','reissue','failure-export']);p.add_argument('--run',type=int);a=p.parse_args()
    if a.action=='fixture':host_fixture()
    elif a.action=='reissue':need(reissue(sys.stdin.buffer.read(48001),a.run),'REISSUE')
    else:failure_export(BASE,sys.stdout.buffer)
if __name__=='__main__':main()
