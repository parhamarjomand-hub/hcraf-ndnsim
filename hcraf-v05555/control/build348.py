"""Root-owned container-side compile preimage and stage proof; no simulation invocation."""
import os,sys,shutil
from pathlib import Path
from authorization340 import need,digest,obj
from admission348 import admit, trusted, POLICY
from frozen_batch340 import write_once
import source_capture348 as source
from stage_capture348 import stage
from dnl_source343 import capture as capture_dnl
from fixtures358 import run as run_fixtures
R=Path(__file__).resolve().parents[1]
W=Path('/work282')
def main():
 need(len(sys.argv)==3 and sys.argv[1] in ('install','stage'),'build operation')
 ctx,permit,ex=admit(POLICY/'hcraf-stage1am-f3-p12r-g3-v0.55.55.yml')
 from common278 import budget_remaining
 b=obj(trusted(W/'budget.json').read_bytes());need(b['budget_minutes']==150,'fixed budget')
 tree=Path(sys.argv[2]).resolve()
 need(tree==Path('/repo/episode_sources/ns-3'),'fixed tree')
 budget_remaining(b,ctx,4260,free=shutil.disk_usage(W).free)
 if sys.argv[1]=='install':
  rec=source.install(tree);rec.pop('files')
  write_once(W/'G3_SOURCE_INSTALL348.json',{**ctx,**rec,'permit_sha256':permit})
 else:
  marker=Path('/repo/v282_result/native_waf.returned_zero')
  need(marker.read_bytes()==b'WAF_BUILD_RETURNED_ZERO\n','waf success marker')
  rec=source.verify(tree);rec.pop('files')
  pre=obj(trusted(W/'G3_SOURCE_INSTALL348.json').read_bytes())
  need(pre=={**ctx,**rec,'permit_sha256':permit},'postbuild source drift')
  dest=W/'g3stage';dest.mkdir(mode=0o700,exist_ok=False)
  st=stage(tree,dest/'jail',dest/'stage.json',ctx)
  fixture_sha=run_fixtures(tree,dest,st,ctx,permit,rec['source_inventory_sha256'])
  need(source.verify(tree)['source_inventory_sha256']==rec['source_inventory_sha256'],'post-fixture source drift')
  capture_dnl(tree,dest/'dnl-source')
  files={f.name:digest(f) for f in (dest/'dnl-source').iterdir()}
  write_once(dest/'BUILD348.json',{**ctx,**rec,'permit_sha256':permit,'stage_sha256':digest(dest/'stage.json'),'candidate_sha256':st['candidate_sha256'],'waf_returned_zero':True,'fixtures_sha256':fixture_sha,'dnl_files':files,'scientific_acceptance':False})
if __name__=='__main__':main()
