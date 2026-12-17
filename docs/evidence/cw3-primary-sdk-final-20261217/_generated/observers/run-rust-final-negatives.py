import hashlib,json,os,shutil,subprocess,tarfile
from pathlib import Path
b=Path(__file__).parent;cache=Path('/tmp/oba-cw3-primary-private-target-20261217');env=dict(os.environ,CARGO_HOME='/tmp/oba-fc06-cargo-cache',CARGO_TARGET_DIR=str(cache),CARGO_INCREMENTAL='0');allrows=[]
def run(args,folder,name,cwd):
 with (folder/(name+'.log')).open('wb') as log:p=subprocess.run(args,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
 allrows.append(dict(name=name,command=args,cwd=str(cwd),exit=p.returncode));return p.returncode
for kind in ('bad-card','bad-profile','missing-authority','stale-authority'):
 folder=b/'rust-final-negatives'/kind;crate=folder/'oba-rules-0.1.0'
 assert run(['cargo','+1.85.0','package','--allow-dirty','--no-verify','--offline','--locked'],folder,'package-first',crate)==0
 artifact=folder/'oba-rules-0.1.0.crate';shutil.copy2(cache/'package/oba-rules-0.1.0.crate',artifact);assert artifact.stat().st_size<=10485760
 with tarfile.open(artifact) as t:t.extractall(folder/'extracted',filter='data')
 consumer=folder/'consumer';shutil.copytree(b/'rust-v6-consumer',consumer)
 p=consumer/'Cargo.toml';text=p.read_text().replace('../rust-v6-extracted/oba-rules-0.1.0','../extracted/oba-rules-0.1.0');p.write_text(text)
 code=run(['cargo','+1.85.0','build','--offline','--locked'],folder,'actual-extracted-build-first',consumer)
 if kind in ('missing-authority','stale-authority'):
  assert code!=0,(kind,'strict build accepted corrupt authority')
  continue
 assert code==0,kind
 exe=folder/'used-consumer';shutil.copy2(cache/'debug/cw-primary-packaged-consumer',exe);(folder/'poison.bin').write_bytes(b'\xff{poison');rows=[]
 for rule in ('openfdd.cw-apr-1','openfdd.cw-fan-1','openfdd.cw-opt-1','unknown'):
  for mode in ('--preflight',str(folder/'poison.bin')):
   p=subprocess.run([str(exe),rule,mode],capture_output=True);key=rule+'--'+('preflight' if mode=='--preflight' else 'poison');(folder/(key+'.stdout')).write_bytes(p.stdout);(folder/(key+'.stderr')).write_bytes(p.stderr);actual=json.loads(p.stdout)
   assert p.returncode==0 and actual['error']['code']=='profile_unavailable' and actual['error']['path']==''
   rows.append(dict(ruleId=rule,mode=mode,actual=actual,exit=p.returncode))
 (folder/'actual-gates-first.json').write_text(json.dumps(dict(binarySha256=hashlib.sha256(exe.read_bytes()).hexdigest(),controls=rows),indent=2)+'\n')
(b/'rust-final-negatives/first-results.json').write_text(json.dumps(allrows,indent=2)+'\n')
print('PASS all four physical crate variants')
