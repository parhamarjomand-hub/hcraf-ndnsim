#define HCRAF279_FIXTURE_RELEASED 1
// Isolated native LRU table fixture, NOT a Warmup or dataset row.
// The synthetic Data has the exact study's dummy signature construction, not cryptographic authorization.
#include "ns3/core-module.h"
#include "ns3/ndnSIM-module.h"
#include <ndn-cxx/util/time.hpp>
#include "ns3/ndnSIM/NFD/daemon/table/cs.hpp"
#include <ndn-cxx/data.hpp>
#include <ndn-cxx/interest.hpp>
#include <ndn-cxx/util/sha256.hpp>
#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
namespace {
// The pinned StackHelper constructor selects the ns-3 custom ndn-cxx clocks.
void clock286(const char* phase, long long expected)
{
  const auto sim=static_cast<long long>(ns3::Simulator::Now().GetNanoSeconds());
  const auto ndn=static_cast<long long>(::ndn::time::steady_clock::now().time_since_epoch().count());
  if (std::fprintf(stderr,"V286_CLOCK\tCS\t%s\t%lld\t%lld\n",phase,sim,ndn)<0 ||
      sim!=expected || ndn!=sim)
    throw std::runtime_error("CS simulation clock mismatch");
}
void require279(const char* label,bool ok)
{
  if (std::fprintf(stderr,"V279_CS_ASSERT\t%s\t%d\n",label,int(ok))<0 || !ok)
    throw std::runtime_error(label);
}
std::string hex279(const uint8_t* b,size_t n)
{
  std::string s;static const char h[]="0123456789abcdef";
  for(size_t i=0;i<n;++i){s+=h[b[i]>>4];s+=h[b[i]&15];}return s;
}
std::shared_ptr<::ndn::Data> data279(const char* suffix)
{
  auto d=std::make_shared<::ndn::Data>(::ndn::Name(std::string("/hcraf-cs-fixture279/")+suffix));
  d->setFreshnessPeriod(::ndn::time::milliseconds(1000));
  d->setContent(std::make_shared<::ndn::Buffer>(4));
  ::ndn::SignatureInfo sig(static_cast<::ndn::tlv::SignatureTypeValue>(255));
  d->setSignatureInfo(sig);
  ::ndn::EncodingEstimator est;::ndn::EncodingBuffer enc(est.appendVarNumber(0),0);enc.appendVarNumber(0);
  d->setSignatureValue(enc.getBuffer());
  const auto& w=d->wireEncode();
  std::fprintf(stderr,"V279_CS_DATA\t%s\t%s\n",suffix,hex279(w.wire(),w.size()).c_str());
  return d;
}
bool lookup279(const nfd::cs::Cs& cs,const ::ndn::Name& name)
{
  ::ndn::Interest i(name);i.setCanBePrefix(false);i.setMustBeFresh(true);i.setNonce(1);
  unsigned hit=0,miss=0;
  cs.find(i,[&](const ::ndn::Interest&,const ::ndn::Data& d){if(d.getName()!=name)throw std::runtime_error("wrong Data");++hit;},
            [&](const ::ndn::Interest&){++miss;});
  if(hit+miss!=1)throw std::runtime_error("lookup callback count");
  return hit==1;
}
void snapshot279(const char* p,const nfd::cs::Cs& cs)
{
  std::fprintf(stderr,"V279_CS_SNAPSHOT_BEGIN\t%s\t%zu\t%zu\t%d\t%d\n",p,cs.size(),cs.getLimit(),int(cs.shouldAdmit()),int(cs.shouldServe()));
  for(const auto& e:cs){
    const auto* w=e.getData().hcrafCachedWire200();
    if(!w)throw std::runtime_error("wire absent");
    auto d=::ndn::util::Sha256::computeDigest({w->wire(),w->size()});
    if(!d||d->size()!=32)throw std::runtime_error("digest absent");
    std::fprintf(stderr,"V279_CS_SNAPSHOT_KEY\t%s\n",hex279(d->data(),d->size()).c_str());
  }
  std::fprintf(stderr,"V279_CS_SNAPSHOT_END\t%s\n",p);
}
int run279()
{
  ns3::ndn::StackHelper clocks;
  clock286("initial",0);
  nfd::cs::Cs cs(2);
  cs.hcrafBind201(0);
  auto a=data279("a"),b=data279("b"),c=data279("c"),d=data279("d");
  require279("initial_miss",!lookup279(cs,a->getName())&&cs.size()==0);
  cs.insert(*a);cs.insert(*b);
  require279("insert_hit",lookup279(cs,a->getName())&&cs.size()==2);
  snapshot279("two",cs);
  cs.insert(*c);
  require279("lru_eviction",!lookup279(cs,b->getName())&&lookup279(cs,a->getName())&&lookup279(cs,c->getName())&&cs.size()==2);
  cs.insert(*a);
  snapshot279("refresh",cs);
  size_t erased=0;unsigned called=0;
  cs.erase(a->getName(),1,[&](size_t n){erased=n;++called;});
  require279("explicit_erase",called==1&&erased==1&&!lookup279(cs,a->getName())&&cs.size()==1);
  cs.enableServe(false);
  require279("serve_disabled",!lookup279(cs,c->getName())&&cs.size()==1);
  cs.enableServe(true);
  require279("serve_restored",lookup279(cs,c->getName()));
  cs.enableAdmit(false);cs.insert(*d);
  require279("admit_disabled",!lookup279(cs,d->getName())&&cs.size()==1);
  cs.enableAdmit(true);cs.insert(*d);
  require279("admit_restored",lookup279(cs,d->getName())&&cs.size()==2);
  snapshot279("admit",cs);
  cs.setLimit(0);cs.insert(*a);
  require279("limit_zero",cs.size()==0&&!lookup279(cs,a->getName())&&!lookup279(cs,c->getName())&&!lookup279(cs,d->getName()));
  snapshot279("empty",cs);
  clock286("terminal",0);
  return 0;
}
} // namespace
int main(int argc,char**)
{
#ifndef HCRAF279_FIXTURE_RELEASED
  std::fprintf(stderr,"V279 DRAFT FIXTURE NOT AUTHORIZED\n");return 86;
#else
  if(argc!=1)return 86;
  try {
    const int code=run279();
    ns3::Simulator::Destroy();
    if (std::fprintf(stderr,"V279_CS_FIXTURE_TERMINAL\tKNOWN_CHECKS_RETURNED\n")<0) return 87;
    return code;
  }
  catch(const std::exception& e){std::fprintf(stderr,"V279_CS_FIXTURE_FAILURE\t%s\n",e.what());return 87;}
#endif
}
