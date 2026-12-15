from pathlib import Path
import csv,hashlib,json,math,re,subprocess
root=Path('/tmp/oba-vpacc-native-contract-corrections-20261215')
out=Path('/tmp/oba-vpacc-first-native-replay-20261215');out.mkdir(exist_ok=False)
source=[]
for lang,expected in [('python','bc7d4b16889db48c592418def9cfca028458484f0f1f9b0ed4bdac5b38ff1dc3'),('rust','9ea7b83a1ba78886cd7da4167d64e3d53e96a9c4e0399fb9eb735c1066934ae5')]:
 d=Path(f'/tmp/oba-vpacc-{lang}-blind-20261215');p=d/'FREEZE.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
 j=json.loads(p.read_text())
 for rel,sha in j['files'].items():assert hashlib.sha256((d/rel).read_bytes()).hexdigest()==sha,(lang,rel)
 assert not subprocess.check_output(['git','status','--porcelain'],cwd=d,text=True)
 source.append({'language':lang,'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=d,text=True).strip(),'manifestSha256':expected,'sourcePinsVerified':len(j['files'])})
 if lang=='rust':assert hashlib.sha256((d/'target/debug/oba-vpacc-private-candidate').read_bytes()).hexdigest()==j['binarySha256']
number=re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?',re.ASCII)
def cell(s):
 if s=='':return None
 if s.lower() in {'true','false'}:return s.lower()=='true'
 if number.fullmatch(s):
  v=float(s)
  return v if math.isfinite(v) else None
 return s
requests=[];expected=[];pins=[]
def pin(p):
 pins.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
ledger=root/'docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json';pin(ledger)
for item in json.loads(ledger.read_text()):
 casepath=root/item['sourceCase'];c=json.loads(casepath.read_text());pin(casepath)
 if 'typedInput' in c:
  p=casepath.parent/c['typedInput']['path'];frame=json.loads(p.read_text());pin(p)
 else:
  p=root/item['sourceInput'];pin(p)
  with p.open(newline='') as stream:
   r=csv.DictReader(stream);headers=r.fieldnames;rows=list(r)
  assert headers is not None and len(headers)==len(set(headers))
  assert all(None not in row and all(v is not None for v in row.values()) for row in rows)
  frame={'timestamps':[row['timestamp_utc'] for row in rows],'equipment_ids':[row['equipment_id'] for row in rows],'columns':{name:[cell(row[name]) for row in rows] for name in headers if name not in {'timestamp_utc','equipment_id'}}}
 key=item['case'];requests.append({'identity':'original73/'+key,'request':{'ruleId':c['vpaccBinding']['channel'],'params':c['params'],'vpaccBinding':c['vpaccBinding'],'frame':frame}})
 p=root/item['richExpected'];pin(p);assert hashlib.sha256(p.read_bytes()).hexdigest()==item['richExpectedSha256'];expected.append({'identity':'original73/'+key,'expected':json.loads(p.read_text())})
sup=root/'docs/evidence/vpacc-rich-supplement/_generated'
for p in sorted((sup/'input').glob('*.json')):
 q=sup/'expected'/p.name;assert q.is_file();pin(p);pin(q)
 requests.append({'identity':'supplement12/'+p.stem,'request':json.loads(p.read_text())});expected.append({'identity':'supplement12/'+p.stem,'expected':json.loads(q.read_text())})
assert len(requests)==len(expected)==85
req=out/'requests.jsonl';exp=out/'expectations.jsonl'
req.write_text(''.join(json.dumps(x['request'],separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n' for x in requests));exp.write_text(''.join(json.dumps(x,separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n' for x in expected))
(out/'case-index.json').write_text(json.dumps([{'line':i+1,'identity':r['identity']} for i,r in enumerate(requests)],indent=2)+'\n')
manifest={'status':'Inputs/independent hand expectations frozen BEFORE either native replay','cases':85,'candidateFreezes':source,'authorityInputs':pins,'requestSha256':hashlib.sha256(req.read_bytes()).hexdigest(),'expectationsSha256':hashlib.sha256(exp.read_bytes()).hexdigest(),'adapter':'CSV numbers use full ASCII finite grammar; true/false preserve Boolean kind; blank isnull; other text preserved. Exact raw clocks/equipment labels. TypedInput case selects literal JSON; supplemental requests copied structurally without alteration. No output/evaluator read.'}
(out/'input-freeze.json').write_text(json.dumps(manifest,indent=2)+'\n');print('Frozen85 requests, independent expectations and',len(pins),'authority pins; Python27/Rust24candidatepins verified.')
