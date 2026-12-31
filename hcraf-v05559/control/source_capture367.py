"""Exact joint source installation atop the successful v55.55 source overlay."""
from pathlib import Path
import subprocess
from authorization340 import need,digest,sha,canon
import source_capture348 as old
R=Path(__file__).resolve().parents[1]
RT=old.RT; ADAPTER='scratch/hcraf-train319.hpp'
BEFORE='c6a8b059d136dacf0e92e1e3b3712bb0c505f28456cf9554b79c47c18fd5d0a0'
AFTER='1c2d391e52517cb85bc6f3e341bbda70b83d14e4978d833463159d67bb6c7396'
ADAPTER_AFTER='cd29fa680202af69f2fadace1034966a86d903f6288aa391b391f618b785c89e'
ADDED={'scratch/hcraf-train-fence367.hpp':'a4f5a4015de3b44189ec8869a07ba3244ccc065cb8bc617f0f61b8469f9c2a34','scratch/hcraf-train-terminal366.hpp':'edb8bf2fc6ac883df952424a09905d4958f886485a2f7970fb2c337610242848'}
def inventory(tree):
 from rng_inventory291 import inventory as scan
 return scan(tree)['source_files']
def verify(tree):
 x=inventory(tree);need(len(x)==4025 and x[RT]==AFTER and x[ADAPTER]==ADAPTER_AFTER,'active source pin')
 base=dict(x);base[RT]=old.BEFORE;base[ADAPTER]=BEFORE
 for n,(_,b,a) in old.OVERLAY.items():
  need(x.get(n)==a,'provider postimage');base[n]=b
 for n,a in old.ADDED.items():need(base.pop('scratch/'+n,None)==a,'prior fixture pin')
 for n,a in ADDED.items():need(base.pop(n,None)==a,'active header pin')
 need(sha(canon(base)+b'\n')==old.SOURCE,'exact v41 source ancestry')
 return {'source_count':len(x),'source_inventory_sha256':sha(canon(x)+b'\n'),'v41_source_inventory_reconstructed_sha256':old.SOURCE,'candidate_runtime_sha256':AFTER,'files':x}
def install(tree):
 x=old.install(tree)['files']
 need(x[RT]==old.AFTER and x[ADAPTER]==BEFORE,'exact G3 native/adapter preimage')
 for p in ('active-runtime367.patch','train-admission367.patch'):
  subprocess.run(['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(R/'source'/p)],cwd=tree,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 for n,sha256 in ADDED.items():
  b=(R/'source'/Path(n).name).read_bytes();need(sha(b)==sha256,'header bytes')
  with (tree/n).open('xb') as f:f.write(b)
 y=verify(tree);need(y['files']=={**x,RT:AFTER,ADAPTER:ADAPTER_AFTER,**ADDED},'joint source delta');return y
