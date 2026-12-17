"""Source/Git/CSV metadata checks only; never load R or evaluate a rule."""
from pathlib import Path
import subprocess,json,hashlib,csv,re
r=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg');out=Path(__file__).parent;base='eb509fa0'
subprocess.run(['git','diff','--exit-code',base,'--','packages/r/R','packages/r/NAMESPACE','rules','spec'],cwd=r,check=True,stdout=subprocess.DEVNULL)
assert not subprocess.check_output(['git','ls-files','--others','--exclude-standard','packages/r/R','rules','spec'],cwd=r).strip()
root=r/'packages/r/inst/extdata/lbnl-sdahu';meta=json.loads((root/'provenance.json').read_bytes());assert len(meta['files'])==9
for name,pin in meta['files'].items():
 raw=(root/name).read_bytes();assert len(raw)==pin['bytes']and hashlib.sha256(raw).hexdigest()==pin['sha256'];assert raw==subprocess.check_output(['git','show',base+':'+pin['sourcePath']],cwd=r)
for name in ['fault-plot-observations.csv','baseline-plot-observations.csv']:
 with(root/name).open(newline='')as f:assert len(list(csv.DictReader(f)))==240
html=(r/'packages/r/vignettes/lbnl-command-position.Rhtml').read_text();assert hashlib.sha256((root/'provenance.json').read_bytes()).hexdigest()in html
chunks=re.findall(r'<!--begin[.]rcode[^\n]*\n(.*?)end[.]rcode-->',html,re.S);assert len(chunks)==8
assert html.count('oba_run_with_diagnostics(id, input, params = case$params)')==1
assert 'timestamp_utc'not in(root/'fault-plot-observations.csv').read_text().splitlines()[0]
paths=[r/'packages/r/DESCRIPTION',r/'packages/r/inst/NOTICE',r/'packages/r/vignettes/lbnl-command-position.Rhtml',*sorted(p for p in root.rglob('*')if p.is_file())]
receipt={'status':'SOURCE_DATA_ONLY_UNEXECUTED','base':subprocess.check_output(['git','rev-parse',base],cwd=r).decode().strip(),'rNativeFunctionsChanged':0,'exportsCardsSchemasExpectedChanged':False,'literalFilesExact':9,'literalRowsPerObservationFile':240,'chunksUnexecuted':8,'newNativeExampleCallsPlanned':1,'newNativeLbnlCallsPlanned':0,'functionManifestGenerationPendingReview':True,'files':{p.relative_to(r).as_posix():{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}for p in paths}}
(out/'source-checkpoint.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SOURCE/DATA ONLY PASS;no R calls;9original literal assets exact;runtime544unchanged')
