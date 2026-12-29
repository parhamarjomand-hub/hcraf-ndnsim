"""Exact prospective Queue binding repair; only aggregate fixture evidence leaves runner."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys,tempfile
import queue334 as old
P=Path(__file__).resolve().parent
CC='src/point-to-point/model/point-to-point-net-device.cc'
HH=CC[:-2]+'h'
RT='scratch/hcraf-runtime121.cc'
BASE='bea786812d08a64d9ca92a8fe4b00b426799aba562e55bb30dab34663b87b374'
HPIN='f5e8a6a009cb803acbc468e79f0185140a75ce7b17e6fd4b9db88d0176350fae'
EXPECT={'SAME_QUEUE':0,'DIRECT_REPLACE_RESTORE':2,'ATTRIBUTE_REPLACE_RESTORE':2,'RAW_ACCESSOR_REPLACE_RESTORE':2,'NULL_REBIND':2,'OBSERVER_GENERATION_DRIFT':2,'DISPOSE':2}
need=old.need;sha=old.sha

def replace(s,a,b):
 need(s.count(a)==1,'unique repair anchor: '+a[:70]);return s.replace(a,b)

def patch_device(cc,hh,header_sha=HPIN):
 need(sha(cc)==old.PIN[CC] and sha(hh)==header_sha,'exact device provider pins');s=cc.decode();h=hh.decode()
 h=replace(h,'#include <cstring>','#include <cstring>\n#include <cstdint>')
 h=replace(h,'  Ptr<Queue<Packet> > GetQueue (void) const;','  Ptr<Queue<Packet> > GetQueue (void) const;\n  std::uint64_t HcrafQueueOwner337() const { return m_hcrafQueueOwner337; }\n  std::uint64_t HcrafQueueGeneration337() const { return m_hcrafQueueGeneration337; }')
 h=replace(h,'  Ptr<Queue<Packet> > m_queue;','  Ptr<Queue<Packet> > m_queue;\n  std::uint64_t m_hcrafQueueOwner337{0};\n  std::uint64_t m_hcrafQueueGeneration337{0};\n  void HcrafAssignQueue337(Ptr<Queue<Packet> > q);')
 s=replace(s,'namespace ns3 {','''#include <limits>
namespace ns3 {
// Single-threaded simulator provider identity; never reuse an owner ordinal.
static std::uint64_t hcrafNextQueueOwner337=0;
static unsigned long long hcrafAddress337(const void* p){return static_cast<unsigned long long>(reinterpret_cast<std::uintptr_t>(p));}
''')
 s=replace(s,'MakePointerAccessor (&PointToPointNetDevice::m_queue)','MakePointerAccessor (&PointToPointNetDevice::SetQueue,\n                                        &PointToPointNetDevice::GetQueue)')
 s=replace(s,'    m_currentPkt (0)\n{\n  NS_LOG_FUNCTION (this);','''    m_currentPkt (0)
{
  NS_LOG_FUNCTION (this);
  if(hcrafNextQueueOwner337==std::numeric_limits<std::uint64_t>::max())std::abort();
  m_hcrafQueueOwner337=++hcrafNextQueueOwner337;
  if(std::fprintf(stderr,"V337_OWNER_BIRTH,%llu,%llu\\n",static_cast<unsigned long long>(m_hcrafQueueOwner337),hcrafAddress337(this))<0)std::abort();''')
 s=replace(s,'PointToPointNetDevice::~PointToPointNetDevice ()\n{\n  NS_LOG_FUNCTION (this);','''PointToPointNetDevice::~PointToPointNetDevice ()
{
  NS_LOG_FUNCTION (this);
  if(std::fprintf(stderr,"V337_OWNER_RETIRE,%llu,%llu,%llu,%llu\\n",static_cast<unsigned long long>(m_hcrafQueueOwner337),hcrafAddress337(this),static_cast<unsigned long long>(m_hcrafQueueGeneration337),hcrafAddress337(PeekPointer(m_queue)))<0)std::abort();''')
 s=replace(s,'  m_queue = 0;','  HcrafAssignQueue337(Ptr<Queue<Packet> >());')
 s=replace(s,'  m_queue = q;\n}', '''  HcrafAssignQueue337(q);
}

void PointToPointNetDevice::HcrafAssignQueue337(Ptr<Queue<Packet> > q)
{
  if(m_queue==q)return;
  if(m_hcrafQueueGeneration337==std::numeric_limits<std::uint64_t>::max())std::abort();
  const auto before=hcrafAddress337(PeekPointer(m_queue));
  m_queue = q;
  ++m_hcrafQueueGeneration337;
  if(std::fprintf(stderr,"V337_QUEUE_COMMIT,%llu,%llu,%llu,%llu,%llu\\n",static_cast<unsigned long long>(m_hcrafQueueOwner337),hcrafAddress337(this),static_cast<unsigned long long>(m_hcrafQueueGeneration337),before,hcrafAddress337(PeekPointer(m_queue)))<0)std::abort();
}''')
 need(s.count('m_queue = ')==1 and '&PointToPointNetDevice::m_queue' not in s,'single queue assignment route')
 return s.encode(),h.encode()

def patch_runtime(raw):
 s=raw.decode()
 s=replace(s,'#include "lifetime329.hpp"','#include "lifetime329.hpp"\n#include "queue-binding337.hpp"')
 a='queue329.attach(reinterpret_cast<std::uintptr_t>(PeekPointer(q)),q->GetMaxSize().GetValue());'
 s=replace(s,a,a+'\n  need(queueFence337.attach(dev->HcrafQueueOwner337(),dev->HcrafQueueGeneration337()),"V337_BIND");')
 s=replace(s,'void check329()const{auto q=dev->GetQueue();','void check329()const{need(queueFence337.matches(dev->HcrafQueueOwner337(),dev->HcrafQueueGeneration337()),"V337_QUEUE_GENERATION_DRIFT");auto q=dev->GetQueue();')
 s=replace(s,'hcraf329::AttachedQueueSample queue329;','hcraf329::AttachedQueueSample queue329;hcraf337::BindingFence queueFence337;')
 need(s.endswith(' return 86;\n}\n'),'study main hard denial unchanged')
 return s.encode()

def parse(raw):
 live={};births=0;retired=0;stage=None;result={};events=[];done=False;setup=[]
 for b in raw.splitlines():
  if not b.startswith(b'V337_'):
   need(b'V194_BLOCKED_UNRESOLVED_TRACE' not in b,'trace unresolved');continue
  fields=b.decode('ascii').split(',');kind=fields[0];need(not done,'fixture marker after pass')
  if kind=='V337_BEGIN':
   need(len(fields)==2 and stage is None and len(result)<len(EXPECT) and fields[1]==list(EXPECT)[len(result)],'stage order');stage=fields[1];events=[]
   need(len(live)==2 and len(setup)==2,'two initial bindings')
  elif kind=='V337_END':
   need(len(fields)==2 and stage==fields[1] and stage is not None,'stage end');need(len(events)==EXPECT[stage],'commit count '+stage)
   if stage=='DISPOSE':need(len({e[0] for e in events})==2 and all(e[2] and not e[3] for e in events),'dispose both owners')
   elif events:
    x,y=events;need(x[0]==y[0] and x[2]==y[3] and x[3]==y[2] and x[2]!=0,'replace-restore continuity')
    need((x[3]==0)==(stage=='NULL_REBIND'),'null only in null stage')
   result[stage]={'queue_commits':len(events)};stage=None
  elif kind=='V337_OWNER_BIRTH':
   need(len(fields)==3 and not result and stage is None,'birth order');o,d=map(int,fields[1:]);births+=1;need(o==births and d>0 and all(d!=v[0] for v in live.values()),'unique owner');live[o]=(d,0,0)
  elif kind=='V337_QUEUE_COMMIT':
   need(len(fields)==6,'commit format');o,d,g,prior,after=map(int,fields[1:]);need(o in live and live[o]==(d,g-1,prior) and g>0 and prior!=after and after>=0,'continuous actual commits');live[o]=(d,g,after);e=(o,g,prior,after)
   if stage is None:need(not result and g==1 and prior==0 and after>0,'initial commit');setup.append(e)
   else:events.append(e)
  elif kind=='V337_OWNER_RETIRE':
   need(len(fields)==5 and stage is None and len(result)==len(EXPECT),'retire order');o,d,g,q=map(int,fields[1:]);need(live.get(o)==(d,g,q) and q==0,'retire continuity');del live[o];retired+=1
  elif kind=='V337_FIXTURE_PASS':
   need(len(fields)==1 and not live and births==retired==2 and stage is None and len(result)==len(EXPECT),'complete fixture');done=True
  else:raise ValueError('unknown/failure fixture marker')
 need(done,'missing pass')
 return {'version':'0.55.34','status':'PASS_NATIVE_QUEUE_BINDING_REPAIR_FIXTURE_ONLY','stages':result,'stages_passed':len(result),'owner_births':births,'owner_retires':retired,'commit_count':len(setup)+sum(x['queue_commits'] for x in result.values()),'raw_accessor_commit_verified':True,'restored_pointer_generation_drift_verified':True,'native_fixture_invocations':1,'event_loop_invocations':0,**old.LOCKS}

def parser_tests():
 lines=['V337_OWNER_BIRTH,1,101','V337_OWNER_BIRTH,2,102','V337_QUEUE_COMMIT,1,101,1,0,201','V337_QUEUE_COMMIT,2,102,1,0,202'];g=1
 for n,k in EXPECT.items():
  lines.append('V337_BEGIN,'+n)
  if n=='DISPOSE':g+=1;lines.extend([f'V337_QUEUE_COMMIT,1,101,{g},201,0','V337_QUEUE_COMMIT,2,102,2,202,0'])
  elif k:
   after=0 if n=='NULL_REBIND' else 202;g+=1;lines.append(f'V337_QUEUE_COMMIT,1,101,{g},201,{after}');g+=1;lines.append(f'V337_QUEUE_COMMIT,1,101,{g},{after},201')
  lines.append('V337_END,'+n)
 lines.extend([f'V337_OWNER_RETIRE,1,101,{g},0','V337_OWNER_RETIRE,2,102,2,0','V337_FIXTURE_PASS']);raw='\n'.join(lines).encode();need(parse(raw)['stages_passed']==7,'synthetic positive')
 for bad in (raw.replace(b'V337_QUEUE_COMMIT,1,101,2,201,202\n',b'',1),raw.replace(b',101,2,201,202',b',101,3,201,202',1),raw.replace(b'V337_OWNER_BIRTH,1,101\n',b'',1),raw.replace(b'V337_FIXTURE_PASS',b'V337_FIXTURE_FAIL'),raw.replace(b'V337_BEGIN,SAME_QUEUE',b'V337_BEGIN,DISPOSE')):
  try:parse(bad)
  except ValueError:pass
  else:raise ValueError('unsafe parser acceptance')
 return {'synthetic_positive':1,'synthetic_negative':5,'native_invocations':0}

def install(tree,receipt,out):
 from common278 import canon,load,write
 from gap291.rng_inventory291 import inventory
 actual=inventory(tree)['source_files'];r=load(receipt);need(len(actual)==r['source_count']==4015 and sha(canon(actual))==r['source_sha256']==BASE,'same previously verified source inventory');old.source_pins(tree)
 cc,hh=patch_device((tree/CC).read_bytes(),(tree/HH).read_bytes(),actual[HH]);files={CC:cc,HH:hh,RT:patch_runtime((tree/RT).read_bytes())}
 for n in ('queue-binding337.hpp','hcraf-queue337.cc'):
  path='scratch/'+n;need(path not in actual and not (tree/path).exists(),'fixture collision');files[path]=(P/n).read_bytes()
 for n,b in files.items():(tree/n).write_bytes(b)
 changes={n:sha(b) for n,b in files.items()};expected=dict(actual,**changes);need(inventory(tree)['source_files']==expected,'new exact inventory')
 write(out,{'version':'0.55.34','source_count':len(expected),'source_sha256':sha(canon(expected)),'changed_files':changes,'previous_source_sha256':BASE,**old.LOCKS})

def verify_run(tree,receipt,out):
 from common278 import canon,load,write
 from gap291.rng_inventory291 import inventory
 from elf_guard331 import inspect
 import diagnostic282
 need(os.geteuid()==0 and P==Path('/release282'),'protected sealed build runner');ctx=diagnostic282.diagnostic_context();diagnostic282.remaining(diagnostic282.WORK,60)
 r=load(receipt);actual=inventory(tree)['source_files'];need(len(actual)==r['source_count'] and sha(canon(actual))==r['source_sha256'],'postbuild source drift')
 g=inspect(tree/'build/scratch/hcraf-runtime121');write(out.with_name('ELF331.json'),{'status':'PASS_ELF_STATIC_HARD_DENIAL_ONLY',**g,**old.LOCKS});write(out.with_name('COMPILE329.json'),{**r,'status':'PASS_NATIVE_COMPILE_AND_ELF_HARD_DENIAL_ONLY','elf_guard':g,'runtime_abi_verified':False})
 p=tree/'build/scratch/hcraf-queue337';need(p.is_file() and not p.is_symlink() and p.read_bytes()[:4]==b'\x7fELF','fixture ELF');digest=sha(p.read_bytes())
 with (diagnostic282.WORK/'QUEUE337_FIXTURE_INTENT.json').open('x') as f:json.dump({'scope':'queue337_input_free_fixture_only','run':ctx,'study_invocations':0,'fixture_elf_sha256':digest},f,sort_keys=True)
 env={'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C','LC_ALL':'C','LD_LIBRARY_PATH':str((tree/'build/lib').resolve())}
 with tempfile.TemporaryDirectory(prefix='hcraf337-') as w:
  os.chmod(w,0o755);log=Path(w)/'stderr.log'
  with log.open('wb') as l:rc=subprocess.run(['/usr/sbin/runuser','-u','nobody','--','/usr/bin/env','-i',*[f'{k}={v}' for k,v in env.items()],str(p.resolve())],cwd=w,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=l,timeout=30,check=False)
  need(rc.returncode==0 and log.stat().st_size<1_000_000,'fixture failed or oversized');result=parse(log.read_bytes())
 write(out,{**result,'source_sha256':r['source_sha256'],'fixture_elf_sha256':digest,'study_elf_sha256':g['elf_sha256']})
if __name__=='__main__':
 cmd,*args=sys.argv[1:]
 if cmd=='test' and not args:print(json.dumps(parser_tests(),sort_keys=True))
 elif cmd=='install' and len(args)==3:install(*map(Path,args))
 elif cmd=='verify-run' and len(args)==3:verify_run(*map(Path,args))
 else:raise ValueError('arguments')
