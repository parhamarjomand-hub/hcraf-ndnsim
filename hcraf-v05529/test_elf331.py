"""Real compile/disassembly-only positive and negative checks; no executable launch."""
import tempfile,subprocess
from pathlib import Path
from elf_guard331 import inspect, MARKER
SRC='#include <cstdio>\nint main(int, char**){std::fputs("V329_COMPILE_ONLY_NO_RUN\\n",stderr);return 86;}\n'
with tempfile.TemporaryDirectory() as d:
 p=Path(d); cc=p/'guard.cpp';exe=p/'guard'
 def build(s,opt,*flags):
  cc.write_text(s);subprocess.run(['g++','-std=c++14','-'+opt,*flags,str(cc),'-o',str(exe)],check=True)
 positive=negative=0
 for opt in ('O0','O1','O2','O3','Os','Og'):
  build(SRC,opt);g=inspect(exe);assert g['main_single_return_86_verified'];assert MARKER in exe.read_bytes();assert b'V329_COMPILE_ONLY_NO_RUN\0' not in exe.read_bytes();positive+=1
 build(SRC,'O2','-fno-pie','-no-pie');inspect(exe);positive+=1
 build(SRC,'O2','-fcf-protection=full');inspect(exe);positive+=1
 bad=[SRC.replace('return 86','return 0'),SRC.replace('V329_COMPILE_ONLY_NO_RUN','V329_INVALID'),SRC.replace('return 86','std::puts("extra");return 86'),SRC.replace('int main(int, char**)','int main(int argc, char**)').replace('return 86','return argc==1?86:0')]
 for s in bad:
  build(s,'O0')
  try:inspect(exe)
  except ValueError:negative+=1
  else:raise AssertionError('unsafe/malformed guard accepted')
 assert positive==8 and negative==4
 print('PASS: 8 real ELF build/disassembly positives; 4 rejected malformed guards; zero ELF executions')
