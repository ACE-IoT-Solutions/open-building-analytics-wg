"""Independent read-only metadata/data review; no SDK/science/build execution."""
from pathlib import Path
from copy import deepcopy
import ast
import gzip
import hashlib
import json
import subprocess
from rdflib import Graph, URIRef, RDF, RDFS

R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve()
P=Path(__file__).parent
C=Path('/tmp/oba-utility-si-cw-authority-recut-20261218').resolve()
Q=Path('/tmp/oba-utility-si-qudt-j-witness-20261218').resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
load=lambda p:json.loads(p.read_bytes())
def old(name):return subprocess.check_output(['git','-C',str(R),'show','HEAD:'+name])
def canonical(value):return sha(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
pins={}
def use(path):
 path=Path(path);assert path.is_file() and not path.is_symlink(),str(path)
 for parent in path.parents:assert not parent.is_symlink(),str(parent)
 raw=path.read_bytes();pins[str(path)]={'sha256':sha(raw),'bytes':len(raw)};return raw
helper=use(R/'scripts/utility_si_roles.py').decode();tree=ast.parse(helper)
constants={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in {'AFTER','BEFORE_GZIP','AFTER_GZIP'}}
w=R/'docs/evidence/utility-si-canonical-integration-20261218/_generated/roles'
braw=use(w/'before.json.gz');araw=use(w/'proposed.json.gz');assert sha(braw)==constants['BEFORE_GZIP'];assert sha(araw)==constants['AFTER_GZIP']
before=json.loads(gzip.decompress(braw));after=json.loads(gzip.decompress(araw));current=json.loads(use(R/'spec/roles/oba-roles.json'))
assert current==after and canonical(current)==constants['AFTER'];assert before==json.loads(old('spec/roles/oba-roles.json'))
assert len(before['roles'])==132 and len(current['roles'])==134
names={'utility_si_provided_energy','utility_si_forward_power'}
assert {v['name'] for v in current['roles'] if v['name'] in names}==names
assert {**current,'roles':[v for v in current['roles'] if v['name'] not in names]}==before
assert current['roles'][:132]==before['roles']
# Inspect composed source only: exact import/call prefix before the old body.
path='scripts/cw_primary/custody.py';actual=use(R/path).decode();previous=old(path).decode();prefix='    from scripts.utility_si_roles import before_utility_si_roles\n\n    document = before_utility_si_roles(document)\n'
assert actual.count(prefix)==1 and actual.replace(prefix,'')==previous
# Old103 witness plus exact complete132 hash is unchanged in custody body.
assert canonical(before)=='d733327c49aba3574244b24d4e657d896a6bcf5713cffa35d1eab16f0b9ed1f6'
original=json.loads(gzip.decompress(use(R/'docs/evidence/aircx-sql-root-integration-20261218/_generated/cw-role-custody/before.json.gz')))
assert len(original['roles'])==103 and current['roles'][:103]==original['roles']
# Compare every authority row, whole contract and anchors against exact saved before.
rr=Path('packages/rust/crates/oba-rules/src/condenser_water/source/_generated');pp=Path('packages/python/src/open_building_analytics/condenser_water/source/_generated')
ib=use(C/'before'/rr/'authority-index.json');ia=use(R/rr/'authority-index.json');cb=use(C/'before'/rr/'contract.json');ca=use(R/rr/'contract.json')
assert use(R/pp/'authority-index.json')==ia and use(R/pp/'contract.json')==ca
bi=json.loads(ib);ai=json.loads(ia);assert set(bi)==set(ai) and len(bi['files'])==len(ai['files'])==179
changes=[]
for b,a in zip(bi['files'],ai['files'],strict=True):
 assert b['path']==a['path']
 raw=use(R/a['path']);assert sha(raw)==a['sha256'] and len(raw)==a['bytes']
 if b!=a:
  assert a['path'] in {'spec/roles/oba-roles.json','spec/rule-card.schema.json'}
  assert {k:v for k,v in a.items() if k not in {'sha256','bytes'}}=={k:v for k,v in b.items() if k not in {'sha256','bytes'}}
  changes.append(a['path'])
assert set(changes)=={'spec/roles/oba-roles.json','spec/rule-card.schema.json'}
restored=deepcopy(ai);restored['files']=bi['files'];assert restored==bi
bc=json.loads(cb);ac=json.loads(ca);assert ac['authorityIndexSha256']==sha(ia)
ac['authorityIndexSha256']=bc['authorityIndexSha256'];assert ac==bc
for path in ['conformance/condenser_water_protocol.py','packages/python/src/open_building_analytics/condenser_water/_compiled.py',str(rr/'compiled.rs')]:
 b=use(C/'before'/path);a=use(R/path);assert b.count(sha(cb).encode())==1 and a==b.replace(sha(cb).encode(),sha(ca).encode())
# Metadata-only RDF graph examination of the exact pinned complete source and slice.
full=use(Q/'qudt-3.4.0-full.ttl');assert sha(full)=='fc7ab1041a382e18fccdda7a99bd2c2a5a3d27e2aaa407561d68c3cf089b562c'
old_slice=old('spec/ontologies/qudt-3.4.0-slice.ttl');new_slice=use(R/'spec/ontologies/qudt-3.4.0-slice.ttl');assert new_slice.startswith(old_slice)
subject=URIRef('http://qudt.org/vocab/unit/J');source=Graph().parse(data=full.decode(),format='turtle');bg=Graph().parse(data=old_slice.decode(),format='turtle');ag=Graph().parse(data=new_slice.decode(),format='turtle')
exact={t for t in source.triples((subject,None,None)) if t[1] in {RDF.type,RDFS.label}}
assert len(exact)==24 and set(ag)-set(bg)==exact and set(bg)<=set(ag)
assert set(Graph().parse(data=use(Q/'joule-triples.nt').decode(),format='nt'))==exact
old_lock=json.loads(old('spec/ontologies/lock.json'));new_lock=json.loads(use(R/'spec/ontologies/lock.json'))
expected=deepcopy(old_lock);entry=next(v for v in expected['files'] if v['name']=='qudt-3.4.0-slice');entry['sha256']=sha(new_slice);entry['selection'].append(str(subject));assert expected==new_lock
receipt={'verdict':'BOUNDED_SOURCE_AND_METADATA_CLEAR','roleCounts':[103,132,134],'utilityRoleNames':sorted(names),'authorityRows':179,'changedAuthorityRows':changes,'unchangedAuthorityRows':177,'contractChanges':['authorityIndexSha256'],'generatedHashAnchorCount':3,'qudtExactSourceSha256':sha(full),'addedQudtTypeLabelTriples':24,'oldQudtTriplesPreserved':True,'sourceImportsSDKBuildOrScientificCalls':0,'doesNotQualifyNewInstalledArtifactsOrReports':True,'pins':pins}
(P/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SOURCE/METADATA CLEAR: exact roles132→134, CW179 two-row recut/3anchors, QUDT24 exact triples')
