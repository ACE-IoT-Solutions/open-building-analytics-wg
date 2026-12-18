from pathlib import Path
import json,hashlib,stat,collections
B=Path('/tmp/oba-utility-si-native20-observer-corrected1-precall-20261218');S=Path('/tmp/oba-utility-si-profile-final1-precall-20261218');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p),'mode':stat.S_IMODE(p.stat().st_mode)}
assert sha(B/'MANIFEST.json')=='ea40f076962d0693856e0001190059cb92bf4be265f42790bea070df438780df'
assert sha(B/'native-plan.json')=='3b51fb5a1f99bdd25627fb2b675f1e7c00da5e090f65ef3ecc9d26039249e109'
assert sha(B/'run-command.json')=='6d86b130cdaf4c384b2390cfc0323815bcc4d03fba75c96cd9939c4ca2408ca6'
m=j(B/'MANIFEST.json')['members'];assert len(m)==28
assert {p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file() and p!=B/'MANIFEST.json'}==set(m)
for rel,w in m.items():assert pin(B/rel)==w,rel
p=j(B/'native-plan.json');assert p['status']=='PARENT_REVIEWED_ACTUAL_INSTALLED_ARTIFACT'
for group,n in [('inputs',26),('external',16403),('runtime',5614)]:
 assert len(p[group])==n
 for name,w in p[group].items():assert pin(B/name if group=='inputs' else Path(name))==w,name
for name,root in p['installedRoots'].items():
 root=Path(root);assert not any(x.is_symlink() for x in (root,*root.parents)) and not any(x.is_symlink() for x in root.rglob('*'))
 actual={x.relative_to(root).as_posix():pin(x) for x in root.rglob('*') if x.is_file()};assert len(actual)==2794 and actual==p['installedTrees'][name]
assert p['actor']==str(B/'actor.py') and p['actorCwd']==str(S)
assert p['artifact']==p['installedRoots']['private']
assert pin(S/'native14.json')==p['sourceHandControls']['native14'] and pin(S/'conversion6.json')==p['sourceHandControls']['conversion6']
assert sha(S/'native14.json')=='74efd6589c9a061fc27c122c03d1304c28ac6f828e997cfa88cadf74d438804e'
assert sha(S/'conversion6.json')=='e1c5bb0034a3bccabea0ce06d873f6526eedbb055b205b0369310dff5d4dc416'
cases=j(S/'native14.json')['cases'];assert len(cases)==14
for rid in ('UTIL-INTERVAL','UTIL-MONTHLY'):
 assert collections.Counter(c['kind'] for c in cases if c['request']['ruleId']==rid)==collections.Counter(['healthy','fault','boundary','missing','gap','gate_off','irregular'])
assert len(j(S/'conversion6.json')['cases'])==6
assert j(Path('/tmp/oba-utility-si-gate17-parent-saved-review-20261218/receipt.json'))['controlCount']==17
cmd=j(B/'run-command.json');assert cmd['argv']==[p['python'],'-P','-S','-B',str(B/'run_reviewed.py'),'--go','ROOT_REVIEWED_UTILITY_SI_NATIVE20_OBSERVER_CORRECTED1']
assert cmd['environment']==p['environment'] and p['environment']['TZ']=='UTC'
output=Path(p['output']);assert output.resolve()==output and not output.exists()

old=(S/'native_actor.py').read_text(); corrected=(B/'actor.py').read_text()
inverse=corrected.replace('BASE = Path("/private/tmp/oba-utility-si-profile-final1-precall-20261218")','BASE = Path(__file__).resolve().parent').replace('with psycopg.Cursor(self.connection) as audit:','with self.connection.cursor(cursor_factory=psycopg.Cursor) as audit:')
assert inverse==old
old_outer=Path('/tmp/oba-utility-si-native20-installed-precall-20261218/run_reviewed.py').read_text()
assert (B/'run_reviewed.py').read_text().replace('ROOT_REVIEWED_UTILITY_SI_NATIVE20_OBSERVER_CORRECTED1','ROOT_REVIEWED_UTILITY_SI_NATIVE20')==old_outer
index=j(B/'driver-source-index.json')
for rel,row in index['files'].items():
 assert pin(B/'driver-source'/rel)==row['pin']==pin(Path(row['origin'])),rel
r={'scope':'Independent actual installed artifact native14 plus six conversions precall review; no DB or scientific calls','manifestMembers':28,'localInputs':26,'externalInputs':16403,'runtimeInputs':5614,'installedFilesEach':2794,'nativeHandCases':14,'minimumKindsEach':7,'conversionControls':6,'twoActorChangesWithExactRawInverseAndUnchangedControls':True,'ownedSocketOnlyPgOuterReviewed':True,'outputAbsent':True,'calls':0}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
