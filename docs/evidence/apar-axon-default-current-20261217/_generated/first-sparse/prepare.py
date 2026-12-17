from pathlib import Path
import collections,hashlib,json,shutil,subprocess,sys
ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve();OUT=Path(__file__).resolve().parent;HEAD='140fb2ce8cf627c36282aa4404be119e1e1e76c4';S=OUT/'source'
assert shutil.disk_usage(OUT).free>=3*1024**3
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==HEAD
assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
S.mkdir();H=lambda b:hashlib.sha256(b).hexdigest()
for name in ['rules','spec','classifiers','conformance','scripts']:
 shutil.copytree(ROOT/name,S/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.pytest_cache'))
(S/'packages').mkdir();shutil.copytree(ROOT/'packages/axon',S/'packages/axon',ignore=shutil.ignore_patterns('build','lib','__pycache__','*.pyc','.pytest_cache'))
for name in ['pyproject.toml','uv.lock','AGENTS.md']:shutil.copy2(ROOT/name,S/name)
sys.path.insert(0,str(ROOT))
from conformance.schedule_runtime import copy_context
from scripts.apar_r_custody import custody_paths as apar_paths
from scripts.aircx_r_custody import custody_paths as aircx_paths
copy_context(ROOT,S)
for p in set(apar_paths(ROOT)+aircx_paths(ROOT)):
 target=S/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
w=ROOT/'packages/axon/build/runtime/image-witness.json';target=S/'packages/axon/build/runtime/image-witness.json';target.parent.mkdir(parents=True);shutil.copy2(w,target)
witness=json.loads(w.read_bytes());assert witness['imageId']=='477cbdb3f5a5f5fb64e59c4b536040c89f2c014272fb5507f838347d685a292a' and witness['inputsDigest']=='261f29af8c7cc5707dc4f33e47b39d26da8d7baced6ab479d7dc0f1f1c96f025'
cards=[];pairs=[];apar=[]
for p in sorted((S/'rules').rglob('card.yaml')):
 c=json.loads(p.read_bytes());original=ROOT/p.relative_to(S);assert p.read_bytes()==original.read_bytes();cards.append(c)
 if c['implementations']['axon']['status'] not in ['implemented','verified']:continue
 if c['id'].startswith('apar.'):
  assert c['implementations']['axon']['status']=='implemented' and c['implementations']['axon']['path']=='packages/axon/native/apar/api.axon';apar.append(c['id'])
 for q in sorted(p.parent.glob('vectors/*/case.json')):pairs.append((c['id'],json.loads(q.read_bytes())['id']))
assert len(cards)==118 and len(set(a for a,b in pairs))==59 and len(pairs)==len(set(pairs))==1769 and len(apar)==28 and sum(a.startswith('apar.') for a,b in pairs)==351
snapshot={}
for p in sorted(S.rglob('*')):
 if p.is_file() and not {'__pycache__','build','lib'}.intersection(p.relative_to(S).parts):
  rel=p.relative_to(S).as_posix();b=p.read_bytes();assert b==(ROOT/rel).read_bytes();snapshot[rel]={'bytes':len(b),'sha256':H(b)}
(OUT/'source-before.json').write_text(json.dumps(snapshot,indent=2)+'\n')
(OUT/'membership-before.json').write_text(json.dumps({'head':HEAD,'catalog':118,'rules':59,'cases':1769,'aparRules':28,'aparCases':351,'pairs':pairs,'cardMutation':False,'allStagedBytesEqualFrozenRoot':True,'runtime':witness},indent=2)+'\n')
print(json.dumps({'preparedExactHead':HEAD,'sourceFiles':len(snapshot),'rules':59,'cases':1769,'noOverlays':True}),flush=True)
