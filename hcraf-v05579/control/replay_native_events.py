"""Fail-closed replay of prospective V390 native evidence; not a G3 acceptance engine."""
import argparse,json
from pathlib import Path
from collections import defaultdict,Counter,deque
def need(ok,m):
 if not ok:raise ValueError(m)
def ptr(x):
 if x in ('(nil)','0x0'):return 0
 v=int(x,16);need(v>0,'pointer');return v
STAGES={'INSERT','BEGIN','RETURN','CANCEL','REMOVE_QUEUE','V171_DISPOSE_REMOVE','V171_MIGRATE','V171_DESTROY_INSERT','V171_DESTROY_REMOVE','V171_DESTROY_POP','V171_DESTROY_BEGIN','V171_DESTROY_RETURN','CONTEXT_PUSH'}
BASE={'BIRTH','DEATH','DIRECT_CANCEL','INVOKE_BEGIN','NOTIFY_BEGIN','NOTIFY_RETURN','INVOKE_SKIP','INVOKE_RETURN','SEAL','CLOCK_READ'}
def replay(lines,require_scheduler=True):
 live={};history=Counter();pending={};destroy=deque();blocked_destroy={};context=deque();dispatch={};active=defaultdict(list);seen_uid=set();counts=Counter();threads=set();known_types={}
 legacy=[];frames=[];seq=0;sealed=False;unframed=0;clock_in=0;clock_out=0;reuse=0
 for line in lines:
  if line.startswith('V168_EVENT\t'):
   f=line.split('\t');need(len(f)==8,'legacy shape');legacy.append((f[1],int(f[2]),int(f[3]),int(f[4]),ptr(f[7])));continue
  if line.startswith('V171_CONTEXT_PUSH\t'):
   f=line.split('\t');need(len(f)==4,'context shape');legacy.append(('CONTEXT_PUSH',int(f[1]),0,int(f[2]),ptr(f[3])));continue
  if not line.startswith('V390_NATIVE\t'):continue
  f=line.split('\t');need(len(f)==13,'trace shape')
  _,ss,tt,stage,p,origin,kind,*nums=f;n=int(ss);thread=int(tt);p=ptr(p);ts,uid,ct,pts,puid,pct=map(int,nums)
  need(n==seq+1 and thread>0 and not sealed,'sequence, thread or post-seal event')
  seq=n;threads.add(thread);counts[stage]+=1
  need(stage in BASE|STAGES and all(v>=0 for v in (ts,uid,ct,pts,puid,pct)),'unknown stage or signed native field')
  if stage=='SEAL':
   need(p==0 and origin=='CaptureReturn' and not any(active.values()) and not dispatch and not blocked_destroy,'seal during callback')
   sealed=True;continue
  if stage=='CLOCK_READ':
   need(p==0 and origin=='Now' and kind=='-','clock source')
   if active[thread]:clock_in+=1
   else:clock_out+=1
   continue
  need(p>0,'event pointer missing')
  if stage=='BIRTH':
   need(p not in live and origin=='EventImpl' and kind=='-','duplicate birth')
   if history[p]:reuse+=1
   history[p]+=1;live[p]={'gen':n,'cancel':False};continue
  need(p in live,'operation without live generation')
  obj=live[p];g=obj['gen']
  if stage in STAGES:
   need(kind!='-' and (g not in known_types or known_types[g]==kind),'callback type drift')
   known_types[g]=kind;frames.append((stage,ts,uid,ct,p))
  else:need(origin=='EventImpl' and kind=='-','base origin')
  if stage=='DEATH':
   need(not any(v[0]==g for v in pending.values()) and g not in [v[0] for v in destroy] and g not in [v[0] for v in context] and g not in blocked_destroy and not any(any(x['gen']==g for x in a) for a in active.values()) and not any(d['gen']==g for d in dispatch.values()),'death before terminal scheduler/callback')
   del live[p]
  elif stage=='DIRECT_CANCEL':obj['cancel']=True
  elif stage=='INVOKE_BEGIN':
   d=dispatch.get(thread);bound=bool(d and d['gen']==g and not d['started'])
   if bound:d['started']=True
   else:unframed+=1
   active[thread].append({'gen':g,'status':'BEGIN','bound':bound})
  elif stage in ('NOTIFY_BEGIN','NOTIFY_RETURN','INVOKE_SKIP','INVOKE_RETURN'):
   need(active[thread] and active[thread][-1]['gen']==g,'callback stack mismatch')
   a=active[thread][-1];before=a['status']
   if stage=='NOTIFY_BEGIN':need(before=='BEGIN' and not obj['cancel'],'notify after cancel');a['status']='NOTIFY'
   elif stage=='NOTIFY_RETURN':need(before=='NOTIFY','notify return without entry');a['status']='RETURN'
   elif stage=='INVOKE_SKIP':need(before=='BEGIN' and obj['cancel'],'skip without cancel');a['status']='SKIP'
   else:
    need(before in ('RETURN','SKIP'),'invoke missing outcome');active[thread].pop()
    if a['bound']:dispatch[thread]['finished']=True
  elif stage=='CONTEXT_PUSH':
   need(origin=='ScheduleWithContext' and uid==0 and not any(v[0]==g for v in context),'context identity')
   context.append((g,ts,ct))
  elif stage=='INSERT':
   need(origin in ('Schedule','ScheduleNow','ScheduleWithContext','ProcessEventsWithContext') and uid>=4 and uid not in seen_uid and uid not in pending,'scheduler enqueue UID/origin')
   if origin=='ProcessEventsWithContext':
    need(context and context[0]==(g,ts-pts,ct),'context migration/order')
    context.popleft()
   else:need(not any(v[0]==g for v in context),'unmigrated context event')
   d=dispatch.get(thread)
   if d and d['mode']=='normal':need((pts,puid,pct)==d['key'],'parent scheduler context')
   seen_uid.add(uid);pending[uid]=(g,ts,ct)
  elif stage in ('V171_MIGRATE','CANCEL','REMOVE_QUEUE','V171_DISPOSE_REMOVE','BEGIN'):
   need(pending.get(uid)==(g,ts,ct) or (stage=='CANCEL' and uid==2 and any(v[0]==g for v in destroy)),'scheduler identity/queue')
   if stage=='CANCEL':need(obj['cancel'],'scheduler cancel missing direct cancel')
   elif stage in ('REMOVE_QUEUE','V171_DISPOSE_REMOVE'):
    if stage=='REMOVE_QUEUE':need(obj['cancel'],'queue removal missing cancel')
    del pending[uid]
   elif stage=='BEGIN':
    need(origin=='ProcessOneEvent' and thread not in dispatch and (ts,uid)==min((v[1],k) for k,v in pending.items()) and (pts,puid,pct)==(ts,uid,ct),'dispatch order/context')
    del pending[uid];dispatch[thread]={'gen':g,'key':(ts,uid,ct),'mode':'normal','started':False,'finished':False}
  elif stage=='RETURN':
   d=dispatch.get(thread);need(d and d['mode']=='normal' and d['gen']==g and d['key']==(ts,uid,ct) and d['started'] and d['finished'],'dispatch return without actual invoke')
   del dispatch[thread]
  elif stage=='V171_DESTROY_INSERT':
   need(uid==2 and origin=='ScheduleDestroy' and not any(v[0]==g for v in destroy),'destroy enqueue')
   destroy.append((g,ts,ct))
  elif stage in ('V171_DESTROY_POP','V171_DESTROY_REMOVE'):
   need(uid==2 and (g,ts,ct) in destroy,'destroy identity')
   if stage=='V171_DESTROY_POP':
    need(destroy[0]==(g,ts,ct),'destroy FIFO');destroy.popleft()
    if not obj['cancel']:blocked_destroy[g]=True
   else:destroy.remove((g,ts,ct))
  elif stage=='V171_DESTROY_BEGIN':
   need(uid==2 and g in blocked_destroy and thread not in dispatch,'destroy dispatch origin')
   del blocked_destroy[g];dispatch[thread]={'gen':g,'key':(ts,uid,ct),'mode':'destroy','started':False,'finished':False}
  elif stage=='V171_DESTROY_RETURN':
   d=dispatch.get(thread);need(d and d['mode']=='destroy' and d['gen']==g and d['key']==(ts,uid,ct) and d['started'] and d['finished'],'destroy return without actual invoke');del dispatch[thread]
 need(sealed and seq>0 and not any(active.values()) and not dispatch,'missing terminal seal')
 need(legacy==frames,'legacy event/context trace not exactly joined to checked trace')
 if require_scheduler:need(counts['INSERT']>0 and counts['BEGIN']>0,'no study scheduler events')
 # Retained owners are not silently treated as retired; study verdict stays partial.
 return {'status':'PASS_RECORDED_LIFECYCLE_ONLY','records':seq,'stage_counts':dict(counts),'births':counts['BIRTH'],'deaths':counts['DEATH'],'reuse_generations':reuse,'threads':len(threads),'matched_legacy_scheduler_frames':len(legacy),'retained_event_owners':len(live),'retained_pending':len(pending),'retained_context':len(context),'retained_destroy':len(destroy),'unframed_invocations':unframed,'clock_reads_inside_notify_or_invoke':clock_in,'clock_reads_outside':clock_out,'complete_semantic_owner_coverage':False,'G3_accepted':False,'scientific_release':False}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('trace',type=Path);a.add_argument('out',type=Path);a.add_argument('--isolated-fixture',action='store_true');v=a.parse_args()
 r=replay(v.trace.read_text().splitlines(),not v.isolated_fixture);v.out.write_text(json.dumps(r,indent=2)+'\n');print(r['status'],r['records'])
