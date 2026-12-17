from pathlib import Path
import hashlib,json,shutil,subprocess
r=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg');p=Path(__file__).parent
q=r/'docs/evidence/r-economizer-native-source-20261217/_generated/source-quality';q.mkdir()
for name in ['NAMESPACE','man/oba_run_economizer.Rd','man/oba_run_economizer_json.Rd','man/oba_run_economizer_csv_json.Rd','inst/source-manifest.json']:
 source=p/'package-after'/name; target=r/'packages/r'/name;target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(source,target)
for source in sorted(p.iterdir()):
 if source.is_file() and source.suffix in ('.json','.stdout','.stderr','.py','.diff'):
  shutil.copy2(source,q/source.name)
old=json.loads(subprocess.check_output(['git','show','7ddff8de:packages/r/inst/source-manifest.json'],cwd=r));new=json.loads((r/'packages/r/inst/source-manifest.json').read_bytes())
changed=[k for k in old['functions'] if old['functions'][k]!=new['functions'].get(k)]
assert changed==['.oba_source_manifest','oba_rules','oba_run','oba_run_with_diagnostics'],changed
assert len(old['functions'])==460 and len(new['functions'])==503
files={}
for name in subprocess.check_output(['git','ls-files','--modified','packages/r'],cwd=r).decode().splitlines():
 files[name]=hashlib.sha256((r/name).read_bytes()).hexdigest()
for name in ['packages/r/man/oba_run_economizer.Rd','packages/r/man/oba_run_economizer_json.Rd','packages/r/man/oba_run_economizer_csv_json.Rd']:
 files[name]=hashlib.sha256((r/name).read_bytes()).hexdigest()
receipt={'scope':'source-only parse/style/lintr/roxygen/manifest; no FDD, tests, artifact build/install or oracle calls','reviewedSource':'7ddff8de55d3eabfd7dd1e094101f1662127ee30','image':'4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e','parseFiles':171,'selectedLintFiles':25,'lintrFinal':0,'oldFunctions':460,'newFunctions':503,'changedExistingFunctions':changed,'allOtherOriginalFunctionsExact':456,'filesAfterGeneration':files,'firstFailures':['style cache attempted read-only root; fixed owned /tmp cache','strict AST assertion rejects tool singleton braces; exact lexical tokens checked except braces/comments/semicolon separators','first token observer omitted semicolon/newline equivalence; retained corrected token witness','lintr30 then7 then2 style findings; final0'],'captureLimits':'Token witness precedes manual lint wrapping. Existing handwritten equations are unchanged; producer nested map/write refactored into two pure metadata assignments. All full source diffs retained. No global signedzero/MAX tie parity claim.'}
(q/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('source-generation receipt complete;456 old functions exact,4 declared changes,43 new')
