#pragma once
// Diagnostic-only event contract. This is NOT a Native provider attestation.
// A point sample never creates an object generation or proves continuity.
#include <cstdint>
#include <map>
#include <set>
#include <vector>
#include <tuple>
#include <stdexcept>
#include <string>
#include <cstdio>
#include <limits>
namespace hcraf329 {
using U=std::uint64_t;
enum class Kind { Face, Device, Channel, Queue, Binding, Route, Observer };
enum class Action { Create, Retire, Mutate, Sample };
struct Key { Kind kind; U node, slot; bool operator<(const Key& x)const{return std::tie(kind,node,slot)<std::tie(x.kind,x.node,x.slot);} };
struct Event { U seq,time,context,source,source_seq; Key key; U generation,signature; Action action; };
struct Live { U generation,signature; };
struct Range { U begin,end; bool attested,gap; };
inline void require(bool b,const char* why){if(!b)throw std::runtime_error(why);}
// All input can only be fixture or an independently validated actual provider
// adapter. No official label or policy state exists in this class.
class Ledger {
 std::map<Key,Live> live;
 std::map<Key,U> lastGen;
 std::map<U,U> lastSource;
 std::map<U,Range> observed;
 std::vector<Event> history;
 U lastTime=0,lastSeq=0;
public:
 void coverage(U source,U begin,U end,bool independentlyAttested,bool gap){
  require(source>0 && begin<end && !observed.count(source),"COVERAGE_RECORD");
  observed.emplace(source,Range{begin,end,independentlyAttested,gap});
 }
 void append(const Event& e){
  require(lastSeq<std::numeric_limits<U>::max() && e.seq==lastSeq+1 && e.time>=lastTime,"GLOBAL_ORDER");
  const U prev=lastSource.count(e.source)?lastSource.at(e.source):0;
  require(e.source>0 && prev<std::numeric_limits<U>::max() && e.source_seq==prev+1,"SOURCE_SEQUENCE");
  require(e.generation>0,"GENERATION_REQUIRED");
  auto it=live.find(e.key);
  if(e.action==Action::Create){
   require(it==live.end() && (!lastGen.count(e.key)||lastGen.at(e.key)<e.generation),"GENERATION_REUSE_OR_LIVE_CREATE");
   live.emplace(e.key,Live{e.generation,e.signature});lastGen[e.key]=e.generation;
  }else{
   require(it!=live.end()&&it->second.generation==e.generation,"STALE_OR_UNKNOWN_GENERATION");
   if(e.action==Action::Retire){require(it->second.signature==e.signature,"RETIRE_IDENTITY");live.erase(it);}
   else if(e.action==Action::Mutate){it->second.signature=e.signature;}
   else if(e.action==Action::Sample){require(it->second.signature==e.signature,"SAMPLE_IDENTITY");}
   else throw std::runtime_error("UNKNOWN_ACTION");
  }
  lastTime=e.time;lastSeq=e.seq;lastSource[e.source]=e.source_seq;history.push_back(e);
 }
 // Conservatively treat mutation at either endpoint as ambiguous; an exact
 // pre/post event ordering contract is needed before relaxing that rule.
 bool fixtureContinuous(U lo,U hi,const std::map<Key,U>& required,const std::set<U>& sources)const{
  if(lo>=hi||required.empty()||sources.empty())return false;
  for(U s:sources){auto i=observed.find(s);if(i==observed.end()||!i->second.attested||i->second.gap||i->second.begin>lo||i->second.end<hi||!lastSource.count(s))return false;}
  std::map<Key,Live> state;
  for(const auto& e:history){
   if(e.time>=lo)break;
   if(e.action==Action::Create||e.action==Action::Mutate)state[e.key]={e.generation,e.signature};
   else if(e.action==Action::Retire)state.erase(e.key);
  }
  for(const auto& p:required){auto i=state.find(p.first);if(i==state.end()||i->second.generation!=p.second)return false;}
  for(const auto& e:history){if(e.time<lo)continue;if(e.time>hi)break;auto i=required.find(e.key);if(i!=required.end()&&(e.action!=Action::Sample||e.generation!=i->second))return false;}
  return true;
 }
};
// Actual Native point-sample writer. It refuses to invent Queue/Device/Channel
// generations. These fields are explicitly UNKNOWN; only FaceTable generation
// is read from the existing provider. No sample is an event-coverage proof.
inline bool faceSample(FILE* f,U sampleSeq,U time,U context,U node,U ifindex,U face,U generation,U facePtr,U devicePtr,U channelPtr,U queuePtr,U capacity,unsigned phase){
 if(!f||!sampleSeq||!generation||!facePtr||!devicePtr||!channelPtr||!queuePtr||!capacity||phase>2)return false;
 return std::fprintf(f,"V329_FACE_POINT_SAMPLE\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%u\tLIFETIME_UNKNOWN\n",
  (unsigned long long)sampleSeq,(unsigned long long)time,(unsigned long long)context,(unsigned long long)node,(unsigned long long)ifindex,(unsigned long long)face,(unsigned long long)generation,(unsigned long long)facePtr,(unsigned long long)devicePtr,(unsigned long long)channelPtr,(unsigned long long)queuePtr,(unsigned long long)capacity,phase)>0&&std::ferror(f)==0;
}
// This attachment fence rejects any *observed* changed pointer/capacity.
// It cannot prove no unobserved temporary replacement/reuse between samples.
class AttachedQueueSample { U token=0,capacity=0; bool attached=false; public:
 void attach(U ptr,U cap){require(!attached&&ptr>0&&cap>0,"QUEUE_ATTACH");token=ptr;capacity=cap;attached=true;}
 void check(U ptr,U cap)const{require(attached&&ptr==token&&cap==capacity,"QUEUE_ATTACHMENT_DRIFT");}
 void detach(){require(attached,"QUEUE_DETACH");attached=false;}
};
} // namespace hcraf329
