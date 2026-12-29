// Fixed, input-free provider fixture. No event loop or research traffic.
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"
#include "hcraf-trace194.hpp"
#include "queue-binding337.hpp"
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
using namespace ns3;
static void check(bool b){if(!b)throw std::runtime_error("V337_CHECK");}
class Stage {
 const char* name;
public:
 explicit Stage(const char* n):name(n){check(!std::getenv("HCRAF123_EPOCH"));check(::setenv("HCRAF123_EPOCH","1",1)==0);std::fprintf(stderr,"V337_BEGIN,%s\n",name);}
 void pass(){check(::unsetenv("HCRAF123_EPOCH")==0);std::fprintf(stderr,"V337_END,%s\n",name);}
 ~Stage(){::unsetenv("HCRAF123_EPOCH");}
};
struct Callbacks{unsigned n=0;void Enqueue(Ptr<const Packet>){++n;}};
int main(int argc,char**){
 if(argc!=1||std::getenv("HCRAF123_EPOCH"))return 86;
 try{
  auto a=CreateObject<PointToPointNetDevice>();auto b=CreateObject<PointToPointNetDevice>();
  auto q=CreateObject<DropTailQueue<Packet>>();auto r=CreateObject<DropTailQueue<Packet>>();
  a->SetQueue(q);b->SetQueue(r);
  const auto owner=a->HcrafQueueOwner337();auto g=a->HcrafQueueGeneration337();
  check(owner&&b->HcrafQueueOwner337()&&owner!=b->HcrafQueueOwner337()&&g==1&&b->HcrafQueueGeneration337()==1);
  auto verify=[&](Ptr<Queue<Packet>> expected,bool changed){if(changed)++g;check(a->GetQueue()==expected&&a->HcrafQueueOwner337()==owner&&a->HcrafQueueGeneration337()==g);};
  TypeId::AttributeInformation info;check(a->GetInstanceTypeId().LookupAttributeByName("TxQueue",&info));
  PointerValue toR(r),toQ(q);check(info.accessor&&info.checker&&info.checker->Check(toR)&&info.checker->Check(toQ));
  Callbacks cb;hcraf194::TraceGuard guard;guard.bind("V337_ENQUEUE",q,"Enqueue",MakeCallback(&Callbacks::Enqueue,&cb));
  {Stage s("SAME_QUEUE");a->SetQueue(q);verify(q,false);check(info.accessor->Set(PeekPointer(a),toQ));verify(q,false);s.pass();}
  {Stage s("DIRECT_REPLACE_RESTORE");a->SetQueue(r);verify(r,true);a->SetQueue(q);verify(q,true);s.pass();}
  {Stage s("ATTRIBUTE_REPLACE_RESTORE");a->SetAttribute("TxQueue",toR);verify(r,true);check(a->SetAttributeFailSafe("TxQueue",toQ));verify(q,true);s.pass();}
  {Stage s("RAW_ACCESSOR_REPLACE_RESTORE");check(info.accessor->Set(PeekPointer(a),toR));verify(r,true);check(info.accessor->Set(PeekPointer(a),toQ));verify(q,true);s.pass();}
  {Stage s("NULL_REBIND");a->SetQueue(Ptr<Queue<Packet>>());verify(Ptr<Queue<Packet>>(),true);a->SetQueue(q);verify(q,true);s.pass();}
  {Stage s("OBSERVER_GENERATION_DRIFT");hcraf337::BindingFence fence;check(fence.attach(owner,g)&&fence.matches(owner,g)&&!fence.matches(b->HcrafQueueOwner337(),g));
   a->SetQueue(r);verify(r,true);check(!fence.matches(owner,g));check(r->Enqueue(Create<Packet>(11))&&cb.n==0);
   a->SetQueue(q);verify(q,true);check(!fence.matches(owner,g));check(q->Enqueue(Create<Packet>(12))&&cb.n==1);check(bool(q->Dequeue())&&bool(r->Dequeue()));s.pass();}
  guard.finish();
  {Stage s("DISPOSE");a->Dispose();verify(Ptr<Queue<Packet>>(),true);b->Dispose();check(!b->GetQueue()&&b->HcrafQueueGeneration337()==2);s.pass();}
  a=0;b=0;std::fprintf(stderr,"V337_FIXTURE_PASS\n");return 0;
 }catch(...){std::fprintf(stderr,"V337_FIXTURE_FAIL\n");return 87;}
}
