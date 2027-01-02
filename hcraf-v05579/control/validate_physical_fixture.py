"""Exact expected generic + typed event order for revised isolated prospective fixture."""
import argparse,hashlib,json,re
from pathlib import Path
TYPED=[
 ('DEVICE','PointToPointNetDevice::HcrafSetAttrAddress'),
 ('DEVICE','PointToPointNetDevice::HcrafSetAttrDataRate'),
 ('DEVICE','PointToPointNetDevice::HcrafSetAttrInterframeGap'),
 ('DEVICE','PointToPointNetDevice::HcrafSetAttrReceiveErrorModel'),
 ('CHANNEL','PointToPointChannel::HcrafSetAttrDelay'),
]
GENERIC=('ObjectBase::SetAttribute','ObjectBase::DoSet')
EXPECTED=[]
for label,name in TYPED:
 # Two public set calls (change and restore), each has outer + generic + typed;
 # then two raw accessor Set calls with typed marker only.
 for _ in range(2):
  EXPECTED.extend([(label,0,GENERIC[0]),(label,0,GENERIC[1]),(label,1,name)])
 EXPECTED.extend([(label,1,name),(label,1,name)])
EXPECTED.append(('NODE',1,'Node::DoDispose'))
def require(ok,m):
 if not ok:raise ValueError(m)
def ptr(s):return bool(re.fullmatch(r'0x[0-9a-fA-F]+',s)) and int(s,16)>0
def validate(b,exit_code):
 require(type(exit_code) is int and exit_code==0,'failed process')
 lines=b.decode('utf-8',errors='strict').splitlines()
 scope=[(i,l) for i,l in enumerate(lines) if l.startswith('G3P_SCOPE,')]
 require([l for _,l in scope]==['G3P_SCOPE,BEGIN','G3P_SCOPE,END','G3P_SCOPE,RETURN'],'scope cardinality/order')
 start,end,terminal=[i for i,_ in scope]
 owners={}
 for i,l in enumerate(lines):
  if not l.startswith('G3P_OWNER,'):continue
  parts=l.split(',');require(i<start and len(parts)==4,'owner record location/format')
  _,label,base,derived=parts;require(label in ('DEVICE','CHANNEL','NODE') and label not in owners and ptr(base) and ptr(derived),'owner identity')
  owners[label]=(int(base,16),int(derived,16))
 require(set(owners)=={'DEVICE','CHANNEL','NODE'},'missing owner')
 require(all(not(set(owners[a])&set(owners[c])) for a in owners for c in owners if a!=c),'cross-owner alias')
 require(not any(l.startswith('V123_MUTATION,') for l in lines[:start]+lines[end+1:]),'active marker outside scope')
 actual=[]
 for i in range(start+1,end):
  l=lines[i]
  if l.startswith('V163_MUTATOR_ENTRY,'):
   p=l.split(',');require(len(p)==3 and ptr(p[2]),'entry format')
   name,address=p[1:];require(i+1<end and lines[i+1]=='V123_MUTATION,'+name,'entry without matching active marker')
   actual.append((name,int(address,16)))
  elif l.startswith('V123_MUTATION,'):
   n=l.split(',',1)[1];require(i>start+1 and lines[i-1].startswith('V163_MUTATOR_ENTRY,'+n+','),'orphan active marker')
 expected=[(name,owners[label][which]) for label,which,name in EXPECTED]
 require(actual==expected,'missing, extra, reordered or wrong-owner events')
 require(len(actual)==41,'expected 41 paired entries')
 return {'status':'PROSPECTIVE_ISOLATED_ATTRIBUTE_MARKER_CHECK_PASS','trace_sha256':hashlib.sha256(b).hexdigest(),'public_set_operations':10,'raw_accessor_set_operations':10,'generic_marker_pairs':20,'typed_attribute_marker_pairs':20,'node_dispose_marker_pairs':1,'total_paired_entries':len(actual),'G3_accepted':False,'F3_ready':False,'GO_FREEZE':False,'training_ready':False,'official_rows':0,'limitation':'Checks matched trace and exit of fixture whose actual code asserts values. Not historical coverage, G3 acceptance or scientific release.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stderr',type=Path);p.add_argument('--exit-code',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(validate(a.stderr.read_bytes(),a.exit_code),indent=2)+'\n')
