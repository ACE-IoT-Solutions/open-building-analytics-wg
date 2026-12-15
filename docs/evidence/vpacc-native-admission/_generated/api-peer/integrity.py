import pathlib,json,hashlib,subprocess
out=[]
for root,commit,sha in [('/tmp/oba-vpacc-python-blind-20261215','c34f9d82e3780c99a86354203f11839abf74e4cf','bc7d4b16889db48c592418def9cfca028458484f0f1f9b0ed4bdac5b38ff1dc3'),('/tmp/oba-vpacc-rust-blind-20261215','f7c0422f3a40c87506039cc5e81d303d2c94d533','9ea7b83a1ba78886cd7da4167d64e3d53e96a9c4e0399fb9eb735c1066934ae5')]:
 p=pathlib.Path(root);f=p/'FREEZE.json';m=json.loads(f.read_text());mismatch=[s for s,h in m['files'].items() if hashlib.sha256((p/s).read_bytes()).hexdigest()!=h];head=subprocess.check_output(['git','-C',root,'rev-parse','HEAD'],text=True).strip();status=subprocess.check_output(['git','-C',root,'status','--porcelain'],text=True);out.append(dict(root=root,freeze=hashlib.sha256(f.read_bytes()).hexdigest()==sha,head=head,commitMatches=head==commit,manifestMismatches=mismatch,status=status))
print(json.dumps(out,indent=2))
