import collections,copy,hashlib,json,math,struct
from pathlib import Path
base=Path('/tmp/oba-zone-three-installed-admission-proposal-20261218/plot-policy-freeze3')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((base/'MANIFEST.json').read_bytes())=='18372b9efe1463c91d287e4a968baddf1a8e49e0ec7b53aa0ef16b9b08bf3168'
for rel,row in json.loads((base/'MANIFEST.json').read_bytes()).items():
 raw=(base/rel).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
full=json.loads((base/'FULL19-PLOT-DISPLAY7.json').read_bytes())['cases']
stages=json.loads((base/'HAND-PLOT-DISPLAY7.json').read_bytes())['cases'];assert len(full)==len(stages)==7

def strict(a,b):
 assert type(a) is type(b),(type(a),type(b))
 if type(a) is float:assert struct.pack('>d',a)==struct.pack('>d',b),(a,b)
 elif type(a) is dict:
  assert a.keys()==b.keys(),(a.keys(),b.keys())
  for k in b:strict(a[k],b[k])
 elif type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):strict(x,y)
 else:assert a==b,(a,b)

def literal(t):
 kind=t['kind']
 if kind=='boolean':return 1.0 if t['value'] else 0.0,''
 if kind=='null':return None,'NULL'
 if kind=='string':return None,'NON_NUMERIC'
 assert kind=='number'
 value=struct.unpack('>d',bytes.fromhex(t['float64Bits']))[0]
 return (value,'') if math.isfinite(value) else (None,'NON_FINITE')
for case in full:
 ref=case['baseAuthority'];raw=Path(ref['path']).read_bytes();assert sha(raw)==ref['sha256']
 original=next(c for c in json.loads(raw)['cases'] if c['id']==ref['caseId'])
 strict(case['input'],original['input']);assert case['input']['parameters']=={'temp_tol':2.0}
 assert all(row['zone_air_temperature']==row['zone_air_temperature_setpoint']==22 for row in case['input']['rows'])
 # Independent literal comparison:22 is inside22±2; all masks/counts/times remain healthy.
 assert not 22>22+2 and not 22<22-2
 if 'addedSignalColumns' in case:additions=case['addedSignalColumns']
 else:
  added=case['addedSignalColumn'];additions={added['role']:added}
 expected=copy.deepcopy(original['expected19']);quality=expected['metrics']['quality']
 assert quality['valid_sample_count']==12 and quality['invalid_sample_count']==0
 labels=original['expectedSidecars']['index']['labels'];display={}
 for role,added in additions.items():
  pairs=[literal(t) for t in added['cells']];values=[p[0] for p in pairs];codes=[p[1] for p in pairs]
  valid=[i for i,v in enumerate(values) if v is not None];n=len(values);count=len(valid)
  record={'role':role,'valid_sample_count':count,'invalid_sample_count':n-count,'valid_coverage':round(count/n,4),'reason_counts':dict(collections.Counter(c for c in codes if c)),'first_valid_timestamp':labels[valid[0]] if valid else None,'last_valid_timestamp':labels[valid[-1]] if valid else None,'quality_confidence':float(count/n)}
  strict(case['expected19']['metrics']['quality']['roles'][role],record)
  quality['roles'][role]=record;quality['valid_sample_count']+=count;quality['invalid_sample_count']+=n-count
  quality['reason_counts']=dict(collections.Counter(quality['reason_counts'])+collections.Counter(record['reason_counts']))
  display[role]=values
 quality['valid_coverage']=round(quality['valid_sample_count']/(quality['valid_sample_count']+quality['invalid_sample_count']),4)
 quality['quality_confidence']=min(r['quality_confidence'] for r in quality['roles'].values())
 expected['metrics']['quality_confidence']=quality['quality_confidence']
 if any(v is not None for v in display['supply_fan_operating_status']):
  expected['plot_series']['supply_fan_operating_status']=display['supply_fan_operating_status']
 else:
  expected['plot_series']['motor-on']=[1.0 if v is not None and v>0.05 else 0.0 for v in display['supply_fan_command']]
 strict(case['expected19'],expected)
 for role,side in case['expectedSidecars']['plots'].items():
  assert side['dtype']=='float64' and side['unit']==('degC' if role=='zone_air_temperature' else '1')
  if role=='motor-on':assert side['name']=='supply_fan_command'
receipt={'result':'PASS_PREFROZEN_AUTHORED_DISPLAY_POLICY_AND_SEVEN_FULL_HANDS','manifestSha256':sha((base/'MANIFEST.json').read_bytes()),'stageCases':7,'full19Cases':7,'independentFullBodyAndQualityArithmetic':True,'candidateOrSourceOrScientificCalls':0,'scope':'New display-only Bool1/+0 and derivedunit1 policy; not Source parity. Raw/admitted/quality/predicate owners unchanged. Earlier Source5/27/30 remain immutable.'}
Path('/tmp/oba-zone-three-display-policy-parent-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
