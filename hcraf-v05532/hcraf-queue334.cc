// Tiny direct provider fixture. No event-loop run, NDN traffic, study input,
// user data, random seed, dataset generation, or official label calculation.
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"
#include "hcraf-trace194.hpp"
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
using namespace ns3;
static void check(bool b) { if (!b) throw std::runtime_error("V334_CHECK"); }
class Stage {
 const char* name;
public:
 explicit Stage(const char* n):name(n) {
  check(std::getenv("HCRAF123_EPOCH")==nullptr);
  check(::setenv("HCRAF123_EPOCH","1",1)==0);
  std::fprintf(stderr,"V334_BEGIN,%s\n",name);
 }
 void pass(){
  check(::unsetenv("HCRAF123_EPOCH")==0);
  std::fprintf(stderr,"V334_END,%s\n",name);
 }
 ~Stage(){::unsetenv("HCRAF123_EPOCH");}
};
struct Callbacks {
 unsigned enqueued=0;
 void Enqueue(Ptr<const Packet>){++enqueued;}
};
int main(int argc,char**) {
 if(argc!=1 || std::getenv("HCRAF123_EPOCH"))return 86;
 try {
  auto a=CreateObject<PointToPointNetDevice>();
  auto b=CreateObject<PointToPointNetDevice>();
  auto q=CreateObject<DropTailQueue<Packet>>();
  auto r=CreateObject<DropTailQueue<Packet>>();
  auto c=CreateObject<PointToPointChannel>();
  auto d=CreateObject<PointToPointChannel>();
  q->SetMaxSize(QueueSize("32p"));r->SetMaxSize(QueueSize("32p"));
  a->SetQueue(q);b->SetQueue(r);
  a->Attach(c);b->Attach(c);
  check(a->GetQueue()==q && b->GetQueue()==r && c->GetNDevices()==2);
  Callbacks cb; hcraf194::TraceGuard guard;
  guard.bind("V334_ENQUEUE",q,"Enqueue",MakeCallback(&Callbacks::Enqueue,&cb));
  {
   Stage s("QUIESCENT");
   check(q->Enqueue(Create<Packet>(42)));
   unsigned count=0;q->HcrafVisit171([&count](const Packet& p){check(p.GetSize()==42);++count;});
   check(count==1&&cb.enqueued==1&&q->GetNPackets()==1);
   check(bool(q->Dequeue())&&q->GetNPackets()==0&&a->GetQueue()==q);
   s.pass();
  }
  {
   Stage s("DIRECT_REPLACE_RESTORE");
   a->SetQueue(r);check(a->GetQueue()==r);a->SetQueue(q);check(a->GetQueue()==q);
   s.pass();
  }
  {
   Stage s("ATTRIBUTE_REPLACE_RESTORE");
   a->SetAttribute("TxQueue",PointerValue(r));check(a->GetQueue()==r);
   check(a->SetAttributeFailSafe("TxQueue",PointerValue(q)));check(a->GetQueue()==q);
   s.pass();
  }
  {
   // Public low-level accessor bypasses ObjectBase::DoSet and the legacy
   // direct member attribute bypasses SetQueue itself. Restoring the original
   // pointer demonstrates why equal endpoint pointers are insufficient.
   TypeId::AttributeInformation info;
   check(a->GetInstanceTypeId().LookupAttributeByName("TxQueue",&info));
   PointerValue toR(r),toQ(q);
   check(info.accessor && info.checker && info.checker->Check(toR) && info.checker->Check(toQ));
   Stage s("RAW_ACCESSOR_REPLACE_RESTORE");
   check(info.accessor->Set(PeekPointer(a),toR));check(a->GetQueue()==r);
   check(info.accessor->Set(PeekPointer(a),toQ));check(a->GetQueue()==q);
   s.pass();
  }
  {
   Stage s("DIRECT_CAPACITY_RESTORE");
   q->SetMaxSize(QueueSize("64p"));check(q->GetMaxSize().GetValue()==64);
   q->SetMaxSize(QueueSize("32p"));check(q->GetMaxSize().GetValue()==32);
   s.pass();
  }
  {
   Stage s("ATTRIBUTE_CAPACITY_RESTORE");
   q->SetAttribute("MaxSize",QueueSizeValue(QueueSize("64p")));check(q->GetMaxSize().GetValue()==64);
   check(q->SetAttributeFailSafe("MaxSize",QueueSizeValue(QueueSize("32p"))));check(q->GetMaxSize().GetValue()==32);
   s.pass();
  }
  {
   Stage s("OBSERVER_OWNER_REPLACEMENT");
   a->SetQueue(r);check(r->Enqueue(Create<Packet>(11)));check(cb.enqueued==1);
   check(q->Enqueue(Create<Packet>(12)));check(cb.enqueued==2);
   check(bool(q->Dequeue())&&bool(r->Dequeue()));a->SetQueue(q);
   check(a->GetQueue()==q);s.pass();
  }
  guard.finish();
  {
   Stage s("CHANNEL_REATTACH");
   a->Attach(d);b->Attach(d);
   check(a->GetChannel()==d&&b->GetChannel()==d&&d->GetNDevices()==2);
   s.pass();
  }
  {
   Stage s("DISPOSE");
   a->Dispose();b->Dispose();
   check(!a->GetQueue()&&!b->GetQueue()&&!a->GetChannel()&&!b->GetChannel());
   s.pass();
  }
  std::fprintf(stderr,"V334_FIXTURE_PASS\n");
  return 0;
 } catch (...) {
  std::fprintf(stderr,"V334_FIXTURE_FAIL\n");return 87;
 }
}
