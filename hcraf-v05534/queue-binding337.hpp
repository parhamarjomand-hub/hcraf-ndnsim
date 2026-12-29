#pragma once
#include <cstdint>
namespace hcraf337 {
class BindingFence {
 std::uint64_t owner_=0, generation_=0;
public:
 bool attach(std::uint64_t owner,std::uint64_t generation){
  if(owner_||!owner||!generation)return false;
  owner_=owner;generation_=generation;return true;
 }
 bool matches(std::uint64_t owner,std::uint64_t generation)const{
  return owner_&&owner_==owner&&generation_==generation;
 }
};
}
