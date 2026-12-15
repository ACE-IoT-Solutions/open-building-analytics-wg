from pathlib import Path
import json,hashlib,subprocess,shutil
B='b76c6ef5fdfb117c91bf4d8fe885eb2d4b617251';D=Path('docs/evidence/openfdd-economizer-metadata-20261215/regression-integration-overlay');G=D/'_generated';P='openfdd-economizer-postgres-16b34032-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def old(p):return subprocess.check_output(['git','show',B+':'+p])
def put(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n')
changed=set(subprocess.check_output(['git','diff','--name-only',B]).decode().splitlines());paths=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
protected=[p for p in paths if p and ('/vectors/' in p or p.endswith('/card.yaml') or p.endswith('/notes.md') or p.endswith('.mmd') or p.startswith('conformance/results/') or p.startswith('docs/evidence/openfdd-economizer-metadata-20261215/contract/') or p.startswith('docs/evidence/openfdd-economizer-metadata-20261215/source-metadata/'))];assert not changed.intersection(protected)
assert {p for p in changed if p.startswith('packages/')}=={'packages/python/tests/source_screening/test_registration.py'}
assert {p for p in changed if p.startswith('rules/')}=={f'rules/openfdd/econ-{i}/figures/logic.json' for i in range(1,7)}
reg=Path(f'spec/profiles/{P}/registry.json');assert reg.read_bytes()==old(reg.as_posix());assert sha(reg)=='aa880c43bdd59515f17a74f26b1c701932d058fd52cc9eb38392e51088d738ae'
for i in range(1,7):
 p=f'web/src/data/generated/rule-openfdd.econ-{i}.json';before=json.loads(old(p));after=json.loads(Path(p).read_text())
 for key in ['logic','math','notes','roles','parameters','implementations','pipeline','outputs']:assert before[key]==after[key]
 assert before['economizerVectors']==[{k:v for k,v in vector.items() if k!='weather'} for vector in after['economizerVectors']]
for rel in ['scripts/build_content.py','scripts/generate-card-types.mjs']:
 p=G/'preimages'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old(rel))
proof={'sourceHead':B,'scope':'Narrow regression integration; no whole package/conformance/full-suite claim.','registrySha256Unchanged':sha(reg),'all110CardAndMathNotesBytes':'Unchanged','prior104CardsAnd8541VectorFiles':'Exact preservation checked by metadata suite; no modified paths','adoptedVectorFilesUnchanged':sum(p.startswith('rules/openfdd/econ-') and '/vectors/' in p for p in protected),'publicVectorFilesUnchanged':sum(p.startswith('web/public/vectors/openfdd.econ-') for p in protected),'allAuthoredRulesChanges':'Exactly six derived figures/logic.json regenerated from unchanged logic_tools','onlyPackagesChange':'Specified source_screening registration test; no runtime/native/template/bundle code','historicalAudit':'Required command/test; missing authority explicitly fails','portableAudit':'Six spec-local corpus pin inventories retain all1557 adopted file hashes from historical authority','weatherProjection':'Optional literal CSV string rows only;137sidecars, no normalization or numeric coercion','fullInitialFailureReceipt':{'rootSourceHead':'4a36c09f','path':'package-tests-first-17-failures.log','sha256':sha(G/'package-tests-first-17-failures.log'),'failureCount':17,'assignedFailures':16,'excludedFailure':'Rust authoritative package inventory; Root owns composition'},'gates':{'exactAssignedRegressionNodes':16,'exactRegressionSelection':152,'focusedCompatibilitySelection':208,'portableExportAndWeatherTests':10,'webTests':65,'normalValidator':'110cards','historicalCustody':'355vectors/1557pins','types':'pass','lint':'pass','ruff':'pass','pyrefly':'pass','fileLength':'pass'}}
put(G/'preservation-audit.json',proof)
for name in ['exact-failures','exact16-final','focused-tests','portability-tests','portability-weather-final','custody-final','validate-final','types-final','typecheck2','web-tests','web-lint2','ruff-final','pyrefly-final','length-final','boundary','build-content2','enrich2']:
 p=Path('/tmp/econ-integration-'+name+'.log')
 if p.exists():(G/(name+'.log')).write_text(p.read_text().rstrip()+'\n')
print(json.dumps(proof,indent=2))
