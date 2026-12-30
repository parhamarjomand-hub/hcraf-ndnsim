"""Private batch plan check and durable one-attempt journal; not a simulator launcher."""
from pathlib import Path
from authorization340 import PLAN,sha,canon,obj,need
import os
def read_plan(path):
    b=path.read_bytes();need(sha(b)==PLAN,'frozen plan changed');p=obj(b);rows=p['rows']
    need(len(rows)==30 and p['pair_count']==15 and p['no_retry'] is True and p['stop_on_failure'] is True and p['per_row_timeout_seconds']==120 and p['grace_seconds']==10,'frozen batch')
    need([r['sequence'] for r in rows]==list(range(1,31)),'row sequence')
    need(len({r['output_relative'] for r in rows})==30,'unique output')
    pairs={}
    for i,r in enumerate(rows):
        need(r['research_sends']==r['background_sends']==0 and r['stop_ns']==900000000,'warmup scope')
        pairs.setdefault(r['pair_id'],[]).append(r)
    need(len(pairs)==15 and all(len(v)==2 and {r['arm'] for r in v}=={'A','B'} and len({r['topology'] for r in v})==1 and v[1]['sequence']==v[0]['sequence']+1 for v in pairs.values()),'paired inventory')
    return rows
def write_once(path,data):
    # Exclusive durable file; interrupted or failed attempts are never retried.
    with path.open('xb') as f:
        f.write(canon(data));f.flush();os.fsync(f.fileno())
    fd=os.open(path.parent,os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
class Journal:
    # This file journal is deliberately not admission: the future supervisor must
    # prove actual permit, retained history, root state, same-build ABI and reviewer scope.
    def __init__(self,root,plan):
        self.root=Path(root);self.rows=read_plan(plan)
    def initialize(self,context):
        self.root.mkdir(mode=0o700,parents=False,exist_ok=False)
        write_once(self.root/'batch-intent.json',context)
    def intent(self,seq,context):
        need(1<=seq<=30,'row index')
        for n in range(1,seq):need((self.root/f'{n:02d}'/'verified.json').is_file(),'prior row not verified')
        d=self.root/f'{seq:02d}';d.mkdir(mode=0o700,exist_ok=False)
        write_once(d/'intent.json',{'sequence':seq,'frozen_row_sha256':sha(canon(self.rows[seq-1])),'context':context})
    def record_raw(self,seq,raw_manifest_sha256,ciphertext_sha256):
        d=self.root/f'{seq:02d}';need((d/'intent.json').is_file(),'no intent')
        import re
        need(all(type(v) is str and re.fullmatch('[a-f0-9]{64}',v) for v in (raw_manifest_sha256,ciphertext_sha256)),'capture hashes')
        write_once(d/'raw-receipt.json',{'manifest_sha256':raw_manifest_sha256,'ciphertext_sha256':ciphertext_sha256})
    # No public method marks a row verified: full authenticated raw/terminal/domain
    # integration is still blocked. A receipt is NOT sufficient to start the next row.
