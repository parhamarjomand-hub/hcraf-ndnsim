"""V391 prospective cross-layer evidence validator. No scientific acceptance side effect."""
import argparse,json
from pathlib import Path
from collections import defaultdict,Counter
from replay_native_events import replay,ptr,need
def validate(lines,mode='study'):
 native=replay(lines,True) # V390 independent lifetime/queue checks first
 seq=0;native_seq=0;sealed=False;nt={};nf={};ndn={};timers={};events={};queued=defaultdict(dict);pops=set();calls=set();handoffs={};active_native={}
 clock_generation=0;clocks=(0,0);last_clock={};adapters={};counts=Counter();missing=Counter();sink_bound=False;sink_stack=defaultdict(list);sink_calls=Counter();mutation_seqs=[]
 legacy=defaultdict(list);checked=defaultdict(list);records={};record_ptr={};retired_records=set();clear_members=defaultdict(set);pending_owners={};pending_pairs={};cb=defaultdict(list)
 def getowner(reg,g):
  k=(reg,g);need(k in ndn,'unknown ndn scheduler generation');return k
 def getevent(k,item,ord0,deadline,context):
  e=k+(ord0,);need(e in events and events[e]==(item,deadline,context),'ndn event identity drift');return e
 for line in lines:
  f=line.split('\t')
  if f[0]=='V390_NATIVE':
   n,th=int(f[1]),int(f[2]);stage=f[3];p=ptr(f[4]);ts,uid,ctx,pts,puid,pctx=map(int,f[7:]);native_seq=n
   if stage=='BIRTH':nt[p]=n;nf[n]={'p':p,'state':'BIRTH'}
   elif stage=='DEATH':
    g=nt.pop(p);nf[g]['state']='DEATH'
   elif stage=='CLOCK_READ':last_clock[th]=(n,ts)
   elif stage in ('INSERT','BEGIN','RETURN','REMOVE_QUEUE','V171_DISPOSE_REMOVE','CANCEL','V171_MIGRATE','V171_DESTROY_BEGIN','V171_DESTROY_RETURN'):
    g=nt[p];r=nf[g]
    if stage=='INSERT':
     r['key']=(ts,uid,ctx);r['state']='INSERT'
     if g in handoffs:need(handoffs[g]['context']==ctx,'handoff native context drift');handoffs[g]['inserted']=True
    elif stage in ('BEGIN','V171_DESTROY_BEGIN'):r['state']=stage;active_native[th]=g
    elif stage in ('RETURN','V171_DESTROY_RETURN'):
     r['state']='RETURN';active_native.pop(th,None)
     if g in handoffs:need(handoffs[g].get('inserted'),'handoff not inserted');handoffs[g]['returned']=True
    elif stage in ('REMOVE_QUEUE','V171_DISPOSE_REMOVE'):r['state']=stage
    elif stage=='CANCEL':r['cancel']=True
   continue
  if f[0]=='V168_MUTATION_SEQ':
   n=int(f[1]);need(len(f)==2 and (not mutation_seqs or n>mutation_seqs[-1]),'mutation sequence order')
   frames=[s for s in sink_stack.values() if s];need(len(frames)==1 and frames[0][-1]['attached'],'legacy mutation without active attached sink')
   frames[0][-1]['mutations']+=1;mutation_seqs.append(n);continue
  if f[0]=='V204_EVENT':
   need(len(f)==8,'legacy ndn event shape')
   legacy['ndn_event'].append((f[1],ptr(f[2]),int(f[3]),int(f[4]),ptr(f[5]),int(f[6]),int(f[7])));continue
  if f[0]=='V204_SCHED' and len(f)>1 and f[1] in ('CREATE','BIND','DESTROY'):
   # legacy CREATE/DESTROY lacks scheduler this; BIND supplies kind and owner.
   if f[1]=='BIND':legacy['ndn_owner'].append((f[1],ptr(f[2]),int(f[3]),int(f[4]),ptr(f[5])))
   else:legacy['ndn_owner'].append((f[1],ptr(f[2]),int(f[3]),0,0))
   continue
  if line.startswith('V165_CLOCK,BIND,'):
   v=line.split(',');need(len(v)==4,'legacy clock bind');legacy['clock_bind'].append((ptr(v[2]),ptr(v[3])));continue
  if line.startswith('V166_CLOCK,'):
   v=line.split(',');need(len(v) in (4,5),'legacy clock read')
   legacy['clock'].append((v[1],ptr(v[2]),int(v[3]),int(v[4]) if len(v)==5 else 0));continue
  if f[0]=='V205_PENDING_OWNER':
   need(len(f)==7,'legacy pending owner');legacy['pending_owner'].append((f[1],ptr(f[4]),ptr(f[5]),int(f[6]),int(f[3])));continue
  if line.startswith('V166_RECORD,'):
   v=line.split(',');stage=v[1]
   if stage=='CONTAINER_DESTRUCTOR_ENTRY':stage='DESTRUCTOR_ENTRY'
   if stage=='PUT':t=(stage,ptr(v[2]),int(v[3]),int(v[4]),ptr(v[5]),0)
   elif stage=='ERASE_RETURN':t=(stage,ptr(v[2]),int(v[3]),int(v[4]),0,int(v[5]))
   else:t=(stage,ptr(v[2]),int(v[3]),int(v[4]),0,0)
   legacy['record'].append(t);continue
  if f[0]!='V391_DOMAIN':continue
  need(len(f)==12 and not sealed,'domain schema or record after seal')
  _,s,w,t,domain,stage,owner,item,a,b,c,d=f
  s,w,t,a,b,c,d=map(int,(s,w,t,a,b,c,d));owner,item=ptr(owner),ptr(item)
  need(s==seq+1 and w==native_seq and t>0 and a>=0 and b>=0,'domain sequence / native watermark / thread')
  seq=s;counts[domain+':'+stage]+=1
  if domain=='CONTROL':
   need(stage=='SEAL' and owner==item==a==b==c==d==0 and not any(sink_stack.values()) and not any(cb.values()),'bad seal')
   sealed=True;continue
  if domain=='NFD_SINK':
   need(stage=='BIND' and not any(sink_stack.values()) and a==int(sink_bound) and b in (0,1),'sink binding drift')
   sink_bound=bool(b);continue
  if domain in ('NFD_CALL','NFD_RETURN'):
   key=(stage,owner,item,a,b,c,d)
   need(c==int(sink_bound) and item==d==0,'sink attached flag drift')
   if domain=='NFD_CALL':sink_stack[t].append({'key':key,'attached':bool(c),'mutations':0,'native_generation':active_native.get(t)})
   else:
    need(sink_stack[t] and sink_stack[t][-1]['key']==key,'NFD return identity')
    call=sink_stack[t].pop();need(call['mutations']==c,'NFD call/legacy mutation cardinality');sink_calls['attached' if c else 'detached']+=1
   continue
  if domain=='CLOCK_ADAPTER':
   need(stage in ('SYSTEM','STEADY') and owner>0 and t in last_clock and a==b==d==0 and t not in adapters,'adapter without native clock read')
   adapters[t]=(stage,owner,c,last_clock.pop(t));continue
  if domain=='CLOCK':
   if stage=='BIND':
    need(a==clock_generation+1 and b==c==d==0 and not adapters,'clock generation drift');clock_generation=a;clocks=(owner,item);checked['clock_bind'].append(clocks)
   else:
    need(a==clock_generation and item==b==0 and stage in ('SYSTEM_DEFAULT','STEADY_DEFAULT','WAIT_DEFAULT','SYSTEM_CUSTOM','STEADY_CUSTOM','WAIT_CUSTOM'),'clock state')
    k=stage.split('_')[0];expected=clocks[1] if k=='SYSTEM' else clocks[0]
    if stage.endswith('_DEFAULT'):
     need(owner==expected==0,'default clock while custom bound');missing['default_clock_reads']+=1
     if k=='WAIT':need(c==d,'default wait changed')
    else:
     need(owner==expected and owner>0,'custom clock mismatch');checked['clock'].append((k,owner,c,d))
     if k!='WAIT':
      need(t in adapters and adapters[t][:3]==(k,owner,c),'unbound adapter/value');adapters.pop(t)
   continue
  if domain=='NDN_OWNER':
   k=(owner,a);need(owner>0 and item>0 and a>0,'scheduler identity')
   if stage=='CREATE':
    need(k not in ndn,'duplicate scheduler generation');ndn[k]={'ptr':item,'binding':None};checked['ndn_owner'].append((stage,owner,a,0,0))
   elif stage=='BIND':
    getowner(owner,a);need(ndn[k]['binding'] is None and 1<=b<=6,'scheduler owner rebind');ndn[k]['binding']=(b,item);checked['ndn_owner'].append((stage,owner,a,b,item))
   elif stage=='DESTROY':
    getowner(owner,a);need(ndn[k]['ptr']==item and not queued[k] and k not in timers and not any(e[:2]==k for e in calls|pops),'scheduler destroy with live work');del ndn[k];checked['ndn_owner'].append((stage,owner,a,0,0))
   else:raise ValueError('unknown owner stage')
   continue
  if domain=='NDN_EVENT':
   k=getowner(owner,a);need(item>0 and b>0,'ndn event fields');checked['ndn_event'].append((stage,owner,a,b,item,c,d));e=k+(b,)
   if stage=='INSERT':
    need(e not in events and item not in [x[0] for q in queued.values() for x in q.values()],'duplicate ndn event');events[e]=(item,c,d);queued[k][e]=(item,c,d)
   else:
    getevent(k,item,b,c,d)
    if stage=='SNAPSHOT':need(e in queued[k],'snapshot nonexistent event')
    elif stage in ('CANCEL','CLEAR_MEMBER','POP'):
     need(e in queued[k],'terminal missing ndn event')
     if stage=='POP':
      need(e==min(queued[k],key=lambda z:(queued[k][z][1],z[2])),'NDN POP order')
      pops.add(e)
     del queued[k][e]
    elif stage=='CALL_BEGIN':need(e in pops and e not in calls and t in active_native,'NDN call outside native invocation');calls.add(e)
    elif stage=='CALL_RETURN':need(e in pops and e in calls,'NDN call return');pops.remove(e);calls.remove(e)
    elif stage=='HANDOFF':need(e in pops and any(h['event']==e for h in handoffs.values()),'NDN handoff not linked');pops.remove(e)
    else:raise ValueError('unknown NDN event stage')
   continue
  if domain=='NDN_TIMER':
   k=getowner(owner,a);need(stage!='EXECUTE_WITHOUT_BOUND' and item in nt,'native wakeup missing live event')
   g=nt[item];need(nf[g].get('key')==(c,b,d),'native wakeup uid/time/context mismatch')
   if stage=='BIND':need(k not in timers and nf[g]['state']=='INSERT','timer double bind or nonqueued native event');timers[k]=g
   else:
    need(stage in ('RESET_EXECUTE','RESET_CLEAR','RESET_CANCEL','REPLACE_OLD') and timers.get(k)==g,'timer reset identity')
    if stage=='RESET_EXECUTE':need(active_native.get(t)==g,'timer executed outside actual native event')
    elif stage=='REPLACE_OLD':
     if nf[g]['state']=='INSERT' and not nf[g].get('cancel'):missing['live_native_wakeup_replaced']+=1
    else:need(nf[g]['state'] in ('RETURN','REMOVE_QUEUE','V171_DISPOSE_REMOVE') or nf[g].get('cancel') or active_native.get(t)==g,'reset without native terminal evidence')
    del timers[k]
   continue
  if domain=='NDN_HANDOFF':
   k=getowner(owner,a);e=k+(b,);need(stage=='LINK' and e in pops and item in nt and nt[item] not in handoffs and events[e][2]==d,'handoff identity')
   g=nt[item];need(nf[g]['state']=='BIRTH','handoff not new native event');handoffs[g]={'event':e,'context':d};continue
  if domain=='RECORD':
   k=(owner,a);need(owner>0 and a>0,'container generation')
   if stage=='CREATE':need(k not in records,'container reused');records[k]={}
   else:
    need(k in records,'record container not live');r=records[k]
    checked['record'].append((stage,owner,a,b,item if stage=='PUT' else 0,c if stage=='ERASE_RETURN' else 0))
    if stage=='PUT':
     need(item>0 and b>0 and b not in r and item not in record_ptr,'record duplicate');r[b]=item;record_ptr[item]=(k,b)
    elif stage in ('ERASE_RETURN','REMOVE_IF_RETURN'):
     hit=1 if stage=='REMOVE_IF_RETURN' else c;need(hit in (0,1) and bool(hit)==(b in r),'record erase cardinality')
     if hit:retired_records.add((r[b],k,b));del record_ptr[r[b]];del r[b]
    elif stage=='CLEAR_MEMBER':need(r.get(b)==item and b not in clear_members[k],'clear member mismatch');clear_members[k].add(b)
    elif stage=='CLEAR_RETURN':
     need(b==0 and clear_members[k]==set(r),'clear incomplete')
     for ident,p in r.items():retired_records.add((p,k,ident));del record_ptr[p]
     r.clear();clear_members.pop(k,None)
    elif stage=='DESTRUCTOR_ENTRY':
     need(len(r)==b,'container destructor cardinality')
     if r:missing['implicit_container_destruction_records']+=len(r)
     for ident,p in r.items():del record_ptr[p]
     del records[k]
    else:raise ValueError('unknown record stage')
   continue
  if domain=='PENDING_OWNER':
   k=(item,a);need(k in records and owner>0 and b>0,'pending table link');checked['pending_owner'].append((stage,owner,item,a,b))
   compatible=[key for key,v in ndn.items() if key[1]==b and v['binding']==(2,owner)]
   need(len(compatible)==1,'pending scheduler owner not unique')
   if stage=='BIND':need(k not in pending_owners,'pending bind duplicate');pending_owners[k]=(owner,compatible[0])
   elif stage=='SNAPSHOT':need(pending_owners.get(k)==(owner,compatible[0]),'pending snapshot link')
   elif stage=='RELEASE':need(pending_owners.pop(k,None)==(owner,compatible[0]),'pending owner release')
   else:raise ValueError('unknown pending owner stage')
   continue
  if domain=='PENDING_STATE':
   need(owner in record_ptr and record_ptr[owner][1]==a and record_ptr[owner][0] in pending_owners and owner not in pending_pairs and c in (0,1),'pending state record identity')
   pending_pairs[owner]=(stage,a,item,b,record_ptr[owner][0]);continue
  if domain=='PENDING_TIMER':
   need(owner in pending_pairs,'pending timer missing state');phase,ident,timer,ordinal,table=pending_pairs.pop(owner)
   key=(item,b,c);need((stage,a)==(phase,ident) and c==ordinal and key in events and events[key][0]==timer and pending_owners[table][1]==key[:2],'pending timer scheduler link')
   need(d in (0,1),'pending timer status');continue
  if domain=='PENDING_CB':
   need(stage in ('DATA_BEGIN','DATA_RETURN','NACK_BEGIN','NACK_RETURN','TIMEOUT_BEGIN','TIMEOUT_RETURN'),'pending callback stage')
   k=stage.rsplit('_',1)[0]
   if stage.endswith('_BEGIN'):
    need(owner in record_ptr and record_ptr[owner][1]==a and record_ptr[owner][0] in pending_owners and c in (0,1),'callback record binding');cb[t].append((k,owner,a))
   else:need(cb[t] and cb[t].pop()==(k,owner,a),'pending callback return binding')
   continue
  raise ValueError('unknown domain: '+domain)
 need(sealed and seq>0 and not sink_bound and not adapters and not pending_pairs and not any(clear_members.values()),'unclosed domain seal/observer')
 for k in set(legacy)|set(checked):need(legacy[k]==checked[k],'legacy duplicate mismatch '+k)
 unresolved_handoffs=sum(not h.get('returned',False) for h in handoffs.values())
 if mode=='study':
  need(counts['CLOCK:BIND']>0 and sum(v for k,v in counts.items() if k.startswith('NDN_OWNER:CREATE'))>0 and counts['PENDING_OWNER:BIND']>0 and sink_calls['attached']>0,'study provider missing')
 if ndn or timers or pops or calls or records or pending_owners or unresolved_handoffs:
  missing['retained_or_unresolved_objects']=len(ndn)+len(timers)+len(pops)+len(calls)+len(records)+len(pending_owners)+unresolved_handoffs
 return {'status':'PASS_RECORDED_CROSS_LAYER_LINKS_ONLY','mode':mode,'domain_records':seq,'native_records':native['records'],'domain_counts':dict(counts),'sink_calls':dict(sink_calls),'mutation_seq_joins':len(mutation_seqs),'legacy_exact_joins':{k:len(v) for k,v in legacy.items()},'ndn_event_lifetimes':len(events),'handoffs':len(handoffs),'limitations':dict(missing),'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'official_rows':0}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('trace',type=Path);a.add_argument('out',type=Path);a.add_argument('--mode',choices=('study','fixture'),default='study');q=a.parse_args()
 r=validate(q.trace.read_text().splitlines(),q.mode);q.out.write_text(json.dumps(r,indent=2)+'\n');print(r['status'],r['domain_records'],r['sink_calls'])
