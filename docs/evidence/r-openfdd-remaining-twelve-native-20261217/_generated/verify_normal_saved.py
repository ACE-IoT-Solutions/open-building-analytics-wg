from pathlib import Path
import json,hashlib,collections,sys
from jsonschema import Draft202012Validator
p=Path(__file__).parent;ctx=p/'positive-context';sys.path.insert(0,str(ctx));from conformance.provenance import corpus_digest
v=sys.argv[1];report=p/(v+'-normal97-first.json');data=json.loads(report.read_bytes());schema=json.loads((ctx/'conformance/results.schema.json').read_bytes());Draft202012Validator(schema).validate(data)
expected=set();ruleids=set();inputfiles={}
schedule={'openfdd.sched-1','openfdd.sched-247','openfdd.sched-motor-offhrs','openfdd.short-cycle'}
for cardpath in (ctx/'rules').rglob('card.yaml'):
 card=json.loads(cardpath.read_bytes())
 if card['implementations']['r']['status']not in('implemented','verified'):continue
 id=card['id'];ruleids.add(id);name='request.json'if id in schedule else'case.json'
 for f in (cardpath.parent/'vectors').rglob(name):
  a=json.loads(f.read_bytes());caseid=f.parent.name if id in schedule else a.get('id',a.get('case_id'))
  assert isinstance(caseid,str)and caseid
  key=(id,caseid);assert key not in expected;expected.add(key);inputfiles[f.relative_to(ctx).as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()
actual=[(row['ruleId'],row['caseId'])for row in data['results']];assert len(actual)==len(set(actual))==len(expected)==3405 and set(actual)==expected and len(ruleids)==97
assert all(row['pass']is True and row['level']==2 for row in data['results']);digest=corpus_digest(ctx,'r');assert data['corpusDigest']==digest
raw=p/(v+'-normal97-actuals-first.json');bodies=json.loads(raw.read_bytes());keys=[(x['ruleId'],x['caseId'])for x in bodies];assert len(bodies)==len(set(keys))==1109
# Exact original950 repeated native bodies: ECON normal route is actual CSV; remaining595 raw JSON.
literals=json.loads((p/'inputs-before.json').read_bytes())['records'];want={(x['ruleId'],x['caseId']):x for x in literals};saved={ (x['ruleId'],x['caseId']):x for x in bodies};assert want.keys()<=saved.keys()
screening_ids={json.loads(c.read_bytes())['id']for c in(ctx/'rules').rglob('card.yaml')if json.loads(c.read_bytes()).get('pipeline',{}).get('sourceScreening')is not None}
old159={k for k in expected if k[0]in screening_ids};assert len(old159)==159 and set(saved)==want.keys()|old159
# Import independent saved comparison definitions only, before its actor-specific verification section.
source=(p/'verify_saved.py').read_text();scope={'__file__':str(p/'verify_saved.py')};exec(source[:source.index('inputs=load(')],scope);same=scope['same']
for key,row in want.items():
 actualbody=json.loads(saved[key]['rawJson']);expectedbody=row['expected']
 if key[0].startswith('openfdd.econ-')and 'error'in expectedbody:
  assert set(actualbody)=={'error'} and {'code','path','message'}<=actualbody['error'].keys()<={'code','path','message','sqlstate'}
  for k,x in expectedbody['error'].items():assert k in actualbody['error']and same(actualbody['error'][k],x)is None,(key,k)
 else:assert same(actualbody,expectedbody)is None,(key,same(actualbody,expectedbody))
check=(p/(v+'-default.Rcheck/00check.log')).read_text()if(p/(v+'-default.Rcheck/00check.log')).is_file()else None
receipt={'scope':'Independent SAVED ONLY exact97 current private-positive capabilities/canonical3405 membership/schema/Python collector digest;full950 source literal comparisons of normal producer raw bodies. Other2455 results are normal regression, notall2455 newcompletebody captures.','runtime':v,'rules':97,'cases':3405,'actualDigestEqualsIndependentCollector':digest,'allLevel2Pass':True,'rawSourceFamilyBodies':1109,'newTwelveFull950Actuals':950,'sourceFamily159Additional':159,'reportSha256':hashlib.sha256(report.read_bytes()).hexdigest(),'actualsSha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'defaultCheckStatusOK':check is not None and 'Status: OK'in check,'privateMetadataOnly':True,'inputFiles':inputfiles}
(p/(v+'-normal97-saved-review.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(v,'SAVED97/3405 +literal950 PASS',digest)
