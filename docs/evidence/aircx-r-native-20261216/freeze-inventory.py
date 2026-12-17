"""Freeze original AIRCx authorities and installed-data witnesses; no evaluator imports."""
from pathlib import Path
import hashlib,json,subprocess
repo=Path(__file__).resolve().parents[3];out=Path(__file__).parent/'_generated'
base='c9886a5948c4d6dbdf7970b2cdbaadf5b4e11c45'
objects={}
for line in subprocess.check_output(['git','ls-tree','-r',base],cwd=repo,text=True).splitlines():
 head,name=line.split('\t',1);mode,kind,blob=head.split();objects[name]=(mode,blob)
process=subprocess.Popen(['git','cat-file','--batch'],cwd=repo,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def data(name):
 process.stdin.write((objects[name][1]+'\n').encode());process.stdin.flush();head=process.stdout.readline().decode().split();assert head[1]=='blob'
 raw=process.stdout.read(int(head[2]));assert process.stdout.read(1)==b'\n';return raw
selected={name for name in objects if name.startswith(('spec/aircx','rules/aircx/','packages/r/','packages/python/src/open_building_analytics/aircx/','packages/rust/crates/oba-rules/src/aircx/')) or name.startswith('docs/evidence/aircx')}
selected.update(name for name in objects if name.startswith('scripts/aircx'))
selected.update(['spec/rule-card.schema.json'])
selected.update(name for name in objects if name.startswith('conformance/tests/test_aircx') or name.startswith('conformance/tests/data/aircx'))
selected.update(['conformance/aircx.py','packages/python/tests/test_aircx_public_boundary.py','packages/rust/crates/oba-rules/tests/aircx_metadata.rs','packages/rust/crates/oba-rules/src/json_transport.rs','Cargo.lock','Cargo.toml','pyproject.toml','uv.lock','docs/plans/05-r-axon-cdl.md','docs/plans/02-rule-catalog.md'])
# Lock may be at repository root in this exact layout.
selected={n for n in selected if n in objects}
pins={};rows=[]
for name in sorted(selected):
 raw=data(name);pins[name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'gitBlob':objects[name][1]}
for name in sorted(n for n in objects if n.startswith('rules/aircx/') and n.endswith('/card.yaml')):
 card=json.loads(data(name));condition=card['id'];assert card['implementations']['r']['status']=='not_implemented' and card['implementations']['r']['path'] is None
 folder=name.removesuffix('card.yaml')+'vectors/'
 cases=sorted(n for n in objects if n.startswith(folder) and n.endswith('/case.json'))
 custody=json.loads(data('spec/aircx/vector-custody/'+condition+'.json'))
 by_id={v['id']:v for v in custody['vectors']};assert len(by_id)==len(cases)
 kinds={}
 for casepath in cases:
  case=json.loads(data(casepath));expected=casepath.removesuffix('case.json')+'expected.json';pin=by_id[case['id']]
  assert pins[casepath]['sha256']==pin['case.json'] and pins[expected]['sha256']==pin['expected.json']
  kinds[case['kind']]=kinds.get(case['kind'],0)+1
 rows.append({'conditionId':condition,'groupId':card['pipeline']['aircx']['groupId'],'cases':len(cases),'kinds':kinds,'caseIds':[json.loads(data(n))['id'] for n in cases],'rCapability':card['implementations']['r']})
assert len(rows)==17 and sum(r['cases'] for r in rows)==454
rmanifest=json.loads(data('packages/r/inst/source-manifest.json'));assert len(rmanifest['functions'])==257
process.stdin.close();process.wait();assert process.returncode==0
(out/'authority-inventory.json').write_text(json.dumps({'source':base,'scope':'Original source/card/vector/control/adapter/R baseline pins only; no evaluator imported, no candidate source/execution/expected generation','files':pins,'conditions':rows,'originalWholeHistories':454,'baselineRFunctions':257,'baselineCatalog':117,'baselineNativeR':62,'futureNativeR':79,'futureOrdinaryRIdentities':2296},indent=2)+'\n')
zonebase=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/lib/python3.13/site-packages')
metadata=(zonebase/'tzdata-2025.2.dist-info/METADATA').read_bytes();assert b'Version: 2025.2\n' in metadata
resources={}
for path in sorted((zonebase/'tzdata/zoneinfo').rglob('*')):
 if path.is_file() and path.read_bytes().startswith(b'TZif'):
  raw=path.read_bytes();resources[str(path.relative_to(zonebase/'tzdata/zoneinfo'))]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
for record in json.loads((repo/'spec/aircx/calendar-resource-pins.json').read_bytes())['resources']:
 assert resources[record['zone']]=={'bytes':record['bytes'],'sha256':record['sha256']}
(out/'calendar-data-inventory.json').write_text(json.dumps({'scope':'Read-only existing pinned data bytes, no ZoneInfo/native evaluator import or clock probe','distribution':'tzdata2025.2/IANA2025b','metadataSha256':hashlib.sha256(metadata).hexdigest(),'resources':resources,'allTzifCount':len(resources),'hostZoneDatabaseUsed':False},indent=2)+'\n')
print(len(pins),'authority/source files;454 exact custody cases;17NIM;257baseline functions;',len(resources),'pinned TZif files')
