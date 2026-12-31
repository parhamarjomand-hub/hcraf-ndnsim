"""Replay a future Train84 active provider trace, not a scientific acceptance test."""
import csv,io,re
N=126
BEGIN=900_000_000; END=20_000_000_000
def need(ok,msg):
    if not ok:raise ValueError(msg)
def ints(fields):
    need(all(isinstance(v,str) and re.fullmatch(r'0|[1-9][0-9]{0,19}',v) for v in fields),'integer schema')
    x=tuple(map(int,fields));need(all(v<2**64 for v in x),'integer overflow');return x
def rows(raw):
    r=csv.DictReader(io.StringIO(raw.decode('ascii'),newline=''))
    need(r.fieldnames and len(set(r.fieldnames))==len(r.fieldnames),'table schema')
    for row in r:
        need(None not in row and None not in row.values(),'table width');yield row
def verify(raw,identities,epoch_maps,selection):
    ids={};maps={}
    for r in rows(identities):
        n,i,f,d,c,q,cap=ints([r[x] for x in ('sender','ifindex','face','device_ptr','channel_ptr','queue_ptr','capacity')])
        need(r['unit']=='packets' and cap==32 and (n,i) not in ids,'identity inventory')
        ids[n,i]=(f,d,c,q,cap)
    need(ids and len(set(v[1] for v in ids.values()))==len(ids) and len(set(v[3] for v in ids.values()))==len(ids),'unique device/queue inventory')
    for r in rows(epoch_maps):
        phase=r['phase'];t,n,i,f,fp,d,c,q,cap=ints([r[x] for x in ('time_ns','sender','ifindex','face','face_ptr','device_ptr','channel_ptr','queue_ptr','capacity')])
        need(phase in ('BEGIN','END') and t==(BEGIN if phase=='BEGIN' else END) and (phase,n,i) not in maps,'epoch inventory')
        maps[phase,n,i]=(f,fp,d,c,q,cap)
    need(set(maps)=={(p,*k) for p in ('BEGIN','END') for k in ids},'epoch port coverage')
    times={};names=set();last_seq=0
    for line in selection.decode('ascii').splitlines():
        f=line.split(',')
        if f[0]!='DRAW':continue
        need(len(f)>=11,'draw schema')
        seq,t,decision,ptr=ints(f[1:5])
        need(seq>last_seq and ptr and decision==len(times)+1 and BEGIN<t<END and (not times or t>=times[decision-1]) and f[5] not in names and f[5].startswith('/hcraf/'),'draw identity/time')
        times[decision]=t;names.add(f[5]);last_seq=seq
    need(len(times)==N,'draw total')
    groups=[('START',0),('BEGIN',0)]+[('DECISION',d) for d in range(1,N+1)]+[('END',0)]
    group_times=[0,BEGIN]+list(times.values())+[END]
    group_index=0;group_ports=set();live={};start={};ended=set();birth=retired=0
    for line in raw.splitlines():
        if not line.startswith((b'V337_',b'V366_')):continue
        f=line.decode('ascii').split(',');kind=f[0]
        if kind=='V337_OWNER_BIRTH':
            need(len(f)==3,'birth schema');o,d=ints(f[1:]);birth+=1
            need(o==birth and d and all(v[0]!=d for v in live.values()),'owner birth');live[o]=(d,0,0)
        elif kind=='V337_QUEUE_COMMIT':
            need(len(f)==6,'commit schema');o,d,g,old,new=ints(f[1:])
            need(g>0 and live.get(o)==(d,g-1,old) and old!=new,'commit continuity')
            need(not any(s[-2]==o and k not in ended for k,s in start.items()),'queue changed during capture interval')
            live[o]=(d,g,new)
        elif kind=='V337_OWNER_RETIRE':
            need(len(f)==5,'retirement schema');o,d,g,q=ints(f[1:])
            need(live.get(o)==(d,g,q) and not any(s[-2]==o and k not in ended for k,s in start.items()),'retirement during capture or discontinuity')
            del live[o];retired+=1
        elif kind=='V366_ACTIVE_BINDING':
            need(len(f)==15,'binding schema');phase=f[1]
            decision,t,n,i,face,fg,fp,d,c,q,cap,o,g=ints(f[2:])
            k=(n,i);v=(face,fg,fp,d,c,q,cap,o,g)
            need(group_index<len(groups) and groups[group_index]==(phase,decision) and t==group_times[group_index] and k in ids and k not in group_ports,'group time/index/port')
            need(cap==32 and all((fg,fp,d,c,q,o,g)) and live.get(o)==(d,g,q),'current provider only')
            need(ids[k]==(face,d,c,q,cap),'identity table mismatch')
            if phase=='START':
                need(k not in start and all(s[-2]!=o and s[5]!=q for s in start.values()),'start inventory')
                start[k]=v
            else:need(start.get(k)==v,'observed binding drift')
            if phase in ('BEGIN','END'):
                need(maps[(phase,*k)]==(face,fp,d,c,q,cap),'epoch table mismatch')
            if phase=='END':ended.add(k)
            group_ports.add(k)
            if group_ports==set(ids):group_index+=1;group_ports.clear()
        elif line.startswith(b'V366_TRAIN_NATIVE_TERMINAL\t'):continue # separately checked by future host
        else:raise ValueError('unknown provider marker')
    need(group_index==len(groups) and ended==set(ids),'incomplete capture')
    need(not live and birth==retired==len(ids),'unclosed provider lifetime or extra provider')
    return {'status':'OBSERVED_ACTIVE_QUEUE_PROVIDER_INTERVAL_ONLY','decisions':N,'interfaces':len(ids),'binding_records':len(groups)*len(ids),'full_path_lifetime_proven':False,'full_face_lifetime_proven':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'Congestion':None,'FutureCongestion':None,'official_dataset_rows':0}
if __name__=='__main__':
    import json,sys
    from pathlib import Path
    p=Path(sys.argv[1])
    print(json.dumps(verify(*[(p/n).read_bytes() for n in ('stderr.log','identities.csv','epoch_maps.csv','selection147.csv')]),sort_keys=True))
