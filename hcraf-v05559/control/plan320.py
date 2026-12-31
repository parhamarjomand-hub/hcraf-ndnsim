"""Private prospective Train84 plan. No simulator, no approvals, no permit mint."""
import argparse,collections,copy,hashlib,json,pathlib,re,statistics,zipfile
DRAFT_SHA='051363beba14c5936fa01043f105903329bed6fd047f6f66cd455207d1c9c99f'
PRIOR_DRAFT_SHA='358c4292114bfa52a142d934c8ee412c03304566d61eba4377716f974d0cdb99'
REGISTRY_SHA='b38a26435aca77248462aa9099735b8cbe995bcbc773982d764ad4eee32d4f29'
COMPILE_RUN=52275967495
COMPILE_COMMIT='406dbe6025f372e4af35c918b84641a52a60f6c9'
COMPILE_SOURCE='e89c3645900763844bc4308be93fc0ca3a49421e104d26f5356a68bb19d350d2'
CERT_SHA='492af1b4d61a5c0b77144fa1d91f9082ada7f9e34d5532d7cf235d559a5eba4c'
LOCKS={'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'NSGAIII_authorized':False,'heldout_release_authorized':False,'official_label_release_authorized':False,'scientific_acceptance':False,'official_dataset_rows':0,'Congestion':None,'FutureCongestion':None}
DENIED={'execution_authorized':False,'freeze_approved':False,'native_scale_admission_ready':False,'native_train_runtime_verified':False}
SCOPE='TRAIN84_FIRST_BALANCED_BLOCK_RAW_ONLY_QUARANTINE_PROPOSED'
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def exact(x,y):
 if type(x) is not type(y):return False
 if isinstance(y,dict):return x.keys()==y.keys() and all(exact(x[k],v) for k,v in y.items())
 if isinstance(y,list):return len(x)==len(y) and all(exact(a,b) for a,b in zip(x,y))
 return x==y
def h(x):return type(x) is str and re.fullmatch('[a-f0-9]{64}',x) is not None
def check_locks(d,expected):
 need(all(k in d and exact(d[k],v) for k,v in expected.items()),'SCIENTIFIC_AND_EXECUTION_LOCKS')
def build(draft,prior,inputs):
 need(sha(draft)==DRAFT_SHA and sha(prior)==PRIOR_DRAFT_SHA,'PINNED_DRAFT_INPUTS')
 d=json.loads(draft);old=json.loads(prior);check_locks(d,{**LOCKS,**DENIED});need(d['registry_sha256']==old['registry_sha256']==REGISTRY_SHA,'REGISTRY')
 mapping={r['plan_id']:r for r in d['rows']};native_ord={r['plan_id']:i for i,r in enumerate(d['rows'],1)};need(len(mapping)==len(d['rows'])==84,'PLAN_COUNT')
 locks=collections.defaultdict(list);files={}
 for r in old['rows']:
  c=mapping[r['plan_id']]
  need((r['topology_id'],r['regime_id'],r['seed'],r['rng_run'],r['split'])==(c['topology'],c['regime'],c['rng_seed'],c['rng_run'],c['split']) and c['split']=='train','REGISTRY_ROW_MATCH')
  need(c['execution_authorized'] is c['scientific_freeze_approved'] is False and c['native_argv'] is None,'NO_EXECUTION')
  need(sha(canon(c['static_config']))==c['locked_draft_topology_config_sha256'],'CONFIG_DIGEST')
  for key in ('schedule','background'):
   n=c[key+'_file'];need(pathlib.PurePosixPath(n).name==n and n.endswith('.csv'),'PATH')
   p=inputs/n;need(p.is_file() and not p.is_symlink(),'FILE_TYPE')
   dig=sha(p.read_bytes());need(dig==c['locked_draft_'+key+'_sha256'],'INPUT_HASH');files[n]=dig
  locks[r['block_index']].append(c)
 need(set(locks)==set(range(1,13)) and len(files)==16,'BLOCKS_AND_FILES')
 output=[];seen=set()
 for block,rs in sorted(locks.items()):
  rs=sorted(rs,key=lambda c:c['regime']);need([r['regime'] for r in rs]==['C'+str(i) for i in range(7)],'BALANCED_BLOCK')
  need(len({(r['topology'],r['rng_seed'],r['rng_run'],r['locked_draft_schedule_sha256']) for r in rs})==1,'PAIRING')
  rows=[]
  for c in rs:
   need(c['plan_id'] not in seen,'DUPLICATE');seen.add(c['plan_id'])
   rows.append({'sequence':len(seen),'native_table_row':native_ord[c['plan_id']],'block':block,'plan_id':c['plan_id'],'split':'train','topology':c['topology'],'rng_seed':c['rng_seed'],'rng_run':c['rng_run'],'regime':c['regime'],'schedule_file':c['schedule_file'],'background_file':c['background_file'],'schedule_sha256':c['locked_draft_schedule_sha256'],'background_sha256':c['locked_draft_background_sha256'],'static_config_sha256':c['locked_draft_topology_config_sha256'],'argv_review_only':c['native_argv_proposed_for_review_only'],'native_argv':None,'phase':'QUARANTINED_RAW_NOT_TRAINING','execution_authorized':False})
  output.append({'block':block,'rows':rows,'block_sha256':sha(canon(rows))})
 need(len(seen)==84 and {r['native_table_row'] for b in output for r in b['rows']}==set(range(1,85)),'COMPLETE_NATIVE_TABLE_ORDINALS')
 # After first block, 2+3+3+3 whole blocks remain (77 cases). Never repeat block 1.
 # Each continuation needs a new exact review; no automatic continuation.
 batches=[{'batch':i+1,'blocks':b,'planned_cases':7*len(b),'execution_authorized':False} for i,b in enumerate(([2,3],[4,5,6],[7,8,9],[10,11,12]))]
 need([x for b in batches for x in b['blocks']]==list(range(2,13)) and sum(b['planned_cases'] for b in batches)==77,'CONTINUATION_NO_DUPLICATES')
 return {'version':'0.55.18-draft','scope':SCOPE,'registry_sha256':REGISTRY_SHA,'v318_plan_sha256':DRAFT_SHA,'source_compile_run_id':COMPILE_RUN,'source_compile_commit':COMPILE_COMMIT,'source_compile_candidate_sha256':COMPILE_SOURCE,'source_compile_result_verified':False,'schedule_and_background_files':files,'blocks':output,'proposed_batches_after_first_block_review':batches,'first_reviewable_block':1,'first_reviewable_cases':7,'max_minutes_proposed':90,'case_timeout_seconds_proposed':120,'no_retry':True,'stop_on_first_failure':True,'future_train_permit_implemented':False,**LOCKS,**DENIED}
def validate(p,expected):
 need(exact(p,expected),'PLAN_BINDING')
 # No runtime controls in this file can convert request into authorization.
 check_locks(p,{**LOCKS,**DENIED})
 return p
def verify_prefix(events,plan):
 """Off-host journal specification. Never resume/authorize on evidence."""
 need(type(events) is list,'JOURNAL')
 rows=plan['blocks'][0]['rows'];pos=0;pending=False;stopped=False
 for e in events:
  need(type(e) is dict and not stopped and pos<len(rows),'NO_RETRY_OR_AUTOMATIC_CONTINUATION')
  kind=e.get('kind');r=rows[pos]
  need(type(e.get('sequence')) is int and e['sequence']==r['sequence'] and e.get('plan_id')==r['plan_id'],'EXACT_ORDER')
  if kind=='INTENT':
   need(set(e)=={'kind','sequence','plan_id'} and not pending,'DUPLICATE_INTENT');pending=True
  elif kind=='VERIFIED_RAW':
   need(set(e)=={'kind','sequence','plan_id','capture_sha256','abi_sha256','receipt_sha256'} and pending and all(h(e[k]) for k in ('capture_sha256','abi_sha256','receipt_sha256')),'VERIFIED_EVIDENCE');pending=False;pos+=1
  elif kind=='STOP':
   need(set(e)=={'kind','sequence','plan_id','reason'} and pending and type(e['reason']) is str and bool(e['reason']),'STOP');stopped=True
  else:raise ValueError('UNKNOWN_JOURNAL_EVENT')
 return {'completed_cases':pos,'pending_case':pending,'stopped':stopped,'all_seven_verified_claims':pos==7,'runtime_authorized':False,'relaunch_allowed':False,'next_block_authorized':False}
def main():
 ap=argparse.ArgumentParser()
 for k in ('draft','prior','inputs','output'):ap.add_argument('--'+k,type=pathlib.Path,required=True)
 v=ap.parse_args();d=build(v.draft.read_bytes(),v.prior.read_bytes(),v.inputs);validate(d,d);v.output.write_bytes(canon(d));print('84 exact planned places, 12 complete blocks, 7 reviewable, 0 authorized')
if __name__=='__main__':main()
