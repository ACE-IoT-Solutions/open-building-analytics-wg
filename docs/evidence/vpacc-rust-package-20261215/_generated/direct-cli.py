from pathlib import Path
import json,subprocess,sys,hashlib
O=Path('/tmp/oba-vpacc-rust-package-proof-20261215');S=O/'snapshot';sys.path.insert(0,str(S))
from conformance.vpacc import compare
requests=[json.loads(s) for s in (O/'extracted-core/requests.jsonl').read_text().splitlines() if '"vpaccRequest"' in s]
expected={(r['ruleId'],r['caseId']):r['expected'] for r in json.loads((O/'extracted-core/frozen-results.json').read_text())}
work=O/'direct-cli';work.mkdir();actual=[];records=[]
for i,q in enumerate(requests):
 p=work/f'{i:03}.json';p.write_text(json.dumps(q['vpaccRequest'],allow_nan=False));r=subprocess.run([str(O/'installed/bin/oba-cli'),'vpacc','--rule',q['ruleId'],'--request',str(p)],cwd=work,text=True,capture_output=True)
 out=json.loads(r.stdout);actual.append({'ruleId':q['ruleId'],'caseId':q['caseId'],'output':out});records.append({'ruleId':q['ruleId'],'caseId':q['caseId'],'exit':r.returncode,'differences':compare(out,expected[(q['ruleId'],q['caseId'])]),'stderr':r.stderr})
raw=''.join(json.dumps(q,allow_nan=False)+'\n' for q in actual);(O/'_generated/direct-cli73-first-actual.jsonl').write_text(raw)
receipt={'directPublicCliCases':len(records),'passed':sum(not r['differences'] for r in records),'actualSha256':hashlib.sha256(raw.encode()).hexdigest(),'records':records}
(O/'_generated/direct-cli73-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');assert receipt['directPublicCliCases']==receipt['passed']==73
