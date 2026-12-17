"""Read frozen seven postimages and independently invert metadata only; no validator/evaluator."""
from pathlib import Path
import json,hashlib,copy
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
P=R/'docs/evidence/r-screening-admission-20261217/_generated'
O=Path('/tmp/oba-r-six-admission-source-peer-20261217')
rows=json.loads((P/'proposal.json').read_bytes());assert len(rows)==7
sha=lambda b:hashlib.sha256(b).hexdigest()
RULES={'openfdd.ahu-ducthi':'AHU-DUCTHI','openfdd.ahu-satdev':'AHU-SATDEV','openfdd.ahu-simul':'AHU-SIMUL','openfdd.cmd-1':'CMD-1','openfdd.dmp-1':'DMP-1','openfdd.vlv-1':'VLV-1'}
PATH='packages/r/R/screening-engine.R';old={};new={};pins={}
for r in rows:
 name=r['path'];a=(P/'before'/name).read_bytes();b=(P/'proposed'/name).read_bytes()
 assert sha(a)==r['beforeSha256'] and sha(b)==r['afterSha256'] and r['canonicalApplied'] is False
 assert (R/name).read_bytes()==a
 old[name]=json.loads(a);new[name]=json.loads(b);pins[name]={'before':sha(a),'proposed':sha(b)}
def member(text,start,key):
 at=start+1
 while True:
  while text[at].isspace() or text[at]==',':at+=1
  name,at=json.JSONDecoder().raw_decode(text,at)
  while text[at].isspace():at+=1
  assert text[at]==':';at+=1
  while text[at].isspace():at+=1
  left=at;_,end=json.JSONDecoder().raw_decode(text,at)
  if name==key:return left,end
  at=end

def masked(body):
 text=body.decode();start=next(i for i,c in enumerate(text) if not c.isspace())
 rev=member(text,start,'revision');imp=member(text,start,'implementations');r=member(text,imp[0],'r')
 for left,right in sorted([rev,r],reverse=True):text=text[:left]+'METADATA_VALUE'+text[right:]
 return text.encode()
for rule in RULES:
 name=f'rules/openfdd/{rule[8:]}/card.yaml';a=old[name];b=new[name]
 assert b['id']==a['id']==rule and b['revision']==a['revision']+1
 assert b['implementations']['r']['status']=='implemented' and b['implementations']['r']['path']==PATH
 assert b['implementations']['r']['expressible'] is True and b['implementations']['r']['reason'] is None
 assert set(b['implementations']['r'])==set(a['implementations']['r'])
 inverse=copy.deepcopy(b);inverse['revision']=a['revision'];inverse['implementations']['r']=a['implementations']['r'];assert inverse==a
 assert masked((P/'before'/name).read_bytes())==masked((P/'proposed'/name).read_bytes())
