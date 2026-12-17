"""Read frozen seven postimages and independently invert metadata only; no validator/evaluator."""
from pathlib import Path
import json,hashlib,copy
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
P=R/'docs/evidence/r-screening-admission-20261217/_generated'
O=Path('/tmp/oba-r-six-admission-source-peer-20261217')
ledger=json.loads((P/'proposal.json').read_bytes());rows=ledger['postimages'];assert len(rows)==13
sha=lambda b:hashlib.sha256(b).hexdigest()
RULES={'openfdd.ahu-ducthi':'AHU-DUCTHI','openfdd.ahu-satdev':'AHU-SATDEV','openfdd.ahu-simul':'AHU-SIMUL','openfdd.cmd-1':'CMD-1','openfdd.dmp-1':'DMP-1','openfdd.vlv-1':'VLV-1'}
PATH='packages/r/R/screening-engine.R';old={};new={};pins={}
for r in rows:
 name=r['path'];a=(P/'before'/name).read_bytes();b=(P/'proposed'/name).read_bytes()
 assert sha(a)==r['beforeSha256'] and sha(b)==r['afterSha256'] and r['canonicalApplied'] is False
 assert (R/name).read_bytes()==a
 old[name]=a.decode() if name.endswith('.md') else json.loads(a);new[name]=b.decode() if name.endswith('.md') else json.loads(b);pins[name]={'before':sha(a),'proposed':sha(b)}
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
def branches(value):
 found=[]
 if type(value) is dict:
  condition=value.get('if',{}).get('properties',{}).get('pipeline',{})
  if condition.get('required')==['sourceScreening']:found.append(value['then'])
  for child in value.values():found+=branches(child)
 elif type(value) is list:
  for child in value:found+=branches(child)
 return found
schema='spec/rule-card.schema.json';before=old[schema];after=copy.deepcopy(new[schema])
bo=branches(before);bn=branches(after);assert len(bo)==len(bn)==1
old_r=bo[0]['properties']['implementations']['properties']['r'];r=bn[0]['properties']['implementations']['properties']['r']
assert r['oneOf'][0]==old_r and r['oneOf'][1]=={'properties':{'status':{'enum':['implemented','verified']},'path':{'const':PATH}}}
pair=bn[0]['allOf'].pop();assert pair['if']['properties']['implementations']['properties']['r']['properties']['status']['enum']==['implemented','verified']
assert {(x['properties']['id']['const'],x['properties']['pipeline']['properties']['sourceScreening']['properties']['sourceRuleId']['const']) for x in pair['then']['oneOf']}==set(RULES.items())
bn[0]['properties']['implementations']['properties']['r']=copy.deepcopy(old_r)
reverse=after['allOf'].pop();assert reverse['if']['required']==['implementations']
assert reverse['if']['properties']['implementations']['properties']['r']['properties']['path']['const']==PATH
assert reverse['then']['properties']=={'id':{'enum':list(RULES)},'family':{'const':'openfdd'},'pipeline':{'required':['sourceScreening']}}
assert after==before
assert (json.dumps(after,separators=(',',':'),ensure_ascii=False)+'\n').encode()==(P/'before'/schema).read_bytes()
import ast
script=R/'scripts/r_screening_admission.py';constants={}
for n in ast.parse(script.read_bytes()).body:
 if isinstance(n,ast.Assign):
  try:constants[n.targets[0].id]=ast.literal_eval(n.value)
  except (ValueError,AttributeError):pass
assert sha((P/'proposal.json').read_bytes())==constants['PROPOSAL_SHA']
canon=json.dumps(new[schema],sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
assert sha(canon)==constants['SCHEMA_AFTER']
for name,digest in constants['CARD_AFTER'].items():assert pins[name]['proposed']==digest
for rule in RULES:
 name=f'rules/openfdd/{rule[8:]}/notes.md';a=old[name];b=new[name]
 assert a.count(constants['NOTES_BEFORE'])==1 and b==a.replace(constants['NOTES_BEFORE'],constants['NOTES_AFTER'])
 assert a.split('### Current native admission')[0]==b.split('### Current native admission')[0]
 assert 'All six language capabilities remain unavailable' in b
result={'decision':'SOURCE/PINNED METADATA CLEAR','frozenPaths':13,'cardsOnlyRCapabilityAndRevision':6,'rawOutsideThoseTwoValuesExact':True,'notesOnlyCurrentAvailabilityParagraph':6,'historicalNotesPreserved':True,'schemaExactRawInverse':True,'sixIdSourcePairsExact':True,'reversePathGuard':True,'strictFullDocumentAndCardCustodyPreimages':True,'canonicalUnchanged':True,'pins':pins,'sourcePins':{p:sha((R/p).read_bytes()) for p in ['scripts/r_screening_admission.py','conformance/tests/test_r_screening_admission.py']},'limits':['No validator/test/evaluator execution by reviewer.','First seven-path unexecuted checker retained; Root proposal expanded to13before any review run.','Schema/card/notes application, mirrors/currentactualreports and CHWv3 migration still Root-owned/staged separately.']}
(O/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS13frozenhashes;6cards exactoutsideR+revision;6noteshistory/currentparagraph; rawschema inverse+pairing+strictcustodypins; no calls')
