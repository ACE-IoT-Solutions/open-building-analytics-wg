from pathlib import Path
import json,hashlib,struct,collections,re,sys
p=Path(__file__).parent
# Saved-only literal comparison, independently written; does not import native R or actor comparator.
def pairs(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('duplicate member '+k)
  d[k]=v
 return d
def load(s):return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def same(a,b,path=''):
 if a is None or b is None:return None if a is b else path+' null'
 if isinstance(a,bool)or isinstance(b,bool):return None if type(a)is type(b) and a==b else path+' boolean'
 if isinstance(a,dict)or isinstance(b,dict):
  if not(isinstance(a,dict)and isinstance(b,dict))or a.keys()!=b.keys():return path+' object keys'
  for k in b:
   q=same(a[k],b[k],path+'/'+k)
   if q:return q
  return None
 if isinstance(a,list)or isinstance(b,list):
  if not(isinstance(a,list)and isinstance(b,list))or len(a)!=len(b):return path+' array length'
  if path=='/source_summary':
   if any(not isinstance(z,dict)or not isinstance(z.get('equipment_id'),str)or not z['equipment_id']for z in a+b):return path+' source identity'
   aa={z['equipment_id']:z for z in a};bb={z['equipment_id']:z for z in b}
   if len(aa)!=len(a)or len(bb)!=len(b):return path+' duplicate source identity'
   return same(aa,bb,path)
  for i,(x,y)in enumerate(zip(a,b)):
   q=same(x,y,path+'/'+str(i))
   if q:return q
  return None
 if isinstance(a,(int,float))or isinstance(b,(int,float)):
  if type(a)not in(int,float)or type(b)not in(int,float):return path+' numeric kind'
  if re.fullmatch(r'/timeline/[0-9]+/(raw_fault|proof_active|gap_after|confirmed)',path)and(type(a)is not int or type(b)is not int):return path+' integral flag spelling'
  return None if struct.pack('>d',a)==struct.pack('>d',b)else path+' binary64'
 return None if type(a)is type(b)and a==b else path+' scalar'
inputs=load((p/'inputs-before.json').read_bytes());expected={(x['ruleId'],x['caseId']):x for x in inputs['records']};assert len(expected)==950
v=sys.argv[1];actual=p/(v+'-targeted950-first.jsonl');rows=[load(s)for s in actual.read_text().splitlines()];seen=set();counts=collections.Counter();errors=[]
for row in rows:
 key=(row['ruleId'],row['caseId']);assert key in expected and key not in seen;seen.add(key);counts[key[0]]+=1
 exp=expected[key];assert row['request']==exp['request'];got=load(row['rawJson']);want=exp['expected']
 if key[0].startswith('openfdd.econ-')and 'error'in want:
  assert set(got)=={'error'} and {'code','path','message'}<=got['error'].keys()<= {'code','path','message','sqlstate'}
  assert all(isinstance(got['error'][k],str)for k in ['code','path','message'])and got['error']['code']and got['error']['message']
  if 'profileId'in want:assert want['profileId']=='openfdd-economizer-postgres-16b34032-v1'
  if 'sqlstate'in got['error']:assert got['error']['sqlstate']=='22003'
  for k,value in want['error'].items():assert k in got['error'] and same(got['error'][k],value) is None,(key,k)
  errors.append({'ruleId':key[0],'caseId':key[1],'declaredErrorFields':list(want['error'])})
 else:
  mismatch=same(got,want);assert mismatch is None,(key,mismatch)
assert seen==expected.keys()and len(rows)==950
receipt={'scope':'SAVED ONLY strict recursive complete literal bodies;5 ECON source error declared fields plus separate actual envelope shape. No evaluator/parser-under-test/native calls.','runtime':v,'records':950,'counts':dict(counts),'errorProjections':errors,'inputSha256':hashlib.sha256((p/'inputs-before.json').read_bytes()).hexdigest(),'actualSha256':hashlib.sha256(actual.read_bytes()).hexdigest(),'firstMismatch':None}
(p/(v+'-targeted950-saved-review.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(v,'SAVED950 full/type/binary64 PASS')
