#include "lifetime329.hpp"
#include <iostream>
#include <functional>
#include <cstdlib>
using namespace hcraf329;
static const Key F{Kind::Face,1,7},Q{Kind::Queue,1,9},R{Kind::Route,1,4},O{Kind::Observer,1,9};
static unsigned count=0;
static void ok(bool v,const char* msg){if(!v)throw std::runtime_error(msg);++count;std::cout<<"PASS "<<msg<<'\n';}
static void reject(const std::function<void()>& f,const char* msg){bool rejected=false;try{f();}catch(const std::runtime_error&){rejected=true;}ok(rejected,msg);}
struct Fixture { Ledger l; U n=0;std::map<U,U> seq;void e(U time,Key k,U g,U sig,Action a,U source=1){l.append({++n,time,k.node,source,++seq[source],k,g,sig,a});}
 void start(bool provider=true,bool gap=false){l.coverage(1,0,100,provider,gap);e(1,F,1,101,Action::Create);e(2,Q,1,202,Action::Create);e(3,R,1,303,Action::Create);e(4,O,1,404,Action::Create);}
 bool c(){return l.fixtureContinuous(20,80,{{F,1},{Q,1},{R,1},{O,1}},{1});}
};
int main(){
 {Fixture f;f.start();f.e(50,F,1,101,Action::Sample);f.e(60,Q,1,202,Action::Sample);ok(f.c(),"stable_fixture_full_coverage");}
 {Fixture f;f.start();f.e(30,Q,1,202,Action::Retire);f.e(31,Q,2,202,Action::Create);ok(!f.c(),"same_pointer_queue_replacement");}
 {Fixture f;f.start();f.e(30,F,1,101,Action::Retire);f.e(31,F,2,101,Action::Create);ok(!f.c(),"same_face_id_new_generation");}
 {Fixture f;f.start();f.e(30,R,1,999,Action::Mutate);f.e(31,R,1,303,Action::Mutate);ok(!f.c(),"route_change_restore_between_samples");}
 {Fixture f;f.start();f.e(30,Q,1,203,Action::Mutate);f.e(31,Q,1,202,Action::Mutate);ok(!f.c(),"capacity_change_restore");}
 {Fixture f;f.start();f.e(30,O,1,404,Action::Retire);f.e(31,O,2,404,Action::Create);ok(!f.c(),"observer_detach_reattach");}
 {Fixture f;f.start(true,true);ok(!f.c(),"recorded_coverage_gap");}
 {Fixture f;f.start(false);ok(!f.c(),"unattested_provider");}
 {Fixture f;f.start();ok(!f.l.fixtureContinuous(20,80,{{Q,1}},{1,2}),"missing_required_provider");}
 {Fixture f;f.start();ok(!f.l.fixtureContinuous(20,80,{{{Kind::Channel,1,5},1}},{1}),"missing_required_object");}
 {Fixture f;f.start();f.e(20,Q,1,203,Action::Mutate);ok(!f.c(),"endpoint_mutation_ambiguous");}
 {Fixture f;f.start();f.e(81,Q,1,203,Action::Mutate);ok(f.c(),"mutation_after_window");}
 {Fixture f;f.start();f.e(10,Q,1,202,Action::Retire);reject([&]{f.e(11,Q,1,202,Action::Create);},"generation_reuse_rejected");}
 {Fixture f;f.start();reject([&]{f.e(10,Q,2,202,Action::Sample);},"stale_generation_rejected");}
 {Fixture f;f.start();reject([&]{f.e(10,Q,1,203,Action::Sample);},"sample_identity_mismatch");}
 {Fixture f;f.start();reject([&]{f.l.append({8,10,1,1,5,Q,1,202,Action::Sample});},"global_sequence_gap");}
 {Fixture f;f.start();reject([&]{f.l.append({5,10,1,1,7,Q,1,202,Action::Sample});},"source_sequence_gap");}
 {Fixture f;f.start();reject([&]{f.e(3,Q,1,202,Action::Sample);},"time_regression");}
 {AttachedQueueSample a;a.attach(11,32);a.check(11,32);ok(true,"actual_attachment_sample");reject([&]{a.check(12,32);},"observed_queue_pointer_change");reject([&]{a.check(11,31);},"observed_queue_capacity_change");a.detach();reject([&]{a.check(11,32);},"callback_after_detach");}
 {FILE* f=std::tmpfile();ok(f!=nullptr,"sample_sink");ok(faceSample(f,1,5,1,1,0,7,9,101,102,103,104,32,1),"real_generation_point_sample_format");ok(!faceSample(f,2,5,1,1,0,7,0,101,102,103,104,32,1),"no_fabricated_generation");std::fclose(f);}
 std::cout<<"CHECKS="<<count<<"; FIXTURE_ONLY; NATIVE_SIMULATOR_INVOCATIONS=0; OFFICIAL_LABELS=0\n";
 return 0;
}
