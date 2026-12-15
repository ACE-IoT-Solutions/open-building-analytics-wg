from pathlib import Path
import json,hashlib,subprocess
B='0e555b9cf8cd27ef103dafa3bbc421502baa303d';D=Path('docs/evidence/openfdd-economizer-metadata-20261215/math-presentation-overlay');G=D/'_generated';P='openfdd-economizer-postgres-16b34032-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def old(p):return subprocess.check_output(['git','show',B+':'+p])
reg=Path(f'spec/profiles/{P}/registry.json');assert reg.read_bytes()==old(reg.as_posix());assert sha(reg)=='aa880c43bdd59515f17a74f26b1c701932d058fd52cc9eb38392e51088d738ae'
for i in range(1,7):
 cp=Path(f'rules/openfdd/econ-{i}/card.yaml');np=cp.with_name('notes.md');pre=G/f'preimages/econ-{i}';before=json.loads((pre/'card.yaml').read_text());after=json.loads(cp.read_text());bm=before.pop('math');am=after.pop('math');assert before==after
 assert (pre/'card.yaml').read_bytes()==old(cp.as_posix());assert (pre/'notes.md').read_bytes()==old(np.as_posix())
 def parts(s):start=s.index('## Comparison and symbols');end=s.index('Optional role bindings',start);return s[:start],s[start:end],s[end:]
 bn=parts((pre/'notes.md').read_text());an=parts(np.read_text());assert bn[0]==an[0] and bn[2]==an[2]
 put(D/f'field-diffs/econ-{i}.json',{'card':cp.as_posix(),'cardField':'/math','mathBefore':bm,'mathAfter':am,'notes':np.as_posix(),'notesField':'Comparison and symbols section only','notesSectionBefore':bn[1],'notesSectionAfter':an[1],'allOtherCardAndNoteFields':'exactly unchanged'})
changed=set(subprocess.check_output(['git','diff','--name-only',B]).decode().splitlines());paths=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
protected=[p for p in paths if p and ('/vectors/' in p or p.startswith('packages/') or p.startswith('conformance/results/') or p.startswith('docs/evidence/openfdd-economizer-metadata-20261215/contract/') or p.startswith('docs/evidence/openfdd-economizer-metadata-20261215/source-metadata/'))];assert not changed.intersection(protected)
assert Path('scripts/render-notes.mjs').read_bytes()==old('scripts/render-notes.mjs')
for i in range(1,7):
 p=f'web/src/data/generated/rule-openfdd.econ-{i}.json';before=json.loads(old(p));after=json.loads(Path(p).read_text())
 for key in ['logic','roles','parameters','implementations','economizerVectors','pipeline','outputs']:assert before[key]==after[key]
put(G/'preservation-audit.json',{'sourceHead':B,'scope':'Math and notes presentation only; independent scientific presentation review still required.','registrySha256Unchanged':sha(reg),'sourceCardsOnlyDifferAt':'/math','sourceNotesOnlyDifferAt':'Comparison and symbols section','protectedTrackedFilesUnchanged':len(protected),'adoptedVectorFilesUnchanged':sum(p.startswith('rules/openfdd/econ-') and '/vectors/' in p for p in protected),'publicVectorFilesUnchanged':sum(p.startswith('web/public/vectors/openfdd.econ-') for p in protected),'prior104CardsAnd8541VectorFiles':'Exact preservation checked by metadata tests','globalNotesRenderer':'Exact bytes unchanged','nativeKernelsAndConformanceReports':'No changes or numerical producers','generatedScientificFields':'logic,roles,parameters,implementations,economizerVectors,pipeline,outputs unchanged','displayedSymbols':sum(len(json.loads(p.read_text())['math']['symbols']) for p in Path('rules/openfdd').glob('econ-*/card.yaml'))})
for name in ['metadata-tests','metadata-tests2','web-tests-initial','web-tests2','validate2','types','typecheck','lint','ruff','pyrefly','length','build-content2','enrich2']:
 p=Path('/tmp/econ-math-'+name+'.log')
 if p.exists():(G/(name+'.log')).write_text(p.read_text().rstrip()+'\n')
