from pathlib import Path
import json,subprocess,hashlib,tarfile
p=Path('/tmp/oba-vpacc-json-kind-proof-20261215');cli=p/'installed/bin/oba-cli';old=Path('/tmp/oba-vpacc-native-production-20261215/target/debug/oba-cli');request=p/'cli-request.json'
records=[];actual=[]
vp=Path('/tmp/oba-vpacc-first-native-replay-20261215/requests.jsonl').read_text().splitlines()
econ=json.loads(Path('/tmp/oba-econ-worker-proof-20261215/cases355.json').read_text())
for family,rows in [('vpacc',[(json.loads(s)['ruleId'],s) for s in vp]),('economizer',[(r['ruleId'],r['request']) for r in econ])]:
 for i,(rule,text) in enumerate(rows):
  request.write_text(text)
  def run(binary):
   r=subprocess.run([str(binary),family,'--rule',rule,'--request',str(request)],capture_output=True)
   return r.returncode,r.stdout.decode(),r.stderr.decode()
  a,b=run(cli),run(old)
  assert a==b,(family,i,a,b)
  actual.append({'family':family,'index':i,'exit':a[0],'stdout':a[1],'stderr':a[2]})
 records.append({'family':family,'cases':len(rows),'byteExact':True})
request.write_text(json.loads((p/'econ-controls.json').read_text())[0]['request'])
r=subprocess.run([str(cli),'economizer','--rule','openfdd.econ-1','--request',str(request)],capture_output=True,text=True)
a=json.loads(r.stderr);assert a['code']=='invalid_parameter' and a['path']=='/params/econ1_damper_max'
(p/'econ-cli-corrected.json').write_text(r.stderr)
(p/'installed-cli-actual.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in actual))
packages=[]
for crate in ['oba-rules','oba-cli']:
 archive=Path('/tmp/oba-vpacc-json-kind-boundary-20261215/target/package')/f'{crate}-0.1.0.crate'
 extracted=p/'packages'/f'{crate}-0.1.0';count=0
 with tarfile.open(archive) as tar:
  for m in tar:
   if not m.isfile():continue
   rel=Path(m.name).relative_to(f'{crate}-0.1.0')
   body=tar.extractfile(m).read();assert body==(extracted/rel).read_bytes()
   if str(rel) in ['Cargo.toml','Cargo.toml.orig','Cargo.lock','.cargo_vcs_info.json']:continue
   source=Path('/tmp/oba-vpacc-json-kind-boundary-20261215/packages/rust/crates')/crate/rel
   assert source.read_bytes()==body,rel
   count+=1
 packages.append({'crate':crate,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'payloadFilesMatchSourceAndExtracted':count})
receipt={'replays':records,'correctedEconCLI':a,'packages':packages,'installedExecutableSHA256':hashlib.sha256(cli.read_bytes()).hexdigest(),'install':'Actual extracted CLI crate, actual extracted patched core; Rust1.85 offline --locked --debug; shared target to conserve disk'}
(p/'package-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
