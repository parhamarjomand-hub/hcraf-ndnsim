"""Read-only ELF guard verification of an already compiled candidate. No launch."""
from pathlib import Path
import re, subprocess, hashlib
MARKER=b'V329_COMPILE_ONLY_NO_RUN\n'

def need(ok,msg):
 if not ok: raise ValueError(msg)

def inspect(binary):
 binary=Path(binary);need(binary.is_file() and not binary.is_symlink(),'missing ELF')
 header=subprocess.check_output(['/usr/bin/readelf','-hW',str(binary)],text=True)
 need('ELF64' in header and 'little endian' in header and 'X86-64' in header,'ELF arch')
 raw=binary.read_bytes();need(MARKER in raw,'ELF hard denial marker including newline')
 dis=subprocess.check_output(['/usr/bin/objdump','--no-show-raw-insn','--disassemble=main','--demangle',str(binary)],text=True)
 need('<main>:' in dis and not any(x in dis for x in ('nativeWarmupEntrypoint','nativeWarmupDraft','Simulator::Run','consumeHostFence','admission()')),'main hard-denial disassembly')
 body=dis.split('<main>:',1)[1].split('Disassembly of section',1)[0]
 ins=[]
 for line in body.splitlines():
  m=re.match(r'^\s*[0-9a-f]+:\s+([a-z][a-z0-9]*)\s*(.*?)\s*$',line)
  if m:ins.append((m.group(1),m.group(2).split('#',1)[0].strip()))
 need(bool(ins),'empty main disassembly')
 allowed={'mov','movabs','movl','movq','lea','leaq','push','pushq','pop','popq','sub','subq','add','addq','leave','leaveq','ret','retq','call','callq','nop','nopl','nopw','endbr64','xchg'}
 need(all(op in allowed for op,_ in ins),'unexpected main instruction or control flow')
 calls=[(i,args) for i,(op,args) in enumerate(ins) if op in ('call','callq')]
 need(len(calls)==1 and re.search(r'<(?:fputs|fwrite)(?:@[^>]*)?>$',calls[0][1]) is not None,'main must only call fputs/fwrite')
 ret=[i for i,(op,_) in enumerate(ins) if op in ('ret','retq')];need(len(ret)==1 and ret[0]>calls[0][0],'single return after denial output')
 writes=[(i,args) for i,(op,args) in enumerate(ins) if i>calls[0][0] and i<ret[0] and (args.endswith(',%eax') or args.endswith(',%rax'))]
 need(len(writes)==1 and re.fullmatch(r'\$0x56,%eax',writes[0][1]) is not None,'main must return 86')
 need(not any(op in ('pop','popq') and args in ('%eax','%rax') for op,args in ins[calls[0][0]+1:ret[0]]),'return register clobber')
 return {'architecture':'ELF64_X86_64','marker_with_newline_verified':True,'main_single_stdio_call_verified':True,'main_single_return_86_verified':True,'main_instruction_count':len(ins),'main_disassembly_sha256':hashlib.sha256(dis.encode()).hexdigest(),'elf_sha256':hashlib.sha256(raw).hexdigest(),'native_invocations':0}
