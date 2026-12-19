"""Independent saved-graph comparison only; never constructs scientific inputs."""
import io,math,pickle,struct
COUNTS={'nodes':0,'finiteBits':0,'indexTicks':0}
CLASSES=set()
class SavedReader(pickle.Unpickler):
 def find_class(self,module,name):
  CLASSES.add((module,name))
  assert module.split('.')[0] in {'builtins','pandas','numpy','collections','datetime','pytz','zoneinfo','copyreg','warnings'},(module,name)
  return super().find_class(module,name)
def read(b):return SavedReader(io.BytesIO(b)).load()
def same(a,b,path=''):
 COUNTS['nodes']+=1
 assert type(a) is type(b),(path,type(a),type(b))
 if type(b) is float:
  assert struct.pack('>d',a)==struct.pack('>d',b),(path,a,b);COUNTS['finiteBits']+=1
 elif type(b) is dict:
  assert set(a)==set(b),(path,list(a),list(b))
  for k in b:same(a[k],b[k],path+'/'+str(k))
 elif type(b) is list:
  assert len(a)==len(b),(path,len(a),len(b))
  for i,(v,w) in enumerate(zip(a,b)):same(v,w,path+'/'+str(i))
 else:assert a==b,(path,a,b)
def cells(actual,tags):
 assert len(actual)==len(tags)
 for value,t in zip(actual,tags):
  kind=t['kind']
  if kind in ('missing','null'):assert value is None
  elif kind=='semantic-missing' or t.get('value')=='NaN':assert math.isnan(value)
  elif kind=='boolean':
   wanted='numpy' if t.get('scalarClass')=='numpy.bool_' else 'builtins'
   assert type(value).__module__.split('.')[0]==wanted and type(value).__name__ in ('bool','bool_')
   assert bool(value) is t['value']
  elif kind=='string':same(value,t.get('codepoints',t.get('value')))
  else:
   assert type(value).__name__ not in ('bool','bool_')
   bits=t.get('binary64Bits',t.get('float64Bits'))
   assert struct.pack('>d',value).hex()==bits,(value,t);COUNTS['finiteBits']+=1
def range_index(index,n):
 assert type(index).__name__=='RangeIndex' and index.name is None
 assert index.start==0 and index.stop==n and index.step==1
 assert str(index.dtype)=='int64'
def time_index(index,hand):
 s=hand['expectedSidecars']['index'];inp=hand['input']
 assert type(index).__name__=='DatetimeIndex' and str(index.dtype)==s['dtype']
 same(index.name,s['name']);assert str(index.tz)=='UTC'
 ticks=index.asi8.tolist();want=[v*1000000 for v in inp['indexSeconds']]
 same(ticks,want,'index/storage-microseconds');COUNTS['indexTicks']+=len(ticks)
 # UTC labels are source hand metadata; exact microsecond epoch storage is independently checked above.
def whole(actual,hand):
 assert type(actual) is dict and len(actual)==19
 logical={}
 for key,value in actual.items():
  if key in ('raw_fault','confirmed_fault'):
   sk='raw' if key=='raw_fault' else 'confirmed'
   expected=hand['expectedSidecars'][sk]
   if value is None:assert expected is None;logical[key]=None
   else:
    time_index(value.index,hand);assert str(value.dtype)==expected['dtype'];same(value.name,expected['name'])
    logical[key]=value.tolist()
  elif key=='plot_series':
   assert set(value)==set(hand['expectedSidecars']['plots']);logical[key]={}
   for role,series in value.items():
    expected=hand['expectedSidecars']['plots'][role];time_index(series.index,hand)
    same(str(series.dtype),expected['dtype']);same(series.name,expected['name'])
    same(series.attrs['role_units'][role],expected['unit'])
    logical[key][role]=[None if type(v) is float and math.isnan(v) else v for v in series.tolist()]
  else:logical[key]=value
 same(logical,hand['expected19'],hand['id'])
