"""Exact reused CSV/boundary checks; no scientific verdict."""
import csv,io,re
from authorization340 import need
def cv(raw,tail=False):
    r=csv.DictReader(io.StringIO(raw.decode('utf-8','strict'),newline=''))
    need(r.fieldnames and len(set(r.fieldnames))==len(r.fieldnames),'csv headers')
    a=list(r)
    for x in a:
        extra=x.pop(None,[])
        need((not extra or tail and r.fieldnames[-1]=='face_cost_ptr_state...' and all(re.fullmatch(r'\d+:\d+:\d+:[01]',v) for v in extra)) and all(v is not None for v in x.values()),'csv fields')
    return a
def boundary(raw,row):
    s=raw['stderr.log'].decode('utf-8','strict').splitlines()
    need(not any(l.startswith(('V291_FAULT\t','V358_FAULT_ARM')) for l in s),'diagnostic fault in Warmup')
    marks=cv(raw['epoch_marks.csv'])
    need(len(marks)==1 and marks[0]['time_ns']=='900000000' and marks[0]['phase']=='WARMUP_END','900ms mark')
    need([l for l in s if l.startswith('V168_BOUNDARY\t')]==['V168_BOUNDARY\t'+k for k in ('PRECHECK_BEGIN','PRECHECK_RETURN','SNAPSHOT_BEGIN','SNAPSHOT_RETURN')],'boundary callbacks')
    term=[l.split('\t') for l in s if l.startswith('V232_NATIVE_TERMINAL\t')]
    need(len(term)==1 and len(term[0])==5 and term[0][1]=='KNOWN_CHECKS_RETURNED' and term[0][2]==str(row['sequence']) and term[0][-1]=='900000000','terminal row/time')
    need(raw['complete.csv']==f'global_seq,time_ns,status\n{term[0][3]},900000000,WARMUP_KNOWN_CHECKS_RETURNED\n'.encode(),'completion bind')
    zero=['background.csv','features.csv','rng.csv','probe.csv','producer.csv','selection147.csv']
    need(all(not raw[n] or not cv(raw[n]) for n in zero),'unexpected research/background records')
    n={'T01':5,'T02':8,'T03':10}[row['topology']]
    study=[k for k in raw if re.fullmatch(r'node_\d+_events\.jsonl(?:\.(?:decisions|collection|states)\.jsonl)?',k)]
    need(len(study)==4*n and all(raw[k]==b'' for k in study),'study record inventory')
    return {'known_boundary_ns':900000000,'no_research_background_csv_rows':True,'full_cleanup_verified':False}
