"""Only the reviewed main delta is allowed after exact v41 source derivation."""
import sys,subprocess
from pathlib import Path
from authorization340 import digest,sha,canon,need
R=Path(__file__).resolve().parents[1]
BEFORE='c9bdc7774c2fcac92ec6d1ebd84790b679a216fc5f051ff42c7a5da16c63f6c5'
AFTER='d7a2b23c4595b17b3aede92d39b68534a55e7752b8ba6ab1600d07ab6f672861'
SOURCE='80362fc09f4575ede5be13b1b361c97435c45d40a96c7c457b9dc824db526c08'
RT='scratch/hcraf-runtime121.cc'
def inventory(tree):
    from rng_inventory291 import inventory as scan
    x=scan(tree)['source_files'];need(len(x)==4020,'source count')
    return x
def verify(tree):
    x=inventory(tree);need(x[RT]==AFTER,'capture source postimage')
    need(sha(canon({**x,RT:BEFORE})+b'\n')==SOURCE,'provider source drift')
    return {'source_count':len(x),'source_inventory_sha256':sha(canon(x)+b'\n'),'v41_source_inventory_reconstructed_sha256':SOURCE,'candidate_runtime_sha256':AFTER,'files':x}
def install(tree):
    x=inventory(tree);need(x[RT]==BEFORE and sha(canon(x)+b'\n')==SOURCE,'locked v41 preimage')
    q=R/'source/PROPOSED_G3_MAIN_ONLY_REVIEW.patch'
    need(digest(q)=='d49bb5fc201b66eb30238a5bb0c777b3fd1173a742ac3790f2774720133853ce','main-only patch pin')
    subprocess.run(['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(q)],cwd=tree,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    need(digest(tree/RT)==AFTER,'candidate source pin')
    y=verify(tree);need(y['files']=={**x,RT:AFTER},'main-only source delta')
    return y
