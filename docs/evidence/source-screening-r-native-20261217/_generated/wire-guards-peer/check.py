"""Saved guard/body/preservation check, no R or backend calls."""
from pathlib import Path
import json,hashlib
P=Path('/tmp/oba-r-s6-wire-guards-first-20261217');O=Path('/tmp/oba-r-s6-wire-guards-independent-review-20261217')
sha=lambda b:hashlib.sha256(b).hexdigest();load=lambda p:json.loads(p.read_bytes())
observer=P/'wire_guards.R';assert sha(observer.read_bytes())=='edcde465e1cc78b2c3d811c9f1aceb1f211235e7f962db7a035821faa825e637'
methods=['oba_run_screening_json','oba_run_screening_csv_json'];expected={}
selectors=['implementedOther','unavailableOther','unknown','empty','missing','multiple','numeric','null']
for name in selectors:
 for method in methods:expected['selector/'+name,method,None]=('unknown_rule','/ruleId')
ids=['openfdd.'+s for s in ['ahu-ducthi','ahu-satdev','ahu-simul','cmd-1','dmp-1','vlv-1']]
for rule in ids:
 for i in range(1,8):
  for method in methods:expected[f'streaming/{i}',method,rule]=('unsupported_streaming','/streaming')
 for field in ['family','specVersion','pipeline','roles','parameters','logic','implementations']:
  path='/card/implementations/r' if field=='implementations' else '/card/'+field
  for method in methods:expected['metadata/'+field,method,rule]=('invalid_card',path)
 configs={'syntax':('invalid_input',None),'array':('invalid_input',None),'unknownParameter':('invalid_parameter','/params/unknown'),'parameterBounds':('invalid_parameter','/params/pollSeconds'),'parameterKind':('invalid_parameter','/params'),'binding':('invalid_binding','/screeningBinding'),'roleMapping':('invalid_binding','/screeningBinding/sourceRoleColumns')}
 for name,(code,path) in configs.items():
  for method in methods:expected['configuration/'+name,method,rule]=(code,path or ('/request' if method==methods[0] else '/configuration'))
assert len(expected)==268
results={}
for label in ['current','previous']:
 directory=P/label;complete=load(directory/'complete.json');rows=complete['guards']
 assert len(rows)==268 and complete['callerTouches']==0 and complete['allRestored'] is True
 seen=set()
 for row in rows:
  identity=row['case'],row['method'],None if row['case'].startswith('selector/') else row['ruleId']
  assert identity in expected and identity not in seen;seen.add(identity)
  code,path=expected[identity];assert row['expectedCode']==code and row['expectedPath']==path and row['pass'] is True and row['callerTouches']==0
  record=load(directory/row['observed']);assert set(record)=={'rawJson','value'}
  actual=json.loads(record['rawJson']);assert actual==record['value'] and set(actual)=={'error'}
  error=actual['error'];assert set(error)=={'code','path','message','sourceSqlState','classification'}
  assert type(error['code']) is str and error['code']==code and type(error['path']) is str and error['path']==path
  assert type(error['message']) is str and error['sourceSqlState'] is None and error['classification'] is None
 assert seen==set(expected)
 assert load(directory/'progress.json')['completed']==rows
 receipt=load(P/f'{label}-receipt.json');assert receipt['guards']==268 and receipt['allPassed'] is True and receipt['callerTouches']==0 and receipt['allOriginalAndClonedLibraryFilesExact'] is True
 before=P/f'{label}-before.sha256';after=P/f'{label}-after.sha256'
 assert sha(before.read_bytes())==receipt['originalBeforeSha256'] and sha(after.read_bytes())==receipt['cloneAfterSha256']
 def parse(path):
  d={}
  for line in path.read_text().splitlines():
   digest,name=line.split('  ',1);relative=name.split('/openbuildinganalytics/',1)[1];assert relative not in d;d[relative]=digest
  return d
 original,cloned=parse(before),parse(after);assert original==cloned and len(original)==757
 sealed=Path('/tmp/oba-r-s6-wire-current-proof-20261217/r-s6-wire-positive-library/openbuildinganalytics') if label=='current' else Path('/tmp/oba-r-s6-wire-previous-proof-20261217/r-s6-wire-previous-positive-library/openbuildinganalytics')
 for name,digest in original.items():assert sha((sealed/name).read_bytes())==digest
 preservation=(P/f'{label}-preservation.log').read_text().splitlines();assert len(preservation)==757 and all(line.endswith(': OK') for line in preservation)
 assert {line[:-4].split('/openbuildinganalytics/',1)[1] for line in preservation}==set(original)
 results[label]={'guards':268,'libraryFilesRestoredAndOriginalsPreserved':757,'callerTouches':0,'completeSha256':sha((directory/'complete.json').read_bytes()),'receiptSha256':sha((P/f'{label}-receipt.json').read_bytes())}
(O/'receipt.json').write_text(json.dumps({'decision':'SAVED GUARDS CLEAR','observerSha256':sha(observer.read_bytes()),'runtimes':results,'totalResponses':536,'membership268':{'selectors':16,'streaming':84,'metadata':84,'configuration':84},'limits':['No R/API/observer/backend/native calls by reviewer.','Restoration compared saved757before/clone-after hashes+original preservation log to retained sealed physical original libraries.','Exact268declared controls only; not exhaustive malformed-input/S3/Unicode scope.','Idle setup literal correction /bin/sleep vs sleep retained separately; no API controls replay inferred.']},indent=2)+'\n')
print('PASS536rawerrorresponses exactmembership268x2,zeroTouches,757filelibraryrestore+sealedoriginals each; no replay')
