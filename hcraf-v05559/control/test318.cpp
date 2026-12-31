#include "train318.hpp"
#include <iostream>
#include <set>
#include <tuple>
using namespace h318;
static void check(bool b){if(!b)throw std::runtime_error("TEST318");}
template<class F> void denied(F f){bool rejected=false;try{f();}catch(const std::exception&){rejected=true;}check(rejected);}
int main(int argc,char** argv){
 if(argc!=2)return 2;
 try{
  std::set<std::string> ids;unsigned count=0,neg=0;uint64_t total=0,bgtotal=0;
  for(const auto& c:h153::cases){
   check(ids.insert(c.id).second);auto row=proposed(c);std::vector<std::string> args(row.begin(),row.end());
   check(&recognize(args)==&c);auto p=preflight(args,argv[1]);check(!executionAdmitted());
   denied([]{requireExecution();});++neg;
   for(std::size_t k=0;k<args.size();++k){auto x=args;x[k]+="!";denied([&]{recognize(x);});++neg;}
   auto shortArgs=args;shortArgs.pop_back();denied([&]{recognize(shortArgs);});++neg;
   auto swapped=args;std::swap(swapped[0],swapped[1]);denied([&]{recognize(swapped);});++neg;
   auto duplicate=args;duplicate[1]=duplicate[0];denied([&]{recognize(duplicate);});++neg;
   std::vector<hcraf313::Tick> r,b(p.background.begin(),p.background.end());
   for(const auto& d:p.schedule)r.push_back(d.ns);
   // Host-independent test of current lifecycle contract with actual planned
   // times (not native callbacks or simulator runs).
   hcraf313::ActiveLifecycle lifecycle(r,b);
   lifecycle.begin(hcraf313::beginNs,0);
   std::size_t ri=0,bi=0;
   while(ri<r.size()||bi<b.size()){
    if(bi==b.size()||(ri<r.size()&&r[ri]<=b[bi])){lifecycle.research(ri,r[ri]);++ri;}
    else{lifecycle.background(bi,b[bi]);++bi;}
   }
   lifecycle.end(hcraf313::endNs,0);lifecycle.returned(hcraf313::endNs);
   lifecycle.verified(hcraf313::endNs);lifecycle.terminal();
   check(lifecycle.researchSent()==126&&lifecycle.backgroundSent()==b.size());
   total+=r.size();bgtotal+=b.size();++count;
  }
  check(count==84&&total==10584&&neg==1512);
  // Only aggregate counts go to stdout; no IDs, paths, seeds, or timings.
  std::cout<<count<<" "<<total<<" "<<bgtotal<<" "<<neg<<"\n";
 }catch(...){std::cerr<<"TRAIN318_PREFLIGHT_FAILED\n";return 1;}
}
