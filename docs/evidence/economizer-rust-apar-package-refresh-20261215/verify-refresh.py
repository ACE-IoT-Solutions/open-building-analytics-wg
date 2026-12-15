import hashlib,json,subprocess,sys
from pathlib import Path
R=Path('/tmp/oba-economizer-rust-apar-refresh-20261215')
O=Path('/tmp/oba-economizer-rust-apar-refresh-proof-20261215')
ROOT=Path('/tmp/oba-economizer-python-production-20261215')
sys.path.insert(0,str(R))
from conformance.provenance import corpus_digest

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R,text=True).strip()
files=git('ls-files','--','packages/rust','Cargo.toml','Cargo.lock').splitlines()
inventory=[{'path':p,'sha256':sha(R/p)} for p in files]
(O/'_generated/source-inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
new=json.loads((O/'extracted-core/receipt.json').read_text())
old=json.loads(Path('/tmp/oba-economizer-rust-final-gates-20261215/extracted-core/receipt.json').read_text())
report=ROOT/'conformance/results/rust.json';d=json.loads(report.read_text())
checks={'sourceHead':git('rev-parse','HEAD'),'sourceClean':not git('status','--porcelain'),'rustDigest':corpus_digest(R,'rust'),'rootRustDigest':corpus_digest(ROOT,'rust'),'rootNormalReportDigest':d['corpusDigest'],'normalCases':len(d['results']),'normalAllPassed':all(x['pass'] for x in d['results']),'coreCaptureExactPriorBytes':new['actualSha256']==old['actualSha256'],'coreRequestsExactPriorBytes':new['inputSha256']==old['inputSha256'],'changedCoreSciencePaths':git('diff','--name-only','b263ccc2','HEAD','--','packages/rust/crates/oba-rules/src','rules','spec').splitlines()}
checks['digestsEqual']=checks['rustDigest']==checks['rootRustDigest']==checks['rootNormalReportDigest']
checks['archiveSourceExact']={}
for crate,path in [('oba-rules',O/'extracted-core/oba-rules-0.1.0'),('oba-cli',O/'extracted-cli/oba-cli-0.1.0')]:
 mapped=[]
 for p in path.rglob('*'):
  if p.is_file() and any(p.is_relative_to(path/x) for x in ['src','bundle']):
   rel=p.relative_to(path);expected=R/'packages/rust/crates'/crate/rel
   mapped.append({'path':str(rel),'sha256':sha(p),'sourceExact':expected.is_file() and p.read_bytes()==expected.read_bytes()})
 checks['archiveSourceExact'][crate]=all(x['sourceExact'] for x in mapped)
 (O/f'_generated/{crate}-archive-source-inventory.json').write_text(json.dumps(mapped,indent=2)+'\n')
checks['artifacts']={str(p):sha(p) for p in [O/'target/package/oba-rules-0.1.0.crate',O/'target/package/oba-cli-0.1.0.crate',O/'installed/bin/oba-cli',report,ROOT/'web/pkg/oba_wasm_bg.wasm']}
(O/'_generated/final-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
assert checks['sourceClean'] and checks['digestsEqual'] and checks['normalCases']==2737 and checks['normalAllPassed'] and checks['coreCaptureExactPriorBytes'] and all(checks['archiveSourceExact'].values()),checks
(O/'_generated/rust-conformance-matching.json').write_bytes(report.read_bytes())
print(json.dumps(checks,indent=2))
