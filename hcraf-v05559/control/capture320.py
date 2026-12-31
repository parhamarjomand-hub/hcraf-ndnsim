"""Partial, non-admitting Train raw structural checker. No fabricated outcomes.
Must be called only after independent host containment, artifact authenticity,
exact input and ABI checks; PASS here alone proves no runtime/scientific validity.
"""
import csv,io,re,pathlib
from plan320 import need,sha,canon
def rows(data,head):
 r=list(csv.reader(io.StringIO(data.decode('utf-8'),newline=''),strict=True))
 need(r and r[0]==head and all(len(x)==len(head) for x in r[1:]),'CSV_SCHEMA');return r[1:]
def uint(x):
 need(re.fullmatch(r'0|[1-9][0-9]*',x) is not None,'UINT');return int(x)
def check_structure(raw,row,config,input_dir):
 need(row['split']=='train' and row['phase']=='QUARANTINED_RAW_NOT_TRAINING' and row['native_argv'] is None and row['execution_authorized'] is False,'DRAFT_SCOPE')
 need(sha(canon(config))==row['static_config_sha256'],'CONFIG_DIGEST')
 def input_file(kind,hdr):
  n=row[kind+'_file'];p=input_dir/n;need(pathlib.PurePosixPath(n).name==n and p.is_file() and not p.is_symlink(),'INPUT_PATH');b=p.read_bytes()
  need(sha(b)==row[kind+'_sha256'],'INPUT_HASH');return rows(b,hdr)
 sched=input_file('schedule',['decision_index','decision_ns','cost_slot0','cost_slot1','cost_slot2'])
 bg=input_file('background',['time_ns','wire_bytes'])
 probe=rows(raw['probe.csv'],['event','time_ns','name']);need(all(x[0] in ('SEND','DATA','NACK') for x in probe),'PROBE_EVENTS')
 sends=[x for x in probe if x[0]=='SEND']
 need(len(sched)==126 and sends==[['SEND',x[1],'/hcraf/pilot/'+x[0]] for x in sched],'RESEARCH_SENDS')
 actual=rows(raw['background.csv'],['time_ns','uid','accepted'])
 need([x[0] for x in actual]==[x[0] for x in bg] and all(x[2] in ('0','1') and uint(x[1])>=0 for x in actual) and len({x[1] for x in actual})==len(actual),'BACKGROUND_SENDS')
 term=rows(raw['complete.csv'],['global_seq','time_ns','status'])
 need(len(term)==1 and term[0][1:]==['20000000000','TRAIN366_KNOWN_CHECKS_RETURNED'],'TRAIN_TERMINAL')
 seq=uint(term[0][0]);need(seq>0,'SEQ')
 # Native ordinal is NOT chronological block sequence.
 line=f'V366_TRAIN_NATIVE_TERMINAL\tKNOWN_CHECKS_RETURNED\t{row["native_table_row"]}\t{seq}\t20000000000'.encode()
 marks=[x for x in raw['stderr.log'].splitlines() if x.startswith((b'V366_TRAIN_NATIVE_TERMINAL',b'V313_NATIVE_TERMINAL',b'V232_NATIVE_TERMINAL'))]
 need(marks==[line],'DISTINCT_NATIVE_TERMINAL')
 epoch=rows(raw['epoch_marks.csv'],['global_seq','time_ns','phase'])
 need(len(epoch)==2 and [x[1:] for x in epoch]==[['900000000','BEGIN'],['20000000000','END']] and uint(epoch[0][0])<uint(epoch[1][0])<seq,'BOUNDARIES')
 dev=rows(raw['devices.csv'],['queue','sender','receiver','rate_bps','delay_ns','capacity','face'])
 qset={uint(x[0]) for x in dev};need(len(qset)==len(dev) and len({(x[1],x[2]) for x in dev})==len(dev),'DEVICES')
 actual_dev={(uint(x[1]),uint(x[2])):(uint(x[3]),uint(x[4]),uint(x[5])) for x in dev}
 expected={(x['sender'],x['receiver']):(x['rate_bps'],x['delay_ns'],x['capacity_packets']) for x in config['devices_expected']}
 need(actual_dev==expected,'STATIC_EXPECTED_DEVICE_SET')
 for fn,head,tail in [('queue_a.csv',['queue','time_ns','event','uid','bytes','packets','wait_ns'],[3,4,5,6]),('queue_b.csv',['queue','time_ns','event','old','new','uid'],[3,4,5])]:
  data=rows(raw[fn],head);fin=[x for x in data if x[2]=='FINAL']
  need(len(fin)==len(qset) and {uint(x[0]) for x in fin}==qset,'FINAL_SET')
  need(all(x[1]=='20000000000' and all(x[i]=='0' for i in tail) for x in fin),'FINAL_DRAIN')
  last={}
  for x in data:
   q=uint(x[0]);need(q in qset,'QUEUE_ID')
   if q in last:need(last[q][2]!='FINAL' and uint(x[1])>=uint(last[q][1]),'QUEUE_ORDER')
   last[q]=x
  need(set(last)==qset and all(x[2]=='FINAL' for x in last.values()),'FINAL_LAST')
 return {'status':'PASS_PARTIAL_RAW_STRUCTURE_ONLY','research_sends':len(sends),'background_sends':len(actual),'directed_devices':len(dev),'distinct_native_row_bound':True,'raw_authenticity_verified':False,'containment_verified':False,'route_continuity_verified':False,'mutation_fence_verified':False,'full_queue_reconciliation_verified':False,'official_dataset_rows':0,'Congestion':None,'FutureCongestion':None,'G3_accepted':False,'F3_ready':False,'training_ready':False}
