"""One actual compile, same-build staging. No simulator invocation except fixed fixtures."""
import os,sys,shutil
from pathlib import Path
from authorization340 import need,digest,obj
from admission367 import admit,trusted,POLICY
from frozen_batch340 import write_once
import source_capture367 as source
from stage_capture367 import stage
from fixtures358 import run as run_fixtures
W=Path('/work282')
def main():
 need(len(sys.argv)==3 and sys.argv[1] in ('install','stage'),'build command')
 ctx,permit,ex=admit(POLICY/'hcraf-stage1am-f3-p12r-g3-v0.55.60.yml')
 from common278 import budget_remaining
 b=obj(trusted(W/'budget.json').read_bytes());need(b['budget_minutes']==360,'budget')
 tree=Path(sys.argv[2]).resolve();need(tree==Path('/repo/episode_sources/ns-3'),'tree')
 budget_remaining(b,ctx,16980,free=shutil.disk_usage(W).free)
 if sys.argv[1]=='install':
  rec=source.install(tree);rec.pop('files');write_once(W/'TRAIN_SOURCE367.json',{**ctx,**rec,'permit_sha256':permit})
 else:
  need(Path('/repo/v282_result/native_waf.returned_zero').read_bytes()==b'WAF_BUILD_RETURNED_ZERO\n','WAF success')
  rec=source.verify(tree);rec.pop('files')
  need(obj(trusted(W/'TRAIN_SOURCE367.json').read_bytes())=={**ctx,**rec,'permit_sha256':permit},'source drift')
  dest=W/'trainstage';dest.mkdir(mode=0o700,exist_ok=False)
  st=stage(tree,dest/'jail',dest/'stage.json',ctx)
  fixture=run_fixtures(tree,dest,st,ctx,permit,rec['source_inventory_sha256'])
  need(source.verify(tree)['source_inventory_sha256']==rec['source_inventory_sha256'],'postfixture source drift')
  write_once(dest/'BUILD367.json',{**ctx,**rec,'permit_sha256':permit,'stage_sha256':digest(dest/'stage.json'),'candidate_sha256':st['candidate_sha256'],'waf_returned_zero':True,'fixtures_sha256':fixture,'scientific_acceptance':False})
if __name__=='__main__':main()
