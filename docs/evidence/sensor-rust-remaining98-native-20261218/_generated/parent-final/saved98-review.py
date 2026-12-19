"""Independent saved complete native98 review; no evaluator, decoder-under-test or oracle."""
from pathlib import Path
import hashlib,json,math,struct,collections
BASE=Path('/tmp/oba-sensor-remaining98-native-tests-precall-20261218')
ACTUAL=BASE/'first/sensor-remaining-ninety-eight'
FIXTURE=Path('/tmp/oba-sensor-remaining98-source-precall-20261218')
CASES=json.loads((FIXTURE/'MANIFEST.json').read_bytes())['cases']
rows=[json.loads(s.split('\t',1)[1]) for s in (ACTUAL/'stdout').read_text().splitlines() if s.startswith('OBA_SENSOR_REMAINING_ACTUAL\t')]
assert len(CASES)==98 and len(rows)==392
assert [(r['caseId'],r['phase']) for r in rows]==[(c['caseId'],p) for c in CASES for p in ['input','complete-return','serialized-return','comparison']]

def bits(v):return struct.pack('>d',float(v)).hex()

def unpack(node):
 kind=node['kind']
 if kind=='Null':return None
 if kind=='Boolean':assert type(node['value']) is bool;return node['value']
 if kind=='String':assert type(node['value']) is str;return node['value']
 if kind=='Array':return [unpack(v) for v in node['values']]
 if kind=='Object':
  names=[x['key'] for x in node['entries']];assert len(names)==len(set(names))
  return {x['key']:unpack(x['value']) for x in node['entries']}
 assert kind=='Number'
 lexical=node['lexeme'];assert bits(float(lexical))==node['binary64Bits']
 return int(lexical) if node['integer'] else float(lexical)

def compare(a,b,legacy=False,path=''):
 if type(a) in (int,float) and type(b) in (int,float):
  if not legacy:assert type(a) is type(b),path
  if not legacy and type(a) is int:assert a==b,path;return
  assert math.isfinite(float(a)) and math.isfinite(float(b)),path
  if bits(a)==bits(b):return
  if legacy and path.rsplit('/',1)[-1] in ['fault_hours','covered_hours','silence_hours']:
   assert not (a==0 and b==0),path
   assert abs(a-b)<=1e-12,path
   return
  raise AssertionError((path,a,b,'binary64'))
 assert type(a) is type(b),(path,type(a),type(b))
 if type(a) is dict:
  assert a.keys()==b.keys(),(path,a.keys(),b.keys())
  for k in a:compare(a[k],b[k],legacy,path+'/'+k.replace('~','~0').replace('/','~1'))
 elif type(a) is list:
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,legacy,path+'/'+str(i))
 else:assert a==b,(path,a,b)

refusals=[];policy=collections.Counter();families=collections.Counter()
for i,c in enumerate(CASES):
 inp,raw,serialized,comp=rows[i*4:i*4+4]
 data={}
 for field in ['request','expected']:
  ref=c['files'][field];copied=Path(ref['path']).read_bytes();original=Path(ref['original']).read_bytes()
  assert copied==original and hashlib.sha256(copied).hexdigest()==ref['sha256']
  data[field]=copied
 assert inp['actual']['rawUtf8'].encode()==data['request']
 assert inp['actual']['requestSha256']==hashlib.sha256(data['request']).hexdigest()
 assert inp['actual']['expectedSha256']==hashlib.sha256(data['expected']).hexdigest()
 assert inp['actual']['constructorRuntimePolicy']=={'integerDecimalDigits':4300,'wireIntegerCap':False}
 assert raw['actual']['variant']=='Owned'
 whole=unpack(raw['actual']['body']);wire=json.loads(serialized['actual']['jsonUtf8'])
 compare(whole,wire)
 compare(wire,json.loads(data['expected']),c['handHours'])
 assert comp['actual']=={'error':None}
 policy['original44' if c['handHours'] else 'additional80_strict']+=1
 request=json.loads(data['request']);families[request['ruleId']]+=1
 if 'sourceRefusal' in wire:
  refusals.append(c['caseId']);assert 'results' not in wire
assert len(refusals)==3
assert json.loads((ACTUAL/'exit.json').read_bytes())=={'exitCode':0}
for n in ['before-custody.json','post-custody.json']:
 d=json.loads((ACTUAL/n).read_bytes());assert len(d)==12 and all(d.values())
assert (ACTUAL/'stderr').read_bytes()==b''
assert json.loads((BASE/'first/complete.json').read_bytes())['cases']==98
receipt=dict(result='PASS_SAVED98',cases=98,rawPhases=392,families=dict(families),comparisonPolicies=dict(policy),wholeTaggedReturnToSerializedStrictTypesAndBinary64=True,fullOriginalEnvelopesAndRequestsAuthenticated=True,originalEscapingOutcomes=refusals,allTwelveBeforeAfterGuardsTrue=True,stdoutSHA256=hashlib.sha256((ACTUAL/'stdout').read_bytes()).hexdigest(),newNativeOrSourceCalls=0,scope='These98 complete original cases only; oldSPIKE26/profiles and wider domains retain their explicit source epochs and admission holds')
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
