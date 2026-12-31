"""Prospective protected single-batch controller, no public plaintext, no retry.
The old release gate intentionally still blocks *all* dispatch. This module is
not an approved executable release and provides no command-line unlock.
The launch/capture branch is connected to the exact prior runner249, not a simulator stub.
"""
import os,sys,stat,re,zipfile,shutil,subprocess,time
from pathlib import Path,PurePosixPath
from authorization340 import need,sha,canon,obj,digest,CERT,PLAN
from frozen_batch340 import read_plan,write_once
from capture_gate341 import inspect
R=Path(__file__).resolve().parents[1]
LOCKS={'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'official_dataset_rows':0,'Congestion':None,'FutureCongestion':None}
def safe(p):
    q=PurePosixPath(p);need(not q.is_absolute() and q.parts and '..' not in q.parts and q.as_posix()==p and '\\' not in p,'unsafe output path');return q
def fsync_file(p):
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)
def sync_dir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
def seal_files(rawdir,uid):
    need(rawdir.is_dir() and not rawdir.is_symlink(),'raw directory')
    os.chown(rawdir,0,0);os.chmod(rawdir,0o500)
    total=0;m={}
    for f in sorted(rawdir.iterdir()):
        st=f.lstat();need(stat.S_ISREG(st.st_mode) and not f.is_symlink() and st.st_nlink==1 and st.st_uid in (0,uid) and st.st_size<=128*1024**2,'raw file type/owner/size')
        total+=st.st_size;need(total<=1024**3,'raw row size limit')
        os.chown(f,0,0);os.chmod(f,0o400);fsync_file(f)
        m[f.name]={'size':st.st_size,'sha256':digest(f)}
    sync_dir(rawdir);return m
def encrypt_row(work,cipherdir,seq,manifest,cert):
    """Call before semantic validation, preserve even incomplete raw inventory.
    No plaintext outside protected root. No public artifacts except ciphertext/aggregate status.
    """
    need(digest(cert)==CERT,'recipient pin')
    plain=work/'private.zip';cipher=cipherdir/f'row-{seq:02}.cms'
    need(not cipher.exists(),'no retry / cipher exists')
    with zipfile.ZipFile(plain,'x',zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for n in ('intent.json','process.json','raw_manifest.json'):
            f=work/n;need(f.is_file() and not f.is_symlink(),'capture metadata')
            z.write(f,n)
        for n,v in manifest.items():
            f=work/'raw'/safe(n);need(f.stat().st_size==v['size'] and digest(f)==v['sha256'],'raw drift before encryption')
            z.write(f,'raw/'+n)
    os.chmod(plain,0o400);fsync_file(plain)
    temp=work/'capture.cms'
    subprocess.run(['/usr/bin/openssl','cms','-encrypt','-binary','-stream','-aes-256-gcm','-outform','DER','-in',str(plain),'-out',str(temp),str(cert)],check=True,timeout=180,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    need(temp.is_file() and temp.stat().st_size>0,'cipher output')
    os.chmod(temp,0o400);fsync_file(temp)
    with cipher.open('xb') as f,temp.open('rb') as g:
        shutil.copyfileobj(g,f,1024*1024);f.flush();os.fsync(f.fileno())
    os.chmod(cipher,0o444);sync_dir(cipherdir)
    need(digest(cipher)==digest(temp),'cipher copy drift')
    plain.unlink();temp.unlink();sync_dir(work)
    return digest(cipher)
def same_session_abi(r,jail,stage,uid,gid,work,ctx):
    from abi278 import trace
    from probe252 import validate_probe
    from stage278 import verify
    work.mkdir(mode=0o700,exist_ok=False)
    x=r.launch(jail,r.loader_argv(listing=True),None,work/'list.out',work/'list.err',uid,gid);r.validate_exit(x);need(not (work/'list.err').read_bytes(),'loader list stderr')
    mapped=r.map_check((work/'list.out').read_bytes(),stage)
    need('LD_DEBUG' not in r.ENV and r.ENV.get('LD_BIND_NOW')=='1','eager bind')
    r.ENV['LD_DEBUG']='bindings'
    try:x=r.launch(jail,r.loader_argv(['--compileContract']),None,work/'probe.out',work/'probe.err',uid,gid)
    finally:del r.ENV['LD_DEBUG']
    r.validate_exit(x)
    hits,stderr,count=trace((work/'probe.err').read_bytes(),stage['aliases'])
    probe=validate_probe((work/'probe.out').read_bytes(),stderr)
    verify(jail,stage)
    a={**ctx,'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'candidate_sha256':stage['candidate_sha256'],'mapped':mapped,'startup_probe':probe,'loader_debug_sha256':digest(work/'probe.err'),'binding_observations':count,'same_session_startup_abi_pass':True,**LOCKS}
    write_once(work/'ABI341.json',a);return digest(work/'ABI341.json')
