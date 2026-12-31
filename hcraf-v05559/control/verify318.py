"""Rebind exact historical *draft* inputs from an already published pinned archive.
No native simulator admission or raw dataset collection. Output only aggregate.
"""
import argparse,collections,copy,csv,hashlib,io,json,pathlib,re,subprocess,tempfile,zipfile
SOURCE_SHA='cba1ce6e47580f2d11b66ccef1f28f26c1d45f734493a23d6dd87a34d1a87f20'
PARENT_SHA='02321c97d545a1b0cf2cf22dbe056d1cf420b3f5af380e0c92c14497a1cf3960'
REG_SHA='b38a26435aca77248462aa9099735b8cbe995bcbc773982d764ad4eee32d4f29'
DRAFT_SHA='c89007470479d7b486bdd3aa6f75ba05973ef4a467477bacba268da80bcde5af'
LIFE_SHA='af7adc78ac2e8f75c6f5b653f5e861df36226063ede494c96db58e5436961bf9'
FALSE_FLAGS={'execution_authorized':False,'freeze_approved':False,'scientific_acceptance':False,'native_scale_admission_ready':False,'native_train_runtime_verified':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'NSGAIII_authorized':False,'heldout_release_authorized':False,'official_label_release_authorized':False,'Congestion':None,'FutureCongestion':None,'official_dataset_rows':0}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def read(z,n,h=None):
 i=z.getinfo(n);need(not i.is_dir() and i.file_size<=8000000,'MEMBER_SIZE')
 b=z.read(i);need(h is None or sha(b)==h,'MEMBER_DIGEST')
 return b
def strict_zip(blob):
 z=zipfile.ZipFile(io.BytesIO(blob));n=z.namelist()
 need(len(n)==len(set(n)),'DUPLICATE_MEMBER');return z
def records(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def check_schedule(b):
 r=records(b);need(len(r)==126,'SCHEDULE_COUNT')
 for i,x in enumerate(r):
  need(set(x)=={'decision_index','decision_ns','cost_slot0','cost_slot1','cost_slot2'},'SCHEDULE_SCHEMA')
  t=int(x['decision_ns']);need(int(x['decision_index'])==i and abs(t-(2000000000+125000000*i))<=10000000 and sorted(int(x['cost_slot'+str(j)]) for j in range(3))==[10,20,30],'SCHEDULE_CONTENT')
 need(all(int(a['decision_ns'])<int(b['decision_ns']) for a,b in zip(r,r[1:])),'SCHEDULE_ORDER')
 return len(r)
def check_bg(b,rate):
 r=records(b);target=[]
 for pulse in range(18):
  k=0
  while k*9600000000000//rate<500000000:
   target.append({'time_ns':str(1000000000+pulse*1000000000+k*9600000000000//rate),'wire_bytes':'1200'});k+=1
 need(r==target,'BACKGROUND_CONTENT');return len(r)
def argv(c):
 return ['--'+k+'='+str(v) for k,v in sorted({'arm':c['regime'],'backgroundFile':'inputs/'+c['background_file'],'delay':c['extra_propagation_ms'],'errorStream':c['streams']['phy_error'],'loss':c['error_ppm'],'output':'evidence/train-draft/'+c['plan_id'],'rate':c['background_bps'],'run':c['rng_run'],'schedule':'inputs/'+c['schedule_file'],'site':c['site'],'streamBase':c['streams']['future_reserved_unused'],'target':c['target_slot'],'topology':c['topology'],'trafficStream':c['streams']['traffic_reserved_unused']}.items())]
def header_cases(b):
 out={}
 for line in b.decode().splitlines():
  if not line.startswith(' {"'):continue
  # Exact historical C++ literal table: 3 strings, 6 unsigned, 4 streams, 2 strings.
  xs=next(csv.reader(io.StringIO(line.strip().removesuffix(",")[1:-1]),strict=True))
  need(len(xs)==15,'HEADER_ROW');k=xs[0];need(k not in out,'HEADER_DUPLICATE')
  out[k]=xs
 return out
def case_header(c):
 return [c['plan_id'],c['topology'],c['regime'],str(c['rng_run']),str(c['target_slot']),str(int(c['site']=='producer_return')),str(c['background_bps']),str(c['error_ppm']),str(c['extra_propagation_ms']),*(str(c['streams'][x]) for x in ('selection','phy_error','traffic_reserved_unused','future_reserved_unused')),c['schedule_file'],c['background_file']]
def scope(c):
 need(c['split']=='train' and c['native_verified'] is c['execution_authorized'] is c['freeze_approved'] is False and c['status']=='DRAFT_ONLY','HISTORICAL_LOCK')
def binding(registry,plan,maps,header,files):
 rr=records(registry)
 need(len(rr)==224 and len({r['plan_id'] for r in rr})==224 and collections.Counter(r['split'] for r in rr)=={'train':84,'validation':42,'test_id':42,'test_ood':56},'REGISTRY_SCOPE')
 need(all(r['execution_status']=='NOT_RUN' and not r['observed_episode_count'] and not r['observed_label_count'] for r in rr),'REGISTRY_OUTCOME')
 splits=collections.defaultdict(set)
 for r in rr:splits[r['split']].add(r['rng_run'])
 need(all(not(a&b) for i,a in enumerate(splits.values()) for b in list(splits.values())[i+1:]),'SPLIT_OVERLAP')
 train={r['plan_id']:r for r in rr if r['split']=='train'}
 need(len(plan)==84 and set(c['plan_id'] for c in plan)==set(train)==set(header),'EXACT_PLAN_SET')
 blocks=collections.defaultdict(list);streams=set();schedules=set();out=[];geometry={}
 for c in plan:
  scope(c);r=train[c['plan_id']]
  need((c['topology'],c['regime'],str(c['rng_seed']),str(c['rng_run']))==(r['topology_id'],r['regime_id'],r['seed'],r['rng_run']),'REGISTRY_BINDING')
  need(case_header(c)==header[c['plan_id']],'NATIVE_TABLE_BINDING')
  need(c['decision_count']==126 and c['candidate_count_expected']==378 and c['duration_ns']==20000000000,'LIFECYCLE_COUNT')
  need(c['schedule_sha256']==sha(files[c['schedule_file']]) and c['background_sha256']==sha(files[c['background_file']]),'INPUT_HASH')
  top=c['topology'];m=maps[top];paths=[f['path'] for _,f in sorted(m['route_map']['faces'].items())];links=m['links'];p=paths[c['target_slot']]
  need(p==c['target_path'] and len(paths)==3 and len({a[1] for a in paths})==3,'PATH_BINDING')
  rev=c['site']=='producer_return';need(rev==(c['regime'] in ('C2','C4')),'DIRECTION_REGIME')
  direc=[p[-1],p[-2]] if rev else p[:2];need(direc==c['target_direction'],'DIRECTION')
  dev=[]
  for a,b in links:
   for u,v in ((a,b),(b,a)):
    dev.append({'sender':u,'receiver':v,'capacity_packets':32,'rate_bps':12000000 if [u,v]==direc else 50000000,'delay_ns':2000000+c['extra_propagation_ms']*1000000 if {u,v}==set(direc) else 2000000,'loss_ppm_at_receiver':c['error_ppm'] if [u,v]==direc else 0,'native_face_id':None,'native_queue_id':None})
  need(dev==c['devices_expected'],'STATIC_DEVICE_BINDING')
  g={'nodes':m['node_count'],'links':links,'branches':paths,'mesh_excluded':m['extra_mesh_edges_not_in_paths'],'native_verified':False}
  geometry.setdefault(top,g);need(geometry[top]==g,'GEOMETRY_DRIFT')
  conf={k:c[k] for k in ('topology','regime','target_slot','target_path','target_direction','site','background_bps','error_ppm','extra_propagation_ms','duration_ns','devices_expected','streams','decision_count','candidate_count_expected','window_ns','threshold_numerator','threshold_denominator')}
  conf['topology_geometry']=g;conf['native_verified']=False
  blocks[(top,c['rng_run'])].append(c)
  out.append({'plan_id':c['plan_id'],'topology':top,'regime':c['regime'],'rng_seed':c['rng_seed'],'rng_run':c['rng_run'],'split':'train','locked_draft_schedule_sha256':c['schedule_sha256'],'locked_draft_background_sha256':c['background_sha256'],'locked_draft_topology_config_sha256':sha(canon(conf)),'static_config':conf,'schedule_file':c['schedule_file'],'background_file':c['background_file'],'native_argv_proposed_for_review_only':argv(c),'native_argv':None,'execution_authorized':False,'scientific_freeze_approved':False})
 need(len(blocks)==12,'BLOCKS')
 for rows in blocks.values():
  need(len(rows)==7 and {c['regime'] for c in rows}=={f'C{i}' for i in range(7)},'BLOCK_COVERAGE')
  c=rows[0];need(all(x['schedule_sha256']==c['schedule_sha256'] and x['streams']==c['streams'] and x['target_slot']==c['target_slot'] for x in rows),'BLOCK_PAIR_BINDING')
  vals=set(c['streams'].values());need(len(vals)==4 and not streams&vals,'STREAM_COLLISION');streams.update(vals);schedules.add(c['schedule_sha256'])
 need(len(schedules)==12 and len(streams)==48 and len(geometry)==3,'INDEPENDENT_SCHEDULE_STREAM_SCOPE')
 return out
def main():
 cli=argparse.ArgumentParser();cli.add_argument('--archive',type=pathlib.Path,required=True);cli.add_argument('--out',type=pathlib.Path,required=True);cli.add_argument('--prior-draft',type=pathlib.Path);cli.add_argument('--private-out',type=pathlib.Path);v=cli.parse_args()
 code=pathlib.Path(__file__).parent
 need(sha((code/'lifecycle318.hpp').read_bytes())==LIFE_SHA,'LIFECYCLE_PIN')
 b=v.archive.read_bytes();need(sha(b)==SOURCE_SHA,'PUBLIC_ARCHIVE_PIN')
 with strict_zip(b) as s:
  m=json.loads(read(s,'MANIFEST153.json'))['files']
  parent=read(s,'parents/HCRAF_v05352_Train84_Static_Preparation_and_Locked_Preflight.zip',PARENT_SHA)
  with strict_zip(parent) as z:
   pm=json.loads(read(z,'SHA256_MANIFEST152.json'));lock=json.loads(read(z,'output/INPUT_LOCK152.json',pm['output/INPUT_LOCK152.json']))
   need(lock['execution_authorized'] is False and lock['registry_sha256']==REG_SHA and lock['train_draft_sha256']==DRAFT_SHA,'LOCK')
   registry=read(z,'evidence/HCRAF_Stage1AA_Campaign_224_Planned_Runs.csv',REG_SHA)
   plan=json.loads(read(z,'output/TRAIN84_DRAFT.json',DRAFT_SHA));maps=json.loads(read(z,'evidence/STATIC_ROUTE_MAPS.json',pm['evidence/STATIC_ROUTE_MAPS.json']))
   files={n:read(z,'inputs/'+n,h) for n,h in lock['files'].items()}
   need(len(files)==16 and all(read(s,'inputs/'+n,m['inputs/'+n])==x for n,x in files.items()),'CROSS_VERSION_INPUTS')
   sch={n:check_schedule(x) for n,x in files.items() if n.endswith('_decisions.csv')}
   bg={n:check_bg(x,int(n.removeprefix('background_').removesuffix('bps.csv'))) for n,x in files.items() if n.startswith('background_')}
   need(len(sch)==12 and len(bg)==4,'INPUT_INVENTORY')
  h={n:read(s,'native/'+n,m['native/'+n]) for n in ('train153.hpp','train_input152.hpp')}
  header=header_cases(h['train153.hpp'])
  rows=binding(registry,plan,maps,header,files)
  if v.prior_draft:
   prev=json.loads(v.prior_draft.read_bytes())
   before={r['plan_id']:(r['topology_id'],r['regime_id'],r['seed'],r['rng_run'],r['split']) for r in prev['rows']}
   need(prev['registry_sha256']==REG_SHA and before=={r['plan_id']:(r['topology'],r['regime'],r['rng_seed'],r['rng_run'],r['split']) for r in rows},'V317_EXACT_TRAIN_MATCH')
  neg=0
  for key,val in [('execution_authorized',True),('freeze_approved',True),('native_verified',True),('split','validation'),('schedule_sha256','0'*64),('target_slot',99),('rng_run',0),('background_sha256','0'*64)]:
   bad=copy.deepcopy(plan);bad[0][key]=val
   try:binding(registry,bad,maps,header,files)
   except (ValueError,IndexError):neg+=1
   else:raise ValueError('NEGATIVE_ACCEPTED')
  with tempfile.TemporaryDirectory() as t:
   temp=pathlib.Path(t);(temp/'inputs').mkdir()
   for n,x in files.items():(temp/'inputs'/n).write_bytes(x)
   for n,x in h.items():(temp/n).write_bytes(x)
   binary=temp/'preflight'
   compile_result=subprocess.run(['g++','-std=c++14','-Wall','-Wextra','-Werror','-O2','-I'+str(temp),str(code/'test318.cpp'),'-o',str(binary)],capture_output=True,timeout=60)
   need(compile_result.returncode==0,'CPP_COMPILE_FAILED')
   r=subprocess.run([str(binary),str(temp/'inputs')],capture_output=True,text=True,timeout=45)
   need(r.returncode==0,'CPP_PREFLIGHT_FAILED')
   counters=list(map(int,r.stdout.split()))
   need(counters==[84,10584,sum(bg[c['background_file']] for c in plan),1512],'CPP_COUNTS')
  if v.private_out:
   v.private_out.mkdir(parents=True,exist_ok=True)
   (v.private_out/'TRAIN84_INPUT_BOUND_DRAFT318.json').write_bytes(canon({'version':'0.55.16','registry_sha256':REG_SHA,'historical_draft_sha256':DRAFT_SHA,'rows':rows,**FALSE_FLAGS}))
   (v.private_out/'INPUT_LOCK318.json').write_bytes(canon({'files':{n:sha(b) for n,b in files.items()},'registry_sha256':REG_SHA,'historical_draft_sha256':DRAFT_SHA,**FALSE_FLAGS}))
   (v.private_out/'inputs').mkdir(exist_ok=True)
   for n,x in files.items():(v.private_out/'inputs'/n).write_bytes(x)
   for n,x in h.items():(v.private_out/n).write_bytes(x)
  summary={'version':'0.55.16','status':'PASS_EXACT_HISTORICAL_DRAFT_INPUT_BINDINGS_AND_CPP_PREFLIGHT_ONLY','historical_train_archive_sha256':SOURCE_SHA,'parent_draft_archive_sha256':PARENT_SHA,'planned_train_rows':84,'input_bound_draft_rows':84,'officially_frozen_production_rows':0,'paired_blocks':12,'distinct_schedule_files':12,'background_files':4,'exact_historical_input_files':16,'static_topologies':3,'regimes':7,'reserved_explicit_streams':48,'planned_research_sends':10584,'planned_candidate_rows_if_three_eligible':31752,'planned_background_sends':counters[2],'cpp_preflight_case_checks':84,'cpp_host_independent_lifecycle_replays':84,'cpp_negative_checks':counters[3],'python_negative_checks':neg,'native_invocations':0,'native_train_harness_compiled':False,'heldout_outcomes_read':0,'heldout_plan_rows_exported':0,**FALSE_FLAGS}
  v.out.mkdir(parents=True,exist_ok=True);(v.out/'STATUS318.json').write_bytes(canon(summary));print('PASS: 84 draft input bindings; 84 C++ lifecycle preflights; no simulator')
if __name__=='__main__':main()
