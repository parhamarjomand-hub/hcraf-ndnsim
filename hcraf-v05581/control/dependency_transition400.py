"""Prospective, capture-only, bounded per-ELF transition control. No research authorization."""
import re
from pathlib import Path
from authorization340 import need,sha,canon,digest,obj
from frozen_batch340 import write_once
R=Path(__file__).resolve().parents[1]
POLICY_FILE=R/'evidence/DEPENDENCY_POLICY400.json'
SCHEMA='V400_BOUNDED_DIRECT_ELF_TRANSITIONS'
ELF_PREFIX='binary/'
ALLOWED_ORIGINS=(
    'candidate.elf',
    'build_libraries/libns3.35-core-debug.so',
    'build_libraries/libns3.35-ndnSIM-debug.so',
    'build_libraries/libns3.35-network-debug.so',
    'build_libraries/libns3.35-point-to-point-debug.so',
)
KEYS={'needed','soname','search_paths','search_path_tags'}
def load_policy():
    p=obj(POLICY_FILE.read_bytes())
    need(p['schema']==SCHEMA and tuple(p['changed_source_elf_members'])==ALLOWED_ORIGINS,'reviewed origin scope')
    need(p['source_patch_sha256']=='450f89eefc44fed4055e4fc86735fc2b8e25fc8434a5c31bbe4a68bf5f9f4d0b','reviewed source patch')
    need(p['new_provider_allowed'] is False and p['scientific_acceptance'] is False and p['require_same_session_abi'] is True and p['unexplained_change_stops'] is True,'policy boundaries')
    return p
def snapshot(old,current,inventory,prior_aliases,ctx,policy_sha):
    """Record complete current graph and per-object delta even before the strict gate."""
    changes=[]
    for n in sorted(set(old)&{k[len(ELF_PREFIX):] for k in current if k.startswith(ELF_PREFIX)}):
        a=old[n];b=current[ELF_PREFIX+n]
        changes.append({'member':n,'old_needed':a['needed'],'new_needed':b['needed'],
                        'added':sorted(set(b['needed'])-set(a['needed'])),
                        'removed':sorted(set(a['needed'])-set(b['needed'])),
                        'old_soname':a['soname'],'new_soname':b['soname']})
    return {'schema':SCHEMA,**ctx,'policy_sha256':policy_sha,
            'old_dynamic_sha256':sha(canon(old)),
            'prior_aliases_sha256':sha(canon(prior_aliases)),
            'inventory':inventory,'current_dynamic':current,'members':changes,
            'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0}
def validate(report,old,aliases,closure):
    """Require unchanged full closure, identical SONAMEs and exact known objects."""
    need(set(report['current_dynamic'])==set(closure),'exact historical closure')
    current=report['current_dynamic']
    need(set(old)=={n[len(ELF_PREFIX):] for n in current if n.startswith(ELF_PREFIX)} and len(old)==41,'exact historical ELF membership')
    need(len(aliases)==72 and len(closure)==73 and set(aliases.values())==set(closure)-{'binary/candidate.elf'},'exact alias membership')
    need(report['old_dynamic_sha256']==sha(canon(old)) and report['prior_aliases_sha256']==sha(canon(aliases)),'historical graph identity')
    rebuilt=snapshot(old,current,report['inventory'],aliases,{k:report[k] for k in ('run_id','commit','attempt')},report['policy_sha256'])
    need(rebuilt==report,'exact graph snapshot')
    for n,v in current.items():
        need(set(v)==KEYS and not v['search_paths'] and not v['search_path_tags'],'unapproved search path '+n)
        need(len(v['needed'])==len(set(v['needed'])) and all(k in aliases for k in v['needed']),'unresolved or duplicate NEEDED '+n)
    changed=[]
    for row in report['members']:
        n=row['member']
        need(row['old_soname']==row['new_soname'],'SONAME drift '+n)
        if not row['added'] and not row['removed']:continue
        need(n in ALLOWED_ORIGINS,'unreviewed changed ELF object '+n)
        need(all(k in aliases and aliases[k]!='binary/'+n for k in row['added']+row['removed']),'unreviewed dependency endpoint '+n)
        changed.append(row)
    return changed
def eager_evidence(report,hits,aliases,abi,ctx,stage_sha,readelf_version_needs=None):
    """Validate observed bindings after same-session eager ABI; no synthetic evidence."""
    need(all(report[k]==ctx[k] and abi[k]==ctx[k] for k in ctx),'same session identity')
    need(abi.get('same_session_startup_abi_pass') is True and abi['candidate_sha256']==report['inventory']['binary/candidate.elf'],'same-session ABI/ELF')
    known=set(aliases.values())|{'binary/candidate.elf','linux-vdso.so.1'}
    edges={}
    for (src,sym,ver),providers in hits.items():
        need(src in known and bool(providers) and set(providers)<=known,'outside pinned providers')
        for dst in providers:edges[src,dst]=edges.get((src,dst),0)+1
    selected=[]
    for row in report['members']:
        if not row['added'] and not row['removed']:continue
        src='binary/'+row['member']
        need(row['member'] in ALLOWED_ORIGINS,'unreviewed changed object')
        for typ in ('added','removed'):
            for name in row[typ]:
                dst=aliases[name];count=edges.get((src,dst),0)
                # An added edge must either be observed in actual eager bindings,
                # or be declared by readelf VERNEED for the exact same staged ELF.
                # If neither exists, do not treat it as explained.
                version_need=bool(readelf_version_needs and name in readelf_version_needs.get(src,[]))
                selected.append({'member':row['member'],'change':typ,'needed':name,'provider':dst,'actual_binding_keys':count,'version_needed':version_need,'explained':typ=='removed' or count>0 or version_need})
    return {'schema':SCHEMA+'_SAME_SESSION_ABI',**ctx,'stage_sha256':stage_sha,
            'candidate_sha256':abi['candidate_sha256'],'loader_debug_sha256':abi['loader_debug_sha256'],
            'policy_sha256':report['policy_sha256'],'dependency_snapshot_sha256':sha(canon(report)),
            'changes':selected,'all_added_edges_explained':all(x['explained'] for x in selected),
            'scientific_acceptance':False,'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0}
def version_needs(text):
    """Only File entries from the explicit version-needs section."""
    active=False;names=[]
    for l in text.splitlines():
        if l.startswith('Version needs section '):active=True;continue
        if re.match(r'^Version (symbols|definition) section ',l):active=False
        if active:
            m=re.search(r'\bFile: ([A-Za-z0-9_.+\-]+)\s+Cnt:',l)
            if m:names.append(m.group(1))
    return sorted(set(names))
