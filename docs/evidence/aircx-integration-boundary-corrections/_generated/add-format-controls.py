from pathlib import Path
from copy import deepcopy
import sys,json,hashlib
r=Path('/tmp/oba-aircx-boundary-positive-validation-20261215');sys.path.insert(0,str(r))
from conformance.aircx import decode_case,decode_expected
from scripts.validate_cards import validator
p=sorted(Path('/tmp/oba-aircx-operative-goldens-20261215/cases').glob('*/case.json'))[0];c=json.loads(p.read_text());frame=decode_case(c);e=decode_expected(json.loads(p.with_name('expected.json').read_text()),frame)
controls=[]
a=deepcopy(c);a['id']='integration-literal-form-control';a['title']='Literal representation of unchanged independently frozen hand case';a['input']=frame
controls.append((a,e))
b=deepcopy(c);b['id']='integration-clock-refusal-control';b['title']='First microsecond beyond declared year9999 UTC domain';b['kind']='boundary';b['basis']={'kind':'hand-derived','derivation':'253402300800000000 is 10000-01-01 UTC, outside declared year0001..9999. Refuse unsupported_clock at original row0 timestamp before collection.','canonicalWireWitnessIds':[],'sourceLocators':['spec/aircx/parameter-contract.json: declared UTC Gregorian year0001..9999 domain']};b['input']={'columns':frame['columns'],'rows':[deepcopy(frame['rows'][0])]};b['input']['rows'][0]['epochMicroseconds']='253402300800000000'
controls.append((b,{'error':{'code':'unsupported_clock','path':'/input/rows/0/timestamp'}}))
pins={}
for case,expected in controls:
 validator('aircx-vector-case.schema.json',r).validate(case);validator('aircx-vector-expected.schema.json',r).validate(expected)
 d=r/'rules/aircx'/case['conditionId'].removeprefix('aircx.')/'vectors'/case['id'];d.mkdir(exist_ok=True)
 for name,value in [('case.json',case),('expected.json',expected)]:
  q=d/name;q.write_text(json.dumps(value,indent=2)+'\n');pins[str(q.relative_to(r))]=hashlib.sha256(q.read_bytes()).hexdigest()
x={'scope':'TEMPORARY supplementary integration controls only; 454 original handcases/expected files unchanged. Literal form changes representation only; clock refusal is independently hand-derived. Written and schema-validated before execution.','conditionId':c['conditionId'],'files':pins};q=Path('/tmp/oba-aircx-boundary-extra-format-controls-20261215.json');q.write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
