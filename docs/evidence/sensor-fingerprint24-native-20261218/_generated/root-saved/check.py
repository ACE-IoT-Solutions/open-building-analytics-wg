import collections,hashlib,json,struct
from pathlib import Path
actual=Path('/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218/first/sensor-fingerprint-twenty-four')
fixture=Path('/tmp/oba-sensor-fingerprint24-source-precall-20261218')
manifest=json.loads((fixture/'MANIFEST.json').read_bytes())
raw=(actual/'stdout').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[json.loads(line.split('\t',1)[1]) for line in raw.decode().splitlines() if line.startswith('OBA_SENSOR_FINGERPRINT_ACTUAL\t')]
assert len(rows)==260
assert [[r['caseId'],r['phase']] for r in rows]==[[c['caseId'],p] for c in manifest['cases'] for p in c['phases']]
by=collections.defaultdict(dict)
for row in rows:assert row['phase'] not in by[row['caseId']];by[row['caseId']][row['phase']]=row['actual']
num_count=0

def decode(t):
 global num_count
 kind=t['kind']
 if kind=='Null':return None
 if kind=='Boolean':assert type(t['value']) is bool;return t['value']
 if kind=='String':assert type(t['value']) is str;return t['value']
 if kind=='Number':
  assert type(t['integer']) is bool
  v=int(t['lexeme']) if t['integer'] else float(t['lexeme'])
  if t['binary64Bits'] is not None:assert struct.pack('>d',float(t['lexeme'])).hex()==t['binary64Bits']
  num_count+=1;return v
 if kind=='Array':return [decode(v) for v in t['values']]
 assert kind=='Object'
 entries=t['entries'];assert len({e['key'] for e in entries})==len(entries)
 return {e['key']:decode(e['value']) for e in entries}

def strict(a,b):
 assert type(a) is type(b),(type(a),type(b))
 if type(a) is float:assert struct.pack('>d',a)==struct.pack('>d',b)
 elif type(a) is dict:
  assert a.keys()==b.keys()
  for key in b:strict(a[key],b[key])
 elif type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):strict(x,y)
 else:assert a==b

def key(t):
 k=t['kind']
 if k=='None':return None
 if k=='Boolean':return t['value']
 if k=='Integer':return int(t['decimal'])
 if k=='Float':return struct.unpack('>d',bytes.fromhex(t['binary64Bits']))[0]
 assert k=='String';return t['value']

success=escapes=0
for case in manifest['cases']:
 phases=by[case['caseId']]
 reqraw=Path(case['files']['request']['path']).read_bytes();expraw=Path(case['files']['expected']['path']).read_bytes()
 assert sha(reqraw)==case['files']['request']['sha256']==phases['input']['requestSha256']
 assert sha(expraw)==case['files']['expected']['sha256']==phases['input']['expectedSha256']
 assert phases['input']['rawUtf8'].encode()==reqraw
 req=json.loads(reqraw);expected=json.loads(expraw)
 assert phases['parsed']['variant']=='Ok';strict(decode(phases['parsed']['body']),req)
 assert phases['constructed']['variant']=='Ok'
 # Independent builtin scalar-dictionary semantics for these literal controls;
 # no Source or candidate constructor is imported or called.
 independent=dict(req['pairs']);entries=phases['constructed']['body']['entries']
 assert len(entries)==len(independent)
 for (want_key,want_value),entry in zip(independent.items(),entries):
  strict(key(entry['key']),want_key);strict(decode(entry['value']),want_value)
 assert phases['resolved']['variant']=='Ok'
 if expected['kind']=='ConfirmationException':
  escapes+=1;assert phases['delay']['variant']=='Err'
  assert phases['escape']['safeAndFingerprintReached'] is False
  envelope=decode(phases['escape']['completeEnvelope'])['sourceRefusal']
  for name in ['sourceType','phase','message']:strict(envelope[name],expected[name])
  assert 'direct-safe' not in phases
 else:
  success+=1;assert phases['delay']['variant']=='Ok'
  for name in ['direct-safe','record']:assert phases[name]['variant']=='Ok'
  direct=decode(phases['direct-safe']['body']);strict([[k,v] for k,v in direct.items()],expected['directSafeEntries'])
  strict(decode(phases['record']['body']),expected['record'])
  for phase,field in [('direct-json','directJson'),('record-json','recordJson'),('fingerprint','fingerprint')]:
   assert phases[phase]['variant']=='Ok';strict(phases[phase]['utf8'],expected[field])
 assert phases['comparison']=={'error':None}
assert (success,escapes)==(23,1)
assert json.loads((actual/'exit.json').read_bytes())['exitCode']==0
for name in ['before-custody.json','post-custody.json']:
 guards=json.loads((actual/name).read_bytes());assert len(guards)==13 and all(guards.values())
receipt={'result':'PASS_INDEPENDENT_SAVED_FOCUSED24','cases':24,'rawRecords':260,'completeSafeRecordEncodingFingerprintSuccess':23,'originalConfirmationEscapes':1,'taggedNumbersChecked':num_count,'stdoutSha256':sha(raw),'stderrSha256':sha((actual/'stderr').read_bytes()),'guards':13,'candidateOrSourceOrNativeCalls':0,'limits':'Private focused owner only. Resolved intermediate diagnostic extras retained; no claim of full124/public/wide-integer/NaN/domain parity.'}
Path('/tmp/oba-sensor-fingerprint24-parent-saved-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
