from pathlib import Path
import argparse,hashlib,json,os,runpy,subprocess,sys
P=Path(__file__).resolve().parent;S=P/'source';ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve();PYTHON='/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python';H=lambda b:hashlib.sha256(b).hexdigest()
sys.path.insert(0,str(S))
p=argparse.ArgumentParser();p.add_argument('--expected-root-head',required=True);p.add_argument('--go',required=True);a=p.parse_args();assert a.go=='AXON_CLOSED_DEFAULT59'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==a.expected_root_head;assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
ready=json.loads((P/'closure-ready.json').read_bytes());pins=json.loads((P/'closed-inputs.json').read_bytes());digest=ready['closedContextDigest']
for rel,pin in pins['inputs'].items():
 for base in [ROOT,S]:
  raw=(base/rel).read_bytes();assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'],(str(base),rel)
for base in [ROOT,S]:assert runpy.run_path(str(base/'conformance/provenance.py'))['corpus_digest'](base,'axon')==digest
art=json.loads((Path('/tmp/oba-apar-axon-default-current-first-20261217')/'actual-build-artifacts.json').read_bytes())
for rel,pin in art.items():assert H((S/'packages/axon'/rel).read_bytes())==pin['sha256']
(P/'closed-run-before.json').write_text(json.dumps({'rootHead':a.expected_root_head,'sourceBase':ready['sourceBase'],'sourceUpdates':'same actual generated funcs;98 original shared JSON;5 exact638 conformance test files','corpusDigest':digest,'inputFiles':len(pins['inputs']),'allRootAndStageInputBytesEqual':True,'reusedActualLibrarySha256':ready['actualUsedLibrarySha256'],'normalOnly':True,'noRestamp':True},indent=2)+'\n')
argv=[PYTHON,'-m','packages.axon.runner','--root',str(S),'--rules','*','--out',str(P/'normal59-closed-first.json')];env={**os.environ,'PYTHONPATH':str(S),'OBA_REPOSITORY_ROOT':str(S),'PYTHONDONTWRITEBYTECODE':'1','UV_NO_SYNC':'1'}
assert not (P/'normal59-closed-first.json').exists();(P/'live-progress.json').write_text(json.dumps({'phase':'normal59-closed-first','status':'RUNNING','pid':os.getpid(),'argv':argv})+'\n')
with (P/'normal59-closed-first.log').open('xb') as log:rc=subprocess.run(argv,cwd=S,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
(P/'normal59-closed-first-exit.json').write_text(json.dumps({'exit':rc,'argv':argv})+'\n');(P/'live-progress.json').write_text(json.dumps({'phase':'normal59-closed-first','status':'PASS' if rc==0 else 'STOPPED FIRST FAILURE','exit':rc})+'\n');raise SystemExit(rc)
