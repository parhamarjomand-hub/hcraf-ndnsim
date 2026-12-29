"""Verify same exact v329 compile-only source and hard-denial ELF, no launch."""
from pathlib import Path
import sys
import overlay329
from elf_guard331 import inspect

def verify(tree,receipt,out):
 from common278 import canon,load,write,digest
 from gap291.rng_inventory291 import inventory
 r=load(receipt);actual=inventory(tree)['source_files'];overlay329.need(len(actual)==r['source_count'] and overlay329.sha(canon(actual))==r['source_sha256'],'postbuild source drift')
 overlay329.need(r['source_count']==4015 and r['source_sha256']=='bea786812d08a64d9ca92a8fe4b00b426799aba562e55bb30dab34663b87b374','same source inventory as verified v0.55.28 build')
 binary=tree/'build/scratch/hcraf-runtime121';evidence=out.with_name('ELF331.json')
 try:g=inspect(binary)
 except Exception:
  # Record only that the expected ELF existed and the source inventory matched;
  # the exception is logged, but not a positive denial proof.
  write(evidence,{'status':'DENIAL_PROOF_NOT_ESTABLISHED','same_source_inventory':True,'candidate_elf_sha256':digest(binary) if binary.is_file() and not binary.is_symlink() else None,'native_invocations':0,**overlay329.LOCKS});raise
 write(evidence,{'status':'PASS_ELF_STATIC_HARD_DENIAL_ONLY','same_source_inventory':True,**g,**overlay329.LOCKS})
 write(out,{**r,'version':'0.55.29','status':'PASS_NATIVE_COMPILE_AND_ELF_HARD_DENIAL_ONLY','candidate_elf_sha256':g['elf_sha256'],'elf_guard':g,'native_invocations':0,'runtime_abi_verified':False,'provider_fixtures_executed_in_ndnsim':False,'study_rows':0})
if __name__=='__main__':
 cmd,*args=sys.argv[1:];overlay329.need(cmd=='verify' and len(args)==3,'compile-only verification command');verify(*map(Path,args))
