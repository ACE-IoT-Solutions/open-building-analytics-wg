import json
from pathlib import Path
from open_building_analytics.unitary_fcu import evaluate_request
base=Path('/tmp/oba-fcu-first-replay-v2-20261215')
requests={r['caseId']:r for r in json.loads((base/'requests.json').read_text())}
records=[]
for e in json.loads((base/'expectations.json').read_text()):
 if e.get('detectorComparable') is not True:continue
 r=requests[e['caseId']];a=evaluate_request(r['selectedId'],r['requestJson']);out=a.get('result',{})
 expected=e['literalExpected'];fields=e['comparisonFields']
 record={'caseId':e['caseId'],'resultFieldsEqual':all(out.get(k)==expected.get(k) for k in fields),'truthStatusDurationsEqual':all(out.get(k)==expected.get(k) for k in ('policyId','raw','unsuppressedConfirmed','confirmed')) and all(out.get('summary',{}).get(k)==expected.get('summary',{}).get(k) for k in ('status','activeSeconds','coveredSeconds','faultSeconds'))}
 if 'classification' in expected:
  record['classificationStatesEqual']=[v['state'] for v in a.get('trace',{}).get('state',[])]==expected['classification']['states']
 records.append(record)
Path('/tmp/fcu-adoption-replay107-results.json').write_text(json.dumps(records,indent=2)+'\n')
print('total',len(records),'result exact',sum(r['resultFieldsEqual'] for r in records),'truth/status/duration',sum(r['truthStatusDurationsEqual'] for r in records),'classification variance',sum(r.get('classificationStatesEqual') is False for r in records))
