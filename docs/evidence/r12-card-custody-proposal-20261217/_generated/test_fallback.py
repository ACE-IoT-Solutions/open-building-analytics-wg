from pathlib import Path
import importlib.util,json,sys,tempfile
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path(__file__).parent;P=Path('/tmp/oba-r12-admission-proposal-20261217');sys.path.insert(0,str(R))
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
h=load('scripts.r12_card_custody',O/'r12_card_custody.py');load('scripts.r12_schema_admission',Path('/tmp/oba-r12-schema-proposal-20261217/r12_schema_admission.py'));v=load('r12_schedule_proposal',O/'proposed-schedule_runtime_metadata.py')
base=v.validate_custody(R);assert base==[],base
rows=json.loads((P/'proposal.json').read_bytes())['records']
with tempfile.TemporaryDirectory(prefix='oba-r12-shadow-')as td:
 root=Path(td)
 def split(rel):
  out=root/rel;out.mkdir(exist_ok=True,parents=True)
  for src in(R/rel).iterdir():
   dest=out/src.name
   if not dest.exists():dest.symlink_to(src,target_is_directory=src.is_dir())
 def open_dir(rel):
  x=root/rel
  if x.is_symlink():x.unlink()
  split(rel)
 split(Path('.'));open_dir(Path('rules'));open_dir(Path('rules/openfdd'));open_dir(Path('docs'));open_dir(Path('docs/evidence'))
 for row in rows:
  rel=Path(row['path']);x=root/rel.parent
  if x.is_symlink():open_dir(rel.parent)
  dest=root/rel
  if dest.is_symlink():dest.unlink()
  dest.write_bytes((P/'proposed'/rel).read_bytes())
 e=root/h.EVIDENCE;e.mkdir(parents=True)
 (e/'proposal.json').write_bytes((P/'proposal.json').read_bytes())
 for side in ['before','proposed']:
  for row in rows:
   rel=Path(row['path']);dest=e/side/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((P/side/rel).read_bytes())
 shadow=v.validate_custody(root);assert shadow==[],shadow
 checks=[]
 for row in rows:
  if row['path']not in json.loads((R/'docs/evidence/openfdd-schedule-runtime-metadata-20261215/_generated/protected-preimages.json').read_text()):continue
  dest=root/row['path'];body=dest.read_bytes();dest.write_bytes(body+b'\n');errors=v.validate_custody(root);assert f"Preexisting protected file changed: {row['path']}"in errors,errors;dest.write_bytes(body);checks.append(row['path'])
r={'baselineCustodyErrors':base,'approved22ShadowCustodyErrors':shadow,'protectedMutationsRefused':checks,'nativeCalls':False};(O/'fallback-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
