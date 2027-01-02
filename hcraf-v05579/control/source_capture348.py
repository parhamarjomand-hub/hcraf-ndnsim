"""Only the reviewed main delta is allowed after exact v41 source derivation."""
import sys,subprocess
from pathlib import Path
from authorization340 import digest,sha,canon,need,obj
R=Path(__file__).resolve().parents[1]
BEFORE='c9bdc7774c2fcac92ec6d1ebd84790b679a216fc5f051ff42c7a5da16c63f6c5'
AFTER='d7a2b23c4595b17b3aede92d39b68534a55e7752b8ba6ab1600d07ab6f672861'
SOURCE='80362fc09f4575ede5be13b1b361c97435c45d40a96c7c457b9dc824db526c08'
RT='scratch/hcraf-runtime121.cc'
OVERLAY={
 'src/ndnSIM/NFD/daemon/rib/fib-updater.cpp':('fib-updater.patch','ad25055de42e2aebe1fd96db86447163067fcf20d82a77b0ea698420a3baf631','9f30d621652f757103c6034ca1e1b16ae9b281fac8109e9c6d26af25924e6f19'),
 'src/ndnSIM/ndn-cxx/ndn-cxx/mgmt/dispatcher.cpp':('dispatcher.patch','93b8d1e7f20de79d694dcbce3b32b27a0ec76f5f18d2a5988c76ad5475c53803','357df89996b0a2d5cfe96383f88db06ad2edc77924e504de8a4bbc4d3c596a9b')}
ADDED={'hcraf-cs-fixture279.cc':'d1ac0b524595ab60a59fa8da1d52c231043971993ccc68b23421bb2d1ae9f650','hcraf-cs-priority290.cc':'a3548c0bc2d6c9a0372ae34233242e533ce317cf767cc751b00a0710cdc47e18','hcraf-rib-remove-retry291.cc':'e156cde4f9fd22bce542ba648d7e0f57b8fbd4ccd8c85edf52a82a15fcf6fb30'}
def inventory(tree):
    from rng_inventory291 import inventory as scan
    x=scan(tree)['source_files'];need(len(x) in (4020,4023,4026),'source count')
    return x
def verify_legacy_files(x):
    need(x[RT]==AFTER,'capture source postimage')
    need(len(x)==4023,'final source count')
    base=dict(x);base[RT]=BEFORE
    for n,(_,b,a) in OVERLAY.items():
        need(x.get(n)==a,'provider postimage');base[n]=b
    for n,a in ADDED.items():
        need(base.pop('scratch/'+n,None)==a,'fixture postimage')
    need(sha(canon(base)+b'\n')==SOURCE,'provider source drift')
    return {'source_count':len(x),'source_inventory_sha256':sha(canon(x)+b'\n'),'v41_source_inventory_reconstructed_sha256':SOURCE,'candidate_runtime_sha256':AFTER,'files':x}
def install_legacy(tree):
    x=inventory(tree);need(len(x)==4020 and x[RT]==BEFORE and sha(canon(x)+b'\n')==SOURCE,'locked v41 preimage')
    q=R/'source/PROPOSED_G3_MAIN_ONLY_REVIEW.patch'
    need(digest(q)=='d49bb5fc201b66eb30238a5bb0c777b3fd1173a742ac3790f2774720133853ce','main-only patch pin')
    subprocess.run(['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(q)],cwd=tree,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    need(digest(tree/RT)==AFTER,'candidate source pin')
    for n,(patch,b,a) in OVERLAY.items():
        need(x[n]==b and digest(tree/n)==b,'provider preimage')
        subprocess.run(['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(R/'source/samebuild'/patch)],cwd=tree,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        need(digest(tree/n)==a,'provider postimage')
    for n,a in ADDED.items():
        data=(R/'source/samebuild'/n).read_bytes();need(sha(data)==a,'fixture pin')
        with (tree/'scratch'/n).open('xb') as f:f.write(data)
    expected={**x,RT:AFTER,**{n:a for n,(_,_,a) in OVERLAY.items()},**{'scratch/'+n:a for n,a in ADDED.items()}}
    y=verify_legacy_files(inventory(tree));need(y['files']==expected,'exact joint source delta')
    return y

# The exact 4023-file provider was fully compiled in run 53283243673.
# The three new, independent scratch fixture mains are not provider modifications.
WARMUP='e55bf6b8b463be03b73e592307d78bff00f1a69eb02acd84826de3df076c4cb4'
PROVIDER='e7d5151709e2e68d8c3ac2885a511022b10a425eb8c7d1b5920e3ddf7f29b344'
RUNTIME='5aa58caa418507427ab29a7de24abb13343930ab4c1d27ccf632f6dc3694ed83'
PATCH_PIN='450f89eefc44fed4055e4fc86735fc2b8e25fc8434a5c31bbe4a68bf5f9f4d0b'
PINS_PIN='0a3f8ad72f397fa53787d562cfc8e8d593524d061e7b99284e7881af43872948'
NAMES=('hcraf-g3-teardown-fixture','hcraf-g3-physical-attribute-fixture','hcraf-g3-cross-layer-fixture')
def extras():
    return {'scratch/'+n+'.cc':digest(R/'source/fixtures'/(n+'.cc')) for n in NAMES}
def integrated_pins():
    q=R/'source/INTEGRATED_PINS.json'
    need(digest(q)==PINS_PIN and digest(R/'source/ALL18.patch')==PATCH_PIN,'v78 patch exact')
    p=obj(q.read_bytes())
    need(len(p)==18 and p[RT]['after']==RUNTIME,'v78 source pins')
    return p
def verify_files(x,pins,added):
    need(len(x)==4026 and len(added)==3 and len(pins)==18 and x.get(RT)==RUNTIME,'combined source count/main')
    base=dict(x)
    for n,h in added.items():need(base.pop(n,None)==h,'independent fixture source drift')
    need(len(base)==4023 and sha(canon(base)+b'\n')==PROVIDER,'full previously compiled provider inventory')
    old=dict(base)
    for n,v in pins.items():
        need(old.get(n)==v['after'],'integrated postimage drift');old[n]=v['before']
    need(sha(canon(old)+b'\n')==WARMUP,'legacy reconstructed Warmup provider inventory')
    v=verify_legacy_files(old)
    return {'source_count':len(x),'source_inventory_sha256':sha(canon(x)+b'\n'),
            'provider_source_inventory_sha256':PROVIDER,'v41_source_inventory_reconstructed_sha256':v['v41_source_inventory_reconstructed_sha256'],
            'candidate_runtime_sha256':RUNTIME,'added_fixture_source_sha256':added,'files':x}
def verify(tree):
    return verify_files(inventory(tree),integrated_pins(),extras())
def install(tree):
    prior=install_legacy(tree)
    x=prior['files'];need(len(x)==4023 and sha(canon(x)+b'\n')==WARMUP,'exact legacy Warmup preimage')
    pins=integrated_pins()
    need(all(x.get(n)==v['before'] for n,v in pins.items()),'exact all18 preimages')
    cmd=['/usr/bin/patch','--batch','--forward','--fuzz=0','-p1','-i',str(R/'source/ALL18.patch')]
    for more in (['--dry-run'],[]):
        subprocess.run(cmd+more,cwd=tree,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    expected={**x,**{n:v['after'] for n,v in pins.items()}}
    need(inventory(tree)==expected and sha(canon(expected)+b'\n')==PROVIDER,'exact v78 compiled postimage')
    e=extras()
    for n,h in e.items():
        need(n not in expected,'fixture collision')
        with (tree/n).open('xb') as f:f.write((R/'source/fixtures'/Path(n).name).read_bytes())
        expected[n]=h
    v=verify(tree);need(v['files']==expected,'combined exact source and added fixtures')
    return v
