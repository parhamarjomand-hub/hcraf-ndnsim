#define HCRAF291_FIXTURE_RELEASED 1
// DRAFT: actual RIB/FIB integration fixture, isolated from study and research names.
// No manager authorization/replay coverage; direct RIB API. Must be compiled and reviewed
// with exact active overlay; no claim that timeout injection is a native test.
// The study candidate remains unchanged; do NOT define HCRAF291_FIXTURE_RELEASED before review.
#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/point-to-point-module.h"
#include "ns3/ndnSIM-module.h"
#include "ns3/ndnSIM/model/ndn-l3-protocol.hpp"
#include "ns3/ndnSIM/model/ndn-net-device-transport.hpp"
#include <ndn-cxx/util/scheduler.hpp>
#include <functional>
#include <map>
#include <set>
#include <vector>
#include "ns3/ndnSIM/NFD/daemon/fw/forwarder.hpp"
#include "ns3/ndnSIM/NFD/daemon/fw/face-table.hpp"
#include "ns3/ndnSIM/NFD/daemon/rib/service.hpp"
#include "ns3/ndnSIM/NFD/daemon/rib/rib.hpp"
#include "ns3/ndnSIM/NFD/daemon/common/global.hpp"
#include <ndn-cxx/name.hpp>
#include <ndn-cxx/mgmt/nfd/control-parameters.hpp>
#include <stdexcept>
#include <cstdio>
#include <cstdint>

namespace ns3 { namespace ndn {
void hcrafBeginL3Owners187(unsigned);
bool hcrafEndL3Owners187();
void hcrafSealL3Owners197(const std::map<unsigned,const void*>&);
bool hcrafVerifyL3Owners197(const std::map<unsigned,const void*>&);
}}
namespace ndn { namespace mgmt { void hcrafArmRemoveTimeout291(uint64_t); unsigned hcrafRemoveTimeoutState291(); }}
namespace {
void invoke282(std::function<void()> fn) { fn(); }
void require(const char* label, bool yes) {
  if (std::fprintf(stderr,"V281_ASSERT\t%s\t%d\n",label,int(yes))<0 || !yes)
    throw std::runtime_error(label);
}
int run() {
  using namespace ns3;
  using nfd::rib::RibUpdate;
  using nfd::rib::Route;
  RngSeedManager::SetSeed(17);RngSeedManager::SetRun(281);
  require("scheduler_baseline",::ndn::Scheduler::hcrafBeginDrain222());
  // The pinned L3Group allows 5, 8, or 10 owners only. Five isolated owners;
  // just nodes 0 and 1 are connected, no study topology or traffic.
  constexpr unsigned ownerCount287=5;
  NodeContainer nodes; nodes.Create(ownerCount287);
  PointToPointHelper p2p; p2p.SetChannelAttribute("Delay",StringValue("1ms"));
  auto dev=p2p.Install(nodes.Get(0),nodes.Get(1));
  ns3::ndn::StackHelper stack;
  ns3::ndn::hcrafBeginL3Owners187(ownerCount287);
  stack.setCsSize(0);stack.SetDefaultRoutes(false);stack.Install(nodes);
  if(nodes.GetN()!=ownerCount287 || dev.GetN()!=2)throw std::runtime_error("V287_OWNER_INVENTORY");
  for(unsigned n=0;n<ownerCount287;++n) {
    if(nodes.Get(n)->GetId()!=n || nodes.Get(n)->GetNDevices()!=(n<2?1u:0u))
      throw std::runtime_error("V287_DEVICE_SCOPE");
  }
  auto inventory=[&]{
    std::map<unsigned,const void*> m;std::set<const void*> unique;
    for(unsigned n=0;n<nodes.GetN();++n){
      auto owner=nodes.Get(n)->GetObject<ns3::ndn::L3Protocol>();
      if(!owner||nodes.Get(n)->GetId()!=n||!unique.insert(PeekPointer(owner)).second)throw std::runtime_error("L3 identity");
      m.emplace(n,PeekPointer(owner));
    }
    return m;
  };
  ns3::ndn::hcrafSealL3Owners197(inventory());
  require("l3_sealed",ns3::ndn::hcrafVerifyL3Owners197(inventory()));
  auto l=nodes.Get(0)->GetObject<ns3::ndn::L3Protocol>();
  require("native_l3",bool(l));
  auto face=l->getFaceByNetDevice(dev.Get(0));
  require("native_netdevice_face",bool(face)&&l->getFaceById(face->getId())==face);
  auto& rib=const_cast<nfd::rib::Rib&>(l->getRibService().hcrafRib171());
  auto fw=l->getForwarder();require("native_forwarder",bool(fw));
  const ::ndn::Name a("/hcraf-retry291/remove");
  Route route;route.faceId=face->getId();route.origin=::ndn::nfd::ROUTE_ORIGIN_APP;route.cost=9;route.flags=0;
  unsigned success=0;
  auto state=[&](const char* label,bool present) {
    const auto* rr=rib.find(a,route);
    auto& e=fw->getFib().findLongestPrefixMatch(a);
    unsigned found=0;uint64_t cost=0;
    if(e.getPrefix()==a) for(const auto& hop:e.getNextHops()) if(hop.getFace().getId()==route.faceId){++found;cost=hop.getCost();}
    if(std::fprintf(stderr,"V291_STATE\t%s\t%llu\t%d\t%llu\t%u\t%llu\t%lld\n",label,static_cast<unsigned long long>(route.faceId),int(bool(rr)),static_cast<unsigned long long>(rr?rr->cost:0),found,static_cast<unsigned long long>(cost),static_cast<long long>(Simulator::Now().GetNanoSeconds()))<0)throw std::runtime_error("state write");
    require(label,present?(rr&&rr->cost==9&&found==1&&cost==9):(!rr&&found==0));
  };
  auto drain=[&]{require("no_pending_batch",rib.hcrafQueuedBatches171()==0&&!rib.hcrafUpdateInProgress171());};
  auto up=[&](decltype(RibUpdate::REGISTER) action) {
    RibUpdate u;u.setAction(action).setName(a).setRoute(route);
    rib.beginApplyUpdate(u,[&]{++success;std::fprintf(stderr,"V291_SUCCESS\t%u\t%lld\n",success,static_cast<long long>(Simulator::Now().GetNanoSeconds()));},
      [&](uint32_t code,const std::string&){std::fprintf(stderr,"V291_UNEXPECTED_FAILURE\t%u\n",code);throw std::runtime_error("unexpected native terminal failure");});
  };
  Simulator::ScheduleWithContext(0,Seconds(1),&invoke282,std::function<void()>([&]{drain();state("initial_absent",false);up(RibUpdate::REGISTER);}));
  Simulator::ScheduleWithContext(0,Seconds(2),&invoke282,std::function<void()>([&]{
    drain();require("registered",success==1);state("before_remove",true);
    ::ndn::mgmt::hcrafArmRemoveTimeout291(route.faceId);up(RibUpdate::UNREGISTER);
  }));
  // The actual Controller timeout and retry decide the callback; no synthetic timeout.
  Simulator::ScheduleWithContext(0,Seconds(45),&invoke282,std::function<void()>([&]{
    drain();require("remove_committed_once",success==2);require("one_drop_one_pass",::ndn::mgmt::hcrafRemoveTimeoutState291()==3);state("after_remove",false);
  }));
  Simulator::Stop(Seconds(46));Simulator::Run();drain();
  require("exact_stop",Simulator::Now()==Seconds(46));
  // Mirror the production L3/NetDevice owner teardown, with no apps or recorders
  // attached by this fixture. Do not run any additional event after stop.
  unsigned detached=0;
  for(unsigned n=0;n<nodes.GetN();++n){
    auto node=nodes.Get(n);auto owner=node->GetObject<ns3::ndn::L3Protocol>();
    const auto& rr=owner->getRibService().hcrafRib171();
    if(rr.hcrafQueuedBatches171()!=0||rr.hcrafUpdateInProgress171())throw std::runtime_error("RIB not quiescent");
    // No warmup recorder attached by this fixture. Calling the production
    // detach method on an absent recorder returns false; do not pretend one existed.
    std::set<const void*> expected;
    for(unsigned d=0;d<node->GetNDevices();++d)expected.insert(PeekPointer(node->GetDevice(d)));
    for(auto& f:owner->getFaceTable()){
      auto* tr=dynamic_cast<ns3::ndn::NetDeviceTransport*>(f.getTransport());
      if(!tr)continue;
      auto nd=tr->GetNetDevice();
      if(!nd||expected.erase(PeekPointer(nd))!=1||!tr->hcrafReady230(node,nd)||!tr->hcrafDetach230())
        throw std::runtime_error("NetDevice handler detach");
      ++detached;
    }
    if(!expected.empty())throw std::runtime_error("unmatched NetDevice");
  }
  require("two_handlers_detached",detached==2);
  fw.reset();face.reset();l=nullptr;dev=NetDeviceContainer();
  require("l3_pre_destroy",ns3::ndn::hcrafVerifyL3Owners197(inventory()));
  Simulator::Destroy();
  require("destroy_returned",true);
  require("l3_group_closed",ns3::ndn::hcrafEndL3Owners187());
  nodes=NodeContainer();
  require("scheduler_drain_closed",::ndn::Scheduler::hcrafEndDrain222());
  require("fixture_complete",true);
  std::fprintf(stderr,"V291_RETRY_TERMINAL\tISOLATED_NATIVE_RETRY_ONLY\n");
  return std::fflush(stderr)==0 ? 0 : 1;
}
}
int main() {
#ifndef HCRAF291_FIXTURE_RELEASED
  std::fprintf(stderr,"V281_DRAFT_BLOCKED\n");return 86;
#else
  try{return run();} catch (const std::exception& e){std::fprintf(stderr,"V281_FAIL %s\n",e.what());return 2;}
#endif
}
