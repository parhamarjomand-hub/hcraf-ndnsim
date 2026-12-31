"""Reconstruct prior private-plan bytes from pinned historical public archive."""
import pathlib,sys,subprocess,hashlib,zipfile,io,json,tempfile,collections,csv,itertools
from verify318 import SOURCE_SHA,PARENT_SHA,REG_SHA,need,sha
from plan320 import build,canon,COMPILE_RUN,COMPILE_COMMIT,COMPILE_SOURCE
from plan_pin367 import PLAN_SHA
R=pathlib.Path(__file__).parent
ACTIVE_SOURCE='242867ad05045c727522aac8896b705375f5261f76c5d003be4b31969b92b091'
ARCHIVE='hcraf_stage1am_f3_p12r_train84_locked_compile_v05353_sources.zip'
ARCHIVE_COMMIT='3bb38e6dc8f56ab8edc79539482084367d1cf956'
PRIOR_ARTIFACT=18041139792
PRIOR_SHA='3ee53cd024770a941d7ca3335319f873e4859bfc04b818e8f021cf30169eda49'
PRIOR_ELF='13faee2a4a72166750b81b3e1620cc90dc26ef21a9c7da626a452555dc309c4f'
def earlier():
 return {'artifact_verified_by_external_trusted_verifier':True,'run_id':COMPILE_RUN,'commit':COMPILE_COMMIT,'candidate_source_sha256':COMPILE_SOURCE,'candidate_elf_sha256':PRIOR_ELF,'artifact_sha256':PRIOR_SHA,'status':'PASS_TRAIN84_NATIVE_COMPILE_AND_ELF_GUARD_ONLY'}
def verify_prior():
 from parent_transport292 import api,api_json
 subprocess.run(['git','merge-base','--is-ancestor',COMPILE_COMMIT,'HEAD'],check=True)
 d=api_json('/actions/runs/'+str(COMPILE_RUN))
 need(d['head_sha']==COMPILE_COMMIT and d['conclusion']=='success' and d['run_attempt']==1,'PRIOR RUN')
 a=api_json('/actions/artifacts/'+str(PRIOR_ARTIFACT));need(a['digest']=='sha256:'+PRIOR_SHA and a['workflow_run']['id']==COMPILE_RUN and not a['expired'],'PRIOR ARTIFACT')
 b=api('/actions/artifacts/'+str(PRIOR_ARTIFACT)+'/zip');need(sha(b)==PRIOR_SHA,'PRIOR ZIP')
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  need(set(z.namelist())=={'COMPILE319.json','OVERLAY319.json','STATUS314.json'},'PRIOR MEMBERS')
  c,s=(json.loads(z.read(n)) for n in ('COMPILE319.json','STATUS314.json'))
  need(s['run_id']==str(COMPILE_RUN) and s['commit']==COMPILE_COMMIT and s['status']==c['status']==earlier()['status'],'PRIOR RECEIPT')
  need(c['changed_files']['scratch/hcraf-runtime121.cc']==COMPILE_SOURCE and c['candidate_elf_sha256']==PRIOR_ELF and c['native_invocations']==0 and c['official_dataset_rows']==0 and c['G3_accepted'] is False,'PRIOR LOCK')
 print('VERIFIED EXACT PRIOR NATIVE BUILD RECEIPT')
def restore(blob,dest):
 need(sha(blob)==SOURCE_SHA,'SOURCE ARCHIVE PIN')
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  parent=z.read('parents/HCRAF_v05352_Train84_Static_Preparation_and_Locked_Preflight.zip');need(sha(parent)==PARENT_SHA,'PARENT PIN')
 with zipfile.ZipFile(io.BytesIO(parent)) as z:registry=z.read('evidence/HCRAF_Stage1AA_Campaign_224_Planned_Runs.csv')
 need(sha(registry)==REG_SHA,'REGISTRY PIN')
 # Verbatim ordering and lock schema from v317.
 locks=dict(G3_accepted=False,F3_ready=False,GO_FREEZE=False,official_dataset_rows=0,official_label_release_authorized=False,training_ready=False,NSGAIII_authorized=False,heldout_release_authorized=False,Congestion=None,FutureCongestion=None)
 a=list(csv.DictReader(io.StringIO(registry.decode()),strict=True));need(len(a)==224,'REGISTRY COUNT')
 groups=collections.defaultdict(list)
 for i,x in enumerate(a,1):
  if x['split']=='train':groups[(x['topology_id'],x['seed'],x['rng_run'])].append((i,x))
 draft=[]
 for k,rr in groups.items():
  need(len(rr)==7 and {x['regime_id'] for _,x in rr}=={f'C{i}' for i in range(7)},'full block')
  for i,x in rr:
   draft.append({'original_registry_ordinal':i,'plan_id':x['plan_id'],'topology_id':x['topology_id'],'regime_id':x['regime_id'],'split':'train','seed':int(x['seed']),'rng_run':int(x['rng_run']),'selection_policy':x['selection_policy'],'block_index':list(groups).index(k)+1,'locked_schedule_sha256':None,'locked_background_sha256':None,'locked_topology_config_sha256':None,'native_argv':None,'execution_authorized':False,'status':'BLOCKED_DRAFT_INPUTS_AND_PROSPECTIVE_AUTHORIZATION_REQUIRED'})
 dest.mkdir(mode=0o700)
 with tempfile.TemporaryDirectory() as td:
  t=pathlib.Path(td);(t/'archive.zip').write_bytes(blob)
  prior=json.dumps({'registry_sha256':REG_SHA,'total_registry_rows':224,'train_blocks':12,'rows':draft,'execution_authorized':False,**locks},indent=2).encode()
  (t/'prior.json').write_bytes(prior)
  subprocess.run([sys.executable,'-B',str(R/'verify318.py'),'--archive',str(t/'archive.zip'),'--prior-draft',str(t/'prior.json'),'--private-out',str(dest/'bound'),'--out',str(t/'checks')],check=True)
  d=(dest/'bound/TRAIN84_INPUT_BOUND_DRAFT318.json').read_bytes()
  plan=build(d,prior,dest/'bound/inputs');p=canon(plan);need(sha(p)==PLAN_SHA,'EXACT PLAN PIN')
  need([r['native_table_row'] for r in plan['blocks'][0]['rows']]==[1,5,9,13,17,21,25],'FIRST BLOCK ORDINALS')
  (dest/'plan.json').write_bytes(p)
 print('84 PINNED TRAIN SLOTS; SEVEN FIRST BLOCK; NO RUN')
def verify_inputs(dest):
 p=(dest/'plan.json').read_bytes();need(sha(p)==PLAN_SHA,'PLAN PIN')
 rows=json.loads(p)['blocks'][0]['rows'];d=(dest/'bound/TRAIN84_INPUT_BOUND_DRAFT318.json').read_bytes()
 from plan320 import DRAFT_SHA
 need(sha(d)==DRAFT_SHA,'CONFIG PLAN PIN')
 conf={c['plan_id']:c['static_config'] for c in json.loads(d)['rows']}
 inputs={}
 for c in rows:
  for k in ('schedule','background'):
   n=c[k+'_file'];h=c[k+'_sha256'];need(sha((dest/'bound/inputs'/n).read_bytes())==h,'INPUT PIN');inputs[n]=h
 return rows,inputs,conf
if __name__=='__main__':
 if sys.argv[1]=='restore':
  blob=subprocess.check_output(['git','show',ARCHIVE_COMMIT+':'+ARCHIVE])
  restore(blob,R/'TRAIN84_LOCKED_INPUTS')
 elif sys.argv[1]=='prior':verify_prior()
 else:raise ValueError('ACTION')
