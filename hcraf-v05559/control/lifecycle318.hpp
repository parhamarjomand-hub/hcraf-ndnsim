#pragma once
// Review-only active lifecycle contract; independent of ns-3 and of authority.
#include <cstdint>
#include <cstddef>
#include <vector>
#include <stdexcept>
#include <string>
#include <limits>
#include <algorithm>
#include <utility>
namespace hcraf313 {
using Tick=std::uint64_t;
constexpr Tick beginNs=900000000ULL, endNs=20000000000ULL;
constexpr std::size_t researchCount=126;
inline void check(bool b,const char* why){if(!b)throw std::runtime_error(why);}
// Fail-closed by construction. A future, separately reviewed engineering
// admission mechanism must be implemented and signed off before activation.
// The Warmup host-fence must NEVER authorize this distinct engineering scope.
inline bool engineeringAdmissionReviewOnly() noexcept { return false; }
class ActiveLifecycle {
 enum class Phase { Planned, Begun, Ended, Returned, Verified, Terminal };
 Phase phase_=Phase::Planned;
 std::vector<Tick> research_, background_;
 std::size_t r_=0,b_=0;
 Tick mutationBegin_=0,last_=0;
 static void schedule(const std::vector<Tick>& v,Tick max,const char* why) {
  check(!v.empty(),why);
  for(std::size_t i=0;i<v.size();++i)
   check(v[i]>beginNs&&v[i]<=max&&(i==0||v[i]>v[i-1]),why);
 }
public:
 ActiveLifecycle(std::vector<Tick> r,std::vector<Tick> b):research_(std::move(r)),background_(std::move(b)){
  check(research_.size()==researchCount,"V313_RESEARCH_PLAN_COUNT");
  // One-second Interest lifetime plus time for final observation and drain.
  schedule(research_,endNs-1000000000ULL,"V313_RESEARCH_WINDOW");
  schedule(background_,endNs-1000000000ULL,"V313_BACKGROUND_WINDOW");
 }
 void begin(Tick t,Tick mutationCount){
  check(phase_==Phase::Planned&&t==beginNs,"V313_BEGIN");
  mutationBegin_=mutationCount;last_=t;phase_=Phase::Begun;
 }
 void research(std::size_t index,Tick t){
  check(phase_==Phase::Begun&&index==r_&&r_<research_.size()&&t==research_[r_]&&t>=last_,"V313_RESEARCH_SEND");
  ++r_;last_=t;
 }
 void background(std::size_t index,Tick t){
  check(phase_==Phase::Begun&&index==b_&&b_<background_.size()&&t==background_[b_]&&t>=last_,"V313_BACKGROUND_SEND");
  ++b_;last_=t;
 }
 void end(Tick t,Tick mutationCount){
  check(phase_==Phase::Begun&&t==endNs&&r_==research_.size()&&b_==background_.size(),"V313_END_COUNT_TIME");
  check(mutationCount==mutationBegin_,"V313_OBSERVED_MUTATION");
  phase_=Phase::Ended;
 }
 void returned(Tick t){
  check(phase_==Phase::Ended&&t==endNs,"V313_RUN_RETURN");phase_=Phase::Returned;
 }
 void verified(Tick t){
  check(phase_==Phase::Returned&&t==endNs,"V313_POST_RUN");phase_=Phase::Verified;
 }
 void terminal(){
  check(phase_==Phase::Verified,"V313_TERMINAL");phase_=Phase::Terminal;
 }
 std::size_t plannedResearch()const noexcept{return research_.size();}
 std::size_t plannedBackground()const noexcept{return background_.size();}
 std::size_t researchSent()const noexcept{return r_;}
 std::size_t backgroundSent()const noexcept{return b_;}
};
}
