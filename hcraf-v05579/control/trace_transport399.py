"""Validate the new raw trace envelope before any compatibility projection.
Not a semantic verifier or a scientific release criterion.
"""
import hashlib,re
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
U=re.compile(rb'(?:0|[1-9][0-9]*)\Z')
S=re.compile(rb'-?(?:0|[1-9][0-9]*)\Z')
PTR=re.compile(rb'(?:\(nil\)|0x[0-9a-fA-F]+)\Z')
TOKEN=re.compile(rb'[A-Za-z0-9_:+~<>.,()&* /\-]+\Z')
def integer(b,signed=False):
    need(bool((S if signed else U).fullmatch(b)),'trace numeric field')
    n=int(b);need(-(1<<63)<=n<(1<<63) if signed else 0<=n<(1<<64),'trace numeric range')
    return n
def separate(raw):
    need(type(raw) is bytes and raw.endswith(b'\n') and b'\x00' not in raw and b'\r' not in raw,'stderr exact bytes')
    native=domain=0;seal390=seal391=None;terminal=[];new=[];old=[];native_stages=set();domains=set()
    for i,line in enumerate(raw.splitlines(keepends=True)):
        f=line[:-1].split(b'\t')
        if f[0]==b'V390_NATIVE':
            need(len(f)==13 and seal390 is None,'native frame/after seal')
            seq,th=map(integer,f[1:3]);need(seq==native+1 and th>0,'native sequence/thread')
            need(PTR.fullmatch(f[4]) and all(TOKEN.fullmatch(x) for x in (f[3],f[5],f[6])),'native shape')
            for x in f[7:]:integer(x)
            native=seq;native_stages.add(f[3])
            if f[3]==b'SEAL':
                need(f[4] in (b'(nil)',b'0x0') and f[5]==b'CaptureReturn' and f[6]==b'-' and all(integer(x)==0 for x in f[7:]),'native seal fields')
                seal390=i
            new.append((i,line))
        elif f[0]==b'V391_DOMAIN':
            need(len(f)==12 and seal391 is None and seal390 is None,'domain frame/after seal')
            seq,water,th=map(integer,f[1:4]);need(seq==domain+1 and water==native and th>0,'domain sequence/native watermark/thread')
            need(all(TOKEN.fullmatch(x) for x in f[4:6]) and all(PTR.fullmatch(x) for x in f[6:8]),'domain fields')
            for x in f[8:10]:integer(x)
            for x in f[10:12]:integer(x,True)
            domain=seq;domains.add(f[4])
            if f[4:6]==[b'CONTROL',b'SEAL']:
                need(all(x in (b'(nil)',b'0x0') for x in f[6:8]) and all(integer(x)==0 for x in f[8:]),'domain seal fields')
                seal391=i
            new.append((i,line))
        else:
            need(not line.startswith((b'V390_',b'V391_')),'unrecognized candidate trace prefix')
            if line.startswith(b'V232_NATIVE_TERMINAL'):terminal.append(i)
            old.append(line)
    need(len(terminal)==1 and seal390 is not None and seal391 is not None and terminal[0]<seal391<seal390,'terminal/seals missing or misordered')
    need({b'BIRTH',b'INSERT',b'BEGIN',b'RETURN',b'CLOCK_READ',b'SEAL'}<=native_stages,'required native stream absent')
    need({b'CLOCK',b'NDN_OWNER',b'PENDING_OWNER',b'NFD_CALL',b'NFD_RETURN',b'NFD_SINK',b'CONTROL'}<=domains,'required bridge provider missing')
    view=b''.join(old)
    report={'status':'TRACE_TRANSPORT_ONLY_NO_SEMANTIC_VERDICT','original_sha256':sha(raw),'legacy_view_sha256':sha(view),
            'native_frames':native,'domain_frames':domain,'separated_frame_count':len(new),'separated_frames_sha256':sha(b''.join(l for _,l in new)),
            'index_sha256':sha(('\n'.join(str(i) for i,_ in new)+'\n').encode()),
            'structural_sequences_complete':True,'semantic_coverage_proved':False,'scientific_acceptance':False}
    return view,report
