"""Exact structural diffs for manual reading; no numerical evaluation."""
import json,sys
from pathlib import Path
root=Path('/tmp/oba-aircx-reviewed-hand-corpus-20261214')
idx=json.loads((root/'docs/evidence/aircx-final-pre-native-handoff/condition-index'/f'{sys.argv[1]}.json').read_text())
items={}
for v in idx['cases']:
 c=json.loads((root/v['casePath']).read_text());e=json.loads((root/v['expectedPath']).read_text());items[c['id']]=(c,e)
def diff(a,b,p=''):
 if type(a)!=type(b):return [(p,a,b)]
 if isinstance(a,dict):
  return sum((diff(a[k],b[k],p+'/'+k)if k in a and k in b else[(p+'/'+k,a.get(k,'<absent>'),b.get(k,'<absent>'))] for k in sorted(a.keys()|b.keys())),[])
 if isinstance(a,list):
  if len(a)!=len(b):return [(p,a,b)]
  return sum((diff(x,y,p+'/'+str(i))for i,(x,y)in enumerate(zip(a,b))),[])
 return []if a==b else[(p,a,b)]
base=items[sys.argv[2]]
for name in sys.argv[3:]:
 c,e=items[name];print('\nCASE',name,'EXACT DIFFS vs',sys.argv[2]);changes=diff(base[0],c)
 print(json.dumps({'case':[[p,b] for p,a,b in changes if p not in ('/basis/derivation','/basis/sourceLocators','/title')], 'basis':c['basis']['derivation'] if 'cohort-' not in name and not name.startswith('proof-any-') else 'Previously read member-hole/proof-ANY derivation template; exact source text retained', 'expected':diff(base[1],e)},ensure_ascii=False,separators=(',',':')))
