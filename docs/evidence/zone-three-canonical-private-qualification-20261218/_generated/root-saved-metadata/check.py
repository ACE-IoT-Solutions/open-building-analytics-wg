import collections,hashlib,json,os,stat
from pathlib import Path
root=Path('/tmp/oba-zone-three-canonical-qualification-source5-first-20261218')
outer=Path('/tmp/oba-zone-three-canonical-root-outer-first-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert json.loads((outer/'terminal.json').read_bytes())['exitCode']==0
index=json.loads((outer/'saved-output-index.json').read_bytes())
paths={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
assert paths==set(index) and len(index)==561
for rel,row in index.items():
 b=(root/rel).read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256']
before=json.loads((root/'custody-before.json').read_bytes())
after=json.loads((root/'custody-after.json').read_bytes())
assert before==after and not before['errors']
for name,row in after['files'].items():
 path=Path(name);st=path.lstat()
 assert stat.S_IMODE(st.st_mode)==row['mode'] and stat.S_IFMT(st.st_mode)==row['kind']
 if path.is_symlink():
  assert os.readlink(path)==row['target'] and str(path.resolve())==row['resolved']
  if 'targetSHA256' in row:assert sha(path.read_bytes())==row['targetSHA256']
 elif path.is_file():
  raw=path.read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
assert json.loads((root/'outer-status.json').read_bytes())['status']==0
assert json.loads((root/'worker-status.json').read_bytes())['status']=='PASS'
assert (root/'options-before.json').read_bytes()==(root/'options-after.json').read_bytes()
markers={}
for rel in ['canonical27.json','stages48.json','signal9.json','absence5.json','transport18.json']:
 value=json.loads((root/rel).read_bytes());assert value['result']=='PASS';markers[rel]=value
for name in ['dewpoint','wetbulb']:
 value=json.loads((root/('weather-'+name+'.comparison.json')).read_bytes())
 assert value=={'result':'PASS','rows':17};markers[name]=value
warnings=collections.Counter();errors=[]
for path in root.glob('*.error-warnings.json'):
 value=json.loads(path.read_bytes())
 if value['error']:errors.append({'file':path.name,'error':value['error']})
 for row in value['warnings']:warnings[(row['category'],row['message'])]+=1
assert not errors
receipt={'result':'PASS_SAVED_BYTES_CUSTODY_AND_STATUS_ONLY','outputFiles':561,'opaqueCaptures':len(list(root.glob('*.opaque.pickle'))),'currentCustodyEntries':len(after['files']),'markers':markers,'recordedExceptionCount':len(errors),'warningCounts':[{'category':k[0],'message':k[1],'count':v} for k,v in warnings.items()],'independentWholeNumericalReview':'Pending separate trusted saved-pickle review; no unpickle or evaluator called here','scientificReplayCalls':0,'limits':'Internal W1/W2weather and W4semantic unreturned auxiliary sidecars remain outside this API capture; transport18 is worksheet-only'}
Path('/tmp/oba-zone-three-canonical-parent-saved-metadata-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
