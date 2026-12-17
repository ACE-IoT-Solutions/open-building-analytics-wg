"""Saved bodies, independent frozen authorities and source-derived digest; no R replay."""
from pathlib import Path
import ast,hashlib,json,re,struct,sys
import jsonschema
root=Path(__file__).parent
source=root/'source'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Load only pure definitions; neither controller nor primitive driver is invoked.
def definitions(path):
 tree=ast.parse(path.read_text())
 pure=ast.Module(body=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))],type_ignores=[])
 scope={'json':json,'struct':struct}
 exec(compile(pure,str(path),'exec'),scope)
 return scope
body=definitions(root/'control-first.py')
primitive=definitions(Path('/tmp/oba-vpacc-r-owned-codec-primitives-20261216/verify-saved.py'))
cases=json.loads((root/'payloads/cases.json').read_bytes())['cases']
assert len(cases)==220
# Reproduce the documented corpus definition from files, independently of R output.
paths=set()
def files(folder):
 return [p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
paths.update(files(source/'spec'))
for card in (source/'rules').rglob('card.yaml'):
 paths.add(card)
 for folder in ('vectors','native-vectors'):paths.update(files(card.parent/folder))
for name in ('provenance.py','results.schema.json','aircx.py','economizer.py','reset_trim.py','vpacc.py','schedule_runtime.py'):
 p=source/'conformance'/name
 if p.exists():paths.add(p)
inventory=source/'conformance/schedule_runtime_authority.json'
assert sha(inventory)=='8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be'
paths.add(inventory)
for name,digest in json.loads(inventory.read_bytes()).items():
 p=source/name;assert sha(p)==digest;paths.add(p)
for name in ('vpacc-rich-hand-contracts','vpacc-rich-supplement'):
 paths.update(p for p in files(source/'docs/evidence'/name/'_generated') if p.suffix=='.json')
for p in files(source/'packages/r'):
 if p.suffix in ('.py','.sql','.rs','.R','.r','.axon','.fan','.xeto','.mo','.cxf','.toml') and not set(p.relative_to(source).parts)&{'target','node_modules','__pycache__','.venv','build','dist','.Rcheck','pkg','data'}:paths.add(p)
p=source/'packages/r/inst/openfdd-profile/bindings.json'
if p.exists():paths.add(p)
for helper,inv,expected,nested in [
 ('unitary_fcu.py','unitary_fcu_authority.json','2f0c339cdeffc85b758475bd1b5a07261be2b2fc437fdda0cb97b1b6aa5a5384',True),
 ('unitary_fcu_scoped.py','unitary_fcu_scoped_authority.json','d93cd84d5a21b72d97c71ebbd767ad3cbed9c40e9c3100cbaada39623a459e01',False)]:
 p=source/'conformance'/helper
 if not p.exists():continue
 paths.add(p);p=source/'conformance/_generated'/inv;assert sha(p)==expected;paths.add(p)
 pins=json.loads(p.read_bytes());pins=pins['pins'] if nested else pins
 for name,digest in pins.items():p=source/name;assert sha(p)==digest;paths.add(p)
h=hashlib.sha256()
for p in sorted(paths,key=lambda p:p.relative_to(source).parts):
 h.update(str(p.relative_to(source)).encode()+b'\0'+p.read_bytes()+b'\0')
corpus=h.hexdigest()
ledger=source/'docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json'
assert sha(ledger)=='5c6189965d2cb86e7c61ff8304162913b16689ea290239c5e73bc5100c967650'
identities=[]
for row in json.loads(ledger.read_bytes()):
 case=json.loads((source/row['sourceCase']).read_bytes())
 assert sha(source/row['richExpected'])==row['richExpectedSha256']
 identities.append([case['vpaccBinding']['channel'],case['id']])
assert len(identities)==len({tuple(x) for x in identities})==73
results=[]
for arm,version in [('current','4.6.2'),('previous','4.5.3')]:
 folder=root/arm
 actuals=[json.loads(line) for line in (folder/'public-first.actuals.jsonl').read_bytes().splitlines()]
 final=json.loads((folder/'public-first.json').read_bytes())
 assert len(actuals)==len(final)==220
 for record,combined,case in zip(actuals,final,cases,strict=True):
  body['same'](record,combined)
  for key in ('cohort','ruleId','caseId','route','requestSha256'):assert record[key]==case[key]
  request=root/'payloads'/case['request'];expected=root/'payloads'/case['expected']
  assert sha(request)==case['requestSha256'] and sha(expected)==case['expectedSha256']
  body['same'](record['actual'],body['load'](expected.read_bytes()))
 report=json.loads((folder/'normal73-first.json').read_bytes())
 jsonschema.validate(report,json.loads((source/'conformance/results.schema.json').read_bytes()))
 assert report['language']=='r' and report['corpusDigest']==corpus,(arm,report['corpusDigest'],corpus)
 rows=report['results'];assert len(rows)==73
 assert sorted([r['ruleId'],r['caseId']] for r in rows)==sorted(identities)
 assert all(r['pass'] is True and r['level']==2 and r['differences']==[] and r['implementationVersion']=='0.1.0' and r['runtimeVersion'].startswith('R version '+version+' ') for r in rows)
 # Audit installed repaired lexer and CSV observations against independent literals.
 pr=Path('/tmp/oba-vpacc-r-repaired-installed-codec-20261216')
 records=[json.loads(line) for line in (pr/arm/'actuals.jsonl').read_bytes().splitlines()]
 assert len(records)==40 and records[0]['kind']=='startup' and records[-1]['kind']=='completed'
 controls=[c for c in json.loads((pr/'resolved-controls.json').read_bytes())['controls'] if c['group']!='numeric-writer']
 assert len(controls)==36
 for r,c in zip(records[1:37],controls,strict=True):
  assert r['id']==c['id'] and r['group']==c['group']
  if c['group']=='carrier-policy':primitive['check_error'](r['actual'],c['errorCode'],c['errorPathPoints']);continue
  raw=bytes.fromhex(r['inputHex']);assert r['inputHex']==c['inputHex'] and hashlib.sha256(raw).hexdigest()==c['inputSha256']
  if not c['accept']:primitive['check_error'](r['actual'],c['errorCode'],c['errorPathPoints']);continue
  assert r['actual']['status']=='accepted'
  expected=primitive['decode_literal'](raw)
  assert primitive['graph_tree'](r['actual']['events'])==expected
  assert primitive['decode_literal'](bytes.fromhex(r['actual']['outputHex']))==expected
  if 'phaseCode' in c:primitive['check_error'](r['phase'],c['phaseCode'],c['phasePathPoints'])
 assert records[37]=={'id':'csv-quoted-empty','group':'csv','actual':[['a','b'],'',['','']]}
 assert records[38]=={'id':'csv-quotes-crlf','group':'csv','actual':[['a','b'],['a,b','x"y']]}
 results.append({'arm':arm,'version':version,'fullPublicBodies':220,'normalConformance':73,'installedLexerCsvRecords':40,'actualsSha256':sha(folder/'public-first.actuals.jsonl'),'finalSha256':sha(folder/'public-first.json'),'reportSha256':sha(folder/'normal73-first.json')})
receipt={'status':'PASS','scope':'Saved-only exact full-body keys/kinds/order/binary64 including signedzero; independent literals/corpus/membership/schema. No R replay.','python':sys.version,'executable':sys.executable,'verifierSha256':sha(Path(__file__)),'corpusDigest':corpus,'corpusFiles':len(paths),'results':results}
with (root/'saved-final-verification.json').open('x') as out:json.dump(receipt,out,indent=2);out.write('\n')
print(json.dumps(receipt,indent=2))
