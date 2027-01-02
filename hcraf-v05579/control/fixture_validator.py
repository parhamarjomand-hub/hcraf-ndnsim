"""Fails closed for prospective teardown fixture; PASS is not G3 acceptance."""
import argparse, json, re
from pathlib import Path

def require(ok,msg):
    if not ok: raise ValueError(msg)

ORDINARY = {'INSERT','BEGIN','RETURN','REMOVE_QUEUE','V171_DISPOSE_REMOVE','V171_MIGRATE','CANCEL'}
DESTROY = {'V171_DESTROY_INSERT','V171_DESTROY_POP','V171_DESTROY_BEGIN','V171_DESTROY_RETURN'}

def replay_ordinary(events):
    live=set()
    uids=set()
    cancelled=set()
    active=None
    executed=0
    saw_destroy=False
    for _,op,fields,ptr in events:
        ts,uid,ctx,count,pending=fields
        require(min(fields)>=0 and re.fullmatch(r'0x[0-9a-fA-F]+',ptr) and int(ptr,16)>0,'invalid event fields')
        require(op in ORDINARY|DESTROY,'unknown or unsupported scheduler operation')
        if op in DESTROY:
            require(uid==2,'destroy UID')
            if op=='V171_DESTROY_POP': saw_destroy=True
            continue
        require(uid>=4,'ordinary UID')
        k=(ts,uid,ctx,ptr)
        if op=='INSERT':
            require(uid not in uids and k not in live,'duplicate ordinary registration')
            uids.add(uid);live.add(k)
        elif op=='BEGIN':
            require(not saw_destroy and active is None and k in live,'unbound/nested/post-destroy ordinary begin')
            live.remove(k);active=k;executed+=1
        elif op=='RETURN':
            require(active==k,'unbound ordinary return')
            cancelled.discard(k);active=None
        elif op in ('REMOVE_QUEUE','V171_DISPOSE_REMOVE'):
            require(k in live,'unbound ordinary removal');live.remove(k);cancelled.discard(k)
        elif op=='CANCEL':
            require(k in live and k not in cancelled,'unbound or repeated cancel')
            cancelled.add(k)
        elif op=='V171_MIGRATE':
            require(k in live,'unbound migration')
    require(executed>=3,'expected node initialization events absent')
    require(not live and active is None and not cancelled,'ordinary ledger incomplete')
    return executed

def parse(path,enabled):
    lines=path.read_text().splitlines()
    events=[]; owners=[]; channels=[]; nodes=[]; terminal=[]
    for n,line in enumerate(lines):
        f=line.split('\t')
        if f[0]=='V168_EVENT':
            require(len(f)==8,'event shape')
            events.append((n,f[1],tuple(map(int,f[2:7])),f[7]))
        elif f[0]=='V171_CONTEXT_PUSH':
            raise ValueError('unexpected cross-thread context queue in single-thread fixture')
        elif f[0]=='G3W_OWNER':
            require(len(f) in (4,5),'owner shape')
            owners.append((n,*f[1:]))
        elif f[0]=='G3W_CHANNEL':
            require(len(f)==4,'channel shape')
            channels.append((n,f[1],int(f[2]),int(f[3])))
        elif f[0]=='V181_TEARDOWN' and len(f)==3 and f[1] in ('NODE_BEGIN','NODE_END'):
            nodes.append((n,f[1],int(f[2])))
        elif line=='G3W_FIXTURE_RETURN': terminal.append(n)
    require(len(terminal)==1,'terminal missing/duplicate')
    require(bool(events) and all(n<terminal[0] for n,*_ in events),'empty or post-terminal scheduler trace')
    replay_ordinary(events)
    ev={k: [(n,ptr) for n,op,_,ptr in events if op==k] for k in ('V171_DESTROY_INSERT','V171_DESTROY_POP','V171_DESTROY_BEGIN','V171_DESTROY_RETURN')}
    require(all(len(v)==2 for v in ev.values()),'expected exactly two callbacks')
    for i in range(2):
        lifecycle=[ev[k][i] for k in ev]
        require(len({ptr for _,ptr in lifecycle})==1 and [n for n,_ in lifecycle]==sorted(set(n for n,_ in lifecycle)),'unbound callback')
    require(len({ptr for _,ptr in ev['V171_DESTROY_INSERT']})==2,'reused callback identity')
    require(ev['V171_DESTROY_RETURN'][0][0]<ev['V171_DESTROY_POP'][1][0],'overlap')
    require(all(n<terminal[0] for n,*_ in owners+channels+nodes),'witness after terminal')
    require([(op,id) for _,op,id in nodes]==[(op,id) for id in range(3) for op in ('NODE_BEGIN','NODE_END')],'node lifecycle')
    require(all(ev['V171_DESTROY_BEGIN'][0][0]<n<ev['V171_DESTROY_RETURN'][0][0] for n,*_ in nodes),'node owner interval')
    if not enabled:
        require(not owners and not channels,'baseline witness contamination')
    else:
        require([x[1:4] for x in owners]==[('REGISTER','NODE','1'),('REGISTER','CHANNEL','1'),('BEGIN','NODE','1'),('RETURN','NODE','1'),('BEGIN','CHANNEL','1'),('RETURN','CHANNEL','1')],'owner lifecycle')
        for i,reg in enumerate(owners[:2]):
            require(len(reg)==5 and reg[-1]==ev['V171_DESTROY_INSERT'][i][1] and ev['V171_DESTROY_INSERT'][i][0]<reg[0]<ev['V171_DESTROY_POP'][i][0],'registration semantic binding')
        for i in range(2):
            begin,end=owners[2+2*i:4+2*i]
            require(len(begin)==len(end)==4 and ev['V171_DESTROY_BEGIN'][i][0]<begin[0]<end[0]<ev['V171_DESTROY_RETURN'][i][0],'callback semantic binding')
        require([x[1:] for x in channels]==[('ADD',1,0),('ADD',1,1),('DISPOSE_CALL',1,0),('DISPOSE_RETURN',1,0),('DISPOSE_CALL',1,1),('DISPOSE_RETURN',1,1),('CLEAR',1,0)],'channel lifecycle')
        require(all(owners[1][0]<x[0]<owners[4][0] for x in channels[:2]),'channel addition not in registered generation')
        require(all(owners[4][0]<x[0]<owners[5][0] for x in channels[2:]),'channel disposal outside owner')
        require(all(owners[2][0]<x[0]<owners[3][0] for x in nodes),'node disposal outside owner')
    # Addresses are process-local. Only numeric event projection compared across the two fixture modes.
    return [(op,fields) for _,op,fields,_ in events]
def validate(off,on):
    a,b=parse(off,False),parse(on,True)
    require(a==b,'observer changed recorded scheduler projection')
    return {'status':'PASS_PROSPECTIVE_FIXTURE_RECORDED_SCOPE_ONLY','expected_channels':2,'expected_nodes':3,'recorded_event_count':len(a),'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_rows':0,'historical_unknowns_resolved':0}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('off',type=Path);p.add_argument('on',type=Path);a=p.parse_args()
    print(json.dumps(validate(a.off,a.on),indent=2))
