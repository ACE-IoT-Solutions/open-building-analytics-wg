import json,subprocess,sys,hashlib
from pathlib import Path
O=Path('/tmp/oba-vpacc-rust-package-proof-20261215');S=O/'snapshot';sys.path.insert(0,str(S))
from conformance.vpacc import compare
supp=S/'docs/evidence/vpacc-rich-supplement/_generated';paths=sorted((supp/'input').glob('*.json'))
requests=[{'ruleId':json.loads(p.read_text())['ruleId'],'caseId':p.stem,'vpaccRequest':json.loads(p.read_text())} for p in paths]
(O/'supplement-requests.jsonl').write_text(''.join(json.dumps(q,allow_nan=False)+'\n' for q in requests))
r=subprocess.run([str(O/'extracted-core/consumer/target/debug/oba-external-acceptance')],input=(O/'supplement-requests.jsonl').read_text(),text=True,capture_output=True,cwd=O,check=True)
(O/'supplement-first-actual.jsonl').write_text(r.stdout);(O/'supplement-first.stderr').write_text(r.stderr)
actual=[json.loads(s) for s in r.stdout.splitlines()];assert len(actual)==len(paths)==12
records=[{'caseId':p.stem,'differences':compare(a['output'],json.loads((supp/'expected'/p.name).read_text()))} for p,a in zip(paths,actual)]
receipt={'cases':len(records),'passed':sum(not r['differences'] for r in records),'actualSha256':hashlib.sha256(r.stdout.encode()).hexdigest(),'records':records}
(O/'_generated/supplement-core-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');assert receipt['passed']==12
