"""Raw, within-process Queue provider replay. Endpoint matches are not full Face or G3 proof."""
import csv,io,re
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def ints(fields):
    need(all(re.fullmatch(r'0|[1-9][0-9]{0,19}',v) for v in fields),'invalid integer')
    x=tuple(map(int,fields));need(all(v<2**64 for v in x),'overflow');return x
def rows(raw):
    reader=csv.DictReader(io.StringIO(raw.decode('ascii'),newline=''))
    need(reader.fieldnames is not None and len(set(reader.fieldnames))==len(reader.fieldnames),'csv schema')
    return list(reader)
def replay(raw,identities,epoch_maps):
    live={};birth=0;retired=0;start={};end={};end_seen=False
    for line in raw.splitlines():
        if not line.startswith((b'V337_',b'V340_')):continue
        f=line.decode('ascii').split(',');kind=f[0]
        if kind=='V337_OWNER_BIRTH':
            need(len(f)==3,'birth schema');o,d=ints(f[1:]);birth+=1
            need(o==birth and d and all(v[0]!=d for v in live.values()),'owner birth');live[o]=(d,0,0)
        elif kind=='V337_QUEUE_COMMIT':
            need(len(f)==6,'commit schema');o,d,g,old,new=ints(f[1:])
            need(g>0 and live.get(o)==(d,g-1,old) and old!=new,'commit continuity')
            need(not any(s[-2]==o and key not in end for key,s in start.items()),'queue changed during observed interval')
            live[o]=(d,g,new)
        elif kind=='V337_OWNER_RETIRE':
            need(len(f)==5,'retire schema');o,d,g,q=ints(f[1:])
            need(live.get(o)==(d,g,q) and not any(s[-2]==o and k not in end for k,s in start.items()),'retirement continuity')
            del live[o];retired+=1
        elif kind=='V340_BINDING':
            need(len(f)==14 and f[1] in ('START','END'),'binding schema')
            phase=f[1];t,n,i,face,fg,fp,d,c,q,cap,o,g=ints(f[2:])
            need(cap==32 and all((fp,d,c,q,o,g)) and live.get(o)==(d,g,q),'binding not current')
            key=(n,i);v=(face,fg,fp,d,c,q,cap,o,g)
            if phase=='START':
                need(t==0 and not end_seen and key not in start and all(s[-2]!=o and s[5]!=q for s in start.values()),'start boundary');start[key]=v
            else:
                end_seen=True;need(t==900000000 and key not in end and start.get(key)==v,'end drift/missing start');end[key]=v
        else:raise ValueError('unknown provider marker')
    need(start and start==end,'missing binding endpoint')
    need(not live and birth==retired==len(start),'provider lifetime or total interface coverage not fully closed')
    # Independently check every expected physical interface from both native raw tables.
    irows=rows(identities);erows=rows(epoch_maps)
    ids={};maps={}
    for r in irows:
        n,i,face,d,c,q,cap=ints([r[x] for x in ('sender','ifindex','face','device_ptr','channel_ptr','queue_ptr','capacity')])
        need(r['unit']=='packets' and (n,i) not in ids,'identity inventory')
        ids[n,i]=(face,d,c,q,cap)
    for r in erows:
        need(r['phase']=='WARMUP_END' and r['time_ns']=='900000000','epoch inventory phase')
        n,i,face,fp,d,c,q,cap=ints([r[x] for x in ('sender','ifindex','face','face_ptr','device_ptr','channel_ptr','queue_ptr','capacity')])
        need((n,i) not in maps,'duplicate epoch port');maps[n,i]=(face,fp,d,c,q,cap)
    need(set(start)==set(ids)==set(maps),'port coverage')
    for k,v in start.items():
        face,fg,fp,d,c,q,cap,o,g=v
        need(ids[k]==(face,d,c,q,cap) and maps[k]==(face,fp,d,c,q,cap),'raw table mismatch')
    return {'status':'QUEUE_PROVIDER_INTERVAL_VERIFIED_ONLY','interfaces':len(start),'provider_births':birth,'provider_retirements':retired,'full_face_lifetime_proven':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0}
if __name__=='__main__':
    import sys,json
    root=Path(sys.argv[1]);print(json.dumps(replay(*( (root/n).read_bytes() for n in ('stderr.log','identities.csv','epoch_maps.csv'))),sort_keys=True))
