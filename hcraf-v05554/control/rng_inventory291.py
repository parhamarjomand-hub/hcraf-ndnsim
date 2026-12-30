"""Conservative source candidate inventory, not evidence of complete runtime ownership."""
import re,hashlib,pathlib,json,sys
PATTERN=re.compile(rb'\b(?:RandomVariableStream|RngStream|RngSeedManager|(?:Uniform|Normal|Exponential|Constant|Bernoulli|Gamma|LogNormal|Pareto|Weibull|Triangular|Empirical|Sequential|Deterministic|Zipf|Zeta)RandomVariable|SetStream|AssignStreams|GetInteger|GetValue|RandU01|GetNextStreamIndex|mt19937|RAND_bytes|random_device|random::(?:generate|SecureRandom)|GetSeed|GetRun)\b')
def inventory(tree):
    files={};sites=[];count=0
    for root in ('src','scratch'):
        base=pathlib.Path(tree)/root
        if not base.is_dir():raise ValueError('missing source root')
        for p in sorted(base.rglob('*')):
            if not p.is_file() or p.is_symlink() or p.suffix not in ('.cc','.cpp','.cxx','.h','.hpp','.c','.ipp'):continue
            rel=str(p.relative_to(tree));b=p.read_bytes()
            files[rel]=hashlib.sha256(b).hexdigest()
            for i,line in enumerate(b.splitlines(),1):
                m=PATTERN.findall(line)
                if m:sites.append([rel,i,sorted({v.decode('ascii') for v in m}),hashlib.sha256(line).hexdigest()])
    if not files or not sites:raise ValueError('empty RNG inventory')
    return {'status':'STATIC_CANDIDATE_SITES_ONLY_NOT_FULL_NS3_RNG_OWNER_INVENTORY','file_count':len(files),'source_files':files,'candidate_sites':sites,'runtime_owner_coverage_complete':False,'security_scope_accepted':False,'G3_accepted':False}
if __name__=='__main__':
    d=inventory(pathlib.Path(sys.argv[1]));p=pathlib.Path(sys.argv[2])
    with p.open('x') as out:json.dump(d,out,separators=(',',':'),sort_keys=True)
