#pragma once
#include <cerrno>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>
#include <string>
#include <algorithm>
namespace h367 {
inline constexpr bool allowed(unsigned row){return row>=1&&row<=84;}
// A distinct root-issued sealed memfd; a Warmup permit is never accepted.
// Host binds the immutable executable, case, run/commit, approval and budget.
inline bool permitFormat367(const std::string& raw,unsigned row){
 if(!allowed(row))return false;
 const std::string prefix="HCRAF367_TRAIN84_RAW_ONLY:"+std::to_string(row)+":";
 if(raw.compare(0,prefix.size(),prefix)!=0||raw.empty()||raw.back()!='\n')return false;
 const auto body=raw.substr(prefix.size(),raw.size()-prefix.size()-1);
 const auto a=body.find(':'),b=a==std::string::npos?a:body.find(':',a+1),c=b==std::string::npos?b:body.find(':',b+1);
 if(a!=40||b!=105||c==std::string::npos||c<=b+1||c>b+22||body.size()!=c+65)return false;
 auto hex=[](const std::string& s){return std::all_of(s.begin(),s.end(),[](char x){return (x>='0'&&x<='9')||(x>='a'&&x<='f');});};
 const auto run=body.substr(b+1,c-b-1);
 return hex(body.substr(0,a))&&hex(body.substr(a+1,64))&&run[0]!='0'&&std::all_of(run.begin(),run.end(),[](char x){return x>='0'&&x<='9';})&&hex(body.substr(c+1,64));
}
class TrainAdmission367 {
 bool active_=false,consumed_=false;
public:
 bool active()const noexcept{return active_;}
 bool consume(unsigned row){
  if(consumed_||!allowed(row)||geteuid()==0||getuid()!=geteuid())return false;
  consumed_=true;
  constexpr int fd=198;
  struct stat st{};
  bool ok=fstat(fd,&st)==0&&S_ISREG(st.st_mode)&&st.st_uid==0&&st.st_size>0&&st.st_size<256;
  constexpr int all=F_SEAL_WRITE|F_SEAL_GROW|F_SEAL_SHRINK|F_SEAL_SEAL;
  const int seals=ok?fcntl(fd,F_GET_SEALS):-1;
  ok=ok&&seals>=0&&(seals&all)==all;
  std::string raw(ok?static_cast<std::size_t>(st.st_size):0,'\0');size_t off=0;
  while(ok&&off<raw.size()){const auto n=pread(fd,&raw[off],raw.size()-off,static_cast<off_t>(off));if(n<0&&errno==EINTR)continue;if(n<=0){ok=false;break;}off+=static_cast<size_t>(n);}
  const bool closed=close(fd)==0;
  active_=ok&&closed&&permitFormat367(raw,row);
  return active_;
 }
 void finish() noexcept{active_=false;}
};
inline TrainAdmission367& admission(){static TrainAdmission367 gate;return gate;}
inline bool trainAdmission367() noexcept{return admission().active();}
}
