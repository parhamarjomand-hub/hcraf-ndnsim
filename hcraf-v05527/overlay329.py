"""Compile-only instrumented Native overlay. No simulation, permit, or release."""
from pathlib import Path
import hashlib,json,sys,subprocess,re
D=Path(__file__).resolve().parent
BASE='e89c3645900763844bc4308be93fc0ca3a49421e104d26f5356a68bb19d350d2'
SOURCE='scratch/hcraf-runtime121.cc'
LOCKS={'native_execution_authorized':False,'train_execution_authorized':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'official_dataset_rows':0,'Congestion':None,'FutureCongestion':None}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(b,m):
 if not b:raise ValueError(m)
def patch(b):
 need(sha(b)==BASE,'exact previously compiled source-only Native319 pin');s=b.decode()
 def rep(a,b):
  nonlocal s
  need(s.count(a)==1,'unique source anchor: '+a[:80]);s=s.replace(a,b)
 rep('#include "hcraf-train319.hpp"','#include "hcraf-train319.hpp"\n#include "lifetime329.hpp"')
 # Read actual generation from existing FaceTable provider. No observer generation inferred.
 a='static U now(){return Simulator::Now().GetNanoSeconds();}'
 rep(a,a+'''\n// Separate diagnostic sequence: never changes historic witnessSeq, RNG, or scheduling.\nstatic U pointSequence329=0;\nstatic void recordFace329(unsigned node,unsigned port,U face,U generation,const void* fp,const void* dp,const void* cp,const void* qp,U cap,unsigned phase){\n if(pointSequence329==std::numeric_limits<U>::max())throw std::runtime_error("V329_POINT_SEQUENCE_OVERFLOW");\n if(!hcraf329::faceSample(stderr,++pointSequence329,now(),Simulator::GetContext(),node,port,face,generation,reinterpret_cast<std::uintptr_t>(fp),reinterpret_cast<std::uintptr_t>(dp),reinterpret_cast<std::uintptr_t>(cp),reinterpret_cast<std::uintptr_t>(qp),cap,phase))throw std::runtime_error("V329_POINT_WRITE");\n}\n''')
 # Attach sample and checks only; pointer equality is not full queue lifetime coverage.
 a='  traces194.bind("ENQ_HOOK",q,"Enqueue",MakeCallback(&QueueWitness::Enq,this));'
 rep(a,'  queue329.attach(reinterpret_cast<std::uintptr_t>(PeekPointer(q)),q->GetMaxSize().GetValue());\n'+a)
 rep(' void Detach(){traces194.finish();}\n private:\n void write(', ' void Detach(){check329();traces194.finish();queue329.detach();}\n private:\n void check329()const{auto q=dev->GetQueue();need(bool(q)&&q->GetMaxSize().GetUnit()==QueueSizeUnit::PACKETS,"V329_QUEUE_UNIT");queue329.check(reinterpret_cast<std::uintptr_t>(PeekPointer(q)),q->GetMaxSize().GetValue());}\n void write(')
 rep('void write(const char* e,U uid,U bytes,U wait){A<<','void write(const char* e,U uid,U bytes,U wait){check329();A<<')
 rep('void Change(uint32_t before,uint32_t after){B<<','void Change(uint32_t before,uint32_t after){check329();B<<')
 rep('void MacDrop(Ptr<const Packet> p){auto q=dev->GetQueue()', 'void MacDrop(Ptr<const Packet> p){check329();auto q=dev->GetQueue()')
 rep('std::map<U,U> pending;hcraf194::TraceGuard traces194;', 'std::map<U,U> pending;hcraf194::TraceGuard traces194;hcraf329::AttachedQueueSample queue329;')
 a="   *maps<<phase<<','<<now()<<','<<n<<','<<p->GetNode()->GetId()"
 rep(a,'''   // Existing Native FaceTable generation, not a local pointer ordinal.
   if(phase=="BEGIN"||phase=="END")recordFace329(n,x->GetIfIndex(),f->getId(),l->getFaceTable().hcrafGeneration198(*f),f.get(),PeekPointer(x),PeekPointer(c),PeekPointer(q),q->GetMaxSize().GetValue(),phase=="BEGIN"?0U:2U);
'''+a)
 a='   rows.push_back({n,p->GetNode()->GetId(),f->getId(),ptr(f.get())'
 rep(a,'''   recordFace329(n,x->GetIfIndex(),f->getId(),l->getFaceTable().hcrafGeneration198(*f),f.get(),PeekPointer(x),PeekPointer(c),PeekPointer(q),q->GetMaxSize().GetValue(),1U);
'''+a)
 # Deliberately cannot enter historical Warmup, Train, Engineering, or any native mode.
 at=s.index('int main(int argc,char** argv){');need(s[at:].count('int main(')==1 and s[at:].rstrip().endswith('}'),'main source anchor')
 s=s[:at]+'''int main(int, char**){\n std::fputs("V329_COMPILE_ONLY_NO_RUN\\n",stderr);\n return 86;\n}\n'''
 return s.encode()

def provider_inventory(tree):
 # Real compiled tree, not upstream latest. Hash provider source and report exact
 # marker/possible mutator anchors. Textual coverage never equals graph proof.
 paths={'face_table':'src/ndnSIM/NFD/daemon/fw/face-table.cpp','face_generation':'src/ndnSIM/NFD/daemon/fw/hcraf-face-generation198.hpp','device':'src/point-to-point/model/point-to-point-net-device.cc','channel':'src/point-to-point/model/point-to-point-channel.cc','queue':'src/network/utils/queue.cc','queue_header':'src/network/utils/queue.h','observer':'scratch/hcraf-trace194.hpp'}
 tokens={'face_table':['FACE_TABLE_BIND198','FACE_ADD_COMMIT198','FACE_REMOVE_COMMIT198','hcrafGeneration198'],'face_generation':['generation','remove','add'],'device':['SetQueue','Attach','m_queue','m_channel','DoDispose'],'channel':['Attach','m_link'],'queue':['SetMaxSize','MaxSize'],'queue_header':['SetMaxSize','MaxSize'],'observer':['bind','finish']}
 r={}
 for k,n in paths.items():
  p=tree/n
  if not p.is_file():r[k]={'path':n,'present':False,'status':'UNKNOWN_MISSING_SOURCE_PATH'};continue
  b=p.read_bytes();s=b.decode('utf-8',errors='strict');r[k]={'path':n,'present':True,'sha256':sha(b),'token_counts':{t:s.count(t) for t in tokens[k]},'coverage_complete':False}
 ft=r['face_table'];need(ft['present'] and all(v>0 for v in ft['token_counts'].values()),'FaceTable provider marker anchors absent')
 return r

def install(tree,repo,receipt):
 import overlay319
 from common278 import canon,load,write,digest
 from gap291.rng_inventory291 import inventory
 old=receipt.with_name('OVERLAY319_BASE329.json');overlay319.install(tree,repo,old);prior=load(old);actual=inventory(tree)['source_files'];need(sha(canon(actual))==prior['source_sha256'],'prior inventory receipt')
 providers=provider_inventory(tree);b=patch((tree/SOURCE).read_bytes());h='scratch/lifetime329.hpp';need(h not in actual and not (tree/h).exists(),'overlay collision');files={SOURCE:b,h:(D/'lifetime329.hpp').read_bytes()}
 for n,raw in files.items():(tree/n).write_bytes(raw)
 expected=dict(actual,**{n:sha(b) for n,b in files.items()});need(inventory(tree)['source_files']==expected,'exact new inventory')
 write(receipt,{'version':'0.55.27','status':'SOURCE_OVERLAY_STAGED_COMPILE_ONLY','source_count':len(expected),'source_sha256':sha(canon(expected)),'changed_files':{n:sha(b) for n,b in files.items()},'providers':providers,'full_mutator_graph_verified':False,'continuous_generation_verified':False,**LOCKS})
def verify(tree,receipt,out):
 from common278 import canon,load,write,digest
 from gap291.rng_inventory291 import inventory
 r=load(receipt);actual=inventory(tree)['source_files'];need(len(actual)==r['source_count'] and sha(canon(actual))==r['source_sha256'],'postbuild source drift')
 binary=tree/'build/scratch/hcraf-runtime121';need(binary.is_file() and not binary.is_symlink(),'missing ELF')
 header=subprocess.check_output(['/usr/bin/readelf','-hW',str(binary)],text=True);need('ELF64' in header and 'little endian' in header and 'X86-64' in header,'ELF arch')
 dis=subprocess.check_output(['/usr/bin/objdump','--disassemble=main','--demangle',str(binary)],text=True);need('<main>:' in dis and not any(x in dis for x in ('nativeWarmupEntrypoint','nativeWarmupDraft','Simulator::Run','consumeHostFence','admission()')),'main hard-denial disassembly');need(b'V329_COMPILE_ONLY_NO_RUN\0' in binary.read_bytes(),'ELF hard denial marker')
 write(out,{**r,'status':'PASS_NATIVE_COMPILE_AND_ELF_HARD_DENIAL_ONLY','candidate_elf_sha256':digest(binary),'native_invocations':0,'runtime_abi_verified':False,'provider_fixtures_executed_in_ndnsim':False,'study_rows':0})
if __name__=='__main__':
 cmd,*args=sys.argv[1:]
 if cmd=='install':install(*map(Path,args))
 elif cmd=='verify':verify(*map(Path,args))
 elif cmd=='patch-local':Path(args[1]).write_bytes(patch(Path(args[0]).read_bytes()))
 else:raise ValueError('action')
