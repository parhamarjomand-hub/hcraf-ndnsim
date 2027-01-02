#include <cstdio>
#include <cstdlib>
#include "ns3/point-to-point-net-device.h"
#include "ns3/point-to-point-channel.h"
#include "ns3/node.h"
#include "ns3/error-model.h"
#include "ns3/pointer.h"
#include "ns3/simulator.h"

using namespace ns3;
static void Need(bool ok) {if (!ok) std::abort();}
static void Mark(const char* phase) {Need(std::fprintf(stderr,"G3P_SCOPE,%s\n",phase)>0);}
static void Owner(const char* label, const ObjectBase* base, const void* derived) {
  Need(std::fprintf(stderr,"G3P_OWNER,%s,%p,%p\n", label,
    static_cast<const void*>(base),derived)>0);
}
static void SetRaw(Ptr<Object> object,const char* name,const AttributeValue& value) {
  TypeId::AttributeInformation info;
  Need(object->GetInstanceTypeId().LookupAttributeByName(name,&info));
  Need(bool(info.accessor) && info.accessor->HasSetter() && info.checker->Check(value));
  Need(info.accessor->Set(PeekPointer(object),value));
}
int main() {
  Need(std::getenv("HCRAF123_EPOCH")==nullptr);
  auto d=CreateObject<PointToPointNetDevice>();
  auto c=CreateObject<PointToPointChannel>();
  auto n=CreateObject<Node>();
  auto e=CreateObject<RateErrorModel>();
  Owner("DEVICE",PeekPointer(d),static_cast<const void*>(PeekPointer(d)));
  Owner("CHANNEL",PeekPointer(c),static_cast<const void*>(PeekPointer(c)));
  Owner("NODE",PeekPointer(n),static_cast<const void*>(PeekPointer(n)));
  Mac48AddressValue a0,a1; DataRateValue r0,r1; TimeValue i0,i1,t0,t1;
  PointerValue p0,p1;
  d->GetAttribute("Address",a0);d->GetAttribute("DataRate",r0);
  d->GetAttribute("InterframeGap",i0);d->GetAttribute("ReceiveErrorModel",p0);
  c->GetAttribute("Delay",t0);
  Need(setenv("HCRAF123_EPOCH","1",1)==0); Mark("BEGIN");
  Mac48Address addr("02:00:00:00:00:01"); Need(a0.Get()!=addr);
  d->SetAttribute("Address",Mac48AddressValue(addr));
  d->GetAttribute("Address",a1);Need(a1.Get()==addr);
  d->SetAttribute("Address",a0);d->GetAttribute("Address",a1);Need(a1.Get()==a0.Get());
  SetRaw(d,"Address",Mac48AddressValue(addr));d->GetAttribute("Address",a1);Need(a1.Get()==addr);
  SetRaw(d,"Address",a0);d->GetAttribute("Address",a1);Need(a1.Get()==a0.Get());
  DataRate rate("1234567bps"); Need(r0.Get().GetBitRate()!=rate.GetBitRate());
  d->SetAttribute("DataRate",DataRateValue(rate));
  d->GetAttribute("DataRate",r1);Need(r1.Get().GetBitRate()==rate.GetBitRate());
  d->SetAttribute("DataRate",r0);d->GetAttribute("DataRate",r1);Need(r1.Get().GetBitRate()==r0.Get().GetBitRate());
  SetRaw(d,"DataRate",DataRateValue(rate));d->GetAttribute("DataRate",r1);Need(r1.Get().GetBitRate()==rate.GetBitRate());
  SetRaw(d,"DataRate",r0);d->GetAttribute("DataRate",r1);Need(r1.Get().GetBitRate()==r0.Get().GetBitRate());
  Time gap=NanoSeconds(123);Need(i0.Get()!=gap);
  d->SetAttribute("InterframeGap",TimeValue(gap));
  d->GetAttribute("InterframeGap",i1);Need(i1.Get()==gap);
  d->SetAttribute("InterframeGap",i0);d->GetAttribute("InterframeGap",i1);Need(i1.Get()==i0.Get());
  SetRaw(d,"InterframeGap",TimeValue(gap));d->GetAttribute("InterframeGap",i1);Need(i1.Get()==gap);
  SetRaw(d,"InterframeGap",i0);d->GetAttribute("InterframeGap",i1);Need(i1.Get()==i0.Get());
  Need(p0.Get<ErrorModel>()!=e);
  d->SetAttribute("ReceiveErrorModel",PointerValue(e));
  d->GetAttribute("ReceiveErrorModel",p1);Need(p1.Get<ErrorModel>()==e);
  d->SetAttribute("ReceiveErrorModel",p0);d->GetAttribute("ReceiveErrorModel",p1);Need(p1.Get<ErrorModel>()==p0.Get<ErrorModel>());
  SetRaw(d,"ReceiveErrorModel",PointerValue(e));d->GetAttribute("ReceiveErrorModel",p1);Need(p1.Get<ErrorModel>()==e);
  SetRaw(d,"ReceiveErrorModel",p0);d->GetAttribute("ReceiveErrorModel",p1);Need(p1.Get<ErrorModel>()==p0.Get<ErrorModel>());
  Time delay=NanoSeconds(456);Need(t0.Get()!=delay);
  c->SetAttribute("Delay",TimeValue(delay));
  c->GetAttribute("Delay",t1);Need(t1.Get()==delay);
  c->SetAttribute("Delay",t0);c->GetAttribute("Delay",t1);Need(t1.Get()==t0.Get());
  SetRaw(c,"Delay",TimeValue(delay));c->GetAttribute("Delay",t1);Need(t1.Get()==delay);
  SetRaw(c,"Delay",t0);c->GetAttribute("Delay",t1);Need(t1.Get()==t0.Get());
  n->Dispose(); Mark("END"); Need(unsetenv("HCRAF123_EPOCH")==0);
  Simulator::Destroy();
  Need(std::fflush(stderr)==0 && std::ferror(stderr)==0); Mark("RETURN");
  Need(std::fflush(stderr)==0 && std::ferror(stderr)==0);
  return 0;
}
