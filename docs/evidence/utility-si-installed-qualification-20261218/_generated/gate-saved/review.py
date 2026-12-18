from pathlib import Path
import json, hashlib, stat, collections
B=Path('/tmp/oba-utility-si-installed-gate17-precall-20261218')
O=Path('/private/tmp/oba-utility-si-installed-gate17-first-20261218')
S=Path('/tmp/oba-utility-si-profile-final1-precall-20261218')
R=Path(__file__).parent
j=lambda p: json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p),'mode':stat.S_IMODE(p.stat().st_mode)}
assert sha(B/'plan.json')=='5efa3ffcba4e745c2f74248fb95f9b6943447964897524efe68d88a95e7939b2'
p=j(B/'plan.json'); before=j(O/'before-custody.json');after=j(O/'after-custody.json')
for x in (before,after):
 assert x['actual']==p['inputs'] and x['installedTrees']==p['installedTrees'] and x['drift']==[] and x['zeroDrift'] is True
for path,w in p['inputs'].items(): assert pin(Path(path))==w,path
for name,root in p['installedRoots'].items():
 root=Path(root)
 assert not any(x.is_symlink() for x in (root,*root.parents))
 assert not any(x.is_symlink() for x in root.rglob('*'))
 assert {x.relative_to(root).as_posix():pin(x) for x in root.rglob('*') if x.is_file()}==p['installedTrees'][name]
assert j(O/'child-exit.json')=={'exit':0}
t=j(O/'terminal.json');assert t['pass'] and t['childExit']==0 and t['firstFailure'] is None and t['zeroDrift']
assert j(O/'actual/complete.json')=={'calls':17,'scientificCalls':0,'pass':True}
c=j(O/'actual/custody.json');assert c['zeroDrift'] and c['before']==c['after']
for name,w in p['installedTrees'].items():
 assert c['before'][name]=={k:{'sha256':v['sha256'],'bytes':v['bytes']} for k,v in w.items()}
controls=j(S/'gate17.json');assert len(controls)==17
observed=[]
for i,control in enumerate(controls):
 d=O/'actual'/f'{i:02d}'; a=j(d/'raw-error.json')
 assert set(a)=={'code','path','message','type','touches'}
 assert {k:a[k] for k in ('code','path')}==control['expected']
 assert a['touches']==[] and a['type']=='UtilitySIError' and type(a['message']) is str and a['message']
 trace=(d/'traceback.txt').read_text();assert 'UtilitySIError: '+a['message'] in trace
 assert str(d/'site') in trace and 'utility_si' in trace
 assert j(d/'comparison.json')=={'pass':True}
 observed.append({'control':control,'actual':a,'rawSha256':sha(d/'raw-error.json'),'tracebackSha256':sha(d/'traceback.txt')})
assert len(list((O/'actual').glob('[0-9][0-9]')))==17
assert not (O/'db').exists() and not (O/'actual/pg-metadata.json').exists()
r={'scope':'Independent saved real installed API gate17 review only; no numerical qualification','controlCount':17,'codes':dict(collections.Counter(x['actual']['code'] for x in observed)),'payloadAndConnectionTouches':0,'scientificCalls':0,'inputPinsRehashed':len(p['inputs']),'installedOriginalFilesEach':2794,'beforePostAndCurrentExact':True,'childExit':0,'observations':observed}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k!='observations'}))
