import hashlib,json,re,subprocess,sys
from pathlib import Path
R=Path('/tmp/oba-economizer-rust-final-integrated-20261215');O=Path('/tmp/oba-economizer-rust-final-gates-20261215');sys.path.insert(0,str(R))
from conformance.provenance import corpus_digest
report=json.loads((O/'_generated/rust-conformance-final.json').read_text())
checks={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'sourceClean':not subprocess.check_output(['git','status','--porcelain'],cwd=R,text=True),'rustDigest':corpus_digest(R,'rust'),'rootCompositionRustDigest':corpus_digest(Path('/tmp/oba-economizer-python-production-20261215'),'rust'),'normalReportDigest':report['corpusDigest'],'normalCases':len(report['results']),'normalAllPassed':all(x['pass'] for x in report['results'])}
checks['digestsEqual']=len({checks[k] for k in ['rustDigest','rootCompositionRustDigest','normalReportDigest']})==1
checks['scientificSourceChanges']=subprocess.check_output(['git','diff','--name-only','03830b7f','HEAD','--','packages/rust/crates/oba-rules/src','packages/rust/crates/oba-cli/src','packages/rust/crates/oba-wasm/src','packages/python/src','spec/profiles'],cwd=R,text=True).splitlines()
checks['cardScientificFieldsExact']=[]
for n in range(1,7):
 p=f'rules/openfdd/econ-{n}/card.yaml';old=json.loads(subprocess.check_output(['git','show','03830b7f:'+p],cwd=R));new=json.loads((R/p).read_text())
 for x in (old,new):
  del x['implementations'];del x['nextChecks'];del x['applicability']['limitations']
 checks['cardScientificFieldsExact'].append({'id':n,'passed':old==new})
checks['workspaceTests']=sum(int(n) for n in re.findall(r'test result: ok\. (\d+) passed',(O/'_generated/workspace-test-final.log').read_text()))
checks['wasm']={}
for name in ['wasm-preflight-first.json','wasm-identity-controls-first.json','wasm355-first-actual-comparison.json']:
 d=json.loads((O/'_generated'/name).read_text());checks['wasm'][name]={k:v for k,v in d.items() if k not in ['records','results']}
checks['cliStagedSourceExact']=all(p.read_bytes()==(O/'cli-stage'/p.relative_to(R)).read_bytes() for p in (R/'packages/rust/crates/oba-cli').rglob('*') if p.is_file())
checks['artifactHashes']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [R/'web/pkg/oba_wasm_bg.wasm',R/'web/pkg/oba_wasm.js',O/'node-pkg/oba_wasm_bg.wasm',O/'installed/bin/oba-cli',O/'target/package/oba-cli-0.1.0.crate',O/'target/package/oba-rules-0.1.0.crate',O/'_generated/rust-conformance-final.json']}
(O/'_generated/final-checks.json').write_text(json.dumps(checks,indent=2)+'\n');print(json.dumps(checks,indent=2))
assert checks['sourceClean'] and checks['digestsEqual'] and not checks['scientificSourceChanges'] and all(x['passed'] for x in checks['cardScientificFieldsExact']) and checks['cliStagedSourceExact']
