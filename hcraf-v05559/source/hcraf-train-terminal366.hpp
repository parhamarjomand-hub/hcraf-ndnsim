#pragma once
#include "hcraf-terminal232.hpp"
#include "hcraf-engineering313.hpp"
#include "hcraf-train319.hpp"
namespace h366 {
// Provisional native return only. Host must verify process containment and
// sealed raw files; never represents dataset, G3, F3, or label acceptance.
inline void finishKnown(unsigned row,std::uint64_t seq,hcraf313::ActiveLifecycle& active,
 std::initializer_list<std::ofstream*> raw,std::ofstream& complete,FILE* log){
 hcraf232::require(h318::executionAdmitted()&&row>=1&&row<=84&&seq>0&&seq<std::numeric_limits<std::uint64_t>::max(),"V366_TERMINAL_SCOPE");
 hcraf232::require(log&&std::ferror(log)==0,"V366_LOG_STATE");
 active.terminal();
 for(auto* s:raw){hcraf232::require(s&&s!=&complete,"V366_RAW_SET");hcraf232::closeChecked(*s);}
 hcraf232::require(complete.is_open()&&bool(complete),"V366_COMPLETE_OPEN");
 complete<<(seq+1)<<','<<hcraf313::endNs<<",TRAIN366_KNOWN_CHECKS_RETURNED\n";
 hcraf232::require(bool(complete),"V366_COMPLETE_WRITE");hcraf232::closeChecked(complete);
 hcraf232::require(std::fprintf(log,"V366_TRAIN_NATIVE_TERMINAL\tKNOWN_CHECKS_RETURNED\t%u\t%llu\t%llu\n",row,
  static_cast<unsigned long long>(seq+1),static_cast<unsigned long long>(hcraf313::endNs))>0&&std::fflush(log)==0&&std::ferror(log)==0,"V366_TERMINAL_LOG");
}
}
