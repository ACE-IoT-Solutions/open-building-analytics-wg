import json,subprocess,sys,hashlib
from pathlib import Path
O=Path('/tmp/oba-vpacc-rust-package-proof-20261215');S=O/'snapshot';sys.path.insert(0,str(S))
from conformance.vpacc import compare
supp=S/'docs/evidence/vpacc-rich-supplement/_generated';paths=sorted((supp/'input').glob('*.json'))
records=[];actual=[]
for p in paths:
 q=json.loads(p.read_text());r=subprocess.run([str(O/'installed/bin/oba-cli'),'vpacc','--rule',q['ruleId'],'--request',str(p)],cwd=O,text=True,capture_output=True)
 out=json.loads(r.stdout);actual.append({'caseId':p.stem,'output':out});records.append({'caseId':p.stem,'exit':r.returncode,'differences':compare(out,json.loads((supp/'expected'/p.name).read_text())),'stderr':r.stderr})
raw=''.join(json.dumps(x,allow_nan=False)+'\n' for x in actual);(O/'supplement-cli-first-actual.jsonl').write_text(raw)
receipt={'cases':len(records),'passed':sum(not r['differences'] for r in records),'actualSha256':hashlib.sha256(raw.encode()).hexdigest(),'records':records}
(O/'_generated/supplement-cli-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');assert receipt['passed']==12
