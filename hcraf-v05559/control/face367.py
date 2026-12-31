"""Exact observed physical Face generation replay at each active cut; not G3 opinion."""
from active_queue366 import need,ints,rows
import bisect
def verify(raw,mutation):
 # Match the complete mutation CSV to simultaneously emitted stderr sequence.
 lines=mutation.decode('utf-8','strict').splitlines()
 need(lines and lines[0]=='global_seq,time_ns,context,kind,owner,detail,a,b','mutation schema')
 journal=[]
 for line in lines[1:]:
  f=line.split(',',5);need(len(f)==6,'mutation width')
  tail=f[-1].rsplit(',',2);need(len(tail)==3,'mutation tail')
  journal.append(dict(zip(lines[0].split(','),f[:5]+tail)))
 seq=[];times=[]
 for r in journal:
  need(set(r)=={'global_seq','time_ns','context','kind','owner','detail','a','b'},'mutation schema')
  q,t=ints([r['global_seq'],r['time_ns']]);need(not seq or q>seq[-1] and t>=times[-1],'mutation continuity')
  seq.append(q);times.append(t)
 markers=[];bindings={};cuts=[]
 for l in raw.decode('utf-8','strict').splitlines():
  if l.startswith('V168_MUTATION_SEQ'):
   f=l.split('\t');need(len(f)==2,'mutation marker');markers.append(ints(f[1:])[0])
  elif l.startswith('V366_ACTIVE_BINDING,'):
   f=l.split(',');d,t,n,i,face,g,fp,*rest=ints(f[2:]);k=(f[1],d)
   m=bindings.setdefault(k,{});need((n,i) not in m,'duplicate binding');m[n,i]=(face,g,fp)
  elif l.startswith('V367_CUT,'):
   f=l.split(',');need(len(f)==6,'cut shape');d,t,count,limit=ints(f[2:])
   need(count==len(markers) and count==bisect.bisect_right(seq,limit) and (not count or times[count-1]<=t),'cut journal prefix')
   cuts.append((f[1],d,t,count,limit))
 need(markers==seq,'observer sequence disagreement')
 keys=[('START',0),('BEGIN',0)]+[('DECISION',i) for i in range(1,127)]+[('END',0)]
 need([(p,d) for p,d,*_ in cuts]==keys and set(bindings)==set(keys),'missing cut/binding')
 owners={};live={};last={};attempt=set();idx=0; physical=None;seen=set()
 for p,d,t,count,limit in cuts:
  while idx<count:
   r=journal[idx];idx+=1;k=r['kind']
   if not k.startswith(('FACE_TABLE_','FACE_ADD_COMMIT','FACE_REMOVE_COMMIT')):continue
   o,a,b=ints([r[x] for x in ('owner','a','b')])
   if k=='FACE_TABLE_BIND198':
    need(o and o not in owners and a not in live and b==0 and r['detail']=='-','face table bind')
    owners[o]=a;live[a]={};last[a]=0
   elif k in ('FACE_TABLE_ADD','FACE_TABLE_REMOVE','FACE_ADD_COMMIT198','FACE_REMOVE_COMMIT198'):
    need(o in owners,'unknown face owner');n=owners[o];op='ADD' if 'ADD' in k else 'REMOVE';key=n,a,op
    if k in ('FACE_TABLE_ADD','FACE_TABLE_REMOVE'):
     need(key not in attempt and b==0 and r['detail']=='-','face mutation attempt');attempt.add(key)
    else:
     fp=ints([r['detail']])[0];need(key in attempt and fp and b,'face commit');attempt.remove(key)
     if physical is not None:need((n,a) not in physical,'physical face changed during capture')
     if op=='ADD':
      need(b==last[n]+1 and a not in live[n] and fp not in {v[1] for v in live[n].values()},'face generation');live[n][a]=(b,fp);last[n]=b
     else:
      need(live[n].get(a)==(b,fp),'face remove identity');del live[n][a]
   elif k.startswith(('FACE_TABLE_','FACE_ADD_COMMIT','FACE_REMOVE_COMMIT')):raise ValueError('unknown face lifecycle event')
  need(not attempt,'open face mutation at cut')
  expected=bindings[p,d];this={(n,f):(g,fp) for (n,i),(f,g,fp) in expected.items()}
  need(len(this)==len(expected) and all(live.get(n,{}).get(f)==v for (n,f),v in this.items()),'physical face cut mismatch')
  if physical is None:physical=this
  else:need(physical==this,'physical face identity drift')
 need(physical,'no physical face')
 return {'status':'OBSERVED_FACE_TABLE_GENERATION_REPLAY_ONLY','cuts':len(cuts),'physical_faces':len(physical),'full_path_lifetime_proven':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0}
