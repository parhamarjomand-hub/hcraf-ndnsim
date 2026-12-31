#pragma once
// Train84 static adapter. Never authorizes a simulator or invokes ns-3.
#include "train153.hpp"
#include "lifecycle318.hpp"
#include <array>
#include <string>
#include <vector>
#include <stdexcept>
namespace h318 {
using Arguments=std::array<std::string,14>;
inline Arguments proposed(const h153::Case& c){
 return {{"--arm="+std::string(c.reg),"--backgroundFile=inputs/"+std::string(c.background),
 "--delay="+std::to_string(c.delay),"--errorStream="+std::to_string(c.error),
 "--loss="+std::to_string(c.loss),"--output=evidence/train-draft/"+std::string(c.id),
 "--rate="+std::to_string(c.rate),"--run="+std::to_string(c.run),
 "--schedule=inputs/"+std::string(c.schedule),
 std::string("--site=")+(c.reverse?"producer_return":"local_forward"),
 "--streamBase="+std::to_string(c.future),"--target="+std::to_string(c.target),
 "--topology="+std::string(c.top),"--trafficStream="+std::to_string(c.traffic)}};
}
inline const h153::Case& recognize(const std::vector<std::string>& args){
 if(args.size()!=14)throw std::runtime_error("TRAIN_ARGUMENT_COUNT");
 for(const auto& c:h153::cases){auto row=proposed(c);if(std::equal(row.begin(),row.end(),args.begin()))return c;}
 throw std::runtime_error("TRAIN_ARGUMENT_SCOPE");
}
// This replaces no Warmup or Engineering7 permit. It deliberately has no
// env, secret, token, or override. A distinct scope must be reviewed first.
inline constexpr bool executionAdmitted() noexcept {return false;}
inline void requireExecution(){if(!executionAdmitted())throw std::runtime_error("TRAIN318_EXECUTION_DENIED");}
struct Prepared {
 std::vector<h152::Decision> schedule;
 std::vector<uint64_t> background;
 uint64_t selectionStream;
};
inline Prepared preflight(const std::vector<std::string>& args,const std::string& base){
 const auto& c=recognize(args);
 auto r=h152::readSchedule(base+"/"+c.schedule,c.top,c.run);
 auto b=h153::readBackground(base+"/"+c.background,c.rate);
 auto s=h153::selectionStream(c.top,c.run);
 if(r.size()!=126||b.empty()||s!=c.selection||c.error!=s+1||c.traffic!=s+2||c.future!=s+3)
  throw std::runtime_error("TRAIN_INPUT_BINDING");
 return {std::move(r),std::move(b),s};
}
}
