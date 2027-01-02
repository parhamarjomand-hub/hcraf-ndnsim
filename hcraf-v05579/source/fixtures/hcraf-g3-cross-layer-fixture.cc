#include "ns3/simulator.h"
#include "ns3/event-impl.h"
#include "ns3/nstime.h"
#include "ns3/object-factory.h"
#include <thread>
#include <cstdio>
#include <vector>
#include "ns3/ndnSIM/NFD/daemon/table/hcraf-epoch121.hpp"
using namespace ns3;
static std::vector<int> actual;
static unsigned attachedCalls=0;
static void collector(const char*,const void*,const std::string&,std::uint64_t,std::uint64_t){
 std::fprintf(stderr,"V168_MUTATION_SEQ\t%u\n",++attachedCalls);
}
static void record(int tag) {
 actual.push_back(tag);
 nfd::hcraf121::observe("FIXTURE_EVENT",&actual,"fixture",tag,0);
 std::printf("EVENT %d %lld %u\n",tag,static_cast<long long>(Simulator::Now().GetNanoSeconds()),Simulator::GetContext());
}
static void nested() {record(1);Simulator::ScheduleNow(&record,2);}
static void disposeRecord() {actual.push_back(5);nfd::hcraf121::observe("FIXTURE_DESTROY",&actual,"fixture",5,0);std::printf("DESTROY 5\n");}
int main(){
 nfd::hcraf121::observe("FIXTURE_DETACHED",&actual,"fixture",0,0);
 nfd::hcraf121::setObserver(&collector);
 {
  auto f=Simulator::Schedule(MilliSeconds(1),&nested);
  auto canceled=Simulator::Schedule(MilliSeconds(2),&record,90);
  Simulator::Cancel(canceled);
  auto removed=Simulator::Schedule(MilliSeconds(2),&record,91);
  Simulator::Remove(removed);
  ObjectFactory heap;heap.SetTypeId("ns3::HeapScheduler");Simulator::SetScheduler(heap);
  ObjectFactory map;map.SetTypeId("ns3::MapScheduler");Simulator::SetScheduler(map);
  std::thread t([](){Simulator::ScheduleWithContext(11,MilliSeconds(3),&record,3);});t.join();
  auto d=Simulator::ScheduleDestroy(&disposeRecord);
  auto dc=Simulator::ScheduleDestroy(&record,92);Simulator::Cancel(dc);
  auto dr=Simulator::ScheduleDestroy(&record,93);Simulator::Remove(dr);
  Simulator::Run();
  Simulator::Destroy();
 }
 nfd::hcraf121::setObserver(nullptr);
 nfd::hcraf121::observe("FIXTURE_DETACHED",&actual,"fixture",0,0);
 if(actual!=std::vector<int>({1,2,3,5})||attachedCalls!=4)return 3;
 ns3::HcrafNativeTraceSeal390();
 return 0;
}
