from pathlib import Path
import json,subprocess,sys,stat
from plan_pin367 import PLAN_SHA
from plan320 import DRAFT_SHA,sha,need,canon
from prepare320 import restore,ARCHIVE_COMMIT,ARCHIVE
def prepare(repo,dest):
 blob=subprocess.check_output(['git','-c','safe.directory='+str(repo.resolve()),'show',ARCHIVE_COMMIT+':'+ARCHIVE],cwd=repo)
 restore(blob,dest)
 return verify(dest)
def verify(dest):
 b=(dest/'plan.json').read_bytes();need(sha(b)==PLAN_SHA,'campaign pin')
 p=json.loads(b);need(len(p['blocks'])==12 and [b['block'] for b in p['blocks']]==list(range(1,13)),'frozen blocks')
 rows=[r for block in p['blocks'] for r in block['rows']]
 need(len(rows)==84 and [r['sequence'] for r in rows]==list(range(1,85)) and {r['native_table_row'] for r in rows}==set(range(1,85)) and len({r['plan_id'] for r in rows})==84,'exact 84 cases')
 d=(dest/'bound/TRAIN84_INPUT_BOUND_DRAFT318.json').read_bytes();need(sha(d)==DRAFT_SHA,'config pin')
 configs={c['plan_id']:c['static_config'] for c in json.loads(d)['rows']}
 fs={}
 for r in rows:
  need(r['split']=='train' and r['native_argv'] is None and r['execution_authorized'] is False and r['phase']=='QUARANTINED_RAW_NOT_TRAINING' and sha(canon(configs[r['plan_id']]))==r['static_config_sha256'],'frozen case scope')
  for kind in ('schedule','background'):
   n=r[kind+'_file'];h=r[kind+'_sha256'];f=dest/'bound/inputs'/n
   need(Path(n).name==n and f.is_file() and not f.is_symlink() and sha(f.read_bytes())==h,'input pin')
   need(n not in fs or fs[n]==h,'input collision');fs[n]=h
 need(len(fs)==16 and set(configs)=={r['plan_id'] for r in rows},'campaign inventory')
 return rows,fs,configs
