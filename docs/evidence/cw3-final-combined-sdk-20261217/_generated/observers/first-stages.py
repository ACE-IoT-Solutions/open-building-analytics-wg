import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
b=Path(__file__).parent;s=b/'source'; stages=[]
env=dict(os.environ,UV_PROJECT_ENVIRONMENT=str(b/'unused-project-env'),CARGO_HOME='/tmp/oba-fc06-cargo-cache',CARGO_INCREMENTAL='0',CARGO_BUILD_JOBS='2')
def run(name,args,cwd=s,extra=None):
 assert shutil.disk_usage(b).free>3*1024**3
 with (b/(name+'.log')).open('wb') as log:p=subprocess.run(args,cwd=cwd,env=dict(env,**(extra or {})),stdout=log,stderr=subprocess.STDOUT)
 stages.append({'name':name,'command':list(map(str,args)),'cwd':str(cwd),'exitCode':p.returncode});(b/'first-stages.json').write_text(json.dumps(stages,indent=2)+'\n');print(name,p.returncode,flush=True)
 if p.returncode:raise SystemExit(p.returncode)
run('python-actual-sdist-wheel-installed-global',['/tmp/oba-oa1-public-full-env-20261216/bin/python',str(s/'scripts/python_package/acceptance.py'),'--out',str(b/'python-sdk')])
run('rust-package-current',['cargo','+1.85.0','package','-p','oba-rules','--allow-dirty','--no-verify','--offline','--locked'],extra={'CARGO_TARGET_DIR':str(b/'package-target')})
artifact=b/'package-target/package/oba-rules-0.1.0.crate';shutil.copy2(artifact,b/artifact.name)
info={'path':str(b/artifact.name),'bytes':artifact.stat().st_size,'sha256':hashlib.sha256(artifact.read_bytes()).hexdigest(),'limit':10*1024**2};(b/'rust-package-size.json').write_text(json.dumps(info,indent=2)+'\n');assert info['bytes']<=info['limit'],info
# Preserve the actual consumer before science and before the harness's deliberate
# APAR tamper/rebuild, without changing its native requests/comparison/assertions.
original=(s/'scripts/rust_package/acceptance.py').read_text();observer=original.replace('ROOT = Path(__file__).resolve().parents[2]', 'ROOT = Path('+repr(str(s))+')',1)
needle='    with (\n        (destination / "requests.jsonl").open() as source,'
assert observer.count(needle)==1
capture='''    used = destination / "used-consumer-before-science"
    shutil.copy2(consumer / "target/debug/oba-external-acceptance", used)
    (destination / "used-consumer-before-science.json").write_text(json.dumps({"path":str(used),"sha256":digest(used)},indent=2)+"\\n")
'''
observer=observer.replace(needle,capture+needle,1);obs=b/'rust-observer';obs.mkdir()
(obs/'acceptance.py').write_text(observer)
for name in ['consumer.rs','compare.py']:shutil.copy2(s/'scripts/rust_package'/name,obs/name)
(b/'rust-observer-delta.json').write_text(json.dumps({'originalSha256':hashlib.sha256(original.encode()).hexdigest(),'observerSha256':hashlib.sha256(observer.encode()).hexdigest(),'scope':'ROOT locator and pre-science used-binary capture only; scientific requests/expected/assertions unchanged'},indent=2)+'\n')
run('rust-full-extracted-tests-and-global',['/tmp/oba-oa1-public-full-env-20261216/bin/python',str(obs/'acceptance.py'),'--out',str(b/'rust-sdk'),'--toolchain','1.85.0','--archive',str(b/artifact.name)])
