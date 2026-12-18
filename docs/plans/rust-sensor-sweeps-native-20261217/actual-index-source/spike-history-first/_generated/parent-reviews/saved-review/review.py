import hashlib,json,math,struct
from pathlib import Path
p=Path('/tmp/oba-sensor-spike-history-native-tests-precall-20261218')
d=p/'first/spike-history-eight'
assert json.loads((d/'exit.json').read_bytes())=={'exitCode':0}
assert all(json.loads((d/'post-custody.json').read_bytes()).values())
raw=(d/'stdout').read_bytes()
rows=[json.loads(x.split('\t',1)[1]) for x in raw.decode().splitlines() if x.startswith('OBA_SENSOR_SPIKE_HISTORY_ACTUAL\t')]
controls=Path('/tmp/oba-oa1-contract-draft-20261216/docs/plans/rust-sensor-sweeps-native-20261217/actual-index-source/spike-history-precall.json').read_bytes()
assert hashlib.sha256(controls).hexdigest()=='f4bbafb524b78bd6f3be295d5808163aa3189bc2721b4ca5d7d988b11848380f'
cases=json.loads(controls)['controls']
assert [(r['caseId'],r['phase']) for r in rows]==[(c['id'],phase) for c in cases for phase in ['frame','numeric','prepare']]
def nullable_bits(bits):
 return None if math.isnan(struct.unpack('>d',bytes.fromhex(bits))[0]) else bits
def cells(values):
 out=[]
 for c in values:
  if c['variant']=='Missing':assert c=={'variant':'Missing'};out.append(None)
  else:assert c['variant']=='Float64';out.append(nullable_bits(c['bits']))
 return out
for i,c in enumerate(cases):
 frame,numeric,stage=[r['result'] for r in rows[i*3:i*3+3]]
 assert frame['variant']=='Ok' and frame['construction']=='Owned'
 assert numeric['variant']=='Ok' and numeric['dtype']=='Float(64)'
 a,e=stage,c['expected']
 if e['kind']=='NoValid':assert a=={'variant':'Ok','prepared':'NoValid'}
 elif e['kind']=='Ready':
  assert a['variant']=='Ok' and a['prepared']=='Ready' and a['rows']==e['rows']
  n=a['numeric']
  if n is None:assert e['diffBits'] is None and e['absBits'] is None
  else:
   assert n['dtype']=='Float64' and n['rows']==e['rows']
   assert cells(n['differences'])==e['diffBits'] and cells(n['absolute'])==e['absBits']
  gaps=a['gapSeconds'];assert (None if gaps is None else list(map(nullable_bits,gaps)))==e['gapBits']
 elif e['kind']=='ScalarConditional':assert a=={'variant':'Err','error':{'variant':'ScalarConditional'}}
 elif e['kind']=='GapAdditionOverflow':assert a=={'variant':'Err','error':{'variant':'Gap','inner':{'variant':'Arithmetic','error':{'variant':'AdditionOverflow','row':e['row']}}}}
 else:raise AssertionError(e)
receipt={'status':'PASS','cases':8,'completeSetupAndStageRecords':24,'stdoutSha256':hashlib.sha256(raw).hexdigest(),'allPostCustodyTrue':True,'scope':'Private SPIKE preparation stage only. Error source attribution remains separate from Rust typed variants; no full sensor/API qualification.'}
Path('/tmp/oba-spike8-parent-saved-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
