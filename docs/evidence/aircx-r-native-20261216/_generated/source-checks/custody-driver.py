from pathlib import Path
import hashlib,json,tarfile,io,shutil,subprocess
repo=Path('/tmp/oba-apar-r-native-20261216')
out=repo/'docs/evidence/aircx-r-native-20261216/_generated/source-checks'
assert shutil.disk_usage(repo).free>3*1024**3
sha=lambda raw:hashlib.sha256(raw).hexdigest()
members={}
def add(path,name):
 assert path.is_file() and not path.is_symlink()
 assert not name.startswith('/') and '..' not in Path(name).parts and name not in members
 members[name]=path.read_bytes()
def files(root,label,filter=lambda p:True):
 for p in sorted(root.rglob('*')):
  if p.is_file() and filter(p):add(p,label+'/'+str(p.relative_to(root)))
static=Path('/tmp/oba-aircx-r-source-static-20261216')
files(static,'syntax',lambda p:p.suffix in ('.R','.stdout','.stderr','.json','.sha256'))
unit=Path('/tmp/oba-aircx-r-source-unit-first-20261216')
files(unit/'R','unit-first/R')
for p in sorted(unit.glob('*')):
 if p.is_file():add(p,'unit-first/'+p.name)
for p in sorted((unit/'tests/testthat').glob('test-aircx-*.R')):add(p,'unit-first/tests/testthat/'+p.name)
add(unit/'tests/testthat/fixtures/aircx/primitive-controls.json','unit-first/tests/testthat/fixtures/aircx/primitive-controls.json')
shapes=Path('/tmp/oba-aircx-r-source-shapes-first-20261217')
files(shapes,'native-shapes')
style=Path('/tmp/oba-aircx-r-source-style-20261216')
for p in sorted(style.glob('*')):
 if p.is_file():add(p,'format/'+p.name)
files(style/'current-before','format/ast-before')
files(style/'current-styled','format/ast-after')
lint=Path('/tmp/oba-aircx-r-source-lint-corrected-20261217')
for p in sorted(lint.glob('*')):
 if p.is_file():add(p,'lint/'+p.name)
files(lint/'R','lint/before/R')
files(lint/'conformance','lint/before/conformance')
files(lint/'tests/testthat','lint/before/tests/testthat',lambda p:p.suffix=='.R')
ledger={name:{'bytes':len(raw),'sha256':sha(raw)} for name,raw in sorted(members.items())}
ledger_raw=(json.dumps(ledger,indent=2)+'\n').encode()
members['members.json']=ledger_raw
archive=out/'source-checks.tar.gz'
with tarfile.open(archive,'w:gz',format=tarfile.PAX_FORMAT) as tar:
 for name,raw in sorted(members.items()):
  info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(raw))
seen=set()
with tarfile.open(archive) as tar:
 for item in tar:
  assert item.isfile() and item.name not in seen and not item.name.startswith('/') and '..' not in Path(item.name).parts
  seen.add(item.name);raw=tar.extractfile(item).read();assert raw==members[item.name]
assert seen==set(members)
source_paths=set((repo/'packages/r/R').glob('*.R'))
source_paths.update((repo/'packages/r/conformance').glob('*.R'))
source_paths.update(p for p in (repo/'packages/r/inst/aircx').rglob('*') if p.is_file())
source_paths.update((repo/'packages/r/tests/testthat').glob('test-aircx-*.R'))
source_paths.update(p for p in (repo/'packages/r/tests/testthat/fixtures/aircx').rglob('*') if p.is_file())
source_paths.update(repo/p for p in ['packages/r/NAMESPACE','packages/r/README.md'])
source={str(p.relative_to(repo)):{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(source_paths)}
(out/'source-custody.json').write_text(json.dumps(source,indent=2)+'\n')
receipt={'scope':'Private source/primitive/static checkpoint only; no package build/install/positive fixture/detector cohort/normal report',
 'sourceParent':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),
 'boundaryBasis':'2f750d871fd7751e94fec43702b3082dc15d5e34','cards':{'catalog':117,'productionRNative':62,'aircxNIM':17},
 'runtime':{'image':'sha256:4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e','version':'R version 4.6.2 (2026-10-29)','platform':'aarch64-unknown-linux-gnu','testthat':'3.3.2','lintr':'3.4.0','styler':'1.11.0','jsonlite':'2.0.0','digest':'0.6.39'},
 'sourceTests':{'blocks':6,'passingExpectations':140,'firstPrimitives':114,'positiveS3AndSafe':18,'nativeShapes':8,'previousRExecuted':False,'tablePriorityTestsExecuted':False},
 'lint':{'firstFindings':250,'correctedFullFindings':0,'laterAffectedFiles':['aircx-arithmetic.R','aircx-daily.R'],'laterFindings':0,'policyChanged':False},
 'sourceFunctions':{'old':257,'unchanged':252,'changedDispatchOrCustody':5,'added':158,'total':415},
 'archive':{'path':archive.name,'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes()),'safeUniqueRegularMembers':len(seen),'payloadBytes':sum(map(len,members.values())),'ledgerSha256':sha(ledger_raw),'allMembersReread':True},
 'resourceManifestSha256':sha((repo/'packages/r/inst/aircx/_generated/manifest.json').read_bytes()),
 'limits':['Earlier draft snapshots differ from final source; no blanket unchanged-AST claim','First styler failure: inaccessible default cache, retained full stderr; corrected child disabled cache','A wrapper attempt found no Python3 executable inside R container; wrapping was performed on host; no candidate evaluator ran','NAMESPACE exports staged; actual Roxygen/man/source-manifest generation awaits source review','Original454 expected bodies untouched; additional invalid-binding policy controls pending Root reconciliation']}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt['archive']))
