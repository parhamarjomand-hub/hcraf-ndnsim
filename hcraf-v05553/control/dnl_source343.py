"""Capture exact current-build DNL source for independent limited expiry review.
No regex, source hash or lack of a token establishes N/A automatically.
"""
import hashlib,json,sys
from pathlib import Path
CPP_SHA='bf1049222bfe6ab31928bd2707dc32d1fbc314489ac64c1a22cc61689d19be90'
REL=Path('src/ndnSIM/NFD/daemon/table')
def capture(tree,out):
    need=lambda x,m: None if x else (_ for _ in ()).throw(ValueError(m))
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    files={}
    for n in ('dead-nonce-list.cpp','dead-nonce-list.hpp'):
        p=tree/REL/n;need(p.is_file() and not p.is_symlink(),'DNL source missing or symlink')
        b=p.read_bytes();need(len(b)>0,'empty source')
        with (out/n).open('xb') as f:f.write(b)
        files[str(REL/n)]=hashlib.sha256(b).hexdigest()
    cpp=files[str(REL/'dead-nonce-list.cpp')]
    receipt={'current_build_dnl_files':files,'cpp_matches_previous_reviewed_candidate':cpp==CPP_SHA,'header_review_required':True,'exact_source_review_required':True,'per_entry_expiry_na_approved':False,'G3_accepted':False}
    with (out/'DNL_CURRENT_SOURCE343.json').open('x') as f:json.dump(receipt,f,indent=2,sort_keys=True)
    return receipt
if __name__=='__main__':
    print(json.dumps(capture(Path(sys.argv[1]),Path(sys.argv[2])),sort_keys=True))
