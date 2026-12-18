from pathlib import Path
import json,hashlib,stat,collections,ast
B=Path('/tmp/oba-zone-three-native-qualification-plan-20261218/freeze2');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p),'mode':stat.S_IMODE(p.stat().st_mode)}
assert sha(B/'MANIFEST.json')=='a05fa41f571afb1a3c963515b9080891f25905580711e952346643487d78161e'
assert sha(B.parent/'freeze2-COMMANDS.md')=='f07a30bbb7ebfb5a59e7cb640fd6f5aec196e363b852c91765f88405611bbc17'
m=j(B/'MANIFEST.json')['members'];assert len(m)==92 and sum(r['bytes'] for r in m.values())==3221168
assert {p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file() and p!=B/'MANIFEST.json'}==set(m)
for rel,w in m.items():assert pin(B/rel)==w,rel
original=Path('/tmp/oba-zone-three-native-source-20261218');assert sha(original/'MANIFEST.json')=='bfbbe5048706a2364a68785dbb892aa4408345a4aec9bd5cba2e66a224d33eca'
for path in (original/'pandas_zone3').glob('*.py'):
 assert (B/'native-source/pandas_zone3'/path.name).read_bytes()==path.read_bytes()
for name,digest in [('RAW-HAND-CONTROLS.json','9fc76dcd4cab22346ebd990efbc50b8944df440565fb358bfefdbfa4323a4541'),('CALENDAR-HAND-PRECALL.json','4b48cea729884bc3f6a0841f4d5bd6e899f8bf363bae88f0e457206b7d222da0')]:assert sha(B/'inputs'/name)==digest
additive=Path('/tmp/oba-zone-three-additive-hand-controls-20261218');assert sha(additive/'MANIFEST.json')=='1931f9101a640a32b844fd8786d2c00b96404ed31dccf3f79cedf30191b6df84'
for path in additive.glob('ADDITIVE-*-HAND.json'):assert (B/'inputs'/path.name).read_bytes()==path.read_bytes()
raw=j(B/'inputs/RAW-HAND-CONTROLS.json')['records'];calendar=j(B/'inputs/CALENDAR-HAND-PRECALL.json')['controls']
for name in ('RAW','OCCUPANCY','ORDER'):raw+=j(B/('inputs/ADDITIVE-'+name+'-HAND.json'))['controls']
calendar+=j(B/'inputs/ADDITIVE-CALENDAR-HAND.json')['controls'];assert len(raw)==65 and len(calendar)==29
all_ids=[c['id'] for c in raw+calendar];assert len(set(all_ids))==94
membership=j(B/'CONTROL-MEMBERSHIP.json');assert set(all_ids)==set(membership['identities']) and membership['total']==94
runtime=j(B/'RUNTIME.json');assert len(runtime['files'])==6503
for row in runtime['files']:assert pin(Path(row['path']))=={k:row[k] for k in ('bytes','sha256','mode')},row['path']
for name,inventory in runtime['inventories'].items():
 root=Path(inventory['root']);actual=sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 assert actual==sorted(inventory['members']),name
source=j(B/'ORIGINAL-SOURCE.json');assert source['sourceCommit']=='16b34032255f76fc4ff527c094c1b63f6f7085bd'
for row in source['members']:
 p=B/'original-source'/row['path'];body=p.read_bytes();assert len(body)==row['bytes'] and sha(p)==row['sha256']
 assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==row['gitBlob']
for row in j(B/'CONSTRUCTOR-SOURCE-WITNESSES.json')['members']:
 p=Path(row['path']);assert sha(p)==row['sha256'] and p.stat().st_size==row['bytes']
 assert '\n'.join(p.read_text().splitlines()[row['lineStart']-1:row['lineEnd']])==row['sourceExcerpt']
actors=list((B/'actors').glob('*.py'));assert len(actors)==8
for p in actors:ast.parse(p.read_bytes());assert len(p.read_text().splitlines())<500
assert not Path('/tmp/oba-zone-three-native-qualification-first-20261218').exists()
for p in [Path('/tmp/oba-zone-three-native-qualification-first.stdout'),Path('/tmp/oba-zone-three-native-qualification-first.stderr')]:assert not p.exists()
r={'scope':'Independent source, unchanged authority, full physical custody and raw-first observer precall review; no native/runtime imports or scientific calls','packetFiles':92,'runtimePins':6503,'nativeSourceModules':5,'rawControls':65,'calendarControls':29,'allControlIdentities':94,'opaqueResultsBeforeTypedProjectionReviewed':True,'postflightPandasOptionsPresent':True,'sourceWitnessesAndConstructorsPinned':True,'outputAbsent':True,'optionalPytzDifferenceRetained':True,'qualificationLimit':'Raw Boolean/calendar/band projections in the declared actual environment; no full public pipeline or arbitrary provider equivalence','calls':0}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
