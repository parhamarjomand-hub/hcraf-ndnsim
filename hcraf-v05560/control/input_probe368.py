"""Exact input-only probe policy; no authority or simulation access.
The historical same-ELF ABI probe validates one pre-main DoSet startup trace.
Use that *same* pinned pattern; do not suppress, trim, or generalize stderr.
"""
import base64,hashlib,json,re,stat
from probe252 import PATTERN
POLICY='V368_EXACT_SINGLE_V252_STARTUP_TRACE'
LIMIT=65536

def verify_input_probe(out,err,background_count):
    if type(background_count) is not int or background_count<=0:
        raise ValueError('input-only background count')
    expected=f'TRAIN319_INPUT_CHECK_ONLY,126,{background_count}\n'.encode('ascii')
    # Bound reads independent of the runner's 128 MiB output ceiling.
    if out.stat().st_size!=len(expected) or out.read_bytes()!=expected:
        raise ValueError('input-only stdout mismatch')
    if err.stat().st_size>128:
        raise ValueError('input-only stderr oversized')
    stderr=err.read_bytes()
    if not re.fullmatch(PATTERN,stderr):
        raise ValueError('input-only stderr startup trace mismatch')
    return {'policy':POLICY,'stdout_sha256':hashlib.sha256(expected).hexdigest(),
            'stderr_sha256':hashlib.sha256(stderr).hexdigest(),'startup_trace_count':1}

def bounded(path):
    try:
        s=path.lstat()
        if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:return {'unexpected_file_type':True}
        h=hashlib.sha256()
        with path.open('rb') as f:
            prefix=f.read(LIMIT);h.update(prefix)
            for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
        return {'size':s.st_size,'sha256':h.hexdigest(),'prefix_base64':base64.b64encode(prefix).decode('ascii'),
                'truncated':s.st_size>LIMIT}
    except FileNotFoundError:return {'missing':True}

def private_failure(sequence,process,out,err):
    # Caller routes stdout/stderr to root-private g3_capture_private.log.
    # The public export encrypts the bounded tail with the pinned recipient.
    print(json.dumps({'input_probe_failure':sequence,'process':process,'stdout':bounded(out),'stderr':bounded(err)},
                     sort_keys=True,separators=(',',':')),flush=True)
