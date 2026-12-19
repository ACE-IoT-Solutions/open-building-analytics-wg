from pathlib import Path
import hashlib,json,os,stat
packet=Path('/tmp/oba-sensor-json-runtime-observer-traceback1-final1-precall-20261219');out=Path('/tmp/oba-json40-root-saved-review-20261219');seen={};links=[];trees=[]
def sha(p):
 d=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):d.update(b)
 return d.hexdigest()
def pin(p,v):
 p=Path(p);actual=(sha(p),p.stat().st_size,stat.S_IMODE(p.stat().st_mode))
 expected=(v['sha256'],v['bytes'],v.get('mode',actual[2]));assert actual==expected,str(p)
 old=seen.get(str(p));assert old is None or old==actual,str(p);seen[str(p)]=actual
assert sha(packet/'MANIFEST.json')=='78860b39bb55a1a8e6ffc480ef09958a4606f97ff64944627e9189b12fbf64ba'
m=json.loads((packet/'MANIFEST.json').read_bytes())
for v in m['files']:pin(packet/v['path'],v)
assert {p.name for p in packet.iterdir() if p.is_file()}=={v['path'] for v in m['files']}|{'MANIFEST.json'}
launch=json.loads((packet/'launch-before.json').read_bytes());assert sha(packet/'launch-before.json')=='93b0479ed219332b1eeef099575ce282fcff327e154d7435b940ed7b48ca3180'
for name,h in launch['pins'].items():assert sha(packet/name)==h
assert (packet/'first').is_dir() and not(packet/'first').is_symlink();assert(packet/'tmp').is_dir() and not(packet/'tmp').is_symlink() and not list((packet/'tmp').iterdir())
assert 'PYTHONINTMAXSTRDIGITS' not in launch['environment'] and 'PYTHONPATH' not in launch['environment']
assert launch['argv'][1:4]==['-P','-S','-B'] and launch['argv'][-2:]==['--go','ROOT_REVIEWED_SOURCE_JSON_COMPONENT40_ONLY']
def walk(v,base=None):
 if isinstance(v,list):
  for item in v:walk(item,base)
 elif isinstance(v,dict):
  base=Path(v['root']) if isinstance(v.get('root'),str) else base
  if 'path' in v and 'sha256' in v and 'bytes' in v:
   p=Path(v['path']);pin(p if p.is_absolute() else base/p,v)
  if {'root','files','links'}<=v.keys():
   expected={str(Path(x['path']).relative_to(base)) for x in v['files']}|set(v['links'])
   actual={str(p.relative_to(base)) for p in base.rglob('*') if p.is_file() or p.is_symlink()};assert actual==expected,str(base)
   trees.append(str(base))
   for name,info in v['links'].items():
    p=base/name;assert p.is_symlink() and os.readlink(p)==info['target'] and str(p.resolve())==info['resolved'];links.append(str(p))
  for key,value in v.items():
   if key!='root':walk(value,base)
walk(json.loads((packet/'input-snapshots.json').read_bytes()))
plan=json.loads((packet/'PLAN.json').read_bytes());assert len(plan['cases'])==40 and sum(x['assertedHandPrediction'] for x in plan['cases'])==39
assert not any('set_int_max_str_digits' in (packet/n).read_text() for n in ['actor.py','component_ops.py','component_context.py','component_capture.py'])
receipt={'state':'SAVED_CURRENT_CUSTODY_REVIEW_PASS','packetMembers':len(m['files']),'launchPins':len(launch['pins']),'currentDistinctFilePins':len(seen),'links':len(links),'completeTrees':len(trees),'cases':40,'conditionalPredictions':39,'captureOnly':1,'firstRetained':True,'ownedTMPEmpty':True,'targetCalls':0,'historical124GetterObserved':False}
(out/'post-current-custody-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
