"""Saved data only. No Source/candidate imports, pickle loads or subprocesses."""
from pathlib import Path
from dataclasses import dataclass
from fractions import Fraction
import hashlib,json,math,struct

ROOT=Path('/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218')
OUT=Path('/tmp/oba-sensor-fingerprint24-author-saved-review-20261218')
FIRST=ROOT/'first/sensor-fingerprint-twenty-four'
@dataclass(frozen=True)
class N:
 token:str
 integer:bool

def unique(pairs):
 result={}
 for k,v in pairs:
  assert k not in result,k
  result[k]=v
 return result

def load(raw):
 return json.loads(raw,parse_int=lambda s:N(s,True),parse_float=lambda s:N(s,False),object_pairs_hook=unique)

def bits(token):return struct.pack('>d',float(token)).hex()
count=0

def typed(value):
 global count
 kind=value['kind']
 if kind=='Null':return None
 if kind in ('Boolean','String'):return value['value']
 if kind=='Number':
  count+=1
  assert type(value['integer'])is bool
  assert value['binary64Bits']==bits(value['lexeme'])
  if value['integer']:int(value['lexeme'])
  return N(value['lexeme'],value['integer'])
 if kind=='Array':return[typed(v)for v in value['values']]
 if kind=='Object':return unique([(v['key'],typed(v['value']))for v in value['entries']])
 raise AssertionError(kind)

def exact(a,b):
 assert type(a)is type(b),(a,b)
 if isinstance(a,N):
  assert a.integer==b.integer,(a,b)
  assert int(a.token)==int(b.token)if a.integer else bits(a.token)==bits(b.token),(a,b)
 elif isinstance(a,list):
  assert len(a)==len(b)
  for x,y in zip(a,b):exact(x,y)
 elif isinstance(a,dict):
  assert a.keys()==b.keys()
  for k in a:exact(a[k],b[k])
 else:assert a==b,(a,b)

def numeric(value):
 if type(value)is bool:return Fraction(int(value))
 if isinstance(value,N):
  if value.integer:return Fraction(int(value.token))
  actual=float(value.token);assert math.isfinite(actual),'outside declared finite-key packet'
  return Fraction(*actual.as_integer_ratio())
 return None

def keyeq(a,b):
 if a is None or b is None:return a is b
 an,bn=numeric(a),numeric(b)
 if an is not None and bn is not None:return an==bn
 return type(a)is str and type(b)is str and a==b

def keytag(value):
 if value is None:return{'kind':'None'}
 if type(value)is bool:return{'kind':'Boolean','value':value}
 if type(value)is str:return{'kind':'String','value':value}
 assert isinstance(value,N)
 return{'kind':'Integer','decimal':str(int(value.token))}if value.integer else{'kind':'Float','binary64Bits':bits(value.token)}

def construct(pairs):
 result=[]
 for key,value in pairs:
  for i,(prior,_)in enumerate(result):
   if keyeq(prior,key):result[i]=(prior,value);break
  else:result.append((key,value))
 return result

raw=(FIRST/'stdout').read_bytes()
records=[json.loads(line.split(b'\t',1)[1],object_pairs_hook=unique)for line in raw.splitlines()if line.startswith(b'OBA_SENSOR_FINGERPRINT_ACTUAL\t')]
manifest=json.loads((ROOT/'controls-membership.json').read_bytes())
expected_phases=[(c['caseId'],p)for c in manifest['cases']for p in c['phases']]
assert[(r['caseId'],r['phase'])for r in records]==expected_phases and len(records)==260
assert b'test result: ok. 1 passed; 0 failed;'in raw
assert(FIRST/'stderr').read_bytes()==b''
assert json.loads((FIRST/'exit.json').read_bytes())=={'exitCode':0}
for name in ('before-custody.json','post-custody.json'):
 guards=json.loads((FIRST/name).read_bytes());assert len(guards)==13 and all(v is True for v in guards.values())
accepted=[]
for case in manifest['cases']:
 phases={r['phase']:r['actual']for r in records if r['caseId']==case['caseId']}
 for field in ('request','expected'):
  pin=case['files'][field];data=Path(pin['path']).read_bytes()
  assert hashlib.sha256(data).hexdigest()==pin['sha256']and len(data)==pin['bytes']
 request_raw=Path(case['files']['request']['path']).read_bytes()
 expected_raw=Path(case['files']['expected']['path']).read_bytes()
 assert phases['input']['rawUtf8'].encode()==request_raw
 assert phases['input']['requestSha256']==hashlib.sha256(request_raw).hexdigest()
 assert phases['input']['expectedSha256']==hashlib.sha256(expected_raw).hexdigest()
 request,expected=load(request_raw),load(expected_raw)
 assert phases['parsed']['variant']=='Ok'
 exact(typed(phases['parsed']['body']),request)
 assert phases['constructed']['variant']=='Ok'
 entries=phases['constructed']['body']['entries'];independent=construct(request['pairs'])
 assert len(entries)==len(independent)
 for actual,(key,value)in zip(entries,independent):
  assert actual['key']==keytag(key)
  exact(typed(actual['value']),value)
 assert phases['resolved']['variant']=='Ok'
 for entry in phases['resolved']['body']['values']:
  v=entry['value']
  if v['variant']=='Raw':typed(v['body'])
  else:assert len(v['binary64Bits'])==16
 if expected['kind']=='ConfirmationException':
  assert phases['delay']=={'variant':'Err','completeTypedDebug':'Type("NoneType")'}
  actual=typed(phases['escape']['completeEnvelope'])
  wanted={'profileId':'openfdd-sv-range-pandas-16b34032-v1',
          'policyId':'openfdd-sensor-sweeps-16b34032-pandas-product-v1',
          'sourceRefusal':{k:expected[k]for k in ('sourceType','phase','message')}}
  exact(actual,wanted)
  assert phases['escape']['safeAndFingerprintReached']is False
 else:
  assert phases['delay']['variant']=='Ok'
  for phase in ('direct-safe','record'):assert phases[phase]['variant']=='Ok'
  direct=typed(phases['direct-safe']['body']);record=typed(phases['record']['body'])
  exact([[k,v]for k,v in direct.items()],expected['directSafeEntries'])
  exact(record,expected['record'])
  for phase,key in (('direct-json','directJson'),('record-json','recordJson'),('fingerprint','fingerprint')):
   assert phases[phase]=={'variant':'Ok','utf8':expected[key]}
  exact(load(phases['direct-json']['utf8']),direct)
  exact(load(phases['record-json']['utf8']),record)
  assert hashlib.sha1(phases['record-json']['utf8'].encode()).hexdigest()[:12]==expected['fingerprint']
 assert phases['comparison']=={'error':None}
 accepted.append({'caseId':case['caseId'],'phases':case['phases'],'kind':expected['kind']})
receipt={'result':'PASS_SAVED_ONLY_FOCUSED24','cases':24,'rawRecords':260,
 'completeFingerprints':23,'completeOriginalEscapeEnvelopes':1,'taggedNumbersVisited':count,
 'stdoutSha256':hashlib.sha256(raw).hexdigest(),'beforePostGuards':13,'members':accepted,
 'limits':'Focused owner only; no Source/native calls, full124/public/huge-int/NaN identity qualification.'}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items()if k!='members'}))
