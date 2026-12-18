"""Fresh native CDL ordinary generation/execution from exact current source."""
import hashlib,json,os,shutil,subprocess,tomllib
from pathlib import Path
B=Path(__file__).parent;R=B/'source';PY=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13');CARGO=B/'cargo-home';CARGO.mkdir();registry=CARGO/'registry';registry.mkdir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
original=Path('/Users/acedrew/.cargo/registry');shutil.copytree(original/'index',registry/'index');copied=[]
for p in tomllib.loads((R/'packages/cdl/Cargo.lock').read_text())['package']:
 if not p.get('source','').startswith('registry+'):continue
 matches=[x for x in (original/'cache').glob('*/'+p['name']+'-'+p['version']+'.crate') if sha(x)==p['checksum']];assert matches,p
 src=matches[0];dst=registry/'cache'/src.parent.name/src.name;dst.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,dst);copied.append(dict(name=p['name'],version=p['version'],source=str(src),sha256=sha(dst)))
save(B/'cdl-offline-dependencies.json',dict(lockSha256=sha(R/'packages/cdl/Cargo.lock'),crateInputs=copied,privateIndexCopy=True,sharedCargoUntouched=True))
env=dict(os.environ,CARGO_HOME=str(CARGO),CARGO_TARGET_DIR=str(B/'cdl-target'),CARGO_NET_OFFLINE='true',PYTHONOPTIMIZE='0',TMPDIR=str(B/'tmp'));env.pop('PYTHONPATH',None)
def run(label,args):
 args=list(map(str,args));save(B/'commands'/(label+'.json'),dict(argv=args,cwd=str(R),env={k:env[k] for k in ('CARGO_HOME','CARGO_TARGET_DIR','CARGO_NET_OFFLINE','PYTHONOPTIMIZE','TMPDIR')}))
 with (B/'logs'/(label+'.stdout')).open('xb') as o,(B/'logs'/(label+'.stderr')).open('xb') as e:p=subprocess.run(args,cwd=R,env=env,stdout=o,stderr=e)
 save(B/'commands'/(label+'-exit.json'),dict(returncode=p.returncode));print(label,p.returncode,flush=True)
 if p.returncode:raise RuntimeError('FIRST CDL failure: '+label)
run('cdl-rustc-version-first',['rustc','--version','--verbose']);run('cdl-cargo-version-first',['cargo','--version','--verbose'])
tools={n:dict(path=shutil.which(n),resolved=str(Path(shutil.which(n)).resolve()),sha256=sha(Path(shutil.which(n)).resolve())) for n in ('rustc','cargo')};save(B/'cdl-toolchain-before.json',dict(tools=tools,scope='Actual observed1.99, not minimum1.85 qualification'))
run('cdl-normal-first',[PY,'-m','packages.cdl.generator.run','--root',R,'--artifacts',B/'cdl-artifacts','conformance','--out',B/'cdl-first.json'])
save(B/'cdl-complete.json',dict(report=str(B/'cdl-first.json'),minimumToolchainEstablished=False,actualArtifacts=str(B/'cdl-artifacts')))
print('CDL NORMAL COMPLETE',flush=True)
