from pathlib import Path
import json,hashlib,stat
b=Path('/tmp/oba-utility-si-installed-gate17-precall-20261218')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p),'mode':stat.S_IMODE(p.stat().st_mode)}
assert sha(b/'MANIFEST.json')=='f6f46b33570bc3671e1088dbe7a07cfeff7d1457d796863afae9baf25de174e9'
assert sha(b/'plan.json')=='5efa3ffcba4e745c2f74248fb95f9b6943447964897524efe68d88a95e7939b2'
assert sha(b/'run-command.json')=='3983335c17ee7dbd14f760258d151f560fcc433c982a3862d186f18dddbc3cca'
m=json.loads((b/'MANIFEST.json').read_bytes())['members'];assert len(m)==14
assert {p.relative_to(b).as_posix() for p in b.rglob('*') if p.is_file() and p!=b/'MANIFEST.json'}==set(m)
for rel,w in m.items():assert pin(b/rel)==w,rel
plan=json.loads((b/'plan.json').read_bytes());assert len(plan['inputs'])==16365
for name,w in plan['inputs'].items():assert pin(Path(name))==w,name
for name,root in plan['installedRoots'].items():
 p=Path(root);assert not any(x.is_symlink() for x in (p,*p.parents)) and not any(x.is_symlink() for x in p.rglob('*'))
 actual={x.relative_to(p).as_posix():pin(x) for x in p.rglob('*') if x.is_file()}
 assert len(actual)==2794 and actual==plan['installedTrees'][name]
source=Path('/tmp/oba-utility-si-profile-final1-precall-20261218');assert sha(source/'gate_actor.py')==plan['actorSha256'] and sha(source/'gate17.json')==plan['controlSha256']
assert len(json.loads((source/'gate17.json').read_bytes()))==17
cmd=plan['command'];assert cmd['argv'][4]==str(source/'gate_actor.py') and cmd['argv'][5:7]==['--out',plan['output']+'/actual']
assert cmd['environment']==json.loads((b/'run-command.json').read_bytes())['environment']
assert not Path(plan['output']).exists() and Path(plan['output']).resolve()==Path(plan['output'])
receipt={'scope':'Independent real installed-package gate17 precall review; no SDK/gate/native/Source calls','packetMembers':14,'inputPins':16365,'installedFilesPerPhase':2794,'preaccessControls':17,'actualModuleAndControlsMatchFrozenSource':True,'originalAndClonedOwnershipScopeReviewed':True,'calls':0}
Path('/tmp/oba-utility-si-gate17-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
