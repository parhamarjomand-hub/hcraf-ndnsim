"""Fresh Native raw structural gate. Exact legacy terminal + repaired Queue lifecycle.
Original raw bytes remain the only evidence; a derivation is explicit and hash-bound.
"""
import re,sys,stat,zipfile
from pathlib import Path
from authorization340 import need,sha
from queue_lifecycle340 import replay
R=Path(__file__).resolve().parents[1]
def inspect_legacy(seq,raw,process,plan,parent_dir):
    need(type(seq) is int and 1<=seq<=30,'frozen sequence')
    need(process['exit_code']==0 and process['reaped'] is True and process['empty_after_exit'] is True and process['timed_out'] is False and process['live_after_main'] is False and process['descendants_reaped']==0,'host containment')
    need(set(raw)==set(plan[seq-1]['known_minimum_capture_files']),'raw inventory')
    q=replay(raw['stderr.log'],raw['identities.csv'],raw['epoch_maps.csv'])
    s=raw['stderr.log'];need(s.endswith(b'\n') and b'\x00' not in s and b'\r' not in s,'raw stderr format')
    lines=s.splitlines(keepends=True)
    t=[i for i,l in enumerate(lines) if l.startswith(b'V232_NATIVE_TERMINAL')]
    need(len(t)==1,'native terminal count')
    # The new provider may retire after the old native terminal.
    # Only independently replayed V337 unbind/retire records may be separated from the
    # historical terminal-tail parser. All other unknown suffixes still fail closed.
    removed=[];view=[]
    for i,l in enumerate(lines):
        if i>t[0] and l.startswith((b'V337_QUEUE_COMMIT,',b'V337_OWNER_RETIRE,')):
            if l.startswith(b'V337_QUEUE_COMMIT,'):need(l.rstrip(b'\n').endswith(b',0'),'unexpected postterminal rebind')
            removed.append((i,l))
        else:view.append(l)
    derived=b''.join(view)
    sys.path[:0]=[str(R/'retained/prior'),str(parent_dir)]
    from capture267 import inspect_capture
    scope={k:process[k] for k in ('scope','reaped','empty_after_exit','timed_out')}
    r=inspect_capture(seq,{**raw,'stderr.log':derived},process['exit_code'],scope,plan)
    need(r['capture_sha256']['stderr.log']==sha(derived),'derived view hash')
    r['capture_sha256']['stderr.log']=sha(s)
    r['derived_stderr_receipt']={'original_sha256':sha(s),'derived_sha256':sha(derived),'separated_queue_suffix_records':len(removed),'records_sha256':sha(b''.join(l for i,l in removed)),'line_indices_0based':[i for i,l in removed]}
    return {'native_capture_shape':r,'queue_interval':q,'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0}

def inspect(seq,raw,process,plan,parent_dir):
    from trace_transport399 import separate
    original=raw['stderr.log']
    view,transport=separate(original)
    # All original bytes are sealed/encrypted by host_capture348 BEFORE this view.
    # Existing queue and terminal checks are unchanged on the independently
    # authenticated compatibility view, not substituted for the new evidence.
    result=inspect_legacy(seq,{**raw,'stderr.log':view},process,plan,parent_dir)
    legacy=result['native_capture_shape']['capture_sha256']
    need(legacy['stderr.log']==sha(view),'legacy view binding')
    legacy['stderr.log']=sha(original)
    result['observer_trace_transport']=transport
    result['scientific_acceptance']=False
    return result
